"""Pulsar belt drivetrain V0.3 - Russian assembly manual (A4 PDF).

Renders: export/belt_dt/manual/raw/*.png (Onshape shadedviews of a temporary copy of the assembly
"Drivetrain V0.3 (goBILDA + REV)", one suppression state per step). Plate drawing: export/belt_dt/implicit_plates.png.
Output: docs/Pulsar_Belt_Drivetrain_V0.3_Manual_RU.pdf (+ page PNGs in export/belt_dt/manual/pages for QA).
"""
import json
import os
import subprocess
import sys

import fitz
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MAN = os.path.join(ROOT, "export", "belt_dt", "manual")
RAW = os.path.join(MAN, "raw")
IMG = os.path.join(MAN, "img")
PAGES = os.path.join(MAN, "pages")
PDF = os.path.join(ROOT, "docs", "Pulsar_Belt_Drivetrain_V0.3_Manual_RU.pdf")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
FONTS = os.path.join(ROOT, "portfolio", "fonts").replace("\\", "/")


def crop_all():
    os.makedirs(IMG, exist_ok=True)
    for f in os.listdir(RAW):
        if not f.endswith(".png") or f.startswith("test"):
            continue
        im = Image.open(os.path.join(RAW, f)).convert("RGBA")
        bb = im.getchannel("A").getbbox()
        if bb:
            pad = 12
            bb = (max(bb[0] - pad, 0), max(bb[1] - pad, 0), min(bb[2] + pad, im.width), min(bb[3] + pad, im.height))
            im = im.crop(bb)
        im.save(os.path.join(IMG, f))
    Image.open(os.path.join(ROOT, "export", "belt_dt", "implicit_plates.png")).save(os.path.join(IMG, "plates.png"))


KIT = [
    # (что, артикул, шт., где используется)
    ("Мотор goBILDA 5203, 435 об/мин", "5203-2402-0014", 4, "шаг 2"),
    ("Шкив HTD 5 мм, 24 зуба, 8 мм REX", "3417-4008-0024", 8, "шаги 2–3"),
    ("Ремень HTD 5 мм × 9 мм, 265 мм", "3412-0009-0265", 4, "шаг 3"),
    ("Вал 8 мм REX, 96 мм, с E-clip", "2106-4008-0960", 4, "шаг 3"),
    ("Подшипник фланцевый 1611, 8 мм REX", "1611-0514-4008", 8, "шаги 1, 5"),
    ("Колесо GripForce Mecanum 104 мм: 2 Left + 2 Right slant", "3625-0202-0104", 4, "шаг 4"),
    ("Хаб 1309 Sonic Hub, 8 мм REX", "1309-0016-4008", 4, "шаг 4"),
    ("Проставки на вал 8 мм REX (подбор по месту)", "1520-4012-0080", "по месту", "шаг 4"),
    ("Внутренняя пластина модуля, фанера 6 мм", "pod_plate_inner_x2.dxf", 2, "шаг 1"),
    ("Наружная пластина модуля, фанера 6 мм", "pod_plate_outer_x2.dxf", 2, "шаг 5"),
    ("Проставка модуля PETG Ø10 × 72 мм", "печать", 16, "шаг 5"),
    ("U-канал goBILDA 1120, 264 мм", "1120-0010-0264", 2, "шаг 7"),
    ("Кронштейн канал–пластина PETG", "печать", 4, "шаг 8"),
    ("Дека электроники, фанера 6 мм", "electronics_deck_x1.dxf", 1, "шаг 9"),
    ("REV Control Hub", "REV-31-1595", 1, "шаг 10"),
    ("REV Expansion Hub", "REV-31-1153", 1, "шаг 10"),
    ("Винт M4×10, полукруглая головка", "2802-0004-0010", 16, "шаг 2"),
    ("Винт M4×12", "2802-0004-0012", 8, "шаг 8"),
    ("Винт M4×16", "2802-0004-0016", 8, "шаг 8"),
    ("Винт M4×14", "2802-0004-0014", 8, "шаг 9"),
    ("Гайка M4 nylock", "2812-0004-0007", 24, "шаги 8–9"),
    ("Винт M3×16", "REV-41-1360", 32, "шаг 5"),
    ("Липучка REV", "REV-41-1373", 1, "шаг 10"),
]

STEPS = [
    dict(n=1, img="s01", title="Внутренняя пластина и подшипники",
         parts=[("Внутренняя пластина (implicit-решётка)", 1), ("Подшипник 1611", 2)],
         do=["Возьмите внутреннюю пластину: у неё в центре каждой половины крестообразный паз под мотор.",
             "Вдавите 2 подшипника 1611 в отверстия Ø14 по краям пластины. Фланец подшипника — на ту сторону, где будут колёса "
             "(наружу от робота).",
             "Подшипник должен сидеть плотно. Если отверстие после лазера тугое — пройдите его наждачкой, не молотком."],
         warn="Левая и правая внутренние пластины одинаковые. Сторона «к колёсам» — та, куда смотрят фланцы подшипников."),
    dict(n=2, img="s02", title="Моторы и шкивы моторов",
         parts=[("Мотор goBILDA 5203", 2), ("Винт M4×10 полукруглый", 8), ("Шкив 24T", 2)],
         do=["Приложите мотор торцом редуктора к пластине со стороны ЦЕНТРА робота (противоположной фланцам). Вал мотора проходит "
             "через средний паз.",
             "Вкрутите 4 винта M4×10 со стороны колёс в резьбу торца мотора. Пока НЕ затягивайте — мотор должен двигаться в пазах ±2 мм.",
             "Наденьте шкив 24T на вал мотора со стороны колёс: между пластиной и шкивом — зазор 5 мм (там головки винтов). "
             "Затяните стопорный винт шкива на плоской грани вала."],
         warn="Головки винтов мотора не должны касаться шкива. Если касаются — сдвиньте шкив дальше по валу."),
    dict(n=3, img="s03", title="Валы колёс, шкивы и ремни",
         parts=[("Вал 8 мм REX 96 мм", 2), ("Шкив 24T", 2), ("Ремень 265 мм", 2)],
         do=["Вставьте вал 96 мм во внутренний подшипник (конец с канавкой под E-clip — наружу).",
             "Наденьте шкив 24T на вал в той же плоскости, что и шкив мотора (тоже 5 мм от пластины).",
             "Наденьте ремень 265 мм на оба шкива.",
             "Натяжение: сдвиньте мотор в пазах к центру пластины до лёгкого натяга ремня (прогиб ~3 мм под пальцем) "
             "и затяните 4 винта мотора."],
         warn="Межосевое расстояние 72.5 мм рассчитано на ремень 265 мм (53 зуба). Ремень другой длины не встанет."),
    dict(n=4, img="s04", title="Хабы и колёса",
         parts=[("Хаб 1309 Sonic Hub", 2), ("Колесо Mecanum 104 мм", 2), ("Проставки 1520 (по месту)", "—")],
         do=["Закрепите хаб 1309 в центре колеса крепежом из комплекта колеса (по инструкции goBILDA).",
             "Наденьте колесо с хабом на вал до упора к проставке у шкива, затяните хаб на валу.",
             "ПРАВЫЙ модуль: спереди колесо Left slant, сзади — Right slant.",
             "Колесо не должно касаться шкива: зазор между шкивом и колесом ~1.5 мм, при необходимости добавьте проставку 1520."],
         warn="Перепутанные колёса — самая частая ошибка: робот не поедет боком. Проверьте по схеме «X» на последней странице."),
    dict(n=5, img="s05", img2="s05b", title="Проставки и наружная пластина — модуль готов",
         parts=[("Проставка PETG 72 мм", 8), ("Винт M3×16", 16), ("Подшипник 1611", 2), ("Наружная пластина", 1)],
         do=["Прикрутите 8 проставок PETG к внутренней пластине винтами M3×16 (винт вкручивается прямо в отверстие Ø2.8 мм в торце проставки).",
             "Вдавите 2 подшипника 1611 в наружную пластину, фланцем внутрь модуля (к колесу).",
             "Наденьте наружную пластину на валы и проставки, прикрутите её ещё 8 винтами M3×16.",
             "Поставьте E-clip на концы валов снаружи. Крутаните колёса рукой — они должны вращаться вместе с моторами без заеданий."],
         warn="Нижние задние/передние проставки стоят в 5 мм от колеса — проверьте, что колесо не задевает их."),
    dict(n=6, img="s06", title="Левый модуль — зеркально",
         parts=[("Те же детали, что в шагах 1–5", "×1 комплект")],
         do=["Повторите шаги 1–5 для левого модуля. Пластины те же самые, просто моторы ставятся на сторону центра робота.",
             "ЛЕВЫЙ модуль: спереди колесо Right slant, сзади — Left slant.",
             "Положите модули рядом моторами друг к другу: передние моторы спереди, задние сзади."],
         warn="Перед робота (+Y) — сторона, где стоят «передние» колёса и передний U-канал."),
    dict(n=7, img="s07", img2="motors_in_channel", title="U-каналы на моторы",
         parts=[("U-канал goBILDA 1120, 264 мм", 2)],
         do=["Раздвиньте модули так, чтобы между внутренними пластинами было ровно 264 мм.",
             "Опустите U-канал СВЕРХУ открытой стороной вниз на пару передних моторов: оба мотора оказываются внутри канала, "
             "спиной друг к другу. Торцы канала упираются во внутренние пластины.",
             "Так же поставьте второй канал на задние моторы.",
             "Мотор внутри канала не касается стенок: зазор ~3.5 мм с каждой стороны и сверху."],
         warn="Канал держит моторы не винтами, а кронштейнами (шаг 8) и декой (шаг 9) — пока придерживайте его рукой."),
    dict(n=8, img="s08", title="Кронштейны канал–пластина",
         parts=[("Кронштейн PETG", 4), ("Винт M4×12 + гайка M4", "8 + 8"), ("Винт M4×16 + гайка M4", "8 + 8")],
         do=["Положите кронштейн основанием на верх U-канала у пластины, стойкой к внутренней пластине.",
             "Основание: 2 винта M4×12 через отверстия стенки канала, гайки nylock — изнутри канала (над мотором есть место).",
             "Стойка: 2 винта M4×16 через внутреннюю пластину, гайки — со стороны колёс.",
             "Повторите для всех 4 концов каналов. Проверьте диагонали рамы перед затяжкой."],
         warn="Гайки изнутри канала удобно держать длинным ключом 7 мм или пинцетом."),
    dict(n=9, img="s09", title="Дека электроники",
         parts=[("Дека 220×220×6 мм", 1), ("Винт M4×14 + гайка M4", "8 + 8")],
         do=["Положите деку на верх двух каналов (паз для проводов — по центру, вдоль робота).",
             "Прикрутите 8 винтами M4×14 в отверстия стенок каналов, гайки — изнутри каналов.",
             "Дека связывает оба канала и делает раму жёсткой на кручение."],
         warn="Перед установкой деки выведите провода моторов вверх через центральный паз."),
    dict(n=10, img="s10", title="Control Hub и Expansion Hub",
         parts=[("REV Control Hub", 1), ("REV Expansion Hub", 1), ("Липучка REV", "по месту")],
         do=["Control Hub — на левую половину деки, Expansion Hub — на правую.",
             "Закрепите хабы липучкой-ремешками через пазы 25×4 мм в деке (по 4 паза на хаб).",
             "Подключите моторы к Control Hub (рекомендация): порт 0 — FL, 1 — BL, 2 — FR, 3 — BR. "
             "Эти же имена задайте в конфигурации Driver Station.",
             "Соедините хабы кабелем RS485/USB, подключите аккумулятор и выключатель (в этой модели их нет — место выбирайте "
             "вместе с механизмами)."],
         warn="Направление вращения правых моторов в коде нужно инвертировать (они смотрят в другую сторону)."),
]


def html():
    data = json.load(open(os.path.join(ROOT, "export", "belt_dt", "implicit_plates.json")))
    inner, outer = data["inner"], data["outer"]
    css = f"""
@font-face {{ font-family: M; src: url('file:///{FONTS}/Montserrat-400.ttf'); font-weight: 400; }}
@font-face {{ font-family: M; src: url('file:///{FONTS}/Montserrat-600.ttf'); font-weight: 600; }}
@font-face {{ font-family: M; src: url('file:///{FONTS}/Montserrat-800.ttf'); font-weight: 800; }}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: M, sans-serif; color: #10203f; font-size: 10.5pt; line-height: 1.35; }}
.page {{ width: 210mm; height: 297mm; padding: 14mm 14mm 12mm; position: relative; page-break-after: always; overflow: hidden; }}
.page:last-child {{ page-break-after: auto; }}
.band {{ position: absolute; left: 0; top: 0; width: 100%; height: 7mm; background: #1A5CE0; }}
.foot {{ position: absolute; bottom: 7mm; left: 14mm; right: 14mm; font-size: 8pt; color: #5b6b8c; display: flex; justify-content: space-between; }}
h1 {{ font-weight: 800; font-size: 30pt; margin: 6mm 0 2mm; color: #1A5CE0; line-height: 1.05; }}
h2 {{ font-weight: 800; font-size: 19pt; margin: 2mm 0 4mm; }}
h2 .num {{ display: inline-block; background: #1A5CE0; color: #fff; border-radius: 3mm; padding: 0 3mm; margin-right: 3mm; }}
h3 {{ font-weight: 600; font-size: 11pt; margin: 4mm 0 1.5mm; color: #1A5CE0; text-transform: uppercase; letter-spacing: .5px; }}
.hero {{ width: 100%; margin: 4mm 0; }}
.big {{ width: 100%; max-height: 125mm; object-fit: contain; display: block; margin: 0 auto; }}
.half {{ width: 100%; max-height: 62mm; object-fit: contain; display: block; margin: 2mm auto; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 6mm; }}
table {{ border-collapse: collapse; width: 100%; font-size: 9.5pt; }}
td, th {{ border-bottom: 0.3mm solid #d3dcef; padding: 1.2mm 1.5mm; text-align: left; vertical-align: top; }}
th {{ background: #eaf0fc; font-weight: 600; }}
ol {{ margin: 0; padding-left: 6mm; }} li {{ margin: 0 0 1.6mm; }}
.warn {{ border-left: 1.5mm solid #f2a900; background: #fff6dc; padding: 2.5mm 3.5mm; margin-top: 4mm; }}
.kv {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 3mm; margin: 4mm 0; }}
.kv div {{ background: #eaf0fc; border-radius: 2mm; padding: 3mm; }}
.kv b {{ display: block; font-size: 15pt; font-weight: 800; color: #1A5CE0; }}
.muted {{ color: #5b6b8c; font-size: 9pt; }}
"""
    P = []

    def page(body, n):
        P.append(f'<section class="page"><div class="band"></div>{body}'
                 f'<div class="foot"><span>Pulsar FTC #38924 · ременное шасси V0.3 · инструкция по сборке</span><span>{n}</span></div></section>')

    img = lambda name: "file:///" + os.path.join(IMG, name + ".png").replace("\\", "/")
    # 1 cover
    page(f"""<h1>Ременное шасси<br>Pulsar V0.3</h1>
<div style="font-size:13pt;font-weight:600">Инструкция по сборке · mecanum 104 мм · 4 мотора внутри двух U-каналов · implicit-пластины</div>
<img class="hero" src="{img('s10')}">
<div class="kv">
<div><b>450 × 444 × 112</b>мм габарит (≤ 457 мм)</div>
<div><b>2.37 м/с</b>расчётная скорость (435 об/мин, 1:1, Ø104)</div>
<div><b>10 шагов</b>2 модуля + рама + электроника</div></div>
<p class="muted">Детали goBILDA и REV — оригинальные модели в Onshape (документ «Pulsar 38924 – Belt Drivetrain (new robot)», сборка
«Drivetrain V0.3 (goBILDA + REV)»). Пластины, дека, проставки и кронштейны — свои (FeatureScript pulsarBeltDrivetrain).
Скорость — расчёт по свободным оборотам, не замер.</p>""", 1)
    # 2 rules + plates
    page(f"""<h2>Перед сборкой</h2>
<div class="grid"><div>
<h3>Стороны робота</h3>
<ol><li><b>Перед</b> — сторона +Y. Колёса: FL, FR — передние, BL, BR — задние.</li>
<li><b>Модуль</b> — две фанерные пластины с колёсами между ними. Их два: левый и правый.</li>
<li><b>Внутренняя пластина</b> — ближе к центру робота, на ней моторы. <b>Наружная</b> — снаружи.</li></ol>
<h3>Инструмент</h3>
<ol><li>Шестигранники 2 / 2.5 / 3 мм, ключ 7 мм (гайки M4), ключ 5.5 мм (M3).</li>
<li>Наждачная бумага (подогнать отверстия под подшипники).</li></ol>
</div><div>
<h3>Что изготовить заранее</h3>
<ol><li>Лазер, фанера 6 мм: внутренняя пластина ×2, наружная ×2, дека ×1 (DXF в export/belt_dt/dxf).</li>
<li>Печать PETG: проставка Ø10×72 мм ×16 (отверстие Ø2.8 мм с торцов под M3), кронштейн ×4.</li></ol>
<h3>Implicit-пластины</h3>
<p>Облегчение пластин рассчитано полем (implicit modelling): гироид-решётка, у подшипников и моторов перемычки
толще. Внутренняя: {inner['n_holes']} окон, −{inner['lightening_pct']} %, {inner['mass_g_birch_6mm']} г; наружная:
{outer['n_holes']} окон, −{outer['lightening_pct']} %, {outer['mass_g_birch_6mm']} г. Мин. перемычка
{min(inner['min_web_mm'], outer['min_web_mm'])} мм.</p>
</div></div>
<img class="hero" src="{img('plates')}" style="max-height:120mm;object-fit:contain">""", 2)
    # 3 kit
    rows = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td></tr>" for a, b, c, d in KIT)
    page(f"""<h2>Комплект деталей на всё шасси</h2>
<table><tr><th>Деталь</th><th>Артикул / файл</th><th>Шт.</th><th>Шаг</th></tr>{rows}</table>
<p class="muted">Цены и что надо купить — в файле docs/Pulsar_Belt_Drivetrain_V0.3_Smeta.xlsx.</p>""", 3)
    # steps
    pn = 4
    for s in STEPS:
        parts = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in s["parts"])
        do = "".join(f"<li>{x}</li>" for x in s["do"])
        pics = f'<img class="big" src="{img(s["img"])}">'
        if s.get("img2"):
            pics = f'<div class="grid"><img class="half" src="{img(s["img"])}"><img class="half" src="{img(s["img2"])}"></div>'
        page(f"""<h2><span class="num">{s['n']}</span>{s['title']}</h2>{pics}
<div class="grid" style="margin-top:3mm"><div><h3>Детали на шаг</h3><table>{parts}</table></div>
<div><h3>Что делать</h3><ol>{do}</ol></div></div>
<div class="warn"><b>Внимание.</b> {s['warn']}</div>""", pn)
        pn += 1
    # final check
    page(f"""<h2>Проверка перед первым запуском</h2>
<div class="grid"><img class="big" src="{img('top')}" style="max-height:150mm">
<div><h3>Схема колёс «X» (вид сверху)</h3>
<p>Ролики колёс, касающиеся пола, должны образовывать букву <b>X</b>: FL и BR — колёса Right slant, FR и BL — Left slant
(как в сборке Onshape).</p>
<h3>Чек-лист</h3><ol>
<li>Каждое колесо крутится рукой вместе с мотором, ремень не проскакивает.</li>
<li>Прогиб ремня ~3 мм, винты моторов затянуты.</li>
<li>Колёса не задевают проставки, шкивы, пластины.</li>
<li>U-каналы не касаются моторов (зазор ~3.5 мм).</li>
<li>Габарит робота ≤ 457 мм (18") по всем осям: шасси 450 × 444 × 112 мм.</li>
<li>Тест в коде: вперёд, назад, боком, поворот на месте. Если боком едет «наискосок» — перепутаны колёса.</li></ol>
<h3>Ещё не проверено на железе</h3>
<p class="muted">Посадка хаба 1309 в колесо Strafer, плотность подшипников в фанере после лазера, прочность PETG-кронштейнов,
прочность implicit-пластин 6 мм под ударом. Это первая (CAD) версия.</p></div></div>""", pn)
    return "<!doctype html><html lang='ru'><meta charset='utf-8'><style>" + css + "</style><body>" + "".join(P) + "</body></html>"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    crop_all()
    path = os.path.join(MAN, "manual.html")
    open(path, "w", encoding="utf-8").write(html())
    os.makedirs(os.path.dirname(PDF), exist_ok=True)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    f"--print-to-pdf={PDF}", "file:///" + path.replace("\\", "/")], check=True, capture_output=True)
    doc = fitz.open(PDF)
    os.makedirs(PAGES, exist_ok=True)
    for i, p in enumerate(doc):
        p.get_pixmap(matrix=fitz.Matrix(1.2, 1.2)).save(os.path.join(PAGES, f"page_{i + 1:02d}.png"))
    print("pages", len(doc), "size MB", round(os.path.getsize(PDF) / 1e6, 2), [f["name"] if isinstance(f, dict) else f[3] for f in doc[0].get_fonts()][:4])


if __name__ == "__main__":
    main()
