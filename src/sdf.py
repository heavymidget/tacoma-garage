"""Cast parts: solids that melt into each other. Distances in mm, evaluated on a grid only where the surface is."""
import math
import numpy as np
from geo import M, A, unit, rot, frame, weld
from skimage.measure import marching_cubes
import fast_simplification as fs
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

F32 = np.float32


class S:
    def __init__(s, f, lo, hi): s.f = f; s.lo = np.asarray(lo, float); s.hi = np.asarray(hi, float)
    def __call__(s, p): return s.f(p)
    def __or__(a, b): return U(0, a, b)
    def __sub__(a, b): return D(0, a, b)
    def t(s, x, y=0, z=0):
        d = A(x) if np.ndim(x) else A(x, y, z); dd = d.astype(F32); f = s.f; return S(lambda p: f(p - dd), s.lo + d, s.hi + d)
    def r(s, axis, deg, at=(0, 0, 0)):
        R = rot(axis, deg); a = A(at); f = s.f; Rf, af = R.astype(F32), a.astype(F32); c = np.array([[x, y, z] for x in (s.lo[0], s.hi[0]) for y in (s.lo[1], s.hi[1]) for z in (s.lo[2], s.hi[2])]); c = (c - a) @ R.T + a; return S(lambda p: f((p - af) @ Rf + af), c.min(0), c.max(0))
    def mir(s): f = s.f; return S(lambda p: f(p * np.array([-1, 1, 1], F32)), s.lo * [-1, 1, 1] - [s.hi[0] - s.lo[0], 0, 0], s.hi * [-1, 1, 1] + [s.hi[0] - s.lo[0], 0, 0])


def box(c, size, r=2, R=None):
    c, h = A(c).astype(F32), (A(size) / 2 - r).astype(F32); R_ = None if R is None else np.asarray(R, float)
    def f(p):
        q = p - c
        if R_ is not None: q = q @ R_.astype(F32)
        q = np.abs(q) - h; return np.sqrt(np.sum(np.maximum(q, 0) ** 2, -1)) + np.minimum(q.max(-1), 0) - r
    e = A(size) / 2 if R_ is None else np.abs(R_) @ (A(size) / 2); return S(f, c - e, c + e)


def cyl(p, q, r, rd=2):
    """cylinder from p to q with rounded rims"""
    p, q = A(p), A(q); L = np.linalg.norm(q - p); w = ((q - p) / L).astype(F32); m = ((p + q) / 2).astype(F32)
    def f(x):
        d = x - m; h = d @ w; k = np.sqrt(np.maximum(np.sum(d * d, -1) - h * h, 0)); a = k - (r - rd); b = np.abs(h) - (L / 2 - rd); return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - rd
    return S(f, np.minimum(p, q) - r, np.maximum(p, q) + r)


def cone(p, q, r0, r1, rd=0):
    p, q = A(p), A(q); L = np.linalg.norm(q - p); w = ((q - p) / L).astype(F32); pp = p.astype(F32); s = (r1 - r0) / L; c = 1 / math.sqrt(1 + s * s)
    def f(x):
        d = x - pp; h = d @ w; k = np.sqrt(np.maximum(np.sum(d * d, -1) - h * h, 0)); a = (k - (r0 + s * h)) * c + rd; b = np.abs(h - L / 2) - L / 2 + rd; return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - rd
    m = max(r0, r1); return S(f, np.minimum(p, q) - m, np.maximum(p, q) + m)


def caps(p, q, r0, r1=None):
    p, q = A(p), A(q); r1 = r0 if r1 is None else r1; d = (q - p).astype(F32); L2 = float(np.dot(q - p, q - p)) or 1e-9; pp = p.astype(F32)
    def f(x): v = x - pp; t = np.clip(v @ d / L2, 0, 1); return np.sqrt(np.sum((v - t[..., None] * d) ** 2, -1)) - (r0 + (r1 - r0) * t)
    m = max(r0, r1); return S(f, np.minimum(p, q) - m, np.maximum(p, q) + m)


def ball(c, r, k=(1, 1, 1)):
    c = A(c); cc = c.astype(F32); kk = A(k); kf = kk.astype(F32); return S(lambda x: (np.sqrt(np.sum(((x - cc) / kf) ** 2, -1)) - r) * float(kk.min()), c - r * kk, c + r * kk)


def torus(c, R, r, axis=(0, 1, 0)):
    c = A(c); w = unit(A(axis)).astype(F32); cc = c.astype(F32)
    def f(x): d = x - cc; h = d @ w; k = np.sqrt(np.maximum(np.sum(d * d, -1) - h * h, 0)) - R; return np.sqrt(k * k + h * h) - r
    return S(f, c - R - r, c + R + r)


def prism(pts, h0, h1, Rm=None, at=(0, 0, 0), r=0):
    """outline (x, y) from h0 to h1 along the third axis of Rm (columns), moved to `at`"""
    P = np.asarray(pts, float); P = P if np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) > 0 else P[::-1]; Rm = np.eye(3) if Rm is None else np.asarray(Rm, float); at = A(at); Rf, af = Rm.astype(F32), at.astype(F32); a = P.astype(F32); b = np.roll(P, -1, 0).astype(F32)
    def f(x):
        q = (x - af) @ Rf; X, Y, Z = q[..., 0], q[..., 1], q[..., 2]; d = np.full(X.shape, 1e18, F32); ins = np.zeros(X.shape, bool)
        for i in range(len(a)):
            ax, ay, bx, by = a[i, 0], a[i, 1], b[i, 0], b[i, 1]; ex, ey = bx - ax, by - ay; wx, wy = X - ax, Y - ay; t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey * t) ** 2)
            c = (ay > Y) != (by > Y)
            if c.any(): ins ^= c & (X < (bx - ax) * (Y - ay) / (by - ay + 1e-12) + ax)
        d = np.sqrt(d); d = np.where(ins, -d, d) + r; e = np.abs(Z - (h0 + h1) / 2) - (h1 - h0) / 2 + r; return np.sqrt(np.maximum(d, 0) ** 2 + np.maximum(e, 0) ** 2) + np.minimum(np.maximum(d, e), 0) - r
    c = np.array([[x, y, z] for x, y in P for z in (h0, h1)]) @ Rm.T + at; return S(f, c.min(0), c.max(0))


def slab(p, q, r0, r1, z0, z1, rd=4, k=1.):
    """upright plate round two circles in x, y: middles p and q, radii r0 and r1, from z0 to z1"""
    p, q = A(p)[:2], A(q)[:2]; d = (q - p).astype(F32); L2 = float(np.dot(q - p, q - p)); pp = p.astype(F32); zm, h = (z0 + z1) / 2, abs(z1 - z0) / 2
    def f(x):
        v = x[..., :2] - pp; t = np.clip(v @ d / L2, 0, 1); a = np.sqrt(np.sum((v - t[..., None] * d) ** 2, -1)) - (r0 + (r1 - r0) * t) + rd; b = np.abs(x[..., 2] - zm) - h + rd; return np.sqrt(np.maximum(a, 0) ** 2 + np.maximum(b, 0) ** 2) + np.minimum(np.maximum(a, b), 0) - rd
    m = max(r0, r1); lo, hi = np.minimum(p, q) - m, np.maximum(p, q) + m; return S(f, [*lo, zm - h], [*hi, zm + h])


SIDE = np.array([[0, 0, 1.], [0, 1, 0], [1, 0, 0]])  # outline (z, y), thickness along x
FLAT = np.array([[1., 0, 0], [0, 0, 1], [0, 1, 0]])  # outline (x, z), thickness along y


def path(pts, r):
    """round bar along points; r one or one per point"""
    P = [A(p) for p in pts]; rr = [r] * len(P) if np.isscalar(r) else r; return U(0, *[caps(P[i], P[i+1], rr[i], rr[i+1]) for i in range(len(P) - 1)])


def _smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25


def U(k, *s):
    """union, melted together over k mm"""
    lo, hi = np.min([a.lo for a in s], 0), np.max([a.hi for a in s], 0)
    def f(p):
        d = np.full(p.shape[:-1], 1e6, F32)
        for a in s:
            # a part far from these points can't change them
            m = np.all((p >= (a.lo - k - 6).astype(F32)) & (p <= (a.hi + k + 6).astype(F32)), -1)
            if m.all(): d = _smin(d, a.f(p), k)
            else:
                far = ~m; g = np.empty_like(d)
                if m.any(): g[m] = a.f(p[m])
                q = p[far]; g[far] = np.sqrt(np.sum(np.maximum(np.maximum(a.lo.astype(F32) - q, q - a.hi.astype(F32)), 0) ** 2, -1)); d = _smin(d, g, k)
        return d
    return S(f, lo - k * .1, hi + k * .1)


def D(k, a, *cut):
    """a without the cuts, with edges softened over k mm"""
    def f(p):
        d = a.f(p)
        for c in cut:
            m = np.all((p >= (c.lo - k - 6).astype(F32)) & (p <= (c.hi + k + 6).astype(F32)), -1)
            if m.any(): d = d.copy(); d[m] = -_smin(-d[m], c.f(p[m]), k)
        return d
    return S(f, a.lo, a.hi)


def I(k, a, b): return S(lambda p: -_smin(-a.f(p), -b.f(p), k), np.maximum(a.lo, b.lo), np.minimum(a.hi, b.hi))


def shell(a, t): return S(lambda p: np.abs(a.f(p) + t / 2) - t / 2, a.lo, a.hi)


def skin(s, res=4, tris=None, mat='cast_alu', crease=42, snap=2, agg=4, crumbs=0):
    """surface of the solid as triangles. agg: how hard to press for the number of triangles, 4 is careful. crumbs: loose bits and bubbles smaller than this many mm3 are left out"""
    lo, hi = s.lo - res * 2.5, s.hi + res * 2.5; n = np.ceil((hi - lo) / res).astype(int) + 1; B = 8; nb = np.ceil(n / B).astype(int); n = nb * B
    g = np.full(tuple(n + 1), 1e3, F32); ctr = np.stack(np.meshgrid(*[lo[k] + (np.arange(nb[k]) + .5) * B * res for k in range(3)], indexing='ij'), -1).astype(F32); d = s(ctr.reshape(-1, 3)).reshape(ctr.shape[:-1])
    act = np.argwhere(np.abs(d) < B * res * .8660254 * 1.25 + res * 2); off = np.stack(np.meshgrid(*[np.arange(B + 1)] * 3, indexing='ij'), -1).reshape(-1, 3)
    g[...] = np.repeat(np.repeat(np.repeat(np.sign(d).astype(F32) * 1e3, B, 0), B, 1), B, 2)[tuple(np.meshgrid(*[np.minimum(np.arange(n[k] + 1), n[k] - 1) for k in range(3)], indexing='ij'))]
    for i in range(0, len(act), 400):
        a = act[i:i+400]; idx = (a[:, None, :] * B + off[None]).reshape(-1, 3); p = (lo + idx * res).astype(F32); g[idx[:, 0], idx[:, 1], idx[:, 2]] = s(p)
    v, f, _, _ = marching_cubes(g, 0, spacing=(res,) * 3); v = v + lo; f = f[:, ::-1]
    if crumbs:
        k = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(len(v),) * 2), directed=False)[1][f[:, 0]]; big = np.abs(np.bincount(k, np.einsum('ij,ij->i', v[f[:, 0]] - v.mean(0), np.cross(v[f[:, 1]] - v.mean(0), v[f[:, 2]] - v.mean(0))) / 6)) > crumbs; f = f[big[k]]
    if tris and len(f) > tris:
        v, f = weld(v, f, 1e-4); v, f = fs.simplify(v.astype(F32), f.astype(np.int32), target_count=int(tris), agg=agg); v = v.astype(float); f = f.astype(np.int64)
    e = .5
    for _ in range(snap):
        q = v.astype(F32); d0 = s(q); gr = np.stack([s(q + np.array([e * (k == j) for j in range(3)], F32)) - s(q - np.array([e * (k == j) for j in range(3)], F32)) for k in range(3)], -1) / (2 * e); l = np.maximum(np.sum(gr * gr, -1), .2); st = np.clip(d0 / l, -res * .6, res * .6); v = v - gr * st[:, None]
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    m = M(v, f, mat, crease)
    # outward faces: the volume has to be positive
    if np.sum(np.einsum('ij,ij->i', a, np.cross(b, c))) < 0: m.f = m.f[:, ::-1].copy()
    return m
