"""The rest of the engine bay: cooling, air, battery, brakes, wiring, sheet metal. Truck coordinates."""
from geo import *
from dims import *
import sdf
from engine import outlets

P = Parts()
RX, RB, RTP, RZF = 336, 505, 975, 578     # radiator: half width, bottom, top, middle of its core


OUTLET, INLET = E(-96, 236, -20), E(118, 34, 8)          # where the two radiator hoses join the engine
def solid_outlet(): o = OUTLET; return sdf.U(9, sdf.cyl(o + A(-44, 11, 8), o + A(10, -2, 0), 19, 3), sdf.box(o + A(26, -20, -16), (60, 64, 46), 10))
def solid_thermostat(): i = INLET; return sdf.U(9, sdf.cyl(i + A(18, -8, 2), i + A(-28, 14, -10), 19, 3), sdf.cyl(i + A(-20, 10, -10), i + A(-44, 20, -26), 34, 5))
def cooling():
    core = rbox((0, 736, RZF), (2 * RX, 382, 26), .5, 0, 'radiator'); P.put('radiator', core)
    # tubes and fins are hinted by thin bars
    for x in np.linspace(-RX + 10, RX - 10, 46): P.put('radiator', rbox((x, 736, RZF), (3.2, 380, 30), .4, 0, 'alu'))
    P.put('radiator', *[rbox((s * (RX + 5), 736, RZF), (10, 392, 36), 2, 1, 'alu') for s in (1, -1)], *[rbox((0, y, RZF), (2 * RX + 20, 8, 46), 2, 1, 'alu') for y in (546, 926)])
    for y0, y1 in ((RB, 544), (928, RTP)): P.put('radiator', sdf.skin(sdf.U(5, sdf.box((0, (y0 + y1) / 2, RZF), (2 * RX + 16, y1 - y0, 46), 13), *[sdf.box((x, (y0 + y1) / 2, RZF), (5, y1 - y0 + 5, 50), 2) for x in range(-300, 301, 60)]), 5, 5000, 'black_plastic', 40))
    P.put('radiator', cyl((-246, 948, RZF - 20), (-246, 948, RZF - 58), 19, 2, 24, 'black_plastic'), cyl((250, 526, RZF - 20), (250, 526, RZF - 58), 19, 2, 24, 'black_plastic'), cyl((-150, 962, RZF), (-150, 988, RZF), 21, 2, 28, 'black_plastic'), *[cyl((s * 250, RTP - 2, RZF), (s * 250, RTP + 18, RZF), 9, 2, 18, 'black_plastic') for s in (1, -1)], cyl((-150, 976, RZF - 18), (-150, 976, RZF - 36), 5, 1, 12, 'black_plastic'))
    P.put('radiator_cap', lathe([(0, 986), (24, 986), (29, 988), (29, 996), (25, 1000), (12, 1002), (0, 1002)], (-150, 0, RZF), (0, 1, 0), 36, 'black_plastic'), *[rbox((-150 + s * 30, 991, RZF), (12, 7, 18), 2, 1, 'black_plastic') for s in (1, -1)], lathe([(0, 0), (15, 0), (15, .7), (0, .7)], (-150, 1002, RZF), (0, 1, 0), 24, 'label_y'))
    # drain cock at the bottom of the driver's side, its nipple points down
    q = A(312, 520, RZF - 22); P.put('radiator_drain_cock', cyl(q, q + A(0, 0, -16), 10, 1, 20, 'white_plastic'), cyl(q + A(0, 0, -16), q + A(0, 0, -30), 7, 1, 16, 'white_plastic'), rbox(q + A(0, 0, -36), (30, 9, 13), 3, 2, 'white_plastic')); P.put('radiator_drain_pipe', cyl(q + A(0, -4, -8), q + A(0, -30, -8), 5, .8, 14, 'black_plastic', bore=3.4), cyl(q + A(0, -10, -8), q + A(0, 0, -8), 7.5, 1, 14, 'black_plastic'))
    # condenser, in front
    P.put('ac_condenser', rbox((0, 742, 628), (650, 360, 16), 1, 0, 'radiator'), *[rbox((0, y, 628), (650, 3.4, 19), .5, 0, 'alu') for y in np.linspace(568, 916, 30)], *[cyl((s * 330, 556, 628), (s * 330, 928, 628), 11, 2, 18, 'alu') for s in (1, -1)], cyl((356, 580, 628), (356, 900, 628), 17, 3, 20, 'alu'))
    # fan with its fluid coupling, on the water pump
    c = E(0, 143, 0); n = -AX; P.put('fan_clutch', lathe([(0, 24), (30, 24), (34, 28), (72, 32), (78, 38), (78, 54), (70, 60), (24, 66), (0, 66)], c, n, 48, 'cast_alu'), *[rbox((0, 0, 0), (4, 30, 26), 1, 0, 'cast_alu').x(frame(n) @ rot((0, 0, 1), a), c + n * 46 + frame(n) @ rot((0, 0, 1), a) @ A(0, 62, 0)) for a in range(0, 360, 20)], nut(c + n * 20, n, 32, 14, 24, 0, 'steel'))
    bl = []; H = frame(n)
    for a in range(0, 360, 40):
        g = [];
        for r, w, tw, sw in ((62, 52, 34, 0), (100, 62, 30, 6), (140, 72, 27, 14), (176, 78, 24, 24), (194, 74, 23, 30)):
            row = []
            for t in np.linspace(-.5, .5, 6): u = t * w; row.append((u * math.cos(math.radians(tw)) + sw, r, u * math.sin(math.radians(tw)) + 6 * (1 - 4 * t * t)))
            g.append(row)
        g = np.array(g).reshape(-1, 3); f = grid_faces(5, 6); q = M(g, f, 'black_plastic', 60); back = M(g - A(0, 0, 3), f[:, ::-1], 'black_plastic', 60); e = [0, 1, 2, 3, 4, 5, 11, 17, 23, 29, 28, 27, 26, 25, 24, 18, 12, 6]; nn = len(e); ev = np.concatenate([g[e], g[e] - A(0, 0, 3)]); ii = np.arange(nn); jj = (ii + 1) % nn; rim_ = M(ev, np.concatenate([np.stack([ii, ii + nn, jj + nn], 1), np.stack([ii, jj + nn, jj], 1)]), 'black_plastic', 60); bl += [m.x(H @ rot((0, 0, 1), a), c + n * 62) for m in (q, back, rim_)]
    P.put('radiator_fan', *bl, lathe([(58, 40), (66, 40), (66, 82), (58, 82), (58, 40)], c, n, 48, 'black_plastic'), *[bolt(c + n * 82 + H @ rot((0, 0, 1), a) @ A(0, 52, 0) - n * 14, n, 10) for a in (45, 135, 225, 315)])
    # shroud
    cy = c[1] + 6; box_ = Polygon(rrect(690, 452, 26, 4) + [0, 742]); hole = Point(0, cy).buffer(205, 24)
    def sh(q): r = np.hypot(q[:, 0], q[:, 1] - cy); k = np.clip((r - 205) / 60, 0, 1); return np.column_stack([q[:, 0], q[:, 1], 548 - 46 * (1 - k) ** 2.0])
    g = box_.difference(hole); P.put('fan_shroud', *panel(g, sh, 24, 2, 9, 'black_plastic', turn=-1), *panel(g, lambda q: sh(q) + A(0, 0, 3), 34, 0, 0, 'black_plastic', turn=1), lathe([(204, 448), (207, 446), (210, 448), (210, 504), (204, 504), (204, 448)], (0, cy, 0), (0, 0, 1), 72, 'black_plastic'), *[bar((s * 342, y, 556), (s * 342, y, 580), 20, 26, 3, 'black_plastic') for s in (1, -1) for y in (560, 920)])
    # expansion tank on the shroud, passenger's side
    t = sdf.U(9, sdf.box((-226, 1016, 508), (214, 84, 74), 16), sdf.box((-268, 1052, 508), (108, 40, 66), 14)); P.put('coolant_reservoir', sdf.skin(t, 4, 4000, 'reservoir', 50), cyl((-286, 1066, 508), (-286, 1086, 508), 17, 1, 24, 'reservoir'), *[rbox((x, 978, 508), (18, 24, 40), 3, 1, 'black_plastic') for x in (-316, -140)]); P.put('coolant_level', sdf.skin(sdf.box((-226, 1003, 508), (208, 50, 68), 14), 6, 900, 'fluid_pink', 50)); P.put('coolant_reservoir_cap', lathe([(0, 1084), (21, 1084), (24, 1087), (24, 1098), (20, 1101), (0, 1102)], (-286, 0, 508), (0, 1, 0), 30, 'black_plastic'), rbox((-268, 1099, 508), (20, 5, 12), 1.5, 1, 'black_plastic'))
    P.put('coolant_marks', *[rbox((-160, y, 471), (26, 1.8, 1), .3, 0, 'label_k') for y in (1030, 996)], text('FULL', 6.5, .7, 'label_k', R=rot((0, 1, 0), 180), at=(-190, 1030, 471)), text('LOW', 6.5, .7, 'label_k', R=rot((0, 1, 0), 180), at=(-190, 996, 471))); P.put('coolant_reservoir_hose', tube(spline([(-150, 976, RZF - 34), (-150, 978, RZF - 48), (-146, 1000, 540), (-130, 1034, 528), (-116, 1040, 512)], 8), 5.5, 10, 'hose'))
    # main hoses with their clamps
    o = OUTLET; a = spline([(-246, 948, RZF - 30), (-246, 948, RZF - 74), (-240, 940, 474), (-206, 920, 440), o + A(-40, 10, 22), o + A(-8, 0, 0)], 10); P.put('radiator_hose_upper', tube(a, 23, 22, 'hose')); P.put('radiator_hose_upper_clamps', clamp((-246, 948, RZF - 46), (0, 0, 1), 24, 13, 1.5, 'zinc', True, 70), clamp(a[-8], a[-7] - a[-8], 24, 13, 1.5, 'zinc', True, 60)); P.put('water_outlet', sdf.skin(solid_outlet(), 4, 1800, 'cast_alu2'))
    i = INLET; b = spline([(250, 526, RZF - 30), (250, 526, RZF - 72), (244, 536, 480), (216, 566, 446), (180, 610, 424), i + A(26, -12, 2), i], 10); P.put('radiator_hose_lower', tube(b, 23, 22, 'hose')); P.put('radiator_hose_lower_clamps', clamp((250, 526, RZF - 46), (0, 0, 1), 24, 13, 1.5, 'zinc', True, 120), clamp(b[-7], b[-6] - b[-7], 24, 13, 1.5, 'zinc', True, 30)); P.put('thermostat_housing', sdf.skin(solid_thermostat(), 4, 1500, 'cast_alu2'))
    P.put('heater_hoses', *[tube(spline([E(-70 + d, 300, -590), E(-90 + d, 330, -640), A(-150 + d, 960, -330), A(-176 + d, 940, -420), A(-180 + d, 930, -486)], 8), 11, 14, 'hose') for d in (0, 44)])


def air():
    c = A(-556, 0, 176); low = sdf.U(8, sdf.box(c + A(0, 912, 0), (214, 118, 270), 16), sdf.box(c + A(0, 962, 0), (236, 16, 292), 6)); top = sdf.U(8, sdf.box(c + A(0, 1016, 0), (208, 92, 264), 20), sdf.box(c + A(0, 977, 0), (236, 16, 292), 6), sdf.cyl(c + A(96, 1018, 26), c + A(136, 1018, 26), 45, 4), *[sdf.box(c + A(x, 1060, 0), (8, 10, 220), 3) for x in (-66, -33, 0, 33, 66)])
    P.put('air_box_lower', sdf.skin(low, 5, 4500, 'black_plastic', 42), sdf.skin(sdf.U(9, sdf.box(c + A(6, 930, 170), (120, 70, 90), 16), sdf.box(c + A(20, 940, 290), (150, 54, 170), 16)), 6, 1800, 'black_plastic')); P.put('air_box_lid', sdf.skin(top, 4.4, 9000, 'black_plastic', 42)); P.put('air_box_clips', *[q for x, z, n in ((118, -86, 1), (118, 92, 1), (-118, 0, -1), (0, -146, 0)) for q in (rbox(c + (A(x + n * 4, 968, z) if n else A(x, 968, z - 4)), (5, 52, 26) if n else (26, 52, 5), 1.5, 1, 'zinc'), rbox(c + (A(x + n * 9, 992, z) if n else A(x, 992, z - 9)), (8, 6, 20) if n else (20, 6, 8), 1, 1, 'zinc'))])
    # pleated element between the halves
    P.put('air_filter', rbox(c + A(0, 970, 0), (216, 9, 272), 3, 1, 'orange'), *[rbox(c + A(0, 946, z), (184, 44, 1.6), 0, 0, 'filter_paper') for z in np.linspace(-118, 118, 44)], rbox(c + A(0, 966, 0), (190, 4, 246), .5, 0, 'filter_paper'))
    # corrugated hose, resonator, throttle
    a, b = c + A(134, 1018, 26), A(-300, 1040, 214); P.put('air_hose', bellows([a, (a + b) / 2 + A(0, 5, 2), b], 41, 41, 7, 32, 6, 'boot', 14, 14, 9)); P.put('air_hose_clamps', worm_clamp(a + A(6, 0, 0), (1, .1, 0), 45, 11, 'zinc', 60), worm_clamp(b - A(6, 0, 0), (1, .1, 0), 45, 11, 'zinc', 60)); P.put('air_duct', sdf.skin(sdf.U(14, sdf.path([b, A(-252, 1046, 212), A(-206, 1050, 190), A(-186, 1050, 150)], 41), sdf.box((-250, 1076, 214), (104, 60, 92), 20), sdf.box((-206, 1030, 230), (60, 60, 60), 18)), 4.4, 5000, 'black_plastic', 44)); P.put('air_flow_sensor', rbox(c + A(118, 1066, 26), (34, 12, 30), 3, 1, 'black_plastic'), rbox(c + A(118, 1078, 30), (18, 18, 30), 3, 1, 'connector'), *[bolt(c + A(118 + s * 13, 1072, 26 - s * 9), (0, 1, 0), 6, 3, False) for s in (1, -1)])
    P.put('throttle_body', sdf.skin(sdf.U(8, sdf.cyl((-184, 1050, 148), (-176, 1050, 84), 44, 4), sdf.box((-226, 1040, 112), (54, 78, 58), 9)), 4, 2400, 'cast_alu2'))
    P.put('intake_manifold', *[eng(q) for q in (sdf.skin(sdf.U(18, sdf.box((0, 432, -300), (300, 74, 400), 26), *[sdf.path([(s * 60, 420, z), (s * 55, 350, z), (s * 47, 294, z)], 23) for s in (1, -1) for z in bank(s)], sdf.box((-130, 440, -320), (110, 66, 110), 20)), 6, 9000, 'plastic2', 44), *[bolt((x, 470, z), (0, 1, 0), 10) for x in (-120, 120) for z in (-140, -460)])])


def cover():
    """the plastic cover on top of the engine"""
    out = Polygon([(-232, -96), (-150, -70), (70, -70), (92, -120), (160, -122), (176, -80), (236, -96), (258, -170), (262, -470), (226, -520), (-226, -520), (-262, -470), (-258, -170)]).buffer(-14).buffer(14, 6)
    def top(q): x, z = q[:, 0], q[:, 1]; y = 506 - 44 * (np.abs(x) / 262) ** 2.6 - 30 * np.clip((z + 170) / 100, 0, 1) ** 2 - 16 * np.clip((-430 - z) / 90, 0, 1) ** 2; y = y + 7 * (1 / (1 + np.exp((np.abs(x) - 96) / 9)) - 0) ; return np.column_stack([x, y, z])
    P.put('engine_cover', *[eng(m) for m in panel(out, top, 17, 5, 46, 'black_plastic', turn=-1)], *[eng(m) for m in panel(out, lambda q: top(q) - A(0, 4, 0), 40, 0, 0, 'black_plastic', turn=1)], *[eng(rbox((0, 515 - k * 0, z), (168 - abs(k) * 6, 4, 5), 1.4, 1, 'plastic2')) for k, z in enumerate(range(-420, -300, 20))], eng(text('V6', 46, 3, 'silver_trim', R=np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]]) , at=(0, 512, -230))))


def battery():
    c = A(552, 0, 470); w, h, d = 172, 202, 258; P.put('battery', rbox(c + A(0, 868 + h / 2 - 12, 0), (w, h - 24, d), 5, 2, 'black_plastic'), rbox(c + A(0, 868 + h - 14, 0), (w + 6, 22, d + 6), 5, 2, 'plastic2'), *[rbox(c + A(-10, 868 + h, z), (30, 5, 62), 2, 1, 'black_plastic') for z in (-52, 52)], *[lathe([(0, 0), (9.5, 0), (8.4, 18), (0, 18)], c + A(52, 868 + h - 4, z), (0, 1, 0), 22, 'steel') for z in (-96, 96)], rbox(c + A(-w / 2 - .4, 960, 0), (1, 96, 170), .4, 0, 'label_w'), rbox(c + A(-w / 2 - 1, 990, 0), (1, 30, 170), .4, 0, 'red'))
    def term(name, z, lever): q = c + A(52, 868 + h - 2, z); P.put(name, sdf.skin(sdf.D(1, sdf.U(4, sdf.cyl(q, q + A(0, 16, 0), 15, 2), sdf.box(q + A(-22, 8, lever * 4), (30, 12, 22), 3)), sdf.cyl(q - A(0, 4, 0), q + A(0, 24, 0), 8.6, .5)), 2, 1500, 'brass'), bolt(q + A(-20, 8, lever * 16), (0, 0, lever), 10), cyl(q + A(-20, 8, -14 * lever), q + A(-20, 8, 16 * lever), 3.2, .5, 12, 'zinc'))
    term('battery_minus', 96, 1); term('battery_plus', -96, -1); q = c + A(52, 868 + h, 0)
    P.put('battery_minus_cable', tube(spline([q + A(-36, 6, 100), q + A(-70, 4, 112), q + A(-106, -30, 116), q + A(-120, -110, 100), (440, 900, 520), (446, 780, 440)], 9), 7, 12, 'label_k')); P.put('battery_plus_cable', tube(spline([q + A(-36, 6, -100), q + A(-60, 10, -120), q + A(-40, 14, -160), (560, 1064, 300)], 9), 8, 12, 'label_k')); P.put('battery_plus_cover', rbox(q + A(-10, 20, -104), (66, 26, 52), 6, 2, 'red'))
    P.put('battery_clamp', rbox(c + A(0, 868 + h + 8, 0), (22, 6, d * 0 + 40), 1.5, 1, 'iron_dark'), rbox(c + A(0, 868 + h + 6, 0), (214, 5, 24), 1.5, 1, 'iron_dark'), *[cyl(c + A(s * 98, 856, 0), c + A(s * 98, 868 + h + 26, 0), 3.4, .6, 12, 'zinc') for s in (1, -1)]); P.put('battery_clamp_nuts', *[nut(c + A(s * 98, 868 + h + 9, 0), (0, 1, 0), 10, 7, 6.6, 10) for s in (1, -1)]); P.put('battery_tray', rbox(c + A(0, 862, 0), (198, 12, 282), 5, 1, 'black_plastic'), *[rbox(c + A(s * 96, 874, 0), (6, 30, 270), 2, 1, 'black_plastic') for s in (1, -1)], rbox(c + A(0, 838, 0), (150, 40, 200), 10, 2, 'paint_in'))
    # fuse and relay box
    f = A(560, 0, 214); P.put('fuse_box', rbox(f + A(0, 978, 0), (156, 70, 212), 10, 2, 'black_plastic'), rbox(f + A(0, 938, 0), (120, 30, 170), 8, 2, 'black_plastic')); P.put('fuse_box_lid', rbox(f + A(0, 1030, 0), (166, 44, 222), 11, 2, 'black_plastic'), *[rbox(f + A(0, 1053, z), (120, 4, 7), 1.5, 1, 'plastic2') for z in (-70, -50, -30)], rbox(f + A(0, 1053, 40), (110, 1.4, 70), .4, 0, 'label_w'), *[rbox(f + A(s * 84, 1010, z), (9, 34, 20), 2, 1, 'plastic2') for s in (1, -1) for z in (-60, 60)])


def brakes_bay():
    """the TRD Off-Road has a hydraulic booster: master cylinder, electric pump with accumulator, and the valves with their computer in one unit on the firewall. Shapes after the drawing in Toyota's manual, sizes estimated"""
    c = A(398, 966, -446); P.put('brake_booster', sdf.skin(sdf.U(7, sdf.box(c + A(0, 0, 8), (106, 106, 15), 6), sdf.box(c + A(0, 0, 66), (84, 86, 116), 10), sdf.box(c + A(4, -52, 84), (70, 50, 84), 9), sdf.box(c + A(44, 0, 74), (30, 90, 96), 6)), 3.4, 3600, 'cast_alu', 40), *[nut(c + A(sx * 42, sy * 42, 15), (0, 0, 1), 12, 8, 7, 5) for sx in (1, -1) for sy in (1, -1)], bellows([c + A(0, 0, -34), c + A(0, 0, 2)], 17, 25, 4, 22, 5, 'rubber', 4, 2, 2), cyl(c + A(0, 0, -72), c + A(0, 0, -26), 6, 1, 14, 'steel'))
    m = c + A(0, 0, 118); P.put('master_cylinder', sdf.skin(sdf.U(6, sdf.cyl(m + A(0, 0, -20), m + A(0, 0, 84), 27, 4), sdf.cyl(m + A(0, 0, 60), m + A(0, 0, 82), 37, 5), sdf.box(m + A(0, 26, 20), (46, 30, 90), 6)), 3, 2600, 'cast_alu', 40), lathe([(0, 0), (13, 0), (13, 5), (11, 7), (0, 7)], m + A(0, 0, 84), (0, 0, 1), 24, 'steel_dark'))
    r = c + A(0, 82, 104); P.put('brake_reservoir', sdf.skin(sdf.U(6, sdf.D(5, sdf.box(r, (122, 66, 156), 13), sdf.box(r + A(0, 40, -66), (160, 30, 90), 4, rot((1, 0, 0), 14))), sdf.box(r + A(0, -36, 0), (64, 22, 110), 6), sdf.cyl(r + A(8, 26, 34), r + A(8, 40, 34), 25, 2)), 3.4, 3400, 'reservoir', 50)); P.put('brake_fluid', sdf.skin(sdf.box(r + A(0, -9, 2), (112, 38, 146), 10), 5, 800, 'fluid_oil', 50))
    P.put('brake_reservoir_cap', lathe([(0, 38), (27, 38), (30, 41), (30, 50), (26, 53), (0, 54)], r + A(8, 0, 34), (0, 1, 0), 32, 'black_plastic'), *[rbox((0, 0, 0), (2.4, 9, 3), .8, 0, 'black_plastic').t(30, 45.6, 0).r((0, 1, 0), a).t(*(r + A(8, 0, 34))) for a in range(0, 360, 20)], lathe([(0, 54), (17, 54), (17, 54.6), (0, 54.6)], r + A(8, 0, 34), (0, 1, 0), 24, 'label_y')); P.put('brake_marks', *[rbox(r + A(-30, y, 78.4), (28, 1.8, 1), .3, 0, 'label_k') for y in (12, -14)])
    # the electric pump below, and the accumulator that it keeps full
    q = c + A(6, -86, 40); P.put('brake_pump', lathe([(0, 0), (30, 0), (34, 4), (34, 86), (30, 90), (0, 90)], q, (0, 0, 1), 34, 'steel_dark'), rbox(q + A(0, 6, 108), (66, 60, 40), 8, 2, 'cast_alu'), lathe([(34, 60), (36.4, 60), (36.4, 74), (34, 74)], q, (0, 0, 1), 34, 'rubber'), rbox(q + A(0, -30, 18), (24, 16, 30), 3, 1, 'black_plastic'))
    g = c + A(-74, -66, 124); P.put('brake_accumulator', lathe([(0, 0), (22, 0), (32, 7), (34, 14), (34, 78), (32, 88), (22, 97), (12, 99), (12, 106), (0, 106)], g, (0, 1, 0), 36, 'black_gloss'), lathe([(0, -14), (15, -14), (15, 1), (0, 1)], g, (0, 1, 0), 6, 'steel_dark'), rbox(g + A(0, 44, 34.2), (34, 40, 1), .3, 0, 'label_y'), tube(bend([g + A(0, -8, 0), g + A(30, -22, 6), q + A(-20, 6, 108)], 10), 7, 12, 'cast_alu'))
    a = c + A(98, -10, 76); P.put('abs_unit', rbox(a, (76, 112, 124), 8, 2, 'black_plastic'), *[rbox(a + A(39, y, 0), (3, 4, 96), 1, 1, 'plastic2') for y in (-34, -12, 10, 32)], rbox(a + A(6, 40, 74), (44, 26, 30), 4, 1, 'black_plastic'), rbox(a + A(6, 40, 92), (38, 20, 14), 3, 1, 'connector'), rbox(a + A(8, -30, 72), (30, 24, 26), 4, 1, 'black_plastic'), rbox(a + A(8, -30, 88), (24, 18, 12), 3, 1, 'connector'))
    ends = [m + A(sx * 24, sy * 21, 82) for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1))]; P.put('brake_pipes', *[k for i, e in enumerate(ends) for k in (nut(e, (0, 0, 1), 10, 12, 7, 1, 'steel', False), tube(bend([e, e + A(0, 0, 34 + 9 * i), A(486 + 12 * i, e[1] - 8, e[2] + 34 + 9 * i), A(486 + 12 * i, 800, e[2] + 20 + 8 * i), A(486 + 12 * i, 760, -430 + 10 * i), A(452 + 9 * i, 640, -452)], 16), 2.8, 8, 'steel_dark'))])


def washer():
    t = sdf.U(16, sdf.box((-676, 770, 512), (150, 280, 210), 26), sdf.path([(-650, 900, 540), (-622, 990, 590), (-606, 1052, 606)], [30, 24, 22])); P.put('washer_tank', sdf.skin(t, 6, 3600, 'reservoir', 50)); P.put('washer_cap', lathe([(0, 0), (30, 0), (33, 3), (33, 10), (28, 15), (0, 17)], (-604, 1056, 607), (.12, 1, .1), 32, 'blue_plastic'), rbox((-600, 1073, 608), (40, 5, 6), 2, 1, 'blue_plastic', rot((0, 1, 0), 30)))


def wiring():
    w = lambda pts, r=9, m='rubber': tube(spline(pts, 9), r, 10, m)
    P.put('engine_harness', w([(560, 960, 110), (470, 1010, 60), (360, 1030, 30), E(230, 420, -250), E(212, 420, -480), E(120, 440, -590), E(-60, 440, -600), E(-212, 420, -480), E(-216, 416, -170)], 12), w([E(212, 420, -260), E(250, 330, -140), E(330, 250, -140)], 8), w([E(330, 250, -140), E(340, 160, -170), E(300, 90, -200), E(296, 60, -180)], 7), w([E(-216, 416, -170), E(-190, 400, -60), E(-120, 392, -40)], 7), w([(-430, 1070, 200), (-380, 1100, 120), E(-240, 430, -260)], 7), *[w([E(s * (212 + 0), 420, z), B_(s, 50, 420, z)], 5) for s in (1, -1) for z in bank(s)])
    P.put('bay_harness', w([(640, 1030, -420), (668, 1040, -200), (668, 1036, 100), (654, 1010, 300), (650, 940, 560), (560, 820, 660), (300, 1000, 694), (0, 1004, 700), (-300, 1000, 694), (-560, 990, 660)], 10), w([(-640, 1030, -420), (-676, 1040, -200), (-690, 1040, 60), (-690, 1010, 330), (-640, 990, 460)], 9)); P.put('hood_cable', w([(0, 1034, 716), (180, 1036, 700), (420, 1030, 690), (640, 1090, 560), (690, 1112, 100), (680, 1110, -430)], 3.4))
def B_(s, u, v, z): return RE @ (rot((0, 0, 1), -30 * s) @ A(s * u, v, 0) + A(0, 0, z)) + A(0, CY, PZ)


def under():
    """what hangs on the engine's sides"""
    for s, n in ((1, ''), (-1, '_r')):
        o = B_(s, *outlets(bank(s))[1][1]); F = RE @ rot((0, 0, 1), -30 * s); d = F @ A(s, 0, 0); zc = o[2]; bot = A(s * 236, 560, -30)          # one converter for each head, bolted straight to its opening
        P.put('exhaust_manifold' + n, sdf.skin(sdf.U(9, sdf.box(o + d * 6, (11, 84, 84), 3, F), sdf.path([o + d * 14, o + d * 28, A(s * 283, 752, zc - 6), A(s * 264, 706, zc - 18)], [28, 28, 33, 52]), sdf.path([A(s * 264, 706, zc - 18), A(s * 262, 632, zc - 26), bot + A(0, 26, 0), bot], [53, 53, 31, 27])), 5, 5500, 'exhaust', 46), *[bolt(o + d * 11.5 + F @ A(0, y, z), d, 12) for y in (-33, 33) for z in (-33, 33)])
        P.put('exhaust_shield' + n, *[m for k in (0, 1) for m in panel(Polygon([(-150, 716), (150, 716), (164, 780), (120, 850), (-120, 850), (-164, 780)]).buffer(-16).buffer(16), lambda q, k=k: np.column_stack([s * (322 + 10 * np.cos(q[:, 0] / 60) * 0 - ((q[:, 1] - 770) / 90) ** 2 * 12 - (q[:, 0] / 164) ** 2 * 16 - k * 1.5), q[:, 1], q[:, 0] + zc]), 30, 0, 0, 'heat_shield', turn=(-s if k == 0 else s))])
        a = E(s * 186, 30, -300); f = A(s * 372, 588, a[2]); P.put('engine_mount' + n, sdf.skin(sdf.U(14, sdf.path([a, a + A(s * 60, -24, 0), f + A(-s * 30, 52, 0)], [34, 26, 28]), sdf.box(a, (30, 90, 120), 8)), 5, 2400, 'cast_alu2'), cyl(f + A(-s * 30, 40, 0), f + A(-s * 30, -14, 0), 44, 6, 28, 'rubber'), rbox(f + A(-s * 20, -18, 0), (120, 10, 120), 3, 1, 'iron_dark'), bolt(f + A(-s * 30, 84, 0), (0, 1, 0), 17))


def metal():
    """painted sheet metal round the engine bay"""
    for s, n in ((1, ''), (-1, '_r')):
        x = lambda y, z: 676 - 34 * np.clip((z - 380) / 300, 0, 1) - 30 * np.exp(-((y - 760) / 120) ** 2) * np.exp(-(z / 300) ** 2) * 0; g = Polygon([(-478, 640), (-478, 1148), (640, 1118), (690, 1040), (690, 700), (470, 640), (430, 760), (300, 900), (0, 950), (-300, 900), (-430, 760)]).buffer(-20).buffer(20, 5)
        fn = lambda d: (lambda q: np.column_stack([s * (x(q[:, 1], q[:, 0]) + d), q[:, 1], q[:, 0]])); P.put('inner_fender' + n, *panel(g, fn(0), 44, 2, 5, 'paint_in', turn=1 if s < 0 else -1) if False else [], *panel(g, fn(0), 44, 0, 0, 'paint_in', turn=s), *panel(g, fn(2), 44, 0, 0, 'paint_in', turn=-s)); P.put('inner_fender' + n, sweep(resample(spline([(s * 716, 1152, -478), (s * 718, 1146, -100), (s * 706, 1128, 300), (s * 676, 1100, 560), (s * 640, 1052, 690)], 6), 60), rrect(66, 34, 6, 2), 'paint_in', up=(0, 1, 0), fixed=True, crease=30), *[bolt((s * (720 - d), 1168 - e, z), (0, 1, 0), 10) for z, d, e in ((-400, 0, 2), (-150, 0, 5), (90, 5, 12), (330, 16, 25))])
        P.put('inner_fender' + n, rbox((s * 640, 880, 690), (150, 330, 5), 2, 1, 'paint_in'), rbox((s * 560, 846, 520 if s > 0 else 440), (260, 5, 320), 2, 1, 'paint_in'))
    # firewall and cowl
    g = Polygon([(-700, 640), (-440, 560), (-240, 640), (-200, 800), (200, 800), (240, 640), (440, 560), (700, 640), (706, 1190), (-706, 1190)]).buffer(-20).buffer(20, 5); fw = lambda d: (lambda q: np.column_stack([q[:, 0], q[:, 1], -490 - 40 * np.clip((800 - q[:, 1]) / 200, 0, 1) - d])); P.put('firewall', *panel(g, fw(0), 60, 0, 0, 'paint_in', turn=1), *panel(g, fw(2), 60, 0, 0, 'paint_in', turn=-1)); mat = Polygon([(-600, 830), (600, 830), (610, 1160), (-610, 1160)]).buffer(-24).buffer(24, 5); P.put('firewall_mat', *panel(mat, lambda q: np.column_stack([q[:, 0], q[:, 1], np.full(len(q), -478.)]), 60, 6, 11, 'foam', turn=1))
    P.put('cowl', *panel(Polygon([(-700, -600), (700, -600), (712, -500), (-712, -500)]), lambda q: np.column_stack([q[:, 0], 1262 - 30 * (np.abs(q[:, 0]) / 712) ** 2 - .32 * (q[:, 1] + 500) * -1 * .0 + np.interp(q[:, 1], [-600, -500], [22, 0]), q[:, 1]]), 44, 3, 40, 'black_plastic', turn=-1), *[rbox((x, 1262 - 30 * (abs(x) / 712) ** 2 + 10, -545), (5, 5, 60), 1, 0, 'black_trim') for x in np.linspace(-640, 640, 65)])
    # radiator support with its plastic cover and the hood's lock
    P.put('radiator_support', rbox((0, 1004, 664), (1300, 32, 52), 6, 2, 'paint_in'), *[rbox((s * 372, 770, 640), (34, 470, 40), 6, 2, 'paint_in') for s in (1, -1)], rbox((0, 520, 610), (760, 30, 40), 5, 1, 'paint_in'), rbox((0, 800, 690), (40, 400, 22), 5, 1, 'paint_in'))
    out = Polygon([(-610, 610), (-330, 556), (330, 556), (610, 610), (640, 720), (560, 776), (-560, 776), (-640, 720)]).buffer(-16).buffer(16, 5).difference(Point(-150, RZF).buffer(36, 16)).difference(sbox(-46, 690, 46, 800)); tp = lambda d: (lambda q: np.column_stack([q[:, 0], np.interp(q[:, 1], [556, 600, 700, 776], [1010, 1028, 1036, 1052]) - 16 * (np.abs(q[:, 0]) / 640) ** 2 - d, q[:, 1]])); P.put('radiator_cover', *panel(out, tp(0), 30, 3, 8, 'black_plastic', turn=-1), *panel(out, tp(3), 50, 0, 0, 'black_plastic', turn=1)); P.put('radiator_cover_clips', *[lathe([(0, 0), (11, 0), (11, 3), (7, 5), (0, 5)], (x, float(tp(0)(np.array([[x, z]], float))[0, 1]), z), (0, 1, 0), 20, 'plastic2') for x, z in ((-560, 660), (-380, 742), (-210, 600), (0, 640), (210, 600), (380, 742), (560, 660))])
    P.put('hood_lock', sdf.skin(sdf.D(2, sdf.box((0, 1030, 726), (74, 64, 34), 5), sdf.box((0, 1060, 726), (14, 50, 60), 4)), 3, 1400, 'zinc'), rbox((-34, 1048, 744), (50, 10, 14), 3, 1, 'black_plastic'), *[bolt((s * 28, 1012, 744), (0, 0, 1), 12) for s in (1, -1)])


cooling(); air(); cover(); battery(); brakes_bay(); washer(); wiring(); under(); metal()
if __name__ == '__main__':
    import sys
    import engine
    Q = Parts({**engine.P, **P})
    from pv import Shot, sheet
    print(P.tris(), 'tris'); S = Shot(Q)
    V = {'b1': [((0, 2500, 1700), (0, 900, 80)), ((-900, 1700, 1100), (-200, 960, 200)), ((900, 1700, 1100), (240, 940, 160)), ((-60, 1750, -350), (0, 980, 300))]}
    for k in sys.argv[1:] or V: sheet([S.pic(v[0], v[1], size=(900, 640), ao=8, under=len(v) > 2) for v in V[k]], f'/tmp/{k}.jpg')
