"""Regenerate ONLY Figure 1 and prove the two legend keys are placed identically.

Why this script exists
----------------------
``01_fix_figures_1_2.py`` is the authoritative generator for Figures 1 and 2,
but it now lives in ``CBI_submission/scripts/figure_audit/``.  Its module-level
``BASE`` is ``os.path.dirname(__file__)``, which was the workspace root when the
script was written, so running it from the archive folder would silently write
into ``figure_audit/CBI_submission/figures`` instead of the real submission
folders.  This runner re-points ``BASE`` / ``TARGET_DIRS`` at the workspace root
and then calls ``generate_figure1()`` only -- Figure 2 is deliberately NOT
regenerated, because its spring layout can differ between matplotlib/networkx
builds and the delivered Figure 2 must stay byte-stable.

The legend problem being fixed
------------------------------
Pathway-1 background patch: ``FancyBboxPatch((0.3, 0.5), 6.2, 11.5, pad=0.2)``
    -> x from 0.1 to 6.7 (blue)
Pathway-2 background patch: ``FancyBboxPatch((7.5, 0.5), 6.2, 11.5, pad=0.2)``
    -> x from 7.3 to 13.9 (yellow)

Two successive defects:

1. The dashed key ran from x = 6.5 to 7.5, i.e. across the 6.7-7.3 gap and
   mostly over the blue Pathway-1 panel, so a "computationally inferred"
   (Pathway 2) key appeared to belong to Pathway 1.
2. After it was pushed into the yellow panel the two keys still did not line up
   the way a reader expects: the solid key was indented ~1.4 units from the blue
   panel's left edge, while the dashed key sat ~0.3 units from the yellow panel's
   left edge, so one looked indented and the other looked jammed against its
   border.  Both keys are now built by a single routine from identical numbers
   (sample length 1.0, sample-to-label gap 0.2, fontsize 7.5, same y) and each
   key is horizontally centred inside its own panel, so the two are placed
   identically relative to their panels.
"""

import importlib.util
import os
import sys

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt


HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

SRC = os.path.join(HERE, '01_fix_figures_1_2.py')

# Pathway background extents, mirrored from the generator.
PATH1_X = (0.1, 6.7)
PATH2_X = (7.3, 13.9)

TOL = 0.01


def load_generator():
    spec = importlib.util.spec_from_file_location('fig01_generator', SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    # Re-point the archive-located module at the real workspace root.
    mod.BASE = ROOT
    mod.STRING_DIR = os.path.join(ROOT, 'results', 'string')
    mod.TARGET_DIRS = [
        os.path.join(ROOT, 'CBI_submission', 'figures'),
        os.path.join(ROOT, 'TAP_submission', 'figures'),
    ]
    return mod


def check_geometry(geom):
    """Assert both keys are built identically and centred in their own panel."""
    errs = []
    solid, dashed = geom['solid'], geom['dashed']

    for name, key, panel in (('solid', solid, PATH1_X), ('dashed', dashed, PATH2_X)):
        left = key['sample'][0] - panel[0]
        right = panel[1] - key['end']
        print('%-6s panel %-12s sample %.3f-%.3f  label %.3f-%.3f  y=%.2f  '
              'margins L=%.3f R=%.3f'
              % (name, panel, key['sample'][0], key['sample'][1],
                 key['label_x'], key['end'], key['y'], left, right))
        if left <= 0 or right <= 0:
            errs.append('%s key leaves its panel (L=%.2f R=%.2f)' % (name, left, right))
        if abs(left - right) > TOL:
            errs.append('%s key is not centred in its panel (L=%.2f R=%.2f)'
                        % (name, left, right))

    # Identical intra-key geometry: same sample length, same gap, same baseline.
    len_s = solid['sample'][1] - solid['sample'][0]
    len_d = dashed['sample'][1] - dashed['sample'][0]
    gap_s = solid['label_x'] - solid['sample'][1]
    gap_d = dashed['label_x'] - dashed['sample'][1]
    print('sample length  solid %.3f  dashed %.3f' % (len_s, len_d))
    print('sample gap     solid %.3f  dashed %.3f' % (gap_s, gap_d))
    print('baseline y     solid %.2f  dashed %.2f' % (solid['y'], dashed['y']))
    if abs(len_s - len_d) > TOL:
        errs.append('sample lengths differ (%.3f vs %.3f)' % (len_s, len_d))
    if abs(gap_s - gap_d) > TOL:
        errs.append('sample-to-label gaps differ (%.3f vs %.3f)' % (gap_s, gap_d))
    if abs(solid['y'] - dashed['y']) > TOL:
        errs.append('baselines differ (%.2f vs %.2f)' % (solid['y'], dashed['y']))

    # Same placement relative to the panel: each key's centre is the panel centre.
    # (Equal *fractions* of left margin are NOT expected -- the two labels have
    # different widths, and centring each pair is what keeps them looking alike.)
    for name, key, panel in (('solid', solid, PATH1_X), ('dashed', dashed, PATH2_X)):
        key_centre = 0.5 * (key['sample'][0] + key['end'])
        panel_centre = 0.5 * (panel[0] + panel[1])
        print('%-6s key centre %.3f  panel centre %.3f' % (name, key_centre, panel_centre))
        if abs(key_centre - panel_centre) > TOL:
            errs.append('%s key is not centred on its panel centre (%.3f vs %.3f)'
                        % (name, key_centre, panel_centre))
    return errs


def main():
    if not os.path.isfile(SRC):
        sys.exit('missing generator: %s' % SRC)

    mod = load_generator()
    print('BASE       : %s' % mod.BASE)
    for d in mod.TARGET_DIRS:
        print('TARGET_DIR : %s' % d)

    mod.generate_figure1()

    errs = check_geometry(mod.LEGEND_GEOM)
    if errs:
        for e in errs:
            print('FAIL %s' % e)
        sys.exit('legend geometry check failed')

    # Both submission folders must receive byte-identical artwork.
    a = os.path.join(ROOT, 'CBI_submission', 'figures', 'Figure_1_Dual_Pathway_Model')
    b = os.path.join(ROOT, 'TAP_submission', 'figures', 'Figure_1_Dual_Pathway_Model')
    for ext in ('.png', '.tiff'):
        da = open(a + ext, 'rb').read()
        db = open(b + ext, 'rb').read()
        print('%-5s %8d bytes  identical=%s' % (ext, len(da), da == db))
        if da != db:
            sys.exit('CBI and TAP copies differ for %s' % ext)

    print('OK: both legend keys are built identically and centred in their panels.')


if __name__ == '__main__':
    main()
