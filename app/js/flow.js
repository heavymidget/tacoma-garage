// What runs through a machine, drawn as small darts on lines: air, fuel, oil, fluid, or the drive itself.
// Each line is worked out once as points at even distances. The rig says which lines are on and how fast they run
import { THREE } from './scene.js';

const STEP = .04, FAST = 4.5; // units a second at most: faster, the eye sees the darts run backward
const dart = new THREE.LatheGeometry([[0, -.62], [.46, -.5], [.5, -.3], [.3, .25], [0, .8]].map(p => new THREE.Vector2(...p)), 9);

function table(p, loop) {
  const q = loop ? [...p, p[0]] : p, d = [0]; for (let i = 1; i < q.length; i++) d.push(d[i - 1] + Math.hypot(...q[i].map((v, k) => v - q[i - 1][k])));
  const L = d.at(-1), N = Math.max(2, Math.ceil(L / STEP)), at = new Float32Array((N + 1) * 3);
  for (let i = 0, j = 1; i <= N; i++) { const s = i / N * L; while (j < d.length - 1 && d[j] < s) j++; const t = (s - d[j - 1]) / (d[j] - d[j - 1] || 1); for (let k = 0; k < 3; k++) at[i * 3 + k] = (q[j - 1][k] ?? 0) + ((q[j][k] ?? 0) - (q[j - 1][k] ?? 0)) * t; }
  return { L, N, at };
}

// spec: { hue, size, gap, pace, top: over everything instead of shining through faintly, lines: [{ p: points, loop, flat: points (distance from the shaft, along it) in the plane of the cut, hue, size }] }
// rig: { on(line): 0 to 1, rate(line): turns of it for one turn of the main shaft, below 0 it runs the other way, step(line, dt): how far it has run, if that doesn't depend on the shaft }
export function stream(spec, rig) {
  const lines = spec.lines.flatMap(l => { const t = table(l.p, l.loop); return (l.flat ? [1, -1] : [0]).map(side => ({ ...t, l, side, n: Math.max(1, Math.round(t.L / spec.gap)), run: 0, was: -1 })); }), total = lines.reduce((a, l) => a + l.n, 0);
  const paint = more => new THREE.MeshBasicMaterial({ toneMapped: false, ...more }), near = new THREE.InstancedMesh(dart, paint(), total), far = new THREE.InstancedMesh(dart, paint({ transparent: true, opacity: spec.top ? .92 : .3, depthTest: false, depthWrite: false }), total), hue = new THREE.Color();
  let i = 0; for (const l of lines) { hue.setHex(l.l.hue ?? spec.hue); for (let k = 0; k < l.n; k++) near.setColorAt(i++, hue); }
  far.instanceMatrix = near.instanceMatrix; far.instanceColor = near.instanceColor; far.renderOrder = 7; // what lies behind metal shines through faintly
  const group = new THREE.Group(); group.add(near, far); for (const m of [near, far]) { m.frustumCulled = false; m.raycast = () => {}; }
  const e = near.instanceMatrix.array;
  // turned: by how much the main shaft has turned, in degrees. across: the direction away from the shaft that lies in the plane of the cut
  function move(turned, dt, across) {
    let i = 0;
    for (const l of lines) {
      const on = rig.on(l.l), rate = on ? rig.rate(l.l) : 0, d = rig.step?.(l.l, dt) ?? rate * spec.pace * turned / 360, most = FAST * dt; l.run += dt ? Math.max(-most, Math.min(most, d)) : d;
      if (!on && !l.was) { i += l.n; continue; } l.was = on; const back = rate < 0 ? -1 : 1, gap = l.L / l.n, size = (l.l.size ?? 1) * spec.size * on;
      for (let k = 0; k < l.n; k++, i++) {
        const s = (((k * gap + l.run) % l.L) + l.L) % l.L, f = s / l.L * l.N, j = Math.min(l.N - 1, Math.floor(f)), t = f - j, a = l.at, o = j * 3, end = l.l.loop ? 1 : Math.min(1, s / .14, (l.L - s) / .14), r = size * end * 2;
        let x = a[o] + (a[o + 3] - a[o]) * t, y = a[o + 1] + (a[o + 4] - a[o + 1]) * t, z = a[o + 2] + (a[o + 5] - a[o + 2]) * t, u = a[o + 3] - a[o], v = a[o + 4] - a[o + 1], w = a[o + 5] - a[o + 2];
        if (l.side) { z = y; w = v; v = u * l.side * across.y; u = u * l.side * across.x; y = x * l.side * across.y; x = x * l.side * across.x; }
        const h = back / (Math.hypot(u, v, w) || 1); u *= h; v *= h; w *= h; // along the line, then two directions across it
        let p, q, m; if (Math.abs(w) < .9) { const c = 1 / Math.hypot(u, v); p = v * c; q = -u * c; m = 0; } else { const c = 1 / Math.hypot(v, w); p = 0; q = w * c; m = -v * c; }
        const b = i * 16, L = r * 1.5; e[b] = p * r; e[b + 1] = q * r; e[b + 2] = m * r; e[b + 4] = u * L; e[b + 5] = v * L; e[b + 6] = w * L; e[b + 8] = (q * w - m * v) * r; e[b + 9] = (m * u - p * w) * r; e[b + 10] = (p * v - q * u) * r; e[b + 12] = x; e[b + 13] = y; e[b + 14] = z; e[b + 15] = 1;
      }
    }
    near.instanceMatrix.needsUpdate = true;
  }
  return { group, move, lines };
}
