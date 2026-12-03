"""Pulsar V2 (Turret Edition) - Stage 1 master layout: numbers + side/top drawing.

Frame = goBILDA Strafer assembly frame: X lateral, Y fore-aft (FRONT = -Y), Z up,
mecanum axle Z = 0, floor Z = -52. Millimetres.
The same numbers are built as sketches by cad/featurescript/pulsar_v2_master_layout.fs.

Usage: python cad/tools/v2_layout.py [out.png]
"""
import math, sys
import numpy as np

# ---------------- Stage 0: measured COTS / chassis ----------------
FLOOR = -52.0
WHEEL_R, WHEEL_Y, WHEEL_X_IN, WHEEL_X_OUT = 52.0, 168.0, 188.1, 225.9
CH_X_IN, CH_X_OUT, CH_HALF_LEN, CH_HALF_H = 132.0, 180.0, 216.0, 24.0
XM_MID, XM_REAR = (-24.0, 24.0), (144.0, 192.0)
CUBE, BUILD = 457.2, 445.0
R105 = (457.0, 610.0, 736.5)

BALL_D = 71.0; BR = BALL_D / 2; BALL_TOL = 75.0
GECKO_R, COMP = 24.0, 10.0
FLY_R, FLY_COMP, FLY_W = 52.05, 8.0, 50.0      # REV-41-1267 measured OD 104.1 x 25 (two wheels)
HDHEX_D, HDHEX_L1 = 38.7, 108.0                 # REV-41-1301 + 1 cartridge (3:1) + output, from REV-41-1600 STEP
CORE_HEX = (100.0, 37.0, 35.0)                  # REV-41-1300 bbox
CH_BOX = (143.0, 103.0, 29.6)                   # REV-31-1595
BATT = (147.3, 90.7, 23.0)                      # REV-31-1302
SERVO = (54.0, 43.6, 23.2)                      # REV-41-3334

# ---------------- Design parameters ----------------
RAMP = math.radians(35.0)
YT = 40.0                       # turret axis Y (X = 0)
R_BEND = 90.0                   # ball-centre bend radius ramp -> vertical
C1 = np.array([-190.0, FLOOR + BALL_D - COMP + GECKO_R])   # intake axle (Y, Z)
PITCH = 60.0                    # roller pitch along the path (<= 66 so a single ball always touches one)
DECK_T, BEAR_H, TPLATE_T = 6.0, 16.0, 6.0
RING_BORE, RING_RACE_D, RING_OD = 94.0, 130.0, 160.0
GEAR_M, GEAR_Z2, GEAR_Z1, FDM_GAP = 2.0, 84, 24, 0.25
HOOD_PHI = (22.0, 40.0)         # wrap angle on the flywheel -> exit elevation 68..50 deg
YAW_LIMIT = 135.0

off = GECKO_R + BR - COMP       # roller axle -> ball centre (49.5)
t = np.array([math.cos(RAMP), math.sin(RAMP)])
n = np.array([-math.sin(RAMP), math.cos(RAMP)])  # ramp normal, points to the roller side

foot = C1 - n * off             # ball centre under the intake roller (path s = 0)
# bend: arc centre on the roller side of the ramp line, vertical leg at Y = YT
Cb_y = YT - R_BEND
Cb_z = foot[1] + (R_BEND + math.sin(RAMP) * (Cb_y - foot[0])) / math.cos(RAMP)
Cb = np.array([Cb_y, Cb_z])
Tl = Cb - n * R_BEND            # ramp/arc tangent point
s_line = (Tl[0] - foot[0]) / math.cos(RAMP)
arc_ang = math.pi / 2 - RAMP
s_arc_end = s_line + R_BEND * arc_ang
Zv0 = Cb_z                      # vertical leg starts here


def path(s):
    """ball centre and unit tangent at arc length s"""
    if s <= s_line:
        return foot + t * s, t
    if s <= s_arc_end:
        a = -math.pi / 2 + RAMP + (s - s_line) / R_BEND      # angle of (P - Cb)
        p = Cb + R_BEND * np.array([math.cos(a), math.sin(a)])
        return p, np.array([-math.sin(a), math.cos(a)])
    return np.array([YT, Zv0 + (s - s_arc_end)]), np.array([0.0, 1.0])


def inner_normal(tan):
    return np.array([-tan[1], tan[0]])


# rollers: T1..T4 above the straight ramp (inner side), T5..T6 on the OUTER side of the bend and
# the vertical leg (through slots in the outer wall; the inner wall there is a smooth PC guide).
# Inner-side rollers cannot be used in the bend: the inner offset radius is only R_BEND - off.
rollers = []
for k in range(6):
    s = k * PITCH
    p, tan = path(s)
    side = +1 if k < 4 else -1
    rollers.append(("T%d" % (k + 1), s, p + side * inner_normal(tan) * off, side))
s6 = rollers[-1][1]
T6 = rollers[-1][2]
roller_gaps = [round(float(np.linalg.norm(a[2] - b[2])), 1) for a, b in zip(rollers, rollers[1:])]
exit_T6 = T6[1] + math.sqrt((GECKO_R + BR) ** 2 - off ** 2)

# deck / turret stack
deck_bot = T6[1] + GECKO_R + 3.0
deck_top = deck_bot + DECK_T
ring_top = deck_top + BEAR_H
tplate_top = ring_top + TPLATE_T
Rb = FLY_R + BR - FLY_COMP                     # flywheel axle -> ball centre on the hood arc
Zf = tplate_top + 3.0 + FLY_R
contact_start = Zf - math.sqrt((FLY_R + BR) ** 2 - Rb ** 2)
hood_R = Rb + BR
staged = deck_top - 8.0                        # ball centre resting above T6 before the kick
kick_stroke = contact_start + 5.0 - staged

# shot (yaw 0 = shooting to the REAR, +Y). u = along the shot, measured from the turret axis
F_u = Rb


def exit_ball(phi_deg):
    ph = math.radians(phi_deg)
    return np.array([F_u - Rb * math.cos(ph), Zf + Rb * math.sin(ph)]), 90.0 - phi_deg


def hood_tip(phi_deg):
    ph = math.radians(phi_deg)
    return np.array([F_u - (hood_R + 4) * math.cos(ph), Zf + (hood_R + 4) * math.sin(ph)])


# turret sweep footprint (u along shot, w lateral)
PLATE_W = FLY_W / 2 + 6.0             # inner face of the shooter side plates
GEAR_STAGE = 12.0                     # step-up gear pair outside the plate
mot_w0 = PLATE_W + 6.0 + GEAR_STAGE
mot_w1 = mot_w0 + HDHEX_L1 + 8.0      # + connector
mot_u = F_u - 45.0                    # motor axle 45 mm behind the flywheel (1.5:1 m1.5 36T/24T pair)
turret_pts = [(F_u + FLY_R + 8, PLATE_W + 6), (-BR - 10, PLATE_W + 6),
              (mot_u + HDHEX_D / 2 + 10, mot_w1), (mot_u - HDHEX_D / 2 - 10, mot_w1)]
sweep_R = max(math.hypot(u, w) for u, w in turret_pts)

# gears
a_gear = GEAR_M * (GEAR_Z1 + GEAR_Z2) / 2 + FDM_GAP
ring_gear_tip = GEAR_M * (GEAR_Z2 + 2)
ratio = GEAR_Z2 / GEAR_Z1
turret_rpm = 125.0 / ratio
t180 = 0.5 / (turret_rpm / 60.0)

# storage along the path (ball pitch 72)
s_staged = s_arc_end + (staged - Zv0)
mag = []
s = s_staged
while s >= 0:
    mag.append(s); s -= BALL_D + 1

# flywheel speed (2x HD Hex 6000 rpm free, 3:1 cartridge, 1.5:1 step-up)
fly_rpm = 6000 / 3 * 1.5
surf = math.pi * FLY_R * 2 / 1000 * fly_rpm / 60

# heights above the floor
top_fly = Zf + FLY_R + 6 - FLOOR
top_hood = max(hood_tip(p)[1] for p in HOOD_PHI) - FLOOR

# Garden flip scoop
G_PIVOT = np.array([-212.0, 70.0]); G_LEN = 150.0
g_fold = G_PIVOT + np.array([0, G_LEN * 0.0]) + np.array([12.0, 0])
g_tip_dep = np.array([-345.0, FLOOR + 8])
g_reach = -g_tip_dep[0] - 222.9

report = {
    "intake axle (Y,Z) / height": (C1.tolist(), C1[1] - FLOOR),
    "ramp angle": math.degrees(RAMP),
    "ramp->arc tangent (Y,Z)": Tl.round(1).tolist(),
    "vertical leg starts Z": round(Zv0, 1),
    "path length to T6": round(s6, 1), "roller axle gaps": roller_gaps,
    "rollers": [(r[0], round(r[1], 1), r[2].round(1).tolist()) for r in rollers],
    "T6 contact ends at ball Z": round(exit_T6, 1),
    "deck bottom/top Z": (round(deck_bot, 1), round(deck_top, 1)),
    "deck top above floor": round(deck_top - FLOOR, 1),
    "ring top / turret plate top Z": (round(ring_top, 1), round(tplate_top, 1)),
    "flywheel axle (u,Z), above floor": ((round(F_u, 1), round(Zf, 1)), round(Zf - FLOOR, 1)),
    "flywheel contact starts ball Z": round(contact_start, 1),
    "staged ball Z": staged, "kicker stroke": round(kick_stroke, 1),
    "exit ball (phi 22 / 30 / 40)": [(exit_ball(p)[0].round(1).tolist(), exit_ball(p)[1]) for p in (22, 30, 40)],
    "exit height above floor (30 deg wrap)": round(exit_ball(30)[0][1] - FLOOR, 1),
    "top of flywheel cover above floor": round(top_fly, 1),
    "top of hood (max) above floor": round(top_hood, 1),
    "turret sweep radius": round(sweep_R, 1),
    "turret reach Y max": round(YT + sweep_R, 1),
    "ring: bore / race / OD / gear tip": (RING_BORE, RING_RACE_D, RING_OD, ring_gear_tip),
    "gear centre distance": a_gear, "ratio": ratio, "turret rpm": round(turret_rpm, 1), "t180 s": round(t180, 2),
    "magazine s": [round(x, 1) for x in mag], "balls stored": len(mag),
    "flywheel rpm free / surface m/s / ball ~m/s": (fly_rpm, round(surf, 1), round(surf * 0.5 * 0.85, 1)),
    "garden reach past chassis": round(g_reach, 1),
}

if __name__ == "__main__":
    for k, v in report.items():
        print(f"{k}: {v}")
