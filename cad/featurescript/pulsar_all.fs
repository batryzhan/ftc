FeatureScript 3132;
import(path : "onshape/std/common.fs", version : "3132.0");

// =====================================================================================
//  Team Pulsar — Stage 2: custom Gecko wheel (30A silicone tire + printed hex core)
//  and the 4-part silicone casting mould (base, split ring x2, spoke inserts x9, cap).
//  Wheel axis = Z.  Tire occupies z = 0..22.  Everything in mm.
// =====================================================================================

const MM = millimeter;

export enum BoreType
{
    annotation { "Name" : "5mm Hex (REV)" }
    HEX5,
    annotation { "Name" : "8mm REX (goBILDA)" }
    REX8
}

// ---- wheel ----
const W_TIRE = 22;          // tire width
const HUB_R = 7;            // printed core hub
const TOOTH_R0 = 6.5;       // dovetail tooth: root (embedded into hub)
const TOOTH_R1 = 9.5;       // dovetail tooth: tip  -> core Ø ~19
const TOOTH_W0 = 1.4;       // half width at root
const TOOTH_W1 = 2.3;       // half width at tip (undercut = dovetail)
const N_TEETH = 8;
const SHOULDER_R = 10.5;    // axial stop shoulders, 2 mm each side outside the tire
const SHOULDER_T = 2;
const RING_R = 11.5;        // silicone inner ring (around the core)
const RIM_R_IN = 19.6;
const RIM_R_OUT = 22.8;
const SPOKE_T = 2.6;
const SPOKE_AMP = 1.0;
const SPOKE_R0 = 11.2;      // spoke ends overlap ring / rim by 0.3
const SPOKE_R1 = 19.9;
const N_SPOKES = 9;
const PIM_D = 2.0;
const PIM_PITCH_DEG = 15;   // 24 per row, 3 rows staggered
const PIM_ROWS = [5.5, 11, 16.5];
const HEX5_AF = 5.2;        // 5.0 shaft + FDM allowance
const REX8_AF = 8.2;        // approximation of the 8mm REX (rounded hex) as a hex

// ---- mould ----
const CLR = 0.15;           // fit clearance between printed parts
const RING_R_OUT = 26.8;    // split ring wall 4.0 (2.8 behind the tread pockets)
const EAR_X = 9;
const EAR_Y0 = 24;
const EAR_Y1 = 36;
const BOLT_Y = 30;
const BOLT_Z = [7, 17];
const PIN_X = 4;
const BASE_R = 40;
const BASE_T = 8;
const CAP_T = 6;
const SPRUE_R = 21.2;       // over the rim channel
const SPRUE_D = 9;
const VENT_D = 2.5;
const VENT_ANG = [60, 120, 180, 240, 300];

// ------------------------------------ helpers ------------------------------------

function zplane(z0 is number) returns Plane
{
    return plane(vector(0, 0, z0) * MM, vector(0, 0, 1), vector(1, 0, 0));
}

function xplane(x0 is number) returns Plane
{
    // local (a, b) = world (y, z)
    return plane(vector(x0, 0, 0) * MM, vector(1, 0, 0), vector(0, 1, 0));
}

function disks(context is Context, id is Id, pts is array, r is number, z0 is number, h is number) returns Query
{
    const sk = newSketchOnPlane(context, id + "s", { "sketchPlane" : zplane(z0) });
    for (var i, p in pts)
    {
        skCircle(sk, "c" ~ i, { "center" : vector(p[0], p[1]) * MM, "radius" : r * MM });
    }
    skSolve(sk);
    opExtrude(context, id + "e", { "entities" : qSketchRegion(id + "s"), "direction" : vector(0, 0, 1),
                "endBound" : BoundingType.BLIND, "endDepth" : h * MM });
    return qCreatedBy(id + "e", EntityType.BODY);
}

function boxZ(context is Context, id is Id, x0 is number, y0 is number, x1 is number, y1 is number, z0 is number, h is number) returns Query
{
    const sk = newSketchOnPlane(context, id + "s", { "sketchPlane" : zplane(z0) });
    skRectangle(sk, "r", { "firstCorner" : vector(x0, y0) * MM, "secondCorner" : vector(x1, y1) * MM });
    skSolve(sk);
    opExtrude(context, id + "e", { "entities" : qSketchRegion(id + "s"), "direction" : vector(0, 0, 1),
                "endBound" : BoundingType.BLIND, "endDepth" : h * MM });
    return qCreatedBy(id + "e", EntityType.BODY);
}

function hexZ(context is Context, id is Id, af is number, z0 is number, h is number) returns Query
{
    const sk = newSketchOnPlane(context, id + "s", { "sketchPlane" : zplane(z0) });
    const cr = af / sqrt(3);
    for (var k = 0; k < 6; k += 1)
    {
        const a0 = k * 60 * degree;
        const a1 = (k + 1) * 60 * degree;
        skLineSegment(sk, "l" ~ k, { "start" : vector(cr * cos(a0), cr * sin(a0)) * MM,
                    "end" : vector(cr * cos(a1), cr * sin(a1)) * MM });
    }
    skSolve(sk);
    opExtrude(context, id + "e", { "entities" : qSketchRegion(id + "s"), "direction" : vector(0, 0, 1),
                "endBound" : BoundingType.BLIND, "endDepth" : h * MM });
    return qCreatedBy(id + "e", EntityType.BODY);
}

function cylX(context is Context, id is Id, x0 is number, len is number, pts is array, r is number) returns Query
{
    const sk = newSketchOnPlane(context, id + "s", { "sketchPlane" : xplane(x0) });
    for (var i, p in pts)
    {
        skCircle(sk, "c" ~ i, { "center" : vector(p[0], p[1]) * MM, "radius" : r * MM });
    }
    skSolve(sk);
    opExtrude(context, id + "e", { "entities" : qSketchRegion(id + "s"), "direction" : vector(1, 0, 0),
                "endBound" : BoundingType.BLIND, "endDepth" : len * MM });
    return qCreatedBy(id + "e", EntityType.BODY);
}

function hexX(context is Context, id is Id, af is number, x0 is number, len is number, pts is array) returns Query
{
    const sk = newSketchOnPlane(context, id + "s", { "sketchPlane" : xplane(x0) });
    const cr = af / sqrt(3);
    for (var i, p in pts)
    {
        for (var k = 0; k < 6; k += 1)
        {
            const a0 = (k * 60 + 90) * degree;
            const a1 = ((k + 1) * 60 + 90) * degree;
            skLineSegment(sk, "l" ~ i ~ "_" ~ k, { "start" : vector(p[0] + cr * cos(a0), p[1] + cr * sin(a0)) * MM,
                        "end" : vector(p[0] + cr * cos(a1), p[1] + cr * sin(a1)) * MM });
        }
    }
    skSolve(sk);
    opExtrude(context, id + "e", { "entities" : qSketchRegion(id + "s"), "direction" : vector(1, 0, 0),
                "endBound" : BoundingType.BLIND, "endDepth" : len * MM });
    return qCreatedBy(id + "e", EntityType.BODY);
}

function rotZ(k is number, stepDeg is number) returns Transform
{
    return rotationAround(line(vector(0, 0, 0) * MM, vector(0, 0, 1)), k * stepDeg * degree);
}

function rotPattern(context is Context, id is Id, ent is Query, count is number, stepDeg is number)
{
    var tr = [];
    var nm = [];
    for (var k = 1; k < count; k += 1)
    {
        tr = append(tr, rotZ(k, stepDeg));
        nm = append(nm, "i" ~ k);
    }
    opPattern(context, id, { "entities" : ent, "transforms" : tr, "instanceNames" : nm });
}

function rotPt(x is number, y is number, ang is ValueWithUnits) returns array
{
    return [x * cos(ang) - y * sin(ang), x * sin(ang) + y * cos(ang)];
}

function bore(bt is BoreType) returns number
{
    return bt == BoreType.REX8 ? REX8_AF : HEX5_AF;
}

// wavy spokes: one extrude of N_SPOKES polygons (S-shaped centre line, constant thickness)
function spokeBodies(context is Context, id is Id) returns Query
{
    const sk = newSketchOnPlane(context, id + "s", { "sketchPlane" : zplane(0) });
    const NS = 14;
    for (var k = 0; k < N_SPOKES; k += 1)
    {
        const th = k * (360 / N_SPOKES) * degree;
        var left = [];
        var right = [];
        for (var i = 0; i <= NS; i += 1)
        {
            const t = i / NS;
            const r = SPOKE_R0 + (SPOKE_R1 - SPOKE_R0) * t;
            const d = SPOKE_AMP * sin(t * 360 * degree);
            const tx = SPOKE_R1 - SPOKE_R0;
            const ty = SPOKE_AMP * 2 * PI * cos(t * 360 * degree);
            const len = sqrt(tx * tx + ty * ty);
            const nx = -ty / len;
            const ny = tx / len;
            left = append(left, rotPt(r + nx * SPOKE_T / 2, d + ny * SPOKE_T / 2, th));
            right = append(right, rotPt(r - nx * SPOKE_T / 2, d - ny * SPOKE_T / 2, th));
        }
        for (var i = 0; i < NS; i += 1)
        {
            skLineSegment(sk, "a" ~ k ~ "_" ~ i, { "start" : vector(left[i][0], left[i][1]) * MM, "end" : vector(left[i + 1][0], left[i + 1][1]) * MM });
            skLineSegment(sk, "b" ~ k ~ "_" ~ i, { "start" : vector(right[i][0], right[i][1]) * MM, "end" : vector(right[i + 1][0], right[i + 1][1]) * MM });
        }
        skLineSegment(sk, "c" ~ k, { "start" : vector(left[0][0], left[0][1]) * MM, "end" : vector(right[0][0], right[0][1]) * MM });
        skLineSegment(sk, "d" ~ k, { "start" : vector(left[NS][0], left[NS][1]) * MM, "end" : vector(right[NS][0], right[NS][1]) * MM });
    }
    skSolve(sk);
    opExtrude(context, id + "e", { "entities" : qSketchRegion(id + "s"), "direction" : vector(0, 0, 1),
                "endBound" : BoundingType.BLIND, "endDepth" : W_TIRE * MM });
    return qCreatedBy(id + "e", EntityType.BODY);
}

// tread pimples: 3 staggered rows x 24, radial cylinders Ø2 from R22.0 to R24.0
function pimpleBodies(context is Context, id is Id) returns Query
{
    // rows 1 and 3
    const sa = newSketchOnPlane(context, id + "as", { "sketchPlane" : xplane(22) });
    skCircle(sa, "c0", { "center" : vector(0, PIM_ROWS[0]) * MM, "radius" : PIM_D / 2 * MM });
    skCircle(sa, "c1", { "center" : vector(0, PIM_ROWS[2]) * MM, "radius" : PIM_D / 2 * MM });
    skSolve(sa);
    opExtrude(context, id + "ae", { "entities" : qSketchRegion(id + "as"), "direction" : vector(1, 0, 0),
                "endBound" : BoundingType.BLIND, "endDepth" : 2 * MM });
    rotPattern(context, id + "ap", qCreatedBy(id + "ae", EntityType.BODY), 360 / PIM_PITCH_DEG, PIM_PITCH_DEG);
    // row 2, shifted by half a pitch
    const sb = newSketchOnPlane(context, id + "bs", { "sketchPlane" : xplane(22) });
    skCircle(sb, "c0", { "center" : vector(0, PIM_ROWS[1]) * MM, "radius" : PIM_D / 2 * MM });
    skSolve(sb);
    opExtrude(context, id + "be", { "entities" : qSketchRegion(id + "bs"), "direction" : vector(1, 0, 0),
                "endBound" : BoundingType.BLIND, "endDepth" : 2 * MM });
    opTransform(context, id + "bt", { "bodies" : qCreatedBy(id + "be", EntityType.BODY), "transform" : rotZ(1, PIM_PITCH_DEG / 2) });
    rotPattern(context, id + "bp", qCreatedBy(id + "be", EntityType.BODY), 360 / PIM_PITCH_DEG, PIM_PITCH_DEG);
    return qUnion([qCreatedBy(id + "ae", EntityType.BODY), qCreatedBy(id + "ap", EntityType.BODY),
                qCreatedBy(id + "be", EntityType.BODY), qCreatedBy(id + "bp", EntityType.BODY)]);
}

function look(context is Context, q is Query, nm is string, c is Color)
{
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.NAME, "value" : nm });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.APPEARANCE, "value" : c });
}

function interferences(context is Context, a is Query, b is Query) returns number
{
    var n = 0;
    for (var c in evCollision(context, { "tools" : a, "targets" : b }))
    {
        if (c["type"] == ClashType.INTERFERE || c["type"] == ClashType.TARGET_IN_TOOL || c["type"] == ClashType.TOOL_IN_TARGET)
        {
            n += 1;
        }
    }
    return n;
}

// ------------------------------------ the wheel ------------------------------------

// returns { "core", "tire", "inserts" } queries.  If withInserts, the 9 spoke-void inserts are built first.
function buildWheel(context is Context, id is Id, bt is BoreType, withInserts is boolean, stage is number) returns map
{
    // ----- printed core -----
    const hub = disks(context, id + "hub", [[0, 0]], HUB_R, -SHOULDER_T, W_TIRE + 2 * SHOULDER_T);
    const sh1 = disks(context, id + "sh1", [[0, 0]], SHOULDER_R, -SHOULDER_T, SHOULDER_T);
    const sh2 = disks(context, id + "sh2", [[0, 0]], SHOULDER_R, W_TIRE, SHOULDER_T);
    const skT = newSketchOnPlane(context, id + "tos", { "sketchPlane" : zplane(0) });
    for (var k = 0; k < N_TEETH; k += 1)
    {
        const th = k * (360 / N_TEETH) * degree;
        const p1 = rotPt(TOOTH_R0, -TOOTH_W0, th);
        const p2 = rotPt(TOOTH_R1, -TOOTH_W1, th);
        const p3 = rotPt(TOOTH_R1, TOOTH_W1, th);
        const p4 = rotPt(TOOTH_R0, TOOTH_W0, th);
        const ps = [p1, p2, p3, p4, p1];
        for (var i = 0; i < 4; i += 1)
        {
            skLineSegment(skT, "t" ~ k ~ "_" ~ i, { "start" : vector(ps[i][0], ps[i][1]) * MM, "end" : vector(ps[i + 1][0], ps[i + 1][1]) * MM });
        }
    }
    skSolve(skT);
    opExtrude(context, id + "toe", { "entities" : qSketchRegion(id + "tos"), "direction" : vector(0, 0, 1),
                "endBound" : BoundingType.BLIND, "endDepth" : W_TIRE * MM });
    const teeth = qCreatedBy(id + "toe", EntityType.BODY);
    const coreTools = qUnion([hub, sh1, sh2, teeth]);
    opBoolean(context, id + "cu", { "tools" : coreTools, "operationType" : BooleanOperationType.UNION });
    const bh = hexZ(context, id + "bh", bore(bt), -SHOULDER_T - 1, W_TIRE + 2 * SHOULDER_T + 2);
    opBoolean(context, id + "cb", { "targets" : coreTools, "tools" : bh, "operationType" : BooleanOperationType.SUBTRACTION });
    const core = coreTools;
    if (stage == 1)
    {
        return { "core" : core, "tire" : qNothing(), "inserts" : qNothing() };
    }

    // ----- silicone tire pieces -----
    const spokes = spokeBodies(context, id + "sp");
    if (stage == 2)
    {
        return { "core" : core, "tire" : spokes, "inserts" : qNothing() };
    }

    var inserts = qNothing();
    if (withInserts)
    {
        const vo = disks(context, id + "vo", [[0, 0]], RIM_R_IN, 0, W_TIRE);
        const vi = disks(context, id + "vi", [[0, 0]], RING_R, 0, W_TIRE);
        opBoolean(context, id + "v1", { "targets" : vo, "tools" : vi, "operationType" : BooleanOperationType.SUBTRACTION });
        opBoolean(context, id + "v2", { "targets" : vo, "tools" : spokes, "operationType" : BooleanOperationType.SUBTRACTION, "keepTools" : true });
        var hp = [];
        for (var k = 0; k < N_SPOKES; k += 1)
        {
            hp = append(hp, rotPt((RING_R + RIM_R_IN) / 2, 0, (k * (360 / N_SPOKES) + 180 / N_SPOKES) * degree));
        }
        const holes = disks(context, id + "vh", hp, 2 + CLR, 0, 3.4);
        opBoolean(context, id + "v3", { "targets" : vo, "tools" : holes, "operationType" : BooleanOperationType.SUBTRACTION });
        inserts = vo;
    }
    if (stage == 3)
    {
        return { "core" : core, "tire" : spokes, "inserts" : inserts };
    }

    const ring = disks(context, id + "ring", [[0, 0]], RING_R, 0, W_TIRE);
    const ringHole = disks(context, id + "ringh", [[0, 0]], HUB_R - 1, 0, W_TIRE);
    opBoolean(context, id + "rh", { "targets" : ring, "tools" : ringHole, "operationType" : BooleanOperationType.SUBTRACTION });
    const rimO = disks(context, id + "rimo", [[0, 0]], RIM_R_OUT, 0, W_TIRE);
    const rimI = disks(context, id + "rimi", [[0, 0]], RIM_R_IN, 0, W_TIRE);
    opBoolean(context, id + "rim", { "targets" : rimO, "tools" : rimI, "operationType" : BooleanOperationType.SUBTRACTION });
    const pim = pimpleBodies(context, id + "pm");
    if (stage == 4)
    {
        return { "core" : core, "tire" : qUnion([ring, rimO, spokes, pim]), "inserts" : inserts };
    }
    const tireTools = qUnion([ring, rimO, spokes, pim]);
    opBoolean(context, id + "tu", { "tools" : tireTools, "operationType" : BooleanOperationType.UNION });
    opBoolean(context, id + "tc", { "targets" : tireTools, "tools" : core, "operationType" : BooleanOperationType.SUBTRACTION, "keepTools" : true });
    return { "core" : core, "tire" : tireTools, "inserts" : inserts };
}

annotation { "Feature Type Name" : "Pulsar Gecko Wheel", "Feature Type Description" : "Printed hex core + 30A silicone tire, OD 48 x 22" }
export const pulsarGeckoWheel = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Bore" }
        definition.boreType is BoreType;

        annotation { "Name" : "Debug stage" }
        isInteger(definition.stage, { (unitless) : [0, 0, 99] } as IntegerBoundSpec);
    }
    {
        const w = buildWheel(context, id + "w", definition.boreType, false, definition.stage);
        if (definition.stage > 0)
        {
            return;
        }
        look(context, w.core, "Gecko core (PETG)", color(0.95, 0.45, 0.10));
        look(context, w.tire, "Gecko tire (30A silicone)", color(0.07, 0.07, 0.08));
        const all = qCreatedBy(id, EntityType.BODY);
        opDeleteBodies(context, id + "clean", { "entities" : qSubtraction(all, qBodyType(all, BodyType.SOLID)) });
        const vol = evVolume(context, { "entities" : w.tire });
        println("TIRE volume cm3=" ~ (vol / (centimeter ^ 3)) ~ "  g(1.1)=" ~ (vol / (centimeter ^ 3)) * 1.1);
    }, { boreType : BoreType.HEX5, stage : 0 });

// ------------------------------------ the mould ------------------------------------

function ringHalf(context is Context, id is Id, sgn is number, stage is number) returns Query
{
    const o = disks(context, id + "o", [[0, 0]], RING_R_OUT, 0, W_TIRE);
    const i = disks(context, id + "i", [[0, 0]], RIM_R_OUT, 0, W_TIRE);
    opBoolean(context, id + "tube", { "targets" : o, "tools" : i, "operationType" : BooleanOperationType.SUBTRACTION });
    if (stage == 21)
    {
        return o;
    }
    const e1 = boxZ(context, id + "e1", -EAR_X, EAR_Y0, EAR_X, EAR_Y1, 0, W_TIRE);
    const e2 = boxZ(context, id + "e2", -EAR_X, -EAR_Y1, EAR_X, -EAR_Y0, 0, W_TIRE);
    // top locating pins (ring -> cap)
    const pins = disks(context, id + "tp", [[-PIN_X, BOLT_Y], [PIN_X, BOLT_Y], [-PIN_X, -BOLT_Y], [PIN_X, -BOLT_Y]], 2, W_TIRE - 0.5, 0.5 + 2.8);
    const solid = qUnion([o, e1, e2, pins]);
    if (stage == 22)
    {
        return solid;
    }
    opBoolean(context, id + "u", { "tools" : solid, "operationType" : BooleanOperationType.UNION });
    if (stage == 23)
    {
        return solid;
    }
    // bolt holes M3 (Ø3.4) through both halves, along X
    var bp = [];
    for (var y in [BOLT_Y, -BOLT_Y])
        for (var z in BOLT_Z)
            bp = append(bp, [y, z]);
    const bolts = cylX(context, id + "bo", -EAR_X - 1, 2 * EAR_X + 2, bp, 1.7);
    opBoolean(context, id + "bos", { "targets" : solid, "tools" : bolts, "operationType" : BooleanOperationType.SUBTRACTION });
    // pin holes from below (base -> ring)
    const ph = disks(context, id + "ph", [[-PIN_X, BOLT_Y], [PIN_X, BOLT_Y], [-PIN_X, -BOLT_Y], [PIN_X, -BOLT_Y]], 2 + CLR, -1, 1 + 3);
    opBoolean(context, id + "phs", { "targets" : solid, "tools" : ph, "operationType" : BooleanOperationType.SUBTRACTION });
    if (stage == 24)
    {
        return solid;
    }
    // tread pockets (same pimple bodies as the tire)
    const pk = pimpleBodies(context, id + "pk");
    opBoolean(context, id + "pks", { "targets" : solid, "tools" : pk, "operationType" : BooleanOperationType.SUBTRACTION });
    if (stage == 25)
    {
        return solid;
    }
    // keep one half
    const hb = sgn > 0 ? boxZ(context, id + "hb", 0, -50, 50, 50, -1, W_TIRE + 8) : boxZ(context, id + "hb", -50, -50, 0, 50, -1, W_TIRE + 8);
    opBoolean(context, id + "half", { "tools" : qUnion([solid, hb]), "operationType" : BooleanOperationType.INTERSECTION });
    const res = qUnion([solid, qBodyType(qCreatedBy(id + "half", EntityType.BODY), BodyType.SOLID)]);
    // nut traps (-X half) / bolt-head counterbores (+X half)
    if (sgn < 0)
    {
        const nt = hexX(context, id + "nt", 5.5, -EAR_X, 2.6, bp);
        opBoolean(context, id + "nts", { "targets" : res, "tools" : nt, "operationType" : BooleanOperationType.SUBTRACTION });
    }
    else
    {
        const cb = cylX(context, id + "cb", EAR_X - 2.2, 3, bp, 3.1);
        opBoolean(context, id + "cbs", { "targets" : res, "tools" : cb, "operationType" : BooleanOperationType.SUBTRACTION });
    }
    return res;
}

annotation { "Feature Type Name" : "Pulsar Gecko Mould", "Feature Type Description" : "Wheel + 4-part silicone mould (base, split ring, spoke inserts, cap)" }
export const pulsarGeckoMould = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Bore" }
        definition.boreType is BoreType;

        annotation { "Name" : "Explode distance" }
        isLength(definition.explode, { (millimeter) : [0, 0, 80] } as LengthBoundSpec);

        annotation { "Name" : "Debug stage" }
        isInteger(definition.stage, { (unitless) : [0, 0, 99] } as IntegerBoundSpec);
    }
    {
        const w = buildWheel(context, id + "w", definition.boreType, true, definition.stage);
        if (definition.stage > 0 && definition.stage < 10)
        {
            return;
        }

        // ----- base plate -----
        const bd = disks(context, id + "bd", [[0, 0]], BASE_R, -BASE_T, BASE_T);
        const rc = disks(context, id + "rc", [[0, 0]], SHOULDER_R + CLR, -SHOULDER_T, SHOULDER_T);
        opBoolean(context, id + "bd1", { "targets" : bd, "tools" : rc, "operationType" : BooleanOperationType.SUBTRACTION });
        const hexPin = hexZ(context, id + "hp", bore(definition.boreType) - 2 * CLR, -SHOULDER_T - 0.5, SHOULDER_T + 0.5 + W_TIRE + SHOULDER_T - 0.2);
        var ip = [];
        for (var k = 0; k < N_SPOKES; k += 1)
        {
            ip = append(ip, rotPt((RING_R + RIM_R_IN) / 2, 0, (k * (360 / N_SPOKES) + 180 / N_SPOKES) * degree));
        }
        const insPins = disks(context, id + "ip", ip, 2, -0.5, 3.5);
        opBoolean(context, id + "bd2", { "tools" : qUnion([bd, hexPin, insPins]), "operationType" : BooleanOperationType.UNION });
        const bph = disks(context, id + "bph", [[-PIN_X, BOLT_Y], [PIN_X, BOLT_Y], [-PIN_X, -BOLT_Y], [PIN_X, -BOLT_Y]], 2 + CLR, -3, 3);
        opBoolean(context, id + "bd3", { "targets" : bd, "tools" : bph, "operationType" : BooleanOperationType.SUBTRACTION });

        // ----- split ring -----
        if (definition.stage == 10)
        {
            return;
        }
        const ringA = ringHalf(context, id + "ra", 1, definition.stage);
        if (definition.stage >= 11 && definition.stage < 30)
        {
            return;
        }
        const ringB = ringHalf(context, id + "rb", -1, definition.stage);

        // ----- cap -----
        if (definition.stage == 12)
        {
            return;
        }
        const cp = disks(context, id + "cp", [[0, 0]], BASE_R, W_TIRE, CAP_T);
        const crc = disks(context, id + "crc", [[0, 0]], SHOULDER_R + CLR, W_TIRE, SHOULDER_T);
        opBoolean(context, id + "cp1", { "targets" : cp, "tools" : crc, "operationType" : BooleanOperationType.SUBTRACTION });
        const sprue = disks(context, id + "sp", [[SPRUE_R, 0]], SPRUE_D / 2, W_TIRE - 1, CAP_T + 2);
        var vp = [];
        for (var a in VENT_ANG)
            vp = append(vp, rotPt(SPRUE_R, 0, a * degree));
        const vents = disks(context, id + "vt", vp, VENT_D / 2, W_TIRE - 1, CAP_T + 2);
        const cph = disks(context, id + "cph", [[-PIN_X, BOLT_Y], [PIN_X, BOLT_Y], [-PIN_X, -BOLT_Y], [PIN_X, -BOLT_Y]], 2 + CLR, W_TIRE - 1, 1 + 3);
        opBoolean(context, id + "cp2", { "targets" : cp, "tools" : qUnion([sprue, vents, cph]), "operationType" : BooleanOperationType.SUBTRACTION });

        // ----- names / colours -----
        look(context, w.core, "Gecko core (PETG)", color(0.95, 0.45, 0.10));
        look(context, w.tire, "Gecko tire (30A silicone)", color(0.07, 0.07, 0.08));
        look(context, bd, "Mould base plate", color(0.55, 0.62, 0.72));
        look(context, ringA, "Mould ring half +X", color(0.40, 0.55, 0.85));
        look(context, ringB, "Mould ring half -X", color(0.30, 0.45, 0.80));
        look(context, w.inserts, "Mould spoke insert", color(0.18, 0.72, 0.65));
        look(context, cp, "Mould cap", color(0.55, 0.62, 0.72));

        // ----- checks -----
        const wheelQ = qUnion([w.core, w.tire]);
        const mouldQ = qUnion([bd, ringA, ringB, w.inserts, cp]);
        const nIns = size(evaluateQuery(context, w.inserts));
        const volTire = evVolume(context, { "entities" : w.tire });
        println("inserts=" ~ nIns ~ "  tire cm3=" ~ (volTire / (centimeter ^ 3)) ~ "  g=" ~ (volTire / (centimeter ^ 3)) * 1.1);
        println("INTERFERENCE wheel-vs-mould=" ~ interferences(context, wheelQ, mouldQ)
            ~ " core-vs-tire=" ~ interferences(context, w.core, w.tire)
            ~ " inserts-vs-ring/base/cap=" ~ interferences(context, w.inserts, qUnion([bd, ringA, ringB, cp]))
            ~ " ringA-vs-ringB=" ~ interferences(context, ringA, ringB)
            ~ " ring-vs-base/cap=" ~ interferences(context, qUnion([ringA, ringB]), qUnion([bd, cp])));
        const bb = evBox3d(context, { "topology" : mouldQ, "tight" : true });
        println("mould box mm: " ~ toString(bb.minCorner / MM) ~ " .. " ~ toString(bb.maxCorner / MM));

        // ----- exploded view (optional) -----
        const ex = definition.explode;
        if (ex > 0.01 * MM)
        {
            opTransform(context, id + "x1", { "bodies" : bd, "transform" : transform(vector(0, 0, -ex)) });
            opTransform(context, id + "x2", { "bodies" : cp, "transform" : transform(vector(0, 0, 2.2 * ex)) });
            opTransform(context, id + "x3", { "bodies" : w.inserts, "transform" : transform(vector(0, 0, 1.4 * ex)) });
            opTransform(context, id + "x4", { "bodies" : ringA, "transform" : transform(vector(1.6 * ex, 0, 0)) });
            opTransform(context, id + "x5", { "bodies" : ringB, "transform" : transform(vector(-1.6 * ex, 0, 0)) });
            opTransform(context, id + "x6", { "bodies" : wheelQ, "transform" : transform(vector(0, 0, 0.5 * ex)) });
        }

        const all = qCreatedBy(id, EntityType.BODY);
        opDeleteBodies(context, id + "clean", { "entities" : qSubtraction(all, qBodyType(all, BodyType.SOLID)) });
    }, { boreType : BoreType.HEX5, explode : 0 * millimeter, stage : 0 });


// =====================================================================================
//  Team Pulsar — Stage 3/4: plywood body, intake, shooter and Garden sweeper (custom parts)
//  World frame = Strafer frame: X lateral, Y fore-aft (front = -Y), Z up, wheel axle Z=0, floor Z=-52.
// =====================================================================================

const FLOOR_Z = -52;
const BALL_D = 71;
const GECKO_R = 24;
const FLY_R = 45;
const FLY_COMP = 8;
const LIP = 4;
const COMP = 10;
const BR = 35.5;

const PLY = 6;              // structural plywood
const PLY_RAMP = 4;         // ramp plate plywood
const OUT_IN = 180;         // outer plate inner face (= channel outer face)
const OUT_OUT = 186;
const INN_IN = 96;          // inner plate (ball side face)
const INN_OUT = 102;
const WALL_IN = 45;         // narrow chute: clear half width
const WALL_OUT = 51;
const TAPER_Y0 = -52;
const TAPER_Y1 = 20;
const BAND_H = 110;         // guide wall height above the ramp surface
const BEARING_D = 13.1;     // REV-41-1326 through-bore bearing OD 13.0 (measured from the REV model) + 0.1
const SHAFT_AF = 5.0;
const HUB_X = -186;         // control hub mounts on the outer face of the left plate

const RAMP_ANG = 35 * degree;
const EXIT_ANG = 60 * degree;
const FLY_Y = 100;

// ------------------------------------ layout maths (same as the master layout) ------------------------------------

function layoutCalc() returns map
{
    const ra = RAMP_ANG;
    const ea = EXIT_ANG;
    const t = vector(cos(ra), sin(ra));
    const n = vector(-sin(ra), cos(ra));
    const c1 = vector(-190, FLOOR_Z + BALL_D - COMP + GECKO_R);
    const gap = GECKO_R + BALL_D - COMP;
    const z0 = FLOOR_Z + LIP;
    const R0 = vector(c1[0] + (-gap - n[1] * (z0 - c1[1])) / n[0], z0);
    const R0b = R0 + n * BR;
    const Rb = FLY_R + BALL_D - FLY_COMP;
    const fz = (dot(n, c1) + Rb - gap - n[0] * FLY_Y) / n[1];
    const F = vector(FLY_Y, fz);
    const pol = function(th)
        {
            return vector(sin(th), -cos(th));
        };
    const E = F + pol(ra) * Rb;
    const X = F + pol(ea) * Rb;
    const Eb = F + pol(ra) * (Rb - BR);
    const sE = dot(Eb - R0b, t);
    const sF1 = dot(c1 - R0b, t);
    const sStore = sE - 50;
    const sF3 = sE - 70;
    const sF2 = (sF1 + sF3) / 2;
    const off = gap - BR;
    const c2 = R0b + t * sF2 + n * off;
    const c3 = R0b + t * sF3 + n * off;
    const bExit = F + pol(ea) * (Rb - BR);
    return { "ra" : ra, "ea" : ea, "t" : t, "n" : n, "c1" : c1, "c2" : c2, "c3" : c3, "R0" : R0, "R0b" : R0b, "F" : F,
            "E" : E, "X" : X, "Rb" : Rb, "sE" : sE, "sStore" : sStore, "bExit" : bExit, "gap" : gap };
}

// ramp surface height at world Y (line through R0 with angle ra)
function rampZ(L is map, y is number) returns number
{
    return L.R0[1] + (y - L.R0[0]) * tan(L.ra);
}

// ------------------------------------ geometry helpers ------------------------------------

function polyBody(context is Context, id is Id, pl is Plane, pts is array, dirV is Vector, depth is number) returns Query
{
    const sk = newSketchOnPlane(context, id + "s", { "sketchPlane" : pl });
    const n = size(pts);
    for (var i = 0; i < n; i += 1)
    {
        const a = pts[i];
        const b = pts[(i + 1) % n];
        skLineSegment(sk, "l" ~ i, { "start" : vector(a[0], a[1]) * MM, "end" : vector(b[0], b[1]) * MM });
    }
    skSolve(sk);
    opExtrude(context, id + "e", { "entities" : qSketchRegion(id + "s"), "direction" : dirV,
                "endBound" : BoundingType.BLIND, "endDepth" : depth * MM });
    return qCreatedBy(id + "e", EntityType.BODY);
}

// polygon in the (Y,Z) side view, extruded along +X from x0
function sideBody(context is Context, id is Id, pts is array, x0 is number, thick is number) returns Query
{
    return polyBody(context, id, xplane(x0), pts, vector(1, 0, 0), thick);
}

function ptInPoly(p is array, poly is array) returns boolean
{
    var inside = false;
    const n = size(poly);
    var j = n - 1;
    for (var i = 0; i < n; i += 1)
    {
        const a = poly[i];
        const b = poly[j];
        if (((a[1] > p[1]) != (b[1] > p[1])) && (p[0] < (b[0] - a[0]) * (p[1] - a[1]) / (b[1] - a[1]) + a[0]))
        {
            inside = !inside;
        }
        j = i;
    }
    return inside;
}

function segDist(p is array, a is array, b is array) returns number
{
    const abx = b[0] - a[0];
    const aby = b[1] - a[1];
    const l2 = abx * abx + aby * aby;
    var t = l2 > 0 ? ((p[0] - a[0]) * abx + (p[1] - a[1]) * aby) / l2 : 0;
    t = min([1, max([0, t])]);
    const dx = p[0] - (a[0] + t * abx);
    const dy = p[1] - (a[1] + t * aby);
    return sqrt(dx * dx + dy * dy);
}

function polyDist(p is array, poly is array) returns number
{
    var d = 1e9;
    const n = size(poly);
    for (var i = 0; i < n; i += 1)
    {
        d = min([d, segDist(p, poly[i], poly[(i + 1) % n])]);
    }
    return d;
}

// greedy lightening pockets: round holes with R >= 5, ribs >= 12 to each other, >= 10 to edges / holes
function packPockets(poly is array, keep is array, radii is array, zMin is number, maxCount is number) returns array
{
    var res = [];
    var yMin = 1e9;
    var yMax = -1e9;
    var zLo = 1e9;
    var zHi = -1e9;
    for (var p in poly)
    {
        yMin = min([yMin, p[0]]);
        yMax = max([yMax, p[0]]);
        zLo = min([zLo, p[1]]);
        zHi = max([zHi, p[1]]);
    }
    for (var r in radii)
    {
        for (var y = yMin; y <= yMax; y += 8)
        {
            for (var z = zLo; z <= zHi; z += 8)
            {
                if (size(res) >= maxCount || z - r < zMin)
                {
                    continue;
                }
                const c = [y, z];
                if (!ptInPoly(c, poly) || polyDist(c, poly) < r + 10)
                {
                    continue;
                }
                var ok = true;
                for (var k in keep)
                {
                    if (sqrt((y - k[0]) ^ 2 + (z - k[1]) ^ 2) < r + k[2] + 10)
                    {
                        ok = false;
                        break;
                    }
                }
                if (ok)
                {
                    for (var q in res)
                    {
                        if (sqrt((y - q[0]) ^ 2 + (z - q[1]) ^ 2) < r + q[2] + 12)
                        {
                            ok = false;
                            break;
                        }
                    }
                }
                if (ok)
                {
                    res = append(res, [y, z, r]);
                }
            }
        }
    }
    return res;
}

// rounded rectangle window tool (Y,Z), corner radius r >= 5, as union of two boxes + 4 corner cylinders
function roundRectTool(context is Context, id is Id, w is array, x0 is number, len is number) returns Query
{
    const r = w[4];
    const b1 = sideBody(context, id + "a", [[w[0] + r, w[1]], [w[2] - r, w[1]], [w[2] - r, w[3]], [w[0] + r, w[3]]], x0, len);
    const b2 = sideBody(context, id + "b", [[w[0], w[1] + r], [w[2], w[1] + r], [w[2], w[3] - r], [w[0], w[3] - r]], x0, len);
    const cy = cylX(context, id + "c", x0, len, [[w[0] + r, w[1] + r], [w[2] - r, w[1] + r], [w[0] + r, w[3] - r], [w[2] - r, w[3] - r]], r);
    const t = qUnion([b1, b2, cy]);
    opBoolean(context, id + "u", { "tools" : t, "operationType" : BooleanOperationType.UNION });
    return t;
}

// a plate = polygon (Y,Z) extruded along X, with round holes [y,z,r] and rounded windows [y0,z0,y1,z1,R] cut through
function plateWithHoles(context is Context, id is Id, poly is array, x0 is number, thick is number, holes is array, windows is array) returns Query
{
    const body = sideBody(context, id + "pl", poly, x0, thick);
    var radii = [];
    for (var h in holes)
    {
        if (indexOf(radii, h[2]) < 0)
        {
            radii = append(radii, h[2]);
        }
    }
    for (var ri, r in radii)
    {
        var pts = [];
        for (var h in holes)
        {
            if (h[2] == r)
            {
                pts = append(pts, [h[0], h[1]]);
            }
        }
        const tool = cylX(context, id + ("h" ~ ri), x0 - 1, thick + 2, pts, r);
        opBoolean(context, id + ("hb" ~ ri), { "targets" : body, "tools" : tool, "operationType" : BooleanOperationType.SUBTRACTION });
    }
    for (var wi, w in windows)
    {
        const tool = roundRectTool(context, id + ("w" ~ wi), w, x0 - 1, thick + 2);
        opBoolean(context, id + ("wb" ~ wi), { "targets" : body, "tools" : tool, "operationType" : BooleanOperationType.SUBTRACTION });
    }
    return body;
}

// stadium band (roller-chain envelope) in the (Y,Z) plane of a given X
function stadiumBand(context is Context, id is Id, a is array, b is array, rIn is number, rOut is number, x0 is number, thick is number) returns Query
{
    const dx = b[0] - a[0];
    const dy = b[1] - a[1];
    const len = sqrt(dx * dx + dy * dy);
    const d = [dx / len, dy / len];
    const m = [-d[1], d[0]];
    var bodies = [];
    for (var k, r in [rOut, rIn])
    {
        const sk = newSketchOnPlane(context, id + ("s" ~ k), { "sketchPlane" : xplane(x0) });
        const p1 = [a[0] + m[0] * r, a[1] + m[1] * r];
        const p2 = [b[0] + m[0] * r, b[1] + m[1] * r];
        const p3 = [b[0] - m[0] * r, b[1] - m[1] * r];
        const p4 = [a[0] - m[0] * r, a[1] - m[1] * r];
        skLineSegment(sk, "l1", { "start" : vector(p1[0], p1[1]) * MM, "end" : vector(p2[0], p2[1]) * MM });
        skArc(sk, "a1", { "start" : vector(p2[0], p2[1]) * MM, "mid" : vector(b[0] + d[0] * r, b[1] + d[1] * r) * MM, "end" : vector(p3[0], p3[1]) * MM });
        skLineSegment(sk, "l2", { "start" : vector(p3[0], p3[1]) * MM, "end" : vector(p4[0], p4[1]) * MM });
        skArc(sk, "a2", { "start" : vector(p4[0], p4[1]) * MM, "mid" : vector(a[0] - d[0] * r, a[1] - d[1] * r) * MM, "end" : vector(p1[0], p1[1]) * MM });
        skSolve(sk);
        opExtrude(context, id + ("e" ~ k), { "entities" : qSketchRegion(id + ("s" ~ k)), "direction" : vector(1, 0, 0),
                    "endBound" : BoundingType.BLIND, "endDepth" : thick * MM });
        bodies = append(bodies, qCreatedBy(id + ("e" ~ k), EntityType.BODY));
    }
    opBoolean(context, id + "sub", { "targets" : bodies[0], "tools" : bodies[1], "operationType" : BooleanOperationType.SUBTRACTION });
    return bodies[0];
}

// ------------------------------------ the body ------------------------------------

function outerPlatePoly() returns array
{
    // bottom edge steps over the goBILDA motor end-caps / shields (they stick out to X=182.25 for |Y| in 21..93)
    // and over the 4 mm screw heads at Y=+-136.5, Z=-16 on the channel side face
    return [[-222, 18], [-146, 18], [-146, -8], [-128, -8], [-128, -27], [-95, -27], [-95, 27], [-19, 27], [-19, -27], [19, -27],
        [19, 27], [95, 27], [95, -27], [128, -27], [128, -8], [146, -8], [146, 18], [215, 18], [215, 250], [190, 300], [80, 300],
        [60, 235], [-60, 150], [-222, 125]];
}

function innerPlatePoly(L is map) returns array
{
    const yEnd = TAPER_Y0;
    return [[-212, FLOOR_Z + LIP], [L.R0[0], FLOOR_Z + LIP], [yEnd, rampZ(L, yEnd)], [yEnd, rampZ(L, yEnd) + 125], [-212, rampZ(L, -212) + 125]];
}

// tie blocks between inner plate and outer plate and between chute wall and outer plate: [y, z]
// kept 40 mm below the roller axis line so they clear the chains (axis line is 85 mm above the ramp surface)
function innerTies(L is map) returns array
{
    var out = [];
    for (var q in [[80, 60], [115, 55]])
    {
        const p = L.R0 + L.t * q[0] + L.n * q[1];
        out = append(out, [p[0], p[1]]);
    }
    return out;
}

function wallTies(L is map) returns array
{
    var out = [];
    for (var s in [270, 320])
    {
        const p = L.R0 + L.t * s + L.n * 45;
        out = append(out, [p[0], p[1]]);
    }
    return out;
}

annotation { "Feature Type Name" : "Pulsar Body", "Feature Type Description" : "Stage 3: plywood plates, ramp, chute walls, intake rollers with custom Gecko wheels, shafts, chains" }
export const pulsarBody = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Debug stage" }
        isInteger(definition.stage, { (unitless) : [0, 0, 99] } as IntegerBoundSpec);
    }
    {
        const L = layoutCalc();
        const c1 = L.c1;
        const c2 = L.c2;
        const c3 = L.c3;
        const F = L.F;
        const bearingHoles = [[c1[0], c1[1], BEARING_D / 2], [c2[0], c2[1], BEARING_D / 2], [c3[0], c3[1], BEARING_D / 2]];
        const pivot = [-201, 100];
        const servoWin = [[-213.2, 62.3, -188.8, 117.5, 5]];

        // ---------------- outer plates ----------------
        const oPoly = outerPlatePoly();
        var boltYs = [-112, -104, -8, 8, 104, 112];
        var keep = [];
        var holes = [];
        for (var h in bearingHoles)
        {
            holes = append(holes, h);
            keep = append(keep, [h[0], h[1], 8]);
        }
        keep = append(keep, [pivot[0], 90, 40]);
        for (var y in boltYs)
        {
            for (var z in [-16, 16])
            {
                holes = append(holes, [y, z, 2.15]);
                keep = append(keep, [y, z, 3]);
            }
        }
        // clearance for the existing M4 screw heads that stand 4 mm proud of the channel side face
        for (var y in [136.5, -136.5])
        {
            holes = append(holes, [y, 16, 5.5]);
            keep = append(keep, [y, 16, 7]);
        }
        var ties = [];
        for (var p in innerTies(L))
        {
            ties = append(ties, p);
        }
        for (var p in wallTies(L))
        {
            ties = append(ties, p);
        }
        for (var p in ties)
        {
            holes = append(holes, [p[0], p[1], 1.7]);
            keep = append(keep, [p[0], p[1], 11]);
        }
        // control-hub cable window (left plate) and hub footprint keep-out
        const win = [120, 140];
        var keepL = keep;
        keepL = append(keepL, [win[0], win[1], 16]);
        const pocketsR = packPockets(oPoly, keep, [34, 26, 18, 12], 40, 40);
        const pocketsL = packPockets(oPoly, keepL, [34, 26, 18, 12], 40, 40);
        var holesR = holes;
        for (var q in pocketsR)
        {
            holesR = append(holesR, q);
        }
        var holesL = holes;
        for (var q in pocketsL)
        {
            holesL = append(holesL, q);
        }
        holesL = append(holesL, [win[0], win[1], 14]);
        const plateR = plateWithHoles(context, id + "pr", oPoly, OUT_IN, PLY, holesR, servoWin);
        const plateL = plateWithHoles(context, id + "pc", oPoly, -OUT_OUT, PLY, holesL, servoWin);
        look(context, plateR, "Outer plate R (6 mm plywood)", color(0.86, 0.70, 0.45));
        look(context, plateL, "Outer plate L (6 mm plywood)", color(0.86, 0.70, 0.45));
        println("pockets R=" ~ size(pocketsR) ~ " L=" ~ size(pocketsL));
        if (definition.stage == 1)
        {
            return;
        }

        // ---------------- inner plates (ball channel sides at the intake) ----------------
        const iPoly = innerPlatePoly(L);
        var iHoles = [];
        iHoles = append(iHoles, bearingHoles[0]);
        iHoles = append(iHoles, bearingHoles[1]);
        for (var p in innerTies(L))
        {
            iHoles = append(iHoles, [p[0], p[1], 1.7]);
        }
        const innR = plateWithHoles(context, id + "ir", iPoly, INN_IN, PLY, iHoles, []);
        const innL = plateWithHoles(context, id + "il", iPoly, -INN_OUT, PLY, iHoles, []);
        look(context, innR, "Inner plate R (6 mm plywood)", color(0.90, 0.76, 0.52));
        look(context, innL, "Inner plate L (6 mm plywood)", color(0.90, 0.76, 0.52));
        if (definition.stage == 2)
        {
            return;
        }

        // ---------------- ramp plate (4 mm plywood), plane parallel to the ramp ----------------
        const ramp3 = vector(0, L.R0[0], L.R0[1]) * MM;
        const rn = vector(0, -sin(L.ra), cos(L.ra));
        const rampPl = plane(ramp3, rn, vector(1, 0, 0));
        const s0 = 0;
        const sA = (TAPER_Y0 - L.R0[0]) / cos(L.ra);
        const sB = (TAPER_Y1 - L.R0[0]) / cos(L.ra);
        const sEnd = (L.E[0] - L.R0[0]) / cos(L.ra);
        const rampPoly = [[-INN_OUT, s0], [INN_OUT, s0], [INN_OUT, sA], [WALL_OUT, sB], [WALL_OUT, sEnd], [-WALL_OUT, sEnd], [-WALL_OUT, sB], [-INN_OUT, sA]];
        const rampBody = polyBody(context, id + "rp", rampPl, rampPoly, -rn, PLY_RAMP);
        // gate slot for the indexer flap
        const sGate = L.sStore + BR + 1;
        const slot = polyBody(context, id + "rs", rampPl, [[-26, sGate - 5], [18, sGate - 5], [18, sGate + 5], [-26, sGate + 5]], -rn, PLY_RAMP + 2);
        opBoolean(context, id + "rsb", { "targets" : rampBody, "tools" : slot, "operationType" : BooleanOperationType.SUBTRACTION });
        look(context, rampBody, "Ramp plate (4 mm plywood)", color(0.78, 0.62, 0.38));
        if (definition.stage == 3)
        {
            return;
        }

        // ---------------- chute walls (printed): plan taper clipped by a side-view band ----------------
        var bandPts = [];
        bandPts = append(bandPts, [TAPER_Y0, rampZ(L, TAPER_Y0)]);
        bandPts = append(bandPts, [L.E[0], L.E[1]]);
        for (var k = 1; k <= 6; k += 1)
        {
            const th = L.ra + (L.ea - L.ra) * (k / 6);
            const pp = F + vector(sin(th), -cos(th)) * L.Rb;
            bandPts = append(bandPts, [pp[0], pp[1]]);
        }
        const lip2 = L.X + vector(cos(L.ea), sin(L.ea)) * 25;
        bandPts = append(bandPts, [lip2[0], lip2[1]]);
        bandPts = append(bandPts, [F[0] + 40, F[1] + 45]);
        const topE = L.E + L.n * BAND_H;
        bandPts = append(bandPts, [topE[0], topE[1]]);
        const topS = vector(TAPER_Y0, rampZ(L, TAPER_Y0)) + L.n * BAND_H;
        bandPts = append(bandPts, [topS[0], topS[1]]);
        const band = sideBody(context, id + "bd", bandPts, -140, 280);
        const yEnd = lip2[0] + 10;
        var wallBodies = [];
        for (var sd in [1, -1])
        {
            const planPts = [[sd * INN_IN, TAPER_Y0], [sd * INN_OUT, TAPER_Y0], [sd * WALL_OUT, TAPER_Y1], [sd * WALL_OUT, yEnd], [sd * WALL_IN, yEnd], [sd * WALL_IN, TAPER_Y1]];
            const wallExt = polyBody(context, id + ("wp" ~ (sd > 0 ? "r" : "l")), zplane(-90), planPts, vector(0, 0, 1), 520);
            wallBodies = append(wallBodies, wallExt);
        }
        // intersect each wall with a copy of the band: build a second band for the left wall
        const band2 = sideBody(context, id + "bd2", bandPts, -140, 280);
        opBoolean(context, id + "wiR", { "tools" : qUnion([wallBodies[0], band]), "operationType" : BooleanOperationType.INTERSECTION });
        opBoolean(context, id + "wiL", { "tools" : qUnion([wallBodies[1], band2]), "operationType" : BooleanOperationType.INTERSECTION });
        const wR = qUnion([wallBodies[0], qBodyType(qCreatedBy(id + "wiR", EntityType.BODY), BodyType.SOLID)]);
        const wL = qUnion([wallBodies[1], qBodyType(qCreatedBy(id + "wiL", EntityType.BODY), BodyType.SOLID)]);
        const bossR = cylX(context, id + "brR", WALL_IN, PLY, [[F[0], F[1]]], 25);
        const bossL = cylX(context, id + "brL", -WALL_OUT, PLY, [[F[0], F[1]]], 25);
        opBoolean(context, id + "bsR", { "tools" : qUnion([wR, bossR]), "operationType" : BooleanOperationType.UNION });
        opBoolean(context, id + "bsL", { "tools" : qUnion([wL, bossL]), "operationType" : BooleanOperationType.UNION });
        // shaft bearing holes in the walls (c3 and flywheel)
        const wallHoles = cylX(context, id + "wh", -WALL_OUT - 1, 2 * WALL_OUT + 2, [[c3[0], c3[1]], [F[0], F[1]]], BEARING_D / 2);
        opBoolean(context, id + "whb", { "targets" : qUnion([wR, wL]), "tools" : wallHoles, "operationType" : BooleanOperationType.SUBTRACTION });
        look(context, wR, "Chute wall R (PETG)", color(0.95, 0.45, 0.10));
        look(context, wL, "Chute wall L (PETG)", color(0.95, 0.45, 0.10));
        if (definition.stage == 4)
        {
            return;
        }

        // ---------------- tie blocks 15x15 (printed): inner plate -> outer plate, wall -> outer plate ----------------
        var tieBodies = [];
        for (var i, p in innerTies(L))
        {
            for (var sd in [1, -1])
            {
                const x0 = sd > 0 ? INN_OUT : -OUT_IN;
                const bx = boxX(context, id + ("ti" ~ i ~ (sd > 0 ? "r" : "l")), x0, OUT_IN - INN_OUT, p[0] - 7.5, p[1] - 7.5, 15, 15);
                tieBodies = append(tieBodies, bx);
            }
        }
        for (var i, p in wallTies(L))
        {
            for (var sd in [1, -1])
            {
                const x0 = sd > 0 ? WALL_OUT : -OUT_IN;
                const bx = boxX(context, id + ("tw" ~ i ~ (sd > 0 ? "r" : "l")), x0, OUT_IN - WALL_OUT, p[0] - 7.5, p[1] - 7.5, 15, 15);
                tieBodies = append(tieBodies, bx);
            }
        }
        look(context, qUnion(tieBodies), "Tie block 15x15 (PETG)", color(0.95, 0.45, 0.10));
        if (definition.stage == 5)
        {
            return;
        }

        // ---------------- hex shafts (cut from REV-41-1362 stock) ----------------
        const shaftC1 = hexX(context, id + "sa", SHAFT_AF, -185, 370, [[c1[0], c1[1]]]);
        const shaftC2 = hexX(context, id + "sb", SHAFT_AF, -185, 370, [[c2[0], c2[1]]]);
        const shaftC3 = hexX(context, id + "sc", SHAFT_AF, -185, 251, [[c3[0], c3[1]]]);
        look(context, shaftC1, "Hex shaft 5mm, roller 1 (cut from REV-41-1362)", color(0.75, 0.75, 0.78));
        look(context, shaftC2, "Hex shaft 5mm, roller 2 (cut from REV-41-1362)", color(0.75, 0.75, 0.78));
        look(context, shaftC3, "Hex shaft 5mm, roller 3 (cut from REV-41-1362)", color(0.75, 0.75, 0.78));
        if (definition.stage == 6)
        {
            return;
        }

        // ---------------- Gecko wheels: 7 + 5 + 3, built once and patterned ----------------
        const w = buildWheel(context, id + "gw", HEX5_BORE_DEFAULT, false, 0);
        look(context, w.core, "Gecko core (PETG)", color(0.95, 0.45, 0.10));
        look(context, w.tire, "Gecko tire (30A silicone)", color(0.07, 0.07, 0.08));
        const rows = [[c1, 6], [c2, 5], [c3, 3]];
        var targets = [];
        for (var row in rows)
        {
            for (var i = 0; i < row[1]; i += 1)
            {
                targets = append(targets, [(i - (row[1] - 1) / 2) * 30, row[0][0], row[0][1]]);
            }
        }
        const rot = rotationAround(line(vector(0, 0, 0) * MM, vector(0, 1, 0)), 90 * degree);
        const first = targets[0];
        opTransform(context, id + "gt", { "bodies" : qUnion([w.core, w.tire]), "transform" : transform(vector(first[0] - 11, first[1], first[2]) * MM) * rot });
        var tr = [];
        var nm = [];
        for (var i = 1; i < size(targets); i += 1)
        {
            tr = append(tr, transform(vector(targets[i][0] - first[0], targets[i][1] - first[1], targets[i][2] - first[2]) * MM));
            nm = append(nm, "w" ~ i);
        }
        opPattern(context, id + "gp", { "entities" : qUnion([w.core, w.tire]), "transforms" : tr, "instanceNames" : nm });
        if (definition.stage == 7)
        {
            return;
        }

        // ---------------- chain envelopes (placeholders for #25 chain, 10T sprockets 1:1) ----------------
        const rp = 6.35 / (2 * sin(18 * degree));
        const chainA = stadiumBand(context, id + "ca", [c3[0], c3[1]], [c2[0], c2[1]], rp - 2.4, rp + 2.4, -142, 5);
        const chainB = stadiumBand(context, id + "cb", [c2[0], c2[1]], [c1[0], c1[1]], rp - 2.4, rp + 2.4, -120, 5);
        look(context, chainA, "Chain #25 envelope c3-c2 (placeholder, REV-41-1365)", color(0.30, 0.30, 0.33));
        look(context, chainB, "Chain #25 envelope c2-c1 (placeholder, REV-41-1365)", color(0.30, 0.30, 0.33));

        const all = qCreatedBy(id, EntityType.BODY);
        opDeleteBodies(context, id + "clean", { "entities" : qSubtraction(all, qBodyType(all, BodyType.SOLID)) });
    }, { stage : 0 });

function boxX(context is Context, id is Id, x0 is number, len is number, y0 is number, z0 is number, dy is number, dz is number) returns Query
{
    return sideBody(context, id, [[y0, z0], [y0 + dy, z0], [y0 + dy, z0 + dz], [y0, z0 + dz]], x0, len);
}

const HEX5_BORE_DEFAULT = BoreType.HEX5;


// =====================================================================================
//  Team Pulsar — Stage 4: hood, flywheel shaft, indexer gate, Garden sweeper, supports
//  (custom parts only; COTS motors / wheels / servos are inserted in the assembly)
// =====================================================================================

const SWEEP_P = [-201, 100];
const SWEEP_TIP = [-320, 3];
const ARM_W = 24;
const PADDLE_H = 36;
const PADDLE_T = 6;
const HOOD_T = 4;
const GATE_UP = 28;
const GATE_DOWN = 27;

annotation { "Feature Type Name" : "Pulsar Shooter", "Feature Type Description" : "Stage 4: hood, flywheel shaft, gate flap + bracket, Garden sweeper, ramp posts, battery tray" }
export const pulsarShooter = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Sweeper angle (0 = folded, 129 = deployed)" }
        isAngle(definition.sweepAngle, { (degree) : [0, 0, 135] } as AngleBoundSpec);

        annotation { "Name" : "Debug stage" }
        isInteger(definition.stage, { (unitless) : [0, 0, 99] } as IntegerBoundSpec);
    }
    {
        const L = layoutCalc();
        const F = L.F;
        const t = L.t;
        const n = L.n;
        const ra = L.ra;
        const ea = L.ea;

        // ---------------- hood shell: arc concentric with the flywheel + exit lip, between the chute walls ----------------
        var inner = [];
        var outer = [];
        for (var k = 0; k <= 6; k += 1)
        {
            const th = ra + (ea - ra) * (k / 6);
            const u = vector(sin(th), -cos(th));
            const pi = F + u * L.Rb;
            const po = F + u * (L.Rb + HOOD_T);
            inner = append(inner, [pi[0], pi[1]]);
            outer = append(outer, [po[0], po[1]]);
        }
        const dir = vector(cos(ea), sin(ea));
        const ie = vector(inner[6][0], inner[6][1]) + dir * 25;
        const oe = vector(outer[6][0], outer[6][1]) + dir * 25;
        var hoodPts = inner;
        hoodPts = append(hoodPts, [ie[0], ie[1]]);
        hoodPts = append(hoodPts, [oe[0], oe[1]]);
        for (var k = 6; k >= 0; k -= 1)
        {
            hoodPts = append(hoodPts, outer[k]);
        }
        const hood = sideBody(context, id + "hood", hoodPts, -WALL_OUT, 2 * WALL_OUT);
        look(context, hood, "Hood shell (PETG)", color(0.95, 0.45, 0.10));

        // ---------------- flywheel shaft (cut from REV-41-1362) ----------------
        const fshaft = hexX(context, id + "fs", SHAFT_AF, -66, 132, [[F[0], F[1]]]);
        look(context, fshaft, "Hex shaft 5mm, flywheel (cut from REV-41-1362)", color(0.75, 0.75, 0.78));
        if (definition.stage == 1)
        {
            return;
        }

        // ---------------- indexer gate: blade through the ramp slot + servo bracket ----------------
        const sGate = L.sStore + BR + 1;
        const B = L.R0 + t * sGate;
        const A = B - n * GATE_DOWN;
        var blade = [];
        for (var q in [[-2, -GATE_DOWN], [2, -GATE_DOWN], [2, GATE_UP], [-2, GATE_UP]])
        {
            const p = B + t * q[0] + n * q[1];
            blade = append(blade, [p[0], p[1]]);
        }
        const gate = sideBody(context, id + "gate", blade, -24, 40);
        look(context, gate, "Gate blade (PETG)", color(0.95, 0.45, 0.10));
        var plateP = [];
        for (var q in [[-24, -70], [24, -70], [24, -4.9], [-24, -4.9]])
        {
            const p = B + t * q[0] + n * q[1];
            plateP = append(plateP, [p[0], p[1]]);
        }
        const brPlate = sideBody(context, id + "bp", plateP, 27, 4);
        var flangeP = [];
        for (var q in [[-24, -8.9], [24, -8.9], [24, -4.9], [-24, -4.9]])
        {
            const p = B + t * q[0] + n * q[1];
            flangeP = append(flangeP, [p[0], p[1]]);
        }
        const brFlange = sideBody(context, id + "bf", flangeP, 27, 43);
        const brHole = cylX(context, id + "bh", 26, 6, [[A[0], A[1]]], 6);
        opBoolean(context, id + "bu", { "tools" : qUnion([brPlate, brFlange]), "operationType" : BooleanOperationType.UNION });
        opBoolean(context, id + "bs", { "targets" : qUnion([brPlate, brFlange]), "tools" : brHole, "operationType" : BooleanOperationType.SUBTRACTION });
        look(context, qUnion([brPlate, brFlange]), "Gate servo bracket (PETG)", color(0.95, 0.45, 0.10));
        if (definition.stage == 2)
        {
            return;
        }

        // ---------------- Garden sweeper: 2 arms (6 mm plywood) + paddle ----------------
        const P = vector(SWEEP_P[0], SWEEP_P[1]);
        const tipV = vector(SWEEP_TIP[0], SWEEP_TIP[1]);
        const len = norm(tipV - P);
        const swTh = definition.sweepAngle;
        const d = vector(-sin(swTh), cos(swTh));
        const m = vector(cos(swTh), sin(swTh));
        var armPts = [];
        for (var q in [[-ARM_W / 2, -ARM_W / 2], [ARM_W / 2, -ARM_W / 2], [ARM_W / 2, len], [-ARM_W / 2, len]])
        {
            const p = P + m * q[0] + d * q[1];
            armPts = append(armPts, [p[0], p[1]]);
        }
        const armR = sideBody(context, id + "ar", armPts, 194, 6);
        const armL = sideBody(context, id + "al", armPts, -200, 6);
        var padPts = [];
        for (var q in [[-PADDLE_H / 2, len], [PADDLE_H / 2, len], [PADDLE_H / 2, len + PADDLE_T], [-PADDLE_H / 2, len + PADDLE_T]])
        {
            const p = P + m * q[0] + d * q[1];
            padPts = append(padPts, [p[0], p[1]]);
        }
        const paddle = sideBody(context, id + "pad", padPts, -220, 440);
        look(context, armR, "Sweeper arm R (6 mm plywood)", color(0.86, 0.70, 0.45));
        look(context, armL, "Sweeper arm L (6 mm plywood)", color(0.86, 0.70, 0.45));
        look(context, paddle, "Sweeper paddle (6 mm plywood)", color(0.78, 0.62, 0.38));
        if (definition.stage == 3)
        {
            return;
        }

        // ---------------- ramp posts (printed, 35 deg top): mid cross-member -> ramp underside ----------------
        const under = 4 / cos(ra);
        var postPts = [[-12, 24], [12, 24], [12, rampZ(L, 12) - under], [-12, rampZ(L, -12) - under]];
        const postR = sideBody(context, id + "prr", postPts, 86, 24);
        const postL = sideBody(context, id + "prl", postPts, -110, 24);
        look(context, postR, "Ramp post R (PETG)", color(0.95, 0.45, 0.10));
        look(context, postL, "Ramp post L (PETG)", color(0.95, 0.45, 0.10));

        // ---------------- battery tray (printed) on the rear cross-member ----------------
        const trayFloor = boxX(context, id + "tf", -78, 156, 119, 24, 98, 3);
        const trayW1 = boxX(context, id + "t1", -62.8, 125, 119, 27, 3, 23);
        const trayW2 = boxX(context, id + "t2", -62.8, 125, 214, 27, 3, 23);
        const trayW3 = boxX(context, id + "t3", -62.8, 3, 119, 27, 98, 23);
        const trayAll = qUnion([trayFloor, trayW1, trayW2, trayW3]);
        opBoolean(context, id + "tu", { "tools" : trayAll, "operationType" : BooleanOperationType.UNION });
        look(context, trayAll, "Battery tray (PETG)", color(0.95, 0.45, 0.10));

        // ---------------- PLACEHOLDER envelopes for the 3x REV-41-1600 (UltraPlanetary + HD Hex motor) ----------------
        // 96.4 x 43.6 x 38.8 mm = measured envelope of the REV UltraPlanetary + motor stack in the official REV Starter Bot model;
        // hex bore AF 5.2 x 20 mm takes the 5 mm shaft.  Replace by the REV-41-1600 STEP before ordering.
        const mc = [[L.c3[0], L.c3[1], 51], [F[0], F[1], 51], [F[0], F[1], -147.4]];
        var motors = [];
        for (var i, q in mc)
        {
            const mb = boxX(context, id + ("mo" ~ i), q[2], 96.4, q[0] - 21.8, q[1] - 19.4, 43.6, 38.8);
            const mh = hexX(context, id + ("mh" ~ i), 5.2, q[2] < 0 ? q[2] + 96.4 - 20 : q[2], 20, [[q[0], q[1]]]);
            opBoolean(context, id + ("mb" ~ i), { "targets" : mb, "tools" : mh, "operationType" : BooleanOperationType.SUBTRACTION });
            motors = append(motors, mb);
        }
        look(context, qUnion(motors), "REV-41-1600 motor+gearbox ENVELOPE (placeholder)", color(0.20, 0.45, 0.85));

        const all = qCreatedBy(id, EntityType.BODY);
        opDeleteBodies(context, id + "clean", { "entities" : qSubtraction(all, qBodyType(all, BodyType.SOLID)) });
    }, { sweepAngle : 0 * degree, stage : 0 });
