"""Pulsar belt drivetrain V0.4 - pod plates with Kazakh ornament cut-outs + 2D FEA strength check.

Why: the V0.3 implicit gyroid lattice removed 39-46 % of the 6 mm birch and left 4.7 mm webs (the team judged
it too weak). V0.4 keeps the plate a near-solid panel with a 9 mm edge frame and solid bosses, and cuts only the
thin strokes of an original "кошкар муйиз" (ram's horn) ornament - a stem, two horns curling out and down,
a tulip bud on top and two small curls at the foot. A cut stroke is a slot with round ends, so little material
goes and no thin webs are created; the script refuses any layout with a web under MIN_WEB.

FEA: plane-stress bilinear-quad model of each plate on a 1 mm grid (solid / V0.3 gyroid / V0.4 ornament),
birch plywood E = 8 GPa, nu = 0.3, t = 6 mm. Load cases (per plate):
    LAND  - robot 15 kg landing at 3 g, wheel reaction split over 2 plates: 55 N up at each bearing
    PUSH  - 150 N along Y at one bearing (pushing / defence hit on one wheel)
Inner plate is held where it is bolted to the frame (motor faces, channel brackets), the outer plate at the
spacer holes. Output: max von Mises stress (99.9th percentile of elements, the single hole-edge peak is also
printed), bearing deflection, safety factor vs 20 MPa allowable for birch plywood (conservative, cyclic).
Outputs: export/belt_dt/ornament_plates.json, export/belt_dt/dxf/*.dxf, export/belt_dt/ornament_plates.png,
         export/belt_dt/plate_fea.png, export/belt_dt/plate_fea.json; --splice writes the FS data block.
"""
import json
import math
import os
import sys

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from scipy import sparse
from scipy.sparse.linalg import spsolve
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "export", "belt_dt")
os.makedirs(os.path.join(OUT, "dxf"), exist_ok=True)

# ---- layout (mm), keep in sync with cad/featurescript/pulsar_belt_drivetrain.fs ----
PL_Y, PL_Z0, PL_Z1 = 195.0, 16.0, 104.0
AXLE_Z, WY = 52.0, 132.5
MY = 40.0                      # motor axis / U-channel centre |Y|: 16T-16T pulleys, 265 mm belt, C = 92.5
SPACERS = [(0, 32), (0, 88), (88, 97), (-88, 97), (185, 22), (-185, 22), (185, 96), (-185, 96)]
BRACKET_Z, BRACKET_DY = 92.0, 16.0
EDGE = 9.0                     # solid frame around the plate
MIN_WEB = 8.0                  # minimum material between two cuts / cut and hole / cut and edge
W_STROKE = 5.0                 # ornament slot width (laser: ok for 6 mm birch)


def functional_holes(inner):
    """(polygon list) holes the CAD feature cuts itself (bearings, M3, motor slots, bracket M4)."""
    h = [Point(s * WY, AXLE_Z).buffer(7.0, 32) for s in (1, -1)]
    h += [Point(u, v).buffer(1.7, 16) for u, v in SPACERS]
    if inner:
        for s in (1, -1):
            h.append(LineString([(s * MY - 2, AXLE_Z), (s * MY + 2, AXLE_Z)]).buffer(7.0, 16))
            for du, dv in ((8, 8), (8, -8), (-8, 8), (-8, -8)):
                h.append(LineString([(s * MY + du - 2, AXLE_Z + dv), (s * MY + du + 2, AXLE_Z + dv)]).buffer(2.15, 12))
            h += [Point(s * MY + d, BRACKET_Z).buffer(2.15, 16) for d in (-BRACKET_DY, BRACKET_DY)]
    return h


def keepouts(inner):
    """zones that must stay solid (bosses around loaded holes + the M4 screw heads / nuts)."""
    k = [Point(s * WY, AXLE_Z).buffer(17.0) for s in (1, -1)]               # bearing flange + load spread
    k += [Point(u, v).buffer(8.0) for u, v in SPACERS]
    if inner:
        k += [Point(s * MY, AXLE_Z).buffer(26.0) for s in (1, -1)]          # motor face + 4 screws
        k += [Point(s * MY + d, BRACKET_Z).buffer(7.5) for s in (1, -1) for d in (-BRACKET_DY, BRACKET_DY)]
        k += [box(s * MY - 25, 76, s * MY + 25, 104) for s in (1, -1)]      # bracket upright footprint
    return unary_union(k)


# ---------------- ornament (original drawing of the ram's-horn motif) ----------------
def spiral(c, r0, r1, a0, sweep, n=60):
    """points on a spiral around centre c: radius r0 -> r1 while the angle goes a0 -> a0 + sweep."""
    t = np.linspace(0, 1, n)
    a = a0 + sweep * t
    r = r0 + (r1 - r0) * t
    return np.column_stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)])


def kochkar_muiz(R, sweep=1.32):
    """unit motif centred at the origin: list of stroke centre-lines + list of solid cut shapes."""
    strokes = []
    # two horns: start on the stem top (0,0), rise, curl outward and down into a spiral (clockwise on the right)
    right = spiral((R, 0.0), R, 0.38 * R, math.pi, -sweep * math.pi)
    strokes.append(right)
    strokes.append(right * [-1, 1])
    # stem down to the foot
    L = 0.95 * R
    strokes.append(np.array([[0, 0], [0, -L]]))
    # two small curls at the foot (the motif "stands" on them)
    r2 = 0.42 * R
    foot = spiral((r2, -L), r2, 0.45 * r2, math.pi, 1.15 * math.pi, 30)
    strokes.append(foot)
    strokes.append(foot * [-1, 1])
    # tulip bud on top of the stem: a drop shape cut solid
    bud = Polygon([(0, 0.55 * R), (0.32 * R, 0.95 * R), (0.0, 1.55 * R), (-0.32 * R, 0.95 * R)]).buffer(0.12 * R, 16)
    return strokes, [bud]


def tulip(R, sweep=1.1):
    """small end ornament: tulip bud with two leaves."""
    bud = Polygon([(0, -0.2 * R), (0.45 * R, 0.4 * R), (0, 1.3 * R), (-0.45 * R, 0.4 * R)]).buffer(0.15 * R, 16)
    leaf = spiral((0.55 * R, -0.35 * R), 0.55 * R, 0.25 * R, math.pi, sweep * math.pi, 30)
    return [leaf, leaf * [-1, 1]], [bud]


def motif_shape(kind, R, cx, cz, w=W_STROKE, sweep=None):
    f = kochkar_muiz if kind == "horn" else tulip
    strokes, solids = f(R) if sweep is None else f(R, sweep)
    geo = [LineString(s).buffer(w / 2, 16) for s in strokes] + solids
    g = unary_union(geo)
    return affinity.translate(g, cx, cz)


def place(inner):
    """fit the motifs into the plate panels; shrink until every rule (MIN_WEB) holds."""
    plate = box(-PL_Y, PL_Z0, PL_Y, PL_Z1)
    frame_in = plate.buffer(-EDGE - MIN_WEB / 2)
    keep = keepouts(inner)
    func = unary_union(functional_holes(inner))
    if inner:
        panels = [("horn", s * 104.5, 52.0, 15.0) for s in (1, -1)] + [("tulip", s * 193.0, 55.0, 12.0) for s in (1, -1)]
    else:
        panels = ([("horn", s * 48.0, 52.0, 15.0) for s in (1, -1)] + [("horn", s * 106.0, 52.0, 15.0) for s in (1, -1)]
                  + [("tulip", s * 193.0, 55.0, 12.0) for s in (1, -1)])
    cuts = []

    def necks_ok(g):
        """material inside / around the motif must stay one piece after eroding by MIN_WEB/2 (no neck < MIN_WEB)."""
        mat = g.envelope.buffer(MIN_WEB * 2).difference(g)
        e = mat.buffer(-MIN_WEB / 2 + 0.05)
        return e.geom_type == "Polygon"

    for kind, cx, cz, R0 in panels:
        found = None
        for sweep in ([1.5, 1.4, 1.3, 1.2, 1.1, 1.0] if kind == "horn" else [1.2, 1.0, 0.8]):
            R = R0
            while R > 5:
                g = motif_shape(kind, R, cx, cz, sweep=sweep)
                if (frame_in.contains(g) and g.distance(keep) >= MIN_WEB / 2 and g.distance(func) >= MIN_WEB
                        and all(g.distance(c) >= MIN_WEB for c in cuts) and necks_ok(g)):
                    found = g
                    break
                R -= 0.5
            if found is not None:
                break
        if found is not None:
            cuts.append(found)
    holes = []
    for c in cuts:
        for p in (c.geoms if c.geom_type == "MultiPolygon" else [c]):
            holes.append(p)
    return holes


# ---------------- 2D FEA (plane stress, bilinear quads, 1 mm grid) ----------------
E, NU, T = 8000.0, 0.3, 6.0     # MPa, -, mm
ALLOW = 20.0                    # MPa, conservative allowable for birch plywood


def ke_q4(h=1.0):
    D = E / (1 - NU ** 2) * np.array([[1, NU, 0], [NU, 1, 0], [0, 0, (1 - NU) / 2]])
    g = 1 / math.sqrt(3)
    K = np.zeros((8, 8))
    Bc = None
    for xi in (-g, g):
        for et in (-g, g):
            dN = 0.25 * np.array([[-(1 - et), (1 - et), (1 + et), -(1 + et)], [-(1 - xi), -(1 + xi), (1 + xi), (1 - xi)]])
            J = dN * (h / 2)
            dNx = dN / (h / 2)
            B = np.zeros((3, 8))
            B[0, 0::2] = dNx[0]
            B[1, 1::2] = dNx[1]
            B[2, 0::2] = dNx[1]
            B[2, 1::2] = dNx[0]
            K += B.T @ D @ B * (h / 2) ** 2 * T
    dN = 0.25 * np.array([[-1, 1, 1, -1], [-1, -1, 1, 1]]) / (h / 2)
    Bc = np.zeros((3, 8))
    Bc[0, 0::2] = dN[0]
    Bc[1, 1::2] = dN[1]
    Bc[2, 0::2] = dN[1]
    Bc[2, 1::2] = dN[0]
    return K, D, Bc


def mask_from(holes_polys):
    u = np.arange(-PL_Y + 0.5, PL_Y, 1.0)
    v = np.arange(PL_Z0 + 0.5, PL_Z1, 1.0)
    U, V = np.meshgrid(u, v)
    pts = np.column_stack([U.ravel(), V.ravel()])
    m = np.ones(len(pts), bool)
    for p in holes_polys:
        ring = np.asarray(p.exterior.coords) if hasattr(p, "exterior") else np.asarray(p)
        m &= ~Path(ring).contains_points(pts)
    return m.reshape(U.shape), u, v


def fea(holes_polys, inner, case):
    m, u, v = mask_from(holes_polys)
    ny, nx = m.shape
    K0, D, Bc = ke_q4()
    nid = lambda i, j: j * (nx + 1) + i          # node (i along u, j along v)
    ei, ej = np.nonzero(m.T)                      # element (i, j) with material
    n1 = nid(ei, ej); n2 = nid(ei + 1, ej); n3 = nid(ei + 1, ej + 1); n4 = nid(ei, ej + 1)
    en = np.column_stack([n1, n2, n3, n4])
    edof = np.column_stack([2 * en[:, k] + d for k in range(4) for d in (0, 1)])
    rows = np.repeat(edof, 8, axis=1).ravel()
    cols = np.tile(edof, (1, 8)).ravel()
    vals = np.tile(K0.ravel(), len(edof))
    ndof = 2 * (nx + 1) * (ny + 1)
    K = sparse.coo_matrix((vals, (rows, cols)), shape=(ndof, ndof)).tocsr()
    used = np.unique(edof)
    X = np.arange(nx + 1) - PL_Y
    Y = np.arange(ny + 1) + PL_Z0
    NX, NY = np.meshgrid(X, Y)
    nxy = np.column_stack([NX.ravel(), NY.ravel()])

    def near(c, r):
        return np.nonzero(np.hypot(nxy[:, 0] - c[0], nxy[:, 1] - c[1]) <= r)[0]

    fixed = []
    if inner:
        for s in (1, -1):
            for du, dv in ((8, 8), (8, -8), (-8, 8), (-8, -8)):
                fixed += list(near((s * MY + du, AXLE_Z + dv), 3.2))         # motor screw heads (motor is held by the channel)
            for d in (-BRACKET_DY, BRACKET_DY):
                fixed += list(near((s * MY + d, BRACKET_Z), 4.0))            # channel bracket
    else:
        for uu, vv in SPACERS:
            fixed += list(near((uu, vv), 4.5))                               # spacers
    fixed = np.unique(fixed)
    F = np.zeros(ndof)
    for s in ((1, -1) if case == "LAND" else (1,)):
        ring = np.setdiff1d(near((s * WY, AXLE_Z), 8.5), near((s * WY, AXLE_Z), 6.5))   # bearing seat ring
        ring = np.intersect1d(ring, used // 2 if False else np.unique(en))
        if case == "LAND":
            F[2 * ring + 1] += 55.0 / len(ring)
        else:
            F[2 * ring] += 150.0 / len(ring)
    fdof = np.concatenate([2 * fixed, 2 * fixed + 1])
    free = np.setdiff1d(used, fdof)
    Uv = np.zeros(ndof)
    Uv[free] = spsolve(K[free][:, free].tocsc(), F[free])
    eps = Uv[edof] @ Bc.T
    sig = eps @ D.T
    vm = np.sqrt(sig[:, 0] ** 2 - sig[:, 0] * sig[:, 1] + sig[:, 1] ** 2 + 3 * sig[:, 2] ** 2)
    bear = near((WY, AXLE_Z), 7.5)
    defl = float(np.max(np.hypot(Uv[2 * bear], Uv[2 * bear + 1])))
    field = np.full(m.shape, np.nan)
    field[ej, ei] = vm
    return dict(vm_p999=float(np.percentile(vm, 99.9)), vm_max=float(vm.max()), defl_mm=defl,
                sf=ALLOW / float(np.percentile(vm, 99.9))), field


def gyroid_holes():
    p = os.path.join(OUT, "implicit_plates.json")
    if not os.path.exists(p):
        return None
    d = json.load(open(p))
    return {k: [np.array(h) for h in d[k]["holes"]] for k in ("inner", "outer")}


def resample(poly, step=2.0):
    ring = np.asarray(poly.exterior.coords)[:-1]
    p = np.vstack([ring, ring[:1]])
    seg = np.hypot(*np.diff(p, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    n = max(10, int(round(s[-1] / step)))
    t = np.linspace(0, s[-1], n, endpoint=False)
    return np.column_stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])])


def dxf(path, holes, circles_slots):
    L = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]

    def pline(pts, layer):
        L.extend(["0", "POLYLINE", "8", layer, "66", "1", "70", "1"])
        for x, y in pts:
            L.extend(["0", "VERTEX", "8", layer, "10", f"{x:.3f}", "20", f"{y:.3f}"])
        L.extend(["0", "SEQEND"])

    pline([(-PL_Y, PL_Z0), (PL_Y, PL_Z0), (PL_Y, PL_Z1), (-PL_Y, PL_Z1)], "CUT_OUTER")
    for h in holes:
        pline(np.asarray(h.exterior.coords)[:-1], "CUT_INNER")
    for p in circles_slots:
        pline(np.asarray(p.exterior.coords)[:-1], "CUT_INNER")
    L.extend(["0", "ENDSEC", "0", "EOF"])
    open(path, "w").write("\n".join(L) + "\n")


def deck_dxf():
    """electronics deck 220 x 220 (X x Y), M4 into the channel webs at (+-20, +-92) x (+-(MY+16))."""
    hs = [Point(sx * x, sy * (MY + 16)).buffer(2.15, 16) for sx in (1, -1) for sy in (1, -1) for x in (20, 92)]
    hs += [box(hx + sx * 30 - 12.5, sy * 77 - 2, hx + sx * 30 + 12.5, sy * 77 + 2) for hx in (-56.5, 56.5) for sx in (-1, 1) for sy in (-1, 1)]
    hs.append(LineString([(0, -30), (0, 30)]).buffer(12, 16))
    L = ["0", "SECTION", "2", "ENTITIES"]

    def pline(pts):
        L.extend(["0", "POLYLINE", "8", "CUT", "66", "1", "70", "1"])
        for x, y in pts:
            L.extend(["0", "VERTEX", "8", "CUT", "10", f"{x:.3f}", "20", f"{y:.3f}"])
        L.extend(["0", "SEQEND"])

    pline([(-110, -110), (110, -110), (110, 110), (-110, 110)])
    for h in hs:
        pline(np.asarray(h.exterior.coords)[:-1])
    L.extend(["0", "ENDSEC", "0", "EOF"])
    open(os.path.join(OUT, "dxf", "electronics_deck_x1.dxf"), "w").write("\n".join(L) + "\n")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    res, fea_res = {}, {}
    gy = gyroid_holes()
    fig, axs = plt.subplots(2, 1, figsize=(13, 6.4))
    ffig, faxs = plt.subplots(3, 2, figsize=(15, 7.5))
    for row, inner in enumerate((True, False)):
        name = "inner" if inner else "outer"
        holes = place(inner)
        func = functional_holes(inner)
        full = (2 * PL_Y) * (PL_Z1 - PL_Z0)
        removed = sum(h.area for h in holes) + sum(f.area for f in func)
        solid = full - removed
        # min web check on the final geometry
        allc = holes + func
        web = min(allc[i].distance(allc[j]) for i in range(len(allc)) for j in range(i + 1, len(allc)) if allc[i].distance(allc[j]) > 0)
        edge = min(box(-PL_Y, PL_Z0, PL_Y, PL_Z1).exterior.distance(h) for h in holes)
        res[name] = {"holes": [[[round(float(x), 1), round(float(y), 1)] for x, y in resample(h)] for h in holes],
                     "n_holes": len(holes), "min_web_mm": round(min(web, min(h.distance(f) for h in holes for f in func)), 2),
                     "min_edge_mm": round(edge, 2), "lightening_pct": round(100 * (1 - solid / full), 1),
                     "mass_g_birch_6mm": round(solid * 6 * 0.68e-3, 1)}
        dxf(os.path.join(OUT, "dxf", f"pod_plate_{name}_x2.dxf"), holes, func)
        ax = axs[row]
        ax.add_patch(plt.Rectangle((-PL_Y, PL_Z0), 2 * PL_Y, PL_Z1 - PL_Z0, color="#D9B078"))
        for h in holes + func:
            xy = np.asarray(h.exterior.coords)
            ax.fill(xy[:, 0], xy[:, 1], color="white", ec="#1A5CE0", lw=0.7)
        r = res[name]
        ax.set_title(f"{name} pod plate x2: ornament 'кошкар муйиз', min web {r['min_web_mm']} mm, edge frame {r['min_edge_mm']} mm, "
                     f"{r['lightening_pct']} % removed, {r['mass_g_birch_6mm']} g", fontsize=10)
        ax.set_aspect("equal"); ax.set_xlim(-PL_Y - 3, PL_Y + 3); ax.set_ylim(PL_Z0 - 3, PL_Z1 + 3)
        # FEA: solid / gyroid V0.3 / ornament V0.4
        variants = [("solid", [])]
        if gy:
            variants.append(("gyroid V0.3", [Polygon(h) for h in gy[name]]))
        variants.append(("ornament V0.4", holes))
        fea_res[name] = {}
        for vname, hp in variants:
            hp_all = hp + ([] if vname == "solid" else []) + func
            out = {}
            for case in ("LAND", "PUSH"):
                o, fld = fea(hp_all, inner, case)
                out[case] = {k: round(v, 3) for k, v in o.items()}
                if case == "PUSH":
                    col = ["solid", "gyroid V0.3", "ornament V0.4"].index(vname)
                    a = faxs[col, row]
                    im = a.imshow(fld, origin="lower", extent=(-PL_Y, PL_Y, PL_Z0, PL_Z1), cmap="inferno", vmin=0, vmax=6)
                    a.set_title(f"{name} / {vname}: PUSH 150 N, σ99.9 = {o['vm_p999']:.2f} MPa, SF {o['sf']:.1f}", fontsize=9)
                    a.set_xticks([]); a.set_yticks([])
            fea_res[name][vname] = out
            print(name, vname, out)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "ornament_plates.png"), dpi=130)
    ffig.colorbar(im, ax=faxs, shrink=0.6, label="von Mises, MPa")
    ffig.savefig(os.path.join(OUT, "plate_fea.png"), dpi=110)
    json.dump(res, open(os.path.join(OUT, "ornament_plates.json"), "w"))
    json.dump(fea_res, open(os.path.join(OUT, "plate_fea.json"), "w"), indent=1, ensure_ascii=False)
    deck_dxf()
    for k in ("inner", "outer"):
        print(k, {kk: vv for kk, vv in res[k].items() if kk != "holes"})


def splice_featurescript():
    fs = os.path.join(ROOT, "cad", "featurescript", "pulsar_belt_drivetrain.fs")
    res = json.load(open(os.path.join(OUT, "ornament_plates.json")))

    def arr(holes):
        return "[\n" + ",\n".join("    [" + ", ".join(f"[{x:.1f}, {y:.1f}]" for x, y in h) + "]" for h in holes) + "\n]"

    block = ("// BEGIN IMPLICIT DATA\n"
             "// generated by cad/tools/belt_dt_ornament_plates.py: Kazakh ornament 'кошкар муйиз', 5 mm cut strokes, webs >= 8 mm\n"
             f"const HOLES_INNER = {arr(res['inner']['holes'])};\n"
             f"const HOLES_OUTER = {arr(res['outer']['holes'])};\n"
             "// END IMPLICIT DATA")
    src = open(fs, encoding="utf-8").read()
    a = src.index("// BEGIN IMPLICIT DATA")
    b = src.index("// END IMPLICIT DATA") + len("// END IMPLICIT DATA")
    open(fs, "w", encoding="utf-8", newline="\n").write(src[:a] + block + src[b:])
    print("spliced", len(src[:a] + block + src[b:]))


if __name__ == "__main__":
    if "--splice" in sys.argv:
        splice_featurescript()
    else:
        main()
