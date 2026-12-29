"""Geometry library for the truck. Units: mm. Axes: x to the truck's left (driver), y up, z forward. 0,0,0 = middle of the front axle on the ground."""
import os, ctypes, math
import numpy as np
import mapbox_earcut as earcut
import shapely
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box as sbox
from shapely.ops import unary_union

_lib = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'geo_c/geo.so'))
_lib.crease.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_double, ctypes.c_void_p]

A = lambda *v: np.array(v if len(v) > 1 else v[0], dtype=float)
pi = math.pi


def unit(v):
    v = np.asarray(v, float); n = np.linalg.norm(v, axis=-1, keepdims=True); return v / np.where(n < 1e-12, 1, n)


def rot(axis, deg):
    """3x3 rotation about an axis"""
    a = unit(A(axis)); t = math.radians(deg); c, s = math.cos(t), math.sin(t); x, y, z = a; C = 1 - c
    return np.array([[c + x*x*C, x*y*C - z*s, x*z*C + y*s], [y*x*C + z*s, c + y*y*C, y*z*C - x*s], [z*x*C - y*s, z*y*C + x*s, c + z*z*C]])


def frame(d, up=(0, 1, 0)):
    """columns u, v, w with w along d and v as close to `up` as it gets"""
    w = unit(A(d)); up = A(up)
    if abs(np.dot(unit(up), w)) > .98: up = A(0, 0, 1) if abs(w[2]) < .9 else A(1, 0, 0)
    u = unit(np.cross(up, w)); v = np.cross(w, u); return np.stack([u, v, w], 1)


class M:
    """triangles with one material. crease: degrees over which an edge is sharp; n: normals per vertex, if they are known"""
    __slots__ = ('v', 'f', 'mat', 'crease', 'n')

    def __init__(s, v, f, mat='steel', crease=38, n=None):
        s.v = np.asarray(v, float).reshape(-1, 3); s.f = np.asarray(f, np.int64).reshape(-1, 3); s.mat = mat; s.crease = crease; s.n = None if n is None else np.asarray(n, float).reshape(-1, 3)

    def copy(s, **k):
        m = M(s.v.copy(), s.f.copy(), s.mat, s.crease, None if s.n is None else s.n.copy())
        for a in k: setattr(m, a, k[a])
        return m

    def of(s, mat, crease=None):
        m = s.copy(); m.mat = mat
        if crease is not None: m.crease = crease
        return m

    def t(s, x=0, y=0, z=0):
        d = A(x) if np.ndim(x) else A(x, y, z); return s.copy(v=s.v + d)

    def r(s, axis, deg, at=(0, 0, 0)):
        R, p = rot(axis, deg), A(at); return s.copy(v=(s.v - p) @ R.T + p, n=None if s.n is None else s.n @ R.T)

    def x(s, R, d=(0, 0, 0)):
        """turn by a 3x3 matrix with the new axes as columns, then move"""
        R = np.asarray(R, float); m = s.copy(v=s.v @ R.T + A(d), n=None if s.n is None else s.n @ R.T)
        if np.linalg.det(R) < 0: m.f = m.f[:, ::-1].copy()
        return m

    def scale(s, x, y=None, z=None):
        k = A(x, x if y is None else y, x if z is None else z); m = s.copy(v=s.v * k)
        if m.n is not None: m.n = unit(m.n / k)
        if np.prod(k) < 0: m.f = m.f[:, ::-1].copy()
        return m

    def mirror(s): return s.scale(-1, 1, 1)

    def flip(s): return s.copy(f=s.f[:, ::-1].copy(), n=None if s.n is None else -s.n)

    def __add__(s, o): return join([s, o], s.mat)

    @property
    def lo(s): return s.v.min(0)

    @property
    def hi(s): return s.v.max(0)

    @property
    def mid(s): return (s.lo + s.hi) / 2


def join(ms, mat=None, crease=None):
    ms = [m for m in ms if len(m.f)]; v, f, k = [], [], 0
    for m in ms: v.append(m.v); f.append(m.f + k); k += len(m.v)
    n = None
    if all(m.n is not None for m in ms): n = np.concatenate([m.n for m in ms])
    return M(np.concatenate(v), np.concatenate(f), mat or ms[0].mat, crease or ms[0].crease, n)


def weld(v, f, eps=1e-3):
    q = np.round(np.asarray(v) / eps).astype(np.int64); _, i, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); f = inv[np.asarray(f)]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); return np.asarray(v)[i], f[ok]


def corners(m):
    """vertices, normals and faces ready for the graphics card"""
    if m.n is not None: v, n, f = m.v, m.n, m.f
    else:
        v, f = weld(m.v, m.f); N = np.zeros((len(f), 3, 3)); F = np.ascontiguousarray(f, np.int32); Vv = np.ascontiguousarray(v, np.float64)
        _lib.crease(len(v), len(f), Vv.ctypes.data, F.ctypes.data, math.cos(math.radians(m.crease)), N.ctypes.data)
        v, n, f = v[f].reshape(-1, 3), N.reshape(-1, 3), np.arange(len(f) * 3).reshape(-1, 3)
    key = np.concatenate([np.round(v * 50), np.round(n * 60)], 1).astype(np.int64); _, i, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); f = inv.reshape(-1)[f]
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); return v[i], n[i], f[ok]


def split_long(m, L):
    """halve every edge longer than L until there is none, so shading has points to sit on"""
    v, f, n = m.v, m.f, m.n
    if n is None: v, f = weld(v, f)
    for _ in range(12):
        e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(-1)
        long = np.linalg.norm(v[u[:, 0]] - v[u[:, 1]], axis=1) > L
        if not long.any(): break
        # only edges that are the longest of a face, or face by face long ones; marking by edge keeps both sides alike
        idx = np.full(len(u), -1); idx[long] = np.arange(long.sum()) + len(v); v = np.concatenate([v, (v[u[long, 0]] + v[u[long, 1]]) / 2])
        if n is not None: n = np.concatenate([n, unit(n[u[long, 0]] + n[u[long, 1]])])
        k = len(f); mid = np.stack([idx[inv[:k]], idx[inv[k:2*k]], idx[inv[2*k:]]], 1); c = (mid >= 0).sum(1); out = [f[c == 0]]
        a = f[c == 3]; b = mid[c == 3]
        if len(a): out += [np.stack([a[:, 0], b[:, 0], b[:, 2]], 1), np.stack([b[:, 0], a[:, 1], b[:, 1]], 1), np.stack([b[:, 2], b[:, 1], a[:, 2]], 1), b]
        for j in range(3):
            q = (c == 1) & (mid[:, j] >= 0); a, b = f[q], mid[q]
            if len(a): p0, p1, p2, x = a[:, j], a[:, (j+1) % 3], a[:, (j+2) % 3], b[:, j]; out += [np.stack([p0, x, p2], 1), np.stack([x, p1, p2], 1)]
            q = (c == 2) & (mid[:, j] < 0); a, b = f[q], mid[q]
            if len(a): p0, p1, p2 = a[:, j], a[:, (j+1) % 3], a[:, (j+2) % 3]; x, y = b[:, (j+1) % 3], b[:, (j+2) % 3]; out += [np.stack([p0, p1, x], 1), np.stack([p0, x, y], 1), np.stack([y, x, p2], 1)]
        f = np.concatenate(out)
    return M(v, f, m.mat, m.crease, n)


# ---------------------------------------------------------------- solids
def grid_faces(nu, nv, wrap_u=False, wrap_v=False, off=0):
    U, W = nu if wrap_u else nu - 1, nv if wrap_v else nv - 1; i, j = np.meshgrid(np.arange(U), np.arange(W), indexing='ij'); i, j = i.ravel(), j.ravel(); a = i * nv + j; b = ((i + 1) % nu) * nv + j; c = ((i + 1) % nu) * nv + (j + 1) % nv; d = i * nv + (j + 1) % nv
    return np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]) + off


def rbox(c, s, r=3, n=2, mat='steel', R=None, crease=50):
    """box with rounded edges: middle, size, radius"""
    c, h = A(c), A(s) / 2; r = min(r, h.min() * .999)
    if r <= .05 or n == 0: n = 0; t = np.array([-1., 1.]);
    a = np.linspace(-pi / 4, 0, n + 1) if n else np.array([0.]); par = np.concatenate([np.stack([-np.ones(n + 1), np.tan(a)], 1), np.stack([np.ones(n + 1), np.tan(a[::-1] * -1)], 1)]) # which corner, and how far round it
    k = len(par); V, F, o = [], [], 0
    for ax in range(3):
        u, w = (ax + 1) % 3, (ax + 2) % 3
        for sg in (-1, 1):
            i, j = np.meshgrid(np.arange(k), np.arange(k), indexing='ij'); i, j = i.ravel(), j.ravel(); d = np.zeros((k * k, 3)); d[:, ax] = sg; d[:, u] = par[i, 1]; d[:, w] = par[j, 1]; d = unit(d)
            p = np.zeros((k * k, 3)); p[:, ax] = sg * (h[ax] - r); p[:, u] = par[i, 0] * (h[u] - r); p[:, w] = par[j, 0] * (h[w] - r); V.append(p + d * r); g = grid_faces(k, k, off=o); F.append(g if sg > 0 else g[:, ::-1]); o += k * k
    m = M(np.concatenate(V), np.concatenate(F), mat, crease); m.v, m.f = weld(m.v, m.f)
    return m.x(R if R is not None else np.eye(3), c)


def bar(p, q, w, h, r=3, mat='steel', up=(0, 1, 0), n=1, over=0):
    """square bar from p to q, w wide and h high"""
    p, q = A(p), A(q); d = q - p; L = np.linalg.norm(d) + 2 * over; return rbox((0, 0, 0), (w, h, L), r, n, mat).x(frame(d, up), (p + q) / 2)


def lathe(prof, at=(0, 0, 0), axis=(0, 0, 1), n=32, mat='steel', crease=35, up=(0, 1, 0), arc=360):
    """profile of (radius, height along the axis) turned round the axis"""
    p = np.asarray(prof, float); full = arc >= 360; k = n if full else n + 1; t = np.arange(k) * math.radians(arc) / n; r, h = p[:, 0], p[:, 1]
    v = np.stack([np.outer(np.cos(t), r), np.outer(np.sin(t), r), np.broadcast_to(h, (k, len(p)))], -1).reshape(-1, 3); f = grid_faces(k, len(p), wrap_u=full)
    v, f = weld(v, f); m = M(v, f, mat, crease).x(frame(axis, up), at)
    return m


def disc_profile(r, h0, h1, b=1, bore=0):
    """profile of a cylinder with rounded rims, from h0 to h1"""
    b = min(b, r * .49, (h1 - h0) * .49); q = [(bore, h0), (r - b, h0), (r - b * .3, h0 + b * .3), (r, h0 + b), (r, h1 - b), (r - b * .3, h1 - b * .3), (r - b, h1), (bore, h1)]
    return q + [(bore, h0)] if bore else q


def cyl(p, q, r, b=1, n=24, mat='steel', bore=0, crease=35):
    p, q = A(p), A(q); L = np.linalg.norm(q - p); return lathe(disc_profile(r, 0, L, b, bore), p, q - p, n, mat, crease)


def cone(p, q, r0, r1, n=24, mat='steel', caps=True, crease=35):
    p, q = A(p), A(q); L = np.linalg.norm(q - p); pr = [(r0, 0), (r1, L)]
    if caps: pr = [(0, 0)] + pr + [(0, L)]
    return lathe(pr, p, q - p, n, mat, crease)


def ball(c, r, n=16, mat='steel', squash=1):
    t = np.linspace(-pi / 2, pi / 2, n // 2 + 1); return lathe(np.stack([np.cos(t) * r, np.sin(t) * r * squash], 1), c, (0, 1, 0), n, mat, 80)


def ring(c, R, r, axis=(0, 1, 0), n=32, k=8, mat='steel'):
    t = np.arange(k + 1) * 2 * pi / k; return lathe(np.stack([R + r * np.cos(t), r * np.sin(t)], 1), c, axis, n, mat, 80)


# ---------------------------------------------------------------- paths
def bend(pts, r=20, step=12):
    """a line through pts with its corners rounded; r one radius or one per corner"""
    P = [A(p) for p in pts]; out = [P[0]]; rs = [r] * len(P) if np.isscalar(r) else [0, *r, 0]
    for i in range(1, len(P) - 1):
        a, b, c = P[i-1], P[i], P[i+1]; u, w = unit(a - b), unit(c - b); cosv = np.clip(np.dot(u, w), -1, 1); th = math.acos(cosv)
        if th > pi - .02 or rs[i] <= 0: out.append(b); continue
        d = min(rs[i] / math.tan(th / 2), np.linalg.norm(a - b) * .49, np.linalg.norm(c - b) * .49); rr = d * math.tan(th / 2); ctr = b + unit(u + w) * rr / math.sin(th / 2); s, e = b + u * d - ctr, b + w * d - ctr; ang = pi - th; k = max(3, int(math.degrees(ang) / step) + 1)
        for j in range(k + 1): t = j / k; q = (math.sin((1 - t) * ang) * s + math.sin(t * ang) * e) / math.sin(ang); out.append(ctr + q)
    out.append(P[-1]); return np.array(out)


def spline(pts, per=8, closed=False, a=.5):
    """smooth line through pts (centripetal Catmull-Rom)"""
    P = np.array([A(p) for p in pts]); n = len(P)
    if n < 3 and not closed: return P
    if closed: P = np.concatenate([P[-1:], P, P[:2]])
    else: P = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i-1:i+3]; t0 = 0; t1 = t0 + max(1e-6, np.linalg.norm(p1 - p0)) ** a; t2 = t1 + max(1e-6, np.linalg.norm(p2 - p1)) ** a; t3 = t2 + max(1e-6, np.linalg.norm(p3 - p2)) ** a
        for t in np.linspace(t1, t2, per, endpoint=False):
            A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1; A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2; A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3; out.append((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2)
    if not closed: out.append(P[-2])
    return np.array(out)


def arclen(p): return np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])


def resample(p, step=None, n=None):
    s = arclen(p); n = n or max(2, int(math.ceil(s[-1] / step)) + 1); t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, p[:, k]) for k in range(3)], 1)


def frames(P, up=(0, 1, 0), closed=False):
    """a turned axis system along a line, without twist"""
    n = len(P); T = np.zeros_like(P)
    if closed: T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0))
    else: T[1:-1] = unit(P[2:] - P[:-2]); T[0] = unit(P[1] - P[0]); T[-1] = unit(P[-1] - P[-2])
    F = [frame(T[0], up)]
    for i in range(1, n):
        a, b = T[i-1], T[i]; ax = np.cross(a, b); s = np.linalg.norm(ax); R = rot(ax / s, math.degrees(math.atan2(s, np.dot(a, b)))) if s > 1e-9 else np.eye(3); f = R @ F[-1]; f[:, 2] = b; F.append(f)
    return np.array(F)


def sweep(P, prof, mat='steel', up=(0, 1, 0), closed=False, caps=True, crease=40, scale=None, fixed=False):
    """a closed outline (x, y) moved along the line P. fixed: keep `up` upright all along. scale: size factor per point"""
    P = np.asarray(P, float); q = np.asarray(prof, float); n, k = len(P), len(q)
    if fixed:
        T = np.zeros_like(P); T[1:-1] = unit(P[2:] - P[:-2]); T[0] = unit(P[1] - P[0]); T[-1] = unit(P[-1] - P[-2])
        if closed: T = unit(np.roll(P, -1, 0) - np.roll(P, 1, 0))
        F = np.array([frame(t, up) for t in T])
    else: F = frames(P, up, closed)
    sc = np.ones(n) if scale is None else np.asarray(scale, float); sc = np.broadcast_to(sc.reshape(n, -1), (n, 2)) if sc.ndim == 1 or sc.shape[-1] != 2 else sc
    v = P[:, None, :] + (q[None, :, 0] * sc[:, :1])[..., None] * F[:, None, :, 0] + (q[None, :, 1] * sc[:, 1:])[..., None] * F[:, None, :, 1]; f = grid_faces(n, k, wrap_u=closed, wrap_v=True); V = v.reshape(-1, 3)
    area = .5 * np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1])
    if area > 0: f = f[:, ::-1]
    if caps and not closed:
        c = tri2d([q]);
        if area < 0: c = c[:, ::-1]
        cc = tri_ccw(q, c); f = np.concatenate([f, cc[:, ::-1], cc + (n - 1) * k])
    return M(V, f[:, ::-1] if False else f, mat, crease)


def tri_ccw(q, f):
    a, b, c = q[f[:, 0]], q[f[:, 1]], q[f[:, 2]]; s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); f = f.copy(); f[s < 0] = f[s < 0][:, ::-1]; return f


def circle(r, n=12, ry=None, start=0):
    t = np.arange(n) * 2 * pi / n + start; return np.stack([np.cos(t) * r, np.sin(t) * (ry or r)], 1)


def tube(P, r, n=12, mat='rubber', caps=True, crease=60, wall=0, scale=None):
    """round hose or pipe along P; r one radius or one per point"""
    P = np.asarray(P, float); rr = np.asarray(r, float)
    if rr.ndim: m = sweep(P, circle(1, n), mat, caps=caps, crease=crease, scale=rr)
    else: m = sweep(P, circle(r, n), mat, caps=caps, crease=crease)
    return m


def rrect(w, h, r=3, n=3):
    """outline of a rectangle with round corners"""
    r = min(r, w / 2 - 1e-3, h / 2 - 1e-3); out = []
    for cx, cy, a in ((w/2 - r, h/2 - r, 0), (-w/2 + r, h/2 - r, 90), (-w/2 + r, -h/2 + r, 180), (w/2 - r, -h/2 + r, 270)):
        for i in range(n + 1): t = math.radians(a + 90 * i / n); out.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return np.array(out)


# ---------------------------------------------------------------- flat outlines
def poly(p, holes=()): return shapely.make_valid(Polygon(p, holes)) if not isinstance(p, (Polygon, MultiPolygon)) else p


def tri2d(rings):
    """triangles of an outline with holes, as indices into all points of the rings in order"""
    v = np.concatenate([np.asarray(r, float) for r in rings]); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return tri_ccw(v, earcut.triangulate_float64(v, e).reshape(-1, 3).astype(np.int64))


def rings_of(p):
    """rings of a shapely polygon, outside counterclockwise, holes clockwise, without the repeated last point"""
    p = shapely.geometry.polygon.orient(p, 1); return [np.array(r.coords)[:-1] for r in (p.exterior, *p.interiors)]


def inset(ring, d):
    """moves an outline to its left by d (inwards for the outside, away from the hole for holes)"""
    a, b, c = np.roll(ring, 1, 0), ring, np.roll(ring, -1, 0); u, w = b - a, c - b; u /= np.maximum(1e-9, np.linalg.norm(u, axis=1))[:, None]; w /= np.maximum(1e-9, np.linalg.norm(w, axis=1))[:, None]
    n1, n2 = np.stack([-u[:, 1], u[:, 0]], 1), np.stack([-w[:, 1], w[:, 0]], 1); m = n1 + n2; q = np.maximum(.35, np.sum(m * n1, 1)); return ring + m / q[:, None] * d


def clean(p, tol=.05):
    p = p.simplify(tol) if tol else p; return p


def plate(p, h0, h1, b=1, mat='steel', R=None, at=(0, 0, 0), crease=32, nb=1, tol=.05):
    """a flat outline (shapely polygon or points) with thickness from h0 to h1 and beveled edges. Lies in x, y with the thickness along z before R and `at`"""
    P = poly(p); geoms = list(P.geoms) if hasattr(P, 'geoms') else [P]; ms = []
    for g in geoms:
        if g.geom_type != 'Polygon' or g.area < .5: continue
        rs = rings_of(clean(g, tol)); b_ = min(b, (h1 - h0) * .49); lev = []
        if b_ > .02:
            for i in range(nb + 1): t = i / nb * pi / 2; lev.append((b_ * (1 - math.sin(t)), h0 + b_ * (1 - math.cos(t))))
            for i in range(nb + 1): t = i / nb * pi / 2; lev.append((b_ * (1 - math.cos(t)), h1 - b_ * (1 - math.sin(t))))
        else: lev = [(0, h0), (0, h1)]
        V, F, o = [], [], 0; n = sum(len(r) for r in rs)
        for d, h in lev: V.append(np.concatenate([np.column_stack([inset(r, d) if d else r, np.full(len(r), h)]) for r in rs]))
        s = 0
        for r in rs:
            k = len(r); i = np.arange(k); j = (i + 1) % k
            for l in range(len(lev) - 1): a, b1, c, d = s + i + l * n, s + j + l * n, s + j + (l + 1) * n, s + i + (l + 1) * n; F += [np.stack([a, b1, c], 1), np.stack([a, c, d], 1)]
            s += k
        top = [inset(r, lev[-1][0]) if lev[-1][0] else r for r in rs]; f = tri2d(top); F += [f + (len(lev) - 1) * n, f[:, ::-1]]; ms.append(M(np.concatenate(V), np.concatenate(F), mat, crease))
    m = join(ms, mat, crease); return m.x(R if R is not None else np.eye(3), at)


XY = np.eye(3)                                   # outline x -> x, y -> y, thickness -> z (forward)
ZY = np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]])   # outline x -> z (forward), y -> up, thickness -> -x ... see `side`
XZ = np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]])  # outline x -> x, y -> -z, thickness -> y


def side(p, x0, x1, **k):
    """outline drawn as (z, y), as seen from the truck's left, between two x"""
    R = np.array([[0, 0, 1.], [0, 1, 0], [1, 0, 0]]); m = plate(p, min(x0, x1), max(x0, x1), **k); return m.x(R)


def flat(p, y0, y1, **k):
    """outline drawn as (x, z), seen from above, between two heights"""
    R = np.array([[1., 0, 0], [0, 0, 1], [0, 1, 0]]); m = plate(p, min(y0, y1), max(y0, y1), **k); return m.x(R)


def front(p, z0, z1, **k):
    """outline drawn as (x, y), between two z"""
    return plate(p, min(z0, z1), max(z0, z1), **k)


# ---------------------------------------------------------------- skins: outlines filled with even triangles and laid on a curved surface
def fill2d(ring_sets, P, step):
    """points and triangles inside a polygon whose rings are given, with points of their own every `step`. step may be (across, up)"""
    from scipy.spatial import Delaunay
    b = np.concatenate(ring_sets); sx, sy = (step, step) if np.isscalar(step) else step; x0, y0, x1, y1 = P.bounds; xs = np.arange(x0 + sx * .5, x1, sx); ys = np.arange(y0 + sy * .43, y1, sy * .866); g = np.array([(x + (sx / 2 if j % 2 else 0), y) for j, y in enumerate(ys) for x in xs]).reshape(-1, 2)
    if len(g):
        k = np.array([sx, sy]) / min(sx, sy); Q = shapely.affinity.scale(P, 1 / k[0], 1 / k[1], origin=(0, 0)); inner = Q.buffer(-min(sx, sy) * .55); g = g[shapely.contains_xy(inner, g[:, 0] / k[0], g[:, 1] / k[1])] if not inner.is_empty else g[:0]
    else: k = np.ones(2)
    p = np.concatenate([b, g]); f = Delaunay(p / k).simplices.astype(np.int64); c = p[f].mean(1); a = np.abs(np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])) if False else np.abs((p[f[:, 1]] - p[f[:, 0]])[:, 0] * (p[f[:, 2]] - p[f[:, 0]])[:, 1] - (p[f[:, 1]] - p[f[:, 0]])[:, 1] * (p[f[:, 2]] - p[f[:, 0]])[:, 0])
    # rings that were moved inwards: test against what they enclose
    R = Polygon(ring_sets[0], ring_sets[1:]).buffer(0); ok = shapely.contains_xy(R, c[:, 0], c[:, 1]) & (a > 1e-3); return p, tri_ccw(p, f[ok])


def panel(P, fn, step=30, r=3, lip=16, mat='paint', seg=None, back=None, nr=2, turn=1, thick=0):
    """a pressed panel: outline P in two coordinates, laid on the surface fn(points) -> 3D points, edges rounded by r and folded back by lip.
    turn: +1 if u x v of the surface points outwards. back: material of an inner skin `thick` behind"""
    P = poly(P); out = []
    for g in (P.geoms if hasattr(P, 'geoms') else [P]):
        if g.geom_type != 'Polygon' or g.area < 30: continue
        sg = seg or (min(step) if not np.isscalar(step) else step) * .8; g = shapely.segmentize(g.simplify(.15), sg); rs = rings_of(g); lev = []
        if r > 0: lev = [(r * (1 - math.sin(pi / 2 * i / nr)), r * (1 - math.cos(pi / 2 * i / nr)), 90 * i / nr) for i in range(nr + 1)]
        else: lev = [(0, 0, 0)]
        if lip > r: lev.append((0, lip, 90))
        base = [inset(q, lev[0][0]) if lev[0][0] else q for q in rs]; p, f = fill2d(base, g, step); e = .5
        def nrm(q): a = (fn(q + [e, 0]) - fn(q - [e, 0])); b = (fn(q + [0, e]) - fn(q - [0, e])); return unit(np.cross(a, b)) * turn, unit(a), unit(b)
        X = fn(p); N, _, _ = nrm(p); V, Nn, F = [X], [N], [f if turn > 0 else f[:, ::-1]]; nb = sum(len(q) for q in rs); last = np.arange(nb); o = len(p)
        flat = np.concatenate(rs); _n, A1, B1 = nrm(flat); t = []
        for q in rs: # outwards along the surface, at right angles to the edge
            d = np.roll(q, -1, 0) - np.roll(q, 1, 0); t.append(np.stack([d[:, 1], -d[:, 0]], 1))
        t = np.concatenate(t); tn = np.concatenate([np.roll(q, -1, 0) - np.roll(q, 1, 0) for q in rs]); T3 = fn(flat + unit(tn) * e) - fn(flat - unit(tn) * e); O3 = unit(np.cross(T3, _n)) * turn; chk = fn(flat + unit(t) * e) - fn(flat); O3 *= np.sign(np.sum(O3 * chk, 1, keepdims=True) + 1e-12)
        for d, h, a in lev[1:]:
            q = np.concatenate([inset(c, d) if d else c for c in rs]); n1, _, _ = nrm(q); V.append(fn(q) - n1 * h); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); Nn.append(unit(n1 * ca + O3 * sa)); cur = np.arange(nb) + o; o += nb; s = 0
            for c in rs: i = np.arange(len(c)); j = (i + 1) % len(c); q0 = np.concatenate([np.stack([last[s+i], cur[s+i], cur[s+j]], 1), np.stack([last[s+i], cur[s+j], last[s+j]], 1)]); F.append(q0 if turn > 0 else q0[:, ::-1]); s += len(c)
            last = cur
        m = M(np.concatenate(V), np.concatenate(F), mat, 40, np.concatenate(Nn)); out.append(m)
        if back: h = thick or lip; out.append(M(X - N * h, (f if turn > 0 else f[:, ::-1])[:, ::-1], back, 40, -N))
    return out


# ---------------------------------------------------------------- fasteners and other common things
def hexa(af, start=0): r = af / math.sqrt(3); return np.array([(r * math.cos(math.radians(60 * i + start)), r * math.sin(math.radians(60 * i + start))) for i in range(6)])


def bolt(at, out, af=12, h=None, flange=True, shaft=0, d=None, mat='zinc', washer=0, spin=0):
    """hex head on a surface: `at` where it sits, `out` the way it points out, af = wrench size, shaft = length behind"""
    d = d or af * .66; h = h or af * .55; ms = []; z = 0; n = 6
    if washer: ms.append(lathe(disc_profile(washer / 2, 0, 1.6, .4), n=20)); z = 1.6
    if flange: ms.append(lathe([(0, z), (af * .74, z), (af * .74, z + af * .07), (af * .6, z + af * .16), (0, z + af * .16)], n=20)); z += af * .15
    p = hexa(af, spin); c = af * .07; r0 = np.concatenate([p]); k = 6
    lv = [(1, z), (1, z + h - c), (1 - .13, z + h)]; v = np.concatenate([np.column_stack([p * s, np.full(6, q)]) for s, q in lv]); f = []
    for l in range(2):
        i = np.arange(6); j = (i + 1) % 6; f += [np.stack([i + l*6, j + l*6, j + l*6 + 6], 1), np.stack([i + l*6, j + l*6 + 6, i + l*6 + 6], 1)]
    f.append(np.array([[12, 13 + i, 14 + i] for i in range(4)])); ms.append(M(v, np.concatenate(f), mat, 25))
    if shaft: ms.append(lathe([(0, -shaft), (d / 2 - 1, -shaft), (d / 2, -shaft + 1.2), (d / 2, 0)], n=12))
    m = join(ms, mat, 25); return m.x(frame(out), at)


def nut(at, out, af=12, h=None, d=None, stud=3, mat='zinc', flange=True, spin=0):
    d = d or af * .62; h = h or af * .62; m = bolt(at, out, af, h, flange, mat=mat, spin=spin); s = lathe(disc_profile(d / 2, 0, h + stud + af * .15, .8), n=14, mat=mat).x(frame(out), at); return join([m, s], mat, 25)


def socket_head(at, out, d=24, hx=10, h=5, shaft=14, mat='zinc', dia=None, spin=0):
    """plug with a flat head and a hexagon hole"""
    c = Point(0, 0).buffer(d / 2, 12); H = Polygon(hexa(hx, spin)); a = plate(c.difference(H), h - 4.2, h, 1.0, mat); b = lathe([(0, 0), (d / 2 - .3, 0), (d / 2, .4), (d / 2, h - 4.2), (0, h - 4.2)], n=48, mat='dark_hole' if False else mat); ms = [a, b]
    if shaft: ms.append(lathe([(0, -shaft), ((dia or d * .75) / 2 - 1, -shaft), ((dia or d * .75) / 2, -shaft + 1.2), ((dia or d * .75) / 2, 0)], n=20))
    return join(ms, mat, 30).x(frame(out), at)


def bellows(P, r0, r1, n, seg=20, per=6, mat='rubber', depth=None, flat0=8, flat1=8):
    """pleated boot along P: radius goes from r0 to r1, n folds"""
    P = np.asarray(P, float); s = arclen(P); L = s[-1]; t = np.linspace(0, 1, n * per + 1); ss = np.concatenate([[0], flat0 + t * (L - flat0 - flat1), [L]]); Q = np.stack([np.interp(ss, s, P[:, k]) for k in range(3)], 1); base = r0 + (r1 - r0) * ss / L; dp = depth or (r0 + r1) * .11
    w = np.concatenate([[0], .5 - .5 * np.cos(t * n * 2 * pi), [0]]); return sweep(Q, circle(1, seg), mat, crease=70, scale=base + dp * (w * 1.0))


def spring(p, q, R, r, turns, n=10, per=18, mat='spring', flat=True):
    p, q = A(p), A(q); F = frame(q - p); L = np.linalg.norm(q - p); k = int(turns * per) + 1; t = np.linspace(0, turns * 2 * pi, k); h = np.linspace(0, 1, k)
    if flat: e = .8 / turns; h = np.interp(h, [0, e, 1 - e, 1], [0, r * 1.0 / L, 1 - r * 1.0 / L, 1])
    pts = p + (np.cos(t) * R)[:, None] * F[:, 0] + (np.sin(t) * R)[:, None] * F[:, 1] + (h * L)[:, None] * F[:, 2]; return sweep(pts, circle(r, n), mat, crease=80, up=F[:, 2])


def clamp(at, axis, r, w=9, t=1.2, mat='zinc', ears=True, spin=0):
    """spring band clamp round a hose"""
    ms = [lathe([(r, -w/2), (r + t, -w/2), (r + t, w/2), (r, w/2), (r, -w/2)], n=28, mat=mat)]
    if ears:
        for s in (-1, 1): ms.append(rbox((r + 6, s * 5, 0), (11, t * 1.3, w * .7), .5, 1, mat))
    return join(ms, mat, 35).r((0, 0, 1), spin).x(frame(axis), at)


def worm_clamp(at, axis, r, w=11, mat='zinc', spin=0):
    ms = [lathe([(r, -w/2), (r + 1, -w/2), (r + 1, w/2), (r, w/2), (r, -w/2)], n=32, mat=mat), rbox((r + 5, 0, 0), (8, 18, w + 2), 1.5, 1, mat), bolt((r + 6, 9, 0), (0, 1, 0), 7, 5, False)]
    return join(ms, mat, 35).r((0, 0, 1), spin).x(frame(axis), at)


def text(s, h, d, mat='label_w', font='DejaVu Sans', weight='bold', R=None, at=(0, 0, 0), b=0):
    """raised letters, h high and d thick, centered"""
    from matplotlib.textpath import TextPath
    from matplotlib.font_manager import FontProperties
    tp = TextPath((0, 0), s, size=100, prop=FontProperties(family=font, weight=weight)); ps = [q for q in tp.to_polygons() if len(q) > 3]; g = None
    for q in ps:
        a = Polygon(q).buffer(0); g = a if g is None else g.symmetric_difference(a)
    x0, y0, x1, y1 = g.bounds; k = h / (y1 - y0); g = shapely.affinity.affine_transform(g, [k, 0, 0, k, -k * (x0 + x1) / 2, -k * (y0 + y1) / 2]); return plate(g.simplify(h * .01), 0, d, b, mat, R, at)


def belt(pulleys, w, t, mat='belt', z=0, ribs=0):
    """closed belt round pulleys in the x, y plane: [(x, y, r, side)], side +1: the pulley is inside the loop, -1: the belt's back runs on it. Returns the mesh and its length"""
    n = len(pulleys); T = []
    for i in range(n):
        x0, y0, r0, s0 = pulleys[i]; x1, y1, r1, s1 = pulleys[(i + 1) % n]; r0 = r0 + t * (.5); r1 = r1 + t * (.5); d = A(x1 - x0, y1 - y0); L = np.linalg.norm(d); u = d / L; a = math.asin((s0 * r0 - s1 * r1) / L) # tangent leaving with the loop counterclockwise
        nrm = A(u[1], -u[0]); nn = nrm * math.cos(a) + u * math.sin(a); T.append((A(x0, y0) + nn * s0 * r0, A(x1, y1) + nn * s1 * r1))
    pts = []
    for i in range(n):
        x, y, r, s = pulleys[i]; r = r + t * .5; a = T[i-1][1] - A(x, y); b = T[i][0] - A(x, y); t0, t1 = math.atan2(a[1], a[0]), math.atan2(b[1], b[0]); dt = (t1 - t0) % (2 * pi) if s > 0 else -((t0 - t1) % (2 * pi)); k = max(2, int(abs(dt) / .16))
        for j in range(k + 1): q = t0 + dt * j / k; pts.append((x + r * math.cos(q), y + r * math.sin(q), z))
    P = np.array(pts); L = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).sum(); Q = []
    for i in range(len(P)): # long straight runs get points of their own
        a, b = P[i], P[(i + 1) % len(P)]; k = max(1, int(np.linalg.norm(b - a) / 40)); Q += [a + (b - a) * j / k for j in range(k)]
    return sweep(np.array(Q), rrect(t, w, .5, 1), mat, up=(0, 0, 1), closed=True, fixed=True, crease=30), L


def pulley(at, r, w, z_axis=1, grooves=6, hub=18, spokes=0, mat='steel', bore=0, n=40, dish=8):
    """grooved pulley round z. at = middle of its rim"""
    pr = [(hub, -w/2 + dish * .5), (r - 11, -w/2 + dish * .5), (r - 9, -w/2)]; pr += [(r + 1.6, -w/2), (r + 1.6, -w/2 + 1.5)]; g = (w - 5) / max(1, grooves)
    for i in range(grooves): z = -w/2 + 2.5 + i * g; pr += [(r - 0, z), (r - 2.6, z + g / 2), ]
    pr += [(r, w/2 - 2.5), (r + 1.6, w/2 - 1.5), (r + 1.6, w/2), (r - 9, w/2), (r - 11, w/2 - dish), (hub + 2, w/2 - dish), (hub, w/2 - dish * .4), (0, w/2 - dish * .4)]
    pr = [(0, -w/2 + dish * .5)] + pr; m = lathe(pr, at, (0, 0, z_axis), n, mat, 28); return m


def smooth_pulley(at, r, w, mat='black_plastic', cap='steel', n=36, z_axis=1):
    a = lathe([(0, -w/2 + 4), (r - 6, -w/2 + 4), (r - 4, -w/2), (r - .6, -w/2), (r, -w/2 + .8), (r, w/2 - .8), (r - .6, w/2), (r - 4, w/2), (r - 6, w/2 - 5), (r * .42, w/2 - 5), (0, w/2 - 5)], at, (0, 0, z_axis), n, mat, 28); return a


# ---------------------------------------------------------------- the truck: named parts
class Parts(dict):
    """node name -> list of meshes"""
    def put(s, name, *ms, mat=None):
        for m in ms:
            if isinstance(m, (list, tuple)): s.put(name, *m, mat=mat); continue
            s.setdefault(name, []).append(m.of(mat) if mat else m)
        return s

    def twin(s, *names):
        """copies for the passenger's side"""
        for n in names: s[n + '_r'] = [m.mirror() for m in s[n]]

    def tris(s): return sum(len(m.f) for q in s.values() for m in q)
