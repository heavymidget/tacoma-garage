// Writes the data files in the form the app reads
import fs from 'fs'; import path from 'path';
import { parts as outside } from './parts.mjs'; import { procedures } from './procedures.mjs'; import * as R from './rest.mjs'; import * as In from './inside.mjs';
const APP = process.argv[2] || new URL('../../app', import.meta.url).pathname, DIR = APP + '/truck', D = DIR + '/data', read = f => JSON.parse(fs.readFileSync(new URL('../out/' + f, import.meta.url))), info = read('info.json'), rigs = read('inside.json'), parts = { ...outside, ...In.parts };
for (const f in info) if (!R.files[f] && !In.files[f]) { delete info[f]; delete rigs[f]; } // made once, but not part of this guide any more
fs.mkdirSync(D, { recursive: true }); fs.mkdirSync(DIR + '/model', { recursive: true });
// writes a value as JavaScript; text stays exactly as it is
const js = v => typeof v === 'string' ? `'${v.replace(/\\/g, '\\\\').replace(/'/g, "\\'").replace(/\n/g, '\\n')}'` : Array.isArray(v) ? `[${v.map(js).join(', ')}]` : v && typeof v === 'object' ? `{${Object.entries(v).filter(e => e[1] !== undefined).map(([k, x]) => `${/^[a-zA-Z_$][\w$]*$/.test(k) ? k : js(k)}: ${js(x)}`).join(', ')}}` : JSON.stringify(v ?? null);
const table = (o, f = js) => '{\n' + Object.entries(o).map(([k, v]) => `  ${k}: ${f(v)},`).join('\n') + '\n}';
const out = (n, s) => fs.writeFileSync(`${D}/${n}.js`, s);
const fileOf = {}; for (const f in info) for (const n in info[f]) fileOf[n] = f;
// parts, with what they do and how they are joined in files of their own
const main = {}, does = {}, joins = {};
for (const [id, p] of Object.entries(parts)) {
  const { does: d, on, ends, holds, around, through, name, nodes, ...rest } = p, f = fileOf[nodes[0]]; if (!f) throw new Error('no object for ' + id + ' ' + nodes); for (const n of nodes) if (fileOf[n] !== f) throw new Error(id + ' lies in two files: ' + n);
  main[id] = { name, nodes, ...(f !== 'base' && { file: f }), ...rest }; does[id] = { does: d }; const j = { on, ends, holds, around, through }; for (const k in j) if (!j[k]) delete j[k]; if (Object.keys(j).length) joins[id] = j;
}
out('parts', `// Every part the app can name: { name, number, nodes: [objects in the 3D file], file, specs: [[label, value, 'check' if not confirmed]], axis }\nimport details from './details.js';\nimport joins from './joins.js';\n\nconst parts = ${table(main)};\nfor (const id in parts) Object.assign(parts[id], details[id], joins[id]);\nexport default parts;\n`);
out('details', `// What each part does\nexport default ${table(does)};\n`); out('joins', `// What is joined to what. Each join is written once and shown on both parts\nexport default ${table(joins)};\n`);
out('procedures', `// Blocks of steps that the jobs are made of. Lengths in the 3D view: 1 = 10 cm, [to the left, up, forward]\nexport default {\n${Object.entries(procedures).map(([k, p]) => `  ${k}: {\n    ${js({ ...p, steps: undefined }).slice(1, -1)},\n    steps: [\n${p.steps.map(s => '      ' + js(s) + ',').join('\n')}\n    ],\n  },`).join('\n')}\n};\n`);
out('jobs', `export default ${table(R.jobs)};\n`); out('checks', `// Jobs that start with a question, or with finding the cause\nexport default ${table(R.checks)};\n`); out('menu', `export default ${js(R.menu)};\n`); out('safety', `export default ${table(R.safety)};\n`); out('car', `export default ${js(R.car)};\n`);
out('areas', `// Where the camera stands, and which model file holds what\nexport const areas = ${table({ ...R.areas, ...In.areas })};\nexport const files = ${table({ ...R.files, ...In.files })};\nexport const first = ${js(R.first)};\n`); out('fitted', `export default ${js(R.fitted)};\n`); out('circuits', 'export const colors = {};\nexport default {};\n');
const body = Object.keys(parts).filter(id => fileOf[parts[id].nodes[0]] === 'body');
out('groups', `export const hood = ${js(R.hood)};\n// if one of these is in the way of a job on something else, all of them go see-through\nexport const together = ${js([body, ['wheelFront', 'lugsFront'], ['wheelRear', 'lugsRear']])};\nexport const isWiring = () => false;\n`); out('sets', `export const bodyPanels = ${js(R.bodyPanels)};\n`);
out('inside', `// The view inside the engine and the transmission. rigs: how everything in them moves, in units of 10 cm, measured along the crankshaft (src/engine_in.py, src/trans_in.py)\nexport const rigs = ${table(rigs, JSON.stringify)};\nexport default ${table(In.views)};\n`);
out('service', `// The service plan. The owner's own record is kept apart from it, in mine.js\n// job: the job that does it, every: how often, soft: no fixed interval\nexport default ${js(R.service)};\n`);
// the vehicle's name in the two files outside its folder
fs.writeFileSync(APP + '/cars/index.js', `// The vehicle of this guide. at: the folder with its data/ and model/. Written by src/data/gen.mjs\nexport default [\n  ${js({ id: R.car.id, name: R.car.name, at: 'truck/' })},\n];\n`);
const page = APP + '/index.html', safe = t => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;');
fs.writeFileSync(page, fs.readFileSync(page, 'utf8').replace(/<title>[^<]*<\/title>/, () => `<title>${safe(R.car.title)}</title>`).replace(/(<meta name="claude:search" content=")[^"]*/, (_, a) => a + safe(R.car.about)));
const known = (await import('./known-tools.mjs')).default, used = new Set([...Object.values(procedures).flatMap(p => p.steps), ...Object.values(R.checks).flatMap(c => Object.values(c.steps || {}))].flatMap(s => s.tools || []).map(t => t.replace('?', ''))), names = {};
for (const t of [...Object.keys(known), ...Object.keys(R.extraTools)]) if (used.has(t) && !names[t]) names[t] = { name: R.extraTools[t] || known[t].name };
for (const t of used) if (!names[t]) throw new Error('unknown tool ' + t); out('tools', `// Every tool the steps use, in the order the lists show them\nexport default ${table(names)};\n`);
fs.writeFileSync(DIR + '/model/paths.json', '{}\n'); for (const f in info) { const made = new URL(`../out/${f}.glb.txt`, import.meta.url); if (fs.existsSync(made)) fs.copyFileSync(made, `${DIR}/model/${f}.glb.txt`); } // not built again: the app keeps the one it has
console.log(Object.keys(parts).length, 'parts', Object.keys(R.jobs).length, 'jobs', Object.keys(procedures).length, 'procedures', Object.values(procedures).reduce((a, p) => a + p.steps.length, 0), 'steps', Object.keys(names).length, 'tools');
