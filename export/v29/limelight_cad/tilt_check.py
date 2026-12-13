"""Which camera tilt sees the target Hive tag plate? Geometry (mm) measured in FIRST's BIOBUZZ field CAD."""
import math
import numpy as np

HALF = 1829 - 14                    # inside half-width of the field (approx.)
CLEAR = 228                         # turret axis can't be closer to a wall than half the robot
LENS_R, LENS_H = 172.8, 289.8 + 52  # lens from turret axis / above floor (v2_design.py: z=-52 is the floor)
VF, HF = 42.0, 54.5                 # Limelight 3A FOV
PLATE_W, PLATE_L = 432.0, 127.0     # tag plate
S30, C30 = 0.5, math.cos(math.radians(30))

# target = raised end of the red audience cell: outward = -y.  (other three ends are mirror images)
C = np.array([-324.0, -327.5, 1261.5])
N = np.array([0.0, -S30, -C30])
U = np.array([1.0, 0, 0]); V = np.cross(N, U)
CORNERS = [C + U * a * PLATE_W / 2 + V * b * PLATE_L / 2 for a in (-1, 1) for b in (-1, 1)]

xs = np.arange(-HALF + CLEAR, HALF - CLEAR + 1, 40.0)
ys = np.arange(-HALF + CLEAR, -327.5, 40.0)      # outer side of the raised end


def view(tx, ty, tilt):
    """-> (ground dist lens-tag, incidence deg, vertically in view, horizontally in view)"""
    d = C[:2] - (tx, ty)
    yaw = d / np.linalg.norm(d)
    lens = np.array([tx + yaw[0] * LENS_R, ty + yaw[1] * LENS_R, LENS_H])
    t = math.radians(tilt)
    f = np.array([yaw[0] * math.cos(t), yaw[1] * math.cos(t), math.sin(t)])
    up = np.array([-yaw[0] * math.sin(t), -yaw[1] * math.sin(t), math.cos(t)])
    r = np.cross(f, up)
    vs, hs = [], []
    for p in CORNERS:
        q = p - lens
        vs.append(math.degrees(math.atan2(q @ up, q @ f)))
        hs.append(math.degrees(math.atan2(q @ r, q @ f)))
    w = lens - C
    inc = math.degrees(math.acos(max(-1, min(1, N @ w / np.linalg.norm(w)))))
    return np.linalg.norm(C[:2] - lens[:2]), inc, max(map(abs, vs)) <= VF / 2, max(map(abs, hs)) <= HF / 2


def coverage(tilt, dmin, imax=65):
    n = ok = 0
    for x in xs:
        for y in ys:
            dist, inc, v, h = view(x, y, tilt)
            if dist < dmin or inc > imax:
                continue
            n += 1
            ok += v and h
    return ok, n


print("lens height %.0f, target plate centre %.0f" % (LENS_H, C[2]))
print("elevation to tag by ground distance: " + ", ".join("%.1f m=%.0f" % (d / 1000, math.degrees(math.atan((C[2] - LENS_H) / d))) for d in (600, 800, 1000, 1200, 1500, 2000, 2300)))
dd = [view(x, y, 25)[0] for x in xs for y in ys if view(x, y, 25)[1] <= 65]
print("usable lens-tag ground distance on the field: %.2f..%.2f m" % (min(dd) / 1000, max(dd) / 1000))
for dmin in (500, 800, 1000):
    print("\nshots from >= %.1f m: share of usable spots where the whole plate is in view" % (dmin / 1000))
    for tilt in (15, 20, 25, 30, 32, 35, 38, 40, 45):
        ok, n = coverage(tilt, dmin)
        print("  tilt %2d: %5.1f %%  (%d/%d)" % (tilt, 100 * ok / n, ok, n))
# closest / farthest distance straight ahead of the tag per tilt
for tilt in (25, 30, 35):
    ds = [view(C[0], y, tilt) for y in np.arange(C[1] - 150, -4000, -10)]
    good = [d for d, inc, v, h in ds if v and h]
    print("tilt %d: straight-ahead range from %.2f m to %.2f m" % (tilt, min(good) / 1000, max(good) / 1000))
