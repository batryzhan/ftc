"""Pulsar V4 (BIOBUZZ, 30.12.2026): layout numbers with checks. Run: python cad/tools/v4_calc.py
Cross-checks the constants in cad/featurescript/pulsar_belt_drivetrain.fs. Frame: X right, +Y front, Z up, floor Z 0, mm."""
import math
import re
from pathlib import Path

CUBE = 457.2
# chassis
BELT_L, PULLEY_T, MY = 320, 16, 40
WY = MY + (BELT_L - PULLEY_T * 5) / 2
PLATE_LEN = 445
Y_FRONT_MAX = -PLATE_LEN / 2 + CUBE
WHEEL_D = 104
DRIVE_RPM = 312
# turret / shooter
TURRET_RATIO = 100 / 14
TURRET_Y = 90            # was 120 in V3: 120 + 142 = 262 sticks out of the cube now that the rear is at -222.5
TURRET_R = 142           # everything on the turret stays inside this radius
FLY_RPM = 6000 / 2.89 * 1.5
# balls
NECTAR = 91
# odometry pod goBILDA 3110-0001-0002: block 43 x 43 x 11, 4x M4 on 32 mm, height 57 (pressed) .. 86.9 (free)
POD_H_MIN, POD_H_MAX, POD_TOP = 57, 86.9, 72


def fs_constants():
    t = (Path(__file__).parents[1] / "featurescript" / "pulsar_belt_drivetrain.fs").read_text(encoding="utf-8")
    return {k: float(v) for k, v in re.findall(r"^const (\w+) = (-?[\d.]+);", t, re.M)}


def check():
    assert (320 - 16 * 5) / 2 + 40 == WY == 160
    assert abs(-PLATE_LEN / 2 + 457.2 - Y_FRONT_MAX) < 0.2 and abs(Y_FRONT_MAX - 234.7) < 0.01
    assert abs(435 / TURRET_RATIO - 60.9) < 0.1
    assert abs(6000 / 2.89 * 1.5 - 3114) < 2 and abs(FLY_RPM - 3114) < 2
    assert WY + WHEEL_D / 2 < PLATE_LEN / 2, "wheel sticks out of the pod"
    assert TURRET_Y + TURRET_R <= Y_FRONT_MAX, "turret leaves the start cube when it turns"
    # NECTAR going straight up on the turret axis must clear the front channel (Y 64, Z 76) and the deck edge (Y 50, Z 82)
    for y, z in ((64, 76), (50, 82)):
        need = z + math.sqrt((NECTAR / 2) ** 2 - (TURRET_Y - y) ** 2)
        assert need < 178 - NECTAR / 2, "ball has no room to turn up before the tube"
    assert POD_TOP - POD_H_MIN >= 10 and POD_H_MAX - POD_TOP >= 10, "pod needs travel both ways"
    fs = fs_constants()
    for k, v in dict(BELT_L=BELT_L, PULLEY_T=PULLEY_T, WY=WY, PL_Y=PLATE_LEN / 2, TURRET_Y=TURRET_Y, POD_TOP=POD_TOP).items():
        assert fs.get(k) == v, f"FeatureScript {k} = {fs.get(k)}, expected {v}"


if __name__ == "__main__":
    print(f"wheel axles Y +-{WY:.1f}, plate {PLATE_LEN}, front limit Y {Y_FRONT_MAX:.1f}")
    print(f"drive {math.pi * WHEEL_D / 1000 * DRIVE_RPM / 60:.2f} m/s (no load)")
    print(f"turret {435 / TURRET_RATIO:.1f} rpm, 180 deg in {30 / (435 / TURRET_RATIO):.2f} s (no load); front reach Y {TURRET_Y + TURRET_R}")
    print(f"flywheel {FLY_RPM:.0f} rpm (no load)")
    check()
    print("OK")
