# -*- coding: utf-8 -*-
"""Pulsar V2.4 assembly manual - PDF builder (goBILDA-style, Russian).

Inputs : export/manual/plan.json + export/manual/raw/*.png (real Onshape shaded-with-edges renders, transparent bg)
         cad/tools/v2_manual_steps.py (texts, labels, kit contents)
Output : docs/Pulsar_V2.4_Assembly_Manual_RU.pdf (+ export/manual/html/manual.html, export/manual/pages/page-XX.png)
Only leader lines, labels, dimension / axis lines, arrows and FIGURE frames are drawn as vector overlays;
every part image is an Onshape render.   Usage: python cad/tools/v2_manual_build.py
"""
import html, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from v2_manual_steps import STEPS, FIGS, KIT, TOOLS

MAN = os.path.join(ROOT, "export", "manual")
RAW, IMG, HTMLD, PAGES = (os.path.join(MAN, d) for d in ("raw", "img", "html", "pages"))
for d in (IMG, HTMLD, PAGES):
    os.makedirs(d, exist_ok=True)
PDF = os.path.join(ROOT, "docs", "Pulsar_V2.4_Assembly_Manual_RU.pdf")
PLAN = json.load(open(os.path.join(MAN, "plan.json")))
JOBS = {j["name"]: j for j in PLAN["jobs"]}
ACC = "#6A34D6"          # Pulsar violet (accent, used sparingly)
E = html.escape


# ----------------------------------------------------------------------------- images
def prep(name, max_side=1800, margin=0.03, keep_pts=()):
    """composite on white, crop to the silhouette; returns (file, w, h, offset_x, offset_y, scale)"""
    src = os.path.join(RAW, name + ".png")
    if not os.path.exists(src):                     # draft mode: render not ready yet
        im = Image.new("RGBA", (800, 600), (0, 0, 0, 0))
        im.paste((200, 200, 200, 255), (0, 0, 800, 600))
    else:
        im = Image.open(src).convert("RGBA")
    a = np.array(im)[..., 3]
    ys, xs = np.nonzero(a > 8)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    for (px, py) in keep_pts:                       # overlay geometry (dimension / reference lines) must stay in frame
        x0, x1 = min(x0, int(px) - 40), max(x1, int(px) + 40)
        y0, y1 = min(y0, int(py) - 40), max(y1, int(py) + 40)
    m = int(max(x1 - x0, y1 - y0) * margin)
    x0, y0 = max(0, x0 - m), max(0, y0 - m)
    x1, y1 = min(im.width - 1, x1 + m), min(im.height - 1, y1 + m)
    crop = im.crop((x0, y0, x1 + 1, y1 + 1))
    bg = Image.new("RGBA", crop.size, (255, 255, 255, 255))
    bg.alpha_composite(crop)
    s = min(1.0, max_side / max(crop.size))
    out = bg.convert("RGB")
    if s < 1.0:
        out = out.resize((round(crop.width * s), round(crop.height * s)), Image.LANCZOS)
    fn = os.path.join(IMG, name + ".jpg")
    out.save(fn, quality=93, subsampling=0)
    am = np.array(crop)[..., 3] > 8
    if s < 1.0:
        am = np.array(Image.fromarray(am.astype(np.uint8) * 255).resize((out.width, out.height))) > 0
    return dict(file=fn, w=out.width, h=out.height, ox=x0, oy=y0, s=s, mask=am)


# ----------------------------------------------------------------------------- text helpers
def wrap(t, n=27):
    """word wrap; tokens longer than n (file names) are broken after '_' '/' '.' or hard-split"""
    toks = []
    for w in t.split():
        while len(w) > n:
            cut = max(w.rfind(c, 0, n) for c in "_/.-")
            cut = cut + 1 if cut > n // 3 else n
            toks.append(w[:cut]); w = w[cut:]
        toks.append(w)
    lines, cur = [], ""
    for w in toks:
        joiner = "" if cur.endswith(("_", "/")) else " "
        if cur and len(cur) + len(joiner) + len(w) > n:
            lines.append(cur); cur = w
        else:
            cur = (cur + joiner + w) if cur else w
    if cur:
        lines.append(cur)
    return lines


PT = 0.3528          # mm per pt


def svg_text(x, y, lines, anchor="start"):
    """lines: list of (text, size_pt, weight, color)"""
    out = []
    yy = y
    for t, sz, wgt, col in lines:
        yy += sz * PT * 1.18
        out.append('<text x="%.2f" y="%.2f" font-size="%.2f" font-weight="%s" fill="%s" text-anchor="%s">%s</text>' % (x, yy - sz * PT * 0.25, sz * PT, wgt, col, anchor, E(t)))
    return "\n".join(out), yy - y


def label_lines(lab, ncol=27):
    L = [(t, 10, 700, "#111") for t in wrap(lab.get("t", ""), ncol)]
    if lab.get("s"):
        L += [(t, 9, 400, "#555") for t in wrap(lab["s"], ncol + 4)]
    q = lab.get("q", "")
    if q:
        if q.startswith("×"):
            body = q[1:]
            q = "Кол-во: " + body + ("" if re.search(r"[а-я]", body) else " шт.")
        L += [(q, 10, 800, "#111")]
    return L


# ----------------------------------------------------------------------------- figure with callouts
def figure_svg(job_name, box_w, box_h, labels_override=None, gutter=47.0, frame=None):
    """returns svg markup (mm units) of the render + callouts inside a box_w x box_h mm box"""
    job = JOBS[job_name]
    keep = []
    for dm in job.get("dims", []):
        keep += [dm["a"], dm["b"]] if "a" in dm else list(dm["poly"])
    P = prep(job_name, keep_pts=keep)
    anchors = labels_override if labels_override is not None else job["anchors"]
    has_l = any(((a.get("side") == "L") or (a.get("side") is None and a["px"][0] < job["W"] / 2)) for a in anchors)
    has_r = any(((a.get("side") == "R") or (a.get("side") is None and a["px"][0] >= job["W"] / 2)) for a in anchors)
    top = 4.0 if frame else 0.0
    col = gutter - 3.0
    L0 = col + 3.0 if has_l else 2.0
    R0 = box_w - (col + 3.0) if has_r else box_w - 2.0
    k_min = min((R0 - L0) / P["w"], (box_h - top) / P["h"])
    k_max = min((box_w - 4.0) / P["w"], (box_h - top) / P["h"])
    M = P["mask"]

    def overlaps(kk, ixx, x0, x1):
        # does the label column x0..x1 (mm) intersect the silhouette?
        c0 = int(max(0, (x0 - ixx) / kk)); c1 = int(min(P["w"], (x1 - ixx) / kk))
        return c1 > c0 and bool(M[:, c0:c1].any())

    def place(kk):
        iww = P["w"] * kk
        if has_r and not has_l:
            return 2.0
        if has_l and not has_r:
            return box_w - 2.0 - iww
        return (box_w - iww) / 2

    k, ix = k_min, L0 + (R0 - L0 - P["w"] * k_min) / 2
    if not anchors:
        k = k_max; ix = (box_w - P["w"] * k) / 2
    else:
        kk = k_max
        while kk > k_min:
            ixx = place(kk)
            bad = (has_l and overlaps(kk, ixx, 0.0, col + 1.0)) or (has_r and overlaps(kk, ixx, box_w - col - 1.0, box_w))
            if not bad:
                k, ix = kk, ixx
                break
            kk *= 0.96
    iw, ih = P["w"] * k, P["h"] * k
    iy = top + (box_h - top - ih) / 2
    gl = col + 3.0 if has_l else 2.0
    gr = col + 3.0 if has_r else 2.0

    def to_box(px):
        x = (px[0] - P["ox"]) * P["s"] * k + ix
        y = (px[1] - P["oy"]) * P["s"] * k + iy
        return x, y

    parts = ['<image href="%s" x="%.2f" y="%.2f" width="%.2f" height="%.2f" preserveAspectRatio="none"/>' % (
        "../img/" + os.path.basename(P["file"]), ix, iy, iw, ih)]
    # dimension / reference / axis / arrow overlays
    for dm in job.get("dims", []):
        if "a" in dm:
            pts = [to_box(dm["a"]), to_box(dm["b"])]
        else:
            pts = [to_box(p) for p in dm["poly"]]
        st = dm.get("style", "dim")
        d = " ".join("%.2f,%.2f" % p for p in pts)
        if st == "dim":
            parts.append('<polyline points="%s" fill="none" stroke="#D0021B" stroke-width="0.35" marker-start="url(#arr)" marker-end="url(#arr)"/>' % d)
        elif st == "ref":
            parts.append('<polyline points="%s" fill="none" stroke="#333" stroke-width="0.3" stroke-dasharray="1.6,1.0"/>' % d)
        elif st == "axis":
            parts.append('<polyline points="%s" fill="none" stroke="#1F5FD1" stroke-width="0.3" stroke-dasharray="3,1,0.6,1"/>' % d)
        elif st == "dash":
            parts.append('<polyline points="%s" fill="none" stroke="#D0021B" stroke-width="0.45" stroke-dasharray="1.4,0.9" marker-end="url(#arr)"/>' % d)
        else:   # arrow
            parts.append('<polyline points="%s" fill="none" stroke="#D0021B" stroke-width="0.45" marker-end="url(#arr)"/>' % d)
        if dm.get("text"):
            tp = dm.get("tpos", 0.5)
            i = min(int(tp * (len(pts) - 1)), len(pts) - 2) if len(pts) > 1 else 0
            f = tp * (len(pts) - 1) - i if len(pts) > 1 else 0
            x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f if len(pts) > 1 else pts[0][0]
            y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f if len(pts) > 1 else pts[0][1]
            ox, oy = dm.get("toff", [8, -8])
            x += ox * 0.35; y += oy * 0.35
            col = "#D0021B" if st != "ref" else "#333"
            parts.append('<text x="%.2f" y="%.2f" font-size="%.2f" font-weight="700" fill="%s" stroke="#fff" stroke-width="0.9" paint-order="stroke">%s</text>' % (x, y, 10 * PT, col, E(dm["text"])))
    # callouts
    sides = {"L": [], "R": []}
    for a in anchors:
        side = a.get("side") or ("L" if a["px"][0] < job["W"] / 2 else "R")
        bx, by = to_box(a["px"])
        lines = label_lines(a, max(16, int((gutter - 3.0) / 2.15)))
        hh = sum(sz * PT * 1.18 for _, sz, _, _ in lines)
        sides[side].append(dict(a=a, bx=bx, by=by, lines=lines, hh=hh))
    for side, items in sides.items():
        if not items:
            continue
        items.sort(key=lambda it: it["by"])
        gap = 2.5
        y = top
        for it in items:                                   # push down
            it["ty"] = max(it["by"] - it["hh"] / 2, y)
            y = it["ty"] + it["hh"] + gap
        over = y - gap - box_h
        if over > 0:                                       # pull up from the bottom
            y = box_h
            for it in reversed(items):
                it["ty"] = min(it["ty"], y - it["hh"])
                y = it["ty"] - gap
        for it in items:
            if side == "L":                                  # right-aligned against the image gutter
                tx, anchor_t, lx = gl - 2.5, "end", gl - 1.5
            else:                                            # left-aligned against the image gutter
                tx, anchor_t, lx = box_w - gr + 2.5, "start", box_w - gr + 1.5
            ly = it["ty"] + it["lines"][0][1] * PT * 0.80
            t, _ = svg_text(tx, it["ty"], it["lines"], anchor_t)
            parts.append(t)
            # leader: short horizontal tick at the first text line, then straight to the anchor dot
            tick = lx + (1.5 if side == "L" else -1.5)
            parts.append('<polyline points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="none" stroke="#111" stroke-width="0.28"/>' % (
                lx, ly, tick, ly, it["bx"], it["by"]))
            parts.append('<circle cx="%.2f" cy="%.2f" r="0.75" fill="#111" stroke="#fff" stroke-width="0.25"/>' % (it["bx"], it["by"]))
    defs = '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#D0021B"/></marker></defs>'
    return '<svg class="fig" viewBox="0 0 %.2f %.2f" width="%.2fmm" height="%.2fmm" xmlns="http://www.w3.org/2000/svg">%s%s</svg>' % (
        box_w, box_h, box_w, box_h, defs, "\n".join(parts))


# ----------------------------------------------------------------------------- page furniture
PAGES_HTML = []


def page(body, section=""):
    PAGES_HTML.append(dict(body=body, section=section))


def frame_svg(w, h, title, sub=""):
    c, y0 = 6.0, 4.0
    pts = " ".join("%.1f,%.1f" % p for p in [(c, y0), (w - c, y0), (w - 0.5, y0 + c - 0.5), (w - 0.5, h - c), (w - c, h - 0.5), (c, h - 0.5), (0.5, h - c), (0.5, y0 + c - 0.5)])
    tw = len(title) * 2.45 + 6
    return ('<svg class="kitframe" viewBox="0 0 %.1f %.1f" width="%.1fmm" height="%.1fmm"><polygon points="%s" fill="none" stroke="#111" stroke-width="0.45"/>'
            '<rect x="10" y="0" width="%.1f" height="8" fill="#fff"/><text x="13" y="5.6" font-size="%.2f" font-weight="800" fill="#111">%s</text>'
            '<text x="13" y="11.6" font-size="%.2f" font-weight="600" fill="#6A34D6">%s</text></svg>') % (
        w, h, w, h, pts, tw, 13 * PT, E(title), 10.5 * PT, E(sub))


def divider():
    return ('<svg class="divider" viewBox="0 0 186 6" width="186mm" height="6mm"><polyline points="0,4.5 120,4.5 124,1.5 186,1.5" fill="none" stroke="#111" stroke-width="0.4"/>'
            '<polyline points="0,5.3 119.6,5.3" fill="none" stroke="%s" stroke-width="0.8"/></svg>') % ACC


def step_block(st, img_h):
    txt = st["text"]
    chk = st.get("check")
    sec = ""
    h = ['<div class="step"><div class="stephead"><span class="stepno">ШАГ %d</span><span class="steptitle">%s</span></div>' % (st["n"], E(st["title"])),
         '<p class="steptext">%s</p>' % txt,
         figure_svg("step%02d" % st["n"], 186, img_h, [dict(a, **{}) for a in JOBS["step%02d" % st["n"]]["anchors"]])]
    if chk:
        h.append('<div class="check"><span class="ck">✓ Проверка:</span> %s</div>' % chk)
    h.append("</div>")
    return "\n".join(h)


def fig_block(fid, h_mm):
    f = [x for x in FIGS if x["id"] == fid][0]
    return ('<div class="figbox"><div class="figtitle">%s</div>%s</div>' % (E(f["title"]), figure_svg(fid, 180, h_mm, gutter=44)))


# ----------------------------------------------------------------------------- pages
def build():
    # ---- cover
    cov = figure_svg("cover", 186, 168, labels_override=[])
    page('<div class="cover"><div class="covtop"><div class="team">Team Pulsar <b>#38924</b></div><div class="season">FTC 2026–2027 BIOBUZZ™</div></div>'
         '<div class="covtitle">Инструкция по сборке</div><div class="covsub">Pulsar Robot V2.4 — Turret Edition</div>'
         '<div class="covimg">%s</div>'
         '<div class="tools"><div class="toolshead">Что понадобится из инструментов</div><ul>%s</ul></div>'
         '<div class="covnote">Все иллюстрации — рендеры CAD-модели Onshape «Pulsar Robot V2 (Turret Edition)». Размеры — из cad/tools/v2_design.py (V2.4). '
         'Фанера на рисунках показана светло-графитовой, чтобы на бумаге были видны отверстия.</div></div>' % (cov, "".join("<li>%s</li>" % E(t) for t in TOOLS)), "")
    # ---- kit sheets
    sheets = [("A", "Лист A — покупные компоненты (REV, goBILDA, литьё)", 5, 28.0),
              ("B", "Лист B — детали лазерной резки: фанера 4 / 1.5 мм (DXF 1:1, мм)", 3, 29.5),
              ("C1", "Лист C1 — 3D-печать PETG: турель и шутер", 4, 37.0),
              ("C2", "Лист C2 — 3D-печать PETG / PLA+: корпус, электроника, Garden", 4, 30.0)]
    for sh, sub, ncol, imh in sheets:
        title = "Комплектация (Kit Contents):"
        items = [k for k in KIT if k["sheet"] == sh]
        cells = []
        for k in items:
            P = prep("kit_" + k["id"], max_side=900)
            name = os.path.basename(P["file"])
            cells.append('<div class="kcell"><div class="kimg" style="height:%.1fmm"><img src="../img/%s"/></div>'
                         '<div class="klead"></div><div class="ktxt"><div class="kname">%s</div><div class="ksku">%s</div><div class="kqty">Кол-во: %s</div></div></div>' % (
                             imh, name, E(k["t"]), E(k["s"]), E(k["q"] if re.search(r"[а-яё]", k["q"]) else k["q"] + " шт.")))
        extra = ""
        if sh == "B":
            extra = ('<div class="note">Классы печати: <b>A</b> — 6 стенок, заполнение 60–80 % гироид (шестерни и венец — 100 %); <b>B</b> — 4 стенки, 40 %; '
                     '<b>C</b> — 3 стенки, 20–25 %. Слой 0.2 мм, PETG. Зубья венца и шестерни печатать вертикально.</div>')
        if sh == "C2":
            hw = [k for k in KIT if k["sheet"] == "HW"][0]["rows"]
            extra = ('<div class="hwblock"><div class="hwhead">Крепёж и расходники (в CAD не моделировались, подбираются по отверстиям Ø3.4 / Ø4.3)</div><table class="hw"><tr><th>Позиция</th><th>Кол-во</th><th>Где</th></tr>%s</table>' %
                     "".join("<tr><td>%s</td><td><b>%s</b></td><td>%s</td></tr>" % (E(a), E(b), E(c)) for a, b, c in hw) + "</div>")
        page('<div class="kitpage">%s<div class="kgrid" style="grid-template-columns: repeat(%d, 1fr)">%s</div>%s</div>' % (
            frame_svg(186, 271, title, sub), ncol, "".join(cells), extra), "Комплектация")
    # ---- steps
    i = 0
    while i < len(STEPS):
        st = STEPS[i]
        if st.get("page") == "own" or i + 1 >= len(STEPS) or STEPS[i + 1].get("page") == "own":
            body = []
            if st.get("fig"):
                body.append(step_block(st, 128))
                body.append(fig_block(st["fig"], 78))
            else:
                body.append(step_block(st, 205))
            page("\n".join(body), st["sec"])
            i += 1
        else:
            st2 = STEPS[i + 1]
            page(step_block(st, 88) + divider() + step_block(st2, 88), st["sec"] if st["sec"] == st2["sec"] else st["sec"] + " / " + st2["sec"])
            i += 2
    # ---- final
    fin = figure_svg("final", 186, 112, labels_override=[])
    checks = ["Колёса Mecanum, все 6 роликов интейка, маховик и податчик крутятся от руки плавно, без заеданий и стука.",
              "Турель поворачивается от руки на ±135°: палец мягко встаёт на круглые стойки (±135.6°), петля кабеля в лотке не натягивается.",
              "Серво Garden запрограммировано на 132° (REV SRS): в развёрнутом положении рычаги не касаются швеллеров Strafer.",
              "Капюшон: зазор маховик ↔ вкладыш 62 мм, шарик Ø71 проходит с лёгким сжатием; серво капюшона приоткрывает его на 0–12°.",
              "Полярность XT30 проверена, предохранитель 20 A ATM на месте, батарея → выключатель REV-31-1387 → Control Hub → Expansion Hub.",
              "Выключатель утоплен и подписан MAIN POWER SWITCH; светодиод Control Hub виден сзади (R603, R606).",
              "Стартовый габарит с капюшоном в нуле: 451.8 × 443.6 × 420.5 мм (предел 457.2 мм, R102). Garden сложен.",
              "Обе таблички ROBOT SIGNS 38924 одного цвета альянса, окно 235 × 70, цифры 57 мм (R401–R403).",
              "Все винты затянуты, у гаек nyloc видно 1–2 витка; нет торчащих винтов и острых кромок (R201)."]
    page('<div class="final"><div class="fintitle">Поздравляем! Сборка завершена</div><div class="finsub">Pulsar Robot V2.4 — Turret Edition, Team Pulsar #38924</div>%s'
         '<div class="checkhead">Перед первым включением 12V (батарея <u>отключена</u>)</div><ul class="checklist">%s</ul></div>' % (
             fin, "".join("<li><span class=\"box\"></span>%s</li>" % E(c) for c in checks)), "Финальная проверка")
    # ---- assemble
    N = len(PAGES_HTML)
    out = []
    for k, p in enumerate(PAGES_HTML, 1):
        head = "" if k == 1 else '<div class="hdr"><span>Pulsar Robot V2.4 · Инструкция по сборке</span><span>%s</span></div>' % E(p["section"])
        out.append('<section class="page">%s<div class="content">%s</div><div class="ftr"><span>Team Pulsar #38924 · FTC 2026–2027 BIOBUZZ™</span><span>Стр. %d из %d</span></div></section>' % (
            head, p["body"], k, N))
    css = open(os.path.join(HERE, "v2_manual.css"), encoding="utf-8").read()
    doc = '<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Pulsar Robot V2.4 — Инструкция по сборке</title><style>%s</style></head><body>%s</body></html>' % (css, "\n".join(out))
    hp = os.path.join(HTMLD, "manual.html")
    open(hp, "w", encoding="utf-8").write(doc)
    return hp, N


def to_pdf(hp):
    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if os.path.exists(PDF):
        os.remove(PDF)
    cmd = [chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
           "--print-to-pdf=" + PDF, "file:///" + hp.replace("\\", "/")]
    subprocess.run(cmd, check=True, capture_output=True, timeout=300)


def raster():
    import fitz
    for f in os.listdir(PAGES):
        os.remove(os.path.join(PAGES, f))
    doc = fitz.open(PDF)
    for i, pg in enumerate(doc, 1):
        pg.get_pixmap(dpi=110).save(os.path.join(PAGES, "page-%02d.png" % i))
    return len(doc)


if __name__ == "__main__":
    hp, N = build()
    to_pdf(hp)
    n = raster()
    print("pages html", N, "pdf", n, "->", PDF, "%.1f MB" % (os.path.getsize(PDF) / 1e6))
