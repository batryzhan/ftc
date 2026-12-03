"""Draw the Pulsar V2 master sketch (side + top) from v2_layout numbers.

Usage: python cad/tools/v2_layout_draw.py docs/v2-master-sketch.png
"""
import math, sys, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Arc, Wedge

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v2_layout import *  # noqa

INK, GRID, ACC, BALL, PLY, PRINT = "#22252A", "#9aa0a6", "#7B3FE4", "#F2C200", "#3A3F47", "#7B3FE4"


def rect(a, x0, y0, x1, y1, **kw):
    a.add_patch(Rectangle((min(x0, x1), min(y0, y1)), abs(x1 - x0), abs(y1 - y0), **kw))


def side(ax):
    ax.set_title("Вид сбоку (сечение X = 0). Турель yaw 0 = выстрел назад (+Y)", fontsize=12)
    ax.plot([-420, 420], [FLOOR, FLOOR], color=INK, lw=2)
    rect(ax, -CUBE / 2, FLOOR, CUBE / 2, FLOOR + CUBE, fill=False, ec="#d93025", lw=1.2, ls="--")
    rect(ax, -BUILD / 2, FLOOR, BUILD / 2, FLOOR + BUILD, fill=False, ec="#188038", lw=1.2, ls=":")
    ax.text(-CUBE / 2 + 4, FLOOR + CUBE + 6, "стартовый куб 457.2 (R102)", color="#d93025", fontsize=8)
    ax.text(-BUILD / 2 + 4, FLOOR + BUILD - 14, "цель 445", color="#188038", fontsize=8)
    rect(ax, 222.9 - R105[1], FLOOR, 222.9, FLOOR + R105[2], fill=False, ec="#f29900", lw=1, ls="-.")
    ax.text(222.9 - R105[1] + 4, FLOOR + R105[2] - 16, "R105: 610 × 736.5", color="#f29900", fontsize=8)
    # Strafer
    rect(ax, -CH_HALF_LEN, -CH_HALF_H, CH_HALF_LEN, CH_HALF_H, fc="#d9d9d9", ec=GRID, lw=0.8)
    for y0, y1 in (XM_MID, XM_REAR):
        rect(ax, y0, -CH_HALF_H, y1, CH_HALF_H, fc="#c8c8c8", ec=GRID, lw=0.8)
    for wy in (-WHEEL_Y, WHEEL_Y):
        ax.add_patch(Circle((wy, 0), WHEEL_R, fc="none", ec=INK, lw=1.2))
    # ball path, walls
    ss = np.linspace(0, s_arc_end + 75, 300)
    P = np.array([path(s)[0] for s in ss]); Tn = np.array([path(s)[1] for s in ss])
    Nn = np.stack([-Tn[:, 1], Tn[:, 0]], 1)
    outer = P - Nn * (BALL_TOL / 2 + 1.5); inner = P + Nn * (BALL_TOL / 2 + 1.5)
    ax.plot(outer[:, 0], outer[:, 1], color=PLY, lw=3, label="рампа / внешняя стенка (фанера 4 + PC 1.5)")
    m = ss > s_line - 30
    ax.plot(inner[m, 0], inner[m, 1], color=ACC, lw=2, label="внутренняя направляющая PC (изгиб + вертикаль)")
    ax.plot(P[:, 0], P[:, 1], color="#a68500", lw=1, ls="--", label="ось траектории шарика")
    lip = foot - n * BR
    ax.plot([lip[0] - 20 / math.tan(RAMP), lip[0]], [FLOOR + 4, lip[1]], color=PLY, lw=3)
    for name, s, c, sd in rollers:
        ax.add_patch(Circle(c, GECKO_R, fc="#333", ec="k", lw=0.8, alpha=0.9))
        ax.add_patch(Circle(c, 2.6, fc="#bbb"))
        ax.text(c[0] - 8, c[1] + GECKO_R + 3, name, fontsize=8, weight="bold")
    ax.add_patch(Circle((-250, FLOOR + BR), BR, fc=BALL, ec="#a68500", alpha=0.6))
    for s in mag:
        ax.add_patch(Circle(path(s)[0], BR, fc=BALL, ec="#a68500", alpha=0.85))
    ax.text(-300, FLOOR + BALL_D + 6, "Pollen Ø71\n(коридор Ø75)", fontsize=7)
    # deck, ring, turret plate
    rect(ax, -95, deck_bot, 186, deck_top, fc=PLY, ec="k", lw=0.6)
    for sg in (-1, 1):
        rect(ax, YT + sg * RING_BORE / 2, deck_top, YT + sg * RING_OD / 2, ring_top - 4, fc=ACC, ec="k", lw=0.5, alpha=0.8)
        rect(ax, YT + sg * (RING_OD / 2 - 2), ring_top - 12, YT + sg * ring_gear_tip / 2, ring_top, fc=ACC, ec="k", lw=0.5)
        rect(ax, YT + sg * RING_BORE / 2, ring_top, YT + sg * 98, tplate_top, fc=PLY, ec="k", lw=0.6)
        ax.add_patch(Circle((YT + sg * RING_RACE_D / 2, deck_top + 8), 3, fc="#888"))
    ax.text(-90, deck_bot - 4, "дека 6 мм", fontsize=7, va="top", color="w")
    # flywheel + hood
    F = np.array([YT + F_u, Zf])
    ax.add_patch(Circle(F, FLY_R, fc="#555", ec="k", lw=1, alpha=0.85))
    ax.add_patch(Circle(F, 3, fc="#ddd"))
    ax.text(F[0] - 30, F[1] - 25, "REV-41-1267 ×2\nØ104", fontsize=7, color="w")
    for ph, col, lw in ((HOOD_PHI[0], ACC, 2.8), (HOOD_PHI[1], "#b39ddb", 1.5)):
        ax.add_patch(Arc(F, 2 * (hood_R + 2), 2 * (hood_R + 2), theta1=180 - ph, theta2=180, color=col, lw=lw))
    ax.plot([YT - BR - 2, YT - BR - 2], [tplate_top, Zf], color=ACC, lw=2.8, label="капюшон (Hood) PETG, φ 22–40°")
    for ph, ls in ((22, "-"), (30, "--"), (40, ":")):
        e, el = exit_ball(ph)
        e = e + np.array([YT, 0])
        d = np.array([math.cos(math.radians(el)), math.sin(math.radians(el))])
        ax.annotate("", xy=e + d * 160, xytext=e, arrowprops=dict(arrowstyle="->", color="#d93025", lw=1.3, ls=ls))
        ax.text(*(e + d * 165), f"{el:.0f}°", color="#d93025", fontsize=8)
    eb, _ = exit_ball(30)
    ax.add_patch(Circle(eb + np.array([YT, 0]), BR, fc=BALL, ec="#a68500", alpha=0.5))
    ax.add_patch(Circle((YT, contact_start), BR, fc="none", ec="#a68500", ls=":"))
    MU = np.array([YT + mot_u, Zf - 20])
    ax.add_patch(Circle(MU, HDHEX_D / 2, fc="#e8e8e8", ec="k", lw=1))
    ax.text(MU[0] + 22, MU[1] + 40, "REV-41-1600 ×2 (по бокам)", fontsize=7)
    # kicker (fixed on the chassis, under the deck)
    KP = np.array([YT - 85.0, deck_bot - 14])
    tip0 = np.array([YT - 6, staged - BR - 2]); tip1 = tip0 + np.array([6, kick_stroke])
    ax.plot(*zip(KP, tip0), color="#1a73e8", lw=2.5); ax.plot(*zip(KP, tip1), color="#1a73e8", lw=1.2, ls="--")
    ax.add_patch(Circle(KP, 5, fc="#1a73e8"))
    ax.text(KP[0] - 95, KP[1] + 8, f"Kicker REV-41-3334\nход {kick_stroke:.0f} мм", fontsize=7, color="#1a73e8")
    # COTS below the deck
    rect(ax, 55, CH_HALF_H + 2, 55 + BATT[0], CH_HALF_H + 2 + BATT[2], fc="#e0e0e0", ec="k", lw=0.8)
    ax.text(58, CH_HALF_H + 30, "батарея REV-31-1302", fontsize=7)
    rect(ax, 186, 55, 186 + CH_BOX[2], 55 + CH_BOX[1], fc="#e0e0e0", ec="k", lw=0.8)
    ax.text(222, 120, "Control Hub", fontsize=7, rotation=90)
    rect(ax, 205, 165, 216, 200, fc="#d93025", ec="k", lw=0.6)
    ax.text(222, 168, "MAIN\nSWITCH", fontsize=6.5, color="#d93025")
    rect(ax, YT - 18, deck_bot - CORE_HEX[0], YT + 18, deck_bot, fc="none", ec="#555", lw=1, ls="--")
    ax.text(YT - 16, deck_bot - 50, "Core Hex\nX=−108", fontsize=6.5, color="#555")
    rect(ax, -55, 40, 53, 40 + HDHEX_D, fc="none", ec="#555", lw=1, ls="--")
    ax.text(-52, 44, "REV-41-1600 интейк, X=+90", fontsize=6.5, color="#555")
    # Garden scoop
    ax.plot(*zip(G_PIVOT, G_PIVOT + np.array([-6, 110])), color=PRINT, lw=3)
    ax.plot(*zip(G_PIVOT, g_tip_dep), color=PRINT, lw=2, ls="--")
    ax.add_patch(Circle(G_PIVOT, 5, fc=PRINT))
    ax.text(-415, FLOOR + 95, f"Garden-скребок\nсложен / развёрнут\n+{g_reach:.0f} мм вперёд", fontsize=7, color=PRINT)
    for zz, lab in ((deck_top, "дека"), (Zf, "ось маховика"), (FLOOR + top_hood, "верх капюшона (max)")):
        ax.plot([290, 320], [zz, zz], color=INK, lw=0.8)
        ax.text(323, zz - 4, f"{lab}: {zz - FLOOR:.0f}", fontsize=7.5)
    ax.set_xlim(-430, 470); ax.set_ylim(FLOOR - 20, FLOOR + 760)
    ax.set_xlabel("Y, мм (перёд = −Y)"); ax.set_ylabel("Z, мм (пол = −52)")
    ax.legend(loc="upper left", fontsize=7)


def top(at):
    at.set_title("Вид сверху: турель ±135°, ометание, COTS и инспекция", fontsize=12)
    rect(at, -CUBE / 2, -CUBE / 2, CUBE / 2, CUBE / 2, fill=False, ec="#d93025", lw=1.2, ls="--")
    rect(at, -BUILD / 2, -BUILD / 2, BUILD / 2, BUILD / 2, fill=False, ec="#188038", lw=1.2, ls=":")
    for sd in (-1, 1):
        rect(at, sd * CH_X_IN, -CH_HALF_LEN, sd * CH_X_OUT, CH_HALF_LEN, fc="#d9d9d9", ec=GRID)
        rect(at, sd * CH_X_OUT, -CH_HALF_LEN + 6, sd * (CH_X_OUT + 6), CH_HALF_LEN - 6, fc=PLY, ec="k", lw=0.5)
        for fr in (-1, 1):
            rect(at, sd * WHEEL_X_IN, fr * WHEEL_Y - WHEEL_R, sd * WHEEL_X_OUT, fr * WHEEL_Y + WHEEL_R, fc="none", ec=INK, lw=1.2)
        rect(at, sd * (CH_X_OUT + 6), -88, sd * (CH_X_OUT + 16), 88, fc="#1a73e8" if sd > 0 else "#d93025", ec="k", lw=0.6)
    at.text(CH_X_OUT + 18, -70, "ROBOT SIGN 165×64", fontsize=7, rotation=90)
    at.text(-CH_X_OUT - 30, -70, "ROBOT SIGN 165×64", fontsize=7, rotation=90)
    for y0, y1 in (XM_MID, XM_REAR):
        rect(at, -CH_X_IN, y0, CH_X_IN, y1, fc="#c8c8c8", ec=GRID)
    for sg in (-1, 1):
        at.plot([sg * 120, sg * 120, sg * 51, sg * 51], [-215, -150, -75, YT + 40], color=PLY, lw=2.5)
    for name, s, c, sd in rollers:
        w = 240 if c[0] < -130 else 90
        at.plot([-w / 2, w / 2], [c[0], c[0]], color="#333", lw=6, alpha=0.55)
        at.text(w / 2 + 3, c[0] - 3, name, fontsize=7)
    for xb in (-76, 0, 76):
        at.add_patch(Circle((xb, -250), BR, fc=BALL, ec="#a68500", alpha=0.6))
    at.add_patch(Circle((0, YT), sweep_R, fc="none", ec=ACC, lw=1.2, ls="--"))
    at.text(-sweep_R * 0.75, YT + sweep_R * 0.78, f"ометание турели R{sweep_R:.0f}", color=ACC, fontsize=8)
    at.add_patch(Circle((0, YT), ring_gear_tip / 2, fc=ACC, alpha=0.25, ec=ACC))
    at.add_patch(Circle((0, YT), RING_BORE / 2, fc="white", ec=ACC))
    at.add_patch(Wedge((0, YT), 130, 90 - YAW_LIMIT, 90 + YAW_LIMIT, width=6, fc="#34a853", alpha=0.6))
    at.add_patch(Wedge((0, YT), 130, 270 - (180 - YAW_LIMIT), 270 + (180 - YAW_LIMIT), width=16, fc="#d93025", alpha=0.45))
    at.text(-60, YT - 160, "мёртвая зона 90° вперёд\n(жёсткие упоры ±135°)", fontsize=7, color="#d93025")
    rect(at, -PLATE_W - 6, YT - BR - 10, PLATE_W + 6, YT + F_u + FLY_R + 8, fc="none", ec=INK, lw=1.2)
    rect(at, -FLY_W / 2, YT + F_u - FLY_R, FLY_W / 2, YT + F_u + FLY_R, fc="#555", alpha=0.8)
    for sd in (-1, 1):
        rect(at, sd * mot_w0, YT + mot_u - HDHEX_D / 2, sd * (mot_w1 - 8), YT + mot_u + HDHEX_D / 2, fc="#e8e8e8", ec="k")
    at.text(mot_w0 + 4, YT + mot_u + 24, "HD Hex", fontsize=7)
    at.annotate("", xy=(0, YT + 250), xytext=(0, YT + F_u), arrowprops=dict(arrowstyle="->", color="#d93025", lw=1.5))
    pin = np.array([-a_gear, YT])
    at.add_patch(Circle(pin, GEAR_M * (GEAR_Z1 + 2) / 2, fc=ACC, ec="k"))
    at.text(pin[0] - 30, pin[1] - 50, "Core Hex\nz24 → z84", fontsize=7)
    rect(at, -BATT[1] / 2, 55, BATT[1] / 2, 55 + BATT[0], fc="none", ec="k", ls="--")
    at.text(-42, 160, "батарея (низ)", fontsize=7)
    rect(at, -CH_BOX[0] / 2, 186, CH_BOX[0] / 2, 216, fc="#e0e0e0", ec="k")
    at.text(-30, 196, "Control Hub", fontsize=7)
    rect(at, 105, 204, 140, 216, fc="#d93025", ec="k"); at.text(96, 226, "MAIN SWITCH", fontsize=7, color="#d93025")
    rect(at, 71, -55, 109, 53, fc="none", ec="#555", ls="--"); at.text(112, -40, "мотор\nинтейка", fontsize=7)
    rect(at, 56, -30, 79, 24, fc="#1a73e8", alpha=0.5); at.text(58, 30, "kicker", fontsize=7, color="#1a73e8")
    rect(at, -170, g_tip_dep[0] - 4, 170, g_tip_dep[0] + 8, fc=PRINT, alpha=0.35)
    rect(at, -170, -224, 170, -214, fc=PRINT, alpha=0.9)
    at.text(-165, g_tip_dep[0] - 24, "Garden-скребок развёрнут / сложен в передний бампер", fontsize=7, color=PRINT)
    at.set_xlim(-300, 300); at.set_ylim(-400, 300)
    at.set_xlabel("X, мм"); at.set_ylabel("Y, мм (перёд = −Y)")


if __name__ == "__main__":
    fig, (ax, at) = plt.subplots(1, 2, figsize=(22, 11), gridspec_kw={"width_ratios": [1.15, 1]})
    for a in (ax, at):
        a.set_aspect("equal"); a.grid(True, color="#e6e8eb", lw=0.6)
    side(ax); top(at)
    fig.suptitle("Pulsar Robot V2 (Turret Edition) — Этап 1, Master Sketch", fontsize=15, weight="bold")
    fig.tight_layout()
    fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "docs/v2-master-sketch.png", dpi=110)
