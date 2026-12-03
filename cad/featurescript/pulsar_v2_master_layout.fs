FeatureScript 3132;
import(path : "onshape/std/common.fs", version : "3132.0");

// =====================================================================================
//  Team Pulsar — FTC 2026-27 BIOBUZZ — Pulsar Robot V2 (Turret Edition)
//  Stage 1: Master Layout (side + top skeleton) — CENTER-FEED TURRET
//
//  World frame = goBILDA Strafer assembly frame (measured in Stage 0 of V1):
//    X lateral, Y fore-aft (FRONT = -Y), Z up, mecanum axle Z = 0, floor Z = -52.
//  Turret yaw 0 = shooting to the REAR (+Y); hard stops at +/-135 deg, dead zone forward.
//  Mirror of cad/tools/v2_layout.py (same numbers). Millimetres.
// =====================================================================================

// ---- Strafer (measured) ----
const FLOOR_Z = -52;
const WHEEL_R = 52;
const WHEEL_Y = 168;
const WHEEL_X_IN = 188.1;
const WHEEL_X_OUT = 225.9;
const CH_X_IN = 132;
const CH_X_OUT = 180;
const CH_HALF_LEN = 216;
const CH_HALF_H = 24;
const XM_REAR_Y0 = 144;
const XM_REAR_Y1 = 192;
const XM_MID_HALF = 24;

// ---- FTC envelopes ----
const CUBE = 457.2;            // R102/R103
const BUILD = 445;             // CAD target
const R105_LONG = 610;         // 24 in
const R105_H = 736.5;          // 29 in
const REAR_FACE_Y = 222.9;

// ---- POLLEN ----
const BALL_D = 71;
const BALL_TOL_D = 75;

// ---- COTS (from the official REV models, Stage 0) ----
const GECKO_R = 24;            // custom 30A gecko roller OD 48
const FLY_R = 52.05;           // REV-41-1267 measured OD 104.1
const FLY_W = 50;              // two wheels x 25
const HDHEX_D = 38.7;          // REV-41-1301
const HDHEX_L1 = 108;          // REV-41-1301 + one UltraPlanetary cartridge + output
const CORE_HEX_L = 100;        // REV-41-1300 bbox 100 x 37 x 35
const CH_W = 143;              // REV-31-1595 143 x 103 x 29.6
const CH_H = 103;
const CH_T = 29.6;
const BATT_L = 147.3;          // REV-31-1302 147.3 x 90.7 x 23
const BATT_W = 90.7;
const BATT_T = 23;

// ---- turret hardware ----
const DECK_T = 6;
const BEAR_H = 16;             // printed slewing bearing (PETG, 6 mm steel balls)
const TPLATE_T = 6;
const RING_BORE = 94;          // clear bore for the ball (75 corridor)
const RING_RACE_D = 130;       // ball race pitch diameter
const RING_OD = 160;
const GEAR_M = 2;
const GEAR_Z2 = 84;            // ring gear (on the rotor)
const GEAR_Z1 = 24;            // pinion on the REV-41-1300 5 mm hex
const FDM_GAP = 0.25;
const YAW_LIMIT = 135;

const RAMP_BOUNDS = { (degree) : [25, 35, 45] } as AngleBoundSpec;
const YT_BOUNDS = { (millimeter) : [0, 40, 70] } as LengthBoundSpec;
const BEND_BOUNDS = { (millimeter) : [75, 90, 140] } as LengthBoundSpec;
const COMP_BOUNDS = { (millimeter) : [4, 10, 16] } as LengthBoundSpec;
const FCOMP_BOUNDS = { (millimeter) : [4, 8, 14] } as LengthBoundSpec;
const PHI_BOUNDS = { (degree) : [15, 30, 45] } as AngleBoundSpec;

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

function dir(a is ValueWithUnits) returns Vector
{
    return vector(cos(a), sin(a));
}

annotation { "Feature Type Name" : "Pulsar V2 Master Layout",
        "Feature Type Description" : "Stage 1 skeleton for the center-feed turret robot: start cube, R105, Strafer, Pollen path, rollers T1-T6, deck, slewing ring, flywheel + hood, kicker, COTS placement, Robot Signs, switch." }
export const pulsarV2MasterLayout = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Ramp angle" }
        isAngle(definition.rampAngle, RAMP_BOUNDS);

        annotation { "Name" : "Turret axis Y" }
        isLength(definition.turretY, YT_BOUNDS);

        annotation { "Name" : "Bend radius (ball centre)" }
        isLength(definition.bendR, BEND_BOUNDS);

        annotation { "Name" : "Roller compression" }
        isLength(definition.compression, COMP_BOUNDS);

        annotation { "Name" : "Flywheel compression" }
        isLength(definition.flyComp, FCOMP_BOUNDS);

        annotation { "Name" : "Hood wrap angle (exit = 90 - wrap)" }
        isAngle(definition.hoodPhi, PHI_BOUNDS);
    }
    {
        const ra = definition.rampAngle;
        const YT = definition.turretY / millimeter;
        const RBEND = definition.bendR / millimeter;
        const comp = definition.compression / millimeter;
        const br = BALL_D / 2;
        const off = GECKO_R + br - comp;                 // roller axle -> ball centre

        // ---------------- path (side view: u = Y, v = Z) ----------------
        const t = vector(cos(ra), sin(ra));
        const n = vector(-sin(ra), cos(ra));
        const c1 = vector(-190, FLOOR_Z + BALL_D - comp + GECKO_R);
        const foot = c1 - n * off;
        const Cb = vector(YT - RBEND, foot[1] + (RBEND + sin(ra) * (YT - RBEND - foot[0])) / cos(ra));
        const Tl = Cb - n * RBEND;
        const sLine = (Tl[0] - foot[0]) / cos(ra);
        const arcAng = 90 * degree - ra;
        const sArcEnd = sLine + RBEND * (arcAng / radian);

        const pathAt = function(s is number) returns map
            {
                if (s <= sLine)
                    return { "p" : foot + t * s, "t" : t };
                if (s <= sArcEnd)
                {
                    const a = -90 * degree + ra + (s - sLine) / RBEND * radian;
                    return { "p" : Cb + dir(a) * RBEND, "t" : vector(-sin(a), cos(a)) };
                }
                return { "p" : vector(YT, Cb[1] + (s - sArcEnd)), "t" : vector(0, 1) };
            };

        // rollers T1..T4 over the ramp, T5..T6 on the outer side of bend / vertical leg
        var rollers = [];
        for (var k = 0; k < 6; k += 1)
        {
            const q = pathAt(k * 60);
            const nIn = vector(-q.t[1], q.t[0]);
            const sd = k < 4 ? 1 : -1;
            rollers = append(rollers, q.p + nIn * (sd * off));
        }
        const T6 = rollers[5];

        // turret stack
        const deckBot = T6[1] + GECKO_R + 3;
        const deckTop = deckBot + DECK_T;
        const ringTop = deckTop + BEAR_H;
        const plateTop = ringTop + TPLATE_T;
        const Rb = FLY_R + br - definition.flyComp / millimeter;
        const Zf = plateTop + 3 + FLY_R;
        const hoodR = Rb + br;
        const contactStart = Zf - sqrt((FLY_R + br) ^ 2 - Rb ^ 2);
        const staged = deckTop - 8;
        const F = vector(YT + Rb, Zf);
        const phi = definition.hoodPhi;
        const exitBall = F + vector(-cos(phi), sin(phi)) * Rb;
        const exitEl = 90 * degree - phi;

        // ---------------- SIDE sketch on the mid plane X = 0 ----------------
        const side = newSketchOnPlane(context, id + "side", {
                    "sketchPlane" : plane(vector(0, 0, 0) * millimeter, vector(1, 0, 0), vector(0, 1, 0))
                });
        ln(side, "floor", vector(-420, FLOOR_Z), vector(420, FLOOR_Z), false);
        re(side, "cube", vector(-CUBE / 2, FLOOR_Z), vector(CUBE / 2, FLOOR_Z + CUBE), true);
        re(side, "build", vector(-BUILD / 2, FLOOR_Z), vector(BUILD / 2, FLOOR_Z + BUILD), true);
        re(side, "r105", vector(REAR_FACE_Y - R105_LONG, FLOOR_Z), vector(REAR_FACE_Y, FLOOR_Z + R105_H), true);
        re(side, "channel", vector(-CH_HALF_LEN, -CH_HALF_H), vector(CH_HALF_LEN, CH_HALF_H), true);
        re(side, "xmMid", vector(-XM_MID_HALF, -CH_HALF_H), vector(XM_MID_HALF, CH_HALF_H), true);
        re(side, "xmRear", vector(XM_REAR_Y0, -CH_HALF_H), vector(XM_REAR_Y1, CH_HALF_H), true);
        ci(side, "wheelF", vector(-WHEEL_Y, 0), WHEEL_R, true);
        ci(side, "wheelR", vector(WHEEL_Y, 0), WHEEL_R, true);

        // ball centre line + outer wall (ramp) + inner PC guide, as polylines
        const wallOff = BALL_TOL_D / 2 + 1.5;
        var prevC = undefined;
        var prevO = undefined;
        var prevI = undefined;
        const sEnd = sArcEnd + (staged - Cb[1]) + 70;
        const N = 40;
        for (var i = 0; i <= N; i += 1)
        {
            const q = pathAt(sEnd * i / N);
            const nIn = vector(-q.t[1], q.t[0]);
            const pO = q.p - nIn * wallOff;
            const pI = q.p + nIn * wallOff;
            if (prevC != undefined)
            {
                ln(side, "path" ~ i, prevC, q.p, true);
                ln(side, "outer" ~ i, prevO, pO, false);
                if (sEnd * i / N > sLine - 30)
                    ln(side, "inner" ~ i, prevI, pI, false);
            }
            prevC = q.p;
            prevO = pO;
            prevI = pI;
        }
        const lip = foot - n * br;
        ln(side, "lip", vector(lip[0] - 20 / tan(ra), FLOOR_Z + 4), lip, false);

        for (var k = 0; k < 6; k += 1)
        {
            ci(side, "T" ~ (k + 1), rollers[k], GECKO_R, false);
            ci(side, "T" ~ (k + 1) ~ "hex", rollers[k], 2.6, false);
        }

        // magazine (pitch 72 back from the staged ball) -> 5 balls
        const sStaged = sArcEnd + (staged - Cb[1]);
        var nMag = 0;
        var s = sStaged;
        while (s >= 0)
        {
            ci(side, "ball" ~ nMag, pathAt(s).p, br, false);
            s -= BALL_D + 1;
            nMag += 1;
        }
        ci(side, "ballFloor", vector(-250, FLOOR_Z + br), br, false);

        // deck, slewing ring, turret plate
        re(side, "deckF", vector(-95, deckBot), vector(YT - RING_BORE / 2, deckTop), false);
        re(side, "deckR", vector(YT + RING_BORE / 2, deckBot), vector(186, deckTop), false);
        for (var sg in [-1, 1])
        {
            const tag = sg < 0 ? "F" : "R";
            re(side, "stator" ~ tag, vector(YT + sg * RING_BORE / 2, deckTop), vector(YT + sg * RING_OD / 2, ringTop - 4), false);
            re(side, "gear" ~ tag, vector(YT + sg * (RING_OD / 2 - 2), ringTop - 12), vector(YT + sg * GEAR_M * (GEAR_Z2 + 2) / 2, ringTop), false);
            re(side, "tplate" ~ tag, vector(YT + sg * RING_BORE / 2, ringTop), vector(YT + sg * 98, plateTop), false);
            ci(side, "race" ~ tag, vector(YT + sg * RING_RACE_D / 2, deckTop + 8), 3, false);
        }
        ln(side, "turretAxis", vector(YT, FLOOR_Z), vector(YT, FLOOR_Z + 520), true);

        // flywheel, hood (wrap 0..phi), back wall, exit vector, 50/68 window
        ci(side, "fly", F, FLY_R, false);
        ci(side, "flyHex", F, 2.6, false);
        const h0 = F + vector(-1, 0) * (hoodR + 2);
        const h1 = F + vector(-cos(phi), sin(phi)) * (hoodR + 2);
        const hm = F + vector(-cos(phi / 2), sin(phi / 2)) * (hoodR + 2);
        ar(side, "hood", h0, hm, h1, false);
        ln(side, "backWall", vector(YT - br - 2, plateTop), h0, false);
        ci(side, "ballContact", vector(YT, contactStart), br, true);
        ci(side, "ballExit", exitBall, br, false);
        ln(side, "vExit", exitBall, exitBall + dir(exitEl) * 300, false);
        ln(side, "v50", exitBall, exitBall + dir(50 * degree) * 200, true);
        ln(side, "v68", exitBall, exitBall + dir(68 * degree) * 200, true);

        // kicker (REV-41-3334 fixed under the deck), stroke to flywheel contact + 5
        const KP = vector(YT - 85, deckBot - 14);
        const k0 = vector(YT - 6, staged - br - 2);
        const k1 = k0 + vector(6, contactStart + 5 - staged);
        ci(side, "kickPivot", KP, 5, false);
        ln(side, "kick0", KP, k0, false);
        ln(side, "kick1", KP, k1, true);

        // COTS placement boxes (real models are in the V2 assembly; these are layout references)
        re(side, "battery", vector(55, CH_HALF_H + 2), vector(55 + BATT_L, CH_HALF_H + 2 + BATT_T), true);
        re(side, "controlHub", vector(186, 55), vector(186 + CH_T, 55 + CH_H), true);
        re(side, "switchPocket", vector(205, 165), vector(216, 200), true);
        re(side, "coreHex", vector(YT - 18, deckBot - CORE_HEX_L), vector(YT + 18, deckBot), true);

        // Garden scoop: pivot, folded, deployed
        const GP = vector(-212, 70);
        ci(side, "gardenPivot", GP, 5, false);
        ln(side, "gardenFolded", GP, GP + vector(-6, 110), false);
        ln(side, "gardenDeployed", GP, vector(-345, FLOOR_Z + 8), true);
        skSolve(side);

        // ---------------- TOP sketch on the floor plane ----------------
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
                re(top, "wh" ~ tag ~ (fr < 0 ? "F" : "B"), vector(sd * WHEEL_X_IN, fr * WHEEL_Y - WHEEL_R),
                    vector(sd * WHEEL_X_OUT, fr * WHEEL_Y + WHEEL_R), true);
            re(top, "sidePlate" ~ tag, vector(sd * CH_X_OUT, -CH_HALF_LEN + 6), vector(sd * (CH_X_OUT + 6), CH_HALF_LEN - 6), false);
            re(top, "sign" ~ tag, vector(sd * (CH_X_OUT + 6), -88), vector(sd * (CH_X_OUT + 16), 88), false);
            ln(top, "funnelA" ~ tag, vector(sd * 120, -215), vector(sd * 120, -150), false);
            ln(top, "funnelB" ~ tag, vector(sd * 120, -150), vector(sd * 51, -75), false);
            ln(top, "funnelC" ~ tag, vector(sd * 51, -75), vector(sd * 51, YT + 40), false);
        }
        re(top, "xmMid", vector(-CH_X_IN, -XM_MID_HALF), vector(CH_X_IN, XM_MID_HALF), true);
        re(top, "xmRear", vector(-CH_X_IN, XM_REAR_Y0), vector(CH_X_IN, XM_REAR_Y1), true);
        for (var k = 0; k < 6; k += 1)
        {
            const w = rollers[k][0] < -130 ? 240 : 90;
            ln(top, "shaftT" ~ (k + 1), vector(-w / 2, rollers[k][0]), vector(w / 2, rollers[k][0]), false);
        }
        for (var xb in [-76, 0, 76])
            ci(top, "pickup" ~ (xb + 100), vector(xb, -250), br, false);

        // turret: bore, race, gear, sweep circle, stops, shot direction at yaw 0
        const C = vector(0, YT);
        ci(top, "ringBore", C, RING_BORE / 2, false);
        ci(top, "ringRace", C, RING_RACE_D / 2, true);
        ci(top, "ringOD", C, RING_OD / 2, false);
        ci(top, "ringGear", C, GEAR_M * GEAR_Z2 / 2, true);
        const sweepR = 176.9;
        ci(top, "sweep", C, sweepR, true);
        const aStop = 90 * degree + YAW_LIMIT * degree;          // measured from +X, yaw 0 = +Y
        ln(top, "stopL", C, C + dir(aStop) * 130, false);
        ln(top, "stopR", C, C + dir(180 * degree - aStop) * 130, false);
        ln(top, "shot0", C, C + vector(0, 240), true);
        const aGear = GEAR_M * (GEAR_Z1 + GEAR_Z2) / 2 + FDM_GAP;
        ci(top, "pinion", vector(-aGear, YT), GEAR_M * GEAR_Z1 / 2, false);
        re(top, "coreHex", vector(-aGear - 18, YT - 18), vector(-aGear + 18, YT + 18), true);
        // shooter footprint at yaw 0
        re(top, "flywheel", vector(-FLY_W / 2, YT + Rb - FLY_R), vector(FLY_W / 2, YT + Rb + FLY_R), false);
        const plateW = FLY_W / 2 + 6;
        re(top, "shooterPlates", vector(-plateW - 6, YT - br - 10), vector(plateW + 6, YT + Rb + FLY_R + 8), false);
        for (var sd in [-1, 1])
            re(top, "hdhex" ~ (sd < 0 ? "L" : "R"), vector(sd * (plateW + 18), YT + Rb - 45 - HDHEX_D / 2),
                vector(sd * (plateW + 18 + HDHEX_L1), YT + Rb - 45 + HDHEX_D / 2), false);
        // COTS below the deck + inspection items
        re(top, "battery", vector(-BATT_W / 2, 55), vector(BATT_W / 2, 55 + BATT_L), true);
        re(top, "controlHub", vector(-CH_W / 2, 186), vector(CH_W / 2, 216), false);
        re(top, "mainSwitch", vector(105, 204), vector(140, 216), false);
        re(top, "intakeMotor", vector(71, -55), vector(109, 53), true);
        re(top, "kickerServo", vector(56, -30), vector(79, 24), true);
        re(top, "gardenFolded", vector(-170, -224), vector(170, -214), false);
        re(top, "gardenDeployed", vector(-170, -349), vector(170, -337), true);
        skSolve(top);

        // ---------------- report ----------------
        setVariable(context, "v2_deck_h", (deckTop - FLOOR_Z) * millimeter);
        setVariable(context, "v2_fly_axle_h", (Zf - FLOOR_Z) * millimeter);
        setVariable(context, "v2_exit_ball_h", (exitBall[1] - FLOOR_Z) * millimeter);
        setVariable(context, "v2_exit_angle", exitEl);
        setVariable(context, "v2_kick_stroke", (contactStart + 5 - staged) * millimeter);
        setVariable(context, "v2_magazine", nMag);
        setVariable(context, "v2_gear_centre", aGear * millimeter);
        println("PULSAR V2 | T=" ~ toString(rollers) ~ " Cb=" ~ toString(Cb) ~ " deckTop=" ~ deckTop ~ " Zf=" ~ Zf ~ " contact=" ~ contactStart ~ " exit=" ~ toString(exitBall) ~ " mag=" ~ nMag);
    }, { rampAngle : 35 * degree, turretY : 40 * millimeter, bendR : 90 * millimeter, compression : 10 * millimeter,
            flyComp : 8 * millimeter, hoodPhi : 30 * degree });
