"""Pulsar V2.1 assembly manual - render plan generator.

Reads export/manual/instances.json (instance table of the temporary manual assembly, dumped by
cad/tools/v2_manual_render.js) + export/v2/design.json, and writes export/manual/plan.json:
  * every render job (Onshape shadedviews): which assembly instances are visible (all others suppressed),
    optional relative transforms (exploded views, turret at 135 deg, Garden at 132 deg), camera rows,
    explicit pixel size + translation (so every 3D point projects exactly onto the PNG), output size;
  * callout anchors: for each labelled part the front-most visible surface point (from the exact
    v2_check solids) projected to image pixels.
Step texts / kit contents live in cad/tools/v2_manual_steps.py.  Usage: python cad/tools/v2_manual_render.py
"""
import json, math, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import v2_check as C          # exact solids + samples (world mm)
from v2_manual_steps import STEPS, FIGS, KIT, FINAL, COVER

INST = json.load(open(os.path.join(ROOT, "export", "manual", "instances.json")))
DES = json.load(open(os.path.join(ROOT, "export", "v2", "design.json")))
REP = DES["report"]
ROWS = INST["rows"]
for _r in ROWS:                                   # instance table may predate the 4 mm rename
    if _r.get("dn"): _r["dn"] = _r["dn"].replace("(6 mm plywood)", "(4 mm plywood)")
YT = 40.0


# ----------------------------------------------------------------------------- views
def iso(d):
    d = np.array(d, float); d /= np.linalg.norm(d)
    r0 = np.cross([0, 0, 1], d); r0 /= np.linalg.norm(r0)
    r1 = np.cross(d, r0)
    return np.array([r0, r1, d])


VIEWS = {
    "top": np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], float),
    "front": np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float),
    "rear": np.array([[-1, 0, 0], [0, 0, 1], [0, 1, 0]], float),
    "right": np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float),
    "left": np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float),
    "iso_fr": iso((1, -1, 0.9)), "iso_fl": iso((-1, -1, 0.9)),
    "iso_rr": iso((1, 1, 0.9)), "iso_rl": iso((-1, 1, 0.9)),
    "iso_fr_low": iso((1, -1.2, 0.55)), "iso_fl_low": iso((-1, -1.2, 0.55)),
    "iso_fr_below": iso((1, -1.1, -0.7)),
}


# ----------------------------------------------------------------------------- name -> solids
SOL_BY = {}
for s in C.SOL:
    SOL_BY.setdefault(s.name, []).append(s)


def solids_for_dn(dn):
    if dn == "Strafer":
        return [s for s in C.SOL if s.group == "strafer"]
    if dn.startswith("Steel ball"):
        return [s for s in C.SOL if s.group == "balls"]
    m = re.match(r"ROBOT SIGN ([LR]) digits", dn)
    if m:
        return SOL_BY.get("ROBOT SIGN %s (red, 2 mm PLA)" % m.group(1), [])
    return SOL_BY.get(re.sub(r" \(\d+ links\)$", "", dn), [])


DN = sorted({r["dn"] for r in ROWS})
IDS_BY_DN = {}
for r in ROWS:
    IDS_BY_DN.setdefault(r["dn"], []).append(r["id"])


def match(patterns):
    """design names matching any regex in patterns"""
    if isinstance(patterns, str):
        patterns = [patterns]
    out = []
    for dn in DN:
        if any(re.search(p, dn) for p in patterns):
            out.append(dn)
    return out


# ----------------------------------------------------------------------------- transforms
def T_rotz(deg, c=(0.0, YT, 0.0)):
    a = math.radians(deg); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    return R, np.array(c) - R @ np.array(c)


def T_rotx(deg, c=(0.0, -202.0, 60.0)):
    a = math.radians(deg); R = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    return R, np.array(c) - R @ np.array(c)


def T_move(v):
    return np.eye(3), np.array(v, float)


def mat16(R, t):
    """4x4 row-major in METRES for Onshape"""
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.array(t) / 1000.0
    return [round(float(x), 9) for x in M.flatten()]


# ----------------------------------------------------------------------------- job builder
W_STEP, H_STEP = 2000, 1500


def samples_for(dns, moves):
    P = []
    for dn in dns:
        S = solids_for_dn(dn)
        mv = moves.get(dn)
        for s in S:
            X = s.samples
            if mv is not None:
                X = X @ mv[0].T + mv[1]
            P.append(X)
    return np.vstack(P) if P else np.zeros((0, 3))


def make_job(name, visible_dns, view, labels=(), moves_spec=(), size=(W_STEP, H_STEP), fill=0.92, focus_dns=None, pad_mm=0.0):
    R = VIEWS[view] if isinstance(view, str) else np.array(view, float)
    moves = {}
    tdefs = []
    for pats, kind, arg in moves_spec:
        dns = match(pats)
        if kind == "rotz":
            Rm, tm = T_rotz(arg)
        elif kind == "rotx":
            Rm, tm = T_rotx(arg)
        else:
            Rm, tm = T_move(arg)
        ids = []
        for dn in dns:
            if dn in visible_dns:
                moves[dn] = (Rm, tm)
                ids += IDS_BY_DN[dn]
        if ids:
            tdefs.append(dict(ids=ids, T=mat16(Rm, tm), Tinv=mat16(Rm.T, -Rm.T @ tm)))
    P = samples_for(focus_dns if focus_dns else visible_dns, moves)
    uv = P @ R[:2].T
    lo, hi = uv.min(0) - pad_mm, uv.max(0) + pad_mm
    W, H = size
    ps = max((hi[0] - lo[0]) / (W * fill), (hi[1] - lo[1]) / (H * fill))       # mm / px
    c = (lo + hi) / 2
    t = np.array([-c[0], -c[1], 0.0])
    vm = [*R[0], t[0] / 1000, *R[1], t[1] / 1000, *R[2], 0.0]

    def proj(p):
        s = R @ np.array(p, float) + t
        return [round(W / 2 + s[0] / ps, 1), round(H / 2 - s[1] / ps, 1), round(float(s[2]), 2)]

    # coarse z-buffer of everything visible in this job (for picking VISIBLE anchor points)
    ALL = samples_for(visible_dns, moves)
    cell = 3.0                                          # mm
    au = ALL @ R[:2].T; ad = ALL @ R[2]
    ij = np.floor(au / cell).astype(int)
    zbuf = {}
    for (i_, j_), dd in zip(map(tuple, ij), ad):
        if dd > zbuf.get((i_, j_), -1e9):
            zbuf[(i_, j_)] = dd

    def visible_mask(Q):
        qu = Q @ R[:2].T; qd = Q @ R[2]
        qij = np.floor(qu / cell).astype(int)
        return np.array([qd[k] >= zbuf.get(tuple(qij[k]), -1e9) - 2.5 for k in range(len(Q))])

    anchors = []
    for lab in labels:
        dns = [d for d in match(lab["dn"]) if d in visible_dns]
        if not dns:
            raise SystemExit("label %r matches nothing visible in %s" % (lab["dn"], name))
        if "point" in lab:                       # explicit 3D point (mm)
            px = proj(lab["point"])
        else:
            Q = samples_for(dns, moves)
            if len(Q) == 0:
                raise SystemExit("no geometry for label %r (%s) in %s" % (lab["dn"], dns, name))
            vm_ = visible_mask(Q)
            if vm_.sum() >= 3:
                front = Q[vm_]
            else:
                depth = Q @ R[2]
                front = Q[depth >= np.percentile(depth, lab.get("front_pct", 75))]
            s2 = front @ R[:2].T
            ctr = np.median(s2, axis=0) if lab.get("pick", "center") == "center" else s2.mean(0)
            k = int(np.argmin(np.linalg.norm(s2 - ctr, axis=1)))
            px = proj(front[k])
        anchors.append(dict(px=px[:2], **{k: v for k, v in lab.items() if k not in ("dn", "point")}))
    ids_visible = sorted({i for dn in visible_dns for i in IDS_BY_DN[dn]})
    return dict(name=name, mode="asm", visible=ids_visible, transforms=tdefs, viewMatrix=[round(float(v), 9) for v in vm],
                pixelSize=round(ps / 1000.0, 10), W=W, H=H, anchors=anchors, proj=dict(R=R.tolist(), t=t.tolist(), ps=ps),
                dims=[])


def project_with(job, p):
    R = np.array(job["proj"]["R"]); t = np.array(job["proj"]["t"]); ps = job["proj"]["ps"]
    s = R @ np.array(p, float) + t
    return [round(job["W"] / 2 + s[0] / ps, 1), round(job["H"] / 2 - s[1] / ps, 1)]


# ----------------------------------------------------------------------------- build plan
def main():
    jobs = []
    assigned = {}
    cumulative = []
    pending_iso = []
    TEST = match("POLLEN check ball")
    for st in STEPS:
        new = [d for d in match(st["new"]) if d not in assigned and d not in TEST]
        for d in new:
            assigned[d] = st["n"]
        st["new_dns"] = new
        if st.get("isolated"):
            vis = [d for d in match(st["isolated"]) if d not in TEST]
            pending_iso += [d for d in new if d not in pending_iso]
        else:
            cumulative += pending_iso + new
            st["new_dns"] = new + pending_iso if pending_iso else new
            pending_iso = []
            vis = list(cumulative)
        j = make_job("step%02d" % st["n"], vis, st["view"], st.get("labels", ()), st.get("moves", ()),
                     size=st.get("size", (W_STEP, H_STEP)), focus_dns=match(st["focus"]) if st.get("focus") else None)
        j["step"] = st["n"]
        jobs.append(j)
        st["visible_dns"] = vis
    left = [d for d in DN if d not in assigned and d not in TEST]
    if left:
        raise SystemExit("unassigned parts: %s" % left)
    # figures
    for f in FIGS:
        base = []
        if f.get("upto"):
            base = [d for st in STEPS if st["n"] <= f["upto"] and not st.get("isolated") for d in st["new_dns"]]
        vis = [d for d in base if not any(re.search(p, d) for p in f.get("hide", []))] + [d for d in match(f.get("show", [])) if d not in base]
        j = make_job(f["id"], vis, f["view"], f.get("labels", ()), f.get("moves", ()), size=f.get("size", (1600, 1200)),
                     focus_dns=match(f["focus"]) if f.get("focus") else None, pad_mm=f.get("pad", 0.0))
        for dim in f.get("dims", []):                       # 3D dimension / reference lines from design.json
            j["dims"].append(dict(a=project_with(j, dim["a"]), b=project_with(j, dim["b"]), text=dim.get("text", ""),
                                  style=dim.get("style", "dim"), tpos=dim.get("tpos", 0.5), toff=dim.get("toff", [8, -8])))
        for arc in f.get("arcs", []):
            pts = [project_with(j, p) for p in arc["pts"]]
            j["dims"].append(dict(poly=pts, text=arc.get("text", ""), style=arc.get("style", "arrow"), tpos=arc.get("tpos", 0.5), toff=arc.get("toff", [8, -8])))
        j["fig"] = f["id"]
        jobs.append(j)
    # cover + final
    alln = [d for d in DN if d not in TEST]
    for nm, view in (("cover", COVER["view"]), ("final", FINAL["view"])):
        jobs.append(make_job(nm, alln, view, (), (), size=(2200, 1700), fill=0.95))
    # kit contents (isolated)
    for k in KIT:
        if k.get("render") is None:
            continue
        dns = match(k["render"])
        if not dns:
            raise SystemExit("kit item %r matches nothing" % k["render"])
        if k.get("first_only"):
            dns = dns[:1]
        j = make_job("kit_" + k["id"], dns, k.get("view", "iso_fr"), (), (), size=(900, 700), fill=0.9)
        if k.get("single_instance"):
            j["visible"] = [IDS_BY_DN[dns[0]][0]]
        j["pixelSize"] = 0          # Onshape auto-fit (no callouts on kit thumbnails)
        j["viewMatrix"][3] = j["viewMatrix"][7] = 0.0
        jobs.append(j)
    plan = dict(man=INST["man"], all_ids=[r["id"] for r in ROWS], jobs=jobs)
    json.dump(plan, open(os.path.join(ROOT, "export", "manual", "plan.json"), "w"))
    json.dump(dict(steps=[{k: v for k, v in s.items() if k not in ("visible_dns",)} for s in STEPS]),
              open(os.path.join(ROOT, "export", "manual", "steps_resolved.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(len(jobs), "jobs;", sum(1 for j in jobs if j["name"].startswith("kit_")), "kit;", len(FIGS), "figs")
    for j in jobs:
        print("  %-14s vis=%3d  ps=%.3f mm/px  anchors=%d  moves=%d" % (j["name"], len(j["visible"]), j["proj"]["ps"], len(j["anchors"]), len(j["transforms"])))


if __name__ == "__main__":
    main()
