import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

OUT = r"C:\Users\Batyrzhan\Documents\projects\ftc\docs\v2-bom.xlsx"
F = "Arial"
HDR = PatternFill("solid", fgColor="22252A")
SEC = PatternFill("solid", fgColor="E8EAED")
INPUT = PatternFill("solid", fgColor="FFFF00")
thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)

# (section, name, article, source, qty_needed, have_in_kit, note)
ROWS = [
    ("1. goBILDA (шасси Strafer)", "Strafer Chassis Kit V5", "3209-0001-0007", "goBILDA", 1, 0, "рама и база"),
    ("1. goBILDA (шасси Strafer)", "Мотор Yellow Jacket 19.2:1 (312 об/мин)", "5203-2402-0019", "goBILDA", 4, 0, "привод колёс"),
    ("1. goBILDA (шасси Strafer)", "Колесо Mecanum 104 мм, левое", "3625-0001-0104", "goBILDA", 2, 0, ""),
    ("1. goBILDA (шасси Strafer)", "Колесо Mecanum 104 мм, правое", "3625-0100-0104", "goBILDA", 2, 0, ""),
    ("1. goBILDA (шасси Strafer)", "U-Channel 432 мм", "1120-0017-0432", "goBILDA", 2, 0, "боковины"),
    ("1. goBILDA (шасси Strafer)", "Поперечина 264 мм", "1120-0010-0264", "goBILDA", 2, 0, "жёсткость"),
    ("2. Моторы и серво REV", "HD Hex Motor + UltraPlanetary 3:1", "REV-41-1600 (1291 + 1601)", "REV", 2, 0, "маховик шутера"),
    ("2. Моторы и серво REV", "HD Hex Motor + UltraPlanetary 20:1", "REV-41-1600 (1291 + 1602 + 1603)", "REV", 1, 0, "интейк"),
    ("2. Моторы и серво REV", "Внешний кронштейн UltraPlanetary", "REV-41-1621", "REV", 1, 0, "V2.1: только интейк"),
    ("2. Моторы и серво REV", "Core Hex Motor", "REV-41-1300", "REV", 1, 0, "поворот турели"),
    ("2. Моторы и серво REV", "Smart Robot Servo V2", "REV-41-3334", "REV", 3, 0, "капюшон, затвор, Garden"),
    ("2. Моторы и серво REV", "Алюминиевый рычаг серво", "REV-41-1828", "REV", 2, 0, ""),
    ("3. Электроника", "Веб-камера Logitech C270 (AprilTag)", "960-001063", "Logitech", 1, 0, "V2.2, на турели, USB 2.0 в Control Hub"),
    ("3. Электроника", "Control Hub", "REV-31-1595", "REV", 1, 0, "проверить наличие"),
    ("3. Электроника", "Expansion Hub", "REV-31-1153", "REV", 1, 0, ""),
    ("3. Электроника", "Аккумулятор 12V Slim", "REV-31-1302", "REV", 1, 0, ""),
    ("3. Электроника", "Выключатель с кабелем и кронштейном", "REV-31-1387", "REV", 1, 0, "R603, в Starter Kit нет"),
    ("4. Механика REV", "Маховик Ø104", "REV-41-1267", "REV", 2, 0, ""),
    ("4. Механика REV", "Подшипник Through Bore", "REV-41-1326", "REV", 27, 0, "V2.1: +1 под шестерней турели"),
    ("4. Механика REV", "Звёздочка #25, 10 зубьев", "REV-41-1338", "REV", 12, 0, ""),
    ("4. Механика REV", "Шестерня 60 зубьев", "REV-41-1335", "REV", 6, 0, "проверить артикул"),
    ("4. Механика REV", "Шестерня 90 зубьев", "REV-41-1337", "REV", 2, 0, "проверить артикул"),
    ("4. Механика REV", "Цепь #25 (186 звеньев, 6 контуров)", "REV-41-1365", "REV", 186, 0, "проверить артикул"),
    ("4. Механика REV", "Вал 5mm Hex, 400 мм (порезать)", "REV-41-1362", "REV", 6, 0, "нужно ≈ 2.2 м"),
    ("4. Механика REV", "Стойка M3 40 мм", "REV-41-1492", "REV", 4, 0, ""),
    ("5. Литьё", "Gecko Wheel: сердечник PETG + шина 30A", "собственное", "литьё", 26, 0, "силикон ≈ 0.5 кг"),
    ("5. Литьё", "Форма для отливки (9 деталей)", "собственное", "3D-печать", 1, 0, ""),
    ("5. Литьё", "Шарик стальной Ø6 мм", "—", "строймаркет", 90, 0, "подшипник турели"),
    ("6. Плоские детали", "Фанера 4 мм (все силовые детали: боковины, дека, щёки, панели, рампа, стенки)", "собственное", "лазер/ЧПУ", 16, 0, "V2.2: вся фанера 4 мм, см. DXF"),
        ("6. Плоские детали", "Фанера гибкая берёзовая 1.5 мм (накладка рампы, стенка изгиба, направляющая, вкладыш капюшона)", "собственное", "лазер/ЧПУ", 4, 0, "V2.1, вместо PC"),
    ("6. Плоские детали", "ROBOT SIGN 245×80, PLA 2 мм (2 красные + 2 синие)", "собственное", "3D-печать PLA", 4, 0, "цифры 38924 белым PLA"),
    ("7. 3D-печать PETG", "Детали турели, шутера, тракта, инспекции (см. docs/v2-bom.md)", "собственное", "3D-печать", 66, 0, "PETG ≈ 1 кг"),
    ("8. Крепёж", "Винт M4 + гайка nyloc", "—", "строймаркет", 40, 0, "goBILDA ↔ фанера"),
    ("8. Крепёж", "Винт M3 + гайка nyloc", "—", "строймаркет", 120, 0, "остальное"),
    ("8. Крепёж", "Вал-болт M5 (ось Garden)", "—", "строймаркет", 1, 0, ""),
    ("8. Крепёж", "Velcro 20 мм, стяжки, оплётка", "—", "строймаркет", 1, 0, "комплект"),
]

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Компоненты"

ws["A1"] = "Pulsar Robot V2 (Turret Edition): таблица компонентов"
ws["A1"].font = Font(name=F, size=14, bold=True)
ws["A2"] = "Жёлтые ячейки — ваш ввод: «Есть в наборе» (для REV Starter Kit V3.1 и ваших запасов). «Докупить» считается формулой."
ws["A2"].font = Font(name=F, size=9, italic=True)

headers = ["№", "Раздел", "Компонент", "Артикул / вариант", "Источник", "Нужно", "Есть в наборе", "Докупить", "Примечание"]
HR = 4
for c, h in enumerate(headers, 1):
    cell = ws.cell(row=HR, column=c, value=h)
    cell.font = Font(name=F, bold=True, color="FFFFFF")
    cell.fill = HDR
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    cell.border = BORDER

r = HR + 1
n = 0
first = r
last_section = None
for sec, name, art, src, qty, have, note in ROWS:
    n += 1
    vals = [n, sec, name, art, src, qty, have, None, note]
    for c, v in enumerate(vals, 1):
        cell = ws.cell(row=r, column=c, value=v)
        cell.font = Font(name=F, size=10)
        cell.border = BORDER
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    ws.cell(row=r, column=8, value=f"=MAX(0,F{r}-G{r})")
    ws.cell(row=r, column=7).fill = INPUT
    ws.cell(row=r, column=6).font = Font(name=F, size=10, color="0000FF")
    ws.cell(row=r, column=7).font = Font(name=F, size=10, color="0000FF")
    r += 1
last = r - 1

r += 1
ws.cell(row=r, column=3, value="Итого позиций к докупке").font = Font(name=F, bold=True)
ws.cell(row=r, column=8, value=f"=COUNTIF(H{first}:H{last},\">0\")").font = Font(name=F, bold=True)
r += 1
ws.cell(row=r, column=3, value="Итого штук к докупке").font = Font(name=F, bold=True)
ws.cell(row=r, column=8, value=f"=SUM(H{first}:H{last})").font = Font(name=F, bold=True)
r += 2
ws.cell(row=r, column=1, value="Источники: количества и артикулы goBILDA взяты из CAD-сборки Onshape (design.json). "
        "Артикулы REV, помеченные «проверить артикул», записаны по памяти и требуют сверки с каталогом REV.").font = Font(name=F, size=9, italic=True)

widths = [5, 22, 44, 30, 14, 9, 13, 11, 26]
for i, w in enumerate(widths, 1):
    ws.column_dimensions[get_column_letter(i)].width = w
ws.row_dimensions[HR].height = 30
ws.freeze_panes = ws.cell(row=HR + 1, column=1)
ws.auto_filter.ref = f"A{HR}:I{last}"
for rr in range(first, last + 1):
    for cc in (6, 7, 8):
        ws.cell(row=rr, column=cc).number_format = "0"
        ws.cell(row=rr, column=cc).alignment = Alignment(horizontal="center", vertical="center")

wb.save(OUT)
print("saved", OUT, "rows", first, last)
