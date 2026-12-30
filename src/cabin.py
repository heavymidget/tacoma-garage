"""Inside the cab: what the jobs need (glove box, cabin filter, OBD port, switches) and enough around it to know where you are"""
from geo import *
from dims import *
import sdf
from body import rp, rs, both, sm, I1

P = Parts()


def seat(x, z0, back=1):
    c = sdf.U(26, sdf.box((x, 868, z0), (500, 130, 500), 50), sdf.box((x + 205, 896, z0 - 10), (96, 120, 440), 40), sdf.box((x - 205, 896, z0 - 10), (96, 120, 440), 40)); c = sdf.D(24, c, sdf.box((x, 950, z0 + 10), (290, 60, 420), 26)); R = rot((1, 0, 0), -17); q = lambda a, b, d: A(x, 890, z0 - 225) + R @ A(a, b, d)
    b = sdf.U(26, sdf.box(q(0, 300, -30), (450, 600, 110), 48, R), sdf.box(q(200, 250, 8), (90, 440, 130), 40, R), sdf.box(q(-200, 250, 8), (90, 440, 130), 40, R)); h = sdf.box(q(0, 690, -26), (270, 170, 96), 44, R)
    ms = [sdf.skin(c, 11, 2600, 'fabric', 60), sdf.skin(b, 11, 3400, 'fabric', 60), sdf.skin(h, 9, 1100, 'fabric', 60), *[cyl(q(s * 60, 570, -30), q(s * 60, 640, -28), 6, 1, 10, 'steel') for s in (1, -1)]]
    ms += [*[tube(spline([q(s * 118, 20 + 0, 34), q(s * 124, 260, 32), q(s * 122, 520, 28)], 8), 3, 6, 'dash2') for s in (1, -1)], *[tube(spline([(x + s * 128, 932, z0 + 210), (x + s * 130, 930, z0), (x + s * 126, 926, z0 - 180)], 8), 3, 6, 'dash2') for s in (1, -1)], rbox((x, 770, z0), (420, 60, 420), 16, 1, 'dash')]; return ms


def seats():
    P.put('seat', *seat(386, -1500)); P.twin('seat')
    c = sdf.U(20, *[sdf.box((x, 850, -2330), (w, 130, 480), 46) for x, w in ((400, 520), (-60, 420), (-470, 420))]); R = rot((1, 0, 0), -20); b = sdf.U(16, *[sdf.box(A(x, 880, -2560) + R @ A(0, 290, 0), (w, 580, 110), 44, R) for x, w in ((400, 510), (-60, 410), (-470, 410))]); P.put('rear_seat', sdf.skin(c, 13, 3000, 'fabric', 60), sdf.skin(b, 13, 3600, 'fabric', 60), *[sdf.skin(sdf.box(A(x, 880, -2560) + R @ A(0, 640, 0), (230, 130, 90), 40, R), 11, 700, 'fabric', 60) for x in (400, -60, -470)])


def floor():
    g = Polygon([(-742, -520), (742, -520), (760, -2700), (-760, -2700)]); h = lambda q: np.column_stack([q[:, 0], 590 + 150 * sm((190 - np.abs(q[:, 0])) / 90) * (1 - .5 * sm((-1700 - q[:, 1]) / 400)) + 90 * sm((q[:, 1] + 640) / 110) + 120 * sm((-2080 - q[:, 1]) / 90), q[:, 1]]); P.put('floor', *panel(g, h, 44, 0, 0, 'carpet', turn=-1, back='paint_in', thick=14))
    P.put('headliner', *panel(rs([(0, -1310), (560, -1370), (600, -1500), (600, -2560), (560, -2630), (0, -2640)], 20), lambda q: np.column_stack([q[:, 0], np.interp(q[:, 1], [-2650, -2300, -1900, -1500, -1300], [1712, 1756, 1768, 1756, 1722]) - 40 * (np.abs(q[:, 0]) / 620) ** 2.4, q[:, 1]]), 70, 3, 10, 'headliner', turn=1)); P.put('inside_mirror', rbox((0, 1610, -1210), (240, 66, 22), 10, 2, 'black_plastic'), rbox((0, 1610, -1222), (226, 54, 2), .8, 0, 'mirror'), cyl((0, 1640, -1205), (0, 1690, -1190), 9, 1, 12, 'black_plastic'))
    # console with the shifter, brake lever
    c = sdf.U(16, sdf.box((0, 800, -1180), (250, 190, 560), 34), sdf.box((0, 880, -1560), (230, 200, 330), 40)); P.put('console', sdf.skin(sdf.D(8, c, *[sdf.box((x, 906, -968), (82, 84, 82), 38) for x in (47, -47)], sdf.box((-54, 910, -1310), (92, 60, 150), 14)), 8, 6000, 'dash', 50), rbox((34, 898, -1130), (150, 10, 190), 8, 2, 'black_gloss')); P.put('shifter', cyl((14, 900, -1130), (14, 990, -1136), 10, 1, 16, 'chrome'), sdf.skin(sdf.U(12, sdf.box((14, 1010, -1140), (46, 60, 62), 20), sdf.box((14, 1026, -1134), (42, 34, 80), 16)), 4, 1600, 'black_plastic', 60), bellows([(14, 902, -1130), (14, 950, -1133)], 38, 14, 3, 20, mat='fabric2')); P.put('gear_marks', *[text(t, 8, .8, 'label_w', R=np.array([[-1., 0, 0], [0, 0, 1.], [0, 1., 0]]), at=(82, 903.4, z)) for t, z in (('P', -1066), ('R', -1090), ('N', -1114), ('D', -1138), ('S', -1162))])


def dash():
    prof = [(-560, 1222), (-640, 1236), (-800, 1214), (-890, 1180), (-926, 1130), (-930, 1040), (-912, 980), (-922, 900), (-900, 830), (-830, 790), (-700, 780), (-580, 800)]
    g = rp(prof, 14, 4); s = sdf.prism(rings_of(g)[0], -738, 738, sdf.SIDE, r=8); hood = sdf.box((380, 1176, -896), (344, 140, 170), 40); cut = sdf.box((-440, 884, -890), (404, 176, 220), 10); g2 = g.buffer(-24, 4).union(Polygon([(-590, 806), (-700, 806), (-700, 1190), (-540, 1190)])); inner = sdf.prism(rings_of(max(g2.geoms, key=lambda a: a.area) if hasattr(g2, 'geoms') else g2)[0], -712, 712, sdf.SIDE); mid = sdf.box((0, 1040, -900), (300, 330, 120), 26); P.put('dashboard', sdf.skin(sdf.D(5, sdf.U(14, s, hood, mid), cut, sdf.box((0, 1120, -972), (216, 128, 60), 6), sdf.box((380, 1158, -960), (300, 112, 170), 22), inner), 9, 15000, 'dash', 46), rbox((-440, 1090, -926), (380, 10, 24), 4, 1, 'silver_trim'))
    P.put('instruments', rbox((380, 1158, -878), (290, 104, 6), 3, 1, 'screen'), *[lathe([(40, 0), (46, 4), (48, 0)], (x, 1158, -884), (0, 0, -1), 40, 'silver_trim') for x in (290, 470)], rbox((380, 1158, -884), (72, 88, 5), 3, 1, 'screen')); P.put('instrument_needles', *[bar(A(x, 1158, -889), A(x, 1158, -889) + rot((0, 0, 1), a) @ A(0, 34, 0), 2.6, 2, .5, 'red', up=(0, 0, 1)) for x, a in ((290, 128), (470, 128))], *[bar(A(x, 1158, -888) + rot((0, 0, 1), a) @ A(0, 34, 0), A(x, 1158, -888) + rot((0, 0, 1), a) @ A(0, 40, 0), 1.6, 1.4, .3, 'label_w', up=(0, 0, 1)) for x in (290, 470) for a in range(-130, 131, 26)])
    # gear and warning lights sit between the dials
    P.put('gear_display', text('D', 26, 1, 'label_w', R=rot((0, 1, 0), 180), at=(380, 1172, -887.6))); P.put('radio', rbox((0, 1120, -950), (214, 126, 34), 6, 2, 'black_gloss'), rbox((0, 1124, -967.6), (178, 100, 1.4), .5, 0, 'screen'), *[lathe([(0, 0), (13, 0), (12, 14), (0, 15)], (s * 97, 1074, -966), (0, 0, -1), 22, 'silver_trim') for s in (1, -1)]); P.put('climate_controls', rbox((0, 980, -958), (260, 84, 20), 8, 2, 'black_plastic'), *[lathe([(0, 0), (27, 0), (30, 4), (28, 20), (24, 22), (0, 22)], (x, 982, -967), (0, 0, -1), 32, 'dash2') for x in (-86, 0, 86)], *[rbox((x, 982, -990.4), (3, 24, 2), .6, 0, 'label_w') for x in (-86, 0, 86)])
    P.put('air_vents', *[m for x in (640, 170, -170, -640) for m in (lathe([(40, 0), (52, 2), (54, 10), (48, 14), (42, 12), (40, 0)], (x, 1110, -926), (0, 0, -1), 32, 'silver_trim'), lathe([(0, 0), (42, 0), (42, 6), (0, 6)], (x, 1110, -920), (0, 0, -1), 30, 'dark'), *[rbox((x, 1110 + d, -932), (2 * math.sqrt(42 ** 2 - d * d) - 4, 3, 14), 1, 0, 'black_plastic') for d in (-24, -8, 8, 24)])])
    # steering column and wheel
    c = A(380, 1076, -1012); n = unit(A(0, .42, -.9)); F = frame(n); wh = [m.x(F, c) for m in (ring((0, 0, 0), 180, 15, (0, 0, 1), 56, 12, 'dash'), *[sdf.skin(sdf.U(14, sdf.path([(0, 0, -20), A(170 * math.cos(math.radians(a)), 170 * math.sin(math.radians(a)), 0)], [26, 13])), 5, 700, 'dash', 60) for a in (0, 180)], sdf.skin(sdf.path([(0, 0, -20), (0, -168, 0)], [30, 15]), 5, 700, 'silver_trim', 60), sdf.skin(sdf.U(18, sdf.cyl((0, 0, -30), (0, 0, 8), 68, 18), sdf.box((0, -20, -14), (150, 70, 36), 16)), 5, 2600, 'dash', 60))]; P.put('steering_wheel', *wh); P.put('steering_column', cyl(c + A(0, -10, 24), c - n * 200, 46, 10, 24, 'dash'), *[bar(c - n * 74 + F @ A(s * 44, 4, 0), c - n * 80 + F @ A(s * 160, 16, 0), 13, 12, 4, 'black_plastic') for s in (1, -1)]); P.put('ignition', lathe([(0, 0), (20, 0), (20, 8), (15, 12), (0, 12)], (232, 1010, -936), (0, 0, -1), 28, 'black_gloss'), text('START', 5, .8, 'label_w', R=rot((0, 1, 0), 180), at=(232, 1012, -948.6)))
    # hand lever of the parking brake, behind the shifter on the driver's side. It is drawn released
    a, b = A(66, 886, -1408), A(66, 944, -1262); u = unit(b - a); P.put('parking_brake_lever', sdf.skin(sdf.U(5, sdf.path([a, a + (b - a) * .5, b], [10, 11, 12]), sdf.path([a + (b - a) * .52, b - u * 6], 15.5)), 3, 1800, 'black_plastic', 60), cyl(b + u * 8, b + u * 22, 6.4, 2, 18, 'chrome'), lathe([(12.4, 0), (14, 0), (14, 3), (12.4, 3)], b + u * 6, u, 22, 'chrome')); P.put('parking_brake_boot', bellows([a + A(0, -4, 6), a + (b - a) * .22, a + (b - a) * .5], 30, 15, 4, 24, 5, 'fabric2', 4, 2, 2), rbox((66, 897, -1360), (60, 6, 128), 2.5, 1, 'dash2'))
    # pedals and the diagnostic plug under the dash
    P.put('brake_pedal', bar((352, 1000, -700), (352, 772, -826), 14, 22, 3, 'steel_dark'), rbox((352, 752, -838), (104, 62, 18), 7, 2, 'rubber', rot((1, 0, 0), 28))); P.put('gas_pedal', bar((238, 900, -680), (238, 760, -790), 12, 18, 3, 'black_plastic'), rbox((238, 742, -800), (58, 128, 16), 6, 2, 'rubber', rot((1, 0, 0), 30)))
    o = A(520, 792, -842); P.put('obd_port', plate(Polygon([(-20, -9), (20, -9), (24, 9), (-24, 9)]).buffer(3), 0, 20, 1.5, 'black_plastic', np.array([[-1., 0, 0], [0, 0, 1.], [0, 1., 0]]) , o + A(0, -18, 0)), *[rbox(o + A(-17.5 + 5 * i, -18.6, z), (2.4, 1.4, 2.4), 0, 0, 'brass') for i in range(8) for z in (-4.4, 4.4)], rbox(o + A(0, 8, 0), (70, 14, 40), 4, 1, 'black_plastic')); P.put('obd_jumper', tube(spline([o + A(-17.5 + 5 * 3, -19, 4.4), o + A(-2.5, -34, 5), o + A(8, -46, 0), o + A(15, -34, -4), o + A(-17.5 + 5 * 4, -19, -4.4)], 9), 1.5, 8, 'yellow'), *[cyl(o + A(a, -19, z), o + A(a, -30, z), 2.6, .5, 10, 'yellow') for a, z in ((-2.5, 4.4), (2.5, -4.4))])


def glove_box():
    """lid, bin, tray, back cover, and behind them the filter in the blower housing"""
    x0, x1, y0, y1 = -636, -246, 800, 966; cx = (x0 + x1) / 2; f = rp([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 14); face = lambda q: np.column_stack([q[:, 0], q[:, 1], -922 - 6 * np.cos((q[:, 0] - cx) / 230) + 26 * sm((850 - q[:, 1]) / 60)]); P.put('glove_box', *panel(f, face, 26, 5, 16, 'dash', turn=-1), *panel(f.buffer(-6), lambda q: face(q) + A(0, 0, 16), 60, 0, 0, 'dash2', turn=1), rbox((cx, 942, -935), (112, 26, 12), 5, 2, 'black_plastic'), *[rbox((x, 880, -880), (4, 110, 60), 1.5, 0, 'dash2') for x in (x0 + 26, x1 - 26)])
    P.put('glove_box_bin', rbox((cx, 806, -862), (364, 5, 100), 1.5, 0, 'dash2'), *[rbox((x, 884, -862), (5, 160, 100), 1.5, 0, 'dash2') for x in (x0 + 12, x1 - 12)], rbox((cx, 966, -862), (364, 5, 100), 1.5, 0, 'dash2')); P.put('glove_box_tray', rbox((cx - 26, 872, -862), (296, 4, 84), 1.5, 0, 'plastic2'), rbox((cx + 124, 880, -862), (4, 130, 84), 1.5, 0, 'plastic2'), *[rbox((cx + 121.6, 846, z), (1, 40, 8), .3, 0, 'dark') for z in (-886, -862, -838)])
    P.put('glove_box_cover', rbox((cx, 886, -812), (356, 152, 4), 1.5, 1, 'dash2'), rbox((cx, 958, -816), (120, 8, 10), 2, 1, 'plastic2'), *[rbox((cx + a, 880, -815), (90, 100, 3), 2, 1, 'plastic2') for a in (-118, 0, 118)])
    fy = 896; h = sdf.D(5, sdf.U(12, sdf.box((cx, fy + 6, -690), (330, 190, 216), 24), sdf.cyl((cx, 770, -690), (cx, 850, -690), 100, 12), sdf.box((cx + 230, fy + 6, -690), (200, 140, 180), 20)), sdf.box((cx, fy, -790), (254, 46, 240), 4)); P.put('blower_housing', sdf.skin(h, 7, 5000, 'black_plastic', 44)); P.put('cabin_filter_cover', rbox((cx, fy, -802), (274, 62, 6), 3, 1, 'black_plastic'), *[rbox((cx + a, fy, -806), (5, 44, 6), 1.5, 0, 'black_plastic') for a in np.linspace(-100, 100, 9)], *[rbox((cx + s * 143, fy, -800), (16, 26, 16), 4, 1, 'plastic2') for s in (1, -1)])
    P.put('cabin_filter', rbox((cx, fy, -692), (236, 25, 1), .2, 0, 'filter_paper'), *[rbox((cx, fy, z), (236, 25, 1.4), 0, 0, 'filter_paper') for z in np.linspace(-782, -594, 34)], *[rbox((cx + s * 121, fy, -690), (4, 31, 204), 1, 0, 'white_plastic') for s in (1, -1)], *[rbox((cx, fy, z), (244, 31, 4), 1, 0, 'white_plastic') for z in (-790, -588)], text('THIS SIDE UP', 7, .6, 'green', R=rot((0, 1, 0), 180), at=(cx + 40, fy, -792.2)), M([(cx - 40, fy - 7, -792.6), (cx - 54, fy - 7, -792.6), (cx - 47, fy + 9, -792.6)], [(0, 1, 2), (0, 2, 1)], 'green'))


seats(); floor(); dash(); glove_box()
if __name__ == '__main__':
    import sys
    from pv import Shot, sheet
    print(P.tris(), 'tris'); S = Shot(P, hide=('headliner',))
    V = {'i1': [((200, 1900, -2500), (0, 1000, -1000)), ((-440, 1050, -1700), (-440, 930, -800)), ((700, 700, -1500), (420, 860, -860)), ((60, 1500, -1500), (330, 1080, -900))]}
    for k in sys.argv[1:] or V: sheet([S.pic(v[0], v[1], size=(900, 640), ao=8, fov=50) for v in V[k]], f'/tmp/{k}.jpg')
