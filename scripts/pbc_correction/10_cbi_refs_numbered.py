#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convert CBI manuscript references author-date -> numbered (full text, multi-citation)."""
import re

P = r"D:\DSH Desktop\BPA与MASLD\CBI_submission\manuscript\CBI_manuscript.html"
s = open(P, encoding="utf-8").read()

m = re.search(r'<h2>References</h2>', s)
body = s[:m.start()]
refs_end = s.find('</div>', m.end())
refs_html = s[m.end():refs_end]
tail = s[refs_end:]

li = re.findall(r'<li>(.*?)</li>', refs_html, re.S)
refs = []
for x in li:
    txt = re.sub(r'<[^>]+>', '', x).strip()
    yr = re.search(r'((?:19|20)\d{2})\s*[;:]', txt)
    year = yr.group(1) if yr else "?"
    first = txt.split(',')[0].strip()
    surname = "Sousa da Silva" if first.startswith("Sousa da Silva") else first.split()[0]
    refs.append({"surname": surname, "year": year, "html": x})

full = body + " " + tail

def cite_regex(surname, year):
    return re.compile(re.escape(surname) + r"(?:\s+et al\.|(?:\s+and\s+[A-Z][\w\-]+)*)?\s*,\s*" + year, re.I)

order = []
for i, r in enumerate(refs):
    pos = 10**9
    for mm in cite_regex(r["surname"], r["year"]).finditer(full):
        pos = mm.start(); break
    order.append((pos, i))
order.sort(key=lambda x: x[0])
num_of = {orig_i: n for n, (_, orig_i) in enumerate(order, 1)}

def replace_citations(text):
    for orig_i, r in enumerate(refs):
        n = num_of[orig_i]; sn = re.escape(r["surname"]); yr = r["year"]
        # (Surname et al., year) / (Surname and X, year) / (Surname, year)
        text = re.sub(r"\(" + sn + r"(?:\s+et al\.|(?:\s+and\s+[A-Z][\w\-]+)*)?\s*,\s*" + yr + r"\)",
                      "[" + str(n) + "]", text, flags=re.I)
        # Surname et al. (year)  ->  Surname et al. [n]
        text = re.sub(r"\b(" + sn + r"(?:\s+et al\.|(?:\s+and\s+[A-Z][\w\-]+)*)?)\s*\(" + yr + r"\)",
                      r"\1 [" + str(n) + "]", text, flags=re.I)
        # Surname et al., year,  (无括号，后跟逗号，如 combined_score 场景)
        text = re.sub(r"(" + sn + r"(?:\s+et al\.|(?:\s+and\s+[A-Z][\w\-]+)*)?)\s*,\s*" + yr + r"\s*,",
                      r"\1 [" + str(n) + "],", text, flags=re.I)
    return text

body = replace_citations(body)
tail = replace_citations(tail)

# 多引用：直接替换（3 处已知）
multi_map = {
    "(Dalilo et al., 2018; Strakovsky et al., 2015)": "[10, 11]",
    "(Bruning et al., 2007; Choi et al., 2010)": "[30, 31]",
    "(Pascual et al., 2005; Ji et al., 2022)": "[29, 33]",
}
for old, new in multi_map.items():
    body = body.replace(old, new)
    tail = tail.replace(old, new)

new_refs_html = "\n".join(
    "  <li>[%d] %s</li>" % (num_of[orig_i], refs[orig_i]["html"])
    for orig_i in sorted(num_of, key=lambda k: num_of[k])
)
new_s = body + '<h2>References</h2>\n<div class="ref-list">\n' + new_refs_html + '\n</div>' + tail
open(P, "w", encoding="utf-8").write(new_s)
print("转换完成：")
for orig_i in sorted(num_of, key=lambda k: num_of[k]):
    print("  [%d] %s %s" % (num_of[orig_i], refs[orig_i]["surname"], refs[orig_i]["year"]))
