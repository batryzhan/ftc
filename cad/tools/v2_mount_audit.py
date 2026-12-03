"""Pulsar V2 - screw-mount audit (v2_check.py finds collisions, it does not find screws that hold nothing).

  1. every Ø3.4 / Ø4.3 hole defined in a plywood plate lies on material, >= MIN_EDGE mm from the outline;
  2. every such hole has a mating part on at least one face (bracket, standoff, spacer, COTS, Strafer channel).

Usage: python cad/tools/v2_mount_audit.py   (exit code 1 when something fails)
"""
import os, sys
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2_check as C

MIN_EDGE = 1.5      # wood left between a screw hole and any other cut
REACH = 2.6         # a mating solid must come this close to the hole axis, just outside a face


def screw_holes(p):
    for h in p["holes"]:
        g = Polygon(C.loop_pts(h))
        x0, y0, x1, y1 = g.bounds
        w = x1 - x0
        if 3.2 < w < 5.4 and abs(w - (y1 - y0)) < 0.35:        # M3, M4, M5
            yield g, w


def main():
    C.set_pose(0, 0)
    plates = [p for p in C.DATA["plates"] if p["kind"].startswith("plywood")]
    solids = [s for s in C.SOL if s.group not in ("testball", "balls")]
    bad = []
    total = 0
    for p in plates:
        shell = Polygon(C.loop_pts(p["outline"])).buffer(0)
        all_holes = [Polygon(C.loop_pts(h)).buffer(0) for h in p["holes"]]
        prism = next(s for s in solids if s.name == p["name"])
        for g, w in screw_holes(p):
            total += 1
            c = np.array([g.centroid.x, g.centroid.y])
            others = [h for h in all_holes if h.centroid.distance(g.centroid) > 0.5]
            body = shell.difference(unary_union(others)) if others else shell
            edge = g.distance(body.boundary) if body.contains(g) else -1.0
            probes = np.array([prism.o + c[0] * prism.ex + c[1] * prism.ey + h * prism.n for h in (-0.4, prism.t + 0.4)])
            mates = []
            for s in solids:
                if s is prism:
                    continue
                lo, hi = s.aabb()
                if not np.any(np.all((probes >= lo - REACH) & (probes <= hi + REACH), axis=1)):
                    continue
                if float(s.sdf_world(probes).min()) <= REACH:
                    mates.append(s.name)
            where = "%s  Ø%.1f at (%.1f, %.1f)" % (p["name"], w, c[0], c[1])
            if edge < MIN_EDGE:
                bad.append("%s: %s" % (where, "off the part" if edge < 0 else "only %.2f mm of wood at the edge" % edge))
            if not mates:
                bad.append("%s: nothing to screw into" % where)
    print("screw holes checked:", total)
    for b in bad:
        print(" -", b)
    print("RESULT:", "%d problems" % len(bad) if bad else "OK")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
