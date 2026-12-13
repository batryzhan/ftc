# Image Preprocessing, Chrome Compilation & Facing-Spread QA (`Pulsar #38924`)

> **Use with:** `.claude/skills/ftc-portfolio-design/SKILL.md`
> **Goal:** Zero white boxes around CAD renders, zero purple/blue color clashes, zero browser-chrome screenshots, `100%` embedded `Montserrat` ≥ 9.5 pt body copy, and verified visual perfection across **all 8 open 2-page spreads**.

---

## 1. Image Preprocessing Recipes (`portfolio/preprocess_images.py`)

Stage all processed outputs inside `portfolio/cropped/` so `portfolio/index.html` references clean local assets.

### 1.1 True-Alpha White Background Removal (Zero White Rectangles!)
Required on opaque white-background renders (`export/v29/robot_front.png`, `export/v29/robot_back.png`, `docs/Gecko_wheel_result.png`, `docs/Gecko_mould_how_it_stands.png`, `docs/v2.1-iso-front.png`, `docs/camera_cam_iso.png`, `export/signs_flip/signs_varsity_preview.png`):
```python
import numpy as np
from PIL import Image, ImageFilter

def remove_white_bg_rgba(im: Image.Image, thresh: int = 242, feather: int = 18) -> Image.Image:
    """Removes near-white studio background cleanly without eating light birch reflections."""
    rgba = im.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    # Luminance & low chroma check so light wood (#D9B078) is untouched
    min_rgb = np.minimum(np.minimum(r, g), b)
    max_rgb = np.maximum(np.maximum(r, g), b)
    chroma = max_rgb - min_rgb
    bg_score = np.clip((min_rgb - (thresh - feather)) / float(feather), 0.0, 1.0)
    low_chroma = chroma < 20.0
    new_a = np.where(low_chroma, a * (1.0 - bg_score), a)
    out = np.dstack([r, g, b, np.clip(new_a, 0, 255)]).astype(np.uint8)
    # Trim transparent margins + small 4px pad
    pil_out = Image.fromarray(out, mode="RGBA")
    bbox = pil_out.getbbox()
    return pil_out.crop(bbox) if bbox else pil_out
```

### 1.2 Harmonize Violet PETG Cutouts → V2.9 Pulsar Cobalt (`#1A5CE0`)
Run on ALL V2.1–V2.4 isolated renders (`export/manual/raw/step*.png`, `fig*.png`, `kit_*.png`, `docs/v2.1-section-onshape-iso.png`, `docs/v2.1-iso-front.png`) so every page looks 100% unified:
```python
def violet_to_pulsar_blue(im: Image.Image) -> Image.Image:
    """Shifts violet PETG pixels (HSV hue ~250-305 deg) to Pulsar Blue (~219 deg),
    preserving yellow Pollen/Mecanum, red signs, birch wood, and anodized black/grey."""
    rgba = im.convert("RGBA")
    arr = np.array(rgba)
    hsv = np.array(rgba.convert("HSV"), dtype=np.int32)
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    mask = (h >= 172) & (h <= 218) & (s >= 60) & (v >= 35)
    hsv[:, :, 0] = np.where(mask, 155, h)  # ~219 deg Electric Cobalt
    hsv[:, :, 1] = np.where(mask, np.clip((s * 1.08).astype(np.int32), 0, 255), s)
    rgb_new = Image.fromarray(hsv.astype(np.uint8), mode="HSV").convert("RGB")
    return Image.fromarray(np.dstack([np.array(rgb_new), arr[:, :, 3]]), mode="RGBA")
```

### 1.3 Editorial Cobalt Duotone Texture (Pages 01, 02, 03, 05, 13)
Mirrors YAKU's iconic pink-duotone background photographs (`ref_04`, `ref_05`), translated cleanly into Pulsar's Cobalt identity:
```python
def make_cobalt_duotone(im: Image.Image, dark=(8, 34, 132), light=(52, 138, 255), contrast=1.18) -> Image.Image:
    """Maps luminance grayscale image into a deep->bright Pulsar Cobalt duotone wash."""
    from PIL import ImageEnhance
    gray = ImageEnhance.Contrast(im.convert("L")).enhance(contrast)
    g = np.array(gray, dtype=np.float32) / 255.0
    rgb = np.zeros((g.shape[0], g.shape[1], 3), dtype=np.uint8)
    for c in range(3):
        rgb[:, :, c] = np.clip(dark[c] + (light[c] - dark[c]) * g, 0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")
```

### 1.4 Mandatory Tight Crops (Zero Browser Chrome / Baked Russian Captions)
- **`export/render/robot_iso.png` (V1 Robot):** Crop out top Russian title strip (`top ~14%`) before alpha stripping.
- **`docs/Gecko_wheel_result.png` & `docs/Gecko_mould_how_it_stands.png`:** Crop out Russian captions/legends (`top/bottom margin`) + remove white background cleanly.
- **`export/garden_wedge/garden_wedge_preview.png`:** Crop tightly to stowed/deployed wedge comparison without chart clutter; overlay clean English `0° Stowed (5.8 mm gap) → 132° Deployed (19.4 mm height)` SVG labels if needed.
- **`assets/outreach/meet_call_01..04.jpg`:** Crop out Safari tabs, macOS menu bar, Dock, bottom Meet toolbar, and right YouTube Music sidebar (`meet_call_03`) so ONLY crisp participant tiles / shared CAD slide appear.

---

## 2. Headless Chrome PDF Build Command

```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" `
  --headless=new `
  --disable-gpu `
  --no-pdf-header-footer `
  --allow-file-access-from-files `
  --print-to-pdf="c:\Users\Batyrzhan\Documents\projects\ftc\portfolio_38924.pdf" `
  "file:///c:/Users/Batyrzhan/Documents/projects/ftc/portfolio/index.html"
```

---

## 3. Automated PyMuPDF Audit Script (`verify_portfolio.py`)

Run after EVERY build of `portfolio_38924.pdf`:

```python
import os, re, fitz
from PIL import Image

pdf_path = r"c:\Users\Batyrzhan\Documents\projects\ftc\portfolio_38924.pdf"
doc = fitz.open(pdf_path)

# 1. Exact page count, A4 dimensions & file size
assert len(doc) == 16, f"Expected 16 pages, got {len(doc)}"
size_mb = os.path.getsize(pdf_path) / (1024 * 1024)
assert size_mb <= 30.0, f"PDF too heavy: {size_mb:.2f} MB (>30 MB)"

banned = re.compile(r"\[TODO|\[SPEC|\[CALC|\[MEASURED|\[TARGET|lorem ipsum|undefined|\bNaN\b", re.I)

for i, page in enumerate(doc):
    r = page.rect
    assert abs(r.width - 595.28) < 2.0 and abs(r.height - 841.89) < 2.0, f"P{i} not A4: {r}"
    fonts = [f[3] for f in page.get_fonts()]
    assert any("Montserrat" in fn for fn in fonts), f"P{i} missing embedded Montserrat: {fonts}"

    txt = page.get_text("text")
    m = banned.search(txt)
    assert not m, f"P{i} contains banned placeholder/artifact: {m.group(0)}"

    # Check readability font floor on running prose spans (>= 18 chars)
    d = page.get_text("dict")
    small_prose = []
    for b in d["blocks"]:
        if b.get("type") == 0:
            for l in b["lines"]:
                for sp in l["spans"]:
                    t = sp["text"].strip()
                    if len(t) >= 18 and sp["size"] < 8.4:
                        small_prose.append((round(sp["size"], 2), t[:35]))
    if small_prose:
        print(f"WARNING P{i:02d} spans < 8.4pt:", small_prose[:4])

# 2. Render single pages AND 8 facing 2-page spreads for Figma review!
prev_dir = r"c:\Users\Batyrzhan\Documents\projects\ftc\portfolio\preview"
os.makedirs(prev_dir, exist_ok=True)
imgs = []
for i, page in enumerate(doc):
    pix = page.get_pixmap(matrix=fitz.Matrix(1.8, 1.8))
    p = os.path.join(prev_dir, f"page_{i:02d}.png")
    pix.save(p)
    imgs.append(Image.frombytes("RGB", [pix.width, pix.height], pix.samples))

for s in range(0, 16, 2):
    a, b = imgs[s], imgs[s+1]
    gap = 18
    spread = Image.new("RGB", (a.width + b.width + gap, max(a.height, b.height)), (20, 24, 34))
    spread.paste(a, (0, 0))
    spread.paste(b, (a.width + gap, 0))
    spread.resize((1600, int(1600 * spread.height / spread.width)), Image.LANCZOS).save(
        os.path.join(prev_dir, f"spread_{s:02d}_{s+1:02d}.jpg"), quality=86
    )
print(f"OK: {len(doc)} pages, {size_mb:.2f} MB, 8 spreads rendered in {prev_dir}")
```

---

## 4. 12-Point Figma Art Director Review Gate (Fail Triggers)

Open **`spread_00_01.jpg` .. `spread_14_15.jpg`** via `Read` and fail immediately if ANY item fails:
1. **Visual Monotony:** Do any two consecutive pages share the exact same dark frame + rounded white box shell? *(Must alternate split / saturated cobalt / ice pastel / pure white!)*
2. **Micro-Text Cramming:** Does any body paragraph look cramped at `< 9.5 pt`? *(Cut 20% copy and raise font to `10 pt`!)*
3. **White CAD Rectangles:** Does any robot/part cutout show a white rectangular box over an ice-blue or cobalt canvas? *(Re-run `remove_white_bg_rgba`!)*
4. **Violet/Blue Clash:** Does any older V2.1 `step*.png` / `fig*.png` appear purple next to V2.9 `#1A5CE0` blue? *(Widen HSV hue window in `violet_to_pulsar_blue`!)*
5. **Overflow / Clipping:** Is any text, vector curve, QR code, or badge clipped by margins or colliding with the footer corner number?
6. **Arrow Misalignment (`Page 04`):** Do all 6 Bézier arrows sweep cleanly to the exact target mechanism without crossing each other or overlapping text?
7. **YAKU Typographic Drama:** Does `Page 07` use a sharp hollow outlined display title, `Page 08` feature the oversized `BASE` background watermark strip, and `Pages 09–11` flow cleanly as a continuous 3-page `TELEOP / AUTONOMOUS` horizontal wave?
8. **Custom Infographics Crispness:** Are the Subteam Network (`P01`), Endless Cycle (`P02`), `WITHOUT vs WITH` (`P09–11`), Nightingale Rose Budget (`P12`), and 2-Circle Sunburst Outreach (`P14`) completely free of overlapping labels?
9. **Official Brand Accuracy:** Are Pulsar's own emblem (`pulsar_logo.png` / `pulsar_logo_blue.png`), BIL/Bitly9/Celestial logos, and **`PulSim`** (NOT "Inspire") rendered crisply everywhere?
10. **Open Whitespace Balance:** Does every page preserve `25–35%` uncluttered breathing room?
11. **Consistency Across Pages:** Do `11.2 kg`, `1.68 kg birch`, `451.8×443.6×420.5 mm`, `3,000 RPM / 16.35 m/s`, `3.73:1`, `67,980 ₸`, and all 11 member names match `portfolio/data.json` identically?
12. **Clean Print Boundaries:** Exact `16` pages (`len(doc) == 16`), zero stray 17th blank overflow page.
