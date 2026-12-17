#!/usr/bin/env python3 -I
"""Checks that the numbers pages state match what is on disk. Run from the repo root: python3 -I scripts/check_facts.py
Exits 1 if any claim is out of step, so a count cannot quietly go stale."""
import os, re, sys, html

def text(path):
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)))

def pages(section):
    d = os.path.join(section)
    return [x for x in os.listdir(d) if os.path.isdir(os.path.join(d, x)) and os.path.exists(os.path.join(d, x, "index.html"))]

facts = {
    "glossary terms": len([p for p in pages("glossary") if p != "category"]),
    "OTC products": len(pages("otc/product")),
    "case studies": len([p for p in pages("case-studies")]),
}
print("On disk:", facts)
# (file, regex that must find the number, fact)
claims = [
    ("glossary/index.html", r"(\d+) terms", "glossary terms"),
    ("otc/index.html", r"Study all (\d+) products", "OTC products"),
    ("otc/index.html", r"(\d+) products", "OTC products"),
    ("case-studies/index.html", r"(\d+) market failures", "case studies"),
]
bad = 0
for path, rx, fact in claims:
    m = re.search(rx, text(path))
    if not m:
        print(f"  ?  {path}: no match for /{rx}/"); bad += 1; continue
    if fact is None: print(f"  -  {path}: says '{m.group(0)}' (check by eye)"); continue
    ok = int(m.group(1)) == facts[fact]
    print(f"  {'ok' if ok else 'BAD'} {path}: says {m.group(1)}, disk has {facts[fact]} ({fact})"); bad += 0 if ok else 1
sys.exit(1 if bad else 0)
