// The view inside the engine and the transmission: node test/inside.mjs
// Do the tooth counts give the published ratios, do gears and chains stay in mesh in every gear, can every part be opened and seen, does everything come apart and together again,
// does every tour show what it talks about, and is the car as before afterwards?
import { start, AT } from './lib.mjs';
const { g, log, end } = await start({ w: 390, h: 844, touch: true });
await g.evaluate(() => { const D = garage.debug; D.stop(); D.renderer.render = s => s.updateMatrixWorld(); }); // worked out with rays, nothing is drawn
const R = await g.evaluate(async AT => {
  const D = garage.debug, bad = [], said = [], no = t => bad.push(t), P = (await import(AT + 'data/parts.js')).default, { default: views, rigs } = await import(AT + 'data/inside.js'), wrap = (a, n) => ((a % n) + n) % n, off = a => Math.abs(wrap(a + .5, 1) - .5), mat = m => m.elements, T = 2 * Math.PI;
  const until = async f => { for (let i = 0; i < 2000 && !f(); i++) await new Promise(r => setTimeout(r, 20)); }, seen0 = Object.values(D.nodes).filter(o => o.visible).map(o => o.name).sort().join();
  for (const key in views) {
    const v = views[key], rig = rigs[key], own = Object.keys(P).filter(id => P[id].inside === key), listed = v.groups.flatMap(x => x[1]);
    for (const id of own) if (listed.filter(k => k === id).length !== 1) no(`${id} has to be in one group of ${key}`); for (const id of listed) if (!own.includes(id)) no(`${key} lists ${id}, which is not in it`); for (const id of [...v.of, ...own.map(k => P[k].twin).filter(Boolean)]) if (!P[id]) no(`${key}: no part ${id}`);
    garage.openInside(key); await until(() => garage.ready()); D.stop(); await until(() => Object.values(D.nodes).every(o => o.meshes.every(m => m.userData.loose || m.geometry.boundsTree))); const r = garage.rigOf(key), N = D.nodes, M = r.F.constructor;
    const angle = n => { const t = r.turning.find(t => t.id === n), o = t.o, m = new M().compose(o.position, o.quaternion, o.scale).multiply(t.home.clone().invert()).premultiply(r.back).multiply(r.F); return Math.atan2(mat(m)[1], mat(m)[0]); }; // against the clock, as seen from the front
    if (rig.kind === 'planetary') {
      for (const x in v.ratios) { const is = Math.abs(r.ratio(x)); said.push(`${x} ${is.toFixed(3)}`); if (Math.abs(is - v.ratios[x]) > .0011) no(`gear ${x} comes out at ${is.toFixed(4)}, published is ${v.ratios[x]}`); } for (const x in rig.gears) if (!v.gears[x]) no('no text for gear ' + x);
      // teeth against gaps, for every planet, at the sun gear and at the ring gear
      const node = m => Object.keys(rig.turn).find(n => rig.turn[n] === m), mesh = () => rig.sets.flatMap(s => { const [zs, zp, zr] = s.teeth, a = angle(node(s.sun)), b = angle(node(s.ring)); return N[s.kit].children.map(c => { const e = mat(c.matrix), f = Math.atan2(e[13], e[12]), q = Math.atan2(e[1], e[0]); return [(f - a) * zs / T + (f + Math.PI - q) * zp / T - .5, (f - b) * zr / T - (f - q) * zp / T]; }); }), rest = mesh(); let worst = 0, turn = 0;
      for (const [s] of rest) if (off(s) > .02) no('a planet gear does not fit its sun gear at rest'); rig.sets.forEach((s, i) => { const k = rest.slice(i * 4, i * 4 + 4); if (k.some(x => off(x[1] - k[0][1]) > .02)) no('a planet gear does not fit its ring gear at rest: ' + s.kit); });
      for (const x of [...Object.keys(rig.gears), 'P', '1', '6', 'R', 'P']) { r.shift(x); for (let i = 0; i < 60; i++) { turn += 7.3; r.pose(turn, .03); } mesh().forEach((k, i) => { worst = Math.max(worst, off(k[0] - rest[i][0]), off(k[1] - rest[i][1])); }); if (x === 'P') { const w = 360 / rig.pawl.teeth, a = wrap(-angle(node('output')) * 360 / T - rig.pawl.gap, w); if (Math.min(a, w - a) > .5) no(`in P the pawl meets a tooth, ${a.toFixed(1)} degrees off`); } }
      said.push(`teeth stay within ${(worst * 100).toFixed(2)} % of a tooth`); if (worst > .01) no('gears run out of mesh'); r.shift(v.first); r.pose(turn);
    } else {
      // the rollers of a chain against the gaps of its sprockets
      let worst = 0; const c = r.chains[0], crank = Object.keys(rig.turn).find(n => /crank_gear/.test(n)), on = a => { const out = Array.from({ length: c.n }, (_, i) => c.roller(a, i)).map(([x, y]) => [Math.hypot(x, y), (Math.atan2(y, x) - angle(crank)) * rig.teeth / T]), near = Math.min(...out.map(o => o[0])); return out.filter(o => o[0] < near + .003).map(o => o[1]); };
      r.pose(0); const base = on(0)[0]; for (const a of [0, 13, 77, 222, 501, 719, 5000]) { r.pose(a); for (const k of on(a)) worst = Math.max(worst, off(k - base)); } said.push(`the timing chain stays within ${(worst * 100).toFixed(1)} % of a tooth`); if (worst > .08) no('the timing chain slips');
      r.pose(rig.cycle); const one = mat(N[rig.kit.piston[0]].children[0].matrix).slice(); r.pose(0); if (one.some((x, i) => Math.abs(x - mat(N[rig.kit.piston[0]].children[0].matrix)[i]) > 1e-6)) no('the engine is not where it was after a full cycle');
    }
    // every part, opened from the list
    const hidden = [], W = D.renderer.domElement.clientWidth; for (const id of own) { garage.openPart(id); D.set(2); D.draw(1000, true); const H = D.renderer.domElement.clientHeight; let hit = 0; for (let i = 0; i < 26; i++) for (let j = 0; j < 26; j++) { const n = D.at((i + .5) / 26 * W, (j + .5) / 26 * H); if (n && P[id].nodes.includes(n)) hit++; } if (hit < 3) hidden.push(`${id} ${hit}`); garage.closePart(); }
    said.push(`${own.length} parts of ${key}`); if (hidden.length) no('hard to see: ' + hidden.join(', '));
    // taken apart and put together again
    const w = garage.insideNow(), here = () => { r.pose(w.angle); return [...w.set].filter(n => N[n]).map(n => [n, ...N[n].position.toArray(), ...N[n].children.filter(c => c.userData.i !== undefined).flatMap(c => mat(c.matrix).slice(12, 15))]); }, same = (a, b) => a.every((x, i) => x.every((y, k) => k === 0 || Math.abs(y - b[i][k]) < 1e-6)), at0 = here(), way = view => D.camera.position.clone().sub(D.controls.target);
    garage.open({ cut: v.open }, true); D.draw(1000, true); if (rig.apart) {
      for (const n in rig.apart) if (!N[n]) no(`${key}: no object ${n} to take apart`); garage.open({ out: 1 }, false, v.fromOut); D.set(2); D.draw(1000, true); if (w.out !== 1) no(key + ' did not come apart'); const at1 = here(), still = at1.filter((x, i) => same([x], [at0[i]])).map(x => x[0]); said.push(`${key} exploded: ${still.length} of ${at1.length} objects stay where they are (${still.join(', ')})`); if (still.length > at1.length * .2) no('too much stays where it is');
      const seen = garage.spots(own, 8).found.map(f => f.id); said.push(`${seen.length} of ${own.length} parts can be seen at once, not: ${own.filter(id => !seen.includes(id)).join(', ')}`); if (seen.length < own.length * .6) no('too many parts hide each other while exploded'); for (const id of v.names) if (!own.includes(id)) no(`${key} wants to name ${id}`);
      // a part picked now is found where it is
      for (const id of [own[3], own.at(-3)]) { garage.openPart(id); D.set(2); D.draw(1000, true); const q = D.middle[id].clone().project(D.camera); if (Math.abs(q.x) > 1 || Math.abs(q.y) > 1) no(`${id} is out of the picture while exploded`); garage.closePart(); D.set(2); D.draw(1000, true); }
      garage.open({ cut: v.open }, true); D.draw(1000, true); if (!same(here(), at0)) no(key + ' is not put together as it was');
    }
    // see-through, layer by layer
    (rig.clear || []).forEach((_, k) => { garage.open({ clear: k + 1 }, true); D.draw(1000, true); const want = rig.clear.slice(0, k + 1).flat(); for (const n of want) if (!N[n]) no(`${key}: no object ${n} to see through`); else if (!D.faint(n)) no(`${n} is not see-through`); if ([...w.set].some(n => N[n] && !want.includes(n) && rig.clear.flat().includes(n) && D.faint(n))) no(key + ' shows too much see-through'); }); garage.open({ cut: v.open }, true);
    // what runs through it
    for (const f in v.flow || {}) { const s = rig.flow[f]; if (!s) { no(`${key}: no flow ${f}`); continue; } garage.flow(f); const t = r.flowing(); for (const l of t.lines) if (!(l.L > .15) || l.at.some(x => !isFinite(x))) no(`${key}: a line of ${f} is broken`); const states = Object.keys(rig.gears || { any: 1 }), counts = states.map(x => { if (rig.gears) r.shift(x); return t.lines.filter(l => r.runs.on(l.l) > 0).length; }); if (counts.some(c => !c)) no(`${key}: nothing of ${f} shows in ${states.filter((_, i) => !counts[i])}`); said.push(`${key}, ${f}: ${t.lines.length} lines, ${t.lines.reduce((a, l) => a + l.n, 0)} darts`); } garage.flow(null); if (v.first) r.shift(v.first);
    // the tour
    for (const [i, s] of (v.tour || []).entries()) {
      const at = `${key}, stop ${i + 1}`; for (const id of [...s.lit || [], ...s.fit || [], ...s.off || [], ...s.names || []]) if (!own.includes(id)) no(`${at}: ${id} is not in it`); if (s.gear && !v.gears[s.gear] || s.flow && !v.flow[s.flow]) no(at + ': gear or flow'); if (s.text.split(' ').length > 48) no(at + ': the text is too long for a phone');
      garage.tour(key, i); D.set(2); D.draw(1000, true); const names = [...document.querySelectorAll('#names button')].map(b => b.textContent), miss = (s.names || []).filter(id => !names.includes(P[id].name)); if ((s.names || s.lit) && !names.length) no(at + ': no names'); if (miss.length) said.push(`${at}: no place for ${miss.map(id => P[id].name).join(', ')}`);
    }
    if (v.tour) { garage.openInside(key); D.set(2); D.draw(1000, true); if (garage.insideNow().lit.length || garage.insideNow().off?.length) no(key + ': something of the tour stays behind'); }
  }
  garage.home(); await until(() => garage.ready()); D.set(2); D.draw(1000, true); const seen1 = Object.values(D.nodes).filter(o => o.visible).map(o => o.name).sort().join(); if (seen0 !== seen1) no('the car looks different after the view inside'); if (garage.insideNow()) no('still inside after going home');
  return { bad, said };
}, AT);
for (const t of R.said) console.log(t); for (const t of [...R.bad, ...log.filter(t => !/^ms/.test(t))]) console.log('WRONG', t); console.log(R.bad.length || log.length ? 'not right yet' : 'all right'); await end(); process.exit(R.bad.length || log.length ? 1 : 0);
