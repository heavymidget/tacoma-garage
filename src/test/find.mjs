// node test/find.mjs 'job/end#step' [dist] [x,y,z] : the directions from which the step's part is seen best, with everything that hides it as it is at that step
import { start, AT } from './lib.mjs';
const [what, dist, at] = process.argv.slice(2), [id, step] = what.split('#'), { g, end } = await start({ w: 480, h: 860, touch: true });
const R = await g.evaluate(async (id, step, dist, at, AT) => {
  const D = garage.debug, { files } = await import(AT + 'data/areas.js'), { rigs } = await import(AT + 'data/inside.js'); D.stop(); D.renderer.render = s => s.updateMatrixWorld(); for (const f in files) if (!rigs[f]) await garage.add(f);
  while (!Object.values(D.nodes).every(o => o.meshes.every(m => m.geometry.boundsTree))) await new Promise(r => setTimeout(r, 50));
  garage.guide(id, step); while (!garage.ready()) await new Promise(r => setTimeout(r, 5)); D.set(2.6); D.set(2.6);
  const s = garage.plan(id).steps[step], THREE = await import('three'), { ray } = D, own = [s.part, ...(s.with || [])].slice(0, 1).flatMap(p => D.of(p)).filter(o => o.visible).flatMap(o => o.meshes), mine = new Set(own), solid = D.solid().filter(m => !(m.material.transparent && m.material.opacity < .5));
  // points spread over the part
  const P = [], v = new THREE.Vector3(); for (const m of own) { const p = m.geometry.attributes.position; m.updateWorldMatrix(true, false); for (let i = 0; i < p.count; i += Math.max(1, Math.floor(p.count / 160))) P.push(v.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld).clone()); }
  const c = at ? new THREE.Vector3(...at) : P.reduce((a, b) => a.add(b), new THREE.Vector3()).divideScalar(P.length), near = P.filter(p => !at || p.distanceTo(c) < 1.2), out = []; ray.firstHitOnly = true; const nameOf = o => { while (o && !D.nodes[o.name]) o = o.parent; return o?.name; };
  for (let i = 0; i < 260; i++) { const y = 1 - 2 * (i + .5) / 260, r = Math.sqrt(1 - y * y), a = i * 2.39996, d = new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r), e = c.clone().addScaledVector(d, dist); if (e.y < .5) continue; let ok = 0; const by = {};
    for (const p of near) { ray.ray.origin.copy(e); ray.ray.direction.copy(p).sub(e); const L = ray.ray.direction.length(); ray.ray.direction.normalize(); ray.near = 0; ray.far = L - .02; const h = ray.intersectObjects(solid.filter(m => !mine.has(m)), false)[0]; if (!h) ok++; else { const n = nameOf(h.object); by[n] = (by[n] || 0) + 1; } }
    out.push({ d: d.toArray().map(x => +x.toFixed(2)), share: +(ok / near.length).toFixed(2), by: Object.entries(by).sort((a, b) => b[1] - a[1]).slice(0, 3).map(b => b[0]).join(' ') }); }
  return { c: c.toArray().map(x => +x.toFixed(2)), n: near.length, out: out.sort((a, b) => b.share - a.share).slice(0, 26) };
}, id, +step, +(dist || 6), at ? at.split(',').map(Number) : null, AT);
console.log(R.c, R.n); for (const r of R.out) console.log(r.share, JSON.stringify(r.d), r.by); await end();
