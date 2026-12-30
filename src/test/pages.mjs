// Opens every page of the app once: node test/pages.mjs
// The lists, every job with its stages, every check and all of its ends, every place where something can be fitted, every circuit, every part and every view inside. None of them may fail or come up empty
import { start, AT } from './lib.mjs';
const { g, log, end } = await start({ w: 390, h: 844, touch: true });
await g.evaluate(() => { const D = garage.debug; D.stop(); D.renderer.render = s => s.updateMatrixWorld(); }); // nothing is drawn
const R = await g.evaluate(async AT => {
  const { jobs, parts, circuits, checks, inside, menu } = await import('/js/car.js'), bad = [], sheet = document.getElementById('sheet'), rest = () => new Promise(r => setTimeout(r, 5)); let n = 0;
  const go = async (name, open, must) => { n++; try { sheet.textContent = ''; const r = open(); if (r === false) throw new Error('nothing there'); await rest(); for (let i = 0; i < 400 && !garage.ready(); i++) await new Promise(r => setTimeout(r, 25)); const t = sheet.textContent; if (!t.trim()) bad.push(name + ' comes up empty'); for (const m of [must].flat().filter(Boolean)) if (!t.includes(m)) bad.push(`${name} does not show “${m}”`); } catch (e) { bad.push(`${name}: ${e.message}`); } };
  await go('the list of jobs', () => garage.openJobs(), [...menu.map(m => m[0]), ...Object.values(inside).map(v => v.name)]); await go('my car', () => garage.openFitted()); if (Object.keys(circuits).length) await go('the wiring', () => garage.openWiring());
  for (const j in jobs) { await go('job ' + j, () => garage.openJob(j)); for (const e in checks[j]?.ends || {}) await go(`job ${j}/${e}`, () => garage.openJob(`${j}/${e}`)); if (garage.plan(j)?.length) await go('steps of ' + j, () => garage.guide(j, 0)); }
  for (const c in circuits) await go('circuit ' + c, () => garage.openCircuit(c)); garage.home(); await rest();
  for (const p in parts) if (!parts[p].hidden && !parts[p].inside) { n++; try { garage.openPart(p); if (!document.body.dataset.part) throw new Error('does not open'); garage.closePart(); } catch (e) { bad.push(`part ${p}: ${e.message}`); } }
  // what is tapped in the lists has to lead somewhere: every row of the list of jobs
  garage.openJobs(); await rest(); for (const b of sheet.querySelectorAll('.folds [aria-expanded=false]')) b.click(); const rows = [...sheet.querySelectorAll('.row')].map(b => b.textContent);
  for (let i = 0; i < rows.length; i++) { garage.openJobs(); await rest(); for (const b of sheet.querySelectorAll('.folds [aria-expanded=false]')) b.click(); const b = sheet.querySelectorAll('.row')[i], was = sheet.textContent; n++; try { b.click(); await rest(); if (sheet.textContent === was) bad.push(`“${rows[i]}” in the list of jobs leads nowhere`); } catch (e) { bad.push(`“${rows[i]}”: ${e.message}`); } }
  return { bad, n };
}, AT);
for (const t of [...R.bad, ...log.filter(t => !/^ms/.test(t))]) console.log('WRONG', t); console.log(`${R.n} pages`); console.log(R.bad.length || log.length ? 'not right yet' : 'all right'); await end(); process.exit(R.bad.length || log.length ? 1 : 0);
