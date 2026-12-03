# CLAUDE.md — Team Pulsar FTC #38924 (`BIOBUZZ™ 2026–2027`)

Repository instructions for **Claude / Claude Code** working in `c:\Users\Batyrzhan\Documents\projects\ftc`.

## 0. Active Scope & Key References
- **Primary Deliverable:** Build, audit, and visually verify **`portfolio_38924.pdf`** (16-page A4 portrait FTC Engineering Portfolio: Cover + 15 content pages) at the repository root.
- **MANDATORY Design Skill V3 (Read First!):** Read **`.claude/skills/ftc-portfolio-design/SKILL.md`** + its 4 playbooks in **`.claude/skills/ftc-portfolio-design/references/`** AND visually `Read` all 8 lightweight design plates **`assets/design/refs/ref_01..08*.jpg`** before touching HTML/CSS! *(Never `Read` huge raw `.pdf` files directly.)*
- **Content Reference Blueprint:** Read **`design.md` (V2)** for verified subsystem facts and cross-check every layout/spread decision against **`.claude/skills/ftc-portfolio-design/references/yaku-page-blueprints.md`** (V3 Figma-Master takes priority wherever spread rhythm/typography differs!).
- **Judging & Evidence Skill:** Follow **`.claude/skills/ftc-engineering-portfolio/SKILL.md`**.
- **Master Claude Opus Prompt:** See **`PORTFOLIO_PROMPT.md`**.
- **CAD / Onshape Workflow (Secondary):** Original CAD construction rules are preserved verbatim in **`docs/CAD_RULES.md`** (plus `MEMORY.md` and `.claude/skills/ftc-cad-workflow/SKILL.md`).
- **FLL Simulator Spec:** See **`tz.md`** (*Inspire* — browser 3D FLL BIOGLOW simulator).

---

## 1. Non-Negotiable Ground Rules

1. **Zero Hallucination & Clean Magazine Prose:**
   - **Never invent** weighed robot mass, shot accuracy, burst times, match scores, member names/grades, sponsor names, user counts, event dates, or workshop totals.
   - Pull mechanical, BOM, and budget figures **only** from the single-source files in §2 + confirmed user Q&A answers in `portfolio/data.json`.
   - **NO vibecoded debug badges or yellow dashed chips!** Do **not** print `[SPEC]`, `[CALC]`, `[MEASURED]`, `[TARGET]`, or yellow `.todo-chip` boxes on pages. State calculated vs measured facts naturally in confident English prose, and ask the user for missing Q&A inputs before final generation.
2. **Worlds Editorial Architecture V3 (`ftc-portfolio-design` + `references/`):**
   - **100% `Montserrat` typography** (`400..900` in `portfolio/fonts/`), **hard body-text floor `≥ 9.5 pt` (target `10–10.5 pt`)** — cut copy cleanly rather than shrinking fonts. Remove `IBMPlexSans`, `JetBrainsMono`, and `Caveat`.
   - **Cover (`Page 00`):** YAKU-style stipple paper (`assets/design/yaku_stipple_bg_a4.png`) + CAD wireframe sketch (`assets/design/pulsar_yaku_cutout_top.png`) + giant stacked `PUL / SAR` in Cosmic Electric Blue.
   - **Zero Cookie-Cutter Shells (`Pages 01–15`):** Never repeat the same dark backdrop + rounded `.glass-sheet` box across consecutive pages! Alternate facing spread polarities per `references/yaku-page-blueprints.md` (`50/50 White|Cobalt ↔ Cobalt|White`, `Saturated Cobalt ↔ Ice-Sky Anatomy`, `Ice-Sky Vertical Watermark ↔ Pure White Outlined Title`, `3-Page TELEOP / AUTONOMOUS Split Wave`, `Nightingale Budget Rose & Sunburst Outreach Donut`). Use `assets/design/space_orbit_bg.jpg` selectively as Cobalt Duotone texture.
   - **Zero Vibecode Clutter:** **Zero** `[SPEC]`/`[CALC]`/`[TODO]` pills, **zero** header source-code dumps, **zero** rotated margin debug rails, **zero** Bootstrap card shadows, and **zero** graph-paper grids!
   - **Supporting the Local FIRST & PulSim (`Pages 13–15`):** Dedicated spreads for `PulSim` 3D FLL simulator (`GPL-3.0`), Qyzylorda FIRST Regional 2026 volunteering, Karmakshy/Baikonur open field access, and Celestial spotlight.
   - **Robot Anatomy (`Page 04`) & Subsystem Stories (`Pages 05–08`):** Follow `ref_02_yaku_robot_anatomy.jpg` (huge central cutout + curved arrows on Ice-Sky), `ref_05` (`P05` Saturated Cobalt Flagship Shooter), `ref_03` (`P06` Active Intake + vertical watermark), and `ref_06` (`P07–08` Pure White hollow outlined title & giant `BASE` edge watermark).
3. **Radical Honesty & Failures:**
   - Show V1 flaws, CAD audit defects caught (`37 → 0`), stiffness trade-offs (`6 → 4 mm` → V2.8 solid plates + doublers), and items **not yet hardware-verified** (`docs/v2.4-mounts-report.md`).
4. **Originality & Anti-Vibecode Firewall:**
   - Never copy Delta #34111's boxy dashboard layout, teal/red risograph palette, or `Δ = change` slogan. Pulsar's identity is **Cosmic Orbital Magazine** (`Montserrat` + `assets/design/space_orbit_bg.jpg` + YAKU-style CAD cover sketch & visual subsystem storytelling).
   - Harmonize all V2.1–V2.4 violet PETG subsystem cutouts (`export/manual/raw/step*.png`, `fig*.png`) to Pulsar Blue (`#1A5CE0`) with true alpha transparency so zero purple/blue clashes or white rectangular boxes appear!
5. **Mandatory Attribution & Claim Guards:**
   - Credit **`tsecon/fll_sim` (GPL-3.0)**, **Komurobo** 3D models, and **LDraw (CC BY 2.0)** for **`PulSim`** (`https://github.com/erasyltampysh01-blip/Fll-Simulator`, the team's official name for their FLL simulator — always call it **`PulSim`**, not "Inspire"!); include disclaimer: *"Unofficial tool — not affiliated with FIRST® or LEGO®."*
   - **Confirmed by user (09.12.2026):** Read **`portfolio/data.json`** for all verified team facts! Pulsar evolved from FLL team **`Bitly9`** (Central Asia Programming Mastery Award), is a **11-student rookie FTC team** (`11th–8th` grades) heading to **Aktobe Regional (`12 Dec 2026`)**, physically finished assembling **Pulsar V2.9** (`~11.2 kg` calculated CAD+BOM mass), volunteered across 4 roles at **Qyzylorda FIRST Regional (`08 Dec 2026`, `15` teams)**, mentored **`Orbita Seven` (Champion's Award)** and **`Bitly9` (Robot Design Award)**, hosted `3–4` visiting teams lacking fields, tested **`PulSim`** with `~6` teams at their booth, received early-season CAD/portfolio/coding preparation support from **`Celestial`** (give Celestial a separate spotlight card!), exchanged CAD/build methods with **`Shyraq`** & **`Atlantix`**, exchanged Inspire/Outreach insights with **`Tolebi Daryn`**, **`SkyLight`**, & **`StarFighter FTC`**, is mentored by **`Zhumabek Yelaman`** & **`Aitmaganbetova Almagul`**, and is sponsored by **`Kyzylorda BIL`** + **`AKTEL Alumni`**. All 9 logos live in **`assets/logos/`**.
6. **Clean Image Presentation:**
   - **NEVER** drop uncropped macOS Safari frames, Dock icons, YouTube sidebars, or baked-in Russian plot titles into the English portfolio PDF (see §4 preprocessing rules).
7. **Windows PowerShell 5.1 Environment:**
   - Avoid bash syntax (`&&`, `||`, `head`, `rm -rf`). Use `;`, `$LASTEXITCODE`, Python scripts, and PowerShell cmdlets.

---

## 2. Verified Team & Robot Facts (Single Source of Truth)

**Re-read source files if edited; do not trust outdated markdown docs.**

- **Team:** **Pulsar FTC #38924** · Bilim-Innovation Lyceum (**KTL**), **Kyzylorda, Kazakhstan** · Season: **FTC 2026–2027 BIOBUZZ™** · Current CAD Revision: **V2.9** (Dec 2026).

| Domain | Verified Current Value (V2.6–V2.9) | Source File |
| :--- | :--- | :--- |
| **Start Envelope (`R102`)** | **`451.8 × 443.6 × 420.5 mm`** (`≤ 457.2 mm` cube; hood max tip `421.2 mm` above floor) | `export/v2/check.json`, `design.json` |
| **Expanded Envelope (`R105`)** | Garden deployed `132°` (hw SRS limit): length `532.6 mm ≤ 610`, height `≤ 421.2 mm ≤ 736.5` | `docs/v2-full-build-report.md`, `check.json` |
| **Turret Sweep Radius** | **`183.0 mm`** (down from `192.5 mm` in V2.0; motor encoder `|X| = 171.8 mm`, down from `186.5 mm`) | `export/v2/check.json` |
| **Actuator Budget (`R503`)** | **`8` motors** (limit 8) + **`3` servos** (limit 8) | `docs/v2-bom.md`, `v2-full-build-report.md` |
| **Drivetrain** | goBILDA Strafer V5 (`3209-0001-0007`): 4× Yellow Jacket `19.2:1` (`312 RPM`), **4× `104 mm` Mecanum** (`3625-0001/0100-0104`). Calc. speed: `π × 0.104 × 312 ÷ 60 = 1.70 m/s` | `cad/tools/v2_design.py`, `MEMORY.md` |
| **Shooter (Turret)** | 2× `REV-41-1600` (`HD Hex REV-41-1291` + `3:1` UltraPlanetary `REV-41-1601`), face-mounted (`6× M3` on `Ø32`, no `REV-41-1621`); `90T → 60T` (`1.5:1` overdrive, `m=0.75`, `a=56.25 mm`); 2× `REV-41-1267` `Ø104.1 mm` flywheel; **calc. free speed `3,000 RPM`**, tip speed **`16.35 m/s`** | `cad/tools/v2_design.py`, `docs/v2.1-revision-report.md` |
| **Feeder (Zero Extra Motor)** | Driven from shooter motor via `90T → 60T idler → 60T`; 2× Gecko `Ø48` (`Z 228.1..294.1 mm`, overlaps `T6 ≤ Z235.1` & flywheel `Z253.6+`) | `export/v2/design.json`, `v2-full-build-report.md` |
| **Hood & Compression** | Ribbed PETG arc (`−2°..40°`), `1.5 mm` PC liner at `R114.05`, **`62.0 mm` gap** → **`9.0 mm` compression** on `Ø71 mm` POLLEN; launch **`50°` nom. → `68°`** (`+12°` coaxial `REV-41-3334` SRS) | `export/v2/design.json`, `v2.1-revision-report.md` |
| **Turret Bearing & Yaw** | **3-part PETG plain sliding ring** (`T01A`, `T01B`, `T03`, optional pencil graphite lube, **`Ø160 mm` clear bore**); `REV-41-1300` Core Hex (`72:1`, 125 RPM, `6× M3×10` countersunk face mount); `z30 → z112` (`m=2.0`, `12 mm` width, **`3.73:1`**, `a=142.25 mm`); involute overlap **`0.000 mm²`**, flank gap **`0.325 mm`**; range **`±135°`** (hard stops `Ø14` at `±135.6°`, `270°` rear cable tray); calc. `180°` = **`0.90 s`** | `docs/Pulsar_V2.6_Kit_BOM_Check.pdf`, `export/v2/check.json`, `v2.4-mounts-report.md` |
| **Intake & Transfer** | 1× `REV-41-1600` (`20:1` = 5:1+4:1); 6 rollers (`T1:7, T2:6, T3:3, T4:3, T5:3 rev., T6:2` + `2` feeder = **`26` cast 30A Gecko wheels**, `28` batch); 6 `#25` chain loops (`30+30+30+30+34+32 = 186 links`, exact `6.35 mm` pitch multiples → **0 tensioners**); `35°` ramp + `R90` bend; horizontal servo Gate (`REV-41-3334`, `0.70 mm` clearance) | `docs/v2-full-build-report.md`, `design.json` |
| **Garden Mechanism** | Folding U-frame + asymmetric triangular PETG wedge **`55 × 15 mm`** (`15 mm` steep + `40 mm` gentle slope, `2 × 154 mm` halves); `1× REV-41-3334` (`132°` hw limit, `6.4 mm` to channel, `5.8 mm` stowed gap to inner plates) | `MEMORY.md` §6, `export/v2/check.json` |
| **Frame & Plywood DFM** | **4 mm birch plywood** (single `1500×750 mm` CNC sheet via ArtCAM 2018 + `TEST_4mm.dxf` coupon); `20` plates vol = **`2,386.4 cm³`** → **`1.62 kg` birch (`0.68 g/cm³`) vs `6.44 kg` Al 6061 (`2.70 g/cm³`) = `−4.82 kg` saved (`−74.8%`)**. V2.8: solid outer sideplates (`outer_pockets = 0`) + glued 4 mm doubler strips `F4-01D` (`8,470 mm²`) | `export/v2/onshape_plywood_volumes.json`, `design.json`, `v2_outer_plates_v28.py` |
| **3D Printing (`Bambu A1`)** | PETG: **`36` STL / `55` parts / `~852 g`** · PLA: **`29` STL / `47` parts / `~287 g`** · Total: **`65` STL / `102` parts / `~1,139 g`** (`1.42 kg` w/ 25% margin) | `docs/Pulsar_V2.6_Print_List.pdf` |
| **V2.9 Colors** | Natural birch plywood (`#D9B078`) + **Pulsar Blue PETG (`#1A5CE0`)** | `cad/tools/v2_design.py` L36–37 |
| **Automated CAD Audits** | `v2_mount_audit.py`: **`37 → 0` defects** (`155` plywood holes) · `v2_check.py`: **`0` critical static penetrations** (`131` by-design) | `docs/v2.3-holefix-report.md`, `v2.4-mounts-report.md`, `check.json` |
| **Electronics & Inspection** | `Control Hub` + `Expansion Hub` (rear window `340×92.5 mm`, `34 mm` top cable gap); `REV-31-1302` battery low (`Z=30–53 mm`); `REV-31-1387` switch recessed `6 mm` (`27.5×10.6 mm` cutout); single dual-sided red/blue flip `ROBOT SIGN` (`VARSITY 38924`, `57 mm` white digits); `Logitech C270` tilted **`20°`** on turret | `docs/v2.1-revision-report.md`, `MEMORY.md` §6, `design.json` |
| **Assembly Manual** | `107`-page (V2.6.2) LEGO-style 1-page-per-joint manual (`85` steps, `320+` automated Onshape renders) built for former-FLL rookies | `MEMORY.md` §5, `docs/Pulsar_V2.6.2_Manual.pdf` |
| **Budget (`stemshop.kz`, 03.12.2026)** | Total value **`2,020,237 ₸`** · Owned COTS **`1,952,257 ₸` (`96.6%`)** · **Incremental build cost: `67,980 ₸` (`3.4%`)** · **0 extra COTS purchases!** | `docs/Pulsar_V2.6_Smeta.pdf`, `Kit_BOM_Check.pdf` |
| **Firmware (`firmware/`)** | 3 Java test OpModes: `ShooterTest.java`, `TurretTest.java`, `ServoTest.java` (bench tests; full AUTO/vision is *in progress / planned*) | `firmware/*.java` |
| **Outreach: *Inspire* Sim** | Browser 3D FLL **BIOGLOW** simulator (`ru/kk/en`, `GPL-3.0`): React 18 + TS + Three.js/R3F + **Rapier3D WASM (60 Hz)** + **Pyodide Python SPIKE Prime API** in sandboxed Worker + Monaco + Supabase. Built for **Karmakshy** & **Baikonur** teams lacking expensive FLL fields (who previously traveled to our school 4–5 days before regionals). Demoed live at **Qyzylorda FIRST Regional 2026**, then opened free to public. | `tz.md`, user brief, `assets/outreach/qyzylorda_regional_03..04.jpg` |
| **Outreach: Calls & Event** | Volunteered at **Qyzylorda FIRST Regional 2026 (FIRST CANOPY)**. Online exchange calls via Google Meet with **Celestial**, **Shyraq**, **Atlantix**, **SkyLight**, etc. | User brief, `assets/outreach/` |

### ⚠️ Stale Repo Numbers — DO NOT COPY!
Older files still contain pre-V2.6/V2.9 figures. Never mix them into current V2.9 specs (use them *only* as historical `BEFORE` rows):
- ❌ `96 mm` mecanum wheels (in old CAD doc) → **Actual is `104 mm`** (`WHEEL_R = 52.0`).
- ❌ `6 mm` structural plywood (V2.0) → **Actual is `4 mm` plywood** (V2.2+) + glued `4 mm` `F4-01D` doublers (V2.8).
- ❌ `90 steel balls Ø6 mm` turret bearing (V2.1–V2.4) → **Actual is 3-part PETG plain sliding ring** `T01A/T01B/T03` (V2.6+).
- ❌ `violet PETG / dark graphite` (V2.1–V2.4) → **Actual V2.9 CAD is natural birch + Pulsar Blue `#1A5CE0` PETG**.
- ❌ `4 separate sign plates` (V2.1) → **Updated to single dual-sided red/blue flip plate** (`VARSITY 38924`).
- ⚠️ `firmware/ShooterTest.java` has placeholder `EXTRA_RATIO = 1.0` (actual motor-turns/flywheel-turn = `60/90 = 0.667`) and `firmware/TurretTest.java` has `GEAR_RATIO = 3.5` (actual `112/30 = 3.733`). Mention this transparently as a calibration check on Page 10 (do not fabricate bench firmware changes unless updating code explicitly!).

---

## 3. Repository Visual Asset Map (All Paths Verified)

### Outreach & Event Photos (`assets/outreach/` — staged for PDF embedding)
| File | Dimensions | Content | Target Page |
| :--- | :---: | :--- | :---: |
| `assets/outreach/qyzylorda_regional_01_champions_stage.jpg` | 2400×1350 | Stage ceremony at Qyzylorda FIRST Regional 2026 (`Orbita Seven` Champion's Award banner + Pulsar volunteers) | p. 13 |
| `assets/outreach/qyzylorda_regional_02_volunteers_stage.jpg` | 2400×1350 | 4 Pulsar volunteers on stage (referee, red USTEM vest, event staff) | p. 13 (or p. 02 if confirmed) |
| `assets/outreach/qyzylorda_regional_03_fll_sim_demo_crowd.jpg` | 1350×2400 | Overhead atrium shot: presenting *Inspire* FLL sim on large MAXON screen to ~15–20 students | p. 12 |
| `assets/outreach/qyzylorda_regional_04_fll_sim_screen_closeup.jpg` | 1350×2400 | Close-up of MAXON touchscreen running *Inspire* BIOGLOW 3D mat (`M01–M08`, `40/195`, `2:30`, code editor, telemetry HUD) | p. 12 |
| `assets/outreach/meet_call_01_team_exchange.jpg` | 1024×665 | Google Meet call (`20:19`, 5 tiles; crop browser bar & controls) | p. 14 |
| `assets/outreach/meet_call_02_champions_banner.jpg` | 1024×665 | Google Meet (`28 Jan 17:31`, vertical tile w/ red Champion's banner + PiP; **compose tight inset!**) | p. 14 |
| `assets/outreach/meet_call_03_biobuzz_ri3d_analysis.jpg` | 1024×665 | Google Meet (`17:10`, screen-sharing `FTC 2026-27 BIOBUZZ Ri3D`; **crop out YT music sidebar!**) | p. 14 |
| `assets/outreach/meet_call_04_skylight.jpg` | 1024×665 | Google Meet (`28 Jan 19:22`, confirmed **SkyLight** + team; crop Safari/Dock!) | p. 14 |
| `assets/outreach/meet_call_05_laptop_prototype.jpg` | 768×1024 | Over-the-shoulder photo of students watching Meet call (`MADE IN KTL` sticker, blue cube-frame prototype) | p. 14 |

### Robot CAD, DFM & Subsystem Renders
- **Hero V2.9 (Natural Birch + Pulsar Blue PETG):**
  - `export/v29/robot_front.png` (pp. 00, 01, 04)
  - `export/v29/robot_back.png` (pp. 04, 15)
- **Earlier Revisions (Before → After Evolution):**
  - `export/render/robot_iso.png` — **V1** fixed box (`BEFORE · V1`, crop top Russian title bar!) (p. 04)
  - `docs/v2.1-iso-front.png`, `docs/v2.1-iso-rear.png`, `docs/v2.1-top.png`, `docs/v2.1-rear.png` — **V2.1** graphite/violet truss (p. 04)
  - `export/v27/robot_iso_front.png`, `export/v28/iso.png` — intermediate V2.7/V2.8 checks
- **Cross-Sections, Subsystems & Isolated Transparent Cutaways:**
  - `docs/v2.1-section-x0.png` (longitudinal section `X=0` w/ POLLEN balls — note left text edge slightly clipped, overlay clean SVG labels!) (p. 06)
  - `docs/v2.1-section-onshape-iso.png` (3D isometric half-section showing ball path) (p. 06)
  - `docs/camera_cam_iso.png` (Logitech C270 on turret + rear REV hubs) (p. 10)
  - `docs/Gecko_wheel_result.png` & `docs/Gecko_mould_how_it_stands.png` (crop out baked Russian captions!) (p. 08)
  - `export/garden_wedge/garden_wedge_preview.png` (asymmetric `55×15 mm` wedge folded vs `132°`) (p. 08)
  - `export/signs_flip/signs_varsity_preview.png` (dual-sided `VARSITY 38924` red/blue plates) (pp. 00/04)
  - `docs/manual-preview/01-cover.png`, `18-step14-turret.png`, `23-step20-shooter.png` (pp. 02, 05, 06)
  - **106 transparent isolated PNGs:** `export/manual/raw/` (`fig1a.png..fig21a.png`, `step01.png..step22.png`, `cam_*.png`, `kit_*.png`)
  - **321 LEGO module PNGs:** `export/lego/raw/` (`mod_A.png..mod_R.png`, `s01_a.png..`)
- **Manufacturing / CAM / 3D Print Plates:**
  - `Фанера FTC/ArtCAM_2018/ALL_PLYWOOD_MAP.png` (full `1500×750` CNC sheet + test coupon) (p. 07)
  - `Фанера FTC/Боковины_V2.8_ЧПУ/preview.png` & `preview_nakladka.png` (V2.8 solid sides + doubler) (p. 07)
  - `3D печать FTC/Обзор PETG.png` & `Обзор PLA.png` (print bed overviews) (pp. 05, 07)

---

## 4. Proven PDF Build Pipeline (HTML/CSS/SVG → Headless Chrome)

Keep all generator source files cleanly inside **`portfolio/`** (do not pollute repo root; only final **`portfolio_38924.pdf`** goes at root):

```text
portfolio/
  data.json            # Single JSON holding ALL metrics, tables, team inputs, and [TODO] flags
  preprocess_images.py # Crops Meet screenshots, trims CAD whitespace, compresses JPEG/PNG -> cropped/
  build_portfolio.py   # Validates math (matrices, budget sums), renders index.html, compiles PDF, runs QA
  styles.css           # Design tokens & A4 paged-media CSS from design.md
  index.html           # Generated 16-section A4 HTML (<section class="page page-00"> .. page-15)
  fonts/               # Local Montserrat (400, 500, 600, 700, 800, 900, 600Italic) .ttf/.woff2 for offline embedding
  cropped/             # Pre-processed images referenced by index.html
  preview/             # QA PNG renders (page_00.png .. page_15.png) produced by PyMuPDF
```

### Installed Local Toolchain (Confirmed Available)
- **Chrome:** `C:\Program Files\Google\Chrome\Application\chrome.exe`
- **Python 3.14:** `fitz` (PyMuPDF), `PIL` (Pillow), `pillow_heif`, `pypdf`, `matplotlib`, `reportlab`
- **Node/npm:** `C:\Program Files\nodejs\node.exe`

### Exact Headless Chrome Compilation Command (Same Pattern as `cad/tools/v2_manual_build.py`)
```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" `
  --headless=new `
  --disable-gpu `
  --no-pdf-header-footer `
  --allow-file-access-from-files `
  --print-to-pdf="c:\Users\Batyrzhan\Documents\projects\ftc\portfolio_38924.pdf" `
  "file:///c:/Users/Batyrzhan/Documents/projects/ftc/portfolio/index.html"
```

### Font & Design Asset Note
Download **`Montserrat`** (`400, 500, 600, 700, 800, 900`) with full Latin + Cyrillic + Kazakh glyph subsets into `portfolio/fonts/` and reference via local `@font-face`. Staged cover & background assets are already ready in **`assets/design/`**:
- `assets/design/space_orbit_bg.jpg` (full-bleed cosmic interior backdrop)
- `assets/design/yaku_stipple_bg_a4.png` (seamless stipple cover paper)
- `assets/design/pulsar_yaku_cutout_top.png`, `pulsar_yaku_cutout_iso.png`, `pulsar_yaku_sketch_side.png` (YAKU-style wireframe CAD sketches)
- `assets/design/refs/ref_01..08*.jpg` (8 YAKU spread & typography visual plates — inspect ALL via `Read`!)
- Full asset & QA pipeline in `.claude/skills/ftc-portfolio-design/references/visual-qa-and-pipeline.md` (including facing-spread contact sheets `portfolio/preview/spread_00_01.jpg .. spread_14_15.jpg`)

---

## 5. Mandatory Automated & Visual Verification Gate

After EVERY build of `portfolio_38924.pdf`, run a Python `PyMuPDF` audit script and visually inspect the rendered PNGs:

1. **Structural Checks (Automated):**
   - Exact page count: **`len(doc) == 16`** (`00` cover + `01–15` content).
   - Every page rect is A4 portrait (`~595.3 × 841.9 pt`, tolerance `±1 pt`).
   - File size **`≤ 30 MB`** (hard limit `35 MB`).
   - Fonts embedded check via `page.get_fonts()`.
   - Full-text regex scan: zero profanity, zero `"lorem"`, zero `"undefined"`/`"None"`/`"NaN"`; count and list every remaining `[TODO:` / `[MEASURE:` placeholder.
   - Arithmetic assertions inside `build_portfolio.py`: every Decision Matrix weighted total equals the sum of `score × weight`; budget lines sum to `1,952,257 + 67,980 = 2,020,237 ₸`.
2. **Visual Checks (Inspect `portfolio/preview/page_00.png .. page_15.png`):**
   - Render all 16 pages at `~130–150 DPI` (`fitz.Matrix(1.8, 1.8)`) and open every single page (or 2×2 sheets + problem zooms).
   - Verify: zero text clipping/overflow, zero overlaps with header/footer/right rail, zero broken images, zero uncropped browser chrome, zero aspect-ratio stretching, crisp SVG arrows pointing to the **right** mechanical features, WCAG AA contrast (`≥ 4.5:1`), balanced whitespace.
   - If ANY page overflows or pushes a 17th blank page, fix CSS spacing/sizing, rebuild, and re-verify until all 16 pages pass cleanly.
