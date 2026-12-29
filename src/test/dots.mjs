// Does the label's dot lie on a visible spot of its part in every step? Lists the steps where it is more than 10 pixels beside one. Same options as see.mjs.
//   node test/dots.mjs [--job JOB] [--part K/N] [--json OUT.json] [--all]        on a phone-sized screen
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
  const THREE = await import('three'), { ray, camera } = D, narrow = camera.clone(), frustum = new THREE.Frustum(), spent = { step: 0, look: 0 }, v = camera.position.clone(), at = { x: 0, y: 0 }; let W = 1, H = 1;
  const clear = m => m.material.transparent && m.material.opacity < .5; // window glass hides nothing
  const nameOf = o => { while (o && !D.nodes[o.name]) o = o.parent; return o?.name; };
  // how far beside a visible spot of the part the dot is, in pixels, and the best spot for it in the car's own coordinates
  const dot = document.getElementById('dot'), rest = new Map(); for (const n in D.nodes) for (const m of D.nodes[n].meshes) { m.updateWorldMatrix(true, false); rest.set(m, m.matrixWorld.clone()); }
  function look(id) {
    W = D.renderer.domElement.clientWidth; H = D.renderer.domElement.clientHeight; // the picture is lower while a job is open
    const own = D.of(id).filter(o => o.visible).flatMap(o => o.meshes), mine = new Set(own), all = [...new Set([...D.solid().filter(m => !clear(m)), ...own])], x = +dot.getAttribute('cx'), y = +dot.getAttribute('cy'), r = { off: 99, x, y };
    const hit = (px, py) => { at.x = px / W * 2 - 1; at.y = 1 - py / H * 2; ray.setFromCamera(at, camera); ray.firstHitOnly = true; if (!ray.intersectObjects(own, false).length) return null; const h = ray.intersectObjects(all, false).sort((a, b) => a.distance - b.distance)[0]; return mine.has(h.object) ? h : null; };
    find: for (let q = 0; q <= 60; q += 3) for (let k = 0, n = q ? 16 : 1; k < n; k++) if (hit(x + q * Math.cos(k / n * 6.2832), y + q * Math.sin(k / n * 6.2832))) { r.off = q; break find; }
    if (r.off <= 10) return r;
    let lo = [W, H], hi = [0, 0]; for (const m of own) { const p = m.geometry.attributes.position, st = Math.max(1, Math.floor(p.count / 600)); for (let i = 0; i < p.count; i += st) { v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld).project(camera); if (v.z > 1) continue; const q = [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H]; for (const c of [0, 1]) { lo[c] = Math.min(lo[c], q[c]); hi[c] = Math.max(hi[c], q[c]); } } }
    lo = [Math.max(lo[0], W * .08), Math.max(lo[1], H * .1)]; hi = [Math.min(hi[0], W * .92), Math.min(hi[1], H * .8)]; const N = 34, G = []; for (let a = 0; a < N; a++) for (let b = 0; b < N; b++) G.push(hit(lo[0] + (a + .5) / N * (hi[0] - lo[0]), lo[1] + (b + .5) / N * (hi[1] - lo[1])));
    let best = null; for (let a = 0; a < N; a++) for (let b = 0; b < N; b++) { const h = G[a * N + b]; if (!h) continue; let near = 0; for (let c = -3; c <= 3; c++) for (let d = -3; d <= 3; d++) if (a + c >= 0 && a + c < N && b + d >= 0 && b + d < N && G[(a + c) * N + b + d]) near++; const px = lo[0] + (a + .5) / N * (hi[0] - lo[0]), py = lo[1] + (b + .5) / N * (hi[1] - lo[1]), score = near - Math.hypot(px - W / 2, py - H / 2) / 14; if (!best || score > best.score) best = { score, h, px, py }; }
    if (best) { const q = best.h.point.clone().applyMatrix4(best.h.object.matrixWorld.clone().invert()).applyMatrix4(rest.get(best.h.object)); r.spot = q.toArray().map(c => +c.toFixed(2)); r.to = [Math.round(best.px), Math.round(best.py)]; r.node = nameOf(best.h.object); }
    return r;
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
    let best = null; for (const t of [0]) { D.set(t); D.set(t); spent.step += performance.now() - t0; t0 = performance.now(); const r = look(s.part); spent.look += performance.now() - t0; t0 = performance.now(); if (!best || r.off < best.off) best = r; } // before and while the part moves
    out.push({ name, part: P[s.part].name, id: s.part, do: s.do, ...best }); if (x % 20 < of) await new Promise(r => setTimeout(r)); }
  console.log('ms', JSON.stringify(spent), T.length); return out;
}, arg('job'), k, of, KEY, AT);
await end();
const bad = R.filter(r => !r.none && r.off > 10);
console.log(`${R.length} steps and checks, the dot is beside the part in ${bad.length}`);
for (const r of bad) console.log(`- ${r.name}: ${r.part} (${r.id}): ${r.off} pixels, dot at ${Math.round(r.x)} ${Math.round(r.y)}${r.spot ? `, better ${r.to} = [${r.spot}] on ${r.node}` : ', nothing of it in sight'}`);
