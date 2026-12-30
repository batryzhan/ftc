FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Pulsar FTC #38924 - belt-drive mecanum drivetrain, V4 BIOBUZZ chassis (30.12.2026, from V0.6)
// V4: 320 mm belts, 312 rpm motors, 2 goBILDA 4-bar odometry pods + Pinpoint, turret axis moved to Y 90.
// Frame: X lateral (+X = right), Y fore-aft (+Y = FRONT), Z up, floor Z = 0. Millimetres.
// Two pods (2 x 6 mm birch plates + printed spacers), one 104 mm mecanum wheel at each pod end,
// 4 goBILDA 5203 312 RPM motors: they sit INSIDE two goBILDA 1120 U-channels (264 mm, web up, open down),
// two motors back to back per channel, gearbox face bolted straight to the inner plate (M4 heads sit in the 5 mm gap before the pulley); each motor drives its wheel by a 1:1 HTD 5 mm belt (16T -> 16T, 320 mm).
// Pod plates (V0.4): near-solid 6 mm birch with Kazakh ornament 'koshkar muiz' cut strokes (webs >= 8 mm, FEA-checked);
// the outlines come from cad/tools/belt_dt_ornament_plates.py (data block below is generated - do not edit by hand).
// Electronics deck (6 mm birch) on top of the channels carries the REV Control Hub + Expansion Hub.
// Motor, wheel, hub, U-channel are OFF by default here: the original goBILDA / REV parts are in Assembly 1.
// "envelopes" = true brings back simplified placeholder solids.
// "wires" = 4 motor cables (O5 mm) from the motor rear ends up through the deck slot to the Control Hub.

const MM = millimeter;

// ---- layout ----
const PL_Y = 222.5;        // plate half length (445 mm; V0.6 was 390)
const PL_Z0 = 16;          // plate bottom (ground clearance)
const PL_Z1 = 104;         // plate top
const T = 6;               // plywood thickness
const X_IN = 132;          // inner face of inner plate (= U-channel half length)
const GAP = 74;            // clear gap between pod plates: 5 mm for motor screw heads + pulley 14 + real 104 mm wheel 51 + clearances
const AXLE_Z = 52;         // wheel axle / motor axis height (104 mm wheel)
const WY = 160;            // wheel axle |Y| (wheelbase 320; V0.6 was 132.5)
const BELT_L = 320;        // goBILDA 3412-0009-0320, 64 T
const PULLEY_T = 16;       // goBILDA 3417-4008-0016 (16T both ends -> 1:1)
const PITCH = 5;
const C = (BELT_L - PULLEY_T * PITCH) / 2;   // 120 centre distance for 1:1
const MY = WY - C;         // motor axis |Y| = 40 = U-channel centre line (channels 32 mm apart)
const CH_Z0 = 28;          // U-channel bottom (open side), web on top 73.5..76
const CH_Z1 = 76;
const BRACKET_Z = 92;      // channel bracket M4 holes on the inner plate: (+-MY +- 16, 92)
const BRACKET_DY = 16;
const DECK_X = 110;        // electronics deck X -110..110, Y -110..DECK_YF, Z 76..82
const DECK_Y = 125;        // rear edge (V3 was 110)
// ---- V3 robot (2026-12-17): taller inner plates in front carry the turret base plate; deck cut back for the intake bay ----
const TOWER = true;
const TOWER_Y0 = 10;       // inner plate is tall from Y 10 to the front end (V3 was 50)
const TOWER_Z = 182;       // top edge = underside of the turret base plate
const DECK_YF = 50;        // deck front edge (was 110)
const HUB_DY = -38;        // hubs moved back; strap slots keep >= 8 mm of plywood to both deck edges
// ---- V4: turret axis, odometry ----
const HUB_PAD = 3;         // PETG pad under each REV hub, so the hub does not sit on the deck screw heads (2.2 mm)
const TURRET_Y = 90;       // turret axis (0, 90); turret parts stay inside r 142 -> front reach Y 232 (limit 234.7)
const TOWER_HOLES = [40, 190];   // M4 at Z 173 for the turret base-plate brackets
const POD_Y = -105;        // centre of the 32 mm hole square on both inner plates (pod R direct, pod L through a bracket)
const POD_TOP = 72;        // top of the 43 mm pod block; pod height range 57..86.9 -> about 15 mm travel each way
const POD_Z = 50.5;        // = POD_TOP - 21.5, centre of the hole square
const PODL_X = -101;       // pod L (rolls along Y) block centre
const PODL_YF = -78;       // pod L mounting face
const PIN_Y = -148;        // Pinpoint centre on the deck tail (X 0)
function deckHoleY(sy is number) returns number
{
    return sy > 0 ? MY - BRACKET_DY : -(MY + BRACKET_DY);   // front pair moved to Y 24 (deck no longer reaches Y 56)
}

// plate X ranges for right side (mirrored for left)
const XI0 = X_IN;                 // 132
const XI1 = X_IN + T;             // 138
const XO0 = X_IN + T + GAP;       // 212
const XO1 = XO0 + T;              // 218

// spacer positions (Y, Z) in the plate plane
const SPACERS = [[0, 32], [0, 88], [100, 97], [-100, 97], [212.5, 22], [-212.5, 22], [212.5, 96], [-212.5, 96]];

const POD_SQ = [[16, 16], [16, -16], [-16, 16], [-16, -16]];

// BEGIN IMPLICIT DATA
// ornament cut-outs removed (V0.5): plain solid birch plates, only bearing/motor/bracket holes
const HOLES_INNER = [];
const HOLES_OUTER = [];
// END IMPLICIT DATA

function nid(id is Id, b is box) returns Id
{
    b[] = b[] + 1;
    return id + ("b" ~ b[]);
}

function cyl(context is Context, id is Id, a is Vector, c is Vector, r is number) returns Query
{
    fCylinder(context, id, { "bottomCenter" : a * MM, "topCenter" : c * MM, "radius" : r * MM });
    return qCreatedBy(id, EntityType.BODY);
}

function cylX(context is Context, id is Id, x0 is number, x1 is number, y is number, z is number, r is number) returns Query
{
    return cyl(context, id, vector(x0, y, z), vector(x1, y, z), r);
}

function cylZ(context is Context, id is Id, x is number, y is number, z0 is number, z1 is number, r is number) returns Query
{
    return cyl(context, id, vector(x, y, z0), vector(x, y, z1), r);
}

function blk(context is Context, id is Id, lo is Vector, hi is Vector) returns Query
{
    fCuboid(context, id, { "corner1" : lo * MM, "corner2" : hi * MM });
    return qCreatedBy(id, EntityType.BODY);
}

function unite(context is Context, id is Id, qs is array) returns Query
{
    if (size(qs) > 1)
        opBoolean(context, id, { "tools" : qUnion(qs), "operationType" : BooleanOperationType.UNION });
    return qUnion(qs);
}

function cut(context is Context, id is Id, target is Query, tools is array)
{
    opBoolean(context, id, { "targets" : target, "tools" : qUnion(tools), "operationType" : BooleanOperationType.SUBTRACTION });
}

function tag(context is Context, q is Query, name is string, col is Color)
{
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.NAME, "value" : name });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.APPEARANCE, "value" : col });
}

// slotted hole along Y (belt tension), through a plate whose faces are at X = xa..xb
function slotX(context is Context, id is Id, b is box, xa is number, xb is number, yc is number, zc is number, r is number, half is number) returns array
{
    return [cylX(context, nid(id, b), xa, xb, yc - half, zc, r),
            cylX(context, nid(id, b), xa, xb, yc + half, zc, r),
            blk(context, nid(id, b), vector(xa, yc - half, zc - r), vector(xb, yc + half, zc + r))];
}

function plate(context is Context, id is Id, b is box, x0 is number, inner is boolean) returns Query
{
    const skId = nid(id, b);
    const sk = newSketchOnPlane(context, skId, { "sketchPlane" : plane(vector(x0, 0, 0) * MM, vector(1, 0, 0), vector(0, 1, 0)) });
    if (inner && TOWER)
    {
        // V3: inner plate is taller in the front (Y TOWER_Y0..PL_Y up to Z TOWER_Z) and carries the turret base plate; R6 inside corner
        var op = [vector(-PL_Y, PL_Z0), vector(PL_Y, PL_Z0), vector(PL_Y, TOWER_Z), vector(TOWER_Y0, TOWER_Z)];
        for (var k = 0; k <= 4; k += 1)
        {
            const a = (180 - 90 * k / 4) * degree;          // arc centre (TOWER_Y0 - 6, PL_Z1 + 6), from (TOWER_Y0, PL_Z1 + 6) down to (TOWER_Y0 - 6, PL_Z1)
            op = append(op, vector(TOWER_Y0 - 6 - 6 * cos(a), PL_Z1 + 6 + 6 * sin(a - 180 * degree)));
        }
        op = append(op, vector(-PL_Y, PL_Z1));
        var pts = [];
        for (var q in op)
            pts = append(pts, q * MM);
        pts = append(pts, pts[0]);
        skPolyline(sk, "outer", { "points" : pts });
    }
    else
        skRectangle(sk, "outer", { "firstCorner" : vector(-PL_Y, PL_Z0) * MM, "secondCorner" : vector(PL_Y, PL_Z1) * MM });
    var k = 0;
    for (var hole in (inner ? HOLES_INNER : HOLES_OUTER))
    {
        var pts = [];
        for (var p in hole)
            pts = append(pts, vector(p[0], p[1]) * MM);
        pts = append(pts, pts[0]);
        skFitSpline(sk, "h" ~ k, { "points" : pts });
        k += 1;
    }
    skSolve(sk);
    const exId = nid(id, b);
    opExtrude(context, exId, { "entities" : qSketchRegion(skId, true), "direction" : vector(1, 0, 0),
                "endBound" : BoundingType.BLIND, "endDepth" : T * MM });
    opDeleteBodies(context, nid(id, b), { "entities" : qCreatedBy(skId) });
    const body = qCreatedBy(exId, EntityType.BODY);

    // functional holes (tools through the plate)
    const xa = x0 - 1;
    const xb = x0 + T + 1;
    var tools = [];
    if (inner && TOWER)
        for (var yy in TOWER_HOLES)       // M4 for the turret base-plate brackets
            tools = append(tools, cylX(context, nid(id, b), xa, xb, yy, 173, 2.15));
    for (var f in [-1, 1])
        tools = append(tools, cylX(context, nid(id, b), xa, xb, f * WY, AXLE_Z, 7.0));      // 1611 bearing Ø14
    for (var s in SPACERS)
        tools = append(tools, cylX(context, nid(id, b), xa, xb, s[0], s[1], 1.7));          // M3 clearance
    if (inner)
    {
        for (var f in [-1, 1])
        {
            // motor: Ø14 shaft slot + 4x M4 on goBILDA 16 mm square, slotted ±2 mm in Y for belt tension
            tools = concatenateArrays([tools, slotX(context, id, b, xa, xb, f * MY, AXLE_Z, 7.0, 2)]);
            for (var hh in [[8, 8], [8, -8], [-8, 8], [-8, -8]])
                tools = concatenateArrays([tools, slotX(context, id, b, xa, xb, f * MY + hh[0], AXLE_Z + hh[1], 2.15, 2)]);
            // channel bracket: 2x M4
            for (var d in [-BRACKET_DY, BRACKET_DY])
                tools = append(tools, cylX(context, nid(id, b), xa, xb, f * MY + d, BRACKET_Z, 2.15));
        }
        // odometry: same 4x M4 square on both inner plates, so the two plates stay identical
        for (var h in POD_SQ)
            tools = append(tools, cylX(context, nid(id, b), xa, xb, POD_Y + h[0], POD_Z + h[1], 2.15));
    }
    cut(context, nid(id, b), body, tools);
    return body;
}

function bored(context is Context, id is Id, b is box, q is Query, x0 is number, x1 is number, y is number, r is number) returns Query
{
    cut(context, nid(id, b), q, [cylX(context, nid(id, b), x0, x1, y, AXLE_Z, r)]);
    return q;
}

function pulley(context is Context, id is Id, b is box, s is number, y is number) returns Query
{
    const q = unite(context, nid(id, b), [
                cylX(context, nid(id, b), s * 144, s * 156, y, AXLE_Z, 12.2),
                cylX(context, nid(id, b), s * 143, s * 144, y, AXLE_Z, 16),
                cylX(context, nid(id, b), s * 156, s * 157, y, AXLE_Z, 16)]);
    return bored(context, id, b, q, s * 142, s * 158, y, 4.05);
}

function belt(context is Context, id is Id, b is box, s is number, f is number) returns Query
{
    const x0 = s * 145.5;
    const x1 = s * 154.5;
    const y0 = f * MY;
    const y1 = f * WY;
    const ro = 12.73 + 2.4;     // 16T pitch radius 12.73
    const ri = 12.73 - 0.5;
    const outer = unite(context, nid(id, b), [
                cylX(context, nid(id, b), x0, x1, y0, AXLE_Z, ro),
                cylX(context, nid(id, b), x0, x1, y1, AXLE_Z, ro),
                blk(context, nid(id, b), vector(x0, y0, AXLE_Z - ro), vector(x1, y1, AXLE_Z + ro))]);
    const tools = [
            cylX(context, nid(id, b), x0 - s, x1 + s, y0, AXLE_Z, ri),
            cylX(context, nid(id, b), x0 - s, x1 + s, y1, AXLE_Z, ri),
            blk(context, nid(id, b), vector(x0 - s, y0, AXLE_Z - ri), vector(x1 + s, y1, AXLE_Z + ri))];
    cut(context, nid(id, b), outer, tools);
    return outer;
}

function wheel(context is Context, id is Id, b is box, s is number, f is number) returns Query
{
    const cx = s * 184;
    const cy = f * WY;
    const hand = s * f;
    var parts = [cylX(context, nid(id, b), s * 162.5, s * 205.5, cy, AXLE_Z, 30),
            cylX(context, nid(id, b), s * 158.5, s * 161.5, cy, AXLE_Z, 42),
            cylX(context, nid(id, b), s * 206.5, s * 209.5, cy, AXLE_Z, 42)];
    for (var k = 0; k < 10; k += 1)
    {
        const th = k * 36 * degree;
        const c = vector(cx, cy + 41.3 * cos(th), AXLE_Z + 41.3 * sin(th));
        const ax = normalize(vector(hand * 1.0, -sin(th), cos(th)));
        parts = append(parts, cyl(context, nid(id, b), c - ax * 20, c + ax * 20, 10.7));
    }
    return bored(context, id, b, unite(context, nid(id, b), parts), s * 150, s * 210, cy, 4.05);
}

// printed PETG L-bracket: base on the channel web (2x M4 into the web), upright against the inner plate (2x M4)
function bracket(context is Context, id is Id, b is box, s is number, f is number) returns Query
{
    const lo = function(a, c) { return s > 0 ? a : -c; };
    const cy = f * MY;
    const q = unite(context, nid(id, b), [
                blk(context, nid(id, b), vector(lo(112, 132), cy - 24, CH_Z1), vector(s > 0 ? 132 : -112, cy + 24, CH_Z1 + 4)),
                blk(context, nid(id, b), vector(lo(128, 132), cy - 24, CH_Z1), vector(s > 0 ? 132 : -128, cy + 24, 100))]);
    var tools = [];
    for (var d in [-BRACKET_DY, BRACKET_DY])
    {
        tools = append(tools, cylZ(context, nid(id, b), s * 124, cy + d, CH_Z1 - 1, CH_Z1 + 5, 2.15));
        tools = append(tools, cylX(context, nid(id, b), s * 127, s * 133, cy + d, BRACKET_Z, 2.15));
    }
    cut(context, nid(id, b), q, tools);
    return q;
}

function deck(context is Context, id is Id, b is box) returns Query
{
    const q = unite(context, nid(id, b), [blk(context, nid(id, b), vector(-DECK_X, -DECK_Y, CH_Z1), vector(DECK_X, DECK_YF, CH_Z1 + T)),
                blk(context, nid(id, b), vector(-26, PIN_Y - 26, CH_Z1), vector(26, -DECK_Y + 1, CH_Z1 + T))]);     // tail for the Pinpoint
    var tools = [];
    for (var h in POD_SQ)
        tools = append(tools, cylZ(context, nid(id, b), h[0], PIN_Y + h[1], CH_Z1 - 1, CH_Z1 + T + 1, 2.15));
    for (var sx in [1, -1])
        for (var sy in [1, -1])
            for (var x in [20, 92])
                tools = append(tools, cylZ(context, nid(id, b), sx * x, deckHoleY(sy), CH_Z1 - 1, CH_Z1 + T + 1, 2.15));
    // hook-and-loop strap slots 25 x 4 (two hubs, centres X = +-56.5)
    for (var hx in [-56.5, 56.5])
        for (var sx in [-1, 1])
            for (var sy in [-1, 1])
                tools = append(tools, blk(context, nid(id, b), vector(hx + sx * 30 - 12.5, HUB_DY + sy * 77 - 2, CH_Z1 - 1), vector(hx + sx * 30 + 12.5, HUB_DY + sy * 77 + 2, CH_Z1 + T + 1)));
    // motor wire pass-through slot along Y
    tools = append(tools, cylZ(context, nid(id, b), 0, -30, CH_Z1 - 1, CH_Z1 + T + 1, 12));
    tools = append(tools, cylZ(context, nid(id, b), 0, 30, CH_Z1 - 1, CH_Z1 + T + 1, 12));
    tools = append(tools, blk(context, nid(id, b), vector(-12, -30, CH_Z1 - 1), vector(12, 30, CH_Z1 + T + 1)));
    cut(context, nid(id, b), q, tools);
    return q;
}

// printed PETG bracket for odometry pod L: base on the left inner plate (4x M4, nuts in hex pockets), face normal to Y carries the pod
function podBracket(context is Context, id is Id, b is box) returns Query
{
    const q = unite(context, nid(id, b), [
                blk(context, nid(id, b), vector(-X_IN, POD_Y - 24, 28), vector(-X_IN + 8, PODL_YF + 6, 74)),
                blk(context, nid(id, b), vector(-X_IN, PODL_YF, 28), vector(PODL_X + 22.5, PODL_YF + 6, 74))]);
    var tools = [];
    for (var h in POD_SQ)
    {
        tools = append(tools, cylX(context, nid(id, b), -X_IN - 1, -X_IN + 9, POD_Y + h[0], POD_Z + h[1], 2.15));
        // nut pocket, M4 nylock 7 mm AF, 5 mm deep
        const c = vector(-X_IN + 3, POD_Y + h[0], POD_Z + h[1]) * MM;
        const skId = nid(id, b);
        const sk = newSketchOnPlane(context, skId, { "sketchPlane" : plane(c, vector(1, 0, 0), vector(0, 1, 0)) });
        skRegularPolygon(sk, "hex", { "center" : vector(0, 0) * MM, "firstVertex" : vector(4.15, 0) * MM, "sides" : 6 });
        skSolve(sk);
        const ex = nid(id, b);
        opExtrude(context, ex, { "entities" : qSketchRegion(skId, true), "direction" : vector(1, 0, 0), "endBound" : BoundingType.BLIND, "endDepth" : 6 * MM });
        opDeleteBodies(context, nid(id, b), { "entities" : qCreatedBy(skId) });
        tools = append(tools, qCreatedBy(ex, EntityType.BODY));
        tools = append(tools, cyl(context, nid(id, b), vector(PODL_X + h[0], PODL_YF - 1, POD_Z + h[1]), vector(PODL_X + h[0], PODL_YF + 7, POD_Z + h[1]), 2.15));
    }
    cut(context, nid(id, b), q, tools);
    return q;
}

// PETG pad between the deck and a REV hub, pockets around the deck screw heads
function hubPad(context is Context, id is Id, b is box, hx is number) returns Query
{
    const q = blk(context, nid(id, b), vector(hx - 50, HUB_DY - 70, CH_Z1 + T), vector(hx + 50, HUB_DY + 70, CH_Z1 + T + HUB_PAD));
    var tools = [];
    for (var sy in [1, -1])
        for (var x in [20, 92])
            tools = append(tools, cylZ(context, nid(id, b), (hx > 0 ? x : -x), deckHoleY(sy), CH_Z1 + T - 1, CH_Z1 + T + HUB_PAD + 1, 5));
    cut(context, nid(id, b), q, tools);
    return q;
}

// ---- fasteners (simplified, named so the manual can show every screw) ----
// screw: head sits on point p (bearing face), shank goes along unit vector dir into the material
function screw(context is Context, id is Id, b is box, p is Vector, dir is Vector, L is number, r is number, hr is number, hh is number) returns Query
{
    return unite(context, nid(id, b), [cyl(context, nid(id, b), p - dir * hh, p, hr), cyl(context, nid(id, b), p, p + dir * L, r)]);
}

// nylock nut, bearing face on p, body along dir; modelled as a bored round prism (7 mm AF -> r 4.04)
function nut(context is Context, id is Id, b is box, p is Vector, dir is Vector, h is number, r is number, bore is number) returns Query
{
    const q = cyl(context, nid(id, b), p, p + dir * h, r);
    cut(context, nid(id, b), q, [cyl(context, nid(id, b), p - dir, p + dir * (h + 1), bore)]);
    return q;
}

// ---- motor cables (V0.5): O5 mm cable from each motor rear end, up through the channel web hole and the deck slot,
// then over the deck to the Control Hub edge (ports 0..3). Polyline of overlapping cylinders.
function cable(context is Context, id is Id, b is box, pts is array, r is number) returns Query
{
    var qs = [];
    const n = size(pts);
    for (var i = 0; i < n - 1; i += 1)
    {
        const d = normalize(pts[i + 1] - pts[i]);
        const a = i > 0 ? pts[i] - d * r : pts[i];              // overlap the neighbours at the bends (no gaps)
        const c = i < n - 2 ? pts[i + 1] + d * r : pts[i + 1];
        qs = append(qs, cyl(context, nid(id, b), a, c, r));
    }
    return unite(context, nid(id, b), qs);
}

function fasteners(context is Context, id is Id, b is box)
{
    const zinc = color(0.70, 0.71, 0.74);
    const black = color(0.18, 0.18, 0.2);
    for (var s in [1, -1])
    {
        const side = s > 0 ? "R" : "L";
        const X = vector(1, 0, 0);
        for (var f in [1, -1])
        {
            const w = (f > 0 ? "F" : "B") ~ side;
            const cy = f * MY;
            var k = 1;
            for (var hh in [[8, 8], [8, -8], [-8, 8], [-8, -8]])
            {
                tag(context, screw(context, id, b, vector(s * XI1, cy + hh[0], AXLE_Z + hh[1]), X * -s, 10, 2, 3.8, 2.2),
                    "Screw M4x10 button, motor " ~ w ~ " #" ~ k, black);
                k += 1;
            }
            // channel bracket: base into the channel web (nut under the web), upright through the inner plate
            for (var d in [-BRACKET_DY, BRACKET_DY])
            {
                tag(context, screw(context, id, b, vector(s * 124, cy + d, CH_Z1 + 4), vector(0, 0, -1), 12, 2, 3.8, 2.2), "Screw M4x12 button, bracket base " ~ w, black);
                tag(context, nut(context, id, b, vector(s * 124, cy + d, CH_Z1 - 2.5), vector(0, 0, -1), 3.2, 4.04, 2), "Nut M4 nylock, bracket base " ~ w, zinc);
                tag(context, screw(context, id, b, vector(s * 128, cy + d, BRACKET_Z), X * s, 16, 2, 3.8, 2.2), "Screw M4x16 button, bracket upright " ~ w, black);
                tag(context, nut(context, id, b, vector(s * XI1, cy + d, BRACKET_Z), X * s, 3.2, 4.04, 2), "Nut M4 nylock, bracket upright " ~ w, zinc);
            }
        }
        // pod spacers: M3x16 from the inner face of the inner plate and from the outer face of the outer plate
        for (var sp in SPACERS)
        {
            tag(context, screw(context, id, b, vector(s * XI0, sp[0], sp[1]), X * s, 16, 1.4, 2.75, 3), "Screw M3x16 socket, spacer inner " ~ side, black);
            tag(context, screw(context, id, b, vector(s * XO1, sp[0], sp[1]), X * -s, 16, 1.4, 2.75, 3), "Screw M3x16 socket, spacer outer " ~ side, black);
        }
    }
    // odometry pods: the 43 mm block has its own M4 threads
    const XV = vector(1, 0, 0);
    for (var h in POD_SQ)
    {
        tag(context, screw(context, id, b, vector(XI1, POD_Y + h[0], POD_Z + h[1]), -XV, 12, 2, 3.8, 2.2), "Screw M4x12 button, odometry pod R", black);
        tag(context, screw(context, id, b, vector(-XI1, POD_Y + h[0], POD_Z + h[1]), XV, 14, 2, 3.8, 2.2), "Screw M4x14 button, pod L bracket", black);
        tag(context, nut(context, id, b, vector(-X_IN + 3, POD_Y + h[0], POD_Z + h[1]), XV, 5, 3.5, 2), "Nut M4 nylock, pod L bracket", zinc);
        tag(context, screw(context, id, b, vector(PODL_X + h[0], PODL_YF + 6, POD_Z + h[1]), vector(0, -1, 0), 12, 2, 3.8, 2.2), "Screw M4x12 button, odometry pod L", black);
    }
    // electronics deck: M4x14 into the channel webs, nuts under the webs
    for (var sx in [1, -1])
        for (var sy in [1, -1])
            for (var x in [20, 92])
            {
                tag(context, screw(context, id, b, vector(sx * x, deckHoleY(sy), CH_Z1 + T), vector(0, 0, -1), 14, 2, 3.8, 2.2), "Screw M4x14 button, deck", black);
                tag(context, nut(context, id, b, vector(sx * x, deckHoleY(sy), CH_Z1 - 2.5), vector(0, 0, -1), 3.2, 4.04, 2), "Nut M4 nylock, deck", zinc);
            }
}

annotation { "Feature Type Name" : "Pulsar Belt Drivetrain" }
export const pulsarBeltDrivetrain = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Print self-check report" }
        definition.report is boolean;

        annotation { "Name" : "Simplified goBILDA envelopes (motor, wheel, hub, U-channel)" }
        definition.envelopes is boolean;

        annotation { "Name" : "Screws and nuts" }
        definition.fasteners is boolean;

        annotation { "Name" : "Motor cables" }
        definition.wires is boolean;
    }
    {
        const b = new box(0);
        const ply = color(0.85, 0.69, 0.47);
        const blue = color(0.10, 0.36, 0.88);
        const alu = color(0.78, 0.80, 0.83);
        const steel = color(0.55, 0.57, 0.60);
        const dark = color(0.13, 0.13, 0.14);
        const yellow = color(0.96, 0.76, 0.10);
        const wheelCol = color(0.28, 0.28, 0.30);

        for (var s in [1, -1])
        {
            const side = s > 0 ? "R" : "L";
            const lo = function(a, c) { return s > 0 ? a : -c; };   // lower X face of a right-side range a..c
            tag(context, plate(context, id, b, lo(XI0, XI1), true), "Pod inner plate " ~ side ~ " (6 mm birch)", ply);
            tag(context, plate(context, id, b, lo(XO0, XO1), false), "Pod outer plate " ~ side ~ " (6 mm birch)", ply);
            for (var sp in SPACERS)
            {
                const q = cylX(context, nid(id, b), s * XI1, s * XO0, sp[0], sp[1], 5);
                cut(context, nid(id, b), q, [cylX(context, nid(id, b), s * (XI1 - 1), s * (XI1 + 12), sp[0], sp[1], 1.4),
                            cylX(context, nid(id, b), s * (XO0 - 12), s * (XO0 + 1), sp[0], sp[1], 1.4)]);
                tag(context, q, "Pod spacer " ~ side ~ " 74 mm (PETG)", blue);
            }

            for (var f in [1, -1])
            {
                const w = (f > 0 ? "F" : "B") ~ side;
                const wy = f * WY;
                const my = f * MY;
                tag(context, cylX(context, nid(id, b), s * 129, s * 225, wy, AXLE_Z, 4), "Wheel shaft " ~ w ~ " 8mm REX 96mm (2106-4008-0960)", steel);
                tag(context, bored(context, id, b, unite(context, nid(id, b), [cylX(context, nid(id, b), s * XI0, s * XI1, wy, AXLE_Z, 7), cylX(context, nid(id, b), s * XI1, s * (XI1 + 1), wy, AXLE_Z, 8)]), s * (XI0 - 1), s * (XI1 + 2), wy, 4.05),
                    "Bearing " ~ w ~ " inner (1611 flanged 8mm REX)", steel);
                tag(context, bored(context, id, b, unite(context, nid(id, b), [cylX(context, nid(id, b), s * XO0, s * XO1, wy, AXLE_Z, 7), cylX(context, nid(id, b), s * (XO0 - 1), s * XO0, wy, AXLE_Z, 8)]), s * (XO0 - 2), s * (XO1 + 1), wy, 4.05),
                    "Bearing " ~ w ~ " outer (1611 flanged 8mm REX)", steel);
                tag(context, pulley(context, id, b, s, wy), "Wheel pulley " ~ w ~ " HTD5 16T (3417-4008-0016)", alu);
                tag(context, pulley(context, id, b, s, my), "Motor pulley " ~ w ~ " HTD5 16T (3417-4008-0016)", alu);
                tag(context, belt(context, id, b, s, f), "Belt " ~ w ~ " HTD5 9mm 320mm (3412-0009-0320)", dark);
                tag(context, bracket(context, id, b, s, f), "Channel bracket " ~ w ~ " (PETG)", blue);
                if (definition.envelopes)
                {
                    tag(context, bored(context, id, b, cylX(context, nid(id, b), s * 179, s * 189, wy, AXLE_Z, 14), s * 178, s * 190, wy, 4.05), "Wheel hub " ~ w ~ " (1309 Sonic Hub 8mm REX)", alu);
                    tag(context, wheel(context, id, b, s, f), "Mecanum wheel " ~ w ~ " 104 mm (envelope)", wheelCol);
                    tag(context, unite(context, nid(id, b), [cylX(context, nid(id, b), s * 15.4, s * 132, my, AXLE_Z, 18),
                                    cylX(context, nid(id, b), s * 132, s * 156, my, AXLE_Z, 4)]),
                        "Motor " ~ w ~ " goBILDA 5203-2402-0019 312RPM (envelope)", yellow);
                }
            }
        }

        tag(context, deck(context, id, b), "Electronics deck (6 mm birch)", ply);
        for (var hx in [-56.5, 56.5])
            tag(context, hubPad(context, id, b, hx), "REV hub pad 3 mm (PETG)", blue);
        tag(context, podBracket(context, id, b), "Odometry pod L bracket (PETG)", blue);
        if (definition.fasteners)
            fasteners(context, id, b);
        if (definition.envelopes)
        {
            // odometry pods at ride height (wheel touches the floor, Z 0) and Pinpoint
            tag(context, unite(context, nid(id, b), [blk(context, nid(id, b), vector(X_IN - 11, POD_Y - 21.5, POD_TOP - 43), vector(X_IN, POD_Y + 21.5, POD_TOP)),
                            blk(context, nid(id, b), vector(X_IN - 41.5, POD_Y - 18, 14), vector(X_IN - 11, POD_Y + 18, POD_TOP)),
                            cyl(context, nid(id, b), vector(X_IN - 25.5, POD_Y - 7, 16), vector(X_IN - 25.5, POD_Y + 7, 16), 16)]), "Odometry pod R, rolls along X (envelope)", dark);
            tag(context, unite(context, nid(id, b), [blk(context, nid(id, b), vector(PODL_X - 21.5, PODL_YF - 11, POD_TOP - 43), vector(PODL_X + 21.5, PODL_YF, POD_TOP)),
                            blk(context, nid(id, b), vector(PODL_X - 18, PODL_YF - 41.5, 14), vector(PODL_X + 18, PODL_YF - 11, POD_TOP)),
                            cyl(context, nid(id, b), vector(PODL_X - 7, PODL_YF - 25.5, 16), vector(PODL_X + 7, PODL_YF - 25.5, 16), 16)]), "Odometry pod L, rolls along Y (envelope)", dark);
            tag(context, blk(context, nid(id, b), vector(-20, PIN_Y - 21.25, CH_Z1 + T), vector(20, PIN_Y + 21.25, CH_Z1 + T + 15.6)), "Pinpoint 3110-0002-0001 (envelope)", dark);
            for (var hx in [-56.5, 56.5])
                tag(context, blk(context, nid(id, b), vector(hx - 51.5, HUB_DY - 71.5, CH_Z1 + T + HUB_PAD), vector(hx + 51.5, HUB_DY + 71.5, CH_Z1 + T + HUB_PAD + 30)), "REV hub (envelope)", dark);
        }

        // two goBILDA 1120 U-channels 264 mm, web up, open side down, motors inside
        if (definition.envelopes)
        {
            for (var f in [1, -1])
            {
                const cy = f * MY;
                const uc = blk(context, nid(id, b), vector(-X_IN, cy - 24, CH_Z0), vector(X_IN, cy + 24, CH_Z1));
                cut(context, nid(id, b), uc, [blk(context, nid(id, b), vector(-X_IN - 1, cy - 21.5, CH_Z0 - 1), vector(X_IN + 1, cy + 21.5, CH_Z1 - 2.5))]);
                tag(context, uc, "U-channel " ~ (f > 0 ? "F" : "B") ~ " 1120-0010-0264 (envelope)", alu);
            }
        }
        if (definition.wires)
        {
            // motor cables: rear end of each motor (X = +-15.4, Y = +-40, Z = 52) -> down and out through the open bottom of the U-channel (z < 28)
            // -> under the channel flange to the 32 mm gap between the channels -> straight up through the gap and the deck slot, between the two hubs (X -3..6)
            for (var s in [1, -1])
                for (var f in [1, -1])
                {
                    const w = (f > 0 ? "F" : "B") ~ (s > 0 ? "R" : "L");
                    const yStart = f * (s > 0 ? 28 : 36);    // where the cable leaves the channel (crossing z = 28)
                    const yLane = f * (s > 0 ? 4 : 12);      // own lane in the gap (8 mm pitch, gap is Y +-16)
                    // right cables swing around the left ones (they crossed before V4)
                    const pts = s > 0 ?
                        [vector(15.4, f * MY, AXLE_Z), vector(8, f * MY, 40), vector(8, yStart, 22), vector(8, f * 10, 22), vector(2.4, yLane, 22), vector(2.4, yLane, 92)] :
                        [vector(-15.4, f * MY, AXLE_Z), vector(-8, f * MY, 40), vector(-4, yStart, 22), vector(-1.1, yLane, 22), vector(-1.1, yLane, 92)];
                    tag(context, cable(context, id, b, pts, 2.5), "Motor cable " ~ w, color(0.08, 0.08, 0.09));
                }
        }
        if (definition.report)
            report(context);
    }, { "report" : false, "envelopes" : false, "fasteners" : true, "wires" : true });

// geometry self-check printed to the FeatureScript console
function report(context is Context)
{
    const all = qAllModifiableSolidBodies();
    const bodies = evaluateQuery(context, all);
    println("PARTS " ~ size(bodies));
    const bb = evBox3d(context, { "topology" : all });
    println("BBOX mm " ~ toString((bb.maxCorner - bb.minCorner) / MM) ~ " min " ~ toString(bb.minCorner / MM) ~ " max " ~ toString(bb.maxCorner / MM));
    var ply = 0 * MM ^ 3;
    for (var q in bodies)
    {
        const nm = getProperty(context, { "entity" : q, "propertyType" : PropertyType.NAME });
        if (match(nm, ".*birch.*").hasMatch)
            ply += evVolume(context, { "entities" : q });
    }
    println("PLYWOOD cm3 " ~ toString(ply / (centimeter ^ 3)));
    const clashes = evCollision(context, { "tools" : all, "targets" : all });
    var seen = {};
    for (var c in clashes)
    {
        if (c["type"] != ClashType.INTERFERE)
            continue;
        const a = getProperty(context, { "entity" : c.toolBody, "propertyType" : PropertyType.NAME });
        const t = getProperty(context, { "entity" : c.targetBody, "propertyType" : PropertyType.NAME });
        if (a == t)
            continue;
        const key = a ~ " X " ~ t;
        if (seen[key] == true || seen[t ~ " X " ~ a] == true)
            continue;
        seen[key] = true;
        println("CLASH " ~ key);
    }
}
