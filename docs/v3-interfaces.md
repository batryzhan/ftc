# Pulsar V3 — master layout and interfaces (2026-12-17)

Single source for all V3 subsystem designers. Units mm. Read docs/robot-v3-plan-RU.md for the why.

## World frame (= belt drivetrain V0.6 frame)
X right, +Y = FRONT, Z up, floor Z = 0. Robot start envelope: cube 457.2 (target 445).
Drivetrain occupies: pods X ±(132..218), Y ±195, Z 16..104 (inner plate inner face at X = ±132);
mecanum wheels Ø104 at Y ±132.5, X ±(160..208); drive U-channels X ±132, Y ±(16..64), Z 28..76;
electronics deck Z 76..82. **V3 change:** deck is cut to Y −110..+50; Control Hub + Expansion Hub move back
(centres Y ≈ −30), so the front bay **X −132..+132, Y +50..+195, Z 0..182** is free for intake + lift
(except the two turret motor bodies listed below).
Rear of the robot is at Y = −195, so anything in front may reach at most Y = −195 + 457.2 = **262** (target 250).

## Turret (built, Part Studio "V3 Turret helical gears", FS cad/featurescript/pulsar_v3_gears.fs)
Turret axis at world **(X 0, Y 120)**, turret local Z0 = world **Z 200**. Local frame = world frame shifted, at yaw 0.
- Ball path: turret tube ID **100** (local Z −13..58 → world 187..258). Balls enter from **below** at world Z ≈ 184
  (bottom of retaining ring T2, ID 101) and leave at the **top** of the tube, world Z 258 (T3 deck ring top = world 262).
- T3 turret deck ring Ø210, world Z 258..262, 6× M3 holes at local r 53 (into the tube), turns with the turret.
  Shooter parts sit on top of T3 (and may add their own plate on it).
- C turret pinion 14T, local centre **(−41.97, −80.70)** (r 90.97, angle 242.5°), local Z 32..44, Ø8 bore;
  its shaft goes up through a Ø8.2 hole in T3. **C shaft speed ≈ 3450 rpm no-load** (motor 1150 × 3), vertical axis.
  This is the only power available on the turret.
- No wires on the turret: nothing electrical may be mounted on it (no servos, no sensors).
- Turret-mounted parts must stay inside local **radius 142** from the axis at every height
  (so any yaw keeps the robot ≤ 457.2 long) and below world **Z 445**.
- Turret base plate (chassis, 6 mm birch) world Z 182..188. Motors hang under it:
  - B yaw motor 5203 1150 rpm, axis at world (91.0, 120), body Ø38 (rear encoder up to ±25) world Z 87..195.
  - A shooter motor 5203 1150 rpm, axis at local angle 174.6° r 113.3 → world (−112.8, 130.6), body world Z 104..212.
  - Their brackets occupy r 70..155 around those axes at world Z 188..217.

## Game pieces (Competition Manual BIOBUZZ TU13)
POLLEN ≈ 71 mm yellow ball (~25 g), NECTAR ≈ 91 mm red/blue ball (mass: not found yet). Not perfectly round.
Every path must pass a 91 mm ball (design for Ø95 clear), and grip a 71 mm ball.

## Shared rules
- Materials: PETG printed (Bambu A1, bed 256 mm), 6 mm birch plywood (laser/CNC), goBILDA/REV kit parts.
  No purchases unless unavoidable — then say so explicitly.
- Motors: 8 total = 4 drive (435) + 2 intake (goBILDA 5203-2402-0005, 1150 rpm, 7.9 kg·cm stall, 9.2 A stall)
  + A shooter + B turret. Servos available: REV-41-3334 Smart Robot Servo (max 8 total, none on the turret).
- Gears: helical preferred (normal module 1.5, 20° pressure angle, 20° helix; 14T pinions need +0.3 profile shift).
  The gear generator functions are in cad/featurescript/pulsar_v3_gears.fs (gearPoints, band) — copy them.
- goBILDA: M4, 8 mm REX shafts, 1611 bearings (all 8 kit bearings are used by the drivetrain).
  REV: M3, 5 mm hex, REV-41-1326 Through Bore Bearings (acetal bushings, 9 mm OD seat).
- FeatureScript header: `FeatureScript 3149;` + `import(path : "onshape/std/common.fs", version : "3149.0");`
  All feature parameters need defaults. Name every body and give it a colour.
- Collision check before handing over: evCollision between all bodies of the feature, report every INTERFERE.

## Chassis changes made for V3 (2026-12-17, by the main session)
- Inner pod plates (X ±132..138) are tall in the front: Y +50..+195 up to Z 182 (R6 inside corner at Y 50, Z 104).
  M4 holes at (Y 80 / 170, Z 173) for 4 printed L-brackets "TB" on the OUTER faces (X ±138..156, Z 166..182)
  that hold the turret base plate.
- Turret base plate (6 mm birch) is now a 320 × 200 rectangle: world X −160..160, Y 50..250, Z 182..188.
- Electronics deck cut to Y −110..+50; front deck screws moved to Y +24; Control Hub and Expansion Hub moved back 30 mm.
- The intake/lift may use the inner faces X = ±132 anywhere in Y +50..+195, Z 16..182.
- **Turret entry moved down (later the same day):** the tube skirt now ends at world Z 181 and the T2 retaining ring hangs
  UNDER the base plate at world Z 178..181 (ID 101, OD 126). Balls enter the tube at world **Z ≤ 178**. Base plate hole Ø115.
