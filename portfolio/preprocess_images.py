"""Pulsar #38924 portfolio - image preprocessing.

Builds portfolio/cropped/ from the repo's renders and photos:
  * CAD renders -> true RGBA cutouts, trimmed, downscaled
  * V2.1-V2.4 violet PETG -> Pulsar Blue (#1A5CE0) via violet_to_pulsar_blue()
  * plate-only graphite renders -> natural birch (V2.9 colours)
  * Google Meet screenshots -> browser chrome / Dock / YouTube sidebar removed
  * Russian captions cropped off Gecko renders and the V1 render
Run:  python portfolio/preprocess_images.py
"""
from __future__ import annotations

import shutil
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "portfolio" / "cropped"
RAW = ROOT / "export" / "manual" / "raw"
LEGO = ROOT / "export" / "lego" / "raw"
OUTREACH = ROOT / "assets" / "outreach"
LOGOS = ROOT / "assets" / "logos"
PLY = ROOT / "Фанера FTC"


# ----------------------------------------------------------------- helpers
def violet_to_pulsar_blue(im: Image.Image) -> Image.Image:
    """Shift violet PETG pixels (HSV hue ~250-305 deg) to Pulsar Blue (~219 deg),
    keeping yellow mecanum/POLLEN, orange cores, red signs and grey metal."""
    rgba = im.convert("RGBA")
    arr = np.array(rgba)
    hsv = np.array(rgba.convert("RGB").convert("HSV"), dtype=np.int32)  # H: 0..255
    h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]
    mask = (h >= 174) & (h <= 218) & (s >= 65) & (v >= 35)
    hsv[:, :, 0] = np.where(mask, 155, h)
    hsv[:, :, 1] = np.where(mask, np.clip((s * 1.05).astype(np.int32), 0, 255), s)
    rgb_new = Image.fromarray(hsv.astype(np.uint8), mode="HSV").convert("RGB")
    out = np.dstack([np.array(rgb_new), arr[:, :, 3]])
    return Image.fromarray(out, mode="RGBA")


def white_to_alpha(im: Image.Image, lo: int = 232, hi: int = 252) -> Image.Image:
    """Near-white -> transparent with a soft ramp (feathered edges)."""
    arr = np.array(im.convert("RGBA")).astype(np.float32)
    mn = arr[:, :, :3].min(axis=2)
    a = np.clip((hi - mn) / max(hi - lo, 1), 0, 1)
    arr[:, :, 3] = np.minimum(arr[:, :, 3], a * 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


def flood_bg_to_alpha(im: Image.Image, tol: int = 9) -> Image.Image:
    """Remove a uniform background that touches the image border (flood fill)."""
    rgb = im.convert("RGB")
    w, h = rgb.size
    marker = (255, 0, 254)
    work = rgb.copy()
    seeds = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]
    for sxy in seeds:
        if work.getpixel(sxy) != marker:
            ImageDraw.floodfill(work, sxy, marker, thresh=tol)
    arr = np.array(work)
    bg = (arr[:, :, 0] == 255) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 254)
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    a_img = Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.8))
    out = rgb.convert("RGBA")
    out.putalpha(a_img)
    return out


def graphite_to_birch(im: Image.Image) -> Image.Image:
    """Recolour low-saturation (graphite plywood) pixels to natural birch #D9B078,
    keeping the CAD shading. Use only on plate-only renders."""
    rgba = np.array(im.convert("RGBA")).astype(np.float32)
    rgb = rgba[:, :, :3]
    mx, mn = rgb.max(axis=2), rgb.min(axis=2)
    sat = (mx - mn) / np.maximum(mx, 1)
    lum = rgb.mean(axis=2) / 255.0
    grey = sat < 0.18
    # map graphite luminance range (~0.12..0.75) onto birch shades
    t = np.clip((lum - 0.10) / 0.55, 0, 1)[..., None]
    dark = np.array([120, 88, 50], np.float32)
    light = np.array([238, 205, 152], np.float32)
    birch = dark + (light - dark) * t
    rgb[grey] = birch[grey]
    rgba[:, :, :3] = rgb
    return Image.fromarray(rgba.astype(np.uint8), "RGBA")


def trim(im: Image.Image, pad: int = 6) -> Image.Image:
    im = im.convert("RGBA")
    a = np.array(im)[:, :, 3]
    ys, xs = np.where(a > 8)
    if len(xs) == 0:
        return im
    box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad + 1, im.width), min(ys.max() + pad + 1, im.height))
    return im.crop(box)


def fit(im: Image.Image, max_side: int) -> Image.Image:
    im = im.copy()
    im.thumbnail((max_side, max_side), Image.LANCZOS)
    return im


def save_png(im: Image.Image, name: str) -> None:
    path = OUT / name
    im.save(path, optimize=True)


def save_jpg(im: Image.Image, name: str, q: int = 84) -> None:
    im.convert("RGB").save(OUT / name, quality=q, optimize=True, progressive=True)


def cutout(src: Path, name: str, max_side: int = 900, harmonize: bool = True, birch: bool = False, crop=None) -> None:
    im = Image.open(src).convert("RGBA")
    if crop:
        im = im.crop(crop)
    if np.array(im)[:, :, 3].min() == 255:  # opaque render -> strip white
        im = white_to_alpha(im)
    if harmonize:
        im = violet_to_pulsar_blue(im)
    if birch:
        im = graphite_to_birch(im)
    save_png(fit(trim(im), max_side), name)


# ----------------------------------------------------------------- jobs
def cad_cutouts() -> None:
    # hero V2.9 renders (already birch + Pulsar Blue, transparent)
    for n in ("robot_front", "robot_back"):
        im = Image.open(ROOT / "export" / "v29" / f"{n}.png").convert("RGBA")
        save_png(fit(trim(im, 4), 1500), f"v29_{n}.png")

    steps = ["step01", "step03", "step05", "step06", "step08", "step10", "step12", "step13",
             "step14", "step15", "step17", "step19", "step20", "step21", "step22"]
    for s in steps:
        cutout(RAW / f"{s}.png", f"{s}.png", 820)
    for f in ["fig14a", "fig16a", "fig17a", "fig20a", "fig21a", "fig4a", "fig1a", "fig10a"]:
        cutout(RAW / f"{f}.png", f"{f}.png", 820)
    kits = ["kit_stator", "kit_rotor", "kit_pinion", "kit_hood", "kit_gecko", "kit_gate", "kit_ramp",
            "kit_chain", "kit_spr", "kit_cam", "kit_corehex", "kit_tray", "kit_post", "kit_mot31",
            "kit_fly", "kit_corr", "kit_g60", "kit_garm", "kit_strafer", "kit_webcam", "kit_liner", "kit_bend"]
    for k in kits:
        if (RAW / f"{k}.png").exists():
            cutout(RAW / f"{k}.png", f"{k}.png", 620)
    for k in ["kit_outer", "kit_deck", "kit_inner"]:
        if (RAW / f"{k}.png").exists():
            cutout(RAW / f"{k}.png", f"{k}_birch.png", 700, harmonize=True, birch=True)
    for m in ["mod_A", "mod_B", "mod_C", "mod_D", "mod_E", "mod_H", "mod_I", "mod_L", "mod_O", "mod_R"]:
        cutout(LEGO / f"{m}.png", f"{m}.png", 820)
    cutout(RAW / "cam_iso.png", "cam_iso.png", 820)
    cutout(RAW / "final.png", "v24_final.png", 900)
    cutout(ROOT / "docs" / "v2.1-iso-front.png", "v21_iso_front.png", 900)
    cutout(ROOT / "docs" / "v2.1-section-onshape-iso.png", "v21_section_iso.png", 900)
    cutout(ROOT / "docs" / "camera_cam_iso.png", "camera_cam_iso.png", 820)


def gecko() -> None:
    w = Image.open(ROOT / "docs" / "Gecko_wheel_result.png")
    cutout_im = lambda box: trim(white_to_alpha(w.crop(box)))
    save_png(fit(cutout_im((70, 80, 730, 740)), 620), "gecko_wheel_front.png")
    save_png(fit(cutout_im((870, 80, 1530, 740)), 620), "gecko_wheel_iso.png")
    m = Image.open(ROOT / "docs" / "Gecko_mould_how_it_stands.png")
    save_png(fit(trim(white_to_alpha(m.crop((20, 80, 880, 785)))), 700), "gecko_mould_base.png")
    save_png(fit(trim(white_to_alpha(m.crop((965, 80, 1730, 780)))), 700), "gecko_mould_exploded.png")


def v1_render() -> None:
    im = Image.open(ROOT / "export" / "render" / "robot_iso.png").convert("RGB")
    im = im.crop((0, 46, im.width, im.height))  # drop baked Russian title bar
    cut = trim(flood_bg_to_alpha(im, tol=7), 6)
    save_png(fit(cut, 900), "v1_robot.png")


def plywood() -> None:
    # single 1500 x 750 mm sheet map -> navy line art on transparent
    im = Image.open(PLY / "ArtCAM_2018" / "ALL_PLYWOOD_MAP.png").convert("RGB")
    im = im.crop((110, 143, 1199, 662))
    arr = np.array(im).astype(np.int32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    mn = arr.min(axis=2)
    dark = 255 - mn
    alpha = np.clip((dark - 40) * 2.2, 0, 255)
    red = (r > g + 60) & (r > b + 40)
    out = np.zeros((*mn.shape, 4), np.uint8)
    out[:, :, 0], out[:, :, 1], out[:, :, 2] = 12, 22, 51
    out[red, 0], out[red, 1], out[red, 2] = 26, 92, 224
    out[:, :, 3] = alpha.astype(np.uint8)
    sheet = Image.fromarray(out, "RGBA").resize((im.width * 2, im.height * 2), Image.LANCZOS)
    a = sheet.getchannel("A").filter(ImageFilter.MaxFilter(3))
    a = a.point(lambda v: min(255, int(v * 1.6)))
    sheet.putalpha(a)
    save_png(sheet, "plywood_sheet_map.png")

    # V2.8 solid outer side plate (top drawing in preview) -> birch cutout
    p = Image.open(PLY / "Боковины_V2.8_ЧПУ" / "preview.png").convert("RGB").crop((127, 104, 613, 392))
    arr = np.array(p).astype(np.int32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    lum = arr.mean(axis=2)
    red = (r > g + 50)
    plate = (lum < 140) & ~red
    out = np.zeros((*lum.shape, 4), np.uint8)
    out[plate] = (217, 176, 120, 255)
    out[red] = (150, 108, 58, 255)
    img = Image.fromarray(out, "RGBA")
    save_png(trim(img, 2), "v28_outer_plate_birch.png")


def meet() -> None:
    m1 = Image.open(OUTREACH / "meet_call_01_team_exchange.jpg").crop((8, 102, 1016, 574))
    save_jpg(m1, "meet01.jpg")

    src = Image.open(OUTREACH / "meet_call_02_champions_banner.jpg")
    main = src.crop((389, 132, 636, 570)).resize((494, 876), Image.LANCZOS)
    pip = src.crop((840, 469, 1001, 557)).resize((300, 164), Image.LANCZOS)
    canvas = main.copy()
    framed = Image.new("RGB", (pip.width + 8, pip.height + 8), (255, 255, 255))
    framed.paste(pip, (4, 4))
    canvas.paste(framed, (canvas.width - framed.width - 14, canvas.height - framed.height - 14))
    save_jpg(canvas, "meet02.jpg")

    src = Image.open(OUTREACH / "meet_call_03_biobuzz_ri3d_analysis.jpg")
    video = src.crop((20, 227, 522, 511))
    tiles = src.crop((752, 126, 1014, 604))
    vh = tiles.height
    video = video.resize((int(video.width * vh / video.height), vh), Image.LANCZOS)
    comp = Image.new("RGB", (video.width + 8 + tiles.width, vh), (32, 33, 36))
    comp.paste(video, (0, 0))
    comp.paste(tiles, (video.width + 8, 0))
    save_jpg(comp, "meet03.jpg")

    save_jpg(Image.open(OUTREACH / "meet_call_04_skylight.jpg").crop((8, 235, 1014, 467)), "meet04.jpg")
    save_jpg(Image.open(OUTREACH / "meet_call_05_laptop_prototype.jpg"), "meet05.jpg")


def sign() -> None:
    src = Image.open(ROOT / "export" / "signs_flip" / "signs_varsity_preview.png").convert("RGB")
    blue = flood_bg_to_alpha(src.crop((18, 98, 580, 286)), tol=12)
    red = flood_bg_to_alpha(src.crop((669, 98, 1231, 286)), tol=12)
    canvas = Image.new("RGBA", (blue.width + 160, blue.height + 120), (0, 0, 0, 0))
    canvas.alpha_composite(red, (0, 0))
    canvas.alpha_composite(blue, (160, 120))
    save_png(fit(trim(canvas, 2), 700), "kit_sign_flip.png")


def photos() -> None:
    im = Image.open(OUTREACH / "qyzylorda_regional_04_fll_sim_screen_closeup.jpg")
    im = im.crop((0, int(im.height * 0.25), im.width, im.height))  # drop the wall slogan above the screen
    save_jpg(fit(im, 1700), "pulsim_screen.jpg", 82)
    for n, side in [("qyzylorda_regional_01_champions_stage", 1700), ("qyzylorda_regional_02_volunteers_stage", 1700),
                    ("qyzylorda_regional_03_fll_sim_demo_crowd", 1700), ("qyzylorda_regional_04_fll_sim_screen_closeup", 1700),
                    ("team_bitly9_central_asia_award", 1700)]:
        save_jpg(fit(Image.open(OUTREACH / f"{n}.jpg"), side), f"{n}.jpg", 82)


def logos() -> None:
    for p in LOGOS.iterdir():
        im = Image.open(p)
        im = fit(im, 420)
        if p.suffix.lower() == ".png":
            save_png(im, p.name)
        else:
            save_jpg(im, p.name, 88)


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    cad_cutouts()
    gecko()
    v1_render()
    plywood()
    meet()
    sign()
    photos()
    logos()
    total = sum(f.stat().st_size for f in OUT.iterdir())
    print(f"cropped/: {len(list(OUT.iterdir()))} files, {total / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
