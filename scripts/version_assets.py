#!/usr/bin/env python3
"""Quarto post-render: give the site's own CSS and JS a versioned URL.

GitHub Pages lets browsers keep every file for ten minutes. After a deploy, a
returning visitor could get the new page with the previous stylesheet, which
after a redesign looks broken. Appending a hash of the content
("styles.css?v=1a2b3c4d") makes a changed file a different URL, so a page
always loads the version it was built with. Standard library only.

Files under site_libs/ belong to Quarto and are left alone. Safe to run again
on the same output: an existing ?v= is replaced.
"""
import hashlib
import os
import re
from pathlib import Path

out_dir = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_site")).resolve()

ASSET = re.compile(
    r'(?P<attr>\b(?:href|src)=")(?P<path>(?![a-zA-Z][a-zA-Z0-9+.-]*:|//)[^"?#]+\.(?:css|js))'
    r'(?:\?v=[0-9a-f]{8})?(?=")')
hashes = {}


def version(target):
    if target not in hashes:
        hashes[target] = hashlib.sha256(target.read_bytes()).hexdigest()[:8]
    return hashes[target]


count = 0
for page in out_dir.rglob("*.html"):
    def repl(m):
        path = m["path"]
        base = out_dir if path.startswith("/") else page.parent
        target = (base / path.lstrip("/")).resolve()
        if "site_libs" in Path(path).parts or not target.is_file():
            return m[0]
        return f'{m["attr"]}{path}?v={version(target)}'

    text = page.read_text(encoding="utf-8")
    fixed = ASSET.sub(repl, text)
    if fixed != text:
        page.write_text(fixed, encoding="utf-8")
        count += 1
if count:
    print(f"version_assets: {len(hashes)} file(s) versioned in {count} page(s)")
