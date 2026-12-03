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
