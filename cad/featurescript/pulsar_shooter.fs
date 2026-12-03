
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
