#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""35_verify_final_state.py — definitive post-repair verification of the whole package.

Run from the workspace root:  python CBI_submission/scripts/figure_audit/35_verify_final_state.py
Every assertion prints PASS/FAIL; the script exits non-zero if anything fails.
"""
import os
import re
import sys
import io
import csv
import hashlib
import zipfile

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))
FAILS = []


def R(*p):
    return os.path.join(BASE, *p)


def check(label, ok, detail=""):
    print("  %-4s %-58s %s" % ("PASS" if ok else "FAIL", label, detail))
    if not ok:
        FAILS.append(label)


def rd(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def split_refs(h):
    a, b, c = re.split(r"(<h2[^>]*>References</h2>)", h, maxsplit=1)
    return a, b + c


def doi_of(item):
    m = re.search(r"doi:\s*(10\.[^\s]+?)[.\s]*$", item.strip())
    return m.group(1).rstrip(".") if m else None


TAG_RE = re.compile(r"</?[a-zA-Z!][^<>]*>|<!--.*?-->", re.S)


def plain(h):
    """Strip real tags only (a bare '<' followed by a space is text, not a tag)."""
    t = TAG_RE.sub(" ", h)
    t = (t.replace("&nbsp;", " ").replace("&lt;", "<").replace("&gt;", ">")
          .replace("&amp;", "&").replace("&minus;", "-").replace("&ndash;", "-"))
    return re.sub(r"\s+", " ", t)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def docx_text(p):
    z = zipfile.ZipFile(p)
    x = z.read("word/document.xml").decode("utf-8")
    x = re.sub(r"</w:p>", "\n", x)
    return re.sub(r"<[^>]+>", "", x)


print("=" * 78)
print("1. CBI manuscript — numbered reference integrity")
print("=" * 78)
CBI = R("CBI_submission", "manuscript", "CBI_manuscript.html")
cbi = rd(CBI)
chead, ctail = split_refs(cbi)
order = []
for m in re.finditer(r"\[([0-9, ]+)\]", chead):
    for n in m.group(1).split(","):
        n = int(n.strip())
        if n not in order:
            order.append(n)
check("citation order is strictly 1..34", order == list(range(1, 35)), str(order[:8]) + "...")
citems = re.findall(r"<li[^>]*>.*?</li>", ctail, re.S)
cnums = [int(re.search(r"\[(\d+)\]", x).group(1)) for x in citems]
check("reference list contains 34 entries", len(citems) == 34, len(citems))
check("reference list numbered 1..34", cnums == list(range(1, 35)))
cplain = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x)).strip() for x in citems]
cdois = [doi_of(x) for x in cplain]
check("all 34 entries carry a DOI", all(cdois), sum(1 for d in cdois if d))
check("all 34 DOIs are unique", len(set(cdois)) == 34, len(set(cdois)))
check("no author-year citation left in body", "(Su et al., 2019)" not in chead)
check("no MM-PBSA result in the manuscript", "MM-PBSA" not in chead and "gmx_MMPBSA" not in chead)
check("no near-zero dG quoted", "\u0394G_GB" not in chead and "near-zero" not in chead)
check("CASF-2016 cited at the \u00b12 kcal/mol error",
      bool(re.search(r"\(\u00b12 kcal/mol\) \[\d+\]", chead)))
check("Supplementary Figure S3 cited", chead.count("Supplementary Figure S3") >= 1,
      chead.count("Supplementary Figure S3"))
check("wrong pointer 'S4 and S5' removed", "S4 and S5" not in chead)
check("weak-binding argument present",
      "Why transient, low-affinity binding does not exclude" in chead)
check("weak-binding argument cites Ser245/Cdk5",
      "Ser245" in chead)
check("no template placeholder left", "@@" not in cbi)

print()
print("=" * 78)
print("2. TAP manuscript — Harvard author-year integrity")
print("=" * 78)
TAP = R("TAP_submission", "manuscript", "TAP_manuscript_trimmed.html")
tap = rd(TAP)
thead, ttail = split_refs(tap)
titems = re.findall(r"<li[^>]*>.*?</li>", ttail, re.S)
tplain = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x)).strip() for x in titems]
tdois = [doi_of(x) for x in tplain]
check("reference list contains 34 entries", len(titems) == 34, len(titems))
check("all 34 entries carry a DOI", all(tdois), sum(1 for d in tdois if d))
check("all 34 DOIs are unique", len(set(tdois)) == 34, len(set(tdois)))
check("DOI set identical to the CBI list", sorted(tdois) == sorted(cdois))
import unicodedata


def sortkey(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()


surnames = [x.split(",")[0] for x in tplain]
check("reference list sorted alphabetically",
      surnames == sorted(surnames, key=sortkey),
      "%s ... %s" % (surnames[0], surnames[-1]))
check("no bracketed numeric citation left in body",
      not re.findall(r"\[\d+\]", thead),
      str(re.findall(r"\[\d+\]", thead)))
check("stray [9] converted to author-year", thead.count("Useini et al., 2024") >= 2,
      thead.count("Useini et al., 2024"))
check("no MM-PBSA result in the manuscript", "MM-PBSA" not in thead and "gmx_MMPBSA" not in thead)
check("no near-zero dG quoted", "\u0394G_GB" not in thead and "near-zero" not in thead)
check("Supplementary Figure S3 cited", thead.count("Supplementary Figure S3") >= 1)
check("wrong pointer 'S4 and S5' removed", "S4 and S5" not in thead)

print()
print("=" * 78)
print("2b. MD description matches the delivered simulation")
print("=" * 78)
for lbl, body in (("CBI", chead), ("TAP", thead)):
    b = plain(body)
    check("%s: no OpenMM claim" % lbl, "OpenMM" not in body)
    check("%s: no Amber14SB claim" % lbl, "Amber14SB" not in body)
    check("%s: no run_md.py claim" % lbl, "run_md.py" not in body)
    check("%s: no 'cubic box'" % lbl, "cubic box" not in b)
    check("%s: no 'Monte Carlo barostat'" % lbl, "Monte Carlo barostat" not in b)
    check("%s: no stale '3.07 ns'" % lbl, "3.07 ns" not in b)
    check("%s: names GROMACS" % lbl, "GROMACS 2021.4" in b)
    check("%s: names AMBER99SB-ILDN" % lbl, "AMBER99SB-ILDN" in b)
    check("%s: names C-rescale" % lbl, "C-rescale" in b)
    check("%s: names GAFF2" % lbl, "GAFF2" in b)
    check("%s: names Reaction-Field" % lbl, "Reaction-Field" in b)
    check("%s: state the 50 ns run" % lbl, "50 ns" in b)
    check("%s: ships md.mdp" % lbl, "md.mdp" in b)

for f in ("md.mdp", "nvt.mdp", "npt.mdp", "em.mdp", "bpa.itp"):
    for pkg in ("CBI", "TAP"):
        fp = R(pkg + "_submission", "supplementary", f)
        check("%s supplementary ships %s" % (pkg, f), os.path.isfile(fp))

# reviewer file must point at the right numbered references
rev = rd(R("CBI_submission", "REVIEWER_SUGGESTIONS.md"))
import re as _re
nums = [int(x) for x in _re.findall(r"文献 \[(\d+)\]", rev)]
check("reviewer file cites 5 reference numbers", len(nums) == 5, nums)
cnamed = {}
for x in cplain:
    m = _re.match(r"\[(\d+)\]", x)
    cnamed[int(m.group(1))] = x
EXPECT = {32: "Useini", 30: "Bruning", 29: "Pascual", 11: "Strakovsky", 33: "Su"}
for n, surname in EXPECT.items():
    ok = n in nums and surname in cnamed.get(n, "")
    check("reviewer ref [%d] is %s" % (n, surname), ok, cnamed.get(n, "")[:60])

print()
print("=" * 78)
print("3. Supplementary materials — section order")
print("=" * 78)
for lbl, p in [("CBI", R("CBI_submission", "supplementary", "supplementary_materials.html")),
               ("TAP", R("TAP_submission", "supplementary", "supplementary_materials.html"))]:
    s = rd(p)
    heads = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", m.group(2))).strip()
             for m in re.finditer(r"<h([12])[^>]*>(.*?)</h\1>", s, re.S)]
    # Table labels now include two-digit numbers (S10), so match \d+ not \d.
    tabs = [re.match(r"Table (S\d+)", x).group(1) for x in heads
            if re.match(r"Table S\d+[ .]", x)]
    figs = [re.match(r"Figure (S\d+)", x).group(1) for x in heads if x.startswith("Figure S")]
    check("%s: tables in order S1..S10" % lbl, tabs == ["S%d" % i for i in range(1, 11)], tabs)
    check("%s: figures in order S1..S5" % lbl, figs == ["S1", "S2", "S3", "S4", "S5"], figs)
    check("%s: Data Availability is the last section" % lbl,
          heads[-1].startswith("Data Availability"), heads[-1])
    check("%s: tag balance (h2)" % lbl,
          len(re.findall(r"<h2[ >]", s)) == s.count("</h2>"))

print()
print("=" * 78)
print("4. Figures")
print("=" * 78)
cf = R("CBI_submission", "figures")
tf = R("TAP_submission", "figures")
c = {f: sha(os.path.join(cf, f)) for f in os.listdir(cf)}
t = {f: sha(os.path.join(tf, f)) for f in os.listdir(tf)}
# 12 figures x (PNG + TIFF + vector PDF) = 36 files per folder
check("both figure directories hold 36 files (png+tiff+pdf)",
      len(c) == 36 and len(t) == 36, "%d / %d" % (len(c), len(t)))
pngs = sorted(f[:-4] for f in c if f.endswith(".png"))
check("every figure has a vector PDF",
      len(pngs) == 12 and all((p + ".pdf") in c for p in pngs),
      "%d pdf / %d png" % (len([f for f in c if f.endswith(".pdf")]), len(pngs)))
check("figure file names identical", set(c) == set(t))
check("all figure files byte-identical", c == t)
for n in range(1, 7):
    check("Figure %d cited in the CBI body" % n,
          bool(re.search(r"Figure %d(?![0-9])" % n, chead)))
for n in range(1, 4):
    check("Figure S%d cited in the CBI body" % n,
          bool(re.search(r"Figure S%d(?![0-9])" % n, chead)))

print()
print("=" * 78)
print("5. Key numbers vs the source results files")
print("=" * 78)


def count_sig(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        rdr = csv.DictReader(f)
        cols = rdr.fieldnames or []
        adj = next((c for c in cols
                    if c.lower().replace("_", " ").replace("-", " ").strip()
                    in ("adjusted p value", "p adjusted", "padjust", "padj", "fdr")),
                   None)
        rows = list(rdr)
    if adj is None:
        raise SystemExit("no adjusted p-value column in %s (cols=%s)" % (path, cols))
    return len(rows), sum(1 for r in rows if float(r[adj]) < 0.05)


n_kegg, s_kegg = count_sig(R("results", "enrichment", "kegg_results_statistical.csv"))
n_go, s_go = count_sig(R("results", "enrichment", "go_bp_results_statistical.csv"))
n_81, s_81 = count_sig(R("results", "enrichment", "control_81", "kegg_81gene_full.csv"))
n_19, s_19 = count_sig(R("results", "enrichment", "control_81", "kegg_19gene_recheck.csv"))
check("KEGG significant terms = 111", s_kegg == 111, s_kegg)
check("GO-BP significant terms = 675", s_go == 675, s_go)
check("81-gene control = 139 of 235", (s_81, n_81) == (139, 235), (s_81, n_81))
check("19-gene recheck = 112 of 170", (s_19, n_19) == (112, 170), (s_19, n_19))
cp = plain(chead)
for v in ["111 significantly enriched pathways", "675 significantly enriched terms",
          "139 at p.adjust < 0.05, compared with 111 for the curated 19-gene set",
          "2.26", "19.28", "0.86", "4.14", "75.3", "66.6", "8.6",
          "\u22126.042"]:
    check("CBI body states %-34s" % v[:34], v in cp)

print()
print("=" * 78)
print("6. DOCX files match the HTML sources")
print("=" * 78)
DOCX = [
    ("CBI manuscript", R("CBI_submission", "manuscript", "CBI_manuscript.docx"),
     ["[9] ", "Supplementary Table S7",
      "Supplementary Figure S3"]),
    ("TAP manuscript", R("TAP_submission", "manuscript", "TAP_manuscript_final.docx"),
     ["Useini et al., 2024", "Supplementary Figure S3"]),
    ("CBI supplementary", R("CBI_submission", "supplementary", "CBI_Supplementary_Materials.docx"),
     ["Table S5.", "Table S8.", "Figure S3.", "Data Availability"]),
    ("TAP supplementary", R("TAP_submission", "supplementary", "TAP_Supplementary_Materials.docx"),
     ["Table S5.", "Table S8.", "Figure S3.", "Data Availability"]),
]
for lbl, p, needles in DOCX:
    check("%s DOCX exists" % lbl, os.path.isfile(p))
    t = docx_text(p)
    for nd in needles:
        check("%s DOCX contains %-30s" % (lbl, nd), nd in t)

cbi_docx = docx_text(R("CBI_submission", "manuscript", "CBI_manuscript.docx"))
drefs = [x.strip() for x in cbi_docx.split("\n") if re.match(r"^\[\d+\] ", x.strip())]
check("CBI DOCX reference entries = 34", len(drefs) == 34, len(drefs))
dorder = []
for m in re.finditer(r"\[([0-9, ]+)\]", cbi_docx.split("\n[1] ")[0]):
    for n in m.group(1).split(","):
        n = int(n.strip())
        if n not in dorder:
            dorder.append(n)
check("CBI DOCX citations ascending 1..34", dorder == list(range(1, 35)))

tmp_docx = docx_text(R("TAP_submission", "manuscript", "TAP_manuscript_final.docx"))
dsur = [x.split(",")[0] for x in
        [l.strip() for l in tmp_docx.split("\n") if "doi:" in l and re.search(r"\.\s+\d{4}[;.]", l)]]
check("TAP DOCX references alphabetical",
      dsur == sorted(dsur, key=sortkey), "%s ... %s" % (dsur[0], dsur[-1]))
supp_docx = docx_text(R("CBI_submission", "supplementary", "CBI_Supplementary_Materials.docx"))
last_head = [l.strip() for l in supp_docx.split("\n")
             if re.match(r"^(Table S\d|Figure S\d|Data Availability)", l.strip())][-1]
check("supplementary DOCX ends with Data Availability",
      last_head.startswith("Data Availability"), last_head)

print()
print("=" * 78)
print("7. Archives are current")
print("=" * 78)
total = 0
stale = 0
for z in sorted(f for f in os.listdir(BASE) if f.startswith("TAP_") and f.endswith(".zip")):
    zf = zipfile.ZipFile(os.path.join(BASE, z))
    names = [i.filename for i in zf.infolist() if not i.is_dir()]
    bad = 0
    for n in names:
        src = os.path.join(BASE, n.replace("/", os.sep))
        if not os.path.isfile(src):
            bad += 1
        elif hashlib.sha256(zf.read(n)).hexdigest() != sha(src):
            bad += 1
    total += len(names)
    stale += bad
    check("%-34s %3d entries, %d stale" % (z, len(names), bad), bad == 0)
check("all archive entries current", stale == 0, "%d/%d stale" % (stale, total))

print()
print("=" * 78)
print("7b. Highlights")
print("=" * 78)
_hl = [l[2:].strip() for l in
       rd(R("CBI_submission", "CBI_Highlights.md")).splitlines()
       if l.startswith("- ")]
check("5 highlight bullets", len(_hl) == 5, len(_hl))
check("every bullet <= 85 characters", all(len(h) <= 85 for h in _hl),
      str([len(h) for h in _hl]))
check("highlight 2 states the 8 + 11 split",
      any("8 intersection" in h and "11 literature" in h for h in _hl))
check("highlight 2 no longer implies all 19 come from the 81",
      not any("curated 81 co-reported genes to 19" in h for h in _hl))
_zd = zipfile.ZipFile(R("CBI_submission", "CBI_Highlights.docx"))
_x = re.sub(r"<[^>]+>", "", re.sub(r"</w:p>", "\n",
                                   _zd.read("word/document.xml").decode("utf-8")))
_xl = [l.strip() for l in _x.split("\n") if l.strip()][1:]
check("docx bullets match the markdown", _xl == _hl)

print()
print("=" * 78)
print("8. TAP_09 mirrors the current supplementary tables")
print("=" * 78)
zf = zipfile.ZipFile(R("TAP_09_manuscript_supplemental.zip"))
t9 = [i.filename for i in zf.infolist() if not i.is_dir()]
base9 = [os.path.basename(x) for x in t9]
check("TAP_09 holds 28 files", len(t9) == 28, len(t9))
check("TAP_09 ships an index README", "README.md" in base9)
LEGACY_TOKENS = ("_Full_VS_Results", "_Full_KEGG", "_Full_GO_BP", "_DisGeNET",
                 "_Docking_Parameters", "_MMPBSA_Results", "_Merged_Transcriptomic",
                 "_GEO_Dataset_Metadata", "_Fibrosis_Stratified",
                 "_Transcriptomic_Validation_")
legacy = [b for b in base9 if any(t in b for t in LEGACY_TOKENS)]
check("no legacy July table names", not legacy, str(legacy[:4]))
for want, rows in (("Table_S1A_curated_genes_19.csv", 19),
                   ("Table_S1B_excluded_step1_36.csv", 36),
                   ("Table_S1C_excluded_step2_1.csv", 1),
                   ("Table_S1D_excluded_step3_36.csv", 36),
                   ("Table_S2_literature_support_11_genes.csv", 11),
                   ("Table_S3_GSE130970_differential_expression_19_genes.csv", 19),
                   ("Table_S4_KEGG_19gene_full_170.csv", 170),
                   ("Table_S5_KEGG_81gene_control_top15.csv", 15),
                   ("Table_S6_GO_BP_19gene_significant_675.csv", 675),
                   ("Table_S7A_MD_structural_stability.csv", 14),
                   ("Table_S7B_MD_RMSF_by_pocket_region.csv", 6),
                   ("Table_S8_virtual_screening_28_analogs.csv", 28),
                   ("Table_S9_GSE135251_differential_expression_19_genes.csv", 19),
                   ("Table_S10_cross_dataset_concordance_19_genes.csv", 19)):
    arc = "manuscript/supplemental/" + want
    if arc not in t9:
        check("TAP_09 contains %s" % want, False, "missing")
        continue
    txt = zf.read(arc).decode("utf-8-sig")
    n = len([l for l in txt.splitlines() if l.strip()]) - 1
    check("TAP_09 %-52s %2d data rows" % (want, n), n == rows, n)

# curation arithmetic must hold in the supplementary
sp = plain(rd(R("CBI_submission", "supplementary", "supplementary_materials.html")))
check("S1D heading says n = 36", "Criteria a-d (n = 36)" in sp)
check("'25 excluded' is gone", "25 excluded" not in sp)
check("'62 excluded' is gone", "62 excluded" not in sp)
check("summary states 73 excluded", "73 of the 81" in sp)
check("S1A heading names the 8 + 11 split", "8 retained from the intersection" in sp)
check("11 literature-added rows are labelled", sp.count("Retained (literature)") == 11)
check("Table S7C is the contact-occupancy table", "Table S7C. Per-residue BPA Contact Occupancy" in sp)
check("no MM-PBSA in the supplement", "MM-PBSA" not in sp)
check("no fabricated -6.79 kcal/mol value", "6.79" not in sp)
check("ACPYPE version recorded", "ACPYPE v. 2023.10.27" in sp)
check("Supplementary Figure S4 present", "Figure S4." in sp)
check("Supplementary Figure S5 present", "Figure S5." in sp)
check("Table S7A/B/C all present",
      all(k in sp for k in ("Table S7A.", "Table S7B.", "Table S7C.")))

print()
print("=" * 78)
if FAILS:
    print("FAILED CHECKS: %d" % len(FAILS))
    for f in FAILS:
        print("   -", f)
    sys.exit(1)
print("ALL CHECKS PASSED")
