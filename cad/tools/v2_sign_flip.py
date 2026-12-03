"""Двусторонняя табличка ROBOT SIGN (одна деталь: синяя сторона + красная сторона) в 6 вариантах шрифта.

Запуск:  python cad/tools/v2_sign_flip.py
Результат: export/signs_flip/<вариант>/*.stl, export/signs_flip/signs_fonts_preview.png, ПРОЧТИ.txt

Конструкция (плита 245 x 80 x 2.0 мм, как в держателе v2_design.py: SIGN w/h, зазор 2.4 мм):
  - z 0..1.0  красная половина, z 1.0..2.0 синяя половина (смена цвета филамента на 1.0 мм);
  - номер = вклейка заподлицо: карман 0.6 мм на каждой грани, белая вставка 0.6 мм;
  - переворот вокруг ВЕРТИКАЛЬНОЙ оси (верх остаётся верхом), на красной стороне цифры зеркальны
    в координатах плиты, чтобы читались правильно снаружи.
"""
import json
import math
import os
import struct
import sys

import numpy as np
import shapely
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from shapely import affinity
from shapely.geometry import MultiPolygon, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.path import Path
from matplotlib.patches import PathPatch

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "export", "signs_flip")
FONTS = r"C:\Windows\Fonts"

TEAM = "38924"
W, H, RC, T = 245.0, 80.0, 3.0, 2.0          # плита, мм (как SIGN в v2_design.py)
WIN_W, WIN_H = 235.0, 70.0                    # окно держателя
POCK = 0.6                                    # глубина кармана / толщина белой вставки
DIGIT_H = 57.0                                # R403.A: ~2.25" = 57 мм
MAX_W = 215.0                                 # ширина номера (в окне 235: >= 10 мм с каждой стороны)
FIT = 0.10                                    # зазор вставки в кармане, мм на сторону

RED, BLUE, WHITE = "#D32F2F", "#1565C0", "#F5F5F5"

# ---------------------------------------------------------------- шрифты

class FlatPen(BasePen):
    def __init__(self, gs, n=10):
        super().__init__(gs)
        self.cs, self.cur, self.n = [], None, n

    def _moveTo(self, p):
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, a, b, c):
        p0 = self.cur[-1]
        for i in range(1, self.n + 1):
            t = i / self.n
            u = 1 - t
            self.cur.append((u ** 3 * p0[0] + 3 * u * u * t * a[0] + 3 * u * t * t * b[0] + t ** 3 * c[0],
                             u ** 3 * p0[1] + 3 * u * u * t * a[1] + 3 * u * t * t * b[1] + t ** 3 * c[1]))

    def _qCurveToOne(self, a, b):
        p0 = self.cur[-1]
        for i in range(1, self.n + 1):
            t = i / self.n
            u = 1 - t
            self.cur.append((u * u * p0[0] + 2 * u * t * a[0] + t * t * b[0],
                             u * u * p0[1] + 2 * u * t * a[1] + t * t * b[1]))

    def _closePath(self):
        if self.cur and len(self.cur) > 2:
            self.cs.append(self.cur)
        self.cur = None

    def _endPath(self):
        self.cur = None


def sarea(c):
    a = 0.0
    for i in range(len(c)):
        x0, y0 = c[i]
        x1, y1 = c[(i + 1) % len(c)]
        a += x0 * y1 - x1 * y0
    return a / 2


def load_font(fname, axes=None):
    f = TTFont(os.path.join(FONTS, fname), fontNumber=0)
    if axes:
        have = {a.axisTag for a in f["fvar"].axes}
        f = instancer.instantiateVariableFont(f, {k: v for k, v in axes.items() if k in have})
    return f


def glyph(font, ch):
    gs = font.getGlyphSet()
    name = font.getBestCmap()[ord(ch)]
    pen = FlatPen(gs)
    gs[name].draw(pen)
    cs = pen.cs
    areas = [sarea(c) for c in cs]
    dom = 1 if areas[int(np.argmax(np.abs(areas)))] > 0 else -1
    outer = [Polygon(c).buffer(0) for c, a in zip(cs, areas) if a * dom > 0]
    holes = [Polygon(c).buffer(0) for c, a in zip(cs, areas) if a * dom < 0]
    g = unary_union(outer)
    if holes:
        g = g.difference(unary_union(holes))
    return g, font["hmtx"][name][0]


def layout(font, text, track):
    gl = [glyph(font, ch) for ch in text]
    ymin = min(g.bounds[1] for g, _ in gl)
    ymax = max(g.bounds[3] for g, _ in gl)
    s = DIGIT_H / (ymax - ymin)
    x, parts = 0.0, []
    for g, adv in gl:
        gg = affinity.scale(g, s, s, origin=(0, 0))
        parts.append(affinity.translate(gg, x, -ymin * s))
        x += adv * s + track
    return unary_union(parts)


IMG = os.path.join(ROOT, "cad", "assets", "varsity_digits_ref.png")
# x-диапазоны цифр 1..9 на картинке-референсе (между цифрами чёрный фон)
XR = {"1": (26, 84), "2": (86, 164), "3": (168, 252), "4": (256, 338), "5": (341, 423),
      "6": (429, 511), "7": (514, 594), "8": (595, 678), "9": (684, 770)}


def trace_digit(ch):
    """Векторизация цифры с картинки: порог + сглаживание + контуры, чётно-нечётное объединение колец."""
    from PIL import Image
    from scipy import ndimage as ndi
    import contourpy
    im = np.asarray(Image.open(IMG).convert("L")).astype(float)
    x0, x1 = XR[ch]
    sub = im[:, x0:x1].copy()
    lab, n = ndi.label(sub > 170)
    for i in range(1, n + 1):                      # мусор фона (пылинки)
        if (lab == i).sum() < 20:
            sub[lab == i] = 0
    up = 6
    big = np.asarray(Image.fromarray(sub.astype(np.uint8)).resize(((x1 - x0) * up, sub.shape[0] * up), Image.BICUBIC)).astype(float)
    big = ndi.gaussian_filter(big, 2.2) / 255.0
    hh = big.shape[0]
    g = None
    for r in sorted(contourpy.contour_generator(z=big).lines(170 / 255.0), key=lambda r: -abs(sarea([tuple(p) for p in r]))):
        if len(r) < 4:
            continue
        pg = Polygon([(p[0] / up, (hh - p[1]) / up) for p in r]).buffer(0)
        g = pg if g is None else g.symmetric_difference(pg)
    return g


def layout_trace(text, solid, track):
    gl = [trace_digit(ch) for ch in text]
    ymin = min(g.bounds[1] for g in gl)
    ymax = max(g.bounds[3] for g in gl)
    s = DIGIT_H / (ymax - ymin)
    x, parts = 0.0, []
    for g in gl:
        g = affinity.scale(g, s, s, origin=(0, 0)).simplify(0.1, preserve_topology=True)
        if solid:                                  # силуэт = внешний контур, вычитаем только настоящие «глаза» (8, 9, 4)
            ps = sorted(polys(g), key=lambda p: -Polygon(p.exterior).area)
            outer, rest = ps[0], ps[1:]
            fill = max(rest, key=lambda p: Polygon(p.exterior).area)
            eyes = [Polygon(i) for p in rest if p is not fill for i in p.interiors]
            g = Polygon(outer.exterior).difference(unary_union(eyes)) if eyes else Polygon(outer.exterior)
        b = g.bounds
        parts.append(affinity.translate(g, x - b[0], -ymin * s))
        x += (b[2] - b[0]) + track
    return unary_union(parts)


def slit(g, yc, gap):
    return g.difference(box(-1e3, yc - gap / 2, 1e3, yc + gap / 2))


def glitch(g, yc, gap, dx):
    top = g.intersection(box(-1e3, yc + gap / 2, 1e3, 1e3))
    bot = g.intersection(box(-1e3, -1e3, 1e3, yc - gap / 2))
    return unary_union([affinity.translate(top, dx, 0), bot])


def chamfer(g, c):
    return g.buffer(-c, join_style=2, mitre_limit=6).buffer(c, join_style=3)


VARIANTS = [
    dict(id="01_SPRINT", name="SPRINT", note="Bahnschrift Bold Condensed, наклон 11°. Гоночный/киберспорт, самый чистый и читаемый.",
         font=("bahnschrift.ttf", {"wght": 700, "wdth": 75}), skew=11, simp=0.3, cham=0, track=5),
    dict(id="02_RACE_CUT", name="RACE CUT", note="Impact, наклон 12°, закруглений нет (грани). Тяжёлый, «болидный».",
         font=("impact.ttf", None), skew=12, simp=1.7, cham=0, track=5),
    dict(id="03_OCTA", name="OCTA", note="Segoe UI Black, восьмиугольные цифры со срезанными углами. Киберпанк / HUD.",
         font=("seguibl.ttf", None), skew=0, simp=2.3, cham=1.6, track=6),
    dict(id="04_SCANLINE", name="SCANLINE", note="Bahnschrift Bold, две горизонтальные прорези. Стиль «сканлайн / стенсил».",
         font=("bahnschrift.ttf", {"wght": 700, "wdth": 100}), skew=0, simp=0.4, cham=0, track=6,
         post=lambda g: slit(slit(g, DIGIT_H / 2 - DIGIT_H / 6, 2.0), DIGIT_H / 2 + DIGIT_H / 6, 2.0)),
    dict(id="05_TERMINAL", name="TERMINAL", note="Consolas Bold, наклон 8°, срезанные углы. Моноширинный «хакерский» вид.",
         font=("consolab.ttf", None), skew=8, simp=1.4, cham=1.2, track=3),
    dict(id="06_GLITCH", name="GLITCH", note="Bahnschrift Bold, цифры «разрезаны» и сдвинуты (глитч). Самый агрессивный.",
         font=("bahnschrift.ttf", {"wght": 700, "wdth": 85}), skew=6, simp=0.5, cham=0, track=5,
         post=lambda g: glitch(g, DIGIT_H / 2 + 3, 1.8, 2.6)),
    dict(id="07_VARSITY", name="VARSITY", note="Цифры с вашей картинки (векторизованы): белая заливка + тонкий контур через зазор, как на референсе.",
         trace=dict(solid=False), skew=0, simp=0, cham=0, track=5.5),
    dict(id="08_VARSITY_SOLID", name="VARSITY SOLID", note="Те же цифры, но сплошные (зазор контура закрыт). Безопаснее по R403.A «сплошные белые».",
         trace=dict(solid=True), skew=0, simp=0, cham=0, track=5.5),
]


def build_digits(v):
    if "trace" in v:
        g = layout_trace(TEAM, v["trace"]["solid"], v["track"])
    else:
        f = load_font(*v["font"])
        g = layout(f, TEAM, v["track"])
    if v["skew"]:
        g = affinity.skew(g, xs=v["skew"], origin=(0, DIGIT_H / 2))
    if v["simp"]:
        g = g.simplify(v["simp"], preserve_topology=True)
    if v["cham"]:
        g = chamfer(g, v["cham"])
    if v.get("post"):
        g = v["post"](g)
    xs = 1.0
    w = g.bounds[2] - g.bounds[0]
    if w > MAX_W:                       # шрифт шире окна: сжимаем по X (высота остаётся 57 мм)
        xs = MAX_W / w
        g = affinity.scale(g, xs, 1.0, origin=(0, 0))
    b = g.bounds
    g = affinity.translate(g, -(b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)
    g = g.buffer(0)
    return g, xs


# ---------------------------------------------------------------- геометрия плиты и STL

def plate_shape():
    return box(-W / 2 + RC, -H / 2 + RC, W / 2 - RC, H / 2 - RC).buffer(RC, resolution=24)


def polys(g):
    if g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g] if g.area > 1e-6 else []
    out = []
    for gg in getattr(g, "geoms", []):
        out += polys(gg)
    return out


def stack_mesh(layers):
    """layers = [(z0, z1, footprint)], снизу вверх. Возвращает список треугольников [(x,y,z)*3]."""
    tris = []

    def cap(geom, z, up):
        for p in polys(geom):
            for t in shapely.constrained_delaunay_triangles(p).geoms:
                c = list(orient(t, 1.0).exterior.coords)[:3]
                if not up:
                    c = [c[0], c[2], c[1]]
                tris.append([(x, y, z) for x, y in c])

    def walls(geom, z0, z1):
        for p in polys(geom):
            p = orient(p, 1.0)
            for ring in [p.exterior] + list(p.interiors):
                pts = list(ring.coords)
                for a, b in zip(pts[:-1], pts[1:]):
                    tris.append([(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1)])
                    tris.append([(a[0], a[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)])

    for z0, z1, f in layers:
        walls(f, z0, z1)
    cap(layers[0][2], layers[0][0], False)
    cap(layers[-1][2], layers[-1][1], True)
    for (za, zb, fa), (zc, zd, fb) in zip(layers[:-1], layers[1:]):
        cap(fa.difference(fb), zb, True)
        cap(fb.difference(fa), zb, False)
    return tris


def watertight(tris):
    cnt = {}
    r = lambda p: (round(p[0], 4), round(p[1], 4), round(p[2], 4))
    for t in tris:
        for i in range(3):
            e = (r(t[i]), r(t[(i + 1) % 3]))
            cnt[e] = cnt.get(e, 0) + 1
    bad = sum(1 for (a, b), n in cnt.items() if cnt.get((b, a), 0) != n)
    return bad


def volume(tris):
    v = 0.0
    for a, b, c in tris:
        v += np.dot(a, np.cross(b, c)) / 6
    return v


def write_stl(path, tris, name="part"):
    with open(path, "wb") as fh:
        fh.write(name.encode()[:80].ljust(80, b" "))
        fh.write(struct.pack("<I", len(tris)))
        for a, b, c in tris:
            n = np.cross(np.subtract(b, a), np.subtract(c, a))
            ln = np.linalg.norm(n)
            n = n / ln if ln > 0 else n
            fh.write(struct.pack("<12fH", *n, *a, *b, *c, 0))


def mirror_x(g):
    return affinity.scale(g, -1, 1, origin=(0, 0))


# ---------------------------------------------------------------- превью

def to_path(g):
    verts, codes = [], []
    for p in polys(g):
        for ring in [p.exterior] + list(p.interiors):
            pts = list(ring.coords)
            verts += pts
            codes += [Path.MOVETO] + [Path.LINETO] * (len(pts) - 2) + [Path.CLOSEPOLY]
    return Path(verts, codes)


def draw_face(ax, plate, digits, color, label):
    ax.add_patch(PathPatch(to_path(plate), fc=color, ec="#111", lw=0.8))
    ax.add_patch(PathPatch(to_path(digits), fc=WHITE, ec="none"))
    ax.add_patch(plt.Rectangle((-WIN_W / 2, -WIN_H / 2), WIN_W, WIN_H, fill=False, ls=(0, (4, 3)), ec="#fff", lw=0.6, alpha=0.55))
    ax.set_xlim(-W / 2 - 3, W / 2 + 3)
    ax.set_ylim(-H / 2 - 3, H / 2 + 3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.text(-W / 2, H / 2 + 4.5, label, color="#bbb", fontsize=8, va="bottom")


def main(only=None, preview="signs_fonts_preview.png"):
    os.makedirs(OUT, exist_ok=True)
    plate = plate_shape()
    report = []
    todo = [v for v in VARIANTS if not only or v["id"][:2] in only]
    fig, axes = plt.subplots(len(todo), 2, figsize=(15, 3.05 * len(todo)), facecolor="#16181d", squeeze=False)
    for row, v in enumerate(todo):
        dg, xs = build_digits(v)
        d_blue = dg                       # синяя грань (z=2), смотрим с +z: цифры как есть
        d_red = mirror_x(dg)              # красная грань (z=0), смотрим с -z: в координатах плиты зеркально
        assert plate.buffer(-6).contains(dg), v["id"] + ": цифры ближе 6 мм к краю плиты"
        layers = [(0.0, POCK, plate.difference(d_red)),
                  (POCK, T - POCK, plate),
                  (T - POCK, T, plate.difference(d_blue))]
        body = stack_mesh(layers)
        # белая вставка: лицевой стороной вниз на стол (зеркальный контур), печатать 2 шт.
        inlay_fp = mirror_x(dg).buffer(-FIT, join_style=2, mitre_limit=4) if False else dg.buffer(-FIT, join_style=2, mitre_limit=4)
        inlay = stack_mesh([(0.0, POCK, mirror_x(inlay_fp))])
        d = os.path.join(OUT, v["id"])
        os.makedirs(d, exist_ok=True)
        write_stl(os.path.join(d, "SIGN_flip_body_%s.stl" % v["name"].replace(" ", "_")), body, "flip sign body")
        write_stl(os.path.join(d, "SIGN_flip_digits_white_x2.stl"), inlay, "digits inlay")
        stroke = 2 * dg.area / dg.length
        bb = dg.bounds
        info = dict(id=v["id"], name=v["name"], note=v["note"], digit_h=round(bb[3] - bb[1], 1), digit_w=round(bb[2] - bb[0], 1),
                    xcompress=round(xs, 3), stroke_mm=round(stroke, 1), side_margin_to_window=round((WIN_W - (bb[2] - bb[0])) / 2, 1),
                    body_open_edges=watertight(body), inlay_open_edges=watertight(inlay),
                    body_cm3=round(volume(body) / 1000, 2), inlay_cm3=round(volume(inlay) / 1000, 3))
        report.append(info)
        print(json.dumps(info, ensure_ascii=False))
        lab = "%s  -  %s   |   цифры %.0f x %.0f мм, штрих ~%.1f мм%s" % (
            v["id"][:2], v["name"], info["digit_w"], info["digit_h"], stroke, ("" if xs > 0.999 else ", сжато по X ×%.2f" % xs))
        draw_face(axes[row][0], plate, dg, BLUE, lab + "    [СИНЯЯ сторона]")
        draw_face(axes[row][1], plate, dg, RED, v["note"] + "    [КРАСНАЯ сторона]")
    fig.suptitle("Pulsar ROBOT SIGN %s - двусторонняя (одна деталь), %d вариантов   (пунктир = окно держателя 235x70)" % (TEAM, len(todo)),
                 color="white", fontsize=13, y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.985))
    fig.savefig(os.path.join(OUT, preview), dpi=100, facecolor=fig.get_facecolor())
    if not only:
        with open(os.path.join(OUT, "report.json"), "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    ids = sys.argv[1:]
    main(ids or None, "signs_varsity_preview.png" if ids else "signs_fonts_preview.png")
