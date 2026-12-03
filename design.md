# design.md — Pulsar FTC #38924 Worlds Editorial Design Blueprint (V2 — Anti-Vibecode Edition)
**Season: FTC 2026–2027 BIOBUZZ™ · Output: `portfolio_38924.pdf` (16 pages A4: Cover + 15 Pages)**

> **Primary Design Authority:** Always load and obey **`.claude/skills/ftc-portfolio-design/SKILL.md`** and visually `Read` the 4 staged reference images in `assets/design/` (`space_orbit_bg.jpg` and `assets/design/refs/ref_01..03*.jpg`) before generating HTML/CSS.

---

## 1. Visual Direction: Cosmic Magazine + YAKU Editorial Storytelling

Why we replaced the v1 layout: v1 looked like an AI-generated developer dashboard (beige graph paper, boxy stat tiles, raw header code, rotated debug tickers, `[SPEC]`/`[CALC]` monospace pills, yellow `[TODO]` chips, and clashing purple vs blue CAD renders). **All of those v1 elements are now strictly banned.**

Instead, Pulsar #38924 combines:
1. **Cover (`Page 00` — YAKU CAD Sketch Homage, `ref_01_yaku_cover_sketch.jpg`)**:
   - Seamless fine stipple-grain white canvas (`assets/design/yaku_stipple_bg_a4.png`).
   - High-detail black-ink wireframe CAD sketch of Pulsar's robot (`assets/design/pulsar_yaku_cutout_top.png` or `pulsar_yaku_cutout_iso.png`) bleeding off the bottom-right edge (`width ~155 mm`).
   - Massive stacked **`Montserrat 900 Black`** left-aligned display block: `PUL` / `SAR`, `ENGINEERING PORTFOLIO`, `38924` in **Pulsar Cosmic Electric Blue** (`#1355FF` gradient).
2. **Interior Atmosphere (`Pages 01–15` — Cosmic Orbital Horizon, `assets/design/space_orbit_bg.jpg`)**:
   - Full-bleed glowing blue Earth-from-orbit space backdrop on every interior page with a subtle dark navy-cobalt atmospheric gradient veil so **bold white `Montserrat 900` uppercase titles** (`25–30 pt`) and **giant translucent watermark words** (`76–115 pt`, `8%` opacity, e.g. `CHASSIS`, `INTAKE`, `TRANSFER`, `TURRET`, `SHOOTER`, `FIRST`) pop dramatically.
   - Content lives inside **spacious frosted-ice magazine panels** (`rgba(243, 247, 255, 0.925)`, subtle `1pt` white border, soft shadow) where **`Montserrat 500`** dark-navy prose (`#121E3D`) and **`Montserrat 700 Bold` electric-blue (`#1152EE`) inline highlights** achieve `>11:1` and `>5.8:1` WCAG AA contrast.
3. **Typography: 100% `Montserrat`**:
   - Bundle `Montserrat` weights `400, 500, 600, 700, 800, 900` locally in `portfolio/fonts/`. Full Latin, Cyrillic, and Kazakh (`Ә, Ғ, Қ, Ң, Ө, Ұ, Ү, Һ, І`) support. Use `tabular-nums` for metrics and formulas.
4. **Unified CAD Color Palette**:
   - Strip white boxes from CAD renders (true RGBA transparency) and run the HSV violet→Pulsar-Blue (`#1A5CE0`) harmonizer from `.claude/skills/ftc-portfolio-design/SKILL.md` §5.2 on `export/manual/raw/step*.png` & `fig*.png` so every isolated 3D cutout matches V2.9!

---

## 2. Complete 16-Page Blueprint (`portfolio_38924.pdf`)

### **PAGE 00 · COVER** *(YAKU Stipple + CAD Wireframe Sketch)*
- **Background:** `assets/design/yaku_stipple_bg_a4.png` (full bleed).
- **Hero CAD Sketch:** `assets/design/pulsar_yaku_cutout_top.png` (showing full internal `z112` turret gear, dual shooter motors, 6 Gecko roller shafts, and 4 mecanum wheels in sharp black CAD linework, anchored bottom-right).
- **Typography (upper-left):** Stacked `PUL` / `SAR` (`88 pt` Montserrat Black) + `ENGINEERING` / `PORTFOLIO` (`19 pt` ExtraBold) + `38924` (`42 pt` Black) in Cosmic Electric Blue (`#0D35A8 → #1864FF`), paired with `assets/logos/pulsar_logo_blue.png` and `assets/logos/bil_logo_navy.png` + clean minimal line `KYZYLORDA BIL · AKTOBE REGIONAL · 12 DEC 2026 · BIOBUZZ™ 2026–2027`.

---

### **PAGE 01 · TEAM PULSAR, FLL HERITAGE & WORK PROCESSES** *(Inspired by YAKU pp. 1–2)*
- **Title / Watermark:** `TEAM PULSAR & WORKFLOW` / watermark `PULSAR`
- **Source of Truth:** Read exact 11-member roster, grades (`11th: 2, 10th: 6, 9th: 2, 8th: 1`), roles, and FLL heritage from `portfolio/data.json`!
- **Layout:** Two clean frosted editorial zones:
  - **Left — From `Bitly9` FLL Champions to FTC #38924 + 11-Member Roster:**
    - Embed **`assets/outreach/team_bitly9_central_asia_award.jpg`** + **`assets/logos/bitly9_logo.jpg`** & **`assets/logos/bil_logo_blue.png`**: explain our rookie FTC transition from FLL team **Bitly9** (*Qyzylorda Regional Champion's Award → Ontustik Qualifier 2026 → Central Asia FIRST Championship **Programming Mastery Award**!*).
    - Clean visual 11-member roster & 4-grade succession pipeline (`11th` Captain/Coder Batyrzhan & Head of Inspire Alisher → `10th` 6-student core in CAD/Build/Media → `9th` Coder Isa & Media Kadir → `8th` Builder/Finance Arman).
  - **Right — Engineering & Onboarding Work Processes (`Problem → Solution` format):**
    - *Code-as-CAD (`v2_design.py`)*: Single Python solver generating Onshape FeatureScript, CNC DXFs, 65 STLs, SDF checks (`0` critical collisions), and 155-hole mounting audit (`37 → 0` defects before cutting wood).
    - *Onboarding Former-FLL Builders (`107-Page LEGO Manual`)*: Auto-generated **107-page, 85-step LEGO-style manual** (`1 page = 1 joint`, `docs/manual-preview/01-cover.png`) so our physical V2.9 robot was assembled cleanly and finished on schedule for **Aktobe Regional (12 Dec 2026)**!
    - Discrete 1-line **Judge Quick-Index** at the bottom.

---

### **PAGE 02 · A LONG JOURNEY & BIOBUZZ™ STRATEGY** *(Inspired by YAKU p. 3)*
- **Title / Watermark:** `A LONG JOURNEY` / watermark `STRATEGY`
- **Upper Strip — Why BIOBUZZ Demands a Turret:** Concise scoring breakdown (`20-pt HIVE tips` at `1116.5 mm` height dominate repeatable scoring; `G407` 4-element possession & `G304` 4 preloads set our `4-Pollen` internal capacity; tight `GARDEN`/`FLOWER` clearances require a compact folding front scoop).
- **Main Visual — Vertical Evolution Spine (`V1 → V2.1 → V2.4 → V2.6 → V2.9`):**
  - Clean central timeline spine with alternating cutout renders (`export/render/robot_iso.png` V1 → `docs/v2.1-iso-front.png` V2.1 → `export/v29/robot_front.png` V2.9) and candid **`Strengths / Weaknesses / Lesson learned`** blocks at each stage (from fixed 60° rear box with random holes → first turret with overhanging motors → automated SDF & hole verification → zero-buy PETG sliding bearing & reinforced 4 mm birch V2.9).

---

### **PAGE 03 · GETTING TO KNOW PULSAR V2.9** ★ *EXACT `ref_02_yaku_robot_anatomy.jpg` LAYOUT*
- **Title:** `GETTING TO KNOW PULSAR` (`38924` top-right)
- **Centerpiece:** Large transparent cutout of **`export/v29/robot_front.png`** (**physically built & finished**, `451.8 × 443.6 × 420.5 mm`, **`~11.2 kg`** calculated from CAD + vendor BOM, `8` motors, `3` servos) over a soft translucent stage card.
- **6 Floating Translucent Satellite Cards + Smooth Curved Cobalt Bézier Arrows (`#2266FF`):**
  1. **Drivetrain** (`export/manual/raw/step01.png`) — *goBILDA Strafer V5 mecanum base; 4× Yellow Jacket 19.2:1 (312 RPM) driving 104 mm wheels at 1.70 m/s.*
  2. **Active Intake** (`export/manual/raw/step05.png` harmonized) — *6 chain-linked roller stages carrying 26 custom-cast 30A silicone Gecko wheels on a single 20:1 motor.*
  3. **Garden Scoop** (`export/manual/raw/step08.png` harmonized) — *Folding front U-bar with asymmetric 55×15 mm wedge (132° servo limit) that sweeps wall-trapped balls into T1.*
  4. **Center-Feed Turret** (`export/manual/raw/step15.png` harmonized) — *±135° rotating turret on a 3-part 3D-printed PETG plain sliding bearing (Ø160 mm clear central bore, 3.73:1 Core Hex drive).*
  5. **Shooter & Outtake Hood** (`export/manual/raw/step20.png` harmonized) — *Dual face-mounted REV HD Hex 3:1 motors overdriven 1.5× (90T→60T) to 3,000 RPM with coaxial 50°–68° hood and gear-driven feeder.*
  6. **Vision & Electronics** (`export/manual/raw/step22.png` / `step10.png` harmonized) — *20°-tilted Logitech C270 camera for HIVE AprilTags + Control & Expansion Hubs in a 340×92.5 mm open-access rear frame.*

---

### **PAGE 04 · CHASSIS & BIRCH FRAME** ★ *EXACT `ref_03_yaku_subsystem_story.jpg` LAYOUT*
- **Title / Watermark:** `CHASSIS & FRAME` / watermark `BASE`
- **Left 3-Render Stack:** `step01.png` (Strafer V5 + 104 mm Mecanum) → `step06.png` (truss-pocketed inner/deck plates) → V2.9 solid CNC sideplate + `F4-01D` doubler & `38924` flip sign.
- **Right Narrative:**
  - `Initial solution`: Built around goBILDA Strafer V5 (`104 mm` mecanum wheels, updated in CAD from 96 mm so clearances are exact) with 6 mm plywood outer plates and low flat battery shelf (`Z = 30–53 mm`).
  - `Problem`: Switching to **4 mm birch plywood** for cost and single-sheet nesting reduced plate bending stiffness to `(4 ÷ 6)³ = 30%`. → `Solution`: Kept inner plates & deck truss-lightened (`11 mm` ribs, `R ≥ 5 mm`), made V2.8 outer sideplates **solid (`0` pockets)**, and bonded **4 mm birch doubler strips (`F4-01D`, `8,470 mm²`)** along the load path — restoring **`8 mm` local thickness (`8×` strip stiffness)**.
  - `Problem`: CNC router `Ø3.175 mm` endmills leave rounded inside corners that block rectangular tabs. → `Solution`: Generated automatic ArtCAM dogbone corner reliefs + a **`TEST_4mm.dxf` kerf coupon** cut before the main sheet.
- **Polishing up:** Nesting diagram (`Фанера FTC/ArtCAM_2018/ALL_PLYWOOD_MAP.png`) showing all 20 plates on **one `1500 × 750 mm` birch sheet** + V2.9 mass calculation: `2,473.6 cm³ × 0.68 g/cm³ = 1.68 kg` birch (solid V2.8 sides + doublers added only `+60 g` over pocketed V2.4's `1.62 kg`!) vs **`6.68 kg` in 6061 Aluminum (`−5.00 kg` / `−74.8%` saved)**, bringing total robot mass to **`~11.2 kg`** (`11,150 g` BOM + CAD breakdown).
- **What's so special?** 4 punchy bullets (`−5.00 kg` frame saving, `+60 g` for `8×` local strip stiffness, low CoM battery cradle + recessed `6 mm` `R603` main switch, instant red/blue `VARSITY 38924` dual-sided flip sign).

---

### **PAGE 05 · ACTIVE INTAKE & GECKO 30A WHEELS** ★ *EXACT `ref_03_yaku_subsystem_story.jpg` LAYOUT*
- **Title / Watermark:** `ACTIVE INTAKE` / watermark `INTAKE`
- **Left 3-Render Stack:** `docs/Gecko_mould_how_it_stands.png` (cropped 9-part PETG mould) → `docs/Gecko_wheel_result.png` (cropped `Ø48×22 mm` 30A wheel) → `export/manual/raw/step08.png` (Garden scoop + front intake rollers).
- **Right Narrative:**
  - `Initial solution`: V1 used 14 rollers and rigid protruding front bars; standard kit rubber wheels struggled to grip smooth `Ø71 mm` POLLEN balls consistently.
  - `Problem`: Imported compliant wheels were expensive and unavailable locally, while hard wheels couldn't compress `10 mm` around incoming balls. → `Solution`: Designed and cast **26 custom 30A Shore silicone Gecko wheels** (`Ø48 × 22 mm`, 9 wavy compliant spokes + tread studs) permanently bonded over 3D-printed toothed PETG `5 mm Hex` cores using our own **9-part reusable mould** (`12,040 ₸` of silicone for a batch of 28 wheels).
  - `Problem`: Balls resting against the field perimeter in the `GARDEN` couldn't reach `T1`, and a flat front bar pushed balls away. → `Solution`: Engineered a folding **Garden U-frame with an asymmetric `55 × 15 mm` wedge** (`40 mm` gentle entry slope + `15 mm` steep pull-back face, hardware-limited to **`132°`** inside the SRS servo) that drops to `19.4 mm` above the floor — below the ball's `35.5 mm` equator — rolling balls straight into `T1`.
- **Polishing up:** Visual flow `9-Part PETG Mould → Liquid 30A Silicone → 28 Compliant Gecko Wheels` + `export/garden_wedge/garden_wedge_preview.png` (`0°` stowed with `5.8 mm` clearance vs `132°` deployed).
- **What's so special?** 4 bullets with bold blue highlights (tunable 30A grip, reusable in-house tooling, hardware-enforced `R105` expansion compliance, zero wall dead-zones).

---

### **PAGE 06 · TRANSFER, CORRIDOR & OUTTAKE GATE** ★ *EXACT `ref_03_yaku_subsystem_story.jpg` LAYOUT*
- **Title / Watermark:** `TRANSFER & GATE` / watermark `TRANSFER`
- **Left 3-Render Stack:** `step03.png` (35° ramp + `R90` vertical corridor) → `docs/v2.1-section-onshape-iso.png` (isometric half-section showing 3 POLLEN balls along the path) → `step13.png` (deck exit, horizontal servo gate & `T6` inside ring).
- **Right Narrative:**
  - `Initial solution`: Early transfer used a long 58-link chain needing tensioners and an under-deck linear kicker (`54 mm` stroke) that left a dead zone below the flywheel.
  - `Problem`: Chain tensioners add friction and fail under shock loads, while roller `T5` on the inner curve must spin opposite to `T1–T4`. → `Solution`: Solved exact shaft coordinates in `v2_design.py` so all **6 `#25` chain loops** (`30+30+30+30+34+32 = 186 links`) sit at **exact integer multiples of the `6.35 mm` chain pitch — requiring 0 tensioners** — with a compact `60T/60T` gear pair reversing `T5`, all powered by **one `REV-41-1600` (`20:1`) motor**.
  - `Problem`: Handing balls from a fixed chassis into a rotating turret without jamming at `±135°` yaw. → `Solution`: Guided balls up a `35°` smooth-lined ramp (`R90` formed curve `K01` into a `75 mm` vertical shaft) so roller `T6` reaches **up inside the `Ø160 mm` turret bore (`Z ≤ 235 mm`)**, overlapping the turret's **gear-driven Gecko feeder (`Z 228–294 mm`)** above a horizontal **servo Gate (`REV-41-3334`)** that holds 4 preloads until firing.
- **Polishing up:** 6-loop tensioner-free chain diagram (`T1(7×) → T2(6×) → T3(3×) → T4(3×) → T5(3× rev) → T6(2×)`).
- **What's so special?** Continuous overlapping grip from floor to flywheel, true center-axis feed independent of turret angle, 4-Pollen internal storage (`G304`/`G407`), 1 motor for 6 axes.

---

### **PAGE 07 · CENTER-FEED ROTATING TURRET (`±135°`)** ★ *EXACT `ref_03_yaku_subsystem_story.jpg` LAYOUT*
- **Title / Watermark:** `ROTATING TURRET` / watermark `TURRET`
- **Left 3-Render Stack:** `fig14a.png` / `step14.png` (under-deck Core Hex + clamped `z30` pinion shaft) → `T01A + T01B + T03` printed PETG ring parts → `step15.png` (assembled `z112` turret ring, `Ø14` stops & `270°` cable tray).
- **Right Narrative:**
  - `Initial solution`: V1 had no turret, forcing slow full-robot turns that disturbed odometry. V2.1 introduced a raceway with `90× Ø6 mm` steel balls.
  - `Problem`: Off-the-shelf Lazy Susans blocked the `Ø160 mm` center feed, while `90` steel balls required extra purchases outside our REV kit. → `Solution`: Engineered a **3-part 3D-printed PETG plain sliding slewing bearing** (`T01A` lower stator, `T01B` upper stator, `T03` rotor with integrated `m = 2.0, z112` external ring gear, dry-lubricated with graphite) — **0 extra COTS bought**.
  - `Problem`: Early square stop blocks sat `0.25 mm` from gear teeth tips, the pinion could creep axially, and turret cables risked over-twisting. → `Solution`: Clamped the `z30` pinion shaft at both ends through a deck bearing (`REV-41-1326`), replaced stops with **round `Ø14 mm` posts on `R125` (`>4.0 mm` tooth clearance, hard limit at `±135.6°`)**, and routed wires in a **`270°` rear drag tray (`R135–160 mm`)**.
- **Polishing up:** Clean polar `±135°` sweep & gear-mesh verification graphic (`Ratio = 112 ÷ 30 = 3.73:1`, center distance `a = 142.25 mm`, **41-step involute profile overlap `0.000 mm²`**, `0.325 mm` flank gap, theoretical `180°` yaw in **`0.90 s`**).
- **What's so special?** `270°` total aiming arc while driving, full `Ø160 mm` unobstructed center feed, printable overnight on Bambu Lab A1, double-guarded (`±135°` software + `±135.6°` mechanical stops).

---

### **PAGE 08 · DUAL-MOTOR SHOOTER & OUTTAKE HOOD** ★ *EXACT `ref_03_yaku_subsystem_story.jpg` LAYOUT*
- **Title / Watermark:** `SHOOTER & OUTTAKE` / watermark `SHOOTER`
- **Left 3-Render Stack:** `step17.png` (direct UltraPlanetary face-mount on PETG plate) → `fig20a.png` (harmonized cutaway showing `Ø104` flywheel, `62 mm` gap & `9.0 mm` POLLEN compression) → `step20.png` (complete dual-motor carriage & coaxial ribbed hood).
- **Right Narrative:**
  - `Initial solution`: V2.0 mounted two `REV-41-1600 (3:1)` motors using stock `7.7 mm` `REV-41-1621` L-brackets and required a separate feed mechanism.
  - `Problem`: With `REV-41-1621`, motor encoder tails protruded to `|X| = 186.5 mm` (`0.5 mm` outside the sideplates!), creating a `192.5 mm` sweep radius that risked legal expansion violations. → `Solution`: Eliminated `REV-41-1621` and **face-mounted both UltraPlanetary outputs directly** to printed PETG brackets (`6× M3×10` on `Ø32`, recessed `Ø24` hub pocket), pulling encoders inward by **`14.7 mm` per side (`186.5 → 171.8 mm`)** and cutting turret sweep to **`183.0 mm`** — inside the chassis at every angle! We also tapped the shooter gear train (`90T → 60T idler → 60T`) to spin the **Gecko feeder with 0 extra motors**.
  - `Problem`: Scoring into the `1116.5 mm` HIVE from both close and far zones requires variable trajectory angles without linkage backlash and consistent ball spin/energy across 4-shot bursts. → `Solution`: Overdrove dual `Ø104 mm` `REV-41-1267` flywheels `1.5×` via stock `90T → 60T` gears (**`3,000 RPM` free speed, `16.35 m/s` tip velocity**) against a **concentric ribbed PETG hood** (`1.5 mm` PC liner at `R114.05`, **`62.0 mm` radial gap = `9.0 mm` ball compression**), driven **coaxially** by a `REV-41-3334` servo across **`50°–68°`**.
- **Polishing up:** Clean trajectory schematic (`50°` flat far arc vs `68°` steep close arc to `1116.5 mm` HIVE) + formula line: `(6000 ÷ 3) × (90 ÷ 60) = 3,000 RPM · v = π × 0.1041 × 3000 ÷ 60 = 16.35 m/s`.
- **What's so special?** Compact `183.0 mm` inside-chassis sweep, twin-motor inertia recovery for rapid 4-ball bursts, zero-backlash coaxial hood servo, parasitic feeder saving 1 motor slot.

---

### **PAGE 09 · AUTOMATED VERIFICATION & KIT-ONLY DFM** *(Inspired by YAKU pp. 7–8)*
- **Title / Watermark:** `VERIFICATION & DFM` / watermark `QUALITY`
- **Content inside `.glass-sheet`:**
  - **Automated Geometric Proofs (`Problem → Solution`):**
    - *Static & Motion SDF Solver (`v2_check.py`)*: Signed-distance checks across every custom plate, shaft, chain, and COTS envelope over full `±135°` turret yaw, `0–132°` Garden deploy, and `0–90°` gate sweep → **`0` critical collisions** (`131` intentional fits/meshes).
    - *Plywood Hole Auditor (`v2_mount_audit.py`)*: Caught **37 hidden mounting defects** in V2.2 (floating holes, `0.75 mm` thin web, `14 mm` ramp offset) → fixed all 155 fasteners to **`0` defects** before CNC cutting.
    - *Assembly-Order Discovery*: Generating the 107-page LEGO manual revealed sideplates must slide onto tongues *after* the deck & rear frame, and the intake sprocket must mount *after* the motor (`16 mm` bore in `F4-04`).
  - **Kit-Only Manufacturing Ingenuity (`Bambu Lab A1` — `65` STLs, `102` parts, `1,139 g`):**
    - Visual mini-cards of `3D печать FTC/Обзор PETG.png` (`852 g` mechanical PETG + `287 g` PLA): `M04` nut-trap spacers replacing unowned `M3×80` bolts; split `T1/T2` hex shafts joined inside Gecko hubs with kit collars; 4 printed `10T` sprockets `M08` completing the 12-sprocket intake; open `340×92.5 mm` dual-hub rear window (`step10.png`).

---

### **PAGE 10 · CONTROL ARCHITECTURE, VISION & TELEMETRY** *(Control Award Showcase — Inspired by YAKU pp. 10–11)*
- **Title / Watermark:** `SOFTWARE & VISION` / watermark `CONTROL`
- **Frame the narrative around our Central Asia FIRST Championship *Programming Mastery Award* background — explaining *why* every algorithmic choice was selected for our newly finished V2.9 hardware (zero fake match numbers!):**
  1. **Non-Blocking Finite-State Machine (FSM) Cycle Engine**: *Why* — linear `sleep()` sequences lock up drivers under defense; a deterministic state machine (`IDLE → INTAKING → INDEXED_4 → SPINUP_AIM → GATE_FIRE → RECOVERY`) lets any routine abort or re-aim in `<1` loop cycle.
  2. **Feedforward + Velocity PIDF (`kV + kP`) & Dual-Motor Desync Protection**: *Why* — pure `kP` drops velocity across rapid 4-Pollen bursts; open-loop `kV` holds `3,000 RPM` (`16.35 m/s` tip) while `kP` snaps RPM back between shots. Paired with **`FLOAT` coast-down** (zero gearbox shock) and live encoder/amp desync monitoring (`|rpmL − rpmR| > 300 RPM` in `ShooterTest.java`, calibrated to exact `60/90 = 0.667` CAD overdrive).
  3. **`0.33°/Tick` Decoupled Turret Yaw & Dual-Layer Stop Guard**: *Why* — Core Hex (`288` ticks/rev) × `3.733` ring ratio gives **`1,075.2 ticks/rev` (`0.33°` resolution)**, allowing smooth aiming while strafing and cutting outward power at **`±135°`** (`0.6°` before the `±135.6°` printed `Ø14` stops).
  4. **Turret-Co-Rotating `VisionPortal` AprilTag Pipeline (`20°` Logitech C270, `step22.png`)**: *Why* — mounting the camera *on the turret* instead of the chassis keeps the `1116.5 mm` HIVE AprilTag centered in frame at any robot heading, driving a **1D piecewise-linear `Distance → (RPM, Hood 50°–68°)` lookup table**.

---

### **PAGE 11 · TELEOP & AUTONOMOUS** *(Inspired by YAKU p. 9 + Rebel pp. 14–15)*
- **Title / Watermark:** `TELEOP & AUTONOMOUS` / watermark `AUTONOMOUS`
- **Upper Zone — Autonomous Philosophy & 3 Alliance-Flexible Paths:**
  - *Consistency first*: Because our turret aims independently (`±135°`), the drivetrain follows clean translation splines without wasting seconds rotating in place.
  - Visual BIOBUZZ top-down field trajectory diagram + 3 routines (`LEAD`: 4 preloads → TIP 1 → FLOWER intake → TIP 2 → PARK; `SUPPORT`: FLOWER clear/feed + preloads + PARK; `SOLO`: high-percentage preload TIP + LEAVE + PARK).
- **Lower Zone — TeleOp Ergonomics & Dual-Controller Split:**
  - Field-centric mecanum control diagram (`Joystick input → Field-centric vs Robot-centric`) + clean **2-Gamepad visual diagram** splitting cognitive load: **Driver 1** owns translation, heading & Garden deploy (`RB`), while **Operator 2** owns turret yaw (`R-Stick X`), flywheel spin (`RT`), distance presets (`A/X/B`), `±100 RPM` fine trim (`D-Pad`), gate release, and instant `LB` coast e-stop.

---

### **PAGE 12 · SUPPORTING THE LOCAL FIRST — QYZYLORDA REGIONAL (08 DEC 2026)** ★ *REQUESTED SECTION*
- **Title / Watermark:** `SUPPORTING THE LOCAL FIRST` / watermark `FIRST`
- **Hero Photography:** Clean framed layout of **`assets/outreach/qyzylorda_regional_01_champions_stage.jpg`** & **`02_volunteers_stage.jpg`** + **`assets/logos/bitly9_logo.jpg`**.
- **Story Sections (modeled on YAKU p. 14):**
  - **`Helping in the organisation of FIRST events`**: On **08 December 2026**, Team Pulsar stepped up at **Qyzylorda FIRST Regional 2026 (`15` competing teams)** across four critical roles — **Referees, Field Resetters, Event Organizers, and Technical Volunteers**.
  - **`Mentoring Regional Award Winners`**: Throughout the season we mentored two local FLL teams — **`Orbita Seven`**, who won the **Champion's Award**, and our younger BIL sister team **`Bitly9`**, who won the **Robot Design Award**!
  - **`Opening our BIL field to district teams`**: When **3–4 visiting teams** (including from **Karmakshy** and **Baikonur**) arrived at our lyceum 4–5 days before regionals asking for field access because they couldn't afford a physical FLL mat, we hosted them in our lab — and decided to solve that regional barrier permanently in software.

---

### **PAGE 13 · SUPPORTING THE LOCAL FIRST — "PULSIM" 3D FLL SIMULATOR** ★ *OUTREACH FLAGSHIP*
- **Title / Watermark:** `PULSIM FLL SIMULATOR` / watermark `PULSIM`
- **Visual Anchor (Right Column):** **`assets/outreach/qyzylorda_regional_04_fll_sim_screen_closeup.jpg`** (live 3D BIOGLOW match, `M01–M08` missions, `2:30` timer, Python autopilot & telemetry bar on the MAXON touchscreen!) + **`03_fll_sim_demo_crowd.jpg`** (live atrium booth demo!).
- **Story Flow (Left Column, `Problem → Engineering PulSim → Live Booth Testing & Open Release → What's so special?`):**
  - `Problem`: District FLL teams without an expensive physical field could only test robot code days before competition.
  - `Solution — PulSim`: Built **PulSim** (`https://github.com/erasyltampysh01-blip/Fll-Simulator`) — a zero-install browser 3D FLL **BIOGLOW** simulator in **Kazakh, Russian, and English**. Teams assemble virtual LEGO robots, write **Python compatible with the official SPIKE Prime API** (sandboxed Pyodide Worker), and run timed `2:30` matches on **60 Hz Rapier3D WASM physics** with live raycast sensors and telemetry.
  - `Live Booth Impact & Open-Source Release`: **`~6 FLL teams`** tested **PulSim** live at our interactive stand during **Qyzylorda FIRST Regional (`08.12.2026`)**, and immediately afterward we opened full public access under **`GPL-3.0`**!
  - `What's so special?` + real vector **QR code to `https://github.com/erasyltampysh01-blip/Fll-Simulator`** + mandatory attribution (*Unofficial simulator, not affiliated with FIRST® or LEGO®; credits `tsecon/fll_sim` GPL-3.0, Komurobo, LDraw CC BY 2.0*).

---

### **PAGE 14 · CONNECTING WITH THE FIRST COMMUNITY** *(Celestial Spotlight, Peer Calls & Mentors)*
- **Title / Watermark:** `COMMUNITY & MENTORS` / watermark `CONNECT`
- **Featured Preparation Partner Card (Top Highlight with `assets/logos/celestial_logo.jpg`):**
  - **`Celestial` — Early-Season Preparation Partner**: Dedicated spotlight thanking **Celestial** for helping us right at the start of our rookie FTC season — sharing their robot CAD references, World-caliber portfolios, coding manuals, and compact turret packaging philosophy that shaped Pulsar V2.
- **Peer Exchange Mosaic (`meet01..meet05.jpg` tightly cropped + all official logos from `assets/logos/`):**
  - **CAD & Build Exchanges** — **`Shyraq`** (`shyraq_logo.jpg`) & **`Atlantix`** (`atlantix_logo.jpg`): Deep discussions on CAD structure, assembly methods, and CNC plate fabrication tolerances.
  - **Inspire & Outreach Exchanges** — **`Tolebi Daryn`** (`tolebi_daryn_logo.jpg`), **`SkyLight`** (`skylight_logo.jpg`), & **`StarFighter FTC`** (`starfighter_logo.jpg`): Shared strategies on Inspire Award readiness, structuring community outreach, and scaling regional mentoring.
- **Mentors Block:** Dedicated recognition of our BIL mentors **`Zhumabek Yelaman`** and **`Aitmaganbetova Almagul`**, who connected us with local CNC and workshop masters to finish our physical V2.9 robot.

---

### **PAGE 15 · SUSTAINABILITY, BUDGET & LEGACY** *(Inspired by YAKU p. 12 & Sustain)*
- **Title / Watermark:** `SUSTAINABILITY & BUDGET` / watermark `LEGACY`
- **Visual Budget Breakdown (`docs/Pulsar_V2.6_Smeta.pdf`, `stemshop.kz` · 03 Dec 2026):**
  - Clean radial/donut or stacked graphic + sleek summary card showing **`2,020,237 ₸` total robot value built for just `67,980 ₸` (`3.4%`) in incremental fabrication materials** (`20,000 ₸` CNC routing, `19,940 ₸` PETG/PLA filament, `12,040 ₸` 30A silicone, `8,000 ₸` 4 mm birch sheet, `5,000 ₸` adhesives, `3,000 ₸` 1.5 mm PET) because **`1,952,257 ₸` (`96.6%`)** reused our existing Strafer, REV Starter Kit V3.1, Hubs, switch, and C270 camera — **0 extra COTS bought**.
- **Sponsors & Long-Term Legacy:**
  - **Sponsors**: **`Kyzylorda Bilim-Innovation Lyceum for Gifted Boys (BIL)`** (`assets/logos/bil_logo_blue.png`) + **`AKTEL Alumni`** (BIL graduates funding fabrication & supporting alumni mentorship).
  - **4-Grade Continuity (`11th → 10th → 9th → 8th`) & Reusable Assets**: 9 of 11 members return next season, inheriting the reusable 9-part Gecko mould, 107-page LEGO manual, `v2_design.py` repo, and open-source **PulSim** platform.
  - Rear 3/4 transparent cutout of **`export/v29/robot_back.png`** + vector QR codes & handles for **Instagram (`@pulsar_ftc`)**, **TikTok (`@pulsar.ftc`)**, and **PulSim GitHub**.
