# -*- coding: utf-8 -*-
"""Pulsar V2 - ArtCAM 2018 copy of the plywood cut files.

Inputs : "Фанера FTC/" (run v2_plywood_folder.py first).
Output : "Фанера FTC/ArtCAM_2018/" + docs/Pulsar_V2.4_ArtCAM2018.zip - Latin file names only.
Usage  : python cad/tools/v2_artcam.py

The workshop cuts on a CNC router, so these files (unlike the laser files) get a dog-bone relief in every
joint corner a round bit cannot reach (slot corners, tab roots, notches), sized for a bit up to 3.175 mm.

DXF written here: complete AutoCAD R12 (AC1009) with HEADER/TABLES/BLOCKS/ENTITIES, CRLF, pure ASCII,
round holes as CIRCLE (nominal diameter), contours as closed 2D POLYLINE without micro segments, no TEXT
and no sheet border (nothing in the file that must not be cut). Every file is read back and compared with
its source geometry.
"""
import glob, math, os, shutil, sys, zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
from v2_plywood_folder import read_dxf  # noqa: E402  (importing does not rebuild anything)

SRC = os.path.join(ROOT, "Фанера FTC")
DST = os.path.join(SRC, "ArtCAM_2018")
ZIP = os.path.join(ROOT, "docs", "Pulsar_V2.4_ArtCAM2018.zip")
LAYERS = (("0", 7), ("CUT_INNER", 1), ("CUT_OUTER", 5))
SIMPLIFY = 0.006          # mm, removes micro segments only
MAX_DEV = 0.03            # mm, allowed contour deviation from the source after conversion
TOOL_D = 3.175            # mm, largest router bit the files are made for
RELIEF_R = 1.65           # mm, dog-bone circle radius (just over TOOL_D / 2)
RELIEF_IN = 0.05          # mm, how far the corner point sits inside the relief circle
MIN_WEB = 1.8             # mm, below this to the part edge a slot relief is turned away from the edge


def as_circle(pts):
    """(cx, cy, nominal d) if the loop is one of the model's round holes, else None.
    v2_design.circ() draws a circumscribed polygon, so nominal d = 2 * r_vertex * cos(pi / n)."""
    n = len(pts)
    if n < 16:
        return None
    c = Polygon(pts).centroid
    r = [math.dist((c.x, c.y), p) for p in pts]
    if max(r) - min(r) > 0.03:
        return None
    d = 2 * sum(r) / n * math.cos(math.pi / n)
    if abs(d - round(d, 1)) > 0.03:
        return None
    return (round(c.x, 3), round(c.y, 3), round(d, 1))


def joint_corners(layer, pts, edges=()):
    """[(corner, relief centre)] for corners where a mating part needs room: about 90 degrees, both edges
    >= 3 mm, bit on the concave side. Truss cutouts and clipped slivers (shallower turn or short edge) stay.
    Slot close to a part edge (outline in `edges`): the relief is turned along one slot wall (T-bone) so
    that it does not thin the strip of wood next to that edge."""
    q = pts if Polygon(pts).exterior.is_ccw else pts[::-1]
    out = []
    for i, b in enumerate(q):
        a, c = q[i - 1], q[(i + 1) % len(q)]
        u = (b[0] - a[0], b[1] - a[1]); v = (c[0] - b[0], c[1] - b[1])
        lu, lv = math.hypot(*u), math.hypot(*v)
        turn = math.degrees(math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]))
        if layer == "CUT_OUTER":
            turn = -turn
        if 75 <= turn <= 105 and min(lu, lv) >= 3.0:
            back, fwd = (-u[0] / lu, -u[1] / lu), (v[0] / lv, v[1] / lv)    # along the two walls

            def centre(d):
                k = (RELIEF_R - RELIEF_IN) / math.hypot(*d)
                return (b[0] + d[0] * k, b[1] + d[1] * k)
            best = centre((back[0] + fwd[0], back[1] + fwd[1]))              # bisector (dog-bone)
            if edges:
                def web(m):
                    return min(e.distance(Point(m)) for e in edges) - RELIEF_R
                if web(best) < MIN_WEB:
                    best = max((best, centre(back), centre(fwd)), key=web)
            out.append((b, best))
    return out


def drop_short(pts, tol=0.05):
    out = []
    for q in pts:
        if not out or math.dist(out[-1], q) >= tol:
            out.append(q)
    if math.dist(out[0], out[-1]) < tol:
        out.pop()
    return out


def relieve(layer, pts, edges=()):
    """contour with reliefs (holes grow, outlines are bitten into) -> (points, [corner points])"""
    corners = joint_corners(layer, pts, edges)
    if not corners:
        return pts, []
    discs = unary_union([Point(c).buffer(RELIEF_R, quad_segs=12) for _, c in corners])
    res = Polygon(pts).union(discs) if layer == "CUT_INNER" else Polygon(pts).difference(discs)
    if res.geom_type != "Polygon" or len(res.interiors):
        raise SystemExit("relief splits a contour near %r" % (corners[0][0],))
    res = res.simplify(SIMPLIFY, preserve_topology=True)
    return drop_short([(round(x, 3), round(y, 3)) for x, y in list(res.exterior.coords)[:-1]]), [b for b, _ in corners]


def convert(src):
    """source loops -> ([circles], [(layer, points)], [relieved corners]), inner contours first"""
    circles, polys, relieved = [], [], []
    loops = read_dxf(src)
    outlines = [Polygon(p).exterior for l, p, _ in loops if l == "CUT_OUTER"]
    for layer, pts, closed in loops:
        if not layer.startswith("CUT_"):
            continue
        if not closed:
            raise SystemExit("%s: open contour" % src)
        c = as_circle(pts) if layer == "CUT_INNER" else None
        if c:
            circles.append(c)
        else:
            s = Polygon(pts).simplify(SIMPLIFY, preserve_topology=True)
            q, corners = relieve(layer, [(round(x, 3), round(y, 3)) for x, y in list(s.exterior.coords)[:-1]],
                                 outlines if layer == "CUT_INNER" else ())
            polys.append((layer, q))
            relieved += corners
    polys.sort(key=lambda p: p[0] != "CUT_INNER")
    return circles, polys, relieved


def write_r12(path, circles, polys):
    xs = [x for _, p in polys for x, _ in p]
    ys = [y for _, p in polys for _, y in p]
    out = []

    def g(code, val):
        out.append("%3d" % code)
        out.append("%.3f" % val if isinstance(val, float) else str(val))

    def point(x, y, base=10):
        g(base, float(x)); g(base + 10, float(y)); g(base + 20, 0.0)

    g(0, "SECTION"); g(2, "HEADER")
    g(9, "$ACADVER"); g(1, "AC1009")
    g(9, "$INSBASE"); point(0, 0)
    g(9, "$EXTMIN"); point(min(xs), min(ys))
    g(9, "$EXTMAX"); point(max(xs), max(ys))
    g(0, "ENDSEC")
    g(0, "SECTION"); g(2, "TABLES")
    g(0, "TABLE"); g(2, "LTYPE"); g(70, 1)
    g(0, "LTYPE"); g(2, "CONTINUOUS"); g(70, 0); g(3, "Solid line"); g(72, 65); g(73, 0); g(40, 0.0)
    g(0, "ENDTAB")
    g(0, "TABLE"); g(2, "LAYER"); g(70, len(LAYERS))
    for name, color in LAYERS:
        g(0, "LAYER"); g(2, name); g(70, 0); g(62, color); g(6, "CONTINUOUS")
    g(0, "ENDTAB")
    g(0, "ENDSEC")
    g(0, "SECTION"); g(2, "BLOCKS"); g(0, "ENDSEC")
    g(0, "SECTION"); g(2, "ENTITIES")
    for cx, cy, d in circles:
        g(0, "CIRCLE"); g(8, "CUT_INNER"); point(cx, cy); g(40, d / 2.0)
    for layer, pts in polys:
        g(0, "POLYLINE"); g(8, layer); g(66, 1); point(0, 0); g(70, 1)
        for x, y in pts:
            g(0, "VERTEX"); g(8, layer); point(x, y)
        g(0, "SEQEND"); g(8, layer)
    g(0, "ENDSEC"); g(0, "EOF")
    with open(path, "w", encoding="ascii", newline="\r\n") as f:
        f.write("\n".join(out) + "\n")


def read_back(path):
    """independent re-read of the written file -> ([(layer, polygon)], min segment length)"""
    raw = open(path, "rb").read()
    raw.decode("ascii")
    assert raw.count(b"\r\n") == raw.count(b"\n"), "line endings"
    rows = raw.decode("ascii").split("\r\n")[:-1]
    assert len(rows) % 2 == 0, "odd number of lines"
    ents, cur, inside = [], None, False
    for i in range(0, len(rows), 2):
        code, val = int(rows[i]), rows[i + 1]
        if code == 2 and val == "ENTITIES":
            inside = True
        elif inside and code == 0:
            if val in ("CIRCLE", "POLYLINE"):
                cur = {"type": val, "pts": []}; ents.append(cur)
            elif val == "VERTEX":
                cur["pts"].append({})
            elif val not in ("SEQEND", "ENDSEC", "EOF"):
                raise AssertionError("unexpected entity " + val)
        elif inside and cur is not None:
            tgt = cur["pts"][-1] if cur["pts"] else cur
            tgt.setdefault(code, val)
    out, minseg = [], math.inf
    for e in ents:
        if e["type"] == "CIRCLE":
            out.append((e[8], Point(float(e[10]), float(e[20])).buffer(float(e[40]), quad_segs=64)))
        else:
            assert int(e[70]) & 1, "open polyline"
            p = [(float(v[10]), float(v[20])) for v in e["pts"]]
            minseg = min([minseg] + [math.dist(p[i - 1], p[i]) for i in range(len(p))])
            out.append((e[8], Polygon(p)))
    return out, minseg


def verify(src, dst, relieved):
    new, minseg = read_back(dst)
    old = [(l, Polygon(p)) for l, p, _ in read_dxf(src) if l.startswith("CUT_")]
    errs = []
    if len(new) != len(old):
        errs.append("%d contours, source has %d" % (len(new), len(old)))
    if not all(p.is_valid for _, p in new):
        errs.append("invalid contour")
    if any(a.exterior.intersects(b.exterior) for i, (_, a) in enumerate(new) for _, b in new[i + 1:]):
        errs.append("contours touch or cross")
    zone = unary_union([Point(c).buffer(2 * RELIEF_R + 0.1) for c in relieved]) if relieved else Polygon()
    worst = 0.0
    for layer, p in new:
        same = [q for l, q in old if l == layer]
        q = min(same, key=lambda q: q.centroid.distance(p.centroid))
        # circles are written at nominal size, the source polygon is circumscribed (corners up to 0.5 % outside)
        allow = MAX_DEV + (0.0025 * (p.bounds[2] - p.bounds[0]) if len(p.exterior.coords) == 257 else 0.0)
        # away from the relieved corners nothing may move (checked both ways)
        for one, two in ((p, q), (q, p)):
            rest = one.exterior.difference(zone)
            dev = max((two.exterior.distance(Point(c)) for g in getattr(rest, "geoms", [rest])
                       for c in g.segmentize(0.25).coords), default=0.0)
            worst = max(worst, dev)
            if dev > allow:
                errs.append("contour moved %.3f mm at %.1f, %.1f" % (dev, p.centroid.x, p.centroid.y))
        if layer == "CUT_INNER" and p.buffer(-TOOL_D / 2).is_empty:
            errs.append("hole smaller than the bit at %.1f, %.1f" % (p.centroid.x, p.centroid.y))
    # every relieved corner must be reachable by the bit
    r, gap = TOOL_D / 2, 0.0
    for c in relieved:
        pt = Point(c)
        layer, p = min(new, key=lambda e: e[1].exterior.distance(pt))
        near = pt.buffer(12)
        waste = p.intersection(near) if layer == "CUT_INNER" else near.difference(p)
        short = waste.buffer(-r, quad_segs=32).buffer(r, quad_segs=32).distance(pt)
        gap = max(gap, short)
        if short > 0.03:
            errs.append("bit stops %.2f mm short of the corner %.1f, %.1f" % (short, c[0], c[1]))
    # thinnest strip of wood between two cut lines of one part
    inner = [p for l, p in new if l == "CUT_INNER"]
    outer = [p for l, p in new if l == "CUT_OUTER"]
    web = math.inf
    for i, h in enumerate(inner):
        web = min([web] + [h.distance(o.exterior) for o in outer] + [h.distance(k) for k in inner[i + 1:]])
    if minseg < 0.04:
        errs.append("micro segment %.4f mm" % minseg)
    return errs, worst, minseg, gap, web


def sheet_map(src, path, title):
    """picture only: which part lies where on the sheet (labels are not in the ArtCAM DXF)"""
    loops = read_dxf(src)
    rows = open(src, encoding="utf-8", errors="replace").read().split("\n")
    pairs = [(int(rows[i]), rows[i + 1].strip()) for i in range(0, len(rows) - 1, 2)]
    texts, cur = [], None
    for code, val in pairs + [(0, "")]:
        if code == 0:
            if cur is not None:
                texts.append((float(cur[10]), float(cur[20]), cur[1]))
            cur = {} if val == "TEXT" else None
        elif cur is not None:
            cur[code] = val
    sheet = Polygon([p for l, p, _ in loops if l == "SHEET_NOT_CUT"][0])
    w, h = sheet.bounds[2], sheet.bounds[3]
    fig, ax = plt.subplots(figsize=(16, 16 * h / w + 0.6))
    for layer, pts, _ in loops:
        x, y = zip(*(pts + pts[:1]))
        ax.plot(x, y, color="#999999" if layer == "SHEET_NOT_CUT" else "#111111", lw=0.6)
    for x, y, t in texts:
        ax.text(x, y, t, color="#B00020", fontsize=10, weight="bold")
    ax.set_aspect("equal"); ax.axis("off"); ax.set_title(title, fontsize=13)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


README = """Pulsar V2.4 - файлы для ArtCAM 2018
====================================

Формат: DXF R12 (AutoCAD), единицы - МИЛЛИМЕТРЫ, масштаб 1:1.

КАК ОТКРЫТЬ
1. Распакуйте архив в папку с латинским путём, например C:\\FTC
2. В ArtCAM создайте новую модель в МИЛЛИМЕТРАХ, начало координат - левый нижний угол:
     4mm\\SHEET_4mm.dxf      - модель 1500 x 750 мм, фанера 4 мм
     1_5mm\\SHEET_1_5mm.dxf  - модель 600 x 450 мм, фанера 1.5 мм
     TEST_4mm.dxf           - тестовый образец, резать ПЕРВЫМ
3. Импортируйте векторы из DXF (File > Import > Vector Data). Если спросят единицы - Millimeters.
   Не центрируйте и не масштабируйте: детали уже разложены с отступом 10 мм от угла.
4. Проверка масштаба: SHEET_4mm занимает 1483 x 709 мм.

СЛОИ
  CUT_INNER - отверстия и окна, резать ПЕРВЫМИ (внутри контура)
  CUT_OUTER - наружные контуры, резать ПОСЛЕДНИМИ (снаружи контура)

ЛИСТЫ ИЛИ ДЕТАЛИ
  Резать ЛИБО раскрой (SHEET_*.dxf), ЛИБО отдельные детали (PARTS) - не оба сразу.
  Каждая деталь - 1 шт. Не зеркалить. Номера деталей на листе: MAP_*.png

РЕЗКА НА ФРЕЗЕРНОМ ЧПУ - прочитать до резки!
  * Фреза 3 мм или 3.175 мм. Толще нельзя: детали не соберутся.
  * В углах пазов и у основания шипов уже сделаны круглые выборки ("косточки").
    Так и задумано - не убирать и не сглаживать.
  * Профильная обработка: CUT_INNER - фреза ВНУТРИ контура (Inside),
    CUT_OUTER - фреза СНАРУЖИ (Outside). Резать по самой линии нельзя -
    размеры уйдут на диаметр фрезы.
  * Отверстия 3.4 мм (их большинство) лучше сверлить сверлом 3.4 мм по центрам
    окружностей.
  * Деталям нужны перемычки (bridges), чтобы их не вырвало.
    Зазор между деталями на листе 6 мм.
  * Резать насквозь, с заходом 0.2-0.3 мм в подложку.
  * После резки на F4-05 шесть отверстий 3.4 мм вокруг отверстия шестерни турели
    зенковать сверху под винты M3 с потайной головкой.
  * Замерить толщину листа: 4.0 +/- 0.15 мм и 1.5 +/- 0.1 мм. Сначала TEST_4mm.dxf:
    проверить пазы 4.2 мм и отверстия 9.1 мм под подшипник.

ЕСЛИ ОПЯТЬ ОШИБКА
  Пришлите фото экрана с полным текстом ошибки и имя файла, на котором она возникла.
"""


def main():
    if os.path.isdir(DST):
        shutil.rmtree(DST)
    jobs = []
    for sub, tag in (("4 мм", "4mm"), ("1.5 мм", "1_5mm")):
        for f in sorted(glob.glob(os.path.join(SRC, sub, "*.dxf"))):
            jobs.append((f, os.path.join(tag, "PARTS", os.path.basename(f).split("_")[0] + ".dxf")))
    jobs.append((glob.glob(os.path.join(SRC, "Тестовый образец", "*.dxf"))[0], "TEST_4mm.dxf"))
    for tag, key in (("4mm", "RASKROY_4_mm"), ("1_5mm", "RASKROY_1_5_mm")):
        src = glob.glob(os.path.join(SRC, "Раскрой листа", key + "*.dxf"))[0]
        jobs.append((src, os.path.join(tag, "SHEET_%s.dxf" % tag)))

    failed = False
    for src, rel in jobs:
        out = os.path.join(DST, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        circles, polys, relieved = convert(src)
        write_r12(out, circles, polys)
        errs, worst, minseg, gap, web = verify(src, out, relieved)
        failed |= bool(errs)
        print("%-24s circles=%3d polylines=%3d reliefs=%3d max dev=%.3f corner gap=%.3f min web=%s %s" % (
            rel, len(circles), len(polys), len(relieved), worst, gap, "-" if web == math.inf else "%.2f" % web,
            "OK" if not errs else errs[:6]))
    for tag in ("4mm", "1_5mm"):
        src = [s for s, rel in jobs if rel.endswith("SHEET_%s.dxf" % tag)][0]
        sheet_map(src, os.path.join(DST, tag, "MAP_%s.png" % tag), "Pulsar V2.4 - %s" % tag.replace("_", "."))
    with open(os.path.join(DST, "README_RU.txt"), "w", encoding="utf-8-sig", newline="\r\n") as f:
        f.write(README)
    if failed:
        raise SystemExit("verification failed")
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(DST):
            for name in sorted(files):
                p = os.path.join(base, name)
                z.write(p, os.path.relpath(p, DST))
    print("files:", len(jobs), "->", DST, "|", ZIP)


if __name__ == "__main__":
    main()
