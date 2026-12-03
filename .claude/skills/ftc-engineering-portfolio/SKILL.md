---
name: ftc-engineering-portfolio
description: How to write and lay out the FTC Engineering Portfolio for team Pulsar (BIOBUZZ 2026-27, V2 turret robot) so it wins judging - page structure, what each section (overview, strategy, design, tech specs, control, outreach, finance) must contain, what to avoid, evidence rules and a pre-submission checklist. Use whenever drafting, restructuring, reviewing or designing portfolio pages.
---

# FTC Engineering Portfolio Skill (Pulsar)

Derived from three reference portfolios:
- **Delta #34111** (Aktobe, 2026-27, 15 pp) - the model for *structure, evidence and honesty*.
- **YAKU #19162** (Almaty, Worlds-level, 15 pp) - good *story of iteration*, weak *layout and proof*.
- **Rebel Robotics #18139** (USA, Worlds 2025, 15 pp) - good *infographic layout and subsystem pages*, too much *marketing language*.

Goal of the document: a judge reads it in 5-10 minutes, then walks to the pit and checks it. Every page must let them say "this team understands *why* the robot is the way it is". The portfolio is **proof**, not decoration.

---

## 0. Ground rules (read first)

1. **One page = one claim.** The headline states the result with a number (Delta: "Δ speed: 1.70 → 2.72 m/s (+60%) with our own plywood frame"). If the headline has no verb and no number, rewrite it.
2. **Before → after, always.** Every subsystem shows what was wrong (real match, real date), what we changed, and the measured effect.
3. **Never invent a number.** Use only data in the repo (`docs/`, BOM, CAD exports, test logs). Anything not yet measured is written `[MEASURE: what, how, n trials]` and either gets measured or is listed as *planned*. A judge who catches one made-up figure stops trusting the whole book.
4. **Every number is reproducible in one line** (formula + units + inputs). Delta: `1750 ticks/s ÷ 28 ticks/rev × 60 = 3750 RPM`, `π × 0.104 m × 500 ÷ 60 = 2.72 m/s`, `(68÷10)×(40÷70) = 3.89`. Say *calculated* vs *measured* (2.72 calc, 2.68 measured).
5. **Show failures.** Failed matches, jams, wrong gear module, backlash - they are the strongest "Think/Control" evidence. Rebel and YAKU show failed iterations; a book with only successes reads as untrue.
6. **Credit everything borrowed** (open-source designs, mentors, libraries). Delta credits the SWB Pushback design and still earns points for adapting it.
7. **Originality.** Delta also prints its own turret bearing and uses plywood plates. Do **not** copy their claims or wording. Our story is our own: Pulsar V2 turret, kit-only constraint, laser-cut plywood, custom Gecko 30A silicone wheels, printed slewing ring. Use *our* measurements.
8. **Length:** ~15 A4 pages + cover (all three references). Verify the page limit in the current FTC Judging Manual before layout is frozen.

---

## 1. Recommended page structure (15 pages)

| # | Page | Awards served | Source pattern |
|---|---|---|---|
| 0 | Cover | - | team #, name, season, event, one-line idea/motto |
| 1 | **Season at a glance** (overview) | all | Delta p1 |
| 2 | Team, roles, succession, sustainability | Sustain / Motivate | Delta p2, Rebel p2-3 |
| 3 | Game analysis → strategy → design priorities | Think | Delta p3 |
| 4 | **The robot** (system table, size/mass, V1→V2) | Design | Delta p4 |
| 5-6 | **Flagship mechanism**: choice (matrix) + calculation + test | Innovate / Think | Delta p5-6 |
| 7 | Drivetrain & frame (numbers, DFM) | Design | Delta p7, Rebel p11 |
| 8 | Intake / transfer | Design / Innovate | YAKU p6-8 |
| 9 | Iterations & failures table | Think | Delta p8 |
| 10 | Software & control components table | Control | Delta p9 |
| 11 | Autonomous (routines, points, risks) | Control | Delta p10, Rebel p14 |
| 12 | TeleOp / driver ergonomics | Control | Rebel p15 |
| 13 | Outreach & reach (with numbers) | Reach / Motivate | Delta p11-12 |
| 14 | Connect (professionals → what changed) + learning plan | Connect | Delta p13 |
| 15 | Finance, season plan, promised vs delivered | Sustain | Delta p14-15 |

Add an **award index on page 1** ("Where to find each award: Design 4, 7 · Innovate 5-6 · Control 9-10 ..."). Judges use it to find evidence for their rubric in seconds.

---

## 2. Section guidance

### 2.1 Overview (Season at a glance - page 1)
**Must have**
- Who we are in ≤ 3 lines (team #, school/city, founded, season number).
- Two flagships: one *engineering* (the turret), one *outreach*. State each in one sentence.
- **4-6 headline metrics as big numbers with before → after** (burst time, speed, mass, centre of mass, width, success rate). These repeat on the last page.
- Award → page map.
- Version/date stamp (`v2 · date`).

**Avoid**
- Superlatives instead of numbers ("our sleekest, smartest, most powerful robot ever" - Rebel). Say what is measurably better.
- Long team history. One story line (what failed first, what we rebuilt) is enough.

### 2.2 Game analysis & strategy (Think)
**Must have**
- Table: action → points → *what it demands from the robot*. Then **"how the numbers shaped the robot"**: which score is biggest and repeatable, which rule caps us (e.g. element-possession limit), what ranking-point thresholds mean.
- Quantified constraints: opening size vs element size (clearance), start-cube limit, cycle-time target, AUTO target.
- **Design priorities, ranked 1-4**, each tied to a scoring reason.

**Avoid**
- Restating the manual. Only rules that *changed a design decision*.
- Verify every rule/scoring value against the current Competition Manual before printing (our `CLAUDE.md` summary may lag the official text; e.g. both POLLEN and NECTAR appear as scoring elements in the Delta portfolio).

### 2.3 Design (robot overview, subsystems)
**Robot-level page**
- Numbered render with callouts 1-7 + table: `# · system · what it is` using concrete parts, ratios and RPM (e.g. "Undershooter, 2 × REV HD Hex on 72 mm flywheel, 3750 RPM").
- Four stat tiles: dimensions at start vs limit, **weighed** mass, capacity, build/replace time.
- **V1 → V2 table** (width, height, CoM, wheel base, mass).
- One paragraph on maintainability (what breaks, how fast we replace it).

**Subsystem page template (use for turret, shooter, intake, chassis)**
1. **Problem** - what failed, at which event/date, with a number.
2. **Constraints** - size, count, parts we own (our kit-only rule).
3. **Options table** - ≥ 3 options with size/parts/spin/etc. and a verdict.
4. **Decision matrix** - weighted criteria, totals that add up (check the arithmetic!). Circle the winner.
5. **How it works** - 3-4 sentences + labelled CAD view.
6. **Calculation** - formula, inputs, result (gear ratio, RPM, speed, mass saving, torque).
7. **Test** - table: *test · result · how measured · n*.
8. **Risk & what we'd improve** - honest, specific.

**Do**
- Render from **our own CAD** (Onshape) with callouts; mark "A · v1" vs "C · v2 · CHOSEN".
- Show cost/mass/time comparison to the bought alternative (printed bearing vs nearest COTS).
- Show process evidence: prototypes, cardboard/plywood mock-ups, the "1/10 → 1/100 → 1/200 jam rate" style of iteration (YAKU p9), samples-per-minute charts (Rebel p10).
- Name the design rule that saved us ("check tolerances at the output, not at the motor").

**Avoid**
- Pure adjectives ("incredible flexibility", "looks cool", "built like a tank") with no figure.
- Features without a *why*.
- Pretty CAD without dimensions or a ratio nearby.
- Claims like "thousands of hours" unless broken down (Rebel's *1,104 hours, 510 parts, 28 % fabricated* is acceptable because it is itemised).

### 2.4 Tech specs
Put specs in **tables, not paragraphs**. Required tables:

| Table | Columns |
|---|---|
| Actuator budget | subsystem · motor/servo SKU · gear ratio · output RPM · current limit (≤ 8 motors / ≤ 8 servos) |
| Mechanical envelope | start size vs 457.2 mm cube · expanded size vs limit · mass (weighed) · CoM height |
| Drivetrain | wheel Ø · RPM at wheel · calc. speed · measured speed · tip angles |
| Shooter | flywheel Ø · RPM · RPM drop per shot · burst time · accuracy (hits/shots from max distance) |
| Turret | ring bore/OD · gear train · total ratio · travel range · backlash (before/after) · stops |
| Materials & DFM | part · material · process · print/cut time · cost |
| Test log | test · result · method · date |

Rules:
- Units on every number; ratio math shown once.
- Distinguish **spec / calculated / measured**.
- Keep a single source of truth in the repo (BOM + report files); copy numbers from there, not from memory.
- Include inspection facts that judges care about (main switch, battery, signs, start cube) in one compact line - not a full page.

### 2.5 Control (software)
- Table `component · problem it solves · how it works · feedback sensor` (Delta p9). Typical rows: flywheel velocity control, localisation (odometry), turret auto-aim, shot table, pose hand-off AUTO→TELEOP, slew limiter, safety defaults.
- Name libraries and tools (path follower, dashboard, coprocessor) and *why* chosen (YAKU/Rebel compare against old library).
- AUTO page: routines (lead / support / solo), points per routine, **targets for success rate** (e.g. 8/10) and the main risk. Do not promise a number you have not run.
- TELEOP: macros, driver-load reduction, controller map. Short.
- Always add **"what we learned / would improve"** (e.g. no turret encoder → add one or use AprilTag correction).

### 2.6 Team, sustainability, finance, outreach
- Succession table: role → this season → next season (+ risk if one person holds 3 roles).
- Budget table with currency/rate date, funding sources, *risk of single source* and the plan.
- Outreach: problem → objective → **numbers of people reached and teams started** → what we give them → "runs without us".
- Connect: `who · background · what we learned · what we changed in the robot` - the last column is the one judges want.
- **Promised vs delivered** table on the last page, then goals for next season.

---

## 3. Visual & layout standard (Delegated to `ftc-portfolio-design` V3)

> **IMPORTANT:** All visual styling, typography, facing-spread alternation, SVG infographics, and page templates are governed by **`.claude/skills/ftc-portfolio-design/SKILL.md`** and its 4 modular playbooks in **`.claude/skills/ftc-portfolio-design/references/`**. Always inspect `assets/design/refs/ref_01..08*.jpg` (never open raw multi-MB PDFs directly).

- **Format:** A4 portrait, 16 pages exact (`Page 00` Cover + `Pages 01–15` Content).
- **Typography:** **100% `Montserrat`** (`400..900`, bundled in `portfolio/fonts/`) with full Latin, Cyrillic, and Kazakh support. **Hard body-copy floor: `10–10.5 pt` (`≥ 9.5 pt`)** — cut prose to fit rather than shrinking text. Zero monospace pill badges (`[SPEC]`, `[CALC]`, `[TARGET]`), raw code headers, or rotated margin tickers.
- **Anti-Cookie-Cutter Spread Polarity:** Never place the same dark backdrop + rounded `.glass-sheet` card across consecutive pages. Alternate 50/50 split seams (`White|Cobalt ↔ Cobalt|White`), saturated Electric Cobalt fields, Ice-Sky pastel spreads, pure white hollow-title editorial proofs (`P07–08`), and the continuous 3-page `TELEOP / AUTONOMOUS` horizontal wave (`P09–11`).
- **Cover (`Page 00`):** YAKU-style stippled grain canvas (`assets/design/yaku_stipple_bg_a4.png`) + black-ink CAD wireframe sketch (`assets/design/pulsar_yaku_cutout_top.png`) + giant stacked `Montserrat 900` `PUL / SAR` in Electric Cobalt.
- **Data-Viz & Cutouts:** True-alpha RGBA CAD cutouts (`violet_to_pulsar_blue` harmonized to `#1A5CE0`, zero white rectangles), curved-arrow anatomy (`P04`), `WITHOUT vs WITH` vector diagrams (`P09–11`), Nightingale Budget Rose Chart (`P12`), and Two-Circle Sunburst Outreach Donut (`P14`). Use **`PulSim`** (not "Inspire") for the open-source FLL simulator.
- **No hidden text or leftover artifacts.** Scan extracted PDF text via `PyMuPDF`, verify `Montserrat` embedding and `≥ 9.0 pt` readable prose, render all 8 open 2-page spreads, and keep PDF size `≤ 30 MB`.

---

## 4. What NOT to do (summary)

- Marketing adjectives without evidence; unverifiable stats; inflated hours.
- Walls of text with inline-bold fragments (YAKU) - hard to scan in 5 minutes.
- Showing only successes; skipping failed matches.
- Strengths-only comparison of past robots - add the *lesson* and the *change*.
- Numbers that disagree between pages (width, mass, RPM). Keep one data sheet.
- Copying another team's structure sentences or claims.
- Pages that exist only to look busy (full sponsor logo walls, big photos without captions).
- Promising results not yet achieved. Write "target" and "status".
- Leaving placeholders (`[MEASURE: ...]`, `TODO`) in the final PDF.

---

## 5. Pulsar-specific evidence checklist

Collect these before drafting; each should be a measured or computed value with method:

- [ ] Start-cube size (≤ 457.2 mm) and expansion check, **weighed** mass, CoM height.
- [ ] Turret: ring bore/OD, gear ratio, travel (±125°/±135°), backlash before/after fix, torque/time to rotate 180°.
- [ ] Shooter: flywheel RPM, RPM drop per shot, burst time (frame-by-frame video), hits/shots from far distance (n ≥ 10), hood angle range.
- [ ] Intake: stages, motor, success rate per N attempts, jam count in test matches, Gecko 30A wheel grip test vs stock.
- [ ] Frame: plate material/thickness, laser-cut time, weight vs aluminium alternative, stiffness fix.
- [ ] Cycle time FLOWER→HIVE→FLOWER and AUTO score (points) from practice runs.
- [ ] Cost and print/cut time of custom parts vs bought equivalents.
- [ ] Event history: what failed at which competition, and the V1→V2 change that fixed it.
- [ ] Outreach numbers (events, participants, teams started, dates) with proof (photos/links).
- [ ] Budget with sources and exchange-rate date.

---

## 6. Pre-submission checklist

- [ ] Page 1 has 4-6 before→after metrics and an award→page map.
- [ ] Every page headline contains a number and a verb.
- [ ] Each subsystem page has: problem, options, matrix, calc, test, risk.
- [ ] Matrix totals recomputed; formulas re-checked; units present.
- [ ] Numbers match across pages (one data sheet).
- [ ] Failures and lessons shown; borrowed work credited.
- [ ] No placeholders, no hidden text, no typos, fonts embedded.
- [ ] Rules/scoring checked against the current manual; page limit checked.
- [ ] Judge test: someone outside the team finds every award's evidence in under 30 s.

---

## 7. How Claude should work with this skill

1. Read the repo's real data first (`docs/*.md`, BOM, reports, CAD exports); list gaps as `[MEASURE: ...]` items rather than filling them.
2. Draft page by page using the templates above; keep headlines numeric.
3. Ask for missing measurements instead of estimating; label anything unmeasured as *target* or *planned*.
4. After drafting, run the checklist in §6 and report what is still missing.
5. Match the team's language for the final document (judging language is English; keep a Russian working draft if the team prefers).
