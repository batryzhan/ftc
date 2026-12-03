# -*- coding: utf-8 -*-
"""Pulsar V2.4 x REV FTC Starter Kit V3.1 (REV-45-3529): does the kit cover the robot?

Inputs : cad/data/rev_45_3529_bom.json  (the 89 lines of the REV Visual BOM, parsed 2026-12-02 from
         https://www.revrobotics.com/content/docs/REV-45-3529_FTC_Starter_Kit_V3.1-Visual_BOM.pdf)
         v3_lego_steps.py (screw totals, shaft cut plan, BUY list)
Output : docs/Pulsar_V2.4_Kit_BOM_Check.pdf
Usage  : python cad/tools/v3_kit_check.py
"""
import collections, html, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import v3_lego_steps as L

E = html.escape
BOM = json.load(open(os.path.join(ROOT, "cad", "data", "rev_45_3529_bom.json"), encoding="utf-8"))
OUT_HTML = os.path.join(ROOT, "export", "lego", "kit_check.html")
OUT_PDF = os.path.join(ROOT, "docs", "Pulsar_V2.6_Kit_BOM_Check.pdf")

# ---- screw totals from the manual steps
SC = collections.Counter()
for st in L.STEPS:
    for s in st["screws"]:
        SC[s["code"]] += s["qty"]
BARS = L.shaft_plan()
N_BAR = collections.Counter(b["pn"] for b in BARS)
N_BUY = sum(1 for b in BARS if b["buy"])
TRIM = SC["M3x10"] + SC["M3x11"]         # M3x16 cut down to M3x10 / M3x11
M16 = SC["M3x16"] + TRIM

# ---- PN -> (needed, where).  needed=None: tool / spare, not counted.   Quantities come from the CAD instance table and the steps.
NEED = {
    "REV-31-1108": (1, "настройка серво (модули D, E, R)"),
    "REV-31-1302": (1, "полка батареи, модуль L"),
    "REV-41-1097": (3, "затвор (D), Garden (E), капюшон (R)"),
    "REV-41-1119": (None, "инструмент: гайки 5.5 мм"),
    "REV-41-1124-PK100": (SC["M3x20"], "упорные стойки турели, модуль M"),
    "REV-41-1125-PK50": (SC["M3x35"], "ось Garden (P), стойки щёк (R)"),
    "REV-41-1161-PK50": (None, "стяжки кабелей, по месту"),
    "REV-41-1163": (1, "втулка оси Garden (хирургическая трубка)"),
    "REV-41-1267": (2, "маховики, модуль R"),
    "REV-41-1300": (1, "привод турели, модули G и M"),
    "REV-41-1326-PK12": (24, "подшипники валов и щёк (24 из 27)"),
    "REV-41-1329-PK12": (3, "3 длинных подшипника в пластину F4-03 (27 − 24)"),
    "REV-41-1335-PK4": (6, "шестерни 60T: интейк и подача"),
    "REV-41-1337-PK2": (2, "шестерни 90T на моторах шутера"),
    "REV-41-1338-PK4": (8, "8 из 12 звёздочек 10T; остальные 4 печатные M08 (PETG): T1-A, T2-A, T5-C, T6-C"),
    "REV-41-1323-PK12": (1, "проставка 15 мм под Core Hex на валу шестерни"),
    "REV-41-1324-PK16": (2, "проставки 3 мм: под шестерней турели и под Core Hex"),
    "REV-41-1325-PK28": (7, "1.5 мм вместо шайб: торцы половин T1/T2 (4), вал шестерни (2), под шестерней (1)"),
    "REV-41-1327-PK10": (4, "хомуты половин валов T1 и T2"),
    "REV-41-1347-PK4": (N_BAR["REV-41-1347"], "вал шестерни турели 75 мм целиком; отрезки 42.2, 31×2, 28, 17.5 мм"),
    "REV-41-1348-PK4": (N_BAR["REV-41-1348"], "паразитный вал 76 + ось капюшона 10.5 мм"),
    "REV-41-1349-PK4": (N_BAR["REV-41-1349"], "половины T1/T2 (135, 131.5, 128) и вал маховиков 124 мм"),
    "REV-41-1362-PK4": (N_BAR["REV-41-1362"], "T3–T6 (263–300 мм) + из остатков T1 левая 116 и подача 107 мм"),
    "REV-41-1359": (None, "центральные винты серво (в комплекте серво)"),
    "REV-41-1359-PK100": (SC["M3x8"], "кронштейны, крышки, затвор, Garden"),
    "REV-41-1360-PK100": (M16, "76 шт. M3×16 + %d шт. под спил до M3×10" % TRIM),
    "REV-41-1361-PK100": (SC["N3"], "гайки M3 nyloc"),
    "REV-41-1365": ("1.2 м", "цепи #25: 186 звеньев = 1.2 м из 3 м"),
    "REV-41-1366-PK5": (6, "6 цепей: 5 замков + 1 звено клепать инструментом 42-1442"),
    "REV-41-1373": (1, "ремень батареи"),
    "REV-41-1374": (None, "инструмент"), "REV-41-1376": (None, "инструмент: шестигранник 1.5 мм"), "REV-41-1377": (None, "инструмент: шестигранник 2 мм"),
    "REV-41-1492-PK4": (4, "стойки M3 40 мм между щеками шутера"),
    "REV-41-1600": (3, "2 мотора шутера (3:1) + мотор интейка (20:1)"),
    "REV-41-1621-PK4": (1, "кронштейн мотора интейка"),
    "REV-41-1820": (1, "двойной рычаг серво затвора (отверстия ±8 мм под лопатку T16)"),
    "REV-41-1828": (2, "качалки серво Garden и капюшона"),
    "REV-42-1442": (1, "инструмент: клепка цепи"),
}
UNIT = {"REV-41-1347-PK4": 1, "REV-41-1348-PK4": 1, "REV-41-1349-PK4": 1, "REV-41-1362-PK4": 1}   # shaft need is counted in bars


def status(r):
    need, where = NEED.get(r["pn"], (0, ""))
    if r["pn"] not in NEED:
        return "—", "", "", "n"
    if need is None:
        return "инструмент / запас", where, "", "t"
    if r["pn"] == "REV-41-1365":
        return need + " из 3.05 м", where, "хватает", "ok"
    if r["pn"] == "REV-41-1366-PK5":
        return str(need), where, "хватает (клёпка)", "ok"
    left = r["total"] - need
    return str(need), where, ("хватает, запас %d" % left) if left >= 0 else ("НЕ ХВАТАЕТ: %d" % -left), ("ok" if left >= 0 else "bad")


def bom_rows():
    rows = []
    for r in BOM:
        need, where, st, cls = status(r)
        name = r["desc"]
        kit = "%d" % r["total"] if r["per"] == 1 else "%d (%d × %d)" % (r["total"], r["qty"], r["per"])
        rows.append('<tr class="%s"><td class="sh">%d</td><td class="pn">%s</td><td>%s</td><td class="c">%s</td><td class="c">%s</td><td>%s</td><td class="c"><b>%s</b></td></tr>' % (
            cls, r["sheet"], r["pn"], E(name), kit, need if cls != "n" else "—", E(where), st))
    return "".join(rows)


def tbl(head, rows, cls=""):
    return '<table class="t %s"><tr>%s</tr>%s</table>' % (cls, "".join("<th>%s</th>" % h for h in head), "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows))


def cut_rows():
    rows = []
    for k, b in enumerate(BARS, 1):
        cells = ", ".join("%g мм (%s)" % (ln, L.SHAFT_KEYS.get(nm, nm)) for ln, nm in b["p"])
        rows.append([str(k), "%s · %d мм%s" % (b["pn"], b["len"], " <b>докупить</b>" if b["buy"] else ""), E(cells), "%.0f мм" % b["left"]])
    return rows


def screw_rows():
    kit = [("M3×8", SC["M3x8"], "504 (REV-41-1359: 4 + 5×100)"), ("M3×16", M16, "100 (REV-41-1360)"), ("M3×20", SC["M3x20"], "100 (REV-41-1124)"),
           ("M3×35", SC["M3x35"], "50 (REV-41-1125)"), ("Гайка M3 nyloc", SC["N3"], "500 (REV-41-1361)")]
    rows = [[E(a), str(b), E(c), "из набора, запас %d" % (int(c.split()[0]) - b)] for a, b, c in kit]
    rows.append(["M3×10", str(SC["M3x10"]), "—", "<b>из M3×16</b> (спилить 6 мм), учтено в строке M3×16"])
    rows.append(["M3×11", str(SC["M3x11"]), "—", "<b>из M3×16</b> (спилить 5 мм), учтено в строке M3×16"])
    other = sorted(set(SC) - {"M3x8", "M3x16", "M3x20", "M3x35", "N3", "M3x10", "M3x11"})
    assert not other, ("screws that are not in the kit", other)
    return rows


CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
body { margin: 0; font-family: "Segoe UI", Arial, sans-serif; color: #111; }
.page { width: 210mm; height: 297mm; padding: 10mm 11mm 0 11mm; position: relative; overflow: hidden; page-break-after: always; }
.hdr { display: flex; justify-content: space-between; font-size: 8.5pt; color: #666; border-bottom: 0.3mm solid #bbb; padding-bottom: 1mm; margin-bottom: 2mm; }
.ftr { position: absolute; bottom: 4mm; left: 11mm; right: 11mm; display: flex; justify-content: space-between; font-size: 8pt; color: #777; }
h1 { font-size: 20pt; margin: 2mm 0 1mm; } h2 { font-size: 14pt; margin: 3mm 0 1.5mm; } p, li { font-size: 10pt; line-height: 1.35; margin: 1mm 0; }
.note { font-size: 8.8pt; color: #555; }
table.t { border-collapse: collapse; width: 100%; font-size: 8.6pt; } table.t th { text-align: left; background: #eee; border-bottom: 0.5mm solid #111; padding: 1mm 1.3mm; }
table.t td { border-bottom: 0.2mm solid #ccc; padding: 0.9mm 1.3mm; vertical-align: middle; }
td.c { text-align: center; } td.pn { font-family: Consolas, monospace; font-size: 8pt; white-space: nowrap; } td.sh { color: #888; text-align: center; width: 6mm; }
tr.ok td:last-child { color: #1E7A2E; } tr.bad { background: #FDE8E8; } tr.bad td:last-child { color: #C20000; } tr.n td { color: #999; } tr.t td:last-child { color: #555; }
.box { border: 0.5mm solid #C20000; background: #FFF4F4; border-radius: 2mm; padding: 1mm 3mm; margin: 2mm 0; }
.good { border: 0.5mm solid #1E9E33; background: #F1FBF1; border-radius: 2mm; padding: 1mm 3mm; margin: 2mm 0; }
"""


def main():
    bad = [r for r in BOM if status(r)[3] == "bad"]
    pages = []
    buy_rows = [[E(a), E(b), E(c)] for a, b, c in L.BUY]
    assert not L.BUY and not any(b_["buy"] for b_ in BARS), "something still has to be bought"
    cons_rows = [[E(a), E(b)] for a, b in L.CONSUMABLES]
    pages.append('<h1>Набор REV V3.1 × Pulsar V2.6: хватает ли деталей</h1>'
                 '<p>Сверка сделана по <b>Visual BOM REV-45-3529 (6 листов, 89 позиций)</b> и по таблице деталей модели V2.6. Фанера уже вырезана и не меняется.</p>'
                 '<div class="good"><h2>Докупать: ничего</h2><p>Все детали робота — из набора REV V3.1, из печати PLA/PETG и из готовой фанеры. Кроме набора у команды есть: %s.</p></div>'
                 '<div class="good"><h2>Что сделано из набора и печати вместо покупного</h2><ul>'
                 '<li><b>Валы 5 мм Hex</b> — все из валов набора (таблица резки на последней странице). T1 и T2 — из двух половин, стык в сердечнике колеса Gecko, хомуты 41-1327. Вал шестерни турели — целый вал 75 мм.</li>'
                 '<li><b>Кольцо турели</b> — печатное кольцо скольжения (T01A, T01B, T03), без стальных шариков. 8 винтов M3×20.</li>'
                 '<li><b>Распорки M04</b> с гнёздами под гайки — вместо винтов M3×75/M3×80: по M3×20 с каждой стороны.</li>'
                 '<li><b>M3×10 / M3×11</b> — из M3×16 набора. Шайбы — проставки 1.5 мм (41-1325). Метчик не нужен.</li>'
                 '<li><b>Звёздочки 10T:</b> 8 из набора + 4 печатные M08. <b>Рычаг затвора</b> — 41-1820 из набора.</li></ul></div>'
                 '<h2>Расходники и инструмент (не детали робота)</h2>%s' % (E(L.EXTRA_OWNED), tbl(["Что", "Для чего"], cons_rows)))
    rows_all = bom_rows().split("</tr>")
    rows_all = [r + "</tr>" for r in rows_all if r.strip()]
    head = '<table class="t"><tr><th>Лист</th><th>Артикул</th><th>Название по BOM</th><th>В наборе, шт.</th><th>Нужно</th><th>Где</th><th>Итог</th></tr>%s</table>'
    chunks = [rows_all[i:i + 24] for i in range(0, len(rows_all), 24)]
    for k, ch in enumerate(chunks, 1):
        pages.append('<h1>Все позиции набора REV-45-3529 (%d/%d)</h1><p class="note">«Нужно» — сколько штук расходует робот. Серым — позиции набора, которые Pulsar не использует (запас).</p>%s' % (k, len(chunks), head % "".join(ch)))
    pages.append('<h1>Резка валов 5 мм Hex из валов набора</h1>%s<p class="note">На каждый рез +2 мм. Все валы — из набора. Вал шестерни турели — целый вал 75 мм. У половин T1/T2 заводской конец с резьбой — наружу.</p>'
                 '<h2>Крепёж: что нужно и сколько в наборе</h2>%s' % (tbl(["№", "Какой прут", "Отрезки", "Остаток"], cut_rows(), "cuts"), tbl(["Крепёж", "Нужно роботу", "В наборе", "Итог"], screw_rows())))
    n = len(pages)
    body = "".join('<section class="page"><div class="hdr"><span>Pulsar V2.6 · сверка с REV-45-3529</span><span>Team Pulsar #38924</span></div>%s<div class="ftr"><span>Team Pulsar #38924</span><span>Стр. %d из %d</span></div></section>' % (p, k, n)
                   for k, p in enumerate(pages, 1))
    open(OUT_HTML, "w", encoding="utf-8").write('<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Pulsar V2.6 — сверка с набором REV V3.1</title><style>%s</style></head><body>%s</body></html>' % (CSS, body))
    subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf=" + OUT_PDF,
                    "file:///" + OUT_HTML.replace("\\", "/")], check=True, capture_output=True, timeout=300)
    print("pages", n, "| bad lines:", [(r["pn"], status(r)[2]) for r in bad], "|", OUT_PDF)


if __name__ == "__main__":
    main()
