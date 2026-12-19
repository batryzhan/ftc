FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Pulsar FTC #38924 - V3 intake + ball lift (2026-12-17). World frame = belt drivetrain V0.6 frame:
// X right, +Y front, Z up, floor Z 0, millimetres. Front bay X -132..132, Y 50..195 (parts may reach Y 250).
// Concept ("J-drum"):
//   R1  full-width floor roller (motor 1), axis X at (Y 236, Z 17): printed spool + surgical tubing wrap (r 12),
//       ends wound as a left/right helix so side balls run to the centre along a fence. Its top moves rearward:
//       balls climb over it into the J.
//   J   printed PETG quarter pipe, radius 120 about the drum axis O (Y 194.5, Z 120): floor -> vertical back wall
//       at Y 74.5. Both balls ride on it, so their rear surface is always at the wall; at the top NECTAR is on the
//       turret axis (Y 120), POLLEN at Y 110 (inside the 101 bore of T2).
//   D   lift drum (motor 2), concentric with J: hub r 15 (rigid gap to J = 105 >= 95), surgical tubing flaps to r 54.
//       Because D and J are concentric, the flap overlap is constant all the way round:
//       POLLEN 5 mm, NECTAR 25 mm (flaps bend, the ball is barely squeezed).
//   Feed control = run/stop of motor 2: the stopped drum holds the queue, R1 keeps collecting.
// Drives: printed helical gears (mn 1.5, 20 deg helix, functions copied from pulsar_v3_gears.fs).
//   motor 1 26T -> R1 14T (x +0.3): R1 = 1150 * 26/14 = 2136 rpm; motor 2 20T -> D 32T: D = 719 rpm.
// Shafts: REV 5 mm hex in REV-41-1326 through-bore bearings (6 mm plywood / PETG plates, 9 mm seat).
// Frames (PETG): plate X +-(114..120) + blocks bolted to the inner pod plates (X +-132, now tall to Z 182)
//   + strut to the lift side plate + side fence behind R1. Lift side plates 6 mm birch at X +-(47.5..53.5).
// Keep-outs (turret): nothing above Z 177 inside r 64 of (0, 120); base plate Z 182.

const MM = millimeter;
const MN = 1.5;
const BETA = 20;
const BACKLASH = 0.1;

// ---------------- generic helpers ----------------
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

// box between two X values given in any order
function blkX(context is Context, id is Id, xa is number, xb is number, y0 is number, y1 is number, z0 is number, z1 is number) returns Query
{
    return blk(context, id, vector(min(xa, xb), y0, z0), vector(max(xa, xb), y1, z1));
}

function unite(context is Context, id is Id, qs is array) returns Query
{
    if (size(qs) > 1)
        opBoolean(context, id, { "tools" : qUnion(qs), "operationType" : BooleanOperationType.UNION });
    return qUnion(qs);
}

function cut(context is Context, id is Id, target is Query, tools is array)
{
    if (size(tools) > 0)
        opBoolean(context, id, { "targets" : target, "tools" : qUnion(tools), "operationType" : BooleanOperationType.SUBTRACTION });
}

function tag(context is Context, q is Query, name is string, col is Color)
{
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.NAME, "value" : name });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.APPEARANCE, "value" : col });
}

// screw: head on point p (bearing face), shank along unit dir
function screw(context is Context, id is Id, b is box, p is Vector, dir is Vector, L is number, r is number, hr is number, hh is number) returns Query
{
    return unite(context, nid(id, b), [cyl(context, nid(id, b), p - dir * hh, p, hr), cyl(context, nid(id, b), p, p + dir * L, r)]);
}

// REV-41-1326 through-bore bearing: seat r 4.5 through a plate xa..xb, flange r 5.5 x 1 on the xb side, hex bore (r 2.9)
function bearing(context is Context, id is Id, b is box, xa is number, xb is number, y is number, z is number) returns Query
{
    const s = xb > xa ? 1 : -1;
    const q = unite(context, nid(id, b), [cylX(context, nid(id, b), xa, xb, y, z, 4.5), cylX(context, nid(id, b), xb, xb + s, y, z, 5.5)]);
    cut(context, nid(id, b), q, [cylX(context, nid(id, b), xa - s, xb + 2 * s, y, z, 2.9)]);
    return q;
}

// ---------------- helical gears (copied from pulsar_v3_gears.fs) ----------------
function gearPoints(z is number, x is number, rot is number) returns map
{
    const beta = BETA * degree;
    const an = 20 * degree;
    const mt = MN / cos(beta);
    const at = atan(tan(an) / cos(beta));
    const r = z * mt / 2;
    const rb = r * cos(at);
    const ra = r + MN * (1 + x);
    const rf = r - MN * (1.25 - x);
    const s = mt * (PI / 2 + 2 * x * tan(an)) - BACKLASH;
    const psi = s / (2 * r);
    const invAt = tan(at) - at / radian;
    const r0 = max(rb, rf);
    var pts = [];
    const N = 7;
    for (var k = 0; k < z; k += 1)
    {
        const c = 2 * PI * k / z + rot;
        var fl = [];
        for (var i = 0; i <= N; i += 1)
        {
            const rho = r0 + (ra - r0) * i / N;
            const a = acos(min(1, rb / rho));
            fl = append(fl, [rho, psi + invAt - (tan(a) - a / radian)]);
        }
        pts = append(pts, vector(rf * cos((c - fl[0][1]) * radian), rf * sin((c - fl[0][1]) * radian)));
        for (var f in fl)
            pts = append(pts, vector(f[0] * cos((c - f[1]) * radian), f[0] * sin((c - f[1]) * radian)));
        for (var i = N; i >= 0; i -= 1)
            pts = append(pts, vector(fl[i][0] * cos((c + fl[i][1]) * radian), fl[i][0] * sin((c + fl[i][1]) * radian)));
        pts = append(pts, vector(rf * cos((c + fl[0][1]) * radian), rf * sin((c + fl[0][1]) * radian)));
    }
    return { "pts" : pts, "r" : r };
}

function band(context is Context, id is Id, z is number, x is number, cx is number, cy is number, z0 is number, z1 is number, rot is number, hand is number) returns Query
{
    const gp = gearPoints(z, x, 0);
    const twist = hand * (z1 - z0) * tan(BETA * degree) / gp.r;
    var secs = [];
    for (var s = 0; s <= 2; s += 1)
    {
        const a = rot + twist * s / 2;
        const skid = id + ("sk" ~ s);
        const sk = newSketchOnPlane(context, skid, { "sketchPlane" : plane(vector(cx, cy, z0 + (z1 - z0) * s / 2) * millimeter, vector(0, 0, 1), vector(1, 0, 0)) });
        var p2 = [];
        for (var p in gp.pts)
            p2 = append(p2, vector(p[0] * cos(a * radian) - p[1] * sin(a * radian), p[0] * sin(a * radian) + p[1] * cos(a * radian)) * millimeter);
        p2 = append(p2, p2[0]);
        skPolyline(sk, "pl", { "points" : p2 });
        skSolve(sk);
        secs = append(secs, qCreatedBy(skid, EntityType.FACE));
    }
    opLoft(context, id + "loft", { "profileSubqueries" : secs, "bodyType" : ToolBodyType.SOLID });
    opDeleteBodies(context, id + "delsk", { "entities" : qUnion([qCreatedBy(id + "sk0", EntityType.BODY), qCreatedBy(id + "sk1", EntityType.BODY), qCreatedBy(id + "sk2", EntityType.BODY)]) });
    return qCreatedBy(id + "loft", EntityType.BODY);
}

function pitchR(z is number) returns number
{
    return MN * z / cos(BETA * degree) / 2;
}

function shiftOf(z is number) returns number
{
    return z < 17 ? 0.3 : 0;
}

// gear with axis along world X: built in a local frame (local x -> world Y, local y -> world Z, local z -> world X)
// centred on the world axis (Yc, Zc); (dx, dy) = this gear's centre in that frame; xa..xb = world X range.
function gearX(context is Context, id is Id, z is number, x is number, Yc is number, Zc is number, dx is number, dy is number,
    xa is number, xb is number, rot is number, hand is number, boreR is number) returns Query
{
    const q = band(context, id + "g", z, x, dx, dy, xa, xb, rot, hand);
    fCylinder(context, id + "bc", { "bottomCenter" : vector(dx, dy, xa - 1) * MM, "topCenter" : vector(dx, dy, xb + 1) * MM, "radius" : boreR * MM });
    opBoolean(context, id + "bb", { "targets" : q, "tools" : qCreatedBy(id + "bc", EntityType.BODY), "operationType" : BooleanOperationType.SUBTRACTION });
    opTransform(context, id + "tr", { "bodies" : q,
                "transform" : toWorld(coordSystem(vector(0, Yc, Zc) * MM, vector(0, 1, 0), vector(1, 0, 0))) });
    return q;
}

// mating pair: gear 0 at world (Yc, Zc) rot 0, gear 1 snapped into a tooth gap near direction aDeg (in the Y-Z plane,
// 0 = +Y, 90 = +Z). Returns the world centre of gear 1 and its rotation.
function placePair(z0 is number, z1 is number, aDeg is number, Yc is number, Zc is number) returns map
{
    const k = round(aDeg / 360 * z0 - 0.5);
    const th = 2 * PI * (k + 0.5) / z0;
    const a = pitchR(z0) + pitchR(z1);
    return { "dx" : a * cos(th * radian), "dy" : a * sin(th * radian), "Y" : Yc + a * cos(th * radian), "Z" : Zc + a * sin(th * radian),
            "rot" : th + PI, "a" : a, "deg" : th * 180 / PI };
}

annotation { "Feature Type Name" : "Pulsar V3 intake + lift (J-drum)" }
export const pulsarV3Intake = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "J pipe radius (mm)" }
        isReal(definition.pipeR, { (unitless) : [110, 120, 124] } as RealBoundSpec);
        annotation { "Name" : "Back wall Y (ball contact face, mm)" }
        isReal(definition.wallY, { (unitless) : [66, 74.5, 90] } as RealBoundSpec);
        annotation { "Name" : "Drum hub radius (mm)" }
        isReal(definition.hubR, { (unitless) : [8, 15, 25] } as RealBoundSpec);
        annotation { "Name" : "Drum flap tip radius (mm)" }
        isReal(definition.flapR, { (unitless) : [40, 54, 58] } as RealBoundSpec);
        annotation { "Name" : "R1 axis Y (mm)" }
        isReal(definition.r1Y, { (unitless) : [220, 236, 240] } as RealBoundSpec);
        annotation { "Name" : "R1 axis Z (mm)" }
        isReal(definition.r1Z, { (unitless) : [14, 17, 30] } as RealBoundSpec);
        annotation { "Name" : "R1 roller radius incl. tubing (mm)" }
        isReal(definition.r1R, { (unitless) : [9, 12, 16] } as RealBoundSpec);
        annotation { "Name" : "Top limit of chassis parts near the turret (mm)" }
        isReal(definition.topZ, { (unitless) : [170, 177, 177] } as RealBoundSpec);
        annotation { "Name" : "Surgical tubing flaps / wrap" }
        definition.flaps is boolean;
        annotation { "Name" : "Screws" }
        definition.fasteners is boolean;
        annotation { "Name" : "Test balls (NECTAR 91 / POLLEN 71 along the path)" }
        definition.balls is boolean;
        annotation { "Name" : "Keep-out boxes of the chassis / turret (for checking)" }
        definition.keepouts is boolean;
        annotation { "Name" : "Print self-check report" }
        definition.report is boolean;
    }
    {
        const b = new box(0);
        const ply = color(0.85, 0.69, 0.47);
        const blue = color(0.10, 0.36, 0.88);
        const steel = color(0.55, 0.57, 0.60);
        const dark = color(0.13, 0.13, 0.14);
        const black = color(0.08, 0.08, 0.09);
        const yellow = color(0.98, 0.78, 0.10);
        const amber = color(0.90, 0.55, 0.20);
        const white = color(0.92, 0.92, 0.90);
        const X = vector(1, 0, 0);

        const R = definition.pipeR;
        const WY = definition.wallY;
        const OY = WY + R;              // drum axis Y (194.5)
        const OZ = R;                   // drum axis Z (120): J is tangent to the floor
        const TOP = definition.topZ;
        const T = 6;                    // plywood
        const JT = 6;                   // J wall thickness (PETG)
        const SP = 47.5;                // half clear width of the lift (95 mm)
        const R1Y = definition.r1Y;
        const R1Z = definition.r1Z;
        const FX = 114;                 // frame plate inner face |X|
        const polO = function(r, psi) { return [OY - r * sin(psi * degree), OZ - r * cos(psi * degree)]; };

        // gear pairs
        const zD = 32; const zM2 = 20;   // drum / motor 2 (left side, X -113..-101)
        const zR = 14; const zM1 = 26;   // R1 / motor 1 (right side, X 101..113)
        const pD = placePair(zD, zM2, 45, OY, OZ);           // motor 2 in front-up of the drum, clear of the pod plates (Y > 195)
        const pR = placePair(zR, zM1, 115, R1Y, R1Z);        // motor 1 above-behind R1
        const M1 = [pR.Y, pR.Z];
        const M2 = [pD.Y, pD.Z];

        // ================= lift side plates (6 mm birch) =================
        const ballPts = [polO(123, 25), polO(123, 55), polO(123, 85), [WY - 3, TOP - 12]];   // ramp screws (M3)
        const strutP = [163, 92];
        const footP = [75, 52];
        for (var s in [1, -1])
        {
            const side = s > 0 ? "R" : "L";
            const xa = s * SP; const xb = s * (SP + T);
            const q = unite(context, nid(id, b), [blkX(context, nid(id, b), xa, xb, 66, 165, 3, 95),
                        blkX(context, nid(id, b), xa, xb, 66, OY + 30.5, 95, TOP)]);
            var tools = [cylX(context, nid(id, b), xa - s, xb + s, OY, OZ, 4.5)];                     // drum bearing seat
            for (var p in ballPts)
                tools = append(tools, cylX(context, nid(id, b), xa - s, xb + s, p[0], p[1], 1.5));      // M3 ramp screws
            for (var p in [strutP, footP])
            {
                tools = append(tools, cylX(context, nid(id, b), xa - s, xb + s, p[0], p[1], 2.15));     // M4
                tools = append(tools, cylX(context, nid(id, b), xa - s, xa + s * 2.2, p[0], p[1], 4.0)); // head recess (inside face)
            }
            cut(context, nid(id, b), q, tools);
            tag(context, q, "Lift side plate " ~ side ~ " (6 mm birch)", ply);
            tag(context, bearing(context, id, b, xa, xb, OY, OZ), "Bearing drum " ~ side ~ " (REV-41-1326)", steel);
        }

        // ================= J ramp (PETG) =================
        {
            const ann = cylX(context, nid(id, b), -SP, SP, OY, OZ, R + JT);
            cut(context, nid(id, b), ann, [cylX(context, nid(id, b), -SP - 1, SP + 1, OY, OZ, R)]);
            const win = blk(context, nid(id, b), vector(-SP - 1, 60, 3), vector(SP + 1, OY - 10, OZ));
            opBoolean(context, nid(id, b), { "tools" : qUnion([ann, win]), "operationType" : BooleanOperationType.INTERSECTION });
            const wall = blk(context, nid(id, b), vector(-SP, WY - JT, OZ - 1), vector(SP, WY, TOP));
            const J = unite(context, nid(id, b), [ann, win, wall]);
            // M3 self-tap pilots into both edges (screws come through the side plates)
            var pil = [];
            for (var s in [1, -1])
                for (var p in ballPts)
                    pil = append(pil, cylX(context, nid(id, b), s * (SP + 1), s * (SP - 12), p[0], p[1], 1.5));
            cut(context, nid(id, b), J, pil);
            tag(context, J, "J ramp + back wall (PETG, 6 mm, R" ~ R ~ ")", blue);
        }

        // ================= frames L / R (PETG): plate + pod blocks + strut + fence =================
        const podScrews = [[172, 40], [180, 60], [168, 130], [184, 130]];
        for (var s in [1, -1])
        {
            const side = s > 0 ? "R" : "L";
            const xa = s * FX; const xb = s * (FX + T);
            var parts = [blkX(context, nid(id, b), xa, xb, 156, 250, 3, TOP),          // main plate
                    blkX(context, nid(id, b), xb, s * 132, 165, 200, 28, 70),          // lower block on the pod plate
                    blkX(context, nid(id, b), xb, s * 132, 160, 190, 120, 140),        // upper block on the tall pod plate
                    blkX(context, nid(id, b), s * (SP + T), xa, 156, 170, 84, 100),    // strut to the lift side plate
                    blkX(context, nid(id, b), s * (SP + T), s * 99, 212, 218, 3, 95),  // side fence (behind R1)
                    blkX(context, nid(id, b), s * 99, xa, 212, 218, 75, 95)];          // fence -> plate, over the gears
            const q = unite(context, nid(id, b), parts);
            var tools = [cylX(context, nid(id, b), xa - s, xb + s, OY, OZ, 4.5), cylX(context, nid(id, b), xa - s, xb + s, R1Y, R1Z, 4.5)];
            for (var p in podScrews)
                tools = append(tools, cylX(context, nid(id, b), s * 133, s * 118, p[0], p[1], 2.15));
            tools = append(tools, cylX(context, nid(id, b), s * (SP + T - 1), s * (SP + T + 17), strutP[0], strutP[1], 2.15));
            const M = s > 0 ? M1 : M2;
            tools = append(tools, cylX(context, nid(id, b), xa - s, xb + s, M[0], M[1], 7.1));              // motor boss / shaft
            for (var hh in [[8, 8], [8, -8], [-8, 8], [-8, -8]])
            {
                tools = append(tools, cylX(context, nid(id, b), xa - s, xb + s, M[0] + hh[0], M[1] + hh[1], 2.15));
                tools = append(tools, cylX(context, nid(id, b), xa - s, xa + s * 2.2, M[0] + hh[0], M[1] + hh[1], 4.0));
            }
            cut(context, nid(id, b), q, tools);
            tag(context, q, "Intake frame " ~ side ~ " (PETG: plate, pod blocks, strut, fence)", blue);
            tag(context, bearing(context, id, b, xa, xb, OY, OZ), "Bearing drum frame " ~ side ~ " (REV-41-1326)", steel);
            tag(context, bearing(context, id, b, xa, xb, R1Y, R1Z), "Bearing R1 frame " ~ side ~ " (REV-41-1326)", steel);

            // lift foot on the front U-channel (PETG)
            const ft = blkX(context, nid(id, b), s * (SP + T), s * 70, 64, 84, 36, 68);
            cut(context, nid(id, b), ft, [cylX(context, nid(id, b), s * (SP + T - 1), s * (SP + T + 13), footP[0], footP[1], 2.15),
                        cyl(context, nid(id, b), vector(s * 64, 63, 44), vector(s * 64, 85, 44), 2.15),
                        cyl(context, nid(id, b), vector(s * 64, 63, 60), vector(s * 64, 85, 60), 2.15)]);
            tag(context, ft, "Lift foot " ~ side ~ " (PETG, to U-channel F)", blue);
        }

        // ================= drum D (motor 2) =================
        tag(context, cylX(context, nid(id, b), -121, 121, OY, OZ, 2.9), "Drum shaft (REV 5 mm hex, 242 mm)", steel);
        {
            const hub = cylX(context, nid(id, b), -44, 44, OY, OZ, definition.hubR);
            cut(context, nid(id, b), hub, [cylX(context, nid(id, b), -45, 45, OY, OZ, 2.9)]);
            tag(context, hub, "Drum hub (PETG, r " ~ definition.hubR ~ ", 5 mm hex bore)", white);
        }
        if (definition.flaps)
        {
            var fl = [];
            var k = 0;
            for (var xs in [-36, -18, 0, 18, 36])
            {
                for (var a0 in [0, 90, 180, 270])
                {
                    const a = (a0 + (k % 2) * 45) * degree;
                    fl = append(fl, cyl(context, nid(id, b), vector(xs, OY + definition.hubR * cos(a), OZ + definition.hubR * sin(a)),
                                vector(xs, OY + definition.flapR * cos(a), OZ + definition.flapR * sin(a)), 3));
                }
                k += 1;
            }
            tag(context, unite(context, nid(id, b), fl), "Drum flaps (surgical tubing 6 mm, 20 pcs)", amber);
        }
        // drum gear 32T + motor 2 pinion 20T (left, X -113..-101)
        tag(context, gearX(context, nid(id, b), zD, 0, OY, OZ, 0, 0, -113, -101, 0, 1, 2.9), "Drum gear " ~ zD ~ "T helical (PETG, hex bore)", color(0.55, 0.57, 0.60));
        tag(context, gearX(context, nid(id, b), zM2, 0, OY, OZ, pD.dx, pD.dy, -113, -101, pD.rot, -1, 4), "Motor 2 pinion " ~ zM2 ~ "T helical (PETG, 8 mm REX bore)", color(0.55, 0.57, 0.60));

        // ================= R1 floor roller (motor 1) =================
        tag(context, cylX(context, nid(id, b), -121, 121, R1Y, R1Z, 2.9), "R1 shaft (REV 5 mm hex, 242 mm)", steel);
        {
            const sp = cylX(context, nid(id, b), -99, 99, R1Y, R1Z, definition.r1R - 3);
            cut(context, nid(id, b), sp, [cylX(context, nid(id, b), -100, 100, R1Y, R1Z, 2.9)]);
            tag(context, sp, "R1 spool (PETG, 5 mm hex bore)", white);
        }
        if (definition.flaps)
        {
            const w = cylX(context, nid(id, b), -99, 99, R1Y, R1Z, definition.r1R);
            cut(context, nid(id, b), w, [cylX(context, nid(id, b), -100, 100, R1Y, R1Z, definition.r1R - 3)]);
            tag(context, w, "R1 surgical tubing wrap (helix L/R at the ends, straight in the middle)", amber);
        }
        tag(context, gearX(context, nid(id, b), zR, shiftOf(zR), R1Y, R1Z, 0, 0, 101, 113, 0, 1, 2.9), "R1 gear " ~ zR ~ "T helical x+0.3 (PETG, hex bore)", color(0.55, 0.57, 0.60));
        tag(context, gearX(context, nid(id, b), zM1, -shiftOf(zR), R1Y, R1Z, pR.dx, pR.dy, 101, 113, pR.rot, -1, 4), "Motor 1 gear " ~ zM1 ~ "T helical x-0.3 (PETG, 8 mm REX bore)", color(0.55, 0.57, 0.60));

        // ================= motors (envelopes): face on the frame plate outer face, shaft inward =================
        for (var m in [[1, M1, "Motor intake 1 (R1 roller) goBILDA 5203-2402-0005 1150 rpm (envelope)"],
                [-1, M2, "Motor intake 2 (lift drum) goBILDA 5203-2402-0005 1150 rpm (envelope)"]])
        {
            const s = m[0]; const M = m[1];
            const xf = s * (FX + T);
            tag(context, unite(context, nid(id, b), [cylX(context, nid(id, b), xf, xf + s * 107.7, M[0], M[1], 19),
                        cylX(context, nid(id, b), xf - s * 23.5, xf, M[0], M[1], 4)]), m[2], yellow);
        }

        // ================= screws =================
        if (definition.fasteners)
        {
            for (var s in [1, -1])
            {
                const side = s > 0 ? "R" : "L";
                const M = s > 0 ? M1 : M2;
                for (var hh in [[8, 8], [8, -8], [-8, 8], [-8, -8]])
                    tag(context, screw(context, id, b, vector(s * (FX + 2.2), M[0] + hh[0], M[1] + hh[1]), X * s, 10, 2, 3.8, 2.2),
                        "Screw M4x10 button, motor face " ~ side, black);
                for (var p in podScrews)
                    tag(context, screw(context, id, b, vector(s * 138, p[0], p[1]), X * -s, 16, 2, 3.8, 2.2),
                        "Screw M4x16 button, frame -> pod inner plate " ~ side ~ " (nut in block)", black);
                for (var p in [strutP, footP])
                    tag(context, screw(context, id, b, vector(s * (SP + 2.2), p[0], p[1]), X * s, 14, 2, 3.8, 2.2),
                        "Screw M4x14, lift side plate -> " ~ (p == strutP ? "strut " : "foot ") ~ side, black);
                for (var z in [44, 60])
                    tag(context, screw(context, id, b, vector(s * 64, 61.5, z), vector(0, 1, 0), 16, 2, 3.8, 2.2),
                        "Screw M4x16 button, U-channel F -> lift foot " ~ side, black);
                for (var p in ballPts)
                    tag(context, screw(context, id, b, vector(s * (SP + T), p[0], p[1]), X * -s, 12, 1.5, 2.75, 3),
                        "Screw M3x12 self-tap, side plate -> J ramp " ~ side, black);
            }
        }

        // ================= test balls =================
        if (definition.balls)
        {
            const red = color(0.85, 0.15, 0.15);
            const yel = color(1.0, 0.9, 0.2);
            for (var psi in [0, 20, 40, 60, 80, 90])
            {
                const p = polO(R - 46, psi);
                tag(context, fSphereQ(context, nid(id, b), vector(0, p[0], p[1]), 45.5), "BALL NECTAR psi " ~ psi, red);
                const q = polO(R - 36, psi);
                tag(context, fSphereQ(context, nid(id, b), vector(0, q[0], q[1]), 35.5), "BALL POLLEN psi " ~ psi, yel);
            }
            for (var z in [150, 186])
                tag(context, fSphereQ(context, nid(id, b), vector(0, WY + 46, z), 45.5), "BALL NECTAR top z " ~ z, red);
            tag(context, fSphereQ(context, nid(id, b), vector(0, R1Y, R1Z + definition.r1R + 45.5 + 0.5), 45.5), "BALL NECTAR over R1", red);
            tag(context, fSphereQ(context, nid(id, b), vector(0, 290, 45.5), 45.5), "BALL NECTAR in front", red);
        }

        // ================= keep-outs =================
        if (definition.keepouts)
        {
            const grey = color(0.5, 0.5, 0.5);
            for (var f in [1, -1])
            {
                const cy = f * 40;
                const uc = blk(context, nid(id, b), vector(-132, cy - 24, 28), vector(132, cy + 24, 76));
                cut(context, nid(id, b), uc, [blk(context, nid(id, b), vector(-133, cy - 21.5, 27), vector(133, cy + 21.5, 73.5))]);
                tag(context, uc, "KEEPOUT U-channel " ~ (f > 0 ? "F" : "B"), grey);
            }
            tag(context, blk(context, nid(id, b), vector(-110, -110, 76), vector(110, 50, 82)), "KEEPOUT deck", grey);
            for (var s in [1, -1])
            {
                tag(context, unite(context, nid(id, b), [blkX(context, nid(id, b), s * 132, s * 138, -195, 195, 16, 104),
                                blkX(context, nid(id, b), s * 132, s * 138, 50, 195, 103, 182)]), "KEEPOUT inner pod plate " ~ (s > 0 ? "R" : "L"), grey);
                for (var f in [1, -1])
                    tag(context, cylX(context, nid(id, b), s * 160, s * 208, f * 132.5, 52, 52), "KEEPOUT wheel", grey);
            }
            tag(context, unite(context, nid(id, b), [cylZ(context, nid(id, b), 91, 120, 87, 195, 19), cylZ(context, nid(id, b), 91, 120, 87, 107, 25)]), "KEEPOUT turret motor B", grey);
            tag(context, unite(context, nid(id, b), [cylZ(context, nid(id, b), -112.8, 130.6, 104, 212, 19), cylZ(context, nid(id, b), -112.8, 130.6, 104, 124, 25)]), "KEEPOUT turret motor A", grey);
            const bp = cylZ(context, nid(id, b), 0, 120, 182, 188, 160);
            cut(context, nid(id, b), bp, [cylZ(context, nid(id, b), 0, 120, 181, 189, 57.5)]);
            tag(context, bp, "KEEPOUT turret base plate", grey);
            tag(context, cylZ(context, nid(id, b), 0, 120, 177, 182, 64), "KEEPOUT turret entry r64 above Z177", grey);
        }

        if (definition.report)
            report(context, OY, OZ, M1, M2, pD, pR);
    }, { "pipeR" : 120, "wallY" : 74.5, "hubR" : 15, "flapR" : 54, "r1Y" : 236, "r1Z" : 17, "r1R" : 12, "topZ" : 177,
        "flaps" : true, "fasteners" : true, "balls" : false, "keepouts" : false, "report" : false });

function fSphereQ(context is Context, id is Id, c is Vector, r is number) returns Query
{
    fSphere(context, id, { "center" : c * MM, "radius" : r * MM });
    return qCreatedBy(id, EntityType.BODY);
}

// self-check printed to the FeatureScript console
function report(context is Context, OY is number, OZ is number, M1 is array, M2 is array, pD is map, pR is map)
{
    println("DRUM axis Y " ~ OY ~ " Z " ~ OZ ~ "; motor 2 at " ~ toString(M2) ~ " (pair a " ~ pD.a ~ ", " ~ pD.deg ~ " deg)");
    println("MOTOR 1 at " ~ toString(M1) ~ " (pair a " ~ pR.a ~ ", " ~ pR.deg ~ " deg)");
    const all = qAllModifiableSolidBodies();
    const bodies = evaluateQuery(context, all);
    println("BODIES " ~ size(bodies));
    var mine = [];
    for (var q in bodies)
    {
        const nm = getProperty(context, { "entity" : q, "propertyType" : PropertyType.NAME });
        if (!match(nm, "(KEEPOUT|BALL).*").hasMatch)
            mine = append(mine, q);
    }
    const bb = evBox3d(context, { "topology" : qUnion(mine) });
    println("BBOX (own parts) min " ~ toString(bb.minCorner / MM) ~ " max " ~ toString(bb.maxCorner / MM));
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
        if (match(a, "(KEEPOUT|BALL).*").hasMatch && match(t, "(KEEPOUT|BALL).*").hasMatch)
            continue;
        const key = a ~ " X " ~ t;
        if (seen[key] == true || seen[t ~ " X " ~ a] == true)
            continue;
        seen[key] = true;
        println("CLASH " ~ key);
    }
}
