"""Inside the 6-speed automatic (AC60F), for the view "Look inside". Same space as the engine: z runs forward from the belt, the shafts lie on x = y = 0.
Tooth counts and the sizes of drums, discs and gears are published, the shapes between them are drawn to fit. BUILDING.md says which is which.

P holds parts that turn as a whole, KIT the planet gears, RIG what turns with what. Speeds follow from the tooth counts alone."""
from geo import *
from dims import *
import sdf, chassis as out, engine_in
from engine_in import disc, tray, seal
from chassis import ZB, ZT0, ZT1

P, KIT, RIG = Parts(), Parts(), {'at': [0, CY / 100, PZ / 100], 'tilt': TILT}
def put(name, *ms): P.put(name, *[eng(q) for m in ms for q in (m if isinstance(m, (list, tuple)) else [m])])
Z_ = (0, 0, 1)
def turn(prof, n=56, mat='drum', crease=35): return lathe(prof + [prof[0]], (0, 0, 0), Z_, n, mat, crease)          # closed outline (r, z) turned round the shaft
def ring_(r0, r1, z0, z1, mat='drum', n=56, b=.6): return turn([(r0, z0), (r1 - b, z0), (r1, z0 + b), (r1, z1 - b), (r1 - b, z1), (r0, z1)], n, mat)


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


# ------------------------------------------------------------------ the three planetary sets: teeth, module, where they lie. hand: which way the sun's teeth lean
SETS = {'f': dict(sun=46, planet=16, ring=78, m=1.42, z=(-1022, -992), hand=1), 'c': dict(sun=30, planet=24, ring=78, m=1.285, z=(-1063, -1041), hand=1), 'r': dict(sun=30, planet=24, ring=78, m=1.345, z=(-1120, -1094), hand=1)}
for q in SETS.values(): q['R'] = (q['sun'] + q['planet']) * q['m'] / 2
def phase(q, i):
    """how planet i has to be turned so that its teeth fit between those of the sun, which has a tooth at 0"""
    a = i * pi / 2; fs = a * q['sun'] / (2 * pi) % 1; fp = (.5 - fs) % 1; return math.degrees(a + pi - fp * 2 * pi / q['planet'])
def ring_start(q): # the ring gear has to fit the first planet
    a, ps = 0, math.radians(phase(q, 0)); fp = (a - ps) * q['planet'] / (2 * pi) % 1; return math.degrees(a - fp * 2 * pi / q['ring'])


def planets():
    for k, q in SETS.items():
        N, m, (z0, z1), rp = q['planet'], q['m'], q['z'], q['planet'] * q['m'] / 2; kitname = 'tr_planet_' + k; c = (z0 + z1) / 2; w = (z1 - z0) / 2 - .5
        KIT.put(kitname, cog(N, m, -w, w, -q['hand'], inner=disc(4.4, 20)), *[lathe([(4.2, s * w), (rp * .62, s * w), (rp * .62, s * (w + .8)), (4.2, s * (w + .8)), (4.2, s * w)], (0, 0, 0), Z_, 22, 'bronze') for s in (1, -1)]); q['c'] = c
def carrier(name, q, z0, z1, r0, r1, t=4.5):
    """two plates with the pins of the planets between them, and bridges in the gaps"""
    h = [Point(q['R'] * math.cos(a), q['R'] * math.sin(a)).buffer(4.2, 5) for a in np.arange(4) * pi / 2]; g = disc(r1, 64).difference(disc(r0, 40)); rp = q['planet'] * q['m'] / 2
    put(name, *[plate(g, a, b, .8, 'gear2', crease=30) for a, b in ((z0, z0 + t), (z1 - t, z1))], *[cyl((p.centroid.x, p.centroid.y, z0 - .4), (p.centroid.x, p.centroid.y, z1 + .4), 4.15, .4, 16, 'steel') for p in h])
    lo, hi = q['sun'] * q['m'] / 2 + 2.6, q['ring'] * q['m'] / 2 - 2.6; o = math.asin(min(.99, (rp + 2.6) / q['R'])); br = [Polygon([tuple(pol_(a + pi / 4 + s * (pi / 4 - o) * .92, r)) for r, s in ((lo, -.55), (hi, -1), (hi, 0), (hi, 1), (lo, .55))]) for a in np.arange(4) * pi / 2]
    put(name, *[plate(b.buffer(-.6).buffer(.6, 3), z0 + t - .2, z1 - t + .2, .5, 'gear2') for b in br if b.is_valid and b.area > 20])
def pol_(a, r): return A(r * math.cos(a), r * math.sin(a))


# ------------------------------------------------------------------ clutches and brakes: brown discs that turn with the hub, steel plates that go with drum or case
PACK = dict(C1=dict(n=5, r=(50, 64), z=(-873, -846), hub=30, out=36, d=2.6), C2=dict(n=5, r=(71.5, 84.5), z=(-889, -861), hub=42, out=36, d=3), B1=dict(n=5, r=(69, 84.5), z=(-966, -939), hub=36, out=20, d=8), B3=dict(n=4, r=(64.5, 80.5), z=(-1013, -992), hub=48, out=20, d=12), B2=dict(n=7, r=(62.2, 70), z=(-1130, -1098), hub=48, out=24, d=4.6))
def packs():
    for k, q in PACK.items():
        r0, r1 = q['r']; n = q['n']; z0, z1 = q['z']; p = (z1 - z0) / (n + .5); f = disc(r1, 80); core = f.difference(wave(r0 + 2.4, -2.4, q['hub'])); lin = f.difference(disc(r0 + 3.4, 80)); steel_ = wave(r1 + 1.4, q['d'], q['out'], .5).difference(disc(r0 + 3.4, 80))
        for i in range(n):
            z = z1 - p * (i + .5); put(f'tr_{k}_discs', plate(core, z - .4, z + .4, 0, 'steel_dark', tol=0), *[plate(lin, min(a, b), max(a, b), .15, 'friction', tol=.02) for a, b in ((z + .4, z + 1), (z - 1, z - .4))])
        for i in range(n + 1): z = z1 - p * i; put(f'tr_{k}_plates', plate(steel_, z - .9 - (1.2 if i == n else 0), z + .9, .15, 'steel', tol=.01))


def shafts():
    """what turns with the turbine: input shaft, drums of C1 and C2, shell and front sun. Then the shaft of the two rear suns, and the one of C2"""
    spl = lambda r, n, z0, z1, d=1.1, mat='steel': plate(wave(r - d, d, n, .5), min(z0, z1), max(z0, z1), .4, mat, tol=0, crease=28)
    put('tr_input_shaft', cyl((0, 0, -868), (0, 0, -634), 10.6, 1.2, 32, 'steel'), spl(11.6, 20, -662, -636), ring_(10.2, 27, -826, -811, 'steel', 40), spl(28.2, 28, -824, -813, 1.4))
    put('tr_C1_drum', turn([(26, -827), (57, -827), (66.5, -836), (66.5, -842), (63.4, -842), (63.4, -837.5), (55.5, -831), (26, -831)][::-1]), drum(64.2, 2.2, 1.4, 36, -884, -840), ring_(61.6, 64.6, -880, -877.6, 'steel', 64, .2)); put('tr_C1_piston', turn([(29, -834), (59, -834), (61.5, -838), (61.5, -844), (56, -844), (56, -840), (29, -840)][::-1], 56, 'cast_alu2'), *[spring((44 * math.cos(a), 44 * math.sin(a), -859), (44 * math.cos(a), 44 * math.sin(a), -840), 3.4, .7, 5, 5, 10, 'steel_dark') for a in np.arange(12) * pi / 6])
    put('tr_C2_drum', turn([(28.4, -806), (64, -806), (67, -809), (67, -826), (88, -826), (90.5, -829), (90.5, -838), (87.2, -838), (87.2, -830.5), (63.5, -830.5), (63.5, -810), (32, -810), (32, -822), (28.4, -822)][::-1], 64), drum(85.2, 2.6, 2.7, 36, -904, -836), ring_(82.5, 86.4, -898, -895.4, 'steel', 64, .2)); put('tr_C2_piston', turn([(69, -833), (83.5, -833), (83.5, -858.5), (77, -858.5), (77, -841), (69, -841)][::-1], 64, 'cast_alu2'))
    q = SETS['f']; put('tr_sun_shell', turn([(91.5, -904.4), (91.5, -908), (66, -908), (31.5, -929), (29.5, -934), (29.5, -989), (25.4, -989), (25.4, -930), (62, -904.4)][::-1], 64), plate(wave(88, 3.6, 36, .42).difference(disc(80)), -904.4, -900.6, .3, 'drum', tol=0)); put('tr_sun_f', cog(q['sun'], q['m'], q['z'][0] - 1, q['z'][1] + 3, q['hand'], inner=disc(24.6, 48)))
    # C1's hub on the shaft that carries the center and the rear sun
    put('tr_mid_shaft', cyl((0, 0, -1128), (0, 0, -872), 12.4, 1.2, 32, 'steel'), ring_(9.8, 17, -892, -873, 'steel', 40), spl(18.4, 24, -890, -877)); put('tr_C1_hub', turn([(17, -884), (40, -884), (46.6, -878), (46.6, -872), (44, -872), (44, -877), (38.5, -880), (17, -880)][::-1]), drum(44.2, 2.2, 1.6, 30, -876, -842))
    for k, n in (('c', 'tr_sun_c'), ('r', 'tr_sun_r')): q = SETS[k]; put(n, cog(q['sun'], q['m'], q['z'][0] - 1, q['z'][1] + 1.5, q['hand'], inner=disc(12.2, 32)))
    # C2's hub on a hollow shaft that runs through the front sun to the center carrier
    put('tr_C2_hub', turn([(20, -899.5), (62, -899.5), (70, -895), (70, -888), (67.6, -888), (67.6, -893), (61, -896), (20, -896)][::-1], 64), drum(67.2, 1.9, 1.7, 42, -892, -858), ring_(18.8, 23, -1036, -893, 'steel', 40))


def gears():
    f, c, r = SETS['f'], SETS['c'], SETS['r']
    # front ring gear with the hub of B3 on it, front carrier with the hub of B1, center ring gear hung onto the front carrier
    put('tr_ring_f', cog(f['ring'], f['m'], -1030, -990, -f['hand'], True, outer=wave(62.2, 1.6, 48), start=ring_start(f), mat='gear2')); carrier('tr_carrier_f', f, -1029, -985, 31, 54.4); put('tr_B1_hub', drum(64, 2.2, 1.8, 36, -983, -936), turn([(50, -988.6), (66, -988.6), (66, -982), (62, -982), (62, -985), (50, -985)][::-1], 64))
    put('tr_ring_c', cog(c['ring'], c['m'], -1075, -1033, -c['hand'], True, outer=disc(57.6, 96), start=ring_start(c), mat='gear2'), turn([(36, -1033), (57.6, -1033), (57.6, -1029), (36, -1029)][::-1], 64))
    # center carrier, on it the rear ring gear with the hub of B2 and the inner race of the one-way clutch
    carrier('tr_carrier_c', c, -1070, -1036, 21.4, 46.3, 4); put('tr_ring_r', cog(r['ring'], r['m'], -1130, -1090, -r['hand'], True, outer=wave(60, 1.6, 48), start=ring_start(r), mat='gear2'), turn([(28, -1083), (60.6, -1083), (60.6, -1090.4), (56.6, -1090.4), (56.6, -1086), (28, -1086)][::-1], 64), ring_(28, 45.4, -1084, -1069, 'gear2')); put('tr_F1_inner', ring_(60.4, 64.4, -1085, -1040, 'steel', 64))
    carrier('tr_carrier_r', r, -1128, -1088, 22.4, 48.2, 4)
    # output shaft with the parking gear
    t = []
    for i in range(12):
        for g, h in ((-.30, 50), (-.235, 62), (.235, 62), (.30, 50)): a = 2 * pi * (i + g) / 12; t.append((h * math.cos(a), h * math.sin(a)))
    put('tr_park_gear', plate(Polygon(t).buffer(-1).buffer(1, 3).difference(disc(20.4)), -1157, -1131, 1.2, 'gear2')); put('tr_output', lathe([(0, -1129), (30, -1129), (30, -1131.4), (20.7, -1134), (20.7, -1236), (19, -1238), (0, -1238)][::-1], (0, 0, 0), Z_, 40, 'steel'), plate(wave(17.6, 1.6, 26), -1278, -1236, .8, 'steel', tol=0, crease=28), cyl((0, 0, -1300), (0, 0, -1276), 14, 1.5, 28, 'steel'))
    # one-way clutch
    put('tr_F1', *[cyl((67.2 * math.cos(a), 67.2 * math.sin(a), -1071), (67.2 * math.cos(a), 67.2 * math.sin(a), -1044), 2.75, .3, 10, 'chrome') for a in np.arange(24) * pi / 12], plate(wave(74, 4.4, 24).difference(disc(70, 80)), -1073, -1042, .5, 'steel_dark', tol=0))


# ------------------------------------------------------------------ torque converter
ZM, RT = -682, 100
def converter():
    e = lambda a, b, t, s=1: (RT + a * math.cos(math.radians(t)), ZM + s * b * math.sin(math.radians(t)))
    def bowl(a, b, t0, t1, w, s, tail, n=17): # half of the ring-shaped housing: outside, back along the inside
        T = np.linspace(t0, t1, n); o = [e(a, b, t, s) for t in T] + tail; i = [e(a - w, b - w, t, s) for t in T][::-1]; return o + i
    pr = bowl(44, 43, 0, 148, 3.6, -1, [(40, -727), (22, -733), (19.05, -738), (19.05, -778), (17.2, -778), (17.2, -735), (20, -729.6), (38, -723.4)]); put('tr_conv_pump', turn(pr if poly_ccw(pr) else pr[::-1], 72, 'steel_dark')); put('tr_conv_cover', turn([(0, -611), (18, -611), (20, -613), (126, -613), (140, -619), (144.6, -628), (144.6, -684), (141, -684), (141, -629), (137.6, -622), (125, -616.6), (0, -616.6)][::-1], 72, 'steel_dark'), *[rbox((118 * math.cos(a), 118 * math.sin(a), -609.4), (26, 26, 7.6), 2, 1, 'steel_dark', rot(Z_, math.degrees(a))) for a in np.radians(range(0, 360, 60))])
    pr = bowl(39, 37, 5, 148, 2.4, 1, [(40, -641), (26, -640), (17.5, -640), (17.5, -632), (11.8, -632), (11.8, -664), (17.5, -664), (17.5, -645), (27, -643.6), (40, -644.6)]); put('tr_turbine', turn(pr if poly_ccw(pr) else pr[::-1], 72, 'drum'))
    # blades: thin curved plates between housing and core
    def blades(name, n, s, a0, b0, a1, b1, t0, t1, lean, mat):
        T = np.linspace(t0, t1, 8); out_, in_ = np.array([e(a1, b1, t, s) for t in T]), np.array([e(a0, b0, t, s) for t in T]); ph = np.radians(lean) * (T - T.mean()) / (t1 - t0); ms = []
        for i in range(n):
            V = [];
            for w in (-.55, .55):
                for ring in (out_, in_): a = 2 * pi * i / n + ph + w / ring[:, 0]; V.append(np.column_stack([ring[:, 0] * np.cos(a), ring[:, 0] * np.sin(a), ring[:, 1]]))
            k = len(T); F = []; idx = [0, k, 3 * k, 2 * k]
            for g in range(4): p_, q_ = idx[g], idx[(g + 1) % 4]; j = np.arange(k - 1); F += [np.stack([p_ + j, q_ + j, q_ + j + 1], 1), np.stack([p_ + j, q_ + j + 1, p_ + j + 1], 1)]
            F += [np.array([[idx[0], idx[2], idx[1]], [idx[0], idx[3], idx[2]], [idx[0] + k - 1, idx[1] + k - 1, idx[2] + k - 1], [idx[0] + k - 1, idx[2] + k - 1, idx[3] + k - 1]])]; m = M(np.concatenate(V), np.concatenate(F), mat, 30); m.f = m.f if vol(m) > 0 else m.f[:, ::-1].copy(); ms.append(m)
        put(name, *ms); core = [e(a0, b0, t, s) for t in np.linspace(t0 - 3, t1 + 6, 13)] + [e(a0 - 1.2, b0 - 1.2, t, s) for t in np.linspace(t0 - 3, t1 + 6, 13)[::-1]]; put(name, turn(core if poly_ccw(core) else core[::-1], 60, mat))
    blades('tr_conv_pump', 31, -1, 17, 15, 40.6, 39.6, 4, 138, 26, 'steel'); blades('tr_turbine', 29, 1, 17, 15, 36.8, 34.8, 7, 138, -34, 'gear2')
    # stator on its one-way clutch
    van = []
    for i in range(20):
        a = 2 * pi * i / 20; w = Polygon([(-13, -3.4), (-6, 1.6), (3, 3.6), (12.5, 2), (13, 3.2), (3, 6.4), (-7, 5), (-13.6, -1.8)]).buffer(-.3).buffer(.3, 2); van.append(plate(w, 58, 83.5, 0, 'alu', tol=.05).x(np.stack([-A(*Z_), A(-math.sin(a), math.cos(a), 0), A(math.cos(a), math.sin(a), 0)], 1), (0, 0, ZM)))
    van = [m if vol(m) > 0 else m.flip() for m in van]; put('tr_stator', *van, ring_(33, 59, ZM - 11, ZM + 11, 'cast_alu', 56, 1.5), ring_(82.6, 85, ZM - 12, ZM + 12, 'cast_alu', 64, .4), ring_(27.6, 33.4, ZM - 12, ZM + 12, 'steel', 44, .5)); put('tr_stator_clutch', ring_(16.8, 22, ZM - 13, ZM + 13, 'steel_dark', 40, .5), *[cyl((24.8 * math.cos(a), 24.8 * math.sin(a), ZM - 10), (24.8 * math.cos(a), 24.8 * math.sin(a), ZM + 10), 2.7, .3, 10, 'chrome') for a in np.arange(12) * pi / 6])
    # lock-up clutch: piston with its lining and the springs that soften it
    put('tr_lockup', turn([(20, -626), (112, -626), (118, -622.4), (136, -622.4), (136, -626), (119.5, -626), (113.5, -629.6), (20, -629.6)][::-1], 72, 'drum'), ring_(119, 135.4, -622.4, -619.6, 'friction', 72, .2), ring_(17.7, 24, -642, -625, 'steel', 40)); w = 13
    for i in range(10): a = 2 * pi * i / 10; u, v = A(math.cos(a), math.sin(a), 0), A(-math.sin(a), math.cos(a), 0); put('tr_lockup', spring(u * 82 - v * 17 + A(0, 0, -637), u * 82 + v * 17 + A(0, 0, -637), 5, 1.1, 6, 6, 12, 'steel_dark'))
    put('tr_lockup', turn([(17.7, -642), (90, -642), (90, -643.2), (17.7, -643.2)][::-1], 72, 'steel_dark'))
    P['tr_flexplate'] = [m.copy() for m in engine_in.P['in_flexplate']]
def poly_ccw(p): return Polygon(p).exterior.is_ccw
def vol(m): v = m.v - m.mid; return np.einsum('ij,ij->i', v[m.f[:, 0]], np.cross(v[m.f[:, 1]], v[m.f[:, 2]])).sum()


# ------------------------------------------------------------------ oil pump: a gear in a gear, driven by the converter's hub
NI, NO, MP = 19, 23, 3.1; EC = (NO - NI) * MP / 2
def pump():
    body = disc(117, 96); hole = disc(19.7, 40); bolts = [Point(*pol_(a, 104)).buffer(4.4, 5) for a in np.radians(range(18, 378, 36))]; pocket = Point(0, -EC).buffer(45.2, 32); lo, hi = NI * MP / 2 + MP + .5, NO * MP / 2 - MP - .5; moon = Point(0, -EC).buffer(hi, 32).difference(disc(lo, 64)).intersection(sbox(-60, -80, 60, -lo * .25)).buffer(-.6).buffer(.6, 3)
    put('tr_pump_body', plate(body.difference(hole), -766, -758, 1, 'cast_iron'), plate(unary_union([body.difference(pocket), moon]), -776.4, -766, 0, 'cast_iron')); put('tr_pump_cover', plate(disc(113, 96).difference(disc(12.6, 32)), -795, -776.6, 1.2, 'cast_alu2'), ring_(12.6, 26.6, -824, -794, 'steel_dark', 40), ring_(12.6, 16.6, -777, -664, 'steel_dark', 36), *[bolt((*b.centroid.coords[0], -795), (0, 0, -1), 10) for b in bolts], *[ring_(26, 27.9, z - 1, z + 1, 'black_plastic', 40, .1) for z in (-800, -809, -817)])
    put('tr_pump_gear', cog(NI, MP, -776, -766.4, 0, inner=disc(19.1, 40), start=90, mat='gear', slices=2)); put('tr_pump_ring', cog(NO, MP, -776, -766.4, 0, True, outer=disc(44.9, 80), start=90, mat='gear2', slices=2).t(0, -EC, 0))


# ------------------------------------------------------------------ parking pawl, valve body, strainer
PAWL = (-86, 34)
def hydraulics():
    p = A(*PAWL); w = Polygon([(-94, 40), (-80, 44), (-70, 22), (-65, 8), (-54.6, 6), (-54, -5), (-66, -8), (-72, -24), (-80, -26), (-86, 0)]).buffer(-2.5).buffer(2.5, 4); w = shapely.affinity.rotate(w, -18, origin=PAWL)          # drawn clear of the gear, P turns it in
    put('tr_pawl', plate(w, -1155, -1133, 1.4, 'forged'), cyl((*p, -1162), (*p, -1126), 6, .8, 18, 'steel')); put('tr_pawl_rod', cyl((-88, -24, -1144), (-88, -24, -1040), 4, .6, 14, 'steel'), cone((-88, -24, -1146), (-88, -24, -1130), 4, 9, 18, 'steel'), cyl((-88, -24, -1130), (-88, -24, -1118), 9, .8, 18, 'steel'))
    zc = -1033; up = sdf.box((-4, -122, zc + 6), (196, 18, 300), 4); lo = sdf.box((-4, -142, zc + 14), (188, 17, 268), 4); rng = np.random.default_rng(4); cuts = []
    for k in range(17): # oil channels, open downwards
        x, z = rng.uniform(-78, 70), zc + rng.uniform(-104, 122); pts = [(x, -151, z)]
        for _ in range(3): d = rng.integers(0, 2); L = rng.uniform(22, 62) * rng.choice((-1, 1)); x, z = (float(np.clip(x + L, -86, 78)), z) if d else (x, float(np.clip(z + L, zc - 112, zc + 140))); pts.append((x, -151, z))
        cuts.append(sdf.path(pts, 3.6))
    put('tr_valve_body', sdf.skin(sdf.D(1, up, *[sdf.path([(-80 + 22 * i, -112, zc - 120), (-80 + 22 * i, -112, zc + 60 + 9 * (i % 3) * 5)], 3.4) for i in range(8)]), 3, 9000, 'cast_alu', 45), sdf.skin(sdf.D(1, lo, *cuts), 2.6, 16000, 'cast_alu', 45), rbox((-4, -132.4, zc + 10), (198, 1.6, 296), .3, 0, 'brass'), *[bolt((x, -150.5, z + zc), (0, -1, 0), 10) for x, z in ((-90, -104), (82, -104), (-90, 40), (82, 40), (-90, 138), (82, 138), (-20, -112), (30, 60))])
    # solenoids: four big ones that each feed a clutch circuit, two for line and lock-up pressure, a small one to switch
    def sol(x, z, r, L, d=1, y=-138): put('tr_solenoids', cyl((x, y, z), (x + d * L * .45, y, z), r * .72, .8, 20, 'steel'), cyl((x + d * L * .45, y, z), (x + d * L, y, z), r, 1.4, 24, 'steel_dark'), rbox((x + d * L * .82, y - r * .4, z), (12, r * 1.6, 12), 2, 1, 'connector'))
    for z in (-86, -50, -14, 22): sol(88, zc + z, 11.5, 40)
    for z in (62, 98): sol(88, zc + z, 10.5, 40)
    sol(-96, zc + 70, 8.5, 34, -1); put('tr_solenoids', tube(spline([(119, -146, zc - 90), (122, -148, zc - 20), (121, -148, zc + 60), (112, -142, zc + 130), (112, -100, zc + 176)], 8), 3.4, 8, 'black_plastic'))
    put('tr_strainer', sdf.skin(sdf.U(5, sdf.box((-22, -161, zc - 22), (132, 17, 190), 7), sdf.cyl((-22, -152, zc + 40), (-22, -130, zc + 40), 15, 2), sdf.cyl((-10, -174, zc - 70), (-10, -160, zc - 70), 22, 2)), 3, 4000, 'black_plastic', 45), lathe([(0, 0), (19, 0), (19, .8), (0, .8)], (-10, -174.4, zc - 70), (0, -1, 0), 26, 'steel_dark'))


# ------------------------------------------------------------------ housings
def castings():
    lugs = lambda r, w, n, z0, z1: [sdf.box((r * math.cos(a), r * math.sin(a), (z0 + z1) / 2), (14, w, abs(z1 - z0)), 1, rot(Z_, math.degrees(a))) for a in (np.arange(n) + .5) * 2 * pi / n]
    main = sdf.D(1.5, sdf.cyl((0, 0, -1038), (0, 0, -912), 98.5, 2), *lugs(99, 13, 20, -1040, -911)); rear = sdf.D(1.5, sdf.cyl((0, 0, -1133), (0, 0, -1030), 79.5, 2), *lugs(80, 9.4, 24, -1135, -1030))
    holes = [sdf.cone((0, 0, ZB + 12), (0, -2, -757), 188, 137), sdf.cyl((0, 0, -797), (0, 0, -740), 118, 1), sdf.cyl((0, 0, -914), (0, 0, -790), 105, 3), main, rear, sdf.cyl((0, 0, -1161), (0, 0, -1130), 92, 3), sdf.box((-84, 6, -1145), (62, 92, 32), 5), sdf.cone((0, 0, -1340), (0, 0, -1178), 80, 93, 6), sdf.D(2, sdf.D(2, sdf.cyl((0, -2, -1128), (0, -2, -1044), 97, 4), sdf.cyl((0, 0, -1200), (0, 0, -1000), 89, 0)), *[sdf.box((0, 0, -1086), (8, 240, 120), 2, rot(Z_, a)) for a in range(15, 180, 30)]), sdf.cyl((0, 0, -1400), (0, 0, -1150), 41, 1), sdf.cyl((0, 0, -1400), (0, 0, -1320), 60, 2), sdf.box((0, -128, -1033), (238, 36, 374), 8), sdf.box((0, -112, -1033), (120, 24, 330), 6), sdf.cyl((-90, -24, -1150), (-90, -24, -1030), 11, 1)]
    put('tr_case', sdf.skin(sdf.D(2.4, out.solid_case(), *holes), 3.2, 46000, 'cast_alu2', 60, snap=3, agg=6, crumbs=600), *[bolt((x, y, ZB - 34), (0, 0, -1), 14) for x, y in out.BELL])
    put('tr_bearing', ring_(20.7, 26, -1174, -1162, 'steel', 44), ring_(35, 41, -1174, -1162, 'steel', 48), *[ball((30.5 * math.cos(a), 30.5 * math.sin(a), -1168), 4.6, 12, 'chrome') for a in np.arange(12) * pi / 6])
    # pistons that press the brakes together, in the case
    put('tr_brake_piston_1', turn([(74, -918), (95, -918), (95, -936), (85, -936), (85, -926), (74, -926)][::-1], 64, 'cast_alu2')); put('tr_brake_piston_3', turn([(70, -971), (95, -971), (95, -989), (76, -989), (76, -980), (70, -980)][::-1], 64, 'cast_alu2')); put('tr_brake_piston_2', turn([(63, -1133.6), (77, -1133.6), (77, -1150), (56, -1150), (56, -1143), (63, -1143)], 60, 'cast_alu2'))
    pan = [m for m in out.P['trans_pan']]; P['tr_pan'] = [tray(pan[0], 1.8), *pan[1:]]; g = Polygon(rrect(280, 392, 30, 6)); put('tr_pan', flat(shapely.affinity.translate(g.buffer(-.6).difference(Polygon(rrect(236, 350, 24, 6))), 0, (ZT0 + ZT1) / 2 - 8), -128.6, -125.6, mat='gasket', b=.3))
    for n in ('trans_drain', 'trans_overflow'): P.put('tr_pan', *out.P[n])


# taken apart along the shaft, from front to back: what stays together, and the room it needs there (z from, to)
ROW = [('tr_flexplate', -612, -591), ('tr_conv_cover', -684, -606), ('tr_lockup', -643, -620), ('tr_turbine', -681, -632), ('tr_stator tr_stator_clutch', -695, -668), ('tr_conv_pump', -778, -682), ('tr_pump_body', -776, -758), ('tr_pump_gear tr_pump_ring', -776, -766), ('tr_pump_cover', -824, -776),
       ('tr_input_shaft', -828, -752), ('tr_C2_drum', -904, -806), ('tr_C2_piston', -859, -833), ('tr_C1_drum', -884, -827), ('tr_C1_piston', -868, -834), ('tr_C1_discs tr_C1_plates', -873, -845), ('tr_C1_hub', -884, -842), ('tr_C2_discs tr_C2_plates', -889, -860), ('tr_C2_hub', -935, -858),
       ('tr_sun_shell', -960, -901), ('tr_sun_f', -1023, -989), ('tr_brake_piston_1', -936, -918), ('tr_B1_discs tr_B1_plates', -966, -938), ('tr_B1_hub', -989, -936), ('tr_carrier_f tr_planet_f', -1029, -985), ('tr_ring_f', -1030, -990), ('tr_brake_piston_3', -989, -971), ('tr_B3_discs tr_B3_plates', -1013, -991), ('tr_ring_c', -1075, -1029),
       ('tr_mid_shaft', -1128, -1000), ('tr_sun_c', -1064, -1039), ('tr_carrier_c tr_planet_c', -1070, -1036), ('tr_F1', -1073, -1042), ('tr_F1_inner tr_ring_r', -1130, -1040), ('tr_B2_discs tr_B2_plates', -1130, -1097), ('tr_brake_piston_2', -1150, -1133), ('tr_sun_r', -1121, -1092), ('tr_carrier_r tr_planet_r', -1128, -1088), ('tr_output tr_park_gear tr_pawl tr_pawl_rod', -1300, -1129), ('tr_case tr_bearing', -1354, -594)]
def apart(gap=17):
    """how far each goes, in 10 cm, and between which places of the slider: what sits farther out goes first"""
    out_ = {}; z, to = 0, []
    for names, a, b in ROW: to.append(z - b); z -= b - a + gap
    keep = [n for n, *_ in ROW].index('tr_ring_f'); mid = to[keep]          # this one stays where it is
    for i, ((names, a, b), t) in enumerate(zip(ROW, to)):
        far = abs(i - keep) / (keep if i < keep else len(ROW) - 1 - keep); t0 = .5 * (1 - far)
        for n in names.split(): out_[n] = [-.7 if 'pawl' in n else 0, 0, round((t - mid) / 100, 3), round(t0, 3), round(t0 + .5, 3)]
    for n, y in (('tr_pan', -4.6), ('tr_strainer', -3.3), ('tr_solenoids', -2.2), ('tr_valve_body', -2.2)): out_[n] = [0, y, out_['tr_case'][2], 0, .5]
    return out_


# the way of the drive, as places (r, z) from the shaft outwards. It lies in the plane of the cut, on both sides of the shaft
WAY = dict(engine=[(20, -600), (112, -604), (134, -614), (142.5, -640), (142.5, -688), (132, -708), (118, -712), (112, -696), (116, -668), (118, -656), (96, -646), (58, -643), (14, -640), (5, -648), (5, -800)],
           c1=[(5, -800), (6, -814), (22, -822), (40, -829), (58, -830), (65, -842), (65, -858), (57, -860), (46, -860), (44, -878), (24, -882), (5, -886), (5, -930)], c2=[(5, -800), (12, -812), (34, -808), (62, -808), (68, -827), (87, -830), (87, -874), (78, -875), (69, -875), (66, -897), (30, -898), (21, -906), (21, -1034), (34.7, -1040)],
           shell=[(5, -800), (12, -812), (34, -808), (62, -808), (68, -827), (87, -830), (87, -900), (64, -906), (32, -930), (27.5, -940), (27.5, -990), (31, -1007), (44, -1007), (44, -1026), (50, -1032), (52.5, -1040), (50, -1052), (34.7, -1052)],
           sun_r=[(5, -930), (5, -1104), (15, -1107), (36.3, -1107)], sun_c=[(5, -930), (5, -1049), (15, -1052), (34.7, -1052)], carrier=[(34.7, -1052), (34.7, -1068), (38, -1076), (42, -1084), (58, -1086), (57, -1107), (36.3, -1107)], ring=[(34.7, -1040), (34.7, -1068), (38, -1076), (42, -1084), (58, -1086), (57, -1107), (36.3, -1107)],
           back=[(34.7, -1052), (17, -1052), (5, -1058), (5, -1104), (15, -1107), (36.3, -1107)], planets=[(34.7, -1040), (34.7, -1052)], end=[(36.3, -1107), (36.3, -1127), (16, -1132), (5, -1140), (5, -1340)], drum1=[(5, -800), (6, -814), (22, -822), (40, -829), (58, -830), (65, -842), (65, -870)], drum2=[(5, -800), (12, -812), (34, -808), (62, -808), (68, -827), (87, -830), (87, -896)])
DRIVE = {'1': ['engine', 'c1 sun_r end'], '2': ['engine', 'c1', 'sun_r end', 'sun_c carrier'], '3': ['engine', 'c1', 'sun_r end', 'sun_c carrier', 'shell'], '4': ['engine', 'c1 sun_r end', 'c2 ring'], '5': ['engine', 'c2 ring end', 'shell back'], '6': ['engine', 'c2 ring end', 'planets back'], 'R': ['engine', 'shell back end'], 'P': ['engine', 'drum1', 'drum2'], 'N': ['engine', 'drum1', 'drum2']}
def flows():
    """what runs through the transmission: the drive, gear by gear, and the fluid. on: only in these gears. flat: places (r, z) in the plane of the cut"""
    h = lambda p: [[round(float(x) / 100, 4) for x in q] for q in p]; both = {}
    for g, ways in DRIVE.items():
        for w in ways:
            p = []
            for part in w.split(): p += [q for q in WAY[part] if not p or q != p[-1]]
            both.setdefault(tuple(p), []).append(g)
    power = [dict(p=h(rounded(p, 7)), flat=1, on=g) for p, g in both.items()]; shut = lambda k: [g for g, l in RIG['gears'].items() if k in l]; zc = -1033; f = []; way = lambda p, **o: f.append(dict(p=h(spline(p, 6)), **o))
    way([(-10, -188, -1103), (-10, -172, -1103), (-16, -160, -1050), (-22, -150, -993), (-24, -128, -985), (-34, -116, -900), (-38, -104, -806), (-38, -60, -786), (-34, -20, -771)]); way([(34, -20, -771), (40, -60, -786), (44, -104, -806), (44, -118, -880), (40, -124, -960), (20, -126, -1040), (-30, -126, -1090)])
    way([(20, -122, -900), (18, -104, -806), (12, -40, -800), (6, -14.4, -790), (6, -14.4, -720), (6, -14.6, -668), (14, -34, -664), (22, -52, -668)])
    for a in np.radians(range(0, 360, 45)): c, s = math.cos(a), math.sin(a); f.append(dict(p=h([((RT + 27 * math.cos(t)) * c, (RT + 27 * math.cos(t)) * s, ZM - 26 * math.sin(t)) for t in np.linspace(0, 2 * pi, 33)[:-1]]), loop=1))
    way([(60, -122, -930), (52, -104, -812), (30, -30, -806), (24, -14, -816), (34, -12, -830), (46, -10, -832)], on=shut('C1')); way([(70, -122, -940), (66, -104, -822), (40, -34, -808), (52, -20, -818), (74, -18, -826), (76, -16, -834)], on=shut('C2'))
    way([(-50, -124, -960), (-58, -106, -940), (-62, -76, -926), (-58, -62, -922)], on=shut('B1')); way([(-50, -124, -1000), (-60, -108, -990), (-66, -70, -976), (-60, -56, -974)], on=shut('B3')); way([(-40, -124, -1110), (-50, -108, -1140), (-52, -64, -1147), (-46, -44, -1146)], on=shut('B2'))
    return dict(power=dict(hue=0x1fd17a, size=.075, gap=.3, pace=4.2, lines=power), fluid=dict(hue=0xff5470, size=.06, gap=.24, pace=2.6, lines=f))
def rounded(p, r):
    """a line through these places with its corners rounded"""
    p = [np.array(q, float) for q in p]; o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, v = b - a, c - b; e = min(r, .45 * np.linalg.norm(u), .45 * np.linalg.norm(v)); s, t = b - unit(u) * e, b + unit(v) * e; o += [(1 - k) ** 2 * s + 2 * k * (1 - k) * b + k * k * t for k in np.linspace(0, 1, 4)]
    return o + [p[-1]]


def rig():
    turn_ = {}
    for member, names in dict(engine='tr_flexplate tr_conv_cover tr_conv_pump tr_pump_gear', stator='tr_stator', input='tr_turbine tr_lockup tr_input_shaft tr_C1_drum tr_C1_piston tr_C2_drum tr_C2_piston tr_sun_shell tr_sun_f tr_C1_plates tr_C2_plates', ringF='tr_ring_f tr_B3_discs', carrierF='tr_carrier_f tr_B1_hub tr_B1_discs tr_ring_c', carrierC='tr_C2_hub tr_C2_discs tr_carrier_c tr_ring_r tr_F1_inner tr_B2_discs', suns='tr_mid_shaft tr_C1_hub tr_C1_discs tr_sun_c tr_sun_r', output='tr_carrier_r tr_park_gear tr_output').items():
        for n in names.split(): assert n in P, n; turn_[n] = member
    RIG.update(kind='planetary', turn=turn_, sets=[dict(kit='tr_planet_' + k, sun=s, ring=r, carrier=c, teeth=[q['sun'], q['planet'], q['ring']], R=q['R'] / 100, z=q['c'] / 100, start=[round(phase(q, i), 3) for i in range(4)]) for (k, q), (s, r, c) in zip(SETS.items(), (('input', 'ringF', 'carrierF'), ('suns', 'carrierF', 'carrierC'), ('suns', 'carrierC', 'output')))],
               pump=dict(node='tr_pump_ring', at=[0, -EC / 100], ratio=NI / NO), pawl=dict(node='tr_pawl', at=[v / 100 for v in PAWL], deg=-24, teeth=12, gap=19.5), packs={k: [f'tr_{k}_discs', f'tr_{k}_plates'] for k in PACK} | {'F1': ['tr_F1']},
               # joins: a clutch joins two members, a brake holds one. idle: what stands still when nothing is closed. gears: what is closed in each
               joins=dict(C1=['input', 'suns'], C2=['input', 'carrierC'], B1=['carrierF'], B2=['carrierC'], B3=['ringF'], F1=['carrierC']), idle=['output', 'carrierC'], gears={'P': [], 'R': ['B2', 'B3'], 'N': [], '1': ['C1', 'F1'], '2': ['C1', 'B1'], '3': ['C1', 'B3'], '4': ['C1', 'C2'], '5': ['C2', 'B3'], '6': ['C2', 'B1']},
               # what is cut together. `whole` closes again on the way to the end, when only the housings are gone
               cut={'alu': ['tr_case', 'tr_pump_cover'], 'iron': ['tr_pan', 'tr_pump_body', 'tr_bearing', 'tr_brake_piston_1', 'tr_brake_piston_2', 'tr_brake_piston_3'], 'steel': 'tr_flexplate tr_conv_cover tr_conv_pump tr_turbine tr_stator tr_stator_clutch tr_lockup tr_C1_drum tr_C1_piston tr_C2_drum tr_C2_piston tr_sun_shell tr_C1_hub tr_C2_hub tr_B1_hub tr_ring_f tr_ring_c tr_ring_r tr_F1_inner'.split()} | {k: [f'tr_{k}_discs', f'tr_{k}_plates'] for k in PACK} | {'F1': ['tr_F1']}, whole=['steel', *PACK, 'F1'],
               clear=[['tr_case', 'tr_pan'], ['tr_pump_body', 'tr_pump_cover', 'tr_bearing', 'tr_brake_piston_1', 'tr_brake_piston_2', 'tr_brake_piston_3', 'tr_conv_cover', 'tr_conv_pump', 'tr_flexplate'], ['tr_C2_drum', 'tr_C2_piston', 'tr_C1_drum', 'tr_C1_piston', 'tr_sun_shell', 'tr_C2_hub', 'tr_B1_hub', 'tr_ring_f', 'tr_ring_c', 'tr_ring_r', 'tr_F1_inner']],
               apart=apart())
    RIG['flow'] = flows(); seal(P, RIG); assert not [n for n in RIG['apart'] if n not in P and n not in KIT], [n for n in RIG['apart'] if n not in P and n not in KIT]


planets(); packs(); shafts(); gears(); converter(); pump(); hydraulics(); castings(); rig()
if __name__ == '__main__': print(P.tris(), KIT.tris(), {k: sum(len(m.f) for m in v) for k, v in {**P, **KIT}.items()})
