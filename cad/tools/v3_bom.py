"""Pulsar V3 parts list from Onshape body dumps (export/belt_dt/v3/bodies_*.json, made in the browser from each Part Studio).
Groups bodies by name, sorts them into print (PETG), plywood (birch), bought/kit parts and fasteners, estimates PETG mass and
checks the overall bounding box against the 457.2 mm start cube. Output: docs/Pulsar_V3_BOM.md."""
import glob
import json
import os
import re
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SRC = os.path.join(ROOT, "export", "belt_dt", "v3")
OUT = os.path.join(ROOT, "docs", "Pulsar_V3_BOM.md")
PETG_G_CM3, FILL = 1.27, 0.55          # print mass estimate: solid volume x density x ~55 % (walls + 30-40 % infill)
BIRCH_G_CM3 = 0.68
# real goBILDA / REV parts that live in the assembly, not in a Part Studio (world bbox, mm)
ASSEMBLY_ONLY = {"mecanum wheels 104 mm (x4)": ([-236, -184.5, 0], [236, 184.5, 104])}


def kind(n):
    s = n.lower()
    if "screw" in s or "nut m" in s:
        return "fastener"
    if "envelope" in s or "goBILDA".lower() in s and "motor" in s or "rev-41-1267" in s or "bearing" in s and "1611" in s:
        return "bought"
    if "petg" in s or "pla" in s:
        return "print"
    if "birch" in s or "plywood" in s:
        return "plywood"
    if "belt" in s or "pulley" in s or "shaft" in s or "hex" in s or "rex" in s:
        return "bought"
    return "other"


def main():
    rows = defaultdict(lambda: {"n": 0, "v": 0.0, "src": set()})
    lo, hi = [1e9] * 3, [-1e9] * 3
    for f in sorted(glob.glob(os.path.join(SRC, "bodies_*.json"))):
        src = os.path.basename(f)[7:-5]
        for b in json.load(open(f)):
            key = re.sub(r"\s*<\d+>$", "", b["n"])
            rows[key]["n"] += 1
            rows[key]["v"] += b["v"]
            rows[key]["src"].add(src)
            for i in range(3):
                lo[i] = min(lo[i], b["lo"][i]); hi[i] = max(hi[i], b["hi"][i])
    for _, (l, h) in ASSEMBLY_ONLY.items():
        for i in range(3):
            lo[i] = min(lo[i], l[i]); hi[i] = max(hi[i], h[i])
    groups = defaultdict(list)
    for k, r in rows.items():
        groups[kind(k)].append((k, r))
    L = ["# Pulsar V3 — список деталей (из моделей Onshape)", "",
         "Собрано скриптом `cad/tools/v3_bom.py` из Part Studio шасси, турели+шутера и интейка. "
         "Масса PETG — оценка: объём тела × 1.27 г/см³ × 0.55 (стенки + 30–40 % заполнения). Модели-«конверты» (моторы, маховики) — покупные или из набора.", ""]
    size = [hi[i] - lo[i] for i in range(3)]
    ok = all(s <= 457.2 for s in size)
    L += [f"**Габарит (все тела + колёса):** X {size[0]:.0f} × Y {size[1]:.0f} × Z {size[2]:.0f} мм "
          f"({'в кубе 457.2 — OK' if ok else 'БОЛЬШЕ 457.2 — проверить'}), X {lo[0]:.0f}..{hi[0]:.0f}, Y {lo[1]:.0f}..{hi[1]:.0f}, Z {lo[2]:.0f}..{hi[2]:.0f}.", ""]
    titles = {"print": "Печать (PETG, Bambu A1)", "plywood": "Фанера 6 мм (лазер/ЧПУ)", "bought": "Покупные / из наборов",
              "fastener": "Крепёж (модели в CAD)", "other": "Прочее"}
    tot_petg = 0
    for g in ("print", "plywood", "bought", "fastener", "other"):
        if not groups[g]:
            continue
        L += [f"## {titles[g]}", "", "| Деталь | Шт. | Объём, см³ | Масса, г | Откуда |", "|---|---|---|---|---|"]
        for k, r in sorted(groups[g]):
            v = r["v"] / 1000
            m = v * PETG_G_CM3 * FILL if g == "print" else v * BIRCH_G_CM3 if g == "plywood" else None
            if g == "print":
                tot_petg += m
            L.append(f"| {k} | {r['n']} | {v:.1f} | {'' if m is None else f'{m:.0f}'} | {', '.join(sorted(r['src']))} |")
        L.append("")
    L += [f"**PETG всего ≈ {tot_petg:.0f} г** (оценка, без поддержек).", ""]
    open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("bbox", [round(s) for s in size], "PETG g", round(tot_petg), "rows", len(rows))


if __name__ == "__main__":
    main()
