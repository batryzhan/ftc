# -*- coding: utf-8 -*-
"""Printable adapter: REV-41-1828 aluminium servo horn  ->  5 mm Hex shaft (REV).

Why: the 20 kg servo horn (REV-41-1828, orange) has no way to grip the 5 mm hex shaft of the gate / hood mechanism.
The adapter screws to the horn with 4 x M3x8 (the horn holes are tapped M3, like the Garden lever in the manual)
and holds the shaft in a hex socket.

Geometry (mm). Print orientation: flat face that touches the horn DOWN on the bed, socket opens upwards. z = 0 is the horn plane.
  flange      : Ø26 x TF, 4 through holes Ø3.4 on R8 at 30/150/210/330 deg (REV-41-1828 hole pattern, same as HORN_HOLES in v2_design.py),
                counterbores Ø6.0 x 3.2 on the free side for the M3 heads
  relief      : Ø11 x 3 in the horn face, clears the hub / centre screw of the horn
  body        : Ø10, up to z = H
  hex socket  : AF 5.0 + HEX_CLEAR, from z = CEIL to H (open end)
GAP = distance from the horn plane (horn bottom) to the TOP of the hex shaft, measured with a caliper.
ENGAGE = how many mm of shaft go into the socket.  H = GAP + ENGAGE.

Usage: python cad/tools/v3_servo_adapter.py [gap ...]      (default: 6 8 10)
Output: 3D печать FTC/PETG/servo_horn_hex_adapter_gap<G>.stl
"""
import math, os, struct, sys
import numpy as np
from shapely.geometry import Point, Polygon
from shapely.geometry.polygon import orient
from shapely import constrained_delaunay_triangles

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT_DIR = os.path.join(ROOT, "3D печать FTC", "PETG")

HORN_R = 8.0
HORN_ANGLES = (30, 150, 210, 330)
FLANGE_R = 13.0
HORN_T = 4.0            # thickness of the tapped horn plate (measure it!); M3x8 must not poke through
SCREW_L = 8.0
HEAD_H = 3.2            # M3 cap head 3.0 + 0.2
CB_R = 3.0              # counterbore Ø6.0
THRU_R = 1.7            # Ø3.4
RELIEF_R, RELIEF_H = 5.5, 3.0
BODY_R = 5.0
HEX_AF, HEX_CLEAR = 5.0, 0.20     # PETG prints holes small: print one, adjust 0.1 .. 0.3
CEIL_SKIN = 1.5
ENGAGE = 10.0
SEG = 72

FLOOR = SCREW_L - (HORN_T - 0.3)  # flange material under the screw head -> tip stops 0.3 mm before the far face of the horn
TF = FLOOR + HEAD_H               # flange thickness


def circle(cx, cy, r):
    return Point(cx, cy).buffer(r, quad_segs=SEG // 4)


def hexagon(af):
    rc = af / math.sqrt(3)
    return Polygon([(rc * math.cos(math.radians(30 + 60 * k)), rc * math.sin(math.radians(30 + 60 * k))) for k in range(6)])


def build(gap):
    H = gap + ENGAGE
    ceil = RELIEF_H + CEIL_SKIN
    assert gap >= ceil + 0.5, "gap too small for the relief pocket"
    holes_xy = [(HORN_R * math.cos(math.radians(a)), HORN_R * math.sin(math.radians(a))) for a in HORN_ANGLES]
    hexp = hexagon(HEX_AF + HEX_CLEAR)
    zs = sorted({0.0, RELIEF_H, ceil, FLOOR, TF, H})

    def section(z):
        s = circle(0, 0, FLANGE_R) if z < TF else circle(0, 0, BODY_R)
        if z < RELIEF_H:
            s = s.difference(circle(0, 0, RELIEF_R))
        if z < FLOOR:
            for x, y in holes_xy:
                s = s.difference(circle(x, y, THRU_R))
        elif z < TF:
            for x, y in holes_xy:
                s = s.difference(circle(x, y, CB_R))
        if z >= ceil:
            s = s.difference(hexp)
        return s

    tris = []
    for z0, z1 in zip(zs[:-1], zs[1:]):
        poly = section((z0 + z1) / 2)
        parts = [poly] if poly.geom_type == "Polygon" else list(poly.geoms)
        for p in parts:
            p = orient(p, 1.0)
            for t in constrained_delaunay_triangles(p).geoms:
                c = list(t.exterior.coords)[:3]
                (ax, ay), (bx, by), (cx, cy) = c
                if (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) < 0:
                    c = [c[0], c[2], c[1]]
                tris.append([(x, y, z1) for x, y in c])                    # top (+z)
                tris.append([(x, y, z0) for x, y in c[::-1]])              # bottom (-z)
            for ring in [p.exterior] + list(p.interiors):
                pts = list(ring.coords)
                for (px, py), (qx, qy) in zip(pts[:-1], pts[1:]):
                    tris.append([(px, py, z0), (qx, qy, z0), (qx, qy, z1)])
                    tris.append([(px, py, z0), (qx, qy, z1), (px, py, z1)])
    return np.array(tris, dtype=np.float64), H


def write_stl(path, tris):
    n = len(tris)
    with open(path, "wb") as f:
        f.write(b"Pulsar servo horn to hex shaft adapter".ljust(80, b" "))
        f.write(struct.pack("<I", n))
        for t in tris:
            nv = np.cross(t[1] - t[0], t[2] - t[0])
            l = np.linalg.norm(nv)
            nv = nv / l if l > 0 else nv
            f.write(struct.pack("<12fH", *nv, *t[0], *t[1], *t[2], 0))


def volume(tris):
    return float(np.einsum("ij,ij->i", tris[:, 0], np.cross(tris[:, 1], tris[:, 2])).sum() / 6.0)


if __name__ == "__main__":
    gaps = [float(g) for g in sys.argv[1:]] or [6.0, 8.0, 10.0]
    os.makedirs(OUT_DIR, exist_ok=True)
    print("flange thickness %.1f mm (floor under screw head %.1f), socket depth from H" % (TF, FLOOR))
    for g in gaps:
        tris, H = build(g)
        fn = os.path.join(OUT_DIR, "servo_horn_hex_adapter_gap%g.stl" % g)
        write_stl(fn, tris)
        print("gap %g: height %.1f mm, %d tris, volume %.0f mm3 -> %s" % (g, H, len(tris), volume(tris), fn))
