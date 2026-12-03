// Pulsar V2.1 - rebuild the main assembly from export/v2/design.json (run in a cad.onshape.com tab where
// window.api / D / W / PS / ASM are defined; design.json is fetched from the local CORS server :8765).
//  1. delete the mate groups, 2. delete every Part Studio part instance and re-insert the whole Part Studio,
//  3. reconcile COTS (exact matches kept, moved ones re-placed, missing inserted, obsolete deleted),
//  4. recreate the two fastened mate groups (turret / chassis).
window.RB = { log: [] };
const L = (m) => { RB.log.push(m); RB.last = m; };
const T16 = (o) => o.transform;
const near = (a, b, tol = 2e-5) => a.every((v, i) => Math.abs(v - b[i]) < tol);
function mul(a, b) { const r = new Array(16).fill(0); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (let k = 0; k < 4; k++) r[i * 4 + j] += a[i * 4 + k] * b[k * 4 + j]; return r; }
function inv(m) { // rigid inverse
  const R = [m[0], m[1], m[2], m[4], m[5], m[6], m[8], m[9], m[10]], t = [m[3], m[7], m[11]];
  const Rt = [R[0], R[3], R[6], R[1], R[4], R[7], R[2], R[5], R[8]];
  const ti = [-(Rt[0] * t[0] + Rt[1] * t[1] + Rt[2] * t[2]), -(Rt[3] * t[0] + Rt[4] * t[1] + Rt[5] * t[2]), -(Rt[6] * t[0] + Rt[7] * t[1] + Rt[8] * t[2])];
  return [Rt[0], Rt[1], Rt[2], ti[0], Rt[3], Rt[4], Rt[5], ti[1], Rt[6], Rt[7], Rt[8], ti[2], 0, 0, 0, 1];
}
const A = () => `/assemblies/d/${D}/w/${W}/e/${ASM}`;
async function def() { return api('GET', A() + '?includeMateFeatures=true'); }
function occOf(a, id) { return a.rootAssembly.occurrences.find(o => o.path.length === 1 && o.path[0] === id); }
function key(i) { return i.documentId + '/' + i.elementId + '/' + (i.type === 'Part' ? i.partId : 'ASM'); }
function keySrc(s) { return s.documentId + '/' + s.elementId + '/' + (s.isAssembly ? 'ASM' : s.partId); }

window.rebuildAssembly = async function () {
  const design = await (await fetch('http://127.0.0.1:8765/export/v2/design.json?' + Date.now())).json();
  RB.design = design;
  // ---- 1. mate groups
  const fe = await api('GET', A() + '/features');
  for (const f of fe.features) if (f.featureType === 'mateGroup') { await api('DELETE', A() + '/features/featureid/' + encodeURIComponent(f.featureId)); L('deleted group ' + f.name); }
  // ---- 2. Part Studio parts
  let a = await def();
  const psInst = a.rootAssembly.instances.filter(i => i.elementId === PS);
  // one call (the per-instance DELETE loop took ~15 min)
  if (psInst.length) await apiV('v16', 'POST', A() + '/modify', { editDescription: 'drop PS instances', deleteInstances: psInst.map(i => i.id) });
  L('deleted PS instances ' + psInst.length);
  await api('POST', A() + '/instances', { documentId: D, elementId: PS, isWholePartStudio: true, includePartTypes: ['PARTS'] });
  L('inserted whole Part Studio');
  // ---- 3. COTS (single-instance kinds only; whole-part-studio COTS - Gecko, EH, Core Hex - are unchanged)
  a = await def();
  const singles = design.cots.filter(c => !c.src.isWholePartStudio && c.kind !== 'strafer');
  const pool = {};
  for (const i of a.rootAssembly.instances) { if (i.elementId === PS) continue; (pool[key(i)] = pool[key(i)] || []).push(i); }
  const todo = [], kept = [];
  for (const c of singles) {
    const k = keySrc(c.src); const list = pool[k] || [];
    const idx = list.findIndex(i => near(T16(occOf(a, i.id)), c.T));
    if (idx >= 0) { kept.push([c, list[idx]]); list.splice(idx, 1); } else todo.push(c);
  }
  L('COTS kept ' + kept.length + ', to place ' + todo.length);
  const placed = [];
  for (const c of todo) {
    const k = keySrc(c.src); const list = pool[k] || [];
    let inst = list.shift();
    if (!inst) {
      const body = { documentId: c.src.documentId, elementId: c.src.elementId, isAssembly: !!c.src.isAssembly };
      if (c.src.versionId) body.versionId = c.src.versionId;
      if (!c.src.isAssembly) body.partId = c.src.partId;
      await api('POST', A() + '/instances', body);
      const a2 = await def();
      inst = a2.rootAssembly.instances.filter(i => key(i) === k && !kept.some(kv => kv[1].id === i.id) && !placed.some(p => p[1].id === i.id)).pop();
      a = a2; L('inserted ' + c.name);
    }
    const cur = T16(occOf(a, inst.id));
    const delta = mul(c.T, inv(cur));
    await api('POST', A() + '/occurrencetransforms', { occurrences: [{ path: [inst.id] }], transform: delta, isRelative: true });
    placed.push([c, inst]); L('placed ' + c.name);
  }
  // obsolete instances left in the pool for single-instance kinds
  const singleKeys = new Set(singles.map(c => keySrc(c.src)));
  for (const k of Object.keys(pool)) {
    if (!singleKeys.has(k) && !/b1621/.test(k)) {
      // keys of kinds that vanished completely (e.g. one bracket model) are handled below by name
    }
    for (const i of pool[k]) if (singleKeys.has(k) || /REV-41-1621/.test(i.name)) { await api('DELETE', A() + '/instance/nodeid/' + encodeURIComponent(i.id)); L('deleted obsolete ' + i.name); }
  }
  // ---- 4. groups
  a = await def();
  const groupOfName = {};
  for (const coll of ['plates', 'hexs', 'cyls', 'blocks']) for (const p of design.data[coll]) groupOfName[p.name] = p.group;
  const cotsGroup = {};
  for (const [c, i] of kept.concat(placed)) cotsGroup[i.id] = c.group;
  const turret = [], chassis = [];
  for (const i of a.rootAssembly.instances) {
    let g;
    if (i.elementId === PS) {
      const nm = i.name.replace(/ <\d+>$/, '');
      if (/POLLEN check ball/.test(nm)) continue;
      g = groupOfName[nm] || 'chassis';
    } else {
      g = cotsGroup[i.id];
      if (!g) {   // whole-part-studio COTS (Gecko core + tire, EH, Core Hex): match the placement translation
        const t = T16(occOf(a, i.id));
        const c = design.cots.find(c => c.src.isWholePartStudio && Math.abs(c.T[3] - t[3]) < 1e-3 && Math.abs(c.T[7] - t[7]) < 1e-3 && Math.abs(c.T[11] - t[11]) < 1e-3);
        g = c ? c.group : 'chassis';
      }
    }
    (g === 'turret' ? turret : chassis).push(i.id);
  }
  const fe2 = await api('GET', A() + '/features');
  const mk = (name, ids) => ({ btType: 'BTMMateGroup-65', featureType: 'mateGroup', name, parameters: [{ btType: 'BTMParameterQueryWithOccurrenceList-67', parameterId: 'occurrencesQuery', queries: ids.map(id => ({ btType: 'BTMIndividualOccurrenceQuery-626', path: [id] })) }] });
  let s = fe2;
  for (const [nm, ids] of [['Turret - fastened (rotor, plate, shooter, hood)', turret], ['Chassis - fastened (Strafer + frame + intake + electronics)', chassis]]) {
    const r = await api('POST', A() + '/features', { feature: mk(nm, ids), serializationVersion: s.serializationVersion, sourceMicroversion: s.sourceMicroversion });
    L('group ' + nm + ' (' + ids.length + '): ' + (r.featureState && r.featureState.featureStatus));
    s = await api('GET', A() + '/features');
  }
  RB.done = true;
  return RB.last;
};

// ---- V2.2 helper: whole-Part-Studio COTS (Gecko core+tire, Core Hex, Expansion Hub) are not re-placed by rebuildAssembly().
// Move any such instance that sits within 3 mm of (but not at) its design position, then rebuild both fastened groups
// using dumpInst-style name matching (needs v2_manual_render.js helpers loaded).
window.reconcileWhole = async function () {
  const design = RB.design || await (await fetch('http://127.0.0.1:8765/export/v2/design.json?' + Date.now())).json();
  let a = await def(); const moved = [];
  const occ = id => a.rootAssembly.occurrences.find(o => o.path.length === 1 && o.path[0] === id);
  for (const c of design.cots.filter(c => c.src.isWholePartStudio)) {
    for (const i of a.rootAssembly.instances.filter(i => i.elementId === c.src.elementId)) {
      const t = T16(occ(i.id)); const d = Math.hypot(t[3] - c.T[3], t[7] - c.T[7], t[11] - c.T[11]);
      if (d > 1e-6 && d < 3e-3) {
        const delta = mul(c.T, inv(t));
        await api('POST', A() + '/occurrencetransforms', { occurrences: [{ path: [i.id] }], transform: delta, isRelative: true });
        moved.push(c.name);
      }
    }
  }
  return moved;
};
window.regroup = async function () {
  const rep = await dumpInst(ASM);                       // saves instances.json for the main assembly, returns counts
  const rows = JSON.parse(await (await fetch('http://127.0.0.1:8765/export/manual/instances.json?' + Date.now())).text()).rows;
  const fe = await api('GET', A() + '/features');
  for (const f of fe.features) if (f.featureType === 'mateGroup') await api('DELETE', A() + '/features/featureid/' + encodeURIComponent(f.featureId));
  const turret = rows.filter(r => !/POLLEN check ball/.test(r.dn || '') && (r.kind === 'ps' ? (RB.design.data.plates.concat(RB.design.data.hexs, RB.design.data.cyls, RB.design.data.blocks).find(p => p.name === r.dn) || {}).group === 'turret' : r.grp === 'turret')).map(r => r.id);
  const tset = new Set(turret);
  const chassis = rows.filter(r => !tset.has(r.id) && !/POLLEN check ball/.test(r.dn || '')).map(r => r.id);
  const mk = (name, ids) => ({ btType: 'BTMMateGroup-65', featureType: 'mateGroup', name, parameters: [{ btType: 'BTMParameterQueryWithOccurrenceList-67', parameterId: 'occurrencesQuery', queries: ids.map(id => ({ btType: 'BTMIndividualOccurrenceQuery-626', path: [id] })) }] });
  const out = [];
  for (const [nm, ids] of [['Turret - fastened (rotor, plate, shooter, hood)', turret], ['Chassis - fastened (Strafer + frame + intake + electronics)', chassis]]) {
    const s = await api('GET', A() + '/features');
    const r = await api('POST', A() + '/features', { feature: mk(nm, ids), serializationVersion: s.serializationVersion, sourceMicroversion: s.sourceMicroversion });
    out.push(nm.slice(0, 7) + ' ' + ids.length + ' ' + (r.featureState && r.featureState.featureStatus));
  }
  return rep + ' | ' + out.join(' | ');
};
