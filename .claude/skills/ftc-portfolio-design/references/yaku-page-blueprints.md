# 16-Page YAKU-Calibrated Page Blueprints (`Pulsar FTC #38924`)

> **Use with:** `.claude/skills/ftc-portfolio-design/SKILL.md` + `figma-tokens-and-grid.md` + `svg-infographics-kit.md`
> **Single Source of Truth:** Pull all structured facts strictly from `portfolio/data.json` and V2.9 verified specs (`CLAUDE.md` §2). Keep body copy at **`10–10.5 pt`** (`≥ 9.5 pt` floor) by editing tightly within each page's **word budget**.

---

## PAGE 00 · COVER *(YAKU Stipple + Wireframe CAD Sketch · `ref_01`)*
- **Surface Mode:** `.bg-stipple` (`assets/design/yaku_stipple_bg_a4.png`, full bleed).
- **Hero CAD Wireframe:** `assets/design/pulsar_yaku_cutout_top.png` (scale `width: 158 mm`, anchored `right: -6 mm; bottom: -5 mm` bleeding cleanly off right/bottom edges).
- **Left Display Block (`top: 22 mm; left: 16 mm`):**
  - Giant stacked `.cover-wordmark`: `PUL` / `SAR` (`92 pt`, Cobalt gradient).
  - `.cover-subtitle`: `ENGINEERING` / `PORTFOLIO` (`20 pt`, `#0D1633`).
  - `.cover-number`: `38924` (`46 pt`, `#1456FF`).
- **Secondary Editorial Anchors (Minimal, Non-Boxy):**
  - Top-right quiet badge: `assets/logos/pulsar_logo_blue.png` + `assets/logos/bil_logo_navy.png` (`height: 8 mm`) + `KYZYLORDA BIL · AKTOBE REGIONAL · 12 DEC 2026`.
  - Bottom-left 4 crisp teaser lines (`9.5 pt`, `#2E3D66`): *"1 turret · ±135° / 26 cast Gecko wheels / 1 sheet of 4 mm birch / 0 extra COTS bought."*

---

## PAGE 01 · TEAM GOALS & STRUCTURE *(50/50 Split White | Cobalt Duotone · `ref_04` left)*
- **Facing Tension:** Odd page paired after Cover (`x = 50%` vertical split at `105 mm`).
- **Background:** Left half (`0..105 mm`) `#FFFFFF`; Right half (`105..210 mm`) Cobalt Duotone texture (`make_cobalt_duotone()` over `assets/design/space_orbit_bg.jpg` or team background).
- **Seam-Spanning Display Title (`y = 14 mm`):**
  - Left word on White: `TEAM` (`#1456FF`, `34 pt Black`); Right word on Cobalt: `GOALS` (`#FFFFFF`, `34 pt Black`).
- **Left Column (`White`, max ~150 words at `10 pt`):**
  - **From `Bitly9` FLL Champions to FTC #38924** — Qyzylorda BIL rookie transition (*Champion's Award → Ontustik Qualifier → Central Asia **Programming Mastery Award***).
  - **11 Students · 4 Grades (`9/11` returning in 2027–28)** — Clean concise succession bullets (`11th`: Batyrzhan, Alisher → `10th`: Yerasyl T., Nurislam, Bekmalik, Adilet, K. Yerasyl, Abay → `9th`: Isa, Kadir → `8th`: Arman).
  - Borderless crisp photo **`assets/outreach/team_bitly9_central_asia_award.jpg`** + small `assets/logos/bitly9_logo.jpg` badge (`height: 9 mm`).
- **Right Column (`Cobalt Duotone`, max ~65 words):**
  - **Subteam Interconnection Network Graph SVG** (`svg-infographics-kit.md` §1) — 4-segment center ring + outer role nodes (`Leadership/SW`, `CAD/CAM`, `Hardware`, `Inspire/Media`).
  - Overlapping crisp White **Team Structure** panel (`border: none; border-radius: 2pt`) bridging cleanly near bottom-right: how autonomous 4-subteam execution delivered V2.9 on schedule.
- **Footer (Odd):** White: `pulsar_logo_blue.png` + `38924` bottom-left; Cobalt: white **`1`** + white star bottom-right.

---

## PAGE 02 · WORK PROCESSES & ENGINEERING PIPELINE *(Inverse 50/50 Split Cobalt | White · `ref_04` right)*
- **Facing Tension:** Left (`0..105 mm`) Cobalt Duotone ↔ Right (`105..210 mm`) Pure White (faces Page 03 Saturated Cobalt cleanly!).
- **Seam-Spanning Display Title:** Left on Cobalt `WORK` (`#FFFFFF`), Right on White `PROCESSES` (`#1456FF`), right-aligned.
- **Overlapping Seam Element (`top: 34 mm`, straddling `x = 105 mm`):**
  - **Endless Design Cycle SVG Ring** (`IDEA & CAD → SDF & AUDIT → CNC & PRINT → TEST & REFINE`).
- **Left Column (`Cobalt`, max ~110 words):**
  - **Code-as-CAD (`v2_design.py`):** `Problem` (manual CAD edits broke hole alignment & chains) → `Solution` (single Python generator emitting Onshape FeatureScript, CNC DXFs, 65 STLs, SDF checks, and `37 → 0` hole audit before cutting wood).
  - **107-Page LEGO Manual (`docs/manual-preview/01-cover.png` cutout):** Onboarding former-FLL rookies (`85` steps, `1 page = 1 joint`) so physical V2.9 assembled error-free.
- **Right Column (`White`, max ~105 words):**
  - **Coding Principles & Modular Workflow:** Why `Bitly9`'s Programming Mastery mindset rejected linear `sleep()` loops → deterministic `FSM` modules + `ShooterTest / TurretTest / ServoTest` bench calibration.
  - **Judge Quick-Index (Clean hairline top rule strip):** `Think: P03, 07–08 · Design: P04, 06, 08 · Innovate: P05, 07 · Control: P09–11 · Outreach/Motivate: P13–15 · Sustain/Connect: P12, 15`.
- **Footer (Even):** Cobalt bottom-left: white star + white **`2`**; White bottom-right: `38924` (`#1456FF`).

---

## PAGE 03 · A LONG JOURNEY & BIOBUZZ™ STRATEGY *(Full-Bleed Saturated Cobalt · `ref_05` left)*
- **Surface Mode:** `.bg-cobalt` layered lightly with `space_orbit_bg.jpg` duotone horizon at 18% opacity (`ref_05` left vibe!).
- **Title:** White **`A LONG JOURNEY`** (`35 pt Black`) + crisp white boxed `38924` top-right.
- **Top Compact Strategy Strip (`10 pt` white prose inside crisp translucent cobalt rule):**
  - **What BIOBUZZ™ Demands:** `20-pt HIVE` (`1116.5 mm` goal) → demands high-arc variable shooter + independent turret; `G407` 4-Pollen possession & `G304` 4 preloads → `4-ball` internal corridor; `GARDEN` perimeter walls → `132°` folding wedge.
- **Central White Vertical Timeline Spine (`x = 105 mm`, `3pt` solid white track with rectangular ticks):**
  - Alternating transparent-alpha CAD cutouts left/right with `.stage-pill-sharp` labels + concise `Strength / Weakness / Lesson`:
    1. **`V1 · 26 NOV`** (`export/render/robot_iso.png`, cropped): Fixed `60°` shooter + 14 rollers → slow full-chassis aiming, 58-link chain needed tensioners → *Lesson: decouple aiming from chassis*.
    2. **`V2.1 · 27 NOV`** (`docs/v2.1-iso-front.png`, alpha+blue): First turret (`90` steel balls) → `REV-41-1621` pushed encoders to `|X|=186.5 mm` (`192.5 mm` sweep) → *Lesson: face-mount motors & verify outer envelope*.
    3. **`V2.4 · 28 NOV`** (step render harmonized): `4 mm` birch + automated `v2_mount_audit` (`37 → 0` holes) + SDF `0` hits → low thickness lost pocket stiffness → *Lesson: audit holes in software, reinforce load paths*.
    4. **`V2.9 · 09 DEC`** (`export/v29/robot_front.png`, alpha): Physical Aktobe competition robot — 3-part PETG sliding ring, solid `4 mm` outer sideplates + `F4-01D` doublers, `183.0 mm` sweep, **`~11.2 kg`**.
- **Footer (Odd):** White **`3`** + white star bottom-right.

---

## PAGE 04 · GETTING TO KNOW PULSAR V2.9 *(Radial Anatomy on Soft Ice-Sky · `ref_02`)*
- **Surface Mode:** `.bg-ice` (`#E6F0FF → #F3F8FF`).
- **Title:** Solid Cobalt **`GETTING TO KNOW PULSAR`** (`34 pt`) + `38924`.
- **Centerpiece (NO CARD BORDER!):** Massive transparent alpha cutout of **`export/v29/robot_front.png`** (`width: 122 mm`) floating over a subtle soft sky ellipse gradient.
- **Top/Bottom Compact Spec Strip (Text only, no boxy SaaS tiles):** `Physically Built V2.9 · Start 451.8 × 443.6 × 420.5 mm (limit 457.2) · ~11.2 kg CAD+BOM · 8 Motors / 3 Servos`.
- **6 Perimeter White Satellites (`.editorial-inset`) + Smooth Curved `#1456FF` Bézier Arrows (`svg-infographics-kit.md` §3):**
  1. **Shooter & Coaxial Hood** (`step20.png` blue): Dual face-mounted `HD Hex 3:1`, `3,000 RPM / 16.35 m/s`, `50°–68°` hood, parasitic feeder.
  2. **Center-Feed Turret** (`step15.png` blue): `±135°` yaw on 3-part PETG plain sliding ring (`Ø160 mm` bore, `3.73:1` Core Hex).
  3. **Vision & Dual Hubs** (`docs/camera_cam_iso.png` alpha / `step10.png` blue): `20°` Logitech C270 on turret + Control/Expansion Hubs in `340×92.5 mm` open bay; recessed `R603` switch.
  4. **Garden Scoop** (`step08.png` blue): Folding U-frame with `55×15 mm` asymmetric wedge (`132°` SRS limit) clearing wall-trapped balls.
  5. **Active Intake & Transfer** (`step05.png` blue): `6` stages, `26` cast 30A Gecko wheels, `6` tensioner-free `#25` chains (`1` motor).
  6. **Strafer Drivetrain** (`step01.png` blue): goBILDA Strafer V5 + `4× Yellow Jacket 312 RPM` on `104 mm` Mecanum (`1.70 m/s`).
- **Footer (Even):** Cobalt **`4`** + blue star bottom-left.

---

## PAGE 05 · UNCOMPROMISING SHOOTER & OUTTAKE *(Full-Bleed Saturated Cobalt Flagship · `ref_05` right)*
- **Surface Mode:** `.bg-cobalt` (rich diagonal electric gradient, crisp white prose — creates dramatic contrast facing Ice-Sky Page 04 and White-edged Page 06!).
- **Title:** White **`UNCOMPROMISING SHOOTER`** (`33 pt Black`).
- **Grid:** Asymmetric 2-column narrative + floating transparent-alpha CAD cutaways (`violet_to_pulsar_blue` harmonized!):
  - **Top Left:** `export/manual/raw/step17.png` (direct face-mount bracket) + `Initial solution` (`V2.0` used `7.7 mm` `REV-41-1621` L-brackets + separate feeder motor).
  - **Top Right:** **`Problem`** (`REV-41-1621` pushed motor encoder tails to `|X|=186.5 mm`, widening turret sweep to `192.5 mm`) → **`Solution`** (eliminated brackets, direct `6× M3` face-mount in `Ø24` PETG pocket → pulled encoders in `14.7 mm` per side to `171.8 mm`, shrinking sweep to **`183.0 mm`** inside chassis! Tapped shooter `90T → 60T idler → 60T` to drive Gecko feeder with **0 extra motors**).
  - **Middle Horizontal Hairline Divider (`rgba(255,255,255,0.4)`):**
    - Left (`step20.png` + `fig20a.png` cutaway): **`Problem`** (scoring `1116.5 mm` HIVE from both close & far zones rapidly without linkage slop) → **`Solution`** (overdrove dual `Ø104.1 mm` `REV-41-1267` flywheels `1.5×` via `90T→60T` to **`3,000 RPM` (`16.35 m/s` tip)** against a concentric `1.5 mm` PC-lined hood at `R114.05`, giving **`62.0 mm` gap = `9.0 mm` Pollen compression** + coaxial `REV-41-3334` `50°–68°` hood).
  - **Bottom `.cobalt-frosted-band` (`What's so special?`):** Bold white summary (`183.0 mm` internal sweep, twin-motor inertia recovery, zero-backlash coaxial hood, compact formula: `(6000÷3)×(90÷60) = 3,000 RPM · v = π·0.1041·3000÷60 = 16.35 m/s`).
- **Footer (Odd):** White **`5`** + white star bottom-right.

---

## PAGE 06 · ACTIVE INTAKE & 30A GECKO WHEELS *(Ice-Sky + Vertical `INTAKE` Edge Stack · `ref_03`)*
- **Surface Mode:** `.bg-ice` (`#EBF3FF`) with `.edge-watermark-stack` down the left edge (`INTAKE` repeated vertically in 8% cobalt opacity, matching `ref_03`!).
- **Title:** Echoed white/cobalt display **`ACTIVE INTAKE`** (`34 pt`).
- **37% Left Visual Stack (3 Borderless Floating Transparent Cutaways, blue-harmonized):**
  1. `docs/Gecko_mould_how_it_stands.png` (cropped 9-part PETG mould, white removed).
  2. `docs/Gecko_wheel_result.png` (cropped `Ø48×22 mm` 30A Silicone Gecko wheel, white removed).
  3. `export/manual/raw/step08.png` (harmonized blue Garden scoop + `T1/T2` intake rollers).
- **63% Right Narrative (`10 pt`, dark navy `#0D1633` + `<strong class="accent">` `#0F4BE6`, max ~190 words total):**
  - `Initial solution`: V1 ran `14` rigid rollers and stiff kit wheels that skimmed off smooth `Ø71 mm` Pollen balls.
  - `Problem`: Imported compliant wheels were unavailable and overpriced; stiff rubber couldn't deform around spheres. → `Solution`: Cast **26 custom 30A Shore silicone Gecko wheels** (`Ø48×22 mm`, `9` wavy spokes + tread studs) permanently bonded onto toothed PETG `5 mm Hex` hubs in our **9-part reusable mould** (`12,040 ₸` silicone for `28` wheels).
  - `Problem`: Garden perimeter walls trapped balls ahead of `T1`. → `Solution`: Folding U-bar with asymmetric **`55 × 15 mm` PETG wedge** (`40 mm` gentle ramp + `15 mm` steep pull face, hardware-capped at **`132°`**, sweeps `19.4 mm` off floor < `35.5 mm` ball equator, `532.6 mm` deployed ≤ `610 mm`).
- **Bottom Split (`Polishing up` + `What's so special?`):** Inline flow visual `9-Part Mould → Liquid 30A → 28 Wheels` + trimmed `export/garden_wedge/garden_wedge_preview.png` (`0° stowed → 132° deployed`) + 3 punchy bullets (`30A grip`, `reusable tooling`, `hardware R105 guard`).
- **Footer (Even):** Cobalt **`6`** + blue star bottom-left.

---

## PAGE 07 · TRANSFER, CENTER-FEED TURRET & AUDIT *(Pure White + Hollow Outlined Title · `ref_06` left)*
- **Surface Mode:** `#FFFFFF` Pure Editorial White (`65%` left crisp white canvas + `35%` subtle right `#F1F6FF` structural column tint).
- **Display Title:** `.title-outlined` hollow stroke (`1.6pt #1456FF`): **`TURRET & TRANSFER`**.
- **Left Proof Column (`35%`):** Vertical micro-gallery progression (`ref_06` P07 style — NOT a grid of boxes!):
  - `export/manual/raw/step03.png` (blue): **6 Chains, `0` Tensioners** (`186` `#25` links in exact `6.35 mm` integer multiples + `60T/60T` `T5` reversal).
  - `export/manual/raw/step13.png` (blue): **Gate & Bore Feed** (`T6` inside `Ø160 mm` bore, `0.70 mm` horizontal `REV-41-3334` gate).
  - `export/manual/raw/step15.png` (blue): **3-Part PETG Bearing** (`T01A + T01B + T03`, graphite lube, `Ø14` stops at `±135.6°`).
- **Right Engineering Proof (`65%`, `10 pt`, max ~195 words):**
  - `Challenge`: Feeding 4 balls (`G304/G407`) through a continuous `±135°` turret without extra COTS Lazy Susans, steel balls, or chain tensioners.
  - `Printed Slewing Solution`: Machined/printed **3-part PETG plain sliding ring** (`Ø160 mm` clear bore, **0 extra COTS bought**) driven by clamped `REV-41-1300` Core Hex (`z30 → z112`, **`3.73:1`**, `a = 142.25 mm`, **41-step involute overlap `0.000 mm²`**, **`0.325 mm` flank gap**, `180°` slew in **`0.90 s`**), plus `270°` rear cable drag tray (`R135–160 mm`).
  - `Center-Feed Overlap`: `35°` PC-lined ramp + `R90` curve brings `T6` (`Z ≤ 235 mm`) to overlap turret feeder rollers (`Z 228–294 mm`) — 1 `20:1` motor drives all 6 transfer stages (`T1:7, T2:6, T3:3, T4:3, T5:3 rev, T6:2`).
  - `Automated Proof Block` (Clean centered math + crisp badge `37 → 0` holes / `0` SDF collisions): `v2_mount_audit.py` fixed `37` plywood defects across `155` fasteners; `v2_check.py` proved **`0` critical penetrations** (`131` intentional fits) over full `±135°` yaw.
- **Footer (Odd):** Cobalt **`7`** + blue star bottom-right.

---

## PAGE 08 · BASE, BIRCH FRAME & KIT DFM *(Pure White + Giant Vertical `BASE` Watermark · `ref_06` right)*
- **Surface Mode:** `#FFFFFF` Pure White with giant `108 pt` horizontal/edge watermark **`BASE`** at `7.5%` Cobalt tint bleeding subtly across top/bottom (`ref_06` P08 exact drama!).
- **Top Panoramic Strip:** Clean horizontal strip comparing **Frame & Stiffness Progression** (`step01.png` Strafer V5 → `step06.png` `4 mm` inner truss → `Фанера FTC/Боковины_V2.8_ЧПУ/preview.png` V2.8 solid side + `preview_nakladka.png` `F4-01D` doubler → `Фанера FTC/ArtCAM_2018/ALL_PLYWOOD_MAP.png` full `1500×750` single-sheet CNC nesting).
- **2-Column Editorial Proof (`10 pt`, generous margins):**
  - **Thin `4 mm` Birch vs `6 mm` Al Trade-off + Display Equations:**
    - Switching to single-sheet `4 mm` birch cut bending stiffness to `(4 ÷ 6)³ = 0.296` (`30%`), cracking early sideplate legs (`63–76 mm` neck) during 06 Dec assembly. Making V2.8 outer sides **solid (`0` pockets)** + bonding `4 mm` doubler strips **`F4-01D` (`8,470 mm²`)** restored local `8 mm` thickness → **`(8 ÷ 4)³ = 8×` local stiffness for only `+60 g`**, keeping `TEST_4mm.dxf` CNC tolerances exact!
    - **Clean Mass Math:** `2,473.6 cm³ × 0.68 g/cm³ = 1.68 kg birch` vs `6.68 kg` 6061 Aluminum → **`−5.00 kg` (`−74.8%` saved)**, letting the full V2.9 robot land at **`~11.2 kg`** (`11,150 g` BOM+CAD).
  - **Kit-Only `Bambu Lab A1` DFM (`3D печать FTC/Обзор PETG.png` cropped):**
    - `65` STLs / `102` parts / `~1,139 g` (`852 g` PETG + `287 g` PLA): `M04` nut-traps replacing unowned `M3×80` bolts, split `T1/T2` hex shafts joined in Gecko cores, `4` printed `10T` sprockets `M08`, `340×92.5 mm` open dual-hub bay (`step10.png`), and recessed `6 mm` `R603` switch + `VARSITY 38924` flip sign (`export/signs_flip/signs_varsity_preview.png`).
- **Footer (Even):** Cobalt **`8`** + blue star bottom-left.

---

## PAGES 09, 10, 11 · CONTINUOUS 3-PAGE `TELEOP / AUTONOMOUS` WAVE (`ref_07` EXACT PATTERN)

> **Visual Signature:** An unbroken **two-tone diagonal wave horizon** stretches seamlessly across Pages `09 → 10 → 11` (`Ice-Sky #EBF3FF` upper half = **`TELEOP`** | `Pure White #FFFFFF` lower half = **`AUTONOMOUS`**), with oversized solid Cobalt **`TELEOP`** (on Ice) and **`AUTONOMOUS`** (on White) split titles anchored along the wave seam across all 3 pages!

### PAGE 09 · DRIVETRAIN CONTROL & AUTO SPLINES *(Wave Height: 54% Ice / 46% White)*
- **Upper `TELEOP` (`10 pt`):**
  - **Drivetrain Goals & Field-Centric Mecanum (`BHI260AP` IMU):** Slew-rate limiter prevents wheel slip & `12V` sag.
  - Inline SVG: **`Field-Centric vs Robot-Centric`** + **`WITHOUT vs WITH IMU Heading PID`** (`svg-infographics-kit.md` §4A–B).
- **Lower `AUTONOMOUS` (`10 pt`):**
  - **Philosophy:** Because `±135°` turret tracks HIVE independently, drivetrain runs smooth translation splines without wasting rotation seconds.
  - Top-down BIOBUZZ Field SVG showing **`LEAD`** (`4 preloads → TIP 1 → FLOWER → TIP 2 → PARK`), **`SUPPORT`** (`FLOWER clear + preloads + PARK`), and **`SOLO`** (`high-rate TIP + LEAVE + PARK`).
- **Footer (Odd):** Cobalt **`9`** + blue star bottom-right.

### PAGE 10 · FLYWHEEL VELOCITY LOOP & TURRET VISION (`Wave Height: 48% Ice / 52% White`)
- **Upper `TELEOP` (`10 pt`):**
  - **Feedforward + Velocity PIDF (`kV + kP`) & Desync Guard:** Pure `kP` sags across 4-Pollen bursts; `kV` holds `3,000 RPM` (`16.35 m/s`), `kP` snaps back velocity, **`FLOAT` coast** prevents gearbox shock, and live telemetry trips if `|rpmL − rpmR| > 300 RPM`.
  - Inline SVG: **`WITHOUT kV` vs `WITH kV + PIDF` 4-Shot Recovery Curve** (`svg-infographics-kit.md` §4C).
- **Lower `AUTONOMOUS` (`10 pt`):**
  - **`20°` Turret-Mounted Logitech C270 + `VisionPortal` AprilTag Pipeline (`docs/camera_cam_iso.png` alpha):** Fixed chassis cameras lose HIVE tags while strafing; turret-mounted C270 keeps the `1116.5 mm` tag centered across `±135°` yaw, driving a `1D` piecewise-linear **`Distance → (RPM, Hood 50°–68°)`** table.
- **Footer (Even):** Cobalt **`10`** + blue star bottom-left.

### PAGE 11 · FSM CYCLE ENGINE, ERGONOMICS & BENCH VERIFICATION (`Wave Height: 56% Ice / 44% White`)
- **Upper `TELEOP` (`10 pt`):**
  - **Non-Blocking FSM (`IDLE → INTAKING → INDEXED_4 → SPINUP_AIM → GATE_FIRE → RECOVERY`)**: Replaces blocking `sleep()` so drivers can abort/re-aim in `<1` loop cycle (`svg-infographics-kit.md` §4E).
  - **`0.33°/Tick` Dual-Stop Turret (`1,075.2 ticks/rev`)** + **2-Gamepad Ergonomic Split SVG** (Driver 1: motion + `RB` Garden; Operator 2: `R-Stick` turret, `RT` spin, `A/X/B` presets, `D-Pad ±100 RPM`, `LB` coast e-stop).
- **Lower `AUTONOMOUS` / Bench Proof (`10 pt`):**
  - **Honest Bench Firmware Status (`firmware/*.java`):** `ShooterTest`, `TurretTest`, `ServoTest` bench OpModes ready; notes calibration deltas (`0.667` overdrive vs placeholder `1.0`; `3.733` ring ratio vs placeholder `3.5`) before match scoring.
- **Footer (Odd):** Cobalt **`11`** + blue star bottom-right.

---

## PAGE 12 · MENTORS, SPONSORS & NIGHTINGALE BUDGET (`Pure White` · `ref_08` P12)
- **Surface Mode:** `#FFFFFF` Pure Editorial White.
- **Top Half — Mentors & Sponsors (`2` clean columns, zero boxes):**
  - **Mentors (`BIL`):** **`Zhumabek Yelaman`** (connected CNC/fabrication masters, guided workshop & Qyzylorda Regional) & **`Aitmaganbetova Almagul`** (team coordination, alumni outreach, external craftsmen). Pair cleanly with `assets/logos/bil_logo_blue.png`!
  - **Sponsors:** **`Kyzylorda Bilim-Innovation Lyceum (BIL)`** (lab, Bambu A1, field, **`1,952,257 ₸`** kit) + **`AKTEL Alumni`** (BIL graduates funding **`67,980 ₸`** fabrication materials & mentorship).
- **Bottom Half — Bespoke Nightingale / Polar Rose Budget Chart (`svg-infographics-kit.md` §5):**
  - Full-width centered SVG rose diagram (`stemshop.kz · 03.12.2026`): **`2,020,237 ₸` total robot value built with only `67,980 ₸` (`3.4%`) new spend and `0` extra COTS purchases!** Crisp white-boxed callouts (`20,000 ₸ CNC`, `19,940 ₸ filament`, `12,040 ₸ silicone`, `8,000 ₸ birch`, `5,000 ₸ adhesives`, `3,000 ₸ PET`).
- **Footer (Even):** Cobalt **`12`** + blue star bottom-left.

---

## PAGE 13 · PROMOTING FIRST — `PULSIM` 3D FLL SIMULATOR (`Pure White + Solid Cobalt Banners` · `ref_08` P13)
- **Surface Mode:** `#FFFFFF` Pure White punctuated by **2 full-width Solid Cobalt Horizontal Story Banners** (`ref_08` P13 rhythmic alternation!).
- **Title:** Solid Cobalt **`PULSIM: OPEN FLL SIMULATOR`** (`31 pt Black`).
- **Content Flow (Always call it `PulSim`, NEVER "Inspire"!):**
  - **Cobalt Banner 1 (`The Rural Access Problem → PulSim`):** `3–4` district teams from Karmakshy & Baikonur lacked expensive physical FLL mats until 4–5 days before competition → Built **`PulSim`** (`https://github.com/erasyltampysh01-blip/Fll-Simulator`), zero-install 3D FLL **BIOGLOW** browser simulator in **Kazakh, Russian, and English**.
  - **Visual Photo Pair (Crisp Borderless Bleeding Frames):** **`assets/outreach/qyzylorda_regional_04_fll_sim_screen_closeup.jpg`** (MAXON touchscreen running `M01–M08`, `2:30` timer, Python telemetry) + **`qyzylorda_regional_03_fll_sim_demo_crowd.jpg`** (live atrium crowd demo).
  - **Cobalt Banner 2 (`Engineering Stack & Live Validation`):** `60 Hz Rapier3D WASM` physics + `Pyodide` Python Worker (official SPIKE Prime API) + Monaco Editor; tested live by **`~6` FLL teams** at **Qyzylorda Regional (`08.12.2026`)**, then published open-source (**`GPL-3.0`**).
  - **Bottom Strip:** Crisp vector QR code → `github.com/erasyltampysh01-blip/Fll-Simulator` + mandatory attribution (*"Unofficial tool, not affiliated with FIRST® or LEGO®. Credits tsecon/fll_sim (GPL-3.0), Komurobo 3D models, LDraw (CC BY 2.0)."*).
- **Footer (Odd):** Cobalt **`13`** + white/blue star bottom-right.

---

## PAGE 14 · SUPPORTING THE LOCAL FIRST (`Soft Ice-White` · `ref_08` P14)
- **Surface Mode:** `.bg-ice` subtle atmospheric wash (`#F2F7FF`) — calming negative space around the dense radial visual (`ref_08` P14 exact poise!).
- **Title:** Solid Cobalt **`SUPPORTING THE LOCAL FIRST`** (`32 pt Black`).
- **Top Narrative + Twin Event Photos (Crisp Uncluttered Layout):**
  - **`Qyzylorda FIRST Regional (08 Dec 2026 · 15 Teams)`**: Pulsar served in **4 volunteer roles** (*Referees, Field Resetters, Organizers, Technical Volunteers*) — `assets/outreach/qyzylorda_regional_02_volunteers_stage.jpg` & `qyzylorda_regional_01_champions_stage.jpg`.
  - **Mentored Regional Winners + Open Lab:** Mentored **`Orbita Seven`** (*Champion's Award*) & **`Bitly9`** (*Robot Design Award*, `bitly9_logo.jpg`), plus hosted **`3–4` visiting teams** without fields in our BIL lab.
- **Main Anchor (`58%` lower canvas) — Two-Circle Sunburst Outreach Donut (`svg-infographics-kit.md` §6):**
  - Left Donut: **`Mentored Winners`** (`Orbita Seven`, `Bitly9`).
  - Right Sunburst: **`15 Teams · Regional, Exchanges & Open Lab`** (`Celestial`, `Shyraq`, `Atlantix`, `Tolebi Daryn`, `SkyLight`, `StarFighter FTC`, `Karmakshy & Baikonur (3–4)`, `PulSim Booth (~6)`).
- **Footer (Even):** Cobalt **`14`** + blue star bottom-left.

---

## PAGE 15 · NOTABLE MENTIONS, CELESTIAL SPOTLIGHT & LEGACY (`Editorial Grid` · `ref_08` P15)
- **Surface Mode:** Clean Soft-Ice (`#F6F9FF`) with crisp flat-white editorial zones (`1pt` cobalt hairline borders, `2pt` radius — NOT bloated shadows).
- **Title:** Solid Cobalt **`COMMUNITY & LEGACY`** (`34 pt Black`).
- **Top Highlight Zone — Dedicated `Celestial` Season Preparation Spotlight (`assets/logos/celestial_logo.jpg`):**
  - Prominent editorial feature thanking **`Celestial`** for supporting our rookie transition from Week 1 — sharing robot CAD references, World-class portfolio craftsmanship, coding manuals, and compact turret principles that shaped Pulsar V2.
- **Middle Two-Column Peer Exchange Zone (with exact logos from `assets/logos/` & cropped `meet_call_01..05.jpg`):**
  - **CAD & Build Calls (`Shyraq` `shyraq_logo.jpg` · `Atlantix` `atlantix_logo.jpg`)**: CNC sheet tolerances & inside-chassis turret packaging.
  - **Inspire & Outreach Calls (`Tolebi Daryn` `tolebi_daryn_logo.jpg` · `SkyLight` `skylight_logo.jpg` · `StarFighter FTC` `starfighter_logo.jpg`)**: Regional mentoring scalability & Inspire strategy.
- **Bottom Legacy & Connect Bar (Integrated cleanly):**
  - Left: **Multi-Grade Continuity** (`9 of 11` members return next season + inherited 9-part Gecko mould, `107-p.` manual, `v2_design.py`, `PulSim`).
  - Center: Transparent cutout of **`export/v29/robot_back.png`** (`height: 46 mm`).
  - Right: Compact vector QR codes for **Instagram (`@pulsar_ftc`)**, **TikTok (`@pulsar.ftc`)**, and **PulSim GitHub**.
- **Footer (Odd):** Cobalt **`15`** + blue star bottom-right.
