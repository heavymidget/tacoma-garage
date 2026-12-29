"""Quick pictures of the model while it is being made: rays with embree, no graphics card"""
import numpy as np, cv2, time
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
from geo import corners, unit, A
from mats import MATS, rgba

F32 = np.float32


class Shot:
    def __init__(s, parts, hide=(), only=None):
        V, N, F, C, G, nm = [], [], [], [], [], []; o = 0; s.names = []; s.sc = rs.EmbreeScene()
        for n, ms in parts.items():
            if n in hide or (only and n not in only): continue
            for m in ms:
                if not len(m.f): continue
                v, nn, f = corners(m); V.append(v); N.append(nn); F.append(f + o); o += len(v); c = rgba(m.mat); q = MATS[m.mat]; C.append(np.tile([*c, q[1], q[2]], (len(f), 1))); nm.append(np.full(len(f), len(s.names)))
            s.names.append(n)
        s.V, s.N, s.F, s.C, s.id = np.concatenate(V).astype(F32), np.concatenate(N).astype(F32), np.concatenate(F).astype(np.int32), np.concatenate(C).astype(F32), np.concatenate(nm); s.mesh = TriangleMesh(s.sc, s.V, s.F)

    def cast(s, o, d): r = s.sc.run(o.astype(F32), d.astype(F32), query='INTERSECT', output=1); return r['primID'], r['u'], r['v'], r['tfar']

    def dark(s, o, d, far): return s.sc.run(o.astype(F32), d.astype(F32), dists=np.full(len(o), far, F32), query='OCCLUDED') >= 0 if False else s.sc.run(o.astype(F32), d.astype(F32), dists=np.full(len(o), far, F32), query='OCCLUDED') == 0

    def pic(s, eye, at, out=None, size=(1200, 760), fov=32, ao=10, ground=None, under=False, bg=(.62, .64, .66), ss=1, up=(0, 1, 0), turn=0):
        W, H = size[0] * ss, size[1] * ss; eye, at = A(eye), A(at); w = unit(at - eye); u = unit(np.cross(w, A(up))); v = np.cross(u, w); k = np.tan(np.radians(fov / 2)); x, y = np.meshgrid((np.arange(W) + .5) / W * 2 - 1, 1 - (np.arange(H) + .5) / H * 2); d = unit(w + (x * k * W / H)[..., None] * u + (y * k)[..., None] * v).reshape(-1, 3); o = np.broadcast_to(eye, d.shape)
        col = np.zeros((W * H, 3)); alpha = np.ones(W * H); left = np.arange(W * H); oo, dd = o.copy(), d
        for layer in range(4):
            p, a, b, t = s.cast(oo[left], dd[left]); hit = p != -1
            miss = left[~hit]; g = np.array(bg) * (1 - .25 * np.clip(-dd[miss, 1:2], -1, 1)); col[miss] += alpha[miss, None] * g; left = left[hit]; p, a, b, t = p[hit], a[hit], b[hit], t[hit]
            if not len(left): break
            P = oo[left] + dd[left] * t[:, None]; f = s.F[p]; n = unit(s.N[f[:, 0]] * (1 - a - b)[:, None] + s.N[f[:, 1]] * a[:, None] + s.N[f[:, 2]] * b[:, None]); e1, e2 = s.V[f[:, 1]] - s.V[f[:, 0]], s.V[f[:, 2]] - s.V[f[:, 0]]; gn = unit(np.cross(e1, e2)); back = np.sum(gn * dd[left], 1) > 0; n[back] *= -1; gn[back] *= -1
            c = s.C[p]; sun = unit(A(-.35, 1, .45) if not under else -w * .6 + A(-.3, -.5, .3)); base = P + gn * .5; sh = np.ones(len(P)); L = np.maximum(0, n @ sun); q = L > 0; sh[q] = 1 - s.dark(base[q], np.broadcast_to(sun, (q.sum(), 3)), 9000)
            occ = np.zeros(len(P)); rng = np.random.default_rng(1)
            if ao:
                for i in range(ao): r = rng.normal(size=(len(P), 3)); r = unit(unit(r) + n * 1.02); occ += s.dark(base, r, 260)
                occ = 1 - occ / ao * .9
            else: occ[:] = 1
            sky = .5 + .5 * n[:, 1] if not under else .75 - .2 * n[:, 1]; dif = (sky * .75 * occ + L * sh * 1.5)[:, None] * c[:, :3] * (1 - c[:, 4:5] * .7); h = unit(sun - dd[left]); rough = c[:, 5]; e = 2 / np.maximum(.02, rough ** 4) ; sp = (np.maximum(0, np.sum(n * h, 1)) ** np.minimum(e, 400)) * (1 - rough) * 1.2 * sh * L; rf = dd[left] - 2 * np.sum(dd[left] * n, 1)[:, None] * n; env = (.35 + .65 * np.clip(rf[:, 1] * 1.4 + .3, 0, 1)) * occ; fr = .04 + .96 * (1 - np.maximum(0, -np.sum(dd[left] * n, 1))) ** 5 * (1 - rough)
            spec = (env * (1 - rough * .6))[:, None] * (c[:, 4:5] * c[:, :3] * .95 + (1 - c[:, 4:5]) * fr[:, None]) + sp[:, None] * (c[:, 4:5] * c[:, :3] + (1 - c[:, 4:5]) * .25)
            if layer == 0 and ss == 1 and getattr(s, 'want_id', False): s.ids = np.full(W * H, -1); s.ids[left] = s.id[p]
            A_ = c[:, 3]; col[left] += (alpha[left] * A_)[:, None] * (dif + spec) + (alpha[left] * (1 - A_))[:, None] * spec * .3; alpha[left] *= 1 - A_; go = alpha[left] > .02; left = left[go]; oo[left] = (P + dd[left] * .6)[go] if False else P[go] + dd[left] * .6
            if not len(left): break
        im = np.clip(col, 0, 4).reshape(H, W, 3); im = im * 1.05; im = im / (1 + .18 * im); im = np.where(im <= .0031308, im * 12.92, 1.055 * np.maximum(im, 1e-6) ** (1 / 2.4) - .055); im = (np.clip(im, 0, 1) * 255).astype(np.uint8)
        if ss > 1: im = cv2.resize(im, size, interpolation=cv2.INTER_AREA)
        if out: cv2.imwrite(out, im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
        return im


def sheet(ims, out, cols=2):
    h, w = ims[0].shape[:2]; rows = -(-len(ims) // cols); s = np.zeros((rows * h, cols * w, 3), np.uint8)
    for i, m in enumerate(ims): s[i // cols * h:i // cols * h + h, i % cols * w:i % cols * w + w] = m
    cv2.imwrite(out, s[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 86])
