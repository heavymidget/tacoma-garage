"""Inside the engine, for the view "Look inside": the castings of engine.py made hollow, and everything that moves in them. Engine space, like engine.py.
Sizes are Toyota's for the 2GR-FKS where the service data gives them. What is estimated is listed in BUILDING.md.

P holds parts that stay or turn as a whole, KIT shapes that are there several times (each in a system of its own), RIG how all of it moves.
Angles are in degrees from `up` towards the driver's side, the way the crankshaft turns."""
from geo import *
from dims import *
import sdf, engine as out, bay
from engine import BANK, B, ends, ZF, Z0, ZR_, RAIL

P, KIT, RIG = Parts(), Parts(), {'at': [0, CY / 100, PZ / 100], 'tilt': TILT}
def put(name, *ms): P.put(name, *[eng(q) for m in ms for q in (m if isinstance(m, (list, tuple)) else [m])])
def kit(name, *ms): KIT.put(name, *ms)
def loc(s): return BANK(s) @ np.diag([s, 1., 1.])                    # a bank's own axes: out towards the exhaust, up along the cylinders, forward
def Q(s, e, v, z): return B(s, s * e, v, z)                         # e: across the bank, + is the exhaust side
def grow(a, t): return sdf.S(lambda p: a.f(p) - np.float32(t), a.lo - t, a.hi + t)
def half(at, n):                                                     # everything below a plane
    at, n = A(at).astype(np.float32), unit(A(n)).astype(np.float32); return sdf.S(lambda p: (p - at) @ n, A(-1e5, -1e5, -1e5), A(1e5, 1e5, 1e5))
def onto(a, s, z): return (a if s > 0 else a.mir()).r((0, 0, 1), -30 * s).t(0, 0, z)          # a solid in a bank's own axes -> engine
def disc(r, n=48): return Point(0, 0).buffer(r, n // 4)

BANKS = (1, -1); FIRST = {1: CYL[2], -1: CYL[1]}; ROWS = (0, -PITCH, -2 * PITCH)          # +1: driver's bank with cylinders 2, 4, 6
MAIN = [(CYL[1] + CYL[2]) / 2 + PITCH / 2 - PITCH * i for i in range(4)]                       # middles of the four main bearings
CR = STROKE / 2
# ------------------------------------------------------------------ valves: angle, middle of the face (across, along), length, head, lift, half the distance between the pair
LEAN = 10.5; SN, CS = math.sin(math.radians(LEAN)), math.cos(math.radians(LEAN))
VALVE = {'in': dict(sign=-1, face=(-20, 230), L=105.85, r=19, lift=10.9, dz=19.8, mid=479, half=126), 'ex': dict(sign=1, face=(19.2, 225.6), L=110.4, r=16, lift=10.7, dz=17, mid=248, half=122)}
for k, q in VALVE.items():
    g = q['sign']; q['d'] = A(g * SN, CS); q['tip'] = A(q['face']) + q['d'] * q['L']; q['seat'] = A(q['face']) + q['d'] * (q['L'] - 44); q['piv'] = q['tip'] + A(g * 35.7, -4.1); q['cam'] = A(g * CAM[0], CAM[1])
ARM = math.hypot(35.7, 4.1); ROLL = 22.5; RR = 9.5                          # rocker: ball to valve tip, ball to roller; radius of the roller
YR = 2.0
def lift(k, x): x = np.clip(np.abs(x) / VALVE[k]['half'], 0, 1); return VALVE[k]['lift'] * np.cos(pi / 2 * x) ** 2          # x: crank degrees from the middle of the opening


# ------------------------------------------------------------------ crankshaft, rods, pistons
ORDER = {1: 0, 2: 1, 3: 2, 4: 3, 5: 4, 6: 5}
def pin(n): return (30 if n % 2 == 0 else -30) - 120 * ORDER[n]          # where a crank pin stands when cylinder 1 fires
def pol(a, r): t = math.radians(a); return A(math.sin(t) * r, math.cos(t) * r)
def crank():
    J, PW = 30.5, 10.4; ms = []
    for i, z in enumerate(MAIN): ms.append(cyl((0, 0, z - 11), (0, 0, z + 11), J, 1.2, 40, 'steel', crease=40))
    for n, z in CYL.items(): x, y = pol(pin(n), CR); ms.append(cyl((x, y, z - PW - 1), (x, y, z + PW + 1), 26.5, 1.2, 36, 'steel'))
    def web(z0, z1, pins, heavy=0, R=77, wide=62):
        ps = [Point(*pol(a, CR)).buffer(35, 12) for a in pins] + [Point(0, 0).buffer(39, 14)]; o = unary_union(ps).convex_hull
        if heavy:
            a = pol(sum_dir(pins) + 180, 1); t = math.degrees(math.atan2(a[0], a[1])); sec = Polygon([(0, 0)] + [tuple(pol(t + q, R)) for q in np.linspace(-wide * heavy, wide * heavy, 25)]).buffer(-5).buffer(5, 6); o = unary_union([o, sec]).buffer(5, 6).buffer(-5, join_style=1)
        return plate(o.simplify(.12), z0, z1, 2.2, 'forged', crease=34, nb=2)
    def sum_dir(pins): v = sum(pol(a, 1) for a in pins); return math.degrees(math.atan2(v[0], v[1]))
    for i in range(3):
        a, b = 2 * i + 1, 2 * i + 2; za, zb = CYL[a], CYL[b]; pa, pb = pin(a), pin(b); both = [pa, pb]
        for (z0, z1), ps, near in (((za + PW, MAIN[i] - 10.6), [pa], a), ((zb + PW, za - PW), both, 0), ((MAIN[i + 1] + 10.6, zb - PW), [pb], b)):
            h = {(0, a): 1, (0, b): .8, (1, 0): 1.1, (2, a): .8, (2, b): 1}.get((i, near), 0); ms.append(web(z0, z1, ps))          # h: how big the balance weight on this web is
            if h: ms.append(web(z0 + .3, z1 - .3, both, h))
    # nose with key, sprocket seat and flats for the oil pump; flange for the drive plate
    ms += [lathe([(0, MAIN[0] + 10), (33, MAIN[0] + 10), (33, MAIN[0] + 14), (25, MAIN[0] + 16), (25, -96), (22, -94), (22, -52), (19, -50), (19, -14), (17.5, -12), (8, -12), (8, -40), (0, -40)], n=40, mat='steel'), rbox((0, 25, -118), (6, 5, 34), 1, 1, 'steel_dark')]
    ms += [lathe([(0, MAIN[3] - 10), (36, MAIN[3] - 10), (36, MAIN[3] - 26), (48, MAIN[3] - 32), (48, ZR_ + 12), (46, ZR_ + 10), (14, ZR_ + 10), (14, ZR_ + 24), (0, ZR_ + 24)][::-1], n=48, mat='steel')]
    put('in_crankshaft', *ms)
    # drive plate with the starter's ring gear, bolted to the flange
    t = np.arange(129 * 4) * 2 * pi / (129 * 4); r = np.where(np.isin(np.arange(129 * 4) % 4, (0, 1)), 149.5, 144.5); gear_ = Polygon(np.stack([r * np.cos(t), r * np.sin(t)], 1)).difference(disc(132)); hub = disc(133).difference(unary_union([Point(98 * math.cos(a), 98 * math.sin(a)).buffer(19, 8) for a in np.radians(range(30, 390, 60))] + [Point(118 * math.cos(a), 118 * math.sin(a)).buffer(5.5, 5) for a in np.radians(range(0, 360, 60))]))
    put('in_flexplate', plate(gear_, ZR_ - 2, ZR_ + 8, 0, 'steel_dark', tol=0, crease=25), plate(hub.difference(disc(14)), ZR_ + 1.5, ZR_ + 5, .5, 'steel'), plate(disc(52).difference(disc(14)), ZR_ + 5, ZR_ + 8.5, .8, 'steel'), plate(disc(46).difference(disc(20)), ZR_ - 2, ZR_ + 1.5, .8, 'steel_dark'), *[bolt((34 * math.cos(a), 34 * math.sin(a), ZR_ - 2), (0, 0, -1), 14) for a in np.radians(range(0, 360, 45))])


def rod():
    big, small = 36, 15.6; H, h = 10.2, 9.4
    beam = Polygon([(-14.5, 22), (14.5, 22), (10.5, ROD - 12), (-10.5, ROD - 12)]); ears = [sbox(-46, -15, -26, 17), sbox(26, -15, 46, 17)]
    o = unary_union([disc(big), Point(0, ROD).buffer(small, 10), beam, *[e.buffer(-4).buffer(4, 4) for e in ears]]).buffer(7, 6).buffer(-7, 6); o = o.difference(disc(28)).difference(Point(0, ROD).buffer(11, 10))
    pocket = Polygon([(-9.6, 42), (9.6, 42), (6, ROD - 19), (-6, ROD - 19)]).buffer(-2.5).buffer(2.5, 5); up, dn = sbox(-99, .15, 99, 999), sbox(-99, -99, 99, -.15)
    rim = o.intersection(up).difference(pocket).difference(sbox(-60, ROD - 24, 60, ROD + 60))
    kit('in_rod', plate(rim, -H, H, 1.3, 'forged'), plate(pocket.buffer(1), -2.6, 2.6, .2, 'forged'), plate(o.intersection(sbox(-60, ROD - 24.1, 60, ROD + 60)), -h, h, 1.2, 'forged'), plate(o.intersection(dn), -H, H, 1.3, 'forged'), *[bolt((x, -15, 0), (0, -1, 0), 10, 8, True, 6, 8) for x in (-36, 36)])
    kit('in_rod_bearing', lathe([(26.7, -9.6), (28.1, -9.6), (28.1, 9.6), (26.7, 9.6), (26.7, -9.6)], n=40, mat='zinc'))


def piston():
    r = 46.5; ring_y = (25.6, 20.4, 14.6)
    b = sdf.cyl((0, -18, 0), (0, 32, 0), r, .8); b = sdf.D(1.5, b, sdf.cyl((0, -40, 0), (0, 23.5, 0), 40.5, 6), *[sdf.box((0, -16, s * 47), (120, 44, 34), 6) for s in (1, -1)], *[sdf.box((sx * 48, -22, sz * 30), (30, 22, 20), 6) for sx in (1, -1) for sz in (1, -1)])
    b = sdf.U(3, b, *[sdf.cyl((0, 0, s * 12.5), (0, 0, s * 30.5), 16.2, 1.5) for s in (1, -1)], *[sdf.box((x, 13, 0), (5, 18, 62), 2) for x in (-12, 12)]); b = sdf.D(.6, b, sdf.cyl((0, 0, -60), (0, 0, 60), 11, 0), sdf.box((0, 0, 0), (60, 50, 24.6), 3))
    cut = [sdf.cone((0, 30.6, 0), (0, 36, 0), 21, 30, 1)]
    for k in ('in', 'ex'):
        q = VALVE[k]
        for z in (-q['dz'], q['dz']): f = A(q['face'][0], 32 + 1.2 + (.2 if k == 'in' else -.4), z); d = A(q['d'][0], q['d'][1], 0); cut.append(sdf.cyl(f - d * 3.2, f + d * 30, q['r'] + 1.6, .6))
    b = sdf.D(.8, b, *cut); kit('in_piston', sdf.skin(b, 1.7, 7000, 'alu', 36))
    kit('in_piston_rings', *[lathe([(42, y - w), (47.15, y - w), (47.15, y + w), (42, y + w), (42, y - w)], (0, 0, 0), (0, 1, 0), 56, 'iron_dark') for y, w in zip(ring_y, (.75, .75, 1.3))])
    kit('in_piston_pin', lathe([(6.5, -29.5), (10.2, -29.5), (11, -28.7), (11, 28.7), (10.2, 29.5), (6.5, 29.5), (6.5, -29.5)], n=28, mat='steel'))


# ------------------------------------------------------------------ valve gear
def valves():
    for k, q in VALVE.items():
        R, L = q['r'], q['L']; t = lathe([(0, 0), (R - .8, 0), (R, .8), (R, 1.8), (R - 2, 3.8), (R * .55, 6.4), (R * .32, 11), (4.1, 18), (2.75, 27), (2.75, L - .6), (2.2, L), (0, L)], (0, 0, 0), (0, 1, 0), 28, 'steel', 40)
        kit('in_valve_' + k, t, lathe([(2.6, L - 9), (6.4, L - 9), (7, L - 8), (12.4, L - 8), (12.8, L - 7.2), (12.4, L - 6), (7.4, L - 5.4), (6.6, L - 3), (2.6, L - 3), (2.6, L - 9)], (0, 0, 0), (0, 1, 0), 24, 'steel_dark'))
    kit('in_spring', spring((0, 0, 0), (0, 36, 0), 10.6, 1.75, 6.4, 7, 14, 'steel_dark'))
    # rocker: ball end at 0, valve tip along +x, roller under the camshaft
    side_ = Polygon([(-6.5, -1), (-5, 5), (4, 7), (ROLL - 9, 5.5), (ROLL - 5, 3), (ROLL + 5, 3.6), (ARM - 7, 5.4), (ARM + 3.5, 4.4), (ARM + 4, 1), (ARM - 4, -.4), (ROLL + 7, -5.4), (ROLL - 7, -6), (7, -5)]).buffer(-1).buffer(1, 3)
    kit('in_rocker', *[plate(side_, z0, z0 + 2.3, .4, 'steel') for z0 in (-7.6, 5.3)], sdf.skin(sdf.D(.5, sdf.U(2, sdf.ball((0, 1, 0), 7.6), sdf.box((7, 3, 0), (12, 5, 12), 1.5)), sdf.ball((0, -1.5, 0), 5), sdf.box((0, -9, 0), (20, 8, 20), 0)), 1.1, 700, 'steel'), rbox((ARM - 1, 2.4, 0), (9, 4.6, 12), 1.4, 1, 'steel'), lathe([(3, -4.6), (RR - .5, -4.6), (RR, -4.1), (RR, 4.1), (RR - .5, 4.6), (3, 4.6), (3, -4.6)], (ROLL, YR, 0), (0, 0, 1), 26, 'chrome'), cyl((ROLL, YR, -8.4), (ROLL, YR, 8.4), 3.4, .4, 12, 'steel_dark'))
    kit('in_lash', lathe([(0, -37), (5.4, -37), (6, -36.4), (6, -22), (5.4, -21.4), (5.4, -19.4), (6, -18.8), (6, -8), (5.2, -7), (3.9, -7), (3.9, -3.4), (2.4, -2.6), (4.2, 0), (3.6, 2.4), (0, 4.2)], (0, 0, 0), (0, 1, 0), 20, 'steel'))


def roller_path(k):
    """where the roller is, seen from the camshaft, as the valve opens: x across (exhaust +), y along the bank"""
    q = VALVE[k]; g = q['sign']; X = unit(q['tip'] - q['piv']); Y = A(-X[1], X[0]) * (1 if X[0] > 0 else -1); c0 = X * ROLL + Y * YR
    def at(h): f = math.asin(h / ARM) * g; c, s = math.cos(f), math.sin(f); return q['piv'] + A(c * c0[0] - s * c0[1], s * c0[0] + c * c0[1]) - q['cam']
    return at


def lobe(k):
    """cam outline that keeps touching the roller, and where the roller sits with the valve shut. Drawn as seen from the front on the driver's bank, nose up"""
    at = roller_path(k); a0 = math.atan2(*at(0)); pts = []
    for b in np.arange(-180, 180, 2.): w = at(float(lift(k, b * 2))); t = math.atan2(w[0], w[1]) - math.radians(b); r = math.hypot(*w); pts.append((r * math.sin(t), r * math.cos(t)))
    o = Polygon(pts).buffer(0).buffer(-RR, 8); return o.buffer(-.5).buffer(.5, 6), a0


def cams():
    for s in BANKS:
        n = 'a' if s < 0 else 'b'; nums = (2, 4, 6) if s > 0 else (1, 3, 5)
        for k, q in VALVE.items():
            o, a0 = lobe(k); c = q['cam']; ctr = Q(s, c[0], c[1], 0); ms = []; z_end = bank(s)[-1] - 34; zf = Z0 - 6
            ms.append(lathe([(0, z_end), (12, z_end), (12, zf - 30), (15, zf - 28), (18, zf - 28), (18, zf - 4), (15, zf - 2), (15, -108), (0, -108)][::-1], ctr, (0, 0, 1), 26, 'steel'))
            for m, z in zip(nums, bank(s)):
                ms.append(cyl(ctr + A(0, 0, z - 7.5), ctr + A(0, 0, z + 7.5), 13, .6, 26, 'steel'))
                nose = 30 * s + math.degrees(a0) * s - (120 * ORDER[m] + q['mid']) / 2          # the nose passes the roller when the valve is fully open
                for dz in (-q['dz'], q['dz']):
                    pr = o if s > 0 else shapely.affinity.scale(o, -1, 1, origin=(0, 0))
                    ms.append(plate(shapely.affinity.rotate(pr, -nose, origin=(0, 0)), z + dz - 5.6, z + dz + 5.6, .7, 'steel_dark', at=ctr, crease=24, tol=.02))
            if s < 0 and k == 'ex': tri = Polygon([tuple(pol(a, 20.3 + 3.2 * math.cos(math.radians(3 * a)))) for a in range(0, 360, 5)]); ms.append(plate(tri, z_end + 2, z_end + 16, .7, 'steel_dark', at=ctr, crease=24, tol=.02))          # drives the high-pressure fuel pump
            put(f'in_cam_{k}_{n}', *ms)


def caps():
    """bearing caps that hold a camshaft down, with their bolts"""
    a = Polygon([(-25, 0), (25, 0), (25, 13), (15, 15), (11, 23), (-11, 23), (-15, 15), (-25, 13)]).buffer(-1.5).buffer(1.5, 4).difference(disc(13.3)); m = plate(a, -6.5, 6.5, 1, 'cast_alu', crease=30); b = Polygon([(-29, 0), (29, 0), (29, 13), (21, 16), (14, 28), (-14, 28), (-21, 16), (-29, 13)]).buffer(-1.5).buffer(1.5, 4).difference(disc(18.3))
    for s in BANKS:
        R = BANK(s)
        for g in (-1, 1):
            for z in bank(s): c = Q(s, g * CAM[0], CAM[1], z); put('in_cam_caps', m.x(R, c), *[bolt(c + R @ A(x, 13, 0), R @ A(0, 1, 0), 10, 6, True) for x in (-19.5, 19.5)])
            c = Q(s, g * CAM[0], CAM[1], Z0 - 22); put('in_cam_caps', plate(b, -10, 10, 1, 'cast_alu', crease=30).x(R, c), *[bolt(c + R @ A(x, 13, 0), R @ A(0, 1, 0), 10, 6, True) for x in (-24, 24)])


# ------------------------------------------------------------------ timing drive
PT = 9.525; ZC1, ZC2 = -112, -127          # planes of the long chain and of the two short ones
def pd(n): return PT / math.sin(pi / n)
def sprocket(n, bore, w, mat='steel_dark', at=(0, 0, 0), start=0):
    r = pd(n) / 2; o = Point(0, 0).buffer(r + 2.9, 48).difference(unary_union([Point(r * math.cos(a), r * math.sin(a)).buffer(3.35, 3) for a in np.arange(n) * 2 * pi / n + math.radians(start)])); o = o.difference(disc(bore)); return plate(o, -w / 2, w / 2, 0, mat, at=at, crease=26, tol=.03)
N_CR, N_ID, N_IN, N_2 = 18, 19, 36, 23
def center(s, k): q = VALVE[k]['cam']; return Q(s, q[0], q[1], 0)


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


def timing():
    cb, ca = center(1, 'in')[:2], center(-1, 'in')[:2]; r_in, r_id, r_cr = pd(N_IN) / 2, pd(N_ID) / 2, pd(N_CR) / 2
    way = lambda y: loop([(0, 0, r_cr, 1), (*cb, r_in, 1), (0, y, r_id, -1), (*ca, r_in, 1)]); lo, hi = 215., 300.; want = None
    for y in np.arange(262, 215, -.5):
        k = way(y)[1] / PT / 2
        if want is None: want = math.ceil(k)
        if k >= want: hi, lo = y + .5, y; break
    for _ in range(40):
        y = (lo + hi) / 2
        if way(y)[1] / PT / 2 > want: lo = y
        else: hi = y
    path, L, T = way(y); print(f'timing chain: {round(L / PT, 2)} links, idler at {y:.1f}')
    chains = {'in_timing_chain': (path, ZC1, L)}
    for s, n in ((1, 'b'), (-1, 'a')):
        a, b = center(s, 'in')[:2], center(s, 'ex')[:2]; r = pd(N_2) / 2; p0 = loop([(*a, r, 1), (*b, r, 1)][::s]); chains['in_cam_chain_' + n] = (p0[0], ZC2, p0[1])
    RIG['chains'] = {k: dict(path=np.round(p / 100, 4).tolist(), z=z / 100, pitch=L / 100 / round(L / PT / 2) / 2, n=round(L / PT / 2)) for k, (p, z, L) in chains.items()}
    for k, (p, z, L) in chains.items(): put(k, sweep(np.column_stack([p, np.full(len(p), z)]), rrect(7.2, 8.4, 1, 1), 'steel_dark', up=(0, 0, 1), closed=True, fixed=True))          # stands in for the links when something is tapped
    dog = lambda x: unary_union([Point(0, 0).buffer(3.9, 6), Point(x, 0).buffer(3.9, 6), sbox(0, -3, x, 3)])
    kit('in_link_a', *[plate(dog(PT), z, z + 1.1, .2, 'steel') for z in (-4.6, 3.5)], *[cyl((x, 0, -4.9), (x, 0, 4.9), 1.7, .2, 8, 'steel_dark') for x in (0, PT)]); kit('in_link_b', *[plate(dog(PT), z, z + 1.1, .2, 'steel_dark') for z in (-3.4, 2.3)], *[cyl((x, 0, -2.3), (x, 0, 2.3), 3.1, .2, 10, 'steel') for x in (0, PT)])
    # sprockets and camshaft timing gears. Their gaps sit where the chain's rollers are when the engine is at 0 degrees
    def roller(name, c):
        p, _, L = chains[name]; q = np.concatenate([p, p[:1]]); a = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); n = 2 * round(L / PT / 2); w = np.stack([np.interp(np.arange(n) * a[-1] / n, a, q[:, k]) for k in (0, 1)], 1) - A(c)[:2]; r = np.linalg.norm(w, axis=1); near = np.where(r < r.min() + .4)[0]; near = near if near[-1] - near[0] < n / 2 else np.array(sorted(near, key=lambda i: (i + n // 2) % n)); i = near[len(near) // 2]; return math.degrees(math.atan2(w[i, 1], w[i, 0]))
    put('in_crank_gear', sprocket(N_CR, 24.5, 6, at=(0, 0, ZC1), start=roller('in_timing_chain', (0, 0))), lathe([(24.8, -124), (31, -124), (31, -115.5), (24.8, -115.5), (24.8, -124)], n=36, mat='steel_dark'))
    put('in_idler', sprocket(N_ID, 9, 6, at=(0, y, ZC1), start=roller('in_timing_chain', (0, y))), lathe([(9, -119), (16, -119), (16, -106), (9, -106), (9, -119)], (0, y, 0), (0, 0, 1), 28, 'steel')); put('in_idler_shaft', plate(Polygon([(-36, 194), (36, 194), (22, y + 4), (-22, y + 4)]).buffer(-8).buffer(8, 5).union(Point(0, y).buffer(22, 12)), -135.5, -124, 1.5, 'cast_alu2'), *[bolt((x, 206, -124), (0, 0, 1), 10) for x in (-22, 22)], cyl((0, y, -126), (0, y, -102), 8.6, 1, 24, 'steel'), lathe([(0, -106), (15, -106), (15, -101), (0, -101)], (0, y, 0), (0, 0, 1), 28, 'steel'), bolt((0, y, -101), (0, 0, 1), 12))
    for s, n in ((1, 'b'), (-1, 'a')):
        for k in ('in', 'ex'):
            c = center(s, k); front_, back = (-74, -106) if k == 'in' else (-88, -120)
            hs = lathe([(12, back), (41, back), (44, back + 3), (44, front_ + 10), (42, front_ + 7), (38, front_ + 5), (38, front_ + 2), (36, front_), (17, front_), (17, front_ + 6), (12, front_ + 6), (12, back)], c, (0, 0, 1), 44, 'cast_alu2'); lobes = [rbox((0, 0, 0), (17, 9, abs(back - front_) - 12), 3, 1, 'cast_alu2').r((0, 0, 1), a).t(c + A(44 * math.cos(math.radians(a)), 44 * math.sin(math.radians(a)), (front_ + back) / 2 - 1)) for a in range(45, 405, 90)]
            ms = [hs, *lobes, *[bolt(c + A(33 * math.cos(a), 33 * math.sin(a), front_), (0, 0, 1), 8) for a in np.radians(range(0, 360, 90))], lathe([(0, back), (12, back), (12, front_ + 5), (15.5, front_ + 5), (15.5, front_ + 13), (7, front_ + 13), (7, front_ + 6), (0, front_ + 6)], c, (0, 0, 1), 24, 'steel'), sprocket(N_2, 15, 6, at=c + A(0, 0, ZC2), start=roller('in_cam_chain_' + n, c))]
            if k == 'in': ms.append(sprocket(N_IN, 15, 6.4, at=c + A(0, 0, ZC1), start=roller('in_timing_chain', c)))
            put(f'in_vvt_{k}_{n}', *ms)
    RIG['idler'] = y
    # guides: one straight rail on the pulling side, a pivoting one with the tensioner on the other, two short ones beside the idler, a small tensioner for each short chain
    def guide(run, k0, k1, belly, base=6, holes=(), mat='cast_alu2'):
        """a rail along the straight run of the chain, on its outside: a strip of plastic on a carrier that is thickest in the middle"""
        a, b = run; d = unit(b - a); m = A(d[1], -d[0]); L = np.linalg.norm(b - a); at = lambda t, o: a + d * L * t + m * o; ts = np.linspace(k0, k1, 19); q = (ts - k0) / (k1 - k0); bow = lambda t: 3.6 + 1.6 * abs(2 * t - 1) ** 3 * 2
        inner = [at(t, bow(x) + 4.4) for t, x in zip(ts, q)]; back = [at(t, bow(x) + 4.4 + base + belly * math.sin(pi * x)) for t, x in zip(ts, q)]; o = Polygon([tuple(p) for p in inner + back[::-1]]).buffer(-1.5).buffer(1.5, 4)
        o = o.difference(unary_union([Point(*at(k0 + (k1 - k0) * x, bow(x) + 4.4 + (base + belly * math.sin(pi * x)) / 2)).buffer(r, 8) for x, r in holes])) if holes else o; strip = Polygon([tuple(at(t, bow(x))) for t, x in zip(ts, q)] + [tuple(at(t, bow(x) + 4.5)) for t, x in list(zip(ts, q))[::-1]])
        return [plate(strip, ZC1 - 6.5, ZC1 + 6.5, .8, 'guide', tol=0), plate(o, ZC1 - 5, ZC1 + 5, 1, mat, tol=0)], at
    (d0, d1), (v0, v1), (w0, w1), (e0, e1) = T; H = [(x, 3.6) for x in (.22, .36, .5, .64, .78)]
    g, at = guide((d0, d1), .1, .84, 9, 7, H); put('in_chain_guide', *g, *[bolt((*at(k, 14), ZC1 + 5), (0, 0, 1), 10) for k in (.17, .78)])
    g, at = guide((e0, e1), .15, .92, 13, 7, H); pv_ = at(.15, 14); put('in_chain_slipper', *g, cyl((*pv_, ZC1 - 7), (*pv_, ZC1 + 7), 8.5, 1, 20, 'cast_alu2'), bolt((*pv_, ZC1 + 7), (0, 0, 1), 12))
    c = at(.66, 50); u = unit(at(.66, 0) - c); n_ = A(-u[1], u[0]); f_ = np.array([[u[0], n_[0], 0], [u[1], n_[1], 0], [0, 0, 1.]]); put('in_tensioner', sdf.skin(sdf.U(4, sdf.cyl((*(c - u * 20), ZC1), (*(c + u * 14), ZC1), 13, 2), sdf.box((*(c - u * 3), ZC1 - 9), (26, 54, 9), 3, f_)), 2.4, 1800, 'cast_alu2'), cyl((*(c + u * 8), ZC1), (*(c + u * 33), ZC1), 8.5, 1, 22, 'steel'), *[bolt((*(c + n_ * x - u * 3), ZC1 - 4.5), (0, 0, 1), 10) for x in (-20, 20)])
    for run in ((v0, v1), (w0, w1)): g, at = guide(run, .2, .8, 3, 6); put('in_chain_guides_v', *g, *[bolt((*at(k, 11.5), ZC1 + 5), (0, 0, 1), 10) for k in (.3, .7)])
    for s in BANKS:
        a, b = center(s, 'in'), center(s, 'ex'); m = (a + b) / 2; up = BANK(s) @ A(0, 1, 0); al = BANK(s) @ A(1, 0, 0); r = pd(N_2) / 2 - 3.8
        for g in (1, -1): put('in_cam_tensioners', sweep(np.array([m + al * x + up * g * (r - 3 - (x / 26) ** 2 * 2.2) + A(0, 0, ZC2) for x in np.linspace(-26, 26, 9)]), rrect(4.6, 12, 1, 1), 'guide', up=(0, 0, 1), fixed=True))
        put('in_cam_tensioners', cyl(m + up * -22 + A(0, 0, ZC2), m + up * 24 + A(0, 0, ZC2), 8.5, 1, 20, 'steel'), rbox((0, 0, 0), (30, 24, 16), 4, 1, 'cast_alu2').x(BANK(s), m + up * -10 + A(0, 0, ZC2 - 4)))


# ------------------------------------------------------------------ oil: pump on the crankshaft, strainer, baffle, oil in the pan
ECC, NO = 3.6, 10; ZO = (-84, -68); SUCK = [(-30, -52, -98), (-34, -104, -112), (-40, -112, -240), (-44, -128, -430), (-44, -168, -505)]          # the pipe from the pump down to the strainer
def oil():
    Rp, Rr = 38.5, 9.2; t = np.linspace(0, 2 * pi, 361)[:-1]; psi = np.arctan2(np.sin((1 - NO) * t), Rp / (ECC * NO) - np.cos((1 - NO) * t)); inner = Polygon(np.stack([Rp * np.cos(t) - Rr * np.cos(t + psi) - ECC * np.cos(NO * t), -Rp * np.sin(t) + Rr * np.sin(t + psi) + ECC * np.sin(NO * t)], 1)).buffer(-.12)
    hole = Point(0, 0).buffer(Rp - 1.4, 40).difference(unary_union([Point(Rp * math.cos(a), Rp * math.sin(a)).buffer(Rr, 10) for a in np.arange(NO) * 2 * pi / NO])).buffer(-1.4).buffer(1.4, 5); outer = disc(46, 72).difference(hole)
    put('in_oil_rotor', plate(inner.difference(disc(22.3)), ZO[0], ZO[1], .4, 'steel', crease=26, tol=.03)); put('in_oil_rotor_outer', plate(outer, ZO[0], ZO[1], .4, 'steel_dark', at=(ECC, 0, 0), crease=26, tol=.03)); RIG['pump'] = dict(inner=NO - 1, outer=NO, e=ECC / 100)
    # how far the inner rotor has to be turned to fit into the outer one
    best = min(np.arange(0, 360 / (NO - 1), .5), key=lambda a: shapely.affinity.rotate(inner, a, origin=(0, 0)).difference(shapely.affinity.translate(hole, ECC, 0)).area); RIG['pump']['start'] = float(best)
    put('in_oil_pump_cover', plate(disc(60).difference(disc(25.4)).difference(unary_union([Point(54 * math.cos(a), 54 * math.sin(a)).buffer(4, 5) for a in np.radians(range(20, 380, 60))])), ZO[0] - 6, ZO[0] - .4, .8, 'cast_alu2'), *[bolt((54 * math.cos(a), 54 * math.sin(a), ZO[0] - 6), (0, 0, -1), 8) for a in np.radians(range(20, 380, 60))])
    s = A(-44, -240, -512); way = bend(SUCK + [s + A(0, 26, 0)], 34); put('in_strainer', tube(way, 11, 16, 'steel'), lathe([(0, 0), (40, 0), (43, 3), (43, 9), (30, 20), (11, 27), (0, 27)], s, (0, 1, 0), 36, 'steel'), lathe([(0, -.8), (36, -.8), (36, .2), (0, .2)], s, (0, 1, 0), 32, 'iron_dark'), rbox((-30, -52, -96), (52, 26, 8), 4, 1, 'steel'), *[bolt((-30 + x, -52, -92), (0, 0, 1), 10) for x in (-19, 19)])
    g = Polygon(rrect(238, 330, 26, 5)).difference(unary_union([shapely.affinity.translate(Polygon(rrect(150, 11, 5, 3)), 0, z) for z in range(-130, 140, 26)])); put('in_baffle', flat(shapely.affinity.translate(g, -10, -300), -96, -94.4, mat='steel', b=.3), *[rbox((-10, -91, z - 300 + 8), (148, 1.4, 12), .3, 0, 'steel', rot((1, 0, 0), -28)) for z in range(-130, 140, 26)])


# ------------------------------------------------------------------ castings, hollow
def head_holes(front_):
    """what is empty in a cylinder head, in the bank's own axes. front_: how far the head reaches in front of its first cylinder"""
    cuts, near, wells, legs = [], [], [], []; back = ROWS[-1] - 70; mid, L = (front_ + back) / 2, front_ - back
    for z in ROWS:
        cham = sdf.I(0, sdf.I(1, sdf.cyl((0, 205, z), (0, 240, z), 46.6, 0), half((VALVE['in']['face'][0], VALVE['in']['face'][1], z), (-SN, CS, 0))), half((VALVE['ex']['face'][0], VALVE['ex']['face'][1], z), (SN, CS, 0))); cuts.append(cham); near.append(grow(cham, 8))
        for q in VALVE.values():
            g = q['sign']; d = A(q['d'][0], q['d'][1], 0)
            for dz in (-q['dz'], q['dz']):
                f = A(q['face'][0], q['face'][1], z + dz); r = q['r'] - 2.6; end = [A(-52, 268, z + dz * .85), A(-76, 273, z + dz * .74), A(-118, 288, z + dz * .62)] if g < 0 else [A(48, 262, z + dz * .72), A(64, 266, z + dz * .4), A(80, 267.2, z + dz * .12)]
                port = sdf.path(spline([f + d * 4, f + d * 20, *end], 4), [r] * 4 + [r - 1.5] * 5 + [r + (0 if g < 0 else 1)] * 8); cuts += [port, sdf.cyl(f, f + d * 3, q['r'] + .2, 0)]; near.append(grow(port, 5))
                seat = A(*q['seat'], z + dz); pocket = sdf.cyl(seat, seat + d * 60, 14.8, 1); cuts += [pocket, sdf.cyl(f, seat, 3.1, 0)]; near += [grow(pocket, 5), sdf.cyl(f, seat, 8, 0)]
                piv = A(*q['piv'], z + dz); bore = sdf.cyl(piv + A(0, -37.5, 0), piv + A(0, 10, 0), 6.3, 0); cuts.append(bore); near.append(grow(bore, 5)); legs.append(sdf.cyl(piv + A(0, -44, 0), piv + A(0, -9, 0), 10, 2))
            legs.append(sdf.box((g * CAM[0], 325, z), (50, 90, 13), 2)); cuts.append(sdf.cyl((g * CAM[0], CAM[1], z - 20), (g * CAM[0], CAM[1], z + 20), 13.2, 0))
        plug = sdf.U(0, sdf.cyl((0, 226, z), (0, 262, z), 6.2, 0), sdf.cyl((0, 257, z), (0, 400, z), 12.6, 0)); cuts.append(plug); near.append(grow(plug, 5)); wells.append(sdf.cyl((0, 285, z), (0, 352, z), 17, 1)); inj = sdf.cyl((-41, 227, z), (-120, 246, z), 5.4, 0); cuts.append(inj); near.append(grow(inj, 5))
    ways, (o0, o1) = out.outlets(ROWS); joined = [*[sdf.path(spline([A(*p) for p in w], 3), 17.5) for w in ways], sdf.cyl(A(*o0), A(*o1) + (6, 0, 0), 23, 0)]; cuts += joined; near += [grow(q, 6) for q in joined]          # the ports meet in the casting
    for z in (ROWS[0] + PITCH / 2, *[r - PITCH / 2 for r in ROWS]):
        for e in (-57, 57): near.append(sdf.cyl((e, 200, z), (e, 310, z), 12, 0)); legs.append(sdf.cyl((e, 280, z), (e, 300, z), 12, 2))
    for g in (-1, 1): legs.append(sdf.box((g * CAM[0], 325, front_ - 16), (58, 90, 22), 2)); cuts.append(sdf.cyl((g * CAM[0], CAM[1], front_ - 60), (g * CAM[0], CAM[1], front_ + 20), 18.2, 0))
    top = sdf.D(3, sdf.box((0, 330, mid), (190, 60, L - 14), 7), *wells, *legs); water = sdf.D(4, sdf.U(4, sdf.box((0, 262, mid), (176, 50, L - 16), 8), sdf.box((0, 280, mid), (120, 28, L - 16), 6)), *near)
    return [top, water, *cuts]


def castings():
    for s in BANKS:
        n = 'a' if s < 0 else 'b'; z1 = FIRST[s]; holes = [onto(h, s, z1) for h in head_holes(Z0 - 4 - z1)]; u, v, m = out.outlets(bank(s))[1][1]; face = Polygon(rrect(87, 87, 9, 4)).difference(unary_union([disc(22.4, 40), *[Point(x, y).buffer(5, 5) for x in (-33, 33) for y in (-33, 33)]]))
        put('in_head_' + n, sdf.skin(sdf.D(2.4, out.solid_head(s), *holes), 2.5, 30000, 'cast_alu', 64, snap=3, agg=6, crumbs=600), plate(face, -13, .8, 1, 'cast_alu', frame(BANK(s) @ A(s, 0, 0), BANK(s) @ A(0, 1, 0)), Q(s, u, v, m)))          # the face that the converter bolts to
        o = out.solid_cover(s); z, L = ends(s); inner = sdf.U(0, grow(o, -4.6), sdf.box(Q(s, 0, 346, z), (194, 26, L - 18), 3, BANK(s))); put('in_cover_' + n, sdf.skin(sdf.D(1.5, o, inner, *[sdf.cyl(Q(s, 0, 330, q), Q(s, 0, 430, q), 15.6, 0) for q in bank(s)]), 3, 8000, 'black_plastic', 60, agg=5), *[bolt(Q(s, 107, 348, z + q * L), BANK(s) @ A(0, 1, 0), 10) for q in (-.42, -.14, .14, .42)], *[bolt(Q(s, -103, 372, z + q * L), BANK(s) @ A(0, 1, 0), 10) for q in (-.42, .42)])
        R = loc(s); gz = lambda q: q - z1; ga = sbox(-93, gz(z - L / 2 + 6), 93, gz(z + L / 2 - 6)).buffer(-8).buffer(8, 5).difference(unary_union([Point(0, q).buffer(47.6, 10) for q in ROWS] + [Point(e, q).buffer(6.5, 6) for e in (-57, 57) for q in (ROWS[0] + PITCH / 2, *[r - PITCH / 2 for r in ROWS])])); put('in_head_gaskets', flat(ga, DECK - .1, DECK + 1.1, mat='steel_dark', b=0).x(R, (0, 0, z1)))
        for q in bank(s): put('in_liners', lathe([(47.25, 90), (49.6, 90), (49.6, DECK - .4), (47.25, DECK - .4), (47.25, 90)], Q(s, 0, 0, q), BANK(s) @ A(0, 1, 0), 44, 'cast_iron'))
    # block
    b = out.solid_block(); holes = []
    for s in BANKS:
        z1 = FIRST[s]; row = lambda r, v0, v1: sdf.U(0, *[sdf.cyl((0, v0, z), (0, v1, z), r, 0) for z in ROWS]); jacket = sdf.D(2, sdf.U(6, *[sdf.cyl((0, 124, z), (0, 240, z), 65, 4) for z in ROWS]), row(55, 100, 260)); holes += [onto(jacket, s, z1), onto(row(49.4, 74, 240), s, z1)]
        if s > 0: holes.append(onto(sdf.box((0, 160, 101), (120, 92, 58), 8), s, z1))          # the driver's bank sits further back, its front end is hollow
    bay = [(-156, -99), (156, -99), (156, 26), (106, 54), (86, 56), (0, 104), (-86, 56), (-106, 54), (-156, 26)]
    for i in range(3): holes.append(sdf.prism(bay, MAIN[i + 1] + 11.5, MAIN[i] - 11.5, r=8))
    holes += [sdf.prism([(-138, -99), (138, -99), (138, 40), (90, 92), (-90, 92), (-138, 40)], MAIN[0] + 11.5, Z0 + 20, r=8), sdf.prism([(-138, -99), (138, -99), (138, 40), (90, 92), (-90, 92), (-138, 40)], ZR_ + 24, MAIN[3] - 11.5, r=8), sdf.cyl((0, 0, -700), (0, 0, -100), 33.2, 0), sdf.cyl((0, 0, ZR_ - 10), (0, 0, ZR_ + 40), 62, 0), sdf.cyl((0, 118, -700), (0, 118, -100), 8, 0), sdf.prism([(-19, 172), (19, 172), (0, 137)], -520, -150, r=6)]
    holes += [sdf.box((0, -52, z), (124, 104, 30), 1) for z in MAIN]
    # the shoulders below the banks are hollow too, bay by bay, and so are the pads of the engine mounts
    side_ = [(127, 73), (155, 51), (156, 94), (163, 124), (173, 139), (167, 145)]; holes += [sdf.prism([(s * x, y) for x, y in side_], z0, z1, r=6) for s in BANKS for z0, z1 in ((MAIN[1] + 6, MAIN[0] + 30), (MAIN[2] + 6, MAIN[1] - 6), (MAIN[3] + 6, MAIN[2] - 6))] + [sdf.box((s * 200, 34, -300), (44, 62, 94), 6) for s in BANKS]
    put('in_block', sdf.skin(sdf.D(3.4, b, *holes), 2.8, 40000, 'cast_alu2', 60, snap=3, agg=6, crumbs=600))
    # main bearing caps from below, with shells
    c = Polygon([(-61, -.3), (61, -.3), (61, -36), (46, -58), (-46, -58), (-61, -36)]).buffer(-3).buffer(3, 4).difference(disc(33.2))
    for z in MAIN: put('in_main_caps', plate(c, z - 10.8, z + 10.8, 1.4, 'cast_iron', crease=30), *[bolt((x, -58 if abs(x) < 46 else -44, z), (0, -1, 0), 14, 9) for x in (-42, 42)], *[bolt((x * 61, -20, z), (x, 0, 0), 12, 7) for x in (-1, 1)]); put('in_main_bearings', lathe([(30.7, z - 10), (33, z - 10), (33, z + 10), (30.7, z + 10), (30.7, z - 10)], n=44, mat='zinc'))
    put('in_rear_seal', lathe([(49.5, ZR_ + 14), (56, ZR_ + 14), (56, ZR_ + 26), (49.5, ZR_ + 26), (48.2, ZR_ + 20), (49.5, ZR_ + 14)], n=48, mat='rubber'), plate(unary_union([disc(78), *[Point(80 * math.cos(a), 80 * math.sin(a)).buffer(11, 6) for a in np.radians(range(30, 390, 60))]]).buffer(-6).buffer(12).buffer(-6).difference(disc(56)), ZR_ + 12, ZR_ + 24, 1.5, 'cast_alu'), *[bolt((80 * math.cos(a), 80 * math.sin(a), ZR_ + 12), (0, 0, -1), 10) for a in np.radians(range(30, 390, 60))])
    # timing cover: hollow, with the oil pump's body and the front oil seal in it
    t = out.solid_timing(); inner = out.outline_timing(Z0 - 40, ZF - 8, 8); body = sdf.cyl((0, 0, ZO[0]), (0, 0, ZF), 62, 2); hollow = sdf.D(3, inner, body, out.recess(7)); cut = [hollow, sdf.cyl((ECC, 0, ZO[0] - 30), (ECC, 0, ZO[1] + .3), 46.3, 0), sdf.cyl((0, 0, -200), (0, 0, 0), 23, 0), sdf.cyl((0, 0, ZF - 6), (0, 0, 0), 32, 0), sdf.cyl((0, 143, ZF - 1), (0, 143, 0), 58, 3), *[sdf.cyl(center(s, k) + A(0, 0, -90), center(s, k) + A(0, 0, 0), 24, 0) for s in BANKS for k in VALVE]]
    put('in_timing_cover', sdf.skin(sdf.D(2.4, t, *cut), 2.8, 22000, 'cast_alu', 60, snap=3, agg=6), *[bolt((e[0], e[1], ZF + 1), (0, 0, 1), 10) for e in out.EDGE]); put('in_front_seal', lathe([(19.4, ZF - 5), (32, ZF - 5), (32, ZF + 7), (21, ZF + 7), (19, ZF + 2), (19.4, ZF - 5)], n=40, mat='rubber'))
    # pans
    pan = out.solid_pan(); inner = sdf.U(8, sdf.box((0, -80, -364), (304, 60, 442), 8), sdf.box((0, -80, -100), (238, 60, 92), 8), sdf.box((-20, -118, -330), (236, 58, 456), 18), sdf.box((-46, -168, -516), (226, 100, 142), 16)); put('in_pan', sdf.skin(sdf.D(2, pan, inner, sdf.box((0, RAIL + 20, -330), (500, 40, 800), 0)), 3.2, 13000, 'cast_alu', 60, snap=3), *[bolt((x, -104, z), (0, -1, 0), 10) for x, z in out.PAN_BOLTS])


def extras():
    """what comes along so the closed engine looks whole: sump, coils, plugs, injectors, pulley, actuators, head bolts"""
    src = out.P
    for new, old in (('in_sump', 'oil_sump'), ('in_pulley', 'crank_pulley'), ('in_pulley', 'crank_bolt'), ('in_actuators', 'cam_actuators')): P.put(new, *src[old])
    water(); outside()
    ls = P['in_sump'][0]; P['in_sump'][0] = tray(ls)
    for s in BANKS:
        F = BANK(s); u = F @ A(0, 1, 0)
        for z in bank(s):
            c = Q(s, 0, 402, z); put('in_coils', rbox((0, 0, 0), (46, 26, 40), 6, 2, 'black_plastic').x(F, c + u * 12), rbox((0, 0, 0), (26, 22, 26), 4, 1, 'connector').x(F, c + u * 14 + F @ A(s * 34, 0, 0)), lathe([(0, 292), (9.5, 292), (10.5, 296), (10.5, 330), (12, 334), (12, 400), (0, 400)], Q(s, 0, 0, z), u, 20, 'rubber'), bolt(c + F @ A(-s * 30, 4, 0), u, 10))
            p0 = Q(s, 0, 230.5, z); put('in_plugs', lathe([(0, 0), (1.2, 0), (1.2, 2), (2.6, 2.4), (3, 4), (5.4, 4), (5.9, 5), (5.9, 28), (9.4, 29), (9.4, 31), (0, 31)], p0, u, 20, 'steel'), plate(Polygon(hexa(14)), 31, 43, .8, 'steel', frame(u), p0), lathe([(0, 43), (5.4, 43), (5.4, 62), (4.4, 64), (3, 64), (3, 71), (0, 71)], p0, u, 18, 'white_plastic'), tube(np.array([p0 + F @ A(5, 4, 0), p0 + F @ A(5.2, -1, 0), p0 + F @ A(0, -1.6, 0)]), .9, 6, 'steel'))
            a, b = Q(s, -43, 227.5, z), Q(s, -122, 246.5, z); d = unit(b - a); put('in_injectors', lathe([(0, 0), (2.6, 0), (3.6, 1.5), (3.6, 26), (5, 27), (5, 58), (9, 60), (9, 76), (6, 78), (0, 78)], a, d, 20, 'steel'), rbox((0, 0, 0), (14, 12, 18), 3, 1, 'black_plastic').x(frame(d), a + d * 68 + F @ A(0, 9, 0)))
        z0, z1 = bank(s)[-1] - 26, bank(s)[0] + 26; q = Q(s, -127, 247.8, 0); put('in_fuel_rails', cyl(q + A(0, 0, z0), q + A(0, 0, z1), 9.5, 2, 20, 'steel'), *[cyl(Q(s, -114, 244.6, z), Q(s, -127, 247.8, z), 8.5, 1, 18, 'steel') for z in bank(s)])
        for z in (bank(s)[0] + PITCH / 2, *[r - PITCH / 2 for r in bank(s)]):
            for e in (-57, 57): put('in_head_bolts', bolt(Q(s, e, 300, z), u, 13, 8, True, 150, 10.5))


def outside():
    """what the oil and the coolant pass on the outside: the filter in its housing, the thermostat and the outlet to the radiator, all hollow"""
    x, z = out.FILTER; put('in_filter_housing', sdf.skin(sdf.D(2, out.solid_filter(), sdf.cyl((x, -176, z), (x, -112, z), 44.6, 3), sdf.cyl((x - 40, -122, z - 10), (x - 40, -62, z - 14), 9, 1), sdf.cyl((x, -120, z), (x + 40, -104, z - 20), 9, 1), sdf.cyl((x + 40, -112, z - 20), (x + 40, -60, z - 20), 9, 1)), 3, 7000, 'cast_alu', 42), bolt((x - 36, -120, z + 28), (0, 0, 1), 12), bolt((x + 36, -110, z + 30), (0, 0, 1), 12))
    for new, old in (('in_filter_cap', 'oil_filter_cap'), ('in_filter_cap', 'oil_filter_drain_plug'), ('in_filter', 'oil_filter')): P.put(new, *out.P[old])
    o, i = bay.OUTLET, bay.INLET; P.put('in_water_outlet', sdf.skin(sdf.D(1.5, bay.solid_outlet(), sdf.cyl(o + A(-60, 14.8, 11), o + A(14, -3, 0), 15.4, 1), sdf.box(o + A(28, -30, -16), (46, 70, 34), 7)), 3, 3000, 'cast_alu2')); P.put('in_thermostat', sdf.skin(sdf.D(1.5, bay.solid_thermostat(), sdf.cyl(i + A(30, -13.5, 5), i + A(-28, 14, -10), 15.4, 1), sdf.cyl(i + A(-26, 12.4, -14), i + A(-58, 26, -36), 28, 3)), 3, 3000, 'cast_alu2'))


def water():
    """the water pump in front of the timing cover: housing, and shaft with impeller and pulley"""
    x, y, r = PUL['wp']; b = sdf.D(2, sdf.U(12, sdf.cyl((x, y, ZF - 2), (x, y, -14), 38, 5), sdf.cyl((x, y, ZF - 2), (x, y, ZF + 16), 80, 5), sdf.box((58, 104, ZF + 5), (60, 50, 22), 7)), sdf.cyl((x, y, ZF - 20), (x, y, ZF + 9), 57, 4), sdf.cyl((x, y, -100), (x, y, 0), 15, 0))
    put('in_water_pump', sdf.skin(b, 2.8, 7000, 'cast_alu2', 50), *[bolt((x + 74 * math.cos(a), y + 74 * math.sin(a), ZF + 15), (0, 0, 1), 10) for a in np.radians((20, 75, 130, 185, 240, 295))], lathe([(8.4, -32), (15.2, -32), (15.2, -15), (8.4, -15), (8.4, -32)], (x, y, 0), (0, 0, 1), 28, 'steel_dark'))
    vane = Polygon([(12, -2), (30, -9), (50, -22), (52, -18), (32, -5), (13, 3)]).buffer(-.5).buffer(.5, 3); put('in_water_impeller', lathe([(0, ZF + 1), (22, ZF + 1), (53, ZF + 5), (53, ZF + 7), (20, ZF + 7), (8, ZF + 7), (8, 6), (0, 6)], (x, y, 0), (0, 0, 1), 40, 'steel_dark'), *[plate(shapely.affinity.rotate(vane, a, origin=(0, 0)), ZF - 7, ZF + 5, .5, 'steel_dark', at=(x, y, 0)) for a in range(0, 360, 45)], pulley((x, y, 0), r, 30, dish=7, hub=36), *[bolt((x + 26 * math.cos(a), y + 26 * math.sin(a), 11), (0, 0, 1), 12) for a in np.radians((45, 135, 225, 315))])


def tray(m, t=1.8):
    """a pressed pan with a wall of its own thickness, from its outer skin"""
    n = np.zeros_like(m.v); f = m.f; c = np.cross(m.v[f[:, 1]] - m.v[f[:, 0]], m.v[f[:, 2]] - m.v[f[:, 0]])
    for k in range(3): np.add.at(n, f[:, k], c)
    n = unit(n); V = np.concatenate([m.v, m.v - n * t]); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); have = {tuple(q) for q in e}; rim = np.array([q for q in e if (q[1], q[0]) not in have]); k = len(m.v)
    return M(V, np.concatenate([f, f[:, ::-1] + k, np.stack([rim[:, 1], rim[:, 0], rim[:, 0] + k], 1), np.stack([rim[:, 1], rim[:, 0] + k, rim[:, 1] + k], 1)]), m.mat, 36)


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


def split(names):
    """what both rows of cylinders have becomes one object for each row, so that each can go its own way"""
    for n in names:
        ms = P.pop(n)
        for s, q in ((-1, '_a'), (1, '_b')): P[n + q] = [m for m in ms if m.v.mean(0)[0] * s > 0]


def apart():
    """where everything goes when the engine is taken apart: [x, y, z, from, to], how far in 10 cm and between which places of the slider. Shapes that are there several times move in their bank's own axes"""
    out_ = {}; go = lambda names, v, a, b: [out_.__setitem__(n, [round(float(x) / 100, 3) for x in v] + [a, b]) for n in names.split()]
    for s, n in ((-1, 'a'), (1, 'b')):
        for names, v, a, b in (('in_coils', 850, 0, .34), ('in_plugs', 742, .06, .4), ('in_cover', 556, .02, .42), ('in_cam_caps', 476, .12, .5), ('in_cam_in in_cam_ex', 426, .18, .56), ('in_head_bolts', 500, .22, .6), ('in_head', 300, .3, .74), ('in_head_gaskets', 236, .42, .84)): go(' '.join(q + '_' + n for q in names.split()), BANK(s) @ A(0, v, 0), a, b)
        go(f'in_vvt_in_{n} in_vvt_ex_{n}', BANK(s) @ A(0, 426, 0) + A(0, 0, 90), .2, .62); go(f'in_cam_chain_{n}', BANK(s) @ A(0, 426, 0) + A(0, 0, 210), .16, .56); go(f'in_cam_tensioners_{n}', BANK(s) @ A(0, 426, 0) + A(0, 0, 300), .14, .5)
        go(f'in_injectors_{n}', BANK(s) @ A(-150, 190, 0) + A(0, 90, 0), .2, .6); go(f'in_fuel_rails_{n}', BANK(s) @ A(-150, 190, 0) + A(0, 180, 0), .16, .54); go(f'in_actuators_{n}', BANK(s) @ A(0, 200, 0) + A(0, 0, 520), 0, .36)
    for names, v, a, b in (('in_rod in_rod_bearing in_piston in_piston_rings in_piston_pin', (0, 196, 0), .5, .95), ('in_valve_in in_valve_ex', (0, 216, 0), .36, .8), ('in_spring', (0, 352, 0), .26, .68), ('in_rocker', (0, 384, 0), .22, .62), ('in_lash', (0, 330, 0), .26, .68)): go(names, v, a, b)
    for names, v, a, b in (('in_timing_cover', (0, 0, 420), .04, .42), ('in_front_seal', (0, 0, 560), .02, .4), ('in_water_pump', (0, 0, 560), 0, .36), ('in_water_impeller', (0, 0, 640), 0, .34), ('in_pulley', (0, 0, 660), 0, .32), ('in_oil_pump_cover', (0, 0, 250), .12, .5), ('in_oil_rotor in_oil_rotor_outer', (0, 0, 310), .1, .48), ('in_timing_chain', (0, 0, 190), .2, .6), ('in_chain_guide in_chain_slipper in_chain_guides_v', (0, 0, 130), .24, .64), ('in_tensioner', (0, 0, 150), .22, .62), ('in_idler', (0, 0, 110), .28, .68), ('in_idler_shaft', (0, 0, 60), .32, .7), ('in_crank_gear', (0, -200, 110), .4, .84),
                           ('in_crankshaft', (0, -200, 0), .5, 1), ('in_main_bearings', (0, -112, 0), .52, 1), ('in_main_caps', (0, -290, 0), .4, .88), ('in_baffle', (0, -340, 0), .22, .7), ('in_strainer', (0, -350, 0), .16, .6), ('in_pan', (0, -430, 0), .06, .5), ('in_sump', (0, -500, 0), 0, .42), ('in_filter_housing', (0, -110, 420), 0, .38), ('in_filter', (0, -230, 420), 0, .36), ('in_filter_cap', (0, -330, 420), 0, .34), ('in_thermostat', (150, 20, 400), 0, .36), ('in_water_outlet', (-60, 250, 260), 0, .38), ('in_rear_seal', (0, -200, -120), .4, .86), ('in_flexplate', (0, -200, -230), .3, .8)): go(names, v, a, b)
    return out_


def flows():
    """what runs through the engine: lines of points, in 10 cm. gate: only while the valves [of a cylinder, in or ex] are open"""
    r = lambda p: [[round(float(x) / 100, 4) for x in q] for q in p]; gas, oil_, cool = [], [], []
    for i, n in enumerate(sorted(CYL)):
        s = 1 if n % 2 == 0 else -1; z = CYL[n]; row = list(bank(s)).index(z) if z in list(bank(s)) else int(np.argmin(np.abs(np.array(bank(s)) - z))); W = lambda e, v, dz=0: Q(s, e, v, z + dz)
        for k, q in VALVE.items():
            f, d = q['face'], q['d']
            for dz in (-q['dz'], q['dz']):
                at = lambda t: W(f[0] + d[0] * t, f[1] + d[1] * t, dz)
                if k == 'in': p = [W(-172, 304, dz * .6), W(-118, 288, dz * .62), W(-76, 273, dz * .74), W(-52, 268, dz * .85), at(22), at(7), W(f[0] - 21, f[1] - 9, dz * 1.05), W(f[0] - 12, 200, dz), W(-4, 150, dz * .7)]
                else: ways, o = out.outlets(bank(s)); w = ways[row]; p = [W(4, 150, dz * .6), W(f[0] + 12, 200, dz), W(f[0] + 18, f[1] - 9, dz), at(7), at(22), W(48, 262, dz * .72), W(64, 266, dz * .4), Q(s, *w[0]), Q(s, *w[1]), Q(s, *w[2]), Q(s, *o[1]), Q(s, 215, 246, o[1][2])]
                gas.append(dict(p=r(spline(p, 4)), gate=[i, k], **({} if k == 'in' else {'hue': 0x4b5058})))
        a, b = W(-122, 246.5), W(-43, 227.5); t = unit(b - a); gas.append(dict(p=r([W(-127, 247.8, 60), W(-127, 247.8, 4), a, b, b + t * 26, b + t * 60 + BANK(s) @ A(0, -16, 0)]), gate=[i, 'in'], hue=0x18a558, size=.55))
    end = ZR_ + 40; v0 = A(0, 118, -140)
    oil_.append(r(spline([(-44, -262, -512), (-44, -240, -512)] + SUCK[::-1] + [(-22, -40, -80), (0, -30, -76)], 5))); oil_.append(r(spline([(0, 34, -76), (26, 20, -74), (24, -50, -50), (22, -100, 12), (22, -150, 26), (40, -176, 26), (62, -172, 26), (62, -124, 26), (84, -112, 14), (102, -92, 4), (102, -56, -4), (92, 10, -60), (46, 92, -118), v0], 5))); oil_.append(r([v0, (0, 118, end)]))
    for z in MAIN: oil_.append(r(spline([(0, 118, z), (0, 60, z), (0, 33, z), (24, 22, z), (32, 0, z), (22, -24, z), (0, -40, z), (-10, -120, z), (-24, -215, z * .5 - 250)], 5)))
    for s in BANKS:
        zs = bank(s); f = Z0 - 14
        for g in (-1, 1): oil_.append(r(spline([v0, Q(s, 8, 176, f), Q(s, g * 34, 262, f), Q(s, g * CAM[0], CAM[1] - 16, f), Q(s, g * CAM[0], CAM[1], f - 14)], 5) .tolist() + [list(Q(s, g * CAM[0], CAM[1], zs[-1] - 26))]))
        for z in zs: oil_.append(r(spline([Q(s, CAM[0], CAM[1] - 14, z - 26), Q(s, 84, 292, z - 40), Q(s, 88, 232, z - 48), Q(s, 84, 150, z - 48), (s * 158, 46, z - 48), (s * 120, -60, z - 46), (s * 60, -170, z * .5 - 250)], 5)))
        for g in (-1, 1): cool.append(r(spline([(196, -10, 40), (136, 24, 16), (112, 38, 4), (74, 54, -16), (40, 104, -34), (4 * s, 143, -40), (s * 46, 176, -52), Q(s, g * 50, 170, zs[0] + 66), Q(s, g * 63, 168, zs[0] + 30), Q(s, g * 63, 160, zs[1]), Q(s, g * 63, 172, zs[2] - 20), Q(s, g * 56, 226, zs[2] - 54), Q(s, g * 66, 262, zs[2] - 30), Q(s, g * 72, 264, zs[1]), Q(s, g * 66, 262, zs[0] + 30), Q(s, g * 20, 252, zs[0] + 70), (-52, 214, -50), (-70, 220, -36), (-96, 236, -20), (-140, 246, -12), (-190, 262, 20)], 6)))
    return dict(gas=dict(hue=0x2f86ff, size=.055, gap=.21, pace=5.2, lines=gas), oil=dict(hue=0xe39a10, size=.05, gap=.26, pace=2.6, lines=[dict(p=p) for p in oil_]), coolant=dict(hue=0xf0508a, size=.06, gap=.3, pace=3.2, lines=[dict(p=p) for p in cool]))


def rig():
    """what the app needs to move all of this, in its own unit of 10 cm. turn: [x, y of the axis, turns per turn of the crankshaft, degrees at the start]"""
    c = lambda v: [round(float(x) / 100, 5) for x in v]; y = RIG.pop('idler'); pump_ = RIG.pop('pump'); turn = {n: [0, 0, 1, 0] for n in ('in_crankshaft', 'in_flexplate', 'in_crank_gear', 'in_pulley')}
    turn |= {'in_water_impeller': [0, *c([PUL['wp'][1]]), PUL['crank'][2] / PUL['wp'][2], 0], 'in_idler': [0, *c([y]), -N_CR / N_ID, 0], 'in_oil_rotor': [0, 0, 1, -pump_['start']], 'in_oil_rotor_outer': [pump_['e'], 0, pump_['inner'] / pump_['outer'], 0]}
    for s, n in ((1, 'b'), (-1, 'a')):
        for k in VALVE: turn |= {f'{q}_{k}_{n}': [*c(center(s, k)[:2]), .5, 0] for q in ('in_cam', 'in_vvt')}
    RIG.update(kind='piston', cycle=720, turn=turn, crank=CR / 100, rod=ROD / 100, bore=BORE / 200, top=DECK / 100, crown=.32, roof=.115, links=['in_link_a', 'in_link_b'], teeth=N_CR,
               cylinders=[dict(n=n, side=1 if n % 2 == 0 else -1, z=z / 100, pin=pin(n), fire=120 * ORDER[n]) for n, z in sorted(CYL.items())], lean=30, arm=ARM / 100, spring=.36,
               valves={k: dict(sign=q['sign'], face=c(q['face']), dir=[round(float(x), 5) for x in q['d']], tip=c(q['tip']), seat=c(q['seat']), pivot=c(q['piv']), gap=q['dz'] / 100, mid=q['mid'], half=q['half'], lift=q['lift'] / 100) for k, q in VALVE.items()},
               kit=dict(rod=['in_rod', 'in_rod_bearing'], piston=['in_piston', 'in_piston_rings', 'in_piston_pin'], valve=['in_valve_in', 'in_valve_ex'], spring=['in_spring'], rocker=['in_rocker'], lash=['in_lash']),
               cut={'alu': ['in_block', 'in_head_a', 'in_head_b', 'in_timing_cover', 'in_pan', 'in_water_pump', 'in_actuators_a', 'in_actuators_b', 'in_filter_housing', 'in_filter_cap', 'in_water_outlet', 'in_thermostat'], 'iron': ['in_liners', 'in_sump', 'in_head_gaskets_a', 'in_head_gaskets_b', 'in_front_seal', 'in_rear_seal', 'in_head_bolts_a', 'in_head_bolts_b', 'in_baffle', 'in_filter'], 'plastic': ['in_cover_a', 'in_cover_b'], 'steel': ['in_flexplate', 'in_pulley', 'in_water_impeller']}, whole=['steel'],
               # what turns see-through, one layer after the other
               clear=[['in_cover_a', 'in_cover_b', 'in_timing_cover', 'in_pan', 'in_sump', 'in_water_pump', 'in_actuators_a', 'in_actuators_b', 'in_filter_housing', 'in_filter_cap', 'in_water_outlet', 'in_thermostat'], ['in_block', 'in_head_a', 'in_head_b', 'in_head_gaskets_a', 'in_head_gaskets_b', 'in_rear_seal'], ['in_liners', 'in_cam_caps_a', 'in_cam_caps_b', 'in_main_caps', 'in_baffle', 'in_head_bolts_a', 'in_head_bolts_b']],
               apart=apart(), flow=flows()); seal(P, RIG); assert not [n for n in RIG['apart'] if n not in P and n not in KIT], [n for n in RIG['apart'] if n not in P and n not in KIT]


crank(); rod(); piston(); valves(); cams(); caps(); timing(); oil(); extras(); castings(); split(['in_cam_caps', 'in_cam_tensioners', 'in_actuators', 'in_coils', 'in_plugs', 'in_injectors', 'in_fuel_rails', 'in_head_bolts', 'in_head_gaskets']); rig()
if __name__ == '__main__': print(P.tris(), KIT.tris(), {k: sum(len(m.f) for m in v) for k, v in {**P, **KIT}.items()})
