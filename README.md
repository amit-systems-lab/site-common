# site-common

Shared infrastructure for the amit.zone Quarto sites:
[nadav.amit.zone](https://github.com/anadav) (personal) and
[lab.amit.zone](https://github.com/amit-systems-lab/lab-site) (lab).
Consumed by each site as a **git submodule at `_common/`** (the leading
underscore keeps Quarto from rendering these files into the site).

## Contents

| Path | What | Wired up via |
|---|---|---|
| `scripts/split_bib.py` | Splits `publications.bib` into per-paper `bib/<key>.bib` | `project: pre-render: _common/scripts/split_bib.py` |
| `scripts/fix_pdfs.py` (+ `fix-pdfs.sh`) | On the rendered copies of every PDF linked from a paper page: sets Title/Author from the front matter, and stamps an author's-version notice when the page has `pdf-notice: {venue, doi}`. Repo originals are untouched. Needs `uv` locally (CI uses `pipx`). | `project: post-render: _common/scripts/fix-pdfs.sh` |
| `scripts/fix_index_urls.py` | Rewrites `.../index.html` to `.../` in `_site/sitemap.xml` and in every rendered page's links (the navbar links the home page as `./index.html`), matching the canonical URLs, so Google indexes the home page as `/`. | run first by `fix-pdfs.sh` |
| `scripts/version_assets.py` | Appends a content hash to the URLs of the site's own CSS and JS (`styles.css?v=...`), so a returning visitor never gets a new page with a cached old stylesheet | run by `fix-pdfs.sh` |
| `scripts/indexnow.py` | Writes `_site/indexnow-manifest.json` (hash per page/PDF), diffs it against the live site's, and plans an [IndexNow](https://www.indexnow.org/documentation) submission of the changed URLs; the workflow's `indexnow` job sends it after deploy. Opt in by committing `<key>.txt` (32 hex chars, containing the key) at the repo root and listing it under `resources`. | runs in `quarto-publish.yml` |
| `filters/render-publication-links.lua` | Venue + PDF/Code/Permalink/BibTeX links on publication pages | `format: html: filters:` |
| `templates/bib-template.ejs` | Publications listing template | `listing: template:` in publications.qmd |
| `css/base.css` | Shared styles consuming `--site-*` variables | `format: html: css: [_common/css/base.css, styles.css]` |
| `includes/dark-mode-head.html` | Pre-paint dark marker (no white flash) | `format: html: include-in-header:` |
| `.github/workflows/quarto-publish.yml` | Reusable build+Pages-deploy workflow; **pins the Quarto version for all sites** | `jobs: publish: uses: amit-systems-lab/site-common/.github/workflows/quarto-publish.yml@master` |

## Site-side configuration

- **Author highlighting**: the listing template underlines authors named in
  the `highlight-authors` metadata list — set it in the site's
  `publications/_metadata.yml` (personal site: just Nadav; lab site: all
  members).
- **Palette**: each site's `styles.css` defines the `--site-*` variables in
  two blocks (`:root, body.quarto-light` and
  `html.site-pre-dark, body.quarto-dark`). See the header comment in
  `css/base.css` for the required variables and the dark-mode contract.
  Dark mode requires **Quarto >= 1.7**.

## Syncing

Each site repo has Dependabot configured for `gitsubmodule`: when a change
lands here, Dependabot opens a bump PR in each site, whose CI renders the
site before merge. To pull manually:

```bash
git submodule update --remote _common
```
