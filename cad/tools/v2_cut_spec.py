# -*- coding: utf-8 -*-
"""Pulsar V2.4 - plywood cutting specification (ТЗ for the laser workshop) + plywood processing guide (Russian PDF).

Inputs : export/v2/design.json (exact flat outlines = the DXF geometry), export/v2/dxf/*.dxf,
         export/manual/raw/final.png + export/manual/img/kit_*.jpg (real Onshape renders for the overview).
Outputs: docs/Pulsar_V2.4_TZ_lazernaya_rezka_fanery.pdf
         export/v2/dxf/nesting/*.dxf (sheet layouts), export/v2/dxf/test/*.dxf (fit-test coupons)
         export/cutspec/pages/page-XX.png (for visual QA)
Usage  : python cad/tools/v2_cut_spec.py
"""
import html, json, math, os, re, shutil, subprocess, sys, collections, datetime
import numpy as np
from shapely.geometry import Polygon, box as sbox, Point
from shapely import affinity

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
D = json.load(open(os.path.join(ROOT, "export", "v2", "design.json")))
OUT = os.path.join(ROOT, "export", "cutspec")
PAGES = os.path.join(OUT, "pages")
NEST = os.path.join(ROOT, "export", "v2", "dxf", "nesting")
TEST = os.path.join(ROOT, "export", "v2", "dxf", "test")
for d_ in (OUT, PAGES, NEST, TEST):
    os.makedirs(d_, exist_ok=True)
PDF = os.path.join(ROOT, "docs", "Pulsar_V2.4_TZ_lazernaya_rezka_fanery.pdf")
E = html.escape
ACC = "#6A34D6"

# ----------------------------------------------------------------------------- parts
META = [  # (design name, id, russian name, where it goes)
    ("Outer side plate L (4 mm plywood)", "Ф4-01", "Наружная боковина L", "левый борт, крепится к швеллеру Strafer"),
    ("Outer side plate R (4 mm plywood)", "Ф4-02", "Наружная боковина R", "правый борт, карман выключателя"),
    ("Inner plate L (4 mm plywood)", "Ф4-03", "Внутренняя пластина L", "подшипники роликов интейка"),
    ("Inner plate R (4 mm plywood)", "Ф4-04", "Внутренняя пластина R", "подшипники роликов, мотор интейка"),
    ("Turret deck (4 mm plywood)", "Ф4-05", "Дека турели", "кольцо турели; 6 отв. Ø3.4 вокруг подшипника шестерни зенковать сверху под потай M3"),
    ("Turret plate (4 mm plywood)", "Ф4-06", "Поворотная плита R108", "вращается вместе с турелью"),
    ("Shooter cheek L (4 mm plywood)", "Ф4-07", "Щека шутера L", "подшипники маховика"),
    ("Shooter cheek R (4 mm plywood)", "Ф4-08", "Щека шутера R", "подшипники маховика"),
    ("Rear electronics panel (4 mm plywood)", "Ф4-09", "Задняя панель-рама", "держит Control Hub и Expansion Hub"),
    ("Battery shelf (4 mm plywood)", "Ф4-10", "Полка батареи", "к поперечинам Strafer"),
    ("Garden arm L (4 mm plywood)", "Ф4-11", "Рычаг Garden L", "передний подбиратель"),
    ("Garden arm R (4 mm plywood)", "Ф4-12", "Рычаг Garden R", "передний подбиратель"),
    ("Garden sweeper bar (4 mm plywood)", "Ф4-13", "Перекладина Garden", "передний подбиратель"),
    ("Ramp plate (4 mm plywood)", "Ф4-14", "Плита рампы", "наклонный желоб под шарики"),
    ("Corridor wall L (4 mm plywood)", "Ф4-15", "Стенка коридора L", "направляющая шарика"),
    ("Corridor wall R (4 mm plywood)", "Ф4-16", "Стенка коридора R", "направляющая шарика, паз затвора"),
    ("Ramp skin (1.5 mm plywood)", "Ф1-01", "Накладка рампы", "клеится на плиту рампы"),
    ("Bend wall (1.5 mm plywood)", "Ф1-02", "Стенка изгиба (развёртка)", "гнётся по радиусу R90, прорези под ролики"),
    ("Inner guide (1.5 mm plywood)", "Ф1-03", "Внутренняя направляющая (развёртка)", "гнётся по радиусу, внутренняя стенка желоба"),
    ("Hood liner (1.5 mm plywood)", "Ф1-04", "Вкладыш капюшона (развёртка)", "клеится на внутреннюю дугу капюшона"),
]
KIT_IMG = {"Ф4-01": "kit_outer", "Ф4-02": "kit_outer", "Ф4-03": "kit_inner", "Ф4-04": "kit_inner", "Ф4-05": "kit_deck", "Ф4-06": "kit_tplate",
           "Ф4-07": "kit_cheek", "Ф4-08": "kit_cheek", "Ф4-09": "kit_rear", "Ф4-10": "kit_shelf", "Ф4-11": "kit_garm", "Ф4-12": "kit_garm",
           "Ф4-13": "kit_gbar", "Ф4-14": "kit_ramp", "Ф4-15": "kit_corr", "Ф4-16": "kit_corr", "Ф1-01": "kit_rskin", "Ф1-02": "kit_bend", "Ф1-03": "kit_bend", "Ф1-04": "kit_liner"}
PL = {p["name"]: p for p in D["data"]["plates"]}
# developed flat blanks of the bent parts (not extruded plates in the model)
for _nm, _b in D["report"]["blanks"].items():
    _o = sbox(0, 0, _b["w"], _b["h"]); _o = _o
    from shapely.ops import unary_union as _uu
    for _s in _b["slots"]:
        _o = _o.difference(sbox(*_s))
    _o = max(_o.geoms, key=lambda g: g.area) if _o.geom_type != "Polygon" else _o
    PL[_nm] = dict(kind="plywood1.5", outline=[list(q) for q in list(_o.exterior.coords)[:-1]], holes=[list(map(list, list(i.coords)[:-1])) for i in _o.interiors])
_L, _Wd = D["report"]["hood"]["liner_blank"]
PL["Hood liner (1.5 mm plywood)"] = dict(kind="plywood1.5", outline=[[0, 0], [_L, 0], [_L, _Wd], [0, _Wd]], holes=[])


def fname(name):
    if "Bend wall" in name or "Inner guide" in name:
        b = D["report"]["blanks"][name]; name += " flat blank %.1f x %.0f" % (b["h"], b["w"])
    elif "Hood liner" in name:
        name += " flat blank %.1f x %.0f" % tuple(D["report"]["hood"]["liner_blank"])
    return re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_") + ".dxf"


def loop_xy(loop):
    return [(q[0], q[1]) for q in loop]


PARTS = []
for dn, pid, ru, where in META:
    p = PL[dn]
    outer = Polygon(loop_xy(p["outline"])).buffer(0)
    holes = [Polygon(loop_xy(h)).buffer(0) for h in p["holes"]]
    x0, y0, x1, y1 = outer.bounds
    # hole classification
    cls = collections.Counter(); feats = []
    for g in holes:
        hx0, hy0, hx1, hy1 = g.bounds; w, h = hx1 - hx0, hy1 - hy0
        if abs(w - h) < 0.35 and abs(g.area / (math.pi * w * w / 4) - 1) < 0.06:
            dd = round(w, 1)
            if 9.0 <= dd <= 9.3:
                kind, label = "bear", "Ø9.1 подшипник"
            elif abs(dd - 3.4) < 0.15:
                kind, label = "m3", "Ø3.4 винт M3"
            elif abs(dd - 4.3) < 0.15:
                kind, label = "m4", "Ø4.3 винт M4"
            else:
                kind, label = "round", "Ø%.1f отверстие" % dd
        elif abs(g.area / (w * h) - 1) < 0.03 and min(w, h) < 6.5 and abs(min(w, h) - 4.2) < 0.15 and p["kind"] != "plywood1.5":
            kind, label = "slot", "паз %.1f×%.1f шип" % (min(w, h), max(w, h))
        elif max(w, h) > 60 or abs(g.area / (w * h) - 1) < 0.08:
            kind, label = "win", "окно %.0f×%.0f" % (w, h)
        else:
            kind, label = "pocket", "облегчение"
        cls[label] += 1
        feats.append((kind, g))
    cut_len = outer.exterior.length + sum(g.exterior.length for g in holes)
    PARTS.append(dict(dn=dn, id=pid, ru=ru, where=where, t={"plywood6": 4, "plywood4": 4, "plywood1.5": 1.5}[p["kind"]], file=fname(dn),
                      outer=outer, holes=holes, feats=feats, cls=cls, w=x1 - x0, h=y1 - y0, bounds=(x0, y0, x1, y1),
                      area=Polygon(outer.exterior.coords).area - sum(g.area for g in holes), cut=cut_len, raw=p))
for P in PARTS:
    assert os.path.exists(os.path.join(ROOT, "export", "v2", "dxf", P["file"])), P["file"]


# ----------------------------------------------------------------------------- DXF writer
def dxf_doc(entities):
    L = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", "4"]
    for name, col in (("CUT_OUTER", 1), ("CUT_INNER", 5), ("SHEET_NOT_CUT", 8), ("LABEL_NOT_CUT", 3)):
        L += ["0", "LAYER", "2", name, "70", "0", "62", str(col), "6", "CONTINUOUS"]
    L += ["0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
    for e in entities:
        if e[0] == "poly":
            _, layer, pts = e
            L += ["0", "POLYLINE", "8", layer, "66", "1", "70", "1"]
            for x, y in pts:
                L += ["0", "VERTEX", "8", layer, "10", "%.3f" % x, "20", "%.3f" % y]
            L += ["0", "SEQEND"]
        else:
            _, layer, x, y, hgt, txt = e
            L += ["0", "TEXT", "8", layer, "10", "%.3f" % x, "20", "%.3f" % y, "40", "%.2f" % hgt, "1", txt]
    L += ["0", "ENDSEC", "0", "EOF"]
    return "\n".join(L) + "\n"


def ring_pts(g):
    return list(g.exterior.coords)[:-1]


# ----------------------------------------------------------------------------- test coupons
def coupon(t):
    W, H = 110.0, 50.0
    o = sbox(0, 0, W, H)
    holes = []
    for (cx, cy, dd) in ((12, 38, 9.1), (28, 38, 9.1), (44, 38, 4.3), (56, 38, 3.4)):
        holes.append(Point(cx, cy).buffer(dd / 2, quad_segs=24))
    holes.append(sbox(10, 9, 40.2, 13.2))          # 30.2 x 4.2 tab slot (side plates)
    holes.append(sbox(10, 20, 34.2, 24.2))         # 24.2 x 4.2 tab slot (deck / turret plate / cheeks)
    ents = [("poly", "CUT_OUTER", ring_pts(o))] + [("poly", "CUT_INNER", ring_pts(g)) for g in holes]
    fn = "TEST_coupon_4_mm_plywood.dxf"
    open(os.path.join(TEST, fn), "w").write(dxf_doc(ents))
    return dict(t=t, W=W, H=H, outer=o, holes=holes, file=fn)


COUPONS = [coupon(4)]


# ----------------------------------------------------------------------------- nesting (skyline, 0/90 deg)
GAP, MARGIN = 6.0, 10.0
SHEETS = {4: (1500.0, 750.0), 1.5: (600.0, 450.0)}


def skyline_pack(items, W, H):
    """items: list of (key, w, h); returns {key: (x, y, rotated)} or None"""
    sky = [(0.0, 0.0, W)]                                   # segments (x, y, width)
    placed = {}
    for key, w, h in sorted(items, key=lambda it: -max(it[1], it[2]) * min(it[1], it[2])):
        best = None
        for rot in (False, True):
            ww, hh = (h, w) if rot else (w, h)
            for i in range(len(sky)):
                x = sky[i][0]
                if x + ww > W + 1e-6:
                    continue
                y = 0.0; j = i; span = 0.0
                while span < ww - 1e-6 and j < len(sky):
                    y = max(y, sky[j][1]); span += sky[j][2]; j += 1
                if span < ww - 1e-6 or y + hh > H + 1e-6:
                    continue
                score = (y + hh, x)
                if best is None or score < best[0]:
                    best = (score, x, y, ww, hh, rot)
        if best is None:
            return None
        _, x, y, ww, hh, rot = best
        placed[key] = (x, y, rot)
        new = []
        for (sx, sy, sw) in sky:                            # raise skyline over [x, x+ww]
            a, b = sx, sx + sw
            if b <= x or a >= x + ww:
                new.append((sx, sy, sw)); continue
            if a < x:
                new.append((a, sy, x - a))
            if b > x + ww:
                new.append((x + ww, sy, b - (x + ww)))
        new.append((x, y + hh, ww))
        new.sort()
        merged = []
        for s in new:
            if merged and abs(merged[-1][1] - s[1]) < 1e-6 and abs(merged[-1][0] + merged[-1][2] - s[0]) < 1e-6:
                merged[-1] = (merged[-1][0], merged[-1][1], merged[-1][2] + s[2])
            else:
                merged.append(s)
        sky = merged
    return placed


NESTS = []
for t in (4, 1.5):
    W, H = SHEETS[t]
    group = [P for P in PARTS if P["t"] == t]
    cps = [c for c in COUPONS if c["t"] == t]
    cp = cps[0] if cps else None
    items = [(P["id"], P["w"] + GAP, P["h"] + GAP) for P in group] + ([("TEST", cp["W"] + GAP, cp["H"] + GAP)] if cp else [])
    pl = skyline_pack(items, W - 2 * MARGIN + GAP, H - 2 * MARGIN + GAP)
    assert pl is not None, "nesting failed for %d mm" % t
    ents = [("poly", "SHEET_NOT_CUT", [(0, 0), (W, 0), (W, H), (0, H)])]
    placed = []
    used_h = 0.0
    for key, (x, y, rot) in pl.items():
        if key == "TEST":
            geo_o, geo_h, b = cp["outer"], cp["holes"], cp["outer"].bounds; pid = "Ф%d-Т" % t
        else:
            P = [q for q in group if q["id"] == key][0]
            geo_o, geo_h, b = P["outer"], P["holes"], P["bounds"]; pid = key

        def tf(g):
            g = affinity.translate(g, -b[0], -b[1])
            if rot:
                g = affinity.rotate(g, 90, origin=(0, 0))
                g = affinity.translate(g, b[3] - b[1], 0)
            return affinity.translate(g, MARGIN + x, MARGIN + y)
        o2 = tf(geo_o); h2 = [tf(g) for g in geo_h]
        ents.append(("poly", "CUT_OUTER", ring_pts(o2)))
        ents += [("poly", "CUT_INNER", ring_pts(g)) for g in h2]
        c = o2.representative_point()
        ents.append(("text", "LABEL_NOT_CUT", c.x - 8, c.y, 6.0, pid.replace("Ф", "F").replace("Т", "T")))
        placed.append(dict(id=pid, outer=o2, holes=h2, rot=rot))
        used_h = max(used_h, o2.bounds[3])
    fn = "RASKROY_%s_mm_plywood_list_%dx%d.dxf" % (("%g" % t).replace(".", "_"), W, H)
    open(os.path.join(NEST, fn), "w").write(dxf_doc(ents))
    NESTS.append(dict(t=t, W=W, H=H, placed=placed, file=fn, used=used_h + MARGIN))


# ----------------------------------------------------------------------------- SVG drawing helpers
COL = {"bear": "#D0021B", "slot": "#1F5FD1", "m3": "#111", "m4": "#111", "round": "#111", "win": "#111", "pocket": "#111"}


def path_d(g, tx):
    pts = [tx(x, y) for x, y in list(g.exterior.coords)]
    return "M" + " L".join("%.2f,%.2f" % p for p in pts) + " Z"


def part_svg(P, bw, bh, dims=True, highlight=True, label=None):
    x0, y0, x1, y1 = P["bounds"] if "bounds" in P else P["outer"].bounds
    pad_l, pad_b, pad_r, pad_t = (14.0, 13.0, 4.0, 4.0) if dims else (2, 2, 2, 2)
    k = min((bw - pad_l - pad_r) / (x1 - x0), (bh - pad_t - pad_b) / (y1 - y0))
    ox = pad_l + ((bw - pad_l - pad_r) - (x1 - x0) * k) / 2
    oy = pad_t + ((bh - pad_t - pad_b) - (y1 - y0) * k) / 2

    def tx(x, y):
        return (ox + (x - x0) * k, oy + (y1 - y) * k)
    d = path_d(P["outer"], tx) + " " + " ".join(path_d(g, tx) for g in P["holes"])
    s = ['<path d="%s" fill="#C9B79C" fill-rule="evenodd" stroke="#111" stroke-width="0.25"/>' % d]
    if highlight:
        for kind, g in P.get("feats", []):
            if kind in ("bear", "slot"):
                s.append('<path d="%s" fill="none" stroke="%s" stroke-width="0.55"/>' % (path_d(g, tx), COL[kind]))
                if kind == "bear":
                    c = g.centroid; cx, cy = tx(c.x, c.y)
                    s.append('<circle cx="%.2f" cy="%.2f" r="2.6" fill="none" stroke="#D0021B" stroke-width="0.3"/>' % (cx, cy))
    if dims:
        ax, ay = tx(x0, y0); bx, by = tx(x1, y1)
        yb = ay + 7.0
        s.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#111" stroke-width="0.25" marker-start="url(#a)" marker-end="url(#a)"/>' % (ax, yb, bx, yb))
        s.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#999" stroke-width="0.15"/>' % (ax, ay + 1, ax, yb + 1.5))
        s.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#999" stroke-width="0.15"/>' % (bx, ay + 1, bx, yb + 1.5))
        s.append('<text x="%.2f" y="%.2f" font-size="3.4" text-anchor="middle" font-weight="700" fill="#111" stroke="#fff" stroke-width="0.8" paint-order="stroke">%.1f мм</text>' % ((ax + bx) / 2, yb - 1.0, x1 - x0))
        xl = ax - 7.0
        s.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#111" stroke-width="0.25" marker-start="url(#a)" marker-end="url(#a)"/>' % (xl, ay, xl, by))
        s.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#999" stroke-width="0.15"/>' % (ax - 1, ay, xl - 1.5, ay))
        s.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#999" stroke-width="0.15"/>' % (ax - 1, by, xl - 1.5, by))
        s.append('<text transform="translate(%.2f,%.2f) rotate(-90)" font-size="3.4" text-anchor="middle" font-weight="700" fill="#111" stroke="#fff" stroke-width="0.8" paint-order="stroke">%.1f мм</text>' % (xl - 1.2, (ay + by) / 2, y1 - y0))
    defs = '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#111"/></marker></defs>'
    return '<svg viewBox="0 0 %.1f %.1f" width="%.1fmm" height="%.1fmm">%s%s</svg>' % (bw, bh, bw, bh, defs, "".join(s))


def nest_svg(N, bw):
    k = bw / N["W"]; bh = N["H"] * k

    def tx(x, y):
        return (x * k, (N["H"] - y) * k)
    s = ['<rect x="0" y="0" width="%.2f" height="%.2f" fill="#F3EEE5" stroke="#777" stroke-width="0.3" stroke-dasharray="2,1"/>' % (bw, bh)]
    for pp in N["placed"]:
        d = path_d(pp["outer"], tx) + " " + " ".join(path_d(g, tx) for g in pp["holes"])
        s.append('<path d="%s" fill="#C9B79C" fill-rule="evenodd" stroke="#111" stroke-width="0.2"/>' % d)
        c = pp["outer"].representative_point(); cx, cy = tx(c.x, c.y)
        bx0, by0, bx1, by1 = pp["outer"].bounds
        if (bx1 - bx0) * k < 14:                            # narrow part: vertical label along it
            cx = ((bx0 + bx1) / 2) * k; cy = (N["H"] - (by0 + by1) / 2) * k
            s.append('<text transform="translate(%.2f,%.2f) rotate(-90)" font-size="3.0" font-weight="800" text-anchor="middle" fill="%s" stroke="#fff" stroke-width="0.8" paint-order="stroke">%s</text>' % (cx + 1.0, cy, ACC, E(pp["id"])))
        else:
            s.append('<text x="%.2f" y="%.2f" font-size="3.6" font-weight="800" text-anchor="middle" fill="%s" stroke="#fff" stroke-width="0.9" paint-order="stroke">%s</text>' % (cx, cy + 1.2, ACC, E(pp["id"])))
    return '<svg viewBox="0 0 %.1f %.1f" width="%.1fmm" height="%.1fmm">%s</svg>' % (bw, bh, bw, bh, "".join(s))


# ----------------------------------------------------------------------------- overview render with callouts (real Onshape render)
def overview_svg(bw, bh):
    sys.path.insert(0, HERE)
    import v2_manual_render as MRd          # builds exact solids; reuses the manual camera
    import v2_manual_build as MB
    labels = [dict(dn=r"^Outer side plate R", t="Ф4-02 Наружная боковина R", s="фанера 4 мм", q="", side="R"),
              dict(dn=r"^Turret deck", t="Ф4-05 Дека турели", s="фанера 4 мм", q="", side="R"),
              dict(dn=r"^Turret plate", t="Ф4-06 Поворотная плита", s="фанера 4 мм", q="", side="R"),
              dict(dn=r"^Shooter cheek R", t="Ф4-08 Щека шутера R", s="фанера 4 мм", q="", side="R"),
              dict(dn=r"^Garden sweeper bar", t="Ф4-13 Перекладина Garden", s="фанера 4 мм", q="", side="R")]
    alln = [d for d in MRd.DN if not d.startswith("POLLEN")]
    job = MRd.make_job("cutmap", alln, "iso_fr", labels, (), size=(2200, 1700), fill=0.95)
    shutil.copy(os.path.join(ROOT, "export", "manual", "raw", "final.png"), os.path.join(ROOT, "export", "manual", "raw", "cutmap.png"))
    MB.JOBS["cutmap"] = job
    return MB.figure_svg("cutmap", bw, bh, gutter=46)


# ----------------------------------------------------------------------------- pages
PAGES_HTML = []


def page(body, sec):
    PAGES_HTML.append((body, sec))


def build():
    n4 = [P for P in PARTS if P["t"] == 4]; n15 = [P for P in PARTS if P["t"] == 1.5]
    cut15 = sum(P["cut"] for P in n15) / 1000; cut4 = sum(P["cut"] for P in n4) / 1000
    nh4 = sum(len(P["holes"]) for P in n4)
    today = datetime.date.today().strftime("%d.%m.%Y")
    rows = "".join("<tr><td>%s</td><td><b>%s</b></td><td>%s</td><td>%s</td></tr>" % a for a in [
        ("Фанера берёзовая 4 мм (все силовые детали)", "%d деталей + 1 образец" % len(n4), "лист %d × %d мм (или больше)" % SHEETS[4], "≈ %.1f м реза, %d внутр. контуров" % (cut4, nh4)),
        ("Фанера берёзовая гибкая 1.5 мм", "%d детали (развёртки гнутых деталей)" % len(n15), "кусок %d × %d мм (или больше)" % SHEETS[1.5], "≈ %.1f м реза" % cut15)])
    page('''<div class="title">
      <div class="ttop"><span>Team Pulsar <b>#38924</b></span><span>FTC 2026–2027 BIOBUZZ™</span></div>
      <h1>Техническое задание<br/>на лазерную резку фанеры</h1>
      <div class="tsub">Робот Pulsar V2.4 (Turret Edition) — детали корпуса и турели</div>
      <table class="kv">
        <tr><td>Заказчик</td><td>Команда FTC Pulsar #38924</td></tr>
        <tr><td>Контактное лицо / телефон</td><td class="fill"></td></tr>
        <tr><td>Дата выдачи ТЗ</td><td>%s</td></tr>
        <tr><td>Желаемый срок</td><td class="fill"></td></tr>
        <tr><td>Файлы</td><td>папка <b>DXF</b>: 20 деталей + 1 тестовый образец + 2 файла раскроя (1:1, мм), у каждой детали левый нижний угол габарита = (0; 0)</td></tr>
      </table>
      <h2>Что нужно вырезать</h2>
      <table class="grid"><tr><th>Материал</th><th>Количество</th><th>Заготовка</th><th>Объём</th></tr>%s</table>
      <h2>Главное в трёх пунктах</h2>
      <ol class="big">
        <li><b>Сначала замерьте толщину листа</b> штангенциркулем в 4 точках и вырежьте <b>тестовый образец</b> (стр. 4). Если фанера 4 мм толще 4.15 мм или тоньше 3.85 мм — <b>сообщите нам до резки</b>: пазы под шипы будут пересчитаны.</li>
        <li><b>Размеры в DXF — номинальные.</b> Включите компенсацию ширины реза (kerf), чтобы отверстия получились в размер. Особенно важны отверстия <span class="red">Ø9.1</span> под подшипники и пазы <span class="blue">4.2 мм</span> под шипы.</li>
        <li><b>Ничего не шлифовать и не красить</b> — только аккуратно снять детали с листа и подписать номер (Ф4-01…) карандашом или на малярном скотче.</li>
      </ol>
    </div>''' % (today, rows), "")
    # ---- 2. requirements
    page('''<h1 class="h">1. Требования к материалу и резке</h1>
      <h2>1.1 Материал</h2>
      <ul>
        <li>Фанера <b>берёзовая ФК</b>, сорт 2/2 или лучше (без выпавших сучков на деталях), влажность ≤ 10 %, без коробления (прогиб листа ≤ 2 мм на 1 м).</li>
        <li>Толщины: <b>4 мм</b> (16 деталей) и <b>1.5 мм</b> (4 детали, гибкая берёзовая фанера «авиационная»). Допуск толщины: 4.0 ± 0.15 и 1.5 ± 0.1 мм.</li>
        <li>Клей фанеры не должен «кипеть» под лазером (лазерная фанера / ФК на карбамидном клее). Фанеру ФСФ лучше не использовать — сильный нагар.</li>
      </ul>
      <h2>1.2 Способ резки</h2>
      <ul>
        <li><b>CO₂-лазер</b> (основной вариант). Обдув воздухом (air assist), мощность — минимальная для чистого прореза, чтобы было меньше нагара и конусности.</li>
        <li>Фрезерный ЧПУ — допускается, фреза <b>Ø ≤ 3 мм</b> (внутренние скругления ферм R5). Отверстия Ø3.4 можно сверлить по разметке. Шероховатость кромок — без заусенцев и сколов.</li>
        <li><b>Порядок:</b> сначала все внутренние контуры (слой <b>CUT_INNER</b>), потом наружный контур (<b>CUT_OUTER</b>) — чтобы деталь не сместилась.</li>
        <li><b>Перемычки (tabs) не нужны.</b> Если без них детали падают — перемычки ≤ 0.5 мм, только на наружном контуре, не на отверстиях Ø9.1 и пазах.</li>
      </ul>
      <h2>1.3 Файлы DXF</h2>
      <table class="grid">
        <tr><th>Слой</th><th>Что это</th><th>Резать?</th></tr>
        <tr><td><b>CUT_OUTER</b></td><td>наружный контур детали</td><td>да, последним</td></tr>
        <tr><td><b>CUT_INNER</b></td><td>отверстия, пазы, окна, облегчения ферм</td><td>да, первым</td></tr>
        <tr><td>SHEET_NOT_CUT</td><td>граница листа (только в файлах раскроя)</td><td>нет</td></tr>
        <tr><td>LABEL_NOT_CUT</td><td>номер детали (только в файлах раскроя)</td><td>нет (можно гравировать слабо)</td></tr>
      </table>
      <p class="note">Единицы — миллиметры, масштаб 1:1. Контуры — замкнутые полилинии (окружности аппроксимированы частыми сегментами). Каждый файл детали — одна деталь в её собственной системе координат. Файлы раскроя RASKROY_* — наш вариант раскладки; мастерская может переразложить детали по-своему (поворот разрешён, <b>зеркалить нельзя</b>).</p>
      <h2>1.4 Точность</h2>
      <table class="grid">
        <tr><th>Элемент</th><th>Номинал</th><th>Допуск</th><th>Зачем</th></tr>
        <tr><td class="red"><b>Отверстия под подшипники</b></td><td>Ø9.1</td><td>9.05 … 9.20</td><td>подшипник REV-41-1326 (корпус Ø9.0) вставляется туго, без люфта</td></tr>
                <tr><td class="blue"><b>Пазы под шипы (4 мм)</b></td><td>4.2 × 24.2 / 25.2 / 30.2 / 36.2</td><td>ширина 4.15 … 4.35</td><td>шип из той же фанеры входит от руки, без молотка и без люфта</td></tr>
        <tr><td>Отверстия под винты</td><td>Ø3.4 / Ø4.3</td><td>+0.1 / −0.05</td><td>винты M3 / M4 проходят свободно</td></tr>
        <tr><td>Наружные размеры деталей</td><td>по DXF</td><td>± 0.2 мм</td><td>совпадение с рамой goBILDA Strafer</td></tr>
        <tr><td>Положение отверстий</td><td>по DXF</td><td>± 0.15 мм</td><td>соосность валов в двух пластинах</td></tr>
      </table>''', "Требования")
    # ---- 3. parts table (with real renders)
    trs = []
    for P in PARTS:
        img = "../img/%s.jpg" % KIT_IMG[P["id"]]
        trs.append('<tr><td><b>%s</b></td><td class="thumb"><img src="%s"/></td><td><b>%s</b><br/><span class="sm">%s</span></td><td>%g мм</td><td><b>1</b></td><td>%.0f × %.0f</td><td class="sm">%s</td></tr>' % (
            P["id"], img, E(P["ru"]), E(P["where"]), P["t"], P["w"], P["h"], E(P["file"])))
    for c in COUPONS:
        trs.append('<tr><td><b>Ф%d-Т</b></td><td class="thumb"></td><td><b>Тестовый образец %d мм</b><br/><span class="sm">проверка посадок до основной резки</span></td><td>%d мм</td><td><b>1</b></td><td>%.0f × %.0f</td><td class="sm">test/%s</td></tr>' % (
            c["t"], c["t"], c["t"], c["W"], c["H"], c["file"]))
    page('<h1 class="h">2. Перечень деталей</h1><p class="note">Все детали — по 1 шт. Детали L и R — <b>разные</b> (отличаются отверстиями), это не зеркальные копии одного файла. Картинки — рендеры из CAD-модели Onshape.</p>'
         '<table class="grid parts"><tr><th>№</th><th></th><th>Деталь / назначение</th><th>Толщ.</th><th>Кол.</th><th>Габарит, мм</th><th>Файл DXF</th></tr>%s</table>' % "".join(trs), "Перечень деталей")
    # ---- 4. test coupons
    csv = []
    for c in COUPONS:
        P = dict(outer=c["outer"], holes=c["holes"], bounds=c["outer"].bounds,
                 feats=[("bear" if abs((g.bounds[2] - g.bounds[0]) - 9.1) < 0.2 else ("slot" if (g.bounds[3] - g.bounds[1]) < 6.5 and (g.bounds[2] - g.bounds[0]) > 20 else "m3"), g) for g in c["holes"]])
        csv.append('<div class="coupon"><div class="ctitle">Ф%d-Т — образец %d мм (%.0f × %.0f мм), файл test/%s</div>%s</div>' % (c["t"], c["t"], c["W"], c["H"], c["file"], part_svg(P, 180, 70)))
    page('''<h1 class="h">3. Тестовый образец — вырезать первым</h1>
      <p>Перед основной резкой вырежьте по одному образцу из каждого листа и проверьте (или пришлите нам фото с замерами):</p>
      %s
      <table class="grid"><tr><th>Проверка</th><th>Как</th><th>Норма</th></tr>
        <tr><td class="red"><b>Ø9.1</b> (2 отверстия)</td><td>штангенциркулем по двум направлениям</td><td>9.05 … 9.20 мм; подшипник REV-41-1326 (если у вас есть) входит туго от пальца</td></tr>
        <tr><td class="blue"><b>Пазы 4.2 × 30.2 и 4.2 × 24.2</b></td><td>вставить в паз край <b>второго образца</b> или обрезок того же листа</td><td>входит от руки, не болтается, не нужно бить</td></tr>
                <tr><td>Ø3.4 / Ø4.3</td><td>винт M3 / M4 или сверло-калибр</td><td>проходит свободно</td></tr>
        <tr><td>Наружный размер</td><td>штангенциркулем</td><td>90.0 × 46.0 и 70.0 × 40.0 ± 0.2 мм</td></tr>
      </table>
      <p class="note">Если пазы тугие — увеличьте компенсацию реза или сообщите фактическую толщину листа: мы пришлём DXF с пересчитанными пазами. Не подгоняйте пазы масштабированием всего файла — это сдвинет отверстия под подшипники.</p>''' % "".join(csv), "Тестовый образец")
    # ---- 5. nesting
    for N in NESTS:
        bw = 186.0
        page('<h1 class="h">4.%d Раскрой — фанера %g мм (лист %d × %d мм)</h1>%s'
             '<p class="note">Файл: <b>nesting/%s</b>. Отступ от края листа %d мм, между деталями %d мм. Используется полоса %d × %d мм. Раскладку можно менять (поворот разрешён, зеркалить нельзя). Номера на рисунке = номера в перечне.</p>' % (
                 {4: 1, 1.5: 2}[N["t"]], N["t"], N["W"], N["H"], nest_svg(N, bw), E(N["file"]), MARGIN, GAP, N["W"], math.ceil(N["used"])), "Раскрой")
    # ---- 6a. summary of exact dimensions
    srows = "".join('<tr><td><b>%s</b></td><td>%s</td><td>%g</td><td><b>%.1f × %.1f</b></td><td>%.0f</td><td>%d</td><td>%.2f</td><td>%.0f</td></tr>' % (
        P["id"], E(P["ru"]), P["t"], P["w"], P["h"], P["area"] / 100.0, len(P["holes"]), P["cut"] / 1000, P["area"] * P["t"] * 0.00068) for P in PARTS)
    page('<h1 class="h">5. Сводная таблица размеров</h1><p class="note">Габарит — размер описывающего прямоугольника детали по DXF (ширина × высота, мм). Все DXF сдвинуты так, что левый нижний угол габарита = (0; 0). Масса — оценка для берёзовой фанеры 680 кг/м³.</p>'
         '<table class="grid parts"><tr><th>№</th><th>Деталь</th><th>Толщ., мм</th><th>Габарит, мм</th><th>Площадь, см²</th><th>Внутр. контуров</th><th>Длина реза, м</th><th>Масса, г</th></tr>%s</table>'
         '<p class="note">Допуски: наружные размеры ± 0.2 мм, положение отверстий ± 0.15 мм (от левого нижнего угла габарита), см. раздел 1.4.</p>' % srows, "Размеры")
    # ---- 6b. one part per page: drawing + exact feature table
    for P in PARTS:
        x0, y0 = P["outer"].bounds[0], P["outer"].bounds[1]
        groups = collections.OrderedDict()
        for kind, g in P["feats"]:
            if kind == "pocket":
                groups.setdefault(("pocket", "облегчение (ферма, рёбра 10–12 мм)", ""), []).append(None)
                continue
            gx0, gy0, gx1, gy1 = g.bounds
            w, h = gx1 - gx0, gy1 - gy0
            c = g.centroid
            if kind in ("bear", "m3", "m4", "round"):
                key = (kind, {"bear": "Ø9.1", "m3": "Ø3.4", "m4": "Ø4.3"}.get(kind, "Ø%.1f" % w), "круглое отверстие")
            elif kind == "slot":
                key = (kind, "%.1f × %.1f" % (max(w, h), min(w, h)), "паз под шип")
            else:
                key = (kind, "%.1f × %.1f" % (w, h), "окно")
            groups.setdefault(key, []).append((c.x - x0, c.y - y0, gx0 - x0, gy0 - y0, w, h))
        order = {"bear": 0, "slot": 1, "win": 2, "m4": 3, "m3": 4, "round": 5, "pocket": 9}
        rows = []
        for (kind, size, what), pts in sorted(groups.items(), key=lambda kv: (order.get(kv[0][0], 6), kv[0][1])):
            if kind == "pocket":
                rows.append('<tr><td>%s</td><td>—</td><td><b>%d</b></td><td class="sm">координаты в DXF (слой CUT_INNER)</td></tr>' % (E(size), len(pts)))
                continue
            if kind in ("bear", "m3", "m4", "round"):
                coords = "; ".join("(%.1f ; %.1f)" % (q[0], q[1]) for q in sorted(pts, key=lambda q: (round(q[1]), q[0])))
            else:
                coords = "; ".join("угол (%.1f ; %.1f), %.1f × %.1f" % (q[2], q[3], q[4], q[5]) for q in sorted(pts, key=lambda q: (round(q[3]), q[2])))
            cls = {"bear": "red", "slot": "blue"}.get(kind, "")
            rows.append('<tr><td class="%s"><b>%s</b> %s</td><td>%s</td><td><b>%d</b></td><td class="sm">%s</td></tr>' % (cls, E(size), E(what), "от угла" if kind in ("slot", "win") else "центр", len(pts), E(coords)))
        page('<h1 class="h">%s</h1><div class="phead"><span class="pid">%s</span><span class="pname">%s</span><span class="pmeta">фанера %g мм · 1 шт. · %s</span></div>'
             '<div class="pdraw1">%s</div>'
             '<div class="kvline"><b>Габарит:</b> %.1f × %.1f мм &nbsp;·&nbsp; <b>Толщина:</b> %g мм &nbsp;·&nbsp; <b>Длина реза:</b> ≈ %.2f м &nbsp;·&nbsp; <b>Назначение:</b> %s</div>'
             '<table class="grid feat"><tr><th>Элемент</th><th>Привязка</th><th>Кол.</th><th>Координаты (X ; Y), мм от левого нижнего угла габарита</th></tr>%s</table>' % (
                 "6. Чертёж и размеры: " + P["id"], P["id"], E(P["ru"]), P["t"], E(P["file"]), part_svg(P, 186, 98), P["w"], P["h"], P["t"], P["cut"] / 1000, E(P["where"]), "".join(rows)), "Чертежи и размеры")
    # ---- 7. delivery / acceptance
    page('''<h1 class="h">6. Приёмка и упаковка</h1>
      <ul>
        <li>Снять детали с листа без ломания — если остались перемычки, подрезать ножом, <b>не выламывать</b> (фанера скалывается по слоям).</li>
        <li>Из окон и облегчений удалить все «выпадыши». Отверстия Ø3.4 должны быть сквозными.</li>
        <li>На каждой детали карандашом (или на малярном скотче) написать номер <b>Ф4-01 … Ф4-16, Ф1-01 … Ф1-04</b>. Не использовать маркер на лицевых сторонах.</li>
        <li>Упаковать <b>плоско</b>, стопкой, крупные детали снизу, переложить бумагой. Не перевязывать стяжкой по узким местам (рычаги Garden, перекладина).</li>
        <li>Передать вместе с остатками листа — обрезки нужны нам для проверки шипов и запасных мелких деталей.</li>
      </ul>
      <h2>Контроль при приёмке (делаем вместе с мастерской)</h2>
      <table class="grid check"><tr><th></th><th>Что проверяем</th></tr>
        <tr><td class="cb"></td><td>Количество: 16 деталей 4 мм + 4 детали 1.5 мм + 1 образец; номера подписаны</td></tr>
        <tr><td class="cb"></td><td>Отверстия Ø9.1: на 4 случайных — подшипник REV-41-1326 входит туго, без люфта</td></tr>
        <tr><td class="cb"></td><td>Пазы: шип деки (Ф4-05) входит в паз боковины (Ф4-01) от руки</td></tr>
        <tr><td class="cb"></td><td>Боковина Ф4-01 прикладывается к швеллеру goBILDA: 8 отверстий Ø4.3 совпадают с сеткой</td></tr>
        <tr><td class="cb"></td><td>Нет сколов на кромках, нет прожогов насквозь, коробление ≤ 1 мм на детали</td></tr>
        <tr><td class="cb"></td><td>Пары L/R совпадают по наружному контуру, если положить одну на другую в одинаковой ориентации (как в файле)</td></tr>
      </table>
      <div class="sign"><div>Сдал (мастерская): ____________________</div><div>Принял (команда): ____________________</div><div>Дата: ____________</div></div>''', "Приёмка")
    # ---- 8. overview (real render)
    page('<h1 class="h">7. Где стоят детали на роботе (для понимания)</h1>%s<p class="note">Рендер готового робота из CAD-модели Onshape. Не видны на рисунке: Ф4-01 (левый борт), Ф4-03/Ф4-04 (внутри корпуса), Ф4-07 (левая щека), Ф4-09 (сзади), Ф4-10 (под батареей), Ф4-11/Ф4-12 (рычаги Garden, по бокам), Ф4-14…Ф4-16 и Ф1-01…Ф1-04 (внутренний желоб, капюшон).</p>' % overview_svg(186, 205), "Справочно")
    # ---- 9-10. processing for the team
    page('''<h1 class="h">8. Что делаем с фанерой после резки (для команды)</h1>
      <div class="steps">
      <div class="st"><div class="sn">1</div><div><b>Приёмка и сортировка.</b> Разложите детали по номерам (стр. 3). Проверьте Ø9.1 подшипником и шип деки в пазу боковины (стр. 18). Отложите обрезки — на них тренируемся шлифовать и красить.</div></div>
      <div class="st"><div class="sn">2</div><div><b>Снять нагар с кромок.</b> Шкурка <b>P180</b> на бруске, лёгкими движениями вдоль кромки; затем <b>P240</b>. Пазы и отверстия Ø9.1 <u>не шлифовать</u> — увеличится зазор. Нагар внутри отверстий Ø3.4 — сверлом Ø3.4 вручную. Пыль — сухой тряпкой (не водой!).</div></div>
      <div class="st"><div class="sn">3</div><div><b>Притупить кромки.</b> Наружные углы уже скруглены R8 в DXF (правило R201). Острые кромки снять шкуркой P240 «на 45°» (фаска 0.5 мм) — чтобы не было заноз и сколов при ударах.</div></div>
      <div class="st"><div class="sn">4</div><div><b>Пробная сборка «на сухую».</b> Без клея и краски: вставьте шипы деки и задней панели в боковины, прикрутите боковины к Strafer, вставьте подшипники и валы роликов. Валы должны крутиться пальцем. Если шип тугой — подшлифуйте <b>шип</b>, а не паз.</div></div>
      <div class="st"><div class="sn">5</div><div><b>Маскировка перед покраской.</b> Малярным скотчем / зубочистками закройте: все отверстия <span class="red">Ø9.1</span>, все пазы и шипы <span class="blue">(торцы и грани)</span>, места прилегания к швеллерам goBILDA. Краска в посадках = подшипник не войдёт.</div></div>
      <div class="st"><div class="sn">6</div><div><b>Покраска / защита.</b> Тёмный графит, матовая аэрозольная эмаль (или акриловая морилка + матовый лак). 1 слой грунта, лёгкая шлифовка P320, 2 тонких слоя краски с сушкой 30–60 мин между слоями. Красить на улице или с вытяжкой, в респираторе. Тонкие слои — без подтёков, иначе фанеру поведёт.</div></div>
      <div class="st"><div class="sn">7</div><div><b>Сушка.</b> Детали сохнут <b>плоско</b> на решётке минимум 12 часов (лучше сутки), затем 1 ночь под ровным грузом (стопка книг через бумагу) — от коробления.</div></div>
      <div class="st"><div class="sn">8</div><div><b>Финальная проверка и сборка.</b> Снимите маскировку, ещё раз проверьте подшипник в Ø9.1 и шипы. Дальше — по «Инструкции по сборке Pulsar V2.4», шаги 2–16.</div></div>
      </div>''', "Обработка фанеры")
    page('''<h1 class="h">9. Частые ошибки и как их избежать</h1>
      <table class="grid"><tr><th>Проблема</th><th>Почему</th><th>Что делать</th></tr>
        <tr><td>Шип не входит в паз</td><td>фанера толще 4.0 мм или краска в пазу</td><td>замерить лист до резки; не красить пазы; подшлифовать шип P180</td></tr>
        <tr><td>Подшипник болтается в Ø9.1</td><td>не включена компенсация реза или паз отшлифован</td><td>тестовый образец; при люфте — тонкий слой эпоксидки на корпус подшипника, ось выставить валом</td></tr>
        <tr><td>Вал роликов заедает</td><td>отверстия в паре пластин не соосны (деталь сдвинулась при резке)</td><td>резать сначала CUT_INNER; при приёмке приложить пары L/R друг к другу</td></tr>
        <tr><td>Скол слоя на тонкой перемычке</td><td>деталь выламывали из листа</td><td>подрезать перемычки ножом; закрепить скол ПВА D3 + струбцина</td></tr>
        <tr><td>Деталь повело после покраски</td><td>толстый слой краски с одной стороны</td><td>красить обе стороны одинаково, тонко; сушить под грузом</td></tr>
        <tr><td>Перепутали L и R</td><td>детали похожи</td><td>номер Ф4-xx на каждой детали; L/R отличаются отверстиями (см. чертежи стр. 8–17)</td></tr>
        <tr><td>Гнутые детали 1.5 мм ломаются при изгибе</td><td>волокна лицевого шпона идут вдоль изгиба, фанера пересушена</td><td>волокна лицевого слоя <b>поперёк</b> оси изгиба; перед гибкой смочить тёплой водой, согнуть по шаблону R90, высушить в форме, затем клеить</td></tr>
      </table>
      <h2>Что ещё не входит в это ТЗ</h2>
      <ul><li>Таблички ROBOT SIGN (красная и синяя, 245 × 80 мм, цифры 38924) печатаем сами из PLA.</li>
          <li>3D-печатные детали PETG — отдельный список (Инструкция по сборке, листы C1/C2).</li></ul>''', "Обработка фанеры")
    # ---- assemble
    N = len(PAGES_HTML)
    out = []
    for k, (body, sec) in enumerate(PAGES_HTML, 1):
        head = "" if k == 1 else '<div class="hdr"><span>Pulsar V2.4 · ТЗ на резку фанеры</span><span>%s</span></div>' % E(sec)
        out.append('<section class="page">%s<div class="content">%s</div><div class="ftr"><span>Team Pulsar #38924 · FTC 2026–2027 BIOBUZZ™</span><span>Стр. %d из %d</span></div></section>' % (head, body, k, N))
    css = open(os.path.join(HERE, "v2_manual.css"), encoding="utf-8").read() + CSS
    doc = '<!doctype html><html lang="ru"><head><meta charset="utf-8"><title>Pulsar V2.4 — ТЗ на лазерную резку фанеры</title><style>%s</style></head><body>%s</body></html>' % (css, "\n".join(out))
    hp = os.path.join(ROOT, "export", "manual", "html", "cutspec.html")     # same folder as the manual (relative image paths)
    open(hp, "w", encoding="utf-8").write(doc)
    return hp


CSS = """
.title h1 { font-size: 28pt; font-weight: 800; line-height: 1.1; margin: 10mm 0 2mm 0; }
.ttop { display: flex; justify-content: space-between; font-size: 14pt; border-bottom: 0.6mm solid #111; padding-bottom: 2mm; }
.tsub { font-size: 14pt; color: #6A34D6; font-weight: 600; margin-bottom: 6mm; }
h1.h { font-size: 17pt; font-weight: 800; margin: 0 0 3mm 0; border-bottom: 0.5mm solid #111; padding-bottom: 1.5mm; }
h2 { font-size: 12.5pt; font-weight: 800; margin: 5mm 0 2mm 0; }
.content p, .content li { font-size: 10.5pt; line-height: 1.4; }
.content ul, .content ol { margin: 0; padding-left: 6mm; }
ol.big li { margin-bottom: 2mm; }
.note { font-size: 9.5pt !important; color: #444; position: static !important; border: none !important; padding: 0 !important; margin: 2mm 0; }
table.parts td:first-child { white-space: nowrap; }
.kvline { font-size: 10pt; margin: 1mm 0 2mm 0; }
table.feat td { font-size: 8.6pt; padding: 0.7mm 1.2mm; vertical-align: top; }
table.feat td.sm { font-size: 8pt; line-height: 1.25; }
table.kv { border-collapse: collapse; width: 100%; font-size: 10.5pt; }
table.kv td { border-bottom: 0.25mm solid #bbb; padding: 1.6mm 2mm; }
table.kv td:first-child { width: 55mm; color: #555; }
table.kv td.fill { height: 7mm; }
table.grid { border-collapse: collapse; width: 100%; font-size: 9.8pt; margin-top: 1mm; }
table.grid th { text-align: left; border-bottom: 0.45mm solid #111; padding: 1.2mm 1.5mm; background: #f2f2f2; }
table.grid td { border-bottom: 0.2mm solid #ccc; padding: 1.1mm 1.5mm; vertical-align: middle; }
table.parts td { padding: 0.25mm 1.5mm; font-size: 9.3pt; line-height: 1.2; }
td.thumb { width: 18mm; height: 10mm; text-align: center; }
td.thumb img { max-width: 17mm; max-height: 9.5mm; display: block; margin: 0 auto; }
.sm { font-size: 8.8pt; color: #555; }
.red { color: #D0021B; } .blue { color: #1F5FD1; }
.coupon { margin: 2mm 0; } .ctitle { font-weight: 700; font-size: 10.5pt; margin-bottom: 1mm; }
.pblock { border: 0.35mm solid #111; padding: 2mm 3mm; margin-bottom: 4mm; }
.phead { display: flex; align-items: baseline; gap: 3mm; border-bottom: 0.3mm solid #999; padding-bottom: 1mm; margin-bottom: 1mm; }
.pid { font-size: 16pt; font-weight: 800; color: #6A34D6; white-space: nowrap; flex: 0 0 auto; } .pname { font-size: 12.5pt; font-weight: 700; } .pmeta { margin-left: auto; font-size: 8.5pt; color: #555; text-align: right; max-width: 78mm; word-break: break-all; }
.prow { display: flex; gap: 3mm; } .pinfo { font-size: 9.8pt; flex: 1; } .ilbl { color: #666; font-size: 8.8pt; margin-top: 1.5mm; }
ul.leg { list-style: none; padding: 0 !important; margin: 0.5mm 0 0 0; } ul.leg li { font-size: 9.5pt !important; line-height: 1.4; display: flex; gap: 1.5mm; align-items: center; }
ul.leg .lt { flex: 1; }
.sw { width: 3mm; height: 3mm; border: 0.5mm solid #111; border-radius: 50%; flex: 0 0 3mm; } .sw.r { border-color: #D0021B; } .sw.b { border-color: #1F5FD1; border-radius: 0; }
table.check td.cb { width: 6mm; } table.check td.cb::before { content: ""; display: inline-block; width: 4mm; height: 4mm; border: 0.35mm solid #111; }
.sign { display: flex; justify-content: space-between; margin-top: 10mm; font-size: 10.5pt; }
.steps .st { display: flex; gap: 4mm; margin-bottom: 3.2mm; font-size: 10.5pt; line-height: 1.4; }
.sn { flex: 0 0 9mm; height: 9mm; border-radius: 50%; background: #6A34D6; color: #fff; font-weight: 800; font-size: 14pt; display: flex; align-items: center; justify-content: center; }
"""


def main():
    hp = build()
    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if os.path.exists(PDF):
        os.remove(PDF)
    subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    "--print-to-pdf=" + PDF, "file:///" + hp.replace("\\", "/")], check=True, capture_output=True, timeout=300)
    import fitz
    for f in os.listdir(PAGES):
        os.remove(os.path.join(PAGES, f))
    doc = fitz.open(PDF)
    for i, pg in enumerate(doc, 1):
        pg.get_pixmap(dpi=110).save(os.path.join(PAGES, "page-%02d.png" % i))
    print("pages", len(doc), PDF, "%.1f MB" % (os.path.getsize(PDF) / 1e6))
    for N in NESTS:
        print("nest", N["file"], "used length", round(N["used"]))


if __name__ == "__main__":
    main()
