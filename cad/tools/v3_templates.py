# -*- coding: utf-8 -*-
"""Full-size (1:1) paper templates of every plywood part, tiled on A4 - for a cardboard practice robot and for
checking the chassis holes before the plywood is ordered.

Input : "Фанера FTC/" DXF files.   Output: docs/Pulsar_V2.4_shablony_1x1_A4.pdf
Usage : python cad/tools/v3_templates.py
"""
import glob, html, math, os, subprocess, sys, textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import v2_plywood_folder as F
import v3_lego_steps as L

PDF = os.path.join(ROOT, "docs", "Pulsar_V2.4_shablony_1x1_A4.pdf")
HTMLP = os.path.join(ROOT, "export", "lego", "templates.html")
AW, AH = 210.0, 297.0
TW, TH = 190.0, 262.0          # printable tile
OV = 12.0                      # overlap between neighbouring tiles
OX, OY = 10.0, 22.0            # tile origin on the page


def parts():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "Фанера FTC", "*", "F*.dxf"))):
        code = os.path.basename(f).split("_")[0].replace("F", "F", 1)
        info = [p for p in L.PARTS if p["code"] == code]
        loops = F.read_dxf(f)
        pts = [q for _, p, _ in loops for q in p]
        w = max(q[0] for q in pts); h = max(q[1] for q in pts)
        out.append(dict(code=code, name=info[0]["name"] if info else code, w=w, h=h, loops=[p for _, p, _ in loops]))
    return out


def path(loops, x0, y0, H, rot):
    """SVG path in page millimetres; part lower-left corner at (x0, y0 + H) on the page"""
    d = []
    for lp in loops:
        q = [((p[1], p["w"] - p[0]) if rot else p) if False else p for p in lp]
        d.append("M" + " L".join("%.3f,%.3f" % (x0 + a, y0 + H - b) for a, b in q) + " Z")
    return " ".join(d)


def rotated(P):
    loops = [[(P["h"] - y, x) for x, y in lp] for lp in P["loops"]]
    return dict(P, loops=loops, w=P["h"], h=P["w"], rot=True)


def count(w, h):
    nx = 1 if w <= TW else 1 + math.ceil((w - TW) / (TW - OV))
    ny = 1 if h <= TH else 1 + math.ceil((h - TH) / (TH - OV))
    return nx, ny


RULER = ('<g stroke="#000" stroke-width="0.3" fill="none"><path d="M%(x)s,%(y)s h100 M%(x)s,%(y0)s v4 M%(x1)s,%(y0)s v4"/></g>'
         '<text x="%(xt)s" y="%(yt)s" font-size="3.2" text-anchor="middle">контрольная линия 100 мм — измерь линейкой после печати</text>')


def ruler(x, y):
    return RULER % dict(x=x, y=y, y0=y - 2, x1=x + 100, xt=x + 50, yt=y - 2.5)


def main():
    pages = []
    todo = parts()
    small, big = [], []
    for P in todo:
        P["rot"] = False
        R = rotated(P)
        a, b = count(P["w"], P["h"]), count(R["w"], R["h"])
        if b[0] * b[1] < a[0] * a[1]:
            P = R
        (small if count(P["w"], P["h"]) == (1, 1) else big).append(P)
    # small parts: several per page, stacked shelves
    shelf, y = [], 0.0
    groups = [[]]
    for P in sorted(small, key=lambda p: -p["h"]):
        placed = False
        for g in groups:
            x = sum(q["w"] + 8 for q, _, _ in g if _ is not None and False)
            rows = {}
            for q, qx, qy in g:
                rows.setdefault(qy, []).append((q, qx))
            for ry, items in rows.items():
                right = max(qx + q["w"] for q, qx in items)
                rh = max(q["h"] for q, _ in items)
                if right + 8 + P["w"] <= TW and P["h"] <= rh:
                    g.append((P, right + 8, ry)); placed = True
                    break
            if placed:
                break
            top = max([qy + q["h"] for q, _, qy in g], default=-10)
            if top + 10 + P["h"] <= TH and P["w"] <= TW:
                g.append((P, 0.0, max(top + 10, 0.0))); placed = True
                break
        if not placed:
            groups.append([(P, 0.0, 0.0)])
    for g in groups:
        if not g:
            continue
        body = []
        for P, x, y in g:
            body.append('<path d="%s" fill="none" stroke="#000" stroke-width="0.35"/>' % path(P["loops"], OX + x, OY + y, P["h"], False))
            body.append('<text x="%.1f" y="%.1f" font-size="4" font-weight="700" fill="#6A34D6">%s %s</text>' % (OX + x + 1, OY + y - 1.5, P["code"], html.escape(P["name"]) if P["w"] > 40 else ""))
        pages.append(("Мелкие детали", "".join(body)))
    for P in sorted(big, key=lambda p: p["code"]):
        nx, ny = count(P["w"], P["h"])
        for j in range(ny):
            for i in range(nx):
                x0, y0 = i * (TW - OV), j * (TH - OV)            # tile origin in part coordinates (from the top-left corner)
                clip = "c%d" % len(pages)
                g = ['<defs><clipPath id="%s"><rect x="%g" y="%g" width="%g" height="%g"/></clipPath></defs>' % (clip, OX, OY, TW, TH)]
                g.append('<g clip-path="url(#%s)"><path d="%s" fill="none" stroke="#000" stroke-width="0.35"/></g>' % (clip, path(P["loops"], OX - x0, OY - y0, P["h"], False)))
                # overlap marks
                if i:
                    g.append('<path d="M%g,%g v%g" stroke="#e00" stroke-width="0.25" stroke-dasharray="3,2"/>' % (OX + OV, OY, TH))
                if j:
                    g.append('<path d="M%g,%g h%g" stroke="#e00" stroke-width="0.25" stroke-dasharray="3,2"/>' % (OX, OY + OV, TW))
                g.append('<rect x="%g" y="%g" width="%g" height="%g" fill="none" stroke="#999" stroke-width="0.15"/>' % (OX, OY, TW, TH))
                # mini map
                mx, my, k = 172.0, 4.0, min(30.0 / (nx * 10), 14.0 / (ny * 10))
                for jj in range(ny):
                    for ii in range(nx):
                        g.append('<rect x="%g" y="%g" width="%g" height="%g" fill="%s" stroke="#000" stroke-width="0.2"/>' % (
                            mx + ii * 10 * k, my + jj * 10 * k, 10 * k, 10 * k, "#6A34D6" if (ii, jj) == (i, j) else "#fff"))
                pages.append(("%s %s — лист %d из %d (ряд %d, столбец %d)" % (P["code"], P["name"], j * nx + i + 1, nx * ny, j + 1, i + 1), "".join(g)))
    n = len(pages) + 1
    steps = ["1. Печатай на А4 в масштабе 100 % («Фактический размер»), НЕ «По размеру страницы».",
             "2. Измерь контрольную линию внизу каждого листа: должно быть ровно 100 мм.",
             "3. Большие детали склей из листов: совмести красный пунктир с краем соседнего листа (нахлёст 12 мм).",
             "4. Приклей бумагу на гофрокартон (в 2 слоя ≈ 4–6 мм) и вырежь по чёрной линии канцелярским ножом.",
             "5. Отверстия проколи шилом. Шипы и пазы вырезай точно: по ним картон соберётся как фанера.",
             "6. Первым делом приложи F4-01 и F4-10 к настоящему шасси: отверстия должны совпасть с рамой. Если не совпали — сообщи инженеру ДО заказа фанеры.",
             "Работать с ножом только с разрешения наставника; резать по металлической линейке от себя."]
    cover = ['<text x="15" y="28" font-size="9" font-weight="800">Шаблоны деталей 1:1</text>',
             '<text x="15" y="37" font-size="5" fill="#6A34D6">картонный робот, пока нет фанеры</text>']
    y = 50
    for t in steps:
        for line in textwrap.wrap(t, 82):
            cover.append('<text x="15" y="%d" font-size="4.2">%s</text>' % (y, html.escape(line)))
            y += 6
        y += 2.0
    for k, p in enumerate(sorted(todo, key=lambda p: p["code"])):
        cover.append('<text x="%d" y="%d" font-size="3.8">%s  %s — %.0f × %.0f мм</text>' % (15 if k < 10 else 110, y + 12 + 7 * (k % 10), p["code"], html.escape(p["name"]), p["w"], p["h"]))
    cover = "".join(cover)
    out = ['<svg viewBox="0 0 210 297" width="210mm" height="297mm">%s%s</svg>' % (cover, ruler(55, 280))]
    for k, (title, body) in enumerate(pages, 2):
        out.append('<svg viewBox="0 0 210 297" width="210mm" height="297mm"><text x="10" y="12" font-size="4.6" font-weight="800">%s</text>'
                   '<text x="200" y="293" font-size="3" text-anchor="end">стр. %d из %d</text>%s%s</svg>' % (html.escape(title), k, n, body, ruler(45, 291)))
    doc = ('<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Pulsar — шаблоны 1:1</title><style>@page{size:A4;margin:0}'
           'body{margin:0;font-family:Segoe UI,Arial,sans-serif}svg{display:block;page-break-after:always}</style></head><body>%s</body></html>' % "".join(out))
    os.makedirs(os.path.dirname(HTMLP), exist_ok=True)
    open(HTMLP, "w", encoding="utf-8").write(doc)
    subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf=" + PDF, "file:///" + HTMLP.replace("\\", "/")], check=True, capture_output=True, timeout=300)
    import fitz
    d = fitz.open(PDF)
    assert len(d) == n, (len(d), n)
    # scale check: the 100 mm ruler on page 2 must be 100 mm in the PDF
    widths = [r["rect"].width for r in d[1].get_drawings() if r["rect"].height < 12 and r["rect"].width > 250]
    print("parts", len(todo), "| pages", n, "| ruler in PDF: %.2f mm" % (min(widths) * 25.4 / 72 if widths else -1))
    os.makedirs(os.path.join(ROOT, "export", "lego", "tpl"), exist_ok=True)
    for i in range(min(n, 6)):
        d[i].get_pixmap(dpi=50).save(os.path.join(ROOT, "export", "lego", "tpl", "p%02d.png" % (i + 1)))


if __name__ == "__main__":
    main()
