"""Pulsar V2.1 - local geometric verification from export/v2/design.json.

Exact signed-distance functions for every custom solid (plates = extruded outlines with holes and true arcs,
hex shafts, cylinders, blocks, chains, balls) and every COTS envelope (oriented boxes / cylinders measured from
the vendor models) + goBILDA Strafer envelope (wheels, side & cross channels, drive motors).

  * static interference + clearance list (turret yaw 0, Garden folded)
  * turret yaw sweep (0, +-45, +-90, +-120, +-135) and Garden sweep (folded .. deployed) min clearances
  * start-box and R105 expansion envelope, turret sweep radius
  * ring gear / pinion kinematic mesh check (2D involute profiles over one tooth period)

Usage: python cad/tools/v2_check.py   -> prints a summary and writes export/v2/check.json
"""
import json, math, os, re, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = json.load(open(os.path.join(ROOT, "export", "v2", "design.json")))
DATA, COTS, REP = D["data"], D["cots"], D["report"]
YT, FLOOR = 40.0, -52.0
G_PIV = (-202.0, 60.0)
STEP = 2.5                      # sampling step on surfaces (mm)


# ----------------------------------------------------------------------------- 2D outlines
def arc_pts(a, m, b, seg_deg=1.5):
    a, m, b = map(np.array, (a, m, b))
    # circle through 3 points
    d = 2 * (a[0] * (m[1] - b[1]) + m[0] * (b[1] - a[1]) + b[0] * (a[1] - m[1]))
    ux = ((a @ a) * (m[1] - b[1]) + (m @ m) * (b[1] - a[1]) + (b @ b) * (a[1] - m[1])) / d
    uy = ((a @ a) * (b[0] - m[0]) + (m @ m) * (a[0] - b[0]) + (b @ b) * (m[0] - a[0])) / d
    c = np.array([ux, uy]); r = np.linalg.norm(a - c)
    ang = lambda p: math.atan2(p[1] - c[1], p[0] - c[0])
    t0, tm, t1 = ang(a), ang(m), ang(b)
    def norm(t):
        return (t - t0) % (2 * math.pi)
    ccw = norm(tm) < norm(t1)
    span = norm(t1) if ccw else -((t0 - t1) % (2 * math.pi))
    n = max(2, int(abs(math.degrees(span)) / seg_deg))
    return [tuple(c + r * np.array([math.cos(t0 + span * i / n), math.sin(t0 + span * i / n)])) for i in range(n)]


def loop_pts(loop):
    out = []
    for i, q in enumerate(loop):
        nxt = loop[(i + 1) % len(loop)]
        if len(q) == 4:
            out += arc_pts(q[:2], q[2:], nxt[:2])
        else:
            out.append((q[0], q[1]))
    return out


def plate_poly(p):
    shell = Polygon(loop_pts(p["outline"])).buffer(0)
    holes = [Polygon(loop_pts(h)).buffer(0) for h in p["holes"]]
    if holes:
        shell = shell.difference(unary_union(holes))
    return shell


def ring_samples(geom, step):
    out = []
    geoms = geom.geoms if hasattr(geom, "geoms") else [geom]
    for g in geoms:
        for ring in [g.exterior] + list(g.interiors):
            L = ring.length
            n = max(4, int(L / step))
            out += [ring.interpolate(L * i / n).coords[0] for i in range(n)]
    return np.array(out) if out else np.zeros((0, 2))


def grid_samples(geom, step):
    minx, miny, maxx, maxy = geom.bounds
    xs = np.arange(minx + step / 2, maxx, step); ys = np.arange(miny + step / 2, maxy, step)
    if len(xs) == 0 or len(ys) == 0:
        return np.zeros((0, 2))
    X, Y = np.meshgrid(xs, ys); X, Y = X.ravel(), Y.ravel()
    m = shapely.contains_xy(geom, X, Y)
    return np.c_[X[m], Y[m]]


# ----------------------------------------------------------------------------- solids
class Solid:
    def __init__(self, name, group, kind, cat):
        self.name, self.group, self.kind, self.cat = name, group, kind, cat
        self.T = np.eye(4)            # world <- body (current pose)
        self.axis = None              # (point, dir) for shaft/round parts
    # local SDF (body frame), samples in body frame -> to be implemented
    def set_pose(self, T):
        self.T = T
    def world_samples(self):
        S = self.samples
        return S @ self.T[:3, :3].T + self.T[:3, 3]
    def sdf_world(self, P):
        Ti = np.linalg.inv(self.T)
        return self.sdf(P @ Ti[:3, :3].T + Ti[:3, 3])
    def aabb(self):
        W = self.world_samples()
        return W.min(0), W.max(0)


class Prism(Solid):
    def __init__(self, name, group, kind, cat, o, ex, ey, t, poly):
        super().__init__(name, group, kind, cat)
        self.o, self.ex, self.ey = np.array(o, float), np.array(ex, float), np.array(ey, float)
        self.ex /= np.linalg.norm(self.ex); self.ey /= np.linalg.norm(self.ey)
        self.n = np.cross(self.ex, self.ey); self.t = t; self.poly = poly
        self.bnd = poly.boundary
        rs = ring_samples(poly, STEP)
        layers = np.linspace(0, t, max(2, int(math.ceil(t / STEP)) + 1))
        pts = [self._w(rs, h) for h in layers]
        gs = grid_samples(poly, max(STEP * 1.6, 3.0))
        pts += [self._w(gs, 0.0), self._w(gs, t)]
        self.samples = np.vstack([p for p in pts if len(p)])
    def _w(self, ab, h):
        if len(ab) == 0:
            return np.zeros((0, 3))
        return self.o + np.outer(ab[:, 0], self.ex) + np.outer(ab[:, 1], self.ey) + h * self.n
    def sdf(self, P):
        q = P - self.o
        a, b, h = q @ self.ex, q @ self.ey, q @ self.n
        pts = shapely.points(a, b)
        inside = shapely.contains_xy(self.poly, a, b)
        d2 = shapely.distance(self.poly, pts)
        db = shapely.distance(self.bnd, pts)
        dh = np.maximum(np.maximum(-h, h - self.t), 0.0)
        out = np.sqrt(np.where(inside, 0.0, d2) ** 2 + dh ** 2)
        inn = -np.minimum(np.minimum(db, h), self.t - h)
        return np.where(inside & (h >= 0) & (h <= self.t), inn, out)


class Cyl(Solid):
    def __init__(self, name, group, kind, cat, p0, p1, r):
        super().__init__(name, group, kind, cat)
        self.p0, self.p1, self.r = np.array(p0, float), np.array(p1, float), float(r)
        self.L = np.linalg.norm(self.p1 - self.p0); self.a = (self.p1 - self.p0) / self.L
        self.axis = (self.p0, self.a)
        u = np.cross(self.a, [0, 0, 1] if abs(self.a[2]) < 0.9 else [1, 0, 0]); u /= np.linalg.norm(u)
        v = np.cross(self.a, u)
        nc = max(12, int(2 * math.pi * self.r / STEP)); nl = max(2, int(self.L / STEP) + 1)
        th = np.linspace(0, 2 * math.pi, nc, endpoint=False)
        ring = np.outer(np.cos(th), u) * self.r + np.outer(np.sin(th), v) * self.r
        side = [self.p0 + s * self.a + ring for s in np.linspace(0, self.L, nl)]
        caps = []
        for rr in np.arange(STEP * 1.5, self.r, STEP * 1.5):
            k = max(6, int(2 * math.pi * rr / (STEP * 1.5)))
            tt = np.linspace(0, 2 * math.pi, k, endpoint=False)
            rg = np.outer(np.cos(tt), u) * rr + np.outer(np.sin(tt), v) * rr
            caps += [self.p0 + rg, self.p1 + rg]
        self.samples = np.vstack(side + caps + [self.p0[None], self.p1[None]])
    def sdf(self, P):
        q = P - self.p0
        s = q @ self.a
        rad = np.linalg.norm(q - np.outer(s, self.a), axis=1)
        dr = rad - self.r
        ds = np.maximum(-s, s - self.L)
        out = np.sqrt(np.maximum(dr, 0) ** 2 + np.maximum(ds, 0) ** 2)
        inn = np.maximum(dr, ds)
        return np.where((dr <= 0) & (ds <= 0), inn, out)


class Box(Solid):
    def __init__(self, name, group, kind, cat, c, ax, h):
        super().__init__(name, group, kind, cat)
        self.c, self.ax, self.h = np.array(c, float), np.array(ax, float), np.array(h, float)
        pts = []
        for i in range(3):
            j, k = [x for x in range(3) if x != i]
            gj = np.arange(-self.h[j], self.h[j] + 1e-9, max(STEP, 2 * self.h[j] / 40)) if self.h[j] > 0 else np.array([0.0])
            gk = np.arange(-self.h[k], self.h[k] + 1e-9, max(STEP, 2 * self.h[k] / 40)) if self.h[k] > 0 else np.array([0.0])
            J, K = np.meshgrid(gj, gk)
            for sgn in (-1, 1):
                loc = np.zeros((J.size, 3)); loc[:, i] = sgn * self.h[i]; loc[:, j] = J.ravel(); loc[:, k] = K.ravel()
                pts.append(self.c + loc @ self.ax)
        self.samples = np.vstack(pts)
    def sdf(self, P):
        q = (P - self.c) @ self.ax.T
        d = np.abs(q) - self.h
        out = np.linalg.norm(np.maximum(d, 0), axis=1)
        inn = np.minimum(d.max(1), 0)
        return out + inn


class Sphere(Solid):
    def __init__(self, name, group, kind, cat, c, r):
        super().__init__(name, group, kind, cat)
        self.c, self.r = np.array(c, float), float(r)
        n = max(30, int(4 * math.pi * r * r / (STEP * STEP)))
        i = np.arange(n) + 0.5
        phi = np.arccos(1 - 2 * i / n); th = math.pi * (1 + 5 ** 0.5) * i
        self.samples = self.c + r * np.c_[np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)]
    def sdf(self, P):
        return np.linalg.norm(P - self.c, axis=1) - self.r


# ----------------------------------------------------------------------------- build
GATE_MOVING = re.compile(r"Gate blade|Servo horn \(Gate\)|Servo arm 41-1820 \(Gate\)")
GARDEN_MOVING = re.compile(r"Garden arm|Garden sweeper bar|Garden scoop lip|Garden bar corner bracket|Servo horn \(Garden\)")
SOL = []
for p in DATA["plates"]:
    poly = plate_poly(p)
    SOL.append(Prism(p["name"], p["group"], p["kind"], "custom", p["origin"], p["xDir"], p["yDir"], p["t"], poly))
for h in DATA["hexs"]:
    hexp = Polygon([(2.887 * math.cos(math.radians(30 + 60 * k)), 2.887 * math.sin(math.radians(30 + 60 * k))) for k in range(6)])
    lo, hi = min(h["a0"], h["a1"]), max(h["a0"], h["a1"])
    if h["axis"] == "X":
        s = Prism(h["name"], h["group"], "steel", "custom", (lo, h["c"][1], h["c"][2]), (0, 1, 0), (0, 0, 1), hi - lo, hexp)
        s.axis = (np.array([lo, h["c"][1], h["c"][2]]), np.array([1.0, 0, 0]))
    else:
        s = Prism(h["name"], h["group"], "steel", "custom", (h["c"][0], h["c"][1], lo), (1, 0, 0), (0, 1, 0), hi - lo, hexp)
        s.axis = (np.array([h["c"][0], h["c"][1], lo]), np.array([0, 0, 1.0]))
    SOL.append(s)
for c in DATA["cyls"]:
    SOL.append(Cyl(c["name"], c["group"], c["kind"], "custom", c["p0"], c["p1"], c["r"]))
for b in DATA["blocks"]:
    lo, hi = np.array(b["lo"]), np.array(b["hi"])
    SOL.append(Box(b["name"], b["group"], b["kind"], "custom", (lo + hi) / 2, np.eye(3), (hi - lo) / 2))
for ch in DATA["chains"]:
    P = ch["pts"]
    poly = unary_union([LineString([P[k], P[(k + 1) % len(P)]]).buffer(2.92) for k in range(len(P))])
    SOL.append(Prism(ch["name"], "chassis", "chain", "cots", (ch["x"] - 3.7, 0, 0), (0, 1, 0), (0, 0, 1), 7.4, poly))
for sp in DATA["spheres"]:
    for k, c in enumerate(sp["centers"]):
        SOL.append(Sphere("Steel ball %d" % k, "balls", "steel", "custom", c, sp["r"]))
for tb in DATA.get("testballs", []):
    SOL.append(Sphere(tb["name"], "testball", "ref", "ref", tb["c"], tb["r"]))
for c in COTS:
    for e in c["env"]:
        if e["type"] == "box":
            s = Box(c["name"], c["group"], c["kind"], "cots", e["c"], e["ax"], e["h"])
        else:
            s = Cyl(c["name"], c["group"], c["kind"], "cots", e["p0"], e["p1"], e["r"])
        s.mount = c.get("mount", "")
        SOL.append(s)
# goBILDA Strafer envelope (measured in Stage 0): wheels, side channels, cross channels, drive motors
for sx in (-1, 1):
    for sy in (-1, 1):
        SOL.append(Cyl("Strafer mecanum wheel", "strafer", "strafer", "cots", (sx * 188.1, sy * 168.0, 0), (sx * 225.9, sy * 168.0, 0), 52.0))
    SOL.append(Box("Strafer side channel", "strafer", "strafer", "cots", (sx * 156.0, 0, 0), np.eye(3), (24.0, 216.0, 24.0)))
for y in (0.0, 168.0):
    SOL.append(Box("Strafer cross channel", "strafer", "strafer", "cots", (0, y, 0), np.eye(3), (132.0, 24.0, 24.0)))
for s in SOL:
    if GARDEN_MOVING.search(s.name):
        s.group = "garden"
    if GATE_MOVING.search(s.name):
        s.group = "gate"
    if s.group == "chassis" and s.name.startswith("Steel ball"):
        s.group = "balls"
# 3D box cuts of the model (roller windows in the bend wall, gate notch in the inner guide)
for bc in DATA["boxcuts"]:
    lo, hi = np.array(bc["lo"], float), np.array(bc["hi"], float)
    hole = Box("cut", "x", "x", "x", (lo + hi) / 2, np.eye(3), (hi - lo) / 2)
    for s in SOL:
        if s.name == bc["target"]:
            s.samples = s.samples[hole.sdf(s.samples) > 0]
            s.sdf = (lambda P, f=s.sdf, h=hole: np.maximum(f(P), -h.sdf(P)))
SAMP = [s.samples.copy() for s in SOL]


# ----------------------------------------------------------------------------- poses
def rotz(deg, c=(0.0, YT)):
    a = math.radians(deg); T = np.eye(4)
    R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    T[:3, :3] = R; T[:3, 3] = np.array([c[0], c[1], 0]) - R @ np.array([c[0], c[1], 0])
    return T


def rotx(deg, c=G_PIV):
    a = math.radians(deg); T = np.eye(4)
    R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    T[:3, :3] = R; T[:3, 3] = np.array([0, c[0], c[1]]) - R @ np.array([0, c[0], c[1]])
    return T


GARDEN_DEPLOY = 132.0      # V2.1 deploy limit (SRS-programmed servo end point): >= 5 mm to the Strafer channel, tip 22 mm above the floor


def set_pose(yaw=0.0, garden=0.0, gate=0.0):
    for s in SOL:
        if s.group == "turret":
            s.set_pose(rotz(yaw))
        elif s.group == "garden":
            s.set_pose(rotx(garden))
        elif s.group == "gate":
            s.set_pose(rotz(gate, tuple(REP["gate"]["axis"])))
        else:
            s.set_pose(np.eye(4))


# ----------------------------------------------------------------------------- pair logic
def coaxial(a, b, tol=0.6):
    if a.axis is None or b.axis is None:
        return False
    pa, da = a.axis; pb, db = b.axis
    Ra, Rb = a.T[:3, :3], b.T[:3, :3]
    pa, da = Ra @ pa + a.T[:3, 3], Ra @ da
    pb, db = Rb @ pb + b.T[:3, 3], Rb @ db
    if abs(abs(da @ db) - 1) > 1e-3:
        return False
    w = pb - pa
    return np.linalg.norm(w - (w @ da) * da) < tol


ROUND = re.compile(r"Gecko|Sprocket|Gear|Bearing|flywheel|horn|Servo arm|Shaft collar|hex spacer|Hex shaft|Hex stub|pinion|washer|screw|REV-41-1600|Core Hex|Garden pivot pin|M3 standoff")


def by_design(a, b):
    """True if the two bodies are meant to touch/overlap (shaft fits, meshes, chain on sprockets, mounted COTS)."""
    na, nb = a.name, b.name
    pair = na + " | " + nb
    if a.group == "testball" or b.group == "testball":
        return "test ball"
    if coaxial(a, b) and (ROUND.search(na) or ROUND.search(nb)):
        return "coaxial fit"
    if ("chain" in na and "Sprocket" in nb) or ("chain" in nb and "Sprocket" in na):
        return "chain on sprocket"
    if ("Gear" in na and "Gear" in nb) or ("pinion" in pair and "ring rotor" in pair):
        return "gear mesh"
    if "Steel ball" in pair and re.search(r"ring (stator|rotor)", pair):
        return "ball in race"
    if "Hub corner clip" in pair and re.search(r"Control Hub|Expansion Hub", pair):
        return "hub in clip"
    if "Bend wall" in pair and re.search(r"Gecko T[56]", pair):
        return "roller slot (box cut)"
    for sh, mo in (("Hex shaft intake motor", "intake"), ("Hex shaft motor L", "shooter L"), ("Hex shaft motor R", "shooter R"), ("Hex shaft turret pinion", "Core Hex")):
        if sh in pair and mo in pair:
            return "shaft in motor output"
    if re.search(r"Garden arm R", pair) and re.search(r"Garden pivot (bracket|pin) R", pair):
        return "pivot thrust face / pin"
    return None


def clearance(a, b, cutoff=8.0):
    la, ha = a.aabb(); lb, hb = b.aabb()
    if np.any(la > hb + cutoff) or np.any(lb > ha + cutoff):
        return None
    best = 1e9; where = None
    for x, y in ((a, b), (b, a)):
        W = x.world_samples()
        lo, hi = y.aabb()
        m = np.all((W >= lo - cutoff) & (W <= hi + cutoff), axis=1)
        if not m.any():
            continue
        d = y.sdf_world(W[m])
        i = int(np.argmin(d))
        if d[i] < best:
            best, where = float(d[i]), W[m][i]
    return None if where is None else (best, where)


def sweep_pairs(movers, statics, cutoff=8.0, skip=None):
    res = []
    for a in movers:
        for b in statics:
            if a is b:
                continue
            if skip and skip(a, b):
                continue
            r = clearance(a, b, cutoff)
            if r is not None and r[0] < cutoff:
                res.append((r[0], a.name, b.name, [round(float(v), 1) for v in r[1]], by_design(a, b)))
    res.sort(key=lambda t: t[0])
    return res


# ----------------------------------------------------------------------------- checks
OUT = {}


def envelope():
    W = np.vstack([s.world_samples() for s in SOL if s.group != "testball"])
    lo, hi = W.min(0), W.max(0)
    return [round(float(v), 1) for v in lo], [round(float(v), 1) for v in hi]


def main():
    # 1. start configuration
    set_pose(0, 0)
    lo, hi = envelope()
    OUT["start_box"] = dict(lo=lo, hi=hi, X=round(hi[0] - lo[0], 1), Y=round(hi[1] - lo[1], 1), Z=round(hi[2] - FLOOR, 1))
    tur = [s for s in SOL if s.group == "turret"]
    Wt = np.vstack([s.world_samples() for s in tur])
    rr = np.hypot(Wt[:, 0], Wt[:, 1] - YT)
    OUT["turret_sweep_radius"] = round(float(rr.max()), 1)
    OUT["turret_sweep_radius_at_Z"] = round(float(Wt[np.argmax(rr), 2]), 1)
    mot = [s for s in tur if s.kind == "mot31"]
    Wm = np.vstack([s.world_samples() for s in mot])
    OUT["shooter_motor_max_abs_X"] = round(float(np.abs(Wm[:, 0]).max()), 1)
    OUT["shooter_motor_min_Z"] = round(float(Wm[:, 2].min()), 1)
    OUT["shooter_motor_radius"] = round(float(np.hypot(Wm[:, 0], Wm[:, 1] - YT).max()), 1)

    # 2. static interference list (all pairs, penetration > 0.2 mm)
    static_hits, near = [], []
    n = len(SOL)
    boxes = [s.aabb() for s in SOL]
    for i in range(n):
        for j in range(i + 1, n):
            a, b = SOL[i], SOL[j]
            if a.group == "testball" or b.group == "testball":
                continue
            if a.group == "balls" and b.group == "balls":
                continue
            if a.name == b.name:
                continue
            if a.group == "strafer" and b.group == "strafer":
                continue
            la, ha = boxes[i]; lb, hb = boxes[j]
            if np.any(la > hb + 0.5) or np.any(lb > ha + 0.5):
                continue
            r = clearance(a, b, 0.5)
            if r is None:
                continue
            if r[0] < -0.2:
                static_hits.append((round(r[0], 2), a.name, b.name, [round(float(v), 1) for v in r[1]], by_design(a, b)))
    crit = [h for h in static_hits if not h[4]]
    OUT["static_penetrations_total"] = len(static_hits)
    OUT["static_by_design"] = sorted({h[4] for h in static_hits if h[4]})
    OUT["static_critical"] = crit

    # 3. turret yaw sweep vs chassis + Garden (folded and deployed)
    def skip_yaw(a, b):
        pair = a.name + " | " + b.name
        return ("ring rotor" in pair and ("pinion" in pair)) or (b.group == "balls") or (a.group == "balls")
    yaw_res = {}
    for g in (0.0, GARDEN_DEPLOY):
        for yaw in (0, 45, -45, 90, -90, 120, -120, 135, -135):
            set_pose(yaw, g)
            movers = [s for s in SOL if s.group == "turret"]
            stat = [s for s in SOL if s.group in ("chassis", "garden", "strafer", "gate")]
            pr = sweep_pairs(movers, stat, 8.0, skip_yaw)
            crit_y = [p for p in pr if not p[4]]
            lo, hi = envelope()
            yaw_res["garden %s yaw %+d" % ("deployed" if g else "folded", yaw)] = dict(
                min_clear=crit_y[0][:4] if crit_y else None, closest=[p[:4] for p in crit_y[:4]],
                box=[round(hi[0] - lo[0], 1), round(hi[1] - lo[1], 1), round(hi[2] - FLOOR, 1)])
    OUT["yaw_sweep"] = yaw_res

    # 4. Garden sweep vs everything static (turret at yaw 0)
    gar = {}
    for g in (0, 20, 45, 70, 90, 110, 130, GARDEN_DEPLOY):
        set_pose(0, g)
        movers = [s for s in SOL if s.group == "garden"]
        stat = [s for s in SOL if s.group in ("chassis", "turret", "strafer")]
        pr = sweep_pairs(movers, stat, 8.0)
        crit_g = [p for p in pr if not p[4]]
        gar["%.1f" % g] = [p[:4] for p in crit_g[:5]]
    OUT["garden_sweep"] = gar
    # 4b. gate sweep: closed .. open, everything that is not the blade/horn
    gate = {}
    for g in range(0, int(REP["gate"]["open"]) + 1, 5):
        set_pose(0, 0, g)
        movers = [s for s in SOL if s.group == "gate"]
        stat = [s for s in SOL if s.group in ("chassis", "turret", "garden", "strafer")]
        pr = [p for p in sweep_pairs(movers, stat, 8.0) if not p[4]
              and not (("Servo horn (Gate)" in p[1] + p[2] or "Servo arm 41-1820 (Gate)" in p[1] + p[2]) and "servo (Kicker" in p[1] + p[2])]
        gate["%d" % g] = [p[:4] for p in pr[:4]]
    OUT["gate_sweep"] = gate
    OUT["garden_deploy_angle"] = round(GARDEN_DEPLOY, 1)

    # 5. focused clearances requested in the review
    set_pose(0, 0)
    def named(rx, grp=None):
        return [s for s in SOL if re.search(rx, s.name) and (grp is None or s.group == grp)]
    focus = {}
    for g in (0.0, 45.0, 90.0, GARDEN_DEPLOY):
        set_pose(0, g)
        lefts = named(r"Garden arm L|Servo horn \(Garden\)")
        for tgt_rx, label in ((r"Outer side plate L", "left outer plate"), (r"Strafer mecanum wheel", "mecanum wheel"), (r"Inner plate L", "left inner plate"),
                              (r"Strafer side channel", "Strafer channel"), (r"Garden servo bracket", "servo bracket")):
            best = None
            for a in lefts:
                for b in named(tgt_rx):
                    r = clearance(a, b, 60)
                    if r and (best is None or r[0] < best[0]):
                        best = (round(r[0], 1), a.name, b.name)
            focus["Garden arm L/horn @%.0f deg -> %s" % (g, label)] = best
    groups = {"shooter motors REV-41-1600": r"REV-41-1600 HD Hex 3:1|Gear 90T motor|Gearbox bracket",
              "cheeks / hood / hood servo": r"Shooter cheek|Adjustable hood|REV-41-3334 servo \(Hood\)|Hood servo bracket|Servo horn \(Hood\)"}
    for yaw in (0, 90, -90, 135, -135):
        for g in (0.0, GARDEN_DEPLOY):
            set_pose(yaw, g)
            st = [s for s in SOL if s.group in ("chassis", "garden", "strafer") and not re.search(r"Throat sleeve|ring stator", s.name)]
            for lab, rx in groups.items():
                mv = [s for s in SOL if s.group == "turret" and re.search(rx, s.name)]
                pr = [p for p in sweep_pairs(mv, st, 80.0) if not p[4]]
                focus["%s | yaw %+d | garden %s" % (lab, yaw, "deployed" if g else "folded")] = (round(pr[0][0], 1), pr[0][1], pr[0][2]) if pr else ">80"
    for yaw in (135, -135):
        set_pose(yaw, 0)
        r = clearance(named("Turret dog finger")[0], min(named("Turret stop post"), key=lambda s: clearance(named("Turret dog finger")[0], s, 200)[0]), 200)
        focus["hard stop: dog finger -> stop post at yaw %+d" % yaw] = round(r[0], 2)
    set_pose(0, 0)
    focus["running gap: turret plate / cheek tabs -> throat sleeve"] = round(clearance(named("Turret plate")[0], named("Throat sleeve")[0], 20)[0], 2)
    focus["running gap: ring rotor -> stator"] = round(clearance(named("Turret ring rotor")[0], named("Turret ring stator")[0], 20)[0], 2)
    OUT["focus"] = focus

    # 6. ring / pinion kinematic mesh (2D)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    ring = [p for p in DATA["plates"] if p["name"].startswith("Turret ring rotor")][0]
    pin = [p for p in DATA["plates"] if p["name"].startswith("Turret pinion")][0]
    Pr = Polygon(loop_pts(ring["outline"])); Pp = Polygon(loop_pts(pin["outline"]))
    cr = (0.0, YT); cp = tuple(REP["PIN_XY"])
    worst_area, min_gap = 0.0, 1e9
    from shapely import affinity
    for k in range(41):
        th = (360.0 / 112) * k / 40
        a = affinity.rotate(Pr, th, origin=cr)
        b = affinity.rotate(Pp, -th * 112 / 30, origin=cp)
        worst_area = max(worst_area, a.intersection(b).area)
        min_gap = min(min_gap, a.distance(b))
    ztop = lambda p: (p["origin"][2], p["origin"][2] + p["t"])
    OUT["gear_mesh"] = dict(center_distance=round(float(np.hypot(cp[0] - cr[0], cp[1] - cr[1])), 3), nominal=2 * (112 + 30) / 2,
                            max_overlap_area_mm2=round(worst_area, 4), min_flank_gap=round(min_gap, 3),
                            ring_z=ztop(ring), pinion_z=ztop(pin), ring_mid=round(sum(ztop(ring)) / 2, 2), pinion_mid=round(sum(ztop(pin)) / 2, 2),
                            contact_width=round(min(ztop(ring)[1], ztop(pin)[1]) - max(ztop(ring)[0], ztop(pin)[0]), 2))
    json.dump(OUT, open(os.path.join(ROOT, "export", "v2", "check.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(OUT, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
