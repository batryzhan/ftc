# -*- coding: utf-8 -*-
"""Pulsar V2.3 - printable parts for a Bambu Lab A1 (256 x 256 x 256 mm).

  python cad/tools/v2_print.py build   -> export/print/items.json + cad/featurescript/pulsar_v2_print.fs
                                          (print-ready bodies built from export/v2/design.json)
  (Onshape: upload that Feature Studio, export one binary STL per item into export/print/raw/<file>.stl)
  python cad/tools/v2_print.py post    -> "3D печать FTC/" : oriented for the bed, checked, with a print guide

Print-only changes against the assembly model (the plywood is not touched): screw holes in spacers, columns,
brackets and clips; ball-loading port + plug and M4 counterbores in the turret stator; parts longer than the bed
split into pieces.
"""
import collections, json, math, os, re, shutil, struct, sys, contextlib, io

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PRINT = os.path.join(ROOT, "export", "print")
EXTRA = os.path.join(PRINT, "extra")          # ready-made STLs that are not built from design.json
RAW = os.path.join(PRINT, "raw")
FS_OUT = os.path.join(ROOT, "cad", "featurescript", "pulsar_v2_print.fs")
DST = os.path.join(ROOT, "3D печать FTC")
BED = 256.0
PILOT = 1.35        # radius of a self-tapping M3 hole in plastic (Ø2.7)
CLEAR = 1.7         # radius of an M3 clearance hole (Ø3.4)


# ============================================================================= item list
def build_items():
    sys.path.insert(0, HERE)
    with contextlib.redirect_stdout(io.StringIO()):
        import v2_design as D
    from shapely.geometry import Polygon, box as sbox

    DATA = D.DATA
    groups = collections.OrderedDict()           # name -> [ [plate, joined plates...], ... ]
    for p in DATA["plates"]:
        if p.get("joinPrev"):
            groups[last][-1].append(p)
        else:
            last = p["name"]
            groups.setdefault(last, []).append([p])
    blocks = collections.defaultdict(list)
    for b in DATA["blocks"]:
        blocks[b["name"]].append(b)
    cyls = collections.defaultdict(list)
    for c in DATA["cyls"]:
        cyls[c["name"]].append(c)

    items = []

    def item(file, ru, mat, qty, cls, down, plates=(), blk=(), cy=(), cuts=(), revcuts=(), texts=(), note="", union=True, pair=None, bcuts=()):
        items.append(dict(file=file, ru=ru, mat=mat, qty=qty, cls=cls, down=[float(v) for v in down], plates=list(plates),
                          blocks=list(blk), cyls=list(cy), cuts=list(cuts), revcuts=list(revcuts), texts=list(texts),
                          note=note, union=union, pair=pair, bcuts=list(bcuts)))

    def bcut(lo, hi):
        return dict(lo=[round(float(v), 3) for v in lo], hi=[round(float(v), 3) for v in hi])

    def cut(p0, p1, r):
        return dict(p0=[round(float(v), 3) for v in p0], p1=[round(float(v), 3) for v in p1], r=r)

    def one(name):
        g = groups[name]
        assert len(g) == 1, (name, len(g))
        return g[0]

    def normal(p):
        x, y = p["xDir"], p["yDir"]
        n = (x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0])
        L = math.sqrt(sum(v * v for v in n))
        return tuple(v / L for v in n)

    def neg(v):
        return tuple(-a for a in v)

    def shape_key(group):
        """congruent-by-translation signature, used to merge identical prints"""
        x0 = min(q[0] for q in group[0]["outline"]); y0 = min(q[1] for q in group[0]["outline"])
        key = []
        for p in group:
            key.append((p["t"], tuple(sorted((round(q[0] - x0, 1), round(q[1] - y0, 1)) for q in p["outline"]))))
        return tuple(key)

    def clipped(p, region):
        """plate restricted to a 2D region of its own sketch plane (used to split long parts)"""
        shell = Polygon([q[:2] for q in p["outline"]], [[q[:2] for q in h] for h in p["holes"]])
        res = shell.intersection(region)
        geoms = res.geoms if hasattr(res, "geoms") else [res]
        out = []
        for g in geoms:
            if g.area < 2.0:
                continue
            q = dict(p)
            q.pop("joinPrev", None)
            q["outline"] = [[round(a, 3), round(b, 3)] for a, b in list(g.exterior.coords)[:-1]]
            q["holes"] = [[[round(a, 3), round(b, 3)] for a, b in list(r.coords)[:-1]] for r in g.interiors]
            out.append(q)
        return out

    YT, ZD = D.YT, float(D.ZD)

    # ------------------------------------------------------------------ PETG: turret
    # V2.6 (kit only): plain slewing ring, no balls. Upper stator: counterbores Ø6.4 for the M3x20 cap heads - 2.5 deep,
    # 6.0 deep at the two bolts that also clamp the gate bracket flange (67.5 / 112.5 deg).
    gate = [tuple(round(v, 2) for v in q) for q in D.GATE_BOLTS]
    st_cuts = []
    for x, y in D.RING_BOLTS:
        deep = any(abs(x - g[0]) < 0.5 and abs(y - g[1]) < 0.5 for g in gate)
        st_cuts.append(cut((x, y, ZD + 14 - (6.0 if deep else 2.5)), (x, y, ZD + 15), 3.2))
    item("T01A_ring_stator_lower", "Обойма кольца, нижнее кольцо 2 мм", "PETG", 1, "A100", (0, 0, -1), one("Turret ring stator lower (PETG)"),
         note="ротор лежит на нём: верх гладкий, без brim")
    item("T01B_ring_stator_upper", "Обойма кольца, верхняя часть с буртиком", "PETG", 1, "A", (0, 0, 1), one("Turret ring stator upper (PETG)"), cuts=st_cuts,
         note="печатать верхом вниз; цековки Ø6.4 под головки M3×20 (2 глубокие — у кронштейна затвора)")
    item("T03_ring_rotor_gear_z112", "Ротор с венцом m2 z112 и внутренним бортиком", "PETG", 1, "A100", (0, 0, -1), one("Turret ring rotor + gear m2 z112 (PETG)"),
         note="бортик внизу — на столе")
    item("T04_pinion_z30", "Шестерня m2 z30", "PETG", 1, "A100", (0, 0, -1), one("Turret pinion m2 z30 (PETG)"), note="зубья утонены на 0.2 мм (люфт кольца)")
    item("T06_stop_post", "Упорная стойка Ø14", "PETG", 2, "A", (0, 0, -1), groups["Turret stop post (PETG)"][0])
    item("T07_dog_cable_arm", "Палец упора с рычагом кабеля", "PETG", 1, "A", (0, 0, 1), one("Turret dog + cable arm (PETG)"),
         blk=blocks["Turret dog finger (PETG)"], note="палец и рычаг объединены в одну деталь")
    for side, sg in (("L", -1), ("R", 1)):
        plate = one("Gearbox bracket %s (PETG)" % side)
        gbs = [(YT + D.M[0], D.M[1] + 42.0), (YT + D.M[0] + 40.0, D.M[1] - 20.0)]
        c = [cut((sg * (D.W_MPLATE[0] - 1), y, z), (sg * (D.W_MPLATE[1] + 1), y, z), CLEAR) for y, z in gbs]
        item("T08_gearbox_bracket_%s" % side, "Кронштейн редуктора %s" % side, "PETG", 1, "A", (-sg, 0, 0), plate, cuts=c,
             note="добавлены 2 отверстия Ø3.4 под винты колонн")
    col = cyls["Gearbox spacer column (PETG)"][0]
    p0, p1 = col["p0"], col["p1"]
    d = [(b - a) / math.dist(p0, p1) for a, b in zip(p0, p1)]
    item("T09_gearbox_spacer_column", "Колонна-распорка редуктора", "PETG", 4, "A", neg(d), cy=[col],
         cuts=[cut([a - v for a, v in zip(p0, d)], [b + v for b, v in zip(p1, d)], CLEAR)], note="добавлено отверстие Ø3.4")
    item("T10_hood", "Дуговой капюшон", "PETG", 1, "A", (-1, 0, 0), one("Adjustable hood (PETG)"))
    item("T11_hood_servo_bracket", "Кронштейн серво капюшона", "PETG", 1, "A", (0, -1, 0), one("Hood servo bracket plate (PETG)"))
    bw = one("Back wall (PETG)")
    item("T12_back_wall", "Задняя стенка шутера", "PETG", 1, "C", normal(bw[0]), bw,
         cuts=[cut((s * 40.5, 2.5, z), (s * 30.0, 2.5, z), PILOT) for s in (-1, 1) for z in (250.0, 275.0)],
         note="добавлены отверстия Ø2.7 в торцах под винты щёк")
    fg = one("Front guide (PETG)")
    item("T13_front_guide", "Передняя направляющая шутера", "PETG", 1, "C", normal(fg[0]), fg, note="клеить между щёками")

    # ------------------------------------------------------------------ PETG: chassis mechanics
    gsx_cuts = [cut((-180.5, y, z), (-168.0, y, z), PILOT) for y, z in D.GS_SCREWS]
    item("M01_garden_servo_bracket", "Кронштейн серво Garden", "PETG", 1, "B", (1, 0, 0), one("Garden servo bracket plate (PETG)"),
         blk=blocks["Garden servo bracket leg (PETG)"], cuts=gsx_cuts, note="плита и ножка объединены, отверстия Ø2.7 в ножке")
    wedge = one("Garden scoop lip wedge A (PETG)")[0]
    item("M02_garden_scoop_wedge", "Клин совка Garden (треугольный 55 × 15 мм), половина", "PETG", 2, "B", (0, -1, 0), [wedge],
         note="2 одинаковые половины по 154 мм, основанием на стол; клеить на тыльную грань перекладины, пологий склон к кончику")
    item("M03_garden_bar_corner", "Уголок перекладины Garden", "PETG", 2, "B", (0, 0, -1), blk=blocks["Garden bar corner bracket (PETG)"][:1],
         note="без отверстий: клеить или сверлить по месту")
    for k, (w, n) in enumerate(((60.0, 6), (67.0, 6))):
        c = [x for x in cyls["Tie spacer (PETG, M3 through)"] if abs(math.dist(x["p0"], x["p1"]) - w) < 0.1][0]
        sx = 1 if c["p1"][0] > c["p0"][0] else -1
        y, z = c["p0"][1], c["p0"][2]
        slots = []
        for xe, dirn in ((c["p0"][0], sx), (c["p1"][0], -sx)):
            a, b = xe + dirn * 10.0, xe + dirn * 14.4
            slots.append(bcut((min(a, b), y - 2.95, z - 3.3), (max(a, b), y + 2.95, z + 6.0)))
        item("M04_tie_spacer_%dmm" % w, "Распорка %d мм с гнёздами под гайки" % w, "PETG", n, "B", (-sx, 0, 0), cy=[c],
             cuts=[cut((c["p0"][0] - sx, y, z), (c["p1"][0] + sx, y, z), CLEAR)], bcuts=slots,
             note="Ø10, отверстие Ø3.4; в оба боковых гнезда вставить гайку M3 nyloc, затем по винту M3×20 с каждой стороны через фанеру; печатать стоя, с brim")
    item("M05_switch_pocket", "Карман главного выключателя", "PETG", 1, "B", (-1, 0, 0),
         one("Switch pocket floor (PETG)") + one("Switch pocket wall (PETG)"), note="дно и стенка объединены")
    seen = collections.OrderedDict()
    for g in groups["Hub corner clip (PETG)"]:
        seen.setdefault(shape_key(g), []).append(g)
    for k, (key, gs) in enumerate(seen.items(), 1):
        g = gs[0]
        xs = [q[0] for q in g[0]["outline"]]; zs = [q[1] for q in g[0]["outline"]]
        c = [cut((x, 210.5, z), (x, 196.0, z), PILOT) for x, z in D.CLIP_SCREWS
             if min(xs) < x < max(xs) and min(zs) < z < max(zs)]
        assert len(c) == 1, ("clip screw", k, len(c))
        item("M06_hub_clip_%d" % k, "Угловая клипса хаба, тип %d" % k, "PETG", len(gs), "B", (0, -1, 0), g, cuts=c,
             note="добавлено отверстие Ø2.7: винт сзади через панель")

    # ------------------------------------------------------------------ PETG: V2.4 mounts
    # printed 10T #25 sprocket (copy of REV-41-1338, see v3_sprocket.py): stacked plates -> one solid in Onshape
    import v3_sprocket as SPR
    # one full-profile tooth ring (2.79 mm, no tip chamfer) between the two hub halves -> clean manifold mesh
    zs = [-SPR.HALF, -SPR.RING_HALF, SPR.RING_HALF, SPR.HALF]
    spr_plates = []
    for z0, z1 in zip(zs, zs[1:]):
        sec = SPR.section(0.0) if abs((z0 + z1) / 2) < SPR.RING_HALF else SPR.section(5.0)
        for g in (sec.geoms if hasattr(sec, "geoms") else [sec]):
            g = g.simplify(0.02)
            spr_plates.append(dict(name="M08", color=[0.48, 0.25, 0.89], origin=[0.0, 0.0, round(z0 + SPR.HALF, 3)], xDir=[1, 0, 0], yDir=[0, 1, 0],
                                   t=round(z1 - z0, 3), outline=[[round(x, 3), round(y, 3)] for x, y in list(g.exterior.coords)[:-1]],
                                   holes=[[[round(x, 3), round(y, 3)] for x, y in list(r.coords)[:-1]] for r in g.interiors], group="print", kind="petg"))
    item("M08_sprocket_10T", "Звёздочка 10T #25 (копия REV-41-1338)", "PETG", 4, "A100", (0, 0, -1), spr_plates,
         note="ось вертикально, tree-supports под кольцом зубьев; на концы цепей T1-A, T2-A, T5-C, T6-C; отверстие Hex 5.2 — сначала одну на пробу")
    # camera cradle (V2.6: cable window widened to a 22 x 10 slot): the 7 plates of the model are one printed body
    cam = [p for g in groups["Camera cradle (PETG)"] for p in g]
    item("P10_camera_cradle", "Кронштейн камеры", "PLA", 1, "B", D.CAM_DOWN, cam, note="поддержки включить; окно для кабеля 22×10; 4 отверстия под крышку Ø2.6 досверлить")
    # V2.6.2: the 1.5 mm plywood parts that are FORMED (bend wall, inner guide) and the ramp skin, printed in PETG already curved.
    # They are not bent by hand: the curve is part of the print. Bend wall keeps its two roller windows (box cuts) for T5/T6.
    bw_cuts = [dict(lo=b["lo"], hi=b["hi"]) for b in DATA["boxcuts"] if b.get("target") == "Bend wall (1.5 mm plywood)"]
    item("K01_bend_wall_formed", "Стенка изгиба (готовый изгиб, не гнуть)", "PETG", 1, "A100", (1, 0, 0), groups["Bend wall (1.5 mm plywood)"][0],
         bcuts=bw_cuts, note="печатать ВЕРТИКАЛЬНО: ширина 90 мм стоит вверх; 2 окна под колёса T5/T6 уже в модели; рёбра не нужны, если не гнётся")
    item("K02_inner_guide_formed", "Внутренняя направляющая (готовый изгиб)", "PETG", 1, "A100", (1, 0, 0), groups["Inner guide (1.5 mm plywood)"][0],
         note="печатать вертикально, ширина 90 мм вверх")
    item("K03_ramp_skin", "Накладка рампы (плоская)", "PETG", 1, "A100", normal(groups["Ramp skin (1.5 mm plywood)"][0][0]),
         groups["Ramp skin (1.5 mm plywood)"][0], note="плоская, 209 × 217 мм, печатать на столе, brim")
    item("T14_corehex_face_spacer", "Проставка Core Hex 1.6 мм", "PETG", 1, "A100", (0, 0, -1), one("Core Hex face spacer (PETG)"),
         note="между декой и торцом Core Hex; фланец подшипника деки входит в её отверстие Ø10")
    item("T15_gate_servo_bracket", "Кронштейн серво затвора", "PETG", 1, "A", (1, 0, 0), one("Gate servo bracket (PETG)"),
         note="фланец зажимается под декой двумя винтами кольца M3×20")
    item("T16_gate_blade", "Лопатка затвора", "PETG", 1, "A", (0, 0, -1), one("Gate blade (PETG)"), note="2 × M3×8 в двойной рычаг REV-41-1820 (отверстия ±8 мм)")
    item("M07_garden_pivot_bracket_R", "Правый кронштейн оси Garden", "PETG", 1, "A", (-1, 0, 0), one("Garden pivot bracket R (PETG)"),
         note="2 × M3×8 через боковину; ось — M3×35 в хирургической трубке REV")

    # ------------------------------------------------------------------ PLA: ordinary parts
    tray_floor = groups["Cable tray floor (PETG)"][0][0]

    def arc(r, a0, a1, n=60):
        return [[round(r * math.sin(math.radians(a0 + (a1 - a0) * i / n)), 3), round(YT + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), 3)]
                for i in range(n + 1)]

    def sector(r0, r1, a0, a1):
        return arc(r1, a0, a1) + arc(r0, a1, a0)

    for k, (a0, a1) in enumerate(((-138.0, -46.05), (-45.95, 45.95), (46.05, 138.0)), 1):
        floor = dict(tray_floor, outline=sector(135, 160, a0, a1),
                     holes=[h for h in tray_floor["holes"]
                            if a0 + 1 < math.degrees(math.atan2(sum(q[0] for q in h) / len(h), sum(q[1] for q in h) / len(h) - YT)) < a1 - 1])
        walls = [dict(tray_floor, name="wall", origin=[0, 0, ZD + 2.0], t=12.0, outline=sector(r0, r1, a0, a1), holes=[]) for r0, r1 in ((135, 137), (158, 160))]
        item("P01_cable_tray_%d_of_3" % k, "Лоток кабеля, сегмент %d из 3" % k, "PLA", 1, "C", (0, 0, -1), [floor] + walls,
             note="целый лоток 320 мм не влезает: 3 дуги, пол и борта объединены")
    assert sum(len(i["plates"][0]["holes"]) for i in items if i["file"].startswith("P01")) == len(tray_floor["holes"])
    for side, sg in (("L", -1), ("R", 1)):
        item("P02_cable_raceway_%s" % side, "Кабель-канал %s" % side, "PLA", 1, "C", (sg, 0, 0), one("Cable raceway %s (PETG)" % side))
    SY = D.SIGN["y"]
    for layer, ru, split in (("back", "задняя пластина", -40.0), ("spacer", "U-распорка", 0.0), ("lip", "рамка", 40.0)):
        p = one("ROBOT SIGN holder %s R (PETG)" % layer)[0]
        q = one("ROBOT SIGN holder %s L (PETG)" % layer)[0]
        assert shape_key([p]) == shape_key([q])
        for k, region in (("A", sbox(-600, -400, SY + split - 0.1, 400)), ("B", sbox(SY + split + 0.1, -400, 600, 400))):
            item("P03_sign_holder_%s_%s" % (layer, k), "Держатель таблички: %s, часть %s" % (ru, k), "PLA", 2, "B", (-1, 0, 0),
                 clipped(p, region), note="271 мм не влезает: разрез; стыки трёх слоёв смещены, слои склеить")
    item("P06_main_power_label", "Табличка MAIN POWER SWITCH", "PLA", 1, "C", (-1, 0, 0), one("MAIN POWER SWITCH label plate (PETG)"),
         note="белый PLA, надпись наклейкой")
    seen = collections.OrderedDict()
    for g in groups["Battery cradle segment (PETG)"]:
        seen.setdefault(shape_key(g), []).append(g)
    for k, (key, gs) in enumerate(seen.items(), 1):
        item("P07_battery_cradle_%d" % k, "Сегмент люльки батареи %d" % k, "PLA", len(gs), "B", (0, 0, -1), gs[0], note="клеить на полку")
    for side in ("L", "R"):
        p = one("Funnel wall %s (PETG)" % side)
        item("P08_funnel_wall_%s" % side, "Стенка воронки %s" % side, "PLA", 1, "C", normal(p[0]), p, note="клеить на рампу")
    item("P09_throat_sleeve", "Втулка шахты", "PLA", 1, "C", (0, 0, -1), one("Throat sleeve (PETG)"), note="клеить на деку")
    return items


def fs_function(src, name):
    """text of one top-level function of the FeatureScript template"""
    a = src.index("function %s(" % name)
    depth, i = 0, src.index("{", a)
    while True:
        depth += {"{": 1, "}": -1}.get(src[i], 0)
        if depth == 0:
            return src[a:i + 1]
        i += 1


def build():
    items = build_items()
    os.makedirs(PRINT, exist_ok=True)
    json.dump(items, open(os.path.join(PRINT, "items.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    tpl = open(os.path.join(ROOT, "cad", "featurescript", "pulsar_v2_robot_template.fs"), encoding="utf-8").read()
    head = tpl[:tpl.index("//")]
    funcs = "\n\n".join(fs_function(tpl, n) for n in ("v3", "u3", "sketchLoop", "style", "buildPlate", "cylBody", "signText"))
    data = [{k: v for k, v in it.items() if k in ("file", "plates", "blocks", "cyls", "cuts", "revcuts", "texts", "union", "bcuts")} for it in items]
    body = """
annotation { "Feature Type Name" : "Pulsar V2.3 print parts" }
export const pulsarPrintParts = defineFeature(function(context is Context, id is Id, definition is map)
    precondition { }
    {
        for (var i = 0; i < size(ITEMS); i += 1)
        {
            const it = ITEMS[i];
            const iid = id + ("i" ~ i);
            var made = [];
            for (var j = 0; j < size(it.plates); j += 1)
                made = append(made, buildPlate(context, iid + ("p" ~ j), it.plates[j]));
            for (var j = 0; j < size(it.cyls); j += 1)
            {
                const c = it.cyls[j];
                cylBody(context, iid + ("c" ~ j), v3(c.p0), v3(c.p1), c.r * millimeter);
                made = append(made, qCreatedBy(iid + ("c" ~ j) + "x", EntityType.BODY));
            }
            for (var j = 0; j < size(it.blocks); j += 1)
            {
                const b = it.blocks[j];
                fCuboid(context, iid + ("k" ~ j), { "corner1" : v3(b.lo), "corner2" : v3(b.hi) });
                try silent
                {
                    opFillet(context, iid + ("f" ~ j), { "entities" : qCreatedBy(iid + ("k" ~ j), EntityType.EDGE), "radius" : b.r * millimeter });
                }
                made = append(made, qCreatedBy(iid + ("k" ~ j), EntityType.BODY));
            }
            for (var j = 0; j < size(it.texts); j += 1)
            {
                const t = it.texts[j];
                made = append(made, signText(context, iid + ("t" ~ j), v3(t.origin), u3(t.normal), u3(t.xDir), t.text, t.height, t.t));
            }
            const all = qUnion(made);
            if (it.union && size(evaluateQuery(context, all)) > 1)
                opBoolean(context, iid + "u", { "tools" : all, "operationType" : BooleanOperationType.UNION });
            for (var j = 0; j < size(it.revcuts); j += 1)
            {
                const g = it.revcuts[j];
                const sk = newSketchOnPlane(context, iid + ("rg" ~ j), { "sketchPlane" : plane(vector(g.c[0], g.c[1], g.z) * millimeter, vector(1, 0, 0), vector(0, 1, 0)) });
                skCircle(sk, "c", { "center" : vector(g.R, 0) * millimeter, "radius" : g.r * millimeter });
                skSolve(sk);
                opRevolve(context, iid + ("rv" ~ j), { "entities" : qSketchRegion(iid + ("rg" ~ j)),
                            "axis" : line(vector(g.c[0], g.c[1], g.z) * millimeter, vector(0, 0, 1)), "angleForward" : 360 * degree });
                opBoolean(context, iid + ("rb" ~ j), { "tools" : qCreatedBy(iid + ("rv" ~ j), EntityType.BODY), "targets" : all,
                            "operationType" : BooleanOperationType.SUBTRACTION });
                opDeleteBodies(context, iid + ("rd" ~ j), { "entities" : qCreatedBy(iid + ("rg" ~ j), EntityType.BODY) });
            }
            for (var j = 0; j < size(it.cuts); j += 1)
            {
                const c = it.cuts[j];
                cylBody(context, iid + ("x" ~ j), v3(c.p0), v3(c.p1), c.r * millimeter);
                opBoolean(context, iid + ("xb" ~ j), { "tools" : qCreatedBy(iid + ("x" ~ j) + "x", EntityType.BODY), "targets" : all,
                            "operationType" : BooleanOperationType.SUBTRACTION });
            }
            for (var j = 0; j < size(it.bcuts); j += 1)
            {
                const b = it.bcuts[j];
                fCuboid(context, iid + ("q" ~ j), { "corner1" : v3(b.lo), "corner2" : v3(b.hi) });
                opBoolean(context, iid + ("qb" ~ j), { "tools" : qCreatedBy(iid + ("q" ~ j), EntityType.BODY), "targets" : all,
                            "operationType" : BooleanOperationType.SUBTRACTION });
            }
            setProperty(context, { "entities" : all, "propertyType" : PropertyType.NAME, "value" : it.file });
        }
    });
"""
    lit = json.dumps(data, separators=(",", ":"))
    open(FS_OUT, "w", encoding="utf-8").write(head + "const ITEMS = " + lit + ";\n\n" + funcs + "\n" + body)
    print(len(items), "print items ->", FS_OUT, "%.0f KB" % (os.path.getsize(FS_OUT) / 1024))


# ============================================================================= post processing
def read_stl(path):
    import numpy as np
    raw = open(path, "rb").read()
    n = struct.unpack("<I", raw[80:84])[0] if len(raw) > 84 else -1
    if len(raw) == 84 + 50 * n:
        rec = np.frombuffer(raw, dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]), offset=84, count=n)
        return rec["v"].astype(float).copy()
    nums = re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", raw)
    if not nums:
        raise SystemExit("not an STL: " + path)
    return np.array(nums, float).reshape(-1, 3, 3)


def write_stl(path, tri):
    import numpy as np
    rec = np.zeros(len(tri), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    L = np.linalg.norm(nrm, axis=1)
    rec["n"] = nrm / np.where(L > 0, L, 1)[:, None]
    rec["v"] = tri
    with open(path, "wb") as f:
        f.write(b"Pulsar V2.3 print part (mm)".ljust(80, b" ") + struct.pack("<I", len(tri)) + rec.tobytes())


def mesh_report(tri):
    """(open edges, shells, volume mm3)"""
    import numpy as np
    key = np.round(tri.reshape(-1, 3), 3)
    _, idx = np.unique(key, axis=0, return_inverse=True)
    f = idx.reshape(-1, 3)
    edges = collections.Counter()
    for a, b, c in f:
        for u, v in ((a, b), (b, c), (c, a)):
            if u != v:
                edges[(u, v) if u < v else (v, u)] += 1
    open_edges = sum(1 for v in edges.values() if v != 2)
    parent = list(range(idx.max() + 1))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for a, b, c in f:
        parent[find(b)] = find(a); parent[find(c)] = find(a)
    shells = len({find(i) for i in set(f.ravel())})
    vol = float(np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])).sum() / 6)
    return open_edges, shells, vol


def rotation_down(d):
    """rotation that turns direction d into -Z"""
    import numpy as np
    a = np.array(d, float); a /= np.linalg.norm(a)
    b = np.array((0.0, 0.0, -1.0))
    v = np.cross(a, b); c = float(a @ b)
    if np.linalg.norm(v) < 1e-9:
        return np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)


def square_up(tri):
    """spin around Z so that the footprint's bounding rectangle is smallest and its long side runs along X"""
    import numpy as np
    from shapely.geometry import MultiPoint
    P = np.unique(np.round(tri.reshape(-1, 3)[:, :2], 3), axis=0)
    hull = np.array(MultiPoint(P).convex_hull.exterior.coords)
    best = None
    angles = [0.0] + [math.atan2(*(hull[i + 1] - hull[i])[::-1]) for i in range(len(hull) - 1)]
    for a in angles:
        c, s = math.cos(-a), math.sin(-a)
        Q = hull @ np.array([[c, s], [-s, c]])
        w, h = np.ptp(Q, axis=0)
        score = round(w * h, 1)
        if best is None or score < best[0] - 0.5:
            best = (score, c, s, w, h)
    _, c, s, w, h = best
    R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    if h > w + 1e-6:
        R = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]]) @ R
    return R


CLASS = {"A": "6 стенок, 60–80 % гироид", "A100": "100 %", "B": "4 стенки, 40 %", "C": "3 стенки, 20 %"}


def post():
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    items = json.load(open(os.path.join(PRINT, "items.json"), encoding="utf-8"))
    errors, rows, shots = [], [], []
    pair_xf = {}

    def folder(mat):
        d = os.path.join(DST, mat)
        os.makedirs(d, exist_ok=True)
        return d

    def finish(file, mat, tri, expect_shells=1):
        lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
        size = hi - lo
        op, shells, vol = mesh_report(tri)
        if op:
            errors.append("%s: %d open edges" % (file, op))
        if expect_shells and shells != expect_shells:
            errors.append("%s: %d separate bodies" % (file, shells))
        if vol <= 0:
            errors.append("%s: volume %.0f" % (file, vol))
        if max(size) > BED:
            errors.append("%s: %.0f x %.0f x %.0f does not fit the A1" % ((file,) + tuple(size)))
        return size, vol

    def place(file, mat, qty, tri):
        name = "%s_x%d.stl" % (file, qty)
        write_stl(os.path.join(folder(mat), name), tri)
        return name

    for it in items:
        src = os.path.join(RAW, it["file"] + ".stl")
        if not os.path.exists(src):
            errors.append(it["file"] + ": no exported STL")
            continue
        tri = read_stl(src)
        if it["pair"] and it["pair"] in pair_xf:          # digits keep the transform of their sign plate
            R, shift = pair_xf[it["pair"]]
            tri = tri @ R.T - shift
        else:
            R = rotation_down(it["down"])
            tri = tri @ R.T
            S = square_up(tri)
            tri = tri @ S.T
            R = S @ R
            lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
            shift = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
            tri = tri - shift
            if it["pair"]:
                pair_xf[it["pair"]] = (R, shift)
        size, vol = finish(it["file"], it["mat"], tri, expect_shells=None if it["texts"] else 1)
        name = place(it["file"], it["mat"], it["qty"], tri)
        rows.append(dict(it, name=name, size=size, vol=vol))
        shots.append((it["mat"], it["file"], it["qty"], tri, size))

    # ready-made files from earlier work: camera mount (same geometry as the model) and Gecko wheels
    docs = os.path.join(ROOT, "docs")
    extra = [
        ("PLA", "P11_camera_lid", 1, "Крышка камеры", "B", os.path.join(docs, "Camera_mount_STL", "Camera_cradle_lid_PETG.stl"), "плашмя"),
        ("PETG", "S01_standoff_40mm", 4, "ЗАПАСНОЕ: стойка M3 40 мм (замена REV-41-1492)", "A", os.path.join(EXTRA, "S01_standoff_40mm.stl"),
         "печатать ТОЛЬКО если не хватает стоек REV; отверстие Ø2.7 насквозь, M3×8 с обоих концов нарезают резьбу сами"),
        ("PETG", "S02_hex_spacer_1p5mm", 8, "ЗАПАСНОЕ: проставка 5 мм hex 1.5 мм (замена REV-41-1325)", "A100", os.path.join(EXTRA, "S02_hex_spacer_1p5mm.stl"),
         "только если не хватает проставок REV; Ø8, отверстие Hex 5.2"),
        ("PETG", "S03_hex_spacer_3mm", 4, "ЗАПАСНОЕ: проставка 5 мм hex 3 мм (замена REV-41-1324)", "A100", os.path.join(EXTRA, "S03_hex_spacer_3mm.stl"),
         "только если не хватает проставок REV"),
        ("PETG", "S04_hex_spacer_15mm", 2, "ЗАПАСНОЕ: проставка 5 мм hex 15 мм (замена REV-41-1323)", "A100", os.path.join(EXTRA, "S04_hex_spacer_15mm.stl"),
         "только если не хватает проставок REV"),
        ("PETG", "G01_gecko_cores_plate_of_28", 1, "Сердечники колёс Gecko (28 шт. одним столом)", "A", os.path.join(docs, "Gecko_30A_cores_x28_PETG.stl"), ""),
        ("PLA", "P04_robot_sign_flip_body", 2, "Табличка ROBOT SIGN двусторонняя (красная / синяя)", "C", os.path.join(EXTRA, "P04_robot_sign_flip_body.stl"),
         "одна сторона красная, другая синяя (смена цвета филамента, v2_sign_flip.py)"),
        ("PLA", "P05_robot_sign_flip_digits_white", 4, "Вставки цифр 38924 (белые)", "C", os.path.join(EXTRA, "P05_robot_sign_flip_digits_white.stl"),
         "белый PLA, вклеить в карманы с двух сторон"),
    ]
    mould = os.path.join(docs, "Gecko_30A_mould_STL")
    for f, q in (("01_Base_plate_x1", 1), ("02_Ring_half_A_x1", 1), ("03_Ring_half_B_x1", 1), ("04_Spoke_insert_x9", 9), ("05_Cap_x1", 1)):
        extra.append(("PLA", "G1%s_mould_%s" % (f[1], f[3:].rsplit("_x", 1)[0]), q, "Форма Gecko: " + f[3:].rsplit("_x", 1)[0], "B",
                      os.path.join(mould, f + ".stl"), "форма под силикон, слой 0.12–0.16"))
    for mat, file, qty, ru, cls, src, note in extra:
        tri = read_stl(src)
        lo, hi = tri.reshape(-1, 3).min(0), tri.reshape(-1, 3).max(0)
        tri = tri - np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]])
        size, vol = finish(file, mat, tri, expect_shells=None)
        name = place(file, mat, qty, tri)
        rows.append(dict(file=file, ru=ru, mat=mat, qty=qty, cls=cls, note=note, name=name, size=size, vol=vol))
        shots.append((mat, file, qty, tri, size))

    for mat in ("PETG", "PLA"):
        group = sorted((s for s in shots if s[0] == mat), key=lambda s: s[1])
        cols = 6
        rws = math.ceil(len(group) / cols)
        fig = plt.figure(figsize=(3.4 * cols, 3.2 * rws))
        for k, (_, file, qty, tri, size) in enumerate(group, 1):
            ax = fig.add_subplot(rws, cols, k, projection="3d")
            t = tri if len(tri) < 12000 else tri[:: max(1, len(tri) // 12000)]
            n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
            light = np.clip(n @ np.array([0.35, -0.5, 0.8]), 0, 1) * 0.6 + 0.35
            base = np.array([0.48, 0.25, 0.89]) if mat == "PETG" else np.array([0.95, 0.55, 0.15])
            ax.add_collection3d(Poly3DCollection(t, facecolors=np.clip(base * light[:, None] * 1.25, 0, 1), linewidths=0))
            m = max(size[0], size[1], size[2]) / 2
            ax.set_xlim(-m, m); ax.set_ylim(-m, m); ax.set_zlim(0, 2 * m); ax.set_box_aspect((1, 1, 1)); ax.view_init(32, -58); ax.set_axis_off()
            ax.set_title("%s  ×%d\n%.0f × %.0f × %.0f мм" % (file, qty, *size), fontsize=8)
        fig.suptitle("Pulsar V2.4 — %s, как лежит на столе" % mat, fontsize=15, weight="bold")
        fig.tight_layout(rect=(0, 0, 1, 1 - 0.45 / (3.2 * rws)))
        fig.savefig(os.path.join(DST, "Обзор %s.png" % mat), dpi=85)
        plt.close(fig)
    readme(rows)
    json.dump([dict(file=r["file"], name=r["name"], ru=r["ru"], mat=r["mat"], qty=r["qty"], cls=r["cls"], note=r["note"], size=[float(x) for x in r["size"]], vol=float(r["vol"]))
               for r in rows], open(os.path.join(PRINT, "rows.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in sorted(rows, key=lambda r: (r["mat"], r["name"])):
        print("%-4s %-46s %5.0f x %4.0f x %4.0f" % (r["mat"], r["name"], *r["size"]))
    print(len(rows), "STL |", "ERRORS:", errors if errors else "none")
    sys.exit(1 if errors else 0)


def readme(rows):
    L = ["# 3D печать FTC — Pulsar V2.4, принтер Bambu Lab A1 (256 × 256 × 256 мм)", "",
         "Все STL в миллиметрах и уже повёрнуты так, как должны лежать на столе. Суффикс `_x4` — напечатать 4 штуки.", "",
         "Робот собирается только из набора REV FTC Starter Kit V3.1, этих печатных деталей и уже вырезанной фанеры: покупать ничего не нужно.", "",
         "**Изменение 29.11.2026: `P03_sign_holder_back_B`, `P03_sign_holder_spacer_B`, `P03_sign_holder_lip_B`** — у рамки таблички появилось углубление Ø6 под головку винта "
         "выключателя (задний слой и U-распорка) и маленький прилив в этом месте. Если старые части уже напечатаны: перепечатайте эти три файла (по 2 шт.) "
         "или просверлите Ø6 в заднем слое и распорке правой рамки по отверстию выключателя.", "",
         "## Что не влезало на стол и разрезано", "",
         "| Деталь | Было | Стало |", "| :-- | :-- | :-- |",
         "| Лоток кабеля турели | 320 × 273 мм | 3 дуги (P01) |",
         "| Держатель таблички, 3 слоя × 2 стороны | 271 × 90 мм | каждый слой из 2 частей, стыки смещены (P03) |",
         "| Клин совка Garden | 308 мм | 2 половины по 154 мм (M02) |", "",
         "**Изменение 02.12.2026 — только набор REV + печать (V2.6).** Новые: `T01A`/`T01B` (обойма кольца из двух частей, кольцо скольжения без шариков), "
         "`T03` с внутренним бортиком, `M04` Ø10 с гнёздами под гайки (вместо винтов M3×75/80), `T14` 1.6 мм, `M08` звёздочки 10T. "
         "Удалены: `T01_ring_stator`, `T02_ring_ball_plug`, `T05_pinion_thrust_washer` (вместо неё проставки REV 3 + 1.5 мм). "
         "Уже напечатанные старые `T01`, `T02`, `T03`, `M04`, `T14` не подходят — печатать новые.", "",
         "Впритык, но влезают: табличка 245 мм (P04), кабель-канал L 235 мм (P02), ротор турели Ø228 (T03). "
         "Для них не включать широкий brim и ставить деталь по центру стола.", ""]
    for mat, title in (("PETG", "PETG — механика и нагруженные детали"), ("PLA", "PLA — обычные детали")):
        L += ["## " + title, "", "| Файл | Деталь | Кол-во | Габарит на столе, мм | Стенки / заполнение | Примечание |", "| :-- | :-- | :-: | :-- | :-- | :-- |"]
        for r in sorted((r for r in rows if r["mat"] == mat), key=lambda r: r["name"]):
            L.append("| `%s/%s` | %s | %d | %.0f × %.0f × %.0f | %s | %s |" % (mat, r["name"], r["ru"], r["qty"], *r["size"], CLASS[r["cls"]], r["note"]))
        L.append("")
    L += ["## Настройки печати", "",
          "- Слой 0.2 мм, сопло 0.4 (шестерни T03 / T04 можно 0.16).",
          "- **PETG** на A1: профиль Bambu PETG, пластину Textured PEI, перед печатью просушить пруток.",
          "- **PLA**: стандартный профиль. Камерный кронштейн стоит рядом с моторами шутера: если корпус турели греется на солнце или в машине, напечатайте его из PETG.",
          "- Первым напечатайте T04 (шестерня) и T09 (колонна): проверить, как садятся вал 5 мм hex и винт M3.", "",
          "## Сборка кольца турели (V2.6, без шариков)", "",
          "1. Положить нижнее кольцо T01A на деку (отверстия совпадают с 8 отверстиями деки).",
          "2. Надеть ротор T03 бортиком вниз: он лежит на T01A.",
          "3. Вставить верхнюю часть T01B буртиком вниз внутрь бортика ротора.",
          "4. 8 винтов M3×20 сверху через T01B, T01A и деку, гайки M3 nyloc снизу. Два винта на 67.5° и 112.5° проходят ещё и через фланец T15.",
          "5. Пока винты не затянуты, прижать шестерню T04 к венцу через полоску бумаги и затянуть: отверстия деки под M4, обойму можно сдвинуть на 0.5 мм.",
          "6. Ротор должен вращаться рукой без заеданий. Можно натереть трущиеся поверхности графитом (простой карандаш).", "",
          "## Крепление узлов V2.4", "",
          "- **Core Hex:** 6 × M3×11 (M3×16 из набора, спилить 5 мм) сверху деки через проставку T14 в резьбу мотора; подшипник деки фланцем вниз.",
          "- **Затвор:** серво в T15 четырьмя M3×8; двойной рычаг REV-41-1820 на шлиц (затянуть центральный винт до установки лопатки); лопатка T16 двумя M3×8. "
          "Ход серво 90°: закрыто — лопатка поперёк шахты, открыто — повёрнута вперёд.",
          "- **Правая ось Garden:** M07 двумя M3×8 к боковине снаружи; ось — M3×35 в кусочке хирургической трубки REV через рычаг, кронштейн и боковину, гайка nyloc снаружи, не перетягивать.",
          "- **Клипсы хабов:** M3×16 снаружи сзади через панель в отверстие клипсы.", "",
          "## Не печатается", "", "Веб-камера, фанерные детали (см. «Фанера FTC»). Силикон 30A для колёс Gecko заливается в форму G1x.", "",
          "Папку собирает `python cad/tools/v2_print.py post` — руками файлы не править."]
    open(os.path.join(DST, "ПРОЧТИ.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


if __name__ == "__main__":
    {"build": build, "post": post}[sys.argv[1]]()
