import { THREE, setup, get, build } from './scene.js';
import { OrbitControls } from '../lib/OrbitControls.js';
import { MeshBVH, acceleratedRaycast } from '../lib/three-mesh-bvh.module.js';
import * as F from './fade.js';
import * as places from './places.js';
import * as I from './inside.js';
import { car, bodyPanels, hood, together, isWiring } from './car.js';

const V = a => new THREE.Vector3(...a);
const ease = t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
const span = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
const finger = matchMedia('(pointer: coarse)').matches, SLIP = finger ? 12 : 4, NEAR = finger ? [6, 13] : [4]; // a finger is less exact than a mouse
const LOOP = 5.4, panels = new Set(bodyPanels); // sheet metal: a tap or a look goes past it to what it carries

export async function createViewer(canvas, { paths, parts, areas, files, onFrame, onMoved, onPick, onHover, onPeel, onTurn, onOpen, onStill, absent = () => false, resting = () => ({}) }) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, stencil: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); renderer.localClippingEnabled = true;
  const scene = setup(renderer); scene.background = null;
  const camera = new THREE.PerspectiveCamera(32, 1, .05, 190);
  camera.position.set(0, 9, 12);
  const controls = new OrbitControls(camera, canvas);
  Object.assign(controls, { enableDamping: true, dampingFactor: .09, minDistance: .25, maxDistance: 110, zoomToCursor: true }); controls.mouseButtons.MIDDLE = THREE.MOUSE.PAN;
  controls.target.set(0, -1, 0);
  // names beside the parts come up once the picture stands still, and go as soon as it moves
  let steady = true, lastMove = 0; const stirred = () => { lastMove = performance.now(); if (steady) { steady = false; onStill?.(false); } };
  let fly = null, dirty = 3, moved = false, roamed = false, look = true, stale = true;
  controls.addEventListener('start', () => { fly = null; moved = true; if (sel) sel.back = null; if (pre) { pre.back = null; pre.free = true; } });
  controls.addEventListener('change', () => { dirty = 2; look = true; stirred(); if (moved) { roamed = true; onMoved?.(); } });
  // turning goes around the selected part, wherever it is on screen: OrbitControls turns around its target, the rest of the arc is added here
  const spin = controls.update.bind(controls), o0 = new THREE.Vector3(), o1 = new THREE.Vector3(), a0 = new THREE.Vector3(), arc = new THREE.Vector3(), q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), eul = new THREE.Euler();
  const facing = (o, q) => q.setFromEuler(eul.set(Math.acos(Math.min(1, Math.max(-1, o.y / o.length()))) - Math.PI / 2, Math.atan2(o.x, o.z), 0, 'YXZ'));
  controls.update = dt => {
    o0.subVectors(camera.position, controls.target); a0.copy(controls.target); const out = spin(dt); if (!sel || fly) return out;
    o1.subVectors(camera.position, controls.target); facing(o0, q0); facing(o1, q1); if (q0.angleTo(q1) < 1e-5) return out;
    arc.subVectors(a0, sel.pivot); a0.copy(arc).applyQuaternion(q0.invert()).applyQuaternion(q1).sub(arc); camera.position.add(a0); controls.target.add(a0); return out;
  };

  const root = new THREE.Group(), den = new THREE.Group(); scene.add(root); // hold what `add` brings in: the car, and what is inside its engine and transmission. Only one of the two is ever in the scene
  const nodes = {}, home = {}, owner = {};
  const adopt = o => { nodes[o.name] = o; if (!o.meshes) { o.meshes = []; o.fade = { k: 0, to: 0 }; o.traverse(m => { if (m.isMesh) { o.meshes.push(m); m.raycast = m.userData.loose ? () => {} : acceleratedRaycast; m.userData.base = m.material; const g = m.geometry; if (!g.boundingSphere) g.computeBoundingSphere(); m.userData.r = g.boundingSphere.radius * Math.abs(m.getWorldScale(new THREE.Vector3()).x); m.castShadow = !o.inside && m.userData.r > .06; if (o.inside) { m.userData.inside = true; m.receiveShadow = false; } } }); } home[o.name] = { p: o.position.clone(), q: o.quaternion.clone(), s: o.scale.clone() }; };
  for (const id in parts) if (!parts[id].hidden) for (const n of parts[id].nodes) owner[n] = id;
  // ---- the whole car is always on show. A job works with some of the model files (`work`, null = no job is open); what belongs to others,
  // or to the other side of the car, is `others`: it goes faint as soon as it is in front of the part a step is about
  let area = null, work = null; const guests = new Set(), others = new Set(), loaded = {};
  const border = () => { others.clear(); if (work) for (const n in nodes) if (!work.includes(parts[owner[n]]?.file || 'base') && !guests.has(n) || one && nodes[pair(n)] && n.endsWith('_r') !== !!hand || one && parts[owner[n]]?.side && parts[owner[n]].side !== (hand ? 'passenger' : 'driver')) others.add(n); };
  function side(h) { if (h === hand) return; hand = h; for (const id in parts) if (parts[id].nodes.some(n => nodes[n + '_r'])) measure(id); }
  // ---- sides: the passenger's side has the driver's node names with _r. `hand` is the side that is worked on, `one` is set while only that side is on show.
  let hand = '', one = false; const pair = n => n.endsWith('_r') ? n.slice(0, -2) : n + '_r', twin = n => hand && nodes[n + '_r'] ? n + '_r' : n, list = id => (parts[id]?.nodes || []).map(twin);
  const over = id => !!hand && (!id || list(id).some((n, i) => n !== parts[id].nodes[i])), W = (a, id) => over(id) ? new THREE.Vector3(-a[0], a[1], a[2]) : V(a);
  // ---- inside the engine or the transmission: only what that model file holds is on show. Its rig moves it, and its housings are cut open towards the camera
  const rigs = {}, plane = new THREE.Plane(new THREE.Vector3(1, 0, 0), 1e3), plane2 = plane.clone(); let within = null, cutAt = 0, outAt = 0; // `plane2` cuts what turns inside: it goes as far as the middle and back again
  // `within`: { key, rig, set: its objects, angle, speed, cut and out: how far it is cut away and taken apart, 0 to 1, clear: how many layers are see-through, to: { cut, out } where these are going, lit: parts that a tour points at }
  const spare = n => { const p = parts[owner[n]]; return !!p && absent(owner[n]); };
  // ---- the hood: off the car while a job in the engine bay is open, otherwise closed or raised by hand
  const lids = [{ ...hood, area: 'bay' }, ...(hood.more ? [hood.more] : [])].map(l => ({ ...l, set: new Set(l.parts.flatMap(id => parts[id]?.nodes || [])) })), lid = new Set(lids.flatMap(l => [...l.set])), raise = { k: 0, to: 0 }; // one lid at each end of the car
  const lidOff = n => !!work && lids.some(l => l.area === area && (n === undefined || l.set.has(n)));
  const lift = () => { if (!raise.k) return; hold(Object.fromEntries(lids.flatMap(l => l.parts.filter(id => parts[id] && !held[id]).map(id => [id, l.pose]))), ease(raise.k)); };
  function swing(d) { if (raise.k === raise.to) return; raise.k = still || Math.abs(raise.to - raise.k) <= d ? raise.to : raise.k + Math.sign(raise.to - raise.k) * d; for (const n of lid) if (nodes[n]) { nodes[n].position.copy(home[n].p); nodes[n].quaternion.copy(home[n].q); nodes[n].scale.copy(home[n].s); } lift(); stale = true; dirty = 2; if (raise.k === raise.to) { look = true; settle(); } }
  const of = id => list(id).map(n => nodes[n]).filter(Boolean);
  const box = id => { const b = new THREE.Box3(); for (const o of of(id)) b.expandByObject(o); return b; };
  const middle = {}, size = {};
  // `head`: middle and size of what is seen of a bolt, so arrows and labels stay on its head and not on its shaft
  const measure = id => { const h = parts[id].head; if (h) { middle[id] = V(h.at); size[id] = h.size; return; } const b = box(id); middle[id] = b.getCenter(new THREE.Vector3()); size[id] = b.getSize(new THREE.Vector3()).length(); };
  // where every part stands on the car, before a step moves it: the middle of its box on the driver's side. See places.js
  const stand = {}, follow = o => places.follow(o, stand);
  function locate(id) {
    const p = parts[id], b = new THREE.Box3(); if (stand[id]) return;
    for (const n of p.nodes) if (nodes[n]) b.expandByObject(nodes[n]); if (b.isEmpty()) return;
    stand[id] = b.getCenter(new THREE.Vector3()).toArray(); p.anchor = places.follow({ anchor: p.anchor, was: p.was }, stand, id).anchor; if (p.head) p.head = places.follow({ head: p.head, was: p.head.was }, stand, id).head;
  }
  for (const id in parts) { locate(id); measure(id); }

  // centre lines, measured from their start in model units (1 = 10 cm)
  const lines = {};
  for (const k in paths) {
    const p = paths[k].map(V), d = [0]; for (let i = 1; i < p.length; i++) d.push(d[i - 1] + p[i].distanceTo(p[i - 1]));
    const L = d.at(-1);
    lines[k] = { L, at(s) { s = Math.min(L - 1e-4, Math.max(0, s)); let i = 1; while (d[i] < s) i++; const t = (s - d[i - 1]) / (d[i] - d[i - 1]);
      const a = p[Math.max(0, i - 2)], b = p[Math.min(p.length - 1, i + 1)]; return { p: p[i - 1].clone().lerp(p[i], t), t: b.clone().sub(a).normalize() }; } };
  }
  const dist = (v, L) => typeof v === 'string' ? L - parseFloat(v.slice(4)) : v;

  // hand lamp: rides with the camera and lights deep corners when a step looks into them
  const lamp = new THREE.PointLight(0xfff4e0, 0, 0, 1.2); scene.add(lamp);

  const under = new THREE.DirectionalLight(0xf4f7ff, 0); scene.add(under, under.target);

  // ---- highlight
  let step = null, focus = null, sel = null, pre = null, ghosts = [], away = null, t0 = 0, lit = [], thin = [], running = true;
  // what a mesh wears: glass while it is faint, else its glow or see-through copy, else its own material
  const dress = m => { const k = m.userData.k > 0, ghosted = m.userData.thin, clear = m.userData.cut ? m.userData.cut === plane2 ? glassCut2 : glassCut : glass; m.material = k ? clear : m.userData.skin || m.userData.base; m.onBeforeRender = k ? clear.tell : () => {}; for (const c of m.children) c.visible = !k && m.userData.edge; m.renderOrder = k ? lone() ? m.userData.wired ? -6 : -5 : 5 : m.userData.skin?.blending === THREE.CustomBlending ? 1 : 0; m.castShadow = !k && !ghosted && !m.userData.inside && m.userData.r > .06; };
  const twinOf = base => { const c = base.clone(); c.clippingPlanes = base.clippingPlanes; return c; }; // a clone would get a cutting plane of its own
  const wear = (m, c, list) => { if (m.userData.skin) return; m.userData.skin = c; list.push(m); dress(m); };
  let plain = [], body = 1; // the selected part in its own look while another is previewed, and how solid it is
  const clearLight = () => { for (const m of [...lit, ...thin, ...plain]) { if (m.userData.thin) m.userData.skin.dispose(); m.userData.skin = null; m.userData.thin = false; dress(m); } lit = []; thin = []; plain = []; };
  // see-through copies of parts that stay on the car but block the view
  const ghost = id => { for (const o of of(id)) for (const m of o.meshes) { if (m.userData.skin) continue; const c = twinOf(m.userData.base); c.transparent = true; c.opacity = (sel ? .035 : .09) * (c.color.r + c.color.g + c.color.b > 1.8 ? .4 : 1); /* white panels would stand out */ c.depthWrite = false; m.userData.thin = true; wear(m, c, thin); } };
  const light = id => { for (const o of of(id)) for (const m of o.meshes) { if (m.userData.skin) continue; const base = m.userData.base; let c = m.userData.glow; if (!c) glow(c = m.userData.glow = twinOf(base), base, m.userData.loose ? 0 : size[id]); c.color.copy(base.color); if (sel?.linked && size[id] > .9 && !base.userData.wide) c.color.multiplyScalar(2.2); wear(m, c, lit); } };
  const calmly = id => { for (const o of of(id)) for (const m of o.meshes) { const base = m.userData.base; let c = m.userData.plain; if (!c) { c = m.userData.plain = twinOf(base); c.onBeforeCompile = base.onBeforeCompile; c.customProgramCacheKey = base.customProgramCacheKey; c.blending = THREE.CustomBlending; } c.opacity = base.opacity * body; wear(m, c, plain); } };
  // paint-mark glow: strongest on the outline so the part keeps its own look; small parts glow all over
  function glow(c, base, s) {
    const flat = s < .5 ? .85 : .1;
    c.emissive = new THREE.Color(0xffc400); c.customProgramCacheKey = () => 'glow' + flat + (base.userData.wide ? 'wire' : '');
    c.onBeforeCompile = sh => { base.onBeforeCompile(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_begin>', `totalEmissiveRadiance *= ${flat.toFixed(2)} + 2.6 * pow(1. - saturate(dot(normalize(vViewPosition), normal)), 2.2);
#include <lights_fragment_begin>`); };
  }

  // ---- hidden, isolated and faint parts. All kept by part id.
  const glass = F.glass(), glassCut = F.glass(glass), glassCut2 = F.glass(glass), night = matchMedia('(prefers-color-scheme: dark)'); let hidden = [], iso = null, bare = false, past = [], trace = null, web = false; // `trace`: the objects of the circuit on show, or with `web` all the wiring of the car
  const lone = () => iso || trace, wiry = n => isWiring(parts[owner[n]]), weave = () => { trace = Object.keys(nodes).filter(n => wiry(n) && !n.includes('_loom_')); }; // the tape around modeled wires (`_loom_`) goes faint, so their colors show
  // with a part isolated the faint car is drawn first and its depth wiped, so nothing crosses the part
  const wipe = new THREE.Mesh(new THREE.PlaneGeometry(.001, .001), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); Object.assign(wipe, { renderOrder: -1, frustumCulled: false, visible: false, onBeforeRender: r => r.clearDepth() }); scene.add(wipe);
  const auto = new Set(), veil = new Set(), need = new Set(), gone = new Set(), stay = new Set(), shell = new Set(), moving = new Set();
  // a part and what goes with it: the clamps and bolts that hold it first, its cap and its plug
  const kit = id => [id, ...Object.keys(parts).filter(k => parts[k].holds?.[0] === id || parts[k].axis && !parts[k].holds && parts[k].on?.[0] === id)];
  const fill = (set, ids, both) => { set.clear(); for (const id of ids) for (const n of list(id)) { set.add(n); if (both && nodes[pair(n)]) set.add(pair(n)); } };
  let fresh = true; // `fresh`: the first look at a new step, which starts from a solid car
  // what hides and shows as one: a part, on one side of the car
  const lot = n => { const id = owner[n] || n; return n.endsWith('_r') && nodes[pair(n)] ? id + '_r' : id; }, lotOf = id => lot(list(id)[0]), big = k => size[k] || size[k.replace(/_r$/, '')] || 1;
  // screws, clamps and covers go faint with the part they sit on
  const sits = {}; for (const id in parts) for (const k of kit(id)) if (k !== id) sits[k] ??= id;
  const withIt = (set, n) => { const k = lot(n), r = k.endsWith('_r') ? '_r' : ''; if (set.has(k)) return true; for (let id = sits[owner[n]], i = 0; id && i < 4; id = sits[id], i++) if (set.has(id + r) || set.has(id)) return true; return false; };
  const faint = n => !mine(n) && (withIt(veil, n) || !need.has(n) && (!!within?.glass.has(n) || (lone() ? !stay.has(n) : withIt(auto, n))));
  // the body around the car: what the files marked `shell` hold, and whatever is held only by that. A part of such a file with `area: 'cabin'` sits inside, like the mirror switch.
  const outside = id => !!files[parts[id]?.file]?.shell && parts[id].area !== 'cabin';
  const onShell = (id, seen = []) => { const by = [sits[id], ...parts[id]?.on || []].filter(k => k && !seen.includes(k)); return outside(id) || by.length > 0 && by.every(k => onShell(k, [...seen, id])); };
  const shells = () => { const known = {}; shell.clear(); for (const n in nodes) if (owner[n] && (known[owner[n]] ??= onShell(owner[n]))) shell.add(n); }; shells();
  // a job on the body itself keeps it on
  const onBody = () => { const id = step?.part || focus?.id; return !!id && list(id).some(n => shell.has(n)); }, stripped = () => bare && !onBody();
  const mine = n => !!sel && list(sel.id).includes(n) || !!pre && list(pre.id).includes(n);
  const cleared = n => ghosts.length > 0 && !sel && !!parts[owner[n]]?.dense && ghosts.includes(owner[n]); // a radiator seen through is a fog of lines, so it goes away instead
  const shown = n => within ? within.set.has(n) && (mine(n) || !gone.has(n)) : !nodes[n].inside && !cleared(n) && (mine(n) || need.has(n) && !away?.has(n) || !away?.has(n) && !gone.has(n) && !(lid.has(n) && lidOff(n)) && !(stripped() && shell.has(n) && !stay.has(n)) && (away || !spare(n))); // a spare part is not on the car until a step fits it
  // bring every object in line with what is hidden and faint; `now` skips the fade
  function settle(now) {
    fill(need, step ? [step.part, ...(step.with || []), ...(step.fits || []), ...(step.removes || [])] : focus ? [focus.id] : within?.lit || []); fill(gone, hidden.flatMap(kit).concat(within?.off || []), true); fill(stay, iso ? kit(iso) : []); if (trace && !iso) for (const n of trace) stay.add(n);
    // lines are dark on the light stage and light over dark metal
    const theme = document.documentElement.dataset.theme, xray = !lone() && within?.glass.size > 0, paper = (lone() || xray) && !(theme ? theme === 'dark' : night.matches); glass.uniforms.ink.value.setScalar(paper ? .1 : .86); glass.uniforms.face.value = iso ? .02 : web ? .02 : trace ? .012 : xray ? .045 : .035; glass.uniforms.edge.value = iso ? .34 : web ? .26 : trace ? .2 : xray ? .5 : .42;
    for (const n in nodes) { const o = nodes[n], to = !faint(n) ? 0 : trace && !iso && wiry(n) ? .85 : 1; o.visible = shown(n); if (o.fade.to !== to || now && o.fade.k !== to) { o.fade.to = to; if (now || still || !o.visible || mine(n)) wane(o, to); else moving.add(o); } }
    if (wipe.visible !== !!lone()) { wipe.visible = !!lone(); for (const n in nodes) if (nodes[n].fade.k) nodes[n].meshes.forEach(dress); }
    for (const n in nodes) for (const m of nodes[n].meshes) { if (m.userData.base.name === 'wire_jacket') m.visible = !trace; if (m.userData.wired) m.receiveShadow = !trace; } // the wires inside a cable show their colors
    scene.environmentIntensity = lone() ? 2.2 : 1.15; dirty = 3; stale = true;
  }
  function wane(o, k) { const was = o.fade.k > 0; o.fade.k = k; for (const m of o.meshes) { m.userData.k = k; if (was !== k > 0) dress(m); } }
  let clock = 0;
  function fading(now, force) { const d = Math.min(.05, now - clock) / .22; clock = now; swing(force ? 1 : d * .3);
    if (pre) { const to = veil.has(lotOf(sel.id)) ? .35 : 1; if (body !== to) { body = force || still || Math.abs(to - body) <= d ? to : body + Math.sign(to - body) * d; for (const m of plain) m.userData.skin.opacity = m.userData.base.opacity * body; dirty = 2; } }
    if (!moving.size) return; for (const o of moving) { const { k, to } = o.fade; if (force || Math.abs(to - k) <= d) { wane(o, to); moving.delete(o); } else wane(o, k + Math.sign(to - k) * Math.max(d, .02)); } stale = true; dirty = 2; }
  night.addEventListener('change', () => settle());

  // ---- what is in the way of the selected part, or right in front of the camera
  const probe = camera.clone(), haze = {}; let swept = 0;
  // taken where the part sits on the car, even if a step is moving it right now
  const still0 = o => { const h = home[o.name], p = o.position.clone(), q = o.quaternion.clone(), s = o.scale.clone(); o.position.copy(h.p); o.quaternion.copy(h.q); o.scale.copy(h.s); o.updateMatrixWorld(true); const c = o.meshes.filter(m => !m.userData.loose).map(F.cloud); o.position.copy(p); o.quaternion.copy(q); o.scale.copy(s); o.updateMatrixWorld(true); return c; };
  const pointsOf = o => { if (o.clouds) return o.clouds; if (!within?.out) return o.clouds = still0(o); const k = within.out; come(0); o.clouds = still0(o); come(k); return o.clouds; }, cloudsOf = o => { const all = pointsOf(o); return !within ? all : within.out ? spread(o, all) : o.cut ? left(o, all) : all; };
  // the same points where the part is while everything is taken apart
  const spread = (o, all) => { if (o.outAt !== outAt) { o.outAt = outAt; let i = 0; const old = o.spread || []; o.spread = o.meshes.filter(m => !m.userData.loose).map((m, k) => { const c = all[i++], { x, y, z } = within.rig.gone(o, m, o1), p = old[k]?.p || new Float32Array(c.n * 3); for (let j = 0; j < c.n * 3; j += 3) { p[j] = c.p[j] + x; p[j + 1] = c.p[j + 1] + y; p[j + 2] = c.p[j + 2] + z; } return { p, n: c.n, s: c.s }; }); } return o.spread; };
  const left = (o, all) => { if (o.cutAt !== cutAt) { o.cutAt = cutAt; const { normal: { x, y, z }, constant: w } = o.cut; o.left = all.map(c => { const p = new Float32Array(c.n * 3); let n = 0; for (let i = 0; i < c.n * 3; i += 3) if (c.p[i] * x + c.p[i + 1] * y + c.p[i + 2] * z + w >= 0) { p.set(c.p.subarray(i, i + 3), n * 3); n++; } return { p, n, s: c.s }; }); } return o.left; };
  const prepare = () => { const end = performance.now() + 6; const wait = () => performance.now() > end; clearTimeout(soon);
    for (const n in nodes) if (!nodes[n].clouds) { pointsOf(nodes[n]); if (wait()) return soon = setTimeout(prepare, 30); }
    // a search tree per mesh, so finding the part under the pointer takes no time
    for (const n in nodes) for (const { geometry: g, userData: u } of nodes[n].meshes) if (!g.boundsTree && !u.loose) { g.boundsTree = new MeshBVH(g, { indirect: true }); if (wait()) return soon = setTimeout(prepare, 20); } }; let soon = 0;
  const byPart = () => { for (const k in haze) haze[k].length = 0; for (const n in nodes) if (shown(n) && !(raise.to && lid.has(n)) && !(lone() && !stay.has(n) && !need.has(n) && !mine(n))) (haze[lot(n)] ||= []).push(...cloudsOf(nodes[n])); };
  function sweep(cam, now) {
    look = false; swept = now; let change = false; const put = (id, on, set = auto) => { if (on === set.has(id)) return; change = true; if (on) set.add(id); else set.delete(id); };
    if (pre) clear(cam, put); if (pre && !pre.free) { if (change) settle(); return; } // what is faint for the selected part waits as it is
    if (!sel && !roamed && !work) { for (const id of auto) put(id, false); if (change) settle(); return; }
    const own = sel && lotOf(sel.id), alone = iso && lotOf(iso), about = step?.part || focus?.id, strangers = new Set([...others].map(lot).filter(id => sel || !step?.keep?.includes(id))); // `keep` holds a part solid that the step is about, like the wheel between two chocks
    // how far away the work is: what belongs to others goes faint when it covers the part, or stands well in front of it
    const deep = work && !sel ? about ? o1.copy(middle[about]).sub(cam.position).dot(cam.getWorldDirection(o0)) : last?.from ? V(last.at).distanceTo(V(last.from)) : 0 : 0;
    F.aim(cam); byPart(); const main = sel ? own : work && about && lotOf(about); if (main && haze[main]) F.keep(haze[main]);
    const found = []; for (const id in haze) { if (id === own || id === alone || !haze[id].length) continue; if (!sel && !roamed && !strangers.has(id)) { put(id, false); continue; } F.check(haze[id]); found.push([id, F.facts.near, F.facts.cover]); }
    const reach = sel ? cam.position.distanceTo(sel.pivot) * .6 : Infinity, busy = F.covered() > .5 ? .05 : .16;
    for (const [id, near, cover] of found) { const was = auto.has(id) && !fresh, lim = Math.min(1.3, Math.max(.4, big(id) * .3)) * (was ? 1.3 : 1); put(id, strangers.has(id) && near < deep * (was ? .5 : .45) || roamed && near < Math.min(lim, reach * (was ? 1.3 : 1)) || (sel || strangers.has(id)) && cover > (sel ? busy : .06) * (was ? .5 : 1)); }
    for (const g of together) if (!sel && g.some(id => strangers.has(id) && auto.has(id))) for (const id of g) if (strangers.has(id)) put(id, true);
    fresh = false; if (change) settle();
  }
  // clear the way to the previewed part, and to the selected one if the camera had to move
  function clear(cam, put) {
    F.aim(cam); byPart(); const found = new Set();
    const pass = (id, lim) => { if (!haze[id] || panels.has(id)) return; F.keep(haze[id]); for (const k in haze) if (k !== id && k !== lotOf(pre.id) && haze[k].length && !found.has(k)) { F.check(haze[k]); if (F.facts.cover > lim * (veil.has(k) ? .5 : 1)) found.add(k); } };
    const key = lotOf(pre.id); pass(key, .05); pass(key, F.covered() > .15 ? .01 : .05); if (pre.back) pass(lotOf(sel.id), .16);
    for (const k in haze) put(k, found.has(k), veil);
  }
  // zooming closes in on whatever is under the pointer, so it never slows down in front of something faint
  function aimAt(x, y, out) {
    F.aim(camera); const r = canvas.getBoundingClientRect(), X = (x - r.left) / r.width * 2 - 1, Y = 1 - (y - r.top) / r.height * 2, far = camera.position.distanceTo(controls.target); let d = Infinity;
    for (const n in nodes) if (shown(n) && !faint(n) && !(raise.to && lid.has(n))) d = F.depth(cloudsOf(nodes[n]), X, Y, d);
    if (d === Infinity) { const id = sel?.id || iso; d = id ? arc.copy(middle[id]).sub(camera.position).dot(camera.getWorldDirection(o1)) : far; }
    if (out) d = Math.max(d, far); d = Math.min(controls.maxDistance, Math.max(controls.minDistance, d));
    controls.target.copy(camera.position).addScaledVector(camera.getWorldDirection(o1), d);
  }
  canvas.addEventListener('wheel', e => { controls.zoomSpeed = 2.4; aimAt(e.clientX, e.clientY, e.deltaY > 0); }, { capture: true, passive: true });

  // the details lie over the right of the view: `cover` is that share of it, and a flight to a part ends beside them
  let cover = 0; const free = () => 1 - 2 * cover;
  const beside = (p, a) => { const cam = probe; cam.copy(camera); cam.position.copy(p); cam.lookAt(a); const v = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion).multiplyScalar(cover * p.distanceTo(a) * Math.tan(camera.fov * Math.PI / 360) * camera.aspect); return [p.clone().add(v), a.clone().add(v)]; };
  const flight = (p, a, d = 1.1) => { fly = { d, t: performance.now() / 1000, p0: camera.position.clone(), a0: controls.target.clone(), p1: p, a1: a }; };
  // look ahead: clear the way for where the camera is going
  const there = () => { probe.copy(camera); if (fly) { probe.position.copy(fly.p1); probe.lookAt(fly.a1); } probe.updateMatrixWorld(); return probe; };
  const ahead = () => sweep(fly ? there() : camera, 0);

  // ---- preview: another part takes the highlight for a moment
  let later = 0;
  const letGo = () => { const back = pre?.back; clearTimeout(later); pre = null; body = 1; veil.clear(); return back; };
  // the least the camera has to move to show a part, if it has to: never turned, only shifted and moved back, or closer to a speck
  function nudge(id) {
    const cam = there(), ky = Math.tan(cam.fov * Math.PI / 360), kx = ky * cam.aspect, low = ky * Math.max(.4, 1 - 150 / canvas.clientHeight), v = new THREE.Vector3(), local = k => of(k).flatMap(cloudsOf).flatMap(c => Array.from({ length: c.n }, (_, i) => v.fromArray(c.p, i * 3).applyMatrix4(cam.matrixWorldInverse).clone()));
    const kr = kx * free(), inside = q => q.z < -.03 && q.x > q.z * kx && q.x < -q.z * kr && Math.abs(q.y) < -q.z * ky, pts = local(id), seen = pts.filter(q => inside(q) && q.y > q.z * low), b = new THREE.Box2(); for (const q of seen) b.expandByPoint(at.set(q.x / kx, q.y / ky).divideScalar(-q.z));
    const d = seen.length ? b.getSize(new THREE.Vector2()) : at.set(0, 0), px = Math.max(d.x * canvas.clientWidth, d.y * canvas.clientHeight) / 2, on = seen.length >= pts.length * (px > canvas.clientWidth * .4 ? .08 : px > 70 ? .2 : .5); if (on && px > 14) return null;
    const mid = middle[id].clone().applyMatrix4(cam.matrixWorldInverse), own = local(sel.id), hub = sel.pivot.clone().applyMatrix4(cam.matrixWorldInverse), keep = pts.map(q => q.lerp(mid, .2)).concat(own.every(inside) ? own : inside(hub) ? [hub] : []);
    const lim = [[kr - kx * .16, kx * .84], [ky * .8, low]].map(([k, j], i) => { let lo = -Infinity, hi = Infinity; for (const q of keep) { const c = q.getComponent(i); lo = Math.max(lo, c + k * q.z); hi = Math.min(hi, c - j * q.z); } return { k, j, lo, hi }; }); // the buttons lie along the bottom
    const back = Math.max(on ? mid.z * (1 - px / 40) : 0, ...lim.map(l => (l.lo - l.hi) / (l.k + l.j)), ...keep.map(q => .5 + q.z)), [x, y] = lim.map(l => Math.min(l.hi + l.j * back, Math.max(l.lo - l.k * back, 0)));
    v.set(x, y, back).applyQuaternion(cam.quaternion); return v.length() < .02 ? null : { p: v.clone().add(cam.position), a: v.add(fly ? fly.a1 : controls.target) };
  }
  function preview(id) {
    if (!sel || id === sel.id || id && !of(id).length) id = null; if (!sel || id === (pre?.id || null)) return;
    if (!id) { const b = letGo(); if (b) flight(b.p, b.a, .7); mark(); look = true; return; }
    clearTimeout(later); pre = { id, back: pre?.back || null, free: false, at: spot(id) }; mark(); ahead();
    later = setTimeout(() => { if (!pre || pre.free) return; const to = nudge(id); if (!to) return; pre.back ||= fly ? { p: fly.p1, a: fly.a1 } : { p: camera.position.clone(), a: controls.target.clone() }; flight(to.p, to.a, .7); pre.at = spot(id); ahead(); }, 240);
  }
  // a point on the part itself for its label, near its middle and on screen
  function spot(id, m = parts[id].anchor ? W(parts[id].anchor, id) : middle[id]) { const cam = there(), v = new THREE.Vector3(), out = m.clone(); let best = Infinity; for (const c of of(id).flatMap(cloudsOf)) for (let i = 0; i < c.n; i++) { v.fromArray(c.p, i * 3); o1.copy(v).project(cam); const d = v.distanceToSquared(m) + (o1.z > 1 || o1.x < -.9 || o1.x > free() - .1 || Math.abs(o1.y) > .8 ? 1e4 : 0); if (d < best) { best = d; out.copy(v); } } return out; }
  // the same for the selected part, picked once: the nearest point that nothing solid covers. The view may turn after that, the point stays
  function seat(id, m) {
    sel.lost = false; const near = spot(id, m), cam = there(), p = new THREE.Vector3(), own = new Set(of(id).flatMap(o => o.meshes)), list = solid(), all = of(id).flatMap(cloudsOf).flatMap(c => Array.from({ length: c.n }, (_, i) => new THREE.Vector3().fromArray(c.p, i * 3))).filter(v => { p.copy(v).project(cam); return p.z < 1 && p.x > -.9 && p.x < free() - .1 && Math.abs(p.y) < .8; }).sort((a, b) => a.distanceToSquared(near) - b.distanceToSquared(near));
    for (let i = 0; i < all.length; i = Math.max(i + 1, Math.floor(i * 1.5))) { const hit = (ray.set(cam.position, p.copy(all[i]).sub(cam.position).normalize()), hits(list)[0]); if (hit && own.has(hit.object)) { sel.mesh = hit.object; return hit.point; } }
    // big flat panels have their corners out of sight: look over the screen instead, from the middle out
    for (const [x, y] of Array.from({ length: 80 }, (_, i) => [(i % 10 - 4.5) / 5.5, (Math.floor(i / 10) - 3.5) / 5]).sort((a, b) => Math.hypot(...a) - Math.hypot(...b))) { ray.setFromCamera(at.set(x, y), cam); const hit = hits(list)[0]; if (hit && own.has(hit.object)) { sel.mesh = hit.object; return hit.point; } }
    sel.lost = true; return near; // out of sight: no leader line
  }
  const peel = f => { past.push([hidden, iso]); f(); if (sel) sel.back = null; settle(); ahead(); onPeel?.(); };
  const undone = () => { if (sel) sel.back = null; settle(); ahead(); onPeel?.(); };
  function frameUp(id) { // same side, close enough to fill the view
    const r = Math.min(14, Math.max(.8, size[id] * 2 * Math.max(1, .9 / camera.aspect))), a = middle[id].clone(), p = camera.position.clone().sub(controls.target).normalize().multiplyScalar(r).add(a); moved = roamed = true; onMoved?.(); if (pre) pre.back = null; flight(...beside(p, a));
  }

  // ---- wires of a circuit are drawn at least a few pixels wide, however far away they are
  // The shade inside a harness would hide the colors, so it is left out meanwhile
  const wide = { value: 0 }, wired = m => { const b = m.userData.base; m.userData.wired = true; if (b.userData.wide) return;
    b.userData.wide = true; const was = b.onBeforeCompile; b.customProgramCacheKey = () => 'wire';
    b.onBeforeCompile = sh => { was(sh); sh.uniforms.wide = wide; sh.vertexShader = 'uniform float wide;\n' + sh.vertexShader.replace('#include <color_vertex>', '#include <color_vertex>\n#ifdef USE_COLOR\nif (wide > 0.) vColor.rgb = vec3(1.);\n#endif').replace('#include <begin_vertex>', '#include <begin_vertex>\n{ vec4 far = modelViewMatrix * vec4(position, 1.); transformed += normalize(normal) * max(0., wide * -far.z - .012) / length(modelMatrix[0].xyz); }'); }; b.needsUpdate = true; };
  const wireUp = () => { for (const n in nodes) if (wiry(n)) nodes[n].meshes.forEach(wired); if (web) weave(); }; wireUp();

  // ---- turn arrow
  const arrow = new THREE.Group(), ink = new THREE.MeshBasicMaterial({ color: 0xffc800, depthTest: false, transparent: true, toneMapped: false });
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1, .075, 10, 60, Math.PI * 1.35), ink), tip = new THREE.Mesh(new THREE.ConeGeometry(.24, .48, 20), ink);
  tip.position.set(Math.cos(Math.PI * 1.35), Math.sin(Math.PI * 1.35), 0); tip.rotation.z = Math.PI * 1.35 + .12; ring.renderOrder = tip.renderOrder = 9;
  const flip = new THREE.Group(); flip.add(ring, tip); arrow.add(flip); arrow.visible = false; scene.add(arrow);

  // ---- dimension line: lies along y, with an arrow and a tick at each end, and keeps its thickness on screen
  const dim = new THREE.Group(), rod = new THREE.CylinderGeometry(1, 1, 1, 12), bar = new THREE.Mesh(rod, ink), ends = [0, Math.PI].map(z => { const e = new THREE.Group(), cone = new THREE.Mesh(new THREE.ConeGeometry(.38, 1, 20), ink), cut = new THREE.Mesh(rod, ink); cut.rotation.z = Math.PI / 2; e.rotation.z = z; e.add(cone, cut); return e; });
  dim.add(bar, ...ends); dim.traverse(m => { m.renderOrder = 9; }); dim.visible = false; scene.add(dim);
  const taken = new THREE.Matrix4(); // where the step's motion has taken its part
  function gauge({ from, to, follow }) {
    const a = W(from, step.part), b = W(to, step.part); if (follow) b.applyMatrix4(taken);
    const y = b.clone().sub(a), L = y.length(), px = 2 * Math.tan(camera.fov * Math.PI / 360) * camera.position.distanceTo(dim.position.lerpVectors(a, b, .5)) / canvas.clientHeight, tip = Math.min(13 * px, L * .36);
    if (L < 1e-4) y.set(0, 1, 0); y.normalize(); const x = y.clone().cross(o1.subVectors(dim.position, camera.position).normalize()); if (x.lengthSq() < 1e-4) x.set(1, 0, 0).applyQuaternion(camera.quaternion).addScaledVector(y, -x.dot(y)); x.normalize();
    dim.quaternion.setFromRotationMatrix(M.makeBasis(x, y, a.crossVectors(x, y))); bar.scale.set(1.5 * px, Math.max(1e-5, L - 2 * tip), 1.5 * px);
    ends.forEach((e, i) => { e.position.y = i ? -L / 2 : L / 2; e.children[0].scale.setScalar(Math.max(1e-5, tip)); e.children[0].position.y = -tip / 2; e.children[1].scale.set(1.2 * px, 18 * px, 1.2 * px); });
  }

  // ---- motion: move a part by a world transform applied on top of its home pose
  const M = new THREE.Matrix4(), T = v => new THREE.Matrix4().makeTranslation(v.x, v.y, v.z), R = q => new THREE.Matrix4().makeRotationFromQuaternion(q);
  const pose = (o, mat) => { const h = home[o.name]; M.compose(h.p, h.q, h.s).premultiply(mat); M.decompose(o.position, o.quaternion, o.scale); };
  const angle = (p, id) => (p?.deg || 0) * (over(id) ? -1 : 1) * Math.PI / 180, moved0 = (p, id) => W(p?.move || [0, 0, 0], id);
  function stance(p, id, k = 1, from) { const a = W(p.pivot || [0, 0, 0], id), q = new THREE.Quaternion().setFromAxisAngle(W(p.axis || [0, 1, 0], id).normalize(), angle(from, id) * (1 - k) + angle(p, id) * k); return T(moved0(from, id).lerp(moved0(p, id), k).add(a)).multiply(R(q)).multiply(T(a.clone().negate())); }
  // a held part moves from where it is held
  const poseHeld = (id, mat) => { const h = held[id] && stance(held[id], id); for (const o of of(id)) pose(o, h ? mat.clone().multiply(h) : mat); };
  const poseAll = mat => { for (const id of [step.part, ...(step.with || [])]) poseHeld(id, mat); };
  const swung = (p, ax, rad, by) => T(by ? p.clone().add(by) : p).multiply(R(new THREE.Quaternion().setFromAxisAngle(ax, rad))).multiply(T(p.clone().negate())), sense = id => over(id) ? -1 : 1;
  // other parts that move in step with the motion, each its own way; k is how far it has got
  const along = (m, k) => { for (const a of m.also || []) for (const id of a.parts) poseHeld(id, a.out ? T(W(a.out, id).multiplyScalar(k)) : swung(W(a.pivot, id), W(a.axis, id).normalize(), sense(id) * a.deg * k * Math.PI / 180)); };
  function animate(t) {
    const m = step?.motion, shift = new THREE.Vector3(), p0 = step?.pose; taken.identity(); if (p0) hold(Object.fromEntries([p0].flat().flatMap(p => p.parts.map(id => [id, p]))), ease(span(t, .6, 2.6)), held); if (!m) return shift;
    if (m.kind === 'slide') {
      const l = lines[m.along], a = dist(m.from, l.L), b = dist(m.to, l.L), H = l.at(dist(m.home ?? m.from, l.L)), k = ease(span(t, .8, 2.2)) * (m.home == null ? 1 - ease(span(t, 4.4, 5)) : 1);
      const B = l.at(a + (b - a) * k), q = new THREE.Quaternion().setFromUnitVectors(H.t, B.t), open = 1 + .2 * ease(span(t, .3, .8)) * (1 - ease(span(t, 2.3, 2.7))); // squeezed tabs open the clamp
      poseAll(T(B.p).multiply(R(q)).multiply(new THREE.Matrix4().makeScale(open, open, open)).multiply(T(H.p.clone().negate()))); shift.copy(B.p).sub(H.p);
    } else if (m.kind === 'pull' || m.kind === 'fit') {
      const p = m.pivot ? W(m.pivot, step.part) : middle[step.part], ax = W(m.axis || [0, 0, 1], step.part).normalize();
      let k1, k2, w = 0;
      if (m.kind === 'pull') { w = m.twist && t < 1.6 ? Math.sin(span(t, .4, 1.6) * Math.PI * 4) * m.twist * Math.PI / 180 : 0; const back = 1 - ease(span(t, 4.8, 5.3)); k1 = ease(span(t, 1.4, 2.3)) * back; k2 = ease(span(t, 2.2, 3.7)) * back; }
      else { k2 = 1 - ease(span(t, .5, 2)); k1 = 1 - ease(span(t, 1.8, 2.8)); }
      shift.copy(W(m.out[0], step.part).multiplyScalar(k1)).add(W(m.out[1], step.part).multiplyScalar(k2));
      poseAll(T(p.clone().add(shift)).multiply(R(new THREE.Quaternion().setFromAxisAngle(ax, w))).multiply(T(p.clone().negate())));
    } else if (m.kind === 'turn') {
      const p = m.center ? W(m.center, step.part) : middle[step.part], ax = W(parts[step.part].axis, step.part).normalize(), rad = m.deg * Math.PI / 180;
      let k = ease(span(t, .4, 2.8)), up = 0;
      if (m.lift) { up = m.fit ? 1 - ease(span(t, .3, 1.4)) : ease(span(t, 2.4, 3.6)); k = m.fit ? ease(span(t, 1.4, 3)) : ease(span(t, .4, 2.3)); }
      const done = m.fit ? k - 1 : k; // `run` is the way along the thread
      shift.copy(ax).multiplyScalar((m.lift || 0) * up + (m.run || 0) * done);
      poseAll(swung(p, ax, rad * done, shift)); along(m, done);
      arrow.position.copy(p).addScaledVector(ax, m.center ? 0 : size[step.part] * .2).add(shift); arrow.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), ax);
      arrow.rotateZ(rad * k * .6); arrow.scale.setScalar((m.center ? Math.min(.5, size[step.part]) : size[step.part]) * .72); flip.scale.y = rad < 0 ? -1 : 1;
    } else if (m.kind === 'swing') {
      const k = ease(span(t, .5, 1.9)) * (m.stay ? 1 : 1 - ease(span(t, 3.4, 4.6))), id = step.part, l = step.label || parts[id].anchor, at = l ? W(l, id) : middle[id];
      poseAll(taken.copy(swung(W(m.pivot, id), W(m.axis, id).normalize(), sense(id) * m.deg * k * Math.PI / 180))); along(m, k); return shift.copy(at).applyMatrix4(taken).sub(at); // the label goes round with the part
    }
    taken.makeTranslation(shift.x, shift.y, shift.z); return shift;
  }

  const carry = (id, t) => { const p = !sel && [step?.pose || []].flat().find(p => p.parts.includes(id)); return p ? stance(p, id, ease(span(t, .6, 2.6)), held[id]) : held[id] ? stance(held[id], id) : new THREE.Matrix4(); };

  // what would be smaller than about 2 pixels is not drawn
  const ball = new THREE.Vector3();
  function tiny() {
    const k = canvas.clientHeight / Math.tan(camera.fov * Math.PI / 360) / 2;
    for (const n in nodes) if (nodes[n].visible) for (const m of nodes[n].meshes) m.layers.set(!m.userData.skin && m.userData.r * k < ball.copy(m.geometry.boundingSphere.center).applyMatrix4(m.matrixWorld).distanceTo(camera.position) ? 1 : 0);
  }

  // ---- a soft shadow on the ground under the whole car, from its size in cm: seen from above only, and not while a job is open, because jobs raise the car
  const ground = (() => {
    const { size } = car, L = size.length / 10, across = size.width / 10, W = 48, H = 160, hw = across / 2 + 4, hl = L / 2 + 5.4, mid = size.nose / 10 - L / 2, px = new Uint8Array(W * H * 4), step = (x, a, b) => { x = Math.min(1, Math.max(0, (x - a) / (b - a))); return 1 - x * x * (3 - 2 * x); };
    for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const x = ((i + .5) / W * 2 - 1) * hw, z = (1 - (j + .5) / H * 2) * hl; let a = .4 * step(Math.abs(x), hw - 8, hw - .5) * step(Math.abs(z), hl - 11, hl - 1); for (const w of [0, -size.wheelbase / 10]) a += .42 * Math.exp(-(((Math.abs(x) - across / 2 + 1.5) / 1.9) ** 2) - ((z + mid - w) / 3) ** 2); px[(j * W + i) * 4 + 3] = Math.min(255, a * 255); }
    const map = new THREE.DataTexture(px, W, H); map.magFilter = map.minFilter = THREE.LinearFilter; map.needsUpdate = true; const m = new THREE.Mesh(new THREE.PlaneGeometry(2 * hw, 2 * hl).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map, transparent: true, depthWrite: false, toneMapped: false })); m.position.set(0, .02, mid); m.renderOrder = -1; m.raycast = () => {}; scene.add(m); return m;
  })();
  // ---- drawing: only when something moves
  let tick = 0; const lampOff = new THREE.Vector3();
  function frame(now) { if (!running) return; requestAnimationFrame(frame); draw(now / 1000); }
  function draw(now, force) {
    if (fly) { const k = ease(span(now, fly.t, fly.t + (still ? .001 : fly.d))); camera.position.lerpVectors(fly.p0, fly.p1, k); controls.target.lerpVectors(fly.a0, fly.a1, k); dirty = 2; if (k >= 1) { fly = null; look = true; } }
    controls.update(); if (within) inward(now, force); if (force) { camera.updateMatrixWorld(); fading(now, true); }
    if (look && !fly && (force || now - swept > .1 || now < swept)) { camera.updateMatrixWorld(); sweep(camera, now); } fading(now, force);
    if (!steady && !fly && (force || performance.now() - lastMove > 200) && (!within || within.out === within.to.out)) { steady = true; onStill?.(true); }
    const lively = lit.length > 0 && !still; tick++;
    if (!dirty && !lively && !force) return; if (dirty) dirty--;
    const t = still ? 3 : Math.max(0, now - t0) % LOOP, shift = sel ? new THREE.Vector3() : animate(t), pulse = .32 + .2 * Math.sin(now * 4.2);
    // a big part marks itself, then lets its own surface show again
    const calm = sel && !pre && size[sel.id] > .9 && !lit[0]?.userData.base.userData.wide ? 1 - .82 * ease(span(now, sel.t + 1.8, sel.t + 3)) : 1;
    for (const m of lit) m.userData.skin.emissiveIntensity = pre ? still ? .7 : pulse + .3 : (still ? .4 : pulse) * calm * (dim.visible ? .35 : 1); // a dimension line has to stand out from the glow
    ground.visible = !work && !iso && !within;
    if (dim.visible) gauge(step.measure);
    renderer.shadowMap.autoUpdate = false; renderer.shadowMap.needsUpdate = force || stale || (!sel && (!!step?.pose || !!step?.motion && (step.motion.kind !== 'turn' || step.motion.also)) && tick % 2 === 0); stale = false;
    lamp.position.copy(camera.position).add(lampOff.set(.5, .9, 0).applyQuaternion(camera.quaternion)); lamp.intensity += ((within ? 7 : step ? 9 : sel && (sel.linked || roamed) ? iso ? 13 : 9 : trace ? 7 : focus || sel || roamed ? 5 : 0) - lamp.intensity) * (force ? 1 : .12);
    // work light under the car: comes on as the view drops below the engine
    const low = span(controls.target.y - camera.position.y, -.6, 2.5), drop = camera.position.y - controls.target.y;
    // the same light, softer, when a step looks straight at the lower front of the engine
    const flat = step ? (1 - span(drop / camera.position.distanceTo(controls.target), .3, .6)) * span(-controls.target.y, 1.4, 2.6) : 0;
    under.intensity = Math.max(2.6 * low, 2.4 * flat); if (low || flat) { under.position.copy(camera.position); under.position.y -= 3 * low; under.target.position.copy(controls.target); }
    glass.uniforms.mid.value = sel && !lone() ? Math.max(camera.position.distanceTo(sel.pivot), pre ? camera.position.distanceTo(pre.at) : 0) : 0;
    wide.value = trace && !iso ? 1.5 * 2 * Math.tan(camera.fov * Math.PI / 360) / canvas.clientHeight : 0;
    tiny(); renderer.render(scene, camera);
    const id = sel?.id || step?.part || focus?.id; let out = null;
    if (pre) { const a = o1.copy(pre.at).project(camera); out = { x: (a.x + 1) / 2, y: (1 - a.y) / 2, seen: a.z < 1 }; }
    else if (id && of(id).some(o => o.visible)) { const a = (sel ? sel.mesh ? sel.mesh.localToWorld(sel.local.clone()) : sel.spot.clone() : dim.visible && !step.label ? dim.position.clone().sub(shift) : step?.label ? W(step.label, step.part) : (parts[id].anchor ? W(parts[id].anchor, id) : middle[id].clone())).applyMatrix4(sel?.at || dim.visible && !step.label ? new THREE.Matrix4() : carry(id, t)).add(shift).project(camera); out = { x: (a.x + 1) / 2, y: (1 - a.y) / 2, seen: a.z < 1 && !sel?.lost }; }
    onFrame?.(out);
  }
  new ResizeObserver(() => { const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); dirty = 3; if ((last?.wide || last?.fit || last?.ball) && !moved && !sel?.linked) { const [p, a] = within ? framed(last) : place(last); if (fly) Object.assign(fly, { p1: p, a1: a }); else { camera.position.copy(p); controls.target.copy(a); } } draw(performance.now() / 1000, true); }).observe(canvas);
  document.addEventListener('visibilitychange', () => { const was = running; running = !document.hidden; if (running && !was) { dirty = 3; requestAnimationFrame(frame); } });
  requestAnimationFrame(frame);

  prepare(); renderer.compile(new THREE.Mesh(new THREE.PlaneGeometry(), glass), camera, scene);

  // `wide` views are pulled back on narrow screens so the whole bay stays in frame
  let last = null;
  // the nearest place, looking along `look`, from which all of `fit` is in the picture. Two directions: the first for a tall picture, the second for a wide one
  const eye = v => { const [a, b] = v.look; if (!Array.isArray(a)) return V(v.look).normalize(); return V(a).normalize().lerp(V(b).normalize(), span(camera.aspect, .95, 1.35)).normalize(); };
  function around(v) {
    const z = eye(v), x = new THREE.Vector3(0, 1, 0).cross(z).normalize(), y = z.clone().cross(x), ky = Math.tan(camera.fov * Math.PI / 360) * .86, kx = ky * camera.aspect, q = new THREE.Vector3(), L = [-1, -1, -1, -1].map(() => -Infinity);
    for (const n of v.fit) for (const c of nodes[n] ? within?.out ? cloudsOf(nodes[n]) : pointsOf(nodes[n]) : []) for (let i = 0; i < c.n; i++) { q.fromArray(c.p, i * 3); const a = q.dot(x), b = q.dot(y), d = q.dot(z); [d + a / kx, d - a / kx, d + b / ky, d - b / ky].forEach((w, j) => { L[j] = Math.max(L[j], w); }); }
    const d = Math.max((L[0] + L[1]) / 2, (L[2] + L[3]) / 2), a = (L[0] - L[1]) * kx / 2, b = (L[2] - L[3]) * ky / 2, p = new THREE.Vector3().addScaledVector(x, a).addScaledVector(y, b).addScaledVector(z, d); let mid = 0, k = 0;
    for (const n of v.fit) if (nodes[n]) { mid += new THREE.Box3().setFromObject(nodes[n]).getCenter(q).dot(z); k++; }
    return [p, p.clone().addScaledVector(z, mid / Math.max(1, k) - d)];
  }
  const place = v => { if (v.ball) { const [c, r] = v.ball, d = r / Math.sin(Math.atan(Math.tan(camera.fov * Math.PI / 360) * Math.min(1, camera.aspect))); return [c.clone().addScaledVector(eye(v), d), c.clone()]; } if (v.fit) { if (v.fit.length) return around(v); v = areas.car.view; } const a = v.flip ? new THREE.Vector3(-v.at[0], v.at[1], v.at[2]) : V(v.at), p = v.flip ? new THREE.Vector3(-v.from[0], v.from[1], v.from[2]) : V(v.from); if (v.wide) p.sub(a).multiplyScalar(Math.max(1, 1.3 / camera.aspect)).add(a); return [p, a]; };
  function go(v, now) { last = v; moved = roamed = false; look = true; const [p, a] = within ? framed(v) : place(v); if (now) { camera.position.copy(p); controls.target.copy(a); dirty = 3; return; } flight(p, a); }

  function reset(off, keep, rest = resting()) { look = fresh = true; if (within) shut(); letGo(); idle = rest; held = { ...idle, ...keep }; away = off; step = focus = sel = null; ghosts = []; trace = null; web = false; if (iso) { iso = null; past = past.map(([h]) => [h, null]).filter(([h], i, all) => h !== (all[i + 1]?.[0] ?? hidden)); onPeel?.(); } }
  function restPose() { for (const n in home) { nodes[n].position.copy(home[n].p); nodes[n].quaternion.copy(home[n].q); nodes[n].scale.copy(home[n].s); } holdAll(); lift(); within?.rig.pose(within.angle); }
  function holdAll() { const was = hand; hand = hand ? '' : '_r'; hold(idle); hand = was; hold(held); }
  // folded, lowered or opened parts: { id: { pivot, axis, deg, move } }, measured from home. On the passenger's side a fold turns the other way.
  // `idle`: those that a part on the car keeps there for good, the same on both sides
  let held = {}, idle = {};
  function hold(set, k = 1, from) { for (const id in set) { const mat = stance(set[id], id, k, from?.[id]); for (const o of of(id)) pose(o, mat); } }

  // light whatever the screen is about: the selected part if there is one, otherwise the step's or job's part
  function mark() {
    clearLight(); restPose(); arrow.visible = dim.visible = false; settle(); const lead = pre?.id || sel?.id || step?.part || focus?.id;
    for (const id of ghosts) if (id !== lead && id !== sel?.id) ghost(id);
    if (sel) { if (!panels.has(lead) || pre) light(lead); if (pre) calmly(sel.id); return; }
    const id = step?.part || focus?.id; if (id) light(id); if (within) within.lit.forEach(light); arrow.visible = step?.motion?.kind === 'turn'; dim.visible = !!step?.measure; t0 = performance.now() / 1000 + .5;
  }

  // ---- model files. `fetch` only downloads one, `add` puts it on the car
  // a view without a file of its own (`needs`) is made of what the car already has: copies of these objects under other names, where they are on the car
  const copied = rig => { const g = new THREE.Group(), W = new THREE.Matrix4(); for (const [name, from] of Object.entries(rig.copy)) { const o = new THREE.Group(); o.name = name; for (const n of from) { const h = home[n], at = W.compose(h.p, h.q, h.s).multiply(nodes[n].matrixWorld.clone().invert()); for (const m of nodes[n].meshes) { const c = new THREE.Mesh(m.geometry, m.userData.base); at.clone().multiply(m.matrixWorld).decompose(c.position, c.quaternion, c.scale); o.add(c); } } g.add(o); } return g; };
  const bytes = {}, fetch = (key, onProgress) => loaded[key] || (bytes[key] ||= files[key].needs ? Promise.resolve() : get(files[key].model, onProgress).catch(e => { delete bytes[key]; throw e; }));
  function add(key, onProgress) {
    return loaded[key] ||= (files[key].needs ? Promise.all(files[key].needs.map(k => add(k))).then(() => { root.updateMatrixWorld(true); return copied(files[key].inside); }) : fetch(key, onProgress).then(build)).then(g => {
      delete bytes[key]; const rig = files[key].inside && (rigs[key] = I.prepare(files[key].inside, g));
      for (const o of [...g.children]) if (o.name) { o.inside = rig && key; (rig ? den : root).add(o); adopt(o); if (o.name.endsWith('_r') && owner[pair(o.name)]) owner[o.name] ||= owner[pair(o.name)]; } if (rig) openUp(rig); root.updateMatrixWorld(true); den.updateMatrixWorld(true);
      for (const id in parts) if ((parts[id].file || 'base') === key) { locate(id); measure(id); } holdAll(); border(); shells(); wireUp(); settle(true); prepare();
    }).catch(e => { delete loaded[key]; delete bytes[key]; throw e; });
  }
  let entered = null;
  // `only`: 'driver' or 'passenger' for a job that is done on one side at a time
  // `using`: the model files the job works with, 'base' for the engine bay. Without it the whole car is on show
  function enter(name, using = null, shows = [], only) {
    const key = [name, only, using, ...shows].join(); if (key === entered) return; entered = key; work = using;
    reset(); one = !!only; side(only === 'passenger' ? '_r' : ''); fill(guests, shows.flatMap(kit)); if (name !== area) { auto.clear(); area = name; scene.userData.aim(areas[name].light); }
    border(); mark(); settle(true);
  }

  // ---- the view inside. Everything that is cut gets marked in the stencil where the plane runs through metal, and one flat face per kind of metal is drawn there
  function openUp(r) {
    glassCut.clippingPlanes = [plane]; glassCut2.clippingPlanes = [plane2]; let order = .1; r.caps = []; r.sliced = [];
    for (const kind in r.rig.cut) {
      const by = r.rig.whole?.includes(kind) ? plane2 : plane, planes = [by], seen = new Map(), own = base => { let c = seen.get(base); if (!c) { c = base.clone(); c.onBeforeCompile = base.onBeforeCompile; c.clippingPlanes = planes; seen.set(base, c); } return c; };
      const mark = (side, op) => new THREE.MeshBasicMaterial({ side, colorWrite: false, depthWrite: false, depthTest: false, clippingPlanes: planes, stencilWrite: true, stencilFunc: THREE.AlwaysStencilFunc, stencilFail: op, stencilZFail: op, stencilZPass: op }), marks = [mark(THREE.BackSide, THREE.IncrementWrapStencilOp), mark(THREE.FrontSide, THREE.DecrementWrapStencilOp)];
      for (const n of r.rig.cut[kind]) { const o = nodes[n]; if (!o) continue; o.cut = by; for (const m of o.meshes) { m.userData.cut = by; m.userData.layer = order; m.material = m.userData.base = own(m.userData.base); for (const k of marks) { const c = new THREE.Mesh(m.geometry, k); c.raycast = () => {}; c.renderOrder = order; m.add(c); } r.sliced.push([m, by]); } }
      const face = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), I.section(kind)); face.renderOrder = order + .05; face.raycast = () => {}; face.frustumCulled = false; face.onAfterRender = q => q.clearStencil(); face.visible = false; Object.assign(face.userData, { by, kind }); scene.add(face); r.caps.push(face); order += .1;
    }
    r.extra.visible = false; den.add(r.extra); r.box = new THREE.Box3(); const v = new THREE.Vector3(); r.extra.updateMatrixWorld(true);
    for (const list of r.rig.cut ? Object.values(r.rig.cut) : [Object.keys(r.rig.copy)]) for (const n of list) for (const m of nodes[n]?.meshes || []) { m.updateWorldMatrix(true, false); const b = new THREE.Box3().copy(m.geometry.boundingBox || (m.geometry.computeBoundingBox(), m.geometry.boundingBox)); for (let i = 0; i < 8; i++) r.box.expandByPoint(v.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).applyMatrix4(m.matrixWorld).applyMatrix4(r.back)); }
  }
  // clutches and brakes that are closed in this gear glow
  function heat(r) { const on = r.rig.packs && r.rig.gears[r.gear()]; if (!on) return; for (const c of r.caps) if (r.rig.packs[c.userData.kind]) c.material.uniforms.ink.value.copy(on.includes(c.userData.kind) ? I.SHUT : I.OPEN); for (const k in r.rig.packs) for (const n of r.rig.packs[k]) for (const m of nodes[n]?.meshes || []) { const u = m.userData; if (!u.warm) { u.cold = u.base; u.warm = twinOf(u.base); u.warm.onBeforeCompile = u.base.onBeforeCompile; u.warm.emissive = new THREE.Color(0xffa800); u.warm.emissiveIntensity = .62; } u.base = on.includes(k) ? u.warm : u.cold; if (u.skin && !u.thin) { u.skin = null; } dress(m); } }
  function shut() { scene.remove(den); scene.add(root); within.rig.extra.visible = false; for (const c of within.rig.caps) c.visible = false; if (within.out) come(0); within.rig.show(null); within = null; plane.constant = plane2.constant = 1e3; stale = true; }
  // which way it is cut: always along one of the engine's own axes, the one that points most towards the camera. The plane swings over when another one takes its place
  const WAYS = [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, 1, 0], [0, -1, 0]].map(V), toCam = new THREE.Vector3(), corner = new THREE.Vector3(), capX = new THREE.Vector3(), capY = new THREE.Vector3(), before = new THREE.Vector4();
  function wayFor(from) { const w = within; toCam.copy(from).applyMatrix4(w.rig.back).sub(w.rig.box.getCenter(corner)).normalize(); let best = WAYS.indexOf(w.way); WAYS.forEach((d, i) => { if (best < 0 || toCam.dot(d) > toCam.dot(WAYS[best]) * (best === WAYS.indexOf(w.way) ? 1.18 : 1) + .02) best = i; }); return WAYS[best]; }
  function lay(n, open) {
    const { box, F } = within.rig; let lo = Infinity, hi = -Infinity; for (let i = 0; i < 8; i++) { const d = corner.set(i & 1 ? box.max.x : box.min.x, i & 2 ? box.max.y : box.min.y, i & 4 ? box.max.z : box.min.z).dot(n); lo = Math.min(lo, d); hi = Math.max(hi, d); }
    const whole = open > .001 ? 0 : 1e3; // nothing is cut
    before.set(plane.normal.x, plane.normal.y, plane.normal.z, plane.constant); plane.normal.copy(n).negate(); plane2.normal.copy(plane.normal); plane.constant = whole + hi + .02 - (hi - lo + .04) * open; plane2.constant = whole + hi + .02 - (hi - lo + .04) * (within.through ? open : Math.min(open, 1 - open)); plane.applyMatrix4(F); plane2.applyMatrix4(F);
    const other = Math.abs(before.x - plane.normal.x) + Math.abs(before.y - plane.normal.y) + Math.abs(before.z - plane.normal.z) + Math.abs(before.w - plane.constant) > 1e-5; if (other) { cutAt++; within.marks = true; } return other;
  }
  // taken apart as far as k: every object goes its way, and what is known about their places goes along
  function come(k) { const w = within; w.out = k; outAt++; stirred(); w.rig.apart(k); w.rig.pose(w.angle); den.updateMatrixWorld(true); for (const id in parts) if (parts[id].file === w.key) measure(id); stale = true; }
  // what is see-through: the first few layers of housings
  const veiled = k => { const { clear = [], ghost = [] } = within.rig.rig; within.clear = k; within.glass = new Set([...clear.slice(0, k).flat(), ...ghost]); };
  const whole = () => [...within.set].filter(n => nodes[n]), towards = () => camera.position.clone().sub(controls.target).normalize().toArray();
  // the picture keeps its framing while things come apart: the camera backs off by as much as the whole grows
  function keepFraming(change) { const v = { look: towards(), fit: whole() }, [p, a] = around(v); change(); const [q, b] = around(v), s = q.distanceTo(b) / p.distanceTo(a); for (const x of fly ? [fly.p0, fly.a0, fly.p1, fly.a1, camera.position, controls.target] : [camera.position, controls.target]) x.sub(a).multiplyScalar(s).add(b); dirty = 3; look = true; }
  // where the camera has to go for things as they will be in the end
  function framed(v) { const k = within.out, to = within.to.out; if (k === to) return place(v); come(to); const at = place(v); come(k); return at; }
  function inward(now, force) {
    const w = within, r = w.rig, dt = force ? 0 : Math.min(.05, Math.max(0, now - (w.t || now))); w.t = now;
    // one after the other: it closes before it comes apart, and is put together before it is cut open
    if (w.out !== w.to.out && (w.cut < .12 || force || still)) { const d = dt / 1.7; come(force || still || Math.abs(w.to.out - w.out) <= d ? w.to.out : w.out + Math.sign(w.to.out - w.out) * d); dirty = 2; look = true; }
    if (w.rush) { const d = force || still ? w.rush : Math.min(w.rush, Math.max(90, w.rush * 3.2) * dt); w.rush -= d; w.angle += d; r.pose(w.angle, dt); dirty = 2; }
    if (w.speed && !w.paused) { w.angle += w.speed * dt; r.pose(w.angle, dt); dirty = 2; } else if (r.busy?.()) { r.pose(w.angle, dt); dirty = 2; }
    onTurn?.(w.angle); w.way = wayFor(camera.position); w.n ||= w.way.clone(); const e = force || still ? 1 : 1 - Math.exp(-dt * 7);
    if (w.n.dot(w.way) < -.98) w.n.x += .05, w.n.z += .07; w.n.lerp(w.way, w.n.distanceTo(w.way) < .004 ? 1 : e).normalize(); const goal = w.out > .15 ? 0 : w.to.cut; w.cut += Math.abs(goal - w.cut) < .001 ? goal - w.cut : (goal - w.cut) * (force || still ? 1 : 1 - Math.exp(-dt * 5)); r.face(w.way);
    if (lay(w.n, w.cut)) { dirty = 2; if (sel || roamed) look = true; }
    // only what the plane runs through needs marks, and what lies all in front of it isn't drawn
    if (w.marks) { w.marks = false; for (const [m, by] of r.sliced) { const s = m.geometry.boundingSphere, d = by.distanceToPoint(corner.copy(s.center).applyMatrix4(m.matrixWorld)), out = m.userData.r; m.visible = d > -out; m.userData.edge = Math.abs(d) < out; for (const c of m.children) c.visible = m.userData.edge && !(m.userData.k > 0); } }
    const on = w.cut > .002 && w.cut < .998; for (const c of r.caps) { c.visible = on; if (!on) continue; const by = c.userData.by; capY.set(0, 1, 0).transformDirection(r.F); const z = o1.copy(by.normal).negate(); if (Math.abs(z.dot(capY)) > .9) capY.set(0, 0, 1).transformDirection(r.F); capX.crossVectors(capY, z).normalize(); capY.crossVectors(z, capX); c.quaternion.setFromRotationMatrix(M.makeBasis(capX, capY, z)); by.projectPoint(r.box.getCenter(corner).applyMatrix4(r.F), c.position); }
  }

  // ---- clicking parts: a click is a press that doesn't travel
  const ray = new THREE.Raycaster(), at = new THREE.Vector2(); let down = null;
  canvas.addEventListener('pointerdown', e => { down = e.button === 0 ? { x: e.clientX, y: e.clientY } : null; });
  canvas.addEventListener('pointermove', e => { if (down && Math.hypot(e.clientX - down.x, e.clientY - down.y) > SLIP) down = null; });
  addEventListener('pointerup', e => { const click = down && e.target === canvas && Math.hypot(e.clientX - down.x, e.clientY - down.y) <= SLIP; down = null; if (!click) return; const r = canvas.getBoundingClientRect(); pick(e.clientX - r.left, e.clientY - r.top); });
  const named = o => { while (o && !nodes[o.name]) o = o.parent; return o; }; // meshes with several materials sit one level down
  // nearest thing on the ray that is really there: not taken off, not see-through
  const wall = new THREE.Vector3(); function hits(list) {
    if (!within) return ray.intersectObjects(list, false);
    // what is cut away can't be hit. A ray that goes into metal through its cut face meets that metal from inside next, so it has hit the face. Of several faces in one place the one drawn last shows
    const thin = new Set(), met = new Set(), out = [], { origin, direction } = ray.ray, far = ray.far; ray.far = Infinity; for (const m of list) if (m.userData.cut && m.material.side === THREE.FrontSide) { thin.add(m.material); m.material.side = THREE.DoubleSide; }
    const all = ray.intersectObjects(list, false); for (const m of thin) m.side = THREE.FrontSide; ray.far = far;
    for (const h of all) {
      const by = h.object.userData.cut; if (!by) { out.push(h); continue; } if (by.distanceToPoint(h.point) < 0) continue; const inside = wall.copy(h.face.normal).transformDirection(h.object.matrixWorld).dot(direction) > 0;
      if (!inside) out.push(h); else if (!met.has(h.object) && by.distanceToPoint(origin) < 0) { const t = ray.ray.distanceToPlane(by); if (t != null) out.push({ ...h, distance: t, point: ray.ray.at(t, new THREE.Vector3()), layer: h.object.userData.layer }); } met.add(h.object);
    }
    return out.filter(h => h.distance <= far).sort((a, b) => a.distance - b.distance || (b.layer || 0) - (a.layer || 0));
  }
  // places on the cut face of a small part, just inside its outline
  function onFace(o, v) {
    const out = [], { normal: n } = o.cut, q = [0, 1, 2].map(() => new THREE.Vector3()), w = new THREE.Vector3();
    for (const m of o.meshes) {
      const p = m.geometry.attributes.position, ix = m.geometry.index, all = ix ? ix.count : p.count; if (all > 6e4) continue; m.updateWorldMatrix(true, false);
      for (let i = 0; i < all; i += 3) {
        const d = q.map((c, k) => o.cut.distanceToPoint(c.fromBufferAttribute(p, ix ? ix.getX(i + k) : i + k).applyMatrix4(m.matrixWorld))); if (d[0] > 0 === d[1] > 0 && d[1] > 0 === d[2] > 0) continue;
        const mid = [[0, 1], [1, 2], [2, 0]].filter(([a, b]) => d[a] > 0 !== d[b] > 0).map(([a, b]) => q[a].clone().lerp(q[b], d[a] / (d[a] - d[b]))); v.copy(q[1]).sub(q[0]).cross(w.copy(q[2]).sub(q[0])); v.addScaledVector(n, -v.dot(n)); if (v.lengthSq() < 1e-16) continue;
        out.push(mid[0].add(mid[1]).multiplyScalar(.5).addScaledVector(v.normalize(), -.014).toArray());
      }
    }
    return out;
  }
  const solid = () => { const out = []; for (const n in nodes) if (nodes[n].visible && !faint(n)) for (const m of nodes[n].meshes) if (!m.userData.thin) out.push(m); return out; };
  function strike(list) { const h = hits(list)[0]; if (!h) return null; const n = named(h.object).name; return { id: owner[n] || null, point: h.point.clone(), node: n, mesh: h.object }; }
  const hitNode = (x, y) => { at.set(x / canvas.clientWidth * 2 - 1, 1 - y / canvas.clientHeight * 2); ray.setFromCamera(at, camera); const h = hits(solid())[0]; return h ? named(h.object).name : null; };
  function under0(x, y) {
    const list = solid(), cast = (dx, dy) => { at.set((x + dx) / canvas.clientWidth * 2 - 1, 1 - (y + dy) / canvas.clientHeight * 2); ray.setFromCamera(at, camera); return strike(list); };
    let hit = cast(0, 0);
    // thin hoses are hard to hit: look a little around the pointer before settling for a panel or nothing
    if (!hit?.id || panels.has(hit.id)) for (const [dx, dy] of NEAR.flatMap(d => [[d, 0], [-d, 0], [0, d], [0, -d]])) { const h = cast(dx, dy); if (h?.id && !panels.has(h.id)) { hit = h; break; } }
    if (!hit?.id && trace && !iso) { let best = 15; const v = new THREE.Vector3(); for (const n of trace) if (nodes[n].visible) for (const c of cloudsOf(nodes[n])) for (let i = 0; i < c.n; i++) { v.fromArray(c.p, i * 3); const q = v.clone().project(camera), d = q.z < 1 ? Math.hypot((q.x + 1) / 2 * canvas.clientWidth - x, (1 - q.y) / 2 * canvas.clientHeight - y) : 99; if (d < best) { best = d; hit = { id: owner[n], node: n, point: v.clone() }; } } }
    return hit;
  }
  function pick(x, y) {
    const hit = struck = under0(x, y); if (hit?.id && !one && nodes[pair(hit.node)]) { clearLight(); side(hit.node.endsWith('_r') && !parts[hit.id].nodes.includes(hit.node) ? '_r' : ''); }
    onPick?.(hit?.id || null, hit?.point);
  }

  // the part under a resting or slowly moving mouse. Looking takes a few milliseconds, so never more than a fifth of the time
  let wait = 0, cost = 10, spot0 = null; const leave = () => { clearTimeout(wait); wait = 0; spot0 = null; onHover?.(null); };
  canvas.addEventListener('pointermove', e => { if (e.buttons) return leave(); const r = canvas.getBoundingClientRect(); spot0 = [e.clientX - r.left, e.clientY - r.top]; wait ||= setTimeout(() => { wait = 0; if (!spot0 || fly) return; const t = performance.now(), hit = under0(...spot0); cost = performance.now() - t; onHover?.(hit?.id || null, ...spot0); }, Math.max(30, cost * 4)); });
  canvas.addEventListener('pointerleave', leave); canvas.addEventListener('pointerdown', leave);
  canvas.addEventListener('dblclick', () => { if (sel) frameUp(sel.id); });

  let struck = null; // the last tap, so that a label stays on what was tapped while it moves
  const pivot = (id, point) => point && size[id] > 1.5 ? point.clone() : middle[id];
  // points spread over a part, for checking what blocks it
  function samples(id) { const out = [], v = new THREE.Vector3(); for (const o of of(id)) for (const m of o.meshes) { if (m.userData.loose) continue; const p = m.geometry.attributes.position, k = within && o.meshes.length < 4 ? 17 : 5; for (let i = 0; i < k; i++) out.push(m.localToWorld(v.fromBufferAttribute(p, Math.floor((i + .5) / k * p.count))).clone()); } const gap = Math.max(1, out.length / (within ? 24 : 10)); return out.filter((_, i) => i % gap < 1); }
  // the clearest side to see a part from, and what still has to go see-through
  function vantage(id) {
    const a = middle[id], r = Math.min(20, Math.max(2.6, size[id] * 1.8)), now = camera.position.clone().sub(controls.target).normalize(), pts = samples(id), list = solid(), own = within && of(id)[0]?.cut; let best = null;
    for (const d of within ? [now, ...[[.9, .38, .34], [.9, .34, -.34], [.9, -.42, .2], [-.9, .38, .34], [-.9, .34, -.34], [-.9, -.42, .2], [.24, .3, 1], [-.24, .3, 1], [.3, .34, -1], [.3, 1, .3], [.3, -1, .3]].map(V)] : [now, V([0, 1, .7]), V([.8, .8, .6]), V([-.8, .8, .6]), V([.4, .1, 1]), V([.3, -.8, .7]), V([-.6, -.7, .4]), V([1, .15, 0]), V([-1, .15, 0]), V([.3, .4, -1])]) {
      const dir = d.clone().normalize(), p = a.clone().addScaledVector(dir, r), block = new Map(); let seen = 0, there = 0; const way = within && wayFor(p); if (way) lay(way, within.to.cut); // inside: the housings are cut the way they will be then
      for (const q of pts) {
        if (own && own.distanceToPoint(q) < 0) continue; there++;
        const to = q.clone().sub(p), L = to.length(); ray.set(p, to.normalize()); ray.far = L - .06; let clear = true;
        for (const h of hits(list)) { const o = named(h.object), k = o && owner[o.name]; if (!o?.visible || k === id) continue; clear = false; if (k) block.set(k, (block.get(k) || 0) + 1); }
        seen += clear;
      }
      ray.far = Infinity; const score = (within && !seen ? there / pts.length - 1.5 : seen / pts.length) - block.size * .02 + (d === now && (!within || seen > pts.length * .1) ? .15 : 0); // inside, nothing seen can mean that this side of it is cut away
      if (!best || score > best.score) best = { score, p, a, side: seen / pts.length <= .6, way, seen: seen / pts.length };
    }
    if (within) { if (own && best.seen < .08 && within.to.cut) { const k = within.to.cut > .5 ? .5 : 0; within.to.cut = k; onOpen?.(k); return vantage(id); } lay(best.way, within.to.cut); } // a housing that is off comes back halfway, and what sits on the outside closes everything
    return best;
  }
  // the largest of these parts, and whether enough of it can be seen from here
  function largest(ids) { ids = ids.filter(id => of(id).length); return ids.length ? ids.reduce((a, b) => size[b] > size[a] ? b : a) : null; }
  function inSight(id) {
    const cam = there(), list = solid(), p = new THREE.Vector3(), pts = samples(id), px = size[id] / (2 * middle[id].distanceTo(cam.position) * Math.tan(cam.fov * Math.PI / 360)) * canvas.clientHeight;
    const seen = pts.filter(q => {
      p.copy(q).project(cam); if (p.z > 1 || p.x < -.95 || p.x > free() || Math.abs(p.y) > .95) return false;
      const to = q.clone().sub(cam.position), L = to.length(); ray.set(cam.position, to.normalize()); ray.far = L - .06; const found = hits(list); ray.far = Infinity;
      return !found.some(h => { const o = named(h.object); return o?.visible && owner[o.name] !== id; });
    });
    return px > 20 && seen.length >= pts.length * .3;
  }

  return {
    fetch, add, enter, follow, stand, hasNode: n => !!nodes[n], has: id => of(id).length > 0,
    show(s, off, fallback, keep, rest) { reset(off, keep, rest); step = s.part ? s : null; ghosts = s.part && s.seeThrough || []; mark(); go(s.view ? { ...s.view, flip: over(s.part) } : { ...fallback, flip: over() }); },
    // the whole car from the side `v` looks from, as large as fits, and again once more of it has loaded
    overview(v) { reset(); mark(); go({ look: V(v.from).sub(V(v.at)).toArray(), get fit() { return Object.keys(nodes).filter(n => nodes[n].visible); } }); },
    refit(now) { if (!moved && !sel && last?.fit) go(last, now); },
    // all the wiring of the car, seen through the rest of it. The view stays where it is
    wiring(on) { if (web === on) return; web = on; trace = null; if (on) weave(); mark(); look = true; },
    // inside the engine or the transmission: `from` is where the camera looks from. It opens up on the first look
    inside(key, from, { cut = 0, out = 0, clear = 0 } = {}) {
      reset(); scene.remove(root); scene.add(den); const r = rigs[key], was = r.state; within = r.state = { key, rig: r, set: new Set(Object.keys(nodes).filter(n => nodes[n].inside === key)), angle: was?.angle ?? r.rig.start ?? 0, speed: was?.speed ?? 0, cut: was ? cut : 0, out: 0, clear: 0, glass: new Set(), to: { cut, out }, lit: [], paused: false, marks: true, n: null, way: null, t: 0 };
      if (was && out) come(out); veiled(clear); r.extra.visible = true; mark(); settle(true); last = { look: from, fit: whole() }; moved = roamed = false; look = true; flight(...framed(last));
    },
    insideNow: () => within,
    // how it is opened: cut away, taken apart, see-through. `now`: at once, while a slider is moved
    open({ cut = 0, out = 0, clear = 0 }, now, from) {
      const w = within; if (!w) return; stirred(); if (sel) sel.cut = null; w.to = { cut, out }; if (clear !== w.clear) { veiled(clear); settle(); } dirty = 3; look = true;
      if (now) { w.cut = cut; if (out !== w.out) keepFraming(() => come(out)); } else if (out !== w.out) { last = { look: from || towards(), fit: whole() }; flight(...framed(last), 1.7); }
    },
    // one stop of a tour: how it is opened, which parts it points at, and which ones have to be in the picture, seen from `from`. near: a ball [x, y, z, radius] to look at instead,
    // off: parts that are left out, turn: the angle that everything has to run to first, through: what turns inside is cut as far as the housings
    stop({ cut = 0, out = 0, clear = 0, lit = [], fit = [], off = [], near, turn, through, from }) {
      const w = within; if (!w) return; stirred(); if (sel) { letGo(); sel = null; } w.to = { cut, out }; w.lit = lit; w.off = off; w.through = through; w.rush = turn == null ? 0 : (((turn - w.angle) % w.rig.rig.cycle) + w.rig.rig.cycle) % w.rig.rig.cycle; veiled(clear); mark(); look = true; moved = roamed = false; const list = fit.flatMap(id => parts[id].nodes).filter(n => nodes[n]); last = near ? { look: from, ball: [V(near).applyMatrix4(w.rig.F), near[3]] } : { look: from || towards(), fit: list.length ? list : whole() }; flight(...framed(last), 1.6);
    },
    point(ids) { if (!within || !ids.length && !within.lit.length) return; stirred(); within.lit = ids; mark(); look = true; dirty = 3; }, // lights these parts, the view stays where it is
    flow(name) { if (within) { within.rig.show(name); dirty = 3; } },
    turn(speed) { if (within) { within.speed = speed; dirty = 3; } }, pause(on) { if (within) { within.paused = on; dirty = 3; } }, shift(gear, now) { if (!within?.rig.shift) return; const r = within.rig; r.shift(gear); if (now) r.pose(within.angle); heat(r); mark(); dirty = 3; }, rigOf: key => rigs[key], hub(now) { if (!within?.rig.set) return; within.rig.set(now); if (now) within.rig.pose(within.angle); dirty = 3; }, // the drivetrain: another range, wheels in the air, ...
    // a circuit: these objects stay solid, the rest of the car goes faint, other wires a little less
    circuit(list, look) { reset(); trace = list.filter(n => nodes[n]); mark(); go({ fit: trace, look }); },
    sideOf(n) { side(n.endsWith('_r') && nodes[pair(n)] ? '_r' : ''); },
    feature(id, v, seeThrough, off, keep, rest) { reset(off, keep, rest); focus = { id }; ghosts = seeThrough || []; mark(); go({ ...v, flip: over(id) }); },
    // details of one part. Tapped: the view stays put. Reached from a link: fly to where it can be seen.
    preview,
    select(id, point) {
      letGo();
      const back = sel ? sel.back : fly ? { p: fly.p1, a: fly.a1 } : { p: camera.position.clone(), a: controls.target.clone() };
      sel = { id, at: point, pivot: pivot(id, point), back, t: performance.now() / 1000 };
      if (!point) { sel.linked = true; auto.clear(); settle(); const cut = within?.to.cut, v = vantage(id); if (within && within.to.cut !== cut) sel.cut = cut; sel.side = v.side; flight(...beside(v.p, v.a)); }
      else { const x = o1.copy(point).project(camera).x, over = x - (free() - .12); if (cover && over > 0) { const d = o1.copy(point).sub(camera.position).dot(camera.getWorldDirection(o0)), v = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion).multiplyScalar(over * d * Math.tan(camera.fov * Math.PI / 360) * camera.aspect); flight(camera.position.clone().add(v), controls.target.clone().add(v), .5); } } // clicked where the details are now
      sel.spot = point || middle[id]; if (point && struck?.point === point) sel.mesh = struck.mesh; mark(); ahead(); if (!point) sel.spot = seat(id, sel.side ? middle[id] : undefined); if (sel.mesh) sel.local = sel.mesh.worldToLocal(sel.spot.clone());
    },
    // `still`: without going back to where the camera was before
    deselect(still) { if (!sel) return; stirred(); if (within && sel.cut != null) { within.to.cut = sel.cut; onOpen?.(sel.cut); } const b = sel.back, was = letGo(); sel = null; if (still) { fly = null; if (b) onMoved?.(); } else if (b && (fly || b.p.distanceTo(camera.position) > .05)) flight(b.p, b.a); else if (was) flight(was.p, was.a); mark(); look = true; },
    // hiding, isolating and taking the body off
    hide(id) { peel(() => { hidden = [...hidden, id]; if (iso === id) iso = null; }); },
    unhide(id) { peel(() => { hidden = hidden.filter(k => !kit(k).includes(id)); }); },
    isolate(id) { peel(() => { iso = iso === id ? null : id; }); if (iso) { frameUp(id); ahead(); } },
    refresh() { if (!step && !focus) { idle = resting(); held = { ...idle }; restPose(); stale = true; dirty = 3; } settle(); look = true; }, // other parts are on the car now
    undo() { if (past.length) [hidden, iso] = past.pop(); undone(); },
    showAll() { if (!hidden.length && !iso) return; hidden = []; iso = null; past = []; undone(); },
    stripBody(on) { bare = on; settle(); look = true; }, hasBody: () => shell.size > 0 && !onBody() && !within, stripped, inBody: id => list(id).some(n => shell.has(n)),
    isHidden: id => parts[id].nodes.every(n => gone.has(n)), isolated: () => iso, needed: id => !sel || sel.id !== id ? false : list(id).some(n => need.has(n)), peeled: () => hidden.length > 0 || !!iso,
    zoomTo: frameUp, inset(px) { cover = canvas.clientWidth ? px / canvas.clientWidth : 0; },
    hasHood: () => [...lid].some(n => nodes[n]) && !lidOff() && !stripped() && !within, raised: () => !!raise.to, raiseHood(on) { raise.to = on ? 1 : 0; look = true; dirty = 3; settle(); },
    hold() { moved = true; }, // no more fitting the car into the picture while the rest of it loads
    largest, inSight,
    // for the names beside the parts: a place on each of them that can be seen, and which cells of the screen are covered by parts.
    // Of several the outermost one is taken, or with `central` the one nearest to the middle of the picture
    spots(ids, cell, central) {
      const W = canvas.clientWidth, H = canvas.clientHeight, w = Math.ceil(W / cell), h = Math.ceil(H / cell), busy = new Uint8Array(w * h), list = solid(), v = new THREE.Vector3(), found = []; camera.updateMatrixWorld();
      const e = M.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).elements.slice(), on = (p, i) => { const x = p[i], y = p[i + 1], z = p[i + 2], q = e[3] * x + e[7] * y + e[11] * z + e[15]; return q < .02 ? null : [((e[0] * x + e[4] * y + e[8] * z + e[12]) / q + 1) / 2 * W, (1 - (e[1] * x + e[5] * y + e[9] * z + e[13]) / q) / 2 * H, q]; }, inside = p => p && p[0] > 4 && p[0] < W - 4 && p[1] > 4 && p[1] < H - 4;
      for (const n of within?.set || []) if (nodes[n]?.visible && !faint(n)) for (const c of cloudsOf(nodes[n])) for (let i = 0; i < c.n * 3; i += 3) { const p = on(c.p, i); if (inside(p)) busy[Math.floor(p[1] / cell) * w + Math.floor(p[0] / cell)] = 1; }
      for (const id of ids) {
        const veil = central && of(id).every(o => faint(o.name)); // a tour may name what is see-through, if nothing solid is in front of it
        // the point nearest to its middle that nothing covers
        const all = of(id).filter(o => o.visible).flatMap(cloudsOf).filter(c => c.n).map(c => { const m = [0, 0, 0]; for (let i = 0; i < c.n * 3; i++) m[i % 3] += c.p[i] / c.n; return { c, m: on(m, 0) }; }).filter(a => inside(a.m)).sort((a, b) => (Math.hypot(b.m[0] - W / 2, b.m[1] - H / 2) - Math.hypot(a.m[0] - W / 2, a.m[1] - H / 2)) * (central ? -1 : 1)); let hit = null;
        for (const { c, m } of all.slice(0, 4)) { const near = Array.from({ length: c.n }, (_, i) => i * 3).map(i => ({ i, p: on(c.p, i) })).filter(a => inside(a.p)).map(a => ({ ...a, d: Math.hypot(a.p[0] - m[0], a.p[1] - m[1]) })).sort((a, b) => a.d - b.d);
          for (let k = 0; k < near.length; k = Math.max(k + 1, Math.floor(k * 1.5))) { const { i, p } = near[k], far = v.fromArray(c.p, i).sub(camera.position).length(); ray.set(camera.position, v.divideScalar(far)); const h = hits(list)[0]; if (veil ? !h || h.distance > far : h && owner[named(h.object)?.name] === id) { hit = { id, x: p[0], y: p[1] }; break; } } if (hit) break; }
        if (!hit && within && !within.out) { const near = of(id).filter(o => o.visible && o.cut).flatMap(o => onFace(o, v)).map(q => ({ q, p: on(q, 0) })).filter(a => inside(a.p)).map(a => ({ ...a, d: Math.hypot(a.p[0] - W / 2, a.p[1] - H / 2) })).sort((a, b) => a.d - b.d); // all that shows of it is where it is cut
          for (let k = 0; k < near.length; k = Math.max(k + 1, Math.floor(k * 1.3))) { const { q, p } = near[k]; ray.set(camera.position, v.fromArray(q).sub(camera.position).normalize()); const h = hits(list)[0]; if (h && owner[named(h.object)?.name] === id) { hit = { id, x: p[0], y: p[1] }; break; } } }
        if (hit) found.push(hit);
      }
      return { found, busy, w, h, cell, W, H };
    },
    recentre() { if (last) go(last); },
    debug: { of, draw, pick, sweep, at: hitNode, cloudsOf, solid, faint, auto, veil, state: () => ({ pre, sel, fly, body, lit, plain, moving: moving.size }), ray, middle, size, camera, controls, renderer, nodes, stop() { running = false; }, start() { running = true; requestAnimationFrame(frame); }, set(t) { if (fly) { camera.position.copy(fly.p1); controls.target.copy(fly.a1); fly = null; } t0 = 1000 - t; draw(1000, true); } },
  };
}
