"""Wheels, tires, lug nuts and the spare"""
from geo import *
from dims import *
import sdf

P = Parts()


def tire():
    R, W = TIRE_R, TIRE_W; rim = 208; h = W / 2
    # section from bead to bead: (radius, x)
    half = [(rim, 84), (rim + 6, 92), (rim + 16, 99), (rim + 30, 108), (rim + 34, 111.5), (rim + 38, 111.5), (rim + 42, 114), (rim + 70, 125), (rim + 92, 129.5), (rim + 112, 130), (rim + 134, 126.5), (rim + 150, 120), (R - 17, 113), (R - 11.5, 104), (R - 9, 80), (R - 8, 40), (R - 8, 0)]
    pr = half + [(r, -x) for r, x in half[-2::-1]]; body = lathe(pr, (0, 0, 0), (1, 0, 0), 72, 'tire', 40)
    ms = [body]; n = 62
    # tread: blocks in rows, shifted against each other
    def block(x0, x1, a0, a1, r0, r1, skew=0, drop=0):
        q = []; b = 1.2
        for r, s in ((r0, 0), (r1 - b, 0), (r1, 1)):
            for x, a in ((x0, a0), (x1, a0 + skew), (x1, a1 + skew), (x0, a1)):
                xx = x + s * b * np.sign((x0 + x1) / 2 - x); aa = a + s * (b / R) * np.sign((a0 + a1) / 2 + skew / 2 - a); rr = r - drop * abs(x) / h; q.append((xx, rr * math.cos(aa), rr * math.sin(aa)))
        f = []
        for l in range(2):
            for i in range(4): a, c = l * 4 + i, l * 4 + (i + 1) % 4; f += [(a, c, c + 4), (a, c + 4, a + 4)]
        f += [(8, 9, 10), (8, 10, 11)]; return M(q, f, 'tire', 25)
    da = 2 * pi / n
    def lug(w, h, l, s):
        v = [(sx * w / 2 - (s * 2 if (sx == s and k) else 0), sy * (h / 2 - 2 * k), sz * (l / 2 - 2 * k)) for k in (0, 1) for sx in (s,) for sy, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; v = [(x - (s * 3 if i < 4 else -s * 1.5), y, z) for i, (x, y, z) in enumerate(v)]
        f = [(i, (i + 1) % 4, 4 + (i + 1) % 4) for i in range(4)] + [(i, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4, 5, 6), (4, 6, 7)]; return M(v, f, 'tire', 25)
    for i in range(n):
        a = i * da
        ms.append(block(-17, 17, a + da * .06, a + da * .86, R - 10, R, da * .22)); ms += [block(24, 62, a + da * (.32 + .0), a + da * 1.14, R - 10, R - .8, -da * .3), block(-62, -24, a + da * .62, a + da * 1.44, R - 10, R - .8, -da * .3).flip().flip()]
        for s in (1, -1): x0, x1 = (69, 113) if s > 0 else (-113, -69); o = 0 if s > 0 else .5; ms.append(block(x0, x1, a + da * (o + .05), a + da * (o + (.80 if i % 2 else .74)), R - 14, R - 1.5, 0, 6 if False else 3))
        # shoulder lugs down the sidewall
        for s in (1, -1): o = 0 if s > 0 else .5; aa = a + da * (o + .4); c = A(s * 121, 0, 0); r = R - 26; ms.append(lug(9, 26 if i % 2 else 19, da * R * .55, s).r((0, 0, 1), s * -14).t(c + A(0, r, 0)).r((1, 0, 0), math.degrees(aa)))
    for m in ms[1:]: # blocks are wound by hand: point them outwards
        pass
    return ms


def fix(ms):
    """turn blocks so that they face away from their middle"""
    out = []
    for m in ms:
        c = m.v.mean(0); a, b, d = (m.v[m.f[:, k]] for k in range(3)); s = np.einsum('ij,ij->i', np.cross(b - a, d - a), (a + b + d) / 3 - c); f = m.f.copy(); f[s < 0] = f[s < 0][:, ::-1]; out.append(M(m.v, f, m.mat, m.crease))
    return out


def rim():
    """16 x 7 alloy with six pairs of spokes. x = outwards, 0 = middle of the tire"""
    barrel = [(205, 100), (209, 100), (214, 97), (214, 91), (207, 88), (202, 82), (200, 70), (186, 40), (180, 0), (184, -50), (198, -76), (207, -88), (214, -91), (214, -97), (209, -99), (204, -96), (194, -84), (180, -56), (175, 0), (180, 40), (192, 72), (196, 86), (200, 94), (205, 100)]
    b = lathe(barrel, (0, 0, 0), (1, 0, 0), 72, 'wheel_dark', 45)
    X = 62; dish = lambda r: X + np.interp(r, [0, 50, 92, 130, 170, 187, 203], [6, 7, 9, 17, 23, 24, 26])
    g = Point(0, 0).buffer(204, 48).difference(Point(0, 0).buffer(187, 48)).union(Point(0, 0).buffer(88, 32)); pol = lambda r, a: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))
    for i in range(6):
        a0 = i * 60 + 30
        for d in (-1, 1): g = g.union(Polygon([pol(60, a0 + d * 3), pol(60, a0 + d * 24), pol(196, a0 + d * 20.5), pol(196, a0 + d * 13.5)]))
        g = g.union(Polygon([pol(150, a0 - 14.8), pol(196, a0 - 13.6), pol(196, a0 + 13.6), pol(150, a0 + 14.8), pol(168, a0)]).buffer(0.01)) if False else g
    g = g.buffer(-3).buffer(9, 6).buffer(-6, 6)
    for i in range(6): g = g.difference(Point(*pol(69.85, 60 * i)).buffer(16, 10))
    g = g.difference(Point(0, 0).buffer(43, 24)); g = Polygon(g.exterior, g.interiors); den = lambda q: shapely.segmentize(q.simplify(.25), 9)
    lay = lambda q: np.column_stack([dish(np.hypot(q[:, 0], q[:, 1])), q[:, 0], q[:, 1]])
    ms = panel(g, lay, 10, 3.2, 34, 'wheel', seg=8); m = ms[0]; fn = unit(np.cross(m.v[m.f[:, 1]] - m.v[m.f[:, 0]], m.v[m.f[:, 2]] - m.v[m.f[:, 0]])); fr = fn[:, 0] > .3; face = M(m.v, m.f[fr], 'wheel', 30, m.n); face_d = M(m.v, m.f[~fr], 'wheel_dark', 30, m.n)
    seats = [lathe([(15.8, 0), (15.8, 24), (11, 24), (8, 14), (0, 14)], (X - 26, 69.85 * math.cos(math.radians(60 * i)), 69.85 * math.sin(math.radians(60 * i))), (1, 0, 0), 18, 'wheel_dark') for i in range(6)]
    cap = lathe([(0, X + 30), (16, X + 29.6), (28, X + 28), (36, X + 24), (41, X + 18), (43, X + 8), (43, X - 10)], (0, 0, 0), (1, 0, 0), 36, 'black_gloss', 40); trim = lathe([(20, X + 29.4), (22, X + 30), (24, X + 29)], (0, 0, 0), (1, 0, 0), 36, 'wheel', 40)
    return [b, face, face_d, cap, trim, *seats]


def lugs():
    return [nut((40, 69.85 * math.cos(math.radians(60 * i)), 69.85 * math.sin(math.radians(60 * i))), (1, 0, 0), 21, 24, 12, 3, 'chrome', True, spin=i * 9) for i in range(6)]


def tire_valve(): return [tube(bend([(60, 183, 20), (78, 176, 20), (96, 172, 20)], 10), 4, 10, 'rubber'), cyl((94, 172.5, 20), (106, 170, 20), 4.6, 1, 12, 'steel')]


T = tire(); T = [T[0], *fix(T[1:])]; RIM = rim(); W = [join(T, 'tire', 38), *RIM, *tire_valve()]
for name, z, x in (('front', 0, TF), ('rear', ZR, TR)):
    P.put('wheel_' + name, *[m.r((1, 0, 0), 14 if name == 'front' else -21).t(x, WY, z) for m in W]); P.put('lugs_' + name, *[m.r((1, 0, 0), 14 if name == 'front' else -21).t(x, WY, z) for m in lugs()]); P.twin('wheel_' + name, 'lugs_' + name)
# the spare hangs face up under the bed, on a steel rim
def spare():
    b = lathe([(205, 88), (212, 97), (214, 91), (205, 86), (198, 70), (186, 40), (180, 0), (184, -50), (198, -76), (214, -91), (212, -98), (205, -96), (176, -52), (174, 20), (150, 28), (118, 46), (96, 40), (60, 40), (56, 46), (54, 46), (54, 36), (96, 34), (120, 40), (152, 20), (172, 10)], (0, 0, 0), (1, 0, 0), 60, 'black_gloss', 40)
    return [join(T, 'tire', 38), b]
SP = A(0, 578, ZR - 585)
P.put('spare_wheel', *[m.r((0, 0, 1), -90).t(SP) for m in spare()])
if __name__ == '__main__':
    from pv import Shot, sheet
    print(P.tris(), {k: sum(len(m.f) for m in v) for k, v in P.items()})
    Q = Parts({k: v for k, v in P.items() if k in ('wheel_front', 'lugs_front')}); S = Shot(Q); sheet([S.pic((1500, 560, 520), (800, 381, 0), size=(900, 760)), S.pic((1300, 420, 1000), (800, 381, 0), size=(900, 760))], '/tmp/w1.jpg')
