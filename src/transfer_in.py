"""Inside the transfer case (VF2CM), for the view "Look inside". Space of its own: z runs forward along the main shaft, x leads to the front output shaft, so one plane goes through both.
`D` says how far behind the front face of the case something lies. Published: the low range of 2.57 to 1 and what is in the case, in which order. Tooth counts and sizes are drawn to fit. BUILDING.md says which is which."""
from geo import *
from dims import *
from gears import *
import sdf, chassis as out
from axles_in import bearing, oil_seal, spline_, along, unwrap, rounded2

TH = math.degrees(math.atan2(-out.FO[1], out.FO[0])); CD = float(np.hypot(*out.FO[:2])); D = lambda d: out.ZX0 - d; D_ = lambda a, b: (D(b), D(a))          # from .. to, front end first -> z, smaller first
P, KIT, RIG = Parts(), Parts(), {'at': [0, CY / 100, PZ / 100], 'tilt': TILT, 'roll': round(-TH, 5)}
def put(name, *ms): P.put(name, *[eng(m.r(Z_, -TH)) for m in unwrap(ms)])
def body(prof, n=56, mat='steel', x=0): return turn([(r, D(d)) for r, d in prof][::-1], n, mat).t(x, 0, 0)          # outline (radius, D) round a shaft
def rnd(d0, d1, r0, r1, mat='steel', x=0, n=56, b=.6): return ring_(r0, r1, *D_(d0, d1), mat, n, b).t(x, 0, 0)

# low range: the sun gear drives, the ring gear is held, the carrier turns 2.566 times slower
SUN, PLA, RNG, MOD = 53, 15, 83, 1.85; RP = (SUN + PLA) * MOD / 2; LOW = 1 + RNG / SUN
G0, G1 = 44, 70; ZG = (D(G0) + D(G1)) / 2
def low():
    z0, z1 = D_(G0, G1); a0 = [i * pi / 2 for i in range(4)]
    def phase(a): fs = a * SUN / (2 * pi) % 1; fp = (.5 - fs) % 1; return math.degrees(a + pi - fp * 2 * pi / PLA)
    st = [phase(a) for a in a0]; fp = (0 - math.radians(st[0])) * PLA / (2 * pi) % 1; rs = math.degrees(-fp * 2 * pi / RNG); RIG['sets'] = [dict(kit='ti_planet', sun='input', carrier='low', teeth=[SUN, PLA, RNG], R=RP / 100, z=ZG / 100, start=[round(s, 3) for s in st])]
    w = (z1 - z0) / 2 - .5; KIT.put('ti_planet', cog(PLA, MOD, -w, w, -1, inner=disc(5.6, 20)), *[lathe([(5.4, s * w), (9.6, s * w), (9.6, s * (w + .8)), (5.4, s * (w + .8)), (5.4, s * w)], (0, 0, 0), Z_, 22, 'bronze') for s in (1, -1)])
    put('ti_ring', cog(RNG, MOD, z0, z1, -1, True, outer=wave(85, 2.4, 6, .3), start=rs, mat='gear2'))
    # input shaft: splines for the transmission in front, the sun gear, and teeth for the sleeve of high range behind it
    put('ti_input', body([(15, -16), (20, -16), (20, 12), (24, 13), (24, 31), (30, 33), (30, 43), (15, 43)]), cog(SUN, MOD, z0 - 1, z1 + 1, 1, inner=disc(15, 40)), body([(15, 71), (33, 71), (33, 74), (15, 74)]), plate(wave(29.5, 3, 30).difference(disc(15)), *D_(74, 80), .5, 'steel', tol=0, crease=28), plate(disc(15.2).difference(wave(12.4, 1.4, 20)), *D_(-15, 20), .3, 'steel', tol=0, crease=28))
    h = [Point(RP * math.cos(a), RP * math.sin(a)).buffer(5.4, 5) for a in a0]; g = disc(76, 72).difference(disc(34, 48)); put('ti_carrier', plate(g, *D_(38.6, 42.6), .8, 'gear2', crease=30), body([(47.5, 71.6), (76, 71.6), (76, 76), (60, 79), (52, 84), (52, 95), (45.6, 95), (45.6, 88), (47.5, 84)], 64, 'gear2'), plate(disc(46.4, 56).difference(wave(42.2, 3, 30)), *D_(89.5, 94.6), .3, 'gear2', tol=0, crease=28), *[cyl((p.centroid.x, p.centroid.y, D(76)), (p.centroid.x, p.centroid.y, D(38.2)), 5.3, .4, 16, 'steel') for p in h])
    o = math.asin(min(.99, (PLA * MOD / 2 + 3) / RP)); lo, hi = SUN * MOD / 2 + 3, RNG * MOD / 2 - 3; bridges = [Polygon([(r * math.cos(a + pi / 4 + s * (pi / 4 - o) * .92), r * math.sin(a + pi / 4 + s * (pi / 4 - o) * .92)) for r, s in ((lo, -.9), (hi, -1), (hi, 0), (hi, 1), (lo, .9))]) for a in a0]; put('ti_carrier', *[plate(b.buffer(-.6).buffer(.6, 3), *D_(42.4, 72), .5, 'gear2') for b in bridges])


# ------------------------------------------------------------------ main shaft with its two sleeves
def main():
    put('ti_output', cyl((0, 0, D(62)), (0, 0, D(84)), 13.6, 1, 32, 'steel'), cyl((0, 0, D(83)), (0, 0, D(196)), 21, .8, 36, 'steel'), spline_(29.2, 30, D(82), D(114), 2.2), body([(20, 81), (27, 81), (27, 115), (20, 115)]), cyl((0, 0, D(195)), (0, 0, D(214)), 20, .6, 32, 'steel'), spline_(19.4, 28, D(210), D(256)), cyl((0, 0, D(255)), (0, 0, D(266)), 13, 1, 24, 'steel'))
    put('ti_range_sleeve', body([(30.4, 75), (41, 75), (41, 97.4), (36, 98.4), (36, 104), (44, 104.6), (44, 107), (30.4, 107)], 60, 'gear2'), plate(wave(40.8, 3.6, 30, .46).difference(disc(38)), *D_(82, 87), .4, 'gear2', tol=0, crease=28), plate(disc(31, 60).difference(wave(28.9, 1.6, 30, .46)), *D_(75.2, 106.8), .2, 'gear2', tol=0, crease=28))
    put('ti_front_hub', body([(20.6, 117), (27, 117), (29, 119), (29, 129), (27, 131), (20.6, 131)], 56, 'gear2'), plate(wave(34.6, 2.2, 36, .46).difference(disc(28)), *D_(117.4, 130.6), .4, 'gear2', tol=0, crease=28))
    put('ti_front_sleeve', body([(37.4, 116), (47, 116), (47, 119), (42.4, 119.6), (42.4, 125.4), (47, 126), (47, 128), (37.4, 128)], 60, 'gear2'), plate(disc(38, 72).difference(wave(34.9, 2.2, 36, .46)), *D_(116.2, 127.8), .2, 'gear2', tol=0, crease=28)); put('ti_synchro', plate(wave(37.2, 1.8, 36, .4).difference(disc(31.5)), *D_(131.4, 133.6), .3, 'bronze', tol=0, crease=28), body([(31.4, 131), (35, 131), (33.4, 137), (30.4, 137)], 48, 'bronze'))
    # chain with its two sprockets and the front output shaft
    n = 31; pt = 9.525; r = pt / 2 / math.sin(pi / n); path, L, _ = loop([(0, 0, r, 1), (CD, 0, r, 1)]); k = 2 * round(L / pt / 2); q = np.concatenate([path, path[:1]]); a = arclen(q); at = np.stack([np.interp(np.arange(k) * a[-1] / k, a, q[:, i]) for i in (0, 1)], 1)
    def start(c): w = at - A(c, 0)[:2]; R = np.linalg.norm(w, axis=1); near = np.where(R < R.min() + .3)[0]; near = np.array(sorted(near, key=lambda i: (i + (k // 2 if near[-1] - near[0] > k / 2 else 0)) % k)); i = near[len(near) // 2]; return math.degrees(math.atan2(w[i, 1], w[i, 0]))
    def sprocket(c, bore): return plate(disc(r + 2.4, 96).difference(unary_union([Point(r * math.cos(t), r * math.sin(t)).buffer(3.4, 3) for t in np.arange(n) * 2 * pi / n + math.radians(start(c))])).difference(disc(bore, 48)), *D_(140, 162), 0, 'gear2', at=(c, 0, 0), crease=26, tol=.03)
    zc = D(151); RIG.update(links=['ti_link_a', 'ti_link_b'], teeth=n, chains={'ti_chain': dict(path=np.round(path / 100, 4).tolist(), z=zc / 100, n=k // 2)}); put('ti_chain', sweep(np.column_stack([path, np.full(len(path), zc)]), rrect(9, 20, 1, 1), 'steel_dark', up=(0, 0, 1), closed=True, fixed=True))
    dog = unary_union([Point(0, 0).buffer(4.5, 6), Point(pt, 0).buffer(4.5, 6), sbox(0, -3.6, pt, 3.8)]); KIT.put('ti_link_a', *[plate(dog, z, z + 1.9, .2, 'steel') for z in (-10.4, -5.4, -.95, 3.5, 8.5)], *[cyl((x, 0, -10.6), (x, 0, 10.6), 1.8, .2, 8, 'steel_dark') for x in (0, pt)]); KIT.put('ti_link_b', *[plate(dog, z, z + 1.9, .2, 'steel_dark') for z in (-7.9, -3.3, 1.3, 6)])
    put('ti_sprocket', sprocket(0, 24.6), plate(wave(37.2, 1.9, 36, .46).difference(disc(24.6)), *D_(134, 138), .3, 'gear2', tol=0, crease=28), body([(24.6, 138), (34, 138), (34, 140), (24.6, 140)], 48, 'gear2'), *[cyl((22.8 * math.cos(t), 22.8 * math.sin(t), D(161)), (22.8 * math.cos(t), 22.8 * math.sin(t), D(136)), 1.7, .2, 8, 'chrome') for t in np.arange(20) * pi / 10])
    put('ti_front_output', sprocket(CD, 20), cyl((CD, 0, D(184)), (CD, 0, D(-2)), 20.4, 1, 36, 'steel'), cyl((CD, 0, D(-1)), (CD, 0, D(-26)), 15, 1, 28, 'steel')); put('ti_front_flange', body([(15.4, -14), (52, -14), (52, -4), (36, 2), (33, 14), (15.4, 14)][::-1], 44, 'steel_dark', CD), nut((CD, 0, D(-16)), Z_, 27, 12, 15, 4))
    put('ti_rear_flange', body([(20.2, 206), (34, 206), (38, 236), (56, 242), (56, 254), (24, 254), (24, 258), (20.2, 258)], 44, 'steel_dark'), nut((0, 0, D(259)), (0, 0, -1), 27, 10, 13, 4))


def rest():
    # bearings, seals, and the pump that lifts the oil to the bearings at the top
    put('ti_bearings', rnd(13, 30, 24.2, 31), rnd(13, 30, 40, 46.8), *[ball((35.6 * math.cos(t), 35.6 * math.sin(t), D(21.5)), 6.2, 12, 'chrome') for t in np.arange(11) * 2 * pi / 11], rnd(178, 194, 21.2, 27), rnd(178, 194, 38, 44.8), *[ball((32.4 * math.cos(t), 32.4 * math.sin(t), D(186)), 6, 12, 'chrome') for t in np.arange(10) * pi / 5],
        *[m for d0, d1 in ((20, 36), (167, 181)) for m in (rnd(d0, d1, 20.6, 26, x=CD), rnd(d0, d1, 34, 39.8, x=CD), *[ball((CD + 30 * math.cos(t), 30 * math.sin(t), D((d0 + d1) / 2)), 5.4, 12, 'chrome') for t in np.arange(10) * pi / 5])])
    put('ti_seals', *[m.t(CD, 0, D(8)) for m in oil_seal(0, 33, 42)], *[m.t(0, 0, D(213)) for m in oil_seal(0, 34, 45, -1)])
    t = np.linspace(0, 2 * pi, 120, endpoint=False); inn = Polygon(np.stack([(27 + 2.4 * np.cos(6 * t)) * np.cos(t), (27 + 2.4 * np.cos(6 * t)) * np.sin(t)], 1)); o = Polygon(np.stack([(29.6 + 2.4 * np.cos(7 * t)) * np.cos(t), (29.6 + 2.4 * np.cos(7 * t)) * np.sin(t)], 1)); put('ti_pump', plate(inn.difference(disc(21.2)), *D_(166.4, 174), .3, 'steel', crease=30)); put('ti_pump_ring', plate(disc(38, 64).difference(o), *D_(166.4, 174), .3, 'steel_dark', crease=30).t(2.5, 0, 0)); put('ti_pump_plate', plate(disc(46, 64).difference(disc(22)), *D_(174.6, 177.4), .6, 'steel_dark'))
    # two forks on their rails: one for the range, one for the front axle
    def fork(c, r0, d, y, w=2.6):
        x = 110; a = math.atan2(y, x); arc = [(r0 * math.cos(a + t), r0 * math.sin(a + t)) for t in np.linspace(-1.5, 1.5, 21)]; outer = [((r0 + 8 - 3 * abs(t) ** 2 / 2.2) * math.cos(a + t), (r0 + 8 - 3 * abs(t) ** 2 / 2.2) * math.sin(a + t)) for t in np.linspace(1.5, -1.5, 21)]; u = A(math.cos(a), math.sin(a)); v = A(-u[1], u[0]); L = math.hypot(x, y); web = Polygon([tuple(u * (r0 + 3) + v * 24), tuple(u * L + v * 10), tuple(u * L - v * 10), tuple(u * (r0 + 3) - v * 24)]).difference(disc(r0 + 1)); put(c, plate(unary_union([Polygon(arc + outer), web]).buffer(-1.2).buffer(1.2, 4), *D_(d - w, d + w), .8, 'forged'), rnd(d - 13, d + 13, 9, 14.5, 'forged', n=30).t(x, y, 0)); return x, y
    x, y = fork('ti_range_fork', 37, 101, 34); put('ti_range_fork', cyl((x, y, D(60)), (x, y, D(196)), 8.8, 1, 22, 'steel')); x, y = fork('ti_front_fork', 43.4, 122.5, -34); put('ti_front_fork', cyl((x, y, D(82)), (x, y, D(196)), 8.8, 1, 22, 'steel'))
    put('ti_magnet', cyl((CD - 34, -40, D(160)), (CD - 34, -40, D(154)), 13, 1, 28, 'steel_dark')); P['ti_motor'] = [m.copy() for m in out.P['transfer_actuator']]
    for n in ('transfer_fill', 'transfer_drain'): P.put('ti_plugs', *[m.copy() for m in out.P[n]])
    # the case: two castings with the flange between them, hollow
    ff, dd, bp, solid = out.solid_transfer(); solid = solid.r(Z_, TH); c = lambda x, d0, d1, r, k=0: sdf.cyl((x, 0, D(d1)), (x, 0, D(d0)), r, k); O2 = (CD, 0); inner = [sdf.U(6, sdf.slab((0, 0), O2, 103, 73, D(164), D(76), 8, 1), sdf.cyl((CD, 0, D(164)), (CD, 0, D(46)), 60, 6)), c(0, 33, 80, 88.2, 1), c(0, 12, 31, 47, 1), c(0, -40, 34, 41, 1), c(0, 160, 178, 46.4, 1), c(0, 176, 195, 45, 1), c(0, 190, 206, 40, 1), c(0, 205, 260, 45.4, 1), c(CD, 19, 37, 40, 1), c(CD, 36, 60, 34, 2), c(CD, 2, 14, 42.4, 1), c(CD, -30, 22, 36, 1), c(CD, 160, 182, 40, 1), *[sdf.cyl((110, y, D(200)), (110, y, D(60)), 9.2, 0) for y in (34, -34)]]
    whole = sdf.D(2.2, solid, *inner); hold = sdf.U(2, *[sdf.D(1, sdf.cyl((110, y, D(d1)), (110, y, D(d0)), 17, 2), sdf.cyl((110, y, D(d1 + 9)), (110, y, D(d0 - 9)), 9, 0)) for y, d0, d1 in ((34, 178, 200), (-34, 178, 200))])
    cutz = lambda lo, hi: sdf.box((60, 0, (lo + hi) / 2), (900, 900, hi - lo), 0); put('ti_case_front', sdf.skin(sdf.I(0, whole, cutz(D(123), D(-40))), 3, 30000, 'cast_alu', 48, snap=3, agg=6, crumbs=600)); put('ti_case_rear', sdf.skin(sdf.I(0, sdf.U(3, whole, hold), cutz(D(320), D(123.4))), 3, 30000, 'cast_alu', 48, snap=3, agg=6, crumbs=600), *[bolt(tuple(rot(Z_, TH) @ (b + A(0, 0, out.ZX0 - 134))), (0, 0, -1), 14) for b in bp])


# ------------------------------------------------------------------ how it moves, comes apart, and which way the drive takes
def rig():
    M_ = dict(d=[0, 0, -1]); F_ = dict(p=[CD / 100, 0, 0], d=[0, 0, -1]); RIG.update(kind='drive', turn={**{n: dict(M_, m='input') for n in ('ti_input',)}, 'ti_carrier': dict(M_, m='low'), **{n: dict(M_, m='out') for n in ('ti_output', 'ti_range_sleeve', 'ti_front_hub', 'ti_front_sleeve', 'ti_synchro', 'ti_pump', 'ti_rear_flange')}, 'ti_pump_ring': dict(p=[.025, 0, 0], d=[0, 0, -1], m='out', k=6 / 7), 'ti_sprocket': dict(M_, m='fprop'), **{n: dict(F_, m='fprop') for n in ('ti_front_output', 'ti_front_flange')}},
               chain='fprop', slide={**{n: dict(by=[0, 0, -.08], s='low') for n in ('ti_range_sleeve', 'ti_range_fork')}, **{n: dict(by=[0, 0, -.1], s='four') for n in ('ti_front_sleeve', 'ti_front_fork')}},
               cut={'alu': ['ti_case_front', 'ti_case_rear', 'ti_motor', 'ti_plugs'], 'steel': ['ti_ring', 'ti_carrier', 'ti_range_sleeve', 'ti_front_sleeve', 'ti_front_hub', 'ti_synchro', 'ti_sprocket', 'ti_bearings', 'ti_seals', 'ti_pump', 'ti_pump_ring', 'ti_pump_plate', 'ti_rear_flange', 'ti_front_flange']}, whole=['steel'], clear=[['ti_case_front', 'ti_case_rear', 'ti_motor', 'ti_plugs'], ['ti_bearings', 'ti_ring', 'ti_carrier', 'ti_seals', 'ti_pump_plate']])
    go = {'ti_front_flange': (560, 0, .36), 'ti_case_front': (455, 0, .42), 'ti_ring': (330, .05, .5), 'ti_input': (225, .12, .6), 'ti_carrier': (150, .2, .7), 'ti_planet': (150, .2, .7), 'ti_range_sleeve': (104, .3, .8), 'ti_range_fork': (104, .3, .8), 'ti_front_sleeve': (72, .4, .95), 'ti_front_fork': (72, .4, .95), 'ti_front_hub': (54, .45, 1), 'ti_synchro': (40, .5, 1),
          'ti_sprocket': (-150, .2, .75), 'ti_chain': (-150, .2, .75), 'ti_front_output': (-150, .2, .75), 'ti_pump': (-196, .15, .65), 'ti_pump_ring': (-212, .12, .62), 'ti_pump_plate': (-232, .1, .6), 'ti_case_rear': (-330, 0, .5), 'ti_magnet': (-250, .06, .56), 'ti_plugs': (-420, 0, .44), 'ti_motor': (-470, 0, .4), 'ti_rear_flange': (-420, 0, .4)}
    RIG['apart'] = {n: [0, 0, z / 100, a, b] for n, (z, a, b) in go.items()}; line = lambda p, s=1: [[round(s * x / 100, 4), 0, round(D(d) / 100, 4)] for x, d in rounded2(p, 8)]; f = [dict(p=line([(0, -70), (0, 42)]), by='input'), dict(p=line([(0, 118), (0, 330)]), by='out')]
    for s in (1, -1): f += [dict(p=line([(0, 40), (4, 58), (24, 72), (35, 78), (36, 88), (28, 98), (6, 108), (0, 120)], s), by='high'), dict(p=line([(0, 40), (20, 46), (50, 57), (RP, 57), (RP, 74), (56, 84), (44, 92), (38, 102), (28, 108), (6, 114), (0, 124)], s), by='low')]
    f.append(dict(p=line([(0, 118), (24, 121), (40, 124), (40, 136), (36, 146), (50, 151), (CD - 50, 151), (CD - 8, 150), (CD, 140), (CD, -80)]), by='fprop')); RIG['flow'] = dict(power=dict(hue=0x1fd17a, size=.075, gap=.27, pace=3, lines=f)); seal(P, RIG)


low(); main(); rest(); rig()
if __name__ == '__main__': print(P.tris(), KIT.tris(), round(LOW, 3), {k: sum(len(m.f) for m in v) for k, v in {**P, **KIT}.items()})
