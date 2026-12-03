"""1:1 mm DXF (R12 ASCII) cut files for every flat plywood / PC part of Pulsar V2, straight from design.json.

Each plate is written in its own sketch plane coordinates (the same 2D outline + holes that Onshape extrudes).
Layers: CUT_OUTER (outline), CUT_INNER (holes, pockets, slots). Also writes a preview sheet PNG.
Usage: python cad/tools/v2_make_dxf.py
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = json.load(open(os.path.join(ROOT, "export", "v2", "design.json")))
DST = os.path.join(ROOT, "export", "v2", "dxf")
os.makedirs(DST, exist_ok=True)


def dxf(loops_outer, loops_inner):
    L = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for layer, loops in (("CUT_OUTER", loops_outer), ("CUT_INNER", loops_inner)):
        for lp in loops:
            L += ["0", "POLYLINE", "8", layer, "66", "1", "70", "1"]
            for x, y in lp:
                L += ["0", "VERTEX", "8", layer, "10", "%.3f" % x, "20", "%.3f" % y]
            L += ["0", "SEQEND"]
    L += ["0", "ENDSEC", "0", "EOF"]
    return "\n".join(L) + "\n"


def flat(loop):
    """expand [x, y, mx, my] arc elements to polyline points (same 3-point arcs as in Onshape)"""
    out = []
    for i, q in enumerate(loop):
        if len(q) == 4:
            out += arc_pts(q[:2], q[2:], loop[(i + 1) % len(loop)][:2], 1.0)
        else:
            out.append((q[0], q[1]))
    return out


import math
import numpy as np
def arc_pts(a, m, b, seg_deg=1.0):
    a, m, b = map(np.array, (a, m, b))
    dd = 2 * (a[0] * (m[1] - b[1]) + m[0] * (b[1] - a[1]) + b[0] * (a[1] - m[1]))
    ux = ((a @ a) * (m[1] - b[1]) + (m @ m) * (b[1] - a[1]) + (b @ b) * (a[1] - m[1])) / dd
    uy = ((a @ a) * (b[0] - m[0]) + (m @ m) * (a[0] - b[0]) + (b @ b) * (m[0] - a[0])) / dd
    c = np.array([ux, uy]); r = np.linalg.norm(a - c)
    t0, tm, t1 = [math.atan2(p[1] - c[1], p[0] - c[0]) for p in (a, m, b)]
    nrm = lambda t: (t - t0) % (2 * math.pi)
    span = nrm(t1) if nrm(tm) < nrm(t1) else -((t0 - t1) % (2 * math.pi))
    n = max(2, int(abs(math.degrees(span)) / seg_deg))
    return [tuple(c + r * np.array([math.cos(t0 + span * i / n), math.sin(t0 + span * i / n)])) for i in range(n)]


seen = {}
parts = [p for p in d["data"]["plates"] if p["kind"] in ("plywood6", "plywood4", "plywood1.5") and "Bend wall" not in p["name"]
         and "Inner guide" not in p["name"] and "Hood liner" not in p["name"]]
for nm, b in d["report"]["blanks"].items():          # developed flat blanks of the bent 1.5 mm parts (slots as notches/holes)
    from shapely.geometry import box as _b
    sh = _b(0, 0, b["w"], b["h"])
    for x0_, y0_, x1_, y1_ in b["slots"]:
        sh = sh.difference(_b(x0_, y0_, x1_, y1_))
    if sh.geom_type != "Polygon":
        sh = max(sh.geoms, key=lambda g: g.area)
    parts.append(dict(name=nm + " - flat blank %.1f x %.0f" % (b["h"], b["w"]), outline=[[round(x, 2), round(y, 2)] for x, y in list(sh.exterior.coords)[:-1]],
                      holes=[[[round(x, 2), round(y, 2)] for x, y in list(i.coords)[:-1]] for i in sh.interiors]))
# hood liner: developed flat blank (bent into the hood on assembly)
L, Wd = d["report"]["hood"]["liner_blank"]
parts.append(dict(name="Hood liner (1.5 mm plywood) - flat blank %.1f x %.0f" % (L, Wd), outline=[[0, 0], [L, 0], [L, Wd], [0, Wd]], holes=[]))
for p in parts:
    p["outline"] = flat(p["outline"]); p["holes"] = [flat(h) for h in p["holes"]]
    # V2.2: every DXF is moved so the lower-left corner of the part bounding box is exactly (0, 0)
    mx = min(q[0] for q in p["outline"]); my = min(q[1] for q in p["outline"])
    p["outline"] = [(q[0] - mx, q[1] - my) for q in p["outline"]]
    p["holes"] = [[(q[0] - mx, q[1] - my) for q in h] for h in p["holes"]]
fig, axes = plt.subplots(4, 6, figsize=(30, 20))
axes = axes.flatten()
for i, p in enumerate(parts):
    base = re.sub(r"[^A-Za-z0-9]+", "_", p["name"]).strip("_")
    if base in seen:
        continue
    seen[base] = 1
    open(os.path.join(DST, base + ".dxf"), "w").write(dxf([p["outline"]], p["holes"]))
    if len(seen) <= len(axes):
        ax = axes[len(seen) - 1]
        xs, ys = zip(*(p["outline"] + p["outline"][:1]))
        ax.fill(xs, ys, color="#3A3F47")
        for h in p["holes"]:
            hx, hy = zip(*(h + h[:1]))
            ax.fill(hx, hy, color="white")
        ax.set_title(p["name"], fontsize=9)
        ax.set_aspect("equal"); ax.tick_params(labelsize=6)
for ax in axes[len(seen):]:
    ax.axis("off")
fig.suptitle("Pulsar V2 - flat cut parts (DXF 1:1 mm)", fontsize=16)
fig.tight_layout()
fig.savefig(os.path.join(DST, "preview.png"), dpi=70)
print(len(seen), "DXF files ->", DST)
