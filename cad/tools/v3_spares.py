# -*- coding: utf-8 -*-
"""Spare printed hardware for the case that a part of the REV kit is missing (kit-only build, nothing can be bought).
Writes ready-made STL files into export/print/extra (v2_print.py post copies them into '3D печать FTC/PETG').

  S01_standoff_40mm_x4      M3 standoff 40 mm (REV-41-1492), OD 6, through pilot hole O2.7 (M3x8 from both ends cuts its own thread in PETG, screws never meet)
  S02_hex_spacer_1p5mm_x8   5 mm hex shaft spacer 1.5 mm (REV-41-1325): OD 8, hex bore 5.2
  S03_hex_spacer_3mm_x4     5 mm hex shaft spacer 3 mm (REV-41-1324)
  S04_hex_spacer_15mm_x2    5 mm hex shaft spacer 15 mm (REV-41-1323)
Usage: python cad/tools/v3_spares.py
"""
import math, os, sys
from shapely.geometry import Point, Polygon

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import v3_sprocket as S

OUT = os.path.join(ROOT, "export", "print", "extra")
os.makedirs(OUT, exist_ok=True)
HEX_AF = 5.2


def hexagon(af):
    rc = af / math.sqrt(3)
    return Polygon([(rc * math.cos(math.radians(30 + 60 * i)), rc * math.sin(math.radians(30 + 60 * i))) for i in range(6)])


def spacer(length):
    sec = Point(0, 0).buffer(4.0, 64).difference(hexagon(HEX_AF))
    return S.slab(sec, 0.0, length)


def standoff(length=40.0, od=6.0, pilot=2.7):
    """one slab: through pilot hole O2.7 (M3x8 self-taps from both ends, the screws never meet: 8 + 8 mm of 40)"""
    sec = Point(0, 0).buffer(od / 2, 64).difference(Point(0, 0).buffer(pilot / 2, 32))
    return S.slab(sec, 0.0, length)


for name, T in (("S01_standoff_40mm", standoff()), ("S02_hex_spacer_1p5mm", spacer(1.5)), ("S03_hex_spacer_3mm", spacer(3.0)), ("S04_hex_spacer_15mm", spacer(15.0))):
    S.write_stl(T, os.path.join(OUT, name + ".stl"))
    print(name, len(T), "triangles, volume %.0f mm3" % S.volume(T))
