"""Inside the two differentials, for the view "Look inside". Each has a space of its own: 0,0,0 is where pinion and axle shafts would cross, x runs along the axle, z along the pinion.
Published: 43 and 11 teeth (3.909 to 1), and the size of the ring gears. The rest is drawn to fit into the castings of chassis.py. BUILDING.md says which is which.

The truck drives forward when the driveshafts turn clockwise, seen from the front. So the ring gear lies on the driver's side of the pinion at the rear, and on the passenger's side at the front."""
from types import SimpleNamespace
from geo import *
from dims import *
from gears import *
import sdf, chassis as out

NR, NP, NS, NX = 43, 11, 16, 10          # teeth: ring gear, pinion, side gears, spider gears
MAIN = NR / NP
def along(m, a, e0=(0, 1, 0)):
    """something made round z -> its shaft along a, with its angle 0 towards e0"""
    a, e0 = unit(A(a)), unit(A(e0)); return m.x(np.stack([e0, np.cross(a, e0), a], 1))
def unwrap(ms): return [q for m in ms for q in (m if isinstance(m, (list, tuple)) else [m])]


# ------------------------------------------------------------------ what both have
def bearing(z0, z1, r0, r1, n=16, wide=-1):
    """tapered roller bearing round z. wide: at which end the rollers are farther out"""
    h = z1 - z0; d = r1 - r0; k = .1 * d * wide; a, b = r0 + .28 * d, r0 + .74 * d; i = turn([(r0, z0), (a - k, z0), (a + k, z1), (r0, z1)], 40, 'steel'); o = turn([(b - k, z0 + .08 * h), (r1, z0 + .08 * h), (r1, z1 - .08 * h), (b + k, z1 - .08 * h)], 40, 'steel'); m = (a + b) / 2
    return [i, o] + [cone((( m - k) * math.cos(t), (m - k) * math.sin(t), z0 + .14 * h), ((m + k) * math.cos(t), (m + k) * math.sin(t), z1 - .14 * h), .2 * d - .03 * d * wide, .2 * d + .03 * d * wide, 10, 'chrome') for t in np.arange(n) * 2 * pi / n]
def oil_seal(z, r0, r1, out_=1): return [turn([(r0 + 3, z - 5 * out_), (r1, z - 5 * out_), (r1, z + 5 * out_), (r0 + 4, z + 5 * out_), (r0, z + 1 * out_), (r0 + 2, z - 2 * out_)][::out_], 44, 'rubber'), turn([(r1 - 1.2, z - 5.6 * out_), (r1 + .6, z - 5.6 * out_), (r1 + .6, z + 5.6 * out_), (r0 + 5, z + 5.6 * out_), (r0 + 5, z + 4.6 * out_), (r1 - 1.2, z + 4.6 * out_)][::out_], 44, 'steel_dark')]
def spline_(r, n, z0, z1, d=1.4, mat='steel'): return plate(wave(r - d, d, n), min(z0, z1), max(z0, z1), .4, mat, tol=0, crease=28)
def spider(r, face):
    """round z, with a tooth where it meets the side gears"""
    q = r * NX / NS; d = cone_of(NX, NS); Ro = q / math.sin(d); m = 2 * q / NX; return bevel(NX, NS, q, face, [(q - 3.2, Ro * math.cos(d) + m * 1.6), (q * .38, Ro * math.cos(d) + m * 2), (q * .38, (Ro - face) * math.cos(d) + 2.4)], lash=.05, slices=3)
def side_gear(r, face, bore, hub):
    d = cone_of(NS, NX); Ro = r / math.sin(d); m = 2 * r / NS; z = Ro * math.cos(d); return bevel(NS, NX, r, face, [(r - 1, z + m * 2), (hub, z + m * 2.2), (hub, z + m * 4), (bore, z + m * 4), (bore, (Ro - face) * math.cos(d) + 3.4)], start=180 / NS, lash=.05, slices=3)
def ring_and_pinion(r, face, bore, thick, shaft, a1, a2):
    """a1: where the pinion's shaft leads, a2: to which side the ring gear's back looks"""
    rp = r * NP / NR; Ro = r / math.sin(cone_of(NR, NP)); sm = (Ro - face) * NP / math.hypot(NP, NR); pin = bevel(NP, NR, rp, face, shaft + [(-(sm - 5), (Ro - face) * NR / math.hypot(NP, NR) - 2)], 33, 0, 'gear2'); back = rp + 1.15 * 2 * r / NR + thick
    return along(bevel(NR, NP, r, face, [(r - 1.5, back), (bore, back), (bore, back - thick - 5)], -33, 180 / NR, 'gear2'), a2, a1), along(pin, a1, a2), back


def flows(way, legs):
    """the drive: in through the pinion, out through the two side gears. way: places x, z in the plane of both shafts. legs: name of the wheel -> places"""
    r3 = lambda p: [[round(x / 100, 4), 0, round(z / 100, 4)] for x, z in p]; return dict(power=dict(hue=0x1fd17a, size=.075, gap=.27, pace=3, lines=[dict(p=r3(rounded2(way, 9)), by='prop')] + [dict(p=r3(rounded2(p, 9)), by=k) for k, p in legs]))
def rounded2(p, r):
    p = [A(*q) for q in p]; o = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]): u, v = b - a, c - b; e = min(r, .45 * np.linalg.norm(u), .45 * np.linalg.norm(v)); s, t = b - unit(u) * e, b + unit(v) * e; o += [(1 - k) ** 2 * s + 2 * k * (1 - k) * b + k * k * t for k in np.linspace(0, 1, 5)]
    return [tuple(q) for q in o + [p[-1]]]


# ------------------------------------------------------------------ rear: ring gear of 8.75 inches, four spider gears, and the locker that a magnet closes
def rear():
    P, KIT = Parts(), Parts(); O = RD + A(0, 2, 0); put = lambda n, *ms: P.put(n, *[m.t(O) for m in unwrap(ms)]); r = 110
    ring, pin, back = ring_and_pinion(r, 33, 71, 15, [(32, 119), (27, 121), (27, 150), (24, 153), (24, 193), (19.5, 196), (19.5, 216), (17, 219), (17, 268)], (0, 0, 1), (1, 0, 0)); fl = back + 12
    put('rx_ring', ring); put('rx_ring_bolts', *[bolt((fl, 88 * math.cos(t), 88 * math.sin(t)), (1, 0, 0), 14, 9) for t in np.arange(10) * pi / 5]); put('rx_pinion', pin, spline_(18.4, 24, 224, 262))
    put('rx_flange', along(turn([(17.4, 226), (34, 226), (38, 240), (56, 246), (56, 257), (24, 257), (24, 262), (17.4, 262)], 44, 'steel_dark'), (0, 0, 1)), nut((0, 0, 263), (0, 0, 1), 30, 14, 20, 5)); put('rx_seal', *[along(m, (0, 0, 1)) for m in oil_seal(231, 34, 44)])
    put('rx_pinion_bearings', *[along(m, (0, 0, 1)) for m in bearing(123, 149, 27, 56, 15) + bearing(197, 215, 19.5, 43, 14, 1)], along(ring_(24.4, 30, 155, 191, 'steel_dark', 36, .4), (0, 0, 1)))
    # the case that carries the spider gears, with windows between them
    c = sdf.U(5, sdf.ball((0, 0, 0), 57), sdf.cyl((fl, 0, 0), (back, 0, 0), 105, 1.5), sdf.cyl((30, 0, 0), (back, 0, 0), 69.6, 2), sdf.cyl((-64, 0, 0), (-34, 0, 0), 66, 3), sdf.cyl((-112, 0, 0), (96, 0, 0), 30, 1))
    hole = [sdf.ball((0, 0, 0), 47.4), sdf.cyl((-54, 0, 0), (-10, 0, 0), 51, 1), sdf.cyl((10, 0, 0), (45, 0, 0), 40, 2), sdf.cyl((-130, 0, 0), (130, 0, 0), 18.6, 0), *[sdf.cyl((0, y * 90, z * 90), (0, 0, 0), 8.6, 0) for y, z in ((1, 0), (-1, 0), (0, 1), (0, -1))], *[sdf.box((-2, y * 46, z * 46), (44, 34, 34), 8) for y in (1, -1) for z in (1, -1)], *[sdf.cyl((-70, 45 * math.cos(t), 45 * math.sin(t)), (-48, 45 * math.cos(t), 45 * math.sin(t)), 3.8, 0) for t in np.arange(4) * pi / 2 + pi / 4]]
    put('rx_case', sdf.skin(sdf.D(1.5, c, *hole), 2.6, 26000, 'cast_iron', 50, snap=3)); put('rx_cross', cyl((0, -54, 0), (0, 54, 0), 8.3, 1, 24, 'steel'), cyl((0, 0, -54), (0, 0, 54), 8.3, 1, 24, 'steel'), rbox((0, 0, 0), (17, 24, 24), 3, 1, 'steel'))
    KIT.put('rx_spider', spider(36, 14)); gear = side_gear(36, 14, 16.8, 26); put('rx_side_l', along(gear, (1, 0, 0), (0, 0, 1))); put('rx_side_r', along(gear, (-1, 0, 0), (0, 0, 1)), along(plate(wave(33.6, 5, 18).difference(disc(25)), 35.5, 42, .6, 'gear', tol=0, crease=28), (-1, 0, 0), (0, 0, 1)))
    for s, n in ((1, 'l'), (-1, 'r')): put('rx_shaft_' + n, along(spline_(17.6, 30, 18, 60), (s, 0, 0)), cyl((s * 58, 0, 0), (s * 345, 0, 0), 16, 1, 28, 'steel'))
    put('rx_bearings', *[along(m, (1, 0, 0)) for m in bearing(76, 96, 30, 55, 18, -1)], *[along(m, (-1, 0, 0)) for m in bearing(92, 112, 30, 55, 18, -1)])
    # locker: the coil stands still. Under current it drags the cam ring, whose slopes push four pins and the lock ring towards the side gear
    put('rx_coil', along(turn([(35, 90), (62, 90), (62, 70), (58, 70), (58, 86), (39, 86), (39, 70), (35, 70)], 56, 'steel_dark'), (-1, 0, 0)), along(ring_(40, 57, 71.5, 85.4, 'copper', 56, 1.5), (-1, 0, 0)), tube(spline([(-80, 58, 12), (-84, 74, 24), (-72, 92, 60), (-48, 96, 96)], 8), 2.6, 8, 'orange'))
    put('rx_cam', along(plate(wave(58, 4, 3, .5).difference(disc(33)), 64.8, 69, .6, 'steel', tol=0), (-1, 0, 0)), *[rbox((-63.6, 45 * math.cos(t), 45 * math.sin(t)), (2.6, 13, 9), 1, 1, 'steel_dark', rot((1, 0, 0), math.degrees(t))) for t in np.arange(4) * pi / 2 + pi / 4])
    put('rx_lock', along(plate(disc(49.4, 72).difference(wave(34.2, 5.2, 18, .55, 10)), 46.8, 53, .6, 'gear2', tol=0, crease=28), (-1, 0, 0), (0, 0, 1)), *[cyl((-62, 45 * math.cos(t), 45 * math.sin(t)), (-52, 45 * math.cos(t), 45 * math.sin(t)), 3.5, .5, 12, 'steel') for t in np.arange(4) * pi / 2 + pi / 4])
    # castings, hollow: the carrier with the pinion's bore and the two bearing seats, and the axle housing, cut off beside it
    o = O; q = lambda *v: tuple(o + A(*v)); bore = sdf.U(3, sdf.cyl(q(0, 0, 40), q(0, 0, 122), 50, 6), sdf.cyl(q(0, 0, 110), q(0, 0, 150.5), 56.5, 1), sdf.cyl(q(0, 0, 140), q(0, 0, 200), 38, 3), sdf.cyl(q(0, 0, 196), q(0, 0, 222), 43.4, 1), sdf.cyl(q(0, 0, 215), q(0, 0, 300), 44.6, 1)); room = sdf.U(8, sdf.cyl(q(-70, 0, 0), q(80, 0, 0), 116, 10), sdf.ball(q(0, 0, 10), 108))
    ears = [sdf.D(2, sdf.U(6, sdf.cyl(q(a, 0, 0), q(b, 0, 0), 68, 3), sdf.box(q((a + b) / 2, 0, 40), (b - a, 118, 80), 6)), sdf.cyl(q(a - 9, 0, 0), q(b + 9, 0, 0), 55.4, 0)) for a, b in ((74, 98), (-114, -90))]
    put_ = lambda n, *ms: P.put(n, *unwrap(ms)); put_('rx_carrier', sdf.skin(sdf.U(3, sdf.D(2.5, out.solid_rear_carrier(), bore, room), *ears), 3, 30000, 'cast_iron', 50, snap=3, agg=6, crumbs=600), *[m.copy() for m in out.P['rear_diff_carrier'][1:]])
    x, y, z = RD; far = 335; shell = sdf.I(0, out.solid_rear_axle(), sdf.box((x, y, z), (2 * far, 460, 460), 0)); inner = sdf.U(20, sdf.cyl((x, y, z + 90), (x, y, z - 52), 154, 26), sdf.ball((x + 14, y, z - 40), 129, (1, 1, .82)), *[sdf.U(20, sdf.cone((s * 80, y, z), (s * 320, y, z), 84, 34), sdf.cyl((s * 300, y, z), (s * 400, y, z), 34, 0)) for s in (1, -1)]); put_('rx_axle', sdf.skin(sdf.D(2, shell, inner), 4, 30000, 'iron_dark', 46, snap=3, agg=6, crumbs=600))
    for n in ('rear_diff_fill', 'rear_diff_drain'): put_('rx_plugs', *[m.copy() for m in out.P[n]])
    put_('rx_wiring', *[m.copy() for m in out.P['rear_locker_wiring'] if m.mat != 'rubber'])          # without the harness, only the plug and the switch
    X = lambda m: dict(d=[1, 0, 0], m=m); Zb = lambda m: dict(d=[0, 0, -1], m=m)
    go = {'rx_axle': (0, 0, -700, 0, .5), 'rx_plugs': (0, 0, -700, 0, .5), 'rx_carrier': (0, 0, 470, 0, .5), 'rx_wiring': (-60, 190, 470, 0, .45), 'rx_flange': (0, 0, 720, 0, .4), 'rx_seal': (0, 0, 620, .04, .44), 'rx_pinion_bearings': (0, 0, 300, .1, .6), 'rx_pinion': (0, 0, 170, .2, .7), 'rx_shaft_l': (640, 0, 0, .05, .55), 'rx_shaft_r': (-700, 0, 0, .05, .55), 'rx_bearings': (0, 0, 0, .3, .8), 'rx_ring_bolts': (450, 0, 0, .15, .6), 'rx_ring': (300, 0, 0, .2, .7), 'rx_case': (190, 0, 0, .3, .85), 'rx_side_l': (74, 0, 0, .45, 1), 'rx_side_r': (-74, 0, 0, .45, 1), 'rx_cross': (0, 0, 0, .5, 1), 'rx_spider': (0, 0, 46, .5, 1), 'rx_lock': (-150, 0, 0, .35, .9), 'rx_cam': (-230, 0, 0, .28, .8), 'rx_coil': (-310, 0, 0, .2, .7)}
    del go['rx_bearings'], go['rx_cross']
    way = [(0, 300), (0, 96), (24, 104), (40, 96), (50, 88), (56, 74), (56, 55), (30, 50), (0, 47), (0, 40)]
    RIG = dict(kind='drive', at=[round(float(v) / 100, 5) for v in O], tilt=0, turn={**{n: Zb('prop') for n in ('rx_pinion', 'rx_flange')}, **{n: X('rring') for n in ('rx_ring', 'rx_ring_bolts', 'rx_case', 'rx_cross', 'rx_cam', 'rx_lock')}, **{n: X('rl') for n in ('rx_side_l', 'rx_shaft_l')}, **{n: X('rr') for n in ('rx_side_r', 'rx_shaft_r')}},
               spiders=dict(node='rx_spider', at=[[0, 0, 1], [0, 1, 0], [0, 0, -1], [0, -1, 0]], orbit='rring', spin='rspin'), slide={'rx_lock': dict(by=[.062, 0, 0], s='lock'), 'rx_cam': dict(by=[.006, 0, 0], s='lock')},
               cut={'iron': ['rx_carrier'], 'alu': ['rx_axle', 'rx_plugs'], 'steel': ['rx_ring', 'rx_case', 'rx_bearings', 'rx_pinion_bearings', 'rx_coil', 'rx_cam', 'rx_lock']}, whole=['steel'], clear=[['rx_axle', 'rx_carrier', 'rx_plugs'], ['rx_case', 'rx_bearings', 'rx_pinion_bearings']],
               apart={k: [round(x / 100, 3) for x in v[:3]] + list(v[3:]) for k, v in go.items()}, flow=flows(way, [('rl', [(0, 40), (0, 32), (24, 27), (38, 10), (44, 0), (345, 0)]), ('rr', [(0, 40), (0, 32), (-24, 27), (-38, 10), (-44, 0), (-345, 0)])]))
    RIG['flow']['power']['lines'].append(dict(p=[[round(x / 100, 4), 0, round(z / 100, 4)] for x, z in rounded2([(30, 52), (-30, 54), (-50, 46), (-44, 34), (-60, 6), (-90, 0)], 8)], by='lock')); seal(P, RIG); return SimpleNamespace(P=P, KIT=KIT, RIG=RIG)


# ------------------------------------------------------------------ front: ring gear of 8 inches, two spider gears, and the sleeve that joins the passenger's side for 4WD
def front():
    P, KIT = Parts(), Parts(); O = A(112, FD[1], FD[2]); put = lambda n, *ms: P.put(n, *[m.t(O) for m in unwrap(ms)]); r = 96; b = (0, 0, -1)
    ring, pin, back = ring_and_pinion(r, 29, 61, 12, [(28, 104), (24, 106), (24, 130), (21, 133), (21, 178), (17, 181), (17, 200), (15, 203), (15, 252)], b, (-1, 0, 0)); fl = back + 10
    put('fx_ring', ring); put('fx_ring_bolts', *[bolt((-fl, 76 * math.cos(t), 76 * math.sin(t)), (-1, 0, 0), 14, 8) for t in np.arange(10) * pi / 5]); put('fx_pinion', pin, along(spline_(16.2, 22, 210, 248), b))
    put('fx_flange', along(turn([(15.4, 218), (33, 218), (35, 228), (50, 234), (50, 244), (22, 244), (22, 249), (15.4, 249)], 44, 'steel_dark'), b).t(0, 0, -40), nut((0, 0, -290), b, 27, 13, 18, 4)); put('fx_pinion', cyl((0, 0, -248), (0, 0, -292), 14.6, 1, 24, 'steel')); put('fx_seal', *[along(m, b) for m in oil_seal(250, 33, 42)])
    put('fx_pinion_bearings', *[along(m, b) for m in bearing(108, 129, 24, 43, 15) + bearing(182, 198, 17, 38, 14, 1)], along(ring_(21.4, 26, 135, 176, 'steel_dark', 36, .4), b))
    c = sdf.U(5, sdf.ball((0, 0, 0), 48.5), sdf.cyl((-fl, 0, 0), (-back, 0, 0), 92, 1.5), sdf.cyl((-28, 0, 0), (-back, 0, 0), 59.6, 2), sdf.cyl((-78, 0, 0), (74, 0, 0), 26, 1))
    hole = [sdf.ball((0, 0, 0), 40.4), sdf.cyl((-36, 0, 0), (36, 0, 0), 32, 2), sdf.cyl((-130, 0, 0), (130, 0, 0), 16.2, 0), sdf.cyl((0, 0, -90), (0, 0, 90), 7.7, 0), *[sdf.box((4, y * 44, 0), (52, 40, 58), 10) for y in (1, -1)]]
    put('fx_case', sdf.skin(sdf.D(1.5, c, *hole), 2.4, 22000, 'cast_iron', 50, snap=3)); put('fx_cross', cyl((0, 0, -47), (0, 0, 47), 7.4, 1, 24, 'steel'))
    KIT.put('fx_spider', spider(30, 12)); gear = side_gear(30, 12, 14.6, 22); put('fx_side_l', along(gear, (1, 0, 0), (0, 0, 1))); put('fx_side_r', along(gear, (-1, 0, 0), (0, 0, 1)))
    # driver's side: a stub that carries the half shaft. Passenger's side: a long shaft in two pieces, with the sleeve over the joint
    put('fx_stub', along(spline_(15.2, 26, 14, 46), (1, 0, 0)), cyl((44, 0, 0), (104, 0, 0), 15.4, 1, 28, 'steel'), along(turn([(0, 104), (30, 104), (34, 108), (48, 112), (51, 118), (51, 150), (0, 150)], 40, 'rust'), (1, 0, 0)))
    J = -196; put('fx_shaft_in', along(spline_(15.2, 26, 14, 46), (-1, 0, 0)), cyl((-44, 0, 0), (J + 24, 0, 0), 14.4, 1, 28, 'steel'), along(spline_(21, 28, -J - 26, -J - 2, 1.6), (-1, 0, 0)))
    put('fx_shaft_out', along(spline_(21, 28, -J + 2, -J + 44, 1.6), (-1, 0, 0)), cyl((J - 42, 0, 0), (-400, 0, 0), 17, 1, 28, 'steel'), along(turn([(0, 400), (30, 400), (34, 406), (48, 412), (51, 418), (51, 446), (0, 446)], 40, 'rust'), (-1, 0, 0)))
    put('fx_sleeve', along(turn([(22, -J - 26), (31, -J - 26), (31, -J - 17), (26.5, -J - 17), (26.5, -J - 7), (31, -J - 7), (31, -J + 2), (22, -J + 2)], 44, 'gear2'), (-1, 0, 0)), along(plate(disc(23, 56).difference(wave(19.8, 1.5, 28)), -J - 25.6, -J + 1.6, .2, 'gear2', tol=0, crease=28), (-1, 0, 0)))
    k = J + 12; put('fx_fork', plate(Polygon([tuple(q) for q in [(-40, -8), (-34, 24), (-16, 40), (0, 46), (16, 40), (34, 24), (40, -8), (29.5, -8), (27, 12), (13, 27), (0, 30), (-13, 27), (-27, 12), (-29.5, -8)]]).buffer(-.8).buffer(.8, 3), -4, 4, 1, 'forged', np.stack([A(0, 1, 0), A(0, 0, 1), A(1, 0, 0)], 1), (k, 0, 0)), rbox((k, 0, 62), (20, 18, 36), 4, 1, 'forged'), cyl((k - 40, 0, 70), (k + 50, 0, 70), 7, 1, 18, 'steel'))
    put('fx_bearings', *[along(m, (1, 0, 0)) for m in bearing(56, 73, 26, 43, 16, -1)], *[along(m, (-1, 0, 0)) for m in bearing(61, 77, 26, 43, 16, -1)], along(ring_(17.2, 22, 366, 382, 'steel', 40), (-1, 0, 0)), along(ring_(29, 35, 366, 382, 'steel', 44), (-1, 0, 0)), *[ball((-374, 25.5 * math.cos(t), 25.5 * math.sin(t)), 4, 12, 'chrome') for t in np.arange(12) * pi / 6])
    put('fx_shaft_seals', *[along(m, (1, 0, 0)) for m in oil_seal(98, 15.4, 30)], *[along(m, (-1, 0, 0)) for m in oil_seal(393, 17, 36)])
    q = lambda *v: tuple(O + A(*v)); put_ = lambda n, *ms: P.put(n, *unwrap(ms)); core = sdf.U(6, sdf.cyl(q(-72, 0, 0), q(-14, 0, 0), 105, 8), sdf.cyl(q(-20, 0, 0), q(46, 0, 0), 62, 10), sdf.ball(q(0, 0, 0), 60), sdf.cyl(q(0, 0, -20), q(0, 0, -106), 45, 6)); fine = [sdf.cyl(q(40, 0, 0), q(74, 0, 0), 43.4, 1), sdf.cyl(q(60, 0, 0), q(91, 0, 0), 24, 1), sdf.cyl(q(91, 0, 0), q(130, 0, 0), 30.6, 1), sdf.cyl(q(0, 0, -100), q(0, 0, -130), 43.4, 1), sdf.cyl(q(0, 0, -120), q(0, 0, -186), 34, 2), sdf.cyl(q(0, 0, -180), q(0, 0, -240), 38.4, 1), sdf.cyl(q(0, 0, -236), q(0, 0, -300), 42.6, 1)]
    put_('fx_housing', sdf.skin(sdf.D(2, out.solid_front_diff(), core, *fine), 3, 30000, 'cast_iron', 48, snap=3, agg=6, crumbs=600), *[m.copy() for m in out.P['front_diff'][1:]])
    seat = sdf.cyl(q(-80, 0, 0), q(-58, 0, 0), 54, 2); tb = sdf.U(2, sdf.D(2, out.solid_front_tube(), sdf.cone(q(-30, 0, 0), q(-128, 0, 0), 106, 40, 4), sdf.cyl(q(-60, 0, 0), q(-368, 0, 0), 35, 2), sdf.cyl(q(-150, 0, 0), q(-250, 0, 0), 42, 3), sdf.box(q(-196, 0, 60), (92, 60, 90), 8), sdf.cyl(q(-360, 0, 0), q(-384, 0, 0), 35.4, 0), sdf.cyl(q(-380, 0, 0), q(-430, 0, 0), 36.6, 1)), sdf.D(1, sdf.U(4, seat, *[sdf.box(q(-70, 78 * math.cos(t), 78 * math.sin(t)), (20, 14, 56), 3, rot((1, 0, 0), math.degrees(t) + 90)) for t in np.arange(3) * 2 * pi / 3 + .5]), sdf.cyl(q(-90, 0, 0), q(-50, 0, 0), 43.4, 0)))
    put_('fx_tube', sdf.skin(tb, 3, 26000, 'cast_alu2', 48, snap=3, agg=6, crumbs=600)); put_('fx_motor', *[m.copy() for m in out.P['front_axle_actuator']])
    for n in ('front_diff_fill', 'front_diff_drain'): put_('fx_plugs', *[m.copy() for m in out.P[n]])
    X = lambda m: dict(d=[1, 0, 0], m=m); Zb = lambda m: dict(d=[0, 0, -1], m=m)
    go = {'fx_housing': (560, 0, 0, 0, .5), 'fx_plugs': (640, 0, 0, 0, .5), 'fx_tube': (-480, 0, 0, 0, .5), 'fx_motor': (-480, 0, 200, 0, .45), 'fx_flange': (0, 0, -330, 0, .4), 'fx_seal': (0, 0, -270, .04, .44), 'fx_pinion_bearings': (0, 0, -200, .1, .6), 'fx_pinion': (0, 0, -90, .2, .7), 'fx_stub': (330, 0, 0, .06, .56), 'fx_ring_bolts': (-190, 0, 0, .2, .7), 'fx_ring': (-105, 0, 0, .25, .75), 'fx_case': (150, 0, 0, .3, .85), 'fx_side_l': (62, 0, 0, .45, 1), 'fx_side_r': (-50, 0, 0, .45, 1), 'fx_spider': (0, 0, 40, .5, 1), 'fx_shaft_in': (-190, 0, 0, .2, .7), 'fx_sleeve': (-250, 0, 0, .14, .64), 'fx_fork': (-250, 0, 90, .1, .6), 'fx_shaft_out': (-310, 0, 0, .06, .56), 'fx_shaft_seals': (0, -150, 0, .1, .6)}
    way = [(0, -330), (0, -82), (-20, -90), (-34, -84), (-42, -76), (-47, -62), (-46, -46), (-24, -43), (0, -40), (0, -34)]
    RIG = dict(kind='drive', at=[round(float(v) / 100, 5) for v in O], tilt=0, turn={**{n: Zb('fprop') for n in ('fx_pinion', 'fx_flange')}, **{n: X('fring') for n in ('fx_ring', 'fx_ring_bolts', 'fx_case', 'fx_cross')}, **{n: X('fl') for n in ('fx_side_l', 'fx_stub')}, **{n: X('fin') for n in ('fx_side_r', 'fx_shaft_in')}, **{n: X('fr') for n in ('fx_shaft_out', 'fx_sleeve')}},
               spiders=dict(node='fx_spider', at=[[0, 0, 1], [0, 0, -1]], orbit='fring', spin='fspin'), slide={'fx_sleeve': dict(by=[-.27, 0, 0], s='free'), 'fx_fork': dict(by=[-.27, 0, 0], s='free')},
               cut={'iron': ['fx_housing', 'fx_plugs'], 'alu': ['fx_tube'], 'plastic': ['fx_motor'], 'steel': ['fx_ring', 'fx_case', 'fx_bearings', 'fx_pinion_bearings', 'fx_sleeve', 'fx_seal', 'fx_shaft_seals']}, whole=['steel'], clear=[['fx_housing', 'fx_tube', 'fx_motor', 'fx_plugs'], ['fx_case', 'fx_bearings', 'fx_pinion_bearings']],
               apart={k: [round(x / 100, 3) for x in v[:3]] + list(v[3:]) for k, v in go.items()}, flow=flows(way, [('fl', [(0, -34), (0, -27), (20, -22), (32, -8), (38, 0), (150, 0)]), ('fr', [(0, -34), (0, -27), (-20, -22), (-32, -8), (-38, 0), (-446, 0)])]))
    RIG['flow']['power']['lines'][0]['by'] = 'fprop'; seal(P, RIG); return SimpleNamespace(P=P, KIT=KIT, RIG=RIG)


REAR, FRONT = rear(), front()
if __name__ == '__main__': print(REAR.P.tris(), FRONT.P.tris(), {k: sum(len(m.f) for m in v) for k, v in {**REAR.P, **FRONT.P}.items()})
