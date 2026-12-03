"""Garden: треугольный клин вместо плоской кромки (эскиз 55 x 15 мм).

Читает клин из export/v2/design.json ("Garden scoop lip wedge A (PETG)"), строит печатный STL (основанием на стол)
и рисует превью сбоку: сложен (0 deg) и развёрнут (132 deg), с шаром POLLEN на пологом склоне.
Запуск: python cad/tools/v2_garden_wedge.py
Результат: export/garden_wedge/M02_garden_scoop_wedge_x2.stl, garden_wedge_preview.png
"""
import json
import math
import os
import sys

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box

sys.path.insert(0, os.path.dirname(__file__))
from v2_sign_flip import stack_mesh, volume, watertight, write_stl  # noqa: E402

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon as MPoly

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "export", "garden_wedge")
G_PIV, G_LEN, FLOOR, LEN = (-202.0, 60.0), 135.0, -52.0, 154.0
BALL_R = 35.5


def main():
    os.makedirs(OUT, exist_ok=True)
    D = json.load(open(os.path.join(ROOT, "export", "v2", "design.json")))["data"]
    pl = {p["name"]: p for p in D["plates"]}
    w = pl["Garden scoop lip wedge A (PETG)"]
    prof = Polygon([(q[0], q[1]) for q in w["outline"]])
    y0, z0 = prof.bounds[0], prof.bounds[1]
    u_len, h = prof.bounds[3] - z0, prof.bounds[2] - y0
    print("профиль: длина вдоль рычага %.1f мм, высота %.1f мм, длина клина %.0f мм" % (u_len, h, LEN))

    # ---- STL: основание (грань y = y0) на стол; печатные оси X = длина клина, Y = вдоль рычага, Z = высота
    prof_uh = Polygon([(q[1] - z0, q[0] - y0) for q in w["outline"]])
    tris = stack_mesh([(0.0, LEN, prof_uh)])
    tris = [[(c[2], c[0], c[1]) for c in t] for t in tris]
    path = os.path.join(OUT, "M02_garden_scoop_wedge_x2.stl")
    write_stl(path, tris, "garden scoop wedge")
    print("STL %s: незамкнутых рёбер %d, объём %.1f см3 (PETG ~%.0f г)" % (os.path.basename(path), watertight(tris), volume(tris) / 1000, volume(tris) / 1000 * 1.27))

    # ---- превью
    arm = LineString([G_PIV, (G_PIV[0], G_PIV[1] + G_LEN)]).buffer(11, cap_style=1).union(Point(G_PIV).buffer(26))
    bar = box(-203.0, 171.0, -199.0, 195.0)
    old = box(-209.0, 165.0, -203.0, 173.0)

    def pose(g, th):
        return affinity.rotate(g, th, origin=G_PIV)       # +th: kончик уходит вперёд (-Y), как rotx(garden)

    fig, axes = plt.subplots(1, 2, figsize=(15, 7.2), facecolor="white")
    for ax, th, title in ((axes[0], 0.0, "Сложен (0°): клин внутри робота, зазор до внутренних щёк 5.8 мм"),
                          (axes[1], 132.0, "Развёрнут (132°): пологий склон смотрит вверх, шар катится к крутой стороне")):
        s = 1.0 if th == 0 else 1.0
        for g, fc, a, z in ((arm, "#8d6e63", 0.55, 1), (bar, "#6d4c41", 0.9, 2), (prof, "#f4a300", 1.0, 3)):
            gg = pose(g, th)                              # rotate(+deg) в shapely = против часовой; нужен поворот к -Y
            ax.add_patch(MPoly(np.array(gg.exterior.coords), fc=fc, ec="#222", lw=0.8, alpha=a, zorder=z))
        # старая плоская кромка пунктиром
        og = pose(old, th)
        ax.add_patch(MPoly(np.array(og.exterior.coords), fill=False, ec="#999", ls="--", lw=0.8, zorder=1))
        ax.axhline(FLOOR, color="#444", lw=2)
        ax.axvline(-222.9, color="#c33", lw=0.8, ls=":")
        ax.text(-221, FLOOR + 160, "перед шасси", color="#c33", rotation=90, fontsize=8)
        ax.plot(*G_PIV, "ko", ms=5)
        if th:
            # шар POLLEN на пологом склоне (длинная сторона), в системе рычага: u = z - 60, n = y - y0
            pw = pose(prof, th)
            c = np.array(pw.exterior.coords)
            # точки вершины и кончика клина в повёрнутой системе
            ap = pose(Point(prof.bounds[0] + h, z0 + (u_len - 40.0)), th)
            tp = pose(Point(prof.bounds[0] + 1.2, z0 + u_len), th)
            a, b = np.array(ap.coords[0]), np.array(tp.coords[0])
            t = (b - a) / np.linalg.norm(b - a)
            n = np.array([-t[1], t[0]])
            if n[1] < 0:
                n = -n
            ctr = a + 0.55 * (b - a) + n * BALL_R
            ax.add_patch(Circle(ctr, BALL_R, fc="#ffd600", ec="#b59b00", alpha=0.9, zorder=4))
            ax.annotate("", xy=ctr + (a - b) / np.linalg.norm(b - a) * 55, xytext=ctr, arrowprops=dict(arrowstyle="->", color="#2e7d32", lw=2))
            ax.text(ctr[0] - 30, ctr[1] + 48, "катится к крутой стороне\nи падает в робота", color="#2e7d32", fontsize=9)
        ax.set_aspect("equal")
        ax.set_xlim(-360, -110)
        ax.set_ylim(FLOOR - 15, 215)
        ax.grid(alpha=0.2)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("Y, мм (вперёд = влево)")
    axes[0].set_ylabel("Z, мм")
    axes[0].annotate("", xy=(-199, 140), xytext=(-199, 195), arrowprops=dict(arrowstyle="<->", color="k"))
    axes[0].text(-176, 168, "55", fontsize=9)
    axes[0].text(-190, 147, "15 крутой", fontsize=8, color="#b25e00")
    axes[0].text(-190, 181, "40 пологий", fontsize=8, color="#b25e00")
    axes[0].text(-184, 158, "h 15", fontsize=8, color="#b25e00")
    fig.suptitle("Garden: треугольный клин 55 × 15 мм вместо плоской кромки (оранжевый; серый пунктир = старая кромка)", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "garden_wedge_preview.png"), dpi=100)


if __name__ == "__main__":
    main()
