"""Render the Pulsar V1 robot (custom parts from Onshape tessellation + simplified Strafer / REV parts) to PNG.

Usage: python render_robot.py export
"""
import json, math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = sys.argv[1] if len(sys.argv) > 1 else "export"
bodies = json.load(open(os.path.join(ROOT, "render", "custom.json")))
cots = json.load(open(os.path.join(ROOT, "render", "cots.json")))

PALETTE = [
    ("plywood", (0.86, 0.70, 0.45)),
    ("Ramp plate", (0.80, 0.64, 0.40)),
    ("Gecko tire", (0.07, 0.07, 0.08)),
    ("Gecko core", (0.95, 0.45, 0.10)),
    ("PETG", (0.95, 0.45, 0.10)),
    ("Hex shaft", (0.78, 0.78, 0.82)),
    ("Chain", (0.30, 0.30, 0.34)),
    ("ENVELOPE", (0.20, 0.45, 0.85)),
]


def color_of(name):
    for k, c in PALETTE:
        if k in name:
            return c
    return (0.7, 0.7, 0.7)


tris, cols = [], []
for b in bodies:
    t = np.array(b["tris"], dtype=float).reshape(-1, 3, 3)
    if len(t) == 0:
        continue
    tris.append(t)
    cols.append(np.tile(color_of(b["name"]), (len(t), 1)))


def box(lo, hi, color):
    x0, y0, z0 = lo; x1, y1, z1 = hi
    v = np.array([[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]])
    f = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6), (0, 4, 5), (0, 5, 1), (1, 5, 6), (1, 6, 2), (2, 6, 7), (2, 7, 3), (3, 7, 4), (3, 4, 0)]
    return np.array([[v[i] for i in tri] for tri in f]), np.tile(color, (len(f), 1))


def cyl_x(cx, cy, cz, r, x0, x1, color, n=40):
    th = np.linspace(0, 2 * math.pi, n + 1)
    out = []
    for a, b in zip(th[:-1], th[1:]):
        p0 = (x0, cy + r * math.cos(a), cz + r * math.sin(a)); p1 = (x0, cy + r * math.cos(b), cz + r * math.sin(b))
        q0 = (x1, p0[1], p0[2]); q1 = (x1, p1[1], p1[2])
        out += [[p0, p1, q1], [p0, q1, q0], [(x0, cy, cz), p1, p0], [(x1, cy, cz), q0, q1]]
    return np.array(out), np.tile(color, (len(out), 1))


def add(t):
    tris.append(t[0]); cols.append(t[1])


# goBILDA Strafer (simplified from the measured model)
metal = (0.16, 0.17, 0.19)
for sd in (-1, 1):
    add(box((min(sd * 132, sd * 180), -216, -24), (max(sd * 132, sd * 180), 216, 24), metal))
    for fy in (-168, 168):
        x0, x1 = (188.1, 225.9) if sd > 0 else (-225.9, -188.1)
        add(cyl_x(0, fy, 0, 52, x0, x1, (0.10, 0.10, 0.11)))
add(box((-132, -24, -24), (132, 24, 24), metal))
add(box((-132, 144, -24), (132, 192, 24), metal))

# REV / COTS parts (envelopes from the REV models)
for c in cots:
    n = c["n"]
    lo, hi = c["lo"], c["hi"]
    if n.startswith("battery"):
        add(box(lo, hi, (0.15, 0.15, 0.17)))
    elif n.startswith("hub"):
        add(box(lo, hi, (0.12, 0.55, 0.75)))
    elif n.startswith("servo"):
        add(box(lo, hi, (0.15, 0.15, 0.17)))
    elif n.startswith("wheel"):
        cy = (lo[1] + hi[1]) / 2; cz = (lo[2] + hi[2]) / 2
        add(cyl_x(0, cy, cz, 45, lo[0], hi[0], (0.10, 0.10, 0.10)))
    elif n.startswith("sprocket"):
        cy = (lo[1] + hi[1]) / 2; cz = (lo[2] + hi[2]) / 2
        add(cyl_x(0, cy, cz, 11.7, lo[0], hi[0], (0.85, 0.85, 0.88)))
    elif n.startswith("horn"):
        add(box(lo, hi, (0.75, 0.75, 0.78)))

T = np.concatenate(tris)
C = np.concatenate(cols)
nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
ln = np.linalg.norm(nrm, axis=1, keepdims=True); ln[ln == 0] = 1
nrm = nrm / ln

mn, mx = T.reshape(-1, 3).min(axis=0), T.reshape(-1, 3).max(axis=0)
print("bounding box mm:", np.round(mn, 1), np.round(mx, 1), "size", np.round(mx - mn, 1))


def render(path, elev, azim, title, light=(0.4, -0.7, 0.9), size=(11, 8)):
    fig = plt.figure(figsize=size, dpi=130)
    fig.patch.set_facecolor("#0f1720")
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor("#0f1720")
    L = np.array(light) / np.linalg.norm(light)
    # light follows the camera a little so every view is lit
    a = math.radians(azim); e = math.radians(elev)
    cam = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])
    shade = 0.45 + 0.35 * np.abs(nrm @ cam) + 0.20 * np.clip(nrm @ L, 0, 1)
    fc = np.clip(C * shade[:, None], 0, 1)
    pc = Poly3DCollection(T, facecolors=fc, linewidths=0, edgecolors="none")
    ax.add_collection3d(pc)
    ax.set_xlim(mn[0], mx[0]); ax.set_ylim(mn[1], mx[1]); ax.set_zlim(mn[2], mx[2])
    ax.set_box_aspect((mx[0] - mn[0], mx[1] - mn[1], mx[2] - mn[2]))
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title, color="#d7e0ea", fontsize=13)
    fig.tight_layout()
    fig.savefig(path, facecolor="#0f1720")
    plt.close(fig)


out = os.path.join(ROOT, "render")
render(os.path.join(out, "robot_iso.png"), 22, -52, "Pulsar V1 — вид спереди-справа")
render(os.path.join(out, "robot_iso_rear.png"), 24, 128, "Pulsar V1 — вид сзади-справа")
render(os.path.join(out, "robot_side.png"), 0, 0, "вид справа (перед — слева)", size=(12, 7))
render(os.path.join(out, "robot_top.png"), 90, -90, "вид сверху (перед — снизу)", size=(9, 9))
render(os.path.join(out, "robot_front.png"), 0, -90, "вид спереди", size=(9, 8))
print("done")
