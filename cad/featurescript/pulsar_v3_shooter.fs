FeatureScript 3149;
import(path : "onshape/std/common.fs", version : "3149.0");

// Pulsar FTC #38924 - V3 robot SHOOTER on the turret (everything above the T3 deck ring, world Z >= 262), 2026-12-17.
// Onshape: Feature Studio "Pulsar V3 Shooter FS" (doc 28f2c9a4a85c6a4cff247e0b, element eac59c87524b12ebd5f8e867).
// Interfaces: docs/v3-interfaces.md. Turret FS: cad/featurescript/pulsar_v3_gears.fs (gear generator copied from there).
// All bodies in WORLD coordinates, turret at yaw 0: turret axis world (0, 120), turret local Z0 = world Z 200.
// Local frame used below: n = horizontal shooting direction (unit vector, computed), t = along the flywheel axis, z = local Z.
//
// Power: C turret pinion shaft (8 mm REX, vertical, local centre (-41.97, -80.70)) ~3450 rpm no-load.
//   C shaft runs local Z 30..153: supported by the T3 hole (D8.2), a PETG bushing tower on the base ring (Z 62..100)
//   and a PETG bushing boss in the gearbox bracket (Z 134..150). No ball bearings in the kit: printed PETG bushings D8.3,
//   graphite / PTFE grease. Upgrade: 2x goBILDA 1611-0814 (purchase).
// Gear: printed PETG CROSSED HELICAL pair, 90 deg shaft angle, both 12T, both 45 deg helix, same hand, normal module 1.5,
//   pitch D 25.46, centre distance 25.46 + 0.3 (clears tip contact at the face ends: evCollision overlap 0.27 -> 0.06 mm3;
//   phase sweep: 0 deg is best; both-RH and both-LH give the same result), face 12, ratio 1:1.
//   Point contact + high sliding (~6.5 m/s at 3450 rpm): only for low load (steady ~0.06 N*m, start-up <= 0.26 N*m
//   -> <= 20 N tooth force). Grease it; bench-test for wear/heat.
// Flywheel: 2x REV-41-1267 D104.1 x 25 (envelope discs) on a REV 5 mm hex shaft, horizontal, 1:1 -> ~3450 rpm, tip ~18.8 m/s.
//   Shaft bearings: 3x REV-41-1326 Through Bore Bearing (2 in the plywood side plates, 1 in the gearbox bracket).
// Ball path: ball comes vertically out of the turret tube (ID 100) into a 100 x 95 chute (back wall + 2 side plates),
//   the fixed lower hood converges it onto the flywheel, the sprung hood flap wraps it to the exit angle.
//   Launch elevation = 90 - hood end angle (default 50 deg).
// Hood: fixed lower part (gap 80.5 -> 78) + sprung flap on a 5 mm hex pivot (gap 77 -> 61 at 30 deg, 61 to the end).
//   Closed (peg at slot end, rubber band preload): POLLEN 71 -> 10 mm compression. NECTAR 91 pushes the flap open up to
//   the second slot end (15 deg, +15 mm at the exit) -> ~15 mm compression. Fixed gap would give 30 mm for NECTAR (too much).
// Fasteners: SH01 base ring 6x M3x16 through the existing T3 holes into T1 (replace the T3 screws; heads counterbored flush,
//   fit the side plates afterwards); plates -> seats 4x M3 (heads inside the chute, outside the 95 ball path),
//   plates -> chute 6x M3, plate -> gearbox flange 3x M3, 2x M3 band hooks, 2 rubber bands (peg -> hook). Shaft collars:
//   REV-41-1327 on the flywheel shaft ends, goBILDA set-screw collar on the C shaft top (axial thrust from the crossed helicals).
// Nothing electrical on the turret. Envelope: all bodies within local r 142 and below world Z 445 (checked: r < 141, Z 422).
// Collision check (debug parameter): only INTERFERE = the gear pair, 0.056 mm3 (face-end tip contact / loft facets).

const TX = 0;
const TY = 120;
const TZ = 200;
const CPX = -41.97;        // C shaft, turret local
const CPY = -80.70;
const DECK_TOP = 62;       // T3 top, local Z
const R_FLY = 52.05;       // REV-41-1267 D104.1
const W_FLY = 25;
const TUBE_R = 50;         // turret tube ID 100
const CH_W = 47.5;         // chute half width (side plate inner faces): 95 clear for NECTAR 91
const PLY = 6;             // birch plywood
const BACKLASH = 0.1;      // tooth thinning per gear, mm (transverse arc)
const GEAR_L = 12;         // crossed helical face width

// involute transverse profile of a helical gear (copied from pulsar_v3_gears.fs, module / helix as parameters, no shift)
function gearPts(z is number, mn is number, betaDeg is number) returns map
{
    const beta = betaDeg * degree;
    const an = 20 * degree;
    const mt = mn / cos(beta);
    const at = atan(tan(an) / cos(beta));
    const r = z * mt / 2;
    const rb = r * cos(at);
    const ra = r + mn;
    const rf = r - 1.25 * mn;
    const s = mt * PI / 2 - BACKLASH;
    const psi = s / (2 * r);
    const invAt = tan(at) - at / radian;
    const r0 = max(rb, rf);
    var pts = [];
    const N = 7;
    for (var k = 0; k < z; k += 1)
    {
        const c = 2 * PI * k / z;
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

// helical gear at the origin, axis +Z, Z -L/2..L/2; tooth 0 centred at angle rotMid (rad) in the mid plane; hand +1 / -1
function helicalGear(context is Context, id is Id, z is number, mn is number, betaDeg is number, L is number, rotMid is number, hand is number) returns Query
{
    const gp = gearPts(z, mn, betaDeg);
    const twist = hand * L * tan(betaDeg * degree) / gp.r;
    const NS = 6;
    var secs = [];
    var sks = [];
    for (var s = 0; s <= NS; s += 1)
    {
        const a = rotMid - twist / 2 + twist * s / NS;
        const skid = id + ("sk" ~ s);
        const sk = newSketchOnPlane(context, skid, { "sketchPlane" : plane(vector(0, 0, -L / 2 + L * s / NS) * millimeter, vector(0, 0, 1), vector(1, 0, 0)) });
        var p2 = [];
        for (var p in gp.pts)
            p2 = append(p2, vector(p[0] * cos(a * radian) - p[1] * sin(a * radian), p[0] * sin(a * radian) + p[1] * cos(a * radian)) * millimeter);
        p2 = append(p2, p2[0]);
        skPolyline(sk, "pl", { "points" : p2 });
        skSolve(sk);
        secs = append(secs, qCreatedBy(skid, EntityType.FACE));
        sks = append(sks, qCreatedBy(skid, EntityType.BODY));
    }
    opLoft(context, id + "loft", { "profileSubqueries" : secs, "bodyType" : ToolBodyType.SOLID });
    opDeleteBodies(context, id + "delsk", { "entities" : qUnion(sks) });
    return qCreatedBy(id + "loft", EntityType.BODY);
}

function tag(context is Context, q is Query, name is string, col is Color)
{
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.NAME, "value" : name });
    setProperty(context, { "entities" : q, "propertyType" : PropertyType.APPEARANCE, "value" : col });
}

annotation { "Feature Type Name" : "Pulsar V3 shooter (crossed helical, flywheel, sprung hood)" }
export const pulsarV3Shooter = defineFeature(function(context is Context, id is Id, definition is map)
    precondition
    {
        annotation { "Name" : "Crossed helical teeth (both gears)" }
        isInteger(definition.zG, { (unitless) : [8, 12, 30] } as IntegerBoundSpec);
        annotation { "Name" : "Helix angle (deg, both gears)" }
        isReal(definition.betaDeg, { (unitless) : [30, 45, 60] } as RealBoundSpec);
        annotation { "Name" : "Normal module" }
        isReal(definition.mnG, { (unitless) : [0.8, 1.5, 3] } as RealBoundSpec);
        annotation { "Name" : "Flywheel axis above T3 top (mm)" }
        isReal(definition.flyAbove, { (unitless) : [58, 64, 120] } as RealBoundSpec);
        annotation { "Name" : "POLLEN 71 compression, flap closed (mm)" }
        isReal(definition.comp71, { (unitless) : [0, 10, 25] } as RealBoundSpec);
        annotation { "Name" : "Launch elevation (deg)" }
        isReal(definition.launchDeg, { (unitless) : [35, 50, 70] } as RealBoundSpec);
        annotation { "Name" : "Hood flap max opening (deg)" }
        isReal(definition.flapOpenDeg, { (unitless) : [0, 15, 30] } as RealBoundSpec);
        annotation { "Name" : "Extra gear centre distance (mm)" }
        isReal(definition.extraA, { (unitless) : [0, 0.3, 1] } as RealBoundSpec);
        annotation { "Name" : "Flywheel gear phase (deg)" }
        isReal(definition.phaseDeg, { (unitless) : [-180, 0, 180] } as RealBoundSpec);
        annotation { "Name" : "Left-hand pair (default both right-hand)" }
        definition.flipHand is boolean;
        annotation { "Name" : "Print collision report (debug)" }
        definition.collisionReport is boolean;
    }
    {
        const blue = color(0.10, 0.36, 0.88);
        const orange = color(0.95, 0.55, 0.10);
        const white = color(0.92, 0.92, 0.90);
        const steel = color(0.62, 0.64, 0.67);
        const dark = color(0.12, 0.12, 0.13);
        const ply = color(0.85, 0.69, 0.47);

        // ---------- layout ----------
        const R = R_FLY;
        const zF = DECK_TOP + definition.flyAbove;            // flywheel axis, local Z
        const gapP = 71 - definition.comp71;                  // hood gap (flap closed)
        const h = R + gapP / 2;                               // flywheel axis distance from the turret axis along n
        const mt = definition.mnG / cos(definition.betaDeg * degree);
        const rG = definition.zG * mt / 2;
        const aG = 2 * rG + definition.extraA;                // crossed helical centre distance
        const rP = sqrt(CPX * CPX + CPY * CPY);
        // shaft line n.X = h must pass the C axis at distance aG on the ball side: n.P = h - aG
        const phi = atan2(CPY, CPX) + acos((h - aG) / rP);
        const nx = cos(phi);
        const ny = sin(phi);
        const ux = -ny;
        const uy = nx;
        const nW = vector(nx, ny, 0);
        const uW = vector(ux, uy, 0);
        const tG = ux * CPX + uy * CPY;                       // flywheel gear position along the shaft
        const nP = nx * CPX + ny * CPY;
        const sg = tG < 0 ? -1 : 1;                           // gear side
        const W = function(n, t, zl) { return vector(TX + n * nx + t * ux, TY + n * ny + t * uy, TZ + zl) * millimeter; };
        const cylU = function(cid, n, zl, r, t0, t1) {
            fCylinder(context, cid, { "bottomCenter" : W(n, t0, zl), "topCenter" : W(n, t1, zl), "radius" : r * millimeter });
            return qCreatedBy(cid, EntityType.BODY);
        };
        const cylZ = function(cid, n, t, z0, z1, r) {
            fCylinder(context, cid, { "bottomCenter" : W(n, t, z0), "topCenter" : W(n, t, z1), "radius" : r * millimeter });
            return qCreatedBy(cid, EntityType.BODY);
        };
        // extrude a closed (n, z) polygon between t0 and t1
        const prism = function(pid, pts, t0, t1) {
            const sk = newSketchOnPlane(context, pid + "sk", { "sketchPlane" : plane(W(0, t1, 0), -uW, nW) });
            var p2 = [];
            for (var p in pts)
                p2 = append(p2, vector(p[0], p[1]) * millimeter);
            p2 = append(p2, p2[0]);
            skPolyline(sk, "pl", { "points" : p2 });
            skSolve(sk);
            opExtrude(context, pid + "ex", { "entities" : qCreatedBy(pid + "sk", EntityType.FACE), "direction" : -uW,
                        "endBound" : BoundingType.BLIND, "endDepth" : (t1 - t0) * millimeter });
            opDeleteBodies(context, pid + "del", { "entities" : qCreatedBy(pid + "sk", EntityType.BODY) });
            return qCreatedBy(pid + "ex", EntityType.BODY);
        };
        const hexPts = function(n0, z0, af) {
            const rc = af / sqrt(3);
            var p = [];
            for (var k = 0; k < 6; k += 1)
                p = append(p, [n0 + rc * cos(60 * k * degree), z0 + rc * sin(60 * k * degree)]);
            return p;
        };
        const rect = function(n0, z0, n1, z1) { return [[n0, z0], [n1, z0], [n1, z1], [n0, z1]]; };
        const sub = function(sid, target, tools) {
            opBoolean(context, sid, { "targets" : target, "tools" : qUnion(tools), "operationType" : BooleanOperationType.SUBTRACTION });
        };
        const uni = function(uid, qs) {
            opBoolean(context, uid, { "tools" : qUnion(qs), "operationType" : BooleanOperationType.UNION });
        };
        // hood geometry: angle th (deg) around the flywheel axis, measured up from the -n side; rho from the axis
        const hp = function(th, rho) { return [h - rho * cos(th * degree), zF + rho * sin(th * degree)]; };
        const thEnd = 90 - definition.launchDeg;
        const rho0 = h + TUBE_R + 0.05;                       // fixed hood starts tangent to the tube wall line n = -50.05
        const TH_FIX = 11;
        const rhoFix = function(th) { return rho0 - (rho0 - (R + 77)) * th / 15; };
        const rhoFlap = function(th) { return th < 30 ? R + 77 - (77 - gapP) * (th - 15) / 15 : R + gapP; };
        const pivot = hp(15, R + 77 + 9);
        const pegC = hp(thEnd - 4, rhoFlap(thEnd - 4) + 8);
        const rot2 = function(p, c, dDeg) {
            const vx = p[0] - c[0];
            const vz = p[1] - c[1];
            return [c[0] + vx * cos(dDeg * degree) - vz * sin(dDeg * degree), c[1] + vx * sin(dDeg * degree) + vz * cos(dDeg * degree)];
        };
        const hookP = [pegC[0] + 35, pegC[1] - 35];           // rubber band hook (M3 screw in the plate), closing side of the peg

        // ---------- SH01 base ring (PETG) on T3 + front lip + C bushing tower + side plate seats ----------
        var base = [cylZ(id + "br", 0, 0, DECK_TOP, DECK_TOP + 6, 105)];
        base = append(base, prism(id + "lip", rect(TUBE_R + 0.05, DECK_TOP + 6, TUBE_R + 5.05, DECK_TOP + 16), -CH_W + 0.1, CH_W - 0.1));
        base = append(base, cylZ(id + "tw", nP, tG, DECK_TOP, 100, 9));
        const SEAT_Z1 = DECK_TOP + 18;
        for (var s in [-1, 1])
            for (var nr in [[-70, -52], [52, 72]])
                base = append(base, prism(id + ("seat" ~ (s > 0 ? "p" : "m") ~ (nr[0] < 0 ? "b" : "f")), rect(nr[0], DECK_TOP + 6, nr[1], SEAT_Z1),
                            s > 0 ? CH_W + PLY + 0.1 : -(CH_W + PLY + 10.1), s > 0 ? CH_W + PLY + 10.1 : -(CH_W + PLY + 0.1)));
        uni(id + "baseu", base);
        const BASE = qUnion(base);
        var bh = [cylZ(id + "bbore", 0, 0, DECK_TOP - 1, DECK_TOP + 7, TUBE_R), cylZ(id + "bc", nP, tG, DECK_TOP - 1, 101, 4.15)];
        for (var k = 0; k < 6; k += 1)
        {
            const ang = (30 + 60 * k) * degree;
            const hx = 53 * cos(ang);
            const hy = 53 * sin(ang);
            const hn = hx * nx + hy * ny;
            const ht = hx * ux + hy * uy;
            bh = append(bh, cylZ(id + ("bm3" ~ k), hn, ht, DECK_TOP - 1, DECK_TOP + 7, 1.7));        // M3x16 through base + T3 into T1
            bh = append(bh, cylZ(id + ("bcb" ~ k), hn, ht, DECK_TOP + 2.5, DECK_TOP + 6.1, 3.25));  // counterbore, heads flush
        }
        for (var s in [-1, 1])
            for (var sn in [-62, 62])
                bh = append(bh, cylU(id + ("bst" ~ (s > 0 ? "p" : "m") ~ (sn > 0 ? "f" : "b")), sn, DECK_TOP + 12, 1.25,
                            s > 0 ? CH_W + PLY : -(CH_W + PLY + 10.5), s > 0 ? CH_W + PLY + 10.5 : -(CH_W + PLY)));
        sub(id + "bases", BASE, bh);
        tag(context, BASE, "SH01 shooter base ring D210 + C bushing tower + plate seats (PETG)", blue);

        // ---------- SH02/SH03 side plates (6 mm birch) ----------
        const plateOutline = [[-72, DECK_TOP + 6], [100, DECK_TOP + 6], [100, 156], [40, 160], [5, 222], [-72, 222]];
        const chuteHoles = [[-54.05, 80], [-54.05, 115], hp(6, rhoFix(6) + 4)];
        for (var s in [-1, 1])
        {
            const sn = s > 0 ? "R" : "L";
            const t0 = s > 0 ? CH_W : -(CH_W + PLY);
            const t1 = s > 0 ? CH_W + PLY : -CH_W;
            const P = prism(id + ("pl" ~ sn), plateOutline, t0, t1);
            var ph = [cylU(id + ("plb" ~ sn), h, zF, 4.5, t0 - 1, t1 + 1),                           // REV-41-1326 bearing seat
                      prism(id + ("plpv" ~ sn), hexPts(pivot[0], pivot[1], 5.2), t0 - 1, t1 + 1),     // hood pivot (hex, fixed)
                      cylU(id + ("plhk" ~ sn), hookP[0], hookP[1], 1.65, t0 - 1, t1 + 1)];           // band hook M3
            var si = 0;
            for (var d = -0.5; d <= definition.flapOpenDeg + 0.51; d += 1)                           // arc slot for the flap peg
            {
                const q = rot2(pegC, pivot, d);
                ph = append(ph, cylU(id + ("plsl" ~ sn ~ si), q[0], q[1], 2.75, t0 - 1, t1 + 1));
                si += 1;
            }
            var hi = 0;
            for (var c in concatenateArrays([chuteHoles, [[-62, DECK_TOP + 12], [62, DECK_TOP + 12]]]))
            {
                ph = append(ph, cylU(id + ("plh" ~ sn ~ hi), c[0], c[1], 1.65, t0 - 1, t1 + 1));
                hi += 1;
            }
            if (s == sg)
                for (var c in [[93, 106], [93, 146], [48, 146]])
                {
                    ph = append(ph, cylU(id + ("plh" ~ sn ~ hi), c[0], c[1], 1.65, t0 - 1, t1 + 1));
                    hi += 1;
                }
            sub(id + ("pls" ~ sn), P, ph);
            tag(context, P, "SH0" ~ (s > 0 ? "3" : "2") ~ " shooter side plate " ~ sn ~ " (6 mm birch)", ply);
        }

        // ---------- SH04 chute back wall + fixed lower hood (PETG) ----------
        var ch = [[-TUBE_R - 0.05, DECK_TOP + 6], [-TUBE_R - 0.05, zF]];
        for (var th = 1; th <= TH_FIX; th += 1)
            ch = append(ch, hp(th, rhoFix(th)));
        for (var th = TH_FIX; th >= 0; th -= 1)
            ch = append(ch, hp(th, rhoFix(th) + 8));
        ch = append(ch, [-TUBE_R - 8.05, DECK_TOP + 6]);
        const CH = prism(id + "ch", ch, -CH_W + 0.1, CH_W - 0.1);
        var chh = [];
        var ci = 0;
        for (var c in chuteHoles)
            for (var s in [-1, 1])
            {
                chh = append(chh, cylU(id + ("chh" ~ ci), c[0], c[1], 1.25, s > 0 ? CH_W - 12 : -CH_W - 1, s > 0 ? CH_W + 1 : -CH_W + 12));
                ci += 1;
            }
        sub(id + "chs", CH, chh);
        tag(context, CH, "SH04 ball chute back wall + fixed lower hood (PETG)", white);

        // ---------- SH05 sprung hood flap (PETG) + knuckle + 2 pegs ----------
        var fl = [];
        for (var th = 15; th < thEnd; th += 1)
            fl = append(fl, hp(th, rhoFlap(th)));
        fl = append(fl, hp(thEnd, rhoFlap(thEnd)));
        fl = append(fl, hp(thEnd, rhoFlap(thEnd) + 6));
        for (var th = floor(thEnd - 0.001); th >= 15; th -= 1)
            fl = append(fl, hp(th, rhoFlap(th) + 6));
        var flap = [prism(id + "fl", fl, -CH_W + 0.5, CH_W - 0.5), cylU(id + "kn", pivot[0], pivot[1], 6, -CH_W + 0.5, CH_W - 0.5)];
        for (var s in [-1, 1])
            flap = append(flap, cylU(id + ("peg" ~ (s > 0 ? "p" : "m")), pegC[0], pegC[1], 2.5, s > 0 ? CH_W - 1.5 : -(CH_W + PLY + 4.5), s > 0 ? CH_W + PLY + 4.5 : -CH_W + 1.5));
        uni(id + "flu", flap);
        const FL = qUnion(flap);
        sub(id + "fls", FL, [cylU(id + "knb", pivot[0], pivot[1], 3.0, -CH_W, CH_W)]);
        tag(context, FL, "SH05 sprung hood flap + 2 pegs (PETG, rubber band to hook)", white);

        // ---------- SH06 hood pivot pin ----------
        const PV = prism(id + "pv", hexPts(pivot[0], pivot[1], 5.0), -(CH_W + PLY + 3.5), CH_W + PLY + 3.5);
        tag(context, PV, "SH06 hood pivot pin (REV 5 mm hex shaft offcut)", steel);

        // ---------- SH07 flywheel shaft, SH08/09 flywheels, spacers ----------
        const tOut = sg * (CH_W + PLY + 36.5);                 // outboard end (gear side)
        const tIn = -sg * (CH_W + PLY + 3.5);
        const FS = prism(id + "fs", hexPts(h, zF, 5.0), min(tOut, tIn), max(tOut, tIn));
        tag(context, FS, "SH07 flywheel shaft (REV 5 mm hex)", steel);
        for (var s in [-1, 1])
        {
            const F = cylU(id + ("fw" ~ (s > 0 ? "p" : "m")), h, zF, R, s > 0 ? 0.25 : -W_FLY - 0.25, s > 0 ? W_FLY + 0.25 : -0.25);
            sub(id + ("fwb" ~ (s > 0 ? "p" : "m")), F, [prism(id + ("fwh" ~ (s > 0 ? "p" : "m")), hexPts(h, zF, 5.2), -W_FLY - 1, W_FLY + 1)]);
            tag(context, F, "SH0" ~ (s > 0 ? "9" : "8") ~ " REV-41-1267 flywheel D104.1 (disc envelope)", dark);
        }
        const spacer = function(sid, ta, tb, name) {
            const S = cylU(sid + "c", h, zF, 6, min(ta, tb), max(ta, tb));
            sub(sid + "b", S, [prism(sid + "h", hexPts(h, zF, 5.2), min(ta, tb) - 1, max(ta, tb) + 1)]);
            tag(context, S, name, blue);
        };
        spacer(id + "sp1", W_FLY + 0.5, CH_W - 0.2, "SH10 flywheel spacer (PETG)");
        spacer(id + "sp2", -W_FLY - 0.5, -CH_W + 0.2, "SH11 flywheel spacer (PETG)");
        spacer(id + "sp3", sg * (CH_W + PLY + 0.1), tG - sg * (GEAR_L / 2 + 0.1), "SH12 gear spacer inner (PETG)");
        spacer(id + "sp4", tG + sg * (GEAR_L / 2 + 0.1), sg * (CH_W + PLY + 28.4), "SH13 gear spacer outer (PETG)");

        // ---------- crossed helical pair ----------
        const hand = definition.flipHand ? -1 : 1;
        // SH14 on the flywheel shaft: axis = u, tooth centred towards -n (towards the C shaft) in its mid plane
        const G2 = helicalGear(context, id + "g2", definition.zG, definition.mnG, definition.betaDeg, GEAR_L, definition.phaseDeg * PI / 180, hand);
        opTransform(context, id + "g2t", { "bodies" : G2, "transform" : toWorld(coordSystem(W(h, tG, zF), -nW, uW)) });
        sub(id + "g2b", G2, [prism(id + "g2h", hexPts(h, zF, 5.2), tG - GEAR_L, tG + GEAR_L)]);
        tag(context, G2, "SH14 crossed helical gear " ~ definition.zG ~ "T, flywheel shaft (PETG)", orange);
        // SH15 on the C shaft: axis = Z, gap centred towards +n in its mid plane
        const G1 = helicalGear(context, id + "g1", definition.zG, definition.mnG, definition.betaDeg, GEAR_L, phi / radian - PI / definition.zG, hand);
        opTransform(context, id + "g1t", { "bodies" : G1, "transform" : transform(W(nP, tG, zF) - vector(0, 0, 0) * millimeter) });
        sub(id + "g1b", G1, [cylZ(id + "g1h", nP, tG, zF - GEAR_L, zF + GEAR_L, 4.0)]);
        tag(context, G1, "SH15 crossed helical gear " ~ definition.zG ~ "T, C shaft (PETG)", orange);

        // ---------- SH16 C shaft ----------
        const CS = cylZ(id + "cs", nP, tG, 30, zF + 27, 4.0);
        tag(context, CS, "SH16 C shaft 8 mm REX (envelope D8), local Z 30.." ~ (zF + 27), steel);

        // ---------- SH17 gearbox bracket (PETG): outboard bearing wall + top wall with C bushing + flange to the plate ----------
        const tP = sg * (CH_W + PLY + 0.1);                     // plate outer face + 0.1
        const tW0 = sg * (CH_W + PLY + 28.5);
        const tW1 = sg * (CH_W + PLY + 34.5);
        const zTop = zF + 18;
        var gb = [prism(id + "gbw", rect(h - 8.5, zF - 26, 100, zTop + 6), min(tW0, tW1), max(tW0, tW1)),
                  prism(id + "gbt", rect(40, zTop, 100, zTop + 6), min(tP, tW0), max(tP, tW0)),
                  prism(id + "gbf", [[h - 8.5, zF - 26], [100, zF - 26], [100, zTop + 6], [40, zTop + 6], [40, zF + 10], [h - 8.5, zF + 10]],
                            min(tP, sg * (CH_W + PLY + 6)), max(tP, sg * (CH_W + PLY + 6))),
                  cylZ(id + "gbb", nP, tG, zF + 8, zTop, 9)];
        uni(id + "gbu", gb);
        const GB = qUnion(gb);
        var gbh = [cylU(id + "gbh1", h, zF, 4.5, min(tW0, tW1) - 1, max(tW0, tW1) + 1),
                   cylU(id + "gbh2", h, zF, 6.5, min(tP, sg * (CH_W + PLY + 6.5)) - 0.5, max(tP, sg * (CH_W + PLY + 6.5)) + 0.5),
                   cylZ(id + "gbh3", nP, tG, zF + 7, zTop + 7, 4.15)];
        var gi = 0;
        for (var c in [[93, 106], [93, 146], [48, 146]])
        {
            gbh = append(gbh, cylU(id + ("gbs" ~ gi), c[0], c[1], 1.25, min(tP, sg * (CH_W + PLY + 6.5)) - 0.5, max(tP, sg * (CH_W + PLY + 6.5)) + 0.5));
            gi += 1;
        }
        sub(id + "gbs", GB, gbh);
        tag(context, GB, "SH17 crossed-helical gearbox bracket (PETG)", blue);

        // ---------- debug: collisions, envelope, gear overlap ----------
        if (definition.collisionReport)
        {
            println("phi(n) deg = " ~ toString(phi / degree) ~ "  tG = " ~ toString(tG) ~ "  nP = " ~ toString(nP) ~ "  h = " ~ toString(h) ~ "  a = " ~ toString(aG));
            const bodies = evaluateQuery(context, qBodyType(qCreatedBy(id, EntityType.BODY), BodyType.SOLID));
            const all = qUnion(bodies);
            println("bodies: " ~ size(bodies));
            var maxZ = -1000000;
            for (var b in bodies)
            {
                const bb = evBox3d(context, { "topology" : b });
                maxZ = max(maxZ, bb.maxCorner[2] / millimeter);
            }
            println("max world Z = " ~ toString(maxZ));
            const cl = evCollision(context, { "tools" : all, "targets" : all });
            var seen = {};
            for (var c in cl)
            {
                const a = getProperty(context, { "entity" : c.targetBody, "propertyType" : PropertyType.NAME });
                const b = getProperty(context, { "entity" : c.toolBody, "propertyType" : PropertyType.NAME });
                const key = toString(c["type"]) ~ " : " ~ a ~ "  <->  " ~ b;
                const key2 = toString(c["type"]) ~ " : " ~ b ~ "  <->  " ~ a;
                if (a != b && seen[key] == undefined && seen[key2] == undefined)
                {
                    seen[key] = true;
                    println("CLASH " ~ key);
                }
            }
            for (var rr in [142, 141])
            {
                fCylinder(context, id + ("env" ~ rr), { "bottomCenter" : vector(TX, TY, 0) * millimeter, "topCenter" : vector(TX, TY, 600) * millimeter, "radius" : 400 * millimeter });
                fCylinder(context, id + ("envi" ~ rr), { "bottomCenter" : vector(TX, TY, -1) * millimeter, "topCenter" : vector(TX, TY, 601) * millimeter, "radius" : rr * millimeter });
                opBoolean(context, id + ("envs" ~ rr), { "targets" : qCreatedBy(id + ("env" ~ rr), EntityType.BODY), "tools" : qCreatedBy(id + ("envi" ~ rr), EntityType.BODY), "operationType" : BooleanOperationType.SUBTRACTION });
                const ec = evCollision(context, { "tools" : qCreatedBy(id + ("env" ~ rr), EntityType.BODY), "targets" : all });
                println("bodies reaching beyond r " ~ rr ~ ": " ~ size(ec));
                opDeleteBodies(context, id + ("envd" ~ rr), { "entities" : qCreatedBy(id + ("env" ~ rr), EntityType.BODY) });
            }
            opBoolean(context, id + "gchk", { "tools" : qUnion([G1, G2]), "operationType" : BooleanOperationType.INTERSECTION, "keepTools" : true });
            const ov = evaluateQuery(context, qCreatedBy(id + "gchk", EntityType.BODY));
            println("gear overlap volume mm3 = " ~ (size(ov) == 0 ? "0" : toString(evVolume(context, { "entities" : qCreatedBy(id + "gchk", EntityType.BODY) }) / (millimeter ^ 3))));
            if (size(ov) > 0)
                opDeleteBodies(context, id + "gchkd", { "entities" : qCreatedBy(id + "gchk", EntityType.BODY) });
        }
    }, { zG : 12, betaDeg : 45, mnG : 1.5, flyAbove : 64, comp71 : 10, launchDeg : 50, flapOpenDeg : 15, extraA : 0.3, phaseDeg : 0, flipHand : false, collisionReport : false });
