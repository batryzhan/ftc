# -*- coding: utf-8 -*-
"""Pulsar V2 - builds the workshop folder "Фанера FTC": plywood DXFs only, size table, preview sheet.

Inputs : export/v2/dxf (parts, test coupon, nesting) written by v2_make_dxf.py / v2_cut_spec.py,
         part IDs and Russian names from META in v2_cut_spec.py, the cut-spec PDF in docs/.
Output : "Фанера FTC/"   (every DXF is read back and checked before it is listed)
Usage  : python cad/tools/v2_plywood_folder.py
The source DXFs hold the raw sketch loops; Onshape extrudes outline minus holes. The folder gets exactly that
boolean result (no cut lines in empty space, no crossing contours). Screw holes that fall off a part are a model
defect: they are reported in ПРОЧТИ.md, not silently dropped.
"""
import ast, math, os, re, shutil, sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, "export", "v2", "dxf")
PDF = os.path.join(ROOT, "docs", "Pulsar_V2.4_TZ_lazernaya_rezka_fanery.pdf")
DST = os.path.join(ROOT, "Фанера FTC")
DIRS = {4.0: "4 мм", 1.5: "1.5 мм", "test": "Тестовый образец", "nest": "Раскрой листа"}


def part_meta():
    """META literal from v2_cut_spec.py (parsed, not imported: importing it rewrites files)."""
    tree = ast.parse(open(os.path.join(HERE, "v2_cut_spec.py"), encoding="utf-8").read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "META":
            return ast.literal_eval(node.value)
    raise SystemExit("META not found in v2_cut_spec.py")


def source_file(design_name):
    stem = re.sub(r"[^A-Za-z0-9]+", "_", design_name).strip("_")
    hits = [f for f in os.listdir(SRC) if f == stem + ".dxf" or (f.startswith(stem + "_flat_blank") and f.endswith(".dxf"))]
    if len(hits) != 1:
        raise SystemExit("expected one DXF for %r, found %r" % (design_name, hits))
    return os.path.join(SRC, hits[0])


def read_dxf(path):
    """[(layer, [(x, y), ...], closed)] for every POLYLINE of an R12 ASCII DXF."""
    rows = open(path, encoding="utf-8", errors="replace").read().split("\n")
    pairs = [(int(rows[i]), rows[i + 1].strip()) for i in range(0, len(rows) - 1, 2)]
    loops, cur, vert = [], None, None
    for code, val in pairs:
        if code == 0:
            if vert is not None:
                cur["pts"].append((vert[10], vert[20])); vert = None
            if val == "POLYLINE":
                cur = {"layer": "", "pts": [], "closed": False}
            elif val == "VERTEX":
                vert = {}
            elif val == "SEQEND":
                loops.append((cur["layer"], cur["pts"], cur["closed"])); cur = None
        elif vert is not None and code in (10, 20):
            vert[code] = float(val)
        elif cur is not None and vert is None:
            if code == 8:
                cur["layer"] = val
            elif code == 70:
                cur["closed"] = bool(int(val) & 1)
    return loops


def load_part(path):
    """geometry + list of defects of a single-part DXF"""
    loops = read_dxf(path)
    bad = ["open contour" for _, _, closed in loops if not closed]
    outers = [Polygon(p) for l, p, _ in loops if l == "CUT_OUTER"]
    holes = [Polygon(p) for l, p, _ in loops if l == "CUT_INNER"]
    if len(outers) != 1:
        raise SystemExit("%s: %d outer contours" % (path, len(outers)))
    outer = outers[0]
    if not all(g.is_valid for g in [outer] + holes):
        bad.append("self-intersecting contour")
    bad += ["hole outside the part" for h in holes if h.is_valid and not outer.contains(h)]
    web = math.inf
    for i, h in enumerate(holes):
        web = min(web, h.distance(outer.exterior))
        for g in holes[i + 1:]:
            if h.intersects(g):
                bad.append("overlapping holes")
            web = min(web, h.distance(g))
    x0, y0, x1, y1 = outer.bounds
    cut = outer.exterior.length + sum(h.exterior.length for h in holes)
    return dict(outer=outer, holes=holes, w=x1 - x0, h=y1 - y0, origin=(x0, y0), web=web, bad=bad,
                area=outer.area - sum(h.area for h in holes), cut=cut)


def clean(outer, holes):
    """CAD result of outline minus holes -> (polygon, area of dropped slivers)"""
    res = outer.difference(unary_union(holes)) if holes else outer
    if res.geom_type == "Polygon":
        return res, 0.0
    big = max(res.geoms, key=lambda g: g.area)
    return big, res.area - big.area


def write_dxf(path, entities):
    """R12 ASCII; entities: ("poly", layer, points) or ("text", layer, x, y, height, text)"""
    out = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for e in entities:
        if e[0] == "poly":
            out += ["0", "POLYLINE", "8", e[1], "66", "1", "70", "1"]
            for x, y in e[2]:
                out += ["0", "VERTEX", "8", e[1], "10", "%.3f" % x, "20", "%.3f" % y]
            out += ["0", "SEQEND"]
        else:
            out += ["0", "TEXT", "8", e[1], "10", "%.3f" % e[2], "20", "%.3f" % e[3], "40", "%.2f" % e[4], "1", e[5]]
    out += ["0", "ENDSEC", "0", "EOF"]
    open(path, "w", encoding="utf-8").write("\n".join(out) + "\n")


def loops_of(poly):
    """cut order: inner contours first, outline last"""
    return ([("poly", "CUT_INNER", list(r.coords)[:-1]) for r in poly.interiors]
            + [("poly", "CUT_OUTER", list(poly.exterior.coords)[:-1])])


def off_part_holes(raw):
    """round screw holes of the model that have less than half of their area on the part"""
    lost = []
    for h in raw["holes"]:
        x0, y0, x1, y1 = h.bounds
        w = x1 - x0
        is_round = w < 6 and abs(w - (y1 - y0)) < 0.35 and h.area > 0.9 * math.pi * w * w / 4
        if is_round and h.intersection(raw["outer"]).area < 0.5 * h.area:
            lost.append((round(w, 1), round(h.centroid.x, 1), round(h.centroid.y, 1)))
    return lost


def clean_nest(src, dst):
    """same sheet layout, every part replaced by its cleaned geometry (labels and sheet border kept)"""
    rows = open(src, encoding="utf-8", errors="replace").read().split("\n")
    pairs = [(int(rows[i]), rows[i + 1].strip()) for i in range(0, len(rows) - 1, 2)]
    texts, cur = [], None
    for code, val in pairs + [(0, "")]:
        if code == 0:
            if cur is not None:
                texts.append(("text", cur[8], float(cur[10]), float(cur[20]), float(cur[40]), cur[1]))
            cur = {} if val == "TEXT" else None
        elif cur is not None:
            cur[code] = val
    ents, group = [], []                    # group = [outline, hole, hole, ...] of the current part

    def flush():
        if group:
            ents.extend(loops_of(clean(Polygon(group[0]), [Polygon(g) for g in group[1:]])[0]))
            group.clear()
    for layer, pts, _ in read_dxf(src):
        if layer == "CUT_INNER":
            group.append(pts)
            continue
        flush()
        if layer == "CUT_OUTER":
            group.append(pts)
        else:
            ents.append(("poly", layer, pts))
    flush()
    write_dxf(dst, ents + texts)


def check_nest(path, parts):
    """sheet file: every part once, inside the sheet, no overlaps"""
    loops = read_dxf(path)
    sheet = Polygon([p for l, p, _ in loops if l == "SHEET_NOT_CUT"][0])
    outers = [Polygon(p) for l, p, _ in loops if l == "CUT_OUTER"]
    inner_n = sum(1 for l, _, _ in loops if l == "CUT_INNER")
    bad = []
    if len(outers) != len(parts):
        bad.append("%d parts on the sheet, expected %d" % (len(outers), len(parts)))
    want = sum(len(p["holes"]) for p in parts)
    if inner_n != want:
        bad.append("%d inner contours, expected %d" % (inner_n, want))
    if sorted(round(o.area) for o in outers) != sorted(round(p["outer"].area) for p in parts):
        bad.append("part outlines differ from the single-part files")
    bad += ["part outside the sheet" for o in outers if not sheet.contains(o)]
    gap = min(a.distance(b) for i, a in enumerate(outers) for b in outers[i + 1:])
    if gap <= 0:
        bad.append("parts overlap")
    used_w = max(o.bounds[2] for o in outers); used_h = max(o.bounds[3] for o in outers)
    return dict(sheet=sheet.bounds[2:], used=(used_w, used_h), gap=gap, bad=bad)


def preview(parts, t, path):
    group = [p for p in parts if p["t"] == t]
    cols = 4 if len(group) > 4 else 2
    rows = math.ceil(len(group) / cols)
    fig, axes = plt.subplots(rows, cols, figsize=(5.2 * cols, 4.3 * rows), squeeze=False)
    for ax in axes.flat:
        ax.axis("off")
    for ax, p in zip(axes.flat, group):
        x, y = p["outer"].exterior.xy
        ax.fill(x, y, color="#C9B79C"); ax.plot(x, y, color="#111", lw=0.8)
        for g in p["holes"]:
            hx, hy = g.exterior.xy
            ax.fill(hx, hy, color="white"); ax.plot(hx, hy, color="#111", lw=0.5)
        w, h = p["w"], p["h"]; m = 0.07 * max(w, h)
        arrow = dict(arrowstyle="<->", color="#6A34D6", lw=1.1, shrinkA=0, shrinkB=0)
        ax.annotate("", (0, -m), (w, -m), arrowprops=arrow)
        ax.annotate("", (-m, 0), (-m, h), arrowprops=arrow)
        ax.text(w / 2, -m * 1.25, "%.1f" % w, ha="center", va="top", fontsize=11, color="#6A34D6", weight="bold")
        ax.text(-m * 1.25, h / 2, "%.1f" % h, ha="right", va="center", rotation=90, fontsize=11, color="#6A34D6", weight="bold")
        ax.set_xlim(-m * 2.6, w + m * 0.4); ax.set_ylim(-m * 2.6, h + m * 0.4)
        ax.set_aspect("equal")
        ax.set_title("%s  %s" % (p["id"], p["ru"]), fontsize=11, weight="bold")
    fig.suptitle("Pulsar V2 — фанера %g мм (%d дет., по 1 шт.), габариты в мм" % (t, len(group)), fontsize=15, weight="bold")
    fig.tight_layout(rect=(0, 0, 1, 1 - 0.5 / (4.3 * rows)))
    fig.savefig(path, dpi=100)
    plt.close(fig)


def workbook(parts, nests, path):
    head = ["№", "Деталь", "Где стоит", "Толщина, мм", "Кол-во", "Ширина, мм", "Высота, мм", "Площадь, см²",
            "Отверстий и окон", "Длина реза, м", "Файл DXF"]
    widths = [9, 36, 40, 13, 8, 12, 12, 14, 16, 13, 78]
    wb = Workbook(); ws = wb.active; ws.title = "Детали"
    thin = Side(style="thin", color="BBBBBB"); box = Border(left=thin, right=thin, top=thin, bottom=thin)

    def style_header(sheet, n):
        for c in sheet[1][:n]:
            c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="3A3F47")
            c.alignment = Alignment(wrap_text=True, vertical="center"); c.border = box

    ws.append(head)
    for p in parts:
        ws.append([p["id"], p["ru"], p["where"], p["t"], 1, round(p["w"], 1), round(p["h"], 1), round(p["area"] / 100, 1),
                   len(p["holes"]), round(p["cut"] / 1000, 2), p["rel"]])
    n = len(parts) + 1
    for row in ws.iter_rows(min_row=2, max_row=n):
        for c in row:
            c.border = box; c.alignment = Alignment(vertical="center")
    ws.append(["Итого", "", "", "", "=SUM(E2:E%d)" % n, "", "", "=SUM(H2:H%d)" % n, "=SUM(I2:I%d)" % n, "=SUM(J2:J%d)" % n])
    for c in ws[n + 1]:
        c.font = Font(bold=True)
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    style_header(ws, len(head)); ws.freeze_panes = "C2"; ws.auto_filter.ref = "A1:K%d" % n

    s2 = wb.create_sheet("Листы")
    s2.append(["Толщина, мм", "Лист в файле раскроя, мм", "Занято деталями, мм", "Зазор между деталями (мин.), мм", "Файл раскроя"])
    for t, nz in nests:
        s2.append([t, "%.0f × %.0f" % nz["sheet"], "%.0f × %.0f" % nz["used"], round(nz["gap"], 1), nz["rel"]])
    for i, w in enumerate([14, 28, 24, 34, 68]):
        s2.column_dimensions[chr(65 + i)].width = w
    style_header(s2, 5)
    for sh in (ws, s2):
        sh.page_setup.orientation = "landscape"; sh.page_setup.fitToWidth = 1; sh.page_setup.fitToHeight = 0
        sh.sheet_properties.pageSetUpPr.fitToPage = True
    wb.save(path)


def readme(parts, nests, coupon):
    lines = ["# Фанера FTC — Pulsar V2.4 (BIOBUZZ 2026–2027)", "",
             "Здесь только детали из фанеры. Все DXF — в миллиметрах, масштаб 1:1, каждая деталь по **1 шт.**", ""]
    broken = [p for p in parts if p["lost"]]
    if broken:
        lines += ["## ⚠ Не резать, пока не исправлена модель: %s" % ", ".join(p["id"] for p in broken), "",
                  "Часть крепёжных отверстий в CAD задана там, где у детали нет фанеры (в этих DXF их нет). "
                  "Подробности: `python cad/tools/v2_mount_audit.py`.", ""]
    else:
        lines += ["**Версия V2.4.** После V2.3 изменились F4-02, F4-05, F4-16 и F1-03: старые копии этих четырёх файлов не использовать.", "",
                  "**Изменение 29.11.2026: F4-02 и F4-04.** Одно отверстие Ø3.4 в каждой перенесено: на 10 мм ближе к переду робота и на 3 мм ниже "
                  "(на чертеже F4-02: X 358.0, Y 84.0; F4-04: X 358.0, Y 97.0 от левого нижнего угла габарита). Если эти детали уже вырезаны по старым файлам, "
                  "просверлите по одному новому отверстию Ø3.4, старое оставьте пустым.", "",
                  "После резки: на F4-05 шесть отверстий Ø3.4 вокруг подшипника шестерни турели зенковать сверху под винты M3 с потайной головкой (Core Hex).", ""]
    lines += ["| Папка / файл | Что внутри |", "| :-- | :-- |",
             "| `4 мм/` | %d деталей, берёзовая фанера 4 мм |" % sum(p["t"] == 4 for p in parts),
             "| `1.5 мм/` | %d детали, гибкая берёзовая фанера 1.5 мм |" % sum(p["t"] == 1.5 for p in parts),
             "| `Тестовый образец/` | вырезать **первым** и проверить посадки |",
             "| `Раскрой листа/` | те же детали, уже разложенные на листе |",
             "| `Размеры деталей.xlsx` | таблица размеров и листов |",
             "| `Размеры 4 мм.png`, `Размеры 1.5 мм.png` | картинки деталей с габаритами |",
             "| `ТЗ на лазерную резку.pdf` | требования, допуски, чертежи с координатами отверстий |", "",
             "В PDF папки названы по-старому: `DXF/` — это `4 мм/` и `1.5 мм/`, `test/` — `Тестовый образец/`, "
             "`nesting/` — `Раскрой листа/`. К именам файлов деталей здесь добавлен номер (F4-01…).", "",
             "**Для фрезерного ЧПУ (ArtCAM) отдавать только `ArtCAM_2018/` (архив `docs/Pulsar_V2.4_ArtCAM2018.zip`)** — остальные DXF сделаны под лазер, без выборок в углах.", "",
              "## Перед резкой", "",
             "1. Замерить толщину листа. Норма: 4.0 ± 0.15 мм и 1.5 ± 0.1 мм; иначе пазы надо пересчитать.",
             "2. Вырезать образец `%s` и проверить: отверстия Ø9.1 под подшипник, пазы 4.2 мм под шипы." % coupon,
             "3. Размеры номинальные — компенсацию ширины реза (kerf) включает мастерская.",
             "4. Сначала слой `CUT_INNER`, потом `CUT_OUTER`. Слои `SHEET_NOT_CUT` и `LABEL_NOT_CUT` не резать.",
             "5. Файл режется **или** по одной детали, **или** раскроем — не оба сразу. Детали не зеркалить: L и R разные.", "",
             "## Листы", "", "| Толщина | Лист в раскрое | Занято деталями |", "| :-- | :-- | :-- |"]
    lines += ["| %g мм | %.0f × %.0f мм | %.0f × %.0f мм |" % ((t,) + nz["sheet"] + nz["used"]) for t, nz in nests]
    lines += ["", "## Детали", "", "| № | Деталь | Толщина | Габарит, мм |", "| :-- | :-- | :-- | :-- |"]
    lines += ["| %s | %s | %g мм | %.1f × %.1f |" % (p["id"], p["ru"], p["t"], p["w"], p["h"]) for p in parts]
    lines += ["", "Папку собирает `python cad/tools/v2_plywood_folder.py` — после изменения модели не править файлы руками."]
    open(os.path.join(DST, "ПРОЧТИ.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")


def main():
    for d in DIRS.values():
        os.makedirs(os.path.join(DST, d), exist_ok=True)
    parts, errors = [], []
    for design_name, pid, ru, where in part_meta():
        src = source_file(design_name)
        raw = load_part(src)
        t = 4.0 if pid.startswith("Ф4") else 1.5
        name = pid.replace("Ф", "F") + "_" + os.path.basename(src)
        out = os.path.join(DST, DIRS[t], name)
        poly, sliver = clean(raw["outer"], raw["holes"])
        if sliver > 1.0:
            errors.append("%s: a piece of %.1f mm2 falls off the part" % (pid, sliver))
        write_dxf(out, loops_of(poly))
        p = load_part(out)
        if abs(p["w"] - raw["w"]) > 0.01 or abs(p["h"] - raw["h"]) > 0.01:
            errors.append("%s: size changed while cleaning" % pid)
        p.update(id=pid, ru=ru, where=where, t=t, rel=DIRS[t] + "/" + name, lost=off_part_holes(raw))
        errors += ["%s: %s" % (pid, b) for b in sorted(set(p["bad"]))]
        if max(map(abs, p["origin"])) > 0.01:
            errors.append("%s: bounding box corner is not at (0, 0)" % pid)
        parts.append(p)

    # every plywood DXF in the source folder must be listed
    n_src = len([f for f in os.listdir(SRC) if f.endswith(".dxf")])
    if n_src != len(parts):
        errors.append("%d DXF files in %s but %d parts listed" % (n_src, SRC, len(parts)))

    test_files = [f for f in os.listdir(os.path.join(SRC, "test")) if f.endswith(".dxf")]
    coupons = []
    for f in test_files:
        coupons.append(load_part(os.path.join(SRC, "test", f)))
        errors += ["%s: %s" % (f, b) for b in coupons[-1]["bad"]]
        shutil.copy2(os.path.join(SRC, "test", f), os.path.join(DST, DIRS["test"], f))

    nests = []
    for t, tag in ((4.0, "RASKROY_4_mm"), (1.5, "RASKROY_1_5_mm")):
        f = [f for f in os.listdir(os.path.join(SRC, "nesting")) if f.startswith(tag)][0]
        src = os.path.join(SRC, "nesting", f)
        out = os.path.join(DST, DIRS["nest"], f)
        clean_nest(src, out)
        nz = check_nest(out, [p for p in parts if p["t"] == t] + (coupons if t == 4.0 else []))
        nz["rel"] = DIRS["nest"] + "/" + f
        errors += ["%s: %s" % (f, b) for b in sorted(set(nz["bad"]))]
        nests.append((t, nz))

    shutil.copy2(PDF, os.path.join(DST, "ТЗ на лазерную резку.pdf"))
    for t in (4.0, 1.5):
        preview(parts, t, os.path.join(DST, "Размеры %g мм.png" % t))
    workbook(parts, nests, os.path.join(DST, "Размеры деталей.xlsx"))
    readme(parts, nests, test_files[0])

    for p in parts:
        print("%s  t=%-3g  %6.1f x %6.1f  holes=%2d  min web=%s" % (
            p["id"], p["t"], p["w"], p["h"], len(p["holes"]), "-" if p["web"] == math.inf else "%.2f" % p["web"]))
    for t, nz in nests:
        print("sheet %g mm: %.0f x %.0f, used %.0f x %.0f, min gap %.2f" % ((t,) + nz["sheet"] + nz["used"] + (nz["gap"],)))
    print("parts:", len(parts), "| total area 4 mm: %.3f m2" % (sum(p["area"] for p in parts if p["t"] == 4) / 1e6))
    for p in parts:
        if p["lost"]:
            print("MODEL DEFECT %s: holes off the part (d, x, y): %s" % (p["id"], p["lost"]))
    print("ERRORS:", errors if errors else "none")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
