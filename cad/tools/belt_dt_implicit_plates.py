"""Pulsar belt drivetrain V0.3 - implicit (field-driven) lightening of the 6 mm birch pod plates.

Implicit modelling: the plate is not drawn hole by hole. A scalar field F(u, v) is defined over the plate
(u = robot Y, v = robot Z, mm) and the material is the region F <= 0:

    lattice  L = |g| / |grad g| - t(u, v)      2D gyroid slice g, wall half-thickness t graded by load distance
    keep-out K = signed distance to the solid zones (edge band, bearing/motor/spacer/bracket bosses, centre rib)
    F        = smooth_min(L, K, k)              rounded (filleted) blend, like the implicit tools in the article

The holes are the iso-contour F = 0 (marching squares), then filtered (min area, min web check).
Outputs:
    export/belt_dt/implicit_plates.json   hole outlines for the FeatureScript (resampled ~2 mm, spline points)
    export/belt_dt/dxf/*.dxf              1:1 laser/CNC cut files (R12, mm): inner plate, outer plate, electronics deck
    export/belt_dt/implicit_plates.png    preview with min-web report
The plate layout numbers below must match cad/featurescript/pulsar_belt_drivetrain.fs.
"""
import json
import math
import os
import sys

import numpy as np
from scipy import ndimage
import contourpy
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "export", "belt_dt")
os.makedirs(os.path.join(OUT, "dxf"), exist_ok=True)

# ---- layout (mm), keep in sync with the FeatureScript ----
PL_Y, PL_Z0, PL_Z1 = 222.0, 16.0, 104.0
AXLE_Z, WY, MY = 52.0, 160.0, 87.5            # MY: 265 mm belt (3412-0009-0265), 24T-24T -> C = 72.5
SPACERS = [(0, 32), (0, 88), (112, 97), (-112, 97), (212, 22), (-212, 22), (212, 96), (-212, 96)]
BRACKET_Z, BRACKET_DY = 92.0, 16.0          # channel bracket M4 holes on the inner plate: (+-MY +- 16, 92)

# ---- field parameters ----
GRID = 0.25            # mm
PERIOD = 36.0          # gyroid cell size, mm
PHASE = 0.65           # gyroid slice position (radians)
T0, T1, LAM = 2.6, 2.4, 28.0   # wall half-thickness: t = T0 + T1 * exp(-d_load / LAM)  -> webs 5.2 .. 10 mm
EDGE = 7.0             # solid edge band
RIB = 3.0              # half-width of the solid centre rib (u = 0)
BLEND = 2.5            # smooth-min radius (fillets)
MIN_HOLE_AREA = 30.0   # mm^2, smaller openings are left solid


def bosses(inner):
    """(u, v, keep radius) solid zones; holes are cut later by the CAD feature itself."""
    b = [(s * WY, AXLE_Z, 16.0) for s in (1, -1)]                   # 1611 bearing, flange OD 16
    b += [(u, v, 7.5) for u, v in SPACERS]                           # spacer M3 + spacer OD 10
    if inner:
        b += [(s * MY, AXLE_Z, 25.0) for s in (1, -1)]               # motor: 16 mm square slots +-2 mm, 1504 spacer OD 32
        b += [(s * MY + d, BRACKET_Z, 7.0) for s in (1, -1) for d in (-BRACKET_DY, BRACKET_DY)]
    return b


def load_points(inner):
    pts = [(s * WY, AXLE_Z) for s in (1, -1)]
    if inner:
        pts += [(s * MY, AXLE_Z) for s in (1, -1)]
    return pts


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def field(inner):
    u = np.arange(-PL_Y, PL_Y + GRID / 2, GRID)
    v = np.arange(PL_Z0, PL_Z1 + GRID / 2, GRID)
    U, V = np.meshgrid(u, v)
    a = 2 * math.pi / PERIOD
    Um = np.abs(U)                                                 # front/back mirror symmetry
    g = np.sin(a * Um) * np.cos(a * V) + np.sin(a * V) * math.cos(PHASE) + math.sin(PHASE) * np.cos(a * Um)
    gy, gx = np.gradient(g, GRID, GRID)
    dist = np.abs(g) / np.maximum(np.hypot(gx, gy), 1e-6)          # ~ distance to the gyroid mid-line
    dload = np.full(U.shape, 1e9)
    for pu, pv in load_points(inner):
        dload = np.minimum(dload, np.hypot(U - pu, V - pv))
    lattice = dist - (T0 + T1 * np.exp(-dload / LAM))
    d_edge = np.minimum.reduce([U + PL_Y, PL_Y - U, V - PL_Z0, PL_Z1 - V])
    keep = d_edge - EDGE
    keep = np.minimum(keep, np.abs(U) - RIB)
    for bu, bv, r in bosses(inner):
        keep = np.minimum(keep, np.hypot(U - bu, V - bv) - r)
    F = smin(lattice, keep, BLEND)
    # light Gaussian smoothing of the field (sigma 1 mm) removes marching-squares noise near gyroid saddle points
    F = ndimage.gaussian_filter(F, sigma=1.0 / GRID)
    return u, v, F


def poly_area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))


def resample(p, step):
    k = 9                                                          # periodic moving average (~2 mm) before resampling
    pp = np.vstack([p[-k:], p, p[:k]])
    ker = np.ones(2 * k + 1) / (2 * k + 1)
    p = np.column_stack([np.convolve(pp[:, 0], ker, "valid"), np.convolve(pp[:, 1], ker, "valid")])
    p = np.vstack([p, p[:1]])
    seg = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(8, int(round(s[-1] / step)))
    t = np.linspace(0, s[-1], n, endpoint=False)
    return np.column_stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])])


def holes(inner):
    u, v, F = field(inner)
    lines = contourpy.contour_generator(u, v, F).lines(0.0)
    out = []
    for ln in lines:
        p = np.asarray(ln)
        if np.hypot(*(p[0] - p[-1])) > 1e-6:
            continue                                               # open line = touches border (cannot happen with the edge band)
        p = p[:-1]
        if poly_area(p) < MIN_HOLE_AREA:
            continue
        out.append(p)
    # material mask with the kept holes -> min web check (2 x distance to nearest hole along the medial ridge)
    solid = F <= 0
    for ln in lines:
        p = np.asarray(ln)
        if np.hypot(*(p[0] - p[-1])) <= 1e-6 and poly_area(p[:-1]) < MIN_HOLE_AREA:
            iu = ((p[:, 0] + PL_Y) / GRID).astype(int)
            iv = ((p[:, 1] - PL_Z0) / GRID).astype(int)
            solid[max(iv.min() - 2, 0):iv.max() + 3, max(iu.min() - 2, 0):iu.max() + 3] = True
    edt = ndimage.distance_transform_edt(solid) * GRID
    ridge = (edt == ndimage.maximum_filter(edt, size=5)) & solid & (edt > 0.5)
    web = 2 * edt[ridge].min()
    area_solid = solid.sum() * GRID * GRID
    return out, web, area_solid, (u, v, solid)


def dxf(path, outline, hole_list, circles):
    """R12 ASCII DXF, mm. outline: list of (u,v) closed; hole_list: arrays; circles: (u,v,r)."""
    L = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]

    def pline(pts, layer):
        L.extend(["0", "POLYLINE", "8", layer, "66", "1", "70", "1"])
        for x, y in pts:
            L.extend(["0", "VERTEX", "8", layer, "10", f"{x:.3f}", "20", f"{y:.3f}"])
        L.extend(["0", "SEQEND"])

    pline(outline, "CUT_OUTER")
    for h in hole_list:
        pline(h, "CUT_INNER")
    for x, y, r in circles:
        L.extend(["0", "CIRCLE", "8", "CUT_INNER", "10", f"{x:.3f}", "20", f"{y:.3f}", "40", f"{r:.3f}"])
    L.extend(["0", "ENDSEC", "0", "EOF"])
    with open(path, "w") as f:
        f.write("\n".join(L) + "\n")


def slot(cu, cv, r, half):
    """stadium (slot) outline along u, centre (cu,cv), radius r, straight half-length half."""
    pts = []
    for k in range(13):
        a = -math.pi / 2 + math.pi * k / 12
        pts.append((cu + half + r * math.cos(a), cv + r * math.sin(a)))
    for k in range(13):
        a = math.pi / 2 + math.pi * k / 12
        pts.append((cu - half + r * math.cos(a), cv + r * math.sin(a)))
    return np.array(pts)


def plate_cutouts(inner):
    """the functional holes (same as the FeatureScript plate())."""
    circ = [(s * WY, AXLE_Z, 7.0) for s in (1, -1)] + [(u, v, 1.7) for u, v in SPACERS]
    slots = []
    if inner:
        for s in (1, -1):
            slots.append(slot(s * MY, AXLE_Z, 7.0, 2.0))
            for du, dv in ((8, 8), (8, -8), (-8, 8), (-8, -8)):
                slots.append(slot(s * MY + du, AXLE_Z + dv, 2.15, 2.0))
            circ += [(s * MY + d, BRACKET_Z, 2.15) for d in (-BRACKET_DY, BRACKET_DY)]
    return circ, slots


# ---- electronics deck (6 mm birch on top of the two U-channels) ----
DECK_X = 110.0                     # deck spans X -110..110 (brackets sit outboard of it)
DECK_Y = 110.0                     # covers both channels (|Y| 63.5 .. 111.5)
DECK_SCREWS = [(sx * x, sy * (MY + 16.0)) for sx in (1, -1) for sy in (1, -1) for x in (20.0, 92.0)]   # M4 into the channel web holes
# hub strap slots (hook-and-loop straps REV-41-1373) 25 x 4 mm, two per hub side
HUBS = [(-56.5, 0.0), (56.5, 0.0)]  # hub centres (X, Y); hub footprint 103 x 143 (X x Y)
WIRE_HOLE = (0.0, 0.0, 30.0, 12.0)  # centre x, y, half-length (Y), radius: motor wire pass-through


def deck_geometry():
    outline = [(-DECK_X, -DECK_Y), (DECK_X, -DECK_Y), (DECK_X, DECK_Y), (-DECK_X, DECK_Y)]
    circles = [(x, y, 2.15) for x, y in DECK_SCREWS]
    slots = []
    for hx, hy in HUBS:
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = hx + sx * 30.0, hy + sy * 77.0
                pts = [(cx - 12.5, cy - 2), (cx + 12.5, cy - 2), (cx + 12.5, cy + 2), (cx - 12.5, cy + 2)]
                slots.append(np.array(pts))
    wx, wy, hl, r = WIRE_HOLE
    w = slot(wy, wx, r, hl)            # along Y
    slots.append(np.column_stack([w[:, 1], w[:, 0]]))
    return outline, circles, slots


def main():
    res = {"params": {"PERIOD": PERIOD, "PHASE": PHASE, "T0": T0, "T1": T1, "LAM": LAM, "EDGE": EDGE,
                      "RIB": RIB, "BLEND": BLEND, "GRID": GRID}}
    fig, axs = plt.subplots(3, 1, figsize=(13, 9.5))
    rect = [(-PL_Y, PL_Z0), (PL_Y, PL_Z0), (PL_Y, PL_Z1), (-PL_Y, PL_Z1)]
    for ax, inner in zip(axs[:2], (True, False)):
        name = "inner" if inner else "outer"
        hl, web, area, (u, v, solid) = holes(inner)
        full = (2 * PL_Y) * (PL_Z1 - PL_Z0)
        circ, slots = plate_cutouts(inner)
        func_area = sum(math.pi * r * r for _, _, r in circ) + sum(poly_area(s) for s in slots)
        solid_area = full - sum(poly_area(h) for h in hl) - func_area
        res[name] = {"holes": [[[round(float(x), 2), round(float(y), 2)] for x, y in resample(h, 2.5)] for h in hl],
                     "n_holes": len(hl), "min_web_mm": round(float(web), 2),
                     "solid_area_mm2": round(solid_area, 1), "full_area_mm2": full,
                     "mass_g_birch_6mm": round(solid_area * 6 * 0.68e-3, 1),
                     "lightening_pct": round(100 * (1 - solid_area / full), 1)}
        dxf(os.path.join(OUT, "dxf", f"pod_plate_{name}_x2.dxf"), rect, hl + slots, circ)
        ax.imshow(solid, origin="lower", extent=(u[0], u[-1], v[0], v[-1]), cmap="copper_r", alpha=0.55)
        for h in hl:
            ax.plot(*np.vstack([h, h[:1]]).T, color="#1A5CE0", lw=0.8)
        for x, y, r in circ:
            ax.add_patch(plt.Circle((x, y), r, fill=False, color="k", lw=0.8))
        for s in slots:
            ax.plot(*np.vstack([s, s[:1]]).T, color="k", lw=0.8)
        r = res[name]
        ax.set_title(f"{name} pod plate (x2): {r['n_holes']} implicit cells, min web {r['min_web_mm']} mm, "
                     f"{r['lightening_pct']} % removed, {r['mass_g_birch_6mm']} g birch 6 mm", fontsize=10)
        ax.set_aspect("equal")
        ax.set_xlim(-PL_Y - 3, PL_Y + 3)
        ax.set_ylim(PL_Z0 - 3, PL_Z1 + 3)
    outline, circles, slots = deck_geometry()
    dxf(os.path.join(OUT, "dxf", "electronics_deck_x1.dxf"), outline, slots, circles)
    ax = axs[2]
    ax.plot(*np.array(outline + outline[:1]).T, "k", lw=1)
    for s in slots:
        ax.plot(*np.vstack([s, s[:1]]).T, color="k", lw=0.8)
    for x, y, r in circles:
        ax.add_patch(plt.Circle((x, y), r, fill=False, color="k", lw=0.8))
    for hx, hy in HUBS:
        ax.add_patch(plt.Rectangle((hx - 51.5, hy - 71.5), 103, 143, fill=False, ls="--", color="#1A5CE0"))
    ax.set_title("electronics deck (x1), seen from above: X right, Y front; dashed = Control Hub / Expansion Hub", fontsize=10)
    ax.set_aspect("equal")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "implicit_plates.png"), dpi=130)
    res["deck"] = {"x": DECK_X, "y": DECK_Y, "screws": DECK_SCREWS, "hubs": HUBS}
    with open(os.path.join(OUT, "implicit_plates.json"), "w") as f:
        json.dump(res, f)
    for k in ("inner", "outer"):
        print(k, {kk: vv for kk, vv in res[k].items() if kk != "holes"})


if __name__ == "__main__" and "--splice" not in sys.argv:
    main()


def splice_featurescript():
    """write the hole outlines into the FeatureScript data block (BEGIN/END IMPLICIT DATA)."""
    fs = os.path.join(ROOT, "cad", "featurescript", "pulsar_belt_drivetrain.fs")
    with open(os.path.join(OUT, "implicit_plates.json")) as f:
        res = json.load(f)

    def arr(holes):
        return "[\n" + ",\n".join("    [" + ", ".join(f"[{x:.1f}, {y:.1f}]" for x, y in h) + "]" for h in holes) + "\n]"

    block = ("// BEGIN IMPLICIT DATA\n"
             f"// generated by cad/tools/belt_dt_implicit_plates.py: period {PERIOD} mm, webs {2 * T0:.1f}..{2 * (T0 + T1):.1f} mm\n"
             f"const HOLES_INNER = {arr(res['inner']['holes'])};\n"
             f"const HOLES_OUTER = {arr(res['outer']['holes'])};\n"
             "// END IMPLICIT DATA")
    src = open(fs, encoding="utf-8").read()
    a = src.index("// BEGIN IMPLICIT DATA")
    b = src.index("// END IMPLICIT DATA") + len("// END IMPLICIT DATA")
    open(fs, "w", encoding="utf-8", newline="\n").write(src[:a] + block + src[b:])
    print("spliced", fs, len(src[:a] + block + src[b:]), "chars")


if __name__ == "__main__" and "--splice" in sys.argv:
    splice_featurescript()
