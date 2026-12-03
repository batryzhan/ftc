FeatureScript 3132;
import(path : "onshape/std/common.fs", version : "3132.0");

// =====================================================================================
//  Team Pulsar — FTC 2026-27 BIOBUZZ — Stage 1: Master Layout (side + top skeleton)
//
//  World frame = the goBILDA Strafer assembly frame (Stage 0, measured from the model):
//    X = lateral, Y = fore-aft (FRONT = -Y, the open end without a cross-member),
//    Z = up, mecanum axle at Z = 0, floor at Z = -52 (104 mm wheels 3625-xxxx-0104).
//  All values below are millimetres unless stated otherwise.
// =====================================================================================

// ---- Stage 0: Strafer, measured (tight boxes from the Onshape model) ----
const WHEEL_R = 52;            // 104 mm mecanum, measured envelope 108.6 mm (rollers)
const FLOOR_Z = -52;           // floor plane
const WHEEL_Y = 168;           // axle Y = +/-168 -> wheelbase 336
const WHEEL_X_IN = 188.1;      // wheel inner face
const WHEEL_X_OUT = 225.9;     // wheel outer face (overall width 451.8)
const CH_X_IN = 132;           // 1120-0017-0432 side channel inner face
const CH_X_OUT = 180;          // side channel outer face
const CH_HALF_LEN = 216;       // 432 / 2
const CH_HALF_H = 24;          // channel top Z = +24, bottom Z = -24
const XM_REAR_Y0 = 144;        // rear 1120-0010-0264 cross-member Y span
const XM_REAR_Y1 = 192;
const XM_MID_HALF = 24;        // centre cross-member Y = -24..+24

// ---- FTC envelope ----
const CUBE = 457.2;            // rule limit
const BUILD = 445;             // our CAD target

// ---- game piece: POLLEN ----
const BALL_D = 71;
const BALL_TOL_D = 75;

// ---- custom / COTS radii used for the skeleton only ----
const GECKO_R = 24;            // custom 30A gecko wheel, OD 48
const GECKO_W = 22;
const GECKO_PITCH = 30;        // 22 wide + 8 gap
const FLY_R = 45;              // REV-41-1267 90 mm grip wheel
const FLY_COMP = 8;            // ball compression on the flywheel hood (6..10)
const LIP = 4;                 // ramp lip height above the floor
const PLY = 6;
const OUTER_PLATE_X = 180;     // outer plate sits on the side channel, outer face flush at X=180
const INNER_PLATE_X = 114;     // inner plate, ball-side face (channel 228 wide)
const NARROW_HALF = 45;        // top single-file channel, 90 wide
const SWEEP_PIVOT = [-205, 100];

const RAMP_BOUNDS = { (degree) : [20, 35, 50] } as AngleBoundSpec;
const EXIT_BOUNDS = { (degree) : [50, 60, 70] } as AngleBoundSpec;
const COMP_BOUNDS = { (millimeter) : [4, 10, 16] } as LengthBoundSpec;
const FLY_Y_BOUNDS = { (millimeter) : [0, 100, 130] } as LengthBoundSpec;
const REACH_BOUNDS = { (millimeter) : [100, 130, 180] } as LengthBoundSpec;

function mm(p is Vector) returns Vector
{
    return vector(p[0], p[1]) * millimeter;
}

function ln(sk is Sketch, id is string, a is Vector, b is Vector, cons is boolean)
{
    skLineSegment(sk, id, { "start" : mm(a), "end" : mm(b), "construction" : cons });
}

function ci(sk is Sketch, id is string, c is Vector, r is number, cons is boolean)
{
    skCircle(sk, id, { "center" : mm(c), "radius" : r * millimeter, "construction" : cons });
}

function re(sk is Sketch, id is string, a is Vector, b is Vector, cons is boolean)
{
    skRectangle(sk, id, { "firstCorner" : mm(a), "secondCorner" : mm(b), "construction" : cons });
}

function ar(sk is Sketch, id is string, s is Vector, m is Vector, e is Vector, cons is boolean)
{
    skArc(sk, id, { "start" : mm(s), "mid" : mm(m), "end" : mm(e), "construction" : cons });
}

function polar(th is ValueWithUnits) returns Vector
{
    // point on a circle around the flywheel for a ball travelling in direction th
    return vector(sin(th), -cos(th));
}

annotation { "Feature Type Name" : "Pulsar Master Layout",
        "Feature Type Description" : "Stage 1 skeleton: start cube, Strafer, Pollen path, rollers, hood shooter, Garden sweeper." }
export const pulsarMasterLayout = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Ramp angle" }
        isAngle(definition.rampAngle, RAMP_BOUNDS);

        annotation { "Name" : "Shot exit angle" }
        isAngle(definition.exitAngle, EXIT_BOUNDS);

        annotation { "Name" : "Intake compression" }
        isLength(definition.compression, COMP_BOUNDS);

        annotation { "Name" : "Flywheel axle Y" }
        isLength(definition.flywheelY, FLY_Y_BOUNDS);

        annotation { "Name" : "Sweeper reach ahead of intake axle" }
        isLength(definition.sweeperReach, REACH_BOUNDS);
    }
    {
        const ra = definition.rampAngle;
        const ea = definition.exitAngle;
        const comp = definition.compression / millimeter;
        const br = BALL_D / 2;

        // ---------------- path math (side view: u = world Y, v = world Z) ----------------
        const t = vector(cos(ra), sin(ra));          // up-ramp direction (towards the rear)
        const n = vector(-sin(ra), cos(ra));         // ramp normal (up, away from the surface)
        const c1 = vector(-190, FLOOR_Z + BALL_D - comp + GECKO_R);   // intake axle
        const gap = GECKO_R + BALL_D - comp;         // roller axle -> ramp surface (normal)

        // ramp surface starts at the lip height
        const z0 = FLOOR_Z + LIP;
        const R0 = vector(c1[0] + (-gap - n[1] * (z0 - c1[1])) / n[0], z0);
        const R0b = R0 + n * br;                     // ball-centre line origin

        // flywheel + concentric hood
        const Rb = FLY_R + BALL_D - FLY_COMP;        // flywheel axle -> hood surface
        const fy = definition.flywheelY / millimeter;
        const fz = (dot(n, c1) + Rb - gap - n[0] * fy) / n[1];
        const F = vector(fy, fz);
        const E = F + polar(ra) * Rb;                // ramp/hood tangent point
        const X = F + polar(ea) * Rb;                // hood exit edge
        const Eb = F + polar(ra) * (Rb - br);        // ball centre at the hood entry
        const sE = dot(Eb - R0b, t);

        // rollers (all on the same offset from the ramp, so compression is identical)
        const sF1 = dot(c1 - R0b, t);
        const sStore = sE - 50;                      // ball parked by the gate (flywheel contact starts at sE-35)
        const sF3 = sE - 70;                         // feeder roller, clears the flywheel by >3 mm
        const sF2 = (sF1 + sF3) / 2;
        const off = gap - br;
        const c2 = R0b + t * sF2 + n * off;
        const c3 = R0b + t * sF3 + n * off;
        const ballAt = function(q) { return R0b + t * q; };

        // ---------------- SIDE LAYOUT sketch on the mid plane X = 0 ----------------
        const side = newSketchOnPlane(context, id + "side", {
                    "sketchPlane" : plane(vector(0, 0, 0) * millimeter, vector(1, 0, 0), vector(0, 1, 0))
                });

        // floor + start cube + build box
        ln(side, "floor", vector(-420, FLOOR_Z), vector(420, FLOOR_Z), false);
        re(side, "cube", vector(-CUBE / 2, FLOOR_Z), vector(CUBE / 2, FLOOR_Z + CUBE), true);
        re(side, "build", vector(-BUILD / 2, FLOOR_Z), vector(BUILD / 2, FLOOR_Z + BUILD), true);

        // Strafer: side channel, cross-members, wheels
        re(side, "channel", vector(-CH_HALF_LEN, -CH_HALF_H), vector(CH_HALF_LEN, CH_HALF_H), true);
        re(side, "xmMid", vector(-XM_MID_HALF, -CH_HALF_H), vector(XM_MID_HALF, CH_HALF_H), true);
        re(side, "xmRear", vector(XM_REAR_Y0, -CH_HALF_H), vector(XM_REAR_Y1, CH_HALF_H), true);
        ci(side, "wheelF", vector(-WHEEL_Y, 0), WHEEL_R, false);
        ci(side, "wheelR", vector(WHEEL_Y, 0), WHEEL_R, false);

        // ramp lip, ramp, hood arc, hood exit lip
        ln(side, "lip", vector(R0[0] - 12, z0), R0, false);
        ln(side, "ramp", R0, E, false);
        ar(side, "hood", E, F + polar((ra + ea) / 2) * Rb, X, false);
        ln(side, "hoodLip", X, X + vector(cos(ea), sin(ea)) * 40, false);

        // rollers + flywheel + chain centre lines
        ci(side, "r1", c1, GECKO_R, false);
        ci(side, "r2", c2, GECKO_R, false);
        ci(side, "r3", c3, GECKO_R, false);
        ci(side, "fly", F, FLY_R, false);
        ci(side, "r1hex", c1, 2.5, false);
        ci(side, "r2hex", c2, 2.5, false);
        ci(side, "r3hex", c3, 2.5, false);
        ci(side, "flyhex", F, 2.5, false);
        ln(side, "chain12", c1, c2, true);
        ln(side, "chain23", c2, c3, true);

        // indexer gate (servo flap rising through the ramp)
        const sGate = sStore + br + 1;
        const gBase = R0 + t * sGate;
        ln(side, "gate", gBase, gBase + n * 40, false);

        // Pollen along the whole path: floor contact, under the intake, magazine, hood, exit
        const floorC = FLOOR_Z + br;
        const yContact = c1[0] - sqrt((GECKO_R + br) ^ 2 - (c1[1] - floorC) ^ 2);
        ci(side, "bContact", vector(yContact, floorC), br, false);
        ci(side, "bUnder", vector(c1[0], floorC), br, false);
        var k = 0;
        var s = sStore;
        while (s >= sF1 + 20)
        {
            ci(side, "bMag" ~ k, ballAt(s), br, false);
            s -= BALL_D + 1;
            k += 1;
        }
        const magazine = k;
        ci(side, "bStoreTol", ballAt(sStore), BALL_TOL_D / 2, true);
        const bMid = F + polar((ra + ea) / 2) * (Rb - br);
        const bExit = F + polar(ea) * (Rb - br);
        ci(side, "bHood", bMid, br, false);
        ci(side, "bExit", bExit, br, false);
        ci(side, "bExitTol", bExit, BALL_TOL_D / 2, true);

        // launch vectors: nominal + 55/65 deg window
        ln(side, "vExit", bExit, bExit + vector(cos(ea), sin(ea)) * 320, false);
        ln(side, "v55", bExit, bExit + vector(cos(55 * degree), sin(55 * degree)) * 220, true);
        ln(side, "v65", bExit, bExit + vector(cos(65 * degree), sin(65 * degree)) * 220, true);

        // Garden sweeper: pivot, folded arm, deployed arm, tip path, paddle
        const P = vector(SWEEP_PIVOT[0], SWEEP_PIVOT[1]);
        const tip = vector(c1[0] - definition.sweeperReach / millimeter, FLOOR_Z + 55);
        const L = norm(tip - P);
        const aDep = atan2(tip[1] - P[1], tip[0] - P[0]);
        const aDep360 = aDep < 0 * degree ? aDep + 360 * degree : aDep;
        const folded = P + vector(0, L);
        const aMid = (90 * degree + aDep360) / 2;
        ci(side, "pivot", P, 4, false);
        ln(side, "armFolded", P, folded, false);
        ln(side, "armDeployed", P, tip, false);
        ar(side, "tipPath", folded, P + vector(cos(aMid), sin(aMid)) * L, tip, true);
        ci(side, "paddleFolded", folded, 6, false);
        ci(side, "paddleDeployed", tip, 6, false);
        const yGarden = tip[0] + sqrt(br ^ 2 - (55 - br) ^ 2) + 6;
        ci(side, "bGarden", vector(yGarden, floorC), br, false);

        skSolve(side);

        // ---------------- TOP LAYOUT sketch on the floor plane ----------------
        const top = newSketchOnPlane(context, id + "top", {
                    "sketchPlane" : plane(vector(0, 0, FLOOR_Z) * millimeter, vector(0, 0, 1), vector(1, 0, 0))
                });
        re(top, "cube", vector(-CUBE / 2, -CUBE / 2), vector(CUBE / 2, CUBE / 2), true);
        re(top, "build", vector(-BUILD / 2, -BUILD / 2), vector(BUILD / 2, BUILD / 2), true);
        for (var sd in [-1, 1])
        {
            const tag = sd < 0 ? "L" : "R";
            re(top, "ch" ~ tag, vector(sd * CH_X_IN, -CH_HALF_LEN), vector(sd * CH_X_OUT, CH_HALF_LEN), true);
            for (var fr in [-1, 1])
            {
                re(top, "wh" ~ tag ~ (fr < 0 ? "F" : "B"), vector(sd * WHEEL_X_IN, fr * WHEEL_Y - WHEEL_R),
                    vector(sd * WHEEL_X_OUT, fr * WHEEL_Y + WHEEL_R), false);
            }
            re(top, "outer" ~ tag, vector(sd * (OUTER_PLATE_X - PLY), -CH_HALF_LEN), vector(sd * OUTER_PLATE_X, X[0] + 12), false);
            re(top, "inner" ~ tag, vector(sd * INNER_PLATE_X, -CH_HALF_LEN), vector(sd * (INNER_PLATE_X + PLY), c2[0]), false);
            // tapered guide: 228 wide intake -> 90 wide single file before the feeder
            ln(top, "taper" ~ tag, vector(sd * INNER_PLATE_X, c2[0]), vector(sd * NARROW_HALF, c3[0] - 40), false);
            ln(top, "narrow" ~ tag, vector(sd * NARROW_HALF, c3[0] - 40), vector(sd * NARROW_HALF, X[0]), false);
        }
        re(top, "xmMid", vector(-CH_X_IN, -XM_MID_HALF), vector(CH_X_IN, XM_MID_HALF), true);
        re(top, "xmRear", vector(-CH_X_IN, XM_REAR_Y0), vector(CH_X_IN, XM_REAR_Y1), true);

        // gecko rollers: 7 wheels on the intake, 5 on the middle roller, 3 on the feeder
        const rows = [[c1[0], 7, "a"], [c2[0], 5, "b"], [c3[0], 3, "c"]];
        for (var row in rows)
        {
            const nW = row[1];
            for (var i = 0; i < nW; i += 1)
            {
                const xc = (i - (nW - 1) / 2) * GECKO_PITCH;
                re(top, "gw" ~ row[2] ~ i, vector(xc - GECKO_W / 2, row[0] - GECKO_R), vector(xc + GECKO_W / 2, row[0] + GECKO_R), false);
            }
            ln(top, "shaft" ~ row[2], vector(-INNER_PLATE_X - PLY, row[0]), vector(INNER_PLATE_X + PLY, row[0]), true);
        }
        ln(top, "flyShaft", vector(-OUTER_PLATE_X, F[0]), vector(OUTER_PLATE_X, F[0]), true);

        // Pollen in the top view: 3-wide pickup, single file at the top
        for (var xb in [-76, 0, 76])
        {
            ci(top, "tb" ~ (xb + 100), vector(xb, yContact), br, false);
        }
        ci(top, "tbStore", vector(0, ballAt(sStore)[0]), br, false);
        ci(top, "tbExit", vector(0, bExit[0]), br, false);

        // Garden strip (584 x 51) with 4 Pollen + sweeper paddle (folded / deployed)
        re(top, "garden", vector(-292, yGarden - 25.5), vector(292, yGarden + 25.5), true);
        for (var g = 0; g < 4; g += 1)
        {
            ci(top, "gp" ~ g, vector(-219 + g * 146, yGarden), br, false);
        }
        re(top, "paddleDep", vector(-192, tip[0] - 6), vector(192, tip[0] + 6), false);
        ln(top, "paddleFold", vector(-192, P[0]), vector(192, P[0]), true);

        skSolve(top);

        // ---------------- report as variables (visible in the Variable table) ----------------
        setVariable(context, "pl_intake_axle_h", (c1[1] - FLOOR_Z) * millimeter);
        setVariable(context, "pl_ramp_start_y", R0[0] * millimeter);
        setVariable(context, "pl_fly_axle_h", (F[1] - FLOOR_Z) * millimeter);
        setVariable(context, "pl_fly_axle_y", F[0] * millimeter);
        setVariable(context, "pl_exit_ball_h", (bExit[1] - FLOOR_Z) * millimeter);
        setVariable(context, "pl_top_h", (F[1] + FLY_R - FLOOR_Z) * millimeter);
        setVariable(context, "pl_magazine", magazine);
        setVariable(context, "pl_sweeper_rot", aDep360 - 90 * degree);
        setVariable(context, "pl_sweeper_folded_h", (folded[1] + 6 - FLOOR_Z) * millimeter);

        const rampAtXm = R0[1] + (-XM_MID_HALF - R0[0]) * tan(ra);
        println("PULSAR LAYOUT | c1=" ~ toString(c1) ~ " c2=" ~ toString(c2) ~ " c3=" ~ toString(c3) ~ " F=" ~ toString(F));
        println("R0=" ~ toString(R0) ~ " E=" ~ toString(E) ~ " X=" ~ toString(X) ~ " exitBall=" ~ toString(bExit));
        println("magazine=" ~ magazine ~ " pitch12=" ~ norm(c2 - c1) ~ " pitch23=" ~ norm(c3 - c2) ~ " c3-F=" ~ norm(c3 - F));
        println("rampZ@midXM=" ~ rampAtXm ~ " topZ=" ~ (F[1] + FLY_R) ~ " sweepL=" ~ L ~ " foldedTipZ=" ~ folded[1] ~ " rot=" ~ toString(aDep360 - 90 * degree) ~ " yContact=" ~ yContact ~ " yGarden=" ~ yGarden);
    }, { rampAngle : 35 * degree, exitAngle : 60 * degree, compression : 10 * millimeter,
            flywheelY : 100 * millimeter, sweeperReach : 130 * millimeter });
