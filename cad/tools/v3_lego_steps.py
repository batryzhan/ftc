# -*- coding: utf-8 -*-
"""Pulsar V2.4 - content of the LEGO-style assembly manual (Russian) for first-time FTC builders.

Frame: X lateral (left = -X), Y fore-aft (front = -Y), Z up, millimetres.
Parts of a step are counted automatically from the CAD instance table; screws are listed here (not modelled in CAD)
and their markers are computed from the real hole positions in export/v2/design.json.
"""
import json, math, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DES = json.load(open(os.path.join(ROOT, "export", "v2", "design.json")))
DATA = DES["data"]


# ============================================================================= parts: regex -> code, name, thumbnail
def P(rx, code, name, thumb=None, print_note=""):
    return dict(rx=rx, code=code, name=name, thumb=thumb, note=print_note)


PARTS = [
    # ---- plywood
    P(r"^Outer side plate L", "F4-01", "Боковина наружная Л"), P(r"^Outer side plate R", "F4-02", "Боковина наружная П"),
    P(r"^Inner plate L", "F4-03", "Пластина внутренняя Л"), P(r"^Inner plate R", "F4-04", "Пластина внутренняя П"),
    P(r"^Turret deck", "F4-05", "Дека турели"), P(r"^Turret plate", "F4-06", "Поворотная плита"),
    P(r"^Shooter cheek L", "F4-07", "Щека шутера Л"), P(r"^Shooter cheek R", "F4-08", "Щека шутера П"),
    P(r"^Rear electronics panel", "F4-09", "Задняя рама"), P(r"^Battery shelf", "F4-10", "Полка батареи"),
    P(r"^Garden arm L", "F4-11", "Рычаг Garden Л"), P(r"^Garden arm R", "F4-12", "Рычаг Garden П"),
    P(r"^Garden sweeper bar", "F4-13", "Перекладина Garden"), P(r"^Ramp plate", "F4-14", "Плита рампы"),
    P(r"^Corridor wall L", "F4-15", "Стенка коридора Л"), P(r"^Corridor wall R", "F4-16", "Стенка коридора П"),
    P(r"^Ramp skin", "F1-01", "Накладка рампы"), P(r"^Bend wall", "F1-02", "Стенка изгиба"),
    P(r"^Inner guide", "F1-03", "Внутр. направляющая"), P(r"^Hood liner", "F1-04", "Вкладыш капюшона"),
    # ---- printed (codes = files in «3D печать FTC»)
    P(r"^Turret ring stator lower", "T01A", "Нижнее кольцо обоймы"), P(r"^Turret ring stator upper", "T01B", "Верх обоймы"),
    P(r"^Turret ring rotor", "T03", "Ротор с венцом"), P(r"^Turret pinion m2", "T04", "Шестерня z30"),
    P(r"^Turret stop post", "T06", "Упорная стойка"), P(r"^Turret dog", "T07", "Палец упора"),
    P(r"^Gearbox bracket L", "T08-L", "Кронштейн мотора Л"), P(r"^Gearbox bracket R", "T08-R", "Кронштейн мотора П"),
    P(r"^Gearbox spacer column", "T09", "Колонна 18 мм"), P(r"^Adjustable hood", "T10", "Капюшон"),
    P(r"^Hood servo bracket", "T11", "Кронштейн серво капюшона"), P(r"^Back wall", "T12", "Задняя стенка"),
    P(r"^Front guide", "T13", "Передняя направляющая"), P(r"^Core Hex face spacer", "T14", "Проставка Core Hex"),
    P(r"^Gate servo bracket", "T15", "Кронштейн затвора"), P(r"^Gate blade", "T16", "Лопатка затвора"),
    P(r"^Garden servo bracket", "M01", "Кронштейн серво Garden"), P(r"^Garden scoop lip", "M02", "Клин совка (2 половины)"),
    P(r"^Garden bar corner", "M03", "Уголок перекладины"), P(r"^Tie spacer 60", "M04-60", "Распорка 60 мм"), P(r"^Tie spacer 67", "M04-67", "Распорка 67 мм"),
    P(r"^Switch pocket", "M05", "Карман выключателя"), P(r"^Hub corner clip", "M06", "Клипса хаба"),
    P(r"^Garden pivot bracket", "M07", "Кронштейн оси Garden"),
    P(r"^Cable tray", "P01", "Лоток кабеля (3 дуги)"), P(r"^Cable raceway", "P02", "Кабель-канал"),
    P(r"^ROBOT SIGN holder", "P03", "Держатель таблички (слой)"), P(r"^ROBOT SIGN [LR] \(red", "P04", "Табличка двусторонняя"),
    P(r"^ROBOT SIGN [LR] digits", "P05", "Вставки цифр 38924"), P(r"^MAIN POWER SWITCH", "P06", "Надпись выключателя"),
    P(r"^Battery cradle", "P07", "Сегмент люльки"), P(r"^Funnel wall", "P08", "Стенка воронки"),
    P(r"^Throat sleeve", "P09", "Втулка шахты"), P(r"^Camera cradle \(PETG", "P10", "Кронштейн камеры"),
    P(r"^Camera cradle lid", "P11", "Крышка камеры"),
    # ---- bought / kit
    P(r"^Strafer$", "STRAFER", "Шасси Strafer", "kit_strafer"),
    P(r"HD Hex 3:1", "41-1600 3:1", "Мотор шутера", "kit_mot31"), P(r"HD Hex 20:1", "41-1600 20:1", "Мотор интейка", "kit_mot201"),
    P(r"1621 bracket", "41-1621", "Кронштейн мотора", "kit_b1621"), P(r"^REV-41-1300", "41-1300", "Core Hex мотор", "kit_corehex"),
    P(r"REV-41-3334", "41-1097", "Smart Robot Servo", "kit_servo"), P(r"^Servo horn", "41-1828", "Качалка серво", "kit_horn"),
    P(r"REV-41-1267", "41-1267", "Маховик", "kit_fly"), P(r"^Bearing", "41-1326", "Подшипник", "kit_bear"),
    P(r"^Sprocket 10T (T1-A|T2-A|T5-C|T6-C)$", "M08", "Звёздочка 10T (печать)", "kit_spr"), P(r"^Sprocket", "41-1338", "Звёздочка 10T", "kit_spr"), P(r"^Gear 90T", "41-1337", "Шестерня 90T", "kit_g60"),
    P(r"^Gear 60T", "41-1335", "Шестерня 60T"), P(r"^#25 chain", "ЦЕПЬ", "Цепь #25", "kit_chain"),
    P(r"Control Hub", "31-1595", "Control Hub", "kit_ch"), P(r"Expansion Hub", "31-1153", "Expansion Hub", "kit_eh"),
    P(r"Battery REV-31-1302", "31-1302", "Батарея 12 В", "kit_batt"), P(r"REV-31-1387", "31-1387", "Выключатель", "kit_switch"),
    P(r"^Hex (shaft|stub)", "ВАЛ", "Вал 5mm Hex", "kit_shaft"),
    P(r"^Gecko", "GECKO", "Колесо Gecko", "kit_gecko"),
    P(r"^Servo arm 41-1820", "41-1820", "Двойной рычаг серво", "kit_horn"), P(r"^Shaft collar", "41-1327", "Хомут вала"),
    P(r"hex spacer 15 mm", "41-1323", "Проставка 15 мм"), P(r"hex spacer 3 mm", "41-1324", "Проставка 3 мм"), P(r"hex spacer 1\.5 mm", "41-1325", "Проставка 1.5 мм"),
    P(r"Logitech C270", "C270", "Камера", "kit_webcam"), P(r"M3 standoff", "41-1492", "Стойки M3 40 мм (пара)", "kit_standoff"),
]


HARDWARE = r"cap screw|Garden pivot pin"      # listed with the screws, not as parts

# REV FTC Starter Kit V3.1 (REV-45-3529, Visual BOM, checked 2026-12-01) + what the team has besides the kit.
KIT_SCREWS = {"M3x8", "M3x16", "M3x20", "M3x35", "N3"}   # 41-1359 (504), 41-1360 (100), 41-1124 (100), 41-1125 (50), 41-1361 nyloc (500)
TRIMMED = {"M3x10", "M3x11"}   # not in the kit: kit M3x16 (41-1360) cut down (see the page "Подготовь крепёж")
EXTRA_OWNED = "goBILDA Strafer, Control Hub и Expansion Hub, главный выключатель REV-31-1387, камера Logitech C270, филамент PLA/PETG, силикон 30A"
# (что, сколько, почему нет в наборе / почему деталь набора не подходит)
# V2.6: nothing to buy - everything is the REV kit, prints, the plywood that is already cut, and what the team owns
BUY = []
CONSUMABLES = [("Клей ПВА D3, эпоксидка, суперклей", "рампа F1-01, капюшон F1-04, щеки в плиту, вставки цифр, люлька батареи, воронки, втулка шахты, клин Garden"),
               ("Ножовка по металлу, тиски, напильник", "резка валов и укорачивание винтов M3×16"),
               ("Простой карандаш (графит)", "смазка кольца турели — по желанию")]


def shaft_info(name):
    for h in DATA["hexs"]:
        if h["name"] == name:
            return round(abs(h["a1"] - h["a0"]), 1)
    return None


# ----------------------------------------------------------------------------- hex shafts: every piece is cut from a KIT shaft
# REV-45-3529 Visual BOM: 41-1347-PK4 x2 (75 mm), 41-1348-PK4 x3 (90 mm), 41-1349-PK4 x1 (135 mm), 41-1362-PK4 x1 (400 mm)
KIT_SHAFTS = [("REV-41-1347", 75, 8), ("REV-41-1348", 90, 12), ("REV-41-1349", 135, 4), ("REV-41-1362", 400, 4)]
KERF = 2.0          # mm lost per cut (hacksaw) - also the gap we keep between pieces on one bar
SHAFT_KEYS = {"T1 left": "T1 левая", "T1 right": "T1 правая", "T2 left": "T2 левая", "T2 right": "T2 правая", "idler": "паразитный", "intake motor": "мотор интейка", "turret pinion": "шестерня турели", "motor L": "мотор Л", "motor R": "мотор П",
              "flywheel": "маховики", "feeder": "подача", "turret idler": "промежуточный", "hood pivot L": "капюшон Л", "hood pivot R": "капюшон П"}


def shaft_plan():
    """every 5 mm hex piece of the design is cut from a REV kit shaft (75 / 90 / 135 / 400 mm, kit quantities).
    Order of preference per piece (longest first): room on an opened short bar -> a new kit short bar ->
    the leftover of an opened 400 mm bar -> a new 400 mm bar -> buy (buy=True, should never happen in V2.6)."""
    pcs = []
    for h in DATA["hexs"]:
        key = h["name"].replace("Hex shaft ", "").replace("Hex stub ", "").replace(" (5 mm)", "")
        pcs.append((round(abs(h["a1"] - h["a0"]), 1), key))
    pcs.sort(reverse=True)
    bars = []

    def room(b_, ln):
        return b_["left"] >= ln + (KERF if b_["p"] else 0.0) - 1e-6

    def put(b_, ln, key):
        b_["left"] -= ln + (KERF if b_["p"] else 0.0); b_["p"].append((ln, key))

    for ln, key in pcs:
        done = False
        for b_ in bars:                                     # 1. opened short bars
            if b_["len"] < 400 and room(b_, ln):
                put(b_, ln, key); done = True; break
        if not done:                                        # 2. new short kit bar (shortest that fits)
            for pn, blen, cnt in KIT_SHAFTS:
                if blen < 400 and blen >= ln and sum(1 for b_ in bars if b_["pn"] == pn) < cnt:
                    b_ = dict(pn=pn, len=blen, left=float(blen), p=[], buy=False); put(b_, ln, key); bars.append(b_); done = True; break
        if not done:                                        # 3. leftover of an opened 400 mm bar
            for b_ in bars:
                if b_["len"] == 400 and room(b_, ln):
                    put(b_, ln, key); done = True; break
        if not done:                                        # 4. new 400 mm bar from the kit, else buy
            used = sum(1 for b_ in bars if b_["len"] == 400)
            b_ = dict(pn="REV-41-1362", len=400, left=400.0, p=[], buy=used >= KIT_SHAFTS[-1][2]); put(b_, ln, key); bars.append(b_)
    bars.sort(key=lambda b_: (b_["len"], -max(x[0] for x in b_["p"])))
    return bars


def shaft_src(key):
    """short text: which kit shaft this piece is cut from"""
    for b in shaft_plan():
        for ln, k in b["p"]:
            if k == key:
                return "отрезок прутка %d мм (%s)" % (b["len"], b["pn"])
    return ""


# ============================================================================= screws (drawn at real size)
SCREWS = {   # code: (label, thread d, length, head)  head: cap / flat / button / nut / bolt
    "M3x6": ("M3×6", 3, 6, "cap"), "M3x8": ("M3×8", 3, 8, "cap"), "M3x10": ("M3×10 (из M3×16)", 3, 10, "cap"), "M3x11": ("M3×11 (из M3×16)", 3, 11, "cap"),
    "M3x10F": ("M3×10 потай", 3, 10, "flat"), "M3x12": ("M3×12", 3, 12, "cap"), "M3x16": ("M3×16", 3, 16, "cap"),
    "M3x16F": ("M3×16 потай", 3, 16, "flat"), "M3x20": ("M3×20", 3, 20, "cap"), "M3x25": ("M3×25", 3, 25, "cap"), "M3x35": ("M3×35", 3, 35, "cap"), "M3x75": ("M3×75", 3, 75, "cap"),
    "M3x80": ("M3×80", 3, 80, "cap"), "M4x10": ("M4×10", 4, 10, "cap"), "M4x12": ("M4×12", 4, 12, "cap"),
    "M4x25B": ("M4×25 полукруг.", 4, 25, "button"), "M5x25": ("M5×25", 5, 25, "cap"),
    "W3": ("Шайба M3", 3, 0.5, "washer"), "N3": ("Гайка M3 nyloc", 3, 4, "nut"), "N4": ("Гайка M4 nyloc", 4, 5, "nut"), "N5": ("Гайка M5 nyloc", 5, 6, "nut"),
}


# ============================================================================= hole positions (for the markers)
def holes(name, dmin=3.2, dmax=5.4, where=None):
    """3D centres of the round holes of a design plate"""
    out = []
    for p in DATA["plates"]:
        if p["name"] != name:
            continue
        o, ex, ey, t = p["origin"], p["xDir"], p["yDir"], p["t"]
        n = (ex[1] * ey[2] - ex[2] * ey[1], ex[2] * ey[0] - ex[0] * ey[2], ex[0] * ey[1] - ex[1] * ey[0])
        for h in p["holes"]:
            u = [q[0] for q in h]; v = [q[1] for q in h]
            w, hh = max(u) - min(u), max(v) - min(v)
            if dmin <= w <= dmax and abs(w - hh) < 0.4:
                cu, cv = (max(u) + min(u)) / 2, (max(v) + min(v)) / 2
                q = tuple(o[i] + cu * ex[i] + cv * ey[i] + n[i] * t / 2 for i in range(3))
                if where is None or where(*q):
                    out.append(q)
    return out


def S(code, qty, pts=()):
    return dict(code=code, qty=qty, pts=[list(p) for p in pts])


# ============================================================================= modules
# status: "now" = can be built without plywood;  "wait" = needs the plywood
MODULES = [
    dict(id="A", status="now", t="Моторы шутера", who="Билдер 1", time="40 мин", need="T08-L, T08-R, T09 ×4",
         goal="Два мотора с шестернями на своих кронштейнах."),
    dict(id="B", status="now", t="Мотор интейка", who="Билдер 1", time="20 мин", need="набор REV",
         goal="Мотор 20:1 в кронштейне, с валом."),
    dict(id="C", status="now", t="Кольцо турели", who="Билдер 2", time="1 час", need="T01A, T01B, T03",
         goal="Кольцо скольжения турели (без шариков), которое крутится от пальца."),
    dict(id="D", status="now", t="Затвор", who="Билдер 2", time="30 мин", need="T15, T16",
         goal="Серво, которое открывает и закрывает путь шарика."),
    dict(id="E", status="now", t="Серво Garden", who="Билдер 3", time="20 мин", need="M01",
         goal="Серво переднего подбирателя на кронштейне, с качалкой."),
    dict(id="F", status="now", t="Камера", who="Билдер 3", time="15 мин", need="P10, P11, камера C270",
         goal="Камера в корпусе, готовая встать на турель."),
    dict(id="G", status="now", t="Привод турели (заготовка)", who="Билдер 1", time="20 мин", need="вал 75 мм целиком, проставки 15, 3, 1.5 мм",
         goal="Core Hex с валом: проверен и подписан."),
    dict(id="H", status="now", t="Выключатель", who="Билдер 3", time="15 мин", need="M05, P06",
         goal="Главный выключатель в защитном кармане."),
    dict(id="I", status="now", t="Таблички с номером", who="Билдер 3", time="30 мин", need="P03, P04, P05, клей",
         goal="Две рамки и две двусторонние таблички (красная и синяя сторона)."),
    dict(id="J", status="wait", t="Сердце интейка: две половины", who="все билдеры", time="2 часа", need="F4-03, 04, 14, 15, 16, F1-01…03",
         goal="Две половины, собранные отдельно и соединённые рампой.", view="iso_fr"),
    dict(id="K", status="wait", t="Валы, мотор и цепи", who="Билдеры 1 и 2", time="2 часа", need="валы, Gecko, звёздочки, мотор из модуля B",
         goal="Шесть валов с колёсами, мотор интейка и цепи.", view="iso_fr"),
    dict(id="L", status="wait", t="Низ робота на шасси", who="все билдеры", time="1 час", need="F4-10, шасси, батарея",
         goal="Полка, батарея и сердце интейка стоят на Strafer.", view="iso_fr"),
    dict(id="M", status="wait", t="Дека турели", who="Билдеры 1 и 2", time="1.5 часа", need="F4-05, модули C, D, G",
         goal="Дека собрана на столе и надета на сердце интейка.", view="iso_fr"),
    dict(id="N", status="wait", t="Левая боковина", who="Билдер 3 + помощник", time="1 час", need="F4-01, F4-11, модули E и I",
         goal="Боковина собрана на столе и поставлена на робота.", view="iso_fl"),
    dict(id="O", status="wait", t="Задняя рама с хабами", who="Билдер 3", time="45 мин", need="F4-09, M06, два хаба",
         goal="Рама с электроникой вставлена в левую боковину.", view="iso_fr"),
    dict(id="P", status="wait", t="Правая боковина", who="все билдеры", time="1.5 часа", need="F4-02, F4-12, модули H и I",
         goal="Правая боковина закрывает робота.", view="iso_fr"),
    dict(id="Q", status="wait", t="Garden и провода", who="Билдер 3 + программист", time="1 час", need="F4-13, M02, M03, таблички",
         goal="Передний подбиратель, таблички и питание готовы.", view="iso_fr"),
    dict(id="R", status="wait", t="Шутер (на столе)", who="все билдеры", time="2 часа", need="F4-07, F4-08, F1-04, T10…T13, модуль A",
         goal="Две щеки, соединённые в шутер с моторами и капюшоном.", view="iso_fr"),
    dict(id="S", status="wait", t="Турель на робота", who="все билдеры", time="1 час", need="F4-06, T07, модуль F",
         goal="Шутер крутится на кольце, камера на месте.", view="iso_fr"),
]


def R(*pats):
    return list(pats)


def step(mod, title, new, text="", check="", view="iso_fr", move=(), screws=(), big=False, focus=None, hide=(), glue="", extra=(), only=None,
         key=None, do=(), joint=(), zoom=(), units=(), box=None, hl=(), pre=()):
    return dict(mod=mod, title=title, new=new, text=text, check=check, view=view, move=list(move), screws=list(screws),
                big=big, focus=focus, hide=list(hide), glue=glue, extra=list(extra), only=only,
                key=key, do=list(do), joint=list(joint), zoom=list(zoom), units=list(units), box=box, hl=list(hl), pre=list(pre))


def MV(rx, x=0, y=0, z=0):
    return (rx, (x, y, z))


H = holes
ZD_ = min(p["origin"][2] for p in DATA["plates"] if p["name"] == "Turret ring stator lower (PETG)")
STEPS = []
a = STEPS.append

# ============================================================ A  shooter motors (bench)
for s, sg, v in (("R", 1, "iso_fr"), ("L", -1, "iso_fl")):
    side = "правый" if sg > 0 else "левый"
    a(step("A", "%s мотор: прикрути к кронштейну" % side.capitalize(),
           R(r"^Gearbox bracket %s" % s, r"HD Hex 3:1 shooter %s" % s),
           "Приложи мотор плоским торцом к кронштейну. Круглая ступица входит в большое отверстие. Вкрути 6 винтов M3×10: это M3×16 из набора, укороченный до 10 мм (см. «Подготовь крепёж» на странице набора).",
           "Мотор прижат всей плоскостью, не шатается.", view=v, move=[MV(r"HD Hex 3:1 shooter %s" % s, x=sg * 45)],
           screws=[S("M3x10", 6, H("Gearbox bracket %s (PETG)" % s, 3.2, 3.6))]))
    a(step("A", "%s мотор: вал и шестерня" % side.capitalize(), R(r"^Hex shaft motor %s" % s, r"^Gear 90T motor %s" % s),
           "Вставь вал 31 мм (%s) в выход мотора на 10 мм. Надень шестерню 90T." % shaft_src("motor " + s), "Вал крутится вместе с мотором.", view=v, key="a_%s" % s,
           move=[MV(r"^Hex shaft motor %s" % s, x=-sg * 35), MV(r"^Gear 90T motor %s" % s, x=-sg * 60)]))

# ============================================================ B  intake motor
a(step("B", "Кронштейн на мотор", R(r"HD Hex 20:1", r"1621 bracket"),
       "Надень кронштейн 41-1621 на торец мотора 20:1. Прикрути винтами M3×8 из набора.", "Кронштейн не качается.",
       view="iso_fr", move=[MV(r"1621 bracket", x=45)]))
a(step("B", "Вал в мотор", R(r"^Hex shaft intake motor"),
       "Вставь вал 42.2 мм (%s) в мотор. Звёздочку пока не надевай: она не пройдёт через отверстие пластины, её черёд в модуле K." % shaft_src("intake motor"),
       "Вал вошёл до упора.", view="iso_fr", key="b_shaft", move=[MV(r"^Hex shaft intake motor", x=45)]))

# ============================================================ C  turret ring
a(step("C", "Нижнее кольцо и ротор", R(r"^Turret ring stator lower", r"^Turret ring rotor"),
       "Положи нижнее кольцо T01A на стол гладкой стороной вверх. Надень ротор T03 бортиком вниз: бортик ложится на кольцо.",
       "Ротор лежит ровно, кольцо видно изнутри по всему кругу.", view="iso_fr", move=[MV(r"^Turret ring rotor", z=60)], big=True))
a(step("C", "Верх обоймы T01B", R(r"^Turret ring stator upper"),
       "Вставь верх T01B буртиком вниз внутрь ротора: буртик заходит под бортик ротора. Совмести 8 отверстий T01B с отверстиями T01A и вставь 2 винта M3×20 без гаек, чтобы части не сдвигались до модуля M.",
       "Ротор крутится от одного пальца без заеданий. Трёт — зачисти бортик шкуркой P240 и натри графитом.", view="iso_fr", key="c_ring",
       move=[MV(r"^Turret ring stator upper", z=60)], big=True))

# ============================================================ D  gate
a(step("D", "Серво в кронштейн", R(r"^Gate servo bracket", r"REV-41-3334 servo \(Kicker"),
       "Вставь серво снизу в окно кронштейна T15. Ось серво смотрит вверх. Прикрути 4 винтами.", "Серво сидит ровно.",
       view="iso_fl", move=[MV(r"REV-41-3334 servo \(Kicker", z=-55)],
       screws=[S("M3x8", 4, H("Gate servo bracket (PETG)", 3.2, 3.6))]))
a(step("D", "Двойной рычаг на ось", R(r"^Servo arm 41-1820 \(Gate"),
       "Программатором SRS поставь серво в положение «закрыто». Надень двойной рычаг REV-41-1820 из набора на ось и затяни центральный винт из набора серво.",
       "Рычаг не проворачивается рукой.", view="iso_fl", move=[MV(r"^Servo arm 41-1820 \(Gate", z=45)]))
a(step("D", "Лопатка", R(r"^Gate blade"),
       "Прикрути лопатку T16 к рычагу двумя винтами M3×8 в резьбовые отверстия рычага (8 мм от оси). Лопатка смотрит влево, как на рисунке.",
       "Открой и закрой программатором: лопатка поворачивается на 90°. Концы винтов не касаются корпуса серво.", view="iso_fl", key="d_blade", move=[MV(r"^Gate blade", z=40)],
       screws=[S("M3x8", 2, H("Gate blade (PETG)", 3.2, 3.6))]))

# ============================================================ E  garden servo
a(step("E", "Серво на кронштейн", R(r"^Garden servo bracket", r"REV-41-3334 servo \(Garden"),
       "Вставь серво в окно кронштейна M01 и прикрути 4 винтами.", "Ось серво смотрит наружу, в сторону от ножки.",
       view="iso_fl", move=[MV(r"REV-41-3334 servo \(Garden", x=55)],
       screws=[S("M3x8", 4, H("Garden servo bracket plate (PETG)", 3.2, 3.6))]))
a(step("E", "Качалка", R(r"^Servo horn \(Garden"),
       "Задай программатором SRS ход 132°. Поставь серво в положение «сложено», надень качалку и затяни центральный винт.",
       "Качалка ходит ровно на 132°.", view="iso_fl", key="e_horn", move=[MV(r"^Servo horn \(Garden", x=-40)]))

# ============================================================ F  camera
a(step("F", "Камера в корпус", R(r"^Camera cradle \(PETG", r"Logitech C270"),
       "Опусти камеру в карман корпуса P10 сверху. Объектив смотрит вперёд, кабель выходит в круглое окно сзади.",
       "Камера сидит до дна и не болтается.", view="iso_rr", move=[MV(r"Logitech C270", z=45)]))
a(step("F", "Крышка", R(r"^Camera cradle lid"), "Накрой крышкой P11 и вкрути 4 винта. Не перетягивай: это пластик.",
       "Камера не двигается.", view="iso_rr", key="f_lid", move=[MV(r"^Camera cradle lid", z=35)],
       screws=[S("M3x8", 4, H("Camera cradle lid (PETG)", 3.2, 3.6))]))

# ============================================================ G  turret drive (preparation)
a(step("G", "Вал в Core Hex", R(r"^REV-41-1300", r"^Hex shaft turret pinion", r"pinion shaft bottom"),
       "Возьми целый вал 75 мм из набора (REV-41-1347): его не режем, в обоих торцах уже есть резьба M3. Протолкни вал сквозь Core Hex так, чтобы снизу он торчал на 19 мм. Надень снизу проставки 15 мм и 3 мм, потом проставку 1.5 мм как шайбу и вкрути винт M3×8 в торец.",
       "Вал не вытягивается из мотора. Проверь мотор от Control Hub: крутится в обе стороны.", view="iso_fr", key="g_shaft",
       screws=[S("M3x8", 1)],
       move=[MV(r"^Hex shaft turret pinion", z=75), MV(r"pinion shaft bottom", z=-40)]))

# ============================================================ H  switch
a(step("H", "Выключатель в карман", R(r"^Switch pocket", r"REV-31-1387"),
       "Защёлкни выключатель в прямоугольное окно кармана M05 снаружи, пока не щёлкнет.", "Клавиша утоплена внутри бортика.",
       view="iso_fr", key="h_sw", move=[MV(r"REV-31-1387", x=55)]))
a(step("H", "Надпись", R(r"^MAIN POWER SWITCH"), "Наклей на белую пластину P06 надпись «MAIN POWER SWITCH» и отложи до модуля Q.",
       "Надпись читается с расстояния вытянутой руки.", view="iso_fr", move=[MV(r"^MAIN POWER SWITCH", x=30)]))

# ============================================================ I  signs
for s, sg, v in (("R", 1, "iso_fr"), ("L", -1, "iso_fl")):
    side = "Правая" if sg > 0 else "Левая"
    a(step("I", "%s рамка: склей 3 слоя" % side,
           R(r"^ROBOT SIGN holder back %s" % s, r"^ROBOT SIGN holder spacer %s" % s, r"^ROBOT SIGN holder lip %s" % s),
           "Каждый слой напечатан из двух частей. Склей по порядку: задняя пластина, U-распорка, рамка. Стыки не должны совпадать. Отверстия по углам и круглое углубление у одного края должны сойтись.",
           "Через все 4 угловых отверстия проходит винт M3.", view=v, key="i_%s" % s,
           move=[MV(r"^ROBOT SIGN holder spacer %s" % s, x=sg * 35), MV(r"^ROBOT SIGN holder lip %s" % s, x=sg * 70)]))
a(step("I", "Табличка и цифры", R(r"^ROBOT SIGN [LR] \(red", r"^ROBOT SIGN [LR] digits"),
       "Табличка двусторонняя: одна сторона красная, другая синяя. Вклей белые вставки цифр в карманы с обеих сторон (суперклей, заподлицо). Сделай 2 таблички и вставь в рамки сверху.",
       "В окне виден один цвет и номер 38924. Смена альянса: вынь табличку вверх, поверни вокруг вертикальной оси, вставь обратно.", view="iso_fr", focus=[r"ROBOT SIGN .*R"],
       move=[MV(r"^ROBOT SIGN R \(red", z=110), MV(r"^ROBOT SIGN R digits", z=110), MV(r"^ROBOT SIGN L \(red", z=110), MV(r"^ROBOT SIGN L digits", z=110)]))

# ============================================================================= plywood modules J...S
# One page = one connection.  Pattern: prepare plate A -> prepare plate B -> join A + B (or put the unit on the robot).
CORE_L = [r"^Inner plate L", r"^Bearing T\d L$", r"^Corridor wall L", r"^Tie spacer 60 L", r"^Tie spacer 67 L"]
CORE_R = [r"^Inner plate R", r"^Bearing T\d R$", r"^Bearing idler inner", r"^Corridor wall R", r"^Tie spacer 60 R", r"^Tie spacer 67 R"]
RAMP_ = [r"^Ramp plate", r"^Ramp skin"]
BENDS = [r"^Bend wall", r"^Inner guide"]
FUNNEL = [r"^Funnel wall"]
ROLL = [r"^Hex shaft T\d", r"^Gecko T", r"^Hex shaft idler", r"^Gear 60T idler$", r"^Gear 60T T5", r"^Sprocket 10T",
        r"^Hex shaft intake motor", r"HD Hex 20:1", r"1621 bracket", r"^#25 chain"]
CORE = CORE_L + CORE_R + RAMP_ + BENDS + FUNNEL + ROLL
BOTTOM = [r"^Strafer$", r"^Battery shelf", r"^Battery cradle", r"Battery REV-31-1302"]
DECK_G = [r"^Turret deck", r"^REV-41-1300", r"^Hex shaft turret pinion", r"pinion shaft", r"hex spacer .* \(pinion\)", r"M3x11 cap screw head",
          r"^Core Hex face spacer", r"^Bearing turret pinion", r"^Turret pinion m2", r"^Gate ", r"REV-41-3334 servo \(Kicker",
          r"^Servo arm 41-1820 \(Gate", r"^Turret ring", r"^Throat sleeve", r"^Turret stop post", r"^Cable tray"]
ARM_L = [r"^Garden servo bracket", r"REV-41-3334 servo \(Garden", r"^Servo horn \(Garden", r"^Garden arm L"]
LEFT = [r"^Outer side plate L", r"^Cable raceway L", r"^ROBOT SIGN holder \w+ L"] + ARM_L
REAR = [r"^Rear electronics panel", r"^Hub corner clip", r"Control Hub", r"Expansion Hub"]
RIGHT = [r"^Outer side plate R", r"^Bearing T5 outer", r"^Bearing T6 outer", r"^Bearing idler outer", r"^Switch pocket", r"REV-31-1387",
         r"^Cable raceway R", r"^Garden pivot", r"^Garden arm R", r"^ROBOT SIGN holder \w+ R"]

PL_L, PL_R = "Outer side plate L (4 mm plywood)", "Outer side plate R (4 mm plywood)"
IN_L, IN_R = "Inner plate L (4 mm plywood)", "Inner plate R (4 mm plywood)"
TIE60 = lambda x, y, z: (abs(y + 60) < 1 and abs(z - 120) < 1) or (abs(y + 25) < 1 and abs(z - 150) < 1) or abs(y - 90) < 1
TIE67 = lambda x, y, z: (abs(y + 60) < 1 and abs(z - 165) < 1) or (abs(y - 60) < 1 and abs(z - 175) < 1) or (abs(y - 150) < 1 and abs(z - 60) < 1) or (abs(y - 140) < 1 and abs(z - 57) < 1)
SIGNH = lambda x, y, z: (abs(y + 147.5) < 1 or abs(y - 111.5) < 1) and (abs(z - 74) < 1 or abs(z - 134) < 1)
SWH = lambda x, y, z: abs(abs(y - 140) - 26) < 1 and abs(abs(z - 150) - 21) < 1
SW_FLAT = lambda x, y, z: abs(y - 114) < 1 and abs(z - 129) < 1
BOLT = H


def Z(cap, at, r=45, view="right", only=None, hide=(), mark=True):
    """close-up inset: caption, 3D points of the joint, half-size of the window in mm, view"""
    return dict(cap=cap, at=[list(p) for p in at], r=r, view=view, only=only, hide=list(hide), mark=mark)


def J(a_, b_, how):
    return (a_, b_, how)


# ------------------------------------------------------------ J  intake core: left half, right half, join
a(step("J", "Подшипники в пластину F4-03 (левая)", R(r"^Inner plate L", r"^Bearing T\d L$"), view="iso_fl", big=True, key="j_l1",
       only=CORE_L, move=[MV(r"^Bearing T\d L$", x=-55)],
       do=["Положи левую внутреннюю пластину F4-03 на ровный стол.", "Найди 6 круглых отверстий Ø9 по диагонали.",
           "Вдави подшипник в каждое отверстие пальцем. Бортик подшипника — снаружи пластины (слева).", "В 3-е, 4-е и 5-е отверстие от переда ставь ДЛИННЫЕ подшипники 41-1329: коротких 41-1326 в наборе 24, а нужно 27.", "Туго идёт — позови наставника, молотком не бить."],
       check="Все 6 подшипников сидят заподлицо, бортики с одной стороны.", text="",
       joint=[J("41-1326 ×3 + 41-1329 ×3", "F4-03", "вдавить в отверстия Ø9")]))
a(step("J", "Прикрепи стенку F4-15 к пластине F4-03", R(r"^Corridor wall L", r"^Tie spacer 60 L"), view="iso_fr", big=True, key="j_l2",
       only=CORE_L, move=[MV(r"^Corridor wall L", x=95), MV(r"^Tie spacer 60 L", x=48)],
       screws=[S("M3x20", 6, H(IN_L, 3.2, 3.6, TIE60)), S("N3", 6)],
       do=["Вставь гайки B (M3 nyloc) в оба боковых гнезда каждой распорки 60 мм, нейлоном к середине распорки.",
           "Поставь пластину F4-03 на ребро. Вкрути 3 винта A (M3×20) со стороны бортиков (слева) в распорки.",
           "Надень стенку F4-15 и вкрути ещё 3 винта A с её стороны.", "Затяни до касания: не раздави распорку."],
       check="Стенка стоит параллельно пластине: между ними везде 60 мм. Пустое отверстие в середине распорки — так и задумано: у каждой стороны свой винт M3×20 и своя гайка.", text="",
       joint=[J("F4-15", "F4-03", "3 распорки 60 мм + 6 винтов M3×20 в гайки распорок")],
       zoom=[Z("Бутерброд: пластина → распорка → стенка", [(-111, -60, 120), (-79, -60, 120), (-47, -60, 120)], r=55, view="front", only=CORE_L)]))
a(step("J", "Распорки 67 мм на пластину F4-03", R(r"^Tie spacer 67 L"), view="iso_fl", big=True, key="j_l67",
       only=CORE_L + [r"^Tie spacer 67 L"], move=[MV(r"^Tie spacer 67 L", x=-60)],
       screws=[S("M3x20", 3, H(IN_L, 3.2, 3.6, TIE67)), S("N3", 6)],
       do=["Вставь гайки B в оба гнезда каждой распорки 67 мм, нейлоном к середине.",
           "Вкрути 3 винта A (M3×20) изнутри — со стороны стенки коридора — сквозь пластину F4-03 в распорки.",
           "Распорки торчат наружу, в сторону бортиков подшипников: на них в модуле N сядет боковина."],
       check="3 распорки стоят перпендикулярно пластине и не качаются. Второй конец пока свободен: боковина сядет на него в модуле N. Пустое отверстие в середине распорки — так и задумано: у каждой стороны свой винт M3×20 и своя гайка.", text="",
       joint=[J("распорки 67 ×3", "F4-03", "3 винта M3×20 изнутри")]))
a(step("J", "Подшипники в пластину F4-04 (правая)", R(r"^Inner plate R", r"^Bearing T\d R$", r"^Bearing idler inner"), view="iso_fr", big=True, key="j_r1",
       only=CORE_R, move=[MV(r"^Bearing T\d R$|^Bearing idler inner", x=55)],
       do=["Возьми правую внутреннюю пластину F4-04.", "Вдави 7 подшипников в отверстия Ø9 (6 в ряд по диагонали и 1 отдельный).",
           "Бортик подшипника — снаружи пластины (справа).", "Два больших отверстия Ø16 оставь пустыми: через нижнее пройдёт вал мотора."],
       check="Все 7 подшипников сидят заподлицо.", text="", joint=[J("41-1326 ×7", "F4-04", "вдавить в отверстия Ø9")]))
a(step("J", "Прикрепи стенку F4-16 к пластине F4-04", R(r"^Corridor wall R", r"^Tie spacer 60 R"), view="iso_fl", big=True, key="j_r2",
       only=CORE_R, move=[MV(r"^Corridor wall R", x=-95), MV(r"^Tie spacer 60 R", x=-48)],
       screws=[S("M3x20", 6, H(IN_R, 3.2, 3.6, TIE60)), S("N3", 6)],
       do=["Это зеркало шага со стенкой F4-15. Гайки B — в гнёзда распорок 60 мм.", "Вкрути 3 винта A в пластину F4-04 справа (со стороны бортиков) в распорки.",
           "Надень стенку F4-16 (открытые вырезы — сверху) и вкрути ещё 3 винта A.", "Затяни до касания."],
       check="Стенка параллельна пластине. Вырезы под затвор смотрят вверх. Пустое отверстие в середине распорки — так и задумано: у каждой стороны свой винт M3×20 и своя гайка.", text="",
       joint=[J("F4-16", "F4-04", "3 распорки 60 мм + 6 винтов M3×20 в гайки распорок")],
       zoom=[Z("Бутерброд справа", [(111, -60, 120), (79, -60, 120), (47, -60, 120)], r=55, view="front", only=CORE_R)]))
a(step("J", "Распорки 67 мм на пластину F4-04", R(r"^Tie spacer 67 R"), view="iso_fr", big=True, key="j_r67",
       only=CORE_R + [r"^Tie spacer 67 R"], move=[MV(r"^Tie spacer 67 R", x=60)],
       screws=[S("M3x20", 3, H(IN_R, 3.2, 3.6, TIE67)), S("N3", 6)],
       do=["Гайки B — в оба гнезда каждой распорки 67 мм.", "Вкрути 3 винта A изнутри (со стороны стенки F4-16) сквозь F4-04 в распорки.",
           "Задняя нижняя распорка справа стоит на 10 мм ближе к переду и на 3 мм ниже, чем слева: так задумано, она обходит кронштейн мотора."],
       check="3 распорки стоят перпендикулярно пластине. Второй конец пока свободен: боковина сядет на него в модуле P. Пустое отверстие в середине распорки — так и задумано: у каждой стороны свой винт M3×20 и своя гайка.", text="", joint=[J("распорки 67 ×3", "F4-04", "3 винта M3×20 изнутри")]))
a(step("J", "Наклей накладку F1-01 на рампу F4-14", R(r"^Ramp plate", r"^Ramp skin"), view="iso_fr", big=True, key="j_ramp",
       only=RAMP_, move=[MV(r"^Ramp skin", z=60)], glue="ПВА D3",
       do=["Положи рампу F4-14 на стол.", "Намажь верхнюю сторону тонким слоем клея ПВА.", "Приложи тонкую накладку F1-01 ровно, как на рисунке: шипы рампы остаются открытыми.",
           "Придави книгой на 30 минут."],
       check="Накладка не отстаёт по краям.", text="", joint=[J("F1-01", "F4-14", "клей ПВА по всей площади")]))
a(step("J", "Соедини рампу с левой половиной", R(r"^Ramp plate", r"^Ramp skin"), view="iso_fr", big=True, key="j_join1",
       only=CORE_L + RAMP_, move=[MV(r"^Ramp plate|^Ramp skin", x=110)], box=[], units=[("j_l2", "Левая половина"), ("j_ramp", "Рампа")],
       do=["Поставь левую половину на стол.", "Два шипа на левом краю рампы совмести с двумя наклонными пазами пластины F4-03.",
           "Вдвигай рампу, пока шипы не выйдут с другой стороны пластины.", "Стенка F4-15 должна лечь нижним краем на рампу."],
       check="Оба шипа видны снаружи пластины, щели нет.", text="", joint=[J("F4-14", "F4-03", "2 шипа в 2 паза"), J("F4-15", "F4-14", "стенка опирается на рампу")],
       zoom=[Z("Снаружи: 2 шипа в пазах", [(-111, -98, -11), (-111, -24, 41)], r=75, view="left", only=CORE_L + RAMP_)]))
a(step("J", "Согни и вклей F1-02 и F1-03", BENDS, view="iso_fr", big=True, key="j_bend",
       only=CORE_L + RAMP_ + BENDS, move=[MV(r"^Bend wall|^Inner guide", x=110)], glue="ПВА D3",
       do=["Заранее: смочи F1-02 и F1-03 тёплой водой, согни по форме, как на рисунке, и дай высохнуть.",
           "Намажь клеем левые кромки обеих деталей.", "Приклей их к стенке F4-15: F1-02 — сзади (длинная дуга), F1-03 — спереди сверху.", "Вырез F1-03 — сверху, смотрит вправо."],
       check="Шарик Ø71 проходит по изгибу рукой и не застревает.", text="", joint=[J("F1-02", "F4-15", "клей по кромке"), J("F1-03", "F4-15", "клей по кромке")]))
a(step("J", "Соедини левую и правую половины", CORE_R, view="iso_fr", big=True, key="j_join2",
       only=CORE_L + CORE_R + RAMP_ + BENDS, move=[MV("|".join(CORE_R), x=150)], box=[], glue="ПВА D3",
       units=[("j_bend", "Левая половина с рампой"), ("j_r2", "Правая половина")],
       do=["Вдвоём: один держит левую половину, второй — правую.", "Намажь клеем свободные кромки F1-02 и F1-03.",
           "Надвинь правую половину: 2 шипа рампы входят в пазы F4-04, стенка F4-16 накрывает тонкие стенки.", "Сожми руками и дай клею высохнуть 30 минут."],
       check="Рама стоит на столе без перекоса, все 4 шипа рампы видны снаружи.", text="",
       joint=[J("F4-14", "F4-04", "2 шипа в 2 паза"), J("F4-16", "F4-14", "стенка опирается на рампу"), J("F1-02/03", "F4-16", "клей по кромке")],
       zoom=[Z("Снаружи справа: 2 шипа в пазах", [(111, -98, -11), (111, -24, 41)], r=75, view="right", only=CORE_L + CORE_R + RAMP_ + BENDS)]))
a(step("J", "Воронки на рампу", FUNNEL, view="iso_fr", big=True, key="j_fun", only=CORE_L + CORE_R + RAMP_ + BENDS + FUNNEL,
       move=[MV(r"^Funnel wall", z=90)], glue="суперклей или VHB",
       do=["Приклей две стенки воронки P08 на рампу спереди.", "Широкая часть воронки смотрит вперёд."],
       check="Воронка направляет шарик в коридор.", text="", joint=[J("P08 ×2", "F4-14", "клей")]))

# ------------------------------------------------------------ K  rollers, motor, chains
for k, n in ((1, 7), (2, 6)):
    a(step("K", "Вал T%d из двух половин: %d колёс" % (k, n),
           R(r"^Hex shaft T%d " % k, r"^Gecko T%d-" % k, r"^Shaft collar REV-41-1327 T%d " % k, r"hex spacer 1\.5 mm \(T%d " % k),
           ("Вал T%d — два вала набора: левый %g мм и правый %g мм (таблица резки), заводской конец с резьбой — наружу. "
            "Левый вставь слева через подшипник, надень хомут 41-1327 вплотную к пластине и колёса 1–3. Правый — справа: хомут и остальные колёса. "
            "Концы валов сходятся внутри колеса 4: его сердечник соединяет половины. Затяни оба хомута. В наружные торцы — проставка 1.5 мм и винт M3×8.")
           % (k, shaft_info("Hex shaft T%d left (5 mm)" % k), shaft_info("Hex shaft T%d right (5 mm)" % k)),
           "Обе половины крутятся вместе, в стыке нет люфта.", view="iso_fr", only=CORE, move=[MV(r"^Hex shaft T%d |^Gecko T%d-" % (k, k), z=85)], big=True, key="k_t%d" % k,
           screws=[S("M3x8", 2)], joint=[J("Вал T%d (2 половины)" % k, "F4-03 + F4-04", "в 2 подшипника, хомуты внутри")]))
for k in (3, 4, 5, 6):
    a(step("K", "Вал T%d" % k, R(r"^Hex shaft T%d " % k, r"^Gecko T%d-" % k),
           "Вставляй вал %.0f мм (пруток 400 мм REV-41-1362) справа: подшипник, стенка коридора, колёса, вторая стенка, левый подшипник." % shaft_info("Hex shaft T%d (5 mm)" % k),
           "Колёса не трутся о стенки.", view="iso_fr", only=CORE, move=[MV(r"^Hex shaft T%d |^Gecko T%d-" % (k, k), x=190)], big=True, key="k_t%d" % k,
           joint=[J("Вал T%d" % k, "F4-03 + F4-04", "в 2 подшипника, через стенки коридора")]))
a(step("K", "Паразитный вал и шестерни 60T", R(r"^Hex shaft idler", r"^Gear 60T idler$", r"^Gear 60T T5"),
       "Вставь короткий вал 76 мм (%s) в отдельный подшипник правой пластины. Надень на него шестерню 60T. Вторую шестерню 60T надень на вал T5." % shaft_src("idler"),
       "Шестерни входят зубьями друг в друга.", view="right", only=CORE, move=[MV(r"^Hex shaft idler|^Gear 60T idler$|^Gear 60T T5", x=90)], big=True, key="k_idler",
       joint=[J("Вал 76 мм", "F4-04", "в подшипник")]))
MOTOR20 = [r"HD Hex 20:1", r"1621 bracket", r"^Hex shaft intake motor"]
a(step("K", "Мотор интейка (модуль B) на пластину F4-04", MOTOR20,
       view="iso_fr", only=CORE, move=[MV("|".join(MOTOR20), x=-120, z=-70)], big=True, key="k_motor", box=[], units=[("b_shaft", "Мотор интейка из модуля B")],
       screws=[S("M3x8", 6, H(IN_R, 3.2, 3.6, lambda x, y, z: 90 < y < 160 and 60 < z < 105))],
       do=["Заведи мотор изнутри рамы к пластине F4-04: вал проходит в большое отверстие Ø16.",
           "Совмести 6 отверстий кронштейна с отверстиями пластины.", "Вкрути 6 винтов A снаружи (справа).", "В отверстии Ø16 виден торец вала 5mm Hex: это вал мотора из модуля B, так и должно быть."],
       check="Кронштейн прижат всей плоскостью, вал выходит наружу.", text="",
       joint=[J("Мотор + 41-1621", "F4-04", "6 винтов M3×8 снаружи")],
       zoom=[Z("6 винтов кронштейна, вид справа (в центре — вал мотора)", [(113, 96, 66), (113, 96, 82), (113, 96, 98), (113, 152, 66), (113, 152, 82), (113, 152, 98)], r=40, view="right", only=CORE_R + MOTOR20)]))
a(step("K", "Звёздочки на валы", R(r"^Sprocket 10T"),
       "Надень звёздочки на правые концы валов и на вал мотора. Смотри на рисунок: на валу может быть одна или две звёздочки, на разной глубине. 4 печатные звёздочки M08 — на T1-A, T2-A, T5-C и T6-C (концы цепей), 8 звёздочек REV — на остальные места. Мотор стоит внутри рамы за пластиной F4-04 и на рисунке не виден: снаружи торчит только его вал.",
       "Все звёздочки одной цепи стоят в одной плоскости.", view="iso_fr", only=CORE, move=[MV(r"^Sprocket 10T", x=95)], big=True, key="k_spr",
       zoom=[Z("Вид справа: где какая звёздочка", [(130, -190, 33), (130, 90, 202), (150, 36, 140), (130, 124, 82)], r=60, view="right", only=CORE, mark=False)]))
a(step("K", "Цепи #25", R(r"^#25 chain"),
       "Надень 6 цепей по порядку: T1–T2, T2–T3, T3–T4, паразитный–T4, мотор–T5, T5–T6. Натяжители не нужны. Цепь набора (10 футов) режь инструментом 42-1442; замков в наборе 5 — шестую цепь склепай этим же инструментом. Мотор стоит внутри рамы за пластиной F4-04 и на рисунке скрыт: цепь «мотор–T5» надевается на звёздочку его вала.",
       "Крутишь мотор рукой — крутятся все ролики.", view="right", only=CORE, move=[MV(r"^#25 chain", x=60)], big=True, key="k_chain"))

# ------------------------------------------------------------ L  bottom of the robot
a(step("L", "Шасси на стол", R(r"^Strafer$"), "Шасси уже собрано. Проверь, где перед, и отключи батарею.",
       "Колёса крутятся, провода не торчат вверх.", view="iso_fr", big=True, only=[r"^Strafer$"], key="l_str"))
a(step("L", "Прикрепи полку батареи F4-10 к шасси", R(r"^Battery shelf"), view="iso_fr", big=True, only=BOTTOM, key="l_shelf",
       move=[MV(r"^Battery shelf", z=110)],
       screws=[S("M3x16", 8, H("Battery shelf (4 mm plywood)", 4.0, 4.6, lambda x, y, z: abs(abs(x) - 56) < 1)), S("N3", 8)],
       do=["Положи полку F4-10 на две поперечины шасси.", "Совмести отверстия полки с отверстиями швеллера.",
           "Вставь 8 винтов A (M3×16) сверху в боковые отверстия. Отверстия сделаны под M4 — держи винт по центру.", "Снизу накрути гайки B и затяни."],
       check="Полка не двигается.", text="", joint=[J("F4-10", "Шасси Strafer", "8 винтов M3×16 + гайки")],
       zoom=[Z("Вид сверху: куда вкручивать 8 винтов", [(56, -8, 28), (56, 176, 28), (-56, -8, 28), (-56, 176, 28)], r=45, view="top", only=BOTTOM)]))
a(step("L", "Батарея в люльку", R(r"^Battery cradle", r"Battery REV-31-1302"), view="iso_fr", big=True, only=BOTTOM, key="l_batt",
       move=[MV(r"^Battery cradle", z=60), MV(r"Battery REV-31-1302", z=140)], glue="суперклей или VHB",
       do=["Приклей 5 сегментов люльки P07 на полку.", "Положи батарею в люльку, провод назад.", "Стяни батарею двумя ремнями из липучки набора (REV-41-1373) через окна полки."],
       check="Батарея не сдвигается, если потрясти.", text="", joint=[J("P07 ×5", "F4-10", "клей"), J("Батарея", "F4-10", "2 ремня Velcro")]))
a(step("L", "Поставь сердце интейка на шасси", CORE, view="iso_fr", big=True, only=BOTTOM + CORE, key="l_core", box=[],
       move=[MV("|".join(CORE), z=190)], units=[("k_chain", "Сердце интейка (модули J и K)"), ("l_batt", "Шасси с батареей")],
       do=["Положи на задние поперечины по кусочку картона толщиной 3 мм под каждую внутреннюю пластину.",
           "Вдвоём опустите сердце интейка сверху между боковыми швеллерами: интейк — вперёд.",
           "Не прижимай провода и батарею.", "Один человек придерживает раму, пока не встанут боковины (до модуля P).", "Мотор интейка уже стоит внутри рамы за правой пластиной F4-04: на рисунках сбоку его не видно, он на месте."],
       check="Рама стоит прямо, ничего не давит на батарею.", text="",
       joint=[J("F4-03 + F4-04", "боковины F4-01/02", "пока без винтов: закрепятся распорками в модулях N и P")]))

# ------------------------------------------------------------ M  turret deck: prepare on the bench, then put on the core
a(step("M", "Подшипник снизу деки F4-05 и мотор турели",
       R(r"^Turret deck", r"^Bearing turret pinion", r"^REV-41-1300", r"^Hex shaft turret pinion", r"pinion shaft bottom", r"^Core Hex face spacer"),
       view="iso_fr", big=True, only=DECK_G, key="m_motor", units=[("g_shaft", "Core Hex с валом (модуль G)")],
       box=[r"^Turret deck", r"^Core Hex face spacer"],
       move=[MV(r"^REV-41-1300|^Hex shaft turret pinion|pinion shaft bottom", z=-110), MV(r"^Core Hex face spacer", z=-60), MV(r"^Bearing turret pinion", z=-35)],
       screws=[S("M3x11", 6, H("Turret deck (4 mm plywood)", 3.2, 3.6, lambda x, y, z: math.hypot(x, y + 102.25) < 10))],
       do=["Вдави подшипник в отверстие деки СНИЗУ: бортик остаётся под декой.", "Положи проставку T14 на торец мотора: бортик подшипника войдёт в её отверстие.",
           "Приставь мотор с проставкой под деку, вал вверх через подшипник.", "Вкрути 6 винтов A сверху: M3×16 из набора, укороченные до 11 мм."],
       check="Головки прижаты к деке, мотор не качается.", text="", joint=[J("Core Hex + T14", "F4-05", "6 винтов M3×11 сверху"), J("подшипник", "F4-05", "снизу, бортиком вниз")],
       zoom=[Z("Вид сверху: 6 винтов", [(8, -102, 215), (-8, -102, 215), (4, -95, 215), (-4, -109, 215)], r=28, view="top", only=[r"^Turret deck", r"^REV-41-1300", r"^Core Hex face"], mark=False)]))
a(step("M", "Шестерня турели", R(r"hex spacer .* \(pinion\)", r"^Turret pinion m2", r"pinion shaft top"),
       view="iso_fr", big=True, only=DECK_G, key="m_pin", screws=[S("M3x8", 1)],
       move=[MV(r"hex spacer .* \(pinion\)", z=50), MV(r"^Turret pinion m2", z=90), MV(r"pinion shaft top", z=125)],
       focus=[r"^Turret pinion m2", r"^Core Hex face spacer", r"^REV-41-1300", r"pinion shaft top"],
       do=["Надень на вал проставки 3 мм и 1.5 мм из набора (REV-41-1324, 41-1325): они лягут на подшипник.", "Надень шестерню T04.",
           "Сверху проставка 1.5 мм как шайба и винт M3×8 в торец вала.", "Проверь: головки 6 винтов мотора не касаются шестерни."],
       check="Шестерня крутится вместе с валом и не прыгает.", text="", joint=[J("T04", "вал Core Hex", "винт M3×8 в торец")]))
a(step("M", "Затвор под деку", R(r"^Gate ", r"REV-41-3334 servo \(Kicker", r"^Servo arm 41-1820 \(Gate"), view="iso_fr_below", big=True, only=DECK_G, key="m_gate",
       box=[], units=[("d_blade", "Затвор (модуль D)")], move=[MV(r"^Gate |REV-41-3334 servo \(Kicker|^Servo arm 41-1820 \(Gate", z=-110)],
       focus=[r"^Turret deck", r"^Gate ", r"REV-41-3334 servo \(Kicker"],
       do=["Переверни деку (или держи над краем стола).", "Подведи модуль D под деку: фланец с двумя отверстиями прижимается к деке справа.",
           "Закрепи кусочком скотча — болты поставишь на следующем шаге."],
       check="Два отверстия фланца видны сквозь два отверстия деки.", text="", joint=[J("T15", "F4-05", "временно скотч, дальше 2 винта кольца")]))
a(step("M", "Кольцо турели на деку", R(r"^Turret ring"), view="iso_fr", big=True, only=DECK_G, key="m_ring",
       box=[], units=[("c_ring", "Кольцо турели (модуль C)")], move=[MV(r"^Turret ring", z=110)],
       screws=[S("M3x20", 8, H("Turret ring stator upper (PETG)", 3.2, 3.6, lambda x, y, z: z > ZD_ + 6)), S("N3", 8)],
       do=["Вынь 2 временных винта. Поставь кольцо на деку: зубья ротора — в зацепление с шестернёй.", "Вставь 8 винтов A (M3×20) сверху через обойму и деку. Два правых проходят ещё и через фланец затвора — сними скотч.",
           "Снизу накрути 8 гаек B, пока не затягивай.", "Проложи полоску бумаги между шестернёй и венцом, прижми кольцо к шестерне и затяни все гайки. Вынь бумагу."],
       check="Ротор крутится рукой плавно, шестерня не заедает ни в одном положении.", text="",
       joint=[J("T01A + T03 + T01B", "F4-05", "8 винтов M3×20 + гайки снизу"), J("T15", "F4-05", "2 из этих винтов")],
       zoom=[Z("Вид сверху: 8 болтов", [(34, 121, 232), (-34, -41, 232), (81, 74, 232), (-81, 6, 232)], r=40, view="top", only=DECK_G, mark=False)]))
a(step("M", "Втулка, упорные стойки и лоток", R(r"^Throat sleeve", r"^Turret stop post", r"^Cable tray"), view="iso_fr", big=True, only=DECK_G, key="m_tray",
       move=[MV(r"^Throat sleeve", z=80), MV(r"^Turret stop post", z=100), MV(r"^Cable tray", z=60)],
       screws=[S("M3x20", 2, H("Turret deck (4 mm plywood)", 3.2, 3.6, lambda x, y, z: abs(math.hypot(x, y - 40) - 125) < 1)),
               S("M3x16", 9, H("Turret deck (4 mm plywood)", 3.2, 3.6, lambda x, y, z: abs(math.hypot(x, y - 40) - 147.5) < 1)), S("N3", 9)],
       do=["Приклей втулку P09 внутри кольца спереди.", "2 упорные стойки: винты A (M3×20) снизу вверх сквозь деку в стойку.",
           "3 дуги лотка: винты B (M3×16) через лоток и деку, гайки C снизу.", "Всё это делай на столе: на роботе снизу уже не подлезть."],
       check="Стойки и лоток не шатаются.", text="", joint=[J("T06 ×2", "F4-05", "M3×20 снизу"), J("P01", "F4-05", "9 × M3×16 + гайки")]))
a(step("M", "Надень деку на сердце интейка", DECK_G, view="iso_fr", big=True, only=BOTTOM + CORE + DECK_G, key="m_join", box=[],
       move=[MV("|".join(DECK_G), z=150)], units=[("m_tray", "Дека в сборе"), ("l_core", "Шасси с сердцем интейка")],
       do=["Вдвоём возьмите деку: шестерня спереди.", "Опускай строго сверху: 6 шипов внутренних пластин (по 3 слева и справа) входят в 6 пазов деки.",
           "Лопатка затвора должна войти в открытый сверху вырез стенки F4-16 — смотри, чтобы она не упёрлась.", "Прижми деку до конца."],
       check="Дека лежит ровно, все 6 шипов видны сверху.", text="",
       joint=[J("F4-03", "F4-05", "3 шипа в 3 паза"), J("F4-04", "F4-05", "3 шипа в 3 паза")],
       zoom=[Z("Вид сверху: 6 шипов в пазах", [(-111, -105, 215), (-111, 20, 215), (-111, 120, 215), (111, -105, 215), (111, 20, 215), (111, 120, 215)], r=35, view="top", only=BOTTOM + CORE + [r"^Turret deck"]),
             Z("Крупно: шип в пазу", [(111, 20, 213)], r=35, view="iso_fr", only=[r"^Turret deck", r"^Inner plate R"])]))

# ------------------------------------------------------------ N  left side plate: prepare, then attach
a(step("N", "Левый рычаг F4-11 на качалку серво", R(r"^Garden arm L"), view="iso_fl", big=True, only=ARM_L, key="n_arm",
       units=[("e_horn", "Серво Garden (модуль E)")], move=[MV(r"^Garden arm L", x=-70)],
       pre=[r"^Garden servo bracket", r"REV-41-3334 servo \(Garden", r"^Servo horn \(Garden"],
       screws=[S("M3x8", 4, H("Garden arm L (4 mm plywood)", 3.2, 3.6, lambda x, y, z: z < 70))],
       do=["Приложи рычаг F4-11 к качалке: рычаг смотрит вверх (положение «сложено»).", "Вкрути 4 винта A в качалку.", "Сделай это сейчас: на роботе не подлезть."],
       check="Рычаг не качается на качалке.", text="", joint=[J("F4-11", "качалка серво", "4 винта M3×8")]))
a(step("N", "Узел Garden на боковину F4-01", R(r"^Outer side plate L"), view="iso_fr", big=True, only=[r"^Outer side plate L"] + ARM_L, key="n_garden",
       units=[("n_arm", "Серво с рычагом")], box=[r"^Outer side plate L"],
       move=[MV(r"^Outer side plate L", x=-120)],
       screws=[S("M3x16", 2, H(PL_L, 3.2, 3.6, lambda x, y, z: abs(y + 157) < 1))],
       do=["Просверли в торце ножки кронштейна 2 отверстия Ø2.6 (если не напечатались).", "Приставь узел к боковине F4-01 с внутренней стороны, спереди.",
           "Вкрути 2 винта A снаружи боковины в ножку кронштейна."],
       check="Кронштейн прижат, рычаг стоит вертикально.", text="", joint=[J("M01", "F4-01", "2 винта M3×16 снаружи")],
       zoom=[Z("Снаружи: 2 винта", [(-184, -157, 68), (-184, -157, 83)], r=35, view="left", only=[r"^Outer side plate L"] + ARM_L)]))
a(step("N", "Кабель-канал на боковину F4-01", R(r"^Cable raceway L"), view="iso_fr", big=True, only=LEFT[:2] + ARM_L, key="n_race",
       move=[MV(r"^Cable raceway L", x=80)],
       screws=[S("M3x16", 3, H(PL_L, 3.2, 3.6, lambda x, y, z: abs(z - 196) < 1)), S("N3", 3)],
       do=["Приставь канал P02 дном к внутренней стороне боковины, вверху.", "Вставь 3 винта A снаружи.", "Внутри канала накрути гайки B."],
       check="Канал открыт внутрь робота.", text="", joint=[J("P02", "F4-01", "3 винта M3×16 + гайки")]))
a(step("N", "Рамка таблички на боковину F4-01", R(r"^ROBOT SIGN holder \w+ L"), view="iso_fl", big=True, only=LEFT, key="n_sign",
       box=[], units=[("i_L", "Левая рамка (модуль I)")], move=[MV(r"^ROBOT SIGN holder \w+ L", x=-90)],
       screws=[S("M3x16", 4, H(PL_L, 3.2, 3.6, SIGNH)), S("N3", 4)],
       do=["Приложи рамку к боковине снаружи, открытым краем вверх.", "Вставь 4 винта A через рамку и боковину.", "Изнутри накрути гайки B. Табличку вставишь в конце."],
       check="Рамка не качается, щель для таблички открыта сверху.", text="", joint=[J("P03", "F4-01", "4 винта M3×16 + гайки")]))
SP67L = [r"^Tie spacer 67 L"]
a(step("N", "Поставь левую боковину на робота", LEFT, view="iso_fl", big=True, only=BOTTOM + CORE + DECK_G + LEFT + SP67L, key="n_join",
       box=[], units=[("n_sign", "Левая боковина в сборе"), ("m_join", "Робот с декой")],
       move=[MV("|".join(LEFT), x=-140)],
       do=["Распорки 67 мм уже прикручены к внутренней пластине (модуль J): боковина садится на их торцы.",
           "Двигай боковину сбоку, строго горизонтально.", "3 боковых шипа деки входят в 3 верхних паза боковины.",
           "Прижми боковину к швеллеру шасси. Пока придерживай — винты на следующих двух шагах."],
       check="Все 3 шипа деки видны снаружи боковины.", text="",
       joint=[J("F4-05", "F4-01", "3 шипа деки в 3 паза"), J("F4-01", "Шасси Strafer", "прижать к швеллеру"), J("распорки 67", "F4-01", "торцы против 3 отверстий")],
       zoom=[Z("Слева: 3 шипа деки в пазах", [(-184, -105, 213), (-184, 20, 213), (-184, 150, 213)], r=40, view="left", only=BOTTOM + CORE + DECK_G + LEFT)]))
a(step("N", "Прикрути левую боковину к шасси", [], view="left", big=True, only=BOTTOM + CORE + DECK_G + LEFT + SP67L, key="n_m4",
       hl=[r"^Outer side plate L"], screws=[S("M3x16", 8, H(PL_L, 4.0, 4.6)), S("N3", 8)],
       do=["Найди 8 отверстий в трёх «ножках» боковины.", "Вставь 8 винтов A (M3×16) снаружи в швеллер. Отверстия под M4 — держи винт по центру.", "Внутри швеллера накрути гайки B.",
           "Сначала закрути все 8 неплотно, потом затяни по очереди."],
       check="Боковина прижата к швеллеру без щели.", text="", joint=[J("F4-01", "Шасси Strafer", "8 винтов M3×16 + гайки")]))
a(step("N", "Стяни левую боковину с внутренней пластиной", [], view="left", big=True, only=BOTTOM + CORE + DECK_G + LEFT + SP67L, key="n_tie",
       hl=[r"^Outer side plate L"], screws=[S("M3x20", 3, H(PL_L, 3.2, 3.6, TIE67))],
       do=["Вкрути 3 винта A (M3×20) снаружи боковины в распорки 67 мм: гайки уже сидят в гнёздах.",
           "Затяни до касания и ещё четверть оборота: не раздави распорку."],
       check="Валы T5 и T6 крутятся свободно, пластины параллельны.", text="", joint=[J("F4-01", "распорки 67 на F4-03", "3 винта M3×20 снаружи")],
       zoom=[Z("Бутерброд: боковина → распорка → пластина", [(-182, -60, 165), (-146, -60, 165), (-111, -60, 165)], r=55, view="front", only=[r"^Outer side plate L", r"^Tie spacer 67 L", r"^Inner plate L"])]))

# ------------------------------------------------------------ O  rear frame with the hubs
a(step("O", "8 клипс на заднюю раму F4-09", R(r"^Rear electronics panel", r"^Hub corner clip"), view="iso_fr", big=True, only=REAR, key="o_clip",
       move=[MV(r"^Hub corner clip", y=-90)], screws=[S("M3x16", 8, H("Rear electronics panel (4 mm plywood)", 3.2, 3.6))],
       do=["Положи раму F4-09 внутренней стороной к себе.", "Приставь 8 клипс M06 по углам двух прямоугольников.", "Вкрути по винту A с задней стороны рамы."],
       check="Клипсы образуют два прямоугольника под хабы.", text="", joint=[J("M06 ×8", "F4-09", "8 винтов M3×16 сзади")]))
a(step("O", "Два хаба в клипсы", R(r"Control Hub", r"Expansion Hub"), view="iso_fr", big=True, only=REAR, key="o_hub",
       move=[MV(r"Control Hub|Expansion Hub", y=-100)],
       do=["Control Hub — в правые клипсы, если смотреть сзади робота. Expansion Hub — в левые.", "Логотипы смотрят назад (к раме).",
           "Сначала нижние углы в клипсы, потом прижми верх.", "Сделай это сейчас: после установки рамы хабы в окно не пролезут."],
       check="Хабы держатся, если раму наклонить.", text="", joint=[J("Хабы", "M06 на F4-09", "защёлкнуть")]))
a(step("O", "Вставь заднюю раму в левую боковину", REAR, view="iso_rr", big=True, only=BOTTOM + CORE + DECK_G + LEFT + SP67L + REAR, key="o_join", box=[],
       move=[MV("|".join(REAR), x=150)], units=[("o_hub", "Задняя рама с хабами"), ("n_tie", "Робот с левой боковиной")],
       do=["Держи раму хабами внутрь робота.", "Заводи справа налево: 2 шипа левого края рамы входят в 2 паза боковины F4-01.", "Держи правый край рукой до модуля P."],
       check="Оба шипа видны снаружи левой боковины.", text="", joint=[J("F4-09", "F4-01", "2 шипа в 2 паза")],
       zoom=[Z("Слева: 2 шипа рамы в пазах", [(-184, 212, 95), (-184, 212, 150)], r=50, view="left", only=BOTTOM + LEFT + REAR)]))

# ------------------------------------------------------------ P  right side plate: prepare, then close the robot
a(step("P", "3 подшипника в боковину F4-02", R(r"^Outer side plate R", r"^Bearing T5 outer", r"^Bearing T6 outer", r"^Bearing idler outer"), view="iso_fl", big=True, only=RIGHT, key="p_bear",
       move=[MV(r"^Bearing T5 outer|^Bearing T6 outer|^Bearing idler outer", x=-60)],
       do=["Возьми правую боковину F4-02.", "Вдави 3 подшипника в 3 отверстия Ø9 с внутренней стороны.", "Бортик подшипника — внутри робота."],
       check="Все 3 сидят заподлицо.", text="", joint=[J("41-1326 ×3", "F4-02", "вдавить")]))
a(step("P", "Выключатель с карманом на боковину F4-02", R(r"^Switch pocket", r"REV-31-1387"), view="iso_fl", big=True, only=RIGHT[:7], key="p_sw",
       box=[], units=[("h_sw", "Выключатель в кармане (модуль H)")], move=[MV(r"^Switch pocket|REV-31-1387", x=-100)],
       screws=[S("M3x16", 4, H(PL_R, 3.2, 3.6, SWH))],
       do=["Приставь карман изнутри к прямоугольному окну боковины.", "Вкрути 4 винта A снаружи.",
           "Нижний передний винт потом окажется под рамкой таблички: его головка войдёт в углубление рамки. Это нормально."],
       check="Клавиша не выступает за боковину, все 4 головки прижаты к фанере.", text="", joint=[J("M05", "F4-02", "4 винта M3×16 снаружи")],
       zoom=[Z("Снаружи: 4 винта выключателя", [(184, 114, 129), (184, 166, 129), (184, 114, 171), (184, 166, 171)], r=45, view="right", only=RIGHT[:7])]))
a(step("P", "Кабель-канал на боковину F4-02", R(r"^Cable raceway R"), view="iso_fl", big=True, only=RIGHT[:7], key="p_race",
       move=[MV(r"^Cable raceway R", x=-80)],
       screws=[S("M3x16", 2, H(PL_R, 3.2, 3.6, lambda x, y, z: abs(z - 186) < 1)), S("N3", 2)],
       do=["Приставь канал P02 дном к внутренней стороне боковины.", "Вставь 2 винта A снаружи, внутри канала накрути гайки B."],
       check="Канал открыт внутрь робота.", text="", joint=[J("P02", "F4-02", "2 винта M3×16 + гайки")]))
a(step("P", "Правый кронштейн и рычаг Garden F4-12", R(r"^Garden pivot", r"^Garden arm R"), view="iso_fl", big=True, only=RIGHT[:9] + [r"^Garden pivot", r"^Garden arm R"], key="p_arm",
       move=[MV(r"^Garden pivot bracket", x=-60), MV(r"^Garden arm R", x=-110), MV(r"^Garden pivot pin", x=-160)],
       screws=[S("M3x8", 2, H(PL_R, 3.2, 3.6, lambda x, y, z: abs(y + 172) < 1)), S("M3x35", 1, H(PL_R, 5.0, 5.4)), S("N3", 1)],
       do=["Приставь кронштейн M07 к боковине изнутри, вкрути 2 винта A снаружи.", "Отрежь 16 мм хирургической трубки из набора (REV-41-1163), надень на винт B (M3×35): трубка заполняет отверстие Ø5.2 вместо болта M5.",
           "Пропусти винт B с трубкой через рычаг F4-12, кронштейн и боковину. Накрути гайку C снаружи. Не перетягивай: рычаг должен качаться.", "Лишний конец винта отпили, оставь 2 мм за гайкой."],
       check="Правый рычаг свободно качается.", text="", joint=[J("M07", "F4-02", "2 винта M3×8"), J("F4-12", "F4-02", "винт M3×35 в трубке — ось")],
       zoom=[Z("Снаружи: винты и ось", [(184, -172, 82), (184, -172, 108), (184, -202, 60)], r=40, view="right", only=[r"^Outer side plate R", r"^Garden pivot", r"^Garden arm R"])]))
a(step("P", "Рамка таблички на боковину F4-02", R(r"^ROBOT SIGN holder \w+ R"), view="iso_fr", big=True, only=RIGHT, key="p_sign",
       box=[], units=[("i_R", "Правая рамка (модуль I)")], move=[MV(r"^ROBOT SIGN holder \w+ R", x=90)],
       screws=[S("M3x16", 4, H(PL_R, 3.2, 3.6, SIGNH)), S("N3", 4)],
       do=["Приложи рамку к боковине снаружи, щелью вверх.", "Головка нижнего переднего винта выключателя должна попасть в круглое углубление рамки.", "Вставь 4 винта A, изнутри накрути гайки B."],
       check="Рамка лежит на боковине всей плоскостью.", text="", joint=[J("P03", "F4-02", "4 винта M3×16 + гайки")]))
SP67R = [r"^Tie spacer 67 R"]
ALL_L = BOTTOM + CORE + DECK_G + LEFT + SP67L + REAR
a(step("P", "Закрой робота правой боковиной", RIGHT, view="iso_fr", big=True, only=ALL_L + RIGHT + SP67R, key="p_join",
       box=[], units=[("p_sign", "Правая боковина в сборе"), ("o_join", "Робот с задней рамой")],
       move=[MV("|".join(RIGHT), x=150)],
       do=["Работайте вдвоём или втроём.", "Распорки 67 мм уже стоят на правой внутренней пластине (модуль J).",
           "Поверни концы валов так, чтобы грани шестигранника совпали с подшипниками.",
           "Двигай боковину строго горизонтально: сначала 3 вала входят в подшипники, потом 3 шипа деки и 2 шипа рамы входят в пазы.",
           "Прижми боковину к швеллеру."],
       check="5 шипов видны снаружи, 3 вала вошли в подшипники.", text="",
       joint=[J("F4-05", "F4-02", "3 шипа деки"), J("F4-09", "F4-02", "2 шипа рамы"), J("валы T5, T6, паразитный", "F4-02", "в подшипники")],
       zoom=[Z("Справа: шипы деки и рамы", [(184, -105, 213), (184, 20, 213), (184, 150, 213), (184, 212, 95), (184, 212, 150)], r=40, view="right", only=ALL_L + RIGHT),
             Z("Валы в 3 подшипниках", [(182, 79, 127), (182, 90, 202), (182, 36, 140)], r=35, view="right", only=ALL_L + RIGHT)]))
EVERY = ALL_L + RIGHT + SP67R
a(step("P", "Прикрути правую боковину к шасси", [], view="right", big=True, only=EVERY, key="p_m4",
       hl=[r"^Outer side plate R"], screws=[S("M3x16", 8, H(PL_R, 4.0, 4.6)), S("N3", 8)],
       do=["Вставь 8 винтов A (M3×16) снаружи в «ножки» боковины, держи винт по центру отверстия M4.", "Внутри швеллера накрути гайки B.", "Сначала все неплотно, потом затяни."],
       check="Боковина прижата к швеллеру без щели.", text="", joint=[J("F4-02", "Шасси Strafer", "8 винтов M3×16 + гайки")]))
a(step("P", "Стяни правую боковину с внутренней пластиной", [], view="right", big=True, only=EVERY, key="p_tie",
       hl=[r"^Outer side plate R"], screws=[S("M3x20", 3, H(PL_R, 3.2, 3.6, TIE67))],
       do=["Вкрути 3 винта A (M3×20) снаружи боковины в распорки 67 мм (гайки в гнёздах).", "Затяни и проверь все валы."],
       check="Интейк крутится от мотора рукой свободно.", text="", joint=[J("F4-02", "распорки 67 на F4-04", "3 винта M3×20 снаружи")],
       zoom=[Z("Бутерброд справа", [(182, -60, 165), (146, -60, 165), (111, -60, 165)], r=55, view="front", only=[r"^Outer side plate R", r"^Tie spacer 67 R", r"^Inner plate R"])]))

# ------------------------------------------------------------ Q  garden bar and finishing
a(step("Q", "Перекладина F4-13 между рычагами", R(r"^Garden sweeper bar", r"^Garden bar corner"), view="iso_fr", big=True, only=EVERY + [r"^Garden sweeper", r"^Garden bar"], key="q_bar",
       move=[MV(r"^Garden sweeper bar|^Garden bar corner", y=-110)],
       screws=[S("M3x16", 4, H("Garden arm L (4 mm plywood)", 3.2, 3.6, lambda x, y, z: z > 160) + H("Garden arm R (4 mm plywood)", 3.2, 3.6, lambda x, y, z: z > 160))],
       do=["Вставь перекладину F4-13 с двумя уголками M03 между концами рычагов.", "Опусти Garden вперёд-вниз: отверстия выйдут за боковины и отвёртка пролезет.",
           "Вкрути по 2 винта A снаружи каждого рычага. Туго идёт — просверли Ø2.5.", "Рычаги должны быть под одним углом."],
       check="Подними и опусти Garden рукой: ничего не трёт.", text="", joint=[J("F4-13", "F4-11 + F4-12", "по 2 винта M3×16 + уголки M03")],
       zoom=[Z("Слева: 2 винта в конце рычага", [(-172, -202, 175), (-172, -202, 189)], r=40, view="left", only=[r"^Garden"])]))
a(step("Q", "Клин совка", R(r"^Garden scoop lip"), view="iso_fr", big=True, only=EVERY + [r"^Garden"], key="q_lip",
       move=[MV(r"^Garden scoop lip", y=-120, z=-30)], glue="эпоксидка",
       do=["Приклей две половины клина M02 к перекладине с той стороны, что смотрит в робота: пологий склон — к концам рычагов.", "На рисунке ещё старая плоская кромка: клин клей на то же место.", "Дай эпоксидке схватиться (смотри упаковку)."],
       check="Клин ровный, половины сходятся посередине.", text="", joint=[J("M02 ×2", "F4-13", "эпоксидка")]))
ROBOT_B = EVERY + [r"^Garden"]
a(step("Q", "Таблички и надпись выключателя", R(r"^ROBOT SIGN [LR] \(red", r"^ROBOT SIGN [LR] digits", r"^MAIN POWER SWITCH"), view="iso_fr", big=True, only=ROBOT_B + [r"^ROBOT SIGN", r"^MAIN POWER"], key="q_sign",
       move=[MV(r"^ROBOT SIGN [LR]", z=130), MV(r"^MAIN POWER SWITCH", x=90)],
       do=["Вставь обе таблички в рамки сверху стороной цвета вашего альянса наружу: обе одного цвета.", "Рядом с выключателем приклей надпись «MAIN POWER SWITCH»."],
       check="Номер 38924 виден с двух сторон.", text="", joint=[J("P04", "рамки P03", "вставить сверху"), J("P06", "F4-02", "наклеить")]))
a(step("Q", "Провода питания", [], view="iso_rr", big=True, only=ROBOT_B + [r"^ROBOT SIGN", r"^MAIN POWER"], key="q_wire",
       hl=[r"REV-31-1387", r"Control Hub", r"Battery REV-31-1302"],
       do=["Проверь: выключатель в положении OFF.", "Батарея → кабель выключателя → Control Hub (порт питания).", "Control Hub → Expansion Hub: перемычка питания и сигнальный кабель из набора REV.",
           "Провода уложи в кабель-каналы и закрепи стяжками вдали от цепей и колёс.", "Моторы и серво подключи по странице «Порты» в конце."],
       check="Наставник проверил проводку до первого включения.", text=""))

# ------------------------------------------------------------ R  shooter carriage (bench)
CHEEK_L = [r"^Shooter cheek L", r"^Bearing (flywheel|motor|feeder|hood pivot) cheek L", r"^Hood servo bracket"]
CHEEK_R = [r"^Shooter cheek R", r"^Bearing (flywheel|motor|feeder|hood pivot|idler) cheek R"]
CARR = [r"^Shooter cheek", r"^Bearing .* (cheek|gearbox)", r"^Hex shaft (flywheel|feeder|turret idler|motor)", r"^Hex stub", r"REV-41-1267", r"^Gecko feeder",
        r"M3 standoff", r"^Back wall", r"^Front guide", r"^Gear 60T (flywheel|feeder|idler \()", r"^Gear 90T", r"^Gearbox", r"HD Hex 3:1",
        r"^Adjustable hood", r"^Hood liner", r"^Hood servo bracket", r"REV-41-3334 servo \(Hood", r"^Servo horn \(Hood"]
a(step("R", "Левая щека F4-07: подшипники и кронштейн серво", CHEEK_L, view="iso_fl", big=True, only=CARR, key="r_l",
       move=[MV(r"^Bearing (flywheel|motor|feeder|hood pivot) cheek L", x=45), MV(r"^Hood servo bracket", x=-60)],
       screws=[S("M3x16", 2, H("Shooter cheek L (4 mm plywood)", 3.2, 3.6, lambda x, y, z: abs(y - (40 - 73.5)) < 1.5)), S("N3", 2)],
       do=["Вдави 4 подшипника в щеку F4-07, бортики внутрь шутера.", "Приставь кронштейн T11 снаружи щеки.", "Вставь 2 винта A изнутри, накрути гайки B на фланце кронштейна."],
       check="Кронштейн стоит ровно, подшипники заподлицо.", text="", joint=[J("T11", "F4-07", "2 винта M3×16 + гайки")]))
a(step("R", "Правая щека F4-08: подшипники", CHEEK_R, view="iso_fl", big=True, only=CHEEK_R, key="r_r",
       move=[MV(r"^Bearing (flywheel|motor|feeder|hood pivot|idler) cheek R", x=-55)],
       do=["Вдави 5 подшипников в щеку F4-08, бортики внутрь шутера."], check="Все 5 сидят заподлицо.", text="", joint=[J("41-1326 ×5", "F4-08", "вдавить")]))
a(step("R", "Валы маховика и подачи в левую щеку", R(r"^Hex shaft flywheel", r"^Hex shaft feeder", r"REV-41-1267", r"^Gecko feeder"), view="iso_fr", big=True, only=CHEEK_L + [r"^Hex shaft flywheel", r"^Hex shaft feeder", r"REV-41-1267", r"^Gecko feeder"], key="r_shaft",
       move=[MV(r"^Hex shaft flywheel|^Hex shaft feeder|REV-41-1267|^Gecko feeder", x=130)],
       do=["Вставь в подшипники левой щеки 2 вала.", "На вал 124 мм (пруток 135 мм REV-41-1349) надень 2 маховика.", "На вал 107 мм (пруток 135 мм REV-41-1349) надень 2 колеса Gecko."],
       check="Маховики стоят по центру будущего шутера.", text="", joint=[J("2 вала", "F4-07", "в подшипники")]))
a(step("R", "Соедини щеки F4-07 и F4-08", CHEEK_R + [r"M3 standoff"], view="iso_fr", big=True, only=CHEEK_L + CHEEK_R + [r"^Hex shaft flywheel", r"^Hex shaft feeder", r"REV-41-1267", r"^Gecko feeder", r"M3 standoff"], key="r_join",
       box=[r"M3 standoff"], units=[("r_shaft", "Левая щека с валами"), ("r_r", "Правая щека")],
       move=[MV("|".join(CHEEK_R), x=130), MV(r"M3 standoff", x=60)],
       screws=[S("M3x8", 4, [q for pl in ("L", "R") for q in H("Shooter cheek %s (4 mm plywood)" % pl, 3.2, 3.6, lambda x, y, z: (abs(y - 168) < 1 and abs(z - 249.06) < 1.5) or (abs(y + 36) < 1 and abs(z - 245.06) < 1.5))])],
       do=["Прикрути 2 пары стоек к левой щеке винтами A.", "Надень правую щеку: валы входят в подшипники.", "Прикрути стойки к правой щеке ещё двумя винтами A."],
       check="Щеки параллельны, оба вала крутятся пальцем.", text="", joint=[J("F4-07", "F4-08", "2 пары стоек + 4 винта M3×8")]))
a(step("R", "Задняя стенка и направляющая", R(r"^Back wall", r"^Front guide"), view="iso_fr", big=True, only=CARR, key="r_wall",
       move=[MV(r"^Back wall|^Front guide", z=120)], glue="эпоксидка",
       screws=[S("M3x8", 4, [q for pl in ("L", "R") for q in H("Shooter cheek %s (4 mm plywood)" % pl, 3.2, 3.6, lambda x, y, z: abs(y - 2.5) < 1)])],
       do=["Вставь заднюю стенку T12 между щеками и прикрути 4 винтами A.", "Направляющую T13 вклей эпоксидкой на её место.", "Сделай это до шестерён: потом они закроют винты."],
       check="Стенки не касаются колёс.", text="", joint=[J("T12", "F4-07 + F4-08", "4 винта M3×8"), J("T13", "F4-07 + F4-08", "эпоксидка")]))
a(step("R", "Шестерни 60T на щеки", R(r"^Gear 60T flywheel", r"^Gear 60T feeder", r"^Gear 60T idler \(", r"^Hex shaft turret idler"),
       "Надень шестерни 60T на концы валов снаружи щёк. Справа поставь промежуточную шестерню на короткий вал.",
       "Шестерни крутятся без заеданий.", view="iso_fr", only=CARR, big=True, key="r_gear",
       move=[MV(r"^Gear 60T flywheel R|^Gear 60T feeder|^Gear 60T idler \(|^Hex shaft turret idler", x=70), MV(r"^Gear 60T flywheel L", x=-70)]))
MOT = [r"^Gearbox bracket", r"HD Hex 3:1", r"^Gear 90T", r"^Hex shaft motor", r"^Gearbox spacer column", r"^Bearing idler gearbox"]
a(step("R", "Два мотора шутера (модуль A)", MOT, view="iso_fr", big=True, only=CARR, key="r_mot",
       box=[r"^Gearbox spacer column", r"^Bearing idler gearbox"], units=[("a_R", "Правый мотор (модуль A)"), ("a_L", "Левый мотор (модуль A)")],
       move=[MV(r"^Gearbox bracket R|HD Hex 3:1 shooter R|^Gear 90T motor R|^Hex shaft motor R|^Bearing idler gearbox", x=110),
             MV(r"^Gearbox bracket L|HD Hex 3:1 shooter L|^Gear 90T motor L|^Hex shaft motor L", x=-110),
             MV(r"^Gearbox spacer column", z=90)],
       screws=[S("M3x35", 4, H("Gearbox bracket R (PETG)", 3.2, 3.6, lambda x, y, z: math.hypot(y - 66.69, z - 312.87) < 3 or math.hypot(y - 106.69, z - 250.87) < 3)), S("N3", 4)],
       do=["Вдави подшипник в правый кронштейн.", "Поставь по 2 колонны T09 на каждую щеку напротив отверстий.",
           "Приставь модуль A: вал мотора входит в подшипник щеки.", "Стяни длинными винтами A с гайками B."],
       check="Шестерни 90T и 60T в зацеплении, без заклинивания.", text="", joint=[J("T08", "F4-07 / F4-08", "колонны T09 + M3×35")]))
a(step("R", "Капюшон", R(r"^Adjustable hood", r"^Hood liner", r"^Hex stub hood"), view="iso_fr", big=True, only=CARR, key="r_hood",
       move=[MV(r"^Adjustable hood|^Hood liner", z=120), MV(r"^Hex stub hood pivot R", x=60), MV(r"^Hex stub hood pivot L", x=-60)], glue="эпоксидка",
       do=["Согни тонкий вкладыш F1-04 и вклей внутрь капюшона T10 без пузырей.", "Поставь капюшон между щеками.", "Вставь 2 коротких вала снаружи через подшипники в капюшон: 17.5 мм слева и 10.5 мм справа (отрезки прутков 75 и 135 мм, см. «Резку валов»)."],
       check="Капюшон качается свободно.", text="", joint=[J("F1-04", "T10", "эпоксидка"), J("T10", "F4-07 + F4-08", "на 2 коротких валах")]))
a(step("R", "Серво капюшона", R(r"REV-41-3334 servo \(Hood", r"^Servo horn \(Hood"), view="iso_fl", big=True, only=CARR, key="r_servo",
       move=[MV(r"REV-41-3334 servo \(Hood", x=-90), MV(r"^Servo horn \(Hood", x=-50)],
       screws=[S("M3x8", 4, H("Hood servo bracket plate (PETG)", 3.2, 3.6, lambda x, y, z: x < -66))],
       do=["Программатором задай ход 12°.", "Надень качалку на вал капюшона.", "Вставь серво в кронштейн и прикрути 4 винтами A."],
       check="Капюшон поднимается и опускается без стука.", text="", joint=[J("Серво", "T11", "4 винта M3×8")]))

# ------------------------------------------------------------ S  turret on the robot
FINAL_B = ROBOT_B + [r"^ROBOT SIGN", r"^MAIN POWER"]
a(step("S", "Прикрепи поворотную плиту F4-06 к кольцу", R(r"^Turret plate"), view="iso_fr", big=True, only=FINAL_B + [r"^Turret plate"], key="s_plate",
       move=[MV(r"^Turret plate", z=110)],
       screws=[S("M3x16", 8, H("Turret plate (4 mm plywood)", 3.2, 3.6, lambda x, y, z: abs(math.hypot(x, y - 40) - 103.5) < 1))],
       do=["Положи плиту F4-06 на ротор: 4 длинных паза идут спереди назад.", "Совмести 8 отверстий по кругу с отверстиями ротора.", "Вкрути 8 винтов A крест-накрест."],
       check="Плита крутится вместе с кольцом.", text="", joint=[J("F4-06", "ротор T03", "8 винтов M3×16")],
       zoom=[Z("Вид сверху: 8 винтов", [(0, -63, 235), (103, 40, 235), (-103, 40, 235), (31, 135, 235)], r=45, view="top", only=FINAL_B + [r"^Turret plate"], mark=False)]))
a(step("S", "Палец упора", R(r"^Turret dog"), view="iso_rr", big=True, only=FINAL_B + [r"^Turret plate", r"^Turret dog"], key="s_dog",
       move=[MV(r"^Turret dog", z=80)], screws=[S("M3x8", 2, H("Turret dog + cable arm (PETG)", 3.2, 3.6))],
       do=["Прикрути палец T07 к плите сзади двумя винтами A. Палец свисает под плиту."],
       check="Поверни турель: палец упирается в стойки с двух сторон.", text="", joint=[J("T07", "F4-06", "2 винта M3×8")]))
ON = FINAL_B + [r"^Turret plate", r"^Turret dog"]
a(step("S", "Вставь шутер в пазы плиты", CARR, view="iso_fr", big=True, only=ON + CARR, key="s_carr", box=[], glue="эпоксидка",
       move=[MV("|".join(CARR), z=170)], units=[("r_servo", "Шутер в сборе (модуль R)"), ("s_dog", "Робот с плитой")],
       do=["Намажь эпоксидкой 4 шипа щёк.", "Вдвоём опустите шутер: по 2 шипа каждой щеки входят в 4 паза плиты.",
           "Капюшон смотрит вперёд.", "Прижми и проверь, что щеки вертикальны. Дай клею застыть."],
       check="Шутер стоит прямо, турель крутится до обоих упоров.", text="",
       joint=[J("F4-07", "F4-06", "2 шипа в 2 паза + эпоксидка"), J("F4-08", "F4-06", "2 шипа в 2 паза + эпоксидка")],
       zoom=[Z("Справа: 2 шипа щеки в пазах", [(42, -18, 233), (42, 98, 233)], r=45, view="right", only=[r"^Turret plate", r"^Shooter cheek R"])]))
a(step("S", "Камера на турель (модуль F)", R(r"^Camera cradle", r"Logitech C270"), view="iso_rr", big=True, only=ON + CARR + [r"^Camera", r"Logitech"], key="s_cam",
       box=[], units=[("f_lid", "Камера в корпусе (модуль F)")], move=[MV(r"^Camera cradle|Logitech C270", y=110)],
       screws=[S("M3x16", 2, H("Shooter cheek L (4 mm plywood)", 3.2, 3.6, lambda x, y, z: abs(y - 168) < 1 and abs(z - 249.06) < 1.5) +
                 H("Shooter cheek R (4 mm plywood)", 3.2, 3.6, lambda x, y, z: abs(y - 168) < 1 and abs(z - 249.06) < 1.5))],
       do=["Выкрути 2 винта стоек там, где на рисунке жёлтые кружки.", "Надень корпус камеры лапками на щеки.", "Вкрути вместо них 2 винта A (M3×16).",
           "Кабель камеры — в Control Hub, свободной петлёй через лоток."],
       check="При повороте на ±135° кабель не натягивается.", text="", joint=[J("P10", "F4-07 + F4-08", "2 винта M3×16")]))
