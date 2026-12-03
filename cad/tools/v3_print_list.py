# -*- coding: utf-8 -*-
"""Print list (PETG / PLA) of Pulsar V2.6 -> docs/Pulsar_V2.6_Print_List.pdf and '3D печать FTC/СПИСОК_STL.txt'.
Reads export/print/rows.json (written by v2_print.py post). Usage: python cad/tools/v3_print_list.py"""
import html, json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
E = html.escape
ROWS = json.load(open(os.path.join(ROOT, "export", "print", "rows.json"), encoding="utf-8"))
DST = os.path.join(ROOT, "3D печать FTC")
PDF = os.path.join(ROOT, "docs", "Pulsar_V2.6_Print_List.pdf")
HTML = os.path.join(ROOT, "export", "print", "print_list.html")
CLASS = {"A": "6 стенок, 60–80 % гироид", "A100": "100 %", "B": "4 стенки, 40 %", "C": "3 стенки, 20 %"}
INFILL = {"A": 0.55, "A100": 1.0, "B": 0.5, "C": 0.35}
DENS = {"PETG": 1.27e-3, "PLA": 1.24e-3}                       # g per mm3
NEW = {"T01A_ring_stator_lower", "T01B_ring_stator_upper", "T03_ring_rotor_gear_z112", "T04_pinion_z30", "T14_corehex_face_spacer",
       "M04_tie_spacer_60mm", "M04_tie_spacer_67mm", "M08_sprocket_10T", "P10_camera_cradle", "K01_bend_wall_formed", "K02_inner_guide_formed", "K03_ramp_skin"}
SPARE = lambda r: r["file"].startswith("S0")
ORDER = {"T": 0, "M": 1, "G": 2, "S": 3, "P": 4}


def status(r):
    if SPARE(r):
        return "<b>запас</b>: только если не хватит в наборе"
    return "<b>НОВОЕ / перепечатать</b>" if r["file"] in NEW else "без изменений"


def grams(r):
    return r["vol"] * r["qty"] * INFILL[r["cls"]] * DENS[r["mat"]]


def table(mat):
    rows = sorted((r for r in ROWS if r["mat"] == mat), key=lambda r: (SPARE(r), r["name"]))
    body = []
    for r in rows:
        cls = "new" if r["file"] in NEW else ("spare" if SPARE(r) else "")
        body.append('<tr class="%s"><td class="f">%s</td><td>%s</td><td class="c"><b>%d</b></td><td class="c">%.0f×%.0f×%.0f</td><td>%s</td><td>%s</td><td class="c">%.0f</td><td class="c">☐</td></tr>' % (
            cls, E(r["name"]), E(r["ru"]), r["qty"], *r["size"], E(CLASS[r["cls"]]), status(r), grams(r)))
    main = [r for r in rows if not SPARE(r)]
    tot_pcs = sum(r["qty"] for r in main)
    tot_g = sum(grams(r) for r in rows if not SPARE(r))
    return ('<h2>%s: %d файлов, %d деталей, ≈ %.0f г пластика</h2>' % (mat, len(main), tot_pcs, tot_g)
            + '<table class="t"><tr><th>Файл STL</th><th>Деталь</th><th>Шт.</th><th>Габарит, мм</th><th>Стенки / заполнение</th><th>Статус</th><th>≈ г</th><th>✓</th></tr>%s</table>' % "".join(body))


CSS = """
@page { size: A4 landscape; margin: 0; }
* { box-sizing: border-box; } body { margin: 0; font-family: "Segoe UI", Arial, sans-serif; color: #111; }
.page { width: 297mm; padding: 9mm 10mm 8mm; page-break-after: always; }
h1 { font-size: 18pt; margin: 0 0 1mm; } h2 { font-size: 13pt; margin: 3mm 0 1.5mm; } p, li { font-size: 9.5pt; margin: 0.8mm 0; line-height: 1.3; }
table.t { border-collapse: collapse; width: 100%; font-size: 8.4pt; } table.t th { text-align: left; background: #eee; border-bottom: 0.5mm solid #111; padding: 1mm 1.3mm; }
table.t td { border-bottom: 0.2mm solid #ccc; padding: 0.8mm 1.3mm; vertical-align: middle; } td.f { font-family: Consolas, monospace; font-size: 7.8pt; } td.c { text-align: center; white-space: nowrap; }
tr.new td { background: #FFF4D6; } tr.spare td { background: #F1F1F1; color: #555; }
.box { border: 0.5mm solid #1E9E33; background: #F1FBF1; border-radius: 2mm; padding: 1mm 3mm; margin: 2mm 0; }
"""


def main():
    petg = [r for r in ROWS if r["mat"] == "PETG" and not SPARE(r)]
    pla = [r for r in ROWS if r["mat"] == "PLA"]
    intro = ('<h1>Pulsar V2.6 — что печатать (PETG и PLA), принтер Bambu Lab A1</h1>'
             '<div class="box"><p><b>Жёлтые строки — новые или изменённые детали V2.6:</b> если вы печатали их раньше по старым файлам, перепечатайте. Остальное без изменений. '
             '<b>Серые (S0x) — запасные:</b> печатать только если в наборе REV не хватит стоек M3 40 мм или проставок 5 мм hex.</p>'
             '<p>Не печатаются и больше не нужны: <b>T01_ring_stator, T02_ring_ball_plug, T05_pinion_thrust_washer</b>, старые M04 (распорки без гнёзд), старые T03, T04 и T14. '
             'PETG — механика и нагруженные детали, PLA — обычные. Вес — по объёму детали и заполнению, ориентир.</p>'
             '<p>Первыми напечатайте по одной штуке: <b>M08</b> (звёздочка — посадка на вал и цепь), <b>M04</b> (гнездо под гайку), кольцо <b>T01A + T01B + T03</b> (ход без заеданий).</p></div>')
    html_ = ('<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Pulsar V2.6 — список печати</title><style>%s</style></head><body>'
             '<section class="page">%s%s</section><section class="page">%s</section></body></html>' % (CSS, intro, table("PETG"), table("PLA")))
    open(HTML, "w", encoding="utf-8").write(html_)
    prof = os.path.join(os.environ.get("TEMP", ROOT), "chrome_pdf_profile")
    subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--user-data-dir=" + prof,
                    "--print-to-pdf=" + PDF, "file:///" + HTML.replace("\\", "/")], check=True, capture_output=True, timeout=300)
    lines = ["PULSAR V2.6 — СПИСОК STL ДЛЯ ПЕЧАТИ (папка «3D печать FTC»)", "Суффикс _xN в имени файла — напечатать N штук.", ""]
    for mat in ("PETG", "PLA"):
        rows = sorted((r for r in ROWS if r["mat"] == mat), key=lambda r: (SPARE(r), r["name"]))
        lines += ["=== %s ===" % mat]
        for r in rows:
            tag = "  [ЗАПАС]" if SPARE(r) else ("  [НОВОЕ/ПЕРЕПЕЧАТАТЬ]" if r["file"] in NEW else "")
            lines.append("%s/%s%s" % (mat, r["name"], tag))
        lines.append("")
    open(os.path.join(DST, "СПИСОК_STL.txt"), "w", encoding="utf-8").write("\n".join(lines))
    print("PETG files", len(petg), "pcs", sum(r["qty"] for r in petg), "| PLA files", len(pla), "pcs", sum(r["qty"] for r in pla), "|", PDF)


if __name__ == "__main__":
    main()
