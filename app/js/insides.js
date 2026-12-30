// The pages of "Look inside": a tab for each machine, how it is opened, what runs through it, its gears, and its guided tour.
// The texts, gears and tours come from the car's data/inside.js, the 3D view does the rest (viewer.js, inside.js, flow.js, drive.js, steer.js, brake.js)
import { files, parts, areas, car, inside } from './car.js';
import { STROKES } from './inside.js';
import { road, tied, wheels } from './drive.js';
import { helm } from './steer.js';
import { brake } from './brake.js';
import { createNames } from './names.js';

// `units`: everything that can be opened, by the name of its model file. A tab holds one of them, or several that belong together
const units = {}; for (const tab in inside) { const { units: own, ...rest } = inside[tab]; if (own) for (const k in own) units[k] = { ...rest, tab, unit: true, ...own[k] }; else units[tab] = { ...rest, tab }; }
export const kinds = Object.keys(units), leads = id => kinds.find(k => units[k].of.includes(id)); // where the button on a part outside leads
const quiet = matchMedia('(prefers-reduced-motion: reduce)').matches, kept = {}, shared = {}; // `kept`: how each unit was left, `shared`: what the units of a tab have in common
const hex = n => '#' + n.toString(16).padStart(6, '0'), press = (b, on) => { b.setAttribute('aria-pressed', String(on)); return b; }, group = (id, ariaLabel, ...kids) => { const d = document.createElement('div'); Object.assign(d, { id, ariaLabel }); d.setAttribute('role', 'group'); d.append(...kids); return d; };
const MODES = [['cut', 'Cut away'], ['xray', 'X-ray'], ['out', 'Exploded']];

// app: what the page gives: { el, row, rows, fold, frame, leave, when, openPart, home, screen(f), view(), live(), ... }
export function insidePages(app) {
  const { el, row, rows, fold } = app, $ = id => document.getElementById(id);
  const names = createNames($('view'), { name: id => parts[id].name, onPick: id => app.openPart(id) }); let called = null, namesOn = true; // `called`: the parts that a tour names
  const rigOf = k => files[k].inside, layers = k => rigOf(k).clear?.length || 0, common = k => shared[units[k].tab] ||= { run: !quiet, speed: .35, gear: units[k].first, unit: k, flow: units[k].start || null }, state = k => kept[k] ||= { mode: units[k].mode || (rigOf(k).cut ? 'cut' : 'xray'), cut: units[k].open, xray: Math.min(2, layers(k)), out: 1 };
  const how = at => at.mode === 'cut' ? { cut: at.cut } : at.mode === 'xray' ? { clear: at.xray } : { out: at.out };
  // names are on while everything is apart, and for what a tour points at. They come up when the picture stands still
  function still(on) {
    const view = app.view(), kind = app.live().kind, wanted = kind && view?.insideNow() && !document.body.dataset.part && (called || namesOn && state(kind).mode === 'out' && state(kind).out > .3 && units[kind].names);
    const few = !!called && called !== units[kind]?.names; if (on && wanted?.length) names.show(view.spots(wanted, 8, few), ['tour', 'tools', 'keys', 'load'].map($).filter(x => x && !x.hidden), few); else names.hide();
  }
  function slider(name, value, set, step = .01) { const box = el('input', { type: 'range', min: 0, max: 1, step, value, ariaLabel: name }), show = () => box.style.setProperty('--at', box.value * 100 + '%'); box.oninput = () => { show(); set(+box.value); }; show(); return box; }
  const slide = (name, ...a) => el('label', { className: 'slide' }, el('span', { textContent: name }), slider(name, ...a));
  const view = () => app.view(), when = (kind, then) => app.when([...(files[kind].needs || []), kind], areas[kind].name, then);

  // `to`: a tab, or one of the units in it. flow: what is to run through it, seen through its housings. from: the page to go back to, [name, how], if it isn't the whole car
  let back = null;
  function open(to, part, { flow, from } = {}) {
    const kind = units[to] ? to : shared[to]?.unit || kinds.find(k => units[k].tab === to), before = app.live().mode; if (from || !['inside', 'tour'].includes(before)) back = from || null; app.leave(); if (!app.browsing() && !['inside', 'tour'].includes(before)) view()?.showAll();
    const v = units[kind], rig = rigOf(kind), at = state(kind), all = common(kind); all.unit = kind; called = null; if (flow) { all.flow = flow; at.mode = 'xray'; }
    app.screen(() => open(kind)); app.frame({ mode: 'inside', title: 'Look inside', up: back || [areas.car.name, app.home], section: '' }); const live = app.live(); live.kind = kind; app.awake(false); $('tour').classList.toggle('left', v.corner === 'left');
    const tabs = group('areas', 'Look inside', ...Object.keys(inside).map(k => press(el('button', { textContent: inside[k].name, on: () => { if (k !== v.tab) open(k); } }), k === v.tab))), sub = v.unit && group('units', v.name, ...kinds.filter(k => units[k].tab === v.tab).map(k => press(el('button', { textContent: units[k].short, on: () => { if (k !== kind) open(k); } }), k === kind)));
    // how it is opened, and how far
    const amount = el('div', { className: 'slide' }), modes = MODES.filter(([m]) => rig[{ cut: 'cut', xray: 'clear', out: 'apart' }[m]]), buttons = modes.map(([m, textContent]) => el('button', { textContent, on: () => { at.mode = m; opened(); view()?.open(how(at), false, m === 'out' ? v.fromOut : v.from); view()?.flow(m === 'out' ? null : all.flow); point(); still(false); } }));
    function opened() {
      modes.forEach(([m], i) => press(buttons[i], m === at.mode)); const n = layers(kind), name = modes.find(([m]) => m === at.mode)?.[1];
      if (name) amount.replaceChildren(at.mode === 'xray' ? slider(name, at.xray / n, k => { at.xray = Math.round(k * n); view()?.open(how(at), true); }, 1 / n) : slider(name, at[at.mode], k => { at[at.mode] = k; view()?.open(how(at), true); })); $('flows')?.toggleAttribute('hidden', at.mode === 'out'); app.buttons();
    }
    live.open = k => { at.cut = k; opened(); };
    const pace = () => view()?.turn(all.run ? v.speed * all.speed ** 2 : 0), label = () => { run.textContent = all.run ? 'Stop' : 'Run'; }, run = el('button', { id: 'run', on: () => { all.run = !all.run; if (all.run) view()?.pause(false); label(); pace(); } }); label();
    const opening = modes.length > 0 && el('div', { className: 'slides' }, group('modes', 'How it is opened', ...buttons), amount), motion = el('div', { className: 'motion' }, run, slide('Speed', all.speed, k => { all.speed = Math.max(.05, k); pace(); }));
    // what runs through it
    const flows = v.flow && el('div', { id: 'flows', className: 'shut' }, el('span', { textContent: 'Show' }), ...Object.entries(v.flow).map(([k, textContent]) => { const dot = el('i'), b = el('button', { on: () => { all.flow = all.flow === k ? null : k; for (const x of flows.querySelectorAll('button')) press(x, x === b && !!all.flow); view()?.flow(all.flow); point(); } }, dot, textContent); const { hue, cold } = rig.flow[k]; dot.style.background = cold ? `linear-gradient(90deg,${hex(hue)} 50%,${hex(cold)} 50%)` : hex(hue); return press(b, all.flow === k); }));
    function point() { if (!v.marks) return; called = at.mode !== 'out' && v.marks[all.flow] || null; view()?.point(called || []); } // what a flow is about, like the seals that can leak
    const [range, ...road4] = rig.kind === 'drive' ? driving(v) : rig.kind === 'steer' ? steering(v, kind, all, live) : rig.kind === 'brake' ? braking(v, kind, rig, live) : [], more = v.gears ? gears(v, rig, all, live) : rig.cylinders ? strokes(kind, rig, live) : [];
    $('sheet').replaceChildren(...[tabs, sub, range, opening, ...road4, motion, flows, ...more, el('div', { className: 'folds' }, ...v.groups.map(([name, ids]) => fold('inside ' + kind + name, name, ids.length, rows(ids.map(id => row(parts[id].name, '', () => app.openPart(id))))))), el('p', { className: 'note', textContent: v.note })].filter(Boolean)); opened();
    when(kind, () => { show(kind, how(at)); if (v.gears) { view().shift(all.gear, true); live.show(); } view().hub(true); view().flow(at.mode === 'out' ? null : all.flow); point(); pace(); app.buttons(); if (part) app.openPart(part); });
  }
  // an automatic: its gears, and which clutches and brakes are closed
  function gears(v, rig, all, live) {
    const line = el('p', { id: 'does' }), ratio = el('b'), list = [], shut = {}, says = k => rig.gears[all.gear].includes(k);
    live.show = () => { for (const b of list) press(b, b.textContent === all.gear); for (const k in shut) press(shut[k], says(k)); const r = v.ratios[all.gear]; ratio.textContent = r ? `Ratio ${r.toFixed(3)} : 1` : ''; line.replaceChildren(v.gears[all.gear], ratio.textContent ? ' ' : '', ratio); };
    for (const g of v.order) list.push(el('button', { textContent: g, on: () => { all.gear = g; view()?.shift(g); live.show(); } }));
    for (const [k, id] of Object.entries(v.packs)) shut[k] = el('button', { textContent: k, title: parts[id].name, on: () => app.openPart(id) });
    live.show(); return [group('gears', 'Gear', ...list), line, el('div', { className: 'shut' }, el('span', { textContent: 'Closed' }), ...Object.values(shut))];
  }
  // a piston engine: the stroke that each cylinder is in
  function strokes(kind, rig, live) {
    const boxes = rig.cylinders.map(c => el('i', { textContent: c.n })), was = [];
    live.turn = a => boxes.forEach((b, i) => { const s = view().rigOf(kind)?.strokeOf(i, a); if (s && was[i] !== s) { was[i] = s; b.style.background = hex(s[2]); b.title = s[1]; } });
    return [el('ul', { className: 'strokes' }, ...[2, 3, 0, 1].map(i => STROKES[i]).map(([, name, hue]) => { const dot = el('i'); dot.style.background = hex(hue); return el('li', {}, dot, name); })), el('div', { className: 'cylinders' }, el('span', { textContent: 'Cylinders' }), ...boxes)];
  }
  // the drivetrain: 2WD or 4WD, the rear locker, where the wheels are, and what each of them does
  const HUES = { drives: '#12b76a', rolls: '#8d939c', turns: '#8d939c', spins: '#ff5a2e', stands: '#111315' };
  function driving(v) {
    const line = el('p', { id: 'does' }), plan = el('div', { id: 'plan' }), set = (what, now) => { Object.assign(road, what); view()?.hub(now); show(); };
    const range = ['2H', '4H', '4L'].map(k => el('button', { textContent: k, on: () => set({ range: k }) })), ways = Object.entries(v.ways).map(([k, textContent]) => el('button', { textContent, on: () => set({ way: k }) })), lock = el('button', { id: 'lock', textContent: 'Rear locker', on: () => set({ lock: !road.lock }) });
    function show() {
      range.forEach(b => press(b, b.textContent === road.range)); Object.keys(v.ways).forEach((k, i) => press(ways[i], k === road.way)); lock.disabled = road.range !== '4L'; lock.title = lock.disabled ? 'Only in 4L' : ''; press(lock, tied(road)); line.textContent = v.says[road.way][tied(road) ? 'lock' : road.range];
      const w = wheels(road), spot = { fl: [40, 26], fr: [84, 26], rl: [40, 96], rr: [84, 96] }, turn = road.way === 'turn';
      plan.innerHTML = `<svg viewBox="0 0 124 134" role="img" aria-label="Seen from above. ${Object.entries({ fl: 'Front left', fr: 'Front right', rl: 'Rear left', rr: 'Rear right' }).map(([k, n]) => `${n} ${w[k]}`).join('. ')}."><path d="M40 26H84M40 96H84M62 26V96" stroke="currentColor" stroke-width="3" opacity=".45"/>${Object.entries(spot).map(([k, [x, y]]) => `<rect x="${x - 7}" y="${y - 15}" width="14" height="30" rx="3" fill="${HUES[w[k]]}" stroke="currentColor" stroke-width="1.5"${turn && k[0] === 'f' ? ` transform="rotate(-22 ${x} ${y})"` : ''}/><text x="${x < 62 ? 4 : 120}" y="${y + 31}" text-anchor="${x < 62 ? 'start' : 'end'}">${w[k]}</text>`).join('')}</svg>`;
    }
    show(); return [el('div', { className: 'range' }, group('gears', '2WD or 4WD', ...range), lock), group('ways', 'Where the wheels are', ...ways), el('div', { className: 'road' }, plan, line)];
  }
  // power steering: the steering wheel, and what the fluid does right now
  function steering(v, kind, all, live) {
    const line = el('p', { id: 'does' }), wheel = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); let was; wheel.setAttribute('viewBox', '0 0 44 44'); wheel.setAttribute('aria-hidden', 'true'); wheel.innerHTML = '<path d="M22 4a18 18 0 1 0 .01 0zM4.500 20c11-3 24-3 35 0M22 26v13" fill="none" stroke="currentColor" stroke-width="4.500"/><circle cx="22" cy="22" r="6" fill="currentColor"/>';
    const box = slider('Steering wheel, left to right', (1 - helm.to) / 2, k => { const to = 1 - 2 * k; helm.to = Math.abs(to) < .07 ? 0 : to; view()?.hub(); });
    live.turn = () => { const r = view().rigOf(kind); if (!r) return; const { push } = r.wheel(), say = !all.run ? 'off' : push > .3 ? 'left' : push < -.3 ? 'right' : 'still'; wheel.style.transform = `rotate(${-r.at('hand')}deg)`; if (say !== was) { was = say; line.textContent = v.says[say]; } };
    return [null, el('div', { className: 'slide helm' }, wheel, el('span', { textContent: 'Left' }), box, el('span', { textContent: 'Right' })), line];
  }
  // the brakes: the pedal, the parking brake of a drum, thin linings, and what happens right now
  function braking(v, kind, rig, live) {
    const line = el('p', { id: 'does' }), drum = rig.type === 'drum'; let was; if (brake.pump) Object.assign(brake, { pump: false, pedal: 0 });
    const box = slider('Brake pedal, how far it is pressed', brake.pedal, k => { brake.pump = false; brake.pedal = k; pump(); view()?.hub(); }), flip = (textContent, key) => { const b = el('button', { textContent, on: () => { brake[key] = typeof brake[key] === 'boolean' ? !brake[key] : +!brake[key]; if (key === 'pump' && !brake.pump) brake.pedal = 0; press(b, !!brake[key]); view()?.hub(); } }); return press(b, !!brake[key]); };
    const beat = flip('Pump', 'pump'), pump = () => press(beat, brake.pump);
    live.turn = () => { const r = view().rigOf(kind); if (!r) return; const n = r.now(); if (brake.pump) { box.value = n.pedal; box.style.setProperty('--at', n.pedal * 100 + '%'); } const say = n.worn > .5 && v.says.worn && n.hand < .3 ? drum && n.gap < 1.12 ? 'back' : 'worn' : n.hand > .3 ? 'hand' : n.press > .02 || n.pedal > .4 ? 'press' : 'free'; if (say !== was) { was = say; line.textContent = v.says[say]; } };
    return [null, el('label', { className: 'slide' }, el('span', { textContent: 'Pedal' }), box), group('ways', 'Brake', beat, ...(drum ? [flip('Parking brake', 'hand')] : []), flip(drum ? 'Worn linings' : 'Worn pads', 'worn')), line];
  }
  // puts the machine on show, or back to how the page has it after a tour
  function show(kind, to) { const now = view().insideNow(); if (now?.key !== kind) { view().enter(kind); view().inside(kind, units[kind].from, to); } else if (now.lit.length || now.toured) { now.toured = false; view().stop({ ...to, from: units[kind].from }); } view().pause(false); }

  // ---- the guided tour: one place after the other, with a short text to each. A stop can be `in` another unit of the same tab
  let playing = false, timer = 0, before = null; const halt = () => { clearTimeout(timer); playing = false; if (before) { [road, helm, brake].forEach((x, k) => Object.assign(x, before[k])); before = null; } };
  function tour(from, i = 0) {
    app.leave(); clearTimeout(timer); const { tour: list, tab } = units[from], s = list[i], kind = s.in || from, v = units[kind], last = i === list.length - 1, end = () => { halt(); open(shared[tab]?.unit || from); }, to = k => k < 0 || k >= list.length ? end() : tour(from, k);
    app.screen(() => tour(from, i)); app.frame({ mode: 'tour', title: inside[tab].name + ', guided tour', up: [inside[tab].name, end], count: `${i + 1} of ${list.length}`, section: '', far: (i + 1) / list.length }); const live = app.live(); Object.assign(live, { kind, next: () => to(i + 1), back: () => to(i - 1) }); app.awake(true);
    const play = el('button', { id: 'play', on: () => { playing = !playing; label(); next(); } }), label = () => { play.innerHTML = playing ? '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M7 4v16M17 4v16" stroke="currentColor" stroke-width="5"/></svg>' : '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M7 3.500v17l14-8.500z" fill="currentColor"/></svg>'; play.setAttribute('aria-label', playing ? 'Pause' : 'Play'); play.title = playing ? 'Pause' : 'Play'; };
    const next = () => { clearTimeout(timer); if (playing) timer = setTimeout(() => { if (document.body.dataset.part || document.hidden) return next(); if (last) { playing = false; label(); } else to(i + 1); }, 3500 + s.text.split(' ').length * 330); }; label(); // time to look, and to read
    $('sheet').replaceChildren(el('div', { id: 'now' }, el('p', { id: 'do', textContent: s.title }), el('p', { textContent: s.text })), el('nav', { className: 'tour' }, play, el('button', { textContent: 'Back', on: live.back, title: 'Left arrow key' }), el('button', { className: 'go', textContent: last ? 'Finish' : 'Next', on: live.next, title: 'Right arrow key' })));
    called = s.names || (s.out ? v.names : s.lit) || [];
    when(kind, () => {
      if (view().insideNow()?.key !== kind) show(kind, {}); view().insideNow().toured = true; if (s.gear) view().shift(s.gear); if (s.road || s.helm || s.brake) { before ||= [road, helm, brake].map(x => ({ ...x })); if (s.road) Object.assign(road, { range: '2H', lock: false, way: 'straight' }, s.road); else if (s.helm) Object.assign(helm, { to: 0, sweep: false }, s.helm); else Object.assign(brake, { pedal: 0, hand: 0, worn: false, pump: false, roll: false }, s.brake); view().hub(); }
      view().flow(s.flow || null); view().turn(quiet || s.speed === 0 ? 0 : v.speed * (s.speed ?? .3) ** 2); view().pause(false); view().stop(s); app.buttons(); next();
    });
  }
  return { open, title: k => 'Look inside: ' + units[k].name, tour, still, halt, names: on => { if (on !== undefined) { namesOn = on; still(true); } return namesOn; }, exploded: () => { const { kind, mode } = app.live(); return !!kind && mode === 'inside' && kept[kind]?.mode === 'out'; }, tours: () => !!units[app.live().kind]?.tour };
}
