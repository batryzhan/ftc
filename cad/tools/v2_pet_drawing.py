# -*- coding: utf-8 -*-
"""Pulsar V2.6 - detailed drawing of the 1.5 mm PET sheet (4 parts).

Source geometry: "Фанера FTC/ArtCAM_2018/1_5mm/" (SHEET_1_5mm.dxf + PARTS/F1-0x.dxf) - the same files the workshop cuts.
Output        : "Фанера FTC/PET_1.5mm_drawing/Pulsar_PET_1.5mm_Drawing.pdf" (3 x A3 landscape) + PNG previews.
Usage         : python cad/tools/v2_pet_drawing.py
Every dimension is measured from the DXF at run time; nothing is typed in except the part names and notes.
"""
import math, os, sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon as MPoly, Rectangle
from shapely.geometry import Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from v2_plywood_folder import read_dxf  # noqa: E402

SRC = os.path.join(ROOT, "Фанера FTC", "ArtCAM_2018", "1_5mm")
OUT = os.path.join(ROOT, "Фанера FTC", "PET_1.5mm_drawing")
DATE = "2026-12-04"
PET_RHO = (1.27, 1.38)        # g/cm3, PETG .. PET
T = 1.5
A3 = (420.0, 297.0)           # mm
INK, DIM, TINT, WIN = "#1a1a1a", "#0b5cad", "#dcecf2", "#ffffff"

NAMES = {
    "F1-01": ("Ramp skin", "Накладка рампы", "glued on the ramp plate; flat, no holes"),
    "F1-02": ("Bend wall (flat blank)", "Стенка изгиба (развёртка)", "bent to R90, roller window + roller notch"),
    "F1-03": ("Inner guide (flat blank)", "Внутренняя направляющая (развёртка)", "bent, inner wall of the chute; gate-blade notch"),
    "F1-04": ("Hood liner (flat blank)", "Вкладыш капюшона (развёртка)", "glued on the inner arc of the hood"),
}


def load(name):
    loops = read_dxf(os.path.join(SRC, "PARTS", name + ".dxf"))
    outer = [p for l, p, c in loops if l == "CUT_OUTER"][0]
    inner = [p for l, p, c in loops if l == "CUT_INNER"]
    return outer, inner


def sheet_items():
    """[(part id, bounds, rotated)] read from SHEET_1_5mm.dxf (matched to the parts by area)"""
    areas = {n: Polygon(load(n)[0]).area for n in NAMES}
    out = []
    for l, p, c in read_dxf(os.path.join(SRC, "SHEET_1_5mm.dxf")):
        if l != "CUT_OUTER":
            continue
        pg = Polygon(p)
        n = min(areas, key=lambda k: abs(areas[k] - pg.area))
        pb = Polygon(load(n)[0]).bounds
        sb = pg.bounds
        rot = abs((sb[2] - sb[0]) - (pb[2] - pb[0])) > 1.0
        out.append((n, sb, rot, [q for q in read_dxf(os.path.join(SRC, "SHEET_1_5mm.dxf")) if q[0] == "CUT_INNER" and pg.contains(Polygon(q[1]))]))
    return sorted(out, key=lambda t: t[1][0])


# ---------------------------------------------------------------- drawing helpers (all coordinates are page millimetres)
def page(title_sheet):
    fig = plt.figure(figsize=(A3[0] / 25.4, A3[1] / 25.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, A3[0]); ax.set_ylim(0, A3[1]); ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(Rectangle((8, 8), A3[0] - 16, A3[1] - 16, fill=False, lw=1.2, ec=INK))
    title_block(ax, title_sheet)
    return fig, ax


def title_block(ax, sheet):
    x0, y0, w, h = A3[0] - 8 - 170, 8, 170, 46
    ax.add_patch(Rectangle((x0, y0), w, h, fill=False, lw=1.0, ec=INK))
    for yy in (y0 + 16, y0 + 31):
        ax.plot([x0, x0 + w], [yy, yy], lw=0.6, c=INK)
    ax.plot([x0 + 108, x0 + 108], [y0, y0 + 31], lw=0.6, c=INK)
    ax.text(x0 + 3, y0 + h - 8, "PULSAR ROBOTICS #38924", fontsize=10, weight="bold", color=INK)
    ax.text(x0 + 3, y0 + h - 13.5, "FTC 2026-27 BIOBUZZ  -  Pulsar V2.6", fontsize=7.5, color=INK)
    ax.text(x0 + 3, y0 + 24, "PET SHEET 1.5 mm - CUTTING DRAWING", fontsize=9.5, weight="bold", color=INK)
    ax.text(x0 + 3, y0 + 19, "Material: PET sheet, t = 1.5 +/- 0.1 mm (measure before cutting)", fontsize=6.5, color=INK)
    ax.text(x0 + 3, y0 + 10.5, "Units: mm   General tolerance: +/- 0.2   Scale: as noted", fontsize=6.5, color=INK)
    ax.text(x0 + 3, y0 + 4.5, "Source: ArtCAM_2018/1_5mm/SHEET_1_5mm.dxf, PARTS/F1-01..04.dxf", fontsize=6, color="#444")
    ax.text(x0 + 111, y0 + 24, "Date  " + DATE, fontsize=7.5, color=INK)
    ax.text(x0 + 111, y0 + 18.8, "Drawn from the CAD/DXF", fontsize=6.5, color="#444")
    ax.text(x0 + 111, y0 + 10.5, "Sheet  " + sheet + " / 3", fontsize=12, weight="bold", color=INK)


def poly(ax, pts, ox, oy, fill=TINT, lw=1.1, ec=INK, z=2):
    ax.add_patch(MPoly([(x + ox, y + oy) for x, y in pts], closed=True, fc=fill, ec=ec, lw=lw, joinstyle="round", zorder=z))


def arrow(ax, p, q, c=DIM):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="<->", color=c, lw=0.7, shrinkA=0, shrinkB=0, mutation_scale=7), zorder=6)


def dim_h(ax, x0, x1, y_feature, y_dim, text, fs=8, ext=True):
    """horizontal dimension between x0..x1 (page mm), line drawn at y_dim, extension lines from y_feature"""
    s = 1 if y_dim > y_feature else -1
    if ext:
        for x in (x0, x1):
            ax.plot([x, x], [y_feature + s * 0.8, y_dim + s * 1.5], lw=0.4, c=DIM, zorder=5)
    arrow(ax, (x0, y_dim), (x1, y_dim))
    ax.text((x0 + x1) / 2, y_dim + s * 1.2 + (0 if s > 0 else -2.4), text, ha="center", va="bottom", fontsize=fs, color=DIM, zorder=7,
            bbox=dict(fc="white", ec="none", pad=0.6))


def dim_v(ax, y0, y1, x_feature, x_dim, text, fs=8):
    s = 1 if x_dim > x_feature else -1
    for y in (y0, y1):
        ax.plot([x_feature + s * 0.8, x_dim + s * 1.5], [y, y], lw=0.4, c=DIM, zorder=5)
    arrow(ax, (x_dim, y0), (x_dim, y1))
    ax.text(x_dim - s * 1.2, (y0 + y1) / 2, text, ha="center", va="center", rotation=90, fontsize=fs, color=DIM, zorder=7,
            bbox=dict(fc="white", ec="none", pad=0.6))


def note(ax, x, y, lines, fs=7.5, head=None, lh=4.6, w=None):
    if head:
        ax.text(x, y, head, fontsize=fs + 1.5, weight="bold", color=INK, va="top")
        y -= lh * 1.5
    for ln in lines:
        ax.text(x, y, ln, fontsize=fs, color=INK, va="top")
        y -= lh
    return y


def part_title(ax, x, y, pid, extra=""):
    en, ru, use = NAMES[pid]
    ax.text(x, y, "%s  %s" % (pid, en), fontsize=11, weight="bold", color=INK)
    ax.text(x, y - 5, "%s    qty 1    1.5 mm PET    %s" % (ru, extra), fontsize=7.5, color="#333")


def leader(ax, p, q, text, fs=7, ha="left"):
    ax.annotate(text, xy=p, xytext=q, fontsize=fs, color=INK, ha=ha, va="center", zorder=8,
                arrowprops=dict(arrowstyle="-", color=INK, lw=0.5, shrinkA=0, shrinkB=0),
                bbox=dict(fc="white", ec="none", pad=0.8))


def net_area(pid):
    o, i = load(pid)
    return Polygon(o).area - sum(Polygon(h).area for h in i)


# ---------------------------------------------------------------- sheet 1: nesting + table + cutting notes
def sheet1():
    fig, ax = page("1")
    ax.text(14, A3[1] - 18, "SHEET LAYOUT - 1.5 mm PET", fontsize=14, weight="bold", color=INK)
    ax.text(14, A3[1] - 24.5, "Scale 1 : 2.   Origin = lower-left corner of the sheet.   Layers: CUT_INNER (blue) cut first, CUT_OUTER (black) cut last.",
            fontsize=7.5, color="#333")
    S = 0.5
    ox, oy = 40, 150
    SW, SH = 600, 250
    ax.add_patch(Rectangle((ox, oy), SW * S, SH * S, fill=False, ls=(0, (6, 3)), lw=0.8, ec="#555"))
    ax.text(ox + SW * S - 2, oy + SH * S + 2, "sheet 600 x 250 (fits inside the 600 x 450 stock)", fontsize=7, ha="right", color="#555")
    items = sheet_items()
    tx0 = None
    for pid, b, rot, holes in items:
        outer = None
        for l, p, c in read_dxf(os.path.join(SRC, "SHEET_1_5mm.dxf")):
            if l == "CUT_OUTER" and abs(Polygon(p).bounds[0] - b[0]) < 0.01 and abs(Polygon(p).bounds[1] - b[1]) < 0.01:
                outer = p
        pts = [(ox + x * S, oy + y * S) for x, y in outer]
        ax.add_patch(MPoly(pts, closed=True, fc=TINT, ec=INK, lw=1.0, zorder=2))
        for l, p, c in holes:
            ax.add_patch(MPoly([(ox + x * S, oy + y * S) for x, y in p], closed=True, fc=WIN, ec="#1457c7", lw=1.0, zorder=3))
        cx, cy = ox + (b[0] + b[2]) / 2 * S, oy + (b[1] + b[3]) / 2 * S
        w, h = b[2] - b[0], b[3] - b[1]
        lx = cx if pid != "F1-02" else ox + 363 * S
        ly = cy + 7 if pid != "F1-02" else cy + 10
        ax.text(lx, ly, pid, ha="center", va="center", fontsize=10, weight="bold", color=INK, zorder=7)
        ax.text(lx, ly - 7, "%.1f x %.1f" % (w, h), ha="center", va="center", fontsize=7.5, color=INK, zorder=7)
        if rot:
            ax.text(lx, ly - 13, "rotated 90 deg" if pid != "F1-02" else "rotated\n90 deg", ha="center", va="center", fontsize=6.3, color="#a33", zorder=7)
        # position dimensions along the bottom
        dim_h(ax, ox + b[0] * S, ox + b[2] * S, oy + b[1] * S, oy - 5 - (3 if pid in ("F1-02", "F1-04") else 0), "%.1f" % w, fs=6.8)
    # gap + margin dims
    gaps = [(items[i][1][2], items[i + 1][1][0]) for i in range(len(items) - 1)]
    ytop = oy + 45 * S
    for g0, g1 in gaps:
        dim_h(ax, ox + g0 * S, ox + g1 * S, ytop, ytop, "%.0f" % (g1 - g0), fs=6.5, ext=False)
    dim_h(ax, ox, ox + items[0][1][0] * S, ytop, ytop, "%.0f" % items[0][1][0], fs=6.5, ext=False)
    maxx = max(i[1][2] for i in items); maxy = max(i[1][3] for i in items)
    dim_v(ax, oy, oy + items[0][1][1] * S, ox, ox - 7, "%.0f" % items[0][1][1], fs=6.8)
    dim_v(ax, oy, oy + maxy * S, ox + SW * S, ox + SW * S + 8, "%.1f" % maxy, fs=6.8)
    ax.text(ox + SW * S + 14, oy + maxy * S / 2, "used height", rotation=90, fontsize=6.5, color="#555", va="center")
    # parts table
    ty = 138
    ax.text(14, ty, "PARTS LIST", fontsize=10.5, weight="bold", color=INK)
    cols = [14, 38, 100, 172, 196, 224, 262]
    heads = ["ID", "Part", "Blank, mm", "Qty", "Net area", "Mass*", "Position on sheet (x, y of lower-left corner, mm)"]
    y = ty - 8
    for x, hd in zip(cols, heads):
        ax.text(x, y, hd, fontsize=7.5, weight="bold", color=INK)
    ax.plot([12, 408], [y - 2, y - 2], lw=0.7, c=INK)
    tot_a = 0.0
    y -= 7
    for pid, b, rot, holes in sorted(items, key=lambda t: t[0]):
        ob = Polygon(load(pid)[0]).bounds
        a = net_area(pid); tot_a += a
        m = (a * T / 1000 * PET_RHO[0], a * T / 1000 * PET_RHO[1])
        row = [pid, NAMES[pid][0], "%.1f x %.1f" % (ob[2] - ob[0], ob[3] - ob[1]), "1", "%.0f mm2" % a, "%.0f-%.0f g" % m,
               "(%.1f, %.1f)%s" % (b[0], b[1], "   rotated 90 deg" if rot else "")]
        for x, v in zip(cols, row):
            ax.text(x, y, v, fontsize=7.3, color=INK)
        y -= 6
    ax.plot([12, 408], [y + 3.5, y + 3.5], lw=0.5, c="#888")
    ax.text(cols[1], y - 1, "Total", fontsize=7.5, weight="bold"); ax.text(cols[3], y - 1, "4", fontsize=7.5, weight="bold")
    ax.text(cols[4], y - 1, "%.0f mm2" % tot_a, fontsize=7.5, weight="bold")
    ax.text(cols[5], y - 1, "%.0f-%.0f g" % (tot_a * T / 1000 * PET_RHO[0], tot_a * T / 1000 * PET_RHO[1]), fontsize=7.5, weight="bold")
    ax.text(14, y - 7, "* calculated: net area x 1.5 mm x density %.2f-%.2f g/cm3 (PETG .. PET); weigh the real sheet to confirm." % PET_RHO,
            fontsize=6.5, color="#555")
    # cutting notes
    note(ax, 14, 68, [
        "1. Measure the sheet thickness first: 1.5 +/- 0.1 mm. Keep the protective film on until all parts are cut and bent.",
        "2. Cut CUT_INNER (windows) first, CUT_OUTER (outlines) last. Router: bit 3 or 3.175 mm, outline Outside, window Inside.",
        "3. The small circles in the corners (R1.65, dog-bone reliefs) are intentional: they let a round bit reach the corners. Do not remove them.",
        "4. Cut a test strip from the offcut first: check edge melting/cracking and the feed. Slow feed, tape the sheet to the table, keep the dust out.",
        "5. Bend only after cutting. F1-02 and F1-03 are developed blanks: the bend axes are parallel to the 90 mm edge. Bend cold over a R90 former,",
        "    hold until it sets; PET springs back, so fix the ends in their slots/glue as in the assembly.",
        "6. Gap between parts 6 mm, margin 10 mm. Do not mirror the parts.",
    ], head="CUTTING NOTES", lh=4.9, fs=7.2)
    return fig


# ---------------------------------------------------------------- sheet 2: F1-01 and F1-04 at 1:1
def sheet2():
    fig, ax = page("2")
    ax.text(14, A3[1] - 18, "PART DRAWINGS (1 : 1)", fontsize=14, weight="bold", color=INK)
    # F1-01
    o, _ = load("F1-01"); b = Polygon(o).bounds
    X, Y = 26, 34
    poly(ax, o, X, Y)
    w, h = b[2] - b[0], b[3] - b[1]
    dim_h(ax, X, X + w, Y + h, Y + h + 8, "%.1f" % w, fs=9)
    dim_v(ax, Y, Y + h, X, X - 10, "%.1f" % h, fs=9)
    leader(ax, (X + w - 0.6, Y + h - 0.6), (X + w + 7, Y + h - 14), "corner R2 (all 4)")
    ax.text(X + w / 2, Y + h / 2, "F1-01\nplain skin, no holes", ha="center", va="center", fontsize=10, color="#777", zorder=3)
    part_title(ax, X, Y + h + 19, "F1-01", "%.1f x %.1f" % (w, h))
    # F1-04
    o, _ = load("F1-04"); b = Polygon(o).bounds
    X4, Y4 = 290, 150
    poly(ax, o, X4, Y4)
    w4, h4 = b[2] - b[0], b[3] - b[1]
    dim_h(ax, X4, X4 + w4, Y4, Y4 - 9, "%.1f" % w4, fs=9)
    dim_v(ax, Y4, Y4 + h4, X4 + w4, X4 + w4 + 9, "%.1f" % h4, fs=9)
    ax.text(X4 + w4 / 2, Y4 + h4 / 2, "F1-04", ha="center", va="center", fontsize=10, color="#777", zorder=3)
    part_title(ax, X4, Y4 + h4 + 14, "F1-04", "%.1f x %.1f" % (w4, h4))
    note(ax, X4, Y4 + h4 + 5, [], head=None)
    note(ax, 250, 120, [
        "F1-01  Ramp skin: flat, glued on the ramp plate (V2 ramp, plywood 4 mm).",
        "             Only the outline is cut; 4 corners R2.",
        "F1-04  Hood liner: developed length %.2f mm along the arc x %.0f mm width (hood half width 34 - 2 mm, both sides)." % (w4, h4),
        "             It is glued on the inner arc of the printed hood (PETG), the 64 mm side along the hood axis.",
        "Rectangle only: no holes, no reliefs.",
    ], head="NOTES", fs=7.2, lh=4.6)
    return fig


# ---------------------------------------------------------------- sheet 3: F1-02 and F1-03 at 1:1
def sheet3():
    fig, ax = page("3")
    ax.text(14, A3[1] - 18, "PART DRAWINGS (1 : 1)", fontsize=14, weight="bold", color=INK)
    # F1-02
    o, inn = load("F1-02"); b = Polygon(o).bounds
    X, Y = 62, 72
    poly(ax, o, X, Y)
    for h in inn:
        poly(ax, h, X, Y, fill=WIN, ec="#1457c7", lw=1.0, z=3)
    w, hh = b[2], b[3]
    # window (nominal) and notch from the long straight segments
    segs = [(o[i], o[(i + 1) % len(o)]) for i in range(len(o))]
    long = [(a, c) for a, c in segs if math.dist(a, c) >= 3]
    notch_x = sorted({round(a[0], 2) for a, c in long if abs(a[0] - c[0]) < 1e-6 and 0 < a[0] < w})
    notch_bot = [a[1] for a, c in long if abs(a[1] - c[1]) < 1e-6 and 0 < a[1] < hh][0]
    ih = inn[0]
    wl = [(a, c) for a, c in [(ih[i], ih[(i + 1) % len(ih)]) for i in range(len(ih))] if math.dist(a, c) >= 3]
    wx = sorted({round(a[0], 2) for a, c in wl if abs(a[0] - c[0]) < 1e-6})
    wy = sorted({round(a[1], 2) for a, c in wl if abs(a[1] - c[1]) < 1e-6})
    nx0, nx1 = notch_x[0], notch_x[-1]
    # dimensions: bottom width, left height + notch depth, top chain, right chain
    dim_h(ax, X, X + w, Y, Y - 10, "%.1f" % w, fs=9)
    dim_v(ax, Y, Y + hh, X, X - 22, "%.2f  (developed length)" % hh, fs=9)
    dim_v(ax, Y + notch_bot, Y + hh, X, X - 10, "%.1f" % (hh - notch_bot), fs=8.5)
    ytop = Y + hh
    dim_h(ax, X, X + nx0, ytop, ytop + 9, "%.1f" % nx0, fs=8.5)
    dim_h(ax, X + nx0, X + nx1, ytop, ytop + 9, "%.1f  roller notch (open edge)" % (nx1 - nx0), fs=8.5)
    dim_h(ax, X + nx1, X + w, ytop, ytop + 9, "%.1f" % (w - nx1), fs=8.5)
    xr = X + w
    dim_v(ax, Y, Y + wy[0], xr, xr + 10, "%.1f" % wy[0], fs=8.5)
    dim_v(ax, Y + wy[0], Y + wy[1], xr, xr + 10, "%.1f" % (wy[1] - wy[0]), fs=8.5)
    dim_v(ax, Y + wy[1], Y + hh, xr, xr + 10, "%.2f" % (hh - wy[1]), fs=8.5)
    # window width chain inside
    yw = Y + (wy[0] + wy[1]) / 2
    dim_h(ax, X, X + wx[0], yw - 12, yw - 12, "%.1f" % wx[0], fs=7, ext=False)
    dim_h(ax, X + wx[0], X + wx[1], yw, yw, "%.1f x %.1f  roller window" % (wx[1] - wx[0], wy[1] - wy[0]), fs=8.5, ext=False)
    dim_h(ax, X + wx[1], X + w, yw - 12, yw - 12, "%.1f" % (w - wx[1]), fs=7, ext=False)
    leader(ax, (X + wx[0] - 0.9, Y + wy[0] - 0.9), (X - 18, Y + wy[0] - 16), "dog-bone relief R1.65 (every inner corner)")
    # bend arrows
    ax.annotate("", xy=(X + w + 36, Y + hh), xytext=(X + w + 36, Y), arrowprops=dict(arrowstyle="<->", color="#a33", lw=0.9), zorder=6)
    ax.text(X + w + 38.5, Y + hh / 2, "strip bends along this length, R90;\nbend axes parallel to the 90 mm edge", rotation=90, fontsize=7,
            color="#a33", va="center", ha="left")
    part_title(ax, X, Y + hh + 19, "F1-02", "%.1f x %.2f" % (w, hh))

    # F1-03
    o3, _ = load("F1-03"); b3 = Polygon(o3).bounds
    X3, Y3 = 238, 76
    poly(ax, o3, X3, Y3)
    w3, h3 = b3[2], b3[3]
    s3 = [(o3[i], o3[(i + 1) % len(o3)]) for i in range(len(o3))]
    l3 = [(a, c) for a, c in s3 if math.dist(a, c) >= 3]
    step_y = [a[1] for a, c in l3 if abs(a[1] - c[1]) < 1e-6 and 0 < a[1] < h3][0]
    step_x = [a[0] for a, c in l3 if abs(a[0] - c[0]) < 1e-6 and 0 < a[0] < w3][0]
    dim_h(ax, X3, X3 + w3, Y3, Y3 - 10, "%.1f" % w3, fs=9)
    dim_v(ax, Y3, Y3 + h3, X3, X3 - 10, "%.1f" % h3, fs=9)
    ytop3 = Y3 + h3
    dim_h(ax, X3, X3 + step_x, ytop3, ytop3 + 9, "%.1f" % step_x, fs=8.5)
    dim_h(ax, X3 + step_x, X3 + w3, ytop3, ytop3 + 9, "%.1f  gate-blade notch" % (w3 - step_x), fs=8.5)
    dim_v(ax, Y3, Y3 + step_y, X3 + w3, X3 + w3 + 10, "%.1f" % step_y, fs=8.5)
    dim_v(ax, Y3 + step_y, ytop3, X3 + w3, X3 + w3 + 10, "%.1f" % (h3 - step_y), fs=8.5)
    leader(ax, (X3 + step_x + 1.3, Y3 + step_y + 1.3), (X3 + step_x - 34, Y3 + step_y - 22), "dog-bone relief R1.65")
    ax.annotate("", xy=(X3 + w3 + 32, Y3 + h3), xytext=(X3 + w3 + 32, Y3), arrowprops=dict(arrowstyle="<->", color="#a33", lw=0.9), zorder=6)
    ax.text(X3 + w3 + 34.5, Y3 + h3 / 2, "strip bends along this length;\nbend axes parallel to the 90 mm edge", rotation=90, fontsize=7,
            color="#a33", va="center", ha="left")
    part_title(ax, X3, Y3 + h3 + 19, "F1-03", "%.1f x %.1f" % (w3, h3))

    note(ax, 238, 215, [
        "F1-02  Bend wall: window %.0f x %.0f (roller row) and an open notch %.0f wide (next roller row). Both are edge-to-edge"
        % (wx[1] - wx[0], wy[1] - wy[0], nx1 - nx0),
        "             clearances for the rollers; keep the 3 mm side webs (%.1f mm each side of the window) - do not widen the window." % wx[0],
        "F1-03  Inner guide: the notch at the top corner clears the gate blade. Total developed length %.1f mm." % h3,
        "The long edges (151.8 and 62.6 mm) are the lengths measured along the strip after bending, not straight distances.",
        "Check fit on paper/cardboard first: print the 1:1 outlines, bend the template over the R90 former, then cut PET.",
    ], head="NOTES", fs=6.9, lh=4.5)
    return fig


def main():
    os.makedirs(OUT, exist_ok=True)
    pdf = os.path.join(OUT, "Pulsar_PET_1.5mm_Drawing.pdf")
    with PdfPages(pdf) as pp:
        for i, fn in enumerate((sheet1, sheet2, sheet3), 1):
            fig = fn()
            fig.savefig(os.path.join(OUT, "sheet%d.png" % i), dpi=110)
            pp.savefig(fig)
            plt.close(fig)
    print("wrote", os.path.relpath(pdf, ROOT).encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
