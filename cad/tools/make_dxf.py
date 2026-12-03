"""Build 1:1 mm DXF (R12 ASCII) cut files for the plywood parts from the edge dumps read out of Onshape.

Input : export/dxf_src/<part>.json  (face edges of the largest planar face, robot-frame mm)
Output: export/dxf/<part>.dxf  and  export/dxf/preview.png
Views : plates are drawn as seen from +X (u = world Y, v = world Z); the ramp plate in its own plane (u = X, v = along ramp).
"""
import json, math, os, sys, glob

ROOT = sys.argv[1] if len(sys.argv) > 1 else "export"
SRC = os.path.join(ROOT, "dxf_src")
DST = os.path.join(ROOT, "dxf")
os.makedirs(DST, exist_ok=True)

RAMP = math.radians(35)


def basis(normal):
    nx, ny, nz = normal
    if abs(nx) > 0.9:                      # plate in the YZ plane, viewed from +X
        return (0, 1, 0), (0, 0, 1)
    # ramp plate: u = X, v = up-ramp direction
    return (1, 0, 0), (0, math.cos(RAMP), math.sin(RAMP))


def proj(p, u, v):
    return (sum(a * b for a, b in zip(p, u)), sum(a * b for a, b in zip(p, v)))


def entities(part):
    u, v = basis(part["normal"])
    out = []
    for e in part["edges"]:
        kind = e[0]
        if kind == "L":
            a, b = (proj(p, u, v) for p in e[1])
            out.append(("LINE", a, b))
        elif kind == "C":
            c = proj(e[1], u, v)
            r = e[2]
            pts = [proj(p, u, v) for p in e[3]]
            mid = proj(e[4], u, v)
            if len(pts) < 2:
                out.append(("CIRCLE", c, r))
            else:
                p0, p1 = pts[0], pts[1]
                cross = (p0[0] - c[0]) * (mid[1] - c[1]) - (p0[1] - c[1]) * (mid[0] - c[0])
                if cross < 0:
                    p0, p1 = p1, p0
                a0 = math.degrees(math.atan2(p0[1] - c[1], p0[0] - c[0])) % 360
                a1 = math.degrees(math.atan2(p1[1] - c[1], p1[0] - c[0])) % 360
                out.append(("ARC", c, r, a0, a1))
        else:                                # spline: poly-line approximation
            pts = [proj(p, u, v) for p in e[1]]
            for a, b in zip(pts, pts[1:]):
                out.append(("LINE", a, b))
    return out


def write_dxf(path, ents):
    # shift so the part sits at (0,0)
    xs, ys = [], []
    for e in ents:
        if e[0] == "LINE":
            xs += [e[1][0], e[2][0]]; ys += [e[1][1], e[2][1]]
        else:
            xs += [e[1][0] - e[2], e[1][0] + e[2]]; ys += [e[1][1] - e[2], e[1][1] + e[2]]
    ox, oy = min(xs), min(ys)
    f = lambda x: "%.4f" % x
    L = ["0", "SECTION", "2", "ENTITIES"]
    for e in ents:
        if e[0] == "LINE":
            L += ["0", "LINE", "8", "CUT", "10", f(e[1][0] - ox), "20", f(e[1][1] - oy), "30", "0",
                  "11", f(e[2][0] - ox), "21", f(e[2][1] - oy), "31", "0"]
        elif e[0] == "CIRCLE":
            L += ["0", "CIRCLE", "8", "CUT", "10", f(e[1][0] - ox), "20", f(e[1][1] - oy), "30", "0", "40", f(e[2])]
        else:
            L += ["0", "ARC", "8", "CUT", "10", f(e[1][0] - ox), "20", f(e[1][1] - oy), "30", "0", "40", f(e[2]),
                  "50", f(e[3]), "51", f(e[4])]
    L += ["0", "ENDSEC", "0", "EOF"]
    open(path, "w").write("\n".join(L) + "\n")
    return (max(xs) - ox, max(ys) - oy)


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Arc

    files = sorted(glob.glob(os.path.join(SRC, "*.json")))
    fig, axs = plt.subplots(2, 4, figsize=(22, 11))
    axs = axs.ravel()
    fig.patch.set_facecolor("#0f1720")
    rows = []
    for ax, fp in zip(axs, files):
        part = json.load(open(fp))
        ents = entities(part)
        name = os.path.splitext(os.path.basename(fp))[0]
        w, h = write_dxf(os.path.join(DST, name + ".dxf"), ents)
        rows.append((part["name"], len(ents), w, h))
        ax.set_facecolor("#0f1720"); ax.set_aspect("equal"); ax.tick_params(colors="#d7e0ea", labelsize=7)
        for s in ax.spines.values(): s.set_color("#223040")
        for e in ents:
            if e[0] == "LINE":
                ax.plot([e[1][0], e[2][0]], [e[1][1], e[2][1]], color="#f5c518", lw=1)
            elif e[0] == "CIRCLE":
                ax.add_patch(Circle(e[1], e[2], fill=False, ec="#2ec4b6", lw=1))
            else:
                ax.add_patch(Arc(e[1], 2 * e[2], 2 * e[2], theta1=e[3], theta2=e[4], color="#2ec4b6", lw=1))
        ax.autoscale_view(); ax.set_title("%s  %.0f x %.0f mm" % (part["name"], w, h), color="#d7e0ea", fontsize=10)
    for ax in axs[len(files):]:
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(DST, "preview.png"), dpi=80, facecolor="#0f1720")
    for r in rows:
        print("%-34s entities=%3d  %.1f x %.1f mm" % r)


main()
