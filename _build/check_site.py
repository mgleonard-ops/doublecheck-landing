#!/usr/bin/env python3
"""Check the generated site: structured data parses, no template placeholders are
left, internal page links resolve. Exits 1 on any problem. "related" slugs that
do not exist only warn, because generate.js leaves them out of the page."""
import glob
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
os.chdir(ROOT)
problems = []

for path in ["index.html", *sorted(glob.glob("scams/*.html") + glob.glob("guides/*.html") + glob.glob("advisor/*.html"))]:
    with open(path, encoding="utf-8") as f:
        html = f.read()
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try:
            json.loads(block)
        except ValueError as e:
            problems.append(f"{path}: invalid structured data: {e}")
    if "{{" in html:
        problems.append(f"{path}: unfilled template placeholder")
    for link in sorted(set(re.findall(r'href="/((?:scams|guides|advisor)/[^"#?]+)"', html))):
        if not os.path.exists(link + ".html"):
            problems.append(f"{path}: broken link /{link}")

with open("_data/scams.json", encoding="utf-8") as f:
    scams = json.load(f)
slugs = {s["slug"] for s in scams}
for s in scams:
    for r in s["related"]:
        if r not in slugs:
            print(f"::warning::{s['slug']}: related page '{r}' does not exist")

for p in problems:
    print("::error::" + p if os.getenv("GITHUB_ACTIONS") else p)
print(f"checked: {len(problems)} problem(s)")
sys.exit(1 if problems else 0)
