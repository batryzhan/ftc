"""To-scale silhouette comparison: Strafer V4 (estimated frame) | our belt drivetrain V0.6 (CAD renders) | 18 in start cube."""
import os, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.patches import Rectangle, FancyBboxPatch
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
for w in (400, 600, 800):
    fm.fontManager.addfont(os.path.join(ROOT, "portfolio", "fonts", f"Montserrat-{w}.ttf"))
plt.rcParams["font.family"] = "Montserrat"
V = os.path.join(ROOT, "export", "belt_dt", "views")
MMPX = 0.4                      # renders: 0.4 mm per pixel, image centre = world (y=0, z=50)
GRAY, RED, BLUE = "#4a4f57", "#d11a1a", "#1A5CE0"

def load(n):
    im = Image.open(os.path.join(V, n + ".png")).convert("RGB")
    a = np.asarray(im).astype(int)
    alpha = (a.sum(-1) < 750).astype(np.uint8) * 255          # white background -> transparent
    return np.dstack([a, alpha]).astype(np.uint8)

top, side = load("top"), load("side")
H, W = top.shape[:2]
fig, ax = plt.subplots(figsize=(16, 9.6), dpi=150)
CX = {"s": -560, "o": 0, "c": 640}
YT, YS = 560, -300               # row baselines (mm): top-view centre y, side-view ground z=0 row offset

def dim_h(x0, x1, y, text):
    ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.4))
    ax.text((x0 + x1) / 2, y + 12, text, color=RED, ha="center", fontsize=11, fontweight="bold")
def dim_v(x, y0, y1, text, left=False):
    ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", color=RED, lw=1.4))
    ax.text(x + (-14 if left else 14), (y0 + y1) / 2, text, color=RED, ha="right" if left else "left", va="center", fontsize=11, fontweight="bold")

# ---- top views ----
# Strafer: real silhouette from goBILDA CAD (3209-0001-0004), rendered at the same 0.4 mm/px; rotated so the 432 mm side faces fore-aft like ours
SD = os.path.join(ROOT, "export", "belt_dt", "strafer")
def load_s(n, rot=0):
    im = Image.open(os.path.join(SD, n + ".png")).convert("RGBA")
    a = np.asarray(im).copy(); mask = a[..., 3] > 0
    ys, xs = np.nonzero(mask); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return np.rot90(a, rot)
st = load_s("top", 1); sh, sw = st.shape[:2]
x0, y0 = CX["s"], YT
ax.imshow(st, extent=[x0 - sw * MMPX / 2, x0 + sw * MMPX / 2, y0 - sh * MMPX / 2, y0 + sh * MMPX / 2], zorder=2)
ax.text(x0, y0 + 250, "goBILDA Strafer V4", ha="center", fontsize=14, fontweight="bold")
dim_h(x0 - sw * MMPX / 2, x0 + sw * MMPX / 2, y0 - 275, f"{sw * MMPX:.0f} mm"); dim_v(x0 - sw * MMPX / 2 - 20, y0 - sh * MMPX / 2, y0 + sh * MMPX / 2, f"{sh * MMPX:.0f} mm", left=True)
# ours
ax.imshow(top, extent=[CX["o"] - W * MMPX / 2, CX["o"] + W * MMPX / 2, YT - H * MMPX / 2, YT + H * MMPX / 2], zorder=2)
ax.text(CX["o"], YT + 250, "Pulsar belt drivetrain V0.6", ha="center", fontsize=14, fontweight="bold", color=BLUE)
dim_h(CX["o"] - 225, CX["o"] + 225, YT - 275, "450 mm"); dim_v(CX["o"] + 250, YT - 195, YT + 195, "390 mm")
# start cube
ax.add_patch(Rectangle((CX["c"] - 228.6, YT - 228.6), 457.2, 457.2, fill=False, ec=GRAY, lw=1.6, ls="--"))
ax.text(CX["c"], YT + 250, "FTC start size 18 in", ha="center", fontsize=14, fontweight="bold")
dim_h(CX["c"] - 228.6, CX["c"] + 228.6, YT - 275, "457.2 mm"); dim_v(CX["c"] + 245, YT - 228.6, YT + 228.6, "457.2 mm")
ax.text(CX["c"], YT, "reference\n(max start\nenvelope)", ha="center", va="center", color=GRAY, fontsize=11)
ax.text(-890, YT + 290, "TOP VIEW", fontsize=11, color=GRAY, fontweight="bold")

# ---- side views (ground z = 0 at y = YS) ----
ax.imshow(side, extent=[CX["o"] - W * MMPX / 2, CX["o"] + W * MMPX / 2, YS + 50 - H * MMPX / 2, YS + 50 + H * MMPX / 2], zorder=2)
dim_v(CX["o"] + 215, YS, YS + 112, "112 mm")
ax.plot([-880, 940], [YS, YS], color="#999", lw=1)
ax.add_patch(Rectangle((CX["c"] - 228.6, YS), 457.2, 457.2, fill=False, ec=GRAY, lw=1.6, ls="--"))
dim_v(CX["c"] + 245, YS, YS + 457.2, "457.2 mm")
ss = load_s("side_y"); hh, ww = ss.shape[:2]
ax.imshow(ss, extent=[CX["s"] - ww * MMPX / 2, CX["s"] + ww * MMPX / 2, YS, YS + hh * MMPX], zorder=2)
dim_v(CX["s"] + ww * MMPX / 2 + 20, YS, YS + hh * MMPX, f"{hh * MMPX:.0f} mm")
ax.text(-890, YS + 480, "SIDE VIEW", fontsize=11, color=GRAY, fontweight="bold")

ax.text(-890, YS - 60, "Drawn to scale (1 mm = 1 mm). Strafer: goBILDA CAD model 3209-0001-0004 (Strafer Chassis Kit V4, 96 mm wheels), measured in Onshape; frame alone 432 × 360 × 48 mm.\n"
        "Ours: Onshape CAD of the Pulsar belt drivetrain V0.6 (104 mm wheels, 6 mm birch pods). Sizes are silhouettes measured on the renders (+/-1 mm).", fontsize=9, color=GRAY, va="top")
ax.set_xlim(-900, 960); ax.set_ylim(-440, 850); ax.set_aspect("equal"); ax.axis("off")
out = os.path.join(ROOT, "docs", "Pulsar_Belt_vs_Strafer_scale")
fig.savefig(out + ".png", bbox_inches="tight", facecolor="white"); fig.savefig(out + ".pdf", bbox_inches="tight", facecolor="white")
print("ok")
