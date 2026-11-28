#!/usr/bin/env python3
"""Quarto post-render: refer to directory pages as ".../", never
".../index.html" -- in sitemap.xml and in the links of every rendered page.

Quarto names the home page https://<site>/index.html in its sitemap, and
every navbar links to it as ./index.html (the site title and "Home"), while
canonical-url (and IndexNow) call it https://<site>/. Google weighs the
links over the canonical tag: it indexed the home page as /index.html and
reported "No referring sitemaps detected" for /. Rewriting both makes every
signal agree. Standard library only.

On a partial render (quarto preview) only the pages just rendered are
touched; the full render in CI covers everything.
"""
import os
import re
from pathlib import Path

out_dir = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site"))

sitemap = out_dir / "sitemap.xml"
if sitemap.is_file():
    text = sitemap.read_text(encoding="utf-8")
    fixed, n = re.subn(r"(<loc>[^<]*/)index\.html(</loc>)", r"\1\2", text)
    if n:
        sitemap.write_text(fixed, encoding="utf-8")
        print(f"fix_index_urls: sitemap: {n} index.html URL(s) rewritten")

# href="index.html" -> "./", href="../../index.html" -> "../../",
# href="a/index.html#y" -> "a/#y". Relative links only: another site's
# server need not serve "dir/" as "dir/index.html", so absolute URLs
# ("https://...", "//...") are left alone. The value must END in index.html
# (optionally #fragment or ?query), so "index.html.md" and "myindex.html"
# are not touched.
HREF = re.compile(r'href="(?![a-zA-Z][a-zA-Z0-9+.-]*:|//)((?:[^"#?]*/)?)index\.html([#?][^"]*)?"')

def repl(m: re.Match) -> str:
    base = m.group(1) or "./"
    return f'href="{base}{m.group(2) or ""}"'

pages = links = 0
for page in out_dir.rglob("*.html"):
    text = page.read_text(encoding="utf-8")
    fixed, n = HREF.subn(repl, text)
    if n:
        page.write_text(fixed, encoding="utf-8")
        pages += 1
        links += n
if links:
    print(f"fix_index_urls: {links} index.html link(s) rewritten in {pages} page(s)")
