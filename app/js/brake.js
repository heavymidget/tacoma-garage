// Brakes inside: a disc that four pistons squeeze, or two shoes that spread in a drum.
// The rig (src/brake_in.py) is drawn with the brake on. Everything here is measured from there
import { THREE } from './scene.js';

// what the driver does. pedal, hand: how far the pedal and the parking brake are on, 0 to 1. worn: the linings are thin. pump: the pedal goes down and up by itself. roll: the wheel is pushed on, as on a slope
export const brake = { pedal: 0, hand: 0, worn: false, pump: false, roll: false };
const RAD = Math.PI / 180, BITE = .4, COLD = new THREE.Color(0x3f7dff), HOT = new THREE.Color(0xff3d2e); // up to BITE the linings travel to disc or drum, from there on the pressure rises
const clamp = t => Math.min(1, Math.max(0, t)), toward = (v, to, most) => v + Math.sign(to - v) * Math.min(Math.abs(to - v), most);

export function brakes(rig, self) {
  const M = new THREE.Matrix4(), A = new THREE.Matrix4(), B = new THREE.Matrix4(), T = new THREE.Matrix4(), drum = rig.type === 'drum', at = { wheel: 0 }, inner = new THREE.Group(); self.extra.add(inner);
  let p = 0, h = 0, w = 0, press = 0, spin = 1, heat = 0, moved = 0, phase = 0, last = 0, clicks = 0, star = 0, caught = false, gap = 1; // p, h, w: pedal, parking brake and wear as they are now. spin: how fast the wheel still turns
  const put = (t, m) => { m.premultiply(self.F).multiply(self.back).multiply(t.home).decompose(t.o.position, t.o.quaternion, t.o.scale); }; // moves an object from its place in the file
  const swing = (m, deg, [y, z]) => m.makeTranslation(0, y, z).multiply(A.makeRotationX(deg * RAD)).multiply(A.makeTranslation(0, -y, -z)), stretch = (m, k, z) => m.makeTranslation(0, 0, z).multiply(A.makeScale(1, 1, k)).multiply(A.makeTranslation(0, 0, -z));
  const room = turn => { const m = new THREE.Mesh(turn(new THREE.CylinderGeometry(1, 1, 1, 32, 1)), new THREE.MeshBasicMaterial({ blending: THREE.CustomBlending, opacity: .6, depthWrite: false, toneMapped: false })); m.raycast = () => {}; m.renderOrder = 3; inner.add(m); return m; }; // brake fluid behind a piston, in the color of its pressure
  const poseDisc = drum ? null : disc(), poseDrum = drum ? shoes() : null, hot = rig.glow && self.turning.find(t => t.id === rig.glow.node)?.o;

  function disc() {
    const pads = Object.entries(rig.pads).map(([n, s]) => [self.held(n), s]), linings = Object.entries(rig.linings).map(([n, s]) => [self.held(n), s]), [x0, thick, thin] = rig.lining, rooms = rig.rooms.map(r => [r, room(g => g.rotateZ(Math.PI / 2))]), bend = rig.seals && lean(rig.seals);
    return () => {
      const off = rig.stroke * (1 - clamp(p / BITE)), gone = thin * w; press = clamp((p - BITE) / (1 - BITE));
      for (const [t, s] of pads) put(t, M.makeTranslation(s * (off - gone), 0, 0));
      for (const [t, s] of linings) put(t, M.makeTranslation(s * (off + x0), 0, 0).multiply(A.makeScale((thick - gone) / thick, 1, 1)).multiply(A.makeTranslation(-s * x0, 0, 0)));
      bend?.(rig.stroke - off);
      for (const [r, m] of rooms) { const a = r.ends[0] + off - gone, b = r.ends[1]; m.position.set(r.s * (a + b) / 2, ...r.at); m.scale.set(b - a, r.r, r.r); }
    };
  }
  // the square rubber rings in the bores: the inner edge goes along with the piston, the outer one stays in its groove. Returns what bends them by d
  function lean({ node, r: [r0, r1] }) {
    const t = self.held(node), { o } = t, list = [], v = new THREE.Vector3(), q = new THREE.Matrix4(); o.updateWorldMatrix(true, true); const own = o.matrixWorld.clone().invert().premultiply(t.home).premultiply(self.back); // from the scene to the rig's axes
    o.traverse(m => {
      if (!m.isMesh) return; q.multiplyMatrices(own, m.matrixWorld); const old = m.geometry.attributes.position, n = old.count, p = new Float32Array(n * 3), k = new Float32Array(n), x = new THREE.Vector3(1, 0, 0).transformDirection(q.clone().invert()).divideScalar(new THREE.Vector3().setFromMatrixColumn(q, 0).length());
      for (let i = 0; i < n; i++) { v.fromBufferAttribute(old, i).toArray(p, i * 3); v.applyMatrix4(q); k[i] = -Math.sign(v.x) * clamp((r1 - Math.min(...rig.rooms.map(r => Math.hypot(v.y - r.at[0], v.z - r.at[1])))) / (r1 - r0)); }
      const now = new THREE.BufferAttribute(p.slice(), 3); m.geometry = m.geometry.clone(); m.geometry.setAttribute('position', now); list.push({ p, k, x, now, n });
    });
    let was = 0; return d => { put(t, M.identity()); if (Math.abs(d - was) < 1e-5) return; was = d; for (const { p, k, x, now, n } of list) { for (let i = 0; i < n; i++) now.setXYZ(i, p[i * 3] + x.x * k[i] * d, p[i * 3 + 1] + x.y * k[i] * d, p[i * 3 + 2] + x.z * k[i] * d); now.needsUpdate = true; } };
  }
  function shoes() {
    const g = rig.swing, S = rig.strut, L = rig.lever, C = rig.cylinder, K = rig.cable, own = Object.fromEntries(Object.entries(rig.moves).map(([k, list]) => [k, list.map(n => self.held(n))])), fluid = room(q => q.rotateX(Math.PI / 2)), front = new THREE.Matrix4(), rear = new THREE.Matrix4(), arm = S.y - g.front[0], reach = C.y - g.front[0];
    const all = (k, f) => own[k].forEach((t, i) => put(t, f(M, i)));
    return dt => {
      const pedal = clamp(p / BITE), hand = clamp(h / .7); let rest = g.rest - clicks * g.notch; const touch = -g.worn * w; gap = (rest - touch) / g.rest;
      // too much play: the lever by the star wheel gets behind the next tooth
      if (pedal > .97 && !caught && rest - touch > g.rest + g.notch * .6) { clicks++; caught = true; rest -= g.notch; } if (pedal < .1) caught = false; star = dt ? toward(star, clicks, dt * 5) : clicks;
      const G = rest - touch, out = rest - G * Math.max(pedal, hand), push = 2 * G * hand * RAD * arm; // out: by how many degrees the shoes have let go of the drum. push: how far the parking brake's lever has moved the strut
      press = Math.max(clamp((p - BITE) / (1 - BITE)), clamp((h - .7) / .3)); swing(front, -out, g.front); swing(rear, out, g.rear);
      const free = Math.max(0, 2 * G * Math.max(pedal, hand) * RAD * arm - push), zR = out * RAD * arm + push + free * .82, zF = zR - 2 * rest * RAD * arm, turned = Math.asin(Math.min(.9, push / L.arm)) / RAD, move = -out * RAD * reach; // free: how much play the strut has between the shoes. Most of it shows at the rear one
      all('front', m => m.copy(front)); all('rear', m => m.copy(rear)); all('linings', (m, i) => m.copy(i ? rear : front).multiply(A.makeScale(1, 1 - g.thin * w, 1 - g.thin * w)));
      all('lever', m => m.copy(rear).multiply(swing(B, -turned, L.at))); all('adjust', m => m.copy(front).multiply(swing(B, -Math.min(9, free / rig.adjust.arm / RAD * .16), rig.adjust.at)).premultiply(T.makeTranslation(0, 0, (out * RAD * arm + zF) / 2))); // the gaps are drawn too large, so its end is kept on the star wheel
      all('strutF', m => m.makeTranslation(0, 0, zF)); all('strutR', m => m.makeTranslation(0, 0, zR)); all('star', m => m.makeTranslation(S.x, S.y, zF).multiply(A.makeRotationZ(-star * 2 * Math.PI / S.teeth)).multiply(A.makeTranslation(-S.x, -S.y, 0)));
      all('pistonF', m => m.makeTranslation(0, 0, move)); all('pistonR', m => m.makeTranslation(0, 0, -move)); all('boots', (m, i) => stretch(m, (.174 + move) / .174, i ? -.27 : .27)); all('coil', m => stretch(m, (.122 + move) / .122, 0)); all('spring', m => stretch(m, (.866 - out * RAD * arm) / .866, 0));
      const [z0, z1] = K.ends, gone = Math.sin(turned * RAD) * (L.at[0] - K.y); all('cable', m => stretch(m, (z0 - z1 - gone) / (z0 - z1), z0));
      const half = Math.max(.01, C.half + move); fluid.position.set(C.at[0], C.at[1], 0); fluid.scale.set(C.r, C.r, 2 * half);
    };
  }
  function pose(a, dt = 0) {
    const d = a - last, was = p; last = a;
    if (brake.pump && dt) { phase = (phase + dt) % 2.4; brake.pedal = phase < 1.15 ? 1 : 0; } const worn = brake.worn ? 1 : 0;
    if (dt) { p = toward(p, brake.pedal, dt * 2.6); h = toward(h, drum ? brake.hand : 0, dt * 1.5); w = toward(w, worn, dt * .9); } else if (!d) { p = brake.pedal; h = drum ? brake.hand : 0; w = worn; }
    if (!worn) clicks = drum ? Math.min(clicks, Math.floor(rig.swing.worn * w / rig.swing.notch)) : 0; moved = p - was; drum ? poseDrum(dt) : poseDisc();
    // the wheel slows down as long as the linings press, and gets going again without them
    if (dt) { const goes = d > 0; spin = press > .02 ? Math.max(brake.roll ? .45 : 0, spin - press * dt * .85) : Math.min(1, spin + dt * .6); heat = clamp(heat + (goes ? spin * press * dt * .9 : 0) - heat * dt * .16); } at.wheel += d * spin;
    for (const t of self.turning) put(t, M.makeRotationX(at.wheel * RAD));
    for (const m of inner.children) m.material.color.copy(COLD).lerp(HOT, clamp((p - BITE) / .15));
    hot?.traverse(m => { const b = m.userData.base || m.material; if (b?.name === rig.glow.mat && b.emissive) { b.emissive.setHex(0xff5a14); b.emissiveIntensity = heat * .25; } });
  }
  // what runs along the lines: fluid only while the pedal moves, the force of the parking brake while it is on
  const on = { free: () => 1 - clamp((p - BITE) / .15), press: () => clamp((p - BITE) / .15), hand: () => clamp(h * 3), leak: () => 1, wheel: () => 1 }, step = { free: () => moved * .85, press: () => moved * .85 + .0015, hand: dt => dt * .55, leak: dt => dt * .16 };
  return { pose, inner, at: m => at[m], now: () => ({ pedal: p, hand: h, worn: w, press, spin, heat, gap, clicks }), set() {}, busy: () => brake.pump || Math.abs(brake.pedal - p) + Math.abs((drum ? brake.hand : 0) - h) + Math.abs((brake.worn ? 1 : 0) - w) + Math.abs(clicks - star) > .0005,
    runs: { on: l => { const k = on[l.by](); return k < .06 ? 0 : k; }, rate: () => spin, step: (l, dt) => step[l.by]?.(dt) } };
}
