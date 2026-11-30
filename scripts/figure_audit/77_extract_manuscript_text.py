# -*- coding: utf-8 -*-
"""Extract a plain, structured text version of the CBI manuscript for translation."""

import html as htmlmod
import io
import os
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))))
SRC = os.path.join(BASE, "CBI_submission", "manuscript", "CBI_manuscript.html")
OUT = os.path.join(BASE, "_tmp_manuscript_plain.md")

s = open(SRC, encoding="utf-8").read()
body = s.split("<body>")[1].split("</body>")[0]
body = re.sub(r"(?s)<script.*?</script>", "", body)
body = re.sub(r"(?s)<style.*?</style>", "", body)
body = re.sub(r"(?s)<!--.*?-->", "", body)


def heading(level):
    def repl(m):
        t = re.sub(r"<[^>]+>", "", m.group(1))
        t = re.sub(r"\s+", " ", t).strip()
        return "\n\n%s %s\n" % ("#" * level, t)
    return repl


for lv in (1, 2, 3, 4):
    body = re.sub(r"(?s)<h%d[^>]*>(.*?)</h%d>" % (lv, lv), heading(lv), body)

body = re.sub(r"(?s)<li[^>]*>(.*?)</li>",
              lambda m: "\n- " + re.sub(r"<[^>]+>", "", m.group(1)).strip(), body)
body = re.sub(r"(?s)<caption[^>]*>(.*?)</caption>",
              lambda m: "\n\nCAPTION: " + re.sub(r"<[^>]+>", "", m.group(1)).strip() + "\n", body)
body = re.sub(r"(?s)<t[dh][^>]*>(.*?)</t[dh]>",
              lambda m: " | " + re.sub(r"<[^>]+>", "", m.group(1)).strip(), body)
body = re.sub(r"(?s)<tr[^>]*>", "\nROW:", body)
body = re.sub(r"(?s)<p[^>]*>", "\n\n", body)
body = re.sub(r"<br\s*/?>", " ", body)
body = re.sub(r"<[^>]+>", "", body)
body = htmlmod.unescape(body)
body = body.replace("\u00a0", " ")
body = re.sub(r"[ \t]+", " ", body)
body = re.sub(r"\n\s*\n\s*\n+", "\n\n", body)

open(OUT, "w", encoding="utf-8", newline="\n").write(body.strip())
print("wrote %s (%d chars)" % (OUT, len(body)))

# A second, hard-wrapped copy: long paragraphs are split at ~240 characters so
# that reading tools which truncate very long lines still show the whole text.
import textwrap

wrapped = []
for block in body.strip().split("\n\n"):
    block = block.strip()
    if not block:
        continue
    if block.startswith(("#", "-", "|", "ROW:", "CAPTION:")) or len(block) <= 240:
        wrapped.append(block)
        continue
    wrapped.append("\n".join(textwrap.wrap(block, 240,
                                           break_long_words=False,
                                           break_on_hyphens=False)))
OUT2 = os.path.join(BASE, "_tmp_manuscript_wrapped.md")
open(OUT2, "w", encoding="utf-8", newline="\n").write("\n\n".join(wrapped))
print("wrote %s (%d lines)" % (OUT2, len("\n\n".join(wrapped).splitlines())))
