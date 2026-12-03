# Figma Tokens, Editorial Grid & Surface Polarity (`Pulsar #38924 × V3`)

> **Use with:** `.claude/skills/ftc-portfolio-design/SKILL.md`
> **Golden Rule:** Never render the same surface + border container across consecutive pages. Design in **facing 2-page spreads**.

---

## 1. A4 Print Artboard & Strict Grid Geometry

```css
@page {
  size: 210mm 297mm;
  margin: 0;
}

* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
  -webkit-print-color-adjust: exact !important;
  print-color-adjust: exact !important;
}

html, body {
  width: 210mm;
  background: #ffffff;
  font-family: 'Montserrat', sans-serif;
  color: var(--ink-primary);
  font-variant-numeric: tabular-nums;
}

.page {
  position: relative;
  width: 210mm;
  height: 297mm;
  overflow: hidden;
  page-break-after: always;
  break-after: page;
}
.page:last-child { page-break-after: auto; }
```

### Grid Measurements (12-Column Print System)
- **Artboard:** `210 × 297 mm` (`595.28 × 841.89 pt` at 72 dpi).
- **Safe Content Margins:** `13 mm` left/right, `12 mm` top, `18 mm` bottom (leaves clear air above the oversized footer page number).
- **50/50 Vertical Split Seam (Pages 01 & 02):** Exact vertical axis at **`x = 105 mm`** (`50%`), with `12 mm` inner padding on both sides of the seam except for the **seam-spanning display title** (`TEAM GOALS` / `WORK PROCESSES`).
- **3-Column Subsystem Split (Page 06):** Left visual cutout column `37%`, right editorial story column `63%`, separated by `6 mm` open whitespace (NOT a boxed card!).

---

## 2. Pulsar Cosmic Electric Cobalt Color System (`:root`)

```css
:root {
  /* Core Brand Blues (Original Pulsar Identity — Zero YAKU Magenta) */
  --cobalt-deep:      #092B9C;
  --cobalt-brand:     #1456FF;   /* Primary Electric Cobalt (matches V2.9 PETG #1A5CE0) */
  --cobalt-bright:    #2D7EFF;   /* Highlight Cyan-Cobalt */
  --cobalt-grad:      linear-gradient(155deg, #0C36B8 0%, #1659FF 52%, #3389FF 100%);
  --cobalt-duotone:   linear-gradient(160deg, rgba(8, 34, 128, 0.88) 0%, rgba(20, 86, 255, 0.78) 100%);

  /* Atmospheric Ice & Editorial White Surfaces */
  --surface-white:    #FFFFFF;
  --surface-stipple:  #F6F7FA;
  --surface-ice:      #EBF3FF;   /* Subtle Ice-Sky wash (TELEOP upper wave, Anatomy) */
  --surface-ice-soft: #F3F8FF;   /* Airy Intake & Community wash */
  --surface-ice-deep: #D8E7FF;   /* Soft accent tint band */

  /* Editorial Ink Hierarchy (WCAG AA >= 4.5:1 Verified) */
  --ink-primary:      #0D1633;   /* Crisp near-black navy ink on light surfaces (>15:1) */
  --ink-secondary:    #2E3D66;   /* Captions & metadata (>9:1) */
  --ink-accent-light: #0F4BE6;   /* Bold inline semantic emphasis on white/ice (>6.2:1) */
  --ink-on-cobalt:    #FFFFFF;   /* Primary text on Cobalt fields */
  --ink-soft-cobalt:  rgba(255, 255, 255, 0.90);
  --ink-muted-white:  #DCEBFF;   /* Secondary emphasis on Cobalt fields */

  /* Hairlines & Watermarks */
  --rule-light:       rgba(15, 75, 230, 0.16);
  --rule-white:       rgba(255, 255, 255, 0.35);
  --wm-ice:           rgba(20, 86, 255, 0.085);
  --wm-white:         rgba(255, 255, 255, 0.10);
}
```

### The 5 Distinct Surface Classes (No Generic Glass-Card Box!)
```css
.bg-stipple     { background: var(--surface-white) url('../assets/design/yaku_stipple_bg_a4.png') center/cover no-repeat; }
.bg-white       { background: var(--surface-white); }
.bg-ice         { background: linear-gradient(180deg, #E6F0FF 0%, #F2F7FF 100%); }
.bg-cobalt      { background: var(--cobalt-grad); color: var(--ink-on-cobalt); }
.bg-orbit-tint  {
  background:
    linear-gradient(180deg, rgba(10, 42, 148, 0.84) 0%, rgba(22, 89, 255, 0.78) 100%),
    url('../assets/design/space_orbit_bg.jpg') center/cover no-repeat;
  color: var(--ink-on-cobalt);
}
```

---

## 3. 100% `Montserrat` Local Typography & Scale Floor

Load all 7 local font weights in `portfolio/styles.css` from `portfolio/fonts/` (full Latin, Cyrillic, and Kazakh glyph coverage):
- `Montserrat-Regular.ttf` (`400`)
- `Montserrat-Medium.ttf` (`500`)
- `Montserrat-SemiBold.ttf` (`600`)
- `Montserrat-SemiBoldItalic.ttf` (`600`, `italic`)
- `Montserrat-Bold.ttf` (`700`)
- `Montserrat-ExtraBold.ttf` (`800`)
- `Montserrat-Black.ttf` (`900`)

### Typographic Hierarchy (YAKU Scale Calibration)
```css
/* Cover Wordmark (Page 00) */
.cover-wordmark {
  font-weight: 900;
  font-size: 92pt;
  line-height: 0.84;
  letter-spacing: -0.035em;
  text-transform: uppercase;
  background: linear-gradient(140deg, #092B9C 0%, #1456FF 55%, #348CFF 100%);
  -webkit-background-clip: text;
  color: transparent;
}
.cover-subtitle {
  font-weight: 800;
  font-size: 20pt;
  line-height: 1.06;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--ink-primary);
}
.cover-number {
  font-weight: 900;
  font-size: 46pt;
  line-height: 0.95;
  letter-spacing: -0.025em;
  color: var(--cobalt-brand);
}

/* Interior Display Titles — Rotate Among 3 Editorial Styles! */
.title-solid {
  font-weight: 900;
  font-size: 35pt;
  line-height: 0.96;
  letter-spacing: -0.015em;
  text-transform: uppercase;
}
.title-outlined {
  font-weight: 900;
  font-size: 36pt;
  line-height: 0.96;
  letter-spacing: -0.01em;
  text-transform: uppercase;
  color: transparent;
  -webkit-text-stroke: 1.6pt var(--cobalt-brand);
}
/* Seam-Spanning Split Title (Pages 01 & 02):
   Left phrase sits on White in Cobalt (#1456FF); right phrase sits on Cobalt in White (#FFFFFF) */
.title-seam-left  { font-weight: 900; font-size: 34pt; text-transform: uppercase; color: var(--cobalt-brand); }
.title-seam-right { font-weight: 900; font-size: 34pt; text-transform: uppercase; color: #FFFFFF; }

/* Section & Story Headings */
.subhead-lg { font-weight: 800; font-size: 14pt; line-height: 1.15; margin-bottom: 3pt; }
.subhead-md { font-weight: 800; font-size: 11.5pt; line-height: 1.18; margin-bottom: 2.5pt; }

/* Body Copy — STRICT FLOOR >= 9.5pt! Target 10.0pt–10.5pt */
.body-copy {
  font-weight: 500;
  font-size: 10pt;
  line-height: 1.36;
  color: var(--ink-primary);
}
.bg-cobalt .body-copy,
.bg-orbit-tint .body-copy,
.on-cobalt .body-copy {
  color: var(--ink-soft-cobalt);
}

/* Inline Semantic Accents (5-Second Judge Scan) */
strong.accent { font-weight: 700; color: var(--ink-accent-light); }
.on-cobalt strong.accent,
.bg-cobalt strong.accent { font-weight: 800; color: #FFFFFF; text-decoration: none; }

/* Small Captions ONLY (Strictly >= 8.2pt, never use for main prose!) */
.caption-text {
  font-weight: 600;
  font-size: 8.5pt;
  line-height: 1.25;
  color: var(--ink-secondary);
}

/* Giant Background Edge Watermark (e.g. BASE on P08, INTAKE on P06) */
.edge-watermark-horiz {
  position: absolute;
  font-weight: 900;
  font-size: 98pt;
  line-height: 0.85;
  letter-spacing: -0.03em;
  text-transform: uppercase;
  pointer-events: none;
  user-select: none;
}
.edge-watermark-stack {
  position: absolute;
  left: -4mm;
  top: 28mm;
  width: 68mm;
  display: flex;
  flex-direction: column;
  gap: 8mm;
  font-weight: 900;
  font-size: 48pt;
  line-height: 0.88;
  text-transform: uppercase;
  color: rgba(20, 86, 255, 0.075);
  pointer-events: none;
}
```

---

## 4. Mirrored Facing-Spread Footer Pagination (YAKU Outer-Corner Rule)

Just like YAKU (`ref_04..ref_08`), the huge page number sits on the **outer lower edge** of each open 2-page spread (`1, 3, 5, 7, 9, 11, 13, 15` on **bottom-right**; `2, 4, 6, 8, 10, 12, 14` on **bottom-left**), paired directly beside Pulsar's star emblem (`assets/logos/pulsar_logo.png` on cobalt, `pulsar_logo_blue.png` on light surfaces), with `38924` balancing the opposite inner/outer corner:

```css
.page-footer {
  position: absolute;
  left: 13mm;
  right: 13mm;
  bottom: 7.5mm;
  height: 14mm;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  pointer-events: none;
  z-index: 30;
}

.footer-team-tag {
  font-weight: 900;
  font-size: 18pt;
  letter-spacing: -0.02em;
  line-height: 1;
}

.footer-num-cluster {
  display: flex;
  align-items: center;
  gap: 3mm;
}

.footer-page-num {
  font-weight: 900;
  font-size: 42pt;
  line-height: 0.78;
  letter-spacing: -0.03em;
}

.footer-star {
  height: 10.5mm;
  width: auto;
  display: block;
}

/* Even pages (2, 4, 6...) sit on LEFT side of spread -> Page # on LEFT */
.page-even .page-footer { flex-direction: row-reverse; }
/* Odd pages (1, 3, 5...) sit on RIGHT side of spread -> Page # on RIGHT */
.page-odd  .page-footer { flex-direction: row; }
```

### Automatic Footer Contrast Polarity
- **On Light Bottoms (White / Ice-Sky):** Number = `var(--cobalt-brand)` (`#1456FF`), Emblem = `pulsar_logo_blue.png`, `38924` = `#1456FF`.
- **On Cobalt Bottoms (P03, P05, or Cobalt half of P01/P02):** Number = `#FFFFFF`, Emblem = `pulsar_logo.png` (white), `38924` = `#FFFFFF`.
- **On 50/50 Split Pages:**
  - `P01` (White Left | Cobalt Right, odd page): `38924` + blue logo on White bottom-left; bold white **`1`** + white star on Cobalt bottom-right!
  - `P02` (Cobalt Left | White Right, even page): bold white **`2`** on Cobalt bottom-left; blue logo + `38924` on White bottom-right!

---

## 5. Flat Architectural Component Classes (Zero Rounded SaaS Cards)

```css
/* Transparent CAD Render Floating Directly on Page Canvas */
.cad-float {
  display: block;
  object-fit: contain;
  filter: drop-shadow(0 5pt 11pt rgba(9, 24, 72, 0.16));
}

/* Crisp White Editorial Inset (ONLY for Anatomy Satellites & Before/After Callouts) */
.editorial-inset {
  background: #FFFFFF;
  border: 0.75pt solid rgba(15, 75, 230, 0.18);
  border-radius: 2pt;
  padding: 2.5mm 3mm;
}

/* Solid Cobalt Banner Strip (P13 Alternating Story Banners) */
.cobalt-banner-block {
  background: var(--cobalt-brand);
  color: #FFFFFF;
  padding: 4mm 5mm;
  border-radius: 1.5pt;
}

/* Sharp White Timeline Stage Badge (P03 Long Journey & P07 Proof Labels) */
.stage-pill-sharp {
  display: inline-block;
  background: #FFFFFF;
  color: var(--cobalt-brand);
  font-weight: 900;
  font-size: 13pt;
  padding: 1.2mm 3.5mm;
  border-radius: 1pt;
  letter-spacing: -0.01em;
}

/* Frosted Editorial Strip for High-Contrast Sub-Band on Saturated Cobalt Pages */
.cobalt-frosted-band {
  background: rgba(255, 255, 255, 0.16);
  border-top: 1pt solid rgba(255, 255, 255, 0.42);
  padding: 4mm 5.5mm;
}
```
