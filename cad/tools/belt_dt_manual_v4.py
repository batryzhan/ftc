"""Pulsar belt drivetrain V0.4 - detailed (LEGO-style) Russian assembly manual.

One page per sub-step: big render with the parts added on this page in full colour + blue outline and the
already-built parts faded, a "Крупно" zoom inset of the joint (same highlighting), a parts box with thumbnails
and counts, numbered actions and a warning. Renders come from Onshape (shadedviews of a temporary copy of the
assembly "Drivetrain V0.4", suppression state per page, fixed camera so before/after images line up):
export/belt_dt/manual_v4/raw/<page>_prev|cur|zprev|zcur.png and kit_<key>.png; page list: pages.json.
Output: docs/Pulsar_Belt_Drivetrain_V0.4_Manual_RU.pdf (+ page PNGs for QA in export/belt_dt/manual_v4/pages).
"""
import json
import os
import subprocess
import sys

import fitz
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MAN = os.path.join(ROOT, "export", "belt_dt", "manual_v4")
RAW = os.path.join(MAN, "raw")
IMG = os.path.join(MAN, "img")
PAGES = os.path.join(MAN, "pages")
PDF = os.path.join(ROOT, "docs", "Pulsar_Belt_Drivetrain_V0.4_Manual_RU.pdf")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
FONTS = os.path.join(ROOT, "portfolio", "fonts").replace("\\", "/")
BLUE = (26, 92, 224)


# ---------------- image compositing ----------------
def load(p):
    return np.asarray(Image.open(p).convert("RGBA")).astype(np.int16)


def highlight(cur_p, prev_p, out_p):
    cur = load(cur_p)
    if prev_p and os.path.exists(prev_p):
        prev = load(prev_p)
        d = np.abs(cur - prev)
        new = (d[..., 3] > 40) | (d[..., :3].sum(-1) > 60)
        m = Image.fromarray((new * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(5))
        new = np.asarray(m) > 0
        new &= cur[..., 3] > 0
        lab, n = ndimage.label(new)                         # drop render-noise specks (< 0.08 % of the image)
        if n:
            sizes = ndimage.sum(new, lab, range(1, n + 1))
            keep = np.isin(lab, 1 + np.nonzero(sizes >= 0.0008 * new.size)[0])
            new = keep
    else:
        new = cur[..., 3] > 0
    a = cur[..., 3:4] / 255.0
    rgb = cur[..., :3] * a + 255 * (1 - a)                     # over white
    gray = rgb.mean(-1, keepdims=True)
    ghost = 255 - (255 - (0.5 * rgb + 0.5 * gray)) * 0.30    # faded, desaturated
    out = np.where(new[..., None], rgb, ghost)
    ring = np.asarray(Image.fromarray((new * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0
    ring &= ~new
    out[ring] = BLUE
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    content = (cur[..., 3] > 0) | ring
    ys, xs = np.nonzero(content)
    if len(xs):
        pad = 14
        img = img.crop((max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, img.width), min(ys.max() + pad, img.height)))
    img.save(out_p)


def thumb(src, out_p):
    im = Image.open(src).convert("RGBA")
    bb = im.getchannel("A").getbbox()
    if bb:
        im = im.crop(bb)
    bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
    bg.alpha_composite(im)
    bg.convert("RGB").save(out_p)


# ---------------- content ----------------
SIDE = {
    "R": dict(name="ПРАВЫЙ", s=1, front_wheel="Left slant", back_wheel="Right slant", FC="FR", BC="BR"),
    "L": dict(name="ЛЕВЫЙ", s=-1, front_wheel="Right slant", back_wheel="Left slant", FC="FL", BC="BL"),
}


def pod_pages(S):
    d = SIDE[S]
    side = d["name"].lower()
    F, B = d["FC"], d["BC"]
    P = {}
    P[f"{S}01"] = dict(title=f"{d['name']} модуль · внутренняя пластина",
        parts=[("plate_inner", "Внутренняя пластина (фанера 6 мм, сплошная)", 1)],
        do=["Возьмите ВНУТРЕННЮЮ пластину — у неё в середине два крестообразных паза под моторы и 4 отверстия M4 сверху (под кронштейны).",
            "Положите её так, как на картинке: сторона, которую вы видите, будет смотреть в ЦЕНТР робота.",
            "Проверьте, что в пластине нет заусенцев после лазера в отверстиях Ø14 (по краям) — их зачистите наждачкой."],
        warn="Левая и правая внутренние пластины одинаковые: какую взять — неважно. Важно только, какой стороной она смотрит.")
    for k, C, pos in ((f"{S}02", F, "переднее"), (f"{S}03", B, "заднее")):
        P[k] = dict(title=f"{d['name']} модуль · подшипник в {pos} отверстие",
            parts=[("bearing", "Подшипник фланцевый 1611 (8 мм REX)", 1)],
            do=[f"Возьмите 1 подшипник 1611 и вставьте его в {pos} отверстие Ø14 внутренней пластины.",
                "Вставляйте СО СТОРОНЫ КОЛЕСА (снаружи), чтобы фланец (бортик) лёг на наружную сторону пластины — как на крупном виде.",
                "Вдавливайте пальцами или струбциной через деревянный брусок; подшипник должен сесть до фланца без перекоса."],
            warn="Если подшипник болтается — капля суперклея по краю фланца. Если не лезет — расширьте отверстие наждачкой, не бейте молотком.",
            zoom="Крупно: фланец подшипника снаружи пластины")
    for k, C, pos in ((f"{S}04", F, "передний"), (f"{S}05", B, "задний")):
        P[k] = dict(title=f"{d['name']} модуль · {pos} мотор {C}",
            parts=[("motor", "Мотор goBILDA 5203, 435 об/мин", 1), ("m4x10", "Винт M4×10, полукруглая головка", 4)],
            do=[f"Приложите мотор торцом редуктора к пластине СО СТОРОНЫ ЦЕНТРА робота, вал — в {pos} крестообразный паз.",
                "С другой стороны (со стороны колёс) вставьте 4 винта M4×10 в 4 маленьких паза вокруг вала и вкрутите их в резьбу на торце мотора.",
                "Затяните винты ЛЕГКО: мотор должен ещё сдвигаться в пазах вперёд-назад на ±2 мм — так потом натягивается ремень.",
                "Провод мотора направьте к центру пластины (к середине робота)."],
            warn="Не используйте винты длиннее 10 мм: они упрутся в дно резьбы мотора и сорвут её.",
            zoom="Крупно: 4 винта M4×10 со стороны колёс")
    P[f"{S}06"] = dict(title=f"{d['name']} модуль · шкивы на валы моторов",
        parts=[("pulley", "Шкив HTD 5 мм, 16 зубьев, 8 мм REX", 2)],
        do=["Наденьте шкив 16T на вал каждого мотора со стороны колёс.",
            "Между пластиной и шкивом оставьте зазор 5 мм — там головки винтов мотора (шкив их не должен касаться).",
            "Затяните стопорный винт шкива шестигранником 2 мм; винт должен упираться в плоскую грань вала REX."],
        warn="Оба шкива мотора и шкив колеса потом должны стоять в одной плоскости — иначе ремень соскочит.",
        zoom="Крупно: зазор 5 мм между пластиной и шкивом")
    for k, C, pos in ((f"{S}07", F, "передний"), (f"{S}08", B, "задний")):
        P[k] = dict(title=f"{d['name']} модуль · {pos} вал колеса и шкив",
            parts=[("shaft", "Вал 8 мм REX 96 мм, с E-clip", 1), ("pulley", "Шкив HTD 5 мм, 16 зубьев", 1)],
            do=[f"Вставьте вал 96 мм в {pos} подшипник внутренней пластины со стороны колёс. Конец с канавкой под E-clip — наружу.",
                "Вал выходит внутрь (к центру робота) на ~3 мм.",
                "Наденьте на вал шкив 16T и поставьте его В ОДНУ ПЛОСКОСТЬ со шкивом мотора (5 мм от пластины), затяните стопорный винт."],
            warn="Проверьте плоскость линейкой, приложенной к торцам двух шкивов.",
            zoom="Крупно: вал в подшипнике и шкив колеса")
    P[f"{S}09"] = dict(title=f"{d['name']} модуль · ремни и натяжение",
        parts=[("belt", "Ремень HTD 5 мм × 9 мм, 265 мм (53 зуба)", 2)],
        do=["Ослабьте 4 винта мотора, сдвиньте мотор к колесу до упора в пазах.",
            "Наденьте ремень 265 мм на шкив мотора и на шкив колеса.",
            "Сдвиньте мотор к центру пластины (от колеса) до натяжения ремня: середина ремня прогибается пальцем на ~3 мм.",
            "Держа мотор, затяните 4 винта M4×10 крест-накрест. Повторите для второго ремня."],
        warn="Перетянутый ремень грузит подшипники мотора; слабый — проскакивает зубьями. Прогиб 3 мм — норма.",
        zoom="Крупно: ремень на двух шкивах")
    for k, C, pos, hand in ((f"{S}10", F, "переднее", d["front_wheel"]), (f"{S}11", B, "заднее", d["back_wheel"])):
        P[k] = dict(title=f"{d['name']} модуль · {pos} колесо {C}: {hand}",
            parts=[("wheel" + ("L" if hand.startswith("Left") else "R"), f"Колесо Mecanum 104 мм, {hand}", 1), ("hub", "Хаб 1309 Sonic Hub", 1)],
            do=[f"Возьмите колесо {hand.upper()} (надпись на колесе / направление роликов как на картинке).",
                "Вставьте хаб 1309 в центр колеса и прикрутите его крепежом из комплекта колеса (по инструкции goBILDA).",
                "Наденьте колесо на вал до зазора ~1.5 мм от шкива (при нужде — пластиковая проставка 1520 на вал) и затяните хаб на валу."],
            warn=f"На {side} модуле: спереди {d['front_wheel']}, сзади {d['back_wheel']}. Перепутаете — робот не поедет боком.")
    P[f"{S}12"] = dict(title=f"{d['name']} модуль · 8 проставок",
        parts=[("spacer", "Проставка PETG Ø10 × 74 мм", 8), ("m3x16", "Винт M3×16", 8)],
        do=["Каждую проставку прикрутите к внутренней пластине одним винтом M3×16: винт вставляется со стороны ЦЕНТРА робота и вкручивается прямо в отверстие Ø2.8 мм в торце проставки.",
            "Положения: 2 в середине (верх и низ), 2 вверху у колёс, 4 по углам пластины.",
            "Затягивайте до упора без силы — PETG держит резьбу, если не перекрутить."],
        warn="Нижние угловые проставки стоят в нескольких мм от колеса: крутаните колесо и проверьте, что ролики их не задевают.",
        zoom="Крупно: винт M3×16 изнутри")
    P[f"{S}13"] = dict(title=f"{d['name']} модуль · наружная пластина с подшипниками",
        parts=[("plate_outer", "Наружная пластина (фанера 6 мм, сплошная)", 1), ("bearing", "Подшипник 1611", 2)],
        do=["Вдавите 2 подшипника 1611 в наружную пластину. Фланец — на ВНУТРЕННЮЮ сторону (к колесу).",
            "Наденьте наружную пластину отверстиями подшипников на концы двух валов.",
            "Совместите 8 отверстий Ø3.4 с торцами проставок."],
        warn="Пластина надевается легко только когда оба вала параллельны: если туго — слегка ослабьте хабы колёс.",
        zoom="Крупно: фланец подшипника внутри модуля")
    P[f"{S}14"] = dict(title=f"{d['name']} модуль · закрыть модуль",
        parts=[("m3x16", "Винт M3×16", 8)],
        do=["Прикрутите наружную пластину к 8 проставкам винтами M3×16 снаружи.",
            "Поставьте E-clip на канавки валов снаружи пластины.",
            "Крутаните каждое колесо рукой: колесо, ремень и мотор крутятся вместе, без заеданий и стука."],
        warn=f"{d['name']} модуль готов. Отложите его и соберите второй модуль.",
        zoom="Крупно: винты M3 снаружи")
    return P


FRAME = {
    "F01": dict(title="Рама · поставить модули", parts=[("pod", "Готовые модули (левый и правый)", 2)],
        do=["Поставьте модули на ровный стол моторами друг к другу.",
            "Расстояние между внутренними пластинами — ровно 264 мм (длина U-канала). Передние колёса — с одной стороны (перед робота +Y)."],
        warn="Моторы левого и правого модулей должны оказаться напротив друг друга, вал к валу."),
    "F02": dict(title="Рама · передний U-канал", parts=[("channel", "U-канал goBILDA 1120, 264 мм", 1)],
        do=["Переверните канал открытой стороной ВНИЗ (дырчатая стенка сверху).",
            "Опустите его сверху на два передних мотора: оба мотора уходят внутрь канала, спина к спине.",
            "Торцы канала упираются во внутренние пластины."],
        warn="Мотор внутри канала не касается стенок (зазор ~3.5 мм). Если касается — проверьте, ровно ли стоят модули."),
    "F03": dict(title="Рама · задний U-канал", parts=[("channel", "U-канал goBILDA 1120, 264 мм", 1)],
        do=["Так же опустите второй канал на два задних мотора.",
            "Между каналами остаётся зазор 32 мм — туда пройдут провода моторов."],
        warn="Пока каналы держатся только на моторах — не поднимайте раму."),
}
for k, C in (("F04", "FR"), ("F05", "BR"), ("F06", "FL"), ("F07", "BL")):
    FRAME[k] = dict(title=f"Рама · кронштейн {C}",
        parts=[("bracket", "Кронштейн PETG канал–пластина", 1), ("m4x12", "Винт M4×12", 2), ("m4x16", "Винт M4×16", 2), ("nut", "Гайка M4 nylock", 4)],
        do=["Положите кронштейн основанием на верх U-канала у пластины, стойкой вплотную к внутренней пластине.",
            "Основание: 2 винта M4×12 сверху через кронштейн и отверстия стенки канала; снизу, ВНУТРИ канала, — 2 гайки nylock.",
            "Стойка: 2 винта M4×16 через кронштейн и внутреннюю пластину; гайки — со стороны колёс (внутри модуля, над ремнём).",
            "Затяните все 4 винта."],
        warn="Гайку внутри канала держите длинным ключом 7 мм или пинцетом — над мотором есть ~10 мм места.",
        zoom="Крупно: 4 винта и 4 гайки кронштейна")
FRAME["F08"] = dict(title="Рама · дека электроники",
    parts=[("deck", "Дека 220 × 220 × 6 мм", 1), ("m4x14", "Винт M4×14", 8), ("nut", "Гайка M4 nylock", 8)],
    do=["Выведите провода всех 4 моторов вверх через зазор между каналами.",
        "Положите деку на каналы так, чтобы длинный паз был по центру, вдоль робота; провода — в паз.",
        "Прикрутите 8 винтами M4×14 в отверстия верхних стенок каналов, гайки nylock — изнутри каналов.",
        "Дека связывает каналы и делает раму жёсткой."],
    warn="Сначала наживите все 8 винтов, потом затягивайте крест-накрест.",
    zoom="Крупно: винт деки и гайка внутри канала")
FRAME["F09"] = dict(title="Электроника · Control Hub",
    parts=[("CH", "REV Control Hub REV-31-1595", 1), ("velcro", "Липучка REV-41-1373", 1)],
    do=["Положите Control Hub на ЛЕВУЮ половину деки (−X), разъёмами моторов к центру.",
        "Пропустите 2 ремешка-липучки через пазы 25×4 мм деки и затяните поверх хаба."],
    warn="Не закрывайте вентиляцию и USB-порт хаба ремешками.")
FRAME["F10"] = dict(title="Электроника · Expansion Hub и провода",
    parts=[("EH", "REV Expansion Hub REV-31-1153", 1)],
    do=["Положите Expansion Hub на ПРАВУЮ половину деки и закрепите так же липучкой.",
        "Моторы → Control Hub (рекомендация): порт 0 = FL, 1 = BL, 2 = FR, 3 = BR. Энкодеры — в те же номера портов.",
        "Соедините хабы кабелем RS485 (или USB), подключите аккумулятор и выключатель (место выбирайте вместе с механизмами).",
        "В коде инвертируйте направление ПРАВЫХ моторов (они смотрят в другую сторону)."],
    warn="Задайте те же имена моторов (FL, BL, FR, BR) в конфигурации Driver Station.")

KIT = [("plate_inner", "Внутренняя пластина 6 мм", 2), ("plate_outer", "Наружная пластина 6 мм", 2), ("deck", "Дека 6 мм", 1),
       ("spacer", "Проставка PETG 74 мм", 16), ("bracket", "Кронштейн PETG", 4), ("bearing", "Подшипник 1611", 8),
       ("shaft", "Вал 96 мм", 4), ("pulley", "Шкив 16T", 8), ("belt", "Ремень 265 мм", 4), ("motor", "Мотор 5203 435", 4),
       ("wheelL", "Колесо Left slant", 2), ("wheelR", "Колесо Right slant", 2), ("hub", "Хаб 1309", 4),
       ("channel", "U-канал 1120 264", 2), ("CH", "Control Hub", 1), ("EH", "Expansion Hub", 1),
       ("m4x10", "M4×10", 16), ("m4x12", "M4×12", 8), ("m4x14", "M4×14", 8), ("m4x16", "M4×16", 8), ("m3x16", "M3×16", 32),
       ("nut", "Гайка M4 nylock", 24)]


def build():
    pages = json.load(open(os.path.join(RAW, "pages.json")))
    os.makedirs(IMG, exist_ok=True)
    prev_cur = None
    for p in pages:
        n = p["name"]
        prev = os.path.join(RAW, n + "_prev.png")
        if p.get("reusePrev") and prev_cur:
            prev = prev_cur
        highlight(os.path.join(RAW, n + "_cur.png"), prev if p["prevN"] else None, os.path.join(IMG, n + ".png"))
        if os.path.exists(os.path.join(RAW, n + "_zcur.png")):
            highlight(os.path.join(RAW, n + "_zcur.png"), os.path.join(RAW, n + "_zprev.png"), os.path.join(IMG, n + "_z.png"))
        prev_cur = os.path.join(RAW, n + "_cur.png")
    for k, _, _ in KIT:
        src = os.path.join(RAW, f"kit_{k}.png")
        if os.path.exists(src):
            thumb(src, os.path.join(IMG, f"kit_{k}.png"))
    for extra in ("full", "top"):
        src = os.path.join(RAW, extra + ".png")
        if os.path.exists(src):
            thumb(src, os.path.join(IMG, extra + ".png"))
    return pages


def html(pages):
    fea = json.load(open(os.path.join(ROOT, "export", "belt_dt", "plate_fea.json")))
    img = lambda name: "file:///" + os.path.join(IMG, name + ".png").replace("\\", "/")
    css = f"""
@font-face {{ font-family: M; src: url('file:///{FONTS}/Montserrat-400.ttf'); font-weight: 400; }}
@font-face {{ font-family: M; src: url('file:///{FONTS}/Montserrat-600.ttf'); font-weight: 600; }}
@font-face {{ font-family: M; src: url('file:///{FONTS}/Montserrat-800.ttf'); font-weight: 800; }}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: M, sans-serif; color: #10203f; font-size: 10.5pt; line-height: 1.35; }}
.page {{ width: 210mm; height: 297mm; padding: 12mm 13mm 12mm; position: relative; page-break-after: always; overflow: hidden; }}
.page:last-child {{ page-break-after: auto; }}
.band {{ position: absolute; left: 0; top: 0; width: 100%; height: 6mm; background: #1A5CE0; }}
.foot {{ position: absolute; bottom: 6mm; left: 13mm; right: 13mm; font-size: 8pt; color: #5b6b8c; display: flex; justify-content: space-between; }}
h1 {{ font-weight: 800; font-size: 30pt; margin: 6mm 0 2mm; color: #1A5CE0; line-height: 1.05; }}
h2 {{ font-weight: 800; font-size: 16pt; margin: 1mm 0 3mm; display: flex; align-items: center; gap: 3mm; }}
.num {{ background: #1A5CE0; color: #fff; border-radius: 2.5mm; padding: 0.5mm 3mm; font-size: 17pt; }}
.sec {{ font-size: 8.5pt; font-weight: 600; color: #1A5CE0; letter-spacing: .6px; text-transform: uppercase; }}
h3 {{ font-weight: 600; font-size: 10.5pt; margin: 3mm 0 1.5mm; color: #1A5CE0; text-transform: uppercase; letter-spacing: .5px; }}
.stage {{ position: relative; height: 128mm; display: flex; align-items: center; justify-content: center; gap: 4mm; }}
.stage.z img.main {{ max-width: 112mm; }}
.stage img.main {{ max-width: 100%; max-height: 128mm; object-fit: contain; }}
.zoom {{ flex: 0 0 66mm; background: #fff; border: 0.6mm solid #1A5CE0; border-radius: 3mm; padding: 1.5mm; }}
.zoom img {{ width: 100%; display: block; }}
.zoom .cap {{ font-size: 8pt; color: #1A5CE0; font-weight: 600; margin-top: 1mm; }}
.partsbox {{ display: flex; gap: 3mm; flex-wrap: wrap; background: #eaf0fc; border-radius: 3mm; padding: 3mm; margin: 3mm 0; }}
.part {{ background: #fff; border-radius: 2mm; padding: 2mm; width: 42mm; display: flex; flex-direction: column; align-items: center; }}
.part img {{ height: 18mm; max-width: 38mm; object-fit: contain; }}
.part .q {{ font-weight: 800; font-size: 15pt; color: #1A5CE0; }}
.part .t {{ font-size: 7.8pt; text-align: center; line-height: 1.2; }}
ol {{ margin: 0; padding-left: 6mm; }} li {{ margin: 0 0 1.5mm; }}
.warn {{ border-left: 1.5mm solid #f2a900; background: #fff6dc; padding: 2.2mm 3.5mm; margin-top: 3mm; font-size: 9.8pt; }}
.grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; }}
.kit {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; }}
.kit .part {{ width: auto; }}
table {{ border-collapse: collapse; width: 100%; font-size: 9.5pt; }}
td, th {{ border-bottom: 0.3mm solid #d3dcef; padding: 1.2mm 1.5mm; text-align: left; }}
th {{ background: #eaf0fc; }}
.kv {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 3mm; margin: 4mm 0; }}
.kv div {{ background: #eaf0fc; border-radius: 2mm; padding: 3mm; }}
.kv b {{ display: block; font-size: 14pt; font-weight: 800; color: #1A5CE0; }}
.muted {{ color: #5b6b8c; font-size: 9pt; }}
"""
    P = []
    pn = [0]

    def page(body):
        pn[0] += 1
        P.append(f'<section class="page"><div class="band"></div>{body}<div class="foot"><span>Pulsar FTC #38924 · ременное шасси V0.4 · инструкция по сборке</span><span>{pn[0]}</span></div></section>')

    fi, fo = fea["inner"], fea["outer"]
    page(f"""<h1>Ременное шасси<br>Pulsar V0.4</h1>
<div style="font-size:12.5pt;font-weight:600">Подробная инструкция: каждая деталь и каждый винт · 39 шагов</div>
<img src="{img('full')}" style="width:100%;max-height:150mm;object-fit:contain;margin:5mm 0">
<div class="kv"><div><b>450 × 390 × 112 мм</b>габарит (≤ 457 мм)</div><div><b>2.37 м/с</b>расчёт: 435 об/мин, 1:1, Ø104</div><div><b>161 деталь</b>в сборке Onshape</div></div>
<p class="muted">На каждой странице детали этого шага — в цвете и с синим контуром, уже собранное — бледным. В рамке «Крупно» — место
соединения. Детали goBILDA и REV — оригинальные модели; фанера, PETG и крепёж — свои (FeatureScript). Скорость — расчёт, не замер.</p>""")
    page(f"""<h2>Пластины 6 мм: почему сплошные</h2>
<div class="grid"><div><h3>Что в пластине</h3><p>Пластины — сплошная берёзовая фанера 6 мм без декоративных вырезов.
В них есть только функциональные отверстия: подшипники Ø14, моторы с пазами, проставки M3 и крепёж кронштейнов. Так пластина
жёсткая по всей площади и её проще резать и проверять.</p></div>
<div><h3>Проверка прочности (МКЭ, плоская задача)</h3><table>
<tr><th>Наружная пластина, удар 150 Н в колесо</th><th>σ, МПа</th><th>Запас</th></tr>
<tr><td>сплошная</td><td>{fo['solid']['PUSH']['vm_p999']}</td><td>{fo['solid']['PUSH']['sf']:.0f}</td></tr>
<tr><td>решётка V0.3 (для сравнения)</td><td>{fo['gyroid V0.3']['PUSH']['vm_p999']}</td><td>{fo['gyroid V0.3']['PUSH']['sf']:.1f}</td></tr></table>
<p class="muted">Фанера берёза 6 мм, E = 8 ГПа, допуск 20 МПа. Внутренняя пластина, сплошная: запас {fi['solid']['PUSH']['sf']:.0f} (удар),
{fi['solid']['LAND']['sf']:.0f} (приземление 15 кг × 3g). Расчёт сделан для пластины 444 мм; у короткой пластины (390 мм) пролёт меньше, запас не хуже, но заново она не считалась. Изгиб из плоскости и удар об стену в расчёт не входят — это коробка из двух пластин и 8 проставок.</p></div></div>""")
    kit = "".join(f'<div class="part"><img src="{img("kit_" + k)}"><div class="q">{q}×</div><div class="t">{t}</div></div>' for k, t, q in KIT)
    page(f"""<h2>Все детали шасси</h2><div class="kit">{kit}</div>
<p class="muted">Артикулы и цены — в docs/Pulsar_Belt_Drivetrain_V0.4_Smeta.xlsx. Фанера — DXF в export/belt_dt/dxf. Инструмент: шестигранники 2 / 2.5 / 3 мм, ключ 7 мм, наждачка.</p>""")
    texts = {}
    texts.update(pod_pages("R"))
    texts.update(pod_pages("L"))
    texts.update(FRAME)
    kitname = {k: t for k, t, _ in KIT}
    for i, p in enumerate(pages):
        n = p["name"]
        t = texts[n]
        sec = {"R": "Правый модуль", "L": "Левый модуль", "F": "Рама и электроника"}[n[0]]
        parts = "".join(f'<div class="part"><img src="{img("kit_" + k)}"><div class="q">{q}×</div><div class="t">{nm}</div></div>' for k, nm, q in t["parts"] if os.path.exists(os.path.join(IMG, "kit_" + k + ".png")) or k == "pod")
        if any(k == "pod" for k, _, _ in t["parts"]):
            parts = f'<div class="part"><img src="{img("R14")}"><div class="q">2×</div><div class="t">Готовые модули</div></div>'
        zoom = ""
        if os.path.exists(os.path.join(IMG, n + "_z.png")):
            zoom = f'<div class="zoom"><img src="{img(n + "_z")}"><div class="cap">{t.get("zoom", "Крупно")}</div></div>'
        do = "".join(f"<li>{x}</li>" for x in t["do"])
        page(f"""<div class="sec">{sec}</div><h2><span class="num">{i + 1}</span>{t['title']}</h2>
<div class="stage{" z" if zoom else ""}"><img class="main" src="{img(n)}">{zoom}</div>
<div class="partsbox">{parts}</div>
<h3>Что делать</h3><ol>{do}</ol><div class="warn"><b>Внимание.</b> {t['warn']}</div>""")
    page(f"""<div class="sec">Рама и электроника</div><h2><span class="num">{len(pages) + 1}</span>Электроника · маршрут проводов моторов</h2>
<div class="grid" style="grid-template-columns:1.7fr 1fr;align-items:start"><div><img src="{img('wires_bottom')}" style="width:100%"><div class="muted">Вид снизу: провода выходят из каналов вниз и идут в зазор между каналами.</div></div>
<div><img src="{img('wires_top')}" style="width:100%;max-height:105mm;object-fit:contain"><div class="muted">Вид сверху: четыре провода поднимаются между хабами через паз деки.</div></div></div>
<h3>Что делать</h3><ol>
<li>Каждый мотор выводит провод сзади — в сторону центра канала. Между задними торцами двух моторов остаётся зазор ~31 мм: туда сводите провода.</li>
<li>Опустите провод вниз и выведите его из канала через открытую нижнюю сторону, под полкой канала, в зазор 32 мм между каналами. Через отверстия полки не тяните: разъём мотора толще отверстия.</li>
<li>В зазоре между каналами поднимите все четыре провода вверх, каждый по своей дорожке (шаг ~8 мм), через паз деки между двумя хабами. Хабы стоят с зазором около 9 мм — на провода его хватает.</li>
<li>Оставьте у каждого разъёма запас 5–10 мм и не затягивайте провод в узел. Провода каждого канала свяжите отдельным пучком липучкой.</li>
<li>Держите провода подальше от шкивов и ремней: они стоят у пластин (X ≥ ±143 мм). Над декой доведите провода до портов Control Hub по списку из предыдущего шага.</li></ol>
<div class="warn"><b>Внимание.</b> В CAD смоделированы четыре кабеля Ø5 мм от моторов до паза деки между хабами; последний участок от паза до портов хаба и сами разъёмы не моделировались. Проверено по CAD, не на железе: на месте убедитесь, что провод не зажимается краем полки канала и не касается колёс и ремней.</div>""")
    page(f"""<h2>Проверка перед первым запуском</h2>
<div class="grid"><img src="{img('top')}" style="width:100%;max-height:150mm;object-fit:contain">
<div><h3>Колёса — буква «X» (вид сверху)</h3><p>FL и BR — Right slant, FR и BL — Left slant. Ролики, касающиеся пола, образуют X.</p>
<h3>Чек-лист</h3><ol><li>Все 96 винтов на месте и затянуты (16 мотор, 32 проставки, 16 кронштейны, 8 дека + 24 гайки).</li>
<li>Каждое колесо крутится рукой вместе с мотором; прогиб ремня ~3 мм.</li><li>Колёса не задевают проставки и пластины.</li>
<li>Моторы не касаются стенок U-каналов.</li><li>Габарит ≤ 457 мм: 450 × 390 × 112.</li>
<li>Тест: вперёд, назад, боком, разворот. Если боком «наискосок» — перепутаны колёса.</li></ol>
<h3>Ещё не проверено на железе</h3><p class="muted">Посадка хаба 1309 в колесо Strafer, подшипники в фанере после лазера,
резьба M3 в PETG-проставках, прочность PETG-кронштейнов. Это CAD-версия V0.4.</p></div></div>""")
    return "<!doctype html><html lang='ru'><meta charset='utf-8'><style>" + css + "</style><body>" + "".join(P) + "</body></html>"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    pages = build()
    path = os.path.join(MAN, "manual.html")
    open(path, "w", encoding="utf-8").write(html(pages))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    f"--print-to-pdf={PDF}", "file:///" + path.replace("\\", "/")], check=True, capture_output=True)
    doc = fitz.open(PDF)
    os.makedirs(PAGES, exist_ok=True)
    for f in os.listdir(PAGES):
        os.remove(os.path.join(PAGES, f))
    for i, p in enumerate(doc):
        p.get_pixmap(matrix=fitz.Matrix(1.0, 1.0)).save(os.path.join(PAGES, f"page_{i + 1:02d}.png"))
    print("pages", len(doc), "MB", round(os.path.getsize(PDF) / 1e6, 2))


if __name__ == "__main__":
    main()
