"""Pulsar V2.9 - P10 funnel brace L/R: printed triangular block behind each funnel wall P08 (LEGO step 32).

The funnel walls P08 are vertical 4 mm PETG plates glued only along their lower edge onto the 35 deg ramp.
The brace fills the whole triangle (plan view) OUTSIDE each wall, between
  * the outer face of the funnel wall P08          (hypotenuse, glue face),
  * the inner face of the inner side plate F4-03/04 (x = +-109, glue face),
  * a line across at the narrow (corridor) end of the wall,
and stands on the ramp skin F1-01 (floor = glue face). Because it is wedged between plywood on three sides,
it carries the ball load even if one glue joint lets go.

Shape: open-top tray (2.4 mm walls + 2.4 mm floor), top parallel to the ramp, 2 mm under the wall top.
Print: floor on the bed (= ramp contact face), no supports: the world-vertical walls lean 35 deg at most.
L and R are mirror images (chiral) -> two files.

Outputs: 3D печать FTC/PETG/P10_funnel_brace_L.stl, _R.stl ; export/funnel_brace/preview.png, report.json
Check:   volume samples against every solid of cad/tools/v2_check.py (static + Garden sweep 0..132 deg).
"""
import json, math, os, struct, sys
import numpy as np
import shapely
from shapely.geometry import Polygon

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = json.load(open(os.path.join(ROOT, "export", "v2", "design.json"), encoding="utf-8"))
PLATES = {p["name"]: p for p in D["data"]["plates"]}

# ------------------------------------------------------------------ parameters (mm)
GAP = 0.3          # glue gap to the funnel wall and to the inner plate (tight sliding fit)
WALL = 2.4         # side walls (6 perimeters of 0.4)
FLOOR_T = 2.4      # floor on the ramp
H = 50.0           # vertical height above the ramp skin (wall P08 is 52.2): top stays 2.2 mm under the wall top
ROUND = 2.0        # plan-view corner round
BACK_EXTRA = 0.0   # back face: at the outer corner of the wall's narrow end (+ this, along +Y)
# ------------------------------------------------------------------


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


SKIN = PLATES["Ramp skin (1.5 mm plywood)"]
_so, _sx, _sy = np.array(SKIN["origin"]), unit(SKIN["xDir"]), unit(SKIN["yDir"])
NS = np.cross(_sx, _sy)
if NS[2] < 0:
    raise SystemExit("ramp skin normal points down")
P_TOP = _so + NS * SKIN["t"]


def z_skin(x, y):
    """z of the ramp-skin top surface (a plane)"""
    return P_TOP[2] - (NS[0] * (x - P_TOP[0]) + NS[1] * (y - P_TOP[1])) / NS[2]


def plan(side):
    """plan-view (XY) triangle of the brace for one side"""
    sg = -1 if side == "L" else 1
    w = PLATES["Funnel wall %s (PETG)" % side]
    o, xd, yd = np.array(w["origin"]), unit(w["xDir"]), unit(w["yDir"])
    n = np.cross(xd, yd)
    p_out, u = (o + n * w["t"], n) if n[0] * sg > 0 else (o.copy(), -n)
    wall_len = max(q[0] for q in w["outline"])
    a_end = p_out + xd * wall_len                       # outer corner of the narrow end
    ip = PLATES["Inner plate %s (4 mm plywood)" % side]
    x_ip = ip["origin"][0] if sg > 0 else ip["origin"][0] + ip["t"]    # face towards the corridor
    x_lim = x_ip - sg * GAP
    # wall line shifted by GAP, in plan
    q0 = (p_out + u * GAP)[:2]; d = xd[:2] / np.linalg.norm(xd[:2])
    y_back = a_end[1] + BACK_EXTRA
    t_side = (x_lim - q0[0]) / d[0]                     # wall line meets the inner-plate line
    t_back = (y_back - q0[1]) / d[1]                    # wall line meets the back line
    A = q0 + d * t_side
    C = q0 + d * t_back
    B = np.array([x_lim, y_back])
    poly = Polygon([tuple(A), tuple(B), tuple(C)])
    if not poly.exterior.is_ccw:
        poly = Polygon(list(poly.exterior.coords)[::-1])
    poly = poly.buffer(-ROUND, join_style="round").buffer(ROUND, join_style="round")
    poly = shapely.geometry.polygon.orient(poly.simplify(0.02), 1.0)
    return dict(sg=sg, poly=poly, A=A, B=B, C=C, wall=w, u=u, xd=xd, x_ip=x_ip)


# ------------------------------------------------------------------ mesh (world coordinates)
def ring(poly):
    return np.array(poly.exterior.coords)[:-1]


def P3(xy, dz):
    return np.array([xy[0], xy[1], z_skin(xy[0], xy[1]) + dz])


def tri2d(poly):
    out = []
    for t in shapely.get_parts(shapely.constrained_delaunay_triangles(poly)):
        if poly.buffer(1e-6).contains(t.centroid):
            c = np.array(t.exterior.coords)[:3]
            ccw = (c[1][0] - c[0][0]) * (c[2][1] - c[0][1]) - (c[1][1] - c[0][1]) * (c[2][0] - c[0][0]) > 0
            out.append(c if ccw else c[::-1])
    return out


def tray(poly):
    inner = shapely.geometry.polygon.orient(poly.buffer(-WALL, join_style="mitre"), 1.0)
    Ro, Ri = ring(poly), ring(inner)
    tris = []
    def sides(R, z0, z1, flip):
        for i in range(len(R)):
            j = (i + 1) % len(R)
            a0, a1, b0, b1 = P3(R[i], z0), P3(R[j], z0), P3(R[i], z1), P3(R[j], z1)
            for t in ((a0, a1, b1), (a0, b1, b0)):
                tris.append((t[0], t[2], t[1]) if flip else t)
    sides(Ro, 0.0, H, False)                                       # outer walls, outward
    sides(Ri, FLOOR_T, H, True)                                    # cavity walls, facing the cavity
    for c in tri2d(poly):                                          # bottom (glue face), facing down
        tris.append((P3(c[0], 0), P3(c[2], 0), P3(c[1], 0)))
    for c in tri2d(inner):                                         # cavity floor, facing up
        tris.append((P3(c[0], FLOOR_T), P3(c[1], FLOOR_T), P3(c[2], FLOOR_T)))
    for c in tri2d(Polygon(Ro, [Ri[::-1]])):                       # top rim, facing up
        tris.append(tuple(P3(p, H) for p in c))
    return tris, inner


def to_print(tris):
    """rotate so the ramp normal is +Z (floor on the bed), move to the origin"""
    z = NS; x = np.array([1.0, 0, 0]); y = np.cross(z, x)
    R = np.array([x, y, z])
    V = np.array([[R @ p for p in t] for t in tris])
    V -= V.reshape(-1, 3).min(0)
    return V


def write_stl(path, V, name):
    with open(path, "wb") as f:
        f.write(name.encode().ljust(80, b" "))
        f.write(struct.pack("<I", len(V)))
        for a, b, c in V:
            nrm = np.cross(b - a, c - a); ln = np.linalg.norm(nrm)
            f.write(struct.pack("<12fH", *(nrm / ln if ln else nrm), *a, *b, *c, 0))


def mesh_ok(V):
    from collections import Counter
    E = Counter()
    for t in V:
        for i in range(3):
            E[(tuple(np.round(t[i], 4)), tuple(np.round(t[(i + 1) % 3], 4)))] += 1
    unpaired = sum(1 for (a, b), c in E.items() if E.get((b, a), 0) != c)
    vol = sum(np.dot(t[0], np.cross(t[1], t[2])) for t in V) / 6.0
    return unpaired, vol


# ------------------------------------------------------------------ interference
def samples(poly, inner, step=1.5):
    """points filling the brace material (walls + floor), world coordinates"""
    x0, y0, x1, y1 = poly.bounds
    gx, gy = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
    gx, gy = gx.ravel(), gy.ravel()
    m = shapely.contains_xy(poly, gx, gy)
    gx, gy = gx[m], gy[m]
    wall = ~shapely.contains_xy(inner, gx, gy)
    pts = []
    for dz in np.arange(0.3, H, step):
        sel = wall if dz > FLOOR_T else np.ones_like(wall)
        pts.append(np.c_[gx[sel], gy[sel], z_skin(gx[sel], gy[sel]) + dz])
    # outline itself (the true faces), all heights
    rs = np.array(poly.exterior.interpolate(np.arange(0, poly.exterior.length, 1.0)).tolist() if False else
                  [poly.exterior.interpolate(s).coords[0] for s in np.arange(0, poly.exterior.length, 1.0)])
    for dz in np.arange(0.05, H, 1.0):
        pts.append(np.c_[rs[:, 0], rs[:, 1], z_skin(rs[:, 0], rs[:, 1]) + dz])
    return np.vstack(pts)


def check(S):
    sys.path.insert(0, os.path.join(ROOT, "cad", "tools"))
    import v2_check as C
    lo, hi = S.min(0) - 6, S.max(0) + 6
    best = {}
    for g in [0.0] + list(np.linspace(0, 132, 23)[1:]):
        C.set_pose(0, g)
        for s in C.SOL:
            if g > 0 and s.group != "garden":
                continue
            l, h = s.aabb()
            if np.any(l > hi) or np.any(h < lo):
                continue
            d = float(s.sdf_world(S).min())
            if d < 6.0 and (s.name not in best or d < best[s.name][0]):
                best[s.name] = (round(d, 2), round(g, 1))
    C.set_pose(0, 0)
    return sorted((v[0], k, v[1]) for k, v in best.items())


# ------------------------------------------------------------------ preview
def preview(path, sides, Vprint):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    sys.path.insert(0, os.path.join(ROOT, "cad", "tools"))
    import v2_check as C
    fig = plt.figure(figsize=(15, 6.2), dpi=130)
    ax = fig.add_subplot(1, 3, 1, projection="3d")
    V = Vprint["R"]
    ax.add_collection3d(Poly3DCollection(list(V), facecolor="#1A5CE0", edgecolor="#0b2f80", linewidths=0.2, alpha=0.35))
    ext = V.reshape(-1, 3).max(0)
    ax.set_xlim(0, ext[0]); ax.set_ylim(0, ext[1]); ax.set_zlim(0, ext[2])
    ax.set_box_aspect(tuple(ext)); ax.view_init(48, -60)
    ax.set_title("P10 R как печатать (дно на столе), %.0f×%.0f×%.0f мм" % tuple(ext), fontsize=9)

    ax3 = fig.add_subplot(1, 3, 2)
    for s in C.SOL:
        if s.name.startswith(("Funnel wall", "Ramp skin", "Corridor wall", "Inner plate")) and hasattr(s, "poly"):
            W = s.world_samples()
            col = {"Funnel": "#1A5CE0", "Ramp s": "#e8cf9f", "Corrid": "#b98b52", "Inner ": "#b98b52"}[s.name[:6]]
            ax3.scatter(W[:, 0], W[:, 1], s=0.3, color=col)
    for sd in sides.values():
        x, y = sd["poly"].exterior.xy
        ax3.fill(x, y, color="#ff7a00", alpha=0.85)
        x, y = sd["inner"].exterior.xy
        ax3.fill(x, y, color="#ffd2a6")
    ax3.set_aspect("equal"); ax3.set_xlim(-125, 125); ax3.set_ylim(-200, -40)
    ax3.set_title("Вид сверху: P10 L и R (оранжевые) за стенками P08", fontsize=9); ax3.grid(alpha=0.25)
    ax3.set_xlabel("X, мм"); ax3.set_ylabel("Y, мм (перед робота внизу)")

    # side view (YZ) of the right side
    ax4 = fig.add_subplot(1, 3, 3)
    for s in C.SOL:
        if s.name.startswith(("Funnel wall R", "Ramp skin", "Ramp plate", "Corridor wall R")) and hasattr(s, "poly"):
            W = s.world_samples()
            ax4.scatter(W[:, 1], W[:, 2], s=0.3, color="#1A5CE0" if "Funnel" in s.name else "#b98b52")
        if s.name.startswith("Gecko") or "roller" in s.name.lower():
            W = s.world_samples(); W = W[W[:, 0] > 40]
            ax4.scatter(W[:, 1], W[:, 2], s=0.2, color="#888")
    S = sides["R"]["S"]
    ax4.scatter(S[:, 1], S[:, 2], s=0.3, color="#ff7a00")
    ax4.set_aspect("equal"); ax4.set_xlim(-160, -20); ax4.set_ylim(-60, 70); ax4.grid(alpha=0.25)
    ax4.set_title("Вид сбоку (справа): P10 R на рампе 35°", fontsize=9); ax4.set_xlabel("Y, мм"); ax4.set_ylabel("Z, мм")
    fig.tight_layout(); fig.savefig(path); plt.close(fig)


def main():
    out_dir = os.path.join(ROOT, "3D печать FTC", "PETG")
    exp = os.path.join(ROOT, "export", "funnel_brace"); os.makedirs(exp, exist_ok=True)
    sides, Vp, rep = {}, {}, dict(material="PETG", qty="1 L + 1 R", height_mm=H, wall_mm=WALL, floor_mm=FLOOR_T, gap_mm=GAP)
    for side in ("L", "R"):
        sd = plan(side)
        tris, inner = tray(sd["poly"])
        sd["inner"] = inner
        V = to_print(tris)
        unpaired, vol = mesh_ok(V)
        stl = os.path.join(out_dir, "P10_funnel_brace_%s.stl" % side)
        write_stl(stl, V, "P10_funnel_brace_%s" % side)
        sd["S"] = samples(sd["poly"], inner)
        clr = check(sd["S"])
        sides[side], Vp[side] = sd, V
        A, B, C = sd["A"], sd["B"], sd["C"]
        rep[side] = dict(
            stl=os.path.relpath(stl, ROOT), unpaired_edges=unpaired, volume_cm3=round(vol / 1000, 2),
            mass_g=round(vol / 1000 * 1.27, 1), bbox_print_mm=[round(float(v), 1) for v in V.reshape(-1, 3).max(0)],
            plan_vertices_xy=[[round(float(v), 1) for v in p] for p in (A, B, C)],
            legs_mm=dict(along_inner_plate=round(float(np.linalg.norm(B - A)), 1), back=round(float(np.linalg.norm(B - C)), 1),
                         along_wall=round(float(np.linalg.norm(C - A)), 1)),
            angle_at_front_deg=round(math.degrees(math.acos(abs((C - A) @ (B - A)) / np.linalg.norm(C - A) / np.linalg.norm(B - A))), 1),
            glue_area_mm2=dict(ramp=round(sd["poly"].area / NS[2]),
                               wall=round(float(np.linalg.norm(C - A)) * H * 0.95),
                               inner_plate=round(float(np.linalg.norm(B - A)) * H * 0.95)),
            clearances=[dict(d=d, body=n, garden=g) for d, n, g in clr[:10]])
    preview(os.path.join(exp, "preview.png"), sides, Vp)
    json.dump(rep, open(os.path.join(exp, "report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(json.dumps(rep, ensure_ascii=True, indent=1))


if __name__ == "__main__":
    main()
