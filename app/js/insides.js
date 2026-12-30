// The pages of "Look inside": a tab for each machine, how it is opened, what runs through it, its gears, and its guided tour.
// The texts, gears and tours come from the car's data/inside.js, the 3D view does the rest (viewer.js, inside.js, flow.js)
import { files, parts, areas, car, inside } from './car.js';
import { STROKES } from './inside.js';
import { createNames } from './names.js';

export const kinds = Object.keys(inside);
const quiet = matchMedia('(prefers-reduced-motion: reduce)').matches, kept = {}; // `kept`: how each machine was left
const hex = n => '#' + n.toString(16).padStart(6, '0'), press = (b, on) => { b.setAttribute('aria-pressed', String(on)); return b; }, group = (id, ariaLabel, ...kids) => { const d = document.createElement('div'); Object.assign(d, { id, ariaLabel }); d.setAttribute('role', 'group'); d.append(...kids); return d; };
const MODES = [['cut', 'Cut away'], ['xray', 'X-ray'], ['out', 'Exploded']];

// app: what the page gives: { el, row, rows, fold, frame, leave, when, openPart, home, screen(f), view(), live(), ... }
export function insidePages(app) {
  const { el, row, rows, fold } = app, $ = id => document.getElementById(id);
  const names = createNames($('view'), { name: id => parts[id].name, onPick: id => app.openPart(id) }); let called = null, namesOn = true; // `called`: the parts that a tour names
  const layers = kind => files[kind].inside.clear?.length || 0, state = kind => kept[kind] ||= { run: !quiet, speed: .35, gear: inside[kind].first, mode: 'cut', cut: inside[kind].open, xray: Math.min(2, layers(kind)), out: 1, flow: null };
  const how = at => at.mode === 'cut' ? { cut: at.cut } : at.mode === 'xray' ? { clear: at.xray } : { out: at.out };
  // names are on while everything is apart, and for what a tour points at. They come up when the picture stands still
  function still(on) {
    const view = app.view(), live = app.live(), kind = live.kind, wanted = kind && view?.insideNow() && !document.body.dataset.part && (called || namesOn && state(kind).mode === 'out' && state(kind).out > .3 && inside[kind].names);
    const few = !!called && called !== inside[kind].names; if (on && wanted?.length) names.show(view.spots(wanted, 8, few), ['tour', 'tools', 'keys', 'load'].map($).filter(x => x && !x.hidden), few); else names.hide();
  }
  function slider(name, value, set, step = .01) { const box = el('input', { type: 'range', min: 0, max: 1, step, value, ariaLabel: name }), show = () => box.style.setProperty('--at', box.value * 100 + '%'); box.oninput = () => { show(); set(+box.value); }; show(); return box; }
  const slide = (name, ...a) => el('label', { className: 'slide' }, el('span', { textContent: name }), slider(name, ...a));

  function open(kind, part) {
    const before = app.live().mode; app.leave(); if (!app.browsing() && !['inside', 'tour'].includes(before)) app.view()?.showAll();
    const v = inside[kind], at = state(kind), view = () => app.view(), rig = files[kind].inside; called = null;
    app.screen(() => open(kind)); app.frame({ mode: 'inside', title: 'Look inside', up: [areas.car.name, app.home], section: '' }); const live = app.live(); live.kind = kind; app.awake(false);
    const tabs = group('areas', 'Look inside', ...kinds.map(k => press(el('button', { textContent: inside[k].name, on: () => { if (k !== kind) open(k); } }), k === kind)));
    // how it is opened, and how far
    const amount = el('div', { className: 'slide' }), modes = MODES.filter(([m]) => m === 'cut' || (m === 'xray' ? layers(kind) : rig.apart)), buttons = modes.map(([m, textContent]) => el('button', { textContent, on: () => { at.mode = m; opened(); view()?.open(how(at), false, m === 'out' ? v.fromOut : v.from); if (m === 'out') view()?.flow(null); else view()?.flow(at.flow); still(false); } }));
    function opened() {
      modes.forEach(([m], i) => press(buttons[i], m === at.mode)); const n = layers(kind), name = modes.find(([m]) => m === at.mode)[1];
      amount.replaceChildren(at.mode === 'xray' ? slider(name, at.xray / n, k => { at.xray = Math.round(k * n); view()?.open(how(at), true); }, 1 / n) : slider(name, at[at.mode], k => { at[at.mode] = k; view()?.open(how(at), true); })); $('flows')?.toggleAttribute('hidden', at.mode === 'out'); app.buttons();
    }
    live.open = k => { at.cut = k; opened(); };
    const pace = () => view()?.turn(at.run ? v.speed * at.speed ** 2 : 0), label = () => { run.textContent = at.run ? 'Stop' : 'Run'; }, run = el('button', { id: 'run', on: () => { at.run = !at.run; if (at.run) view()?.pause(false); label(); pace(); } }); label();
    const controls = el('div', { className: 'slides' }, group('modes', 'How it is opened', ...buttons), amount, el('div', {}, run, slide('Speed', at.speed, k => { at.speed = Math.max(.05, k); pace(); })));
    // what runs through it
    const flows = v.flow && el('div', { id: 'flows', className: 'shut' }, el('span', { textContent: 'Show' }), ...Object.entries(v.flow).map(([k, textContent]) => { const dot = el('i'), b = el('button', { on: () => { at.flow = at.flow === k ? null : k; for (const x of flows.querySelectorAll('button')) press(x, x === b && !!at.flow); view()?.flow(at.flow); } }, dot, textContent); dot.style.background = hex(rig.flow[k].hue); return press(b, at.flow === k); }));
    const more = [];
    if (v.gears) {
      const line = el('p', { id: 'does' }), ratio = el('b'), gears = [], shut = {}, says = k => rig.gears[at.gear].includes(k);
      const show = () => { for (const b of gears) press(b, b.textContent === at.gear); for (const k in shut) press(shut[k], says(k)); const r = v.ratios[at.gear]; ratio.textContent = r ? `Ratio ${r.toFixed(3)} : 1` : ''; line.replaceChildren(v.gears[at.gear], ratio.textContent ? ' ' : '', ratio); };
      for (const g of v.order) gears.push(el('button', { textContent: g, on: () => { at.gear = g; view()?.shift(g); show(); } }));
      for (const [k, id] of Object.entries(v.packs)) shut[k] = el('button', { textContent: k, title: parts[id].name, on: () => app.openPart(id) });
      more.push(group('gears', 'Gear', ...gears), line, el('div', { className: 'shut' }, el('span', { textContent: 'Closed' }), ...Object.values(shut))); live.show = show; show();
    } else if (rig.cylinders) {
      const boxes = rig.cylinders.map(c => el('i', { textContent: c.n })), was = [];
      live.turn = a => boxes.forEach((b, i) => { const s = view().rigOf(kind)?.strokeOf(i, a); if (s && was[i] !== s) { was[i] = s; b.style.background = hex(s[2]); b.title = s[1]; } });
      more.push(el('ul', { className: 'strokes' }, ...[2, 3, 0, 1].map(i => STROKES[i]).map(([, name, hue]) => { const dot = el('i'); dot.style.background = hex(hue); return el('li', {}, dot, name); })), el('div', { className: 'cylinders' }, el('span', { textContent: 'Cylinders' }), ...boxes));
    }
    $('sheet').replaceChildren(...[tabs, controls, flows, ...more, el('div', { className: 'folds' }, ...v.groups.map(([name, ids]) => fold('inside ' + kind + name, name, ids.length, rows(ids.map(id => row(parts[id].name, '', () => app.openPart(id))))))), el('p', { className: 'note', textContent: v.note })].filter(Boolean)); opened();
    app.when([kind], areas[kind].name, () => { show(kind, how(at)); if (v.gears) { view().shift(at.gear, true); live.show(); } view().flow(at.mode === 'out' ? null : at.flow); pace(); app.buttons(); if (part) app.openPart(part); });
  }
  // puts the machine on show, or back to how the page has it after a tour
  function show(kind, to) { const view = app.view(), now = view.insideNow(); if (now?.key !== kind) { view.enter(kind); view.inside(kind, inside[kind].from, to); } else if (now.lit.length || now.toured) { now.toured = false; view.stop({ ...to, from: inside[kind].from }); } view.pause(false); }

  // ---- the guided tour: one place after the other, with a short text to each
  let playing = false, timer = 0; const halt = () => { clearTimeout(timer); playing = false; };
  function tour(kind, i = 0) {
    app.leave(); clearTimeout(timer); const v = inside[kind], list = v.tour, s = list[i], last = i === list.length - 1, end = () => { halt(); open(kind); }, to = k => k < 0 ? end() : k >= list.length ? end() : tour(kind, k);
    app.screen(() => tour(kind, i)); app.frame({ mode: 'tour', title: v.name + ', guided tour', up: [v.name, end], count: `${i + 1} of ${list.length}`, section: '', far: (i + 1) / list.length }); const live = app.live(); Object.assign(live, { kind, tour: true, next: () => to(i + 1), back: () => to(i - 1) }); app.awake(true);
    const play = el('button', { id: 'play', on: () => { playing = !playing; label(); next(); } }), label = () => { play.innerHTML = playing ? '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M7 4v16M17 4v16" stroke="currentColor" stroke-width="5"/></svg>' : '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M7 3.5v17l14-8.500z" fill="currentColor"/></svg>'; play.setAttribute('aria-label', playing ? 'Pause' : 'Play'); play.title = playing ? 'Pause' : 'Play'; };
    const next = () => { clearTimeout(timer); if (playing) timer = setTimeout(() => { if (document.body.dataset.part || document.hidden) return next(); if (last) { halt(); label(); } else to(i + 1); }, 3500 + s.text.split(' ').length * 330); }; label(); // time to look, and to read
    $('sheet').replaceChildren(el('div', { id: 'now' }, el('p', { id: 'do', textContent: s.title }), el('p', { textContent: s.text })), el('nav', { className: 'tour' }, play, el('button', { textContent: 'Back', on: live.back, title: 'Left arrow key' }), el('button', { className: 'go', textContent: last ? 'Finish' : 'Next', on: live.next, title: 'Right arrow key' })));
    called = s.names || (s.out ? v.names : s.lit) || [];
    app.when([kind], areas[kind].name, () => { const view = app.view(); if (view.insideNow()?.key !== kind) show(kind, {}); view.insideNow().toured = true; if (s.gear) view.shift(s.gear); view.flow(s.flow || null); view.turn(quiet || s.speed === 0 ? 0 : v.speed * (s.speed ?? .3) ** 2); view.pause(false); view.stop(s); app.buttons(); next(); });
  }
  return { open, tour, still, halt, names: on => { if (on !== undefined) { namesOn = on; still(true); } return namesOn; }, exploded: () => { const k = app.live().kind; return !!k && app.live().mode === 'inside' && kept[k]?.mode === 'out'; } };
}
