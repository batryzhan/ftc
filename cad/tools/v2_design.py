"""Pulsar Robot V2 (Turret Edition) - full design solver (single source of truth).

Computes every custom part (plates with truss pockets, ramp, walls, shafts, rings, gears, chains,
brackets) and the placement of every COTS part, then writes:
  export/v2/design.json            - data for the assembly script + report
  cad/featurescript/pulsar_v2_robot.fs - generated Feature Studio (template + data literal)

Frame = goBILDA Strafer assembly frame: X lateral, Y fore-aft (FRONT = -Y), Z up,
mecanum axle Z = 0, floor Z = -52. Millimetres. Turret yaw 0 = shooting to the rear (+Y).
"""
import json, math, os, re, sys
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box as sbox
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT_JSON = os.path.join(ROOT, "export", "v2", "design.json")
FS_TEMPLATE = os.path.join(ROOT, "cad", "featurescript", "pulsar_v2_robot_template.fs")
FS_OUT = os.path.join(ROOT, "cad", "featurescript", "pulsar_v2_robot.fs")

# =========================== constants (measured, Stage 0) ===========================
FLOOR = -52.0
WHEEL_R, WHEEL_Y, WHEEL_X_IN, WHEEL_X_OUT = 52.0, 168.0, 188.1, 225.9
CH_X_IN, CH_X_OUT, CH_HALF_LEN, CH_HALF_H = 132.0, 180.0, 216.0, 24.0
BALL_D = 71.0; BR = BALL_D / 2; CORR = 75.0
GECKO_R, GECKO_W, COMP = 24.0, 22.0, 10.0
FLY_R, FLY_COMP = 52.05, 8.0
PITCH25 = 6.35
SPR10_RP = PITCH25 / (2 * math.sin(math.pi / 10))      # 10T #25 pitch radius 10.275
G60_RP, G90_RP = 0.75 * 60 / 2, 0.75 * 90 / 2          # REV plastic gears, module 0.75
BEAR_HOLE = 9.1                                          # REV-41-1326 body OD 9, flange 13
M3, M4 = 3.4, 4.3
PLY6, PLY4, PC = 4.0, 4.0, 1.5      # V2.2: ALL structural plywood is 4 mm (PLY6 kept as the name of the former 6 mm parts)

COL = {
    "ply": [0.85, 0.69, 0.47],         # V2.9: natural birch plywood (was graphite)
    "accent": [0.10, 0.36, 0.88],      # V2.9: Pulsar blue PETG (was violet)
    "petg_dark": [0.20, 0.21, 0.24],
    "pc": [0.80, 0.88, 0.95],
    "ply15": [0.78, 0.64, 0.44],        # thin birch plywood 1.5 mm (natural)
    "pla_red": [0.80, 0.10, 0.12],
    "cam": [0.14, 0.14, 0.16],
    "cam_ring": [0.45, 0.85, 0.12],
    "steel": [0.75, 0.76, 0.78],
    "chain": [0.30, 0.31, 0.33],
    "red": [0.80, 0.10, 0.12],
    "white": [0.95, 0.95, 0.95],
}

# =========================== ball path ===========================
RAMP = math.radians(35.0)
YT = 40.0
R_BEND = 90.0
C1 = np.array([-190.0, FLOOR + BALL_D - COMP + GECKO_R])     # intake axle (Y, Z) = (-190, 33)
OFF = GECKO_R + BR - COMP                                    # 49.5
t_ = np.array([math.cos(RAMP), math.sin(RAMP)])
n_ = np.array([-math.sin(RAMP), math.cos(RAMP)])
FOOT = C1 - n_ * OFF
CB = np.array([YT - R_BEND, FOOT[1] + (R_BEND + math.sin(RAMP) * (YT - R_BEND - FOOT[0])) / math.cos(RAMP)])
TL = CB - n_ * R_BEND
S_LINE = (TL[0] - FOOT[0]) / math.cos(RAMP)
S_ARC = S_LINE + R_BEND * (math.pi / 2 - RAMP)
ZV0 = CB[1]


def path(s):
    if s <= S_LINE:
        return FOOT + t_ * s, t_.copy()
    if s <= S_ARC:
        a = -math.pi / 2 + RAMP + (s - S_LINE) / R_BEND
        return CB + R_BEND * np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
    return np.array([YT, ZV0 + (s - S_ARC)]), np.array([0.0, 1.0])


def nin(tan):
    return np.array([-tan[1], tan[0]])


def s_of_z_vertical(z):
    return S_ARC + (z - ZV0)


# =========================== rollers / drive solver ===========================
ROLL_S = [0.0, 10 * PITCH25, 20 * PITCH25, 30 * PITCH25]     # 63.5 pitch -> 30-link daisy chains
T = {}
for k, s in enumerate(ROLL_S):
    p, tn = path(s)
    T[k + 1] = p + nin(tn) * OFF
S5 = 250.0
p5, tn5 = path(S5)
T[5] = p5 - nin(tn5) * OFF                                   # outer side of the bend
C56 = 12 * PITCH25                                           # 76.2 -> 34 links
Y6 = YT + OFF
Z6 = T[5][1] + math.sqrt(C56 ** 2 - (Y6 - T[5][0]) ** 2)
T[6] = np.array([Y6, Z6])
S6 = s_of_z_vertical(Z6)
assert S6 - 33 <= S5 + 33, "T5/T6 coverage gap"
assert ROLL_S[3] + 33 >= S5 - 33, "T4/T5 coverage gap"

ZD = Z6 + 13.0                     # deck top
DECK_BOT = ZD - PLY6
RING_STATOR = (80.0, 96.5)
RACE_R = 97.0
RING_ROTOR_IN = 97.5
ROTOR_Z = (ZD + 2, ZD + 16)
STATOR_Z = (ZD, ZD + 14)
TPLATE_Z = (ZD + 16, ZD + 16 + PLY6)
TPLATE_R = 108.0                                            # V2.1: below the ring-gear root R109.5 -> mesh visible
RING_M, RING_Z, PIN_Z = 2.0, 112, 30
A_PIN = RING_M * (RING_Z + PIN_Z) / 2 + 0.25
PIN_XY = np.array([0.0, YT - A_PIN])                         # pinion in the front dead zone
YAW_LIMIT = 135.0
STOP_R = 125.0

# turret (u = along the shot, measured from the turret axis; at yaw 0 world Y = YT + u, X = w)
RB = FLY_R + BR - FLY_COMP                                   # 79.5
F = np.array([RB, TPLATE_Z[1] + 3 + FLY_R])                  # flywheel axle (u, z)
FR = np.array([-OFF, TPLATE_Z[1] + 2 + GECKO_R])             # feeder axle (u, z) on the back side
# V2.1 curved hood, concentric with the flywheel axle F
HOOD_GAP = 62.0                                              # flywheel surface -> working surface (PC liner), radial
HOOD_PC = 1.5                                                # bonded polycarbonate liner
HOOD_T, HOOD_RIB, HOOD_RIB_W = 4.0, 3.5, 3.0                 # shell, outer longitudinal ribs
HOOD_RW = FLY_R + HOOD_GAP                                   # 114.05 working radius (liner surface)
HOOD_RIN = HOOD_RW + HOOD_PC                                 # 115.55 printed inner radius
HOOD_ROUT = HOOD_RIN + HOOD_T                                # 119.55
HOOD_RRIB = HOOD_ROUT + HOOD_RIB                             # 123.05
HOOD_PHI0, HOOD_PHI1 = -2.0, 40.0                            # arc span (deg, from -u horizontal, upwards)
HOOD_HALF_W = 34.0                                           # shell half width (cheeks at +-40)
PH = np.array([F[0] - HOOD_RRIB, F[1]])                      # hood pivot (lugs outside the shell, on the rib line)
A_FM = G60_RP + G90_RP                                       # 56.25 (90T on motor, 60T on flywheel)
TH_M = math.radians(200.0)
M = F + A_FM * np.array([math.cos(TH_M), math.sin(TH_M)])    # turret motor shaft
# idler I: |I-M| = 90T+60T, |I-FR| = 60T+60T, take the upper solution
def circ_int(c0, r0, c1, r1, upper=True):
    d = np.linalg.norm(c1 - c0)
    a = (r0 ** 2 - r1 ** 2 + d ** 2) / (2 * d)
    h = math.sqrt(max(r0 ** 2 - a ** 2, 0))
    e = (c1 - c0) / d
    p = c0 + a * e
    perp = np.array([-e[1], e[0]])
    s1, s2 = p + h * perp, p - h * perp
    return (s1 if s1[1] > s2[1] else s2) if upper else (s1 if s1[1] < s2[1] else s2)
IDL = circ_int(M, G90_RP + G60_RP, FR, 2 * G60_RP)

# cheek stack along w (lateral) at yaw 0
W_CHEEK = (40.0, 40.0 + PLY6)
W_GEAR = (W_CHEEK[1] + 2.0, W_CHEEK[1] + 17.0)
W_MPLATE = (W_GEAR[1] + 1.0, W_GEAR[1] + 7.0)
W_1621 = (68.0, 75.7)
HS_SPL_X = -(44.0 + 9.0)            # hood servo spline (left, outside the cheek)
MOT31_FACE = -73.4          # (V2) envelope front incl. output hub - no longer used for the shooter
MOT31_PLATE = -68.4         # UltraPlanetary output face plate (REV-41-1604-1), measured in the REV model
MOT31_HUB = (-74.4, 11.0)   # rotating output hub: front at local y -74.4, radius 11 (Ø22)
# 6x M3 tapped holes (Ø2.5 drill) on a Ø32 circle in the output face plate, local (x, z) - measured
UP_FACE_HOLES = [(24.3, 28.9), (16.9, 14.7), (0.9, 14.1), (-7.6, 27.6), (-0.2, 41.8), (15.8, 42.4)]
MOT201_FACE = -83.4
MOT_AX = (8.4, 28.2)        # motor axis (local X, Z) in the sub-assemblies

# intake drive (right side, outside the right inner plate)
X_INNER = (109.0, 109.0 + PLY6)
PLANE_A, PLANE_B, PLANE_G, PLANE_C = 124.0, 139.5, 155.0, 170.5     # 15 mm hub sprockets / gears
C_MI = 10 * PITCH25
M_I = T[5] + C_MI * np.array([math.cos(math.radians(-45)), math.sin(math.radians(-45))])
C_IR = 11 * PITCH25                                     # 69.85 -> 32 links
I_R = circ_int(T[5], 2 * G60_RP, T[4], C_IR, upper=True)

# Garden
G_PIV = np.array([-202.0, 60.0]); G_LEN = 135.0
GP_SCREWS = [(-172.0, 82.0), (-172.0, 108.0)]           # right pivot bracket -> right outer plate
GS_SCREWS = [(-157.0, 68.0), (-157.0, 83.0)]          # V2.3: left servo bracket leg -> left outer plate
X_GARM = (168.0, 172.0)

# Core Hex placement (front, under the deck), pinion shaft vertical
CORE_SP = 1.6                         # V2.6: printed face spacer T14, 1.6 mm (the deck bearing flange sits inside its Ø10 hole)
CH_Z = DECK_BOT - CORE_SP - 16.4      # local z of the Core Hex top is +16.4

# electronics
HUB_Y = (180.35, 210.0)
HUB_Z = (70.0, 173.0)
CH_X, EH_X = -86.5, 86.5
BATT = dict(y0=55.0, z0=24.0 + PLY6)
SW = dict(y=140.0, z=150.0)
TEAM = "38924"
# V2.1: holder widened to 271 so all 4 screws sit in the side bands of the U-spacer, OUTSIDE the 245x80 sign
# (V2 had screws at +-117/+-38 running through the sign itself - the sign could not slide in)
SIGN = dict(y=-18.0, z=104.0, w=245.0, h=80.0, win_w=235.0, win_h=70.0, hold_w=271.0, hold_h=90.0, digit_h=57.0)
SIGN_SCREWS = [(SIGN['y'] + dy, SIGN['z'] + dz) for dy in (-129.5, 129.5) for dz in (-30.0, 30.0)]
# rear panel V2.1: one open window over both hubs, 12 mm past every port edge, webs >= 10 mm
RP_Z = (56.0, 189.0)
RP_WIN = dict(x=170.0, z0=82.5, z1=175.0)

DECK_Y = (-125.0, 210.0)
COREHEX_HOLES = [(PIN_XY[0] + 8.0 * math.cos(math.radians(a)), PIN_XY[1] + 8.0 * math.sin(math.radians(a))) for a in range(0, 360, 60)]
GATE_BOLTS = [(88 * math.sin(math.radians(a)), YT + 88 * math.cos(math.radians(a))) for a in (67.5, 112.5)]   # ring bolts

# =========================== helpers ===========================
def R2(x):
    return round(float(x), 2)


def circ(c, d, n=32):
    q = max(4, n // 4)
    return Point(float(c[0]), float(c[1])).buffer(d / 2 / math.cos(math.pi / (4 * q)), quad_segs=q)


def rrect(cx, cy, w, h, r=0.0):
    b = sbox(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    return b.buffer(-r).buffer(r, quad_segs=4) if r > 0 else b


def roundify(p, r_convex=8.0, r_concave=5.0):
    p = p.buffer(r_concave, quad_segs=4).buffer(-r_concave, quad_segs=4)
    p = p.buffer(-r_convex, quad_segs=4).buffer(r_convex, quad_segs=4)
    return largest(p)


def largest(p):
    if isinstance(p, MultiPolygon):
        return max(p.geoms, key=lambda g: g.area)
    return p


def pts(poly):
    c = list(poly.exterior.coords)[:-1]
    if Polygon(c).exterior.is_ccw is False:
        c = c[::-1]
    return [[R2(a), R2(b)] for a, b in c]


def loops(geom):
    """holes as list of point loops (each a simple polygon)"""
    out = []
    if geom is None or geom.is_empty:
        return out
    geoms = geom.geoms if hasattr(geom, "geoms") else [geom]
    for g in geoms:
        if g.area < 1.0:
            continue
        out.append(pts(g))
    return out


def truss(region, keepouts, L=46.0, rib=11.0, edge=10.0, r=5.0, rot=0.0, org=(0.0, 0.0), min_area=160.0):
    """triangular truss pockets inside region, clear of keepouts"""
    allowed = region.buffer(-edge)
    if keepouts:
        allowed = allowed.difference(unary_union(keepouts))
    if allowed.is_empty:
        return []
    minx, miny, maxx, maxy = region.bounds
    h = L * math.sqrt(3) / 2
    ca, sa = math.cos(rot), math.sin(rot)
    def T2(x, y):
        return (org[0] + x * ca - y * sa, org[1] + x * sa + y * ca)
    span = max(maxx - minx, maxy - miny) * 1.5 + 2 * L
    nI = int(span / L) + 2
    nJ = int(span / h) + 2
    out = []
    for j in range(-nJ, nJ):
        for i in range(-nI, nI):
            x0 = i * L + (j % 2) * L / 2
            y0 = j * h
            for tri in ([(x0, y0), (x0 + L, y0), (x0 + L / 2, y0 + h)],
                        [(x0 + L / 2, y0 + h), (x0 + L, y0), (x0 + 1.5 * L, y0 + h)]):
                P = Polygon([T2(*q) for q in tri])
                if not P.intersects(allowed):
                    continue
                q = P.buffer(-(rib / 2 + r), join_style=2)
                if q.is_empty:
                    continue
                q = q.buffer(r, quad_segs=3).intersection(allowed)
                q = q.buffer(-r, quad_segs=3).buffer(r, quad_segs=3)
                for g in (q.geoms if hasattr(q, "geoms") else [q]):
                    if g.area >= min_area and not g.buffer(-3.5).is_empty:
                        out.append(g.simplify(0.05))
    return out


PLATES, HEXS, CYLS, CHAINS, SPHERES, REVCUTS, BOXCUTS, BLOCKS = [], [], [], [], [], [], [], []


def add_plate(name, color, origin, xdir, ydir, thick, outline, holes=(), group="chassis", kind="plywood6"):
    if not isinstance(outline, list) and len(outline.interiors) > 0:
        holes = list(holes) + [Polygon(r) for r in outline.interiors]
    PLATES.append(dict(name=name, color=COL[color] if isinstance(color, str) else color, origin=[R2(v) for v in origin],
                       xDir=list(xdir), yDir=list(ydir), t=thick, outline=pts(outline) if not isinstance(outline, list) else outline,
                       holes=[h for g in holes for h in loops(g)], group=group, kind=kind))


def yz_plate(name, color, x0, thick, outline, holes=(), group="chassis", kind="plywood6"):
    add_plate(name, color, (x0, 0, 0), (0, 1, 0), (0, 0, 1), thick, outline, holes, group, kind)


def xy_plate(name, color, z0, thick, outline, holes=(), group="chassis", kind="plywood6"):
    add_plate(name, color, (0, 0, z0), (1, 0, 0), (0, 1, 0), thick, outline, holes, group, kind)


def xz_plate(name, color, y0, thick, outline, holes=(), group="chassis", kind="plywood6"):
    # extrudes from y0+thick towards -Y down to y0
    add_plate(name, color, (0, y0 + thick, 0), (1, 0, 0), (0, 0, 1), thick, outline, holes, group, kind)


def hexshaft(name, axis, c, a0, a1, group="chassis"):
    HEXS.append(dict(name=name, axis=axis, c=[R2(v) for v in c], a0=R2(a0), a1=R2(a1), group=group))


def cyl(name, color, p0, p1, r, group="chassis", kind="petg"):
    CYLS.append(dict(name=name, color=COL[color], p0=[R2(v) for v in p0], p1=[R2(v) for v in p1], r=R2(r), group=group, kind=kind))


HEX_R = 2.98                                  # circumradius of the 5 mm hex hole (same clearance as the pinion / washer holes)


def hex_ring(name, color, axis, c, a0, a1, r_out, group="chassis", kind="hardware"):
    """REV 5 mm hex shaft spacer / collar: a ring with a HEX bore (V2.6), axis 'X' (c = (y, z)) or 'Z' (c = (x, y)), from a0 to a1"""
    lo, hi = min(a0, a1), max(a0, a1)
    hexp = Polygon([(c[0] + HEX_R * math.cos(math.pi / 3 * k + math.pi / 6), c[1] + HEX_R * math.sin(math.pi / 3 * k + math.pi / 6)) for k in range(6)])
    ring = Point(c[0], c[1]).buffer(r_out, 48)
    if axis == "Z":
        xy_plate(name, color, lo, hi - lo, ring, [hexp], group=group, kind=kind)
    else:
        yz_plate(name, color, lo, hi - lo, ring, [hexp], group=group, kind=kind)


def block(name, color, lo, hi, group="chassis", r=1.0, kind="petg"):
    BLOCKS.append(dict(name=name, color=COL[color], lo=[R2(v) for v in lo], hi=[R2(v) for v in hi], group=group, r=r, kind=kind))


# =========================== gears (involute) ===========================
def involute_gear(m, z, center=(0, 0), phase_deg=0.0, backlash=0.12, n=7):
    rp = m * z / 2; rb = rp * math.cos(math.radians(20)); ra = rp + m; rf = rp - 1.25 * m
    inv = lambda a: math.tan(a) - a
    ap = math.radians(20)
    psi = (math.pi * m / 2 - backlash) / (2 * rp)
    r0 = max(rb, rf)
    rs = [r0 + (ra - r0) * i / n for i in range(n + 1)]
    th = [psi + inv(ap) - inv(math.acos(min(1.0, rb / r))) for r in rs]
    P = []
    for k in range(z):
        c = math.radians(phase_deg) + 2 * math.pi * k / z
        if rf < rb:
            P.append((rf, c - th[0]))
        for r, a in zip(rs, th):
            P.append((r, c - a))
        for r, a in reversed(list(zip(rs, th))):
            P.append((r, c + a))
        if rf < rb:
            P.append((rf, c + th[0]))
        # root arc to next tooth
        c2 = math.radians(phase_deg) + 2 * math.pi * (k + 1) / z
        a_end = c + th[0]
        a_next = c2 - th[0]
        for i in range(1, 3):
            P.append((rf, a_end + (a_next - a_end) * i / 3))
    return Polygon([(center[0] + r * math.cos(a), center[1] + r * math.sin(a)) for r, a in P])


# =========================== chain (#25, link by link) ===========================
def chain_points(cA, cB, rp=SPR10_RP, p=PITCH25):
    cA, cB = np.array(cA, float), np.array(cB, float)
    C = np.linalg.norm(cB - cA)
    nrun = C / p
    assert abs(nrun - round(nrun)) < 1e-6, ("centre distance not a pitch multiple", C)
    nrun = int(round(nrun))
    e = (cB - cA) / C
    nrm = np.array([-e[1], e[0]])
    base = math.atan2(e[1], e[0])
    out = []
    # A: from +90 to +270 (far side), 5 pitches (10T)
    for k in range(5):
        a = base + math.pi / 2 + k * math.pi / 5
        out.append(cA + rp * np.array([math.cos(a), math.sin(a)]))
    # lower run A -> B
    s0 = cA - nrm * rp
    for k in range(nrun):
        out.append(s0 + e * p * k)
    for k in range(5):
        a = base - math.pi / 2 + k * math.pi / 5
        out.append(cB + rp * np.array([math.cos(a), math.sin(a)]))
    s1 = cB + nrm * rp
    for k in range(nrun):
        out.append(s1 - e * p * k)
    return out


def add_chain(name, xplane, cA, cB):
    P = chain_points(cA, cB)
    CHAINS.append(dict(name=name, x=R2(xplane), pts=[[R2(a), R2(b)] for a, b in P], links=len(P)))
    return len(P)


# =========================== COTS sources ===========================
SB = ("b3ce733f83fa4b86c678149a", "379ea452b53b86192d4bb0a8", "6cd8549514228844e1844a1c")
DOC = "16d90d15256943f7fd82e41c"
SRC = {
    "servo": dict(documentId=SB[0], versionId=SB[1], elementId=SB[2], partId="JFr", isAssembly=False),
    "horn": dict(documentId=SB[0], versionId=SB[1], elementId=SB[2], partId="JFf", isAssembly=False),
    # V2.6 (kit only): REV-41-1820 Aluminum Double Servo Arm, 40 x 13 x 7, M3 tapped holes at +-8 mm (REV Onshape doc)
    "arm1820": dict(documentId="1bd09956a7a41b667e1a2dcb", versionId="02ecf6f360e80cc6f2d72951", elementId="a02fcecbc276eee0820c562f", partId="JFD", isAssembly=False),
    "spr10": dict(documentId=SB[0], versionId=SB[1], elementId=SB[2], partId="KFfJ", isAssembly=False),
    "bear": dict(documentId=SB[0], versionId=SB[1], elementId=SB[2], partId="KFHJ", isAssembly=False),
    "g60": dict(documentId=SB[0], versionId=SB[1], elementId=SB[2], partId="JFb", isAssembly=False),
    "g90": dict(documentId=SB[0], versionId=SB[1], elementId=SB[2], partId="KF7B", isAssembly=False),
    "b1621": dict(documentId=SB[0], versionId=SB[1], elementId=SB[2], partId="KFLJ", isAssembly=False),
    "batt": dict(documentId=SB[0], versionId=SB[1], elementId=SB[2], partId="KFvL", isAssembly=False),
    "switch": dict(documentId=SB[0], versionId=SB[1], elementId=SB[2], partId="KFnJ", isAssembly=False),
    "swbr": dict(documentId=SB[0], versionId=SB[1], elementId=SB[2], partId="KFrJ", isAssembly=False),
    "ch": dict(documentId=SB[0], versionId=SB[1], elementId="fb0db862a73b11827502c5bb", isAssembly=True),
    "eh": dict(documentId="3b1c665e27dec416ea437d90", versionId="cf8105e2a83412411fcc6ac9", elementId="cdea2c77c187422129a54b8f", isAssembly=False, isWholePartStudio=True),
    "corehex": dict(documentId="cc27d8bfb0af0ed6ec6883ed", versionId="9df2be8be55cbd98429a6a45", elementId="a25859b87d008dd8252c1f40", isAssembly=False, isWholePartStudio=True),
    "fly": dict(documentId="bb6dcc7fe66aaf02c2e1593d", versionId="287638fe8f01e2f285b200d8", elementId="f558824467be3ea912fee128", isAssembly=True),
    "mot31": dict(documentId=DOC, elementId="2d259f6e4b60e943ba482887", isAssembly=True),
    "mot201": dict(documentId=DOC, elementId="387914485d7c89dcd7ead7cf", isAssembly=True),
    "gecko": dict(documentId=DOC, elementId="886d6a7afc74af1ea9458aad", isAssembly=False, isWholePartStudio=True),
    "strafer": dict(documentId=DOC, elementId="421a7c69f3672f617628a1e8", isAssembly=True),
}
# local envelopes (for interference checks): boxes [lo, hi] and cylinders [axis, p0, p1, r] in local coordinates
ENV = {
    "servo": [("box", (-10.2, 12.8, -43.6), (10.2, 54.2, -2.0)), ("box", (-9.8, 6.5, -14.3), (9.8, 60.5, -12.3)), ("cyl", (0, 43.6, -2.0), (0, 43.6, 0.0), 6.5)],
    "horn": [("cyl", (0, 0, 0), (0, 3.5, 0), 20.0), ("cyl", (0, -3.5, 0), (0, 0, 0), 4.5)],
    "arm1820": [("box", (-19.5, 0.0, -6.0), (19.5, 3.5, 6.0)), ("cyl", (0, -3.5, 0), (0, 0, 0), 4.5)],   # plate 3.5 + hub (measured faces)
    "spr10": [("cyl", (0, 0, -7.5), (0, 0, 7.5), 11.7)],
    "bear": [("cyl", (0, 0, -3.0), (0, 0, -1.5), 6.5), ("cyl", (0, 0, -1.5), (0, 0, 2.0), 4.5)],
    "g60": [("cyl", (0, 0, -7.5), (0, 0, 7.5), 23.2)],
    "g90": [("cyl", (0, 0, -7.5), (0, 0, 7.5), 34.5)],
    "b1621": [("box", (-31.5, -19.5, -7.7), (31.5, 19.5, 0.0))],
    "batt": [("box", (-45.5, -56.8, -11.5), (45.3, 90.5, 11.5))],
    "switch": [("box", (-13.6, 0.2, -28.1), (13.4, 10.6, 1.4)), ("box", (-16.4, -1.4, 1.6), (16.1, 12.2, 10.0))],
    "swbr": [("box", (-22.5, -15.8, -1.5), (22.5, 15.8, 1.5))],
    "ch": [("box", (-139.0, -63.0, 67.5), (-36.0, 80.0, 97.1))],
    "eh": [("box", (-51.5, -71.5, 0.1), (51.5, 71.5, 29.7))],
    "corehex": [("box", (-79.3, -16.6, -18.3), (16.5, 20.1, 16.4)), ("box", (-83.5, 5.0, -5.0), (-68.9, 13.5, 2.9))],
    "fly": [("cyl", (0, -12.5, 0), (0, 12.5, 0), 52.05)],
    "mot31": [("box", (-20.2, -68.4, 0.5), (36.9, -40.0, 56.0)), ("cyl", (8.4, -74.4, 28.2), (8.4, -68.4, 28.2), 11.0),
              ("cyl", (8.4, -40.0, 28.2), (8.4, 35.4, 28.2), 21.0)],
    "mot201": [("box", (-20.2, -83.4, 0.5), (36.9, -40.0, 56.0)), ("cyl", (8.4, -40.0, 28.2), (8.4, 35.4, 28.2), 21.0)],
    "gecko": [("cyl", (0, 0, 0.0), (0, 0, 22.0), 24.0)],
}
COTS = []
# rotations (columns = images of local x, y, z)
def Rcols(ex, ey, ez):
    Rm = np.array([ex, ey, ez], float).T
    assert abs(np.linalg.det(Rm) - 1) < 1e-9, "not a rotation"
    return Rm


def add_cots(name, kind, Rm, t, group="chassis", mount=""):
    Tm = np.eye(4)
    Tm[:3, :3] = Rm
    Tm[:3, 3] = np.array(t, float) / 1000.0
    env = []
    for e in ENV.get(kind, []):
        if e[0] == "box":
            lo, hi = np.array(e[1]), np.array(e[2])
            c = Rm @ ((lo + hi) / 2) + np.array(t, float)
            env.append(dict(type="box", c=[R2(v) for v in c], ax=[[R2(v) for v in Rm[:, i]] for i in range(3)],
                            h=[R2(v) for v in (hi - lo) / 2]))
        else:
            p0 = Rm @ np.array(e[1]) + np.array(t, float)
            p1 = Rm @ np.array(e[2]) + np.array(t, float)
            env.append(dict(type="cyl", p0=[R2(v) for v in p0], p1=[R2(v) for v in p1], r=e[3]))
    COTS.append(dict(name=name, kind=kind, src=SRC[kind], T=[round(float(v), 7) for v in Tm.flatten()],
                     group=group, mount=mount, env=env))


EX, EY, EZ = np.array([1, 0, 0]), np.array([0, 1, 0]), np.array([0, 0, 1])
# axis-X mounted round parts (local Z = part axis)
R_AX_PX = Rcols(EY, EZ, EX)        # local z -> +X
R_AX_NX = Rcols(EY, -EZ, -EX)      # local z -> -X


def on_x_axis(name, kind, x, y, z, toward_plus=True, group="chassis", mount=""):
    add_cots(name, kind, R_AX_PX if toward_plus else R_AX_NX, (x, y, z), group, mount)


def bearing_in_yz_plate(name, x_face, y, z, flange_on_minus_side, group="chassis", mount=""):
    """REV-41-1326: flange (local z -3..-1.5) on the plate face x_face, body (local z -1.5..2) inside the hole"""
    if flange_on_minus_side:      # flange at X < x_face, body goes +X
        add_cots(name, "bear", R_AX_PX, (x_face + 1.5, y, z), group, mount)
    else:
        add_cots(name, "bear", R_AX_NX, (x_face - 1.5, y, z), group, mount)


def gecko_at(name, xc, y, z, group="chassis", mount=""):
    add_cots(name, "gecko", R_AX_PX, (xc - 11.0, y, z), group, mount)


# =====================================================================================
#                                   BUILD
# =====================================================================================
report = {}

# ---------------- ramp & ball corridor geometry (YZ profiles) ----------------
def surf(s):
    p, tn = path(s)
    return p - nin(tn) * BR


S_LIP = (FLOOR + 10 - (FOOT[1] - n_[1] * BR)) / t_[1]
S_TOP = S_ARC + (DECK_BOT - ZV0)            # end of the corridor (deck underside)
# ramp plywood strip (below the PC sheet) on the straight part
def strip(points, w0, w1):
    """polygon between offsets w0..w1 (along the left normal) of a polyline"""
    L, Rr = [], []
    for i, p in enumerate(points):
        if i == 0:
            d = points[1] - points[0]
        elif i == len(points) - 1:
            d = points[-1] - points[-2]
        else:
            d = points[i + 1] - points[i - 1]
        d = d / np.linalg.norm(d)
        nn = np.array([-d[1], d[0]])
        L.append(p + nn * w1)
        Rr.append(p + nn * w0)
    return Polygon([tuple(q) for q in L] + [tuple(q) for q in reversed(Rr)])


S_SAMPLES = np.concatenate([np.linspace(S_LIP, S_LINE, 30), np.linspace(S_LINE, S_ARC, 30)[1:], np.linspace(S_ARC, S_TOP, 10)[1:]])
CENTER = [path(s)[0] for s in S_SAMPLES]
OUTER_PC = strip(CENTER, -(BR + PC), -BR)          # PC skin on the outer side (ramp + bend + rear wall)
RAMP_PLY_S = np.linspace(S_LIP, S_LINE, 20)
RAMP_PLY = strip([path(s)[0] for s in RAMP_PLY_S], -(BR + PC + PLY4), -(BR + PC))
INNER_S = np.concatenate([np.linspace(ROLL_S[3] + 39.5, S_ARC, 25), np.linspace(S_ARC, S_TOP, 8)[1:]])
INNER_PC = strip([path(s)[0] for s in INNER_S], CORR / 2, CORR / 2 + PC)

# ramp ply as a tilted plate (a along t from S_LIP, b = -X)
ramp_len = S_LINE - S_LIP
ramp_o = surf(S_LIP) - n_ * (PC + PLY4)
ramp_outline = roundify(sbox(0, -108.8, ramp_len, 108.8), 2, 1.5)
tabs_ramp = [60.0, 150.0]
for a in tabs_ramp:
    ramp_outline = ramp_outline.union(sbox(a - 12, -114.8, a + 12, 114.8))
add_plate("Ramp plate (4 mm plywood)", "ply", (0, ramp_o[0], ramp_o[1]), (0, t_[0], t_[1]), (-1, 0, 0), PLY4,
          ramp_outline, kind="plywood4")
add_plate("Ramp skin (1.5 mm plywood)", "ply15", (0, ramp_o[0] + n_[0] * PLY4, ramp_o[1] + n_[1] * PLY4), (0, t_[0], t_[1]), (-1, 0, 0), PC,
          roundify(sbox(0, -108.5, ramp_len, 108.5), 2, 1), kind="plywood1.5")
# bend + vertical outer wall (PC) and inner guide (PC) - YZ profiles extruded over the corridor width
BEND_S = np.concatenate([np.linspace(S_LINE, S_ARC, 30), np.linspace(S_ARC, S_TOP, 10)[1:]])
BEND_PC = strip([path(s)[0] for s in BEND_S], -(BR + PC), -BR)
yz_plate("Bend wall (1.5 mm plywood)", "ply15", -45.0, 90.0, BEND_PC.simplify(0.05), kind="plywood1.5")
yz_plate("Inner guide (1.5 mm plywood)", "ply15", -45.0, 90.0, INNER_PC.simplify(0.05), kind="plywood1.5")

# ---------------- shafts, rollers, drive ----------------
roll_w = {1: [-90, -60, -30, 0, 30, 60, 90], 2: [-75, -45, -15, 15, 45, 75], 3: [-30, 0, 30], 4: [-30, 0, 30], 5: [-30, 0, 30], 6: [-13.5, 13.5]}
shaft_end = {1: PLANE_A + 7.5, 2: PLANE_B + 7.5, 3: PLANE_B + 7.5, 4: PLANE_B + 7.5, 5: 184.0, 6: 184.0}
# V2.6 (kit only, no 400 mm shafts to buy): T1 and T2 are made of two kit shafts each (<= 135 mm), butted inside the
# core of the Gecko wheel T1-4 / T2-4 (the printed core works as the coupler). Each half: REV-41-1327 shaft collar on the
# inner face of its inner plate + M3x8 with a REV-41-1325 1.5 mm spacer as washer in the factory-tapped outer end.
SPLIT = {1: 0.0, 2: 12.0}
COLLAR_R, COLLAR_W = 6.5, 6.0
for k in range(1, 7):
    y, z = T[k]
    if k in SPLIT:
        a0, a1 = -X_INNER[1] - 3.0, shaft_end[k]
        hexshaft("Hex shaft T%d left (5 mm)" % k, "X", (0, y, z), a0, SPLIT[k])
        hexshaft("Hex shaft T%d right (5 mm)" % k, "X", (0, y, z), SPLIT[k], a1)
        for sg in (-1, 1):
            xa = sg * (X_INNER[0] - 0.5)
            hex_ring("Shaft collar REV-41-1327 T%d %s" % (k, "L" if sg < 0 else "R"), "steel", "X", (y, z), xa, xa - sg * COLLAR_W, COLLAR_R)
        for xe, sg in ((a0, -1), (a1, 1)):
            hex_ring("REV-41-1325 hex spacer 1.5 mm (T%d %s end)" % (k, "L" if sg < 0 else "R"), "petg_dark", "X", (y, z), xe, xe + sg * 1.5, 4.0)
            cyl("M3x8 cap screw (T%d %s end)" % (k, "L" if sg < 0 else "R"), "steel", (xe + sg * 1.5, y, z), (xe + sg * 4.5, y, z), 2.75, kind="hardware")
    else:
        hexshaft("Hex shaft T%d (5 mm)" % k, "X", (0, y, z), -X_INNER[1] - 3.0, shaft_end[k])
    for i, xc in enumerate(roll_w[k]):
        gecko_at("Gecko T%d-%d" % (k, i + 1), xc, y, z, mount="hex shaft T%d" % k)
    bearing_in_yz_plate("Bearing T%d L" % k, -X_INNER[1], y, z, True, mount="left inner plate")
    bearing_in_yz_plate("Bearing T%d R" % k, X_INNER[1], y, z, False, mount="right inner plate")
bearing_in_yz_plate("Bearing T5 outer", CH_X_OUT, T[5][0], T[5][1], True, mount="right outer plate")
bearing_in_yz_plate("Bearing T6 outer", CH_X_OUT, T[6][0], T[6][1], True, mount="right outer plate")
# I_R idler stub
hexshaft("Hex shaft idler (5 mm)", "X", (0, I_R[0], I_R[1]), X_INNER[0] - 1.0, 184.0)
bearing_in_yz_plate("Bearing idler inner", X_INNER[1], I_R[0], I_R[1], False, mount="right inner plate")
bearing_in_yz_plate("Bearing idler outer", CH_X_OUT, I_R[0], I_R[1], True, mount="right outer plate")
# sprockets / gears
spr = [(1, "A"), (2, "A"), (2, "B"), (3, "B"), (3, "A"), (4, "A"), (4, "B"), (5, "A"), (5, "C"), (6, "C")]
PL = {"A": PLANE_A, "B": PLANE_B, "G": PLANE_G, "C": PLANE_C}
for k, pl in spr:
    on_x_axis("Sprocket 10T T%d-%s" % (k, pl), "spr10", PL[pl], T[k][0], T[k][1], mount="hex shaft T%d" % k)
on_x_axis("Sprocket 10T intake motor", "spr10", PLANE_A, M_I[0], M_I[1], mount="intake motor shaft")
on_x_axis("Sprocket 10T idler", "spr10", PLANE_B, I_R[0], I_R[1], mount="idler shaft")
on_x_axis("Gear 60T T5", "g60", PLANE_G, T[5][0], T[5][1], mount="hex shaft T5")
on_x_axis("Gear 60T idler", "g60", PLANE_G, I_R[0], I_R[1], mount="idler shaft")
# wheel slots through the bend PC wall for T5 and T6
for k in (5, 6):
    xa, xb = min(roll_w[k]) - 12.0, max(roll_w[k]) + 12.0          # one continuous window per roller row (no 1 mm webs in 1.5 mm plywood)
    BOXCUTS.append(dict(target="Bend wall (1.5 mm plywood)", lo=[R2(xa), R2(T[k][0] - 27), R2(T[k][1] - 27)], hi=[R2(xb), R2(T[k][0] + 27), R2(T[k][1] + 27)]))
nl = {}
nl["T1-T2"] = add_chain("#25 chain T1-T2", PLANE_A, T[1], T[2])
nl["T2-T3"] = add_chain("#25 chain T2-T3", PLANE_B, T[2], T[3])
nl["T3-T4"] = add_chain("#25 chain T3-T4", PLANE_A, T[3], T[4])
nl["M-T5"] = add_chain("#25 chain motor-T5", PLANE_A, M_I, T[5])
nl["T5-T6"] = add_chain("#25 chain T5-T6", PLANE_C, T[5], T[6])
nl["I-T4"] = add_chain("#25 chain idler-T4", PLANE_B, I_R, T[4])
report["chains"] = nl

# intake motor (20:1) face-mounted with REV-41-1621 to the right inner plate (inner face X=110)
R_MOT_PX = Rcols(EY, -EX, EZ)          # local y -> -X (output face looks +X)
R_MOT_NX = Rcols(-EY, EX, EZ)          # local y -> +X (output face looks -X)
x_face = X_INNER[0] - 7.7
add_cots("REV-41-1600 HD Hex 20:1 (intake)", "mot201", R_MOT_PX,
         (x_face + MOT201_FACE, M_I[0] - MOT_AX[0], M_I[1] - MOT_AX[1]), mount="REV-41-1621 on right inner plate")
R1621_FACE_PX = Rcols(EY, -EZ, -EX)    # bracket local +z -> -X (towards the motor body which sits at -X)
R1621_FACE_NX = Rcols(EY, EZ, EX)      # local +z -> +X
add_cots("REV-41-1621 bracket (intake)", "b1621", R1621_FACE_PX, (x_face, M_I[0], M_I[1]), mount="right inner plate")
hexshaft("Hex shaft intake motor (5 mm)", "X", (0, M_I[0], M_I[1]), x_face - 12.0, PLANE_A + 7.5)

# ---------------- Core Hex + pinion + ring ----------------
R_CORE = Rcols(-EX, -EY, EZ)
add_cots("REV-41-1300 Core Hex (turret yaw)", "corehex", R_CORE, (PIN_XY[0], PIN_XY[1], CH_Z), mount="Core Hex hangers under the deck")
# V2.1: shaft captured between two M3 end screws (REV hex shafts are tapped M3 at both ends):
#   bottom washer under the Core Hex through-bore hub, top washer over the pinion; deck bearing right under the pinion
# V2.6 (kit only): no countersunk screws - the Core Hex is held by 6 cap screws M3x11 (kit M3x16 cut down) whose heads sit on
# the deck top; the deck bearing is turned over (flange under the deck, inside the T14 hole) and the pinion is 1 mm higher.
PIN_FACE = (ZD + 4.0, ROTOR_Z[1])                             # pinion 12 mm, top flush with the ring gear top
CH_BOT = CH_Z - 18.3
# whole kit 75 mm shaft (both ends factory-tapped, no tap needed); the extra length hangs under the Core Hex in kit spacers
PIN_SHAFT_L = 75.0
PIN_STACK = [15.0, 3.0]                                       # REV-41-1323 15 mm + REV-41-1324 3 mm under the Core Hex hub
hexshaft("Hex shaft turret pinion (5 mm)", "Z", (PIN_XY[0], PIN_XY[1], 0), PIN_FACE[1] - PIN_SHAFT_L, PIN_FACE[1])
add_cots("Bearing turret pinion (deck)", "bear", Rcols(EX, EY, EZ), (PIN_XY[0], PIN_XY[1], DECK_BOT + 1.5), mount="turret deck (flange under the deck, inside T14)")

# ---------------- Garden ----------------
# left: servo + horn + arm; right: arm on a pivot bracket
R_GS = Rcols(EY, -EZ, -EX)             # spline (+z) -> -X ; body long side up
add_cots("REV-41-3334 servo (Garden)", "servo", Rcols(-EZ, -EY, -EX), (-161.0, G_PIV[0] + 43.6, G_PIV[1]),
         mount="Garden servo bracket (left outer plate)")
add_cots("Servo horn (Garden)", "horn", Rcols(EY, -EX, EZ), (-164.5, G_PIV[0], G_PIV[1]), mount="Garden servo spline")

# ---------------- gate (kicker/indexer) servo ----------------
GATE_SPL = np.array([64.0, 40.0, T[6][1] - 3.0])          # V2.4: servo 4.5 mm lower, room for the REV horn
GATE_BLADE_Z = GATE_SPL[2] + 5.0                          # blade bottom = horn flange face
GATE_OPEN = 90.0                                          # deg, towards -Y (counter-clockwise seen from above)
add_cots("REV-41-3334 servo (Kicker/Gate)", "servo", Rcols(-EX, -EY, EZ), (GATE_SPL[0], GATE_SPL[1] + 43.6, GATE_SPL[2]),
         mount="Gate servo bracket (deck underside)")
add_cots("Servo arm 41-1820 (Gate)", "arm1820", Rcols(EX, EZ, -EY), (GATE_SPL[0], GATE_SPL[1], GATE_BLADE_Z - 3.5), mount="Gate servo spline")

# ---------------- electronics ----------------
R_HUB = Rcols(EZ, EX, EY)              # hub local z (logo face) -> +Y, long side local y -> X
add_cots("REV Control Hub REV-31-1595", "ch", R_HUB, (CH_X - 8.5, (HUB_Y[0] + HUB_Y[1]) / 2 - 82.3, (HUB_Z[0] + HUB_Z[1]) / 2 + 87.5),
         mount="hub corner clips on the rear panel")
add_cots("REV Expansion Hub REV-31-1153", "eh", R_HUB, (EH_X, (HUB_Y[0] + HUB_Y[1]) / 2 - 14.9, (HUB_Z[0] + HUB_Z[1]) / 2),
         mount="hub corner clips on the rear panel")
add_cots("REV 12V Slim Battery REV-31-1302", "batt", np.eye(3), (0.1, BATT["y0"] + 56.8, BATT["z0"] + 11.5), mount="battery cradle + Velcro")
R_SW = Rcols(EY, EZ, EX)               # switch toggle (+z) -> +X (outwards, right side)
SW_T = (170.0, SW["y"] + 0.15, SW["z"] - 5.4)
add_cots("REV-31-1387 switch", "switch", R_SW, SW_T, mount="recessed switch pocket (right outer plate)")

# ---------------- turret COTS ----------------
def tw(u, w, z):
    """turret frame (yaw 0) -> world"""
    return (w, YT + u, z)


MOT_T = {}
for side, sg in (("L", -1), ("R", 1)):
    Rm = R_MOT_PX if sg < 0 else R_MOT_NX
    face = sg * W_MPLATE[1]
    # V2.1: UltraPlanetary output face plate bolted DIRECTLY to the printed gearbox bracket (6x M3 on Ø32),
    # REV-41-1621 removed -> motor 12.7 mm closer to the turret axis. world = R (8.4, y, 28.2) + t
    if sg < 0:
        t = (face + MOT31_PLATE, YT + M[0] - MOT_AX[0], M[1] - MOT_AX[1])
    else:
        t = (face - MOT31_PLATE, YT + M[0] + MOT_AX[0], M[1] - MOT_AX[1])
    MOT_T[side] = (Rm, np.array(t, float))
    add_cots("REV-41-1600 HD Hex 3:1 shooter %s" % side, "mot31", Rm, t, group="turret", mount="6x M3 face mount on gearbox bracket %s" % side)
    on_x_axis("Gear 90T motor %s" % side, "g90", sg * sum(W_GEAR) / 2, YT + M[0], M[1], group="turret", mount="motor shaft %s" % side)
    on_x_axis("Gear 60T flywheel %s" % side, "g60", sg * sum(W_GEAR) / 2, YT + F[0], F[1], group="turret", mount="flywheel shaft")
    # shaft: 10 mm into the UltraPlanetary female hex output (hub front at |X| = 64) -> cheek bearing
    hexshaft("Hex shaft motor %s (5 mm)" % side, "X", (0, YT + M[0], M[1]), sg * (W_MPLATE[0] + 10.0), sg * (W_CHEEK[0] + 1.0), group="turret")
    for nm, (u, z) in (("flywheel", F), ("motor", M), ("feeder", FR)):
        bearing_in_yz_plate("Bearing %s cheek %s" % (nm, side), sg * W_CHEEK[1], YT + u, z, sg < 0, group="turret", mount="cheek %s" % side)
    bearing_in_yz_plate("Bearing hood pivot cheek %s" % side, sg * W_CHEEK[1], YT + PH[0], PH[1], sg < 0, group="turret", mount="cheek %s" % side)
on_x_axis("Gear 60T idler (feeder train)", "g60", sum(W_GEAR) / 2, YT + IDL[0], IDL[1], group="turret", mount="turret idler shaft")
on_x_axis("Gear 60T feeder", "g60", sum(W_GEAR) / 2, YT + FR[0], FR[1], group="turret", mount="feeder shaft")
bearing_in_yz_plate("Bearing idler cheek R", W_CHEEK[1], YT + IDL[0], IDL[1], False, group="turret", mount="cheek R")
bearing_in_yz_plate("Bearing idler gearbox R", W_MPLATE[1], YT + IDL[0], IDL[1], False, group="turret", mount="gearbox bracket R")
hexshaft("Hex shaft flywheel (5 mm)", "X", (0, YT + F[0], F[1]), -(W_GEAR[1] + 1), W_GEAR[1] + 1, group="turret")
hexshaft("Hex shaft feeder (5 mm)", "X", (0, YT + FR[0], FR[1]), -(W_CHEEK[1] + 1), W_GEAR[1] + 1, group="turret")
hexshaft("Hex shaft turret idler (5 mm)", "X", (0, YT + IDL[0], IDL[1]), W_CHEEK[0] + 1.0, W_MPLATE[1] + 1, group="turret")
hexshaft("Hex stub hood pivot L (5 mm)", "X", (0, YT + PH[0], PH[1]), HS_SPL_X + 1.0, -(HOOD_HALF_W + 0.5), group="turret")
hexshaft("Hex stub hood pivot R (5 mm)", "X", (0, YT + PH[0], PH[1]), HOOD_HALF_W + 0.5, W_CHEEK[1] + 1.0, group="turret")
R_FLY = Rcols(-EY, EX, EZ)            # flywheel local y (axis) -> +X
for i, w in enumerate((-12.5, 12.5)):
    add_cots("REV-41-1267 flywheel %d" % (i + 1), "fly", R_FLY, (w, YT + F[0], F[1]), group="turret", mount="flywheel shaft")
for i, w in enumerate((-13.5, 13.5)):
    gecko_at("Gecko feeder %d" % (i + 1), w, YT + FR[0], FR[1], group="turret", mount="feeder shaft")
# hood servo, left cheek, spline coaxial with the hood pivot (spline +z -> +X)
R_HS = Rcols(-EZ, EY, EX)
add_cots("REV-41-3334 servo (Hood)", "servo", R_HS, (HS_SPL_X, YT + PH[0] - 43.6, PH[1]), group="turret", mount="hood servo bracket (left cheek)")
add_cots("Servo horn (Hood)", "horn", R_FLY, (HS_SPL_X + 3.5, YT + PH[0], PH[1]), group="turret", mount="hood servo spline")

# =====================================================================================
#                                   PLATES
# =====================================================================================
BOLTS_CH = [(y, z) for y in (-104, -8, 8, 104) for z in (-16, 16)]
DECK_TABS_Y = [-105.0, 20.0, 150.0]
REAR_TABS_Z = [95.0, 150.0]
# 2026-11-29: inner<->outer tie spacers. The right rear one moved from (150,60) to (140,57): at (150,60) its nut overlapped
# the REV-41-1621 intake bracket and the spacer overlapped the head of the bracket screw at (152,66).
TIES = {-1: ((-60, 165), (60, 175), (150, 60)), 1: ((-60, 165), (60, 175), (140, 57))}
# 2026-11-29: right switch-pocket screw under the sign holder - its head sits in a recess of the holder (back + spacer)
SIGN_RECESS = (SW["y"] - 26, SW["z"] - 21)
SIGN_RECESS_D, SIGN_EAR_D = 6.0, 10.4

# ---------------- outer side plates ----------------
RACE_SCREWS_Y = {-1: (-40.0, 60.0, 160.0), 1: (-40.0, 10.0)}
# V2.8 (2026-12-06): NEW outer plate concept. The V2.7 "three legs" plate (legs hanging between the wheel arches) still lets the
# plate hinge at the leg roots, which is where the cut V2.6 plates cracked. V2.8 has NO legs and NO bottom slots: one continuous
# solid bottom rail (z -27 .. 80) runs from arch to arch and carries all 8 channel bolts; the wheel arches are plain notches
# (D112) that open to the bottom edge, so no narrow neck exists anywhere. Lightening only above the rail: a coarse equilateral
# truss (side 60, rib 14, R8) instead of the small scattered triangles.
ARCH_D = 112.0
RAIL_TOP = 80.0
op = Polygon([(-218, -27), (216, -27), (216, 228), (-130, 228), (-218, 95)])
op = op.difference(circ((-WHEEL_Y, 0), ARCH_D, 64)).difference(circ((WHEEL_Y, 0), ARCH_D, 64))
op = roundify(op, 10, 12)
for side, sg in (("L", -1), ("R", 1)):
    holes, keep = [], []
    for (y, z) in BOLTS_CH:
        holes.append(circ((y, z), M4)); keep.append(circ((y, z), 20))
    for y in DECK_TABS_Y:
        s = sbox(y - 15.1, DECK_BOT - 0.1, y + 15.1, ZD + 0.1); holes.append(s); keep.append(s.buffer(9))
    for z in REAR_TABS_Z:
        s = sbox(209.9, z - 12.6, 210.0 + PLY6 + 0.1, z + 12.6); holes.append(s); keep.append(s.buffer(9))
    # sign holder screws (4x M3) + keep the sign area solid around them
    for (y, z) in SIGN_SCREWS:
        holes.append(circ((y, z), M3)); keep.append(circ((y, z), 14))
    # inner<->outer tie spacers (M3 through)
    ties = TIES[sg]
    for (y, z) in ties:
        holes.append(circ((y, z), M3)); keep.append(circ((y, z), 18))
    # cable raceway screws
    for y in RACE_SCREWS_Y[sg]:
        zc = 196 if sg < 0 else 186
        holes.append(circ((y, zc), M3)); keep.append(circ((y, zc), 14))
    if sg > 0:
        for (y, z) in (T[5], I_R, T[6]):
            holes.append(circ((y, z), BEAR_HOLE)); keep.append(circ((y, z), 26))
        win = rrect(SW["y"], SW["z"], 40, 30, 5); holes.append(win); keep.append(win.buffer(10))
        keep.append(rrect(SW["y"] + 50, SW["z"], 50, 30, 4).buffer(4))            # label pad
        for (y, z) in ((SW["y"] - 26, SW["z"] - 21), (SW["y"] + 26, SW["z"] - 21), (SW["y"] - 26, SW["z"] + 21), (SW["y"] + 26, SW["z"] + 21)):
            holes.append(circ((y, z), M3)); keep.append(circ((y, z), 12))
        # Garden right pivot bracket screws
        holes.append(circ(G_PIV, 5.2)); keep.append(circ(G_PIV, 16))          # V2.4: Garden pivot bolt
        for (y, z) in GP_SCREWS:
            holes.append(circ((y, z), M3)); keep.append(circ((y, z), 14))
    else:
        for (y, z) in GS_SCREWS:
            holes.append(circ((y, z), M3)); keep.append(circ((y, z), 14))
    keep.append(rrect(SIGN['y'], SIGN['z'], SIGN['hold_w'] + 6, SIGN['hold_h'] + 6, 6))   # sign holder footprint stays solid
    keep.append(sbox(-230, -50, 230, RAIL_TOP))      # V2.8: solid bottom rail, no pockets
    pockets = truss(op, keep, L=54, rib=14, edge=16, r=8.0, org=(0, 0), min_area=260.0)
    x0 = CH_X_OUT if sg > 0 else -CH_X_OUT - PLY6
    yz_plate("Outer side plate %s (4 mm plywood)" % side, "ply", x0, PLY6, op, holes + pockets)
report["outer_pockets"] = len(pockets)

# V2.8: glued 4 mm doubler strip on the INNER face of each outer plate along the line between the two wheel arches (z 26..60),
# where the plate could still fold. Grain along Y. Clear of every plate hole (bolts z +-16, ties, screws) - it is only glued.
DBL_Z = (26.0, 60.0)
dbl = sbox(-135.0, DBL_Z[0], 135.0, DBL_Z[1])
dbl = dbl.difference(circ((-WHEEL_Y, 0), ARCH_D + 8, 64)).difference(circ((WHEEL_Y, 0), ARCH_D + 8, 64))
dbl = roundify(dbl, 8, 6)
for side, sg in (("L", -1), ("R", 1)):
    yz_plate("Outer plate doubler %s (4 mm plywood)" % side, "ply", (CH_X_OUT - PLY6) if sg > 0 else -CH_X_OUT, PLY6, dbl, [])
report["outer_doubler"] = dict(z=DBL_Z, bounds=[round(v, 1) for v in dbl.bounds], area=round(dbl.area, 0))

# ---------------- inner plates ----------------
def ramp_under(y):
    """z of the underside of the ramp plywood at world Y"""
    s = (y - surf(0.0)[0]) / t_[0]
    p = surf(min(max(s, S_LIP), S_LINE))
    return p[1] - (PC + PLY4) / math.cos(RAMP)


IP_FLAT_Z = 27.0
ip_bottom = []
for y in np.linspace(-218, 160, 80):
    # 14 mm under the ramp tab slots, flat 3 mm above the Strafer cross channels (top Z 24)
    ip_bottom.append((y, max(-40.0, min(ramp_under(y) - 14.0, IP_FLAT_Z))))
ip = Polygon(ip_bottom + [(160, DECK_BOT), (-130, DECK_BOT), (-218, 105)])
ip = roundify(ip, 8, 5)
for y in DECK_TABS_Y[:2] + [120.0]:
    ip = ip.union(sbox(y - 12, DECK_BOT - 1, y + 12, ZD))
CORR_TIES = ((-60.0, 120.0), (-25.0, 150.0), (90.0, 170.0))      # 3 per side, as in the assembly manual
# ramp tab slots (rotated rectangles in YZ)
def ramp_slot(a):
    p0 = surf(S_LIP + a) - n_ * (PC + PLY4)
    c = p0 + n_ * (PLY4 / 2)
    return Polygon([tuple(c + t_ * dx + n_ * dz) for dx, dz in ((-12.1, -2.1), (12.1, -2.1), (12.1, 2.1), (-12.1, 2.1))])
for side, sg in (("L", -1), ("R", 1)):
    holes, keep = [], []
    for k in range(1, 7):
        holes.append(circ(T[k], BEAR_HOLE)); keep.append(circ(T[k], 28))
    for a in tabs_ramp:
        s = ramp_slot(a); holes.append(s); keep.append(s.buffer(9))
    for (y, z) in TIES[sg]:
        if ip.buffer(-6).contains(Point(y, z)):
            holes.append(circ((y, z), M3)); keep.append(circ((y, z), 18))
    # corridor side-wall tie spacers
    for (y, z) in CORR_TIES:
        holes.append(circ((y, z), M3)); keep.append(circ((y, z), 16))
    if sg > 0:
        holes.append(circ(I_R, BEAR_HOLE)); keep.append(circ(I_R, 28))
        holes.append(circ(M_I, 16.0)); keep.append(circ(M_I, 40))
        for dy in (-28, 28):
            for dz in (-16, 0, 16):
                holes.append(circ((M_I[0] + dy, M_I[1] + dz), M3))
        keep.append(rrect(M_I[0], M_I[1], 72, 48, 6))
    pockets = truss(ip, keep, L=44, rib=11, edge=10)
    x0 = X_INNER[0] if sg > 0 else -X_INNER[1]
    yz_plate("Inner plate %s (4 mm plywood)" % side, "ply", x0, PLY6, ip, holes + pockets)

# ---------------- corridor side walls (4 mm ply, X = +-45..49) ----------------
S_WALL0 = (-85 - FOOT[0]) / t_[0]
wall_s = np.concatenate([np.linspace(S_WALL0, S_LINE, 12), np.linspace(S_LINE, S_ARC, 16)[1:], np.linspace(S_ARC, S_TOP, 6)[1:]])
wall = strip([path(s)[0] for s in wall_s], -(CORR / 2 + PC + 20), 62.0)
RAMP_ALL = strip([path(s)[0] for s in RAMP_PLY_S], -(BR + PC + PLY4), -BR)
RAMP_BELOW = strip([path(s)[0] for s in RAMP_PLY_S], -400.0, -BR + 0.3)
wall = wall.difference(RAMP_BELOW).difference(Polygon([(-400, DECK_BOT), (400, DECK_BOT), (400, 400), (-400, 400)]))
wall = wall.difference(sbox(-400, -400, 400, 31.0))
wall = wall.difference(Polygon([(-400, -400), (-78, -400), (-78, 400), (-400, 400)]))
wall = roundify(largest(wall), 6, 4).difference(RAMP_BELOW.buffer(0.3))
wall = largest(wall)
CORR_WALL = wall
for side, sg in (("L", -1), ("R", 1)):
    holes = [circ(T[k], 8.0) for k in (4, 5)] + [sbox(T[6][0] - 4.0, T[6][1] - 4.0, T[6][0] + 4.0, DECK_BOT + 2.0)]
    assert all(wall.buffer(-4).contains(Point(*p)) for p in CORR_TIES), "corridor tie off the wall"
    holes += [circ(p, M3) for p in CORR_TIES]
    if sg > 0:
        holes.append(sbox(-17, GATE_SPL[2] + 0.5, 55.5, DECK_BOT + 2.0))         # V2.4: horn + the whole 90 deg blade sweep
    x0 = 45.0 if sg > 0 else -49.0
    yz_plate("Corridor wall %s (4 mm plywood)" % side, "ply", x0, PLY4, wall, holes, kind="plywood4")

# ---------------- funnel walls (PETG, on the ramp) ----------------
for side, sg in (("L", -1), ("R", 1)):
    p0 = np.array([sg * 104.5, -145.2]); p1 = np.array([sg * 49.0, -85.0])
    d = (p1 - p0); Lw = np.linalg.norm(d); d /= Lw
    xd = (d[0], d[1], 0.0)
    nrm = np.cross(xd, (0, 0, 1))
    if nrm[0] * sg > 0:      # keep the wall on the outside of the corridor
        pass
    og = np.array([p0[0], p0[1], 0.0])
    if nrm[0] * sg < 0:          # wall body must grow away from the corridor
        og = og - nrm * 4.0
    # the wall is 4 mm thick and angled in plan view: seat its bottom edge on the higher of its two faces
    dy_up = max(0.0, (og[1] - p0[1]), (og[1] - p0[1]) + 4.0 * nrm[1])
    prof = []
    for a in np.linspace(0, Lw, 12):
        y = p0[1] + d[1] * a + dy_up
        prof.append((a, ramp_under(y) + (PC + PLY4) / math.cos(RAMP) + 0.2))
    top = [(a, z + 52) for a, z in reversed(prof)]
    outline = roundify(Polygon(prof + top), 3, 2)
    add_plate("Funnel wall %s (PETG)" % side, "accent", tuple(og), xd, (0, 0, 1), 4.0, outline, kind="petg")

# ---------------- deck ----------------
dk = roundify(sbox(-CH_X_OUT, DECK_Y[0], CH_X_OUT, DECK_Y[1]), 10, 5)
for y in DECK_TABS_Y:
    dk = dk.union(sbox(-CH_X_OUT - PLY6, y - 15, CH_X_OUT + PLY6, y + 15))
holes, keep = [], []
win = circ((0, YT), 2 * RING_STATOR[0], 96); holes.append(win); keep.append(win.buffer(22))
for k in range(8):
    a = 2 * math.pi * (k + 0.5) / 8
    p = (88 * math.sin(a), YT + 88 * math.cos(a)); holes.append(circ(p, M4))
for y in DECK_TABS_Y[:2] + [120.0]:
    for sg in (-1, 1):
        s = sbox(sg * (X_INNER[0] + X_INNER[1]) / 2 - (PLY6 + 0.2) / 2, y - 12.1, sg * (X_INNER[0] + X_INNER[1]) / 2 + (PLY6 + 0.2) / 2, y + 12.1); holes.append(s); keep.append(s.buffer(8))
holes.append(circ(PIN_XY, BEAR_HOLE)); keep.append(circ(PIN_XY, 75))          # REV-41-1326 under the pinion
holes += [circ(q, M3) for q in COREHEX_HOLES]                                 # V2.4: Core Hex, countersink on top
slotC = rrect((PLANE_C - 8.75 + CH_X_OUT + 6) / 2, T[6][0], CH_X_OUT + 6 - (PLANE_C - 8.75), 34, 3); holes.append(slotC); keep.append(slotC.buffer(9))
# stop posts, tray screws, servo/core-hex bracket screws
STOP_POSTS = []
for sg in (-1, 1):
    a = math.radians(sg * 142.0)
    c = (STOP_R * math.sin(a), YT + STOP_R * math.cos(a)); STOP_POSTS.append(c)          # V2.1: R125, round (ring tips R114)
    keep.append(circ(c, 26)); holes.append(circ(c, M3))
for k in range(9):
    a = math.radians(-135 + 270 * k / 8)
    p = (147.5 * math.sin(a), YT + 147.5 * math.cos(a))
    holes.append(circ(p, M3)); keep.append(circ(p, 12))
keep.append(rrect(GATE_SPL[0], GATE_SPL[1], 40, 70, 4))
keep.append(rrect(PIN_XY[0] + 33, PIN_XY[1], 120, 50, 4))
keep.append(Polygon([(-400, 210), (400, 210), (400, 400), (-400, 400)]))
pockets = truss(dk, keep, L=52, rib=12, edge=12)
xy_plate("Turret deck (4 mm plywood)", "ply", DECK_BOT, PLY6, dk, holes + pockets)

# ---------------- rear electronics panel ----------------
# V2.1: ports sit on BOTH X edges of each hub (CH: 4x JST-VH + 4x JST-PH + 2x XT30 towards the EH,
# 14x JST-PH towards the left plate; EH mirrored) - measured in the REV models. The panel is now a frame:
# uprights 10 mm, bottom rail 26.5 mm, top rail 14 mm, ONE window X +-170 / Z 82.5..175 that clears every
# port edge by 12 mm (hub edges at X +-15 / +-158) and the whole logo face incl. the status LED.
rp_ = roundify(sbox(-CH_X_OUT, RP_Z[0], CH_X_OUT, RP_Z[1]), 8, 4)
for z in REAR_TABS_Z:
    rp_ = rp_.union(sbox(-CH_X_OUT - PLY6, z - 12.5, CH_X_OUT + PLY6, z + 12.5))
HZ = (HUB_Z[0] + HUB_Z[1]) / 2
HUB_HALF = (71.5, 51.5)                                         # REV hub housing half sizes (X, Z), measured: X 15..158, Z 70..173
RP_WINDOW = rrect(0.0, (RP_WIN["z0"] + RP_WIN["z1"]) / 2, 2 * RP_WIN["x"], RP_WIN["z1"] - RP_WIN["z0"], 5)
holes = [RP_WINDOW]
CLIP_SCREWS = []
for hx in (CH_X, EH_X):
    for dx in (-1, 1):
        CLIP_SCREWS += [(hx + dx * (HUB_HALF[0] - 8.0), HUB_Z[0] - 4.0), (hx + dx * (HUB_HALF[0] - 8.0), HUB_Z[1] + 7.0)]
holes += [circ(p, M3) for p in CLIP_SCREWS]
xz_plate("Rear electronics panel (4 mm plywood)", "ply", 210.0, PLY6, rp_, holes)
report["rear_panel"] = dict(window=[-RP_WIN["x"], RP_WIN["x"], RP_WIN["z0"], RP_WIN["z1"]], upright=CH_X_OUT - RP_WIN["x"],
                            bottom_rail=RP_WIN["z0"] - RP_Z[0], top_rail=RP_Z[1] - RP_WIN["z1"],
                            margin_outer=RP_WIN["x"] - (EH_X + HUB_HALF[0]), gap_between_hubs=2 * (EH_X - HUB_HALF[0]),
                            margin_top=RP_WIN["z1"] - HUB_Z[1], hub_face_visible_z=[RP_WIN["z0"], HUB_Z[1]])

# ---------------- battery shelf + cradle ----------------
bs = roundify(sbox(-60, -20, 60, 205), 8, 4)
holes = [circ((x, y), M4) for x in (-56, -8, 8, 56) for y in (-8, 8, 160, 176)]
holes += [rrect(0, 22, 40, 16, 4), rrect(0, 120, 70, 30, 6)]
xy_plate("Battery shelf (4 mm plywood)", "ply", CH_HALF_H, PLY6, bs, holes)
cz0 = CH_HALF_H + PLY6
cr = sbox(-48.5, 51.5, 48.5, 205).difference(sbox(-45.8, 54.6, 45.6, 205.1))
cr = cr.difference(sbox(-60, 92, 60, 112)).difference(sbox(-60, 152, 60, 172))      # Velcro strap windows
for g in (cr.geoms if hasattr(cr, "geoms") else [cr]):
    xy_plate("Battery cradle segment (PETG)", "accent", cz0, 16.0, g.simplify(0.01), kind="petg")

# ---------------- sign holders (back plate / U-spacer / front lip) + signs with team number ----------------
SIGN_TEXTS = []
for side, sg in (("L", -1), ("R", 1)):
    outer = rrect(SIGN["y"], SIGN["z"], SIGN["hold_w"], SIGN["hold_h"], 6).union(circ(SIGN_RECESS, SIGN_EAR_D))
    scr = [circ(p, M3) for p in SIGN_SCREWS]
    recess = circ(SIGN_RECESS, SIGN_RECESS_D)
    xb = CH_X_OUT + PLY6 if sg > 0 else -(CH_X_OUT + PLY6) - 2.0
    xs_ = CH_X_OUT + PLY6 + 2.0 if sg > 0 else -(CH_X_OUT + PLY6) - 4.4
    xl = CH_X_OUT + PLY6 + 4.4 if sg > 0 else -(CH_X_OUT + PLY6) - 6.4
    yz_plate("ROBOT SIGN holder back %s (PETG)" % side, "accent", xb, 2.0, outer, scr + [recess], kind="petg")
    u = outer.difference(rrect(SIGN["y"], SIGN["z"], SIGN["w"] + 2, SIGN["h"] + 2, 3)).difference(
        sbox(SIGN["y"] - SIGN["w"] / 2 - 1, SIGN["z"], SIGN["y"] + SIGN["w"] / 2 + 1, SIGN["z"] + 100))
    for g in (u.geoms if hasattr(u, "geoms") else [u]):
        yz_plate("ROBOT SIGN holder spacer %s (PETG)" % side, "accent", xs_, 2.4, g.buffer(-1).buffer(1), [h for h in scr + [recess] if g.contains(h)], kind="petg")
    yz_plate("ROBOT SIGN holder lip %s (PETG)" % side, "accent", xl, 2.0, outer, [rrect(SIGN["y"], SIGN["z"], SIGN["win_w"], SIGN["win_h"], 4)] + scr, kind="petg")
    xsg = CH_X_OUT + PLY6 + 2.2 if sg > 0 else -(CH_X_OUT + PLY6) - 4.2
    yz_plate("ROBOT SIGN %s (red, 2 mm PLA)" % side, "red", xsg, 2.0, rrect(SIGN["y"], SIGN["z"], SIGN["w"], SIGN["h"], 3), kind="pla")
    face = xsg + 2.0 if sg > 0 else xsg
    # text plane: normal points outwards, x-axis = viewer's right
    SIGN_TEXTS.append(dict(name="ROBOT SIGN %s digits %s (white PLA)" % (side, TEAM), text=TEAM, origin=[R2(face), SIGN["y"], SIGN["z"]],
                           normal=[float(sg), 0.0, 0.0], xDir=[0.0, float(sg), 0.0], height=SIGN["digit_h"], t=0.6, color=COL["white"]))

# ---------------- switch pocket ----------------
pocket_floor = rrect(SW["y"], SW["z"], 52, 42, 5)
holes = [rrect(SW["y"], SW["z"], 27.5, 10.6, 0)]
holes += [circ((SW["y"] + dy, SW["z"] + dz), M3) for dy in (-26, 26) for dz in (-21, 21)]
yz_plate("Switch pocket floor (PETG)", "accent", SW_T[0] - 2.5, 4.0, pocket_floor, holes, kind="petg")
wall_ring = rrect(SW["y"], SW["z"], 52, 42, 5).difference(rrect(SW["y"], SW["z"], 40, 30, 5))
yz_plate("Switch pocket wall (PETG)", "accent", SW_T[0] + 1.5, CH_X_OUT - SW_T[0] - 1.5, wall_ring, [circ((SW["y"] + dy, SW["z"] + dz), M3) for dy in (-26, 26) for dz in (-21, 21)], kind="petg")
yz_plate("MAIN POWER SWITCH label plate (PETG)", "white", CH_X_OUT + PLY6, 1.2, rrect(SW["y"] + 50, SW["z"], 48, 26, 4), kind="petg")

# ---------------- hub corner clips ----------------
# V2.1: L-cups hug the hub corners only (arms 16 mm, so the X-edge port rows Z 84.8..158.8 stay free),
# 3 mm front lip holds the hub against the panel, bottom/top wall 8/10 mm takes the M3 from the panel rail
for hx in (CH_X, EH_X):
    HZ = (HUB_Z[0] + HUB_Z[1]) / 2
    Hr = rrect(hx, HZ, 2 * HUB_HALF[0] + 0.4, 2 * HUB_HALF[1] + 0.4, 0)
    Hin = rrect(hx, HZ, 2 * HUB_HALF[0] - 8, 2 * HUB_HALF[1] - 8, 0)
    for dx in (-1, 1):
        for dz in (-1, 1):
            cx, cz = hx + dx * HUB_HALF[0], HZ + dz * HUB_HALF[1]
            wz = 8.0 if dz < 0 else 10.0
            xs = sorted((cx - dx * 16.0, cx + dx * 4.0)); zs = sorted((cz - dz * 16.0, cz + dz * wz))
            env = sbox(xs[0], zs[0], xs[1], zs[1])
            wall = roundify(env, 2, 0.5).difference(Hr)
            lip = roundify(env, 2, 0.5).difference(Hin)
            xz_plate("Hub corner clip (PETG)", "accent", HUB_Y[0], HUB_Y[1] - HUB_Y[0], largest(wall), kind="petg")
            xz_plate("Hub corner clip (PETG)", "accent", HUB_Y[0] - 3.0, 3.0, largest(lip), kind="petg")
            PLATES[-1]["joinPrev"] = True

# ---------------- raceways ----------------
for side, sg in (("L", -1), ("R", 1)):
    zc = 196 if sg < 0 else 186
    y1 = 175 if sg < 0 else 50
    x0 = -CH_X_OUT if sg < 0 else CH_X_OUT - 14
    ring = sbox(-60, zc - 8, y1, zc + 8).difference(sbox(-61, zc - 6, y1 + 1, zc + 6))
    # V2.3: 2 mm floor against the side plate carries the M3 screws; the two walls are printed on it
    yz_plate("Cable raceway %s (PETG)" % side, "petg_dark", -CH_X_OUT if sg < 0 else CH_X_OUT - 2.0, 2.0, sbox(-60, zc - 8, y1, zc + 8),
             [circ((y, zc), M3) for y in RACE_SCREWS_Y[sg]], kind="petg")
    for g in (ring.geoms if hasattr(ring, "geoms") else [ring]):
        yz_plate("Cable raceway %s (PETG)" % side, "petg_dark", x0, 14.0, g, kind="petg")
        PLATES[-1]["joinPrev"] = True

# ---------------- tie spacers inner<->outer, inner<->corridor walls ----------------
# V2.6 (kit only): no M3x75/M3x80 - the printed spacer is Ø10 with a captive M3 nyloc pocket 12 mm from each end;
# one kit M3x20 through each plywood plate into it.
TIE_R = 5.0
for sg in (-1, 1):
    for (y, z) in TIES[sg]:
        if ip.buffer(-6).contains(Point(y, z)):
            cyl("Tie spacer (PETG, M3 through)", "petg_dark", (sg * X_INNER[1], y, z), (sg * CH_X_OUT, y, z), TIE_R)
    for (y, z) in CORR_TIES:
        if CORR_WALL.buffer(-4).contains(Point(y, z)):
            cyl("Tie spacer (PETG, M3 through)", "petg_dark", (sg * 49.0, y, z), (sg * X_INNER[0], y, z), TIE_R)

# ---------------- Core Hex face mount, gate servo bracket ----------------
# V2.4: the Core Hex bolts to the deck through its own 6 x M3 pattern (REV-41-1300 drawing: Ø16 round the hex bore,
# tapped face at Z 209.91): 6 countersunk M3x10 from the deck top, 1.1 mm printed spacer under the deck.
xy_plate("Core Hex face spacer (PETG)", "accent", DECK_BOT - CORE_SP, CORE_SP, circ(PIN_XY, 22.0, 64),
         [circ(PIN_XY, 10.0, 48)] + [circ(q, M3) for q in COREHEX_HOLES], kind="petg")
gf = GATE_SPL[2] - 14.3
# one printed part: servo plate + web + top flange; the flange is clamped under the deck by 2 of the 8 ring bolts (M4x25)
gb = sbox(GATE_SPL[0] - 13.5, GATE_SPL[1] - 39, 90.0, GATE_SPL[1] + 42).difference(
    sbox(GATE_SPL[0] - 11.8, GATE_SPL[1] - 37.4 + 13, GATE_SPL[0] + 11.8, GATE_SPL[1] + 37.4 - 3))
xy_plate("Gate servo bracket (PETG)", "accent", gf - 4.0, 4.0, largest(gb),
         [circ((GATE_SPL[0] + dx, GATE_SPL[1] + 43.6 - dy), M3) for dx in (-5, 5) for dy in (8.7, 58.2)], kind="petg")
yz_plate("Gate servo bracket (PETG)", "accent", 85.0, 5.0, sbox(14.0, gf - 0.5, 66.0, DECK_BOT - 3.0), kind="petg")
PLATES[-1]["joinPrev"] = True
xy_plate("Gate servo bracket (PETG)", "accent", DECK_BOT - 3.5, 3.5, roundify(sbox(77.0, 0.0, 90.0, 80.0), 2, 1),
         [circ(q, M4) for q in GATE_BOLTS], kind="petg")
PLATES[-1]["joinPrev"] = True
# gate blade (closed, across the shaft): screwed to the horn with 2 x M3 on its Ø16 pattern
blade = unary_union([circ(GATE_SPL[:2], 23.0, 64), sbox(10.0, GATE_SPL[1] - 7, GATE_SPL[0], GATE_SPL[1] + 7)])
blade = blade.buffer(-2, quad_segs=4).buffer(2, quad_segs=4)
xy_plate("Gate blade (PETG)", "accent", GATE_BLADE_Z, 3.0, blade,
         [circ(GATE_SPL[:2], 6.0)] + [circ((GATE_SPL[0] + dx, GATE_SPL[1]), M3) for dx in (-8.0, 8.0)], kind="petg")

# ---------------- Garden arms, crossbar, brackets ----------------
arm = LineString([tuple(G_PIV), (G_PIV[0], G_PIV[1] + G_LEN)]).buffer(11, cap_style=1, quad_segs=6).union(circ(G_PIV, 26.0, 64))
HORN_HOLES = [(8.0 * math.cos(math.radians(a)), 8.0 * math.sin(math.radians(a))) for a in (30, 150, 210, 330)]   # REV-41-1828 drawing
for side, sg in (("L", -1), ("R", 1)):
    x0 = X_GARM[0] if sg > 0 else -X_GARM[1]
    yz_plate("Garden arm %s (4 mm plywood)" % side, "ply", x0, PLY6, arm,
             [circ(G_PIV, 5.2)] + [circ((G_PIV[0] + dy, G_PIV[1] + dz), M3) for dy, dz in (HORN_HOLES if sg < 0 else [])]
             + [circ((G_PIV[0], G_PIV[1] + G_LEN - 6), M3), circ((G_PIV[0], G_PIV[1] + G_LEN - 20), M3)])
xz_plate("Garden sweeper bar (4 mm plywood)", "ply", G_PIV[0] - 3.0 + (6.0 - PLY6), PLY6, roundify(sbox(-X_GARM[0], G_PIV[1] + G_LEN - 24, X_GARM[0], G_PIV[1] + G_LEN), 4, 2), [])
# V2.5: scoop lip = TRIANGULAR WEDGE (sketch 55 x 15 mm: steep leg 15 mm, gentle leg 40 mm, height 15 mm). The gentle slope starts at the
# bar tip and the apex is 15 mm from the steep end, so Pollen/Nectar rides up the long slope and drops over the steep side (toward the intake).
# Profile is in the arm plane (stowed pose: Y,Z), extruded along X in two halves (154 mm each, clear of the corner brackets at |X| 156..168).
GW_BASE, GW_LONG, GW_H, GW_TIP = 55.0, 40.0, 15.0, 1.2
GW_SIDE = os.environ.get("GARDEN_WEDGE_SIDE", "back")                       # "back" = robot side of the bar (face that points up when deployed)
_gw_y = G_PIV[0] - 3.0 + (6.0 - PLY6) + (PLY6 if GW_SIDE == "back" else 0.0)  # bar face plane
_gw_s = 1.0 if GW_SIDE == "back" else -1.0
_gw_zt = G_PIV[1] + G_LEN                                                   # tip end of the bar
_gw_z0 = _gw_zt - GW_BASE                                                   # steep end
_gw = Polygon([(_gw_y, _gw_z0), (_gw_y + _gw_s * GW_H, _gw_z0 + (GW_BASE - GW_LONG)),
               (_gw_y + _gw_s * GW_TIP, _gw_zt), (_gw_y, _gw_zt)])
for _nm, _x0 in (("A", 0.0), ("B", -154.0)):
    yz_plate("Garden scoop lip wedge %s (PETG)" % _nm, "accent", _x0, 154.0, roundify(_gw, 0.4, 0.4), [], kind="petg")
for sg in (-1, 1):
    block("Garden bar corner bracket (PETG)", "accent", (sg * X_GARM[0] - (12 if sg > 0 else 0), G_PIV[0] + 3, G_PIV[1] + G_LEN - 24),
          (sg * X_GARM[0] + (0 if sg > 0 else 12), G_PIV[0] + 12, G_PIV[1] + G_LEN - 4), r=1.0)
# right pivot bracket (on the right outer plate) and left servo bracket
# V2.4: boss and bracket are one printed part; the M5x25 pivot bolt goes through arm, bracket and side plate (nyloc outside)
gp = unary_union([rrect(G_PIV[0] + 4, G_PIV[1], 24, 16, 3), sbox(G_PIV[0] + 16, G_PIV[1] + 8, G_PIV[0] + 44, G_PIV[1] + 58),
                  Polygon([(G_PIV[0] + 6, G_PIV[1] + 6), (G_PIV[0] + 16, G_PIV[1] - 6), (G_PIV[0] + 30, G_PIV[1] + 10), (G_PIV[0] + 18, G_PIV[1] + 24)])])
yz_plate("Garden pivot bracket R (PETG)", "accent", X_GARM[1], CH_X_OUT - X_GARM[1], roundify(gp, 2, 3),
         [circ(G_PIV, 5.2)] + [circ(q, 2.7) for q in GP_SCREWS], kind="petg")
cyl("Garden pivot pin R (M3x35 + REV surgical tubing)", "steel", (X_GARM[0] - 1, G_PIV[0], G_PIV[1]), (CH_X_OUT + PLY6 + 5.0, G_PIV[0], G_PIV[1]), 2.5, kind="steel")
gsx = -146.7
gs = sbox(G_PIV[0] - 20, 38, G_PIV[0] + 50, 82).difference(sbox(G_PIV[0] + 43.6 - 54.9, 49.4, G_PIV[0] + 43.6 - 12.1, 70.6))
yz_plate("Garden servo bracket plate (PETG)", "accent", gsx, 4.0, largest(gs),
         [circ((G_PIV[0] + 43.6 - yy, G_PIV[1] + dz), M3) for yy in (8.7, 58.2) for dz in (-5, 5)], kind="petg")
block("Garden servo bracket leg (PETG)", "accent", (-CH_X_OUT, G_PIV[0] + 40, 38), (gsx, G_PIV[0] + 50, 90), r=1.0)

# =====================================================================================
#                                   TURRET
# =====================================================================================
# V2.6 (kit only, no steel balls): printed PLAIN slewing ring. Rotor (outside) has an inner lip R92..97.5 at ZD+2..ZD+5;
# the lip is captured between the flat lower stator ring (ZD..ZD+2, R80..106 - the rotor also rests on it) and the upper
# stator (ZD+5.4..ZD+14) whose spigot (R80..91.6, ZD+2..ZD+5.4) guides it radially. Clearances 0.4 mm. 8 x M3x20 (kit)
# through upper + lower + deck, nyloc under the deck; set the gear mesh before tightening (the deck holes are M4).
LIP = dict(r0=92.0, z0=ZD + 2.0, z1=ZD + 5.0)
SPIG_R, UP_Z0 = 91.6, ZD + 5.4
RING_BOLTS = [(88 * math.sin(2 * math.pi * (k + .5) / 8), YT + 88 * math.cos(2 * math.pi * (k + .5) / 8)) for k in range(8)]
xy_plate("Turret ring stator lower (PETG)", "accent", ZD, 2.0,
         circ((0, YT), 212.0, 160).difference(circ((0, YT), 2 * RING_STATOR[0], 160)), [circ(q, M3) for q in RING_BOLTS], group="chassis", kind="petg")
xy_plate("Turret ring stator upper (PETG)", "accent", UP_Z0, STATOR_Z[1] - UP_Z0,
         circ((0, YT), 2 * RING_STATOR[1], 160).difference(circ((0, YT), 2 * RING_STATOR[0], 160)), [circ(q, M3) for q in RING_BOLTS], group="chassis", kind="petg")
xy_plate("Turret ring stator upper (PETG)", "accent", ZD + 2.0, UP_Z0 - ZD - 2.0,
         circ((0, YT), 2 * SPIG_R, 160).difference(circ((0, YT), 2 * RING_STATOR[0], 160)), [circ(q, M3) for q in RING_BOLTS], group="chassis", kind="petg")
PLATES[-1]["joinPrev"] = True
rot = involute_gear(RING_M, RING_Z, (0, YT), phase_deg=-90 + 180.0 / RING_Z)
rot = Polygon(rot.exterior.coords, [list(circ((0, YT), 2 * RING_ROTOR_IN, 160).exterior.coords)])
xy_plate("Turret ring rotor + gear m2 z112 (PETG)", "accent", ROTOR_Z[0], ROTOR_Z[1] - ROTOR_Z[0], Polygon(rot.exterior.coords),
         [circ((0, YT), 2 * RING_ROTOR_IN, 160)] + [circ((103.5 * math.sin(2 * math.pi * k / 8), YT + 103.5 * math.cos(2 * math.pi * k / 8)), 2.9) for k in range(8)],
         group="turret", kind="petg")
xy_plate("Turret ring rotor + gear m2 z112 (PETG)", "accent", LIP["z0"], LIP["z1"] - LIP["z0"],
         circ((0, YT), 2 * RING_ROTOR_IN + 2.0, 160).difference(circ((0, YT), 2 * LIP["r0"], 160)), group="turret", kind="petg")
PLATES[-1]["joinPrev"] = True
# pinion teeth thinned (backlash 0.4) - the plain ring has 0.4 mm radial play
pin = involute_gear(RING_M, PIN_Z, tuple(PIN_XY), phase_deg=90.0, backlash=0.4)
xy_plate("Turret pinion m2 z30 (PETG)", "accent", PIN_FACE[0], PIN_FACE[1] - PIN_FACE[0], pin, [Polygon([(PIN_XY[0] + 2.98 * math.cos(math.pi / 3 * k + math.pi / 6), PIN_XY[1] + 2.98 * math.sin(math.pi / 3 * k + math.pi / 6)) for k in range(6)])], kind="petg")
HEXQ = lambda c: Polygon([(c[0] + 2.98 * math.cos(math.pi / 3 * k + math.pi / 6), c[1] + 2.98 * math.sin(math.pi / 3 * k + math.pi / 6)) for k in range(6)])
# thrust "washer" = REV-41-1324 3 mm + REV-41-1325 1.5 mm hex spacers (OD 8) on the bearing inner race (bearing top ZD-0.5)
PX, PY = float(PIN_XY[0]), float(PIN_XY[1])
hex_ring("REV-41-1324 hex spacer 3 mm (pinion)", "petg_dark", "Z", (PX, PY), ZD - 0.5, ZD + 2.5, 4.0)
hex_ring("REV-41-1325 hex spacer 1.5 mm (pinion)", "petg_dark", "Z", (PX, PY), ZD + 2.5, PIN_FACE[0], 4.0)
# top end: 1.5 mm spacer as washer + M3x8 cap; bottom end: 15 + 3 mm spacers under the Core Hex hub, 1.5 mm washer, M3x8 cap
hex_ring("REV-41-1325 hex spacer 1.5 mm (pinion shaft top)", "petg_dark", "Z", (PX, PY), PIN_FACE[1], PIN_FACE[1] + 1.5, 4.0)
cyl("M3x8 cap screw (pinion shaft top)", "steel", (PX, PY, PIN_FACE[1] + 1.5), (PX, PY, PIN_FACE[1] + 4.5), 2.75, kind="hardware")
_zb = CH_BOT
for L_, nm in ((15.0, "REV-41-1323 hex spacer 15 mm"), (3.0, "REV-41-1324 hex spacer 3 mm"), (1.5, "REV-41-1325 hex spacer 1.5 mm")):
    hex_ring("%s (pinion shaft bottom)" % nm, "petg_dark", "Z", (PX, PY), _zb, _zb - L_, 4.0)
    _zb -= L_
cyl("M3x8 cap screw (pinion shaft bottom)", "steel", (PX, PY, _zb), (PX, PY, _zb - 3.0), 2.75, kind="hardware")
report["pinion_shaft"] = dict(top=R2(PIN_FACE[1]), bottom_end=R2(PIN_FACE[1] - PIN_SHAFT_L), stack_bottom=R2(CH_BOT - sum(PIN_STACK)))
# the 6 Core Hex cap screw heads on the deck top (heads sit 0.25 mm into the countersinks made for V2.4)
for q in COREHEX_HOLES:
    cyl("M3x11 cap screw head (Core Hex)", "steel", (q[0], q[1], ZD), (q[0], q[1], ZD + 3.0), 2.75, kind="hardware")
# throat sleeve inside the stator (front half) + ribs
th = circ((0, YT), 85, 96).difference(circ((0, YT), 79, 96)).difference(Polygon([(-200, YT + 18), (200, YT + 18), (200, 300), (-200, 300)]))
for a in (-60, 60, 180):
    ar = math.radians(a)
    th = th.union(LineString([(40 * math.sin(ar), YT + 40 * math.cos(ar)), (76.5 * math.sin(ar), YT + 76.5 * math.cos(ar))]).buffer(2))
xy_plate("Throat sleeve (PETG)", "accent", ZD, TPLATE_Z[0] - 1.2 - ZD, largest(th), kind="petg")
# stop posts + cable tray
for c in STOP_POSTS:
    xy_plate("Turret stop post (PETG)", "accent", ZD, 14.0, circ(c, 14.0, 40), [circ(c, M3)], kind="petg")
tray = Polygon()
pts_o = [(160 * math.sin(math.radians(a)), YT + 160 * math.cos(math.radians(a))) for a in np.linspace(-135, 135, 91)]
pts_i = [(135 * math.sin(math.radians(a)), YT + 135 * math.cos(math.radians(a))) for a in np.linspace(135, -135, 91)]
tray_floor = Polygon(pts_o + pts_i)
xy_plate("Cable tray floor (PETG)", "petg_dark", ZD, 2.0, tray_floor,
         [circ((147.5 * math.sin(math.radians(-135 + 270 * k / 8)), YT + 147.5 * math.cos(math.radians(-135 + 270 * k / 8))), M3) for k in range(9)], kind="petg")
for R0, R1 in ((135, 137), (158, 160)):
    po = [(R1 * math.sin(math.radians(a)), YT + R1 * math.cos(math.radians(a))) for a in np.linspace(-135, 135, 91)]
    pi = [(R0 * math.sin(math.radians(a)), YT + R0 * math.cos(math.radians(a))) for a in np.linspace(135, -135, 91)]
    xy_plate("Cable tray wall (PETG)", "petg_dark", ZD + 2.0, 12.0, Polygon(po + pi), kind="petg")

# turret plate
tp = circ((0, YT), 2 * TPLATE_R, 128)
holes = [circ((0, YT), 82, 64)]
holes += [circ((103.5 * math.sin(2 * math.pi * k / 8), YT + 103.5 * math.cos(2 * math.pi * k / 8)), M3) for k in range(8)]
CHEEK_TABS_U = [-58.0, 58.0]                      # V2.3: two 36 mm tabs (same 72 mm of contact as 3 x 24)
CHEEK_TAB_HALF = 18.0
for sg in (-1, 1):
    for u in CHEEK_TABS_U:
        holes.append(sbox(sg * (W_CHEEK[0] + W_CHEEK[1]) / 2 - (PLY6 + 0.2) / 2, YT + u - CHEEK_TAB_HALF - 0.1, sg * (W_CHEEK[0] + W_CHEEK[1]) / 2 + (PLY6 + 0.2) / 2, YT + u + CHEEK_TAB_HALF + 0.1))
DOG_SCREWS = [(sx * 30.75, YT + 95.0) for sx in (-1, 1)]
for q in DOG_SCREWS:
    holes.append(circ(q, M3))
keep = [h.buffer(8) for h in holes[:1]] + [sbox(-60, YT - 75, 60, YT + 75)]
pockets = truss(tp, keep + [h.buffer(7) for h in holes[1:]], L=40, rib=11, edge=10)
xy_plate("Turret plate (4 mm plywood)", "ply", TPLATE_Z[0], PLY6, tp, holes + pockets, group="turret")
# dog + cable arm
# V2.1: flywheel (|x| < 25) hangs 1.2 mm over the dog at Y > YT+100 only -> screws moved to side lugs at |x| 25.5..36
dog = unary_union([sbox(-10, YT + 100, 10, YT + 138), sbox(-36, YT + 100, 36, YT + 106), sbox(25.5, YT + 89, 36, YT + 106), sbox(-36, YT + 89, -25.5, YT + 106)])
xy_plate("Turret dog + cable arm (PETG)", "accent", TPLATE_Z[1], 6.0, roundify(dog, 4, 2), [circ(q, M3) for q in DOG_SCREWS], group="turret", kind="petg")
block("Turret dog finger (PETG)", "accent", (-7, YT + 116, ZD + 4), (7, YT + 130, TPLATE_Z[1]), group="turret", r=1.5)

REAR_STANDOFF = (YT - 76.0, TPLATE_Z[1] + 10.0)   # clear of the feeder wheels and the hood servo bracket
# cheeks (u, z) -> world (Y, Z)
ck = Polygon([(-84, TPLATE_Z[1]), (142, TPLATE_Z[1]), (142, 300), (112, F[1] + 52), (50, F[1] + 58), (-10, F[1] + 52), (-62, PH[1] + 22), (-84, PH[1] + 22)])
ck = Polygon([(YT + u, z) for u, z in ck.exterior.coords])
ck = roundify(ck, 8, 5)
for u in CHEEK_TABS_U:
    ck = ck.union(sbox(YT + u - CHEEK_TAB_HALF, TPLATE_Z[0], YT + u + CHEEK_TAB_HALF, TPLATE_Z[1] + 1))
for side, sg in (("L", -1), ("R", 1)):
    holes, keep = [], []
    for (u, z) in (F, M, FR, PH):
        holes.append(circ((YT + u, z), BEAR_HOLE)); keep.append(circ((YT + u, z), 26))
    if sg > 0:
        holes.append(circ((YT + IDL[0], IDL[1]), BEAR_HOLE)); keep.append(circ((YT + IDL[0], IDL[1]), 26))
    SPACERS = [(YT + 128, TPLATE_Z[1] + 14.0), REAR_STANDOFF, (YT + M[0], M[1] + 42.0), (YT + M[0] + 40.0, M[1] - 20.0)]
    for p in SPACERS:
        holes.append(circ(p, M3)); keep.append(circ(p, 16))
    for z in (250.0, 275.0):
        for uu in (-37.5, 39.5):
            holes.append(circ((YT + uu, z), M3)); keep.append(circ((YT + uu, z), 12))
    if sg < 0:
        for (u, z) in ((PH[0] - 30, PH[1] + 12), (PH[0] - 30, PH[1] - 12)):
            holes.append(circ((YT + u, z), M3)); keep.append(circ((YT + u, z), 12))
    keep.append(Polygon([(YT - 50, F[1] + 60), (YT + 120, F[1] + 60), (YT + 120, 500), (YT - 50, 500)]))
    pockets = truss(ck, keep, L=40, rib=10, edge=9)
    x0 = W_CHEEK[0] if sg > 0 else -W_CHEEK[1]
    yz_plate("Shooter cheek %s (4 mm plywood)" % side, "ply", x0, PLY6, ck, holes + pockets, group="turret")
    # gearbox bracket (motor plate) with three spacer columns to the cheek
    mp = rrect(YT + M[0], M[1] + 2, 78, 52, 8)
    if sg > 0:
        mp = mp.union(LineString([(YT + M[0], M[1]), (YT + IDL[0], IDL[1])]).buffer(16)).union(circ((YT + IDL[0], IDL[1]), 32))
    GBS = [(YT + M[0], M[1] + 42.0), (YT + M[0] + 40.0, M[1] - 20.0)]
    for p in GBS:
        mp = mp.union(LineString([(YT + M[0], M[1]), p]).buffer(10)).union(circ(p, 10))
    mp = roundify(largest(mp), 6, 4)
    # Ø24 clearance for the rotating Ø22 output hub + 6x M3 clearance on the UltraPlanetary Ø32 face pattern
    Rm_, t_m = MOT_T[side]
    holes = [circ((YT + M[0], M[1]), 24.0, 64)]
    for lx, lz in UP_FACE_HOLES:
        q = Rm_ @ np.array([lx, MOT31_PLATE, lz]) + t_m
        holes.append(circ((q[1], q[2]), M3))
    if sg > 0:
        holes.append(circ((YT + IDL[0], IDL[1]), BEAR_HOLE))
    x0 = W_MPLATE[0] if sg > 0 else -W_MPLATE[1]
    yz_plate("Gearbox bracket %s (PETG)" % side, "accent", x0, W_MPLATE[1] - W_MPLATE[0], mp, holes, group="turret", kind="petg")
    for p in GBS:
        a0, a1 = (W_CHEEK[1], W_MPLATE[0]) if sg > 0 else (-W_MPLATE[0], -W_CHEEK[1])
        cyl("Gearbox spacer column (PETG)", "accent", (a0, p[0], p[1]), (a1, p[0], p[1]), 4.5, group="turret")
# turret standoffs between cheeks (2x REV M3 standoff 40 mm, coupled)
for p in ((YT + 128, TPLATE_Z[1] + 14.0), REAR_STANDOFF):
    cyl("M3 standoff pair 2x40 mm (REV-41-1492)", "steel", (-W_CHEEK[0], p[0], p[1]), (W_CHEEK[0], p[0], p[1]), 3.0, group="turret", kind="cots")
# back wall + front guide (XZ plates between cheeks)
bw = sbox(-W_CHEEK[0], TPLATE_Z[1], W_CHEEK[0], F[1] - 10.0).difference(sbox(-28, FR[1] - 25, 28, FR[1] + 25))
for g in (bw.geoms if hasattr(bw, "geoms") else [bw]):
    xz_plate("Back wall (PETG)", "accent", YT - BR - 4.0, 4.0, g, group="turret", kind="petg")
FG_TOP = F[1] - math.sqrt(FLY_R ** 2 - (RB - 41.5) ** 2) - 2.5
xz_plate("Front guide (PETG)", "accent", YT + 37.5, 4.0, roundify(sbox(-W_CHEEK[0], TPLATE_Z[1], W_CHEEK[0], FG_TOP), 2, 1), group="turret", kind="petg")
# V2.1 hood: smooth cylindrical shell concentric with the flywheel axle F (true sketch arcs), 1.5 mm PC liner
# on the inside (working radius = FLY_R + 62 -> 9 mm compression of the 71 mm POLLEN), 5 longitudinal ribs and
# 2 integral pivot lugs on the outside; one printed part.
def hp(R, phi):
    a = math.radians(phi)
    return (R2(YT + F[0] - R * math.cos(a)), R2(F[1] + R * math.sin(a)))


def arc_band(r0, r1, p0, p1):
    """closed outline (list form with arc elements [x, y, mid_x, mid_y]) of an annular sector around F"""
    pm = (p0 + p1) / 2
    A, M1, B = hp(r0, p0), hp(r0, pm), hp(r0, p1)
    C, M2, Dd = hp(r1, p1), hp(r1, pm), hp(r1, p0)
    return [[A[0], A[1], M1[0], M1[1]], [B[0], B[1]], [C[0], C[1], M2[0], M2[1]], [Dd[0], Dd[1]]]


HOOD_SHAPE = Polygon([hp(r, ph) for r, ph in [(HOOD_RIN, p) for p in np.linspace(HOOD_PHI0, HOOD_PHI1, 40)] +
                      [(HOOD_ROUT, p) for p in np.linspace(HOOD_PHI1, HOOD_PHI0, 40)]])
add_plate("Adjustable hood (PETG)", "accent", (-HOOD_HALF_W, 0, 0), (0, 1, 0), (0, 0, 1), 2 * HOOD_HALF_W,
          arc_band(HOOD_RIN, HOOD_ROUT, HOOD_PHI0, HOOD_PHI1), group="turret", kind="petg")
for xr in (-30.0, -15.0, 0.0, 15.0, 30.0):
    add_plate("Adjustable hood (PETG)", "accent", (xr - HOOD_RIB_W / 2, 0, 0), (0, 1, 0), (0, 0, 1), HOOD_RIB_W,
              arc_band(HOOD_ROUT - 0.5, HOOD_RRIB, HOOD_PHI0 + 1.0, HOOD_PHI1), group="turret", kind="petg")
    PLATES[-1]["joinPrev"] = True
HEXH = lambda c: Polygon([(c[0] + 2.98 * math.cos(math.pi / 3 * k + math.pi / 6), c[1] + 2.98 * math.sin(math.pi / 3 * k + math.pi / 6)) for k in range(6)])
EAR = roundify(LineString([(YT + PH[0], PH[1]), hp((HOOD_RIN + HOOD_ROUT) / 2, 12.0)]).buffer(7.0), 2, 1)
for sg in (-1, 1):
    x0 = -(HOOD_HALF_W + 4.0) if sg < 0 else HOOD_HALF_W
    add_plate("Adjustable hood (PETG)", "accent", (x0, 0, 0), (0, 1, 0), (0, 0, 1), 4.0, EAR, [HEXH((YT + PH[0], PH[1]))],
              group="turret", kind="petg")
    PLATES[-1]["joinPrev"] = True
add_plate("Hood liner (1.5 mm plywood)", "ply15", (-(HOOD_HALF_W - 2), 0, 0), (0, 1, 0), (0, 0, 1), 2 * (HOOD_HALF_W - 2),
          arc_band(HOOD_RW, HOOD_RIN, HOOD_PHI0, HOOD_PHI1), group="turret", kind="plywood1.5")
HOOD_LINER_BLANK = (R2(math.radians(HOOD_PHI1 - HOOD_PHI0) * (HOOD_RW + HOOD_PC / 2)), 2 * (HOOD_HALF_W - 2))
report["hood"] = dict(R_work=R2(HOOD_RW), R_print_in=R2(HOOD_RIN), R_out=R2(HOOD_ROUT), R_rib=R2(HOOD_RRIB),
                      radial_gap=HOOD_GAP, compression=R2(BALL_D - HOOD_GAP), span_deg=[HOOD_PHI0, HOOD_PHI1],
                      launch_deg_nominal=R2(90 - HOOD_PHI1), liner_blank=HOOD_LINER_BLANK, PH=[R2(v) for v in PH])
# hood servo bracket (left cheek): flange plane at local z = -14.3
HSB_X = HS_SPL_X - 14.3
hsb = sbox(YT + PH[0] - 46, PH[1] - 17, YT + PH[0] + 20, PH[1] + 17).difference(sbox(YT + PH[0] - 31.6, PH[1] - 10.4, YT + PH[0] + 11.4, PH[1] + 10.4))
yz_plate("Hood servo bracket plate (PETG)", "accent", HSB_X - 4.0, 4.0, roundify(largest(hsb), 3, 1),
         [circ((YT + PH[0] + dy, PH[1] + dz), M3) for dy in (-34.9, 14.6) for dz in (-5, 5)], group="turret", kind="petg")
for dz in (-17.0, 13.0):          # V2.3: ribs and cheek flange are part of the same print
    xy_plate("Hood servo bracket plate (PETG)", "accent", PH[1] + dz, 4.0, sbox(HSB_X - 0.5, YT + PH[0] - 46, -W_CHEEK[1], YT + PH[0] - 34),
             group="turret", kind="petg")
    PLATES[-1]["joinPrev"] = True
yz_plate("Hood servo bracket plate (PETG)", "accent", -W_CHEEK[1] - 4.0, 4.0, sbox(YT + PH[0] - 46, PH[1] - 17, YT + PH[0] - 24.5, PH[1] + 17),
         [circ((YT + PH[0] - 30, PH[1] + dz), M3) for dz in (-12, 12)], group="turret", kind="petg")
PLATES[-1]["joinPrev"] = True

# =====================================================================================
#     V2.2  AprilTag camera (Logitech C270 class webcam) on the turret, aimed along the shot
# =====================================================================================
# Mounted between/around the FRONT end of the shooter cheeks (u = 142 mm), below the ball trajectory (ball leaves the hood
# at ~369 mm height going up at 50 deg).  It rotates with the turret, so the image centre = shot direction.
# Fastening uses the EXISTING cheek holes of the front standoff pair (M3, u = 128, z = TPLATE_Z[1] + 14): the plywood
# (already cut) is NOT changed; the two M3x8 screws become M3x12.
# V2.9+: Logitech C270 replaced by a Limelight 3A (official drawing: 72.11 x 48.11 x 16.80 mm, #10 thru holes on a 64 x 40 grid)
CAM_W, CAM_H, CAM_D = 72.11, 48.11, 16.8        # Limelight 3A: width, height, depth
CAM_TILT = 38.0                                  # boresight tilt up, deg (field CAD: raised Hive tag centre 1262 mm, lens 342 mm -> 24..49 deg at 2.1..0.8 m; LL3A v-FOV 42 deg; check: export/v29/limelight_cad/tilt_check.py)
CAM_UL, CAM_ZL = 171.0, 285.0                    # camera body centre on the lens face (u from the turret axis, z); 171: further out breaks the 457.2 start box at 38 deg, further in hits the shooter cheeks
CAM_LENS_X = 0.0                                 # lens is centred across the width (measured from the drawing, +-1 mm)
CAM_LENS_T = 5.3                                 # lens centre is ~5 mm above the body centre (measured from the drawing)
CAM_LENS_R = 8.5                                 # lens ring O17 (measured from the drawing)
_th = math.radians(CAM_TILT)
fU = np.array([0.0, math.cos(_th), math.sin(_th)]); tU = np.array([0.0, -math.sin(_th), math.cos(_th)]); eX = np.array([1.0, 0.0, 0.0])
L0 = np.array([0.0, YT + CAM_UL, CAM_ZL])
CAM_DOWN = (0.0, 0.0, -1.0)      # print as installed: the flat bottom edges of the front plate and flanges lie on the bed (550 mm2), supports under the pocket


def CP(s, t, x=0.0):
    """camera frame (s along the boresight, t up in the camera, x lateral) -> world"""
    return L0 + s * fU + t * tU + x * eX


def rect0(w, h):
    return sbox(0, 0, w, h)


CWALL, CSIDE = 2.6, 4.0
# the shooter cheeks (x +-40..44) end at y = 182 and the cradle's outer face is x +-40.36: behind that edge the outer CREL mm of the
# side walls, back wall and lid are relieved (needed from ~30 deg tilt, when the rear-top corner swings behind y = 182)
YCH, CREL = 182.3, 0.5
XS = CAM_W / 2 + 0.3                                   # pocket half width 35.8
XO = XS + CSIDE                                        # 39.8 outer half width
TB, TT = -(CAM_H / 2 + 2.85), CAM_H / 2 + 0.3          # bottom wall underside, top of the pocket (t)
S0, S1 = -(CAM_D + 0.3 + CWALL), -4.0                  # cradle depth (rear face, front lip)
FP_U0, FP_U1, FP_Z0, FP_Z1 = 142.0, 146.0, TPLATE_Z[1], 288.0   # front bridge plate (u, z)
# ---- camera model (approximation: no official STEP, datasheet envelope + lens)
add_plate("Limelight 3A (body)", "cam", tuple(CP(0, -CAM_H / 2, -CAM_W / 2)), tuple(eX), tuple(tU), CAM_D,
          roundify(rect0(CAM_W, CAM_H), 5, 3), [circ((CAM_W / 2 + sx_, CAM_H / 2 + st_), 4.8) for sx_ in (-32.0, 32.0) for st_ in (-20.0, 20.0)], group="turret", kind="cots")
cyl("Limelight 3A lens ring", "cam_ring", tuple(CP(0.0, CAM_LENS_T, CAM_LENS_X)), tuple(CP(3.0, CAM_LENS_T, CAM_LENS_X)), CAM_LENS_R, group="turret", kind="cots")
CAM_SLOT_W = 22.0
# zip-tie retention: the Limelight 3A has 4 x #10 through holes on a 64 x 40 grid (official drawing). A tie goes through a camera hole and the matching
# slot in the cradle back wall, runs 40 mm along the outside of the wall to the next slot and back through the second camera hole; head and tail meet on the lens face
# at the corners, outside the field of view (a 100..150 mm tie, up to 3.6 mm wide, is enough).
LL_HX, LL_HT, LL_HOLE = 32.0, 20.0, 4.8
TIE_W, TIE_T = 4.2, 1.8                          # slot in the cradle back wall (strap width x thickness)
# ---- printed cradle: bottom wall, back wall, 2 side walls (gusset to the bridge), front bridge plate, 2 flanges
cx0 = -XO
add_plate("Camera cradle (PETG)", "accent", tuple(CP(S0, TB, cx0)), tuple(eX), tuple(fU), CWALL, rect0(2 * XO, S1 - S0), group="turret", kind="petg")
UL_BW = min(TT - 0.35, (CAM_UL + S0 * math.cos(_th) - (YCH - YT)) / math.sin(_th))   # back wall: above this t its rear face is behind y = YCH
add_plate("Camera cradle (PETG)", "accent", tuple(CP(S0 + CWALL, TB, cx0)), tuple(eX), tuple(tU), CWALL, rect0(2 * XO, TT - TB - 0.35).difference(MultiPolygon([sbox(x_, UL_BW - TB, x_ + CREL, TT - TB) for x_ in (0.0, 2 * XO - CREL)])), [rrect(XO, 14.0, CAM_SLOT_W, 10.0, 4.8)] + [rrect(XO + sx_, st_ - TB, TIE_W, TIE_T, TIE_T / 2 - 0.05) for sx_ in (-LL_HX, LL_HX) for st_ in (-LL_HT, LL_HT)],   # V2.6: cable window widened from O10 to a 22 x 10 slot
          group="turret", kind="petg"); PLATES[-1]["joinPrev"] = True
# fix: back wall extrudes along -f from s = S0 + CWALL back to S0
bridge_pts = [(YT + FP_U0, FP_Z0), (YT + FP_U1, FP_Z0), (YT + FP_U0, FP_Z1), (YT + FP_U1, FP_Z1)]
for sg in (-1, 1):
    cor = [CP(s_, t_, 0)[1:] for s_ in (S0, S1) for t_ in (TB, TT)]
    hull = Polygon([tuple(q) for q in cor + [np.array(b) for b in bridge_pts]]).convex_hull
    x0_ = XS if sg > 0 else -XO
    # Limelight 3A has its USB-C port on the side: window in the +X wall (verify the port position on the real unit)
    usb_win = [Polygon([tuple(CP(s_, t_, 0)[1:]) for s_, t_ in ((-CAM_D - 12.0, -7.0), (-CAM_D + 12.0, -7.0), (-CAM_D + 12.0, 7.0), (-CAM_D - 12.0, 7.0))])] if sg > 0 else []
    hull_cut = hull.intersection(sbox(YCH, -1e3, 1e3, 1e3))
    xm, xr = (x0_, x0_ + CSIDE - CREL) if sg > 0 else (x0_ + CREL, x0_)          # main slab / relieved outer slab start x
    add_plate("Camera cradle (PETG)", "accent", (xm, 0, 0), (0, 1, 0), (0, 0, 1), CSIDE - CREL, hull, usb_win, group="turret", kind="petg"); PLATES[-1]["joinPrev"] = True
    add_plate("Camera cradle (PETG)", "accent", (xr, 0, 0), (0, 1, 0), (0, 0, 1), CREL, hull_cut, usb_win, group="turret", kind="petg"); PLATES[-1]["joinPrev"] = True
add_plate("Camera cradle (PETG)", "accent", (-(48.0), YT + FP_U1, 0), (1, 0, 0), (0, 0, 1), FP_U1 - FP_U0, roundify(sbox(0, FP_Z0, 96.0, FP_Z1), 3, 1),
          group="turret", kind="petg"); PLATES[-1]["joinPrev"] = True
CAM_HOLE = (YT + 128.0, TPLATE_Z[1] + 14.0)               # existing cheek hole (front standoff pair)
for sg in (-1, 1):
    fl = roundify(sbox(YT + 116.0, FP_Z0, YT + FP_U1, TPLATE_Z[1] + 28.0), 3, 1)
    x0_ = 44.0 if sg > 0 else -48.0
    add_plate("Camera cradle (PETG)", "accent", (x0_, 0, 0), (0, 1, 0), (0, 0, 1), 4.0, fl, [circ(CAM_HOLE, M3)], group="turret", kind="petg"); PLATES[-1]["joinPrev"] = True
# ---- removable lid (2 x 2 M3x10 into the side walls) so the camera drops in from above
S_LID = ((YCH - YT) - CAM_UL + (TT + CWALL) * math.sin(_th)) / math.cos(_th)      # lid: below this s its top-rear edge is behind y = YCH
lid_holes = [circ((x_, s_), M3) for x_ in (CSIDE / 2 + 0.0, 2 * XO - CSIDE / 2) for s_ in (4.5, 17.0)]
add_plate("Camera cradle lid (PETG)", "accent", tuple(CP(S0, TT, -XO)), tuple(eX), tuple(fU), CWALL, rect0(2 * XO, S1 - S0).difference(MultiPolygon([sbox(x_, 0.0, x_ + CREL, S_LID - S0) for x_ in (0.0, 2 * XO - CREL)])), lid_holes, group="turret", kind="petg")
report["camera"] = dict(tilt=CAM_TILT, lens_face_uz=[CAM_UL, CAM_ZL], hole=[R2(CAM_HOLE[0]), R2(CAM_HOLE[1])], pocket=[CAM_W + 0.6, CAM_H + 0.6, CAM_D + 0.3])

# =====================================================================================
#     V2.9+  INTAKE WINGS (funnel): two hinged 1.5 mm plywood wings widen the 218 mm mouth to ~355 mm
# =====================================================================================
# Modelled in the FOLDED (start) position: each wing lies flat across the front of the mouth, so the start box grows by <= 7.9 mm in Y
# (limit 457.2).  Opened by a rubber band (not modelled) about the vertical hinge pin; held folded by a pin/latch (not modelled).
# Mount: a printed U-clamp over the FRONT EDGE of each inner plywood plate (straight edge y = -218, z -32..102) with 2 x M3x16
# through two hand-drilled O3.4 holes (y = -208, z = 0 / 30): the plywood plates are NOT recut.
WING_L, WING_ANG = 110.0, 35.0               # wing length, opening angle from the forward axis
WZ0, WZ1 = -30.0, 42.0                       # panel height (floor is z = -52)
WPIV_X, WPIV_Y = 114.8, -224.0               # hinge pin axis (|x|, y)
WK = [(WZ0, -8.0), (20.0, WZ1)]              # clamp knuckles; the wing's own ear runs z -6..18 between them
for sg in (-1, 1):
    sd = "L" if sg < 0 else "R"
    ox0 = 113.3 if sg > 0 else -116.3        # outer clamp wall x0 (3 mm thick)
    ix0 = 105.7 if sg > 0 else -108.7        # inner clamp wall x0
    px = sg * WPIV_X
    side_holes = [circ((-208.0, 0.0), M3), circ((-208.0, 30.0), M3)]      # hand-drilled through the plywood plate too (M3x16 + nut, not modelled)
    for x0_ in (ox0, ix0):
        add_plate("Intake wing clamp %s (PETG)" % sd, "accent", (x0_, 0, 0), (0, 1, 0), (0, 0, 1), 3.0, sbox(-221.0, WZ0, -200.0, WZ1), side_holes,
                  group="chassis", kind="petg"); PLATES[-1]["joinPrev"] = x0_ != ox0
    add_plate("Intake wing clamp %s (PETG)" % sd, "accent", (min(sg * 105.7, sg * 119.0), -218.0, 0), (1, 0, 0), (0, 0, 1), 3.0,
              sbox(0, WZ0, 13.3, WZ1), group="chassis", kind="petg"); PLATES[-1]["joinPrev"] = True
    # two knuckles (teardrop = O6 boss + neck to the web), the hinge pin (O3 rod, drilled O3.1) is not modelled
    knuckle = Point(px, WPIV_Y).buffer(3.0, quad_segs=8).union(sbox(px - 3.0, WPIV_Y, px + 3.0, -221.0))
    for z0_, z1_ in WK:
        add_plate("Intake wing clamp %s (PETG)" % sd, "accent", (0, 0, z0_), (1, 0, 0), (0, 1, 0), z1_ - z0_, knuckle, group="chassis", kind="petg"); PLATES[-1]["joinPrev"] = True
    # wing hinge ear + tongue (one printed piece, z -6..18): the panel is glued and screwed (2 x M3x8, hand-drilled) to the tongue
    tongue = Point(px, WPIV_Y).buffer(3.0, quad_segs=8).union(sbox(min(px, px - sg * 14.0), -228.4, max(px, px - sg * 14.0), -226.0))
    add_plate("Intake wing hinge ear %s (PETG)" % sd, "accent", (0, 0, -6.0), (1, 0, 0), (0, 1, 0), 24.0, tongue, group="chassis", kind="petg")
    # the wing panel (1.5 mm plywood), folded position: spans |x| 4.8 .. 114.8
    wx0 = -114.8 if sg < 0 else 4.8
    add_plate("Intake wing panel %s (1.5 mm plywood)" % sd, "ply15", (wx0, -228.4, 0), (1, 0, 0), (0, 0, 1), PC,
              roundify(sbox(0, WZ0, WING_L, WZ1), 3, 1), group="chassis", kind="plywood1.5")
for _q in PLATES:
    if _q["name"].startswith("Intake wing"):
        _q["late"] = True                    # built by the separate last feature "Pulsar V2 Intake Wings" (keeps all other Onshape part ids stable)
_wa = math.radians(WING_ANG)
report["wings"] = dict(length=WING_L, angle=WING_ANG, folded_front_y=-229.9,
                       open_tip_xy=[R2(WPIV_X + WING_L * math.sin(_wa)), R2(WPIV_Y - WING_L * math.cos(_wa))],
                       open_mouth_width=R2(2 * (WPIV_X + WING_L * math.sin(_wa))), plywood_mouth=218.0)

# =====================================================================================
#                               REPORT NUMBERS
# =====================================================================================
report.update({
    "T": {k: [R2(v) for v in T[k]] for k in T}, "S6": R2(S6), "ZD": R2(ZD), "deck_top_above_floor": R2(ZD - FLOOR),
    "F": [R2(v) for v in F], "FR": [R2(v) for v in FR], "M": [R2(v) for v in M], "IDL": [R2(v) for v in IDL], "PH": [R2(v) for v in PH],
    "M_I": [R2(v) for v in M_I], "I_R": [R2(v) for v in I_R], "A_PIN": A_PIN, "PIN_XY": [R2(v) for v in PIN_XY],
    "T6_cover_end": R2(Z6 + 33.0), "feeder_cover": [R2(FR[1] - 33), R2(FR[1] + 33)], "fly_contact_start": R2(F[1] - math.sqrt((FLY_R + BR) ** 2 - RB ** 2)),
    "hood_tip_max_above_floor": R2(F[1] + HOOD_RRIB * math.sin(math.radians(HOOD_PHI1)) - FLOOR),
    "fly_top_above_floor": R2(F[1] + FLY_R - FLOOR),
    "I_FR": R2(np.linalg.norm(IDL - FR)), "I_M": R2(np.linalg.norm(IDL - M)), "I_F": R2(np.linalg.norm(IDL - F)),
    "MI_T5": R2(np.linalg.norm(M_I - T[5])), "IR_T5": R2(np.linalg.norm(I_R - T[5])), "IR_T4": R2(np.linalg.norm(I_R - T[4])),
    "n_plates": len(PLATES), "n_cots": len(COTS),
})

# ---- flat blanks of the bent 1.5 mm plywood parts (developed length x 90 mm), with the T5/T6 roller slots
def _wall_len(s0, s1, off):
    """developed length of the strip between path params s0..s1 at signed offset `off` from the path (+ = towards the bend centre CB)"""
    L = 0.0
    a0, a1 = max(s0, S_LINE), min(s1, S_ARC)
    if a1 > a0:
        L += (a1 - a0) / R_BEND * (R_BEND - off)
    L += max(0.0, min(s1, S_LINE) - s0) + max(0.0, s1 - max(s0, S_ARC))
    return L


def _s_near(pt):
    ss = np.linspace(S_LINE, S_TOP, 600)
    return float(ss[int(np.argmin([np.linalg.norm(path(x)[0] - pt) for x in ss]))])


BW_OFF = -(BR + PC / 2)
BEND_LEN = _wall_len(S_LINE, S_TOP, BW_OFF)
BEND_SLOTS = []
for k in (5, 6):
    sk = _s_near(T[k])
    u = _wall_len(S_LINE, sk, BW_OFF)
    BEND_SLOTS.append([R2(min(roll_w[k]) - 12.0 + 45), R2(max(u - 27, 0)), R2(max(roll_w[k]) + 12.0 + 45), R2(min(u + 27, BEND_LEN))])   # blank coords 0..90; T6 window opens out of the top edge
IG_S0 = ROLL_S[3] + 39.5
IG_OFF = CORR / 2 + PC / 2
IG_LEN = _wall_len(IG_S0, S_TOP, IG_OFF)
report["blanks"] = {"Bend wall (1.5 mm plywood)": dict(w=90.0, h=R2(BEND_LEN), slots=BEND_SLOTS),
                    "Inner guide (1.5 mm plywood)": dict(w=90.0, h=R2(IG_LEN), slots=[])}

IG_NOTCH = DECK_BOT - (GATE_BLADE_Z - 1.2)                  # V2.4: blade passes the top of the inner guide
BOXCUTS.append(dict(target="Inner guide (1.5 mm plywood)", lo=[0.0, -2.0, R2(DECK_BOT - IG_NOTCH)], hi=[46.0, 6.0, R2(DECK_BOT + 1.0)]))
report["blanks"]["Inner guide (1.5 mm plywood)"]["slots"] = [[45.0, R2(IG_LEN - IG_NOTCH), 90.0, R2(IG_LEN)]]
# POLLEN check balls (reference only, translucent yellow): intake entry / turret shaft / hood compression zone
_phi = math.radians(20.0)
_rc = (FLY_R + HOOD_RW) / 2
TESTBALLS = [dict(name="POLLEN check ball 1 - intake entry (REF)", c=[0.0, R2(C1[0]), R2(FLOOR + BR)], r=BR),
             dict(name="POLLEN check ball 2 - turret shaft, resting on the closed gate (REF)", c=[0.0, YT, R2(GATE_BLADE_Z + 3.0 + BR + 0.5)], r=BR),
             dict(name="POLLEN check ball 3 - hood compression (REF)", c=[0.0, R2(YT + F[0] - _rc * math.cos(_phi)), R2(F[1] + _rc * math.sin(_phi))], r=BR)]
report["testballs"] = [t["c"] for t in TESTBALLS]
SECTION_COTS = []
for c in COTS:
    if c["kind"] in ("fly", "gecko") and (c["group"] == "turret" or re.search(r"T[56]-", c["name"])):
        for e in c["env"]:
            SECTION_COTS.append(dict(name=c["name"] + " (envelope)", p0=e["p0"], p1=e["p1"], r=e["r"],
                                     color=[0.12, 0.12, 0.13] if c["kind"] == "fly" else [0.08, 0.08, 0.08]))
report["gate"] = dict(axis=[R2(GATE_SPL[0]), R2(GATE_SPL[1])], open=GATE_OPEN, blade_z=R2(GATE_BLADE_Z))
DATA = dict(plates=PLATES, hexs=HEXS, cyls=CYLS, chains=CHAINS, spheres=SPHERES, revcuts=REVCUTS, blocks=BLOCKS, boxcuts=BOXCUTS, texts=SIGN_TEXTS, testballs=TESTBALLS, section_cots=SECTION_COTS,
            spare=dict(team=TEAM, w=SIGN['w'], h=SIGN['h'], digit_h=SIGN['digit_h'], color=[0.10, 0.30, 0.80]))

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(dict(report=report, cots=COTS, data=DATA), f)
    if os.path.exists(FS_TEMPLATE):
        tpl = open(FS_TEMPLATE, encoding="utf-8").read()
        lit = json.dumps(DATA, separators=(",", ":"))
        open(FS_OUT, "w", encoding="utf-8").write(tpl.replace("/*__DATA__*/{}", lit))
    for k, v in report.items():
        print(k, ":", v)
