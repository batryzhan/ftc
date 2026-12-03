"""Longitudinal section X = x0 of Pulsar V2.1 straight from export/v2/design.json (exact plate outlines,
COTS envelopes), with the three POLLEN check balls and the hood compression dimensions.
Usage: python cad/tools/v2_section.py [x0] -> docs/v2-section-x0.png
"""
import json, math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle
from shapely.geometry import Polygon, LineString, box as sbox
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_check import loop_pts  # noqa: E402  (also builds the checker solids; harmless)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = json.load(open(os.path.join(ROOT, "export", "v2", "design.json")))
X0 = float(sys.argv[1]) if len(sys.argv) > 1 else 0.0
R = d["report"]; YT = 40.0; FLOOR = -52.0
COL = {"plywood6": "#3a3f47", "plywood4": "#555b64", "pc": "#9fc5e8", "petg": "#7b3fe4", "hardware": "#b0b3b8", "pvc": "#cc2222", "steel": "#b0b3b8"}
fig, ax = plt.subplots(figsize=(15, 13))


def add(poly, fc, ec="k", lw=0.4, alpha=1.0, z=2):
    geoms = poly.geoms if hasattr(poly, "geoms") else [poly]
    for g in geoms:
        if g.is_empty or g.area < 0.01:
            continue
        ax.add_patch(MPoly(np.array(g.exterior.coords), closed=True, fc=fc, ec=ec, lw=lw, alpha=alpha, zorder=z))
        for h in g.interiors:
            ax.add_patch(MPoly(np.array(h.coords), closed=True, fc="white", ec=ec, lw=lw, zorder=z + 0.1))


def plate_section(p):
    o, xd, yd = np.array(p["origin"], float), np.array(p["xDir"], float), np.array(p["yDir"], float)
    xd /= np.linalg.norm(xd); yd /= np.linalg.norm(yd); n = np.cross(xd, yd); t = p["t"]
    shell = Polygon(loop_pts(p["outline"])).buffer(0)
    if p["holes"]:
        shell = shell.difference(unary_union([Polygon(loop_pts(h)).buffer(0) for h in p["holes"]]))
    if abs(n[0]) > 0.99:                                   # YZ plate: whole outline if it spans X0
        lo, hi = sorted((o[0], o[0] + n[0] * t))
        if lo <= X0 <= hi:
            return shell                                   # plate coords = (Y, Z) since xDir=Y, yDir=Z
        return None
    # plane normal not along X: intersect outline with the line where world X = X0
    if abs(xd[0]) > 0.99:                                  # outline x-axis is world X
        cut = shell.intersection(LineString([((X0 - o[0]) / xd[0], -2000), ((X0 - o[0]) / xd[0], 2000)]))
        segs = []
        for g in (cut.geoms if hasattr(cut, "geoms") else [cut]):
            if g.is_empty or g.geom_type != "LineString":
                continue
            (a0, b0), (a1, b1) = g.coords[0], g.coords[-1]
            P0 = o + a0 * xd + b0 * yd; P1 = o + a1 * xd + b1 * yd
            quad = [P0, P1, P1 + n * t, P0 + n * t]
            segs.append(Polygon([(q[1], q[2]) for q in quad]).buffer(0))
        return unary_union(segs) if segs else None
    if abs(yd[0]) > 0.99:                                  # tilted ramp: outline y-axis is world -X
        bb = (X0 - o[0]) / yd[0]
        cut = shell.intersection(LineString([(-2000, bb), (2000, bb)]))
        segs = []
        for g in (cut.geoms if hasattr(cut, "geoms") else [cut]):
            if g.is_empty or g.geom_type != "LineString":
                continue
            (a0, _), (a1, _) = g.coords[0], g.coords[-1]
            P0 = o + a0 * xd + bb * yd; P1 = o + a1 * xd + bb * yd
            quad = [P0, P1, P1 + n * t, P0 + n * t]
            segs.append(Polygon([(q[1], q[2]) for q in quad]).buffer(0))
        return unary_union(segs) if segs else None
    return None


for p in d["data"]["plates"]:
    s = plate_section(p)
    if s is not None and not s.is_empty:
        add(s, COL.get(p["kind"], "#888"), z=3 if p["kind"] != "plywood6" else 2)
for c in d["data"]["cyls"]:
    p0, p1 = np.array(c["p0"]), np.array(c["p1"])
    if abs(p0[1] - p1[1]) < 1e-6 and abs(p0[2] - p1[2]) < 1e-6 and min(p0[0], p1[0]) <= X0 <= max(p0[0], p1[0]):
        ax.add_patch(Circle((p0[1], p0[2]), c["r"], fc="#b0b3b8", ec="k", lw=0.4, zorder=4))
for b in d["data"]["blocks"]:
    if b["lo"][0] <= X0 <= b["hi"][0]:
        ax.add_patch(Rectangle((b["lo"][1], b["lo"][2]), b["hi"][1] - b["lo"][1], b["hi"][2] - b["lo"][2], fc=COL["petg"], ec="k", lw=0.4, zorder=3))
# round COTS cut by X0 (flywheel, Geckos, gears) - envelopes
for c in d["cots"]:
    for e in c["env"]:
        if e["type"] != "cyl":
            continue
        p0, p1 = np.array(e["p0"]), np.array(e["p1"])
        if abs(p0[1] - p1[1]) < 1e-6 and abs(p0[2] - p1[2]) < 1e-6 and min(p0[0], p1[0]) <= X0 <= max(p0[0], p1[0]):
            fc = "#202124" if c["kind"] in ("fly", "gecko") else "#8a8f96"
            ax.add_patch(Circle((p0[1], p0[2]), e["r"], fc=fc, ec="#ff9a00" if c["kind"] == "fly" else "k", lw=0.8 if c["kind"] == "fly" else 0.4, zorder=4, alpha=0.95))
# hex shafts on X axis
for h in d["data"]["hexs"]:
    if h["axis"] == "X" and min(h["a0"], h["a1"]) <= X0 <= max(h["a0"], h["a1"]):
        ax.add_patch(Circle((h["c"][1], h["c"][2]), 2.9, fc="#d9d9d9", ec="k", lw=0.3, zorder=5))
# POLLEN check balls
for i, tb in enumerate(d["data"]["testballs"]):
    c = tb["c"]
    ax.add_patch(Circle((c[1], c[2]), tb["r"], fc=(1.0, 0.86, 0.05, 0.55), ec="#b38f00", lw=1.2, zorder=6))
    ax.annotate("POLLEN Ø71 #%d" % (i + 1), (c[1], c[2]), xytext=(c[1] - 230, c[2] + 30), fontsize=10,
                arrowprops=dict(arrowstyle="->", color="#b38f00"), color="#806600", zorder=7)
# hood compression dimension
H = R["hood"]; F = np.array(R["F"]); Fy, Fz = YT + F[0], F[1]
phi = math.radians(15)
u = np.array([-math.cos(phi), math.sin(phi)])
p_fly = np.array([Fy, Fz]) + u * 52.05; p_hood = np.array([Fy, Fz]) + u * H["R_work"]
ax.annotate("", p_hood, p_fly, arrowprops=dict(arrowstyle="<->", color="red", lw=1.4), zorder=8)
ax.text(*(p_fly + p_hood) / 2 + np.array([8, 18]), "gap %.0f mm\ncompression %.0f mm" % (H["radial_gap"], H["compression"]), color="red", fontsize=10, zorder=8)
ax.add_patch(Circle((Fy, Fz), H["R_work"], fill=False, ec="red", ls=":", lw=0.8, zorder=8))
ax.plot([Fy], [Fz], "r+", ms=10, zorder=8)
ax.text(Fy + 4, Fz - 12, "flywheel axle F", color="red", fontsize=8)
# launch direction at hood exit
pe = np.array([Fy, Fz]) + 83.05 * np.array([-math.cos(math.radians(H["span_deg"][1])), math.sin(math.radians(H["span_deg"][1]))])
dvec = np.array([math.sin(math.radians(H["span_deg"][1])), math.cos(math.radians(H["span_deg"][1]))])
ax.annotate("", pe + dvec * 120, pe, arrowprops=dict(arrowstyle="->", color="#0a7d00", lw=1.6), zorder=8)
ax.text(*(pe + dvec * 120 + np.array([5, 0])), "launch %.0f° (hood nominal)\n50–68° via hood servo" % (90 - H["span_deg"][1]), color="#0a7d00", fontsize=10)
ax.axhline(FLOOR, color="k", lw=1.2); ax.text(-300, FLOOR - 12, "floor", fontsize=8)
ax.axhline(FLOOR + 457.2, color="#999", ls="--", lw=0.8); ax.text(-300, FLOOR + 460, "457.2 mm (R102)", fontsize=8, color="#666")
ax.set_xlim(-320, 300); ax.set_ylim(-70, 480); ax.set_aspect("equal")
ax.set_xlabel("Y (mm)  front = -Y   |   yaw 0: shot to the rear (+Y)"); ax.set_ylabel("Z (mm)")
ax.set_title("Pulsar V2.1 - longitudinal section X = %.0f mm (shooter centre) with POLLEN Ø71 check balls" % X0)
ax.grid(alpha=0.2)
out = os.path.join(ROOT, "docs", "v2.1-section-x%d.png" % int(X0))
fig.tight_layout(); fig.savefig(out, dpi=110)
print(out)
