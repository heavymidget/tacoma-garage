// Power steering inside: a pump with vanes, a valve that feels the hand on the wheel, and a piston on the rack
import { THREE } from './scene.js';

// to: where the steering wheel is held, from -1 (right) to 1 (left). sweep: it goes to and fro by itself
export const helm = { to: 0, sweep: false };
const RAD = Math.PI / 180, PACE = .42; // full lock from straight takes a bit over two seconds
const HOT = 0xff3d2e, COLD = 0x3f7dff; // under pressure, and on its way back

export function steer(rig, self) {
  const V = a => new THREE.Vector3(...a), M = new THREE.Matrix4(), A = new THREE.Matrix4(), q = new THREE.Quaternion(), one = new THREE.Vector3(1, 1, 1), at = { pump: 0, pinion: 0, hand: 0 };
  const nodes = self.turning.map(t => ({ t, p: V(t.with.p), d: V(t.with.d).normalize(), m: t.with.m })), slides = rig.slide.map(n => self.held(n)), boots = Object.entries(rig.stretch).map(([n, [a, b]]) => ({ t: self.held(n), a, L: b - a }));
  let s = 0, push = 0, phase = 0, last = 0; // where the rack is, how far the valve is twisted, both from -1 to 1
  // the vanes: in a frame of their own along the pump's shaft
  const vn = rig.vanes, z = V(vn.d).negate().normalize(), x = new THREE.Vector3(1, 0, 0), y = z.clone().cross(x).normalize(), own = new THREE.Matrix4().makeBasis(x, y, z).setPosition(V(vn.at).addScaledVector(z, -vn.z)), vanes = self.copies(vn.node, vn.n), [mean, wave] = vn.oval;
  // the two halves of the cylinder, in the color of their pressure. Blended, but drawn along with what is solid, so that they show behind a see-through housing
  const c = rig.cylinder, inner = new THREE.Group(), room = [0, 1].map(() => { const m = new THREE.Mesh(new THREE.CylinderGeometry(c.r, c.r, 1, 36, 1).rotateZ(Math.PI / 2), new THREE.MeshBasicMaterial({ blending: THREE.CustomBlending, opacity: .55, depthWrite: false, toneMapped: false })); m.raycast = () => {}; m.renderOrder = 3; inner.add(m); return m; }), hot = new THREE.Color(HOT), cold = new THREE.Color(COLD); self.extra.add(inner);
  function pose(a, dt = 0) {
    const d = a - last; last = a; at.pump += d; const live = d > 0;
    if (helm.sweep && live && dt) { phase += dt * .62; helm.to = Math.sin(phase) * .92; } const goal = helm.to, way = goal - s, most = dt * PACE * (live ? 1 : .35); // without the pump it goes slowly, by the hand alone
    if (dt) s += Math.sign(way) * Math.min(Math.abs(way), most); else if (!d) { s = goal; push = 0; }
    if (dt) { const to = Math.abs(way) > .004 ? Math.sign(way) : 0; push += (to - push) * (1 - Math.exp(-dt * 7)); if (!to && Math.abs(push) < .01) push = 0; }
    at.pinion = s * rig.turns; at.hand = at.pinion + push * 5;
    for (const { t, p, d: axis, m } of nodes) { M.compose(p, q.setFromAxisAngle(axis, at[m] * RAD), one).multiply(A.makeTranslation(-p.x, -p.y, -p.z)).premultiply(self.F).multiply(self.back).multiply(t.home); M.decompose(t.o.position, t.o.quaternion, t.o.scale); }
    for (const t of slides) { M.makeTranslation(s * rig.rack, 0, 0).premultiply(self.F).multiply(self.back).multiply(t.home); M.decompose(t.o.position, t.o.quaternion, t.o.scale); }
    for (const { t, a: x0, L } of boots) { const k = (L + s * rig.rack) / L; M.makeTranslation(x0, 0, 0).multiply(A.makeScale(k, 1, 1)).multiply(A.makeTranslation(-x0, 0, 0)).premultiply(self.F).multiply(self.back).multiply(t.home); M.decompose(t.o.position, t.o.quaternion, t.o.scale); }
    vanes.forEach((m, i) => { const w = -at.pump * RAD + i * 2 * Math.PI / vn.n, r = mean + wave * Math.cos(2 * w); m.multiplyMatrices(own, M.makeRotationZ(w)).multiply(A.makeTranslation(r, 0, 0)); });
    const [x0, x1] = c.ends, p0 = c.piston[0] + s * rig.rack, p1 = c.piston[1] + s * rig.rack; [[x0, p0, push], [p1, x1, -push]].forEach(([a, b, k], i) => { const m = room[i]; m.position.set((a + b) / 2, c.at[1], c.at[2]); m.scale.set(Math.max(.001, b - a), 1, 1); m.material.color.copy(cold).lerp(hot, Math.max(0, Math.min(1, k))); });
  }
  // what the lines of fluid show: all of them while the pump turns, the pipes to the cylinder only while the wheel is being turned
  const on = { all: () => 1, idle: () => 1 - Math.min(1, Math.abs(push)), work: () => Math.min(1, Math.abs(push)), left: () => Math.max(0, push), right: () => Math.max(0, -push) };
  return { pose, inner, at: m => at[m], wheel: () => ({ s, push }), busy: () => Math.abs(helm.to - s) > .0005 || push !== 0, set() {}, runs: { on: l => { const k = on[l.by](); return k < .06 ? 0 : k; }, rate: l => l.back ? -1 : 1 } };
}
