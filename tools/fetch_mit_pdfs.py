"""One-time: copy PDFs linked from the old MIT homepage into assets/docs/
and point the links in _data/*.yml (and profile thesis_url) at the local copies.

Run from the repository root:  python tools/fetch_mit_pdfs.py
Only links that download successfully are rewritten.
Re-running is safe: links already pointing to /assets/docs/ are left alone.
"""
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "assets" / "docs"
BASE = "https://math.mit.edu/~eranasaf/docs/"
UA = {"User-Agent": "Mozilla/5.0 (site migration)"}

# Talks whose links were truncated on the old page: filename prefix -> talk date
MISSING = {
    "Smooth plane models": "2023-11",
    "190930_Dartmouth_Integral_Structures_for_rank_one": "2019-09",
}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def local_name(url):
    name = urllib.parse.unquote(url.rsplit("/", 1)[1])
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name)


def main():
    DOCS.mkdir(parents=True, exist_ok=True)
    files = sorted((ROOT / "_data").glob("*.yml"))
    texts = {f: f.read_text(encoding="utf-8") for f in files}

    # Try to resolve the two truncated links from the directory listing
    found = {}
    try:
        listing = get(BASE).decode("utf-8", "replace")
        hrefs = [urllib.parse.unquote(h) for h in re.findall(r'href="([^"?#]+)"', listing)]
        for prefix, date in MISSING.items():
            hit = [h for h in hrefs if h.startswith(prefix)]
            if hit:
                found[date] = BASE + urllib.parse.quote(hit[0])
                print(f"resolved {prefix!r} -> {hit[0]}")
            else:
                print(f"could not resolve {prefix!r}")
    except Exception as e:  # listing may be disabled
        print(f"directory listing unavailable: {e}")

    talks = ROOT / "_data" / "talks.yml"
    t = texts[talks]
    for date, url in found.items():
        t = re.sub(r'(date: "%s"\n  slides: )""' % date, r'\1"%s"' % url, t, count=1)
    texts[talks] = t

    urls = set()
    for text in texts.values():
        urls |= set(re.findall(r'"(https://math\.mit\.edu/~eranasaf/docs/[^"]+)"', text))

    ok, failed = 0, []
    for url in sorted(urls):
        name = local_name(url)
        try:
            data = get(url)
            if not data.startswith(b"%PDF"):
                raise ValueError("not a PDF")
            (DOCS / name).write_bytes(data)
            for f in texts:
                texts[f] = texts[f].replace(f'"{url}"', f'"/assets/docs/{name}"')
            ok += 1
            print(f"ok   {name} ({len(data) // 1024} KB)")
        except Exception as e:
            failed.append(url)
            print(f"FAIL {url}: {e}")

    for f, text in texts.items():
        f.write_text(text, encoding="utf-8")
    print(f"\n{ok} copied, {len(failed)} failed")


if __name__ == "__main__":
    main()
