"""Pulsar V2.4 LEGO-style manual - render plan.

Reads export/lego/instances.json (instance table of a temporary assembly copy, tie spacers already renamed by
v3_lego_render.js) and v3_lego_steps.py; writes export/lego/plan.json: Onshape render jobs plus the overlay
geometry of every step (assembly arrows, screw markers) in image pixels.
Usage: python cad/tools/v3_lego_render.py
"""
import collections, json, math, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import v2_check as C
import v2_manual_render as M          # VIEWS, solids_for_dn, transforms (reads the old instance table, not used here)
import v3_lego_steps as L

OUT = os.path.join(ROOT, "export", "lego")
INST = json.load(open(os.path.join(OUT, "instances.json"), encoding="utf-8"))
ROWS = [r for r in INST["rows"] if not r["dn"].startswith("POLLEN")]
DN = sorted({r["dn"] for r in ROWS})
IDS = collections.defaultdict(list)
for r in ROWS:
    IDS[r["dn"]].append(r["id"])
W, H = 1600, 1200
ZW, ZH = 1000, 750
# physical pieces where the CAD has several bodies for one part (or one body for two printed pieces)
QTY = {"M01": 1, "C270": 1, "M05": 1, "P01": 3, "T07": 1, "M03": 2, "M02": 2}
SPACER = {"60 L": (-79.0, None), "60 R": (79.0, None), "67 L": (-146.5, None), "67 R": (146.5, None)}


def match(patterns):
    if isinstance(patterns, str):
        patterns = [patterns]
    return [d for d in DN if any(re.search(p, d) for p in patterns)]


def solids(dn):
    m = re.match(r"Tie spacer (\d+) ([LR])", dn)
    if m:
        want = SPACER["%s %s" % (m.group(1), m.group(2))][0]
        return [s for s in C.SOL if s.name.startswith("Tie spacer") and abs(s.aabb()[0][0] / 2 + s.aabb()[1][0] / 2 - want) < 2]
    return M.solids_for_dn(dn)


def samples(dns, moves={}):
    P = []
    for dn in dns:
        for s in solids(dn):
            X = s.samples
            if dn in moves:
                X = X + moves[dn]
            P.append(X)
    return np.vstack(P) if P else np.zeros((0, 3))


def centroid(dn):
    P = samples([dn])
    return (P.min(0) + P.max(0)) / 2 if len(P) else None


def camera(view, pts, fill=0.9, W=W, H=H):
    R = M.VIEWS[view]
    uv = pts @ R[:2].T
    lo, hi = uv.min(0), uv.max(0)
    ps = max((hi[0] - lo[0]) / (W * fill), (hi[1] - lo[1]) / (H * fill), 0.04)
    c = (lo + hi) / 2
    t = np.array([-c[0], -c[1], 0.0])
    vm = [*R[0], t[0] / 1000, *R[1], t[1] / 1000, *R[2], 0.0]

    def proj(p):
        s = R @ np.array(p, float) + t
        return [round(W / 2 + s[0] / ps, 1), round(H / 2 - s[1] / ps, 1)]
    return [round(float(v), 9) for v in vm], round(ps / 1000.0, 10), proj


def tdefs(moves):
    groups = collections.defaultdict(list)
    for dn, v in moves.items():
        groups[tuple(float(x) for x in v)] += IDS[dn]
    out = []
    for v, ids in groups.items():
        out.append(dict(ids=ids, T=M.mat16(np.eye(3), np.array(v)), Tinv=M.mat16(np.eye(3), -np.array(v))))
    return out


def part_info(dn):
    for p in L.PARTS:
        if re.search(p["rx"], dn):
            return p
    return None


def main():
    jobs, steps = [], []
    cum = []                         # parts already on the robot (modules that need the plywood)
    bench = collections.defaultdict(list)
    status = {m["id"]: m["status"] for m in L.MODULES}
    num = 0
    thumbs = {}
    keys = {}
    referenced = {k_ for st in L.STEPS for k_, _ in st["units"]}
    for st in L.STEPS:
        num += 1
        new = match(st["new"]) if st["new"] else []
        screw_only = not new
        if screw_only:
            new = match(st["hl"])             # nothing new: outline the part being fastened
        if not new:
            raise SystemExit("step %d has no parts" % num)
        base = cum if status[st["mod"]] == "wait" else bench[st["mod"]]
        pre = match(st["pre"]) if st["pre"] else []          # unit brought from a bench module
        base = base + [d for d in pre if d not in base]
        prev = [d for d in base if d not in new and not any(re.search(p, d) for p in st["hide"])]
        if st["only"]:
            prev = [d for d in prev if any(re.search(p, d) for p in st["only"])]
        moves = {}
        for rx, vec in st["move"]:
            for d in match(rx):
                if d in new:
                    moves[d] = np.array(vec, float)
        # camera: whole scene, or zoomed on the new parts when they are small in it
        P_new = np.vstack([samples(new, moves), samples(new)])
        P_all = np.vstack([p for p in (samples(prev), P_new) if len(p)])
        frame = P_all
        if prev and len(prev) > 12:
            ext_all = np.ptp(P_all @ M.VIEWS[st["view"]][:2].T, axis=0).max()
            uv = P_new @ M.VIEWS[st["view"]][:2].T
            ext_new = np.ptp(uv, axis=0).max()
            if st["focus"]:
                frame = samples([d for d in match(st["focus"]) if d in new or d in prev], moves)
                frame = np.vstack([frame, P_new])
            elif ext_new < 0.45 * ext_all:
                pad = max(55.0, 0.35 * ext_new)
                R = M.VIEWS[st["view"]]
                lo, hi = uv.min(0) - pad, uv.max(0) + pad
                frame = np.array([R[0] * a + R[1] * b for a in (lo[0], hi[0]) for b in (lo[1], hi[1])])
        vm, ps, proj = camera(st["view"], frame)
        visible = sorted(set(prev) | set(new))
        name = "s%02d" % num
        job = dict(name=name + "_a", visible=sorted({i for d in visible for i in IDS[d]}), transforms=tdefs(moves),
                   viewMatrix=vm, pixelSize=ps, W=W, H=H)
        jobs.append(job)
        if prev:
            jobs.append(dict(job, name=name + "_b", visible=sorted({i for d in new for i in IDS[d]})))
        wait = status[st["mod"]] == "wait"
        has_result = bool(moves) and (wait or st["key"] in referenced)
        if has_result:                       # the same scene with everything in place
            vmr, psr, _ = camera(st["view"], np.vstack([p for p in (samples(prev), samples(new)) if len(p)]), 0.94)
            jobs.append(dict(job, name=name + "_r", transforms=[], viewMatrix=vmr, pixelSize=psr))
        if st["key"]:
            keys[st["key"]] = dict(num=num, img=name + ("_r" if has_result else "_a"))
        zooms = []
        for zi, z in enumerate(st["zoom"][:2]):
            zvis = sorted(set(prev) | set(new))
            if z["only"] is not None:
                zvis = [d for d in zvis if any(re.search(p, d) for p in z["only"])]
            zvis = [d for d in zvis if not any(re.search(p, d) for p in z["hide"])]
            if not zvis:
                raise SystemExit("step %d: empty close-up" % num)
            Rz = M.VIEWS[z["view"]]
            P = np.array(z["at"], float)
            uv = P @ Rz[:2].T
            lo, hi = uv.min(0) - z["r"], uv.max(0) + z["r"]
            depth = float(np.mean(P @ Rz[2]))
            corners = np.array([Rz[0] * a_ + Rz[1] * b_ + Rz[2] * depth for a_ in (lo[0], hi[0]) for b_ in (lo[1], hi[1])])
            zvm, zps, zproj = camera(z["view"], corners, 1.0, ZW, ZH)
            zname = "%s_z%d" % (name, zi)
            jobs.append(dict(name=zname, visible=sorted({i for d in zvis for i in IDS[d]}), transforms=[], viewMatrix=zvm, pixelSize=zps, W=ZW, H=ZH))
            zooms.append(dict(img=zname, cap=z["cap"], W=ZW, H=ZH, marks=[zproj(q) for q in z["at"]] if z["mark"] else []))
        units = []
        for k_, label in st["units"]:
            if k_ not in keys:
                raise SystemExit("step %d refers to unknown unit %s" % (num, k_))
            units.append(dict(label=label, num=keys[k_]["num"], img=keys[k_]["img"]))
        # arrows: from where the part is drawn to where it ends up
        arrows = []
        moved = [d for d in new if d in moves]
        by_vec = collections.defaultdict(list)
        for d in moved:
            by_vec[tuple(moves[d])].append(d)
        for vec, ds in by_vec.items():
            if len(ds) <= 7:
                for d in ds:
                    c = centroid(d)
                    arrows.append([proj(c + np.array(vec) * 0.86), proj(c + np.array(vec) * 0.12)])
            else:
                P = samples(ds)
                c = (P.min(0) + P.max(0)) / 2
                for off in (-0.28, 0.28):
                    side = np.cross(vec, (0, 0, 1) if abs(vec[2]) < 0.5 * np.linalg.norm(vec) else (1, 0, 0))
                    side = side / max(np.linalg.norm(side), 1e-9) * off * np.ptp(P @ (side / max(np.linalg.norm(side), 1e-9)))
                    arrows.append([proj(c + side + np.array(vec) * 0.9), proj(c + side + np.array(vec) * 0.15)])
        # screw markers on the drawn position of the part that carries the hole
        screws = []
        for k, sc in enumerate(st["screws"]):
            letter = "ABCDEF"[k]
            pts = []
            for q in sc["pts"]:
                q = np.array(q, float)
                best = None
                for d in new:
                    if d not in moves:
                        continue
                    for s in solids(d):
                        lo, hi = s.aabb()
                        if np.all(q >= lo - 3) and np.all(q <= hi + 3):
                            v = float(s.sdf_world(q[None])[0])
                            if v < 3.0 and (best is None or v < best[0]):
                                best = (v, moves[d])
                pts.append(proj(q + best[1] if best else q))
            screws.append(dict(letter=letter, code=sc["code"], qty=sc["qty"], pts=pts))
        # parts box
        box = collections.OrderedDict()
        boxed = [] if screw_only else (new if st["box"] is None else [d for d in match(st["box"]) if d in new])
        for d in boxed:
            if re.search(L.HARDWARE, d):
                continue
            info = part_info(d)
            if not info:
                raise SystemExit("no part info for " + d)
            code = info["code"]
            label = info["name"]
            if code == "STRAFER":
                pass
            if re.search(r"^Hex (shaft|stub)", d):
                ln = L.shaft_info(d)
                code, label = "ВАЛ %g" % ln, "Вал Hex %g мм" % ln
            e = box.setdefault(code, dict(code=code, name=label, qty=0, thumb=info["thumb"], dn=d))
            e["qty"] += len(IDS[d]) if info["code"] == "ШАР Ø6" or d.startswith(("Tie spacer", "Hub corner", "Battery cradle", "Turret stop", "Gearbox spacer", "M3 standoff")) else 1
        for code, e in box.items():
            e["qty"] = QTY.get(code, e["qty"])
            if e["thumb"] is None:
                key = "th_%02d" % len(thumbs) if code not in thumbs else thumbs[code]["name"]
                if code not in thumbs:
                    thumbs[code] = dict(name=key, dn=e["dn"])
                e["thumb"] = thumbs[code]["name"]
        steps.append(dict(num=num, mod=st["mod"], title=st["title"], text=st["text"], check=st["check"], glue=st["glue"],
                          big=st["big"], has_prev=bool(prev), arrows=arrows, screws=screws, parts=list(box.values()), extra=st["extra"],
                          do=st["do"], joint=st["joint"], zooms=zooms, units=units, result=name + "_r" if has_result else None, key=st["key"],
                          on_robot="Strafer" in visible))
        if status[st["mod"]] == "wait":
            cum += [d for d in pre + new if d not in cum]
        else:
            bench[st["mod"]] += [d for d in new if d not in bench[st["mod"]]]
    # module overview pictures and the whole robot
    for m in L.MODULES:
        parts = []
        for st in L.STEPS:
            if st["mod"] == m["id"]:
                parts += [d for d in match(st["new"]) if d not in parts]
        view = m.get("view") or ("iso_fl" if m["id"] in ("D", "E") else "iso_rr" if m["id"] == "F" else "iso_fr")
        vm, ps, _ = camera(view, samples(parts))
        jobs.append(dict(name="mod_" + m["id"], visible=sorted({i for d in parts for i in IDS[d]}), transforms=[], viewMatrix=vm, pixelSize=ps, W=W, H=H))
    allp = [d for d in DN]
    for nm, view in (("robot_front", "iso_fr"), ("robot_rear", "iso_rr")):
        vm, ps, _ = camera(view, samples(allp), 0.94)
        jobs.append(dict(name=nm, visible=sorted({i for d in allp for i in IDS[d]}), transforms=[], viewMatrix=vm, pixelSize=ps, W=W, H=H))
    for code, t in thumbs.items():
        d = t["dn"]
        view = "right" if re.search(r"Outer side|Inner plate|cheek|Corridor|Garden arm|Bend|Hood liner", d) else \
               "top" if re.search(r"deck|Turret plate|shelf", d) else "rear" if "Rear electronics" in d else "iso_fr"
        P = samples([d])
        vm, ps, _ = camera(view, P if len(P) else samples(DN), 0.9)
        vm = list(vm); vm[3] = vm[7] = 0.0
        jobs.append(dict(name=t["name"], visible=[IDS[d][0]], transforms=[], viewMatrix=vm, pixelSize=0, W=700, H=500, thumb=True))
    plan = dict(man=INST["man"], all_ids=[r["id"] for r in INST["rows"]], jobs=jobs, steps=steps)
    json.dump(plan, open(os.path.join(OUT, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(len(steps), "steps |", len(jobs), "render jobs |", len(thumbs), "part thumbnails")
    bad = [(s["num"], sc["code"]) for s in steps for sc in s["screws"] for p in sc["pts"] if not (-50 < p[0] < W + 50 and -50 < p[1] < H + 50)]
    print("screw markers outside the picture:", collections.Counter(bad))


if __name__ == "__main__":
    main()
