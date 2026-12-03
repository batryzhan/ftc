"""Envelope / sweep / manufacturing summary for Pulsar V2 from export/v2/design.json."""
import json, math, os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = json.load(open(os.path.join(ROOT, "export", "v2", "design.json")))
YT = 40.0
FLOOR = -52.0


def plate_points(p):
    o, xd, yd = np.array(p["origin"]), np.array(p["xDir"], float), np.array(p["yDir"], float)
    xd /= np.linalg.norm(xd); yd /= np.linalg.norm(yd)
    nrm = np.cross(xd, yd)
    pts = []
    for e in p["outline"]:
        for a, b in ([e[:2], e[2:]] if len(e) == 4 else [e]):
            q = o + a * xd + b * yd
            pts += [q, q + nrm * p["t"]]
    return pts


def env_points(e):
    if e["type"] == "box":
        c, ax, h = np.array(e["c"]), np.array(e["ax"], float), np.array(e["h"])
        return [c + sx * h[0] * ax[0] + sy * h[1] * ax[1] + sz * h[2] * ax[2] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    p0, p1, r = np.array(e["p0"]), np.array(e["p1"]), e["r"]
    ax = (p1 - p0) / np.linalg.norm(p1 - p0)
    u = np.cross(ax, [0, 0, 1] if abs(ax[2]) < 0.9 else [1, 0, 0]); u /= np.linalg.norm(u)
    v = np.cross(ax, u)
    return [p + r * (math.cos(t) * u + math.sin(t) * v) for p in (p0, p1) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]


groups = {"chassis": [], "turret": []}
for p in d["data"]["plates"]:
    groups[p["group"]] += plate_points(p)
for h in d["data"]["hexs"]:
    c = h["c"]
    for a in (h["a0"], h["a1"]):
        q = [a, c[1], c[2]] if h["axis"] == "X" else [c[0], c[1], a]
        groups[h["group"]].append(np.array(q, float))
for c in d["data"]["cyls"]:
    groups[c["group"]] += [np.array(c["p0"]), np.array(c["p1"])]
for b in d["data"]["blocks"]:
    groups[b["group"]] += [np.array(b["lo"]), np.array(b["hi"])]
for ch in d["data"]["chains"]:
    groups["chassis"] += [np.array([ch["x"], y, z]) for y, z in ch["pts"]]
for c in d["cots"]:
    for e in c["env"]:
        groups[c["group"]] += env_points(e)
# Strafer (measured): wheels 451.8 x 445.8, floor
groups["chassis"] += [np.array([sx * 225.9, sy * 222.9, z]) for sx in (-1, 1) for sy in (-1, 1) for z in (FLOOR, 52)]

ch = np.array(groups["chassis"]); tu = np.array(groups["turret"])
allp = np.vstack([ch, tu])
lo, hi = allp.min(0), allp.max(0)
sweep = max(math.hypot(p[0], p[1] - YT) for p in tu)
tz = (tu[:, 2].min(), tu[:, 2].max())
# R105 with the turret at any yaw: footprint = chassis box U disc(sweep)
x_any = max(abs(ch[:, 0]).max(), sweep)
y_any = (min(ch[:, 1].min(), YT - sweep), max(ch[:, 1].max(), YT + sweep))
# Garden deployed tip (front), see v2_design: pivot (-202, 60), L 135, tip 8 mm above the floor
garden_tip_y = -202.0 - math.sqrt(135.0 ** 2 - (60.0 - (FLOOR + 8)) ** 2) - 12.0
out = {
    "start_box_mm": {"X": round(hi[0] - lo[0], 1), "Y": round(hi[1] - lo[1], 1), "Z_above_floor": round(hi[2] - FLOOR, 1)},
    "start_box_raw": [list(map(lambda v: round(float(v), 1), lo)), list(map(lambda v: round(float(v), 1), hi))],
    "turret_sweep_radius": round(sweep, 1), "turret_Z": [round(float(tz[0]), 1), round(float(tz[1]), 1)],
    "any_yaw_footprint": {"X": round(2 * x_any, 1), "Y": round(y_any[1] - y_any[0], 1)},
    "garden_deployed_length_Y": round(max(ch[:, 1].max(), YT + sweep) - garden_tip_y, 1),
    "dxf_plates": sorted({p["name"] for p in d["data"]["plates"] if p["kind"].startswith("plywood")}),
    "pc_parts": sorted({p["name"] for p in d["data"]["plates"] if p["kind"] == "pc"}),
    "stl_parts": sorted({p["name"] for p in d["data"]["plates"] if p["kind"] == "petg"} | {b["name"] for b in d["data"]["blocks"]} |
                        {c["name"] for c in d["data"]["cyls"] if c["kind"] == "petg"}),
    "cots_count": {},
}
for c in d["cots"]:
    k = c["kind"]
    out["cots_count"][k] = out["cots_count"].get(k, 0) + 1
if __name__ == "__main__":
    print(json.dumps(out, indent=1, ensure_ascii=False))
