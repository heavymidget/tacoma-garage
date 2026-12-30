"""Frame, steering, front suspension, axles, driveline, exhaust, tank, spare"""
from geo import *
from dims import *
import sdf

P = Parts()


# ------------------------------------------------------------- frame
def rail_line():
    #        z     x    y(mid)  height width
    k = A([[684, 398, 560, 96, 66], [470, 398, 560, 112, 68], [330, 400, 575, 120, 70], [140, 402, 604, 122, 70], [-90, 404, 612, 122, 70], [-280, 412, 590, 126, 72], [-430, 446, 535, 132, 76], [-560, 496, 478, 132, 78], [-700, 522, 450, 130, 80], [-1200, 540, 446, 128, 80], [-1900, 556, 448, 128, 80], [-2350, 548, 455, 128, 78], [-2650, 508, 490, 124, 74], [-2950, 452, 556, 118, 70], [-3250, 424, 628, 112, 68], [-3582, 414, 668, 108, 66], [-3900, 408, 640, 106, 64], [-4150, 404, 600, 104, 62], [-4500, 402, 588, 98, 60], [-4735, 402, 588, 96, 60]])
    s = spline(k[:, [1, 2, 0]], 6); h = np.interp(-s[:, 2], -k[:, 0], k[:, 3]); w = np.interp(-s[:, 2], -k[:, 0], k[:, 4]); return s, w, h


def rail_at(z): s, w, h = rail_line(); i = lambda a: np.interp(-z, -s[:, 2], a); return A(i(s[:, 0]), i(s[:, 1]), z), i(w), i(h)


def frame_parts():
    s, w, h = rail_line(); prof = rrect(1, 1, .11, 2); m = sweep(s, prof, 'frame', scale=np.stack([w, h], 1), fixed=True, crease=30); ms = [m]
    for z in (-3000, -3420, -3760, -4350): # weld seams and holes hinted by plates
        c, ww, hh = rail_at(z); ms.append(rbox(c + A(ww * .5 + 1, 0, 0), (3, hh * .7, 90), 1.4, 1, 'frame'))
    for z in np.arange(-900, -2300, -260): c, ww, hh = rail_at(z); ms.append(lathe([(0, 0), (14, 0), (14, .6), (0, .6)], c + A(-ww * .5 - .2, 0, 0), (-1, 0, 0), 16, 'dark'))
    # cab and bed mounts: brackets with rubber pads
    for z, out, y in ((-455, 95, 40), (-1290, 60, 42), (-2250, 62, 42), (-2880, 62, 40), (-3900, 58, 38), (-4600, 52, 36)):
        c, ww, hh = rail_at(z); x0 = c[0] + ww / 2 - 4; ms += [rbox((x0 + out / 2, c[1] + 20, z), (out, 9, 92), 3, 1, 'frame'), side([(z - 42, c[1] + 18), (z + 42, c[1] + 18), (z + 26, c[1] - 40), (z - 26, c[1] - 40)], x0, x0 + 5, mat='frame'), lathe([(0, 0), (30, 0), (32, 4), (28, 20), (30, 34), (0, 34)], (x0 + out * .55, c[1] + 24, z), (0, 1, 0), 22, 'rubber')]
    both = [q for a in ms for q in (a, a.mirror())]
    # cross tubes
    tubes = [(-2020, 0, 58, 84), (-2830, 0, 40, 70), (-3300, 36, 40, 66), (-3830, 26, 50, 60), (-4420, 0, 60, 70), (-4735, 0, 56, 80)]
    for z, up, hh, ww in tubes:
        c, rw, _ = rail_at(z); both.append(rbox((0, c[1] + up, z), (2 * c[0] - rw + 6, hh, ww), 12, 2, 'frame'))
    c, rw, _ = rail_at(630); both.append(rbox((0, 552, 654), (2 * c[0], 62, 44), 8, 2, 'frame'))   # front tie bar behind the bumper
    both += [rbox((sx * 398, 560, 684), (120, 118, 9), 3, 1, 'frame') for sx in (1, -1)]
    P.put('frame', *both)


def crossmembers():
    # front crossmember: carries the steering gear and the front arms. Its middle is the front jacking point
    y = 372; pts = [(-396, 548), (-352, 470), (-250, y + 34), (-120, y + 26), (120, y + 26), (250, y + 34), (352, 470), (396, 548), (396, 470), (330, 398), (240, y - 30), (110, y - 40), (-110, y - 40), (-240, y - 30), (-330, 398), (-396, 470)]
    m = front(Polygon(pts).buffer(-10).buffer(10), 142, 236, b=9, nb=2, mat='frame'); boss = lathe([(0, -26), (24, -26), (36, -20), (42, 0), (42, 8)], (0, y - 40, 189), (0, 1, 0), 28, 'frame')
    lugs = [rbox((s * x, 356, 189), (58, 40, 128), 8, 2, 'frame') for s in (1, -1) for x in (296,)]
    P.put('crossmember_front', m, boss, *lugs)
    # rear crossmember of the front arms, under the oil pan
    pts = [(-420, 560), (-372, 470), (-300, 372), (-190, 330), (0, 322), (190, 330), (300, 372), (372, 470), (420, 560), (420, 500), (392, 420), (322, 318), (200, 272), (0, 264), (-200, 272), (-322, 318), (-392, 420), (-420, 500)]
    g = Polygon(pts).buffer(-8).buffer(8); m = front(g, -318, -246, b=8, nb=2, mat='frame'); holes = [lathe([(0, 0), (r, 0), (r, .8), (0, .8)], (x, 268.5 + abs(x) * .03, -282), (0, -1, 0), 18, 'dark') for x, r in ((-190, 13), (-120, 11), (-60, 11), (60, 11), (120, 11), (190, 13))]
    P.put('crossmember_rear', m, *holes)
    # No. 3 crossmember: carries the back of the transmission
    pts = [(-528, 412), (-528, 352), (-330, 344), (-130, 326), (-70, 388), (70, 388), (130, 326), (330, 344), (528, 352), (528, 412), (330, 398), (236, 386), (112, 386), (76, 452), (-76, 452), (-112, 386), (-236, 386), (-330, 398)]
    m = front(Polygon(pts).buffer(-6).buffer(6), -958, -852, b=8, nb=2, mat='frame'); bs = [bolt((s * 500, 382 + d, -850), (0, 0, 1), 14) for s in (1, -1) for d in (-10, 12)]
    P.put('crossmember_trans', m, *bs)



# ------------------------------------------------------------- front suspension, driver's side
def cast(name, solid, res=4, tris=6000, mat='cast_iron', crease=42): P.put(name, sdf.skin(solid, res, tris, mat, crease))


def bush(c, axis, r, w, mat='frame', bolt_af=0, cam=False):
    ms = [lathe([(r - 7, -w/2), (r, -w/2), (r, w/2), (r - 7, w/2), (r - 7, -w/2)], c, axis, 26, mat), lathe([(8, -w/2 - 2), (r - 8, -w/2 - 2), (r - 7, 0), (r - 8, w/2 + 2), (8, w/2 + 2)], c, axis, 22, 'rubber'), cyl(A(c) - unit(A(axis)) * (w/2 + 5), A(c) + unit(A(axis)) * (w/2 + 5), 9, 1, 18, 'steel_dark')]
    return ms


BJL, BJU = A(716, 268, 6), A(652, 604, -14); LF, LR = A(296, 356, 189), A(330, 344, -282); UF, UR = A(438, 636, 96), A(438, 628, -118); HUB = A(TF - 52, WY, 0)


def suspension():
    # lower arm: a pressed box with two legs
    legs = [(LF[0] - 4, LF[2] + 26), (LF[0] + 60, LF[2] + 34), (430, 150), (560, 78), (680, 52), (742, 40), (752, 0), (736, -34), (640, -62), (540, -118), (440, -232), (380, -308), (326, -320), (306, -262), (360, -196), (400, -118), (404, 0), (380, 90), (300, 150)]
    out = Polygon(legs).buffer(-12).buffer(20, 6).buffer(-8, 6); hole = Polygon([(446, 60), (540, 30), (556, -30), (520, -70), (462, -120), (446, -40)]).buffer(-10).buffer(8, 6)
    hgt = lambda x, z: 352 - np.clip((x - 300) / 420, 0, 1) * 52 - 10 * np.sin(np.clip((x - 300) / 420, 0, 1) * pi)
    top = panel(out.difference(hole), lambda q: np.column_stack([q[:, 0], hgt(q[:, 0], q[:, 1]) + 26, q[:, 1]]), 34, 9, 58, 'frame', turn=-1); low = panel(out.difference(hole.buffer(12)), lambda q: np.column_stack([q[:, 0], hgt(q[:, 0], q[:, 1]) - 26, q[:, 1]]), 34, 6, 12, 'frame', turn=1)
    P.put('lower_arm', top, low, bush(LF, (0, 0, 1), 30, 66), bush(LR, (0, 0, 1), 30, 66), rbox((600, 338, 0), (70, 12, 74), 4, 1, 'frame'))
    # cams and bolts that set the alignment
    for c, s in ((LF, 1), (LR, -1)): P.put('lower_arm_bolts', bolt(c + A(0, 0, s * 52), (0, 0, s), 24, washer=0, mat='zinc'), lathe([(0, 0), (33, 0), (33, 4), (0, 4)], c + A(0, 0, s * 48), (0, 0, s), 28, 'zinc'), nut(c - A(0, 0, s * 50), (0, 0, -s), 24, stud=8), cyl(c - A(0, 0, 50), c + A(0, 0, 50), 8, 1, 14, 'zinc'))
    P.put('lower_ball_joint', lathe([(0, -26), (16, -26), (26, -18), (30, -6), (30, 12), (24, 18), (0, 18)], BJL + A(-2, 14, 0), (0, 1, 0), 26, 'cast_iron'), bellows([BJL + A(-2, 30, 0), BJL + A(-2, 56, 0)], 24, 13, 2, 22, flat0=2, flat1=2), rbox(BJL + A(-6, 6, 0), (74, 14, 96), 5, 1, 'cast_iron'), *[bolt(BJL + A(8 if k else -30, -2, z), (0, -1, 0), 17) for k in (0, 1) for z in (-36, 36)])
    # upper arm
    a = sdf.U(14, sdf.path([UF + A(18, 0, -6), A(520, 640, 62), A(604, 622, 16), BJU + A(0, 16, 0)], [17, 17, 18, 24]), sdf.path([UR + A(18, 0, 6), A(520, 632, -84), A(604, 618, -40), BJU + A(0, 16, 0)], [17, 17, 18, 24]), sdf.box(A(598, 620, -12), (46, 20, 64), 6))
    P.put('upper_arm', sdf.skin(a, 4, 3600, 'iron_dark'), bush(UF, (0, 0, 1), 25, 48, 'iron_dark'), bush(UR, (0, 0, 1), 25, 48, 'iron_dark'), lathe([(0, -10), (22, -10), (25, 0), (25, 14), (18, 22), (0, 24)], BJU + A(0, 8, 0), (0, 1, 0), 24, 'iron_dark'), bellows([BJU + A(0, -2, 0), BJU + A(0, -26, 0)], 22, 11, 2, 20, flat0=2, flat1=2), cyl(UR - A(0, 0, 44), UF + A(0, 0, 40), 7, 1, 12, 'zinc'), bolt(UF + A(0, 0, 40), (0, 0, 1), 19), nut(UR - A(0, 0, 44), (0, 0, -1), 19))
    # knuckle, hub
    k = sdf.U(22, sdf.cyl(A(660, WY, 0), A(706, WY, 0), 62, 8), sdf.path([A(684, WY + 40, -4), A(676, 480, -14), A(660, 552, -18), BJU + A(6, -34, 0)], [32, 24, 21, 20]), sdf.path([A(690, WY - 40, 2), A(706, 322, 4), BJL + A(-2, 58, 0)], [32, 27, 24]), sdf.path([A(690, WY - 26, 34), A(700, 352, 92), A(702, 352, 142)], [24, 17, 19]), sdf.path([A(692, WY + 44, -50), A(694, WY + 72, -104)], [18, 15]), sdf.path([A(692, WY - 44, -50), A(694, WY - 72, -104)], [18, 15]))
    P.put('knuckle', sdf.skin(sdf.D(3, k, sdf.cyl(A(600, WY, 0), A(730, WY, 0), 34, 1)), 4.5, 5200, 'cast_iron')); P.put('hub', lathe([(0, 640), (30, 640), (44, 664), (54, 700), (54, 724), (86, 726), (88, 738), (84, 746), (46, 746), (42, 768), (0, 768)], (0, WY, 0), (1, 0, 0), 40, 'cast_iron'), *[cyl((736, WY + 69.85 * math.sin(math.radians(60 * i + 14)), 69.85 * math.cos(math.radians(60 * i + 14))), (786, WY + 69.85 * math.sin(math.radians(60 * i + 14)), 69.85 * math.cos(math.radians(60 * i + 14))), 6, 1, 12, 'steel') for i in range(6)])
    # coil and shock absorber
    lo, hi = A(566, 338, -6), A(478, 872, -8); u = unit(hi - lo); pt = lambda d: lo + u * d; L = np.linalg.norm(hi - lo)
    P.put('coilover', *bush(lo + A(0, 6, 0), (0, 0, 1), 24, 54, 'steel_dark'), cyl(pt(24), pt(300), 27, 2, 28, 'zinc_yellow'), cyl(pt(300), pt(L - 60), 9, 0, 14, 'chrome'), lathe([(27, 0), (64, 6), (74, 10), (76, 18), (72, 18), (62, 12), (27, 10)], pt(196), u, 36, 'iron_dark'), spring(pt(210), pt(L - 58), 58, 7.2, 7.2, mat='spring'), lathe([(0, 0), (70, 0), (76, 6), (76, 20), (40, 36), (0, 38)], pt(L - 56), u, 36, 'iron_dark'), *[nut(pt(L - 24) + rot(u, a) @ (frame(u)[:, 0] * 56), u, 14, stud=9) for a in (0, 120, 240)])
    P.put('coilover_bolt', bolt(lo + A(0, 6, 40), (0, 0, 1), 22), nut(lo + A(0, 6, -40), (0, 0, -1), 22), cyl(lo + A(0, 6, -40), lo + A(0, 6, 40), 8, 1, 14, 'zinc'))
    # tower on the frame that holds the coil and the upper arm
    t = [(-150, 660), (-120, 760), (-86, 872), (78, 872), (112, 760), (150, 660)]; P.put('frame', *[q for m in (side(Polygon(t).buffer(-6).buffer(6), 392, 400, mat='frame', b=2), flat(Point(478, -8).buffer(82, 12).union(sbox(396, -78, 480, 62)), 866, 873, mat='frame', b=2), side([(-86, 872), (-120, 700), (-112, 700), (-78, 872)], 398, 470, mat='frame'), side([(78, 872), (112, 700), (104, 700), (70, 872)], 398, 470, mat='frame'), *[rbox((436, 634, z), (58, 62, 6), 2, 1, 'frame') for z in (62, 130, -84, -152)]) for q in (m, m.mirror())])
    # stabilizer bar
    bar_ = bend([(0, 566, 452), (330, 566, 452), (420, 540, 440), (520, 470, 330), (556, 440, 262)], 46); P.put('stabilizer_bar', tube(bar_, 13, 14, 'iron_dark'), tube(bar_, 13, 14, 'iron_dark').mirror(), *[q for m in (rbox((352, 562, 452), (44, 48, 46), 8, 2, 'rubber'), rbox((352, 556, 452), (34, 58, 54), 4, 1, 'iron_dark'), bolt((352, 530, 474), (0, -1, 0), 14), bolt((352, 530, 430), (0, -1, 0), 14)) for q in (m, m.mirror())])
    P.put('stabilizer_link', cyl((574, 438, 262), (618, 330, 90), 6, 1, 12, 'iron_dark'), ball((574, 438, 262), 15, 14, 'iron_dark'), ball((618, 334, 90), 15, 14, 'iron_dark'), nut((590, 438, 262), (1, 0, 0), 17), bellows([(556, 440, 262), (572, 439, 262)], 11, 13, 1, 16, flat0=1, flat1=1))
    P.twin('lower_arm', 'lower_arm_bolts', 'lower_ball_joint', 'upper_arm', 'knuckle', 'hub', 'coilover', 'coilover_bolt', 'stabilizer_link')


# ------------------------------------------------------------- front brakes
def brakes():
    X = TF - 92   # middle of the disc
    P.put('front_rotor', lathe([(56, 6), (150, 6), (159.5, 6.6), (159.5, 14), (76, 14), (76, 52), (52, 52), (52, 48), (72, 48), (72, 6)], (X, WY, 0), (1, 0, 0), 72, 'rotor', 30), lathe([(100, -14), (159.5, -14), (159.5, -6.6), (150, -6), (100, -6), (100, -14)], (X, WY, 0), (1, 0, 0), 72, 'rotor', 30), *[rbox((0, 0, 0), (12.4, 40, 4), .5, 0, 'cast_iron').t(0, 134, 0).r((1, 0, 0), a).t(X, WY, 0) for a in range(0, 360, 10)])
    sh = Point(0, 0).buffer(166, 24).difference(Point(0, 0).buffer(62, 16)).difference(Polygon([(0, 0), (-260, 190), (-260, -190)])); P.put('front_dust_shield', side(shapely.affinity.translate(sh, 0, WY), X - 34, X - 32.4, mat='steel_dark', b=.4))
    # four piston caliper behind the axle
    c = lambda a, r, x=0: A(X + x, WY + r * math.sin(math.radians(a)), -r * math.cos(math.radians(a))); arcs = lambda r, x, rr, a0=-36, a1=36, n=6: sdf.path([c(a0 + (a1 - a0) * i / n, r, x) for i in range(n + 1)], rr)
    body = sdf.U(10, arcs(142, -42, 21), arcs(142, 40, 20), *[sdf.path([c(a, 150, -42), c(a, 174, -26), c(a, 178, 0), c(a, 174, 26), c(a, 150, 40)], 11) for a in (-34, 34)], sdf.path([c(0, 150, -42), c(0, 178, -18), c(0, 178, 18), c(0, 150, 40)], 6), *[sdf.cyl(c(a, 134, -64), c(a, 134, -30), 27, 5) for a in (-19, 19)], *[sdf.cyl(c(a, 134, 34), c(a, 134, 58), 26, 5) for a in (-19, 19)], *[sdf.path([c(a, 128, -48), c(a * 1.32, 112, -50)], 13) for a in (-34, 34)])
    body = sdf.D(4, body, sdf.D(0, sdf.cyl((X - 23, WY, 0), (X + 23, WY, 0), 166, 1), sdf.cyl((X - 40, WY, 0), (X + 40, WY, 0), 40, 1)), sdf.box(c(0, 168), (54, 74, 60), 6)); P.put('front_caliper', sdf.skin(body, 3.6, 8000, 'cast_iron', 40), cyl(c(33, 158, -58), c(33, 170, -76), 5, 1, 12, 'steel'), lathe([(0, 0), (5.5, 0), (6.5, 4), (6.5, 9), (5, 14), (0, 15)], c(33, 171, -78), c(33, 171, -78) - c(33, 159, -59), 12, 'rubber'))
    pad = lambda s, k: panel(Polygon([(-36, 100), (36, 100), (46, 150), (38, 158), (-38, 158), (-46, 150)]).buffer(-3).buffer(3), lambda q: np.column_stack([np.full(len(q), X + s * (25.5 if k else 20.5)), WY + q[:, 0], -q[:, 1]]), 40, .6, 5 if k else 6.4, 'steel_dark' if k else 'black_trim', turn=-s)
    P.put('front_pads', *[q for s in (1, -1) for k in (0, 1) for q in pad(s, k)], *[q for s in (1, -1) for q in pad(-s, 1)][:0])
    P.put('front_pad_pins', *[cyl(c(a, 158, -60), c(a, 158, 58), 3.6, .8, 12, 'steel') for a in (-13, 13)], tube(bend([c(-15, 163, 30), c(-6, 170, 30), c(6, 170, 30), c(15, 163, 30)], 8), 1.3, 8, 'steel'), side([(z, y) for z, y in ((-150, WY - 34), (-170, WY - 20), (-170, WY + 20), (-150, WY + 34), (-153, WY + 34), (-167, WY + 22), (-167, WY - 22), (-153, WY - 34))][::1], X - 12, X + 12, mat='steel', b=.2))
    P.put('front_caliper_bolts', *[bolt(c(a * 1.32, 112, -66), (-1, 0, 0), 17, shaft=20) for a in (-34, 34)])
    h = spline([c(-20, 140, -70), c(-24, 160, -110), A(560, 470, -150), A(470, 560, -170), A(432, 600, -190)], 8); P.put('front_brake_hose', tube(h, 6, 10, 'rubber'), cyl(c(-20, 140, -62), c(-20, 140, -76), 8, 1, 14, 'steel'), rbox((432, 604, -190), (12, 26, 22), 2, 1, 'steel_dark'))
    P.twin('front_rotor', 'front_dust_shield', 'front_caliper', 'front_pads', 'front_pad_pins', 'front_caliper_bolts', 'front_brake_hose')


# ------------------------------------------------------------- steering gear
RY, RZ, GX = 398, 272, 236          # the axis of the rack, and where the guide presses on it, across from the pinion
VB, VT = A(239, RY, RZ - 20), A(222, RY + 104, RZ - 58)          # shaft of the pinion and the valve: where it meets the rack, and the top of the valve's housing
def solid_steering_gear():                           # the housing from the outside. steer_in.py hollows it out
    g = sdf.U(10, sdf.cyl((-262, RY, RZ), (250, RY, RZ), 27, 3), sdf.cyl((250, RY, RZ), (306, RY, RZ), 31, 5), sdf.cyl((-306, RY, RZ), (-250, RY, RZ), 31, 4), sdf.cyl(VB + (VT - VB) * .18, VT, 29, 5), sdf.cyl((GX, RY - 6, RZ + 8), (GX, RY - 42, RZ + 40), 24, 5))
    g = sdf.U(2, g, *[sdf.cyl((300 * s, RY, RZ), (326 * s, RY, RZ), 26.4, 1.5) for s in (1, -1)])          # the boots sit on these necks
    for x in (-212, 176): g = sdf.U(9, g, sdf.cyl((x, RY - 26, RZ - 58), (x, RY + 34, RZ - 58), 29, 4), sdf.box((x, RY + 4, RZ - 34), (50, 40, 50), 8))
    return g
def steering():
    P.put('steering_gear', sdf.skin(solid_steering_gear(), 4, 9000, 'cast_alu2', 40), *[lathe([(8, 0), (24, 0), (26, 3), (24, 7), (8, 7)], (x, RY + 33, RZ - 58), (0, 1, 0), 24, 'rubber') for x in (-212, 176)], cyl((222, RY + 100, RZ - 57), (217, RY + 136, RZ - 68), 11, 2, 20, 'steel'))
    P.put('steering_gear_bolts', *[q for x in (-212, 176) for q in (bolt((x, RY + 41, RZ - 58), (0, 1, 0), 22, washer=40), nut((x, RY - 58, RZ - 58), (0, -1, 0), 22, stud=10), cyl((x, RY - 58, RZ - 58), (x, RY + 40, RZ - 58), 7.5, 1, 14, 'zinc'))])
    # inner boots with their clamps, tie rods
    P.put('rack_boot', bellows([(314, RY, RZ), (452, RY - 6, RZ - 14)], 27, 12, 10, 26, 6, 'boot', 9, 14, 12)); P.put('rack_boot_clamp', clamp((322, RY, RZ), (1, 0, 0), 28.5, 6, 1.4, 'zinc', True, 60), clamp((447, RY - 6, RZ - 13.6), (1, -.04, -.1), 13, 5, 1, 'zinc', True, 30))
    e = A(702, 390, 142); r0 = A(440, RY - 5, RZ - 13); d = unit(e - r0); P.put('tie_rod', cyl(r0, r0 + d * 120, 9.5, 1, 16, 'steel_dark'), cyl(r0 + d * 96, r0 + d * 236, 7.5, .5, 14, 'steel'), cyl(r0 + d * 150, e - d * 14, 13, 3, 18, 'iron_dark'), lathe([(0, -14), (16, -14), (20, -6), (20, 8), (14, 14), (0, 14)], e + A(0, 0, 0), (0, 1, 0), 22, 'iron_dark'), bellows([e + A(0, -12, 0), e + A(0, -34, 0)], 17, 9, 2, 18, flat0=1, flat1=2), nut(r0 + d * 152, -d, 22, 9, 15, 0, 'steel', False)); P.put('tie_rod_nut', nut(e - A(0, 46, 0), (0, -1, 0), 19, 11, 12, 5))
    P.twin('rack_boot', 'rack_boot_clamp', 'tie_rod', 'tie_rod_nut')
    # fluid pipes on the gear, and the joint to the steering column
    a = bend([(236, RY + 62, RZ - 14), (236, RY + 62, RZ + 20), (180, RY + 46, RZ + 34), (-150, RY + 40, RZ + 30), (-196, RY + 30, RZ + 22), (-196, RY + 26, RZ + 8)], 12); b = bend([(224, RY + 78, RZ - 18), (224, RY + 80, RZ + 10), (170, RY + 60, RZ + 24), (60, RY + 50, RZ + 18), (30, RY + 34, RZ + 10), (30, RY + 26, RZ + 4)], 12); P.put('steering_gear_pipes', tube(a, 4, 10, 'steel'), tube(b, 4, 10, 'steel'), *[nut(q, d, 14, 9, 8, 0, 'steel', False) for q, d in (((236, RY + 62, RZ - 22), (0, 0, 1)), ((224, RY + 78, RZ - 26), (0, 0, 1)), ((-196, RY + 24, RZ + 8), (0, 1, 0)), ((30, RY + 24, RZ + 4), (0, 1, 0)))])
    s0, s1, s2 = A(216, RY + 138, RZ - 68), A(238, 628, 60), A(330, 792, -330); P.put('steering_shaft', cyl(s0, s0 + unit(s1 - s0) * 40, 17, 3, 18, 'iron_dark'), cyl(s0 + unit(s1 - s0) * 34, s1, 10, 1, 16, 'steel_dark'), ball(s1, 21, 16, 'iron_dark'), cyl(s1, s2, 11, 1, 16, 'steel_dark'), bellows([s1 + (s2 - s1) * .3, s1 + (s2 - s1) * .55], 20, 20, 6, 20), ball(s0 + unit(s1 - s0) * 30, 20, 16, 'iron_dark'), bolt(s0 + A(18, 8, 0), (1, 0, 0), 12))


# ------------------------------------------------------------- front axle
FF, FFN = FD + A(74, 44, -70), unit(A(.86, .22, -.46)); FDR, FDN = FD + A(58, -102, -48), unit(A(.9, -.42, -.12))   # fill and drain plug, and the way they face
PIN = A(112, 396, -300); TFO = E(171, -144, -1331)


def solid_front_diff():                              # the castings from the outside. axles_in.py hollows them out
    x, y, z = FD
    dome = sdf.cyl((x - 62, y, z), (x + 70, y, z), 114, 42); neck = sdf.cone((x + 40, y, z), (x + 108, y, z), 74, 53); nose = sdf.cone((PIN[0], y + 3, z - 40), (PIN[0], PIN[1], PIN[2] + 34), 84, 46); belly = sdf.box((x + 8, y - 84, z - 26), (104, 58, 120), 22)
    a = sdf.U(20, dome, neck, nose, belly); rib = [sdf.box((x + 30, y + 86, z - 60), (9, 60, 170), 3), sdf.box((PIN[0], y - 46, z - 150), (9, 60, 150), 3), sdf.box((PIN[0] + 44, y, z - 150), (60, 9, 150), 3)]; a = sdf.U(9, a, *rib, sdf.cyl(FF - FFN * 34, FF + FFN * 1, 21, 3), sdf.cyl(FDR - FDN * 34, FDR + FDN * 1, 24, 3), sdf.cyl((x + 62, y - 52, z + 60), (x + 82, y - 52, z + 60), 17, 3), sdf.cyl((x + 62, y - 22, z + 88), (x + 82, y - 22, z + 88), 17, 3), sdf.cyl((x + 62, y - 82, z + 34), (x + 82, y - 82, z + 34), 17, 3))
    ring_ = [sdf.cyl((x - 72, y + 126 * math.sin(math.radians(t)), z + 126 * math.cos(math.radians(t))), (x - 46, y + 126 * math.sin(math.radians(t)), z + 126 * math.cos(math.radians(t))), 12, 2) for t in range(0, 360, 36)]; return sdf.U(8, a, sdf.cyl((x - 72, y, z), (x - 47, y, z), 126, 3), *ring_)
def solid_front_tube(): x, y, z = FD; return sdf.U(14, sdf.cone((x - 74, y, z), (x - 150, y, z), 112, 46), sdf.cyl((x - 150, y, z), (-268, y, z), 42, 4), sdf.cyl((-262, y, z), (-300, y, z), 56, 5), sdf.cyl((-70, y, z), (-120, y, z), 56, 6), sdf.box((-92, y - 6, z + 58), (76, 74, 54), 10), sdf.cyl((x - 80, y, z), (x - 72, y, z), 126, 3), *[sdf.box((-190, y - 34, z + 20), (76, 40, 60), 9)])
def front_axle():
    x, y, z = FD
    P.put('front_diff', sdf.skin(solid_front_diff(), 4, 16000, 'cast_iron', 44), *[bolt((x - 46, y + 126 * math.sin(math.radians(t)), z + 126 * math.cos(math.radians(t))), (1, 0, 0), 12, mat='steel_dark') for t in range(0, 360, 36)])
    # tube to the passenger's side with the motor that joins the axle
    P.put('front_diff_tube', sdf.skin(solid_front_tube(), 4, 9000, 'cast_alu2', 42)); act = sdf.U(6, sdf.box((-96, y - 6, z + 108), (92, 84, 42), 10), sdf.cyl((-112, y + 6, z + 120), (-112, y + 6, z + 142), 32, 5), sdf.box((-40, y + 18, z + 106), (36, 26, 26), 6)); P.put('front_axle_actuator', sdf.skin(act, 3.4, 3600, 'black_plastic', 42), *[bolt((-96 + a, y - 6 + b, z + 129), (0, 0, 1), 10) for a, b in ((-38, 34), (38, 34), (-38, -34), (38, -34))], tube(bend([(-22, y + 18, z + 106), (10, y + 22, z + 100), (20, y + 90, z + 60), (-40, y + 150, z + 10)], 24), 6, 8, 'rubber'))
    # plugs with their gaskets
    P.put('front_diff_fill', socket_head(FF + FFN * 1.9, FFN, 32, 10, 6, 14, 'zinc', 22)); P.put('front_diff_fill_gasket', lathe([(11.4, 0), (16.5, 0), (16.5, 1.8), (11.4, 1.8), (11.4, 0)], FF + FFN * .2, FFN, 32, 'alu'))
    P.put('front_diff_drain', socket_head(FDR + FDN * 1.9, FDN, 36, 10, 7, 13, 'zinc', 24), cyl(FDR - FDN * 11, FDR - FDN * 16, 7, 1, 16, 'dark')); P.put('front_diff_drain_gasket', lathe([(12.4, 0), (18.5, 0), (18.5, 1.8), (12.4, 1.8), (12.4, 0)], FDR + FDN * .2, FDN, 32, 'copper'))
    # pinion flange
    P.put('front_diff_flange', lathe([(0, 0), (34, 0), (34, 14), (50, 20), (50, 30), (0, 30)], PIN + A(0, 0, 34), (0, 0, -1), 36, 'steel_dark'), lathe([(46, 0), (52, 0), (52, 14), (46, 14), (46, 0)], PIN + A(0, 0, 44), (0, 0, -1), 32, 'iron_dark'))
    # mounts
    m1 = sdf.U(12, sdf.path([(x + 84, y - 52, z + 60), (206, 356, z + 96), (214, 346, z + 132)], [14, 13, 16]), sdf.path([(x + 84, y - 22, z + 88), (206, 360, z + 104)], 12), sdf.path([(x + 84, y - 82, z + 34), (204, 340, z + 84)], 12), sdf.cyl((214, 326, z + 138), (214, 370, z + 138), 33, 4)); P.put('front_diff_mounts', sdf.skin(m1, 3.6, 4200, 'iron_dark'), *[bolt((x + 98, y + a, z + b), (1, 0, 0), 17) for a, b in ((-52, 60), (-22, 88), (-82, 34))], lathe([(0, 0), (26, 0), (28, 5), (18, 9), (0, 9)], (214, 370, z + 138), (0, 1, 0), 24, 'rubber'), bolt((214, 326, z + 138), (0, -1, 0), 19, washer=46))
    m2 = sdf.U(12, sdf.path([(-160, y - 48, z + 22), (-196, y - 52, z + 24), (-226, 346, z + 132)], [15, 16, 17]), sdf.cyl((-226, 326, z + 138), (-226, 370, z + 138), 33, 4)); P.put('front_diff_mounts', sdf.skin(m2, 3.6, 2600, 'iron_dark'), lathe([(0, 0), (26, 0), (28, 5), (18, 9), (0, 9)], (-226, 370, z + 138), (0, 1, 0), 24, 'rubber'), bolt((-226, 326, z + 138), (0, -1, 0), 19, washer=46))
    P.put('front_diff_breather', tube(spline([(x - 10, y + 120, z - 10), (x - 20, y + 170, z - 40), (210, 640, -160), (300, 760, -300), (330, 900, -400)], 8), 5, 8, 'rubber'), rbox((x - 10, y + 119, z - 10), (20, 12, 16), 3, 1, 'steel'))
    # half shafts
    a, b = A(x + 104, y, z), A(TF - 122, WY + 2, 0)
    def shaft(name, a, b):
        u = unit(b - a); L = np.linalg.norm(b - a); q = lambda t: a + u * t; P.put(name, lathe([(0, 0), (38, 0), (51, 7), (52, 14), (52, 74), (50, 78), (0, 78)], q(0), u, 40, 'rust'), bellows([q(76), q(178)], 47, 17, 5, 28, 6, 'boot', 8, 14, 13), clamp(q(82), u, 51, 9, 1.4, 'zinc', False), clamp(q(172), u, 18.5, 7, 1, 'zinc', False), cyl(q(170), q(L - 130), 14, 1, 18, 'iron_dark'), bellows([q(L - 138), q(L - 46)], 17, 45, 5, 28, 6, 'boot', 12, 8, 12), clamp(q(L - 52), u, 48.5, 9, 1.4, 'zinc', False), clamp(q(L - 130), u, 18.5, 7, 1, 'zinc', False), lathe([(0, 0), (47, 0), (49, 6), (49, 30), (36, 48), (24, 54), (0, 54)], q(L - 48), u, 36, 'iron_dark'))
    shaft('cv_shaft', a, b); shaft('cv_shaft_r', A(-300, y, z), A(-b[0], b[1], b[2]))


def ujoint(c, d, up, s=1, yoke=None, flange=True, mat='iron_dark'):
    """cross with its two yokes: c middle, d along the shaft, away from the flange"""
    d = unit(A(d)); F = frame(d, up); u, v = F[:, 0], F[:, 1]; ms = [cyl(c - u * 33 * s, c + u * 33 * s, 8.5 * s, 1, 16, 'steel'), cyl(c - v * 33 * s, c + v * 33 * s, 8.5 * s, 1, 16, 'steel'), ball(c, 14 * s, 14, 'cast_iron')]
    for k in (-1, 1):
        ms += [cyl(c + u * k * 22 * s, c + u * k * 37 * s, 14.5 * s, 1.4, 22, 'steel'), cyl(c + v * k * 22 * s, c + v * k * 37 * s, 14.5 * s, 1.4, 22, 'steel')]
        ms += [sdf.skin(sdf.U(7, sdf.cyl(c + u * k * 24 * s, c + u * k * 36 * s, 20 * s, 3), sdf.box(c + u * k * 31 * s + d * 22 * s, (12 * s, 34 * s, 40 * s), 4, F), sdf.cyl(c + d * 36 * s, c + d * 52 * s, 33 * s, 4)), 3.4, 1500, mat), sdf.skin(sdf.U(7, sdf.cyl(c + v * k * 24 * s, c + v * k * 36 * s, 20 * s, 3), sdf.box(c + v * k * 31 * s - d * 22 * s, (34 * s, 12 * s, 40 * s), 4, F), sdf.cyl(c - d * 34 * s, c - d * 46 * s, 34 * s, 3)), 3.4, 1500, mat)]
    return ms


def flange_plate(c, d, w, t, mat='iron_dark', af=14, spin=45, nuts=1):
    """square flange with four bolts; c on its face, d the way its bolts point"""
    d = unit(A(d)); F = frame(d); g = Polygon(rrect(w, w, w * .2, 4)).buffer(0); ms = [plate(g, -t, 0, 1.4, mat, F @ rot((0, 0, 1), spin), c)]; r = w * .52
    for a in range(4): q = c + F @ (rot((0, 0, 1), spin + 45 + 90 * a) @ A(r, 0, 0)); ms.append(nut(q, d, af, 11, af * .6, 6, 'zinc') if nuts else bolt(q, d, af))
    return ms


def zerk(at, d, mat='brass'):
    return [bolt(at, d, 8, 4, False, 6, 6, 'zinc'), lathe([(0, 0), (2.6, 0), (2.6, 3), (3.4, 4.4), (3.4, 6), (2.2, 8), (0, 8.6)], A(at) + unit(A(d)) * 4, d, 14, 'zinc')]


def front_driveshaft():
    a, b = PIN + A(0, 0, -44), TFO + A(0, 0, 46); u = unit(b - a); L = np.linalg.norm(b - a); q = lambda t: a + u * t
    P.put('front_driveshaft', *ujoint(a, u, (0, 1, 0), .92), flange_plate(PIN + A(0, 0, -6), (0, 0, 1), 74, 9, nuts=0), cyl(q(44), q(66), 31, 2, 28, 'iron_dark'), cyl(q(60), q(L - 236), 25.5, 0, 28, 'iron_dark'), lathe([(25, 0), (30, 5), (30, 30), (21, 40), (21, 62)], q(L - 240), u, 28, 'iron_dark'), bellows([q(L - 206), q(L - 118)], 26, 27, 7, 24, 6, 'boot', 6, 6, 6), clamp(q(L - 204), u, 27.5, 7, 1.2, 'zinc', False), clamp(q(L - 121), u, 28.5, 7, 1.2, 'zinc', False), cyl(q(L - 122), q(L - 40), 28, 2, 28, 'iron_dark'), *ujoint(b, -u, (0, 1, 0), .92), flange_plate(TFO + A(0, 0, 8), (0, 0, -1), 74, 9, nuts=0))
    # rings that show the balance marks
    P.put('front_driveshaft', lathe([(25.6, 0), (26.2, 0), (26.2, 14), (25.6, 14)], q(L * .3), u, 28, 'label_y'))
    F = frame(u); za = a + F @ A(10, 8, 0) * 1.0; na = unit(F @ A(-.64, -.62, .4)); P.put('zerk_front', *zerk(a + na * 13, na)); nb = unit(F @ A(-.64, -.62, -.4)); P.put('zerk_rear', *zerk(b + nb * 13, nb))
    P.put('front_driveshaft_nuts', *[nut(PIN + A(0, 0, 2) + rot((0, 0, 1), 90 * k) @ A(38.5, 0, 0) + A(0, 0, 2), (0, 0, 1), 14, 11, 9, 5) for k in range(4)], *[nut(TFO + A(0, 0, -4) + rot((0, 0, 1), 90 * k) @ A(38.5, 0, 0), (0, 0, -1), 14, 11, 9, 5) for k in range(4)])


# ------------------------------------------------------------- covers under the engine
def skid_y(x, z):
    """height of the front cover's sheet"""
    x, z = np.asarray(x, float), np.asarray(z, float); y = np.interp(z, [190, 235, 300, 420, 520, 575, 618, 640], [318, 317, 319, 334, 362, 392, 428, 452]); wide = np.interp(z, [200, 300, 480, 560, 640], [292, 322, 372, 400, 470]); s = np.maximum(0, np.abs(x) - wide); return y + np.where(s > 0, 26 * (np.sqrt(1 + (s / 26) ** 2) - 1) * 1.9, 0) - 5 * np.exp(-((np.abs(x) - 120) / 26) ** 2) * np.interp(z, [240, 280, 480, 540], [0, 1, 1, 0])


def skids():
    out = Polygon([(-405, 640), (405, 640), (436, 600), (436, 505), (418, 470), (430, 400), (420, 290), (352, 236), (322, 200), (74, 200), (56, 236), (36, 252), (0, 258), (-36, 252), (-56, 236), (-74, 200), (-322, 200), (-352, 236), (-420, 290), (-430, 400), (-418, 470), (-436, 505), (-436, 600)]).buffer(-9).buffer(9, 6); wins = [Polygon(rrect(46, 40, 5, 3)).buffer(0) for _ in (0, 1)]; wins = [shapely.affinity.translate(w, s * 292, 452) for w, s in zip(wins, (1, -1))]
    out = out.difference(unary_union(wins)); top = lambda d: (lambda q: np.column_stack([q[:, 0], skid_y(q[:, 0], q[:, 1]) + d, q[:, 1]]))
    P.put('skid_front', *panel(out, top(0), 26, 1.6, 3.4, 'skid', turn=1), *panel(out, top(3.4), 34, 0, 0, 'skid', turn=-1)); P.put('skid_front', *[rbox((s * 150, skid_y(150, 628) + 15, 634), (52, 30, 5), 2, 1, 'skid') for s in (1, -1)])
    P.put('skid_front_bolts', *[bolt((x, skid_y(x, z) - .4, z), (0, -1, 0), 12, washer=22, shaft=20) for x, z in ((-196, 566), (196, 566), (-262, 226), (262, 226))])
    o2 = Polygon([(-182, 214), (-96, 214), (-84, 190), (-40, 170), (40, 170), (84, 190), (96, 214), (182, 214), (206, 150), (212, 40), (206, -90), (188, -232), (132, -240), (108, -226), (30, -96), (-8, -84), (-46, -96), (-120, -226), (-144, -240), (-192, -232), (-208, -90), (-212, 40), (-206, 150)]).buffer(-7).buffer(7, 6).difference(Point(138, -128).buffer(17, 12)).difference(Point(-150, -40).buffer(12, 12))
    y2 = lambda x, z: np.interp(z, [-240, -205, -150, 120, 170, 214], [260, 260, 255, 258, 290, 305]) - 5 * np.exp(-((np.abs(x) - 104) / 20) ** 2) * np.interp(z, [-60, -20, 90, 130], [0, 1, 1, 0]); t2 = lambda d: (lambda q: np.column_stack([q[:, 0], y2(q[:, 0], q[:, 1]) + d, q[:, 1]]))
    P.put('skid_rear', *panel(o2, t2(0), 24, 1.6, 3.4, 'skid', turn=1), *panel(o2, t2(3.4), 32, 0, 0, 'skid', turn=-1), *[rbox((s * 140, 312, 214), (40, 16, 5), 2, 1, 'skid') for s in (1, -1)])
    P.put('skid_rear_bolts', *[bolt((x, float(y2(x, z)) - .4, z), (0, -1, 0), 12, washer=22, shaft=20) for x, z in ((-148, 186), (148, 186), (-164, -216), (162, -216))])
    # rubber sheet at the side of the engine, held by five clips (passenger's side)
    g = Polygon([(120, 520), (110, 700), (-60, 716), (-196, 650), (-206, 520), (-90, 470), (40, 476)]).buffer(-10).buffer(10); P.put('apron_seal_r', side(g, -414, -411.6, mat='rubber', b=.4), *[lathe([(0, 0), (9, 0), (9, 2.4), (5, 4), (0, 4)], (-414, y, z), (-1, 0, 0), 16, 'black_plastic') for z, y in ((96, 540), (92, 678), (-58, 694), (-180, 630), (-180, 540))])
    P['apron_seal'] = [m.mirror() for m in P['apron_seal_r']]


# ------------------------------------------------------------- transmission and transfer case: made in engine space, then tilted into the truck
def put_eng(name, *ms): P.put(name, *[eng(q) for m in ms for q in (m if isinstance(m, (list, tuple)) else [m])])


ZB, ZT0, ZT1, ZX0, ZX1 = -600, -800, -1250, -1352, -1560     # bell housing front, case front and back, transfer case front and back
BELL = [(200 * math.cos(math.radians(a)), 200 * math.sin(math.radians(a))) for a in (10, 38, 66, 114, 142, 170, 208, 332)]                            # bolts to the engine
def solid_case():                                    # bell housing, case and the piece for the transfer case, from the outside. trans_in.py hollows them out
    bell = sdf.U(16, sdf.cone((0, 0, ZB), (0, -4, ZT0 + 10), 196, 134), sdf.cyl((0, 0, ZB - 16), (0, 0, ZB), 206, 3)); case = sdf.U(18, sdf.cone((0, -4, ZT0 + 20), (0, -4, ZT1), 124, 101), sdf.box((0, -84, (ZT0 + ZT1) / 2 - 10), (262, 84, ZT0 - ZT1 - 40), 14))
    tail = sdf.U(14, sdf.cone((0, -2, ZT1 + 6), (0, 0, ZX0 + 4), 104, 92), sdf.cyl((0, 0, ZX0 - 0), (0, 0, ZX0 + 16), 118, 3), sdf.box((0, -98, ZT1 - 46), (120, 40, 80), 8))
    ribs = [sdf.box((0, 0, (ZT0 + ZT1) / 2), (9, 248 - 6 * k, 380), 3, rot((0, 0, 1), a)) for k, a in enumerate((20, 50, 80, 110, 140, 165))]; rb = [sdf.box((0, 0, (ZB + ZT0) / 2 - 6), (9, 392, 190), 3, rot((0, 0, 1), a)) for a in range(12, 180, 24)]; rings = [sdf.torus((0, -4, z), 117 - (ZT0 - z) * .045, 6, (0, 0, 1)) for z in (ZT0 - 100, ZT0 - 210, ZT0 - 330)]
    lugs = [sdf.cyl((x, y, ZB - 34), (x, y, ZB), 15, 2) for x, y in BELL]; return sdf.U(8, sdf.U(12, bell, case, tail), *ribs, *rb, *rings, *lugs, sdf.cyl((-70, -34, ZT1 - 30), (-126, -34, ZT1 - 30), 25, 3), sdf.box((132, -20, ZT0 - 160), (40, 90, 130), 10))
def transmission():
    rf = A(-126, -34, ZT1 - 30); m = sdf.skin(solid_case(), 5.5, 26000, 'cast_alu2', 44); put_eng('trans_case', m, *[bolt((x, y, ZB - 34), (0, 0, -1), 14) for x, y in BELL], bolt((158, -4, ZT0 - 130), (1, 0, 0), 12), rbox((166, 6, ZT0 - 160), (24, 60, 74), 6, 2, 'black_plastic'), rbox((184, 20, ZT0 - 150), (16, 26, 34), 4, 1, 'connector'))
    # oil pan with its bolts, drain plug and overflow plug
    g = Polygon(rrect(280, 392, 30, 6)).buffer(0); zc = (ZT0 + ZT1) / 2 - 8; yp = -128; bl = lambda h, i: sweep if False else None
    lv = [(0, 0), (0, -5), (7, -10), (13, -40), (22, -50), (36, -53)]; rs = rings_of(shapely.segmentize(g, 30))[0]; V = np.concatenate([np.column_stack([inset(rs, d)[:, 0], np.full(len(rs), yp + h), inset(rs, d)[:, 1] + zc]) for d, h in lv]); n = len(rs); f = grid_faces(len(lv), n, wrap_v=True); cap_ = tri2d([inset(rs, 36)]); f = np.concatenate([f, cap_ + (len(lv) - 1) * n]); pan = M(V, f, 'black_plastic', 34); vol = np.einsum('ij,ij->i', pan.v[pan.f[:, 0]] - pan.mid, np.cross(pan.v[pan.f[:, 1]] - pan.v[pan.f[:, 0]], pan.v[pan.f[:, 2]] - pan.v[pan.f[:, 0]])).sum()
    if vol < 0: pan.f = pan.f[:, ::-1].copy()
    pan.mat = 'iron_dark'; bs = [bolt((x, yp - 6, z + zc), (0, -1, 0), 10) for x, z in [(sx * 131, z) for sx in (1, -1) for z in (-150, -88, -28, 32, 92, 152)] + [(x, sz * 187) for sz in (1, -1) for x in (-90, -30, 30, 90)]]
    put_eng('trans_pan', pan, *[rbox((x, yp - 51, zc + 20), (16, 7, 250), 3, 1, 'iron_dark') for x in (-54, 54)], *bs)
    d, o = A(62, yp - 53, zc - 136), A(8, yp - 53, zc - 118); put_eng('trans_pan', lathe([(0, 0), (17, 0), (17, 4), (0, 4)], d + A(0, 1, 0), (0, -1, 0), 24, 'iron_dark'), lathe([(0, 0), (15, 0), (15, 4), (0, 4)], o + A(0, 1, 0), (0, -1, 0), 24, 'iron_dark'))
    put_eng('trans_drain', bolt(d + A(0, -3.4, 0), (0, -1, 0), 14, 9, True, 14, 12)); put_eng('trans_drain_gasket', lathe([(6.2, 0), (10.5, 0), (10.5, 1.6), (6.2, 1.6), (6.2, 0)], d + A(0, -3, 0), (0, -1, 0), 24, 'copper')); put_eng('trans_overflow', socket_head(o + A(0, -4.6, 0), (0, -1, 0), 20, 5, 6, 12, 'zinc_yellow', 12)); put_eng('trans_overflow_gasket', lathe([(6.2, 0), (10, 0), (10, 1.6), (6.2, 1.6), (6.2, 0)], o + A(0, -3, 0), (0, -1, 0), 24, 'copper'))
    n = A(-1, 0, 0); put_eng('trans_refill', bolt(rf + n * 2, n, 24, 10, True, 14, 20), text('WS', 8, .8, 'label_w', R=frame(n) , at=rf + n * 15.6)); put_eng('trans_refill_gasket', ring(rf + n * 1.4, 12.4, 1.5, n, 28, 8, 'rubber'))
    # shift linkage, cooler pipes, wiring
    put_eng('trans_shift_lever', cyl((130, -36, ZT0 - 250), (160, -36, ZT0 - 250), 8, 1, 14, 'steel'), rbox((158, -14, ZT0 - 250), (6, 62, 22), 2, 1, 'steel'), tube(spline([(160, 12, ZT0 - 250), (170, 30, ZT0 - 200), (176, 70, ZT0 - 60), (170, 150, ZT0 + 80)], 8), 6, 10, 'rubber'))
    a = [(-132, -70, ZT0 - 90), (-156, -76, ZT0 - 60), (-190, -84, ZB + 40), (-196, -96, ZB + 300), (-170, -110, -140), (-150, -96, -40)]; put_eng('trans_cooler_pipes', tube(bend(a, 40), 6, 10, 'steel'), tube(bend([A(p) + A(0, -20, 0) for p in a], 40), 6, 10, 'steel'), *[rbox(A(p) + A(-2, -10, 0), (12, 34, 14), 3, 1, 'black_plastic') for p in a[2:4]])
    # rear mount
    put_eng('trans_mount', rbox((0, -124, ZT1 - 48), (128, 12, 82), 3, 1, 'iron_dark'), rbox((0, -146, ZT1 - 48), (92, 36, 64), 12, 2, 'rubber'), *[bolt((x, -130, ZT1 - 48 + z), (0, -1, 0), 14) for x in (-52, 52) for z in (-28, 28)]); P.put('trans_mount', rbox((0, 459, -905), (150, 14, 84), 3, 1, 'iron_dark'), *[bolt((x, 392, -905 + z), (0, -1, 0), 14) for x in (-52, 52) for z in (-26, 26)])


FO = A(171, -144, 0)   # the front output next to the main shaft
def solid_transfer():                                # the case from the outside, and where its bolts and plugs sit
    z0, z1 = ZX0, ZX1; o = (0, 0); q_ = (FO[0], FO[1])
    fr = sdf.U(16, sdf.slab(o, q_, 112, 82, z0 - 124, z0 - 34, 14), sdf.cyl((0, 0, z0 - 40), (0, 0, z0), 120, 8), sdf.cyl((FO[0], FO[1], z0 - 60), (FO[0], FO[1], z0 - 10), 50, 6), sdf.slab(o, q_, 60, 56, z0 - 60, z0 - 16, 14))
    rear = sdf.U(12, sdf.slab(o, q_, 108, 82, z0 - 166, z0 - 122, 12), sdf.cone((0, 0, z0 - 150), (0, 0, z1 + 12), 92, 58), sdf.cyl((FO[0], FO[1], z0 - 150), (FO[0], FO[1], z0 - 186), 44, 6)); flange = sdf.slab(o, q_, 121, 95, z0 - 128, z0 - 118, 1.5)
    ff, dd = A(14, -104, z0 - 178), A(FO[0], FO[1] - 62, z0 - 178); u = unit(A(FO[0], FO[1], 0)); w = A(-u[1], u[0], 0); L = 224; bp = [A(math.cos(t), math.sin(t), 0) * 119 for t in np.radians(np.arange(60, 230, 28))] + [FO + A(math.cos(t), math.sin(t), 0) * 93 for t in np.radians(np.arange(-110, 50, 32))] + [A(0, 0, 0) + w * 112 + u * L * k for k in (.32, .68)] + [w * -112 + u * L * k for k in (.32, .68)]
    ribs = [sdf.box(A(math.cos(t), math.sin(t), 0) * 88 + A(0, 0, z0 - 166), (52, 7, 30), 2, rot((0, 0, 1), math.degrees(t))) for t in np.radians(np.arange(-20, 220, 24))] + [sdf.box(FO + A(math.cos(t), math.sin(t), 0) * 66 + A(0, 0, z0 - 168), (40, 6, 26), 2, rot((0, 0, 1), math.degrees(t))) for t in np.radians(np.arange(-160, 60, 24))]
    return ff, dd, bp, sdf.U(6, sdf.U(5, fr, rear, flange), *ribs, *[sdf.cyl(b + A(0, 0, z0 - 134), b + A(0, 0, z0 - 104), 13, 2) for b in bp], sdf.cyl(ff + A(0, 0, 40), ff, 23, 3), sdf.cyl(dd + A(0, 0, 40), dd, 23, 3), sdf.box((-20, 96, z0 - 60), (120, 50, 90), 10))
def transfer():
    z0, z1 = ZX0, ZX1; ff, dd, bp, s = solid_transfer()
    put_eng('transfer_case', sdf.skin(s, 4.6, 30000, 'cast_alu', 44), *[bolt(b + A(0, 0, z0 - 134), (0, 0, -1), 14) for b in bp], lathe([(0, 0), (22, 0), (22, 8), (12, 10), (12, 20), (0, 20)], (-40, 120, z0 - 60), (0, 1, 0), 24, 'steel'))
    n = A(0, 0, -1); put_eng('transfer_fill', bolt(ff + n * 1.8, n, 24, 10, True, 14, 18)); put_eng('transfer_fill_gasket', lathe([(9.4, 0), (15.5, 0), (15.5, 1.8), (9.4, 1.8), (9.4, 0)], ff, n, 28, 'alu')); put_eng('transfer_drain', bolt(dd + n * 1.8, n, 24, 10, True, 14, 18)); put_eng('transfer_drain_gasket', lathe([(9.4, 0), (15.5, 0), (15.5, 1.8), (9.4, 1.8), (9.4, 0)], dd, n, 28, 'alu'))
    # motor that changes the range
    a = sdf.U(8, sdf.cyl((70, -20, z0 - 214), (150, -76, z0 - 214), 31, 6), sdf.box((86, -62, z0 - 200), (96, 80, 44), 10, rot((0, 0, 1), -35))); put_eng('transfer_actuator', sdf.skin(a, 3.6, 5000, 'cast_alu2', 42), rbox((166, -92, z0 - 214), (28, 34, 30), 5, 2, 'black_plastic', rot((0, 0, 1), -35)), *[bolt((x, y, z0 - 224), (0, 0, -1), 12) for x, y in ((56, -44), (112, -92))])
    # flanges and seals
    put_eng('transfer_flange_front', lathe([(0, 0), (36, 0), (36, 16), (52, 22), (52, 32), (0, 32)], (FO[0], FO[1], z0 - 12), (0, 0, 1), 36, 'steel_dark')); put_eng('transfer_flange_rear', lathe([(58, 0), (58, 6), (40, 8), (40, 24), (56, 28), (56, 40), (0, 40)], (0, 0, z1 + 12), n, 36, 'steel_dark'))
    # lower protector: a strap under the case
    pr = [A(-96, -84, z0 - 104), A(-60, -196, z0 - 110), A(60, -240, z0 - 116), A(210, -252, z0 - 116), A(268, -160, z0 - 110)]; q = resample(bend(pr, 30), 24); put_eng('transfer_protector', sweep(q, rrect(4.5, 56, 1.4, 1), 'skid', up=(0, 0, 1), fixed=True, crease=30), sweep(resample(bend([A(p) + A(0, 0, -86) for p in (pr[1], pr[2], pr[3])], 20), 24), rrect(4.5, 34, 1.4, 1), 'skid', up=(0, 0, 1), fixed=True, crease=30), bar(A(60, -240, z0 - 116), A(60, -240, z0 - 202), 40, 4.5, 1.2, 'skid'), bar(A(180, -250, z0 - 116), A(180, -250, z0 - 202), 40, 4.5, 1.2, 'skid'))
    put_eng('transfer_protector_bolts', *[bolt(p, d, 12, washer=20) for p, d in ((pr[0] + A(-3, 0, 0), (-1, -.2, 0)), (pr[4] + A(3, 0, 0), (1, .2, 0)), (A(-52, -200, z0 - 196), (-.5, -1, 0)), (A(214, -252, z0 - 196), (.4, -1, 0)))])
    put_eng('transfer_breather', tube(spline([(-20, 124, z0 - 40), (-30, 170, z0 - 10), (-40, 180, z0 + 120), (-60, 176, z0 + 300)], 8), 5, 8, 'rubber'))


# ------------------------------------------------------------- rear driveshaft in two pieces
CB = A(0, 520, -2236)
def rear_driveshaft():
    a = E(0, 0, ZX1 - 62); fa = E(0, 0, ZX1 - 28); u = unit(CB - a); L = np.linalg.norm(CB - a); q = lambda t: a + u * t; P.put('rear_driveshaft', *ujoint(a, u, (0, 1, 0), 1.05), flange_plate(fa - A(0, 0, 9), (0, 0, 1), 84, 10, nuts=0), cyl(q(46), q(70), 36, 2, 30, 'iron_dark'), cyl(q(62), q(L - 90), 38, 0, 30, 'iron_dark'), cone(q(L - 92), q(L - 50), 38, 20, 30, 'iron_dark'), cyl(q(L - 54), q(L + 70), 19, 1, 24, 'steel'), lathe([(38.1, 0), (38.7, 0), (38.7, 14), (38.1, 14)], q(L * .4), u, 30, 'label_y'))
    # center bearing in its rubber ring, on a cross tube
    P.put('center_bearing', lathe([(20, -14), (34, -14), (34, 14), (20, 14), (20, -14)], CB, u, 32, 'steel'), lathe([(34, -8), (50, -4), (64, -10), (64, 10), (50, 6), (34, 8), (34, -8)], CB, u, 32, 'rubber'), lathe([(64, -15), (68, -15), (68, 15), (64, 15), (64, -15)], CB, u, 36, 'iron_dark'), rbox(CB + A(0, 72, 0), (196, 7, 46), 2, 1, 'iron_dark'), *[rbox(CB + A(s * 56, 56, 0), (8, 34, 40), 2, 1, 'iron_dark') for s in (1, -1)], *[bolt(CB + A(s * 82, 68, 0), (0, -1, 0), 14, washer=26) for s in (1, -1)]); w, rw, _ = rail_at(-2236); P.put('frame', rbox((0, CB[1] + 100, -2236), (2 * w[0] - rw, 46, 74), 10, 2, 'frame'), *[bar((s * (w[0] - 20), CB[1] + 96, -2236), (s * (w[0] - 6), w[1] + 30, -2236), 60, 44, 6, 'frame') for s in (1, -1)])
    b = CB + u * 110; e = RD + A(0, 4, 352); u2 = unit(e - b); L2 = np.linalg.norm(e - b); r = lambda t: b + u2 * t; P.put('rear_driveshaft_rear', *ujoint(b, u2, (0, 1, 0), 1.05), cyl(r(46), r(150), 29, 2, 28, 'iron_dark'), bellows([r(146), r(236)], 30, 31, 7, 26, 6, 'boot', 6, 6, 6), clamp(r(150), u2, 32, 7, 1.2, 'zinc', False), clamp(r(232), u2, 33, 7, 1.2, 'zinc', False), cone(r(230), r(262), 26, 38, 30, 'iron_dark'), cyl(r(260), r(L2 - 62), 38, 0, 30, 'iron_dark'), cyl(r(L2 - 70), r(L2 - 46), 36, 2, 30, 'iron_dark'), *ujoint(e, -u2, (0, 1, 0), 1.05), flange_plate(e - A(0, 0, 42), (0, 0, -1), 86, 10, nuts=0), lathe([(38.1, 0), (38.7, 0), (38.7, 14), (38.1, 14)], r(L2 * .5), u2, 30, 'label_y'))
    P.put('rear_driveshaft_nuts', *[nut(fa + A(0, 0, 0) + rot((0, 0, 1), 90 * k) @ A(44, 0, 0), (0, 0, 1), 14, 11, 9, 5) for k in range(4)], *[nut(e - A(0, 0, 53) + rot((0, 0, 1), 90 * k) @ A(45, 0, 0), (0, 0, -1), 14, 11, 9, 5) for k in range(4)])


# ------------------------------------------------------------- rear axle with the locking differential
RF, RFN = RD + A(-92, 26, -132), unit(A(-.16, 0, -1)); RDR, RDN = RD + A(-86, -142, -28), unit(A(-.16, -1, -.12))
def solid_rear_axle():
    x, y, z = RD; ban = sdf.U(30, sdf.cyl((x, y, z + 58), (x, y, z - 60), 168, 34), sdf.ball((x + 14, y, z - 44), 138, (1, 1, .82))); arm = [sdf.U(40, sdf.cone((s * 90, y, z), (s * 330, y, z), 96, 42), sdf.cyl((s * 320, y, z), (s * 690, y, z), 41, 2)) for s in (1, -1)]
    a = sdf.U(34, ban, *arm); return sdf.U(8, a, sdf.torus((x, y, z - 34), 163, 6, (0, 0, 1)), sdf.cyl(RF - RFN * 30, RF, 25, 3), sdf.cyl(RDR - RDN * 30, RDR, 25, 3))
LOCK = [(RD + A(-66, 70, 104), RD + A(-92, 108, 112)), (RD + A(-28, 88, 104), RD + A(-38, 128, 112))]          # bosses for the locker's switch and for the plug of its coil
def solid_rear_carrier():
    x, y, z = RD
    c = sdf.U(20, sdf.cyl((x, y, z + 58), (x, y, z + 78), 158, 4), sdf.cone((x, y, z + 70), (x, y + 2, z + 190), 122, 62), sdf.cone((x, y + 2, z + 170), (x, y + 4, z + 272), 66, 48)); ribs = [sdf.box((x, y, z + 150), (8, 230, 150), 3, rot((0, 0, 1), t)) for t in (0, 45, 90, 135)]
    return sdf.U(9, c, *[sdf.I(0, r, sdf.cone((x, y, z + 60), (x, y, z + 262), 150, 66)) for r in ribs], *[sdf.cyl(p, q, r, 2) for (p, q), r in zip(LOCK, (16, 18))])
def rear_axle():
    x, y, z = RD; P.put('rear_axle', sdf.skin(solid_rear_axle(), 5, 20000, 'iron_dark', 44)); weld_ = [bar((s * 300, y, z - 43), (s * 640, y, z - 43), 5, 6, 2, 'iron_dark') for s in (1, -1)]; P.put('rear_axle', *weld_)
    # third member: the carrier with the pinion, the locker's motor on its driver's side
    bp = [A(x + 146 * math.cos(t), y + 146 * math.sin(t), z + 78) for t in np.radians(np.arange(18, 378, 36))]; P.put('rear_diff_carrier', sdf.skin(solid_rear_carrier(), 4.4, 15000, 'cast_iron', 44), *[nut(b, (0, 0, 1), 14, 10, 9, 6) for b in bp]); P.put('rear_diff_flange', lathe([(0, 0), (38, 0), (38, 14), (56, 20), (56, 32), (0, 32)], (x, y + 4, z + 268), (0, 0, 1), 36, 'steel_dark'))
    # the locker sits inside the differential (axles_in.py). Outside there are only the switch for the light in the dash and the plug of its coil, both on one harness
    (a, b), (c, d) = LOCK; u, v = unit(b - a), unit(d - c); P.put('rear_locker_wiring', bolt(b, u, 22, 9, False, 8, 14, 'zinc'), cyl(b + u * 9, b + u * 26, 9, 1.5, 18, 'black_plastic'), rbox(b + u * 34, (20, 16, 18), 3, 1, 'connector', frame(u)), rbox(d + v * 9, (30, 24, 18), 4, 1, 'black_plastic', frame(v)), rbox(d + v * 24, (24, 18, 16), 3, 1, 'connector', frame(v)),
          tube(spline([d + v * 30, d + v * 52, (x + 10, y + 190, z + 150), (x + 60, y + 214, z + 190), (x + 80, y + 250, z + 250)], 8), 6, 10, 'rubber'), tube(spline([b + u * 42, b + u * 60, (x - 40, y + 196, z + 140), (x + 10, y + 194, z + 152)], 8), 4, 8, 'rubber'))
    P.put('rear_diff_fill', bolt(RF + RFN * 1.8, RFN, 24, 10, True, 14, 18)); P.put('rear_diff_fill_gasket', lathe([(9.4, 0), (15.5, 0), (15.5, 1.8), (9.4, 1.8), (9.4, 0)], RF, RFN, 28, 'alu')); P.put('rear_diff_drain', bolt(RDR + RDN * 1.8, RDN, 24, 10, True, 14, 18)); P.put('rear_diff_drain_gasket', lathe([(9.4, 0), (15.5, 0), (15.5, 1.8), (9.4, 1.8), (9.4, 0)], RDR, RDN, 28, 'alu'))
    P.put('rear_axle_breather', lathe([(0, 0), (8, 0), (8, 10), (12, 11), (12, 20), (6, 24), (0, 24)], (x + 210, y + 62, z), (0, 1, 0), 18, 'steel'), tube(spline([(x + 210, y + 84, z), (x + 220, y + 200, z + 20), (x + 330, y + 300, z + 60)], 8), 5, 8, 'rubber'))
    # brake pipes along the axle
    for s in (1, -1): P.put('rear_brake_pipes', tube(bend([(20, y + 170, z - 50), (s * 120, y + 140, z - 56), (s * 300, y + 56, z - 30), (s * 640, y + 56, z - 26), (s * 676, y + 40, z - 40)], 24), 3, 8, 'steel_dark'), rbox((s * 300, y + 52, z - 28), (18, 14, 20), 3, 1, 'steel_dark'))
    P.put('rear_brake_pipes', rbox((20, y + 172, z - 48), (30, 24, 22), 4, 1, 'steel_dark'), tube(spline([(20, y + 176, z - 40), (30, y + 260, z + 10), (10, y + 300, z + 120)], 8), 6, 10, 'rubber'))
    # drum brakes
    P.put('rear_backing_plate', lathe([(40, 0), (140, 0), (152, 8), (152, 14), (138, 8), (40, 8), (40, 0)], (TR - 132, WY, ZR), (1, 0, 0), 60, 'iron_dark')); P.put('rear_drum', lathe([(60, 86), (62, 78), (126, 74), (134, 66), (141, 62), (143, 20), (150, 18), (150, 6), (142, 6)], (TR - 132, WY, ZR), (1, 0, 0), 64, 'cast_iron', 30), lathe([(0, 96), (52, 96), (56, 90), (56, 76)], (TR - 132, WY, ZR), (1, 0, 0), 40, 'cast_iron'), *[cyl((TR - 54, WY + 69.85 * math.sin(math.radians(60 * i - 21)), ZR + 69.85 * math.cos(math.radians(60 * i - 21))), (TR - 8, WY + 69.85 * math.sin(math.radians(60 * i - 21)), ZR + 69.85 * math.cos(math.radians(60 * i - 21))), 6, 1, 12, 'steel') for i in range(6)]); P.twin('rear_backing_plate', 'rear_drum')


# ------------------------------------------------------------- leaf springs, shocks
SX = 566
def leaf_springs():
    f, r = A(SX, 474, ZR + 640), A(SX, 520, ZR - 610); mid = WY + 41 + 14
    def leaf(z0, z1, h, k, t=8):
        n = 22; zz = np.linspace(z0, z1, n); u = (zz - ZR) / 640; yy = mid + (u ** 2) * (np.where(zz > ZR, 474 - 22 - mid, 520 - 24 - mid)) + h; return sweep(np.stack([np.full(n, SX), yy, zz], 1), rrect(64, t, 1.2, 1), 'spring', up=(0, 1, 0), crease=30)
    P.put('leaf_spring', leaf(ZR + 636, ZR - 606, 30, 0), leaf(ZR + 560, ZR - 540, 21, 1), leaf(ZR + 420, ZR - 420, 12, 2), leaf(ZR + 300, ZR - 330, 1, 3, 13), *bush(f, (1, 0, 0), 31, 66, 'spring'), *bush(r, (1, 0, 0), 27, 66, 'spring'), rbox((SX, mid + 8, ZR + 300), (74, 50, 26), 3, 1, 'spring'), rbox((SX, mid + 8, ZR - 300), (74, 50, 26), 3, 1, 'spring'))
    P.put('leaf_spring_mounts', *[rbox((SX + s * 42, 500, ZR + 640), (6, 130, 120), 3, 1, 'frame') for s in (1, -1)], rbox((SX - 60, 548, ZR + 640), (100, 40, 130), 6, 1, 'frame'), bolt((SX + 45, 474, ZR + 640), (1, 0, 0), 22), nut((SX - 45, 474, ZR + 640), (-1, 0, 0), 22), *[rbox((SX + s * 40, 568, ZR - 622), (7, 128, 44), 3, 1, 'iron_dark', rot((1, 0, 0), 12)) for s in (1, -1)], bolt((SX + 44, 520, ZR - 610), (1, 0, 0), 22), bolt((SX + 44, 616, ZR - 634), (1, 0, 0), 22), cyl((SX - 44, 616, ZR - 634), (SX + 44, 616, ZR - 634), 24, 2, 22, 'frame'), rbox((SX - 74, 624, ZR - 634), (80, 50, 70), 8, 2, 'frame'))
    P.put('axle_u_bolts', *[tube(bend([(SX + s * 38, WY - 70, ZR + z), (SX + s * 38, mid + 58, ZR + z), (SX - s * 38 * 0, mid + 58, ZR + z)], 24), 6.5, 10, 'zinc') for s in (1, -1) for z in (-54, 54)], rbox((SX, WY - 58, ZR), (118, 10, 150), 3, 1, 'iron_dark'), rbox((SX, WY + 47, ZR), (72, 14, 120), 2, 1, 'iron_dark'), *[nut((SX + s * 38, WY - 63, ZR + z), (0, -1, 0), 19, 13, 12, 8) for s in (1, -1) for z in (-54, 54)])
    def shock(name, p, q): u = unit(q - p); L = np.linalg.norm(q - p); P.put(name, *bush(p, (1, 0, 0), 20, 40, 'steel_dark'), cyl(p + u * 18, p + u * (L * .56), 24, 3, 26, 'zinc_yellow'), cyl(p + u * (L * .5), q - u * 18, 29, 3, 26, 'black_plastic'), *bush(q, (1, 0, 0), 20, 40, 'steel_dark'), bolt(p + A(24, 0, 0), (1, 0, 0), 19), bolt(q + A(24, 0, 0), (1, 0, 0), 19))
    shock('rear_shock', A(470, WY - 66, ZR + 70), A(420, 640, ZR + 330)); P.twin('leaf_spring', 'leaf_spring_mounts', 'axle_u_bolts', 'rear_shock')


# ------------------------------------------------------------- exhaust, tank, spare carrier
def exhaust():
    a = bend([(-236, 560, -20), (-250, 470, -160), (-240, 420, -420), (-226, 408, -900), (-232, 416, -1500), (-262, 430, -2100), (-292, 470, ZR + 700)], 120); b = bend([(236, 560, -40), (250, 470, -190), (180, 392, -330), (-60, 384, -400), (-190, 404, -520), (-224, 408, -640)], 90); P.put('exhaust_front', tube(resample(a, 60), 27, 20, 'exhaust'), tube(resample(b, 40), 24, 18, 'exhaust'))
    def cat(z0, z1, x, y): return lathe([(26, 0), (62, 46), (64, 60), (64, 210), (62, 224), (26, 270)], (x, y, z0), (0, 0, -1), 32, 'exhaust')
    P.put('exhaust_front', cat(-620, 0, -227, 409), *[lathe([(27, 0), (46, 0), (46, 10), (27, 10)], (x, y, z), (0, 0, 1), 26, 'exhaust') for x, y, z in ((-226, 409, -960), (-229, 412, -1240))], *[bolt((x + s * 38, y, z + 10), (0, 0, 1), 14) for x, y, z in ((-226, 409, -960),) for s in (1, -1)])
    mx = -300; body = sweep(np.array([(mx, 556, ZR + 560), (mx, 556, ZR + 20)]), circle(132, 36, 88), 'exhaust', crease=40); ends = [sweep(np.array([(mx, 556, z0), (mx, 556, z1)]), circle(126, 36, 82), 'exhaust', crease=40) for z0, z1 in ((ZR + 572, ZR + 560), (ZR + 20, ZR + 8))]; P.put('muffler', body, *ends, lathe([(27, 0), (30, 6), (30, 60), (27, 66)], (mx + 6, 530, ZR + 566), (0, 0, 1), 24, 'exhaust'), *[rbox((mx + s * 104, 650, ZR + 300), (10, 60, 60), 3, 1, 'rubber') for s in (1, -1)])
    t = bend([(mx - 20, 560, ZR + 24), (mx - 30, 570, ZR - 60), (mx - 60, 560, ZR - 300), (mx - 190, 500, ZR - 480), (-640, 486, ZR - 600), (-800, 470, ZR - 690)], 90); P.put('tailpipe', tube(resample(t, 40), 24, 18, 'exhaust'), rbox((-420, 580, ZR - 420), (12, 90, 40), 4, 1, 'rubber'))
    P.put('heat_shield', *panel(Polygon(rrect(190, 900, 30, 4)).buffer(0), lambda q: np.column_stack([q[:, 0] - 232, 486 - 34 * (q[:, 0] / 95) ** 2, q[:, 1] - 1700]), 60, 0, 0, 'heat_shield', turn=-1), *panel(Polygon(rrect(190, 900, 30, 4)).buffer(0), lambda q: np.column_stack([q[:, 0] - 232, 485 - 34 * (q[:, 0] / 95) ** 2, q[:, 1] - 1700]), 60, 0, 0, 'heat_shield', turn=1))


def tank():
    z0, z1 = -3230, -2060; s = sdf.U(20, sdf.box((286, 470, (z0 + z1) / 2), (400, 214, z1 - z0), 38), sdf.box((330, 560, z0 + 330), (300, 60, 560), 24)); s = sdf.D(16, s, sdf.cyl((286 - 210, 380, -2700), (286 + 210, 358, -2700), 26, 6), sdf.cyl((286 - 210, 380, -2360), (286 + 210, 358, -2360), 26, 6)); P.put('fuel_tank', sdf.skin(s, 10, 6000, 'black_plastic', 44)); P.put('fuel_tank', *[tube(bend([(70, 640, z), (76, 356, z), (496, 356, z), (506, 640, z)], 40), 12, 8, 'iron_dark', scale=None) for z in (-2530, -2960)])
    P.put('fuel_filler_pipe', tube(spline([(470, 540, -2990), (560, 640, -3060), (680, 820, -3150), (840, 1080, -3196), (880, 1126, -3198)], 8), 26, 16, 'black_plastic'), tube(spline([(450, 560, -2960), (540, 680, -3030), (660, 850, -3110), (820, 1070, -3170)], 8), 9, 10, 'rubber'))
    # winch that holds the spare
    from wheels import SP
    P.put('spare_carrier', rbox((0, SP[1] + 104, SP[2]), (150, 60, 90), 10, 2, 'iron_dark'), tube([(0, SP[1] + 80, SP[2]), (0, SP[1] - 6, SP[2])], 3.6, 8, 'steel'), plate(Polygon(rrect(150, 44, 12, 4)).buffer(0), -4, 4, 1.4, 'steel_dark', R=np.array([[1., 0, 0], [0, 0, 1], [0, -1, 0]]).T if False else np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]]), at=(0, SP[1] - 42, SP[2])), cyl((0, SP[1] - 6, SP[2]), (0, SP[1] - 46, SP[2]), 11, 2, 18, 'steel'), tube(bend([(0, SP[1] + 104, SP[2] - 44), (0, SP[1] + 100, SP[2] - 150), (0, SP[1] + 40, ZR - 1130)], 40), 11, 12, 'steel_dark'), rbox((0, SP[1] + 142, SP[2]), (2 * 386, 26, 70), 5, 1, 'frame'))
    # rear stabilizing cross pipes, brake pipes on the frame
    s, w, h = rail_line(); k = (s[:, 2] < 300); q = s[k]; P.put('frame_pipes', *[tube(resample(np.stack([q[:, 0] - w[k] / 2 - 7, q[:, 1] + 16 - 12 * j, q[:, 2]], 1), 90), 3.2, 6, 'steel_dark') for j in range(3)], *[rbox(rail_at(zz)[0] + A(-rail_at(zz)[1] / 2 - 7, 4, 0), (12, 44, 16), 3, 1, 'black_plastic') for zz in (-500, -900, -1300, -1700, -2500, -3000)])


frame_parts(); crossmembers(); suspension(); brakes(); steering(); front_axle(); front_driveshaft(); skids(); transmission(); transfer(); rear_driveshaft(); rear_axle(); leaf_springs(); exhaust(); tank()
if __name__ == '__main__':
    import sys
    from pv import Shot, sheet
    print(P.tris(), 'tris'); S = Shot(P)
    V = {'c5': [((420, 150, -1950), (100, 440, -1180), True), ((-900, 250, -1100), (-110, 560, -860)), ((760, 520, -620), (190, 420, -90)), ((640, 40, -420), (180, 330, -70), True), ((150, -260, -1000), (40, 420, -700), True), ((420, 700, -700), (170, 420, -1000))], 'c3': [((1300, 100, -2100), (60, 480, -1000)), ((300, -700, -2300), (60, 480, -1050), True), ((-900, 200, -4500), (-40, 400, -3582)), ((-600, 60, -4500), (-60, 360, -3582), True)], 'c4': [((3000, -900, -1200), (0, 450, -2000), True), ((-2200, -1200, -4700), (0, 450, -2900), True), ((900, 560, -2700), (560, 480, -3582)), ((-1300, 200, -900), (-60, 480, -900))], 'c2': [((900, 150, -500), (180, 400, -40)), ((700, 700, -900), (120, 420, -200)), ((200, -900, 1100), (0, 350, 180), True), ((900, 260, 300), (190, 390, -30))], 'c1': [((1900, 900, 1500), (500, 480, 60)), ((900, 1500, 900), (420, 420, 60)), ((700, -300, 900), (300, 400, 50), True), ((1500, 420, -900), (640, 400, -40))]}
    for k in sys.argv[1:] or V: sheet([S.pic(v[0], v[1], size=(900, 640), ao=8, under=len(v) > 2) for v in V[k]], f'/tmp/{k}.jpg')
