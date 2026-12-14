"""Build cv/cv.tex from the site's _data/*.yml files.

Run from the repository root:  python cv/build_cv.py
Then compile:                  cd cv && latexmk -pdf cv.tex
"""
import re
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "_data"
OUT = Path(__file__).resolve().parent / "cv.tex"

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def load(name):
    with open(DATA / f"{name}.yml", encoding="utf-8") as f:
        return yaml.safe_load(f) or []


_SPECIAL = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
    "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
}


def esc(text):
    """Escape LaTeX specials, but keep $...$ math untouched."""
    if text is None:
        return ""
    text = str(text)
    parts = re.split(r"(\$[^$]+\$)", text)
    out = []
    for part in parts:
        if part.startswith("$") and part.endswith("$") and len(part) > 1:
            out.append(part)
        else:
            out.append("".join(_SPECIAL.get(c, c) for c in part))
    return "".join(out)


def url(u):
    if u.startswith("/"):
        u = "https://assaferan.github.io" + u
    return u.replace("%", r"\%").replace("#", r"\#")


def month(d):
    y, m = str(d).split("-")[:2]
    return f"{MONTHS[int(m) - 1]} {y}"


def main():
    p = load("profile")
    pubs = load("publications")
    talks = load("talks")
    teaching = load("teaching")
    software = load("software")

    L = []
    a = L.append
    a(r"""\documentclass[11pt]{article}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\usepackage[margin=2.2cm]{geometry}
\usepackage{enumitem}
\usepackage{titlesec}
\usepackage{amsmath,amssymb}
\usepackage[hidelinks]{hyperref}
\usepackage{xcolor}
\definecolor{muted}{gray}{0.35}
\titleformat{\section}{\large\bfseries}{}{0pt}{}[\vspace{-0.6ex}\rule{\textwidth}{0.4pt}]
\titlespacing*{\section}{0pt}{2.2ex}{1.2ex}
\setlength{\parindent}{0pt}
\pagestyle{plain}
\newcommand{\entry}[2]{\noindent\makebox[3.1cm][l]{\color{muted}#1}\parbox[t]{\dimexpr\textwidth-3.1cm}{#2}\par\smallskip}
\begin{document}
""")
    a(r"{\LARGE\bfseries %s}\\[0.6ex]" % esc(p["name"]))
    a(r"%s, %s\\" % (esc(p["position"]), esc(p["institution"])))
    a(r"%s\\" % esc(p["address"]))
    contact = [r"\href{mailto:%s}{%s}" % (p["email"], esc(p["email"]))]
    if p.get("github"):
        contact.append(r"\href{https://github.com/%s}{github.com/%s}" % (p["github"], esc(p["github"])))
    contact.append(r"\href{https://%s.github.io}{%s.github.io}" % (p["github"], esc(p["github"])))
    a(r" \textperiodcentered{} ".join(contact))
    a("")

    a(r"\section*{Academic positions}")
    for x in p.get("positions", []):
        a(r"\entry{%s}{%s, %s}" % (esc(x["years"]), esc(x["title"]), esc(x["place"])))

    if p.get("industry"):
        a(r"\section*{Industry}")
        for x in p["industry"]:
            a(r"\entry{%s}{%s, %s}" % (esc(x["years"]), esc(x["title"]), esc(x["place"])))

    a(r"\section*{Education}")
    for x in p.get("education", []):
        note = r"\\{\color{muted}%s}" % esc(x["note"]) if x.get("note") else ""
        a(r"\entry{%s}{%s, %s%s}" % (esc(x["years"]), esc(x["degree"]), esc(x["place"]), note))

    a(r"\section*{Research interests}")
    a(esc(". ".join(p.get("interests_current", []))) + r".\\[0.5ex]")
    a(r"\emph{Number theory:} " + esc("; ".join(p.get("interests_previous", []))) + ".")

    groups = [("astro", "Astrophysics"), ("math", "Number theory"), ("cs", "Computer science")]
    a(r"\section*{Publications and preprints}")
    for key, label in groups:
        items = [x for x in pubs if x.get("field") == key]
        if not items:
            continue
        a(r"\subsection*{\normalsize %s}" % label)
        a(r"\begin{enumerate}[leftmargin=*,itemsep=0.4ex]")
        for x in items:
            w = r" With %s." % esc(x["with"]) if x.get("with") else ""
            yr = f", {x['year']}" if x.get("status") == "preprint" else ""
            link = x["links"][0]["url"] if x.get("links") else ""
            title = r"\href{%s}{%s}" % (url(link), esc(x["title"])) if link else esc(x["title"])
            a(r"\item \textbf{%s.}%s {\color{muted}%s%s.}" % (title, w, esc(x["venue"]), yr))
        a(r"\end{enumerate}")

    a(r"\section*{Talks}")
    for t in talks:
        ev = r", {\color{muted}%s}" % esc(t["event"]) if t.get("event") else ""
        a(r"\entry{%s}{%s%s}" % (month(t["date"]), esc(t["title"]), ev))

    a(r"\section*{Teaching}")
    for c in teaching:
        a(r"\entry{%s}{%s, %s}" % (esc(c["term"]), esc(c["course"]), esc(c["place"])))

    a(r"\section*{Software}")
    a(r"Developer of the Magma computational algebra system.\\[0.5ex]")
    for s in software:
        a(r"\href{%s}{\textbf{%s}} --- %s\\" % (url(s["url"]), esc(s["name"]), esc(s["description"])))

    a("")
    a(r"\vfill{\footnotesize\color{muted}Last updated %s.}" % date.today().strftime("%B %Y"))
    a(r"\end{document}")

    OUT.write_text("\n".join(L), encoding="utf-8")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
