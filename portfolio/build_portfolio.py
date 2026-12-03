"""Pulsar FTC #38924 - Engineering Portfolio builder (BIOBUZZ 2026-2027).

  python portfolio/preprocess_images.py   # once, builds portfolio/cropped/
  python portfolio/build_portfolio.py     # validate -> index.html -> layout probe -> PDF -> QA -> previews

Numbers come from portfolio/data.json (team-confirmed) and the CAD exports named in CLAUDE.md §2.
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path

import qrcode

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PDF = ROOT / "portfolio_38924.pdf"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
D = json.loads((HERE / "data.json").read_text(encoding="utf-8"))
R = D["robot"]
T = D["team"]


# =================================================================== validation
def validate() -> None:
    b = D["budget"]
    assert b["owned_cots_kzt"] + b["fabrication_spend_kzt"] == b["total_robot_value_kzt"] == 2_020_237
    assert abs(b["owned_cots_kzt"] / b["total_robot_value_kzt"] * 100 - b["owned_pct"]) < 0.06
    assert sum(v for _, v in FAB_LINES) == b["fabrication_spend_kzt"] == 67_980
    m = R["mass_breakdown_g"]
    assert sum(v for k, v in m.items() if k != "total_g") == m["total_g"] == 11_150
    pc = R["plywood_comparison"]
    assert abs(pc["v29_volume_cm3"] * 0.68 / 1000 - pc["birch_mass_kg"]) < 0.01
    assert abs(pc["v29_volume_cm3"] * 2.70 / 1000 - pc["aluminum_6061_equiv_kg"]) < 0.01
    assert abs((pc["v29_volume_cm3"] - pc["v24_pocketed_volume_cm3"]) * 0.68 - pc["v28_doubler_added_mass_g"]) < 2
    assert abs((1 - 0.68 / 2.70) * 100 - pc["mass_saved_pct"]) < 0.1
    assert abs(math.pi * 0.104 * 312 / 60 - 1.70) < 0.01            # drivetrain free speed
    assert abs(6000 / 3 * 90 / 60 - 3000) < 1e-9                       # flywheel RPM
    assert abs(math.pi * 0.1041 * 3000 / 60 - 16.35) < 0.01           # tip speed
    assert abs(112 / 30 - 3.733) < 0.001                                # turret ratio
    assert abs(288 * 112 / 30 - 1075.2) < 0.01                          # ticks per turret rev
    assert abs(0.5 / (125 / (112 / 30) / 60) - 0.90) < 0.01            # 180 deg slew time
    assert sum([30, 30, 30, 30, 34, 32]) == 186
    assert sum([7, 6, 3, 3, 3, 2]) + 2 == 26
    assert 852 + 287 == 1139 and 55 + 47 == 102 and 36 + 29 == 65
    assert sum(T["grade_breakdown"].values()) == len(T["members"]) == T["member_count"] == 11
    assert abs((4 / 6) ** 3 - 0.296) < 0.001 and (8 / 4) ** 3 == 8
    print("validate: all arithmetic checks passed")


FAB_LINES = [
    ("CNC routing of the 4 mm birch sheet", 20_000),
    ("PETG + PLA filament (Bambu Lab A1)", 19_940),
    ("30A casting silicone (28 Gecko wheels)", 12_040),
    ("4 mm birch plywood sheet 1500 × 750", 8_000),
    ("Adhesives (doublers, joints)", 5_000),
    ("1.5 mm PET sheet (liners)", 3_000),
]


# =================================================================== helpers
def I(name: str) -> str:
    return f"cropped/{name}"


def kzt(v: int) -> str:
    return f"{v:,}".replace(",", ",") + " ₸"


def qr_svg(url: str, size_mm: float, color: str = "#0A1433") -> str:
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M)
    q.add_data(url)
    q.make(fit=True)
    m = q.get_matrix()
    n = len(m)
    d = "".join(f"M{x} {y}h1v1h-1z" for y, row in enumerate(m) for x, v in enumerate(row) if v)
    return (f'<svg viewBox="0 0 {n} {n}" width="{size_mm}mm" height="{size_mm}mm" shape-rendering="crispEdges">'
            f'<path d="{d}" fill="{color}"/></svg>')


def shell(n: int, kicker: str, title: str, wm: str, deck: str, body: str, theme: str = "white", extra: str = "", title_cls: str = "") -> str:
    even = n % 2 == 0
    bgc = "page-even" if even else "page-odd"
    foot = "foot" if even else "foot rev"
    logo = I("pulsar_logo.png") if theme == "cobalt" else I("pulsar_logo_blue.png")
    tcls = f"ttl {title_cls}".strip()
    return f"""
<section class="page interior {bgc} theme-{theme}" id="p{n:02d}">
  <div class="wm">{wm}</div>
  <div class="hdr"><div class="kicker">{n:02d} · {kicker}</div><div class="{tcls}">{title}</div><div class="deck">{deck}</div></div>
  {body}
  {extra}
  <div class="{foot}">
    <div class="pn"><img src="{logo}" alt=""><span>{n}</span></div>
    <div class="tn"><small>TEAM PULSAR</small>38924</div>
  </div>
</section>"""


def story(n, kicker, title, wm, deck, figs, initial, pairs, polish_text, polish_vis, lead, bullets, flow_cls="md", theme="white", title_cls=""):
    fig_html = "".join(
        f'<figure><div class="im glow"><img src="{I(src)}" alt=""></div><figcaption class="cap">{cap}</figcaption></figure>'
        for src, cap in figs)
    pair_html = "".join(
        f'<div class="pair"><h3>Problem</h3><p>{p}</p><h3 style="margin-top:1.2mm">Solution</h3><p>{s}</p></div>'
        for p, s in pairs)
    bl = "".join(f"<li>{x}</li>" for x in bullets)
    body = f"""
<div class="cz"><div class="glass story">
  <div class="story-top">
    <div class="stack">{fig_html}</div>
    <div class="flow {flow_cls}">
      <div class="blk"><h3>Initial solution</h3><p>{initial}</p></div>
      {pair_html}
    </div>
  </div>
  <div class="story-bot">
    <div class="polish">
      <div class="sm"><h3>Polishing up</h3>{polish_text}</div>
      <div>{polish_vis}</div>
    </div>
    <div class="special sm"><h3>What's so special?</h3><div class="lead">{lead}</div><ul class="dots">{bl}</ul></div>
  </div>
</div></div>"""
    return shell(n, kicker, title, wm, deck, body, theme=theme, title_cls=title_cls)


SVG_FONT = 'font-family="Montserrat"'
BLUE = "#1152EE"
NAVY = "#0A1433"
SOFT = "#2E3D66"


def arrow_marker(mid: str, color: str = BLUE) -> str:
    return (f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
            f'<path d="M0 0 L10 5 L0 10 z" fill="{color}"/></marker></defs>')


# =================================================================== diagrams
def svg_wedge() -> str:
    # schematic cross-section, 1 unit = 2 mm
    return f"""<svg viewBox="0 0 106 54" width="100%" {SVG_FONT}>
 {arrow_marker('mw')}
 <line x1="2" y1="48" x2="102" y2="48" stroke="{NAVY}" stroke-width="0.7"/>
 <text x="3" y="52.6" font-size="3" font-weight="600" fill="{SOFT}">FIELD FLOOR</text>
 <circle cx="70" cy="30.25" r="17.75" fill="#F6D44B" stroke="#B89418" stroke-width="0.6"/>
 <line x1="44" y1="30.25" x2="103" y2="30.25" stroke="{BLUE}" stroke-width="0.5" stroke-dasharray="1.6 1.2"/>
 <text x="90" y="26.4" font-size="2.7" font-weight="700" fill="{BLUE}">equator</text>
 <text x="90" y="34.6" font-size="2.7" font-weight="700" fill="{BLUE}">35.5 mm</text>
 <text x="70" y="41" font-size="3.1" font-weight="800" fill="#6B5408" text-anchor="middle">Ø71 POLLEN</text>
 <polygon points="24,38.3 44,30.8 51.5,38.3" fill="#1A5CE0" stroke="{NAVY}" stroke-width="0.5"/>
 <line x1="18" y1="38.3" x2="18" y2="48" stroke="{NAVY}" stroke-width="0.4"/>
 <line x1="16.5" y1="38.3" x2="24" y2="38.3" stroke="{NAVY}" stroke-width="0.4" stroke-dasharray="1 0.8"/>
 <text x="16.5" y="44.6" font-size="3" font-weight="700" fill="{NAVY}" text-anchor="end">19.4</text>
 <text x="16.5" y="47.4" font-size="2.4" font-weight="600" fill="{SOFT}" text-anchor="end">mm</text>
 <text x="35.5" y="29.2" font-size="2.5" font-weight="700" fill="{NAVY}" text-anchor="end">40 mm gentle</text>
 <text x="50.5" y="26.6" font-size="2.5" font-weight="700" fill="{NAVY}" text-anchor="end">15 mm steep</text>
 <text x="36" y="43.2" font-size="3" font-weight="800" fill="{BLUE}" text-anchor="middle">55 × 15 mm wedge</text>
 <path d="M 60 16 C 52 8, 36 8, 28 14" fill="none" stroke="{BLUE}" stroke-width="0.9" marker-end="url(#mw)"/>
 <text x="44" y="7" font-size="3" font-weight="700" fill="{BLUE}" text-anchor="middle">rolls toward T1</text>
</svg>"""


def svg_chain() -> str:
    stages = [("T1", "7"), ("T2", "6"), ("T3", "3"), ("T4", "3"), ("T5", "3"), ("T6", "2")]
    xs = [22 + i * 13.6 for i in range(6)]
    ys = [40, 36, 31, 25, 18, 10]
    nodes = ""
    for (t, w), x, y in zip(stages, xs, ys):
        rev = t == "T5"
        nodes += (f'<circle cx="{x}" cy="{y}" r="5.2" fill="{"#fff" if rev else "#1A5CE0"}" stroke="#1A5CE0" stroke-width="1"/>'
                  f'<text x="{x}" y="{y + 1.25}" font-size="3.4" font-weight="800" fill="{"#1A5CE0" if rev else "#fff"}" text-anchor="middle">{t}</text>'
                  f'<text x="{x}" y="{y + 9.4}" font-size="2.7" font-weight="700" fill="{NAVY}" text-anchor="middle">{w} wheels</text>')
    path = " ".join(f"{'M' if i == 0 else 'L'} {x} {y}" for i, (x, y) in enumerate(zip(xs, ys)))
    return f"""<svg viewBox="0 0 104 54" width="100%" {SVG_FONT}>
 <path d="{path}" fill="none" stroke="{NAVY}" stroke-width="2.4" stroke-dasharray="1.1 0.7" stroke-linecap="round"/>
 <rect x="2" y="37" width="10" height="7" rx="1.5" fill="{NAVY}"/>
 <text x="7" y="41.9" font-size="3" font-weight="800" fill="#fff" text-anchor="middle">M</text>
 <line x1="12" y1="40.5" x2="17" y2="40" stroke="{NAVY}" stroke-width="2.4" stroke-dasharray="1.1 0.7"/>
 {nodes}
 <text x="100" y="40" font-size="2.6" font-weight="700" fill="{BLUE}" text-anchor="end">T5 reversed by</text><text x="100" y="43.4" font-size="2.6" font-weight="700" fill="{BLUE}" text-anchor="end">60T / 60T gears</text>
 <text x="82" y="3.4" font-size="2.6" font-weight="700" fill="{BLUE}" text-anchor="end">T6 inside the Ø160 ring →</text>
 <text x="3" y="6" font-size="4.6" font-weight="900" fill="{NAVY}">186 links</text>
 <text x="3" y="11" font-size="3.1" font-weight="700" fill="{SOFT}">6 loops · 0 tensioners</text>
 <text x="3" y="15.4" font-size="3.1" font-weight="700" fill="{SOFT}">1 motor (20:1)</text>
</svg>"""


def svg_polar(small: bool = False, dark: bool = False) -> str:
    cx, cy, r = 50, 46, 30
    fg = "#FFFFFF" if dark else NAVY
    ac = "#DCEBFF" if dark else BLUE
    sub = "#E0ECFF" if dark else SOFT
    fill_arc = "rgba(255,255,255,0.20)" if dark else "rgba(17,82,238,0.14)"
    ring_fill = "rgba(255,255,255,0.08)" if dark else "rgba(17,82,238,0.06)"
    tray_c = "#FFFFFF" if dark else "#0A1433"
    core_fill = "#0E3BC2" if dark else "#fff"
    def pt(deg, rad):
        a = math.radians(deg - 90)
        return cx + rad * math.cos(a), cy + rad * math.sin(a)
    x1, y1 = pt(-135, r)
    x2, y2 = pt(135, r)
    tx1, ty1 = pt(-135, r + 7.5)
    tx2, ty2 = pt(135, r + 7.5)
    s1 = pt(-135.6, r + 3.6)
    s2 = pt(135.6, r + 3.6)
    big = f"""
 <path d="M {tx1:.2f} {ty1:.2f} A {r + 7.5} {r + 7.5} 0 1 1 {tx2:.2f} {ty2:.2f}" fill="none" stroke="{tray_c}" stroke-opacity="0.34" stroke-width="3.2"/>
 <text x="{cx}" y="{cy - r - 12.2}" font-size="3.2" font-weight="700" fill="{sub}" text-anchor="middle">270° rear cable drag tray (R135–160)</text>""" if not small else ""
    return f"""<svg viewBox="0 {-3 if not small else 8} 100 {94 if not small else 85}" width="100%" {SVG_FONT}>
 {big}
 <circle cx="{cx}" cy="{cy}" r="{r}" fill="{ring_fill}" stroke="#9FB7E8" stroke-width="0.5"/>
 <path d="M {cx} {cy} L {x1:.2f} {y1:.2f} A {r} {r} 0 1 1 {x2:.2f} {y2:.2f} Z" fill="{fill_arc}"/>
 <path d="M {x1:.2f} {y1:.2f} A {r} {r} 0 1 1 {x2:.2f} {y2:.2f}" fill="none" stroke="{ac}" stroke-width="2.2" stroke-linecap="round"/>
 <circle cx="{s1[0]:.2f}" cy="{s1[1]:.2f}" r="2.1" fill="{fg}"/><circle cx="{s2[0]:.2f}" cy="{s2[1]:.2f}" r="2.1" fill="{fg}"/>
 <circle cx="{cx}" cy="{cy}" r="8.2" fill="{core_fill}" stroke="{ac}" stroke-width="0.9"/>
 <text x="{cx}" y="{cy + 1.2}" font-size="3.2" font-weight="800" fill="{ac}" text-anchor="middle">Ø160</text>
 <line x1="{cx}" y1="{cy - 8.2}" x2="{cx}" y2="{cy - r + 2}" stroke="{fg}" stroke-width="0.5" stroke-dasharray="1 1"/>
 <text x="{cx + 2}" y="{cy - r + 6}" font-size="3.1" font-weight="700" fill="{fg}">0°</text>
 <text x="{cx}" y="{cy + r + 4.8}" font-size="3.3" font-weight="800" fill="{fg}" text-anchor="middle">±135° soft limit</text>
 <text x="{cx}" y="{cy + r + 9.0}" font-size="3.0" font-weight="700" fill="{sub}" text-anchor="middle">Ø14 hard stops at ±135.6°</text>
</svg>"""


def svg_trajectory() -> str:
    return f"""<svg viewBox="0 0 104 54" width="100%" {SVG_FONT}>
 {arrow_marker('mt')}
 <line x1="2" y1="46" x2="102" y2="46" stroke="{NAVY}" stroke-width="0.6"/>
 <rect x="5" y="39" width="12" height="7" rx="1" fill="#D9B078" stroke="{NAVY}" stroke-width="0.4"/>
 <circle cx="12" cy="37.4" r="2.2" fill="#1A5CE0"/>
 <line x1="2" y1="18" x2="102" y2="18" stroke="{BLUE}" stroke-width="0.35" stroke-dasharray="1.4 1.2"/>
 <text x="44" y="22.6" font-size="2.8" font-weight="700" fill="{BLUE}">HIVE height 1,116.5 mm</text>
 <path d="M 12 37.4 Q 21 -8 36 17" fill="none" stroke="{NAVY}" stroke-width="1" marker-end="url(#mt)"/>
 <path d="M 12 37.4 Q 52 -2 92 17" fill="none" stroke="{BLUE}" stroke-width="1.2" marker-end="url(#mt)"/>
 <rect x="33" y="17" width="7" height="3.4" rx="0.6" fill="none" stroke="{NAVY}" stroke-width="0.6"/>
 <rect x="89" y="17" width="7" height="3.4" rx="0.6" fill="none" stroke="{BLUE}" stroke-width="0.6"/>
 <line x1="52" y1="30" x2="57" y2="30" stroke="{NAVY}" stroke-width="1"/><text x="58.5" y="31" font-size="2.8" font-weight="800" fill="{NAVY}">68° · close, steep</text>
 <line x1="52" y1="35" x2="57" y2="35" stroke="{BLUE}" stroke-width="1.2"/><text x="58.5" y="36" font-size="2.8" font-weight="800" fill="{BLUE}">50° · far, flat</text>
 <text x="2" y="51.6" font-size="2.4" font-weight="600" fill="{SOFT}">schematic · coaxial hood servo sets any angle in 50°–68°</text>
</svg>"""


def svg_fsm() -> str:
    st = ["IDLE", "INTAKING", "INDEXED_4", "SPINUP_AIM", "GATE_FIRE", "RECOVERY"]
    pos = [(3, 4), (37, 4), (71, 4), (71, 24), (37, 24), (3, 24)]
    out = ""
    for (x, y), s in zip(pos, st):
        active = s in ("SPINUP_AIM", "GATE_FIRE")
        bg = "#1A5CE0" if active else "#EEF4FF"
        fg = "#FFFFFF" if active else NAVY
        out += (f'<rect x="{x}" y="{y}" width="28" height="10" rx="2.4" fill="{bg}" stroke="#1A5CE0" stroke-width="0.75"/>'
                f'<text x="{x + 14}" y="{y + 6.2}" font-size="3.2" font-weight="800" fill="{fg}" text-anchor="middle">{s}</text>')
    return f"""<svg viewBox="0 0 102 44" width="100%" {SVG_FONT}>
 {arrow_marker('mf')}
 {out}
 <path d="M 31 9 L 36 9" stroke="{BLUE}" stroke-width="0.8" marker-end="url(#mf)"/>
 <path d="M 65 9 L 70 9" stroke="{BLUE}" stroke-width="0.8" marker-end="url(#mf)"/>
 <path d="M 85 14 L 85 23" stroke="{BLUE}" stroke-width="0.8" marker-end="url(#mf)"/>
 <path d="M 71 29 L 66 29" stroke="{BLUE}" stroke-width="0.8" marker-end="url(#mf)"/>
 <path d="M 37 29 L 32 29" stroke="{BLUE}" stroke-width="0.8" marker-end="url(#mf)"/>
 <path d="M 17 24 L 17 15" stroke="{BLUE}" stroke-width="0.8" marker-end="url(#mf)"/>
 <path d="M 85 34 C 85 39, 62 39, 51 35" fill="none" stroke="{NAVY}" stroke-width="0.65" stroke-dasharray="1.2 1" marker-end="url(#mf)"/>
 <text x="68" y="42.6" font-size="2.9" font-weight="700" fill="{SOFT}" text-anchor="middle">abort / re-aim from any state</text>
</svg>"""


def svg_pidf() -> str:
    def box(x, y, w, h, t1, t2, fill, c1, c2):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}" stroke="#1A5CE0" stroke-width="0.65"/>'
                f'<text x="{x + w / 2}" y="{y + h / 2 - 0.3}" font-size="3.0" font-weight="800" fill="{c1}" text-anchor="middle">{t1}</text>'
                f'<text x="{x + w / 2}" y="{y + h / 2 + 3.4}" font-size="2.6" font-weight="600" fill="{c2}" text-anchor="middle">{t2}</text>')
    return f"""<svg viewBox="0 0 104 41" width="100%" {SVG_FONT}>
 {arrow_marker('mp')}
 {box(1, 13, 17, 11, "target", "3,000 RPM", "#fff", NAVY, SOFT)}
 {box(26, 2, 22, 11, "kV", "feedforward", "#124AD6", "#fff", "#E5EEFF")}
 {box(26, 24, 22, 11, "kP", "speed error", "#fff", "#1152EE", SOFT)}
 <circle cx="56" cy="18.5" r="3" fill="#fff" stroke="{NAVY}" stroke-width="0.6"/>
 <text x="56" y="19.8" font-size="3.6" font-weight="800" fill="{NAVY}" text-anchor="middle">+</text>
 {box(63, 13, 18, 11, "2× HD Hex", "FLOAT coast", NAVY, "#fff", "#DCE8FF")}
 {box(86, 13, 17, 11, "flywheels", "Ø104.1 mm", "#fff", NAVY, SOFT)}
 <path d="M18 18.5 L 22 18.5 L 22 7.5 L 25.4 7.5" fill="none" stroke="{BLUE}" stroke-width="0.7" marker-end="url(#mp)"/>
 <path d="M22 18.5 L 22 29.5 L 25.4 29.5" fill="none" stroke="{BLUE}" stroke-width="0.7" marker-end="url(#mp)"/>
 <path d="M48 7.5 L 56 7.5 L 56 14.9" fill="none" stroke="{BLUE}" stroke-width="0.7" marker-end="url(#mp)"/>
 <path d="M48 29.5 L 56 29.5 L 56 22.1" fill="none" stroke="{BLUE}" stroke-width="0.7" marker-end="url(#mp)"/>
 <path d="M59 18.5 L 62.4 18.5" stroke="{BLUE}" stroke-width="0.7" marker-end="url(#mp)"/>
 <path d="M81 18.5 L 85.4 18.5" stroke="{BLUE}" stroke-width="0.7" marker-end="url(#mp)"/>
 <path d="M94.5 24 L 94.5 39 L 37 39 L 37 35.6" fill="none" stroke="{NAVY}" stroke-width="0.55" stroke-dasharray="1 0.8" marker-end="url(#mp)"/>
 <text x="77" y="32.4" font-size="2.7" font-weight="700" fill="{SOFT}" text-anchor="middle">encoder feedback</text><text x="77" y="36.0" font-size="2.7" font-weight="700" fill="{SOFT}" text-anchor="middle">desync if |ΔRPM| &gt; 300</text>
</svg>"""


def svg_vision() -> str:
    return f"""<svg viewBox="0 0 102 44" width="100%" {SVG_FONT}>
 {arrow_marker('mv')}
 <g transform="translate(20 25) rotate(-30)">
  <rect x="-11" y="-11" width="22" height="22" rx="2" fill="#D9B078" stroke="{NAVY}" stroke-width="0.5"/>
 </g>
 <circle cx="20" cy="25" r="7" fill="#1A5CE0" fill-opacity="0.25" stroke="#1A5CE0" stroke-width="0.6"/>
 <path d="M 20 25 L 47 8 L 50 19 Z" fill="#1A5CE0" fill-opacity="0.2" stroke="#1A5CE0" stroke-width="0.4"/>
 <rect x="45" y="9" width="6" height="8" rx="0.8" fill="#fff" stroke="{NAVY}" stroke-width="0.6"/>
 <rect x="46.4" y="10.6" width="3.2" height="3.2" fill="{NAVY}"/>
 <text x="48" y="22.8" font-size="2.5" font-weight="700" fill="{NAVY}" text-anchor="middle">HIVE tag</text>
 <text x="20" y="42" font-size="2.6" font-weight="700" fill="{SOFT}" text-anchor="middle">chassis at any heading</text>
 <line x1="57" y1="38" x2="100" y2="38" stroke="{NAVY}" stroke-width="0.5"/>
 <line x1="57" y1="38" x2="57" y2="6" stroke="{NAVY}" stroke-width="0.5"/>
 <path d="M 57 30 L 69 26 L 82 17 L 99 9" fill="none" stroke="{BLUE}" stroke-width="1.1"/>
 <path d="M 57 9 L 69 14 L 82 24 L 99 31" fill="none" stroke="{NAVY}" stroke-width="0.8" stroke-dasharray="1.4 1"/>
 <circle cx="69" cy="26" r="0.9" fill="{BLUE}"/><circle cx="82" cy="17" r="0.9" fill="{BLUE}"/>
 <circle cx="69" cy="14" r="0.9" fill="{NAVY}"/><circle cx="82" cy="24" r="0.9" fill="{NAVY}"/>
 <text x="99" y="6.4" font-size="2.6" font-weight="800" fill="{BLUE}" text-anchor="end">RPM</text>
 <text x="99" y="35.6" font-size="2.6" font-weight="800" fill="{NAVY}" text-anchor="end">hood 68° → 50°</text>
 <text x="78" y="42.4" font-size="2.5" font-weight="700" fill="{SOFT}" text-anchor="middle">tag distance → lookup table</text>
</svg>"""


def svg_auto() -> str:
    pts = [(14, 36), (46, 36), (80, 36)]
    hive = (60, 6)
    s = ""
    for x, y in pts:
        ang = math.degrees(math.atan2(hive[1] - y, hive[0] - x))
        s += (f'<rect x="{x - 6}" y="{y - 6}" width="12" height="12" rx="1.6" fill="#D9B078" stroke="{NAVY}" stroke-width="0.5"/>'
              f'<g transform="translate({x} {y}) rotate({ang:.1f})"><circle r="3.6" fill="#1A5CE0"/><rect x="0" y="-1.1" width="8" height="2.2" rx="1" fill="#1A5CE0"/></g>'
              f'<line x1="{x}" y1="{y}" x2="{hive[0]}" y2="{hive[1]}" stroke="{BLUE}" stroke-width="0.4" stroke-dasharray="1 1"/>')
    return f"""<svg viewBox="0 0 100 48" width="100%" {SVG_FONT}>
 {arrow_marker('ma')}
 <path d="M 6 36 L 94 36" stroke="{NAVY}" stroke-width="0.8" stroke-dasharray="2 1.4" marker-end="url(#ma)"/>
 {s}
 <polygon points="{hive[0] - 6},{hive[1] + 3} {hive[0] + 6},{hive[1] + 3} {hive[0]},{hive[1] - 4}" fill="#F6D44B" stroke="{NAVY}" stroke-width="0.5"/>
 <text x="{hive[0] + 8}" y="{hive[1] + 1}" font-size="3" font-weight="800" fill="{NAVY}">HIVE</text>
 <text x="50" y="47" font-size="2.7" font-weight="700" fill="{SOFT}" text-anchor="middle">chassis translates on a straight spline · turret keeps aim</text>
</svg>"""


def svg_fieldcentric() -> str:
    def bot(x, ang):
        return (f'<g transform="translate({x} 22) rotate({ang})"><rect x="-8" y="-8" width="16" height="16" rx="1.8" fill="#D9B078" stroke="{NAVY}" stroke-width="0.5"/>'
                f'<polygon points="-3,-5 3,-5 0,-8.5" fill="{NAVY}"/></g>')
    return f"""<svg viewBox="0 0 100 44" width="100%" {SVG_FONT}>
 {arrow_marker('mc')}
 {bot(20, 0)}{bot(52, 45)}{bot(84, -100)}
 <line x1="20" y1="10" x2="20" y2="2.5" stroke="{BLUE}" stroke-width="1.1" marker-end="url(#mc)"/>
 <line x1="52" y1="10" x2="52" y2="2.5" stroke="{BLUE}" stroke-width="1.1" marker-end="url(#mc)"/>
 <line x1="84" y1="10" x2="84" y2="2.5" stroke="{BLUE}" stroke-width="1.1" marker-end="url(#mc)"/>
 <text x="52" y="38" font-size="2.9" font-weight="800" fill="{NAVY}" text-anchor="middle">stick ↑ = field forward, whatever the heading</text>
 <text x="52" y="42.4" font-size="2.6" font-weight="600" fill="{SOFT}" text-anchor="middle">joystick vector rotated by Control Hub IMU yaw (BHI260AP)</text>
</svg>"""


def svg_gamepad(color: str) -> str:
    return f"""<svg viewBox="0 0 60 34" width="100%">
 <path d="M14 4 H46 C54 4 58 12 58 21 C58 29 54 32 50 32 C46 32 44 26 40 24 H20 C16 26 14 32 10 32 C6 32 2 29 2 21 C2 12 6 4 14 4 Z" fill="{color}" stroke="#0A1433" stroke-width="0.8"/>
 <circle cx="17" cy="20" r="4.6" fill="#fff" fill-opacity="0.9"/><circle cx="37" cy="22" r="4.6" fill="#fff" fill-opacity="0.9"/>
 <circle cx="47" cy="11.5" r="1.7" fill="#fff"/><circle cx="51" cy="15" r="1.7" fill="#fff"/><circle cx="43" cy="15" r="1.7" fill="#fff"/><circle cx="47" cy="18.5" r="1.7" fill="#fff"/>
 <rect x="10.5" y="9.5" width="7" height="2.3" rx="0.6" fill="#fff"/><rect x="12.85" y="7.2" width="2.3" height="7" rx="0.6" fill="#fff"/>
 <rect x="10" y="1" width="9" height="2.6" rx="1.2" fill="#0A1433"/><rect x="41" y="1" width="9" height="2.6" rx="1.2" fill="#0A1433"/>
</svg>"""


def svg_donut() -> str:
    own = D["budget"]["owned_pct"]
    r, c = 15.9155, 2 * math.pi * 15.9155
    return f"""<svg viewBox="0 0 42 42" width="100%" {SVG_FONT}>
 <circle cx="21" cy="21" r="{r}" fill="none" stroke="#1A5CE0" stroke-width="6"/>
 <circle cx="21" cy="21" r="{r}" fill="none" stroke="#F2A93B" stroke-width="6.6" stroke-dasharray="{c * (100 - own) / 100:.3f} {c:.3f}" transform="rotate(-90 21 21)"/>
 <text x="21" y="20.4" font-size="5.4" font-weight="900" fill="{NAVY}" text-anchor="middle">3.4%</text>
 <text x="21" y="24.4" font-size="2.3" font-weight="700" fill="{SOFT}" text-anchor="middle">new spend</text>
</svg>"""


def mass_bar() -> str:
    m = R["mass_breakdown_g"]
    rows = [("Strafer V5 chassis", m["gobilda_strafer_v5_complete"], "#0A1433"),
            ("Birch + doublers", m["birch_plywood_4mm_v29_with_doublers"], "#D9B078"),
            ("102 printed parts", m["printed_petg_and_pla_102_parts"], "#1A5CE0"),
            ("26 Gecko tyres", m["cast_silicone_30a_26_gecko_tires"], "#3A3F4B"),
            ("Upper motors + servos", m["motors_and_servos_4m_3s_upper"], "#6E8FE0"),
            ("Hubs, battery, C270", m["electronics_hubs_battery_switch_c270"], "#F2A93B"),
            ("Shafts, chain, bolts", m["flywheels_hex_shafts_chains_bearings_fasteners"], "#9AA6BF")]
    tot = m["total_g"]
    seg = "".join(f'<div style="width:{v / tot * 100:.2f}%;background:{c}"></div>' for _, v, c in rows)
    leg = "".join(f'<div class="xs" style="display:flex;align-items:center;gap:1.2mm"><span style="width:2.4mm;height:2.4mm;border-radius:0.6mm;background:{c};flex:none"></span><p class="xs"><strong>{v:,} g</strong> {n}</p></div>' for n, v, c in rows)
    return f"""<div style="display:flex;height:4.2mm;border-radius:2pt;overflow:hidden;margin:1.4mm 0 1.6mm">{seg}</div>
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:0.5mm 3mm">{leg}</div>"""


# =================================================================== pages
def p00() -> str:
    return f"""
<section class="page cover" id="p00">
  <img class="cv-bg" src="../assets/design/yaku_stipple_bg_a4.png" alt="">
  <img class="cv-sketch" src="../assets/design/pulsar_yaku_cutout_top.png" alt="">
  <svg class="cv-title" viewBox="0 0 360 312" width="127mm" height="110.06mm" font-family="Montserrat">
    <defs><linearGradient id="cg" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="300" y2="312">
      <stop offset="0" stop-color="#0D35A8"/><stop offset="0.55" stop-color="#165DFF"/><stop offset="1" stop-color="#2E8BFF"/></linearGradient></defs>
    <g fill="url(#cg)">
      <text x="-6" y="93" font-size="129" font-weight="900" letter-spacing="-4.5">PUL</text>
      <text x="-6" y="201" font-size="129" font-weight="900" letter-spacing="-4.5">SAR</text>
      <text x="0" y="238" font-size="21" font-weight="800" letter-spacing="0.6">ENGINEERING</text>
      <text x="0" y="261" font-size="21" font-weight="800" letter-spacing="0.6">PORTFOLIO</text>
      <text x="-2" y="309" font-size="48" font-weight="900" letter-spacing="-1">38924</text>
    </g>
  </svg>
  <div class="cv-motto">One turret that aims on its own.<br><b>26</b> wheels we cast ourselves.<br>One sheet of birch.<br><b>0</b> extra parts bought.</div>
  <div class="cv-meta">
    <div class="cv-logos"><img src="{I('pulsar_logo_blue.png')}" alt=""><img src="{I('bil_logo_navy.png')}" alt=""></div>
    <div class="ln big">TEAM PULSAR · FTC #38924</div>
    <div class="ln">KYZYLORDA BIL · KAZAKHSTAN</div>
    <div class="cv-rule"></div>
    <div class="ln">AKTOBE REGIONAL · 12 DEC 2026</div>
    <div class="ln">BIOBUZZ™ 2026–2027</div>
    <div class="ln">ROOKIE SEASON · ROBOT V2.9</div>
  </div>
</section>"""


def p01() -> str:
    g = {"11th": [], "10th": [], "9th": [], "8th": []}
    for m in T["members"]:
        g[m["grade"]].append(m)
    short_role = {
        "Tampysh Yerasyl": "CAD Designer · PulSim maintainer",
        "Sungatuly Adilet": "Builder · exchange-call host",
    }
    rows = ""
    for grade, ms in g.items():
        cards = "".join(
            f'<div class="card" style="flex:1 1 0;padding:1.6mm 2mm;min-width:0">'
            f'<div class="lab" style="font-size:5.4pt;letter-spacing:0.12em;margin-bottom:0.5mm">{m["subteam"]}</div>'
            f'<p style="font-size:7.5pt;font-weight:800;color:#0A1433;line-height:1.15">{m["name"]}</p>'
            f'<p style="font-size:6.5pt;line-height:1.2;color:#3B4A72">{short_role.get(m["name"], m["role"])}</p></div>'
            for m in ms)
        rows += (f'<div style="display:flex;gap:1.6mm;align-items:stretch;margin-top:1.6mm">'
                 f'<div style="width:17mm;flex:none;display:flex;flex-direction:column;justify-content:center">'
                 f'<div style="font-weight:900;font-size:13pt;color:#1152EE;line-height:1">{grade}</div>'
                 f'<div class="cap">grade · {len(ms)}</div></div>{cards}</div>')
    heritage = "".join(
        f'<div style="display:flex;gap:2.4mm;align-items:flex-start;margin-top:1.8mm">'
        f'<div style="width:5.4mm;height:5.4mm;border-radius:50%;background:{c};color:#fff;font-weight:800;font-size:7pt;display:flex;align-items:center;justify-content:center;flex:none">{i}</div>'
        f'<div><p style="font-weight:800;color:#0A1433;font-size:8.4pt;line-height:1.2">{a}</p><p class="xs" style="color:#3B4A72">{b}</p></div></div>'
        for i, (a, b, c) in enumerate([
            ("Champion's Award", "Qyzylorda FLL Regional 2025–2026", "#6E8FE0"),
            ("Qualified & competed", "Ontustik FIRST Qualifier 2026", "#3C6CE6"),
            ("Programming Mastery Award", "Central Asia FIRST Championship 2026", "#1152EE")], 1))
    body = f"""
<div class="cz">
 <div class="glass" style="position:absolute;top:0;left:0;right:0;height:80mm;padding:4mm 4.5mm;display:flex;gap:5mm">
   <div style="width:84mm;flex:none">
     <div class="photo" style="height:60mm"><img src="{I('team_bitly9_central_asia_award.jpg')}" alt=""></div>
     <p class="cap" style="margin-top:1.2mm">Bitly9 — the FLL team Pulsar grew from — with the Programming Mastery Award, Central Asia FIRST Championship 2026.</p>
   </div>
   <div style="flex:1;min-width:0;display:flex;flex-direction:column">
     <div class="lab">Our roots</div>
     <h3 style="font-size:13pt">From FLL Bitly9 to FTC rookies</h3>
     <p class="sm" style="margin-top:0.5mm">Pulsar grew out of <b>Bitly9</b>, the FLL team of <strong>Kyzylorda Bilim-Innovation Lyceum (BIL)</strong>. This season we carried that programming culture into FTC as a <b>rookie team of 11 students</b> — with one CNC sheet of birch, a 3D printer and the REV kit our school already owned.</p>
     {heritage}
     <div style="display:flex;align-items:center;gap:2.6mm;margin-top:auto;padding-top:1.4mm">
       <div class="photo" style="width:17mm;height:11.3mm;border-radius:3pt"><img src="{I('bitly9_logo.jpg')}" alt=""></div>
       <span style="font-weight:900;color:#1152EE;font-size:12pt">→</span>
       <img src="{I('pulsar_logo_blue.png')}" style="height:11mm" alt="">
       <img src="{I('bil_logo_blue.png')}" style="height:11mm;margin-left:auto" alt="">
     </div>
   </div>
 </div>
 <div class="glass" style="position:absolute;top:83mm;left:0;right:0;height:88mm;padding:3.2mm 4.5mm">
   <div style="display:flex;justify-content:space-between;align-items:baseline">
     <h3>11 students · 4 grades · one succession pipeline</h3>
     <div class="cap">9 of 11 return in 2027–28</div>
   </div>
   {rows}
   <p class="xs" style="margin-top:1.4mm"><strong>Knowledge transfer:</strong> Batyrzhan (11th) trains <b>Isa (9th)</b> in FTC SDK Java and control loops; Abay (10th) trains <b>Kadir (9th)</b> in media; Alisher hands regional outreach to the 10th-grade core; Arman (8th) owns the BOM and budget for 4 more seasons.</p>
 </div>
 <div style="position:absolute;top:174mm;left:0;right:0;height:52.5mm;display:flex;gap:4mm">
   <div class="glass" style="flex:1;padding:3.4mm 4.2mm">
     <div class="lab">How we engineer</div>
     <h4>Code-as-CAD: one source of truth</h4>
     <p class="xs" style="margin-top:0.8mm"><strong>Problem.</strong> 20 plywood plates, 102 printed parts and ~300 COTS instances: one moved shaft could silently break a hole pattern, a chain length or a clearance.</p>
     <p class="xs" style="margin-top:0.8mm"><strong>Solution.</strong> One Python generator, <b>v2_design.py</b>, writes the Onshape FeatureScript, CNC DXFs and 65 STLs from the same numbers. Every change re-runs an SDF collision solver and a hole auditor: <b>0 critical collisions</b> and <b>37 → 0 hole defects</b> before we cut wood.</p>
   </div>
   <div class="glass" style="flex:1;padding:3.4mm 4.2mm;display:flex;gap:3mm">
     <div style="flex:1;min-width:0">
       <div class="lab">How we onboard</div>
       <h4>A manual built for former-FLL builders</h4>
       <p class="xs" style="margin-top:0.8mm"><strong>Problem.</strong> Our builders grew up on LEGO instructions, not on FTC assembly drawings.</p>
       <p class="xs" style="margin-top:0.8mm"><strong>Solution.</strong> We auto-generated a <b>107-page, 85-step LEGO-style manual</b> — one page per joint, 320+ Onshape renders. Builder questions flowed back into it, and <b>V2.9 is physically assembled</b> for Aktobe Regional.</p>
     </div>
     <img src="{I('step12.png')}" style="width:24mm;align-self:center" alt="">
   </div>
 </div>
 <div class="glass" style="position:absolute;top:229.5mm;left:0;right:0;height:9.5mm;padding:0 4.5mm;display:flex;align-items:center;gap:3mm">
   <div class="lab" style="margin:0;flex:none">Judge index</div>
   <p class="xs" style="font-weight:600"><strong>Design</strong> 3–8 · <strong>Innovate</strong> 5, 7, 13 · <strong>Think</strong> 2, 9 · <strong>Control</strong> 10–11 · <strong>Reach &amp; Inspire</strong> 12–13 · <strong>Connect</strong> 14 · <strong>Sustain</strong> 1, 15</p>
 </div>
</div>"""
    return shell(1, "Who we are", "Team Pulsar &amp; Workflow", "PULSAR",
                 "From FLL Programming Mastery to a physically finished FTC robot in our rookie season — 11 students, one code-driven workflow.", body, theme="white")


def p02() -> str:
    asks = [
        ("HIVE goal, 1,116.5 mm high", "Aim without turning the chassis: a <b>±135° turret</b> and a <b>50°–68° hood</b>."),
        ("4 preloads (G304) + possession limit", "A <b>4-ball internal corridor</b> held by a servo gate."),
        ("Balls trapped on the GARDEN wall", "A <b>folding scoop</b> that tucks inside the start box."),
        ("457.2 mm start cube", "<b>451.8 × 443.6 × 420.5 mm</b> start size, verified in CAD."),
    ]
    ask_html = "".join(
        f'<div style="flex:1;min-width:0;padding:0 2.6mm;{"border-left:1pt solid rgba(255,255,255,0.32)" if i else ""}">'
        f'<p style="font-weight:800;font-size:8.0pt;color:#FFFFFF;line-height:1.25">{a}</p>'
        f'<p class="xs" style="margin-top:0.8mm;color:rgba(235,244,255,0.95)">→ {b}</p></div>' for i, (a, b) in enumerate(asks))
    nodes = [
        ("V1", "26 Nov", "Fixed-shooter box", "v1_robot.png",
         "14-wheel intake and a 35° ramp proved the ball path.",
         "Shooter fixed 60° rearward — the whole robot turned to aim; 58-link chain needed tensioners.",
         "Aiming must be decoupled from driving."),
        ("V2.0 → V2.1", "26–27 Nov", "First turret", "v21_iso_front.png",
         "±135° turret with a center feed through the ring.",
         "Bracket-mounted shooter motors reached |X| = 186.5 mm (192.5 mm sweep); 90 steel balls had to be bought.",
         "Check tolerances at the output, not at the motor."),
        ("V2.2 → V2.4", "27–28 Nov", "4 mm birch + audits", "step13.png",
         "All 20 plates on one 1500 × 750 mm sheet; hole auditor fixed 37 → 0 defects.",
         "4 mm plates keep only (4/6)³ ≈ 30% of 6 mm bending stiffness.",
         "Let scripts find mistakes before the CNC router does."),
        ("V2.6", "2 Dec", "Kit-only robot", "kit_rotor.png",
         "Zero purchases: printed PETG sliding ring, printed 10T sprockets, shafts cut from kit bars.",
         "Plain-ring friction and printed sprockets still had to prove themselves on hardware.",
         "Design for the parts you own, not the catalogue."),
        ("V2.8 → V2.9", "6 Dec", "Built for Aktobe", "v29_robot_front.png",
         "Physically assembled; solid outer rails + glued doublers; birch + Pulsar Blue.",
         "Our first cut outer plates cracked across the 19 mm legs during assembly.",
         "Remove the weak section — don't just thicken it."),
    ]
    rows = ""
    for i, (v, d, name, img, s, w, l) in enumerate(nodes):
        left = i % 2 == 0
        txt = (f'<div style="flex:1;min-width:0;{"text-align:right;" if left else ""}">'
               f'<div style="display:inline-flex;align-items:baseline;gap:2mm;{"flex-direction:row-reverse;" if left else ""}">'
               f'<span style="background:#FFFFFF;color:#1152EE;font-weight:900;font-size:10.5pt;line-height:1;padding:0.7mm 2.2mm;border-radius:1.5pt">{v}</span>'
               f'<span style="font-size:7pt;color:#DCEBFF;font-weight:700;letter-spacing:0.1em">{d.upper()}</span></div>'
               f'<p style="font-weight:800;font-size:9.0pt;color:#FFFFFF;margin:0.5mm 0 0.5mm">{name}</p>'
               f'<p class="xs"><strong>Strength:</strong> {s}</p><p class="xs"><strong>Weakness:</strong> {w}</p>'
               f'<p class="xs" style="color:#FFFFFF;font-weight:700">Lesson: {l}</p></div>')
        pic = f'<div style="height:100%;display:flex;align-items:center;justify-content:center" class="glow"><img src="{I(img)}" style="max-height:33mm;max-width:{48 if "rotor" in img else 64}mm" alt=""></div>'
        dot = '<div style="display:flex;justify-content:center;align-items:center"><div style="width:4mm;height:4mm;border-radius:50%;background:#FFFFFF;border:1.1mm solid rgba(255,255,255,0.35);box-sizing:content-box"></div></div>'
        rows += f'<div style="display:grid;grid-template-columns:1fr 12mm 1fr;align-items:center;height:36mm">{txt + dot + pic if left else pic + dot + txt}</div>'
    body = f"""
<div class="cz">
 <div class="glass" style="position:absolute;top:0;left:0;right:0;height:40mm;padding:3.4mm 4mm">
   <h3>What BIOBUZZ™ asks → what we built</h3>
   <div style="display:flex;margin-top:1.8mm">{ask_html}</div>
   <p class="xs" style="margin-top:1.8mm;font-weight:600;color:rgba(235,244,255,0.95)"><strong>Design priorities, ranked:</strong> 1 score into the HIVE from anywhere · 2 full-width intake · 3 fast to service · 4 build only from parts we own</p>
 </div>
 <div class="glass" style="position:absolute;top:44mm;left:0;right:0;bottom:0;padding:2.4mm 4mm">
   <div style="position:absolute;left:50%;top:6mm;bottom:6mm;width:0;border-left:1.5pt solid rgba(255,255,255,0.45)"></div>
   {rows}
 </div>
</div>"""
    return shell(2, "Strategy &amp; iteration", "A Long Journey", "STRATEGY",
                 "From a fixed-shooter box to a ±135° turret robot between 26 Nov and 6 Dec 2026 — every revision answered a problem the last one revealed.", body, theme="cobalt")


def p03() -> str:
    # robot image placed at x=42, y=92 mm, width 126 mm; source crop (270,70)-(1340,990)
    sats = [
        ("Shooter &amp; Hood", "step20.png", "Two face-mounted REV HD Hex 3:1 motors overdriven 1.5× to <b>3,000 RPM</b> flywheels, coaxial <b>50°–68°</b> hood, gear-driven feeder.", 8, 33, 70, 39),
        ("Center-Feed Turret", "mod_C.png", "<b>±135°</b> on our 3-part printed PETG sliding ring with a <b>Ø160 mm</b> open bore; Core Hex drive at <b>3.73 : 1</b>.", 132, 33, 70, 36),
        ("Garden Scoop", "step08.png", "Folding front bar with a <b>55 × 15 mm</b> wedge (132° servo limit) that pulls wall balls into T1.", 5, 106, 47, 39),
        ("Vision &amp; Electronics", "cam_iso.png", "<b>20°</b>-tilted Logitech C270 on the turret; Control + Expansion Hubs in a <b>340 × 92.5 mm</b> rear window; main switch recessed 6 mm.", 159, 150, 47, 47),
        ("Active Intake", "step05.png", "6 chain-linked roller stages carrying <b>26 cast 30A Gecko wheels</b>, all on one 20:1 motor.", 8, 206, 70, 36),
        ("Drivetrain", "step01.png", "goBILDA Strafer V5, 4× Yellow Jacket 312 RPM on <b>104 mm</b> mecanum: <b>1.70 m/s</b> calculated.", 112, 208, 70, 36),
    ]
    sat_html = "".join(
        f'<div class="card sat" style="left:{x}mm;top:{y}mm;width:{w}mm;height:{h}mm"><div class="im"><img src="{I(img)}" alt=""></div>'
        f'<h4>{t}</h4><p>{txt}</p></div>' for t, img, txt, x, y, w, h in sats)

    def P(px, py):
        return 42 + (px - 270) * 126 / 1070, 92 + (py - 70) * 126 / 1070
    hood, ring, sw, garden, roll, wheel = P(800, 172), P(965, 418), P(1185, 480), P(430, 468), P(560, 690), P(882, 872)
    arrows = [
        f"M 78 55 C 96 55, {hood[0]} 80, {hood[0]:.1f} {hood[1] - 2:.1f}",
        f"M 150 69 C 150 96, {ring[0] + 10:.1f} {ring[1] - 14:.1f}, {ring[0] + 1:.1f} {ring[1] - 2:.1f}",
        f"M 52 122 C 58 122, {garden[0] - 2:.1f} {garden[1] - 8:.1f}, {garden[0]:.1f} {garden[1] - 1.5:.1f}",
        f"M 159 168 C 152 168, {sw[0] + 6:.1f} {sw[1] + 10:.1f}, {sw[0] + 1:.1f} {sw[1] + 2:.1f}",
        f"M 56 206 C 56 190, {roll[0] - 4:.1f} {roll[1] + 10:.1f}, {roll[0]:.1f} {roll[1] + 2:.1f}",
        f"M 126 208 C 126 198, {wheel[0] + 6:.1f} {wheel[1] + 12:.1f}, {wheel[0] + 1:.1f} {wheel[1] + 3:.1f}",
    ]
    svg = (f'<svg class="arrows" viewBox="0 0 210 297">{arrow_marker("ma3", "#2266FF")}'
           + "".join(f'<path d="{d}" fill="none" stroke="#2266FF" stroke-width="0.95" stroke-linecap="round" marker-end="url(#ma3)"/>' for d in arrows)
           + "</svg>")
    body = f"""
<div class="stage" style="left:38mm;top:86mm;width:134mm;height:122mm"></div>
<img src="{I('v29_robot_front.png')}" style="position:absolute;left:42mm;top:92mm;width:126mm" alt="">
<div style="position:absolute;left:42mm;top:89mm;width:46mm" class="cap">Pulsar V2.9 as built:<br>natural birch + Pulsar Blue PETG</div>
{sat_html}
{svg}
<div class="glass" style="position:absolute;left:12mm;right:12mm;top:248.5mm;height:29mm;padding:2.0mm 4mm">
  <div style="display:flex;justify-content:space-between;align-items:baseline">
    <p class="xs"><strong>Start 451.8 × 443.6 × 420.5 mm</strong> (limit 457.2) · <strong>8/8 motors · 3/8 servos</strong> · <strong>~11.2 kg</strong> calculated from CAD + vendor BOM</p>
    <p class="cap">where the 11,150 g goes</p>
  </div>
  {mass_bar()}
</div>"""
    return shell(3, "Robot overview", "Getting to know Pulsar", "V2.9",
                 "Pulsar V2.9 is physically built: a turret robot that drives, aims and feeds at the same time.", body, theme="ice")


def p04() -> str:
    pc = R["plywood_comparison"]
    return story(
        4, "Subsystem · chassis", "Chassis &amp; Frame", "BASE",
        "One sheet of 4 mm birch: a 1.68 kg frame instead of 6.68 kg in aluminium — and a crack that taught us to redesign, not reinforce.",
        [("step01.png", "goBILDA Strafer V5 + 104 mm mecanum"),
         ("kit_outer_birch.png", "Cut outer plate with 19 mm legs — cracked in assembly"),
         ("v28_outer_plate_birch.png", "V2.8 solid-rail outer plate (CNC, 434 × 255 mm)")],
        "V1 sat on a <b>goBILDA Strafer V5</b> (4× Yellow Jacket 19.2:1, 312 RPM) with 6 mm plywood side plates. We corrected the CAD wheel to the real <b>104 mm mecanum</b>, so clearances are exact and free speed is <b>π × 0.104 m × 312 ÷ 60 = 1.70 m/s</b>.",
        [("To nest the whole robot on one CNC sheet we switched to 4 mm birch, which keeps only <b>(4 ÷ 6)³ ≈ 30%</b> of a 6 mm plate's bending stiffness.",
          "Inner plates and deck stay truss-lightened, and all <b>20 plates fit one 1500 × 750 mm sheet</b>. ArtCAM dog-bone reliefs suit the 3.175 mm router bit, and a <b>TEST_4mm</b> coupon is cut first to check slot fits."),
         ("On 6 Dec, during assembly, our first cut outer plates <b>cracked across the 19 mm legs</b> at the wheel-arch apex.",
          "V2.8 removed the legs: a <b>continuous solid rail</b> from arch to arch plus a glued <b>4 mm birch doubler F4-01D</b> (264 × 34 mm, 8,470 mm²) on the inner face. Net wood across the weak line grew from <b>63–76 mm to 211–241 mm</b>, and the 8 mm doubled strip is <b>(8 ÷ 4)³ = 8× stiffer</b>.")],
        f"""<p>Every plate is generated in code, so the mass is calculated, not guessed:</p>
<div class="math" style="margin-top:1.4mm">{pc['v29_volume_cm3']:,} cm³ × 0.68 g/cm³ = <b>{pc['birch_mass_kg']:.2f} kg</b> birch<br>{pc['v29_volume_cm3']:,} cm³ × 2.70 g/cm³ = {pc['aluminum_6061_equiv_kg']:.2f} kg in 6061 Al<br>saving <b>−{pc['mass_saved_kg']:.2f} kg (−{pc['mass_saved_pct']}%)</b> · solid V2.8 sides cost only <b>+{pc['v28_doubler_added_mass_g']} g</b></div>""",
        f"""<img src="{I('plywood_sheet_map.png')}" style="width:100%" alt=""><p class="cap" style="margin-top:1mm;text-align:center">All 20 plates nested on one 1500 × 750 mm sheet (V2.4 map; V2.8 recut only the two outer plates)</p>""",
        "The distinction of our frame is that it is light, cheap and verified before it is cut:",
        [f"<b>−{pc['mass_saved_kg']:.2f} kg vs aluminium</b> — leaves mass for a 26-wheel intake and a turret; the whole robot is <b>~11.2 kg</b> (calculated).",
         "<b>+60 g for 8× local stiffness</b> — the crack was fixed without recutting the other 18 plates.",
         "<b>Low centre of mass</b>: battery cradle at Z = 30–53 mm; main switch recessed 6 mm behind a 27.5 × 10.6 mm cutout.",
         "<b>One flip, two colours</b>: a single double-sided red/blue VARSITY 38924 sign swaps alliance in seconds."],
        theme="white")


def p05() -> str:
    return story(
        5, "Subsystem · intake", "Active Intake", "INTAKE",
        "26 silicone wheels we cast ourselves, and a 55 × 15 mm wedge that pulls balls off the wall.",
        [("gecko_mould_exploded.png", "Our 9-part reusable PETG mould"),
         ("gecko_wheel_iso.png", "Gecko wheel: Ø48 × 22 mm, 30A silicone on a PETG hex core"),
         ("step08.png", "Front rollers + folding Garden scoop")],
        "V1 used 14 rollers behind rigid front bars. Kit rubber wheels slipped on the smooth <b>Ø71 mm POLLEN</b> and touched it at a single hard point instead of wrapping around it.",
        [("Compliant intake wheels are imported and expensive, and hard wheels cannot squeeze around an incoming ball.",
          "We designed the <b>Gecko wheel</b>: <b>Ø48 × 22 mm, 30A Shore silicone</b>, 9 wavy compliant spokes and tread studs, cast straight onto a toothed PETG 5 mm-hex core in our own <b>9-part reusable mould</b>. One batch of 28 wheels used <b>12,040 ₸</b> of silicone; <b>26</b> run on the robot."),
         ("Balls resting against the field wall in the GARDEN never reached roller T1, and a flat bar only pushed them away.",
          "A folding <b>Garden U-frame</b> carries an asymmetric <b>55 × 15 mm wedge</b>: a 40 mm gentle entry slope and a 15 mm steep pull-back face. It sweeps <b>19.4 mm</b> above the floor — below the ball's <b>35.5 mm equator</b> — so the ball rolls in instead of escaping. The servo is limited to <b>132°</b>, keeping the deployed length at 532.6 mm (R105 ≤ 610 mm).")],
        f"""<p>Tooling became a product of its own: <strong>9-part PETG mould → 30A silicone poured through a Ø9 sprue → 28 compliant wheels</strong>. Folded, the scoop clears the inner plates by <b>5.8 mm</b>; deployed, it stops at the hardware limit.</p>
<div style="display:flex;align-items:center;gap:2mm;margin-top:1.6mm"><img src="{I('gecko_mould_base.png')}" style="height:15mm" alt=""><span style="font-weight:900;color:#1152EE;font-size:13pt">→</span><img src="{I('gecko_wheel_front.png')}" style="height:15mm" alt=""><span class="cap" style="margin-left:1mm">inserts on the base → finished wheel</span></div>""",
        svg_wedge(),
        "The distinction of our intake is that it grips every ball it touches, from the floor or from the wall:",
        ["<b>Tunable grip</b> — 30A silicone compresses around POLLEN instead of skidding on it.",
         "<b>Reusable in-house tooling</b> — a torn wheel is re-cast in our lab, not re-ordered.",
         "<b>Rule-safe by hardware</b> — the 132° servo limit keeps the deployed robot inside R105.",
         "<b>No wall dead zone</b> — the wedge reaches under the ball's equator (19.4 mm vs 35.5 mm)."],
        theme="ice")


def p06() -> str:
    return story(
        6, "Subsystem · transfer", "Transfer &amp; Gate", "TRANSFER",
        "One motor drives six roller stages through 186 chain links — with zero tensioners — into a turret that can face anywhere.",
        [("step03.png", "35° ramp + R90 corridor between the inner plates"),
         ("v21_section_iso.png", "Half-section: the ball path from floor to turret"),
         ("mod_D.png", "Horizontal servo gate (REV-41-3334)")],
        "V1 carried balls on one long <b>58-link chain</b> that needed tensioners, and an under-deck kicker left a dead zone right below the flywheel.",
        [("Tensioners add friction and slip under shock, and roller <b>T5</b> on the inner curve must spin opposite to T1–T4.",
          "<b>v2_design.py</b> places every shaft so all <b>6 #25 chain loops</b> (30 + 30 + 30 + 30 + 34 + 32 = <b>186 links</b>) are exact multiples of the <b>6.35 mm pitch — 0 tensioners</b>. A 60T/60T gear pair reverses T5, and the whole train runs from <b>one REV HD Hex with a 20:1 UltraPlanetary</b>."),
         ("Handing balls from a fixed chassis into a turret that can point anywhere in ±135° — without jamming.",
          "Balls climb a <b>35° ramp</b> into an R90 formed curve and a <b>75 mm vertical corridor on the turret axis</b>. Roller T6 reaches up inside the <b>Ø160 mm bore</b> (Z ≤ 235 mm) and overlaps the gear-driven feeder (Z 228–294 mm), so a ball is always gripped. A horizontal gate blade with <b>0.70 mm</b> slot clearance holds 4 balls until we fire.")],
        """<p>Six stages, one motor, one chain plan solved in code. The wheel count tapers as the corridor narrows: <strong>T1 7 · T2 6 · T3 3 · T4 3 · T5 3 (reversed) · T6 2</strong>, plus 2 feeder wheels in the turret = <b>26 Gecko wheels</b>.</p>""",
        svg_chain(),
        "The distinction of our transfer is that a ball is never pushed blind on its way up:",
        ["<b>Continuous grip</b> — overlapping stages hand the ball from floor to flywheel.",
         "<b>True center-axis feed</b> — the corridor sits on the turret axis, so transfer works at any yaw.",
         "<b>4-ball storage</b> behind a servo gate, matching the 4 preloads of G304.",
         "<b>1 motor for 6 roller axes</b> — leaving the actuator budget for turret and shooter (8/8 motors)."],
        theme="white")


def p07() -> str:
    return story(
        7, "Subsystem · turret", "Rotating Turret", "TURRET",
        "A ±135° turret on a bearing we printed ourselves: 0 bought balls, a Ø160 mm open center, 180° in 0.90 s.",
        [("kit_corehex.png", "REV Core Hex (72:1) that drives the z30 pinion"),
         ("kit_stator.png", "Printed PETG stator ring (T01A / T01B)"),
         ("mod_C.png", "T03 rotor with integrated m = 2, z112 ring gear")],
        "V1 had no turret, so aiming meant turning the whole robot. V2.1 added a turret riding on <b>90 Ø6 mm steel balls</b> in a printed raceway.",
        [("Lazy-Susan bearings block the Ø160 mm center feed, and the 90 balls were a purchase our <b>zero-budget V2.6</b> could not make.",
          "We designed a <b>3-part printed PETG plain sliding slewing ring</b>: T01A lower stator, T01B upper stator and T03 rotor with an integrated <b>m = 2.0, z112</b> ring gear, 0.4 mm running clearances and optional graphite dry lube — <b>0 extra COTS bought</b>."),
         ("Early square stop blocks sat <b>0.25 mm</b> from the gear tips, the pinion could creep along its shaft, and cables could over-twist.",
          "The z30 pinion shaft is now <b>captured at both ends</b> through a deck bearing; stops became round <b>Ø14 mm posts on R125</b> (more than 4 mm from the teeth, hard limit ±135.6°); wires run in a <b>270° rear drag tray</b> (R135–160 mm).")],
        """<p>We proved the gear mesh before printing it:</p>
<div class="math" style="margin-top:1.4mm">ratio 112 ÷ 30 = <b>3.73 : 1</b><br>center distance a = <b>142.25 mm</b><br>41-step involute check: overlap <b>0.000 mm²</b><br>min flank gap <b>0.325 mm</b><br>125 RPM ÷ 3.733 = 33.5 RPM → <b>180° in 0.90 s</b></div>""",
        f'<div style="width:64mm;margin:0 auto">{svg_polar(dark=True)}</div>',
        "The distinction of our turret is that the robot never has to turn to shoot:",
        ["<b>270° of aim while driving</b> — the chassis follows its path, the turret follows the HIVE.",
         "<b>Ø160 mm unobstructed center</b> — the ball path goes straight through the bearing.",
         "<b>Printed overnight</b> on our Bambu Lab A1 — 0 bought bearings or balls.",
         "<b>Double-guarded</b>: a ±135° software limit 0.6° before the ±135.6° printed stops."],
        theme="cobalt")


def p08() -> str:
    return story(
        8, "Subsystem · shooter", "Shooter &amp; Outtake", "SHOOTER",
        "Dual flywheels at 3,000 RPM (16.35 m/s), a 50°–68° coaxial hood, and a feeder that costs zero motors.",
        [("mod_A.png", "UltraPlanetary face-mounted to printed brackets"),
         ("fig20a.png", "Side cut: Ø104 flywheel, 62 mm gap, ribbed hood"),
         ("step20.png", "Complete dual-motor carriage and hood")],
        "V2.0 hung two <b>REV HD Hex 3:1</b> motors on stock 7.7 mm REV-41-1621 brackets and still needed a separate mechanism to feed the flywheel.",
        [("With the brackets, the encoder tails reached <b>|X| = 186.5 mm</b> — 0.5 mm outside our side plates — so the turret swept a <b>192.5 mm</b> radius and risked an expansion violation.",
          "We dropped REV-41-1621 and <b>face-mounted each UltraPlanetary</b> to a printed PETG bracket (6× M3 on Ø32, recessed Ø24 hub pocket). Encoders moved <b>14.7 mm inward</b> per side (186.5 → 171.8 mm) and the sweep radius fell to <b>183.0 mm</b> — inside the chassis at every angle. The same train (90T → 60T idler → 60T) spins the Gecko feeder: <b>0 extra motors</b>."),
         ("The HIVE sits 1,116.5 mm high and we shoot from near and far, so the launch angle must change without linkage backlash — and every ball in a 4-ball burst must leave with the same energy.",
          "Stock 90T → 60T gears overdrive two <b>Ø104.1 mm REV-41-1267</b> flywheels 1.5× to a calculated <b>3,000 RPM / 16.35 m/s</b>. A concentric ribbed PETG hood with a 1.5 mm PC liner at R114.05 leaves a <b>62.0 mm gap = 9.0 mm compression</b> on the 71 mm ball, and a <b>coaxial servo</b> sets launch from <b>50° to 68°</b>.")],
        """<p>Speeds are calculated from vendor free speeds; bench presets of 1,500 / 2,500 / 3,500 RPM are configured for tuning.</p>
<div class="math" style="margin-top:1.4mm">(6,000 ÷ 3) × (90 ÷ 60) = <b>3,000 RPM</b><br>v = π × 0.1041 m × 3,000 ÷ 60 = <b>16.35 m/s</b><br>compression = 71 − 62.0 = <b>9.0 mm</b></div>""",
        svg_trajectory(),
        "The distinction of our shooter is that it is powerful, compact and adjustable at once:",
        ["<b>183.0 mm sweep radius</b> — the whole turret stays inside the robot at every angle.",
         "<b>Two motors on one flywheel pair</b> for fast speed recovery across a 4-ball burst.",
         "<b>Zero-backlash hood</b> — the servo turns the hood axis directly, no linkage.",
         "<b>Parasitic feeder</b> saves a motor slot — we use exactly 8 of 8."],
        theme="white", title_cls="title-outlined")


def p09() -> str:
    ver = R["verification"]
    proofs = [
        ("fig21a.png", "Static &amp; motion SDF solver", "v2_check.py",
         "In a ~300-part assembly, an interference hidden inside a turret sweep is invisible in a static view.",
         "Signed-distance checks of every plate, shaft, chain and COTS envelope across <b>±135° yaw</b>, the <b>0–132° Garden</b> deploy and the <b>0–90° gate</b> sweep → <b>0 critical collisions</b>; 131 contacts are intentional fits and gear meshes."),
        (None, "Plywood hole auditor", "v2_mount_audit.py",
         "In V2.2 we found 37 hidden mounting defects: floating holes, a 0.75 mm thin web, a 14 mm ramp offset.",
         "The auditor checks that every screw clamps two real parts and has wall around it: all <b>155 plywood holes</b> reached <b>0 defects</b> before the CNC cut."),
        ("step06.png", "Assembly-order discovery", "107-page manual generator",
         "A CAD model that is complete is not automatically buildable in that order.",
         "Generating the manual showed the side plates must slide onto their tongues <b>after</b> the deck and rear frame, and the intake sprocket must go on <b>after</b> its motor (16 mm bore in F4-04)."),
    ]
    proof_html = ""
    for img, t, tool, prob, sol in proofs:
        vis = (f'<img src="{I(img)}" style="max-height:29mm;max-width:40mm" alt="">' if img else
               '<div style="text-align:center"><div class="bignum">37 <span style="color:#0A1433">→</span> 0</div><div class="bnl">hole defects · 155 holes</div></div>')
        proof_html += (f'<div style="display:flex;gap:4mm;align-items:center;padding:2.4mm 0;border-bottom:1pt solid rgba(18,84,238,0.14)">'
                       f'<div style="width:42mm;flex:none;display:flex;justify-content:center" class="glow">{vis}</div>'
                       f'<div style="flex:1"><h4>{t} <span class="cap" style="font-weight:700">· {tool}</span></h4>'
                       f'<p style="font-size:8.1pt"><strong>Problem.</strong> {prob}</p><p style="margin-top:0.6mm;font-size:8.1pt"><strong>Solution.</strong> {sol}</p></div></div>')
    tricks = [
        (None, "Nut-trap tie spacers", "Printed M04 spacers with side nyloc pockets: two kit M3×20 replace an M3×80 bolt we did not own."),
        ("kit_gecko.png", "Split hex shafts", "T1/T2 shafts butt-joined inside a Gecko hub with kit collars — all 16 shaft pieces are cut from 12 kit bars."),
        ("kit_spr.png", "Printed 10T sprockets", "4 PETG sprockets copied from the REV STEP complete the 12 the intake needs."),
        ("mod_O.png", "Open dual-hub window", "Control + Expansion Hubs in a 340 × 92.5 mm rear frame with a 34 mm cable gap."),
    ]
    nut = ('<div style="text-align:center"><div style="font-weight:900;font-size:13pt;color:#0A1433;line-height:1">M3×80</div>'
           '<div style="font-weight:900;font-size:11pt;color:#1152EE;line-height:1.1">↓</div>'
           '<div style="font-weight:900;font-size:13pt;color:#1152EE;line-height:1">2 × M3×20</div></div>')
    trick_html = "".join(
        f'<div class="card" style="flex:1;min-width:0;padding:2.4mm 2.6mm"><div style="height:22mm;display:flex;align-items:center;justify-content:center">{nut if i is None else f'<img src="{I(i)}" style="max-height:100%;max-width:100%" alt="">'}</div>'
        f'<h4 style="font-size:8.2pt;margin-top:1mm">{t}</h4><p class="xs">{x}</p></div>' for i, t, x in tricks)
    body = f"""
<div class="cz">
 <div class="glass" style="position:absolute;top:0;left:0;right:0;height:113mm;padding:3.6mm 5mm">
   <div class="lab">Automated geometric proofs</div>
   <h3>Three scripts check what eyes miss</h3>
   {proof_html}
 </div>
 <div class="glass" style="position:absolute;top:117mm;left:0;right:0;bottom:0;padding:3.6mm 5mm">
   <div style="display:flex;justify-content:space-between;align-items:baseline">
     <div><div class="lab">Kit-only manufacturing</div><h3>Built from what we own: 0 extra COTS purchases</h3></div>
   </div>
   <div style="display:flex;gap:2.6mm;margin-top:2mm">{trick_html}</div>
   <div style="display:flex;gap:5mm;margin-top:2.6mm;align-items:flex-start">
     <div style="width:84mm;flex:none">
       <table class="tb">
         <tr><th>Bambu Lab A1 print</th><th class="n">STL</th><th class="n">Parts</th><th class="n">Mass</th></tr>
         <tr><td>PETG — mechanical parts</td><td class="n">36</td><td class="n">55</td><td class="n">~852 g</td></tr>
         <tr><td>PLA — covers, mounts, signs</td><td class="n">29</td><td class="n">47</td><td class="n">~287 g</td></tr>
         <tr class="tot"><td>Total (1.42 kg with 25% margin)</td><td class="n">65</td><td class="n">102</td><td class="n">~1,139 g</td></tr>
       </table>
     </div>
     <div class="xs" style="flex:1">
       <p><strong>Honest status.</strong> Pulsar V2.9 is assembled. Still on our test list before Aktobe: plain-ring friction under load, gate-blade holding force, and wear of the printed sprockets — each has a spare print ready.</p>
       <p style="margin-top:1mm">Every plywood plate stayed <b>frozen</b> after the first cut except the two outer plates we had to redesign (page 4).</p>
     </div>
   </div>
   <div style="margin-top:3mm;border-top:1pt solid rgba(18,84,238,0.18);padding-top:2.4mm;display:flex;gap:4mm;align-items:center">
     <img src="{I('kit_sign_flip.png')}" style="height:17mm" alt="">
     <p class="sm"><strong>Inspection-ready by design:</strong> start size <b>451.8 × 443.6 × 420.5 mm</b> (≤ 457.2) · battery low at <b>Z = 30–53 mm</b> · main switch recessed <b>6 mm</b> behind a 27.5 × 10.6 mm cutout · one double-sided red/blue <b>VARSITY 38924</b> sign with 57 mm digits · <b>8/8 motors, 3/8 servos</b> · deployed length <b>532.6 mm</b> (≤ 610).</p>
   </div>
 </div>
</div>"""
    return shell(9, "Engineering process", "Verification &amp; DFM", "QUALITY",
                 f"Scripts caught {ver['hole_defects_before_after'].split(' ')[0]} mounting defects and every collision before a single plate was cut.", body, theme="ice")


def p10() -> str:
    panel = lambda lab, title, prob, sol, vis: f"""
<div class="glass" style="padding:3.4mm 4mm;display:flex;flex-direction:column">
  <div class="lab">{lab}</div><h4>{title}</h4>
  <div style="margin:1.6mm 0;flex:1;display:flex;align-items:center;justify-content:center" class="glow"><div style="width:100%">{vis}</div></div>
  <div class="sm"><p><strong>Why.</strong> {prob}</p><p style="margin-top:0.8mm"><strong>How.</strong> {sol}</p></div>
</div>"""
    body = f"""
<div class="cz">
 <div class="glass" style="position:absolute;top:0;left:0;right:0;height:21mm;padding:3mm 4.5mm;display:flex;gap:4mm;align-items:center">
   <img src="{I('bitly9_logo.jpg')}" style="height:13mm;border-radius:3pt" alt="">
   <p class="sm">Our programmers won the <b>Programming Mastery Award at the Central Asia FIRST Championship 2026</b> as Bitly9. In FTC we kept their habit: <strong>no algorithm goes in unless we can say which hardware problem it solves</strong>. Four choices define the code below; field-centric drive follows on page 11.</p>
 </div>
 <div style="position:absolute;top:24mm;left:0;right:0;height:190mm;display:grid;grid-template-columns:1fr 1fr;grid-template-rows:1fr 1fr;gap:3.4mm">
  {panel("Architecture", "Non-blocking finite-state machine",
         "Linear <b>sleep()</b> sequences freeze the robot: under defense a driver cannot abort a shot or re-aim.",
         "Every loop reads sensors and advances one state — <b>IDLE → INTAKING → INDEXED_4 → SPINUP_AIM → GATE_FIRE → RECOVERY</b> — so any routine can abort or re-aim within one loop cycle.", svg_fsm())}
  {panel("Flywheel", "Feedforward + velocity PIDF, desync guard",
         "Pure kP control sags during a rapid 4-ball burst, and two motors on one flywheel pair can fight each other.",
         "Feedforward <b>kV</b> holds 3,000 RPM, <b>kP</b> restores it between shots, <b>FLOAT</b> coast-down spares the gearboxes, and the OpMode flags a desync when <b>|rpmL − rpmR| &gt; 300 RPM</b>.", svg_pidf())}
  {panel("Turret", "0.33° per tick, two layers of stops",
         "The turret must track the HIVE while the chassis strafes — and never hit its printed stops at full power.",
         "288 ticks × 3.733 = <b>1,075.2 ticks per turret turn → 0.33°/tick</b>; yaw = ticks ÷ 1,075.2 × 360°. Power is cut at <b>±135°</b>, 0.6° before the ±135.6° Ø14 stops.", f'<div style="width:60mm;margin:0 auto">{svg_polar(small=True)}</div>')}
  {panel("Vision", "Camera that turns with the turret",
         "A chassis camera loses the 1,116.5 mm HIVE AprilTag whenever the robot faces away.",
         "The <b>Logitech C270</b> rides on the turret, tilted <b>20°</b> up, so the tag stays centered at any heading. VisionPortal gives tag distance → a <b>piecewise-linear table → (RPM, hood 50°–68°)</b>.", svg_vision())}
 </div>
 <div class="glass" style="position:absolute;top:217mm;left:0;right:0;bottom:0;padding:2.8mm 4.5mm;display:flex;align-items:center">
   <p class="xs"><strong>Where the code stands today.</strong> Bench OpModes for the finished robot: <b>ShooterTest</b> (dual-motor velocity control, presets 1,500 / 2,500 / 3,500 RPM, ±100 RPM trim, coast e-stop), <b>TurretTest</b> (±135° soft limits) and <b>ServoTest</b> (±90° joystick). <strong>Calibration before Aktobe:</strong> the bench files still carry placeholder ratios — shooter 1.0 and turret 3.5 — which we replace with the CAD values <b>60/90 = 0.667</b> and <b>112/30 = 3.733</b>. The FSM, vision and auto-aim layers are being integrated on top of these tests.</p>
 </div>
</div>"""
    return shell(10, "Control", "Software &amp; Vision", "CONTROL",
                 "Programming Mastery Award heritage, applied to a turret robot: every algorithm below is chosen for a specific V2.9 hardware problem.", body, theme="white")


def p11() -> str:
    routines = [
        ("LEAD", "4 preloads → HIVE · intake from FLOWER → HIVE · park", "Our full routine when the partner is less experienced."),
        ("SUPPORT", "Preloads → HIVE · clear and feed the FLOWER side · park", "When the partner scores faster, we stay out of their path."),
        ("SOLO", "High-percentage preload shots · leave · park", "Lowest risk: chosen when reliability matters most."),
    ]
    rt = "".join(
        f'<div style="display:flex;gap:2.6mm;align-items:flex-start;margin-top:1.8mm"><span class="state" style="width:16mm;text-align:center;flex:none">{a}</span>'
        f'<div><p style="font-weight:700;font-size:8.6pt;color:#0A1433;line-height:1.25">{b}</p><p class="sm">{c}</p></div></div>' for a, b, c in routines)
    pads = [
        ("Driver 1 · motion", "#D9B078", [("Left stick", "translate (field-centric)"), ("Right stick X", "heading"), ("RB", "Garden scoop deploy / stow")]),
        ("Operator 2 · scoring", "#6E8FE0", [("Right stick X", "turret yaw"), ("RT (hold)", "flywheel spin-up"), ("A / X / B", "LOW / MID / HIGH distance presets"),
                                            ("D-pad ↑ ↓", "±100 RPM fine trim"), ("RB", "open gate — fire"), ("LB", "coast e-stop")]),
    ]
    pad_html = ""
    for t, c, rows in pads:
        lst = "".join(f'<div style="display:flex;gap:2mm;margin-top:0.9mm"><span style="font-weight:800;font-size:7.8pt;color:#1152EE;width:22mm;flex:none">{k}</span><span style="font-size:7.6pt;font-weight:500;color:#121E3D">{v}</span></div>' for k, v in rows)
        pad_html += f'<div class="card" style="flex:1;padding:3.4mm 3.4mm;display:flex;flex-direction:column;gap:2mm"><div style="display:flex;align-items:center;gap:3mm"><div style="width:24mm;flex:none">{svg_gamepad(c)}</div><h4 style="font-size:9.6pt">{t}</h4></div><div>{lst}</div></div>'
    body = f"""
<div class="cz">
 <div class="glass" style="position:absolute;top:0;left:0;right:0;height:92mm;padding:3.8mm 5mm">
   <div class="lab">Autonomous</div><h3>Consistency first: drive straight, let the turret aim</h3>
   <div style="display:flex;gap:5mm;margin-top:2mm">
     <div style="flex:1;min-width:0">
       <p>Because the turret aims on its own (<b>±135°</b>), the drivetrain follows clean translation splines and never spends seconds rotating in place. Odometry stays calm, and each shot starts from the same aim loop as in TeleOp.</p>
       {rt}
       <p class="sm" style="margin-top:2.6mm;color:#3B4A72"><strong>Status:</strong> routines are being built on the FSM; we will set success-rate targets from practice runs and print only measured results.</p>
     </div>
     <div style="width:78mm;flex:none;align-self:center" class="glow">{svg_auto()}</div>
   </div>
 </div>
 <div class="glass" style="position:absolute;top:96mm;left:0;right:0;height:116mm;padding:3.8mm 5mm">
   <div class="lab">TeleOp</div><h3>Two drivers, two jobs, one robot</h3>
   <div style="display:flex;gap:5mm;margin-top:1.6mm;align-items:center">
     <div style="flex:1;min-width:0"><p><b>Field-centric mecanum</b>: the joystick vector is rotated by the Control Hub IMU yaw, so "up" always means "away from the driver". A <b>slew-rate limiter</b> on acceleration prevents wheel slip and 12 V battery sag.</p>
       <p style="margin-top:1.2mm">We split the cognitive load: <b>Driver 1</b> only moves the robot; <b>Operator 2</b> owns everything that scores. Shooter bindings match our bench <b>ShooterTest</b> OpMode, so drivers practise on the real code.</p></div>
     <div style="width:74mm;flex:none">{svg_fieldcentric()}</div>
   </div>
   <div style="display:flex;gap:3mm;margin-top:3mm">{pad_html}</div>
 </div>
 <div class="glass" style="position:absolute;top:216mm;left:0;right:0;bottom:0;padding:3mm 5mm">
   <div class="lab">Safe by default — taken from our bench OpModes</div>
   <div style="display:flex;gap:5mm;margin-top:1mm">
     <p class="xs" style="flex:1"><strong>Flywheel.</strong> Motors start stopped and in <b>FLOAT</b>, so a released trigger coasts down instead of shocking the 3:1 gearboxes; <b>LB</b> is a one-button coast e-stop.</p>
     <p class="xs" style="flex:1"><strong>Turret.</strong> <b>±135° soft limits</b> are on from init, and telemetry shows the live yaw angle and a limit warning to the operator.</p>
     <p class="xs" style="flex:1"><strong>Servos.</strong> Every servo starts at a <b>known centre position</b> and is clamped to its allowed range, so nothing jumps when the OpMode starts.</p>
   </div>
 </div>
</div>"""
    return shell(11, "Control", "TeleOp &amp; Autonomous", "AUTO",
                 "Because the turret aims, the chassis only drives: clean paths in AUTO, and two drivers with split jobs in TeleOp.", body, theme="wave")


def p12() -> str:
    q = D["outreach"]["qyzylorda_regional"]
    nums = [("15", "teams competed"), ("4", "volunteer roles"), ("2", "mentored award winners"), ("3–4", "teams hosted on our field")]
    nh = "".join(f'<div style="flex:1;text-align:center"><div class="bignum">{a}</div><div class="bnl">{b}</div></div>' for a, b in nums)
    body = f"""
<div class="cz">
 <div class="glass" style="position:absolute;top:0;left:0;right:0;height:112mm;padding:3.2mm">
   <div class="photo" style="height:96mm"><img src="{I('qyzylorda_regional_01_champions_stage.jpg')}" alt=""></div>
   <p class="cap" style="margin-top:1.4mm">Champion's Award ceremony at Qyzylorda FIRST Regional 2026 (FIRST CANOPY) — the award went to Orbita Seven, a team we mentored; Pulsar volunteers on stage.</p>
 </div>
 <div class="glass" style="position:absolute;top:116mm;left:0;right:0;height:22mm;padding:2.6mm 4mm;display:flex;align-items:center">{nh}</div>
 <div class="glass" style="position:absolute;top:142mm;left:0;width:110mm;bottom:0;padding:4mm 4.8mm" >
   <div>
     <h3>Helping in the organisation of FIRST events</h3>
     <p>On <b>08 December 2026</b>, Team Pulsar worked the <b>Qyzylorda FIRST Regional</b> — 15 competing teams — in four roles: <b>referees, field resetters, event organizers and technical volunteers</b>.</p>
     <h3 style="margin-top:3.4mm">Mentoring regional award winners</h3>
     <p>Through the season we mentored two FLL teams: <b>Orbita Seven</b> won the <b>Champion's Award</b>, and <b>Bitly9</b>, the younger BIL team we grew from, won the <b>Robot Design Award</b>.</p>
     <h3 style="margin-top:3.4mm">Opening our BIL field to district teams</h3>
     <p>4–5 days before the regional, <b>3–4 visiting teams</b> — including teams from <b>Karmakshy and Baikonur</b> — had no physical field to practise on. We opened our lab and field to them, and decided to remove that barrier for good in software: <strong>PulSim</strong>, next page.</p>
   </div>
 </div>
 <div class="glass" style="position:absolute;top:142mm;left:114mm;right:0;bottom:0;padding:3.2mm;display:flex;flex-direction:column;gap:2.4mm">
   <div class="photo" style="height:40mm;flex:none"><img src="{I('qyzylorda_regional_02_volunteers_stage.jpg')}" alt=""></div>
   <p class="cap">Pulsar volunteers on stage: referees, event staff and technical crew.</p>
   <div class="card" style="padding:2.4mm;display:flex;gap:2.4mm;align-items:center">
     <div class="photo" style="width:18mm;height:12mm;flex:none;border-radius:3pt"><img src="{I('bitly9_logo.jpg')}" alt=""></div>
     <div><p style="font-weight:800;font-size:8pt;color:#0A1433">Bitly9</p><p class="xs">Robot Design Award · mentored by Pulsar</p></div>
   </div>
   <div class="card" style="padding:2.4mm;display:flex;gap:2.4mm;align-items:center">
     <div style="width:18mm;height:12mm;flex:none;border-radius:3pt;background:linear-gradient(135deg,#0D35A8,#2E8BFF);color:#fff;font-weight:900;font-size:8pt;display:flex;align-items:center;justify-content:center">O7</div>
     <div><p style="font-weight:800;font-size:8pt;color:#0A1433">Orbita Seven</p><p class="xs">Champion's Award · mentored by Pulsar</p></div>
   </div>
 </div>
</div>"""
    return shell(12, "Supporting the local FIRST", "Supporting the Local FIRST", "FIRST",
                 "Qyzylorda FIRST Regional · 08 Dec 2026 — four volunteer roles, 15 teams, and two award winners we mentored.", body, theme="cobalt")


def p13() -> str:
    ps = D["outreach"]["pulsim"]
    body = f"""
<div class="cz">
 <div class="glass p13" style="position:absolute;top:0;left:0;width:118mm;bottom:0;padding:4.2mm 5mm;display:flex;flex-direction:column;justify-content:space-between">
   <div>
     <h3>Problem</h3>
     <p>District FLL teams without an expensive physical field can test robot code only during visits like the ones we hosted — days before competition.</p>
     <h3 style="margin-top:2.4mm">Solution — PulSim</h3>
     <p><b>PulSim</b> is a zero-install, browser-based 3D simulator of the FLL <b>BIOGLOW</b> field in <b>Kazakh, Russian and English</b>. Teams assemble a virtual LEGO robot, write <b>Python compatible with the SPIKE Prime API</b> in a sandboxed Pyodide worker, and run timed <b>2:30 matches</b> on <b>60 Hz Rapier3D (WASM) physics</b> with live sensors and telemetry.</p>
     <p class="xs" style="margin-top:1.2mm;color:#3B4A72"><strong>Built with:</strong> React 18 + TypeScript · Three.js / React Three Fiber · Rapier3D WASM · Pyodide · Monaco editor · GPL-3.0</p>
     <div style="display:flex;gap:2mm;margin-top:2.6mm">
       <div class="card" style="flex:1;padding:2mm 2.4mm"><div class="bignum" style="font-size:16pt">1</div><p class="xs"><strong>Build</strong> a virtual LEGO robot from LDraw parts</p></div>
       <div class="card" style="flex:1;padding:2mm 2.4mm"><div class="bignum" style="font-size:16pt">2</div><p class="xs"><strong>Code</strong> it in SPIKE Prime-style Python in the browser</p></div>
       <div class="card" style="flex:1;padding:2mm 2.4mm"><div class="bignum" style="font-size:16pt">3</div><p class="xs"><strong>Run</strong> a timed 2:30 match and read the telemetry</p></div>
     </div>
   </div>
   <div>
     <h3>Live booth test &amp; open release</h3>
     <p><b>About 6 FLL teams</b> tested PulSim on our touchscreen booth at <b>Qyzylorda FIRST Regional (08.12.2026)</b>. Right after the event we published it <b>free and open-source</b>, so any school without a mat can build, code and run a match in a browser.</p>
     <h3 style="margin-top:2.4mm">What's so special?</h3>
     <ul class="dots">
       <li><b>Free and zero-install</b> — any school laptop becomes an FLL practice field.</li>
       <li><b>Three languages</b>, including Kazakh, for district schools.</li>
       <li><b>Real physics, not a drawing</b> — 60 Hz rigid bodies and raycast sensors.</li>
       <li><b>Open code</b> — maintained by our CAD designer Tampysh Yerasyl; anyone can fork it.</li>
     </ul>
   </div>
   <div style="display:flex;gap:3.6mm;align-items:center;border-top:1pt solid rgba(18,84,238,0.18);padding-top:3mm">
     <div style="background:#fff;padding:1.6mm;border-radius:3pt;flex:none">{qr_svg(ps['github_url'], 30)}</div>
     <div>
       <p style="font-weight:800;font-size:8.4pt;color:#0A1433">Try it · fork it</p>
       <p class="xs" style="font-weight:700;color:#1152EE">github.com/erasyltampysh01-blip/Fll-Simulator</p>
       <p class="xs" style="margin-top:1.2mm;color:#3B4A72">Unofficial community tool — not affiliated with FIRST® or LEGO®. Built on tsecon/fll_sim (GPL-3.0); 3D mission models by Komurobo; LEGO parts from LDraw (CC BY 2.0).</p>
     </div>
   </div>
 </div>
 <div class="glass" style="position:absolute;top:0;left:122mm;right:0;bottom:0;padding:3mm;display:flex;flex-direction:column;gap:1.6mm">
   <div class="photo" style="flex:1 1 0"><img src="{I('pulsim_screen.jpg')}" style="object-position:50% 90%" alt=""></div>
   <p class="cap">PulSim on the booth touchscreen: BIOGLOW field, missions M01–M08, 2:30 timer, code editor and telemetry.</p>
   <div class="photo" style="flex:1 1 0"><img src="{I('qyzylorda_regional_03_fll_sim_demo_crowd.jpg')}" style="object-position:50% 60%" alt=""></div>
   <p class="cap">Live demo in the regional atrium.</p>
 </div>
</div>"""
    return shell(13, "Supporting the local FIRST", "PulSim FLL Simulator", "PULSIM",
                 "A free 3D FLL field in the browser — tested live by ~6 teams at the regional, then opened to everyone.", body, theme="white")


def p14() -> str:
    c = D["connect"]
    def team_card(t, extra):
        return (f'<div class="card" style="padding:2.4mm 2.8mm;display:flex;gap:2.6mm;align-items:flex-start">'
                f'<div class="rlogo" style="width:12mm;height:12mm"><img src="{I(Path(t["logo"]).name)}" alt=""></div>'
                f'<div style="min-width:0"><p style="font-weight:800;font-size:8.6pt;color:#0A1433">{t["name"]}</p><p class="xs">{t["focus"]}.</p>{extra}</div></div>')
    cad = "".join(team_card(t, f'<p class="xs" style="margin-top:0.6mm"><b>What changed:</b> {t["takeaway"]}</p>') for t in c["cad_and_build_exchanges"])
    insp = "".join(team_card(t, "") for t in c["inspire_and_outreach_exchanges"])
    mentors = "".join(
        f'<div style="flex:1;min-width:0"><p style="font-weight:800;font-size:9pt;color:#0A1433">{m["name"]}</p><p class="cap" style="color:#1152EE">{m["role"]}</p><p class="sm" style="margin-top:0.6mm">{m["contribution"]}</p></div>'
        for m in T["mentors"])
    body = f"""
<div class="cz">
 <div class="glass" style="position:absolute;top:0;left:0;right:0;height:46mm;padding:4mm 5mm;display:flex;gap:5mm;align-items:center">
   <div class="rlogo" style="width:34mm;height:34mm"><img src="{I('celestial_logo.jpg')}" alt=""></div>
   <div style="flex:1;min-width:0">
     <div class="lab">Season preparation spotlight</div>
     <h3 style="font-size:13pt">Thank you, Celestial</h3>
     <p class="sm" style="margin-top:0.6mm">Celestial supported our rookie transition from the very first week of the season — sharing <b>robot CAD references</b>, a <b>World-level portfolio structure</b>, <b>coding manuals</b> and their <b>compact turret packaging principles</b>.</p>
     <p class="sm" style="margin-top:0.8mm"><strong>What changed:</strong> their turret packaging thinking inspired our <b>V1 → V2 turret architecture</b>.</p>
   </div>
 </div>
 <div style="position:absolute;top:50mm;left:0;right:0;height:78mm;display:flex;gap:3.4mm;align-items:stretch">
   <div class="glass" style="flex:1;padding:3.4mm 3.8mm;display:flex;flex-direction:column;gap:2.2mm">
     <div><div class="lab">Online exchange calls</div><h4>CAD &amp; build exchanges</h4></div>{cad}
   </div>
   <div class="glass" style="flex:1;padding:3.4mm 3.8mm;display:flex;flex-direction:column;gap:2.2mm">
     <div><div class="lab">Online exchange calls</div><h4>Inspire &amp; outreach exchanges</h4></div>{insp}
   </div>
 </div>
 <div class="glass" style="position:absolute;top:132mm;left:0;right:0;height:72mm;padding:3mm">
   <div style="display:grid;grid-template-columns:1fr 1fr 1fr;grid-template-rows:1fr 1fr;gap:2mm;height:66mm">
     <div class="photo"><img src="{I('meet01.jpg')}" alt=""></div>
     <div class="photo"><img src="{I('meet04.jpg')}" style="object-position:0% 50%" alt=""></div>
     <div class="photo"><img src="{I('meet02.jpg')}" style="object-position:50% 52%" alt=""></div>
     <div class="photo"><img src="{I('meet03.jpg')}" alt=""></div>
     <div class="photo"><img src="{I('meet05.jpg')}" style="object-position:50% 45%" alt=""></div>
     <div class="card" style="padding:2.4mm 2.8mm;display:flex;flex-direction:column;justify-content:center">
       <div class="lab">Peer calls on Google Meet</div>
       <p class="xs">Top row: an exchange call, <strong>SkyLight</strong> (left tile) with our builders, a call with a Champion's Award team. Bottom: a shared <strong>BIOBUZZ Ri3D</strong> breakdown, and our builders following a call beside an early cube-frame prototype.</p>
     </div>
   </div>
 </div>
 <div class="glass" style="position:absolute;top:208mm;left:0;right:0;bottom:0;padding:3.4mm 5mm">
   <div class="lab">Our mentors · BIL</div>
   <div style="display:flex;gap:6mm;margin-top:0.6mm">{mentors}</div>
 </div>
</div>"""
    return shell(14, "Connect", "Community &amp; Mentors", "CONNECT",
                 "Six FTC teams and two mentors shaped this robot — and for each exchange we can say what it changed.", body, theme="ice")


def p15() -> str:
    b = D["budget"]
    rows = "".join(f'<tr><td>{n}</td><td class="n">{v:,} ₸</td></tr>' for n, v in FAB_LINES)
    links = T["links"]
    qrs = "".join(
        f'<div style="text-align:center"><div style="background:#fff;padding:1.2mm;border-radius:3pt;display:inline-block">{qr_svg(u, 19)}</div>'
        f'<p style="font-weight:800;font-size:6.8pt;color:#0A1433;margin-top:0.8mm">{t}</p><p class="cap" style="font-size:6pt">{h}</p></div>'
        for t, h, u in [("Instagram", links["instagram_handle"], links["instagram"]), ("TikTok", links["tiktok_handle"], links["tiktok"]),
                        ("PulSim", "GitHub", links["pulsim_github"])])
    body = f"""
<div class="cz">
 <div class="glass" style="position:absolute;top:0;left:0;right:0;height:70mm;padding:3.4mm 5mm">
   <div class="lab">Budget · stemshop.kz prices, 03.12.2026 + local fabrication quotes</div>
   <h3>{b['total_robot_value_kzt']:,} ₸ of robot for {b['fabrication_spend_kzt']:,} ₸ of new materials</h3>
   <div style="display:flex;gap:6mm;margin-top:1.8mm;align-items:flex-start">
     <div style="width:40mm;flex:none">{svg_donut()}
       <div style="display:flex;gap:1.4mm;align-items:center;margin-top:1.6mm"><span style="width:2.6mm;height:2.6mm;border-radius:0.6mm;background:#1A5CE0"></span><p class="xs"><strong>{b['owned_pct']}%</strong> owned COTS, reused</p></div>
       <div style="display:flex;gap:1.4mm;align-items:center;margin-top:0.6mm"><span style="width:2.6mm;height:2.6mm;border-radius:0.6mm;background:#F2A93B"></span><p class="xs"><strong>{b['fabrication_pct']}%</strong> new fabrication</p></div>
     </div>
     <div style="flex:1;min-width:0">
       <table class="tb">
         <tr><th>Item</th><th class="n">Value</th></tr>
         <tr><td><strong>Owned COTS</strong> — Strafer V5, REV Starter Kit V3.1, Control + Expansion Hubs, switch, C270</td><td class="n">{b['owned_cots_kzt']:,} ₸</td></tr>
         {rows}
         <tr class="tot"><td>Total robot value · new spend {b['fabrication_spend_kzt']:,} ₸ · extra COTS bought: {b['extra_cots_bought']}</td><td class="n">{b['total_robot_value_kzt']:,} ₸</td></tr>
       </table>
     </div>
   </div>
 </div>
 <div class="glass" style="position:absolute;top:73mm;left:0;width:108mm;height:46mm;padding:3.4mm 4.5mm">
   <div class="lab">Sponsors</div>
   <div style="display:flex;gap:3mm;align-items:center;margin-top:0.8mm">
     <img src="{I('bil_logo_blue.png')}" style="height:14mm" alt="">
     <div><p style="font-weight:800;font-size:8.4pt;color:#0A1433">Kyzylorda Bilim-Innovation Lyceum (BIL)</p><p class="xs">Robotics lab, Bambu Lab A1 printer, practice field and the core FTC kit — {b['owned_cots_kzt']:,} ₸ in COTS.</p></div>
   </div>
   <div style="display:flex;gap:3mm;align-items:center;margin-top:2mm">
     <div style="width:14mm;height:14mm;border-radius:50%;background:linear-gradient(135deg,#0D35A8,#2E8BFF);color:#fff;font-weight:900;font-size:6.4pt;display:flex;align-items:center;justify-content:center;flex:none;text-align:center;line-height:1.05">AKTEL<br>ALUMNI</div>
     <div><p style="font-weight:800;font-size:8.4pt;color:#0A1433">AKTEL Alumni — BIL graduates</p><p class="xs">Funded our {b['fabrication_spend_kzt']:,} ₸ of fabrication materials and opened their mentorship network.</p></div>
   </div>
 </div>
 <div class="glass" style="position:absolute;top:73mm;left:112mm;right:0;height:46mm;padding:3.4mm 4.5mm">
   <div class="lab">Season plan</div>
   <p class="sm"><strong>08 Dec</strong> — volunteered at Qyzylorda FIRST Regional, PulSim released.</p>
   <p class="sm" style="margin-top:1mm"><strong>12 Dec</strong> — <b>Aktobe Regional</b> with Pulsar V2.9.</p>
   <p class="sm" style="margin-top:1mm"><strong>Next</strong> — Tashkent Qualifier (planned).</p>
   <p class="xs" style="margin-top:1.6mm;color:#3B4A72"><strong>Single-source risk:</strong> one alumni sponsor funds all new materials; we keep tooling reusable so next season starts at near-zero cost.</p>
 </div>
 <div class="glass" style="position:absolute;top:122mm;left:0;right:0;bottom:0;padding:3.2mm 5mm;display:flex;gap:4mm">
   <div style="flex:1;min-width:0">
     <div class="lab">Legacy</div>
     <h3>9 of 11 return — and so do our tools</h3>
     <p style="margin-top:0.6mm">Only two 11th-graders graduate, and each already trains a successor: <b>Batyrzhan → Isa</b> (code), <b>Alisher → the 10th-grade core</b> (outreach); <b>Abay → Kadir</b> keeps media running. Next season starts with what we built this year:</p>
     <ul class="dots">
       <li>the <b>9-part Gecko mould</b> — new wheels for the cost of silicone;</li>
       <li>the <b>107-page LEGO-style manual</b> and the <b>v2_design.py</b> CAD generator;</li>
       <li><b>PulSim</b>, open to every district school.</li>
     </ul>
     <div style="display:flex;gap:5mm;margin-top:3mm">{qrs}</div>
     <div class="hr" style="margin:2.6mm 0 1.6mm"></div>
     <div class="xs" style="display:grid;grid-template-columns:auto 1fr;gap:0.6mm 2.4mm;align-items:baseline">
       <strong style="font-size:7pt">Delivered</strong><p class="xs">Turret robot built from parts we own — V2.9 assembled, 0 extra COTS.</p>
       <strong style="font-size:7pt">Delivered</strong><p class="xs">Volunteer at our regional and help teams without fields — 4 roles, PulSim released.</p>
       <strong style="font-size:7pt;color:#1152EE">Next</strong><p class="xs">Shooter and AUTO data measured on the field — after bench calibration, before we print any score.</p>
     </div>
   </div>
   <div style="width:80mm;flex:none;display:flex;flex-direction:column;justify-content:center" class="glow">
     <img src="{I('v29_robot_back.png')}" style="width:100%" alt="">
     <p class="cap" style="text-align:center">Pulsar V2.9 · rear: hubs, C270 camera, flip sign</p>
   </div>
 </div>
</div>"""
    return shell(15, "Sustain", "Sustainability &amp; Budget", "LEGACY",
                 f"A {b['total_robot_value_kzt']:,} ₸ robot built for {b['fabrication_spend_kzt']:,} ₸ ({b['fabrication_pct']}%) in new materials — 0 extra COTS purchases.", body, theme="white")


# =================================================================== build
PROBE_JS = r"""
<script>
document.fonts.ready.then(function(){
  setTimeout(function(){
    var out = [];
    document.querySelectorAll('.page').forEach(function(pg){
      var pr = pg.getBoundingClientRect();
      var mm = pr.width / 210;
      pg.querySelectorAll('.glass, .card, .story, .flow, .stack, p, li, h3, h4, img, table, svg').forEach(function(el){
        if (el.closest('.foot') || el.classList.contains('arrows') || el.classList.contains('cv-bg') || el.classList.contains('cv-sketch')) return;
        var r = el.getBoundingClientRect();
        if (r.width === 0) return;
        if (r.bottom > pr.bottom - 19 * mm && !pg.classList.contains('cover')) out.push(pg.id + ' low ' + el.tagName + '.' + el.className + ' bottom=' + ((r.bottom - pr.top) / mm).toFixed(1));
        if (r.right > pr.right + 0.5) out.push(pg.id + ' right ' + el.tagName + '.' + el.className);
        if (el.scrollHeight > el.clientHeight + 2 && getComputedStyle(el).overflow !== 'visible') out.push(pg.id + ' clip ' + el.tagName + '.' + el.className + ' by ' + ((el.scrollHeight - el.clientHeight) / mm).toFixed(1) + 'mm');
      });
      pg.querySelectorAll('.glass, .card').forEach(function(box){
        var br = box.getBoundingClientRect();
        box.querySelectorAll('p, li, h3, h4, img, table, svg, .math').forEach(function(el){
          var r = el.getBoundingClientRect();
          if (r.width && r.bottom > br.bottom + 0.5) out.push(pg.id + ' spill ' + el.tagName + ' "' + (el.textContent || el.getAttribute('src') || '').slice(0, 40) + '" by ' + ((r.bottom - br.bottom) / mm).toFixed(1) + 'mm');
        });
      });
    });
    var pre = document.createElement('pre'); pre.id = 'probe'; pre.textContent = 'PROBE[' + out.join('\n') + ']PROBE'; document.body.appendChild(pre);
  }, 300);
});
</script>"""


def html(probe: bool) -> str:
    pages = [p00(), p01(), p02(), p03(), p04(), p05(), p06(), p07(), p08(), p09(), p10(), p11(), p12(), p13(), p14(), p15()]
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Pulsar FTC #38924 — Engineering Portfolio · BIOBUZZ 2026–2027</title>
<link rel="stylesheet" href="styles.css"></head>
<body>
{''.join(pages)}
{PROBE_JS if probe else ''}
</body></html>"""


def chrome(*args: str) -> subprocess.CompletedProcess:
    import tempfile
    prof = tempfile.mkdtemp(prefix="pulsar_chrome_")
    try:
        return subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                               "--hide-scrollbars", f"--user-data-dir={prof}", *args],
                              capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
    finally:
        import shutil
        shutil.rmtree(prof, ignore_errors=True)


def probe() -> list[str]:
    path = HERE / "_probe.html"
    path.write_text(html(True), encoding="utf-8")
    r = chrome("--window-size=1400,1800", "--virtual-time-budget=15000", "--dump-dom", path.as_uri())
    path.unlink(missing_ok=True)
    found = re.findall(r"<pre id=\"probe\">PROBE\[(.*?)\]PROBE</pre>", r.stdout, re.S)
    m = found[-1] if found else None
    if m is None:
        print("probe: no result (stderr tail):", r.stderr[-600:])
        return ["probe-failed"]
    import html as _h
    issues = [_h.unescape(x) for x in m.split("\n") if x.strip()]
    return issues


def build_pdf() -> Path:
    (HERE / "index.html").write_text(html(False), encoding="utf-8")
    tmp_pdf = HERE / "_out_tmp.pdf"
    tmp_pdf.unlink(missing_ok=True)
    r = chrome(f"--print-to-pdf={tmp_pdf}", "--virtual-time-budget=15000", (HERE / "index.html").as_uri())
    if r.returncode != 0 or not tmp_pdf.exists() or tmp_pdf.stat().st_size < 100_000:
        print("CHROME RC:", r.returncode, r.stderr[-1500:])
        sys.exit("PDF not produced")
    try:
        tmp_pdf.replace(PDF)
        return PDF
    except PermissionError:
        alt = ROOT / "portfolio_38924_16p_fixed.pdf"
        tmp_pdf.replace(alt)
        print(f"WARN: {PDF.name} is open/locked in another app; wrote {alt.name} instead.")
        return alt


def qa(pdf_file: Path = PDF) -> bool:
    import fitz
    doc = fitz.open(pdf_file)
    ok = True
    size = pdf_file.stat().st_size / 1e6
    print(f"QA: {len(doc)} pages, {size:.1f} MB")
    if len(doc) != 16:
        print("  FAIL page count"); ok = False
    for i, pg in enumerate(doc):
        w, h = pg.rect.width, pg.rect.height
        if abs(w - 595.3) > 1 or abs(h - 841.9) > 1:
            print(f"  FAIL page {i} size {w:.1f}x{h:.1f}"); ok = False
    if size > 30:
        print("  FAIL size > 30 MB"); ok = False
    fonts = set()
    for pg in doc:
        for f in pg.get_fonts(full=True):
            fonts.add((f[3], f[1]))
    names = sorted({f[0] for f in fonts})
    print("  fonts:", ", ".join(names))
    non_m = [n for n in names if "Montserrat" not in n]
    if non_m:
        print("  WARN non-Montserrat fonts:", non_m)
    text = "\n".join(pg.get_text() for pg in doc)
    for pat in [r"\[TODO", r"\[MEASURE", r"\[SPEC\]", r"\[CALC\]", r"\[TARGET\]", r"\[DONE\]", r"lorem", r"\bundefined\b", r"\bNone\b", r"\bNaN\b", r"Inspire sim", r"\bTODO\b"]:
        hits = re.findall(pat, text, re.I)
        if hits:
            print(f"  FAIL found {pat}: {len(hits)}"); ok = False
    if re.search(r"[А-Яа-яЁё]", text):
        print("  FAIL Cyrillic text found in English portfolio:", set(re.findall(r"[А-Яа-яЁё]+", text))); ok = False
    prev = HERE / "preview"
    prev.mkdir(exist_ok=True)
    from PIL import Image
    imgs = []
    for i, pg in enumerate(doc):
        pix = pg.get_pixmap(matrix=fitz.Matrix(1.8, 1.8))
        pix.save(prev / f"page_{i:02d}.png")
        imgs.append(Image.frombytes("RGB", [pix.width, pix.height], pix.samples))
    for s in range(0, len(imgs), 2):
        a, b = imgs[s], imgs[s + 1]
        gap = 18
        canvas = Image.new("RGB", (a.width + b.width + gap, max(a.height, b.height)), (20, 24, 34))
        canvas.paste(a, (0, 0))
        canvas.paste(b, (a.width + gap, 0))
        canvas.resize((1500, int(1500 * canvas.height / canvas.width)), Image.LANCZOS).save(
            prev / f"spread_{s:02d}_{s+1:02d}.jpg", quality=85
        )
    print("  previews & 8 spreads ->", prev)
    return ok


def main() -> None:
    validate()
    issues = probe()
    print(f"layout probe: {len(issues)} issue(s)")
    for x in issues:
        print("  ", x)
    out_pdf = build_pdf()
    ok = qa(out_pdf)
    print("QA PASS" if ok and not issues else "QA: review the items above")


if __name__ == "__main__":
    main()
