// node test/steps.mjs OUTDIR job job ... : a picture of every step that hasn't been seen yet, and a list of their texts
import fs from 'fs'; import { start, KEY, AT } from './lib.mjs';
const [out, ...only] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true }); const { g, end } = await start({ w: 480, h: +(process.env.H || 860), touch: true });
const L = await g.evaluate(async (only, AT) => { const J = (await import(AT + 'data/jobs.js')).default, C = (await import(AT + 'data/checks.js')).default, seen = new Set, o = []; for (const j in J) { if (only.length && !only.includes(j)) continue; const add = id => garage.plan(id).steps.forEach((s, i) => { const k = s.proc + '/' + s.i; if (!seen.has(k)) { seen.add(k); o.push(['s', id, i, k, s.do]); } }); if (C[j]?.start) { for (const k in C[j].steps) if (C[j].steps[k].ask) o.push(['c', j, k, 'check/' + k, C[j].steps[k].do]); for (const e in C[j].ends) if (C[j].ends[e].procedures?.length) add(j + '/' + e); for (const k in C[j].steps) if (C[j].steps[k].run) o.push(['r', j, k, C[j].steps[k].run, '']); } else if (C[j]) for (const e in C[j].ends) add(j + '/' + e); else add(j); } return o; }, only, AT);
if (process.env.SKIP) { const re = new RegExp(process.env.SKIP); for (let i = L.length; i--;) if (re.test(L[i][3])) L.splice(i, 1); } // SKIP='raiseAll|lowerAll' leaves out blocks
console.log(L.length); const T = []; let n = 0; const t0 = Date.now();
for (const [t, id, i, k, text] of L) {
  if (t === 'r') continue;
  await g.evaluate((t, id, i, KEY) => { for (const k of Object.keys(localStorage)) if (/check-/.test(k)) localStorage.removeItem(k); if (t === 'c') { localStorage.setItem(KEY + 'check-' + id, JSON.stringify({ path: [], at: i })); garage.check(id); } else garage.guide(id, i); }, t, id, i, KEY);
  await g.waitForFunction('garage.ready()', { timeout: 120000 });
  const u = await g.evaluate(T => { garage.debug.stop(); garage.debug.set(T); garage.debug.draw(1000, true); const c = garage.debug.renderer.domElement, tag = document.getElementById('dot'); return { u: c.toDataURL('image/jpeg', .85), x: +tag.getAttribute('cx') / c.clientWidth, y: +tag.getAttribute('cy') / c.clientHeight, on: document.getElementById('leader').style.visibility !== 'hidden' }; }, +(process.env.T || 1.5));
  const f = String(n++).padStart(3, '0') + '.jpg'; fs.writeFileSync(`${out}/${f}`, Buffer.from(u.u.split(',')[1], 'base64')); T.push({ f, k, id, i, text, x: u.x, y: u.y, on: u.on });
}
fs.writeFileSync(out + '/list.json', JSON.stringify(T)); console.log(n, 'pictures', Math.round((Date.now() - t0) / 1000), 's'); await end();
