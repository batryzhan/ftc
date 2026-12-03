# -*- coding: utf-8 -*-
"""Printable 10-tooth #25 sprocket, copied from the REV-41-1338 STEP (REV Robotics, user's download of 2026-12-02).

Measured from the STEP (mm, axis = Z, total length 15):
  tooth ring  : Ø23.35 tips, 10 teeth, root radius 8.578, roller seat R1.697 on the Ø20.55 pitch circle,
                ring thickness 2.79 (z ±1.395), tip width 1.22 (z ±0.61) with a rounded chamfer
  hub         : Ø≈8.4 tube, 15 mm long, centred on the ring
  bore        : hex 5.0 mm across flats (we add HEX_CLEAR for PETG)
Output : 3D печать FTC/PETG/M08_sprocket_10T_x4.stl   (print 4; axis vertical, tree supports under the ring)
Usage  : python cad/tools/v3_sprocket.py
"""
import math, os
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.geometry.polygon import orient
from shapely import constrained_delaunay_triangles

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "export", "print", "M08_sprocket_local_preview.stl")   # the print file itself is built in Onshape (v2_print.py)

N = 10
R_TIP, R_SEAT, R_PITCH = 11.677, 1.697, 10.275
TIP_HALF = 2.94                       # deg, half width of the tip arc (STEP vertices at 357.06 / 2.94)
FLANK = [(11.677, 15.06), (10.36, 10.85), (10.1, 10.36)]      # (radius, half gap angle deg) measured from the STEP
SEAT_START = (9.25, 7.95)             # flank meets the seat circle here
HUB_R = 4.2
HALF = 7.5
RING_HALF = 1.395
HEX_AF = 5.0
HEX_CLEAR = 0.20                      # PETG prints holes small: print the first one and adjust (0.1 .. 0.3)
# chamfer of the ring: (|z|, max radius) from the STEP
CHAMFER = [(0.61, 11.677), (1.03, 10.70), (1.14, 10.36), (1.21, 10.10), (1.31, 9.58), (1.35, 9.25), (1.39, 8.68), (1.395, 8.51)]


def polar(r, deg):
    a = math.radians(deg)
    return (r * math.cos(a), r * math.sin(a))


def tooth_outline():
    pts = []
    for k in range(N):
        t = 360.0 / N * k
        g = t + 180.0 / N                                  # gap centre
        for i in range(7):                                 # tip arc
            pts.append(polar(R_TIP, t - TIP_HALF + 2 * TIP_HALF * i / 6))
        # descend the left flank of the gap (angles measured from the gap centre)
        for r, off in FLANK:
            pts.append(polar(r, g - off))
        # seat circle: from contact point, through the bottom, to the mirrored contact point
        cx, cy = R_PITCH, 0.0
        rr, off = SEAT_START
        px, py = rr * math.cos(math.radians(-off)), rr * math.sin(math.radians(-off))
        psi0 = math.atan2(py - cy, px - cx)                # about -131 deg
        for i in range(0, 41):
            psi = psi0 - (2 * math.pi - 2 * abs(psi0)) * i / 40.0 if psi0 < 0 else psi0
            x, y = cx + R_SEAT * math.cos(psi), cy + R_SEAT * math.sin(psi)
            pts.append(polar(math.hypot(x, y), g + math.degrees(math.atan2(y, x))))
        for r, off in reversed(FLANK):
            pts.append(polar(r, g + off))
    return Polygon(pts).buffer(0)


def hex_hole():
    af = HEX_AF + HEX_CLEAR
    rc = af / math.sqrt(3)
    return Polygon([(rc * math.cos(math.radians(30 + 60 * i)), rc * math.sin(math.radians(30 + 60 * i))) for i in range(6)])


def rmax(z):
    z = abs(z)
    if z <= CHAMFER[0][0]:
        return R_TIP
    for (z0, r0), (z1, r1) in zip(CHAMFER, CHAMFER[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return CHAMFER[-1][1]


def section(z):
    """cross-section at height z (mid-slab)"""
    hub = Point(0, 0).buffer(HUB_R, 64)
    if abs(z) < RING_HALF:
        ring = TOOTH.intersection(Point(0, 0).buffer(rmax(z), 96))
        hub = hub.union(ring)
    return hub.difference(HEX)


def tris(poly, up):
    out = []
    for g in (poly.geoms if hasattr(poly, "geoms") else [poly]):
        if g.is_empty or g.area < 1e-6:
            continue
        for t in constrained_delaunay_triangles(g).geoms:
            c = list(orient(t, 1.0).exterior.coords)[:3]
            out.append(c if up else c[::-1])
    return out


def slab(poly, z0, z1):
    """closed prism of a polygon (with holes) between z0 and z1 - outward normals"""
    T = []
    for p in (poly.geoms if hasattr(poly, "geoms") else [poly]):
        p = orient(p, 1.0)
        for ring in [p.exterior] + list(p.interiors):
            c = list(ring.coords)
            for a, b in zip(c, c[1:]):
                A0, B0, B1, A1 = (a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)
                T += [(A0, B0, B1), (A0, B1, A1)]
        T += [[(x, y, z1) for x, y in t] for t in tris(p, True)]
        T += [[(x, y, z0) for x, y in t] for t in tris(p, False)]
    return T


def write_stl(T, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"Pulsar 10T sprocket from REV-41-1338".ljust(80, b" "))
        f.write(np.uint32(len(T)).tobytes())
        for t in T:
            a, b, c = (np.array(v, float) for v in t)
            n = np.cross(b - a, c - a)
            ln = np.linalg.norm(n)
            n = n / ln if ln > 0 else n
            f.write(np.array(n, "<f4").tobytes() + np.array([*a, *b, *c], "<f4").tobytes() + b"\0\0")


def volume(T):
    v = 0.0
    for a, b, c in T:
        v += np.dot(a, np.cross(b, c)) / 6.0
    return v


TOOTH = tooth_outline()
HEX = hex_hole()


def build():
    zs = sorted({-HALF, HALF, -RING_HALF, RING_HALF} | {s * z for z, _ in CHAMFER for s in (1, -1)})
    T = []
    for z0, z1 in zip(zs, zs[1:]):
        T += slab(section((z0 + z1) / 2), z0 + HALF, z1 + HALF)          # z' = 0 .. 15 (hub on the bed)
    return T


if __name__ == "__main__":
    T = build()
    write_stl(T, OUT)
    xs = np.array([v for t in T for v in t])
    print("triangles", len(T), "| bbox mm", xs.min(0).round(2), xs.max(0).round(2), "| volume %.0f mm3 (%.2f g PETG)" % (volume(T), volume(T) * 1.27e-3),
          "| tooth ring valid", TOOTH.is_valid, "| ring Ø%.2f" % (2 * max(math.hypot(*p) for p in TOOTH.exterior.coords)), "->", OUT)
