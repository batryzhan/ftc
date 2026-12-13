"""V2.8: CNC DXF for the reinforced outer side plates F4-01 (L) and F4-02 (R) -> "Фанера FTC/Боковины_V2.8_ЧПУ".
Geometry comes from v2_design.py (same code as the robot CAD). 1:1 mm, lower-left corner of the bbox at (0,0).
Layers: CUT_OUTER (outline), CUT_INNER (holes, slots, pockets). Usage: python cad/tools/v2_outer_plates_v27.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2_design as d
from shapely.geometry import Polygon

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DST = os.path.join(ROOT, "Фанера FTC", "Боковины_V2.8_ЧПУ")
os.makedirs(DST, exist_ok=True)


def dxf(outer, inner):
    L = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for layer, loops in (("CUT_OUTER", [outer]), ("CUT_INNER", inner)):
        for lp in loops:
            L += ["0", "POLYLINE", "8", layer, "66", "1", "70", "1"]
            for x, y in lp:
                L += ["0", "VERTEX", "8", layer, "10", "%.3f" % x, "20", "%.3f" % y]
            L += ["0", "SEQEND"]
    return "\n".join(L + ["0", "ENDSEC", "0", "EOF"]) + "\n"


import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as P
fig, axes = plt.subplots(2, 1, figsize=(12, 14))
for ax, (side, code) in zip(axes, (("L", "F4-01"), ("R", "F4-02"))):
    p = [x for x in d.PLATES if x["name"].startswith("Outer side plate " + side)][0]
    out = [tuple(q[:2]) for q in p["outline"]]
    mx = min(q[0] for q in out); my = min(q[1] for q in out)
    sh = lambda lp: [(q[0] - mx, q[1] - my) for q in lp]
    out = sh(out); holes = [sh([tuple(q[:2]) for q in h]) for h in p["holes"]]
    fn = "%s_Bokovina_naruzhnaya_%s_V2.8_4mm.dxf" % (code, side)
    open(os.path.join(DST, fn), "w").write(dxf(out, holes))
    w = max(q[0] for q in out); h_ = max(q[1] for q in out)
    mw = Polygon(out).exterior.distance(Polygon(max(holes, key=lambda h: Polygon(h).area)))
    print(fn, "%.1f x %.1f mm, holes %d" % (w, h_, len(holes)))
    ax.add_patch(P(out, fc="#3A3F47", ec="k"))
    for h in holes: ax.add_patch(P(h, fc="w", ec="r", lw=.5))
    ax.set_xlim(-5, w + 5); ax.set_ylim(-5, h_ + 5); ax.set_aspect("equal"); ax.set_title("%s  %s  %.1f x %.1f mm" % (code, fn, w, h_))
# glued doubler strip (same outline for L and R: cut 2 pieces)
pd = [x for x in d.PLATES if x["name"].startswith("Outer plate doubler L")][0]
out = [tuple(q[:2]) for q in pd["outline"]]
mx = min(q[0] for q in out); my = min(q[1] for q in out)
out = [(q[0] - mx, q[1] - my) for q in out]
fn = "F4-01D_Nakladka_usileniya_x2_V2.8_4mm.dxf"
open(os.path.join(DST, fn), "w").write(dxf(out, []))
print(fn, "%.1f x %.1f mm" % (max(q[0] for q in out), max(q[1] for q in out)))
fig2, ax2 = plt.subplots(figsize=(10, 2.5))
ax2.add_patch(P(out, fc="#3A3F47", ec="k")); ax2.set_xlim(-5, 270); ax2.set_ylim(-5, 40); ax2.set_aspect("equal"); ax2.set_title("F4-01D doubler x2 (cut 2 pieces)")
fig2.savefig(os.path.join(DST, "preview_nakladka.png"), dpi=70)
fig.savefig(os.path.join(DST, "preview.png"), dpi=60)
