// The drivetrain inside: transfer case, front and rear differential, and the wheels. All of them show the same moment, so there is one state for all.
// How fast everything turns follows from the teeth, from what is locked together, and from which wheels have grip
import { THREE } from './scene.js';

// range: 2H, 4H or 4L. lock: the rear locker. way: straight, turn (to the left) or air (rear left and front right wheel off the ground)
export const road = { range: '2H', lock: false, way: 'straight' };
const RAD = Math.PI / 180, MAIN = 43 / 11, LOW = 1 + 83 / 53, SIDE = 16 / 10; // ring gear to pinion, low range, side gear to spider gear
export const tied = s => s.lock && s.range === '4L'; // the truck lets the locker in only in 4L
// how far each wheel has to roll in a left turn, for a truck with this wheelbase, compared with the middle of the rear axle
const R = 6.5, BASE = 3.582, HALF = .8, near = R - HALF, far = R + HALF, arc = { rl: near / R, rr: far / R, fl: Math.hypot(near, BASE) / R, fr: Math.hypot(far, BASE) / R };

// turns for one turn of the shaft that comes from the transmission. All count as forward, and `fin`, the half of the front axle that is let go in 2H, may run backward
export function rates(s) {
  const low = 1 / LOW, out = s.range === '4L' ? low : 1, four = s.range !== '2H', v = out / MAIN, w = { rl: v, rr: v, fl: v, fr: v };
  if (s.way === 'turn') {
    if (!tied(s)) { w.rl = v * arc.rl; w.rr = v * arc.rr; } if (!four) { w.fl = v * arc.fl; w.fr = v * arc.fr; }
    else { const d = (arc.fr - arc.fl) / (arc.fr + arc.fl); w.fl = v * (1 - d); w.fr = v * (1 + d); } // both driveshafts turn at the same speed, so the front wheels can't roll as far as they would have to
  } else if (s.way === 'air' && !tied(s)) { w.rl = 2 * v; w.rr = w.fl = 0; w.fr = four ? 2 * v : 0; } // the wheel without grip takes all of the motion
  const fprop = four ? out : 0, fring = fprop / MAIN; return { input: 1, low, out, prop: out, rring: v, ...w, rspin: (v - w.rl) * SIDE, fprop, fring, fin: 2 * fring - w.fl, fspin: (fring - w.fl) * SIDE };
}
// where the drive goes. It takes grip and motion together, so a wheel that stands or hangs in the air with its axle locked gets nothing
export function drives(s) {
  const four = s.range !== '2H', air = s.way === 'air', lock = tied(s), front = four && !(air && lock); return { input: 1, out: 1, prop: 1, high: s.range !== '4L', low: s.range === '4L', lock, rl: !(air && lock), rr: !air || lock, fprop: front, fl: four && !air, fr: front };
}
// one word for each wheel
export function wheels(s) {
  const r = rates(s), p = drives(s), air = s.way === 'air'; return Object.fromEntries(['fl', 'fr', 'rl', 'rr'].map(k => [k, !r[k] ? 'stands' : air && !tied(s) ? 'spins' : p[k] ? 'drives' : air && (k === 'rl' || k === 'fr') ? 'turns' : 'rolls']));
}

export function drive(rig, self) {
  const V = a => new THREE.Vector3(...a), M = new THREE.Matrix4(), A = new THREE.Matrix4(), B = new THREE.Matrix4(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1), at = {}, now0 = rates(road); for (const m in now0) at[m] = 0;
  const nodes = self.turning.map(t => ({ t, p: V(t.with.p || [0, 0, 0]), d: V(t.with.d), m: t.with.m, k: t.with.k ?? 1, steer: t.with.steer && V(t.with.steer) }));
  const slides = Object.entries(rig.slide || {}).map(([n, s]) => { const own = nodes.find(x => x.t.id === n); if (own) { own.slide = { by: V(s.by), s: s.s }; return own; } const x = { t: self.held(n), slide: { by: V(s.by), s: s.s } }; nodes.push(x); return x; });
  // spider gears go round with their case and turn on their own pins
  const sp = rig.spiders, pins = sp ? sp.at.map(b => { const z = V(b), x = new THREE.Vector3(1, 0, 0), y = z.clone().cross(x); return new THREE.Matrix4().makeBasis(x, y, z); }) : [], spiders = sp ? self.copies(sp.node, pins.length) : [];
  const sets = (rig.sets || []).map(s => ({ ...s, kit: self.copies(s.kit, s.start.length), own: 0 }));
  let now = now0, from = now0, mix = 1, last = 0; const goal = () => ({ low: road.range === '4L', four: road.range !== '2H', free: road.range === '2H', lock: tied(road), turn: road.way === 'turn' }), slid = Object.fromEntries(Object.entries(goal()).map(([k, v]) => [k, +v])), rate = m => from[m] + (now[m] - from[m]) * mix, soft = t => t * t * (3 - 2 * t);
  function pose(a, dt = 0) {
    const d = a - last, to = goal(); last = a;
    if (dt) { mix = Math.min(1, mix + dt / .7); for (const k in slid) slid[k] += Math.sign(to[k] - slid[k]) * Math.min(Math.abs(to[k] - slid[k]), dt / .6); } else if (!d) { mix = 1; for (const k in slid) slid[k] = +to[k]; }
    for (const m in at) at[m] += rate(m) * d; for (const c of self.chains) c.pose(at[rig.chain]);
    for (const { t, p, d: axis, m, k, steer, slide } of nodes) {
      if (p) M.compose(o.copy(p), q.setFromAxisAngle(axis, at[m] * k * RAD), one).multiply(A.makeTranslation(-p.x, -p.y, -p.z)); else M.identity();
      if (slide) M.premultiply(A.makeTranslation(...o.copy(slide.by).multiplyScalar(soft(slid[slide.s]))));
      if (steer && slid.turn) M.premultiply(A.makeTranslation(-steer.x, -steer.y, -steer.z)).premultiply(B.makeRotationY((steer.x > 0 ? 25 : 20) * RAD * soft(slid.turn))).premultiply(A.makeTranslation(steer.x, steer.y, steer.z)); // the wheel on the inside turns in farther
      M.premultiply(self.F).multiply(self.back).multiply(t.home); M.decompose(t.o.position, t.o.quaternion, t.o.scale);
    }
    if (sp) { A.makeRotationX(at[sp.orbit] * RAD); pins.forEach((b, i) => spiders[i].multiplyMatrices(A, b).multiply(B.makeRotationZ(at[sp.spin] * RAD))); }
    for (const s of sets) { const [zs, zp] = s.teeth, c = rate(s.carrier); s.own += (c - (rate(s.sun) - c) * zs / zp) * d; s.start.forEach((b, j) => { const p = (j * 360 / s.start.length - at[s.carrier]) * RAD, r = (b - s.own) * RAD; s.kit[j].makeRotationZ(r).setPosition(Math.cos(p) * s.R, Math.sin(p) * s.R, s.z); }); }
  }
  const o = new THREE.Vector3(), wheel = { rl: MAIN, rr: MAIN, fl: MAIN, fr: MAIN };
  return { pose, at: m => at[m], busy: () => mix < 1 || Object.entries(goal()).some(([k, v]) => slid[k] !== +v), rows: sp && { [sp.node]: (i, [, , z]) => sp.at[i].map(x => x * z) }, set(now1) { from = Object.fromEntries(Object.keys(now).map(m => [m, rate(m)])); now = rates(road); mix = now1 ? 1 : 0; },
    runs: { on: l => +drives(road)[l.by], rate: l => rate({ high: 'out', lock: 'out', low: 'out' }[l.by] || l.by) * (wheel[l.by] || 1) } };
}
