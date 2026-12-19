"""One-page RU comparison: goBILDA Strafer V4 vs our belt drivetrain V0.6 -> docs/Pulsar_Belt_vs_Strafer_RU.pdf"""
import os, subprocess, math
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FONTS = os.path.join(ROOT, "portfolio", "fonts").replace("\\", "/")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
HTML = os.path.join(ROOT, "export", "belt_dt", "vs_strafer.html")
PDF = os.path.join(ROOT, "docs", "Pulsar_Belt_vs_Strafer_RU.pdf")
v_s = math.pi * 0.096 * 312 / 60
v_o = math.pi * 0.104 * 435 / 60
f_s, f_o = 19.2 / 48, 13.7 / 52
rows = [
 ("Длина", "433 мм (CAD goBILDA)", "390 мм (CAD)"),
 ("Ширина (по колёсам)", "454 мм (CAD goBILDA; рама без колёс 360 мм)", "450 мм (CAD)"),
 ("Высота", "97 мм (колесо Ø96)", "112 мм (CAD)"),
 ("Колёса", "96 мм, mecanum", "104 мм, mecanum"),
 ("Моторы", "4× Yellow Jacket 19.2:1, 312 об/мин", "4× Yellow Jacket 13.7:1, 435 об/мин"),
 ("Скорость (расчёт)", f"{v_s:.2f} м/с", f"{v_o:.2f} м/с"),
 ("Передача на колесо", "валы и 8 конических шестерён 30 зубов", "ремень HTD 5 мм, 1:1"),
 ("Каркас", "2 U-канала 432 мм + 2 U-канала 264 мм", "2 U-канала 264 мм, 2 борта из фанеры 6 мм, дека 6 мм"),
 ("Масса", "4966 г (со страницы goBILDA)", "не считалась"),
 ("Что докупать", "цена не проверялась", "157 972 ₸ (ещё 273 562 ₸ уточнить)"),
]
tr = "".join(f"<tr><th>{a}</th><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
html = f"""<!doctype html><meta charset=utf-8><style>
@font-face{{font-family:M;src:url('file:///{FONTS}/Montserrat-400.ttf');font-weight:400}}
@font-face{{font-family:M;src:url('file:///{FONTS}/Montserrat-600.ttf');font-weight:600}}
@font-face{{font-family:M;src:url('file:///{FONTS}/Montserrat-800.ttf');font-weight:800}}
@page{{size:A4;margin:0}} body{{margin:0;font-family:M;color:#10203f;font-size:10.5pt;line-height:1.4}}
.p{{width:210mm;height:297mm;padding:14mm 14mm;position:relative;overflow:hidden}}
.band{{position:absolute;left:0;top:0;width:100%;height:6mm;background:#1A5CE0}}
h1{{font-weight:800;font-size:23pt;color:#1A5CE0;margin:6mm 0 1mm;line-height:1.1}} h2{{font-size:12pt;margin:6mm 0 2mm}}
.sub{{color:#5b6b8c;font-size:9.5pt}}
table{{width:100%;border-collapse:collapse;margin-top:4mm}} th,td{{padding:2.2mm 2.5mm;border-bottom:1px solid #d5dcec;text-align:left;vertical-align:top;font-size:9.5pt}}
thead th{{background:#1A5CE0;color:#fff;font-weight:600}} tbody th{{width:30%;font-weight:600}} i{{color:#5b6b8c}}
.bar{{display:flex;align-items:center;margin:1.5mm 0;font-size:9.5pt}} .bar b{{display:block;height:5mm;border-radius:1mm}} .bar span{{width:36mm}} .bar em{{margin-left:3mm;font-style:normal}}
ul{{margin:2mm 0;padding-left:5mm}} li{{margin:1.2mm 0}} .note{{background:#fff4d6;border-radius:2mm;padding:2.5mm 3.5mm;font-size:9pt;margin-top:5mm}}
.foot{{position:absolute;bottom:8mm;left:14mm;right:14mm;font-size:8pt;color:#5b6b8c}}
</style><div class=p><div class=band></div>
<h1>Strafer V4 и наше ременное шасси</h1><div class=sub>Pulsar FTC #38924 · шасси V0.6 · сравнение по данным страницы goBILDA и нашего CAD</div>
<table><thead><tr><th></th><th>goBILDA Strafer Chassis Kit V4</th><th>Наше шасси на ремнях V0.6</th></tr></thead><tbody>{tr}</tbody></table>
<h2>Скорость и сила тяги (расчёт)</h2>
<div class=bar><span>Скорость, м/с</span><b style="width:{v_s*50:.0f}mm;background:#9aa8c7"></b><em>Strafer {v_s:.2f}</em></div>
<div class=bar><span></span><b style="width:{v_o*50:.0f}mm;background:#1A5CE0"></b><em>наше {v_o:.2f} (+{(v_o/v_s-1)*100:.0f}%)</em></div>
<div class=bar><span>Тяга, отн. ед.<br>(ред. / радиус)</span><b style="width:{f_s*300:.0f}mm;background:#9aa8c7"></b><em>Strafer {f_s:.2f}</em></div>
<div class=bar><span></span><b style="width:{f_o*300:.0f}mm;background:#1A5CE0"></b><em>наше {f_o:.2f} ({(f_o/f_s-1)*100:.0f}%)</em></div>
<h2>Выводы</h2><ul>
<li><b>Быстрее:</b> у нас примерно на {(v_o/v_s-1)*100:.0f}% выше расчётная скорость (больше колесо и 435 об/мин вместо 312).</li>
<li><b>Слабее в толчке:</b> передаточное число делённое на радиус колеса у нас примерно на {abs(f_o/f_s-1)*100:.0f}% меньше, чем у Strafer. Для борьбы с другими роботами это минус.</li>
<li><b>Габарит:</b> мы короче на 43 мм, уже на 4 мм (колёса у Strafer выступают за раму) и выше на 15 мм. Ширину задаёт U-канал 264 мм с двумя моторами внутри.</li>
<li><b>Передача:</b> ремни тише и проще, чем шестерни, но ремень нужно натягивать (шаг 9 инструкции).</li></ul>
<div class=note><b>Как измерено.</b> Размеры Strafer сняты в Onshape с CAD goBILDA (3209-0001-0004, Strafer Chassis Kit V4), по силуэту рендера, ±1 мм. Скорость и тяга — расчёт, не замер. Массу нашего шасси не считали, цену Strafer не проверяли.</div>
<div class=foot>Источник Strafer: gobilda.com/strafer-chassis-kit-v4 · Наши данные: Onshape, смета V0.4 (stemshop.kz, 14.12.2026)</div></div>"""
os.makedirs(os.path.dirname(HTML), exist_ok=True)
open(HTML, "w", encoding="utf-8").write(html)
subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files", f"--print-to-pdf={PDF}", "file:///" + HTML.replace("\\", "/")], check=True)
print("ok", PDF)
