"""Pulsar V3 plywood DXFs (6 mm birch, 1:1 mm): tall inner pod plate, cut-back electronics deck, turret base plate.
Numbers mirror cad/featurescript/pulsar_belt_drivetrain.fs (TOWER*, DECK_YF, HUB_DY) and pulsar_v3_gears.fs (base plate).
Output: export/v3/dxf/*.dxf + export/v3/dxf/preview.png. Outer pod plate is unchanged (export/belt_dt/dxf)."""
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box

import belt_dt_ornament_plates as dt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "export", "v3", "dxf")
os.makedirs(OUT, exist_ok=True)

TOWER_Y0, TOWER_Z = 50.0, 182.0
DECK_YF, HUB_DY = 50.0, -30.0
MN, BETA = 1.5, math.radians(20)
pr = lambda z: MN * z / math.cos(BETA) / 2


def write_dxf(path, outline, holes):
    L = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]

    def pline(pts, layer):
        L.extend(["0", "POLYLINE", "8", layer, "66", "1", "70", "1"])
        for x, y in pts:
            L.extend(["0", "VERTEX", "8", layer, "10", f"{x:.3f}", "20", f"{y:.3f}"])
        L.extend(["0", "SEQEND"])

    pline(np.asarray(outline.exterior.coords)[:-1], "CUT_OUTER")
    for h in holes:
        pline(np.asarray(h.exterior.coords)[:-1], "CUT_INNER")
    L.extend(["0", "ENDSEC", "0", "EOF"])
    open(path, "w").write("\n".join(L) + "\n")


def inner_plate():
    arc = [(TOWER_Y0 - 6 + 6 * math.cos(math.radians(a)), dt.PL_Z1 + 6 - 6 * math.sin(math.radians(a))) for a in np.linspace(0, 90, 9)]
    pts = [(-dt.PL_Y, dt.PL_Z0), (dt.PL_Y, dt.PL_Z0), (dt.PL_Y, TOWER_Z), (TOWER_Y0, TOWER_Z)] + arc + [(-dt.PL_Y, dt.PL_Z1)]
    holes = dt.functional_holes(True) + [Point(y, 173).buffer(2.15, 16) for y in (80, 170)]
    return Polygon(pts), holes


def deck():
    out = box(-110, -110, 110, DECK_YF)
    hs = [Point(sx * x, y).buffer(2.15, 16) for sx in (1, -1) for x in (20, 92) for y in (dt.MY - 16, -(dt.MY + 16))]
    hs += [box(hx + sx * 30 - 12.5, HUB_DY + sy * 77 - 2, hx + sx * 30 + 12.5, HUB_DY + sy * 77 + 2)
           for hx in (-56.5, 56.5) for sx in (-1, 1) for sy in (-1, 1)]
    slot = LineString([(0, -30), (0, 30)]).buffer(12, 16).intersection(box(-30, -200, 30, DECK_YF - 6))
    hs.append(slot)
    return out, hs


def base_plate():
    out = box(-160, -70, 160, 130)                       # turret local frame (world = local + (0, 120))
    hs = [Point(0, 0).buffer(57.5, 64)]                  # tube skirt OD 112 (T2 hangs under the plate)
    hs += [Point(64 * math.cos(math.radians(60 * k)), 64 * math.sin(math.radians(60 * k))).buffer(2.15, 16) for k in range(6)]
    for z_big, z_p, k in ((100, 14, 0), (100, 42, 48)):  # B (k = 0 -> 1.8 deg), A (k = 48 -> 174.6 deg)
        th = 2 * math.pi * (k + 0.5) / z_big
        r = pr(z_big) + pr(z_p)
        c = np.array([r * math.cos(th), r * math.sin(th)])
        hs.append(Point(*c).buffer(20.5, 48))            # motor body
        u, t = np.array([math.cos(th), math.sin(th)]), np.array([-math.sin(th), math.cos(th)])
        hs += [Point(*(c + 34 * u + s * 15 * t)).buffer(2.15, 16) for s in (-1, 1)]   # bracket feet M4
    hs += [Point(sx * 150, ly).buffer(2.15, 16) for sx in (-1, 1) for ly in (-40, 50)]  # TB brackets M4
    return out, hs


if __name__ == "__main__":
    parts = {"pod_plate_inner_tall_x2": inner_plate(), "electronics_deck_v3_x1": deck(), "turret_base_plate_x1": base_plate()}
    fig, axs = plt.subplots(1, 3, figsize=(18, 5))
    for ax, (name, (o, hs)) in zip(axs, parts.items()):
        write_dxf(os.path.join(OUT, name + ".dxf"), o, hs)
        ax.fill(*o.exterior.xy, color="#D9B078")
        for h in hs:
            ax.fill(*h.exterior.xy, color="white", ec="k", lw=0.5)
        ax.set_aspect("equal"); ax.set_title(name); ax.grid(alpha=0.3)
        minx, miny, maxx, maxy = o.bounds
        cut = o.exterior.length + sum(h.exterior.length for h in hs)
        area = o.area - sum(h.area for h in hs)
        print(f"{name}: {maxx - minx:.0f} x {maxy - miny:.0f} mm, {len(hs)} holes, cut {cut / 1000:.2f} m, {area * 6 * 0.68e-3:.0f} g birch")
    fig.savefig(os.path.join(OUT, "preview.png"), dpi=110, bbox_inches="tight")
