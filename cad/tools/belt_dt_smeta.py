"""Pulsar belt drivetrain V0.3 - smeta (bill of materials + cost) -> docs/Pulsar_Belt_Drivetrain_V0.3_Smeta.xlsx

Prices: stemshop.kz catalogue search, read 2026-12-14 (tenge). Rows marked "оценка" are market estimates the
team should replace with real quotes. Plywood area / laser cut length / PETG mass are computed from the CAD data
(export/belt_dt/implicit_plates.json and the DXF files).
"""
import json
import math
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "docs", "Pulsar_Belt_Drivetrain_V0.4_Smeta.xlsx")
DXF_DIR = os.path.join(ROOT, "export", "belt_dt", "dxf")
DATE = "14.12.2026"


def dxf_cut_length(path):
    """total cut length (mm) of an R12 DXF made by belt_dt_implicit_plates.py (POLYLINE + CIRCLE)."""
    lines = open(path).read().split("\n")
    pairs = list(zip(lines[0::2], lines[1::2]))
    total, pts, mode, cur = 0.0, [], None, {}
    for code, val in pairs:
        code, val = code.strip(), val.strip()
        if code == "0":
            if mode == "VERTEX" and "10" in cur:
                pts.append((cur["10"], cur["20"]))
            if mode == "CIRCLE" and "40" in cur:
                total += 2 * math.pi * cur["40"]
            if val == "SEQEND" and pts:
                total += sum(math.dist(pts[i], pts[(i + 1) % len(pts)]) for i in range(len(pts)))
                pts = []
            mode, cur = val, {}
        elif code in ("10", "20", "40"):
            cur[code] = float(val)
    return total


def plain_plate_stats(path):
    """functional holes only (plain solid plate): count, removed area, mass from the DXF CUT_INNER loops."""
    lines = [l.strip() for l in open(path, encoding="utf-8").read().splitlines()]
    loops, cur, layer, i = [], None, None, 0
    while i < len(lines) - 1:
        if lines[i] == "0" and lines[i + 1] == "POLYLINE":
            cur, layer = [], None
            i += 2
            continue
        if lines[i] == "0" and lines[i + 1] == "SEQEND" and cur is not None:
            if layer == "CUT_INNER" and len(cur) > 2:
                loops.append(cur)
            cur = None
        if cur is not None and lines[i] == "8" and layer is None:
            layer = lines[i + 1]
        if cur is not None and lines[i] == "10" and lines[i + 2] == "20":
            cur.append((float(lines[i + 1]), float(lines[i + 3])))
        i += 1
    removed = sum(abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))) / 2 for pts in loops)
    full = 390 * 88
    return {"n_holes": len(loops), "min_web_mm": "—", "lightening_pct": round(100 * removed / full, 1),
            "mass_g_birch_6mm": round((full - removed) * 6 * 0.68e-3, 1)}


def plywood_stats():
    inner = plain_plate_stats(os.path.join(DXF_DIR, "pod_plate_inner_x2.dxf"))
    outer = plain_plate_stats(os.path.join(DXF_DIR, "pod_plate_outer_x2.dxf"))
    deck_area = 220 * 220 - 8 * math.pi * 2.15 ** 2 - 8 * 25 * 4 - (60 * 24 + math.pi * 12 ** 2)
    cut = {f: dxf_cut_length(os.path.join(DXF_DIR, f)) for f in os.listdir(DXF_DIR) if f.endswith(".dxf")}
    cut_total = 2 * cut["pod_plate_inner_x2.dxf"] + 2 * cut["pod_plate_outer_x2.dxf"] + cut["electronics_deck_x1.dxf"]
    mass = 2 * inner["mass_g_birch_6mm"] + 2 * outer["mass_g_birch_6mm"] + deck_area * 6 * 0.68e-3
    return inner, outer, deck_area, cut, cut_total, mass


def petg_mass():
    spacer = math.pi * 5 ** 2 * 74 - 2 * math.pi * 1.4 ** 2 * 12   # Ø10 x 74, Ø2.8 pilot holes 12 deep
    bracket = 20 * 48 * 4 + 4 * 48 * 24 - 4 * math.pi * 2.15 ** 2 * 4
    vol_cm3 = (16 * spacer + 4 * bracket) / 1000
    return vol_cm3, vol_cm3 * 1.27 * 0.8                    # PETG 1.27 g/cm3, ~80 % fill (spacers printed nearly solid)


# (section, item, part no, need, pack size, unit/pack price tg, price type, have?, where it comes from / note)
def rows(cut_total_m, petg_kg):
    return [
        ("Привод", "Мотор goBILDA 5203 Yellow Jacket 13.7:1, 435 об/мин", "5203-2402-0014", 4, 1, 49507, "stemshop.kz", "уточнить",
         "в доп. наборе FTC по ТЗ — 6 шт.; если набор не пришёл — купить"),
        ("Привод", "Колёса GripForce Mecanum 104 мм, набор 4 шт. (2 Left + 2 Right slant)", "3625-0202-0104", 4, 4, 171048, "stemshop.kz", "да",
         "из шасси Strafer V5 (3209-0001-0007) старого робота"),
        ("Привод", "Хаб 1309 Sonic Hub, 8 мм REX", "1309-0016-4008", 4, 1, 7193, "stemshop.kz", "уточнить",
         "проверить, какие хабы стоят на колёсах Strafer; 1310 Hyper Hub из доп. набора — проверить посадку"),
        ("Привод", "Шкив HTD 5 мм, 16 зубьев, 8 мм REX (set-screw)", "3417-4008-0016", 8, 1, 8903, "stemshop.kz", "нет",
         "4 на моторах + 4 на валах колёс"),
        ("Привод", "Ремень HTD 5 мм, ширина 9 мм, длина 265 мм (53 зуба)", "3412-0009-0265", 4, 1, 4583, "stemshop.kz", "нет",
         "межосевое 92,5 мм (16T–16T), натяжение — пазы мотора ±2 мм"),
        ("Привод", "Вал 8 мм REX нерж., 96 мм, с E-clip", "2106-4008-0960", 4, 1, 4804, "stemshop.kz", "нет",
         "валы 80 мм из доп. набора короче нужного (пакет пластин 89 мм)"),
        ("Привод", "Подшипник фланцевый 1611, 8 мм REX × 14 мм (2 шт.)", "1611-0514-4008", 8, 2, 5393, "stemshop.kz", "уточнить",
         "в доп. наборе по ТЗ — 8 шт."),
        ("Привод", "Проставка на вал 8 мм REX, пластик, 8 мм (12 шт.)", "1520-4012-0080", 12, 12, 4447, "stemshop.kz", "нет",
         "набор шайб между подшипником, шкивом и колесом — подрезать по месту"),
        ("Каркас", "U-канал goBILDA 1120, 10 отверстий, 264 мм", "1120-0010-0264", 2, 1, 12595, "stemshop.kz", "уточнить",
         "в доп. наборе по ТЗ — 2 шт."),
        ("Каркас", "Фанера берёзовая 6 мм, лист ~1525×1525 мм (нужно 0.21 м²)", "—", 1, 1, 12000, "оценка", "нет",
         "4 пластины модулей + дека; хватит и обрезка 600×500 мм"),
        ("Каркас", f"Лазерная резка фанеры 6 мм (длина реза ≈ {cut_total_m:.1f} м по DXF)", "—", 1, 1, 15000, "оценка", "нет",
         "DXF: export/belt_dt/dxf/*.dxf; цену уточнить в мастерской"),
        ("Каркас", f"PETG-пластик: 16 проставок 74 мм + 4 кронштейна (≈ {petg_kg * 1000:.0f} г с запасом 25 %)", "—",
         round(petg_kg, 3), 1, 14000, "оценка", "нет", "цена за кг — из сметы V2.6 (Bambu PETG), печать Bambu A1"),
        ("Крепёж", "Винт M4×10, полукруглая головка (25 шт.) — мотор к пластине", "2802-0004-0010", 16, 25, 3021, "stemshop.kz", "нет",
         "головка 2.2 мм помещается в зазор 5 мм до шкива"),
        ("Крепёж", "Винт M4×12 (25 шт.) — кронштейн к U-каналу", "2802-0004-0012", 8, 25, 3200, "stemshop.kz", "нет", ""),
        ("Крепёж", "Винт M4×14 (25 шт.) — дека к U-каналам", "2802-0004-0014", 8, 25, 3289, "stemshop.kz", "нет", ""),
        ("Крепёж", "Винт M4×16 (25 шт.) — кронштейн к пластине", "2802-0004-0016", 8, 25, 3379, "stemshop.kz", "нет", ""),
        ("Крепёж", "Гайка M4 nylock", "2812-0004-0007", 24, 25, 2666, "stemshop.kz", "нет",
         "в каталоге без указания штук в упаковке — уточнить (есть и упаковка 250 шт. за 13 359 тг)"),
        ("Крепёж", "Винт M3×16 (100 шт.) — проставки модулей", "REV-41-1360-PK100", 32, 100, 12154, "stemshop.kz", "да",
         "из набора REV Starter Kit; вкручивается в отверстие Ø2.8 мм в торце PETG-проставки (без гайки)"),
        ("Электроника", "REV Control Hub", "REV-31-1595", 1, 1, 337612, "stemshop.kz", "да", "с робота V2.9"),
        ("Электроника", "REV Expansion Hub", "REV-31-1153", 1, 1, 247582, "stemshop.kz", "да", "с робота V2.9"),
        ("Электроника", "Липучка (hook-and-loop) для хабов", "REV-41-1373", 1, 1, 6978, "stemshop.kz", "да", "из набора REV"),
    ]


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    inner, outer, deck_area, cut, cut_total, ply_mass = plywood_stats()
    petg_vol, petg_g = petg_mass()
    petg_kg = petg_g * 1.25 / 1000
    data = rows(cut_total / 1000, petg_kg)

    wb = Workbook()
    ws = wb.active
    ws.title = "Смета"
    thin = Side(style="thin", color="B8C2D6")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    head_fill = PatternFill("solid", fgColor="1A5CE0")
    est_fill = PatternFill("solid", fgColor="FFF2B3")
    ask_fill = PatternFill("solid", fgColor="E3ECFB")
    bold = Font(bold=True)

    ws["A1"] = "Смета: ременное шасси Pulsar V0.4 (FTC BIOBUZZ 2026–2027), команда 38924"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = (f"Валюта: тенге (тг). Цены — каталог stemshop.kz на {DATE}. Жёлтые строки — оценка, замените ценой мастерской/магазина. "
                "Голубые — «уточнить»: деталь должна прийти в доп. наборе FTC по ТЗ или стоит на шасси Strafer; проверьте наличие.")
    ws["A2"].alignment = Alignment(wrap_text=True)
    ws.merge_cells("A2:L2")
    ws.row_dimensions[2].height = 32
    hdr = ["№", "Раздел", "Позиция", "Артикул", "Нужно, шт.", "В упаковке", "Упаковок", "Цена упаковки, тг", "Сумма, тг",
           "Тип цены", "Есть у команды", "Откуда / примечание"]
    for c, h in enumerate(hdr, 1):
        cell = ws.cell(row=4, column=c, value=h)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = head_fill
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = border
    r0 = 5
    for i, (sec, item, pn, need, pack, price, ptype, have, note) in enumerate(data):
        r = r0 + i
        vals = [i + 1, sec, item, pn, need, pack, None, price, None, "официальная" if ptype == "stemshop.kz" else "оценка", have,
                note]
        for c, v in enumerate(vals, 1):
            ws.cell(row=r, column=c, value=v)
        ws.cell(row=r, column=7, value=f"=IF(F{r}=1,E{r},ROUNDUP(E{r}/F{r},0))")
        ws.cell(row=r, column=9, value=f"=G{r}*H{r}")
        for c in range(1, 13):
            cell = ws.cell(row=r, column=c)
            cell.border = border
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            if ptype != "stemshop.kz":
                cell.fill = est_fill
            elif have == "уточнить":
                cell.fill = ask_fill
        for c in (8, 9):
            ws.cell(row=r, column=c).number_format = "# ##0"
    rl = r0 + len(data) - 1
    rng = lambda col: f"{col}{r0}:{col}{rl}"
    tot = [
        ("ВСЕГО: стоимость шасси (все детали)", f"=SUM({rng('I')})"),
        ("Уже есть у команды", f"=SUMIFS({rng('I')},{rng('K')},\"да\")"),
        ("Купить обязательно (ремни, шкивы, валы, крепёж, фанера, резка, PETG)", f"=SUMIFS({rng('I')},{rng('K')},\"нет\")"),
        ("Уточнить наличие (доп. набор по ТЗ / Strafer)", f"=SUMIFS({rng('I')},{rng('K')},\"уточнить\")"),
        ("Худший случай к покупке (нет + уточнить)", f"=I{rl + 4}+I{rl + 5}"),
    ]
    for k, (label, f) in enumerate(tot):
        r = rl + 2 + k
        ws.cell(row=r, column=3, value=label).font = bold
        c = ws.cell(row=r, column=9, value=f)
        c.font = bold
        c.number_format = "# ##0"
    ws.cell(row=rl + 8, column=3, value="Справка (в итог не входит): аккумулятор REV-31-1302 и выключатель REV-31-1387 есть у команды; "
                                         "кабели моторов/энкодеров — проверить комплектность моторов 5203.")
    widths = [5, 12, 52, 20, 10, 10, 10, 14, 13, 13, 12, 50]
    for c, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(c)].width = w
    ws.freeze_panes = "A5"

    # ---- sheet 2: plywood / print data from CAD ----
    w2 = wb.create_sheet("Фанера и печать")
    w2.append(["Деталь", "Кол-во", "Размер, мм", "Функц. отверстий", "Мин. перемычка, мм", "Облегчение, %",
               "Масса 1 шт., г (берёза 0.68 г/см³)", "Длина реза 1 шт., м", "DXF"])
    w2.append(["Внутренняя пластина модуля (сплошная)", 2, "390 × 88 × 6", inner["n_holes"], inner["min_web_mm"],
               inner["lightening_pct"], inner["mass_g_birch_6mm"], round(cut["pod_plate_inner_x2.dxf"] / 1000, 2), "pod_plate_inner_x2.dxf"])
    w2.append(["Наружная пластина модуля (сплошная)", 2, "390 × 88 × 6", outer["n_holes"], outer["min_web_mm"],
               outer["lightening_pct"], outer["mass_g_birch_6mm"], round(cut["pod_plate_outer_x2.dxf"] / 1000, 2), "pod_plate_outer_x2.dxf"])
    w2.append(["Дека электроники", 1, "220 × 220 × 6", 0, "—", "—", round(deck_area * 6 * 0.68e-3, 1),
               round(cut["electronics_deck_x1.dxf"] / 1000, 2), "electronics_deck_x1.dxf"])
    w2.append([])
    w2.append(["Итого фанера, г", round(ply_mass, 0)])
    w2.append(["Итого длина реза, м", round(cut_total / 1000, 2)])
    w2.append([])
    w2.append(["PETG: 16 проставок Ø10×72 мм + 4 кронштейна, объём, см³", round(petg_vol, 1)])
    w2.append(["PETG масса (заполнение ~80 %), г", round(petg_g, 0)])
    w2.append(["PETG с запасом 25 %, г", round(petg_g * 1.25, 0)])
    for c in range(1, 10):
        w2.cell(row=1, column=c).font = bold
        w2.column_dimensions[get_column_letter(c)].width = 22 if c > 1 else 52

    # ---- sheet 3: what is in the CAD (Onshape assembly "Drivetrain V0.3") ----
    w3 = wb.create_sheet("Детали в CAD")
    w3.append(["Деталь в сборке Onshape", "Кол-во", "Модель"])
    for row in [
        ("goBILDA 5203 мотор 435 об/мин", 4, "оригинальная модель goBILDA"),
        ("goBILDA мекануме 104 мм (2 Left + 2 Right slant)", 4, "оригинальная модель goBILDA"),
        ("goBILDA 1309 Sonic Hub", 4, "оригинальная модель goBILDA"),
        ("goBILDA U-канал 1120 264 мм", 2, "оригинальная модель goBILDA"),
        ("REV Control Hub REV-31-1595", 1, "официальная модель REV"),
        ("REV Expansion Hub REV-31-1153", 1, "копия модели REV из публичной библиотеки Onshape"),
        ("Пластины модулей 6 мм (сплошные)", 4, "FeatureScript pulsarBeltDrivetrain"),
        ("Дека электроники 6 мм", 1, "FeatureScript"),
        ("Проставки модулей PETG 74 мм", 16, "FeatureScript"),
        ("Винты M4 (16+8+8+8) и M3×16 (32), гайки M4 (24)", 96, "упрощённые модели (FeatureScript)"),
        ("Кронштейны канал–пластина PETG", 4, "FeatureScript"),
        ("Подшипники 1611", 8, "упрощённая модель (FeatureScript)"),
        ("Валы 96 мм", 4, "упрощённая модель"),
        ("Шкивы 16T", 8, "упрощённая модель"),
        ("Ремни 265 мм", 4, "упрощённая модель"),
    ]:
        w3.append(list(row))
    w3.column_dimensions["A"].width = 52
    w3.column_dimensions["C"].width = 52
    for c in range(1, 4):
        w3.cell(row=1, column=c).font = bold

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    wb.save(OUT)
    print("saved", OUT)
    print("cut total m", round(cut_total / 1000, 2), "ply g", round(ply_mass), "petg g", round(petg_g * 1.25))
    # quick totals for the report (without Excel)
    tot_all = sum(math.ceil(n / p) * pr if p > 1 else n * pr for _, _, _, n, p, pr, _, _, _ in data)
    by = {}
    for _, _, _, n, p, pr, _, have, _ in data:
        by[have] = by.get(have, 0) + (math.ceil(n / p) * pr if p > 1 else n * pr)
    print("total", round(tot_all), {k: round(v) for k, v in by.items()})


if __name__ == "__main__":
    main()
