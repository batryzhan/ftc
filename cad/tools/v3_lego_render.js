// Pulsar V2.4 LEGO manual - Onshape render runner (signed-in cad.onshape.com tab).
// Needs v2_manual_render.js loaded (apiV, regenColors, dumpInst) and window.D, W, PS, ASM, FSE; the local helper on :8765.
//   await legoInstances(MAN)   instance table of the temporary assembly copy (tie spacers renamed by position)
//   legoRun()                  renders every job of export/lego/plan.json that has no PNG yet (safe to restart)
window.LG = { done: 0, total: 0, errors: [], finished: false };
const H8 = 'http://127.0.0.1:8765/';
window.legoInstances = async function (man) {
  await dumpInst(man);
  const data = JSON.parse(await (await fetch(H8 + 'export/manual/instances.json?' + Date.now())).text());
  const a = await apiV('v10', 'GET', `/assemblies/d/${D}/w/${W}/e/${man}`);
  const part = {}; a.rootAssembly.instances.forEach(i => part[i.id] = i.partId);
  let renamed = 0;
  for (const r of data.rows) {
    if (!r.dn || !r.dn.startsWith('Tie spacer')) continue;
    const b = await apiV('v10', 'GET', `/parts/d/${D}/w/${W}/e/${PS}/partid/${encodeURIComponent(part[r.id])}/boundingboxes`);
    const cx = (b.lowX + b.highX) / 2 * 1000;
    r.dn = 'Tie spacer ' + (Math.abs(cx) < 110 ? '60 ' : '67 ') + (cx < 0 ? 'L' : 'R'); renamed++;
  }
  await fetch(H8 + 'save/lego/instances.json', { method: 'POST', body: JSON.stringify(data) });
  return data.rows.length + ' rows, spacers renamed ' + renamed + ', unmatched ' + data.rows.filter(r => !r.dn).length;
};
window.legoRun = async function () {
  const plan = await (await fetch(H8 + 'export/lego/plan.json?' + Date.now())).json();
  const A = `/assemblies/d/${D}/w/${W}/e/${plan.man}`;
  const def = await apiV('v10', 'GET', A);
  const byId = {}; def.rootAssembly.instances.forEach(i => byId[i.id] = i);
  const todo = [];
  for (const j of plan.jobs) { const r = await fetch(H8 + 'export/lego/raw/' + j.name + '.png', { cache: 'no-store' }); if (r.status !== 200) todo.push(j); }
  LG = window.LG = { done: 0, total: todo.length, errors: [], finished: false };
  const save = async (name, b64) => {
    const bin = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
    const s = await fetch(H8 + 'save/lego/raw/' + name + '.png', { method: 'POST', body: bin });
    if (s.status !== 200) throw new Error('save ' + s.status);
  };
  // single Part Studio parts: fast endpoint, no assembly regeneration
  const fast = todo.filter(j => j.thumb && byId[j.visible[0]].type === 'Part' && byId[j.visible[0]].elementId === PS);
  for (let k = 0; k < fast.length; k += 4) await Promise.all(fast.slice(k, k + 4).map(async j => {
    try {
      const pid = byId[j.visible[0]].partId;
      const r = await apiV('v10', 'GET', `/parts/d/${D}/w/${W}/e/${PS}/partid/${encodeURIComponent(pid)}/shadedviews?viewMatrix=${j.viewMatrix.join(',')}&outputHeight=${j.H}&outputWidth=${j.W}&pixelSize=0&edges=true&useAntiAliasing=true`);
      await save(j.name, r.images[0]); LG.done++;
    } catch (e) { LG.errors.push(j.name + ' ' + e.message); }
  }));
  let prev = null;
  for (const job of todo.filter(j => !fast.includes(j))) {
    let ok = false;
    for (let attempt = 0; attempt < 3 && !ok; attempt++) {
      const applied = [];
      try {
        const key = job.visible.join(',');
        if (key !== prev) {
          const vis = new Set(job.visible), st = {};
          for (const id of plan.all_ids) st[id] = { value: vis.has(id) ? 'false' : 'true' };
          await apiV('v16', 'POST', A + '/modify', { editDescription: 'lego ' + job.name, suppressionStates: st });
          prev = key;
        }
        for (const t of job.transforms) { await apiV('v16', 'POST', A + '/modify', { editDescription: 'explode', transformDefinitions: [{ occurrences: t.ids.filter(id => job.visible.includes(id)).map(id => ({ path: [id] })), transform: t.T, isRelative: true }] }); applied.push(t); }
        const q = `viewMatrix=${job.viewMatrix.join(',')}&outputHeight=${job.H}&outputWidth=${job.W}&pixelSize=${job.pixelSize}&edges=true&useAntiAliasing=true`;
        const r = await apiV('v10', 'GET', A + '/shadedviews?' + q);
        await save(job.name, r.images[0]); ok = true;
      } catch (e) { if (attempt === 2) LG.errors.push(job.name + ' ' + e.message); prev = null; await new Promise(res => setTimeout(res, 1500)); }
      // always undo the exploded view
      for (const t of applied.reverse()) await apiV('v16', 'POST', A + '/modify', { editDescription: 'unexplode', transformDefinitions: [{ occurrences: t.ids.filter(id => job.visible.includes(id)).map(id => ({ path: [id] })), transform: t.Tinv, isRelative: true }] });
    }
    if (ok) LG.done++;
    LG.last = job.name;
  }
  LG.finished = true;
  return LG.done + '/' + LG.total;
};
