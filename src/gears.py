"""Gears, splines, chains and other round shapes for the view "Look inside". The shaft is always the z axis"""
from geo import *

Z_ = (0, 0, 1)


def disc(r, n=48): return Point(0, 0).buffer(r, n // 4)
def turn(prof, n=56, mat='drum', crease=35): return lathe(prof + [prof[0]], (0, 0, 0), Z_, n, mat, crease)          # closed outline (r, z) turned round the shaft
def ring_(r0, r1, z0, z1, mat='drum', n=56, b=.6): return turn([(r0, z0), (r1 - b, z0), (r1, z0 + b), (r1, z1 - b), (r1 - b, z1), (r0, z1)], n, mat)
def poly_ccw(p): return Polygon(p).exterior.is_ccw
def vol(m): v = m.v - m.mid; return np.einsum('ij,ij->i', v[m.f[:, 0]], np.cross(v[m.f[:, 1]], v[m.f[:, 2]])).sum()


def loop(pulleys):
    """a chain's way round its sprockets, counterclockwise from the front: points every 2 mm or so. pulleys: x, y, r, side (+1 inside the loop)"""
    n = len(pulleys); T = []
    for i in range(n):
        x0, y0, r0, s0 = pulleys[i]; x1, y1, r1, s1 = pulleys[(i + 1) % n]; d = A(x1 - x0, y1 - y0); L = np.linalg.norm(d); u = d / L; a = math.asin((s0 * r0 - s1 * r1) / L); m = A(u[1], -u[0]); q = m * math.cos(a) + u * math.sin(a); T.append((A(x0, y0) + q * s0 * r0, A(x1, y1) + q * s1 * r1))
    pts = []
    for i in range(n):
        x, y, r, s = pulleys[i]; a, b = T[i - 1][1] - A(x, y), T[i][0] - A(x, y); t0, t1 = math.atan2(a[1], a[0]), math.atan2(b[1], b[0]); dt = (t1 - t0) % (2 * pi) if s > 0 else -((t0 - t1) % (2 * pi)); k = max(2, int(abs(dt) * r / 2.2))
        pts += [(x + r * math.cos(t0 + dt * j / k), y + r * math.sin(t0 + dt * j / k)) for j in range(k + 1)]; p, q = T[i]; k = max(1, int(np.linalg.norm(q - p) / 9)); pts += [tuple(p + (q - p) * j / k) for j in range(1, k)]
    p = np.array(pts); return p, np.linalg.norm(np.roll(p, -1, 0) - p, axis=1).sum(), T


# ------------------------------------------------------------------ toothed shapes
def wave(r, d, n, w=.5, start=0):
    """outline of a circle with n flat teeth, d high outwards (or inwards if d < 0). w: share of the pitch that a tooth takes"""
    o = []
    for i in range(n):
        for f, h in ((-.5 * w - .06, 0), (-.5 * w + .06, 1), (.5 * w - .06, 1), (.5 * w + .06, 0)): t = 2 * pi * (i + f) / n + math.radians(start); o.append(((r + d * h) * math.cos(t), (r + d * h) * math.sin(t)))
    return Polygon(o)
def drum(r, t, d, n, z0, z1, mat='drum'):
    """a pressed drum wall with folds that carry the plates: inside r, wall t, folds d deep"""
    return plate(wave(r + t, d, n).difference(wave(r, d, n)), min(z0, z1), max(z0, z1), .5, mat, tol=0, crease=28)
INV = lambda a: math.tan(a) - a
def tooth(N, m, internal=False, lash=.02):
    """one tooth from the root on one side to the root on the other: angle and radius. Involute flanks, 20 degrees"""
    rp = N * m / 2; rb = rp * math.cos(math.radians(20)); lo, hi = (rp - 1.25 * m, rp + m) if not internal else (rp - m, rp + 1.25 * m); half_ = pi / 2 / N * (1 - lash if not internal else 1 + lash)
    def t(r): r_ = max(r, rb); return half_ + INV(math.radians(20)) - INV(math.acos(rb / r_))
    rr = [lo, rp - .5 * m, rp, rp + .5 * m, hi]; return [(-t(r), r) for r in rr] + [(t(r), r) for r in rr[::-1]]
def cog(N, m, z0, z1, hand=0, internal=False, inner=None, outer=None, start=0, mat='gear', slices=3):
    """gear round the shaft. hand: helix, + or -. inner / outer: outline inside or outside of the toothed ring. start: angle of the middle of a tooth (of a gap for a ring gear)"""
    pts = [(i * 2 * pi / N + a + math.radians(start), r) for i in range(N) for a, r in tooth(N, m, internal)]; edge = lambda tw: np.array([(r * math.cos(a + tw), r * math.sin(a + tw)) for a, r in pts]); other = np.array((inner or outer).exterior.coords)[:-1]; rp = N * m / 2; z = np.linspace(z0, z1, slices); tw = hand * math.tan(math.radians(18)) / rp * (z - (z0 + z1) / 2)
    k, j = len(pts), len(other); V = np.concatenate([np.column_stack([edge(t), np.full(k, h)]) for t, h in zip(tw, z)] + [np.column_stack([other, np.full(j, h)]) for h in (z0, z1)]); F = []
    i = np.arange(k); q = (i + 1) % k
    for s in range(slices - 1): F += [np.stack([i + s * k, q + s * k, q + s * k + k], 1), np.stack([i + s * k, q + s * k + k, i + s * k + k], 1)]
    if internal: F = [f[:, ::-1] for f in F]
    i = np.arange(j); q = (i + 1) % j; o = slices * k; f = [np.stack([i + o, q + o, q + o + j], 1), np.stack([i + o, q + o + j, i + o + j], 1)]; ccw = Polygon(other).exterior.is_ccw; f = f if (ccw == internal) else [x[:, ::-1] for x in f]; F += f
    for h, base, ob, up in ((0, 0, o, False), (1, (slices - 1) * k, o + j, True)):
        e = edge(tw[0] if not h else tw[-1]); rings = [e, other] if not internal else [other, e]; idx = np.concatenate([np.arange(k) + base, np.arange(j) + ob] if not internal else [np.arange(j) + ob, np.arange(k) + base]); f = idx[tri2d(rings)]; F.append(f if up else f[:, ::-1])
    return M(V, np.concatenate(F), mat, 32)

# ------------------------------------------------------------------ bevel gears: apex at 0,0,0, the shaft leads away from it along +z
def cone_of(N, mate): return math.atan2(N, mate)                    # half the angle of the pitch cone, for shafts at 90 degrees
def loft(loops, mat, crease=32, closed=False):
    """a solid through loops with the same number of points each. closed: the last loop leads back to the first; otherwise both ends get a lid"""
    n = len(loops[0]); V = np.concatenate(loops); F = grid_faces(len(loops), n, wrap_u=closed, wrap_v=True)
    if not closed:
        have = {(a, b) for f in F.tolist() for a, b in zip(f, f[1:] + f[:1])}; k = len(V); V = np.concatenate([V, [loops[0].mean(0), loops[-1].mean(0)]]); i = np.arange(n); j = (i + 1) % n
        for c, o in ((k, 0), (k + 1, (len(loops) - 1) * n)): F = np.concatenate([F, np.stack([np.full(n, c), o + j, o + i] if (o, o + 1) in have else [np.full(n, c), o + i, o + j], 1)])
    m = M(V, F, mat, crease); return m if vol(m) > 0 else M(V, F[:, ::-1], mat, crease)
def bevel(N, mate, r, face, back, spiral=0, start=0, mat='gear', slices=7, lash=.03, thick=6, top=.85):
    """teeth on a cone. r: pitch radius at the big end, face: length of the teeth, spiral: degrees that they lean in the middle, start: angle of the middle of a tooth.
    back: profile (r, z) from the big end round to the small end, or a list that ends in a shaft with a lid: then the small end gets a lid too"""
    d = cone_of(N, mate); sd, cd = math.sin(d), math.cos(d); Ro = r / sd; m = 2 * r / N; Rm = Ro - face / 2; al = math.tan(math.radians(20)); outs = []
    for R in np.linspace(Ro - face, Ro, slices):
        s = R / Ro; ad, de = top * m * s, 1.15 * m * s; w = pi / 2 / N * (1 - lash); psi = math.radians(start) + math.tan(math.radians(spiral)) * math.log(R / Rm) / sd; pts = []
        half = [(min(pi / N * .96, w + h * al / (R * sd)), -h) for h in (de, de * .45)] + [(max(.1 * pi / N, w - h * al / (R * sd)), h) for h in (ad * .55, ad)]          # half a tooth from the root up: angle, height above the pitch cone
        for i in range(N):
            for a, h in [(-a, h) for a, h in half] + [(a, h) for a, h in half[::-1]]: t = 2 * pi * i / N + a + psi; rr = R * sd + h * cd; pts.append((rr * math.cos(t), rr * math.sin(t), R * cd - h * sd))
        outs.append(np.array(pts))
    th = np.arctan2(outs[-1][:, 1], outs[-1][:, 0]); th0 = np.arctan2(outs[0][:, 1], outs[0][:, 0]); ring_at = lambda q, z, t=th: np.column_stack([q * np.cos(t), q * np.sin(t), np.full(len(t), z)])
    if back[-1][0] < 0: return loft([ring_at(-back[-1][0], back[-1][1], th0)] + outs + [ring_at(q, z) for q, z in back[:-1]], mat)          # a pinion: lid at the small end, shaft at the big one
    return loft(outs + [ring_at(q, z) for q, z in back[:-1]] + [ring_at(*back[-1], th0)], mat, closed=True)


def seal(P, RIG):
    """what gets cut has to be closed, or the cut face shows where there is no metal: puts a lid on every opening"""
    for n in {n for l in RIG['cut'].values() for n in l}:
        for i, m in enumerate(P[n]):
            v, f = weld(m.v, m.f, 2e-2); have, go = {}, {}
            for a, b in np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]).tolist(): have[a, b] = have.get((a, b), 0) + 1
            for (a, b), k in have.items(): go.setdefault(b, []).extend([a] * max(0, k - have.get((b, a), 0)))          # edges that no other face shares, the other way round
            lids = []
            for a in list(go):
                while go[a]:
                    path = [a]
                    while (b := go[path[-1]].pop()) != a:
                        if b in path: k = path.index(b); lids += [(path[k], path[j], path[j + 1]) for j in range(k + 1, len(path) - 1)]; path = path[:k + 1]          # a loop within the loop
                        else: path.append(b)
                    lids += [(path[0], path[j], path[j + 1]) for j in range(1, len(path) - 1)]
            if lids: P[n][i] = M(v, np.concatenate([f, np.array(lids)]), m.mat, m.crease)
            elif len(v) < len(m.v): P[n][i] = M(v, f, m.mat, m.crease)
