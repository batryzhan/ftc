FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Pulsar FTC #38924 - V3 robot, variant A (passive 360 deg turret, both motors on the chassis), 2026-12-17.
// Helical gears, printed in PETG. Normal module 1.5, normal pressure angle 20 deg, helix 20 deg.
// Involute transverse profile (polyline, 7 points per flank) lofted through 3 twisted sections.
// 14T pinions use profile shift +0.3 and their mating band -0.3 (standard centre distance kept):
// without it the 14T root cuts into the big gear tip (checked with evCollision: 1.5 mm3 overlap -> 0).
// Stack (Z = 0 at the bottom of the yaw gear; turret parts blue, chassis parts orange/grey):
//   T0 base ring on the chassis Z -12..0 (plain PETG bearing, graphite): Y rests on it, the tube skirt turns inside it;
//   T2 retaining ring Z -22..-19 screwed under the tube skirt, below the base plate (turret cannot lift off).
//   T1 = turret tube OD 112 / ID 100 (ball path) Z -19..58 + Y yaw gear 100T Z 0..15; T3 deck ring D210 Z 58..62 screwed on top.
//   B yaw motor pinion 14T, Z 0..15 (motor below).
//   S shooter ring 100T Z 20..44: lower band <- A shooter motor pinion 42T (Z 20..32, motor below),
//     upper band (x -0.3) <- C turret pinion 14T (Z 32..44, shaft up through the T1 flange, drives the flywheel).
//     S bore 144 with an inner lip ID 128 Z 30..34; S rides on printed rollers fixed to T1:
//     3 radial rollers 10x4 on the lip edge (vertical M3 axle, 60/180/300 deg) + 3 pairs of axial rollers 14x6 above / below the lip (0/120/240 deg).
//     Assembly: lower axial rollers + radial rollers on T1 -> slide S down from the top (lip clears pads and rollers by 0.1..0.5 mm)
//     -> upper axial rollers -> T3 deck ring. T1 is one print (tube + Y), S is one print.
//     Rollers turn on steel M3 screws: sliding speed at the screw = 1/5..1/3 of the S speed (kit-only, no ball bearings). Rollers spin 4..6k rpm - test for heat; ball bearings are the upgrade.
// Numbers: cad/tools/v3_calc.py; plan: docs/robot-v3-plan-RU.md.

const MN = 1.5;
const BETA = 20;           // helix angle, deg
const BACKLASH = 0.1;      // tooth thinning per gear, mm (transverse arc)
const TUBE_ID = 100;       // ball path (NECTAR 91 mm)
const TUBE_OD = 112;       // 6 mm wall: room for M3 self-tapping screws
const S_BORE = 144;        // shooter ring bore (100T: root D 155.9)
const LIP_ID = 128;        // inner lip of S, Z 30..34: clamped by the axial rollers
const ROLL_R = 58.9;       // radial roller axle radius: 10 mm roller touches the lip edge (r 64) with 0.1 mm play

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

// one helical band: z teeth, shift x, centre (cx, cy), Z z0..z1, rotation rot at z0, hand +1 / -1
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

function bore(context is Context, id is Id, target is Query, cx is number, cy is number, z0 is number, z1 is number, d is number)
{
    fCylinder(context, id + "c", { "bottomCenter" : vector(cx, cy, z0 - 1) * millimeter, "topCenter" : vector(cx, cy, z1 + 1) * millimeter, "radius" : d / 2 * millimeter });
    opBoolean(context, id + "b", { "targets" : target, "tools" : qCreatedBy(id + "c", EntityType.BODY), "operationType" : BooleanOperationType.SUBTRACTION });
}

function pitchR(z is number) returns number
{
    return MN * z / cos(BETA * degree) / 2;
}

function tag(context is Context, q is Query, name is string, col is Color)
{
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.NAME, "value" : name });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.APPEARANCE, "value" : col });
}

annotation { "Feature Type Name" : "Pulsar V3 turret (helical gears, tube, rollers)" }
export const pulsarV3Gears = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Yaw gear teeth" }
        isInteger(definition.zY, { (unitless) : [40, 100, 200] } as IntegerBoundSpec);
        annotation { "Name" : "Shooter ring teeth" }
        isInteger(definition.zS, { (unitless) : [40, 100, 200] } as IntegerBoundSpec);
        annotation { "Name" : "Shooter motor pinion teeth" }
        isInteger(definition.zA, { (unitless) : [12, 42, 100] } as IntegerBoundSpec);
        annotation { "Name" : "Turret pinion teeth" }
        isInteger(definition.zC, { (unitless) : [12, 14, 60] } as IntegerBoundSpec);
        annotation { "Name" : "Yaw motor pinion teeth" }
        isInteger(definition.zB, { (unitless) : [12, 14, 60] } as IntegerBoundSpec);
    }
    {
        const blue = color(0.10, 0.36, 0.88);
        const orange = color(0.95, 0.55, 0.10);
        const grey = color(0.55, 0.57, 0.60);
        const shift = function(z) { return z < 17 ? 0.3 : 0; };
        // snap a pinion to a tooth gap of the big gear (big gear rot = 0): angle th, pinion tooth points at the centre
        const place = function(zBig, zP, aDeg) {
            const k = round(aDeg / 360 * zBig - 0.5);
            const th = 2 * PI * (k + 0.5) / zBig;
            return { "th" : th, "rot" : th + PI };
        };
        const pol = function(r, aDeg, z) { return vector(r * cos(aDeg * degree), r * sin(aDeg * degree), z); };
        const cyl = function(cid, a, b, r) {
            fCylinder(context, cid, { "bottomCenter" : a * millimeter, "topCenter" : b * millimeter, "radius" : r * millimeter });
            return qCreatedBy(cid, EntityType.BODY);
        };
        const sub = function(sid, target, tools) {
            opBoolean(context, sid, { "targets" : target, "tools" : qUnion(tools), "operationType" : BooleanOperationType.SUBTRACTION });
        };
        const uni = function(uid, qs) {
            opBoolean(context, uid, { "tools" : qUnion(qs), "operationType" : BooleanOperationType.UNION });
        };
        const white = color(0.92, 0.92, 0.90);
        const black = color(0.08, 0.08, 0.09);
        // ---------- T1 turret tube: Y gear Z 0..15 + tube OD 112 / ID 100 (ball path) Z -13..58 + top flange Z 54..58 ----------
        const Y = band(context, id + "Y", definition.zY, -shift(definition.zB), 0, 0, 0, 15, 0, 1);
        const tube = cyl(id + "tube", vector(0, 0, -19), vector(0, 0, 58), TUBE_OD / 2);
        var t1 = [Y, tube];
        // radial-roller pads (vertical M3 axle at r ROLL_R) below and above the lip level, 60 / 180 / 300 deg; all pads stay inside r 63.5 so the lip (ID 128) slides past them
        for (var a in [60, 180, 300])
            for (var zz in [[26, 30], [34, 38]])
                t1 = append(t1, cyl(id + ("rp" ~ a ~ "_" ~ zz[0]), pol(ROLL_R, a, zz[0]), pol(ROLL_R, a, zz[1]), 4.6));
        // axial-roller pads (radial screw support) at 0 / 120 / 240 deg, Z 23 and 41
        for (var a in [0, 120, 240])
            for (var zz in [23, 41])
                t1 = append(t1, cyl(id + ("pad" ~ a ~ "_" ~ zz), pol(TUBE_OD / 2 - 1, a, zz), pol(63.5, a, zz), 5));
        uni(id + "t1u", t1);
        const T1 = qUnion(t1);
        var holes = [cyl(id + "t1bore", vector(0, 0, -20), vector(0, 0, 70), TUBE_ID / 2)];
        for (var k = 0; k < 6; k += 1)
            holes = append(holes, cyl(id + ("fh" ~ k), pol(53, 30 + 60 * k, 50), pol(53, 30 + 60 * k, 59), 1.25));     // M3 self-tap, deck ring T3
        for (var k = 0; k < 4; k += 1)
            holes = append(holes, cyl(id + ("sk" ~ k), pol(53, 45 + 90 * k, -20), pol(53, 45 + 90 * k, -9), 1.25));   // M3 self-tap, retaining ring T2
        for (var a in [60, 180, 300])
        {
            holes = append(holes, cyl(id + ("ah" ~ a), pol(ROLL_R, a, 25), pol(ROLL_R, a, 39), 1.25));                // M3 self-tap, radial roller axle
            holes = append(holes, cyl(id + ("ap" ~ a), pol(ROLL_R, a, 29.7), pol(ROLL_R, a, 34.3), 5.6));             // pocket for the 10 mm roller
        }
        for (var a in [0, 120, 240])
            for (var zz in [23, 41])
                holes = append(holes, cyl(id + ("ph" ~ a ~ "_" ~ zz), pol(TUBE_ID / 2 - 1, a, zz), pol(64, a, zz), 1.25)); // M3 self-tap, axial roller axle
        sub(id + "t1h", T1, holes);
        tag(context, T1, "T1 turret tube + Y yaw gear " ~ definition.zY ~ "T (PETG)", blue);
        // ---------- B yaw pinion ----------
        const pB = place(definition.zY, definition.zB, 0);
        const aB = pitchR(definition.zY) + pitchR(definition.zB);
        const B = band(context, id + "B", definition.zB, shift(definition.zB), aB * cos(pB.th * radian), aB * sin(pB.th * radian), 0, 15, pB.rot, -1);
        bore(context, id + "Bb", B, aB * cos(pB.th * radian), aB * sin(pB.th * radian), 0, 15, 8);
        tag(context, B, "B yaw motor pinion " ~ definition.zB ~ "T (PETG)", grey);
        // ---------- S shooter ring: 2 toothed bands Z 20..44, bore 144, inner lip Z 30..34 ID 128 ----------
        const S1 = band(context, id + "S1", definition.zS, 0, 0, 0, 20, 32, 0, 1);
        const twist12 = 12 * tan(BETA * degree) / pitchR(definition.zS);
        const S2 = band(context, id + "S2", definition.zS, -shift(definition.zC), 0, 0, 32, 44, twist12, 1);
        uni(id + "Su", [S1, S2]);
        const S = qUnion([S1, S2]);
        bore(context, id + "Sb", S, 0, 0, 20, 44, S_BORE);
        const lip = cyl(id + "lip", vector(0, 0, 30), vector(0, 0, 34), S_BORE / 2 + 1);
        sub(id + "lipb", lip, [cyl(id + "lipc", vector(0, 0, 29), vector(0, 0, 35), LIP_ID / 2)]);
        uni(id + "Slu", [S, lip]);
        tag(context, S, "S shooter ring " ~ definition.zS ~ "T, 2 bands + inner lip (PETG)", orange);
        // ---------- A shooter motor pinion ----------
        const pA = place(definition.zS, definition.zA, 175);   // A on the left (world -X) side, clear of the pod plates
        const aA = pitchR(definition.zS) + pitchR(definition.zA);
        const A = band(context, id + "A", definition.zA, 0, aA * cos(pA.th * radian), aA * sin(pA.th * radian), 20, 32, pA.rot, -1);
        bore(context, id + "Ab", A, aA * cos(pA.th * radian), aA * sin(pA.th * radian), 20, 32, 8);
        tag(context, A, "A shooter motor pinion " ~ definition.zA ~ "T (PETG)", grey);
        // ---------- C turret pinion (Z 32..44, orbits with the turret; shaft goes up through the T1 flange) ----------
        const pC = place(definition.zS, definition.zC, 240);
        const aC = pitchR(definition.zS) + pitchR(definition.zC);
        const thC = pC.th + twist12;
        const cC = vector(aC * cos(thC * radian), aC * sin(thC * radian), 0);
        const C = band(context, id + "C", definition.zC, shift(definition.zC), cC[0], cC[1], 32, 44, pC.rot + twist12, -1);
        bore(context, id + "Cb", C, cC[0], cC[1], 32, 44, 8);
        tag(context, C, "C turret pinion " ~ definition.zC ~ "T -> flywheel (PETG)", grey);
        // ---------- T3 turret deck ring D210 Z 58..62, screwed on the tube top after S is in place (6x M3); carries the C shaft ----------
        const T3 = cyl(id + "T3", vector(0, 0, 58), vector(0, 0, 62), 105);
        var t3h = [cyl(id + "T3b", vector(0, 0, 57), vector(0, 0, 63), TUBE_ID / 2), cyl(id + "T3c", vector(cC[0], cC[1], 57), vector(cC[0], cC[1], 63), 4.1)];
        for (var k = 0; k < 6; k += 1)
            t3h = append(t3h, cyl(id + ("T3h" ~ k), pol(53, 30 + 60 * k, 57), pol(53, 30 + 60 * k, 63), 1.6));
        sub(id + "T3s", T3, t3h);
        tag(context, T3, "T3 turret deck ring (PETG, 6x M3 into T1)", blue);
        // ---------- rollers: printed PETG 14 x 6, bore 3.2, on M3 screws (plain bore on a steel screw) ----------
        var rollers = []; var screws = [];
        for (var a in [60, 180, 300])          // radial: vertical axle, 10 x 4 roller rolls on the lip edge (ID 128)
        {
            const r = cyl(id + ("rr" ~ a), pol(ROLL_R, a, 30), pol(ROLL_R, a, 34), 5);
            sub(id + ("rrb" ~ a), r, [cyl(id + ("rrh" ~ a), pol(ROLL_R, a, 29), pol(ROLL_R, a, 35), 1.6)]);
            tag(context, r, "Roller 10x4 radial (PETG, on M3)", white);
            screws = append(screws, cyl(id + ("rs" ~ a), pol(ROLL_R, a, 26), pol(ROLL_R, a, 38), 1.5));
        }
        for (var a in [0, 120, 240])           // axial: radial axle, rolls under / over the lip
            for (var zz in [23, 41])
            {
                const r = cyl(id + ("ar" ~ a ~ "_" ~ zz), pol(64, a, zz), pol(70, a, zz), 7);
                sub(id + ("arb" ~ a ~ "_" ~ zz), r, [cyl(id + ("arh" ~ a ~ "_" ~ zz), pol(63, a, zz), pol(71, a, zz), 1.6)]);
                rollers = append(rollers, r);
                screws = append(screws, cyl(id + ("as" ~ a ~ "_" ~ zz), pol(TUBE_ID / 2 + 0.5, a, zz), pol(71.5, a, zz), 1.5));
            }
        for (var r in rollers)
            tag(context, r, "Roller 14x6 axial (PETG, on M3)", white);
        for (var q in screws)
            tag(context, q, "Screw M3 (roller axle)", black);
        // ---------- T0 base ring on the chassis (plain sliding, graphite) + T2 retaining ring under it ----------
        const T0 = cyl(id + "T0", vector(0, 0, -12), vector(0, 0, 0), 70);
        var t0h = [cyl(id + "T0b", vector(0, 0, -13), vector(0, 0, 1), TUBE_OD / 2 + 0.5)];
        for (var k = 0; k < 6; k += 1)
            t0h = append(t0h, cyl(id + ("T0h" ~ k), pol(64, 60 * k, -13), pol(64, 60 * k, 1), 2.15));               // M4 to the chassis deck
        sub(id + "T0s", T0, t0h);
        tag(context, T0, "T0 turret base ring, chassis (PETG, plain bearing)", orange);
        const T2 = cyl(id + "T2", vector(0, 0, -22), vector(0, 0, -19), 63);
        var t2h = [cyl(id + "T2b", vector(0, 0, -23), vector(0, 0, -18), TUBE_ID / 2 + 0.5)];
        for (var k = 0; k < 4; k += 1)
            t2h = append(t2h, cyl(id + ("T2h" ~ k), pol(53, 45 + 90 * k, -23), pol(53, 45 + 90 * k, -18), 1.6));
        sub(id + "T2s", T2, t2h);
        tag(context, T2, "T2 retaining ring under the base plate (PETG, 4x M3 into T1)", blue);
        // ---------- motors A (shooter) and B (yaw): goBILDA 5203-2402-0005 (5.2:1, 1150 rpm), shaft up, hanging under a printed bracket ----------
        // Motor numbers measured on goBILDA's configurable Onshape model: face -> rear 107.7 mm, shaft 23.5 mm, M4 on a 16 mm square, body ~ D38
        // (envelope here; the real model goes into the assembly). Base plate: 6 mm birch Z -18..-12 under T0.
        const lbox = function(bid, c, th, r0, r1, t0, t1, z0, z1) {
            fCuboid(context, bid, { "corner1" : vector(r0, t0, z0) * millimeter, "corner2" : vector(r1, t1, z1) * millimeter });
            opTransform(context, bid + "t", { "bodies" : qCreatedBy(bid, EntityType.BODY), "transform" : transform(vector(c[0], c[1], 0) * millimeter) * rotationAround(Z_AXIS, th * radian) });
            return qCreatedBy(bid, EntityType.BODY);
        };
        const yellow = color(0.98, 0.78, 0.10);
        const plyCol = color(0.85, 0.69, 0.47);
        var plateCuts = [cyl(id + "bpc", vector(0, 0, -19), vector(0, 0, -11), 57.5)];                     // tube skirt (T2 hangs under the plate)
        for (var k = 0; k < 6; k += 1)
            plateCuts = append(plateCuts, cyl(id + ("bpT0" ~ k), pol(64, 60 * k, -19), pol(64, 60 * k, -11), 2.15)); // T0 M4
        const motors = [["B", aB, pB.th, -5.5], ["A", aA, pA.th, 12]];
        for (var m in motors)
        {
            const nm = m[0]; const rr = m[1]; const th = m[2]; const face = m[3];
            const c = vector(rr * cos(th * radian), rr * sin(th * radian), 0);
            // bracket: top plate 5 mm (motor face screws to its underside), two posts on the outer side, feet on the base plate
            var br = [lbox(id + ("br" ~ nm ~ "top"), c, th, -20, 32, -20, 20, face, face + 5)];
            for (var sgn in [-1, 1])
            {
                br = append(br, lbox(id + ("br" ~ nm ~ "post" ~ (sgn > 0 ? "p" : "n")), c, th, 24, 32, (sgn > 0 ? 12 : -20), (sgn > 0 ? 20 : -12), -12, face));
                br = append(br, lbox(id + ("br" ~ nm ~ "foot" ~ (sgn > 0 ? "p" : "n")), c, th, 22, 40, (sgn > 0 ? 8 : -22), (sgn > 0 ? 22 : -8), -12, -8));
            }
            uni(id + ("bru" ~ nm), br);
            const BR = qUnion(br);
            var bh = [cyl(id + ("brb" ~ nm), vector(c[0], c[1], face - 1), vector(c[0], c[1], face + 6), 7.2)];   // motor face boss + shaft
            for (var hh in [[8, 8], [8, -8], [-8, 8], [-8, -8]])
            {
                const hx = c[0] + hh[0] * cos(th * radian) - hh[1] * sin(th * radian);
                const hy = c[1] + hh[0] * sin(th * radian) + hh[1] * cos(th * radian);
                bh = append(bh, cyl(id + ("brh" ~ nm ~ hh[0] ~ "_" ~ hh[1]), vector(hx, hy, face - 1), vector(hx, hy, face + 6), 2.15));   // M4x10 into the motor face
            }
            for (var sgn in [-1, 1])
            {
                const fx = 34; const fy = sgn * 15;
                const hx = c[0] + fx * cos(th * radian) - fy * sin(th * radian);
                const hy = c[1] + fx * sin(th * radian) + fy * cos(th * radian);
                bh = append(bh, cyl(id + ("brf" ~ nm ~ sgn), vector(hx, hy, -13), vector(hx, hy, -7), 2.15));      // M4 bracket foot -> base plate
                plateCuts = append(plateCuts, cyl(id + ("bpf" ~ nm ~ sgn), vector(hx, hy, -19), vector(hx, hy, -11), 2.15));
            }
            sub(id + ("brs" ~ nm), BR, bh);
            tag(context, BR, "M" ~ nm ~ " motor bracket " ~ (nm == "A" ? "shooter" : "yaw") ~ " (PETG)", grey);
            // motor envelope + hole in the base plate
            const mot = cyl(id + ("mot" ~ nm), vector(c[0], c[1], face - 107.7), vector(c[0], c[1], face), 19);
            const sh = cyl(id + ("msh" ~ nm), vector(c[0], c[1], face), vector(c[0], c[1], face + 23.5), 4);
            uni(id + ("motu" ~ nm), [mot, sh]);
            tag(context, qUnion([mot, sh]), "Motor " ~ nm ~ " goBILDA 5203-2402-0005 1150 rpm (envelope)", yellow);
            plateCuts = append(plateCuts, cyl(id + ("bpm" ~ nm), vector(c[0], c[1], -19), vector(c[0], c[1], -11), 20.5));
        }
        // base plate: X -160..160, local Y -70..130 (world Y 50..250); sits on the top edges of the two tall inner pod plates (world Z 182)
        fCuboid(context, id + "bp", { "corner1" : vector(-160, -70, -18) * millimeter, "corner2" : vector(160, 130, -12) * millimeter });
        const BP = qCreatedBy(id + "bp", EntityType.BODY);
        // 4 printed L-brackets on the OUTER faces of the inner pod plates (world X +-138), world Y 80 / 170, under the base plate
        var lb = [];
        for (var sx in [-1, 1])
            for (var ly in [-40, 50])
            {
                const bid = id + ("lb" ~ (sx > 0 ? "R" : "L") ~ (ly + 100));
                const leg = lbox(bid + "v", vector(0, 0, 0), 0, sx > 0 ? 138 : -143, sx > 0 ? 143 : -138, ly - 10, ly + 10, -34, -18);
                const fl = lbox(bid + "h", vector(0, 0, 0), 0, sx > 0 ? 138 : -156, sx > 0 ? 156 : -138, ly - 10, ly + 10, -23, -18);
                uni(bid + "u", [leg, fl]);
                sub(bid + "s", leg, [cyl(bid + "hv", vector(sx * 131, ly, -27), vector(sx * 144, ly, -27), 2.15),
                                      cyl(bid + "hh", vector(sx * 150, ly, -24), vector(sx * 150, ly, -17), 2.15)]);
                tag(context, leg, "TB base plate bracket " ~ (sx > 0 ? "R" : "L") ~ " (PETG, M4 to pod plate + base plate)", grey);
                plateCuts = append(plateCuts, cyl(bid + "bph", vector(sx * 150, ly, -19), vector(sx * 150, ly, -11), 2.15));
            }
        sub(id + "bps", BP, plateCuts);
        tag(context, BP, "V3 turret base plate 320x200 (6 mm birch)", plyCol);
        // ---------- place everything in the robot (world) frame: turret axis at world (0, 120), local Z0 = world Z 200 ----------
        opTransform(context, id + "world", { "bodies" : qBodyType(qCreatedBy(id, EntityType.BODY), BodyType.SOLID), "transform" : transform(vector(0, 120, 200) * millimeter) });
    }, { zY : 100, zS : 100, zA : 42, zC : 14, zB : 14 });
