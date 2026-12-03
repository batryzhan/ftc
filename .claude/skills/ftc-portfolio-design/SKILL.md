---
name: ftc-portfolio-design
description: Figma-Master-Expert editorial graphic design system for Team Pulsar FTC #38924's Engineering Portfolio (portfolio_38924.pdf), calibrated for Claude Opus. Combines YAKU #19162's Worlds-level editorial architecture (50/50 asymmetric color splits, flat color-blocking, oversized Montserrat display & hollow outlined headers, 10–11pt readable typography, vertical edge watermarks, bespoke SVG infographics, continuous 3-page TELEOP/AUTONOMOUS wave) with Pulsar's original Cosmic Electric Cobalt identity — eliminating cookie-cutter rounded glass cards and developer-dashboard clutter.
---

# FTC Worlds Editorial Design Skill V3 (`Pulsar #38924 × Figma Master System`)

> **Design Mission:** Transform Pulsar #38924's Engineering Portfolio from a repetitive "space backdrop + rounded white card on every page" layout into a **true art-directed Worlds editorial book** at the graphic caliber of **YAKU #19162** — while keeping **100% original Pulsar Cosmic Electric Cobalt visual identity** (never YAKU's magenta, never copied claims) and **100% verified team data** from `portfolio/data.json`.

---

## 0. Mandatory Visual Calibration (Read First — Never Skip)

Before editing ANY CSS, SVG, or HTML generation script, **`Read` all 8 lightweight visual reference plates** in `assets/design/refs/` (`~130–230 KB` each):

1. `assets/design/refs/ref_01_yaku_cover_sketch.jpg` — Stippled tactile paper + giant stacked cover wordmark + sharp bleeding black CAD wireframe.
2. `assets/design/refs/ref_02_yaku_robot_anatomy.jpg` — Soft pastel full-bleed canvas + oversized central robot cutout + 6 floating white-framed subsystem satellites + smooth curved Bézier arrows.
3. `assets/design/refs/ref_03_yaku_subsystem_story.jpg` — Tinted atmospheric page + 3 stacked transparent CAD cutouts left + `Initial solution → Problem → Solution → Polishing up → What's so special?` narrative right + bold inline accent highlights.
4. `assets/design/refs/ref_04_yaku_split_p01_p02.jpg` — Facing 50/50 split spread (`TEAM GOALS` White|Brand ↔ `WORK PROCESSES` Brand|White) with seam-spanning titles, duotone photo texture, subteam network graph, and overlapping cycle ring.
5. `assets/design/refs/ref_05_yaku_timeline_outtake_p03_p05.jpg` — Full-bleed saturated gradient spreads (`A LONG JOURNEY` timeline spine ↔ `UNCOMPROMISING OUTTAKE` flagship white-on-cobalt storytelling).
6. `assets/design/refs/ref_06_yaku_white_editorial_p07_p08.jpg` — Pure white editorial spreads (`THE 6TH STAGE` hollow outlined display title + `1/10 → 1/100 → 1/200` proof ↔ `BASE` vertical edge watermark + panoramic strip + display math).
7. `assets/design/refs/ref_07_yaku_teleop_auto_p09_p11.jpg` — Continuous 3-page horizontal split wave (`TELEOP` ice-tint top / `AUTONOMOUS` pure-white bottom) with giant split section banners and crisp `WITHOUT vs WITH` vector physics diagrams.
8. `assets/design/refs/ref_08_yaku_outreach_charts_p12_p17.jpg` — Finale system (`Mentors + Nightingale Budget Rose Chart` ↔ `Solid Horizontal Outreach Banners` ↔ `2-Circle Sunburst Outreach Donut` ↔ `Notable Mentions`).

> [!CAUTION]
> **NEVER call `Read` on raw multi-megabyte PDFs** (e.g., `portfolioo_250513_145110.pdf` at `36.5 MB`). Always inspect the staged JPEG sheets `ref_01..ref_08` above!

---

## 1. The 7 Figma Master Editorial Laws (Anti-SaaS & Anti-Cookie-Cutter Firewall)

Why typical HTML/AI portfolios fail a design director's eye — and what V3 enforces instead:

1. **ZERO Cookie-Cutter Shells (Spread-Level Choreography):**
   - **BANNED:** Putting the same dark top banner + white rounded `.glass-sheet` box on pages 01–15. When every spread looks like the same template container, judges stop feeling momentum.
   - **REQUIRED:** Design in **facing 2-page spreads** (`00 | 01`, `02–03`, `04–05`, `06–07`, `08–09`, `10–11`, `12–13`, `14–15`) where adjacent pages create deliberate chromatic polarity (`50/50 White|Cobalt ↔ Cobalt|White`, `Saturated Cobalt ↔ Soft Ice-Sky`, `Soft Ice-Sky ↔ Pure White`, `Continuous Split Wave`).

2. **Flat Editorial Color Blocking (Zero Bootstrap/Tailwind Dashboard Cards):**
   - **BANNED:** Rounded SaaS KPI tiles (`border-radius: 10pt`, multi-layered `box-shadow`s, `border-left: 3px solid` alert stripes), `[SPEC]` / `[CALC]` / `[TARGET]` monospace pills, yellow `[TODO]` chips, source-code header strips, and rotated margin debug text.
   - **REQUIRED:** Clean flat color fields, sharp architectural corners (`0–3pt` max radius), hairline dividers (`0.75–1pt`) or generous open whitespace, and borderless transparent CAD cutouts floating directly on tinted, white, or saturated cobalt canvases.

3. **YAKU-Calibrated Typographic Scale & Readability Floor:**
   - **100% `Montserrat`** (`400, 500, 600, 700, 800, 900` + `600Italic`) bundled in `portfolio/fonts/` — supports Latin, Cyrillic, and Kazakh (`Ә, Ғ, Қ, Ң, Ө, Ұ, Ү, Һ, І`). Zero `IBM Plex Sans`, `JetBrains Mono`, or `Caveat`.
   - **Hard Body Font Floor (`≥ 9.5 pt`, target `10.0–10.5 pt`, line-height `1.36`):** Never shrink body text to `7–8.5 pt` just to cram more paragraphs onto a page. **Cut prose until it breathes at `10 pt`!**
   - **Monumental Scale Contrast:** Cover wordmark `88–96 pt` (`~185 pt` visual dominance stacked), Interior display titles `34–42 pt` (using solid white, split two-tone across seam, or **hollow outlined `-webkit-text-stroke: 1.6pt`** on white pages), edge watermarks `95–115 pt`, mirrored outer-corner page numbers `48–56 pt` paired with Pulsar's star emblem (`assets/logos/pulsar_logo.png` / `pulsar_logo_blue.png`).

4. **Inline Electric-Cobalt Accent Scanning (`5-Second Judge Rule`):**
   - Inside dark-ink (`#0D152E`) body paragraphs on white or ice-sky pages, highlight key mechanisms, cause-and-effect verbs, and verified numbers with `<strong class="accent">` (`Montserrat 700`, `#1456FF`).
   - On saturated cobalt pages (`#1250E6`), highlight key insights in crisp high-contrast `#FFFFFF` (`Montserrat 800`) or warm electric ice (`#BAE0FF` / `#FFE566` strictly for subtle subhead variation only when contrast ≥ 4.5:1) with regular body in clean white (`rgba(255,255,255,0.92)`).

5. **25–35% Breathing Space & Strict Word Budgets:**
   - Maximum **`140–210` words** of prose per interior page (excluding labels/math). White/tinted negative space is an active design element, not wasted room.
   - Give oversized transparent 3D CAD cutouts (`export/v29/robot_front.png`, color-harmonized `export/manual/raw/step*.png`) physical prominence (`180–340 pt` wide) without boxing them inside rectangular frames.

6. **100% Original Pulsar Cosmic Electric Cobalt Identity:**
   - **Never copy YAKU's magenta/pink (`#FF1F8F`)**, YAKU's star glyph, or YAKU's claims.
   - Pulsar translates that same structural precision into:
     - **Cobalt Saturated:** `linear-gradient(155deg, #0D3CC9 0%, #1559FF 52%, #2B84FF 100%)`
     - **Cobalt Duotone Photo Wash:** Subtle monochrome-cobalt treatment of `space_orbit_bg.jpg` or workshop photography (`#08258A` shadows → `#2574FF` highlights) used *selectively* on Pages 01, 02, 03, 05, 13!
     - **Soft Ice-Sky Pastel:** `#EBF3FF` / `#DFECFF` (used on Anatomy, Active Intake, and the `TELEOP` upper wave)
     - **Pure Editorial White:** `#FFFFFF` (used on Clean Technical Proof, `BASE`, and `AUTONOMOUS` lower wave)
     - **Tactile Stipple Paper:** `assets/design/yaku_stipple_bg_a4.png` (Page 00 Cover)

7. **Bespoke SVG Infographics Over Spreadsheets:**
   - Replace generic stat boxes and spreadsheet tables with custom vector diagrams: Subteam Interconnection Network (`P01`), Endless Cycle Ring (`P02`), Vertical Evolution Timeline (`P03`), Curved-Arrow Radial Anatomy (`P04`), Panoramic Frame Strip (`P08`), `WITHOUT vs WITH` Control Diagrams (`P09–P11`), Nightingale Budget Rose Chart (`P12`), and Two-Circle Sunburst Outreach Donut (`P14`).

---

## 2. Complete 16-Page Facing-Spread Rhythm (`Page 00` – `Page 15`)

> **FTC Limit Rule:** Keep total PDF pages at **exactly `16` (`Cover + 15 content pages`)** per FTC judging rules. All spreads below balance 16 pages cleanly (`00` cover standalone + `01..15` numbered pages). *(For physical pit printing only, an optional `--print-edition` flag can add inside/back decorative duotone + stipple covers if needed, never for official submission.)*

| Page | Display Title | Background Mode & Split Polarity | YAKU Structural Reference | Core Pulsar Content (`portfolio/data.json`) |
| :---: | :--- | :--- | :--- | :--- |
| **00** | `PUL / SAR` | Tactile Stipple Paper (`#F5F6F8`) | `ref_01` (Cover Sketch) | Giant cosmic-blue `PUL/SAR 38924` + bleeding black CAD wireframe (`pulsar_yaku_cutout_top.png`) + BIL/Pulsar logos |
| **01** | `TEAM GOALS` *(seam split)* | **50/50 Split:** Left White / Right Cobalt Duotone | `ref_04` left (YAKU p.1) | FLL `Bitly9` Champions → FTC #38924 goals, 11-member 4-grade succession + Subteam Network Graph + Bitly9 award photo |
| **02** | `WORK PROCESSES` *(seam split)* | **Inverse 50/50:** Left Cobalt Duotone / Right White | `ref_04` right (YAKU p.2) | Endless Cycle ring, `Code-as-CAD (v2_design.py)`, `107-p.` LEGO manual + modular Java/FSM/GitHub + Judge Award Index |
| **03** | `A LONG JOURNEY` | **Full-Bleed Saturated Cobalt** *(textured)* | `ref_05` left (YAKU p.3) | Vertical evolution spine `V1 → V2.1 → V2.4 → V2.6 → V2.9` + transparent CAD + `Strengths/Weaknesses/Lesson` + BIOBUZZ `20-pt HIVE` |
| **04** | `GETTING TO KNOW PULSAR` | **Soft Ice-Sky Pastel** (`#EBF3FF`) | `ref_02` (YAKU p.4) | Massive center V2.9 robot cutout (no card!) + 6 white-framed satellites + curved Bézier arrows + `451.8×443.6×420.5 mm · ~11.2 kg · 8M/3S` |
| **05** | `UNCOMPROMISING SHOOTER` | **Full-Bleed Saturated Cobalt** *(gradient)* | `ref_05` right (YAKU p.5) | Face-mount `HD Hex 3:1` (`192.5 → 183.0 mm`), `3,000 RPM / 16.35 m/s`, parasitic feeder, `50°–68°` hood, `9.0 mm` compression |
| **06** | `ACTIVE INTAKE` *(white echo)* | **Ice-Sky Tint + Vertical `INTAKE` Left Watermark Strip** | `ref_03` (YAKU p.6) | 3 transparent cutouts left + `Initial → Problem → Solution → Polishing up → Special`: 26 cast 30A Gecko wheels, 9-part mould, `55×15 mm` `132°` wedge |
| **07** | `TURRET & VERIFICATION` *(hollow outlined)* | **Pure White** (`#FFFFFF`, subtle right tint accent band) | `ref_06` left (YAKU p.7) | Outlined title + proof progression: 6 chain loops (`186` links, 0 tensioners), `3-part PETG` ring (`Ø160 mm`, `3.73:1`, `0.000 mm²` overlap), `37 → 0` holes, `0` SDF hits |
| **08** | `BASE & KIT DFM` *(solid + vertical `BASE`)* | **Pure White** (`#FFFFFF`) + Giant Edge `BASE` | `ref_06` right (YAKU p.8) | Top panoramic frame strip + `4 mm` birch (`1.68 kg` vs `6.68 kg` Al = `−5.00 kg`), V2.8 `F4-01D` doubler (`+60 g` → `8×` stiffness), display math, `1500×750` CNC map, `102` parts |
| **09** | `TELEOP` / `AUTONOMOUS` | **Horizontal Split Wave:** Top Ice-Sky / Bottom Pure White | `ref_07` left (YAKU p.9) | Top: Field-centric Mecanum (`BHI260AP`) + `WITHOUT vs WITH` heading-lock + slew limiter. Bottom: Turret-enabled straight splines + `LEAD / SUPPORT / SOLO` field SVG |
| **10** | `TELEOP` / `AUTONOMOUS` | **Horizontal Split Wave (cont.):** Angled Ice-Sky / Pure White | `ref_07` mid (YAKU p.10) | Top: Shooter `kV + PIDF` + `FLOAT` + `|ΔRPM| > 300` guard (`WITHOUT vs WITH kV` curve). Bottom: `20°` turret C270 `VisionPortal` AprilTag + `Distance → (RPM, Hood)` |
| **11** | `TELEOP` / `AUTONOMOUS` | **Horizontal Split Wave (end):** Soft Taper Ice-Sky / Pure White | `ref_07` right (YAKU p.11) | Top: Non-blocking FSM flow + `0.33°/tick` dual-stop guard (`±135°`/`±135.6°`) + 2-gamepad split. Bottom: Bench OpModes (`0.667` / `3.733` calibration) & stall safety |
| **12** | `MENTORS, SPONSORS & BUDGET` | **Pure White** (`#FFFFFF`) | `ref_08` P12 (YAKU p.12) | BIL mentors (`Zhumabek Yelaman`, `Aitmaganbetova Almagul`), `BIL` + `AKTEL Alumni` + **Nightingale Budget Rose Chart** (`1,952,257 ₸` COTS vs `67,980 ₸` outlay = `3.4%`) |
| **13** | `PULSIM 3D FLL SIMULATOR` | **Pure White + Alternating Solid Cobalt Banners** | `ref_08` P13 (YAKU p.13) | Alternating cobalt header-prose strips + MAXON booth touchscreen photos (`~6` teams tested), `60 Hz Rapier3D WASM` + `Pyodide SPIKE Python` (`kk/ru/en`), QR + `GPL-3.0` credits |
| **14** | `SUPPORTING THE LOCAL FIRST` | **Soft Atmospheric Ice-White** (`#F5F9FF`) | `ref_08` P14 (YAKU p.14) | Qyzylorda Regional (`08.12.2026`, `15` teams, 4 volunteer roles) photos + **2-Circle Sunburst Outreach Donut** (`Mentored` vs `Connected & Reached`) |
| **15** | `COMMUNITY & LEGACY` | **Editorial Soft-Tint Grid** (`#F6F9FF` + white tiles) | `ref_08` P15 (YAKU p.15) | Separate **`Celestial`** Preparation Spotlight + partner logos (`Shyraq`, `Atlantix`, `Tolebi Daryn`, `SkyLight`, `StarFighter FTC`) + cropped Meet calls + `9/11` continuity + `robot_back.png` + QRs |

---

## 3. Progressive Disclosure Playbooks (Read as Needed per Phase)

Load the targeted playbook inside `.claude/skills/ftc-portfolio-design/references/` when entering each stage of work:

1. **Setting up CSS, typography, colors, margins & footers → Read [`references/figma-tokens-and-grid.md`](references/figma-tokens-and-grid.md)**
   - Exact CSS custom properties, `@font-face` `Montserrat` setup, A4 grid, 5 surface classes, hollow/seam-split headings, mirrored even/odd corner page numbers.
2. **Drafting HTML & wiring verified images/data per page → Read [`references/yaku-page-blueprints.md`](references/yaku-page-blueprints.md)**
   - Exact layout zones, word-count limits, CSS grid ratios, verified asset paths (`export/`, `assets/`, `docs/`), and verified facts for all 16 pages (`00–15`).
3. **Building signature YAKU-grade infographics & equations → Read [`references/svg-infographics-kit.md`](references/svg-infographics-kit.md)**
   - Production SVG specs & math geometry for Network Graph, Endless Cycle Ring, Anatomy Bézier Arrows, `WITHOUT vs WITH` diagrams, Nightingale Rose Budget Chart, and 2-Circle Sunburst Outreach Donut.
4. **Preprocessing images, compiling via Chrome & inspecting spreads → Read [`references/visual-qa-and-pipeline.md`](references/visual-qa-and-pipeline.md)**
   - True-alpha white removal, `violet_to_pulsar_blue()`, cobalt duotone photo shader, exact crops for Meet/Gecko/V1 renders, PyMuPDF font-floor & integrity checks, and **facing-spread visual critique loop**.

---

## 4. Non-Negotiable Ground Rules & Pre-Flight Checklist

- **Zero Hallucination:** Every metric comes strictly from `portfolio/data.json` and the current V2.9 CAD/BOM files listed in `CLAUDE.md` §2. Never copy stale repo values (`96 mm` wheels, `6 mm` frame, `90` steel balls, `violet` PETG, "Inspire" simulator name — always **`PulSim`**!).
- **Strict Visual Gate:** After compiling `portfolio_38924.pdf` via Headless Chrome, run the PyMuPDF verifier (`16` pages A4, `Montserrat` embedded, **zero body text `< 9.0 pt`**, `≤ 30 MB`, zero `TODO`/`SPEC`/`CALC`/`NaN`) AND visually inspect **all 8 open 2-page spreads** (`spread_00_01.jpg`..`spread_14_15.jpg`) via `Read`. Fix any overflow, seam misalignment, low contrast, purple tint, white box around CAD cutouts, or repetitive boxiness until every spread passes Figma-Director review.
