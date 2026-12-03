# -*- coding: utf-8 -*-
"""Simple picture guide: how to cut the six #25 chains of the intake / transfer drive.
Output: docs/chain_guide_simple.html (+ PDF via Chrome headless).  Link counts come from export/v2/design.json.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
D = json.load(open(os.path.join(ROOT, "export", "v2", "design.json"), encoding="utf-8"))

COL = ["#e11d48", "#f59e0b", "#16a34a", "#0ea5e9", "#7c3aed", "#db2777"]
ORDER = [  # (design.json name, short label, what it connects)
    ("#25 chain T1-T2", "T1 → T2", "два передних Gecko-вала"),
    ("#25 chain T2-T3", "T2 → T3", "второй и третий вал"),
    ("#25 chain T3-T4", "T3 → T4", "третий и четвёртый вал"),
    ("#25 chain idler-T4", "паразитный → T4", "паразитный вал и T4"),
    ("#25 chain motor-T5", "мотор → T5", "вал мотора интейка и T5"),
    ("#25 chain T5-T6", "T5 → T6", "подача вверх в турель"),
]
chains = {c["name"]: c for c in D["data"]["chains"]}
rows = []
for i, (nm, lab, what) in enumerate(ORDER):
    n = chains[nm]["links"]
    rows.append(dict(n=i + 1, name=nm, lab=lab, what=what, ring=n, cut=n - 1, col=COL[i]))


def side_view():
    # all chains in the side view (y, z), one polygon per chain
    allp = [p for c in chains.values() for p in c["pts"]]
    xs = [p[0] for p in allp]; ys = [p[1] for p in allp]
    x0, x1, y0, y1 = min(xs) - 25, max(xs) + 25, min(ys) - 25, max(ys) + 25
    W, H = 620, 620 * (y1 - y0) / (x1 - x0)
    k = W / (x1 - x0)

    def P(p):  # flip z so that up is up
        return ((p[0] - x0) * k, H - (p[1] - y0) * k)

    out = ['<svg viewBox="0 0 %d %d" width="100%%" style="max-width:105mm;display:block;margin:0 auto">' % (W, H + 4)]
    for r in rows:
        pts = [P(p) for p in chains[r["name"]]["pts"]]
        out.append('<polygon points="%s" fill="%s" fill-opacity=".13" stroke="%s" stroke-width="3" stroke-linejoin="round"/>' %
                   (" ".join("%.1f,%.1f" % q for q in pts), r["col"], r["col"]))
        cx = sum(q[0] for q in pts) / len(pts); cy = sum(q[1] for q in pts) / len(pts)
        out.append('<circle cx="%.1f" cy="%.1f" r="13" fill="%s"/><text x="%.1f" y="%.1f" font-size="16" font-weight="700" fill="#fff" text-anchor="middle" font-family="Segoe UI,Arial">%d</text>' %
                   (cx, cy, r["col"], cx, cy + 5.5, r["n"]))
    out.append('</svg>')
    return "".join(out)


def link_strip(n, show_numbers=True, x_start=10, step=19, y=40, mark_next=True):
    """row of alternating inner (narrow, grey) / outer (wide, purple) links; link 1 and n are inner"""
    w = x_start * 2 + step * (n + (4 if mark_next else 0))
    s = ['<svg viewBox="0 0 %d 92" width="100%%">' % w, '<g font-family="Segoe UI,Arial" font-size="9" text-anchor="middle">']
    for i in range(1, n + (2 if mark_next else 1)):
        cx = x_start + step * (i - 1) + step / 2
        inner = (i % 2 == 1)
        last_mark = mark_next and i == n + 1
        if inner:
            s.append('<rect x="%.1f" y="%d" width="%.1f" height="18" rx="9" fill="#d4d8df" stroke="#444"/>' % (cx - step * .62, y + 6, step * 1.24))
        else:
            fill = "#fde68a" if last_mark else "#c4b5fd"
            stroke = "#d97706" if last_mark else "#444"
            sw = 2.5 if last_mark else 1
            s.append('<rect x="%.1f" y="%d" width="%.1f" height="30" rx="10" fill="%s" stroke="%s" stroke-width="%s"/>' % (cx - step * .55, y, step * 1.1, fill, stroke, sw))
        s.append('<circle cx="%.1f" cy="%d" r="2" fill="#111"/>' % (cx - step / 2, y + 15))
        if show_numbers and (i <= 3 or i >= n - 1 or i == n + 1):
            s.append('<text x="%.1f" y="%d" fill="#111" font-weight="700">%d</text>' % (cx, y - 5, i))
        elif show_numbers and i == 4:
            s.append('<text x="%.1f" y="%d" fill="#666">…</text>' % (cx + step * 3, y - 5))
    if mark_next:
        cx = x_start + step * n + step / 2
        s.append('<text x="%.1f" y="%d" fill="#d97706" font-weight="700" font-size="11">режем здесь</text>' % (cx, y + 52))
        s.append('<path d="M%.1f %d l0 -8" stroke="#d97706" stroke-width="2"/>' % (cx, y + 44))
    s.append('</g></svg>')
    return "".join(s)


def two_kinds():
    return '''<svg viewBox="0 0 560 150" width="100%" style="max-width:150mm">
<g font-family="Segoe UI,Arial" font-size="13" text-anchor="middle">
 <g transform="translate(20,20)">
  <rect x="0" y="22" width="80" height="26" rx="13" fill="#d4d8df" stroke="#444" stroke-width="1.5"/>
  <circle cx="14" cy="35" r="5" fill="#fff" stroke="#444"/><circle cx="66" cy="35" r="5" fill="#fff" stroke="#444"/>
  <text x="40" y="80" font-weight="700">ВНУТРЕННЕЕ</text><text x="40" y="97" fill="#555">узкое, внутри видны</text><text x="40" y="112" fill="#555">круглые ролики</text>
 </g>
 <g transform="translate(150,20)">
  <rect x="0" y="12" width="90" height="46" rx="14" fill="#c4b5fd" stroke="#444" stroke-width="1.5"/>
  <circle cx="17" cy="35" r="5" fill="#222"/><circle cx="73" cy="35" r="5" fill="#222"/>
  <text x="45" y="80" font-weight="700" fill="#6d28d9">ВНЕШНЕЕ</text><text x="45" y="97" fill="#555">две боковины сверху,</text><text x="45" y="112" fill="#555">на концах видны штифты</text>
 </g>
 <g transform="translate(300,20)">
  <rect x="0" y="22" width="76" height="26" rx="13" fill="#d4d8df" stroke="#444" stroke-width="1.5"/>
  <rect x="62" y="12" width="90" height="46" rx="14" fill="#c4b5fd" stroke="#444" stroke-width="1.5"/>
  <rect x="140" y="22" width="76" height="26" rx="13" fill="#d4d8df" stroke="#444" stroke-width="1.5"/>
  <circle cx="14" cy="35" r="4" fill="#fff" stroke="#444"/><circle cx="79" cy="35" r="4" fill="#222"/><circle cx="135" cy="35" r="4" fill="#222"/><circle cx="202" cy="35" r="4" fill="#fff" stroke="#444"/>
  <text x="108" y="80" font-weight="700">В цепи они ЧЕРЕДУЮТСЯ:</text><text x="108" y="97" fill="#555">внутреннее — внешнее — внутреннее — …</text>
 </g>
</g></svg>'''


def master_link():
    return '''<svg viewBox="0 0 560 130" width="100%" style="max-width:150mm">
<g font-family="Segoe UI,Arial" font-size="12.5" text-anchor="middle">
 <rect x="20" y="40" width="120" height="26" rx="13" fill="#d4d8df" stroke="#444" stroke-width="1.5"/>
 <rect x="420" y="40" width="120" height="26" rx="13" fill="#d4d8df" stroke="#444" stroke-width="1.5"/>
 <circle cx="130" cy="53" r="4" fill="#fff" stroke="#444"/><circle cx="430" cy="53" r="4" fill="#fff" stroke="#444"/>
 <text x="80" y="90" font-weight="700">внутреннее №1</text><text x="480" y="90" font-weight="700">внутреннее №29</text>
 <rect x="160" y="20" width="240" height="66" rx="22" fill="#fde68a" stroke="#d97706" stroke-width="2.5" stroke-dasharray="6 4"/>
 <text x="275" y="48" font-weight="700" fill="#b45309">ЗАМОК (внешнее звено)</text>
 <text x="275" y="66" fill="#b45309">штифты → боковина → защёлка</text>
 <path d="M160 53 h-18" stroke="#d97706" stroke-width="3"/><path d="M400 53 h20" stroke="#d97706" stroke-width="3"/>
 <text x="275" y="116" fill="#555">Кольцо = 29 звеньев полосы + 1 замок = 30</text>
</g></svg>'''


CSS = """@page{size:A4;margin:12mm}
*{box-sizing:border-box}
body{font-family:"Segoe UI",Arial,sans-serif;font-size:12pt;color:#111;line-height:1.38;margin:0}
h1{font-size:23pt;margin:0 0 1mm}h2{font-size:15pt;margin:5mm 0 2mm;color:#4c1d95}
.sub{color:#555;margin-bottom:3mm}
.page{page-break-after:always}.page:last-child{page-break-after:auto}
table{border-collapse:collapse;width:100%;margin:2mm 0;font-size:12.5pt}
th,td{border:1px solid #bbb;padding:1.2mm 2.5mm;text-align:left}th{background:#eee}
.c{text-align:center}.big{font-size:17pt;font-weight:800}
.dot{display:inline-block;width:6mm;height:6mm;border-radius:50%;color:#fff;text-align:center;font-weight:700;font-size:10pt;line-height:6mm;margin-right:2mm}
.warn{background:#fff4e5;border-left:4px solid #e08a00;padding:2mm 3mm;margin:3mm 0}
.ok{background:#eaf7ee;border-left:4px solid #1a9e3f;padding:2mm 3mm;margin:3mm 0}
.step{display:flex;gap:4mm;margin:3mm 0;page-break-inside:avoid}
.num{flex:none;width:11mm;height:11mm;border-radius:50%;background:#6d28d9;color:#fff;font-weight:800;font-size:15pt;text-align:center;line-height:11mm}
.body{flex:1}.body b.t{font-size:13.5pt}
.fig{border:1px solid #ddd;border-radius:3mm;padding:2mm;margin-top:1.5mm;background:#fafafa}
"""


def html():
    trs = "".join(
        '<tr><td class="c"><span class="dot" style="background:%s">%d</span></td><td><b>%s</b><br><span style="color:#555;font-size:10.5pt">%s</span></td>'
        '<td class="c">%d</td><td class="c big" style="color:%s">%d</td><td class="c">%s</td></tr>' %
        (r["col"], r["n"], r["lab"], r["what"], r["ring"], r["col"], r["cut"],
         "замок" if r["n"] != 5 else "замок или клёпка") for r in rows)
    # chain 5 (motor): there are only 5 master links, so one chain is riveted; keep honest wording
    p1 = """<div class="page">
<h1>Как нарезать цепи интейка</h1>
<div class="sub">Pulsar V2.6 · шаг 42 «Цепи #25» · есть цепь REV-41-1365 (3 м), инструмент REV-42-1442 и 5 замков REV-41-1366</div>
<h2>Что нужно получить: 6 отдельных кусков</h2>
<p>Вид сбоку на правую сторону робота. Каждая цветная петля — одна цепь. Цифра в кружке — номер цепи в таблице.</p>
%s
<h2>Сколько звеньев оставить в каждом куске</h2>
<table><tr><th class="c">№</th><th>Цепь</th><th class="c">В кольце</th><th class="c">Режь кусок</th><th class="c">Замыкать</th></tr>%s</table>
<div class="warn"><b>Режь по счёту звеньев, а не по длине.</b> В роботе нет натяжителей: на одно звено длиннее — провиснет, на одно короче — не наденется.</div>
<p style="color:#555;font-size:10.5pt">Замков в наборе 5, цепей 6: одну цепь (лучше «мотор → T5») замкни не замком, а клёпкой инструментом 42-1442, см. последнюю страницу.</p>
</div>""" % (side_view(), trs)

    p2 = """<div class="page">
<h1>Как отрезать один кусок</h1>
<div class="sub">Пример для цепи №1 (29 звеньев). Для других цепей меняется только число.</div>

<div class="step"><div class="num">1</div><div class="body"><b class="t">Научись различать два вида звеньев</b>
<div class="fig">%s</div></div></div>

<div class="step"><div class="num">2</div><div class="body"><b class="t">Отсчитай 29 звеньев, начиная с ВНУТРЕННЕГО</b><br>
Первое звено №1 — внутреннее (узкое). Считай по порядку до №29: оно тоже будет <b>внутренним</b>. Следующее, №30 — внешнее. Отметь его маркером: режем именно по нему.
<div class="fig">%s</div></div></div>

<div class="step"><div class="num">3</div><div class="body"><b class="t">Выдави штифты помеченного звена инструментом 42-1442</b><br>
Вставь помеченное внешнее звено в инструмент и выдави штифт. Потом выдави второй штифт этого же звена. Боковины и штифты снимутся, кусок отделится. Это звено отложи в запас.
<div style="color:#666;font-size:10.5pt;margin-top:1mm">Точные движения смотри в описании инструмента REV-42-1442: здесь они даны в общем виде.</div></div></div>

<div class="step"><div class="num">4</div><div class="body"><b class="t">Пересчитай готовый кусок</b><br>
Должно быть ровно 29 звеньев, и <b>оба конца внутренние</b>. Если на конце внешнее звено — что-то посчитано неверно: добавь или убери одно звено.</div></div>

<div class="step"><div class="num">5</div><div class="body"><b class="t">Надень на звёздочки и замкни замком</b><br>
Сначала надень кусок на обе звёздочки (шаг 41), потом сведи концы и поставь замок: штифты в оба внутренних звена, сверху боковина, защёлкни. Открытая часть замка смотрит наружу.
<div class="fig">%s</div></div></div>
</div>""" % (two_kinds(), link_strip(29), master_link())

    p3 = """<div class="page">
<h1>Чем замкнуть и как проверить</h1>
<h2>Замок REV-41-1366 (цепи с замком)</h2>
<ol><li>Продень два штифта замка в отверстия концевых внутренних звеньев.</li><li>Надень на штифты боковину замка.</li><li>Сдвинь до щелчка. Боковина должна лечь заподлицо с соседними звеньями.</li></ol>
<h2>Клёпка инструментом 42-1442 (цепь без замка)</h2>
<ol><li>Возьми внешнее звено из запаса: у него две боковины и два штифта.</li><li>Приставь его к двум концевым внутренним звеньям полосы.</li><li>Запрессуй штифты инструментом. Соединение постоянное, зато оно надёжнее замка, поэтому его лучше ставить на цепь у мотора.</li></ol>
<h2>Чтобы не ошибиться</h2>
<table>
<tr><td class="c big">✔</td><td>Первый кусок каждого размера сохрани как <b>шаблон</b>: остальные такой же длины клади рядом и сверяй.</td></tr>
<tr><td class="c big">✔</td><td>Цепи 1, 2 и 3 одинаковы (по 29 звеньев): отрежь три за один заход.</td></tr>
<tr><td class="c big">✔</td><td>Отмечай маркером звено, по которому режешь, до того как взять инструмент.</td></tr>
<tr><td class="c big">✘</td><td>Не режь «на глаз» и не по линейке: шаг цепи 6.35 мм, ошибка в одно звено уже заметна.</td></tr>
<tr><td class="c big">✘</td><td>Не начинай и не заканчивай кусок внешним звеном: замку не за что зацепиться.</td></tr>
</table>
<h2>Проверка на роботе</h2>
<div class="ok">Цепь сидит на зубьях обеих звёздочек, не болтается и не натянута струной. Замок защёлкнут до конца, штифты не торчат внутрь рамы. Проверни мотор рукой: все цепи идут вместе и не соскакивают.</div>
<p style="color:#666;font-size:10pt">Числа звеньев взяты из CAD (export/v2/design.json). Шаги работы с инструментом REV-42-1442 по его инструкции не сверялись.</p>
</div>"""
    return '<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Pulsar: как нарезать цепи интейка</title><style>%s</style></head><body>%s%s%s</body></html>' % (CSS, p1, p2, p3)


if __name__ == "__main__":
    out = os.path.join(ROOT, "docs", "chain_guide_simple")
    open(out + ".html", "w", encoding="utf-8").write(html())
    subprocess.run([r"C:\Program Files\Google\Chrome\Application\chrome.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--user-data-dir=" + os.path.join(os.environ.get("TEMP", "."), "chain_guide_profile"),
                    "--print-to-pdf=" + out + ".pdf", "file:///" + (out + ".html").replace("\\", "/")], check=True, timeout=120)
    print("ok", out + ".pdf")
    for r in rows:
        print(r["n"], r["lab"], r["ring"], "->", r["cut"])
