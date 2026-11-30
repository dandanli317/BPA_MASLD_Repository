#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Convert CBI reference author names 'Surname Initials' -> 'Initials. Surname'."""
import re

P = r"D:\DSH Desktop\BPA与MASLD\CBI_submission\manuscript\CBI_manuscript.html"
s = open(P, encoding="utf-8").read()

def convert_author(token):
    t = token.strip()
    if t == "@ETAL@":
        return "et al"  # 不带句点，由 ". " 分隔符补回
    words = t.split()
    if len(words) >= 2 and words[-1].isupper() and words[-1].isalpha() and len(words[-1]) <= 3:
        initials = words[-1]
        surname = " ".join(words[:-1])
        return ".".join(list(initials)) + ". " + surname
    return t  # 机构作者原样

def convert_ref_text(text):
    # 保护 et al.：et al. -> @ETAL@，再补回其后句点（避免边界检测出错）
    t = text.replace("et al.", "@ETAL@").replace("@ETAL@ ", "@ETAL@. ")
    idx = t.find(". ")
    if idx < 0:
        return text
    authors = t[:idx]
    rest = t[idx+2:]
    parts = [convert_author(a) for a in authors.split(",")]
    return ", ".join(parts) + ". " + rest

def convert_li(mo):
    return "<li>%s %s</li>" % (mo.group(1), convert_ref_text(mo.group(2)))

new_s = re.sub(r'<li>(\[\d+\])\s*(.*?)</li>', convert_li, s)
open(P, "w", encoding="utf-8").write(new_s)

print("转换完成。抽查前 6 条：")
for m in re.finditer(r'<li>(\[\d+\])\s*(.*?)</li>', new_s):
    num, txt = m.group(1), m.group(2)
    if int(re.search(r'\d+', num).group()) <= 6:
        print(f"  {num} {txt[:100]}")
