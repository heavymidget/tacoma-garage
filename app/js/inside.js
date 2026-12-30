// Looking inside the engine, the transmission and the rest: what is there several times is built from one shape, everything is moved the way it moves in the car,
// the housings are cut open towards the camera, and everything can be taken apart. The numbers come from the car's data/inside.js, the shapes from its model files.
import { THREE } from './scene.js';
import { stream } from './flow.js';
import { drive } from './drive.js';
import { steer } from './steer.js';
import { brakes } from './brake.js';

const RAD = Math.PI / 180, wrap = (a, n) => ((a % n) + n) % n, none = () => {};
const basis = (m, x, y, p) => m.set(x[0], y[0], 0, p[0], x[1], y[1], 0, p[1], 0, 0, x[2] ?? x[0] * y[1] - x[1] * y[0] > 0 ? 1 : -1, p[2], 0, 0, 0, 1); // axes x and y lie across the crankshaft

// ---- the frame of each machine in the car: the shaft of engine and transmission leans back a little. roll: turned round that shaft, so that a cut can go through two shafts at once
function frameOf(rig) { const g = new THREE.Group(); g.position.fromArray(rig.at); g.rotation.set(-rig.tilt * RAD, 0, (rig.roll || 0) * RAD); g.updateMatrix(); return g.matrix.clone(); }

export function prepare(rig, g) {
  const F = frameOf(rig), back = F.clone().invert(), take = n => { const o = g.children.find(c => c.name === n); if (o) g.remove(o); return o; };
  const group = name => { const o = new THREE.Group(); o.name = name; F.decompose(o.position, o.quaternion, o.scale); g.add(o); return o; };
  // the same shape in several places; each copy is moved by its own matrix
  function copies(name, n) { const shape = take(name), o = group(name), list = []; for (let i = 0; i < n; i++) { const c = new THREE.Group(); c.matrixAutoUpdate = false; c.userData.i = i; c.add(shape.clone()); c.children[0].name = ''; o.add(c); list.push(c.matrix); } return kits[name] = list; }
  const kits = {}, movers = new Set(), held = (n, x, y, more) => { const o = g.children.find(c => c.name === n); movers.add(o); return { id: n, o, home: new THREE.Matrix4().compose(o.position, o.quaternion, o.scale), x, y, ...more }; };
  const turning = Object.entries(rig.turn || {}).map(([n, v]) => { const [x, y, k, at] = Array.isArray(v) ? v : [0, 0]; return held(n, x, y, { k, at, with: v }); });
  const M = new THREE.Matrix4(), R = new THREE.Matrix4(), T = new THREE.Matrix4();
  // turn something about its own axis along the crankshaft by an angle in degrees, clockwise as seen from the front
  const spin = (t, a) => { M.makeTranslation(t.x, t.y, 0).multiply(R.makeRotationZ(-a * RAD)).multiply(T.makeTranslation(-t.x, -t.y, 0)).premultiply(F).multiply(back).multiply(t.home); M.decompose(t.o.position, t.o.quaternion, t.o.scale); };
  const self = { rig, F, back, copies, group, take, held, turning, spin, extra: new THREE.Group(), chains: chainsOf(rig, g, take, group) };
  self.extra.name = ''; F.decompose(self.extra.position, self.extra.quaternion, self.extra.scale);
  Object.assign(self, { piston, planetary, drive, steer, brake: brakes }[rig.kind](rig, self));
  const apart = takeApart(rig, self, g, kits, movers), move = self.pose; let last = 0, flow = null; const across = new THREE.Vector3(0, 1, 0), streams = {};
  self.pose = (a, dt = 0) => { move(a, dt); apart.place(); flow?.move(a - last, dt, across); last = a; };
  Object.assign(self, { gone: apart.gone, apart(k) { apart.k = k; if (self.inner) self.inner.visible = k < .02; if (flow) flow.group.visible = k < .02; },
    // which flow is on show. `way`: the direction that the cut looks in, so that what is drawn in its plane faces the camera
    show(name) { if (flow) self.extra.remove(flow.group); flow = name && rig.flow?.[name] ? streams[name] ||= stream(rig.flow[name], self.runs) : null; if (flow) { self.extra.add(flow.group); flow.group.visible = apart.k < .02; flow.move(0, 0, across); } }, flowing: () => flow, face(way) { const x = Math.abs(way.y) > .5 ? 1 : 0; if (across.x !== x) { across.set(x, 1 - x, 0); flow?.move(0, 0, across); } } });
  self.pose(self.start || 0); return self;
}

// ---- taken apart: every object has a way to go, and its own part of the slider: [x, y, z, from, to]. Shapes that are there several times go along the axes of their row of cylinders
function takeApart(rig, self, g, kits, movers) {
  const R = new THREE.Matrix3().setFromMatrix4(self.F), list = [], of = new Map();
  for (const [n, [x, y, z, from, to]] of Object.entries(rig.apart || {})) { const o = g.children.find(c => c.name === n); if (!o) continue; const kit = self.rows?.[n] && kits[n], w = { o, from, to, home: o.position.clone(), kit, moves: movers.has(o) }; w.ways = kit ? kit.map((_, i) => new THREE.Vector3(...self.rows[n](i, [x, y, z]))) : [new THREE.Vector3(x, y, z).applyMatrix3(R)]; list.push(w); of.set(o, w); }
  const out = { k: 0, place, gone }, part = w => { const t = Math.min(1, Math.max(0, (out.k - w.from) / (w.to - w.from))); return t * t * (3 - 2 * t); };
  // called after everything has been put where it is in the running machine
  function place() { for (const w of list) { const t = part(w); if (w.kit) { if (t) w.kit.forEach((m, i) => { const e = m.elements, v = w.ways[i]; e[12] += v.x * t; e[13] += v.y * t; e[14] += v.z * t; }); } else { if (!w.moves) w.o.position.copy(w.home); if (t) w.o.position.addScaledVector(w.ways[0], t); } } }
  // how far a mesh of an object is from its place, in the units of the scene
  function gone(o, m, v) { const w = of.get(o); if (!w) return v.set(0, 0, 0); if (!w.kit) return v.copy(w.ways[0]).multiplyScalar(part(w)); let c = m; while (c && c.userData.i === undefined) c = c.parent; return v.copy(w.ways[c?.userData.i ?? 0]).multiplyScalar(part(w)).applyMatrix3(R); }
  return out;
}

// ---- chains: links that run along a closed line. The mesh from the file only stands in for them when a tap has to hit something
function chainsOf(rig, g, take, group) {
  const names = rig.links; if (!names) return []; const shapes = names.map(take), out = [];
  for (const [name, c] of Object.entries(rig.chains)) {
    const stand = take(name), o = group(name); o.add(stand); stand.name = ''; stand.matrix.compose(stand.position, stand.quaternion, stand.scale).premultiply(new THREE.Matrix4().compose(o.position, o.quaternion, o.scale).invert()); stand.matrix.decompose(stand.position, stand.quaternion, stand.scale); stand.traverse(m => { if (m.isMesh) { m.visible = false; m.userData.stand = true; } });
    // the line as points at even distances, so finding a place on it takes no search
    const p = c.path, d = [0]; for (let i = 0; i < p.length; i++) { const a = p[i], b = p[(i + 1) % p.length]; d.push(d[i] + Math.hypot(b[0] - a[0], b[1] - a[1])); }
    const L = d.at(-1), N = Math.ceil(L / .012), X = new Float32Array(N + 1), Y = new Float32Array(N + 1); for (let i = 0, j = 1; i <= N; i++) { const s = i / N * L; while (j < d.length - 1 && d[j] < s) j++; const t = (s - d[j - 1]) / (d[j] - d[j - 1] || 1), a = p[j - 1], b = p[j % p.length]; X[i] = a[0] + (b[0] - a[0]) * t; Y[i] = a[1] + (b[1] - a[1]) * t; }
    const at = s => { const f = wrap(s / L, 1) * N, i = Math.floor(f), t = f - i; return [X[i] + (X[i + 1] - X[i]) * t, Y[i] + (Y[i + 1] - Y[i]) * t]; };
    const sets = shapes.map((shape, k) => { const list = []; shape.updateMatrixWorld(true); shape.traverse(m => { if (!m.isMesh) return; const q = new THREE.InstancedMesh(m.geometry, m.material, c.n); q.frustumCulled = false; q.raycast = none; q.userData.loose = true; o.add(q); list.push([q, m.matrixWorld.clone()]); }); return list; });
    const A = new THREE.Matrix4(), B = new THREE.Matrix4();
    const step = L / (2 * c.n), roller = (angle, i) => at((i - angle / 360 * rig.teeth) * step); // where a roller is
    out.push({ name, roller, n: 2 * c.n, pose(angle) { for (let i = 0; i < 2 * c.n; i++) { const a = roller(angle, i), b = roller(angle, i + 1), l = Math.hypot(b[0] - a[0], b[1] - a[1]), x = [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; basis(A, x, [-x[1], x[0]], [a[0], a[1], c.z]); for (const [q, own] of sets[i % 2]) q.setMatrixAt(i >> 1, B.multiplyMatrices(A, own)); } for (const l of sets) for (const [q] of l) q.instanceMatrix.needsUpdate = true; } });
  }
  return out;
}

// ---- a piston engine. The angle is the crankshaft's, from the moment the first cylinder fires; after two turns everything starts over
export const STROKES = [['power', 'Power', 0xff5a2e], ['exhaust', 'Exhaust', 0x8d939c], ['intake', 'Intake', 0x3b8cff], ['compression', 'Compression', 0x9a62f0]];
function piston(rig, self) {
  const { cylinders: C, valves, kit, lean, crank: r, rod: l, arm } = rig, n = C.length, rods = kit.rod.map(k => self.copies(k, n)), pistons = kit.piston.map(k => self.copies(k, n));
  const two = n * 2, V = { in: self.copies(kit.valve[0], two), ex: self.copies(kit.valve[1], two) }, springs = self.copies(kit.spring[0], two * 2), rockers = self.copies(kit.rocker[0], two * 2), lash = self.copies(kit.lash[0], two * 2);
  // from a bank's own axes (e: across, + to the exhaust; v: along the cylinders) to the engine's
  const place = (s, e, v, z) => { const c = Math.cos(lean * RAD), q = Math.sin(lean * RAD) * s, u = s * e; return [u * c + v * q, -u * q + v * c, z]; }, dir = (s, e, v) => place(s, e, v, 0).slice(0, 2);
  const lift = (v, x) => { const k = Math.abs(wrap(x - v.mid + rig.cycle / 2, rig.cycle) - rig.cycle / 2) / v.half; return k < 1 ? v.lift * Math.cos(k * Math.PI / 2) ** 2 : 0; };
  const inner = new THREE.Group(); self.extra.add(inner);
  // what is in the cylinders: a column of gas between piston and head in the color of its stroke, and the spark
  const gas = C.map(() => { const m = new THREE.Mesh(new THREE.CylinderGeometry(rig.bore - .012, rig.bore - .012, 1, 40, 1).translate(0, .5, 0), new THREE.MeshBasicMaterial({ blending: THREE.CustomBlending, depthWrite: false, toneMapped: false })); m.matrixAutoUpdate = false; m.raycast = none; m.renderOrder = 3; inner.add(m); return m; });
  const spark = C.map(c => { const m = new THREE.Mesh(new THREE.SphereGeometry(.05, 16, 12), new THREE.MeshBasicMaterial({ color: 0xfff3c4, transparent: true, depthWrite: false, toneMapped: false })); m.raycast = none; m.renderOrder = 4; m.position.fromArray(place(c.side, 0, rig.top + .06, c.z)); inner.add(m); return m; });
  const adjusters = () => C.forEach((c, i) => { let j = i * 4; for (const k of ['in', 'ex']) for (const z of [-1, 1]) { const v = valves[k], x = dir(c.side, 1, 0), y = dir(c.side, 0, 1); basis(lash[j++], x, y, place(c.side, v.pivot[0], v.pivot[1], c.z + z * v.gap)); } });
  let now = 0; const rows = Object.fromEntries([...kit.rod, ...kit.piston].map(k => [k, i => C[i].side]).concat(kit.valve.map(k => [k, i => C[i >> 1].side]), [...kit.spring, ...kit.rocker, ...kit.lash].map(k => [k, i => C[i >> 2].side])).map(([k, side]) => [k, (i, v) => place(side(i), ...v)]));
  function pose(a) {
    now = a; adjusters(); for (const t of self.turning) self.spin(t, a * t.k + t.at); for (const c of self.chains) c.pose(a);
    C.forEach((c, i) => {
      const s = c.side, th = (c.pin + a - lean * s) * RAD, u = r * Math.sin(th), w = r * Math.cos(th), up = w + Math.sqrt(l * l - u * u), big = [Math.sin((c.pin + a) * RAD) * r, Math.cos((c.pin + a) * RAD) * r, c.z], y = dir(s, -u / l * s, (up - w) / l);
      for (const k of rods) basis(k[i], [y[1], -y[0]], y, big); const x = dir(s, 1, 0), v = dir(s, 0, 1); for (const k of pistons) { basis(k[i], x, v, place(s, 0, up, c.z)); if (s < 0) k[i].elements[10] = -1; }
      const f = wrap(a - c.fire, rig.cycle), stroke = STROKES[Math.floor(f / 180)], g = gas[i], crown = up + rig.crown, h = Math.max(.01, rig.top + rig.roof * .6 - crown); basis(g.matrix, x, v, place(s, 0, crown, c.z)); g.matrix.elements[4] *= h; g.matrix.elements[5] *= h; if (s < 0) g.matrix.elements[10] = -1;
      g.material.color.setHex(stroke[2]); const e = f % 180 / 180; g.material.opacity = stroke[0] === 'power' ? .82 - .34 * e : stroke[0] === 'exhaust' ? .48 : stroke[0] === 'intake' ? .4 : .4 + .4 * e; spark[i].visible = f < 24; spark[i].scale.setScalar(1 + f / 16); spark[i].material.opacity = 1 - f / 24;
      let j = i * 4, q = { in: i * 2, ex: i * 2 };
      for (const k of ['in', 'ex']) for (const z of [-1, 1]) {
        const q0 = valves[k], h = lift(q0, f), d = q0.dir, at = c.z + z * q0.gap, y1 = dir(s, d[0], d[1]), x1 = dir(s, d[1], -d[0]); basis(V[k][q[k]++], x1, y1, place(s, q0.face[0] - d[0] * h, q0.face[1] - d[1] * h, at));
        basis(springs[j], x1, y1, place(s, q0.seat[0], q0.seat[1], at)); const e1 = springs[j].elements, sc = (rig.spring - h) / rig.spring; e1[4] *= sc; e1[5] *= sc;
        const g0 = q0.sign, px = (q0.tip[0] - q0.pivot[0]) / arm, py = (q0.tip[1] - q0.pivot[1]) / arm, t = Math.asin(h / arm) * g0, X = [px * Math.cos(t) - py * Math.sin(t), px * Math.sin(t) + py * Math.cos(t)], Y = px > 0 ? [-X[1], X[0]] : [X[1], -X[0]]; basis(rockers[j], dir(s, ...X), dir(s, ...Y), place(s, q0.pivot[0], q0.pivot[1], at)); j++;
      }
    });
  }
  return { pose, inner, rows, runs: { on: l => l.gate ? Math.min(1, lift(valves[l.gate[1]], wrap(now - C[l.gate[0]].fire, rig.cycle)) / valves[l.gate[1]].lift * 1.6) : 1, rate: () => 1 }, strokeOf: (i, a) => STROKES[Math.floor(wrap(a - C[i].fire, rig.cycle) / 180)] };
}

// ---- the face where a housing is cut: flat color with fine hatching, like a section in a drawing
const FACES = { alu: 0xb9412f, iron: 0x74251c, plastic: 0x7d2f25, steel: 0x2c5f8f, lining: 0xb9832f, rubber: 0xf08a24, boot: 0x5b6670 }, IDLE = 0x5b6670; // housings red, what turns in them blue, seals of the brakes orange. Clutches are gray, and yellow while they are closed
export const SHUT = new THREE.Color(0xffb400), OPEN = new THREE.Color(IDLE);
export function section(kind) {
  return new THREE.ShaderMaterial({ side: THREE.DoubleSide, stencilWrite: true, stencilRef: 0, stencilFunc: THREE.NotEqualStencilFunc, stencilFail: THREE.ReplaceStencilOp, stencilZFail: THREE.ReplaceStencilOp, stencilZPass: THREE.ReplaceStencilOp, uniforms: { ink: { value: new THREE.Color(FACES[kind] ?? IDLE) } },
    vertexShader: 'varying vec2 p;void main(){p=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: `uniform vec3 ink;varying vec2 p;void main(){float x=(p.x+p.y)*14.,w=fwidth(x),l=abs(fract(x)-.5);float h=(1.-smoothstep(.06,.06+w*1.2,l))*(1.-smoothstep(.25,.6,w));gl_FragColor=vec4(ink*(1.-.22*h),1.);
#include <colorspace_fragment>
}` });
}

// ---- an automatic with planetary gears. The angle is the input shaft's. What each gear does follows from the tooth counts and from what is closed or held in it
// the members: what turns as one piece, named by the sets that they belong to
const membersOf = rig => rig.members ||= [...new Set(rig.sets.flatMap(s => [s.sun, s.ring, s.carrier]))].filter(m => m !== 'input');
// turns of every member for one turn of the input shaft
export function speeds(rig, gear) {
  const MEMBERS = membersOf(rig), rows = [], row = (list, at = 0) => { const r = MEMBERS.map(() => 0); for (const [m, k] of list) if (m === 'input') at -= k; else r[MEMBERS.indexOf(m)] += k; rows.push([...r, at]); };
  for (const { sun, ring, carrier, teeth: [s, , r] } of rig.sets) row([[sun, s], [ring, r], [carrier, -s - r]]);
  const shut = rig.gears[gear]; for (const k of shut) { const [a, b] = rig.joins[k]; row(b ? [[a, 1], [b, -1]] : [[a, 1]]); } if (!shut.length) for (const m of rig.idle) row([[m, 1]]); // nothing closed: these stand still, the output shaft with the vehicle
  const n = MEMBERS.length; for (let i = 0; i < n; i++) { let p = i; for (let j = i; j < n; j++) if (Math.abs(rows[j][i]) > Math.abs(rows[p][i])) p = j; [rows[i], rows[p]] = [rows[p], rows[i]]; for (let j = 0; j < n; j++) if (j !== i) { const f = rows[j][i] / rows[i][i]; for (let k = i; k <= n; k++) rows[j][k] -= f * rows[i][k]; } }
  const slip = { R: .16, 1: .16, 2: .1 }[gear] || 0; return { input: 1, engine: 1 + slip, stator: slip ? 0 : 1, ...Object.fromEntries(MEMBERS.map((m, i) => [m, rows[i][n] / rows[i][i]])) };
}
function planetary(rig, self) {
  const kits = rig.sets.map(s => self.copies(s.kit, s.start.length)), at = Object.fromEntries(['input', 'engine', 'stator', ...membersOf(rig)].map(m => [m, 0])), own = rig.sets.map(() => 0), ring = self.held(rig.pump.node, ...rig.pump.at), pawl = self.held(rig.pawl.node, ...rig.pawl.at);
  let gear = 'N', now = speeds(rig, gear), from = now, mix = 1, last = 0, park = 0, turned = 0; const w = 360 / rig.pawl.teeth, miss = () => { const o = wrap(at.output + turned - rig.pawl.gap, w); return gear !== 'P' ? 0 : o > w / 2 ? w - o : -o; }; // in P: how far the next gap of the parking gear is from the pawl
  const rate = m => from[m] + (now[m] - from[m]) * mix, soft = t => t * t * (3 - 2 * t);
  function pose(a, dt = 0) {
    const d = a - last; last = a; if (dt) { mix = Math.min(1, mix + dt / .6); const to = gear === 'P' ? 1 : 0; park += Math.sign(to - park) * Math.min(Math.abs(to - park), dt / .5); } else if (!d) { mix = 1; park = gear === 'P' ? 1 : 0; }
    rig.sets.forEach((s, i) => { const [zs, zp] = s.teeth, c = rate(s.carrier); own[i] += (c - (rate(s.sun) - c) * zs / zp) * d; }); for (const m in at) at[m] += rate(m) * d; turned += miss() * (dt ? Math.min(1, dt * 7) : d ? 0 : 1); // the gear train turns on a little as one piece
    for (const t of self.turning) self.spin(t, at[t.with] + turned); self.spin(ring, (at.engine + turned) * rig.pump.ratio); self.spin(pawl, rig.pawl.deg * soft(park));
    rig.sets.forEach((s, i) => s.start.forEach((b, j) => { const p = (j * 360 / s.start.length - at[s.carrier] - turned) * RAD, q = (b - own[i] - turned) * RAD, x = [Math.cos(q), Math.sin(q)]; basis(kits[i][j], x, [-x[1], x[0]], [Math.cos(p) * s.R, Math.sin(p) * s.R, s.z]); }));
  }
  return { pose, runs: { on: l => !l.on || l.on.includes(gear) ? 1 : 0, rate: () => 1 }, busy: () => mix < 1 || Math.abs(park - (gear === 'P' ? 1 : 0)) > .001 || Math.abs(miss()) > .02, gear: () => gear, ratio: g => 1 / speeds(rig, g).output,
    shift(g) { from = Object.fromEntries(Object.keys(now).map(m => [m, rate(m)])); now = speeds(rig, g); gear = g; mix = 0; } };
}
