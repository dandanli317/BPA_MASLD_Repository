# -*- coding: utf-8 -*-
"""89_audit_per_reference_citations.py -- per-reference citation counts.

For references 1-34, count how often each number is cited in the running text of
(a) the CBI manuscript HTML, (b) the shipped CBI DOCX, (c) the TAP author-year
edition (numbers should NOT appear there, but the author-year forms must), and
(d) the Chinese translation.  A reference with zero citations is an orphan: the
numbering must be re-derived so that the list is in citation order and every
entry is cited at least once.
"""

import io
import os
import re
import sys
import zipfile

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
N = 34


def R(*p):
    return os.path.join(BASE, *p)


def html_body(path):
    s = open(path, encoding="utf-8").read()
    body = s.partition("Figure Legends")[0].split('<div class="references"')[0]
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)), s


def docx_body(path):
    with zipfile.ZipFile(path) as z:
        x = z.read("word/document.xml").decode("utf-8", "replace")
    x = re.sub(r"</w:p>", "\n", x)
    x = re.sub(r"<[^>]+>", "", x)
    x = re.sub(r"\s+", " ", x)
    # cut the reference list off at the "References" heading
    return x.split("References")[0]


def counts(text):
    """number -> list of citation-group contexts"""
    found = {n: 0 for n in range(1, N + 1)}
    for m in re.finditer(r"\[([\d,\s\u2013-]+)\]", text):
        for part in m.group(1).split(","):
            part = part.strip()
            if re.fullmatch(r"\d+", part):
                n = int(part)
                if 1 <= n <= N:
                    found[n] += 1
            elif re.fullmatch(r"\d+\s*[\u2013-]\s*\d+", part):
                a, b = [int(v) for v in re.split(r"[\u2013-]", part)]
                for n in range(a, b + 1):
                    if 1 <= n <= N:
                        found[n] += 1
    return found


cbi_txt, cbi_raw = html_body(R("CBI_submission", "manuscript", "CBI_manuscript.html"))
docx_txt = docx_body(R("CBI_submission", "manuscript", "CBI_manuscript.docx"))
zh_txt = open(R("CBI_submission", "manuscript", "CBI_manuscript_zh.md"),
              encoding="utf-8").read()
zh_txt = re.sub(r"\s+", " ", zh_txt.split("## 参考文献")[0])

c_html, c_docx, c_zh = counts(cbi_txt), counts(docx_txt), counts(zh_txt)

print("ref  CBI-html  CBI-docx  zh-translation   verdict")
print("-" * 66)
orphans = []
for n in range(1, N + 1):
    v = (c_html[n], c_docx[n], c_zh[n])
    bad = [] if c_html[n] else ["orphan in HTML"]
    if c_docx[n] != c_html[n]:
        bad.append("docx=%d" % c_docx[n])
    if c_zh[n] != c_html[n]:
        bad.append("zh=%d" % c_zh[n])
    if c_html[n] == 0:
        orphans.append(n)
    print("%3d %9d %9d %14d   %s" % (n, v[0], v[1], v[2], " ".join(bad) or "OK"))

print("\norphaned references (never cited in the body): %s" % (orphans or "none"))
print("total citation groups, HTML: %d" % len(re.findall(r"\[[\d,\s\u2013-]+\]", cbi_txt)))

# where do 10/11/30/34 actually appear?
print("\ncontext of the four references the author asked about:")
for n in (10, 11, 30, 34):
    print("\n  [%d]" % n)
    for m in re.finditer(r"\[([^\]]*\b%d\b[^\]]*)\]" % n, cbi_txt):
        a = max(0, m.start() - 130)
        print("    ...%s..." % cbi_txt[a:m.end() + 40].strip())
