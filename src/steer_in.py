"""Inside the power steering, for the view "Look inside": the pump at the engine, the hoses, and the steering gear with its valve, piston and seals. Space of the truck.
Where hoses, pump and steering gear sit comes from bay.py and chassis.py. What is in them is a vane pump with ten vanes and a rack with a turning valve, as Toyota builds them; the sizes are drawn to fit. BUILDING.md says which is which.

The steering gear lies in front of the axle. So the rack moves to the driver's side for a left turn, and the pressure for that comes from the passenger's side of the piston."""
from geo import *
from dims import *
from gears import *
import sdf, engine as E1, bay, chassis as out
from chassis import RY, RZ, GX, VB, VT
from axles_in import along, unwrap, oil_seal, rounded2

P, KIT = Parts(), Parts()
def put(name, *ms): P.put(name, *unwrap(ms))
def putp(name, *ms): P.put(name, *[eng(q.t(PX, PY, 0)) for q in unwrap(ms)])          # beside the pump's shaft
PX, PY, PR = PUL['pump']; C = lambda x: (x, RY, RZ)
STROKE = 72; PIST = -85; CYL0, CYL1 = -214, 44; BORE, BAR = 21.5, 13          # rack to either side, piston when straight, ends of the cylinder, radii
ZR0, ZR1 = -123, -103          # the pump's rotor, in engine space. Its middle lies in one plane with the rack, so that one cut opens both


# ------------------------------------------------------------------ pump: ten vanes slide in a rotor, inside a ring with an oval hole
OVAL = (25.4, 2.1); ROT = 22.6
def oval(t): return OVAL[0] + OVAL[1] * np.cos(2 * t)
def pump():
    t = np.linspace(0, 2 * pi, 144, endpoint=False); hole = Polygon(np.stack([oval(t) * np.cos(t), oval(t) * np.sin(t)], 1)); putp('si_pump_ring', plate(disc(37, 96).difference(hole), ZR0, ZR1, .4, 'gear2', tol=0, crease=30))
    slots = unary_union([shapely.affinity.rotate(sbox(12.6, -1, 30, 1), a, origin=(0, 0)) for a in range(0, 360, 36)] + [Point(12.6 * math.cos(a), 12.6 * math.sin(a)).buffer(1.9, 6) for a in np.radians(range(0, 360, 36))]); putp('si_pump_rotor', plate(disc(ROT, 96).difference(slots).difference(disc(9.2)), ZR0 + .3, ZR1 - .3, .3, 'steel', tol=0, crease=30))
    KIT.put('si_vane', rbox((-5.2, 0, 0), (10.4, 1.8, ZR1 - ZR0 - 1), .5, 1, 'chrome'))          # its tip lies at 0, the page slides it along x
    putp('si_pump_shaft', cyl((0, 0, -126), (0, 0, 4), 9, 1, 30, 'steel'), cyl((0, 0, -58), (0, 0, -30), 11.4, .6, 32, 'steel')); P.put('si_pump_pulley', *[m.copy() for m in E1.P['ps_pump_pulley']])
    putp('si_pump_plate', plate(disc(37, 72).difference(disc(9.8)).difference(unary_union([Point(18 * math.cos(a), 18 * math.sin(a)).buffer(3.6, 6) for a in np.radians((45, 135, 225, 315))])), ZR1 + .3, ZR1 + 6, .5, 'steel_dark', tol=0)); putp('si_pump_oring', ring((0, 0, -127.4), 39.6, 1.5, (0, 0, 1), 48, 8, 'rubber')); putp('si_pump_bearing', ring_(11.5, 16, -57, -45, 'steel', 40), ring_(23, 28, -57, -45, 'steel', 44), *[ball((19.5 * math.cos(a), 19.5 * math.sin(a), -51), 4.4, 12, 'chrome') for a in np.arange(9) * 2 * pi / 9]); putp('si_pump_seal', *[m.t(0, 0, -34) for m in oil_seal(0, 11.4, 21, 1)])
    s = E1.solid_ps_pump(); c = lambda z0, z1, r, k=.5: sdf.cyl((PX, PY, z0), (PX, PY, z1), r, k); bore = sdf.cyl((PX - 70, PY + 44, -92), (PX - 6, PY + 44, -92), 9.4, 1)
    body = sdf.D(1.2, s, c(-160, ZR1 + 6.6, 37.4), c(-98, -57, 13), c(-58, -40, 28.2), c(-41, -10, 21.2), c(-150, -126, 41.5), bore, sdf.cyl((PX - 34, PY + 40, -92), (PX - 22, PY + 24, -98), 5, 0), sdf.cyl((PX - 62, PY + 57, -48), (PX - 24, PY + 29, -48), 7, 0), sdf.cyl((PX - 24, PY + 29, -48), (PX - 20, PY + 24, -100), 7, 0)); P.put('si_pump_body', eng(sdf.skin(body, 2.6, 20000, 'cast_alu', 44, snap=3, agg=6)))
    putp('si_pump_lid', turn([(0, -142), (26, -142), (32, -138), (43, -137), (43, -128.4), (37, -128.4), (37, ZR0 - .4), (0, ZR0 - .4)], 48, 'cast_alu2'), *[bolt((38.5 * math.cos(q), 38.5 * math.sin(q), -137), (0, 0, -1), 10) for q in np.radians((45, 135, 225, 315))])
    # flow control valve behind the union bolt of the pressure hose
    q = A(-48, 44, -92); putp('si_flow_valve', cyl(q + A(8, 0, 0), q + A(24, 0, 0), 9, .8, 26, 'steel'), cyl(q + A(3, 0, 0), q + A(9, 0, 0), 5, .5, 18, 'steel'), cyl(q + A(12, 0, 0), q + A(15, 0, 0), 9.2, .2, 26, 'steel_dark'), spring(tuple(q + A(24, 0, 0)), tuple(q + A(41, 0, 0)), 6.6, 1, 5, 8, 14, 'steel_dark'))
    for new, old in (('si_union', 'ps_pressure_union'), ('si_pressure', 'ps_pressure_hose'), ('si_return', 'ps_return_hose'), ('si_clamps', 'ps_return_clamps'), ('si_supply', 'ps_supply_hose'), ('si_clamps', 'ps_supply_clamps'), ('si_reservoir', 'ps_reservoir'), ('si_fluid', 'ps_fluid'), ('si_cap', 'ps_cap')): P.put(new, *[m.copy() for m in (E1.P if old in E1.P else bay.P)[old]])


# ------------------------------------------------------------------ steering gear
U = unit(VT - VB); LEN = float(np.linalg.norm(VT - VB)); Vz = lambda *ms: [m.x(frame(U, (0, 0, 1)), VB) for m in unwrap(ms)]          # something round z -> on the shaft of the valve, 0 where it meets the rack
NPI, MPI = 6, 2.6; RPI = NPI * MPI / 2; CIRC = 2 * pi * RPI          # pinion: teeth, module, radius; way of the rack for one turn
def gear():
    pt = pi * MPI; flat_ = -(float(VB[2] - RZ) * -1 - RPI); x0, n = 239 - STROKE - 40, 25          # the teeth of the rack look back, to the pinion
    o = [(-8, BAR - 2), (-8, 0)]; teeth = []
    for i in range(n): c = x0 + pt * i; teeth += [(c - pt / 2 + .3, flat_ + MPI * 1.15), (c - pt * .29, flat_ + MPI * 1.15), (c - pt * .13, flat_ - MPI * .95), (c + pt * .13, flat_ - MPI * .95), (c + pt * .29, flat_ + MPI * 1.15)]
    a, b = x0 - pt / 2, x0 + pt * (n - .5); prof = Polygon([(a, 4)] + teeth + [(b, 4)]); put('si_rack', plate(prof, -10, 10, .6, 'steel', np.stack([A(1, 0, 0), A(0, 0, 1), A(0, -1, 0)], 1), C(0), tol=0, crease=26), cyl(C(-332), C(a), BAR, 1, 32, 'steel'), cyl(C(b), C(332), BAR, 1, 32, 'steel'), M(*half_bar(a, b), 'steel', 32))
    put('si_piston', along(turn([(BAR - .4, -8), (BORE - 1.4, -8), (BORE - .6, -7), (BORE - .6, -3), (BORE - 2, -3), (BORE - 2, 3), (BORE - .6, 3), (BORE - .6, 7), (BORE - 1.4, 8), (BAR - .4, 8)], 48, 'steel_dark'), (1, 0, 0)).t(*C(PIST)), along(ring_(BORE - 2, BORE - .1, -2.8, 2.8, 'black_plastic', 48, .3), (1, 0, 0)).t(*C(PIST)))
    # the two seals of the cylinder, and the bushing that closes it on the passenger's side
    sl = lambda x, d: [along(m, (d, 0, 0)).t(*C(x)) for m in [turn([(BAR - .5, -1), (BAR + 1.6, -5), (BORE - 2, -5), (BORE - 2, 5), (BORE + .3, 5), (BORE + .3, -5), (BORE - 2.6, -6), (BAR + 2.6, -6), (BAR + .6, 2), (BAR + .6, 5), (BAR + 3, 5), (BAR + 1.4, 1)][::-1], 44, 'rubber'), turn([(BAR + 3, 5.2), (BORE - 2.2, 5.2), (BORE - 2.2, 6.6), (BAR + 3, 6.6)], 44, 'steel')]]
    put('si_seal_in', sl(CYL1 + 7, -1)); put('si_seal_out', sl(CYL0 - 7, 1)); put('si_bushing', along(turn([(BAR + .4, 16), (BORE - .2, 16), (BORE - .2, 38), (BAR + .4, 38)], 48, 'cast_alu2'), (-1, 0, 0)).t(*C(CYL0 + 1)), ring(C(CYL0 - 24), BORE - .6, 1.3, (1, 0, 0), 40, 8, 'rubber'))
    # ball joints of the tie rods on the ends of the rack, and the boots over them
    e = A(702, 390, 142); r0 = A(352, RY - 1, RZ - 3); d = unit(e - r0)
    for s, n_ in ((1, 'l'), (-1, 'r')):
        ms = [along(turn([(0, 328), (15, 328), (18, 331), (18, 352), (14, 358), (9, 358), (9, 352), (0, 350)], 32, 'steel_dark'), (1, 0, 0)).t(0, RY, RZ), ball(C(347), 11.6, 16, 'chrome'), cyl(r0 + d * 4, r0 + d * 250, 7.6, 1, 18, 'steel'), cyl(r0 + d * 222, r0 + d * 262, 12, 2, 18, 'iron_dark'), clamp((447, RY - 6, RZ - 13.6), (1, -.04, -.1), 13, 5, 1, 'zinc', True, 30)]; put('si_tie_' + n_, *[m if s > 0 else m.mirror() for m in ms]); b = boot(); put('si_boot_' + n_, b if s > 0 else b.mirror()); c = clamp((322, RY, RZ), (1, 0, 0), 28.7, 6, 1.4, 'zinc', True, 60); put('si_boot_clamps', *[m if s > 0 else m.mirror() for m in unwrap([c])])
    # pinion and valve: a thin bar joins the input shaft to the pinion and twists under the hand's force
    near = x0 + pt * round((VB[0] - x0) / pt) - VB[0]; put('si_pinion', Vz(cog(NPI, MPI, -15, 15, 0, inner=disc(3.4, 24), start=90 + math.degrees(near / RPI) + 180 / NPI, slices=2, mat='gear')),          # a gap where the rack has a tooth
        Vz(cyl((0, 0, -32), (0, 0, -15), 6.4, .8, 24, 'steel')), Vz(turn([(4, 15), (6.6, 15), (6.6, 22), (11, 25), (11, 40), (4, 40)][::-1], 36, 'steel')))
    sleeve = [(10.7, 41), (16.4, 41)]; z = 41
    for g in range(4): sleeve += [(16.4, z + 3), (15, z + 3.4), (15, z + 6.2), (16.4, z + 6.6), (16.4, z + 9.5), (13.2, z + 10), (13.2, z + 11.6), (16.4, z + 12)] if g < 3 else [(16.4, z + 3), (15, z + 3.4), (15, z + 6.2), (16.4, z + 6.6), (16.4, z + 9)]; z += 12
    sleeve += [(10.7, z - 3)]; put('si_valve_sleeve', Vz(turn(sleeve[::-1], 48, 'steel_dark')), *[Vz(ring_(15, 17, 41 + 12 * g + 3.5, 41 + 12 * g + 6.1, 'black_plastic', 48, .2)) for g in range(4)])
    rot_ = disc(10.4, 64).difference(unary_union([shapely.affinity.rotate(sbox(8.4, -1.9, 12, 1.9), a, origin=(0, 0)) for a in range(0, 360, 45)])).difference(disc(3.6)); put('si_valve_rotor', Vz(plate(rot_, 42, 84, .3, 'steel', tol=0, crease=30)), Vz(cyl((0, 0, 83.6), (0, 0, 126), 9.6, 1, 28, 'steel', 3.6)), Vz(plate(wave(9.4, 1.2, 28).difference(disc(6)), 126, 148, .4, 'steel', tol=0, crease=28)))
    put('si_torsion', Vz(cyl((0, 0, -6), (0, 0, 10), 3.3, .3, 18, 'copper')), Vz(cyl((0, 0, 9), (0, 0, 104), 2.3, .2, 16, 'copper')), Vz(cyl((0, 0, 103), (0, 0, 122), 3.4, .3, 18, 'copper')))
    put('si_valve_seal', [m.t(0, 0, 0) for m in Vz(*[q.t(0, 0, 100) for q in oil_seal(0, 9.8, 18.4, 1)])]); put('si_valve_bearings', Vz(ring_(6.6, 9, -31, -19, 'steel', 28, .4), ring_(12.4, 15.4, -31, -19, 'steel', 32, .4), *[cyl((10.7 * math.cos(a), 10.7 * math.sin(a), -30), (10.7 * math.cos(a), 10.7 * math.sin(a), -20), 1.6, .2, 8, 'chrome') for a in np.arange(12) * pi / 6]), Vz(ring_(9.7, 12, 88, 94, 'steel', 30, .3), ring_(14.8, 18, 88, 94, 'steel', 34, .3), *[ball((13.4 * math.cos(a), 13.4 * math.sin(a), 91), 1.9, 8, 'chrome') for a in np.arange(12) * pi / 6]))
    # guide: a spring presses the rack against the pinion
    g0, gd = A(GX, RY, RZ), unit(A(0, -36, 32)); G = lambda *ms: [m.x(frame(gd, (1, 0, 0)), g0) for m in unwrap(ms)]; put('si_guide', G(turn([(0, 13.6), (9, 13.6), (15.4, 17), (15.4, 30), (12, 30), (12, 24), (0, 24)][::-1], 36, 'cast_alu2')), spring(tuple(g0 + gd * 25), tuple(g0 + gd * 40), 8, 1.4, 4, 8, 14, 'steel_dark')); put('si_guide_cap', G(turn([(0, 40), (18, 40), (18, 52), (12, 54), (0, 54)][::-1], 36, 'zinc'), *[plate(Polygon(hexa(22)), 54, 60, .8, 'zinc')]))
    pipes = out.P['steering_gear_pipes']; put('si_pipe_r', pipes[0].copy()); put('si_pipe_l', pipes[1].copy()); put('si_fittings', *[m.copy() for m in pipes[2:6]], *[plate(Polygon(hexa(15)), g[2] - 15, g[2] - 3, .8, 'steel').t(g[0], g[1], 0) for g in (A(236, RY + 62, RZ - 22), A(224, RY + 78, RZ - 26))])
    # housing, hollow: cylinder, gear room, bore of the valve, bore of the guide, ports
    c = lambda x0, x1, r, k=.5: sdf.cyl(C(x0), C(x1), r, k); on = lambda a, b, r, k=.5: sdf.cyl(VB + U * a, VB + U * b, r, k); holes = [c(CYL0 - 38, CYL1 + 14, BORE), c(CYL1, 330, 17.4, 2), c(-330, CYL0 - 30, 19.6), on(-34, -10, 15.6), on(-20, 24, 13.4, 2), on(20, 97, 17.2), on(96, 120, 18.6), c(254, 330, 19.6), sdf.cyl(g0 + gd * 6, g0 + gd * 70, 15.8, .5), sdf.cyl((-196, RY, RZ), (-196, RY + 60, RZ + 4), 3.6, 0), sdf.cyl((30, RY, RZ), (30, RY + 60, RZ + 2), 3.6, 0)]
    whole = sdf.D(1.2, out.solid_steering_gear(), *holes); put('si_housing', sdf.skin(whole, 2.8, 42000, 'cast_alu2', 46, snap=3, agg=6, crumbs=400))
def boot():
    """the pleated rubber boot of the outside, but with a wall and hollow"""
    a, b = A(314, RY, RZ), A(452, RY - 6, RZ - 14); L = float(np.linalg.norm(b - a)); s = np.concatenate([[0, 13], np.linspace(14, L - 12, 61), [L - 11, L]]); f = np.clip((s - 14) / (L - 26), 0, 1); r = 27 - 15 * s / L + 9 * (.5 - .5 * np.cos(f * 20 * pi)); r[:2] = 27.6; r[-2:] = 11.6; o = np.stack([r + 1.2, s], 1); i = np.stack([r - 1.1, s], 1); i[:2, 0] = 27.1; i[-2:, 0] = 8
    m = turn([tuple(p) for p in o] + [tuple(p) for p in i[::-1]], 30, 'boot', 60); return m.x(frame(b - a, (0, 1, 0)), a)


def half_bar(a, b):
    """the front of the rack beside its teeth: a bar with its back cut flat"""
    t = np.linspace(-1.32, 1.32, 15); sec = np.stack([BAR * np.sin(t), BAR * np.cos(t)], 1); n = len(sec); V = np.array([(x, RY + y, RZ + z) for x in (a - .5, b + .5) for y, z in sec]); F = [(i, (i + 1) % n, (i + 1) % n + n) for i in range(n)] + [(i, (i + 1) % n + n, i + n) for i in range(n)] + [(0, i + 1, i) for i in range(1, n - 1)] + [(n, n + i, n + i + 1) for i in range(1, n - 1)]; m = M(V, F); return (V, F) if vol(m) > 0 else (V, [f[::-1] for f in F])


# ------------------------------------------------------------------ how it moves, comes apart, and where the fluid runs
def rig():
    h = lambda p: [[round(float(x) / 100, 4) for x in q] for q in p]; ep = lambda *q: tuple(E(PX + q[0], PY + q[1], q[2])); g1, g2 = A(236, RY + 62, RZ - 22), A(224, RY + 78, RZ - 26); r0 = A(-452, 906, 556); s1 = E(PX - 48, PY + 46.6, -48); w = unit(A(-.806, .592, -.03)); u = E(PX - 59, PY + 44, -92)
    supply = list(spline([r0 + A(16, 6, 0), r0 + A(18, -30, -6), A(-404, 838, 500), A(-354, 838, 424), A(-316, 852, 360), s1 + w * 26, s1 - w * 3], 9)) + [ep(-24, 29, -48), ep(-20, 24, -96), ep(-16, 18, -104)]
    press = [ep(22, -9, -113), ep(10, -22, -113), ep(-10, 10, -100), ep(-26, 32, -95), ep(-32, 44, -92)] + list(bend([u + A(0, 0, 10), u + A(-4, -30, 26), A(-300, 730, 330)], 24)) + list(spline([A(-300, 730, 330), A(-318, 640, 350), A(-300, 560, 360), A(-270, 492, 344)], 9)) + list(bend([A(-264, 484, 342), A(-240, 462, 336), A(-60, 456, 330), A(120, 456, 326), A(190, 470, 316), A(230, 480, 300), g1 + A(-2, 18, -30), g1 + A(0, 0, -20), g1], 22)) + [VB + U * 58]
    back = [VB + U * 80] + list(bend([g2, g2 + A(0, 0, -16), g2 + A(-10, 22, -20), A(196, 500, 330), A(120, 476, 340), A(-60, 476, 344), A(-250, 482, 356), A(-330, 520, 380)], 22)) + list(spline([A(-322, 512, 376), A(-392, 590, 430), A(-440, 720, 500), A(-464, 840, 548), r0 + A(-14, 8, 0)], 9))
    a = [VB + U * 62] + list(bend([(236, RY + 62, RZ - 14), (236, RY + 62, RZ + 20), (180, RY + 46, RZ + 34), (-150, RY + 40, RZ + 30), (-196, RY + 30, RZ + 22), (-196, RY + 26, RZ + 8)], 12)) + [A(-196, RY + 4, RZ), A(-184, RY - 2, RZ)]; b = [VB + U * 74] + list(bend([(224, RY + 78, RZ - 18), (224, RY + 80, RZ + 10), (170, RY + 60, RZ + 24), (60, RY + 50, RZ + 18), (30, RY + 34, RZ + 10), (30, RY + 26, RZ + 4)], 12)) + [A(30, RY + 4, RZ), A(18, RY - 2, RZ)]
    turn_ = [[(24.6 * math.cos(t) * k, 24.6 * math.sin(t) * k, -113) for t in np.linspace(-.6, 1.3, 10)] for k in (1, -1)]; RED, BLUE = 0xff3d2e, 0x3f7dff
    lines = [dict(p=h(supply), by='all', hue=BLUE), dict(p=h(press), by='idle', hue=BLUE), dict(p=h(press), by='work', hue=RED), dict(p=h(back), by='all', hue=BLUE), dict(p=h([VB + U * 58, VB + U * 66 + A(11, 0, 4), VB + U * 80]), by='idle', hue=BLUE)] + [dict(p=h([ep(*q) for q in t]), by=b_, hue=u_, size=.6) for t in turn_ for b_, u_ in (('idle', BLUE), ('work', RED))] + [dict(p=h(a), by='left', hue=RED), dict(p=h(b), by='left', back=1, hue=BLUE), dict(p=h(b), by='right', hue=RED), dict(p=h(a), by='right', back=1, hue=BLUE)]
    # where fluid gets out: past the two seals of the cylinder into the boots, and drops from clamps, fittings and seals
    drop = lambda p, n: [A(*p), A(*p) + A(0, -n * .4, 0), A(*p) + A(0, -n, 0)];
    leaks = [[(-190, RY - 18, RZ - 7), (-222, RY - 15.4, RZ - 7), (-292, RY - 15.4, RZ - 7), (-318, RY - 19, RZ - 5), (-342, RY - 25, RZ - 4), (-372, RY - 25, RZ - 6)], [(22, RY - 18, RZ - 7), (56, RY - 15.4, RZ - 7), (290, RY - 15.4, RZ - 7), (318, RY - 19, RZ - 5), (342, RY - 25, RZ - 4), (372, RY - 25, RZ - 6)], drop(s1 + w * 9 + A(0, -14, -8), 62), drop(r0 + A(16, -16, -15), 48), drop(r0 + A(-14, -16, -14), 48), drop(E(PX - 60, PY + 30, -92), 58), [ep(0, -11.4, -36), ep(0, -13, -29), ep(0, -40, -28), ep(0, -96, -28)], drop(E(PX, PY - 43, -128), 48), [VB + U * 101 + A(0, 0, -20), VB + U * 100 + A(0, 0, -32), VB + U * 40 + A(0, 0, -32), VB + U * 6 + A(0, -40, -32)]]
    pump_ = dict(p=h([E(PX, PY, 0)])[0], d=[0, round(float(AX[1]), 5), round(float(AX[2]), 5)]); valve = dict(p=h([VB])[0], d=[round(float(v), 5) for v in U]); pn = ('si_pump_shaft', 'si_pump_pulley', 'si_pump_rotor'); zp = -AX
    go = {'si_rack': (0, -150, 0, .25, .85), 'si_piston': (0, -150, 0, .25, .85), 'si_seal_in': (70, -150, 0, .25, .85), 'si_seal_out': (-60, -150, 0, .2, .8), 'si_bushing': (-110, -150, 0, .15, .75), 'si_tie_l': (70, -150, 0, .1, .7), 'si_tie_r': (-70, -150, 0, .1, .7), 'si_boot_l': (150, -20, 0, 0, .5), 'si_boot_r': (-150, -20, 0, 0, .5), 'si_boot_clamps': (0, 30, -70, 0, .4), 'si_guide': (*(unit(A(0, -36, 32)) * 90 + A(60, 0, 0)), .1, .6), 'si_guide_cap': (*(unit(A(0, -36, 32)) * 140 + A(60, 0, 0)), 0, .5),
          'si_pipe_r': (0, 40, 130, 0, .5), 'si_pipe_l': (0, 40, 100, 0, .5), 'si_fittings': (0, 70, 190, 0, .45), 'si_clamps': (0, 20, 130, 0, .4), 'si_pinion': (*(U * 130), .3, .9), 'si_valve_sleeve': (*(U * 190), .2, .75), 'si_torsion': (*(U * 415), .1, .6), 'si_valve_rotor': (*(U * 255), .14, .66), 'si_valve_seal': (*(U * 250 + A(80, 0, 0)), .1, .6), 'si_valve_bearings': (*(U * 120 + A(70, 0, 0)), .25, .8),
          'si_pump_pulley': (*(zp * 340), 0, .5), 'si_pump_seal': (*(zp * 270), .1, .6), 'si_pump_bearing': (*(zp * 225), .15, .65), 'si_pump_shaft': (*(zp * 150), .2, .75), 'si_pump_plate': (*(zp * -95), .3, .85), 'si_pump_rotor': (*(zp * -150), .25, .8), 'si_vane': (*(zp * -150), .25, .8), 'si_pump_ring': (*(zp * -210), .2, .75), 'si_pump_oring': (*(zp * -255), .1, .6), 'si_pump_lid': (*(zp * -305), 0, .5), 'si_flow_valve': (-70, 0, 0, .15, .65), 'si_union': (-110, 0, 0, 0, .5), 'si_pressure': (-160, -10, 40, 0, .5), 'si_supply': (-40, 70, 60, 0, .5), 'si_cap': (0, 60, 0, 0, .4)}
    global RIG; RIG = dict(kind='steer', at=[0, 0, 0], tilt=0, rack=STROKE / 100, turns=round(STROKE / CIRC * 360, 3), turn={**{n: dict(pump_, m='pump') for n in pn}, 'si_pinion': dict(valve, m='pinion'), 'si_valve_sleeve': dict(valve, m='pinion'), 'si_torsion': dict(valve, m='pinion'), 'si_valve_rotor': dict(valve, m='hand')},
        slide=['si_rack', 'si_piston', 'si_tie_l', 'si_tie_r'], stretch={'si_boot_l': [3.14, 4.52], 'si_boot_r': [-3.14, -4.52]}, vanes=dict(node='si_vane', n=10, at=pump_['p'], d=pump_['d'], z=round(float(-(ZR0 + ZR1) / 2 / 100), 4), oval=[v / 100 for v in OVAL]),
        cylinder=dict(at=[0, RY / 100, RZ / 100], r=(BORE - .4) / 100, ends=[CYL0 / 100, CYL1 / 100], piston=[(PIST - 8) / 100, (PIST + 8) / 100]),
        cut={'alu': ['si_housing', 'si_pump_body', 'si_pump_lid'], 'iron': ['si_bushing', 'si_pump_plate', 'si_pump_ring'], 'plastic': ['si_seal_in', 'si_seal_out', 'si_boot_l', 'si_boot_r']}, clear=[['si_housing', 'si_pump_body', 'si_pump_lid', 'si_boot_l', 'si_boot_r', 'si_supply', 'si_pressure', 'si_return', 'si_pipe_r', 'si_pipe_l', 'si_reservoir'], ['si_valve_sleeve', 'si_bushing', 'si_pump_plate', 'si_guide_cap', 'si_pump_pulley'], ['si_valve_rotor']],
        apart={k: [round(float(x) / 100, 3) for x in v[:3]] + list(v[3:]) for k, v in go.items()}, flow=dict(fluid=dict(hue=RED, cold=BLUE, size=.055, gap=.24, pace=4, lines=lines), leak=dict(hue=0xffc400, size=.042, gap=.2, pace=1.4, lines=[dict(p=h(q), by='all') for q in leaks]))); seal(P, RIG)


pump(); gear(); rig()
if __name__ == '__main__': print(P.tris(), KIT.tris(), {k: sum(len(m.f) for m in v) for k, v in {**P, **KIT}.items()})
