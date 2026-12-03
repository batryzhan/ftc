# SVG Infographics & Editorial Data-Viz Kit (`Pulsar #38924`)

> **Rule:** Never fall back to plain HTML bullet lists or spreadsheet tables when a structural visual conveys the system 3× faster. Every diagram below uses crisp inline `<svg>` in `Montserrat` typography calibrated to Pulsar's Electric Cobalt palette (`#1456FF`, `#0D1633`, `#5B97FF`, `#D8E7FF`).

---

## 1. Subteam Interconnection Network Graph (`Page 01` — Right Cobalt Panel)

Replaces a boring 11-row spreadsheet table for team roles (`ref_04` P01 style):
- **Center Ring Node (Multi-Ring Donut):** Represents Pulsar Core Coordination (`Amanbek Batyrzhan` Captain & Coder + `Alisher Rashit` Head of Inspire), split into 4 colored arc segments representing cross-functional ownership (`Leadership/SW`, `CAD/CAM`, `Hardware`, `Media & Finance`).
- **Outer Nodes (`r = 16–22 px` circles with `3pt` white border):** Connected cleanly by `1.8pt` dark-navy vector edges (`#091B52`):
  - **Software (`#12C48B`):** Batyrzhan (11th) → Isa (9th)
  - **CAD / CAM (`#56A0FF`):** Yerasyl T. (10th), Nurislam (10th)
  - **Hardware (`#9D7BFF`):** Bekmalik (10th), Adilet (10th), K. Yerasyl (10th), Arman (8th)
  - **Inspire / Media (`#FFB03A`):** Alisher (11th), Abay (10th), Kadir (9th)
- **Compact Bottom Legend + White Overlapping Card:** Shows exact `4` color badges + overlapping white `TEAM STRUCTURE` card listing all 11 members cleanly grouped by subteam & grade continuity (`9 of 11 return in 2027–28`).

---

## 2. Endless Engineering Cycle Ring (`Page 02` — Crossing the Cobalt|White Seam)

Replaces bulleted "engineering design process" text (`ref_04` P02 style):
- SVG viewBox `0 0 220 220`, positioned cleanly at `(x ≈ 72mm, y ≈ 36mm)` so it physically intersects the vertical Cobalt|White seam!
- **4 Curved Directional Arc Arrows** (`R = 72`, `stroke-width = 24`) with tiny white notched arrowheads forming a closed clockwise loop:
  1. `IDEA & CAD` (`#1456FF` — `v2_design.py`)
  2. `SDF & AUDIT` (`#0B3BC2` — `37 → 0`, `0` collisions)
  3. `CNC & PRINT` (`#2B7FFF` — 4 mm birch + 102 parts)
  4. `TEST & REFINE` (`#5CA4FF` — V1 → V2.9 fixes)
- Crisp white `Montserrat 800` labels curved or centered on each arc segment.

---

## 3. Radial Robot Anatomy Curved Bézier Arrows (`Page 04` — Getting to Know Pulsar)

Replaces boxy pointer lines (`ref_02` style):
- Full-page overlay SVG (`viewBox="0 0 210 297"`, coordinate system in `mm` directly matching page coordinates!).
- Define reusable triangular arrowhead marker:
```xml
<defs>
  <marker id="pulsar-arrow" viewBox="0 0 10 10" refX="7.5" refY="5"
          markerWidth="5.5" markerHeight="5.5" orient="auto-start-reverse">
    <path d="M 1 1.5 L 9 5 L 1 8.5 z" fill="#1456FF"/>
  </marker>
</defs>
```
- **6 Non-Crossing Smooth Cubic Béziers** (`stroke="#1456FF" stroke-width="0.95" fill="none" stroke-linecap="round" marker-end="url(#pulsar-arrow)"`):
  - Draw curves from each satellite card perimeter edge *directly* onto its exact mechanical subassembly on `robot_front.png` (`z112` turret ring, `Ø104` flywheel hood, `26`-wheel intake, `132°` Garden U-bar, `104 mm` Strafer wheel, rear `C270` + Dual Hubs).
  - **Figma Rule:** Curve tangents should sweep smoothly (`~30°–55°` arc), NEVER cross another arrow, and NEVER pass across satellite text! Adjust control points `(C x1 y1, x2 y2, x y)` directly after inspecting `spread_04_05.jpg`.

---

## 4. `WITHOUT vs WITH` Control Physics Diagrams (`Pages 09–11` — TELEOP / AUTONOMOUS Split)

Mirrors `ref_07` YAKU pp. 9–11 cleanly in vector SVG (`font-family="Montserrat"`):

### A. Field-Centric vs Robot-Centric Vector Square (`Page 09`)
- Left joystick glyph (`↑`) → Top box (`Field-Centric`, rotated robot icon driven `↑` in world space regardless of yaw) vs Bottom box (`Robot-Centric`, rotated robot drifts diagonally along local front).

### B. Heading Lock Disturbance Recovery (`Page 09`)
- Two small square chassis outlines inside dotted `180 mm` field tolerance circles: `WITHOUT IMU PID` (drifts `±12°` after wall bump) vs `WITH BHI260AP PID` (snaps back `< 1.5°` while turret keeps aiming at HIVE).

### C. Shooter Flywheel `WITHOUT kV` vs `WITH kV + PIDF` Burst Curve (`Page 10`)
- Clean dual trace chart (`X = Time 0..1.6 s` over 4-Pollen burst; `Y = RPM 2,000..3,200`):
  - Dashed muted slate line (`Pure kP`): deep voltage/RPM sag (`3,000 → 2,420 RPM`, slow recovery).
  - Bold Cobalt line (`kV Feedforward + PIDF`): tight `~120 RPM` dip with rapid snap-back before shot `2, 3, 4`, plus annotated horizontal `3,000 RPM (16.35 m/s)` target line and `|ΔRPM| > 300 desync trip` threshold.

### D. `20°` Turret Co-Rotating AprilTag Sightline + Lookup Curve (`Page 10`)
- Top-down wedge diagram comparing **Fixed Chassis Camera** (loses HIVE tag whenever robot strafes sideways) vs **Turret-Mounted `20°` C270** (tag stays centered across `±135°` yaw), feeding distance `1.2–3.4 m` → piecewise-linear `(RPM, Hood 50°–68°)`.

### E. Finite-State Machine Flow & `±135°` Dual Stop Guard (`Page 11`)
- Horizontal capsule flow: `IDLE` → `INTAKING` → `INDEXED_4` → `SPINUP_AIM` → `GATE_FIRE` → `RECOVERY` with curved `ABORT / RE-AIM (<1 cycle)` bypass arrow underneath.
- Polar `270°` arc gauge marking `0°` forward, **`±135°` Software Cut**, **`±135.6°` Printed `Ø14` Hard Stops**, and the `270°` rear cable drag tray dead-zone (`135°..225°`).

---

## 5. Nightingale / Polar Rose Budget Chart (`Page 12` — Sponsors & Finance)

Directly inspired by YAKU `ref_08` P12's iconic radial budget diagram (NO boring pie chart or ugly SaaS donut!):
- **Geometry:** Centered radial sectors where **sector radius** scales smoothly (`sqrt(value)` or log-proportioned so small `3,000 ₸` slices remain crisp and readable alongside `1,952,257 ₸`!).
- Compute SVG sector paths dynamically in `build_portfolio.py` from `budget` lines (`stemshop.kz · 03.12.2026`):
  1. **Owned COTS Kit (`1,952,257 ₸` — `96.6%`)** — Deep Cobalt `#0D37B5` dominant sector (`r = 56 mm`, subtle concentric ring lines showing Strafer / REV V3.1 / Hubs / Switch).
  2. **CNC 4 mm Birch Routing (`20,000 ₸`)** — Electric Cobalt `#1456FF` (`r = 36 mm`)
  3. **PETG + PLA Filament (`19,940 ₸`)** — Bright Cobalt `#2F7DFF` (`r = 35 mm`)
  4. **30A Cast Silicone (`12,040 ₸`)** — Sky Blue `#5BA0FF` (`r = 30 mm`)
  5. **Birch Sheet `1500×750` (`8,000 ₸`)** — Ice Blue `#84BAFF` (`r = 25 mm`)
  6. **Adhesives & Joinery (`5,000 ₸`)** — Pale Blue `#A8D0FF` (`r = 21 mm`)
  7. **1.5 mm PET Liner (`3,000 ₸`)** — Tint Blue `#C9E1FF` (`r = 18 mm`)
- Surround outer tips with crisp white architectural label pills (`1pt solid #0D1633` border, `Montserrat 700 8.5pt`) connected by thin orthogonal leader lines (`0.75pt`). Include clear bottom highlight: **`2,020,237 ₸ Total Robot Value · Only 67,980 ₸ (3.4%) New Fabrication Spend · 0 Extra COTS Bought`**.

---

## 6. Two-Circle Sunburst Outreach Donut (`Page 14` — Supporting the Local FIRST)

Directly inspired by YAKU `ref_08` P14's iconic dual-ring radial outreach chart:
- **Left Medium Sunburst (`Mentored Winners`, `r_inner=18, r_mid=42, r_outer=62`):**
  - Core ring: **`Mentored` (Qyzylorda Regional Winners)**
  - Two bold contrasting Cobalt petals: **`Orbita Seven`** (*Champion's Award*) & **`Bitly9`** (*Robot Design Award*) + outer thin arc labels showing *Mentored CAD, Code & Judging Prep*.
- **Right Large Sunburst (`Connected, Hosted & Demoed`, `r_inner=22, r_mid=58, r_outer=82`):**
  - Core center: **`15 Teams`** (Qyzylorda FIRST Regional `08.12.2026` — 4 volunteer roles).
  - Wedges separated cleanly by `1.5pt` white gaps in alternating Electric Cobalt / Royal / Sky-Blue shades:
    - **Preparation Partner:** `Celestial` (Season Kickoff CAD & Portfolio)
    - **CAD & Build Calls:** `Shyraq`, `Atlantix`
    - **Inspire Calls:** `Tolebi Daryn`, `SkyLight`, `StarFighter FTC`
    - **Open BIL Lab (`3–4` teams):** `Karmakshy & Baikonur FLL`
    - **PulSim Live Booth (`~6` teams):** `Qyzylorda FLL Demo`
  - Outer segmented ring arc grouping categories (`Preparation & Exchanges` / `Open Lab Access` / `Live Software Booth`).
- Every label computed cleanly in Python trigonometry (`cx + r*cos(θ), cy + r*sin(θ)`) and readable horizontally or tangentially at `≥ 8.2 pt`.
