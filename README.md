# assaferan.github.io

Personal website of Eran Assaf: a Jekyll site with a CV PDF generated from the same data. Both are built and deployed by GitHub Actions on every push to `main`.

## Updating content

Almost everything lives in `_data/`:

| File | What it holds |
|---|---|
| `_data/profile.yml` | Name, position, contact, interests, positions, education |
| `_data/publications.yml` | Papers and preprints (newest first; `field: astro / math / cs`) |
| `_data/talks.yml` | Talks (newest first; `date: "YYYY-MM"`) |
| `_data/software.yml` | Software projects |
| `_data/teaching.yml` | Courses |

To add a paper or talk, copy an existing entry, edit it and push. The website and `cv.pdf` update within a couple of minutes.

Math works in titles with `$...$` (rendered by MathJax on the site and by LaTeX in the CV). In YAML, write backslashes twice inside double quotes: `"$\\mathrm{GL}_2(F)$"`.

The bio paragraph on the front page is in `index.html`.

### Blog posts

Add Markdown files to `_posts/` named `YYYY-MM-DD-title.md`, starting with:

```
---
title: "My post title"
---
```

`_drafts/example-post.md` shows the format. Drafts are not published.

### Files (slides, photo)

- Slides/handouts: put PDFs in `assets/talks/` and link them as `/assets/talks/name.pdf`.
- Photo: put it in `assets/img/` and set `photo: /assets/img/name.jpg` in `profile.yml`.

## One-time setup

1. On GitHub, create a public repository named **`assaferan.github.io`**.
2. Push this folder to it:
   ```
   git init -b main
   git add .
   git commit -m "Initial site"
   git remote add origin https://github.com/assaferan/assaferan.github.io.git
   git push -u origin main
   ```
3. In the repository go to **Settings → Pages → Build and deployment → Source** and choose **GitHub Actions**.
4. The site will be live at https://assaferan.github.io after the first workflow run (Actions tab).

## Previewing locally (optional)

```
bundle install
python cv/build_cv.py && (cd cv && latexmk -pdf cv.tex) && cp cv/cv.pdf assets/cv.pdf
bundle exec jekyll serve
```
Then open http://localhost:4000.
