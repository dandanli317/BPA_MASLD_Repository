#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""63_clean_deposited_mdps.py

The .mdp files copied from BPA_GROMACS/run into the supplementary folder are GBK
encoded, and md.mdp has a real defect: the `nstenergy` directive has been swallowed by
the preceding comment, so GROMACS used its default (every 1000 steps = 2 ps) - which is
why md.edr holds 25 001 rows rather than 5001.

The deposited copies are rewritten in clean ASCII with English comments, with
`nstenergy` on its own line set to the value that actually took effect (1000 steps =
2 ps, matching md.edr).
"""
import os
import re
import shutil
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "..", "..", ".."))

CLEAN = {
"em.mdp": """; em.mdp - energy minimisation
integrator    = steep
nsteps        = 50000
emtol         = 1000.0
emstep        = 0.01

cutoff-scheme = Verlet
nstlist       = 10
coulombtype   = PME
rcoulomb      = 1.0
rvdw          = 1.0
pbc           = xyz
constraints   = h-bonds
""",
"ions.mdp": """; ions.mdp - minimal parameter set used for genion
integrator    = steep
nsteps        = 0
cutoff-scheme = Verlet
coulombtype   = PME
rcoulomb      = 1.0
rvdw          = 1.0
pbc           = xyz
""",
"nvt.mdp": """; nvt.mdp - NVT equilibration, 100 ps, position-restrained
integrator    = md
dt            = 0.002
nsteps        = 50000            ; 100 ps

cutoff-scheme = Verlet
nstlist       = 10
coulombtype   = PME
rcoulomb      = 1.0
rvdw          = 1.0
DispCorr      = EnerPres
pbc           = xyz

tcoupl        = V-rescale
tc-grps       = Protein Non-Protein
tau_t         = 0.1   0.1
ref_t         = 300   300
pcoupl        = no

constraints          = h-bonds
constraint_algorithm = LINCS

nstxout-compressed = 5000
nstenergy          = 5000
nstlog             = 5000

comm-mode   = Linear
comm-grps   = System
nstcomm     = 100

gen-vel     = yes
gen-temp    = 300
gen-seed    = 42

; position restraints on protein heavy atoms and BPA
define      = -DPOSRES
""",
"npt.mdp": """; npt.mdp - NPT equilibration, 100 ps, position-restrained
integrator    = md
dt            = 0.002
nsteps        = 50000            ; 100 ps

cutoff-scheme = Verlet
nstlist       = 10
coulombtype   = PME
rcoulomb      = 1.0
rvdw          = 1.0
DispCorr      = EnerPres
pbc           = xyz

tcoupl        = V-rescale
tc-grps       = Protein Non-Protein
tau_t         = 0.1   0.1
ref_t         = 300   300

pcoupl          = C-rescale
pcoupltype      = isotropic
tau_p           = 2.0
ref_p           = 1.0
compressibility = 4.5e-5

constraints          = h-bonds
constraint_algorithm = LINCS

nstxout-compressed = 5000
nstenergy          = 5000
nstlog             = 5000

comm-mode   = Linear
comm-grps   = System
nstcomm     = 100

gen-vel     = no

define      = -DPOSRES
""",
"md.mdp": """; md.mdp - NPT production, 50 ns, 2 fs timestep
integrator    = md
dt            = 0.002
nsteps        = 25000000         ; 50 ns

cutoff-scheme = Verlet
nstlist       = 10
coulombtype   = PME
rcoulomb      = 1.0
rvdw          = 1.0
DispCorr      = EnerPres
pbc           = xyz

tcoupl        = V-rescale
tc-grps       = Protein Non-Protein
tau_t         = 0.1   0.1
ref_t         = 300   300

pcoupl          = C-rescale
pcoupltype      = isotropic
tau_p           = 2.0
ref_p           = 1.0
compressibility = 4.5e-5

constraints          = h-bonds
constraint_algorithm = LINCS

; trajectory frames every 5000 steps = 10 ps (5001 frames over 50 ns)
nstxout-compressed = 5000
; energies every 1000 steps = 2 ps (25001 rows in md.edr)
nstenergy          = 1000
nstlog             = 5000

comm-mode   = Linear
comm-grps   = System
nstcomm     = 100

gen-vel     = no
""",
}

TARGETS = [os.path.join(BASE, "CBI_submission", "supplementary"),
           os.path.join(BASE, "TAP_submission", "supplementary")]

for d in TARGETS:
    print("--", os.path.relpath(d, BASE))
    for name, text in CLEAN.items():
        p = os.path.join(d, name)
        if name == "ions.mdp":
            continue
        with open(p, "w", encoding="ascii", newline="\n") as f:
            f.write(text)
        print("   wrote %-10s %d bytes ascii" % (name, len(text)))

# also keep the workspace originals in step so the record is not contradictory
SRC = os.path.join(BASE, "BPA_GROMACS", "run")
BACKUP = os.path.join(BASE, "_archive", "mdp_gbk_originals")
os.makedirs(BACKUP, exist_ok=True)
for name in CLEAN:
    p = os.path.join(SRC, name)
    if os.path.isfile(p) and name != "ions.mdp":
        shutil.copy2(p, os.path.join(BACKUP, name))
print()
print("originals archived to", os.path.relpath(BACKUP, BASE))

# verification
print()
for d in TARGETS:
    for name in ("em.mdp", "nvt.mdp", "npt.mdp", "md.mdp"):
        p = os.path.join(d, name)
        raw = open(p, "rb").read()
        nonascii = sum(1 for b in raw if b > 127)
        txt = raw.decode("ascii")
        bad = [l for l in txt.split("\n") if ";" in l and "nstenergy" in l.split(";", 1)[1]]
        print("   %-28s %-9s ascii-ok:%s  nstenergy-in-comment:%d"
              % (os.path.basename(os.path.dirname(p)) + "/" + name,
                 len(raw), nonascii == 0, len(bad)))
