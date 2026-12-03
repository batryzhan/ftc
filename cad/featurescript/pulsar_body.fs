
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
