"""Half cross-section (r-z) of the V3 turret stack, drawn from the same numbers as pulsar_v3_gears.fs."""
import os, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
mn, b = 1.5, math.radians(20)
pr = lambda z: mn * z / math.cos(b) / 2
BLUE, ORANGE, GREY, WHITE, BLK = "#1A5CE0", "#F28C1A", "#8C9199", "#EEEEEA", "#222"
fig, ax = plt.subplots(figsize=(11, 6.5), dpi=150)
R = lambda x0, z0, x1, z1, c, **k: ax.add_patch(Rectangle((x0, z0), x1 - x0, z1 - z0, fc=c, ec=BLK, lw=0.8, **k))
# T1 tube + Y + flange (turret, blue)
R(50, -13, 56, 58, BLUE); R(56, 0, pr(100) + 1.5, 15, BLUE); R(50, 58, 105, 62, BLUE)
R(54.3, 26, 63.5, 30, BLUE, alpha=0.55); R(54.3, 34, 63.5, 38, BLUE, alpha=0.55)   # radial roller pads (60/180/300 deg)
R(56, 18, 63.5, 28, BLUE, alpha=0.55); R(56, 36, 63.5, 46, BLUE, alpha=0.55)  # axial roller pads (0/120/240 deg)
# S ring (orange)
R(72, 20, pr(100) + 1.5, 44, ORANGE); R(64, 30, 72, 34, ORANGE)
# rollers
R(53.9, 30, 63.9, 34, WHITE)                                                # radial roller 10x4 on the lip edge
R(64, 16, 70, 30, WHITE, alpha=0.9); R(64, 34, 70, 48, WHITE, alpha=0.9)      # axial rollers (radial axle)
ax.plot([58.9, 58.9], [26, 38], color=BLK, lw=1.5)
for z in (23, 41): ax.plot([50.5, 71.5], [z, z], color=BLK, lw=1.5)
# chassis: T0, T2, pinions
R(56.5, -12, 70, 0, ORANGE); R(50.5, -16, 63, -13, BLUE)
R(pr(100) + pr(14) - pr(14) - 1.5, 0, pr(100) + 2 * pr(14) + 1.5, 15, GREY, alpha=0.7)
R(pr(100) + pr(42) - pr(42) - 1.5, 20, pr(100) + 2 * pr(42) + 1.5, 32, GREY, alpha=0.7)
R(pr(100) + pr(14) - pr(14) - 1.5, 32, pr(100) + 2 * pr(14) + 1.5, 44, GREY, alpha=0.7)
ax.axvline(0, color="#999", lw=0.8, ls="-.")
ax.axvspan(0, 50, color="#FFE37A", alpha=0.35); ax.text(22, 20, "ball path\nØ100\n(NECTAR 91)", ha="center", fontsize=9)
lab = [(53, 60, "T1 tube (turret)"), (95, 7.5, "Y 100T"), (120, 7.5, "B 14T (yaw motor, chassis)"), (95, 38, "S 100T"),
       (68, 31.6, "lip"), (150, 26, "A 42T (shooter motor, chassis)"), (120, 38, "C 14T (on turret, other angle)"),
       (63, -6, "T0 (chassis)"), (57, -18.5, "T2"), (80, 60, "T3 deck ring"), (65, 13, "")]
for x, z, t in lab: ax.text(x, z, t, fontsize=8, va="center")
ax.text(66, 49.5, "axial rollers ×2 (0/120/240°)", fontsize=7.5); ax.text(20, 36, "radial roller 10x4\n(60/180/300°) →", fontsize=7.5)
ax.set_xlim(-5, 185); ax.set_ylim(-22, 64); ax.set_aspect("equal")
ax.set_xlabel("radius, mm"); ax.set_ylabel("Z, mm"); ax.set_title("Pulsar V3 turret, half section (schematic, all stations folded into one plane)", fontsize=10)
fig.savefig(os.path.join(ROOT, "export", "belt_dt", "v3_gears", "section.png"), bbox_inches="tight", facecolor="white")
print("ok")
