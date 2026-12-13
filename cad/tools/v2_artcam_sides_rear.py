# -*- coding: utf-8 -*-
"""V2.8: ONE ArtCAM-ready DXF with F4-01 (L), F4-02 (R) and F4-09 (rear frame) laid out on a 1500 x 750 mm sheet.
Side plates: new V2.8 DXF (v2_outer_plates_v28.py) with the same dog-bone reliefs as v2_artcam.py; F4-09: the existing
ArtCAM file. Layers CUT_INNER (cut first) / CUT_OUTER, circles as CIRCLE, nothing else in the file.
Usage: python cad/tools/v2_artcam_sides_rear.py
"""
import os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from v2_artcam import convert, write_r12
from v2_artcam_all import parse
from shapely.geometry import Polygon

ROOT = os.path.dirname(os.path.dirname(HERE))
SIDES = os.path.join(ROOT, "Фанера FTC", "Боковины_V2.8_ЧПУ")
OUT = os.path.join(SIDES, "ONE_FILE_F4-01_F4-02_F4-09_V2.8_ArtCAM.dxf")
REAR = os.path.join(ROOT, "Фанера FTC", "ArtCAM_2018", "4mm", "PARTS", "F4-09.dxf")
SHEET = (1500.0, 750.0)
GAP = 20.0

parts = []   # (name, circles, polys)
for code, fn in (("F4-01", "F4-01_Bokovina_naruzhnaya_L_V2.8_4mm.dxf"), ("F4-02", "F4-02_Bokovina_naruzhnaya_R_V2.8_4mm.dxf")):
    c, p, rel = convert(os.path.join(SIDES, fn))
    print(code, "circles %d contours %d reliefs %d" % (len(c), len(p), len(rel)))
    parts.append((code, c, p))
c, p = parse(REAR)
parts.append(("F4-09", [(x, y, r * 2) for _, x, y, r in c], [(l, pts) for l, pts in p]))

def bbox(c, p):
    xs = [x for _, q in p for x, _ in q]; ys = [y for _, q in p for _, y in q]
    return min(xs), min(ys), max(xs), max(ys)

# layout: row 1 = F4-01 + F4-02 side by side, row 2 = F4-09; everything inside the sheet with a margin
circles, polys, placed = [], [], []
x_cur, y_row, row_h = GAP, GAP, 0.0
for k, (name, c, p) in enumerate(parts):
    x0, y0, x1, y1 = bbox(c, p); w, h = x1 - x0, y1 - y0
    if name == "F4-09":
        x_cur, y_row, row_h = GAP, y_row + row_h + GAP, 0.0
    dx, dy = x_cur - x0, y_row - y0
    circles += [(x + dx, y + dy, d) for x, y, d in c]
    polys += [(l, [(x + dx, y + dy) for x, y in q]) for l, q in p]
    placed.append((name, x_cur, y_row, x_cur + w, y_row + h))
    x_cur += w + GAP; row_h = max(row_h, h)
polys.sort(key=lambda t: t[0] != "CUT_INNER")
write_r12(OUT, circles, polys)

# read back + checks
c2, p2 = parse(OUT)
assert len(c2) == len(circles) and len(p2) == len(polys)
sheet = Polygon([(0, 0), (SHEET[0], 0), (SHEET[0], SHEET[1]), (0, SHEET[1])])
outs = [Polygon(q) for l, q in p2 if l == "CUT_OUTER"]
assert len(outs) == 3 and all(sheet.contains(o) for o in outs)
gap = min(a.distance(b) for i, a in enumerate(outs) for b in outs[i + 1:])
for l, q in p2:
    if l == "CUT_INNER":
        assert any(o.contains(Polygon(q)) for o in outs), "hole outside a part"
print("OK: %d circles, %d contours, parts %s, min gap %.1f mm, extents %.0f x %.0f" % (
    len(c2), len(p2), [(n, round(x1 - x0), round(y1 - y0)) for n, x0, y0, x1, y1 in placed], gap,
    max(x1 for *_, x1, _ in placed), max(y1 for *_, y1 in placed)))

fig, ax = plt.subplots(figsize=(13, 7))
ax.add_patch(plt.Rectangle((0, 0), *SHEET, fill=False, ls="--", ec="#999"))
for l, q in p2:
    xs, ys = zip(*(q + [q[0]])); ax.plot(xs, ys, color="#d33" if l == "CUT_INNER" else "#2a5bd7", lw=.7)
for _, x, y, r in c2:
    ax.add_patch(plt.Circle((x, y), r, fill=False, ec="#d33", lw=.7))
for n, x0, y0, x1, y1 in placed:
    ax.text(x0, y1 + 6, n, fontsize=11)
ax.set_xlim(-10, 1000); ax.set_ylim(-10, 560); ax.set_aspect("equal"); ax.grid(alpha=.2)
ax.set_title("ONE_FILE F4-01 + F4-02 + F4-09 (mm). Sheet 1500x750 shown dashed")
fig.savefig(os.path.join(SIDES, "ONE_FILE_preview.png"), dpi=70)
