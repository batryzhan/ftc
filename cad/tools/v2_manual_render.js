// Pulsar V2.1 assembly manual - Onshape render runner (run in a signed-in cad.onshape.com tab).
// Needs window.api, D, W and the local CORS server (:8765) serving export/manual/plan.json and accepting
// POST /save/manual/raw/<name>.png.  For every job of plan.json:
//   1. /api/v16 .../modify  suppressionStates: visible instances "false", everything else "true"
//   2. optional relative occurrence transforms (exploded views, turret 135 deg, Garden 132 deg)
//   3. GET .../shadedviews (Shaded with Visible Edges, transparent background) with the exact camera
//   4. undo the transforms
// Works on the TEMPORARY copy of the assembly (plan.man), never on the main assembly.
window.MR = { log: [], done: 0 };
async function apiV(ver, m, p, b) {
  const x = decodeURIComponent((document.cookie.match(/XSRF-TOKEN=([^;]+)/) || [])[1] || '');
  const r = await fetch('/api/' + ver + p, { method: m, headers: { 'Content-Type': 'application/json', 'Accept': 'application/json', 'X-XSRF-TOKEN': x }, body: b ? JSON.stringify(b) : undefined });
  const t = await r.text(); let j; try { j = JSON.parse(t); } catch (e) { j = t; }
  if (!r.ok) throw new Error(r.status + ' ' + t.slice(0, 300));
  return j;
}
window.runManualRenders = async function (filter) {
  const plan = await (await fetch('http://127.0.0.1:8765/export/manual/plan.json?' + Date.now())).json();
  const A = `/assemblies/d/${D}/w/${W}/e/${plan.man}`;
  let prev = null;
  const jobs = plan.jobs.filter(j => !filter || filter.test(j.name));
  MR.total = jobs.length;
  for (const job of jobs) {
    try {
      const vis = new Set(job.visible);
      const key = job.visible.join(',');
      if (key !== prev) {
        const st = {};
        for (const id of plan.all_ids) st[id] = { value: vis.has(id) ? 'false' : 'true' };
        await apiV('v16', 'POST', A + '/modify', { editDescription: 'manual ' + job.name.slice(0, 20), suppressionStates: st });
        prev = key;
      }
      for (const t of job.transforms) await apiV('v16', 'POST', A + '/modify', { editDescription: 'explode', transformDefinitions: [{ occurrences: t.ids.map(id => ({ path: [id] })), transform: t.T, isRelative: true }] });
      const q = `viewMatrix=${job.viewMatrix.join(',')}&outputHeight=${job.H}&outputWidth=${job.W}&pixelSize=${job.pixelSize}&edges=true&useAntiAliasing=true`;
      const r = await apiV('v10', 'GET', A + '/shadedviews?' + q);
      const bin = Uint8Array.from(atob(r.images[0]), c => c.charCodeAt(0));
      await fetch('http://127.0.0.1:8765/save/manual/raw/' + job.name + '.png', { method: 'POST', body: bin });
      for (const t of job.transforms.slice().reverse()) await apiV('v16', 'POST', A + '/modify', { editDescription: 'unexplode', transformDefinitions: [{ occurrences: t.ids.map(id => ({ path: [id] })), transform: t.Tinv, isRelative: true }] });
      MR.log.push(job.name + ' ' + bin.length);
    } catch (e) { MR.log.push('ERR ' + job.name + ' ' + e.message); }
    MR.done++;
    MR.last = job.name;
  }
  MR.finished = true;
  return MR.log.slice(-3);
};

// ---- fast kit pass: single Part Studio parts via parts/.../shadedviews (no assembly regeneration),
//      everything else (COTS, multi-part sets) via the suppression path above.
window.runKitFast = async function () {
  const plan = await (await fetch('http://127.0.0.1:8765/export/manual/plan.json?' + Date.now())).json();
  const A = `/assemblies/d/${D}/w/${W}/e/${plan.man}`;
  const def = await apiV('v10', 'GET', A);
  const byId = {}; def.rootAssembly.instances.forEach(i => byId[i.id] = i);
  const kit = plan.jobs.filter(j => j.name.startsWith('kit_'));
  const slow = [];
  MR.kitlog = [];
  const fast = kit.filter(j => j.visible.length === 1 && byId[j.visible[0]].type === 'Part' && byId[j.visible[0]].elementId === PS);
  for (const j of kit) if (!fast.includes(j)) slow.push(j.name);
  MR.kitTotal = kit.length; MR.kitDone = 0;
  const one = async (job) => {
    const pid = byId[job.visible[0]].partId;
    const vm = job.viewMatrix.slice(); vm[3] = 0; vm[7] = 0;
    const r = await apiV('v10', 'GET', `/parts/d/${D}/w/${W}/e/${PS}/partid/${encodeURIComponent(pid)}/shadedviews?viewMatrix=${vm.join(',')}&outputHeight=${job.H}&outputWidth=${job.W}&pixelSize=0&edges=true&useAntiAliasing=true`);
    const bin = Uint8Array.from(atob(r.images[0]), c => c.charCodeAt(0));
    await fetch('http://127.0.0.1:8765/save/manual/raw/' + job.name + '.png', { method: 'POST', body: bin });
    MR.kitlog.push(job.name + ' fast ' + bin.length); MR.kitDone++;
  };
  for (let k = 0; k < fast.length; k += 4) await Promise.all(fast.slice(k, k + 4).map(j => one(j).catch(e => MR.kitlog.push('ERR ' + j.name + ' ' + e.message))));
  MR.finished = false; MR.log = [];
  await runManualRenders(new RegExp('^(' + slow.join('|') + ')$'));
  MR.kitFastDone = true;
  return slow.length + ' slow / ' + fast.length + ' fast';
};

// ---- helpers kept with the runner: regen with/without manual colours, temp copy, instance table dump
window.regenColors = async function (manual) {
  const src = await (await fetch('http://127.0.0.1:8765/cad/featurescript/pulsar_v2_robot.fs?' + Date.now())).text();
  const cur = await apiV('v10', 'GET', `/featurestudios/d/${D}/w/${W}/e/${FSE}`);
  await apiV('v10', 'POST', `/featurestudios/d/${D}/w/${W}/e/${FSE}`, { contents: src, serializationVersion: cur.serializationVersion, sourceMicroversion: cur.sourceMicroversion, rejectMicroversionSkew: false });
  const els = await apiV('v10', 'GET', `/documents/d/${D}/w/${W}/elements?elementId=${FSE}`); const mv = els[0].microversionId;
  const f = await apiV('v10', 'GET', `/partstudios/d/${D}/w/${W}/e/${PS}/features`); const out = [];
  for (const ft of f.features) {
    if (!ft.namespace || ft.namespace.indexOf(FSE) < 0) continue;
    const feat = JSON.parse(JSON.stringify(ft)); feat.namespace = `e${FSE}::m${mv}`;
    if (ft.featureType == 'pulsarV2Robot') { feat.parameters = feat.parameters.filter(p => p.parameterId != 'manualColors'); feat.parameters.push({ btType: 'BTMParameterBoolean-144', parameterId: 'manualColors', value: !!manual }); }
    const f2 = await apiV('v10', 'GET', `/partstudios/d/${D}/w/${W}/e/${PS}/features`);
    const rr = await apiV('v10', 'POST', `/partstudios/d/${D}/w/${W}/e/${PS}/features/featureid/${feat.featureId}`, { feature: feat, serializationVersion: f2.serializationVersion, sourceMicroversion: f2.sourceMicroversion, rejectMicroversionSkew: false });
    out.push(ft.featureType + ':' + rr.featureState.featureStatus);
  }
  return out.join(',');
};
window.dumpInst = async function (man) {
  const design = await (await fetch('http://127.0.0.1:8765/export/v2/design.json?' + Date.now())).json();
  const a = await apiV('v10', 'GET', `/assemblies/d/${D}/w/${W}/e/${man}`);
  const occ = id => a.rootAssembly.occurrences.find(o => o.path.length == 1 && o.path[0] == id).transform;
  const key = i => i.documentId + '/' + i.elementId + '/' + (i.type === 'Part' ? i.partId : 'ASM');
  const keySrc = s => s.documentId + '/' + s.elementId + '/' + (s.isAssembly ? 'ASM' : s.partId);
  const near = (x, y) => x.every((v, k) => Math.abs(v - y[k]) < 2e-5);
  const used = new Set(); const rows = [];
  for (const i of a.rootAssembly.instances) {
    const T = occ(i.id); let dn = null, grp = null, kind = null;
    if (i.elementId === PS) { dn = i.name.replace(/ <\d+>$/, ''); kind = 'ps'; }
    else if (i.elementId === '421a7c69f3672f617628a1e8') { dn = 'Strafer'; kind = 'strafer'; }
    else {
      let c = design.cots.find((c, ci) => !used.has(ci) && !c.src.isWholePartStudio && keySrc(c.src) === key(i) && near(T, c.T));
      if (c) used.add(design.cots.indexOf(c));
      else c = design.cots.find(c => c.src.isWholePartStudio && c.src.elementId === i.elementId && Math.abs(c.T[3] - T[3]) < 1e-3 && Math.abs(c.T[7] - T[7]) < 1e-3 && Math.abs(c.T[11] - T[11]) < 1e-3);
      if (c) { dn = c.name; grp = c.group; kind = c.kind; }
    }
    rows.push({ id: i.id, name: i.name, type: i.type, dn, kind, grp, T });
  }
  await fetch('http://127.0.0.1:8765/save/manual/instances.json', { method: 'POST', body: JSON.stringify({ man, rows }) });
  return rows.length + ' rows, unmatched ' + rows.filter(r => !r.dn).length;
};
