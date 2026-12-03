# -*- coding: utf-8 -*-
"""Pulsar V2.4 LEGO-style assembly manual - PDF builder.

Inputs : export/lego/plan.json + export/lego/raw/*.png (Onshape renders), export/manual/raw/kit_*.png (bought parts),
         v3_lego_steps.py (modules, texts).   Output: docs/Pulsar_V2.4_LEGO_Manual_RU.pdf
Usage  : python cad/tools/v3_lego_build.py
"""
import collections, html, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import v3_lego_steps as L

LG = os.path.join(ROOT, "export", "lego")
RAW, IMG, PAGES = (os.path.join(LG, d) for d in ("raw", "img", "pages"))
KITRAW = os.path.join(ROOT, "export", "manual", "raw")
for d_ in (IMG, PAGES):
    os.makedirs(d_, exist_ok=True)
PDF = os.path.join(ROOT, "docs", "Pulsar_V2.6.1_Manual.pdf")
PLAN = json.load(open(os.path.join(LG, "plan.json"), encoding="utf-8"))
JOBS = {j["name"]: j for j in PLAN["jobs"]}
STEPS = PLAN["steps"]
MOD = {m["id"]: m for m in L.MODULES}
E = html.escape
GREEN = (0, 200, 40)
MISSING = []


# ============================================================================= images
def load(name, folder=RAW, size=(1600, 1200)):
    f = os.path.join(folder, name + ".png")
    if not os.path.exists(f):
        MISSING.append(name)
        im = Image.new("RGBA", size, (0, 0, 0, 0))
        im.paste((190, 190, 190, 255), (size[0] // 4, size[1] // 4, 3 * size[0] // 4, 3 * size[1] // 4))
        return im
    return Image.open(f).convert("RGBA")


def save_crop(im, name, keep=(), margin=18, max_side=1500, quality=90):
    """crop to content (+ overlay points), composite on white; returns file, offset and scale"""
    a = np.array(im)[..., 3]
    ys, xs = np.nonzero(a > 8)
    x0, x1, y0, y1 = (xs.min(), xs.max(), ys.min(), ys.max()) if len(xs) else (0, im.width - 1, 0, im.height - 1)
    for px, py in keep:
        x0, x1 = min(x0, px - 24), max(x1, px + 24)
        y0, y1 = min(y0, py - 24), max(y1, py + 24)
    x0, y0 = int(max(0, x0 - margin)), int(max(0, y0 - margin))
    x1, y1 = int(min(im.width - 1, x1 + margin)), int(min(im.height - 1, y1 + margin))
    crop = im.crop((x0, y0, x1 + 1, y1 + 1))
    bg = Image.new("RGBA", crop.size, (255, 255, 255, 255)); bg.alpha_composite(crop)
    s = min(1.0, max_side / max(crop.size))
    out = bg.convert("RGB")
    if s < 1.0:
        out = out.resize((max(1, round(crop.width * s)), max(1, round(crop.height * s))), Image.LANCZOS)
    fn = os.path.join(IMG, name + ".jpg")
    out.save(fn, quality=quality)
    return dict(src="img/" + name + ".jpg", w=out.width, h=out.height, ox=x0, oy=y0, s=s)


def composite(st):
    """full render with the old parts faded and the new parts outlined in green (LEGO style)"""
    name = "s%02d" % st["num"]
    A = load(name + "_a")
    if not st["has_prev"]:
        return A
    B = load(name + "_b")
    a, b = np.array(A).astype(np.int16), np.array(B).astype(np.int16)
    mb = b[..., 3] > 40
    new_vis = mb & (np.abs(a[..., :3] - b[..., :3]).max(axis=2) < 34) & (a[..., 3] > 40)
    soft = np.array(Image.fromarray((new_vis * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    out = a.astype(float)
    old = (a[..., 3] > 0) & ~soft
    grey = out[..., :3].mean(axis=2, keepdims=True)
    faded = (out[..., :3] * 0.45 + grey * 0.55) * 0.42 + 255 * 0.58
    out[..., :3] = np.where(old[..., None], faded, out[..., :3])
    m = Image.fromarray((mb * 255).astype(np.uint8))
    ring = (np.array(m.filter(ImageFilter.MaxFilter(11))) > 0) & ~(np.array(m.filter(ImageFilter.MaxFilter(3))) > 0)
    out[ring] = (*GREEN, 255)
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), "RGBA")


def picture(st, bw, bh):
    """svg block bw x bh mm: composite render + insertion arrows + lettered screw markers"""
    keep = [tuple(p) for a in st["arrows"] for p in a] + [tuple(p) for s in st["screws"] for p in s["pts"]]
    P = save_crop(composite(st), "s%02d" % st["num"], keep)
    k = min(bw / P["w"], bh / P["h"])
    iw, ih = P["w"] * k, P["h"] * k
    ix, iy = (bw - iw) / 2, (bh - ih) / 2

    def T(p):
        return ix + (p[0] - P["ox"]) * P["s"] * k, iy + (p[1] - P["oy"]) * P["s"] * k
    out = ['<image href="%s" x="%.2f" y="%.2f" width="%.2f" height="%.2f"/>' % (P["src"], ix, iy, iw, ih)]
    for a, b in st["arrows"]:
        (x0, y0), (x1, y1) = T(a), T(b)
        d = math.hypot(x1 - x0, y1 - y0)
        if d < 3:
            continue
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        head = min(4.2, d * 0.5)
        bx, by = x1 - ux * head, y1 - uy * head
        for col, w, g in (("#fff", 2.6, 0.9), ("#E8001C", 1.3, 0.0)):
            out.append('<path d="M%.2f,%.2f L%.2f,%.2f" stroke="%s" stroke-width="%.1f" stroke-linecap="round" fill="none"/>' % (x0, y0, bx, by, col, w))
            out.append('<path d="M%.2f,%.2f L%.2f,%.2f L%.2f,%.2f Z" fill="%s" stroke="%s" stroke-width="%.1f" stroke-linejoin="round"/>' % (
                x1, y1, bx - uy * head * 0.55, by + ux * head * 0.55, bx + uy * head * 0.55, by - ux * head * 0.55, col, col, g * 2 + 0.2))
    placed = []
    for s in st["screws"]:
        for p in s["pts"]:
            x, y = T(p)
            cx, cy = x, y
            for dx, dy in ((0, 0), (5, -3), (-5, -3), (5, 3), (-5, 3), (0, -6), (0, 6), (9, 0), (-9, 0)):
                cx, cy = x + dx, y + dy
                if all(math.hypot(cx - qx, cy - qy) > 4.6 for qx, qy in placed):
                    break
            placed.append((cx, cy))
            if (cx, cy) != (x, y):
                out.append('<path d="M%.2f,%.2f L%.2f,%.2f" stroke="#111" stroke-width="0.25"/><circle cx="%.2f" cy="%.2f" r="0.6" fill="#111"/>' % (x, y, cx, cy, x, y))
            out.append('<circle cx="%.2f" cy="%.2f" r="2.3" fill="#FFD400" stroke="#111" stroke-width="0.35"/>'
                       '<text x="%.2f" y="%.2f" font-size="3.1" font-weight="800" text-anchor="middle">%s</text>' % (cx, cy, cx, cy + 1.1, s["letter"]))
    return '<svg viewBox="0 0 %.2f %.2f" width="%.2fmm" height="%.2fmm">%s</svg>' % (bw, bh, bw, bh, "".join(out))


# ============================================================================= screws at real size
def screw_svg(code):
    """side view in real millimetres"""
    label, d, ln, head = L.SCREWS[code]
    h = 9.0
    cy = h / 2
    g = []
    if head == "nut":
        af = d * 1.85
        pts = [(af / 2 + af / 2 * math.cos(math.radians(60 * k)) * 1.12, cy + af / 2 * math.sin(math.radians(60 * k)) * 1.12) for k in range(6)]
        g.append('<polygon points="%s" fill="#bbb" stroke="#111" stroke-width="0.25"/><circle cx="%.2f" cy="%.2f" r="%.2f" fill="#fff" stroke="#111" stroke-width="0.25"/>'
                 '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="none" stroke="#1F5FD1" stroke-width="0.5"/>' % (" ".join("%.2f,%.2f" % p for p in pts), af / 2, cy, d / 2, af / 2, cy, d / 2 + 0.6))
        return 12.0, h, "".join(g)
    if head == "washer":
        g.append('<circle cx="3.5" cy="%.2f" r="3.5" fill="#bbb" stroke="#111" stroke-width="0.25"/><circle cx="3.5" cy="%.2f" r="1.6" fill="#fff" stroke="#111" stroke-width="0.25"/>' % (cy, cy))
        return 8.0, h, "".join(g)
    if head == "flat":
        hh = d * 0.55
        g.append('<polygon points="0,%.2f 0,%.2f %.2f,%.2f %.2f,%.2f" fill="#999" stroke="#111" stroke-width="0.25"/>' % (cy - d, cy + d, hh, cy + d / 2, hh, cy - d / 2))
        x0, shank, total = hh, ln - hh, ln
    else:
        hh = d if head == "cap" else d * 0.55
        r = d * 0.85 if head == "cap" else d * 0.95
        if head == "cap":
            g.append('<rect x="0" y="%.2f" width="%.2f" height="%.2f" rx="0.4" fill="#999" stroke="#111" stroke-width="0.25"/>' % (cy - r, hh, 2 * r))
        else:
            g.append('<path d="M%.2f,%.2f L%.2f,%.2f C0,%.2f 0,%.2f %.2f,%.2f L%.2f,%.2f Z" fill="#999" stroke="#111" stroke-width="0.25"/>' % (
                hh, cy - r, hh * 0.6, cy - r, cy - r * 0.8, cy + r * 0.8, hh * 0.6, cy + r, hh, cy + r))
        x0, shank, total = hh, ln, hh + ln
    g.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="#ccc" stroke="#111" stroke-width="0.25"/>' % (x0, cy - d / 2, shank, d))
    t = x0 + max(0.0, shank - min(shank, 20.0)) + 0.8
    while t < x0 + shank - 0.4:
        g.append('<path d="M%.2f,%.2f L%.2f,%.2f" stroke="#555" stroke-width="0.18"/>' % (t, cy - d / 2, t + 0.5, cy + d / 2))
        t += 0.75
    return total + 0.5, h, "".join(g)


def screw_row(letter, code, qty):
    w, h, g = screw_svg(code)
    badge = '<span class="badge">%s</span>' % letter if letter else ""
    return ('<div class="srow">%s<span class="sq">×%d</span><svg viewBox="0 0 %.2f %.2f" width="%.2fmm" height="%.2fmm">%s</svg><span class="sl">%s</span></div>' % (
        badge, qty, w, h, w, h, g, E(L.SCREWS[code][0])))


# ============================================================================= part boxes
_thumb = {}


def thumb(key):
    if key not in _thumb:
        folder = KITRAW if key.startswith("kit_") else RAW
        P = save_crop(load(key, folder, (700, 500)), key, margin=8, max_side=360, quality=88)
        _thumb[key] = P["src"]
    return _thumb[key]


def part_box(st):
    cells = []
    for p in st["parts"]:
        cells.append('<div class="pc"><img src="%s"/><div class="pq">×%d</div><div class="pn">%s</div><div class="pk">%s</div></div>' % (
            thumb(p["thumb"]), p["qty"], E(p["name"]), E(p["code"])))
    for x in st["extra"]:
        key = {"T01-port": ("print_T01", "Окно обоймы (в STL)", "T01", 1), "T02": ("print_T02", "Пробка окна", "T02", 1)}[x]
        cells.append('<div class="pc"><img src="%s"/><div class="pq">×%d</div><div class="pn">%s</div><div class="pk">%s</div></div>' % (thumb(key[0]), key[3], E(key[1]), key[2]))
    return '<div class="pbox">%s</div>' % "".join(cells)


def step_html(st, bh, compact):
    scr = "".join(screw_row(s["letter"], s["code"], s["qty"]) for s in st["screws"])
    used = 13.0                                              # number + title row
    n = len(st["parts"]) + len(st["extra"])
    used += 24.0 * max(1, math.ceil(n / 7))
    used += (8.0 * math.ceil(len(st["screws"]) / (1 if any(L.SCREWS[s["code"]][2] > 30 for s in st["screws"]) else 2)) + 2) if st["screws"] else 0
    text_h = 25.0                                            # instruction + check
    ph = max(40.0, bh - used - text_h - 3)
    out = ['<div class="step" style="height:%.1fmm">' % bh,
           '<div class="shead"><div class="sno">%d</div><div class="stitle">%s</div>%s</div>' % (
               st["num"], E(st["title"]), '<div class="glue">клей: %s</div>' % E(st["glue"]) if st["glue"] else ""),
           part_box(st)]
    if scr:
        long = any(L.SCREWS[s["code"]][2] > 30 for s in st["screws"])
        out.append('<div class="sbox%s">%s</div>' % (" long" if long else "", scr))
    out.append('<div class="pic">%s</div>' % picture(st, 188, ph))
    out.append('<div class="txt">%s</div>' % E(st["text"]))
    if st["check"]:
        out.append('<div class="chk"><span>✓</span> %s</div>' % E(st["check"]))
    out.append("</div>")
    return "".join(out)


# ============================================================================= plywood steps: one connection per page
BY_KEY = {s["key"]: s for s in STEPS if s.get("key")}


def zoom_svg(z, bw, bh):
    """close-up render with green rings on the joint points"""
    P = save_flat(z["img"], (z["W"], z["H"]))
    k = min(bw / z["W"], bh / z["H"])
    iw, ih = z["W"] * k, z["H"] * k
    ix, iy = (bw - iw) / 2, (bh - ih) / 2
    out = ['<image href="%s" x="%.2f" y="%.2f" width="%.2f" height="%.2f"/>' % (P, ix, iy, iw, ih)]
    for x, y in z["marks"]:
        if 0 <= x <= z["W"] and 0 <= y <= z["H"]:
            for col, w in (("#fff", 1.5), (GREEN_HEX, 0.8)):
                out.append('<circle cx="%.2f" cy="%.2f" r="2.6" fill="none" stroke="%s" stroke-width="%.1f"/>' % (ix + x * k, iy + y * k, col, w))
    return '<svg viewBox="0 0 %.2f %.2f" width="%.2fmm" height="%.2fmm">%s</svg>' % (bw, bh, bw, bh, "".join(out))


def save_flat(name, size):
    im = load(name, RAW, size)
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
    bg.convert("RGB").save(os.path.join(IMG, name + ".jpg"), quality=90)
    return "img/" + name + ".jpg"


def fit_img(name, bw, bh, key=None):
    P = save_crop(load(name), key or name, margin=10, max_side=900)
    k = min(bw / P["w"], bh / P["h"])
    return '<img src="%s" style="width:%.1fmm;height:%.1fmm"/>' % (P["src"], P["w"] * k, P["h"] * k)


def unit_cards(st):
    return "".join('<div class="uc">%s<div><b>УЗЕЛ из шага %d</b><span>%s</span></div></div>' % (
        fit_img(u["img"], 20, 17, "u_" + u["img"]), u["num"], E(u["label"])) for u in st["units"])


def sentences(t):
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[А-ЯA-Z])", t) if x.strip()]


def lines(t, per):
    return max(1, math.ceil(len(t) / per))


def plate_html(st, avail):
    todo = st["do"] or sentences(st["text"])
    used = 13.0
    out = ['<div class="step plate" style="height:%.1fmm">' % avail,
           '<div class="shead"><div class="sno">%d</div><div class="stitle">%s</div>%s<div class="where %s">%s</div></div>' % (
               st["num"], E(st["title"]), '<div class="glue">клей: %s</div>' % E(st["glue"]) if st["glue"] else "",
               "rob" if st["on_robot"] else "tab", "НА РОБОТЕ" if st["on_robot"] else "НА СТОЛЕ")]
    if st["joint"]:
        out.append('<div class="joint"><div class="jh">Что с чем<br>соединяем</div><div class="jl">%s</div></div>' % "".join(
            '<div><b>%s</b> <i>→</i> <b>%s</b><span>%s</span></div>' % (E(a), E(b), E(how)) for a, b, how in st["joint"]))
        used += max(11.0, 5.6 * len(st["joint"]) + 2.5)
    cells = unit_cards(st) + "".join('<div class="pc"><img src="%s"/><div class="pq">×%d</div><div class="pn">%s</div><div class="pk">%s</div></div>' % (
        thumb(p["thumb"]), p["qty"], E(p["name"]), E(p["code"])) for p in st["parts"])
    if cells:
        slots = len(st["parts"]) + 2.0 * len(st["units"])
        out.append('<div class="pbox">%s</div>' % cells)
        used += 24.0 * max(1, math.ceil(slots / 7)) + 2
    if st["screws"]:
        long = any(L.SCREWS[s_["code"]][2] > 30 for s_ in st["screws"])
        out.append('<div class="sbox%s">%s</div>' % (" long" if long else "", "".join(screw_row(s_["letter"], s_["code"], s_["qty"]) for s_ in st["screws"])))
        used += 8.0 * math.ceil(len(st["screws"]) / (1 if long else 2)) + 2.5
    used += sum(5.0 * lines(t, 98) + 0.4 for t in todo) + 3
    used += (5.0 * lines(st["check"], 105) + 3) if st["check"] else 0
    insets = []
    if st["result"]:
        insets.append(("Должно получиться так", "res", st["result"]))
    insets += [(z["cap"], "zoom", z) for z in st["zooms"]]
    ih = 0.0
    if insets:
        ih = min(54.0, max(36.0, avail - used - 92 - 7))
        used += ih + 7
    ph = max(55.0, avail - used - 2)
    out.append('<div class="pic">%s</div>' % picture(st, 188, ph))
    if insets:
        bw = min(92.0, (188 - 3.0 * (len(insets) - 1)) / len(insets))
        figs = []
        for cap, kind, src in insets:
            body = fit_img(src, bw - 3, ih - 2) if kind == "res" else zoom_svg(src, bw - 3, ih - 2)
            figs.append('<figure class="%s" style="width:%.1fmm"><div style="height:%.1fmm">%s</div><figcaption>%s</figcaption></figure>' % (kind, bw, ih, body, E(cap)))
        out.append('<div class="insets">%s</div>' % "".join(figs))
    out.append('<ol class="do">%s</ol>' % "".join("<li>%s</li>" % E(t) for t in todo))
    if st["check"]:
        out.append('<div class="chk"><span>✓</span> %s</div>' % E(st["check"]))
    out.append("</div>")
    return "".join(out)


def module_cover(m, steps):
    rows = [["<b>%d</b>" % s_["num"], E(s_["title"]), "на роботе" if s_["on_robot"] else "на столе", "☐"] for s_ in steps]
    return ('<div class="mhead wait cover2"><div class="ml">%s</div><div class="mi"><h2>%s</h2>%s<p><b>Цель:</b> %s</p><p><b>Нужно:</b> %s</p><p><b>Кто:</b> %s · <b>время*:</b> %s</p></div></div>'
            '<h3>Вот что получится в конце модуля</h3><div class="mbig">%s</div><h3>Шаги модуля</h3>%s' % (
                m["id"], E(m["t"]), badge(m["status"]), E(m["goal"]), E(m["need"]), E(m["who"]), E(m["time"]),
                big_img(steps[-1]["result"] or "s%02d_a" % steps[-1]["num"], 170, 105, "mc_" + m["id"]), table(["Шаг", "Что делаем", "Где", "✓"], rows, "steps")))


def joint_pages():
    cards = []
    for key, zi, head, text in (
            ("n_join", 0, "1. Шип в паз", "Выступ одной пластины (шип) входит в прямоугольное окно (паз) другой. Шип виден с обратной стороны."),
            ("j_l2", 0, "2. Распорка + два коротких винта", "Две пластины стоят на расстоянии. Между ними печатная распорка. В каждый её конец вкручен свой винт M3×20 через пластину, в свою гайку. Винты не встречаются: в середине распорки пустое отверстие."),
            ("l_shelf", 0, "3. Фанера к шасси", "Отверстия фанеры совпадают с отверстиями швеллера. Винт M3×16 (держи по центру отверстия M4) и гайка M3 nyloc."),
            ("n_garden", 0, "4. Печатная деталь к фанере", "Деталь прижимается к пластине изнутри, винты M3 вкручиваются снаружи.")):
        st = BY_KEY[key]
        cards.append('<div class="jt"><h3>%s</h3>%s<p>%s</p><p class="note">Пример: шаг %d</p></div>' % (
            head, zoom_svg(st["zooms"][zi], 88, 66), text, st["num"]))
    page('<h2>Как соединяется фанера: 4 способа</h2><p>Каждая страница с фанерой отвечает на три вопроса: <b>какую пластину взять</b>, <b>куда она встаёт</b> и <b>чем держится</b> (рамка «Что с чем соединяем»).</p>'
         '<div class="jts">%s</div><h3>Порядок важен</h3><p class="big2">Пластины собираются так: <b>подготовь пластину А → подготовь пластину Б → соедини их</b> (или поставь узел на робота). '
         'Не прикручивай боковины раньше деки и задней рамы: их шипы входят в боковины только сбоку.</p>' % "".join(cards))
    svg = ('<svg viewBox="0 0 90 44" width="180mm" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI, Arial" font-size="2.3">'
           '<rect x="5" y="12" width="4" height="16" fill="#c9a66b" stroke="#111" stroke-width="0.2"/><rect x="76" y="12" width="4" height="16" fill="#c9a66b" stroke="#111" stroke-width="0.2"/>'
           '<rect x="9" y="15" width="67" height="10" fill="#8a5fd6" stroke="#111" stroke-width="0.2"/>'
           '<rect x="9" y="18.3" width="67" height="3.4" fill="#fff"/>'
           '<rect x="19" y="15" width="4.4" height="8.3" fill="#fff" stroke="#111" stroke-width="0.15"/><rect x="61.6" y="15" width="4.4" height="8.3" fill="#fff" stroke="#111" stroke-width="0.15"/>'
           '<rect x="19.2" y="17.2" width="4" height="5.6" fill="#7fa6e8" stroke="#111" stroke-width="0.2"/><rect x="61.8" y="17.2" width="4" height="5.6" fill="#7fa6e8" stroke="#111" stroke-width="0.2"/>'
           '<rect x="2" y="17.2" width="3" height="5.6" fill="#999" stroke="#111" stroke-width="0.2"/><rect x="5" y="18.5" width="20" height="3" fill="#ccc" stroke="#111" stroke-width="0.2"/>'
           '<rect x="80" y="17.2" width="3" height="5.6" fill="#999" stroke="#111" stroke-width="0.2"/><rect x="60" y="18.5" width="20" height="3" fill="#ccc" stroke="#111" stroke-width="0.2"/>'
           '<path d="M25.5 29 H59.5" stroke="#E8001C" stroke-width="0.4"/><path d="M25.5 27.8 V30.2 M59.5 27.8 V30.2" stroke="#E8001C" stroke-width="0.4"/>'
           '<text x="42.5" y="33" text-anchor="middle" fill="#E8001C" font-weight="700">пусто 35 мм: так и задумано</text>'
           '<text x="2" y="9">пластина 4 мм</text><text x="88" y="9" text-anchor="end">пластина 4 мм</text>'
           '<text x="14" y="41" text-anchor="middle">винт M3×20</text><text x="21.2" y="12.5" text-anchor="middle">гайка</text>'
           '<text x="64" y="41" text-anchor="middle">винт M3×20</text><text x="63.8" y="12.5" text-anchor="middle">гайка</text>'
           '<text x="42.5" y="9" text-anchor="middle" font-weight="700">распорка 67 мм (печать)</text></svg>')
    page('<h2>Как работает распорка (разрез)</h2><p>Распорка M04 — пластиковый стержень Ø10 с отверстием Ø3.4 по всей длине и двумя боковыми гнёздами под гайки (по 10 мм от каждого конца).</p>' + svg +
         '<ol class="big"><li>В гнездо вставь гайку M3 nyloc нейлоном к середине распорки. Гнёзда у распорки симметричны, щель гнезда — сбоку.</li>'
         '<li>Через пластину вкрути винт M3×20: он проходит 4 мм фанеры и 16 мм распорки и заходит в гайку.</li>'
         '<li>То же с другого конца — отдельным винтом и отдельной гайкой.</li>'
         '<li>Винты не встречаются: в середине распорки остаётся 35 мм пустого отверстия (67 − 2 × 16). Это нормально: пластины держит сама распорка, а не длинный винт.</li>'
         '<li>Нет гайки в гнезде — винт просто проходит в пустоту и ничего не держит. Если пластина «болтается», сначала проверь гайки.</li></ol>'
         '<p class="note">Затягивай до касания и ещё четверть оборота: распорка пластиковая.</p>')
    rows = []
    for info in L.PARTS:
        m_ = re.match(r"(F[14]-\d\d)$", info["code"])
        if not m_:
            continue
        code = info["code"]
        links = []
        for st in STEPS:
            for a, b, how in st["joint"]:
                if re.match(r"(Вал|вал|41-|Хабы|Серво|Мотор|Батарея)", a):
                    continue
                names = a + " " + b
                short = code.split("-")[1]
                if code in names or re.search(r"%s/%s\b" % (code[:-3], short), names):
                    links.append("<b>шаг %d</b>: %s → %s, %s" % (st["num"], E(a), E(b), E(how)))
        th = ""
        for st in STEPS:
            for p_ in st["parts"]:
                if p_["code"] == code:
                    th = '<img src="%s"/>' % thumb(p_["thumb"])
        rows.append([th, "<b>%s</b><br>%s" % (code, E(info["name"])), "<br>".join(links) or "—"])
    sheets, used = [[]], 0.0
    for r in rows:                                    # paginate by estimated row height (mm)
        h = max(20.0, 3.9 * (r[2].count("<br>") + 1 + sum(len(x) > 105 for x in r[2].split("<br>"))) + 4)
        if sheets[-1] and used + h > 245:
            sheets.append([]); used = 0.0
        sheets[-1].append(r); used += h
    for k, part in enumerate(sheets, 1):
        page('<h2>Карта фанеры: куда идёт каждая деталь (%d/%d)</h2>' % (k, len(sheets))
             + table(["", "Деталь", "С чем соединяется и на каком шаге"], part, "plymap"))


# ============================================================================= pages
GREEN_HEX = "#00A81F"
PG = []


def page(body, sec=""):
    PG.append((body, sec))


def big_img(name, bw, bh, key=None):
    P = save_crop(load(name), key or name, margin=10)
    k = min(bw / P["w"], bh / P["h"])
    return '<img src="%s" style="width:%.1fmm;height:%.1fmm;display:block;margin:0 auto"/>' % (P["src"], P["w"] * k, P["h"] * k)


def badge(status):
    return '<span class="st now">МОЖНО СЕЙЧАС</span>' if status == "now" else '<span class="st wait">ЖДЁТ ФАНЕРУ</span>'


def table(head, rows, cls=""):
    return '<table class="t %s"><tr>%s</tr>%s</table>' % (cls, "".join("<th>%s</th>" % h for h in head),
                                                           "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows))


def cut_plan():
    """every shaft piece is cut from a shaft of the REV kit (REV-45-3529): 75 / 90 / 135 / 400 mm"""
    bars = L.shaft_plan()
    rows = []
    for k, bar in enumerate(bars, 1):
        cells = " ".join('<span class="cut">%g мм<br><small>%s</small></span>' % (ln, E(L.SHAFT_KEYS.get(nm, nm))) for ln, nm in bar["p"])
        src = "%s · %d мм" % (bar["pn"], bar["len"])
        if bar["buy"]:
            src += "<br><b>докупить</b>"
        rows.append([str(k), src, cells, "остаток %.0f мм" % bar["left"], "☐"])
    pieces = [(ln, nm) for bar in bars for ln, nm in bar["p"]]
    return bars, table(["№", "Какой прут взять", "Отрежь по порядку (на каждый рез +2 мм)", "", "Готово"], rows, "cuts"), pieces


def kitlabel(k, v):
    t = "%s × %d" % (E(L.SCREWS[k][0]), v)
    if k in L.KIT_SCREWS:
        return t
    return t + (" <b>(спилить)</b>" if k in L.TRIMMED else " <b>докупить</b>")


def front_pages():
    page('<div class="cover"><div class="ct"><span>Team Pulsar <b>#38924</b></span><span>FTC 2026–2027 BIOBUZZ™</span></div>'
         '<h1>Собираем робота<br>по шагам</h1><div class="sub">Pulsar V2.6 — только набор REV + печать</div>%s'
         '<div class="big">Не нужно понимать всего робота. Открой один шаг, возьми детали из рамки и сделай только его.</div></div>' % big_img("robot_front", 186, 165, "cover"))
    legend = [("1", "Номер шага", "Делай шаги по порядку. Не перескакивай."),
              ("▭", "Рамка деталей", "Сначала положи на стол всё из рамки: картинка, <b>×сколько</b>, код. Код написан на самой детали."),
              ("A", "Рамка винтов", "Винты нарисованы <b>в натуральную величину</b>: положи свой винт на рисунок и сравни длину (только под головкой)."),
              ('<span class="badge">A</span>', "Жёлтый кружок", "Сюда идёт винт с этой буквой."),
              ('<span class="grn"></span>', "Зелёная обводка", "Это новая деталь этого шага. Бледные детали уже стоят."),
              ('<span class="arr">➜</span>', "Красная стрелка", "Куда двигать деталь."),
              ("✓", "Проверка", "Пока проверка не получилась, дальше не идём. Позови наставника."),
              ('<span class="jico">→</span>', "Что с чем соединяем", "Рамка вверху страницы с фанерой: какая деталь к какой и чем крепится."),
              ('<span class="uico">УЗЕЛ</span>', "Готовый узел", "То, что вы уже собрали раньше. Возьмите его: номер шага написан на карточке."),
              ('<span class="grn"></span>', "Крупный план", "Маленькая картинка внизу: место соединения вблизи. Зелёные кольца — точки, которые надо проверить."),
              ("⌂", "На столе / на роботе", "Метка справа вверху: где делать этот шаг.")]
    page('<h2>Как читать эту инструкцию</h2>' + table(["", "Что это", "Что делать"], [[a, "<b>%s</b>" % b, c] for a, b, c in legend], "legend")
         + '<h3>Пять правил билдера</h3><ol class="big"><li>Один шаг — вся команда смотрит на одну страницу.</li><li>Один человек читает вслух, второй берёт детали, третий собирает. Потом меняетесь.</li>'
           '<li>Винт сначала закрути рукой на 2 оборота, потом инструментом. Не идёт — не дави, проверь длину.</li><li>В пластик и фанеру затягивай до упора и ещё чуть-чуть. Не со всей силы.</li>'
           '<li>Любые провода и батарея — только при выключенном питании.</li></ol>'
         + '<h3>Что за винты</h3><div class="sbox legend3">%s</div>%s<p class="note">Страницу печатать в масштабе 100 %%, тогда рисунки винтов совпадут с настоящими.</p>'
         % ("".join(screw_row("", c, 1) for c in ("M3x8", "M3x16", "M3x20", "M3x35", "N3", "M3x10", "M3x11")), "") + '<p class="note">Весь крепёж — из набора REV V3.1: M3×8, M3×16, M3×20, M3×35, гайка M3 nyloc. <b>M3×10</b> и <b>M3×11</b> делаются из M3×16 (спилить, см. «Подготовь крепёж»). Докупать ничего не нужно.</p>')
    # architecture
    chain = [("1", "Интейк", "6 валов с колёсами забирают шарик с пола и поднимают его"), ("2", "Коридор", "рампа и стенки ведут шарик вверх, в центр робота"),
             ("3", "Затвор", "серво держит шарик и отпускает по команде"), ("4", "Турель", "печатное кольцо скольжения поворачивает всё, что стоит сверху"),
             ("5", "Шутер", "два мотора крутят маховики и выбрасывают шарик; капюшон задаёт угол")]
    flow = "".join('<div class="fl"><b>%s</b><span>%s</span><small>%s</small></div>%s' % (n, t, d, '<div class="dn">↓</div>' if n != "5" else "") for n, t, d in chain)
    mods = "".join('<div class="mc %s"><b>%s</b><span>%s</span><small>%s</small></div>' % (m["status"], m["id"], E(m["t"]), E(m["goal"])) for m in L.MODULES)
    page('<h2>Как устроен робот</h2><div class="two"><div>%s</div><div>%s</div></div>'
         '<h3>Робот = %d модулей</h3><div class="mods">%s</div><p class="note"><span class="st now">зелёные</span> можно собрать на столе уже сейчас · '
         '<span class="st wait">оранжевые</span> собираются, когда придёт фанера. Порядок после фанеры: J → K → L → M → N → O → P → Q → R → S.</p>' % (
             flow, big_img("robot_rear", 92, 100, "arch"), len(L.MODULES), mods))
    joint_pages()
    # without plywood
    rows = []
    for m in L.MODULES:
        if m["status"] == "now":
            first = next(s["num"] for s in STEPS if s["mod"] == m["id"])
            rows.append(["<b>%s</b>" % m["id"], E(m["t"]), E(m["who"]), E(m["need"]), E(m["time"]), "шаг %d" % first, "☐"])
    other = [["1", "Проверить боковину и полку на настоящем шасси по бумажным шаблонам F4-01 и F4-10", "наставник + билдер", "шаблоны 1:1", "30 мин"],
             ["2", "<b>Отправить фанеру в мастерскую</b>: архив Pulsar_V2.4_DXF_dlya_masterskoy.zip. Раньше отправите — раньше начнём J…S", "капитан", "после проверки п.1", "—"],
             ["3", "Нарезать все валы по таблице резки и подписать скотчем", "Билдер 1", "валы набора 75/90/135/400 мм — всё из набора, ножовка, тиски", "1 час"],
             ["4", "Отлить колёса Gecko (если есть силикон 30A)", "Билдер 2", "форма G11–G15, сердечники G01", "несколько дней"],
             ["5", "Собрать картонного робота: вся сборка J…S в картоне, это тренировка", "все", "шаблоны, картон, клей", "2–3 занятия"],
             ["6", "Подписать провода и разложить крепёж по пакетам модулей", "Билдер 3", "малярный скотч, зип-пакеты", "40 мин"],
             ["7", "Проверить моторы и серво с Control Hub по таблице портов", "программист", "стр. «Порты»", "1 час"]]
    page('<h2>Фанеры нет? Работа есть</h2><h3>Модули на столе (делайте в таком порядке, как приедут напечатанные детали)</h3>%s'
         '<h3>Параллельные дела без инструкции по шагам</h3>%s' % (
             table(["Мод.", "Что собрать", "Кто", "Что нужно", "Время*", "Начало", "✓"], rows),
             table(["№", "Дело", "Кто", "Что нужно", "Время*"], other)) + '<p class="note">* Время — оценка для новичков, не замер.</p>')
    prints = [["День 1", "T04, T09 (проба посадок вала и винта)", "—", "если не садится — остановить печать и позвать инженера"],
              ["День 1–2", "T08-L, T08-R, T09 ×4", "A", ""], ["День 2", "T15, T16, M01", "D, E", ""],
              ["День 2–3", "T01A, T01B, T03 (долгая печать)", "C", "кольцо скольжения: 100 % / класс A, без brim"], ["День 3", "P10, P11, M05, P06", "F, H", "PLA"],
              ["День 4", "P03, P04, P05", "I", "PLA: плита красный + синий, вставки цифр белые"], ["День 4–5", "G01, форма G11–G15", "колёса", ""],
              ["День 5", "M04 ×12 (распорки с гнёздами под гайки), M08 ×4 (звёздочки)", "J, K", "сначала одну M08 — проверить посадку на вал"],
              ["Потом", "T06, T07, T10–T14, M02, M03, M05–M07, P01, P02, P07–P09", "J…S", "успеют до фанеры"]]
    page('<h2>Что печатать в первую очередь (Bambu Lab A1)</h2>' + table(["Когда", "Файлы из папки «3D печать FTC»", "Для модуля", "Заметка"], prints)
         + '<h2>Картонный робот</h2><ol class="big"><li>Напечатайте <b>Pulsar_V2.4_shablony_1x1_A4.pdf</b> в масштабе 100 %. Проверьте линейкой контрольную линию 100 мм.</li>'
           '<li>Склейте листы, наклейте на картон, вырежьте. Код F4-… напишите на каждой детали.</li><li>Пройдите шаги модулей J, L, M, N, O, P с картонными деталями: вставьте шипы в пазы, примерьте к шасси.</li>'
           '<li>Не лейте клей: картонного робота нужно уметь разобрать. Тяжёлые детали (моторы, хабы) на картон не ставьте — подложите коробку.</li>'
           '<li>Всё, что не сошлось, запишите: покажете инженеру до заказа фанеры.</li></ol>'
           '<p class="note">Картон не равен фанере: он толще или мягче, поэтому тугие пазы на картоне — ещё не ошибка модели. Отверстия под раму шасси должны совпадать точно.</p>')
    # hardware bags
    bags = collections.OrderedDict()
    for st in STEPS:
        for s in st["screws"]:
            bags.setdefault(st["mod"], collections.Counter())[s["code"]] += s["qty"]
    total = collections.Counter()
    rows = []
    for m, c in bags.items():
        total.update(c)
        rows.append(["<b>Пакет %s</b><br><small>%s</small>" % (m, E(MOD[m]["t"])), ", ".join(kitlabel(k, v) for k, v in sorted(c.items())), "☐"])
    rows.append(["<b>ВСЕГО</b>", ", ".join(kitlabel(k, v) for k, v in sorted(total.items())), ""])
    page('<h2>Пакеты крепежа — как в LEGO</h2><p>Один модуль = один подписанный пакет. Берите запас 2–3 штуки каждого размера.</p>' + table(["Пакет", "Что положить", "✓"], rows, "bags")
         + '<p class="note">Весь крепёж — из набора REV V3.1. <b>(спилить)</b> — M3×16 из набора, укороченный до 10 или 11 мм. Расход: M3×8 — %d из 504, M3×16 — %d + %d под спил из 100, M3×20 — %d из 100, M3×35 — %d из 50, гайки M3 nyloc — %d из 500.</p>'
         % (total["M3x8"], total["M3x16"], total["M3x10"] + total["M3x11"], total["M3x20"], total["M3x35"], total["N3"]) + '<p class="note">Ещё из набора: центральные винты серво, липучка, стяжки, хирургическая трубка, проставки 5 мм hex, хомуты валов.</p>')
    cons = [[E(a), E(b)] for a, b in L.CONSUMABLES]
    page('<h2>Набор REV V3.1: всё из набора</h2>'
         '<p>Мануал собран под <b>REV FTC Starter Kit V3.1 (REV-45-3529)</b>, уже вырезанную фанеру и печать PLA/PETG. <b>Докупать ничего не нужно.</b> Кроме набора у команды есть: %s.</p>'
         '<h3>Расходники и инструмент (не детали робота)</h3>%s'
         '<h3>Что сделано вместо деталей, которых нет в наборе</h3><ul class="big">'
         '<li><b>Кольцо турели</b> — без стальных шариков: печатный подшипник скольжения T01A + T01B + T03, 8 винтов M3×20 с гайками.</li>'
         '<li><b>Стяжки M3×75/M3×80</b> → распорки M04 Ø10 с гнёздами под гайки: по винту <b>M3×20</b> с каждой стороны.</li>'
         '<li><b>Потайные M3×10</b> (Core Hex) → <b>M3×16, спиленные до 11 мм</b>; подшипник деки ставится бортиком вниз.</li>'
         '<li><b>M3×10</b> (моторы шутера) → <b>M3×16, спиленные до 10 мм</b>.</li>'
         '<li><b>Валы:</b> все режутся из валов набора. Валы T1 и T2 — из двух половин, стык внутри сердечника колеса Gecko, хомуты 41-1327. Вал шестерни турели — целый вал 75 мм (метчик не нужен).</li>'
         '<li><b>Звёздочки 10T:</b> 8 из набора + 4 печатные M08.</li>'
         '<li><b>Шайбы M3</b> → проставки 5 мм hex 1.5 мм из набора (41-1325); упорная шайба шестерни → проставки 3 + 1.5 мм.</li>'
         '<li><b>Качалки серво:</b> затвор — двойной рычаг 41-1820 из набора, Garden и капюшон — качалки 41-1828.</li>'
         '<li>Винты M4 к шасси → <b>M3×16 + гайка M3 nyloc</b>. Ось Garden M5×25 → <b>M3×35 + гайка M3</b> в кусочке <b>хирургической трубки</b> (REV-41-1163).</li>'
         '<li>Подшипников 41-1326 в наборе 24, нужно 27 → 3 <b>длинных 41-1329</b> в пластину F4-03.</li></ul>'
         '<p class="note">Сверка с листами набора — в файле Pulsar_V2.6_Kit_BOM_Check.pdf.</p>' % (E(L.EXTRA_OWNED), table(["Что", "Для чего"], cons)))
    stock, cuttab, pieces = cut_plan()
    page('<h2>Резка валов и подготовка винтов</h2><p>Всего <b>%d отрезков</b> из <b>%d валов</b> (REV-41-1347 75 мм, 41-1348 90 мм, 41-1349 135 мм, 41-1362 400 мм). Все — из набора, докупать не нужно. Размечай маркером, режь ножовкой по металлу в тисках, торец зачисти напильником.</p>' % (len(pieces), len(stock))
         + cuttab + '<ul class="big"><li>Каждый отрезок сразу подпиши кусочком скотча: название и длина.</li>'
                    '<li><b>Вал шестерни турели — целый вал 75 мм</b>: не резать, в обоих торцах уже есть резьба M3.</li>'
                    '<li><b>Валы T1 и T2 — из двух половин.</b> Резьба M3 нужна только в наружном торце каждой половины: режь так, чтобы заводской конец остался снаружи.</li>'
                    '<li>Измерь два раза, режь один раз. Допуск ±0.5 мм.</li></ul>')
    page('<h2>Подготовь крепёж: M3×10 и M3×11 из M3×16</h2><p>В наборе REV нет винтов M3×10 и M3×11. M3×10 нужен <b>12 раз</b> (моторы шутера, модуль A), M3×11 — <b>6 раз</b> (Core Hex к деке, модуль M). Берём M3×16 из набора (REV-41-1360) и укорачиваем.</p>'
         '<div class="sbox">%s%s%s</div><p class="note">Рисунки в натуральную величину: печатай страницу в масштабе 100 %%. Лишние 5–6 мм — на конце резьбы, головка остаётся.</p>'
         '<ol class="big"><li>Возьми 18 винтов <b>M3×16</b> из набора.</li>'
         '<li>Закрути винт в гайку M3 и зажми гайку в тисках, винт торчит вверх. Отметь маркером 10 мм (12 винтов) или 11 мм (6 винтов) под головкой.</li>'
         '<li>Отпили лишнее ножовкой по металлу. Разложи M3×10 и M3×11 по разным пакетам.</li>'
         '<li>Срез зачисти напильником и прогони гайку через резьбу туда-обратно: гайка должна сходить без усилия.</li>'
         '<li>Приложи к рисунку: длина под головкой 10 или 11 мм.</li></ol>'
         '<p class="note">M3×16 в наборе 100 шт.: 18 уходят под спил, 76 нужны как есть — запас 6 шт.</p>' % (screw_row("", "M3x16", 18), screw_row("", "M3x10", 12), screw_row("", "M3x11", 6)))
    gk = []
    for f, cap in (("Gecko_mould_how_it_stands.png", "Форма в сборе"), ("Gecko_wheel_result.png", "Готовое колесо")):
        p = os.path.join(ROOT, "docs", f)
        if os.path.exists(p):
            im = Image.open(p).convert("RGB"); im.thumbnail((900, 700)); im.save(os.path.join(IMG, f[:-4] + ".jpg"), quality=88)
            gk.append('<figure><img src="img/%s.jpg"/><figcaption>%s</figcaption></figure>' % (f[:-4], cap))
    page('<h2>Колёса Gecko (28 штук) — можно без фанеры</h2><div class="two">%s</div>' % "".join(gk)
         + '<ol class="big"><li>Напечатай сердечники (G01) и форму (G11–G15). Внутренние поверхности формы отшлифуй P600 и смажь разделителем.</li>'
           '<li>Сердечник на шестигранный штифт основания → 9 вкладышей на штифты → две половины обечайки на 4 винта M3 с гайками → крышка.</li>'
           '<li>Смешай двухкомпонентный силикон 30A (≈ 20 г на колесо) по инструкции банки. Перчатки обязательны, делать с наставником.</li>'
           '<li>Лей тонкой струёй в большое отверстие, пока силикон не выйдет в маленькие. Сутки при 20–25 °C.</li>'
           '<li>Разбери форму, срежь литник. Первое колесо — пробное: покажи наставнику, потом лей остальные.</li></ol>'
           '<p class="note">Одна форма даёт одно колесо в сутки. Для 28 колёс напечатайте 3–4 формы.</p>')


def end_pages():
    ports = [["Control Hub", "Моторы 0–3", "колёса: уже подключены — запишите, какой порт у какого колеса"], ["Expansion Hub", "Мотор 0", "intake (интейк)"],
             ["Expansion Hub", "Мотор 1", "shooterL"], ["Expansion Hub", "Мотор 2", "shooterR"], ["Expansion Hub", "Мотор 3", "turret (Core Hex, с кабелем энкодера)"],
             ["Control Hub", "Серво 0", "hood — ход 12°"], ["Control Hub", "Серво 1", "gate — ход 90°"], ["Control Hub", "Серво 2", "garden — ход 132°"],
             ["Control Hub", "USB 2.0", "камера C270"]]
    page('<h2>Порты (предложение — согласуйте с программистом)</h2>' + table(["Хаб", "Порт", "Что подключить (имя в конфигурации)"], ports)
         + '<p class="note">Порты в модели не заданы: это предложенная раскладка. Если программист выберет другую — исправьте таблицу ручкой.</p>'
         + '<h2>Проверка перед первым включением</h2><ul class="check"><li>Все колёса интейка и маховики крутятся от руки без стука.</li><li>Турель от руки доходит до обоих упоров; провода не натягиваются.</li>'
           '<li>Серво запрограммированы: Garden 132°, затвор 90°, капюшон 12°.</li><li>Выключатель стоит между батареей и Control Hub.</li><li>Все гайки затянуты, нет торчащих острых винтов.</li>'
           '<li>Габариты помещаются в куб 457 мм (расчёт модели: 452 × 444 × 421 мм).</li><li>Обе таблички одного цвета альянса.</li></ul>')


def modules_pages():
    done_wait_banner = False
    order = L.MODULES
    for m in order:
        steps = [s for s in STEPS if s["mod"] == m["id"]]
        if m["status"] == "wait" and not done_wait_banner:
            page('<div class="stop"><div class="big1">СТОП</div><h2>Дальше нужна фанера</h2><p>Модули J–S начинайте, когда фанера пришла, проверена и обработана:</p>'
                 '<ol class="big"><li>Разложить детали по кодам F4-… и F1-…, сверить с листом комплектации в ТЗ.</li><li>Приложить боковину к шасси: все 8 отверстий совпадают.</li>'
                 '<li>Проверить посадку подшипника в отверстие Ø9 и шипа в паз.</li><li>Снять нагар шкуркой P180–P240 (пазы и отверстия Ø9 не шлифовать).</li>'
                 '<li>Зенковка 6 отверстий деки F4-05 больше не нужна (V2.6); если уже сделана — ничего страшного.</li><li>Проверить F4-02 и F4-04: заднее нижнее отверстие распорки должно быть на новом месте (изменение 29.11.2026). Если детали вырезаны по старым файлам, просверлить Ø3.4 на 10 мм ближе к переду и на 3 мм ниже старого отверстия, старое оставить пустым.</li><li>Покрасить (по желанию), высушить сутки плоско.</li></ol>'
                 '<p>Пока фанеры нет — пройдите эти модули на картонном роботе.</p></div>')
            done_wait_banner = True
        head = ('<div class="mhead %s"><div class="ml">%s</div><div class="mi"><h2>%s</h2>%s<p><b>Цель:</b> %s</p><p><b>Нужно:</b> %s</p><p><b>Кто:</b> %s · <b>время*:</b> %s · <b>шаги %d–%d</b></p></div>'
                '<div class="mimg">%s</div></div>' % (m["status"], m["id"], E(m["t"]), badge(m["status"]), E(m["goal"]), E(m["need"]), E(m["who"]), E(m["time"]),
                                                     steps[0]["num"], steps[-1]["num"], big_img("mod_" + m["id"], 60, 40)))
        sec = "Модуль %s · %s" % (m["id"], m["t"])
        if m["status"] == "wait":
            page(module_cover(m, steps), sec)
            for s_ in steps:
                page(plate_html(s_, 270), sec)
            continue
        queue = list(steps)
        first = True
        while queue:
            avail = 266 - (49 if first else 0)
            s = queue.pop(0)
            body = head if first else ""
            small = not s["big"] and len(s["screws"]) <= 2
            if not first and small and queue and not queue[0]["big"] and len(queue[0]["screws"]) <= 2:
                s2 = queue.pop(0)
                h = avail / 2 - 2
                body += step_html(s, h, True) + step_html(s2, h, True)
            else:
                body += step_html(s, avail if (s["big"] or len(s["screws"]) > 2 or first) else 150, False)
            page(body, sec)
            first = False


CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: "Segoe UI", Arial, sans-serif; color: #111; }
.page { width: 210mm; height: 297mm; padding: 9mm 11mm 0 11mm; position: relative; overflow: hidden; page-break-after: always; }
.hdr { display: flex; justify-content: space-between; font-size: 8.5pt; color: #666; border-bottom: 0.3mm solid #bbb; padding-bottom: 1mm; margin-bottom: 2mm; }
.ftr { position: absolute; bottom: 4mm; left: 11mm; right: 11mm; display: flex; justify-content: space-between; font-size: 8pt; color: #777; }
h1 { font-size: 36pt; line-height: 1.05; margin: 8mm 0 2mm; } h2 { font-size: 18pt; margin: 2mm 0 2mm; } h3 { font-size: 12.5pt; margin: 4mm 0 1.5mm; }
p, li { font-size: 10.5pt; line-height: 1.35; margin: 1mm 0; } ol.big li, ul.big li { font-size: 11.5pt; margin-bottom: 1.5mm; }
.note { font-size: 9pt; color: #555; }
.cover .ct { display: flex; justify-content: space-between; border-bottom: 0.7mm solid #111; padding-bottom: 2mm; font-size: 13pt; }
.cover .sub { color: #6A34D6; font-weight: 700; font-size: 16pt; margin-bottom: 4mm; } .cover .big { font-size: 14pt; text-align: center; margin-top: 4mm; font-weight: 600; }
table.t { border-collapse: collapse; width: 100%; font-size: 9.6pt; } table.t th { text-align: left; background: #eee; border-bottom: 0.5mm solid #111; padding: 1.2mm 1.5mm; }
table.t td { border-bottom: 0.2mm solid #ccc; padding: 1.4mm 1.5mm; vertical-align: middle; }
table.legend td { padding: 0.7mm 1.5mm; } table.legend td:first-child { width: 16mm; text-align: center; font-size: 17pt; font-weight: 800; }
.grn { display: inline-block; width: 9mm; height: 9mm; border: 1mm solid #00c828; border-radius: 2mm; background: #ddd; } .arr { color: #E8001C; }
.badge { display: inline-block; width: 5.4mm; height: 5.4mm; line-height: 5mm; border-radius: 50%; background: #FFD400; border: 0.35mm solid #111; font-size: 9pt; font-weight: 800; text-align: center; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; align-items: center; } figure { margin: 0; } figure img { width: 100%; max-height: 75mm; object-fit: contain; } figcaption { font-size: 9pt; text-align: center; color: #555; }
.fl { border: 0.4mm solid #111; border-radius: 2mm; padding: 1.2mm 2mm; } .fl b { background: #6A34D6; color: #fff; border-radius: 50%; display: inline-block; width: 6mm; height: 6mm; text-align: center; margin-right: 2mm; }
.fl span { font-weight: 800; } .fl small { display: block; font-size: 8.8pt; color: #444; } .dn { text-align: center; font-size: 12pt; line-height: 1; }
.mods { display: grid; grid-template-columns: repeat(5, 1fr); gap: 1.5mm; } .mc { border-radius: 2mm; padding: 1mm 1.5mm; border: 0.5mm solid; min-height: 19mm; }
.mc.now { background: #E6F7E6; border-color: #1E9E33; } .mc.wait { background: #FFF0DD; border-color: #E07800; } .mc b { font-size: 15pt; margin-right: 1.5mm; } .mc span { font-weight: 800; font-size: 9.5pt; } .mc small { display: block; font-size: 8pt; }
.st { display: inline-block; font-size: 8.5pt; font-weight: 800; padding: 0.4mm 2mm; border-radius: 1.5mm; color: #fff; } .st.now { background: #1E9E33; } .st.wait { background: #E07800; }
.mhead { display: flex; gap: 3mm; border: 0.7mm solid; border-radius: 3mm; padding: 1mm 3mm; height: 46mm; margin-bottom: 3mm; overflow: hidden; } .mhead.now { border-color: #1E9E33; background: #F1FBF1; } .mhead.wait { border-color: #E07800; background: #FFF8EE; }
.mhead .ml { font-size: 54pt; font-weight: 900; line-height: 1; width: 19mm; } .mhead .mi { flex: 1; } .mhead h2 { margin: 0 0 1mm; } .mhead p { font-size: 9.6pt; } .mimg { width: 64mm; align-self: center; }
.step { position: relative; margin-bottom: 2mm; overflow: hidden; } .shead { display: flex; align-items: center; gap: 3mm; border-top: 0.6mm solid #111; padding-top: 1mm; }
.sno { font-size: 30pt; font-weight: 900; line-height: 1; min-width: 17mm; } .stitle { font-size: 13.5pt; font-weight: 800; flex: 1; } .glue { font-size: 9pt; font-weight: 700; background: #FFE9A8; border-radius: 1.5mm; padding: 0.6mm 2mm; }
.pbox { display: flex; flex-wrap: wrap; gap: 1.5mm; background: #EAF2FF; border: 0.4mm solid #7FA6E8; border-radius: 2mm; padding: 1mm 1.5mm; margin: 1mm 0; }
.pc { width: 24.6mm; position: relative; text-align: center; } .pc img { width: 100%; height: 12.5mm; object-fit: contain; } .pq { position: absolute; left: 0; top: 0; font-size: 11pt; font-weight: 900; }
.pn { font-size: 6.8pt; line-height: 1.1; } .pk { font-size: 7.4pt; font-weight: 800; color: #6A34D6; }
.sbox { display: grid; grid-template-columns: 1fr 1fr; column-gap: 4mm; border: 0.4mm solid #999; border-radius: 2mm; padding: 0.4mm 2mm; margin-bottom: 1mm; } .sbox.long { grid-template-columns: 1fr; }
.sbox.long .srow:nth-child(n) { } .srow { display: flex; align-items: center; gap: 2mm; height: 8mm; } .sq { font-weight: 900; font-size: 11pt; width: 9mm; } .sl { font-size: 8.6pt; font-weight: 700; white-space: nowrap; }
.sbox.legend3 { grid-template-columns: 1fr 1fr 1fr; column-gap: 2mm; } .pic { display: flex; justify-content: center; } .txt { font-size: 11pt; line-height: 1.3; font-weight: 600; } .chk { font-size: 9.5pt; background: #EEF9EE; border-left: 1.2mm solid #1E9E33; padding: 0.6mm 2mm; margin-top: 1mm; } .chk span { font-weight: 900; color: #1E9E33; }
.cut { display: inline-block; border: 0.35mm solid #111; border-radius: 1mm; padding: 0.5mm 2mm; margin: 0.4mm; font-weight: 800; font-size: 9.5pt; text-align: center; } .cut small { font-weight: 400; font-size: 7.5pt; }
.stop { text-align: left; padding-top: 20mm; } .stop .big1 { font-size: 72pt; font-weight: 900; color: #E07800; }
ul.check { list-style: none; padding: 0; } ul.check li::before { content: "☐ "; font-size: 13pt; }
.where { font-size: 9pt; font-weight: 900; border-radius: 1.5mm; padding: 0.8mm 2.2mm; color: #fff; } .where.tab { background: #5B6B82; } .where.rob { background: #6A34D6; }
.joint { display: flex; gap: 3mm; border: 0.6mm solid #6A34D6; background: #F4EFFF; border-radius: 2mm; padding: 0.8mm 2mm; margin: 1mm 0; }
.joint .jh { font-size: 8pt; font-weight: 800; color: #6A34D6; width: 20mm; line-height: 1.15; align-self: center; } .joint .jl { flex: 1; } .joint .jl div { font-size: 10pt; line-height: 5.4mm; white-space: nowrap; }
.joint .jl i { font-style: normal; font-weight: 900; color: #E8001C; } .joint .jl span { margin-left: 3mm; color: #333; font-size: 9pt; }
.uc { width: 50.5mm; display: flex; align-items: center; gap: 1mm; background: #fff; border: 0.4mm dashed #6A34D6; border-radius: 1.5mm; padding: 0.5mm 1mm; } .uc b { display: block; font-size: 7.6pt; color: #6A34D6; } .uc span { font-size: 7.4pt; line-height: 1.15; display: block; }
.insets { display: flex; justify-content: center; gap: 3mm; margin: 0.5mm 0 1mm; } .insets figure { border: 0.4mm solid #999; border-radius: 2mm; overflow: hidden; } .insets figure.zoom { border-color: #00A81F; border-width: 0.6mm; }
.insets figure div { display: flex; align-items: center; justify-content: center; } .insets figure img { width: auto; max-height: none; } .insets figcaption { font-size: 8.4pt; font-weight: 700; color: #222; background: #f1f1f1; line-height: 4.6mm; }
ol.do { margin: 0.5mm 0; padding-left: 6mm; } ol.do li { font-size: 10.6pt; font-weight: 600; line-height: 5mm; margin: 0 0 0.4mm; }
.mhead.cover2 { height: auto; padding: 2mm 3mm; } .mbig { height: 108mm; display: flex; align-items: center; justify-content: center; }
table.steps td { padding: 0.9mm 1.5mm; }
.jts { display: grid; grid-template-columns: 1fr 1fr; gap: 3mm; } .jt { border: 0.4mm solid #00A81F; border-radius: 2mm; padding: 0 2mm 1mm; } .jt h3 { margin: 1mm 0; } .big2 { font-size: 12pt; }
table.plymap { font-size: 8.4pt; } table.plymap td:first-child { width: 28mm; } table.plymap td:first-child img { width: 27mm; height: 17mm; object-fit: contain; } table.plymap td:nth-child(2) { width: 34mm; }
.jico { color: #6A34D6; } .uico { font-size: 9pt; border: 0.4mm dashed #6A34D6; color: #6A34D6; padding: 0.5mm 1mm; border-radius: 1mm; }
"""


def build():
    front_pages()
    modules_pages()
    end_pages()
    n = len(PG)
    out = []
    for k, (body, sec) in enumerate(PG, 1):
        head = "" if k == 1 else '<div class="hdr"><span>Pulsar V2.6 · Собираем робота по шагам</span><span>%s</span></div>' % E(sec)
        out.append('<section class="page">%s%s<div class="ftr"><span>Team Pulsar #38924</span><span>Стр. %d из %d</span></div></section>' % (head, body, k, n))
    hp = os.path.join(LG, "manual.html")
    open(hp, "w", encoding="utf-8").write('<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Pulsar V2.6 — собираем робота по шагам</title><style>%s</style></head><body>%s</body></html>' % (CSS, "\n".join(out)))
    return hp, n


def main():
    hp, n = build()
    subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--allow-file-access-from-files", "--print-to-pdf=" + PDF, "file:///" + hp.replace("\\", "/")], check=True, capture_output=True, timeout=600)
    import fitz
    for f in os.listdir(PAGES):
        os.remove(os.path.join(PAGES, f))
    doc = fitz.open(PDF)
    for i, pg in enumerate(doc, 1):
        pg.get_pixmap(dpi=80).save(os.path.join(PAGES, "page-%02d.png" % i))
    print("pages html", n, "| pdf", len(doc), "| %.1f MB" % (os.path.getsize(PDF) / 1e6), "| missing renders:", len(set(MISSING)))


if __name__ == "__main__":
    main()
