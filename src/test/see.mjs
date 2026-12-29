// Is the highlighted part of every step really visible from the step's camera? Worked out with rays, nothing is drawn.
//   node test/see.mjs [--job JOB] [--part K/N] [--json OUT.json] [--all]        on a phone-sized screen
// It opens every step and check like a user would, so parts that are off, see-through or held in another position count as they are at that step.
// Listed are only the steps that need a look. --all also prints the good ones with their numbers.
import fs from 'fs'; import { start as open, KEY, AT } from './lib.mjs'; const start = () => open({ w: 480, h: 860, touch: true });
const arg = n => { const i = process.argv.indexOf('--' + n); return i < 0 ? null : process.argv[i + 1]; }, [k, of] = (arg('part') || '0/1').split('/').map(Number);
// what counts as good: enough of the part in the picture, big enough, and enough of it not behind something solid
const LIMITS = { area: 150, share: .35, plenty: 1000, sliver: .13 }; // partly covered is fine when plenty of pixels are clear and it's more than a sliver of the part
const { g, end } = await start(1280, 720, false);
const R = await g.evaluate(async (only, k, of, KEY, AT) => {
  const D = garage.debug, get = async f => (await import(`${AT}data/${f}.js`)).default, C = await get('checks'), J = await get('jobs'), P = await get('parts'), { files } = await import(AT + 'data/areas.js'), { rigs } = await import(AT + 'data/inside.js');
  D.stop(); D.renderer.render = scene => scene.updateMatrixWorld(); // what drawing would have done for the parts that are held or moved
  for (const f in files) if (!rigs[f]) await garage.add(f); // no step works inside the engine or the transmission
  while (!Object.values(D.nodes).every(o => o.meshes.every(m => m.geometry.boundsTree))) await new Promise(r => setTimeout(r, 50));
  const THREE = await import('three'), { ray, camera } = D, narrow = camera.clone(), frustum = new THREE.Frustum(), spent = { step: 0, look: 0 }, v = camera.position.clone(), at = { x: 0, y: 0 }, W = D.renderer.domElement.clientWidth, H = D.renderer.domElement.clientHeight;
  const clear = m => m.material.transparent && m.material.opacity < .5; // window glass hides nothing
  const nameOf = o => { while (o && !D.nodes[o.name]) o = o.parent; return o?.name; };
  // one look at the part as it is right now: how many pixels of it are in the picture, how much of that is not covered, and by what
  function look(id) {
    const own = D.of(id).filter(o => o.visible).flatMap(o => o.meshes), solid = D.solid().filter(m => !clear(m)), mine = new Set(own), lo = [1, 1], hi = [-1, -1];
    for (const m of own) { const p = m.geometry.attributes.position, step = Math.max(1, Math.floor(p.count / 400)); m.updateWorldMatrix(true, false); for (let i = 0; i < p.count; i += step) { v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld).project(camera); if (v.z > 1) continue; for (const [j, q] of [v.x, v.y].entries()) { lo[j] = Math.min(lo[j], q); hi[j] = Math.max(hi[j], q); } } }
    for (const j of [0, 1]) { lo[j] = Math.max(-1, lo[j]); hi[j] = Math.min(1, hi[j]); } if (hi[0] <= lo[0] || hi[1] <= lo[1]) return { area: 0, share: 0, by: [] };
    // only what lies in the part's corner of the picture can cover it
    narrow.copy(camera); narrow.setViewOffset(W, H, (lo[0] + 1) / 2 * W, (1 - hi[1]) / 2 * H, (hi[0] - lo[0]) / 2 * W, (hi[1] - lo[1]) / 2 * H); narrow.updateMatrixWorld();
    frustum.setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(narrow.projectionMatrix, narrow.matrixWorldInverse)); const all = [...new Set([...solid.filter(m => frustum.intersectsObject(m)), ...own])];
    const w = (hi[0] - lo[0]) * W / 2, h = (hi[1] - lo[1]) * H / 2, nx = Math.min(22, Math.max(5, Math.ceil(w / 4))), ny = Math.min(22, Math.max(5, Math.ceil(h / 4))), by = {}; let there = 0, seen = 0;
    for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) {
      at.x = lo[0] + (i + .5) / nx * (hi[0] - lo[0]); at.y = lo[1] + (j + .5) / ny * (hi[1] - lo[1]); ray.setFromCamera(at, camera); ray.firstHitOnly = true;
      if (!ray.intersectObjects(own, false).length) continue; there++; const first = ray.intersectObjects(all, false)[0]; if (mine.has(first.object)) seen++; else { const n = nameOf(first.object); by[n] = (by[n] || 0) + 1; }
    }
    ray.firstHitOnly = false; const cell = w * h / nx / ny; return { area: Math.round(seen * cell), whole: Math.round(there * cell), share: there ? +(seen / there).toFixed(2) : 0, by: Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 2).map(b => b[0]) };
  }
  // the shortest way through the checks to each one, so that what came off on the way is off
  const ways = c => { const way = { [c.start]: [] }, queue = [c.start]; for (const k of queue) { const s = c.steps[k], e = c.ends[k], to = s?.run ? [[null, s.to]] : s ? s.answers.map((a, i) => [i, a[1]]) : [[null, e?.then || e?.after?.no]]; for (const [a, n] of to) if (n && !way[n]) { way[n] = [...way[k], [k, a]]; queue.push(n); } } return way; };
  // the steps: each one once, on every side it is done on
  const T = [], seen = new Set();
  for (const j in J) { if (only && j !== only) continue; for (const side of J[j].sides ? ['driver', 'passenger'] : ['driver']) {
    const set = () => { localStorage[KEY + 'side-' + j] = JSON.stringify(side); }, tail = side === 'passenger' ? ' (passenger)' : '', way = C[j]?.start ? ways(C[j]) : {}; set();
    for (const q in C[j]?.steps || {}) if (C[j].steps[q].ask) T.push([`${j} check ${q}${tail}`, C[j].steps[q], () => { set(); localStorage[KEY + 'check-' + j + (tail && '@passenger')] = JSON.stringify({ path: way[q] || [], at: q }); garage.check(j); }]);
    for (const id of C[j] ? Object.keys(C[j].ends).map(e => j + '/' + e) : [j]) garage.plan(id).steps.forEach((s, i) => { const u = [j, s.proc, s.i, s.side].join(); if (!seen.has(u)) { seen.add(u); T.push([`${id} step ${i + 1}${tail}`, s, () => { set(); for (const t of ['', '@passenger']) localStorage.removeItem(KEY + 'check-' + j + t); garage.guide(id, i); }]); } });
  } }
  const out = [];
  for (let x = k; x < T.length; x += of) { const [name, s, go] = T[x]; if (!s.part) { out.push({ name, none: true }); continue; }
    let t0 = performance.now(); go(); while (!garage.ready()) await new Promise(r => setTimeout(r, 5));
    let best = null; for (const t of [0, 2.6]) { D.set(t); D.set(t); spent.step += performance.now() - t0; t0 = performance.now(); const r = look(s.part); spent.look += performance.now() - t0; t0 = performance.now(); if (!best || r.area * r.share > best.area * best.share) best = r; } // before and while the part moves
    out.push({ name, part: P[s.part].name, id: s.part, do: s.do, ...best }); if (x % 20 < of) await new Promise(r => setTimeout(r)); }
  console.log('ms', JSON.stringify(spent), T.length); return out;
}, arg('job'), k, of, KEY, AT);
await end();
const why = r => r.none ? null : !r.whole ? 'not in the picture' : r.share < (r.area >= LIMITS.plenty ? LIMITS.sliver : LIMITS.share) ? `${Math.round(100 - r.share * 100)} % hidden behind ${r.by.join(' and ')}` : r.area < LIMITS.area ? `too small, ${r.area} pixels` : null;
if (arg('json')) fs.writeFileSync(arg('json'), JSON.stringify(R.map(r => ({ ...r, why: why(r) }))));
const bad = R.filter(why), none = R.filter(r => r.none).length;
console.log(`${R.length} steps and checks: ${R.length - bad.length - none} good, ${bad.length} to look at, ${none} without a part`);
for (const r of process.argv.includes('--all') ? R : bad) console.log(`- ${r.name}: ${r.part || 'no part'}: ${r.none ? 'not checked' : why(r) || `good, ${r.area} pixels, ${Math.round(r.share * 100)} % clear`}`);
