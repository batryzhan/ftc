"""Один DXF для ArtCAM 2018 со ВСЕЙ фанерой: лист 4 мм + лист 1.5 мм + тестовый образец рядом друг с другом.

Берёт уже готовые файлы Фанера FTC/ArtCAM_2018 (SHEET_4mm, SHEET_1_5mm, TEST_4mm), геометрию не меняет,
только сдвигает листы по X/Y и разносит по слоям:
    CUT_INNER / CUT_OUTER           - лист 4 мм
    CUT_INNER_1_5 / CUT_OUTER_1_5   - лист 1.5 мм
    TEST_INNER / TEST_OUTER         - тестовый образец 4 мм (резать первым)
Запуск: python cad/tools/v2_artcam_all.py
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "Фанера FTC", "ArtCAM_2018")
OUT = os.path.join(SRC, "ALL_PLYWOOD.dxf")
PNG = os.path.join(SRC, "ALL_PLYWOOD_MAP.png")

# (файл, суффикс слоя, сдвиг X, сдвиг Y, подпись)
JOBS = [
    (os.path.join("4mm", "SHEET_4mm.dxf"), "", 0.0, 0.0, "лист 4 мм (1500 x 750)"),
    (os.path.join("1_5mm", "SHEET_1_5mm.dxf"), "_1_5", 1600.0, 0.0, "лист 1.5 мм (600 x 450)"),
    ("TEST_4mm.dxf", None, 1600.0, 500.0, "тест 4 мм (резать первым)"),
]
LAYERS = [("CUT_INNER", 1), ("CUT_OUTER", 5), ("CUT_INNER_1_5", 3), ("CUT_OUTER_1_5", 4), ("TEST_INNER", 6), ("TEST_OUTER", 2)]


def parse(path):
    """-> ([(layer, cx, cy, r)], [(layer, [(x, y)])]) из R12 ASCII DXF, который пишет v2_artcam.write_r12"""
    rows = open(path, encoding="ascii").read().replace("\r", "").split("\n")
    pairs = [(int(rows[i]), rows[i + 1].strip()) for i in range(0, len(rows) - 1, 2)]
    circles, polys, inside, cur = [], [], False, None
    for code, val in pairs:
        if code == 2 and val == "ENTITIES":
            inside = True
        elif not inside:
            continue
        elif code == 0:
            if val == "CIRCLE":
                cur = {"t": "C"}; circles.append(cur)
            elif val == "POLYLINE":
                cur = {"t": "P", "pts": []}; polys.append(cur)
            elif val == "VERTEX":
                cur["pts"].append({})
            elif val not in ("SEQEND", "ENDSEC", "EOF"):
                raise SystemExit("unexpected entity " + val)
        elif cur is not None:
            tgt = cur["pts"][-1] if cur["t"] == "P" and cur["pts"] else cur
            tgt.setdefault(code, val)
    c = [(e[8], float(e[10]), float(e[20]), float(e[40])) for e in circles]
    p = [(e[8], [(float(v[10]), float(v[20])) for v in e["pts"]]) for e in polys]
    return c, p


def layer_name(base, suffix):
    if suffix is None:
        return base.replace("CUT_", "TEST_")
    return base + suffix


def main():
    circles, polys, labels = [], [], []
    for rel, suf, dx, dy, label in JOBS:
        c, p = parse(os.path.join(SRC, rel))
        circles += [(layer_name(l, suf), x + dx, y + dy, r) for l, x, y, r in c]
        polys += [(layer_name(l, suf), [(x + dx, y + dy) for x, y in pts]) for l, pts in p]
        xs = [x + dx for _, pts in p for x, _ in pts]
        ys = [y + dy for _, pts in p for _, y in pts]
        labels.append((label, min(xs), min(ys), max(xs), max(ys)))
        print("%-26s %4d кругов, %4d контуров, габарит %.0f x %.0f мм, сдвиг (%g, %g)" % (
            label, len(c), len(p), max(xs) - min(xs), max(ys) - min(ys), dx, dy))
    allx = [x for _, pts in polys for x, _ in pts]
    ally = [y for _, pts in polys for _, y in pts]
    out = []

    def g(code, val):
        out.append("%3d" % code)
        out.append("%.3f" % val if isinstance(val, float) else str(val))

    def point(x, y, base=10):
        g(base, float(x)); g(base + 10, float(y)); g(base + 20, 0.0)

    g(0, "SECTION"); g(2, "HEADER"); g(9, "$ACADVER"); g(1, "AC1009")
    g(9, "$INSBASE"); point(0, 0); g(9, "$EXTMIN"); point(min(allx), min(ally)); g(9, "$EXTMAX"); point(max(allx), max(ally))
    g(0, "ENDSEC")
    g(0, "SECTION"); g(2, "TABLES")
    g(0, "TABLE"); g(2, "LTYPE"); g(70, 1)
    g(0, "LTYPE"); g(2, "CONTINUOUS"); g(70, 0); g(3, "Solid line"); g(72, 65); g(73, 0); g(40, 0.0)
    g(0, "ENDTAB")
    g(0, "TABLE"); g(2, "LAYER"); g(70, len(LAYERS))
    for name, color in LAYERS:
        g(0, "LAYER"); g(2, name); g(70, 0); g(62, color); g(6, "CONTINUOUS")
    g(0, "ENDTAB"); g(0, "ENDSEC")
    g(0, "SECTION"); g(2, "BLOCKS"); g(0, "ENDSEC")
    g(0, "SECTION"); g(2, "ENTITIES")
    for layer, cx, cy, r in circles:
        g(0, "CIRCLE"); g(8, layer); point(cx, cy); g(40, r)
    for layer, pts in polys:
        g(0, "POLYLINE"); g(8, layer); g(66, 1); point(0, 0); g(70, 1)
        for x, y in pts:
            g(0, "VERTEX"); g(8, layer); point(x, y)
        g(0, "SEQEND"); g(8, layer)
    g(0, "ENDSEC"); g(0, "EOF")
    with open(OUT, "w", encoding="ascii", newline="\r\n") as f:
        f.write("\n".join(out) + "\n")

    # проверка: перечитываем и сверяем количество
    c2, p2 = parse(OUT)
    assert len(c2) == len(circles) and len(p2) == len(polys), "число объектов не совпало"
    print("записано: %s  (%d кругов, %d контуров, габарит %.0f x %.0f)" % (OUT, len(c2), len(p2), max(allx) - min(allx), max(ally) - min(ally)))

    colors = {"CUT_INNER": "#d33", "CUT_OUTER": "#3b6fd4", "CUT_INNER_1_5": "#2a9d4a", "CUT_OUTER_1_5": "#18a0b0", "TEST_INNER": "#b3a", "TEST_OUTER": "#d90"}
    fig, ax = plt.subplots(figsize=(15, 8), facecolor="white")
    for layer, pts in polys:
        xs, ys = zip(*(pts + [pts[0]]))
        ax.plot(xs, ys, color=colors[layer], lw=0.5)
    for layer, cx, cy, r in circles:
        ax.add_patch(plt.Circle((cx, cy), r, fill=False, ec=colors[layer], lw=0.5))
    for label, x0, y0, x1, y1 in labels:
        ax.add_patch(plt.Rectangle((x0 - 4, y0 - 4), x1 - x0 + 8, y1 - y0 + 8, fill=False, ls="--", ec="#888", lw=0.8))
        ax.text(x0, y1 + 8, label, fontsize=9, color="#333")
    ax.set_aspect("equal")
    ax.set_title("ALL_PLYWOOD.dxf - вся фанера Pulsar V2.4 в одном файле (мм)")
    ax.grid(alpha=0.2)
    fig.tight_layout()
    fig.savefig(PNG, dpi=100)


if __name__ == "__main__":
    main()
