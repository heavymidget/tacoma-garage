// Which car is on show, and all of its data. Everything else gets the data from here, never from a car's folder.
import cars from '../cars/index.js';

const KEY = 'shown-car';
const chosen = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
const choose = id => { try { id ? localStorage.setItem(KEY, id) : localStorage.removeItem(KEY); return true; } catch { return false; } };
const find = id => cars.find(c => c.id === id);

// ?car=ID in the address wins, for links and tests
export const shown = find(new URLSearchParams(location.search).get('car')) || find(chosen()) || cars[0];
export { cars };
// the page starts again with the other car: nothing of the old one is left in memory
export function show(id) { const kept = choose(id), to = new URL(location.href); to.searchParams.delete('car'); if (!kept) to.searchParams.set('car', id); if (to.href === location.href) location.reload(); else location.replace(to.href); }
// what this car saves has its id in front, so that two cars never share progress
export const prefix = shown.saved ?? shown.id + '~';

const NAMES = ['car', 'parts', 'procedures', 'jobs', 'menu', 'checks', 'safety', 'tools', 'fitted', 'circuits', 'areas', 'groups', 'sets', 'service', 'inside'];
const all = await Promise.all(NAMES.map(n => import(`../${shown.at}data/${n}.js`))).catch(e => { choose(null); document.getElementById('load').textContent = 'The guide didn’t load. Reload the page to try again.'; throw e; });
const data = Object.fromEntries(NAMES.map((n, i) => [n, all[i]]));

export const [car, parts, procedures, jobs, menu, checks, safety, toolbox, places, circuits] = all.map(m => m.default);
// The owner's own record: the odometer, when things were last done and what needs attention. It is kept apart from the plan, in mine.js,
// which git ignores (see mine.example.js). Without it the guide starts with an empty record
const own = (await import('../mine.js').catch(() => null))?.default || {}, plan = data.service.default;
export const service = { ...plan, odometer: own.odometer || null, items: Object.fromEntries(Object.entries(plan.items).map(([k, item]) => [k, { ...item, last: own.last?.[k], now: own.now?.[k] }])) };
export const { colors } = data.circuits, { areas, first } = data.areas, { hood, together, isWiring } = data.groups, { bodyPanels } = data.sets;
// paths of model files are written from the car's folder
export const files = Object.fromEntries(Object.entries(data.areas.files).map(([k, f]) => [k, { ...f, model: f.model && shown.at + f.model, inside: data.inside.rigs[k] }]));
// the view inside: a tab for each machine, { file: { name, of: parts that lead to it, from, open } }, or a tab with several of them in `units`
export const inside = data.inside.default;
export const pathsFile = shown.at + 'model/paths.json';
