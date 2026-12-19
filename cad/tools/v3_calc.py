"""Pulsar V3 shooter/turret feasibility numbers (motor linear model, no CAD). Prints a table."""
import math
M = {"5.2:1 1150": (1150, 7.9), "3.7:1 1620": (1620, 5.4), "13.7:1 435": (435, 18.7)}   # rpm, stall kg.cm (goBILDA spec sheets)
FLY_D = 0.1041                       # REV-41-1267 flywheel, m
TIP = 16.0                           # target tip speed, m/s (old robot: 16.35)
fly_rpm = TIP / (math.pi * FLY_D) * 60
print(f"flywheel rpm for {TIP} m/s tip: {fly_rpm:.0f}")
print("\nSHOOTER (one motor, helical overdrive, operating point = 85 % of no-load)")
for k, (n, T) in M.items():
    i = fly_rpm / (0.85 * n)
    print(f"  {k:11s} overdrive {i:4.2f}:1  flywheel no-load {n*i:5.0f} rpm  stall @flywheel {T/i:4.1f} kg.cm  peak mech power {T*0.0981*n*2*math.pi/60/4:4.1f} W")
print("\nTURRET (helical pinion -> ring, 5.2:1 motor)")
mn, beta = 1.5, math.radians(20)
for z_r, z_p in ((120, 14), (126, 14), (112, 12)):
    r = z_r / z_p; n = 1150 / r
    d_ring = mn * z_r / math.cos(beta); d_pin = mn * z_p / math.cos(beta); a = (d_ring - d_pin) / 2
    print(f"  ring {z_r}T / pinion {z_p}T = {r:.2f}:1  turret {n:5.1f} rpm no-load ({n/60:.2f} rev/s, 180 deg in {0.5/(n/60):.2f} s)  torque {7.9*r*0.9:5.1f} kg.cm  pitch D ring {d_ring:5.1f} mm  centre distance {a:5.1f} mm")
b = 15
print(f"\nhelical: mn={mn}, beta=20 deg, width {b} mm -> overlap ratio {b*math.sin(beta)/(math.pi*mn):.2f} (>1 ok); axial force = tangential force x {math.tan(beta):.2f}")
print("\nBALLS: POLLEN 71 mm (~25 g), NECTAR 91 mm (mass: check manual) -> hood/ball path must pass 91 mm")


# ---------------- Variant A: passive turret, both motors on the chassis (2026-12-17) ----------------
# Stack (bottom -> top): turret yaw gear Y (on the turret tube) | shooter ring S, 24 mm wide: lower half meshes
# chassis pinion A (shooter motor), upper half meshes turret pinion C (orbits with the turret, drives the flywheel).
# Ball path: inside the turret tube (ID 100 mm for NECTAR 91 mm). S rides on the tube outside on roller bearings.
print("\n=== VARIANT A (passive turret) ===")
d = lambda z: mn * z / math.cos(beta)                  # pitch diameter
tube_id, tube_wall = 100.0, 6.0
zS, zA, zC, zY, zB = 100, 42, 14, 100, 14   # 14T pinions: no undercut at beta 20 (z_min ~14.4, tiny)
for name, z in (("S shooter ring", zS), ("A shooter motor pinion", zA), ("C turret pinion -> flywheel", zC), ("Y turret yaw gear", zY), ("B yaw motor pinion", zB)):
    print(f"  {name:30s} {z:3d}T  pitch D {d(z):6.1f}  root D {d(z) - 2.5 * mn:6.1f}  tip D {d(z) + 2 * mn:6.1f}")
print(f"  S root radius {(d(zS) - 2.5 * mn) / 2:.1f} mm vs tube OD radius {tube_id / 2 + tube_wall:.1f} mm (printed rollers on M3 between)")
rA = (d(zS) + d(zA)) / 2
print(f"  A axis radius {rA:.1f}; Y tip radius {(d(zY) + 2 * mn) / 2:.1f} -> A shaft (r4) passes the Y level with {rA - 4 - (d(zY) + 2 * mn) / 2:.1f} mm gap")
fly_nl = 1150 * zA / zC
print(f"  flywheel = C shaft: motor x {zA / zC:.1f} = {fly_nl:.0f} rpm no-load (turret still); ring S speed {1150 * zA / zS:.0f} rpm")
yaw_r = zY / zB
print(f"  yaw: {yaw_r:.2f}:1 -> turret {1150 / yaw_r:.0f} rpm no-load, stall torque {7.9 * yaw_r * 0.9:.0f} kg.cm")
err = 2.0 * 60 * zS / zC                               # turret at 2 rev/s
print(f"  flywheel error while turret turns 2 rev/s: {err:.0f} rpm of C -> compensate in code: A_cmd = (C_target + w_turret * {zS / zC:.1f}) * {zC / zA:.3f}")
T_ring = 7.9 * zS / zA                                 # worst case: shooter motor at stall
T_react = T_ring * (d(zS) / 2 + d(zC) / 2) / (d(zS) / 2)
print(f"  reaction on turret during shooter spin-up (motor stall): ~{T_react:.0f} kg.cm = {100 * T_react / (7.9 * yaw_r * 0.9):.0f} % of yaw stall torque")
