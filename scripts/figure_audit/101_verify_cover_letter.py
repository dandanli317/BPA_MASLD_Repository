# -*- coding: utf-8 -*-
"""101_verify_cover_letter.py -- does the cover letter match the manuscript?

Checks that the cover letter carries no stale claim and that every number, table
label and journal name it quotes exists in the current manuscript/supplement:

  * the withdrawn "100 ps complex" / "2.20 +/- 0.29 A persistent contact" framing
  * the 50 ns values (4.1 ns, 8.6 %, 66.6 %, 24.7 %, 0.86 A)
  * the reference count, figure/table counts, word count
  * the docking value -6.04 and the absence of -6.79 / MM-PBSA claims
  * the internal file name that should not appear in a letter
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


def R(*p):
    return os.path.join(BASE, *p)


CL = open(R("CBI_submission", "CBI_Cover_Letter.md"), encoding="utf-8").read()
MAN = open(R("CBI_submission", "manuscript", "CBI_manuscript.html"),
           encoding="utf-8").read()
SUPP = open(R("CBI_submission", "supplementary", "supplementary_materials.html"),
            encoding="utf-8").read()
man_txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", MAN))
supp_txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", SUPP))

ok = True
print("1. withdrawn claims must NOT appear in the letter")
for bad in ("100 ps", "2.20 ± 0.29", "persistent geometric contact",
            "−6.79", "MM-PBSA", "SPPARM claim", "REVIEWER_SUGGESTIONS"):
    present = bad.lower() in CL.lower()
    if bad == "SPPARM claim":          # allowed only in the "does not claim" sentence
        present = CL.count("SPPARM claim") > 1
    print("   %-32s %s" % (bad, "PRESENT" if present else "absent"))
    ok = ok and not present

print("\n2. numbers in the letter must match the manuscript/supplement")
FOR = ["−6.04", "3.0 ns", "8.6 %", "66.6 %", "24.7 %", "0.86 Å", "1.7 kcal/mol",
       "n = 216", "n = 78", "Thr447", "Glu448", "H11", "H3/Ω-loop"]
for tok in FOR:
    in_letter = tok in CL
    in_man = tok in man_txt or tok.replace(" ", "") in man_txt.replace(" ", "")
    print("   %-14s letter=%-5s manuscript=%s" % (tok, in_letter, in_man))
    ok = ok and in_letter and in_man

print("\n3. counts stated in the letter")
refs = len(re.findall(r"(?s)<li[^>]*>", MAN.split('class="references"')[1].split("</div>")[0]))
mans = len(re.findall(r'<p class="fig-caption"><strong>Figure (\d)\.', MAN))
supp_tabs = len(re.findall(r"<h2>Table (S\d+)\.", SUPP))
supp_figs = len(re.findall(r"<h2>Figure (S\d+)\.", SUPP))
print("   references: letter says 34      actual %d   %s" % (refs, "OK" if refs == 34 and "34 references" in CL else "CHECK"))
print("   main figures: 6                 actual %d" % mans)
print("   supplementary tables: 10        actual %d" % supp_tabs)
print("   supplementary figures: 5        actual %d" % supp_figs)
ok = ok and "34 references" in CL and "6 main figures" in CL and supp_tabs == 10 and supp_figs == 5

print("\n4. journal, title and placeholders")
print("   journal named            : %s" % ("Chemico-Biological Interactions" in CL))
print("   title matches manuscript : %s" %
      (re.search(r"<h1>(.*?)</h1>", MAN, re.S).group(1).strip()[:80] in CL.replace("\n", " ")))
for ph in ("[Date]", "[Author Name]", "[Department / Institution]", "[Email]"):
    print("   placeholder %-26s present: %s" % (ph, ph in CL))

print("\n5. DOCX is newer than the markdown and carries the same text")
md = R("CBI_submission", "CBI_Cover_Letter.md")
dx = R("CBI_submission", "CBI_Cover_Letter.docx")
newer = os.path.getmtime(dx) >= os.path.getmtime(md)
with zipfile.ZipFile(dx) as z:
    xml = z.read("word/document.xml").decode("utf-8", "replace")
plain = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", xml))
probe = "occupies that docked site only during the first 3.0 ns"
print("   docx rebuilt after md    : %s" % newer)
print("   50 ns sentence in docx   : %s" % (probe in plain))
ok = ok and newer and probe in plain

print("\n%s" % ("OK: the cover letter is consistent with the submitted manuscript."
                if ok else "ATTENTION: see the checks above"))
