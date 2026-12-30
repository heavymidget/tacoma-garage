"""The brakes of the left side, in mm from the middle of the wheel: x outwards, y up, z forward.
chassis.py and shoes.py put them on the truck, brake_in.py opens them.
The rear one follows the drawing of the assembled brake in Toyota's manual, measured against the 254 mm of the drum. Its depths, and the shape of the front caliper, are estimated."""
from geo import *
import sdf

def turned(prof, n=72, mat='rotor', crease=30):
    """closed outline (r, x), either way round, turned round the axle"""
    p = prof[::-1] if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(prof, prof[1:] + prof[:1])) < 0 else prof; return lathe(p + [p[0]], (0, 0, 0), (1, 0, 0), n, mat, crease)
def holes(p, *rings):
    """outline (z, y) without holes. rings: (how many, radius of the circle that they sit on, radius of the hole, angle of the first)"""
    for n, R, r, a in rings: p = p.difference(shapely.ops.unary_union([Point(R * math.cos(t), R * math.sin(t)).buffer(r, 8) for t in np.radians(a + np.arange(n) * 360 / n)]))
    return p
def disc_(r, r0=0, q=32): d = Point(0, 0).buffer(r, q); return d.difference(Point(0, 0).buffer(r0, q)) if r0 else d
def coil(a, b, s0, s1, R, r, turns, mat='spring', way=1, start=0, n=8, per=16):
    """a spring of one wire: straight from a to where the coil starts (s0 of the way to b), the coil, and straight on to b"""
    a, b = A(a), A(b); F = frame(b - a); L = np.linalg.norm(b - a); t = np.linspace(0, 1, int(turns * per) + 1); w = way * (t * turns * 2 * pi) + start; h = (s0 + (s1 - s0) * t) * L; ring_ = a + np.outer(np.cos(w) * R, F[:, 0]) + np.outer(np.sin(w) * R, F[:, 1]) + np.outer(h, F[:, 2]); return tube(np.concatenate([[a], [a + (b - a) * (s0 - .5 * R / L)], ring_, [a + (b - a) * (s1 + .5 * R / L)], [b]]) if s0 > .02 else ring_, r, n, mat)
def hook(at, d, r=3, w=1, mat='spring'):
    """the bent end of a spring in a hole of the shoe: at the hole, d points along the wire"""
    at, d = A(at), unit(A(d)); return tube(bend([at - d * 5 + A(4, 0, 0), at + A(4, 0, 0), at + A(-4.5, 0, 0)], r), w, 7, mat)


# ================================================================ front: a disc between four pistons
R1, HT = 159.5, 14.                        # disc: radius and half of its 28 mm
LIN, BACK, SHIM = 11.5, 5.8, 1.            # pad: lining, steel back, shims
PT, PR, PB = 29, 128, 21.5                 # pistons: up and down from the middle, distance from the hub, radius
FACE, DEEP = 35.5, 65                      # caliper: the side towards the pads, and the bottom of the bores
PIN = (49, 158.5)                          # pins: up and down from the middle, distance from the hub
STUD = 14                                  # angle of the first stud
def c(t, r, x=0): return A(x, t, -r)       # at the caliper behind the axle: t up, r away from the hub
def bk(p): return [(-r, t) for t, r in p]  # an outline drawn as (t, r), as the one that `side` takes


def solid_caliper():
    out = [(-90, 148), (-83, 167), (-64, 177), (-46, 170), (-18, 164), (0, 167), (18, 164), (46, 170), (64, 177), (83, 167), (90, 148), (84, 122), (62, 101), (42, 96), (16, 101), (0, 106), (-16, 101), (-42, 96), (-62, 101), (-84, 122)]
    b = [sdf.prism(bk(out), *x, sdf.SIDE, r=7) for x in ((35, 57), (-62, -35))] + [sdf.cyl(c(t, PR, s * 40), c(t, PR, s * e), 28.5, 7) for s, e in ((1, 69), (-1, 74)) for t in (PT, -PT)]
    b = sdf.U(9, *b, *[sdf.prism(bk([(s * q, r) for q, r in ((63, 150), (62, 179), (78, 173), (93, 151), (90, 132), (76, 134))]), -46, 44, sdf.SIDE, r=6) for s in (1, -1)])
    for s in (1, -1): b = sdf.U(12, b, sdf.U(8, sdf.cyl(c(s * 79, 79, -52), c(s * 79, 79, -36), 15, 2), sdf.caps(c(s * 70, 110, -46), c(s * 78, 82, -44), 15, 13)))          # ears for the two bolts to the knuckle
    b = sdf.U(6, b, sdf.cyl(c(84, 152, -50), c(98, 153, -53), 9, 2), sdf.cyl(c(6, 150, -56), c(6, 150, -72), 11, 2))          # for the bleeder and the brake pipe
    b = sdf.U(5, b, *[sdf.cyl(c(s * 80, 160, -58), c(s * 80, 160, -66), 10.5, 2) for s in (1, -1)], *[sdf.cyl(c(s * 70, 169, -58), c(s * 70, 169, -66), 9, 2) for s in ()])
    return sdf.D(3, b, sdf.D(0, sdf.cyl((-16.8, 0, 0), (16.8, 0, 0), 165, 1), sdf.cyl((-40, 0, 0), (40, 0, 0), 40, 1)), sdf.box(c(0, 146, 0), (68, 125.6, 104), 1.5), *[sdf.cyl(c(s * 79, 79, -56), c(s * 79, 79, -30), 6.6, 0) for s in (1, -1)], sdf.cyl((-90, 0, 0), (90, 0, 0), 92, 6))


def pad_outlines():
    b = Polygon([(-48, 97), (48, 97), (59, 106), (61.5, 134), (56.5, 149), (56.5, 166), (42, 166.5), (39.5, 155.5), (20, 158.7), (0, 159.8), (-20, 158.7), (-39.5, 155.5), (-42, 166.5), (-56.5, 166), (-56.5, 149), (-61.5, 134), (-59, 106)]).buffer(-1.5, 3).buffer(1.5, 3); hole = lambda p: p.difference(shapely.ops.unary_union([Point(s * PIN[0], PIN[1]).buffer(3.7, 6) for s in (1, -1)]))
    l = Polygon([(-44, 103), (44, 103), (55, 111), (57, 133), (50, 147), (30, 154.5), (0, 157.5), (-30, 154.5), (-50, 147), (-57, 133), (-55, 111)]).buffer(-2, 3).buffer(2, 3).difference(Polygon([(-1.5, 90), (1.5, 90), (1.5, 170), (-1.5, 170)]))
    shim = Polygon([(-44, 100), (44, 100), (55, 108), (57.5, 133), (52, 148), (38, 153), (0, 157), (-38, 153), (-52, 148), (-57.5, 133), (-55, 108)]).buffer(-1.5, 3).buffer(1.5, 3); slots = shapely.ops.unary_union([Polygon([(t - 2, r - 9), (t + 2, r - 9), (t + 2, r + 9), (t - 2, r + 9)]).buffer(1, 3) for t in (-32, -20, -8, 8, 20, 32) for r in (118, 142)])
    flip = lambda p: shapely.affinity.affine_transform(p, [0, -1, 1, 0, 0, 0]); return [flip(q) for q in (hole(b), l, shim, shim.difference(slots))]          # (t, r) -> (z, y)


def front_pad(s, gone=0):
    """one pad, s = 1 the outer one: { lining, back, shims, wear }. gone: how much of its lining is worn off"""
    b, l, sh, sl = pad_outlines(); x = lambda a, e: (s * a, s * e); y0 = HT + LIN - gone; at = HT + .15 - gone
    m = dict(lining=[side(q, *x(HT + .15, HT + .15 + LIN), mat='friction', b=1.2) for q in l.geoms], back=[side(b, *x(HT + LIN + .1, HT + LIN + BACK), mat='steel_dark', b=.5)], shims=[side(sh, *x(HT + LIN + BACK + .05, HT + LIN + BACK + .55), mat='rubber', b=.1), side(sl, *x(HT + LIN + BACK + .6, HT + LIN + BACK + SHIM), mat='steel', b=.1), *[rbox(c(t, r, s * (HT + LIN + BACK / 2 + 1)), (BACK + 3, 1.1, 9), .4, 1, 'steel') for t, r in ((61.6, 124), (-61.6, 124))]])
    if s < 0: w = HT + LIN; m['wear'] = [sweep(bend([c(-60, 116, -(w + BACK + 1.6)), c(-64.5, 116, -(w + BACK + 1.6)), c(-64.5, 116, -(w - 2)), c(-59, 116, -(HT + 2.2))], 2), rrect(9, 1.3, .4, 1), 'zinc', up=(0, 0, 1), fixed=True), cyl(c(-55, 116, -(w + BACK + 2.6)), c(-55, 116, -(w + BACK - 1)), 3.2, .6, 12, 'zinc'), side(bk([(-61, 111.5), (-51, 111.5), (-51, 120.5), (-61, 120.5)]), -(w + BACK + 1), -(w + BACK + 2.2), mat='zinc', b=.2)]
    return m


def front_rotor():
    """28 mm thick, with vanes between its two faces that pump cooling air"""
    hat = holes(disc_(75.8, 54, 40), (6, 69.85, 7.2, STUD), (2, 66, 4, STUD + 30)); return [turned([(76, 7), (150, 7), (159.5, 6.6), (159.5, 14), (77.5, 14), (76.5, 15), (76.5, 47), (75, 49), (70.5, 49), (70.5, 8)]), turned([(98, -14), (159.5, -14), (159.5, -6.6), (150, -7), (99, -7)]), side(hat, 45.2, 52.4, mat='rotor', b=.6), *[rbox((0, 0, 0), (14.6, 46, 4.2), .5, 0, 'cast_iron').t(0, 131, 0).r((1, 0, 0), a).x(np.eye(3)) for a in range(0, 360, 10)]]


def front_brake(cal=None):
    """{ name: meshes }. cal: another caliper than the closed one"""
    o = {}; o['front_rotor'] = front_rotor(); o['front_caliper'] = [cal or sdf.skin(solid_caliper(), 3.2, 11000, 'cast_iron', 40)]
    o['front_caliper_join_bolts'] = [bolt(c(s * 80, 160, -66), (-1, 0, 0), 14, 8, True, 20) for s in (1, -1)]
    o['front_bleeder'] = [bolt(c(98, 153, -53), (-.12, 1, .06), 10, 7, False, 12, 7, 'zinc'), cyl(c(104, 153, -54), c(116, 153, -55.5), 3.2, .6, 12, 'zinc'), lathe([(0, -4), (5, -4), (5.4, 0), (5.4, 6), (4, 9), (0, 9.6)], c(114, 153, -55.2), (-.12, 1, .06), 14, 'rubber')]
    p = {s: front_pad(s) for s in (1, -1)}; o['front_pads'] = [m for s in p for k in ('back', 'lining', 'wear') for m in p[s].get(k, [])]; o['front_pad_shims'] = [m for s in p for m in p[s]['shims']]
    t, r = PIN; o['front_pad_pins'] = [m for s in (1, -1) for m in (cyl(c(s * t, r, -74), c(s * t, r, 61), 3, .8, 14, 'steel'), lathe([(0, 0), (5.6, 0), (6, 1), (6, 3), (4.6, 4.6), (0, 5)], c(s * t, r, 60.5), (1, 0, 0), 16, 'steel'))]
    # one wire holds both pins: its ends go through them, and the loop in the middle rests on the caliper
    o['front_pad_clip'] = [tube(bend([c(49, r - 7, -69.5), c(49, r + 7.5, -69.5), c(41, r + 9, -70), c(10, r + 7, -69), c(7, r + 12, -66), c(0, r + 13.5, -65), c(-7, r + 12, -66), c(-10, r + 7, -69), c(-41, r + 9, -70), c(-49, r + 7.5, -69.5), c(-49, r - 7, -69.5)], 3), 1.1, 8, 'zinc')]
    # the spring that keeps the pads from rattling: round the lower pin, with a leg on each pad and a loop in the middle
    y = -t; o['front_pad_spring'] = [tube(bend([c(y + 33, r - 3, s_ * 27) for s_ in (1,)] + [c(y + 33, r + 6, 24), c(y + 13, r + 7, 22.5), c(y + 5, r + 6.5, 24), c(y - 5.5, r + 2, 21), c(y - 5, r - 3, 17), c(y + 5, r + 5.5, 14), c(y + 28, r + 8, 3), c(y + 28, r + 8, -3), c(y + 5, r + 5.5, -14), c(y - 5, r - 3, -17), c(y - 5.5, r + 2, -21), c(y + 5, r + 6.5, -24), c(y + 13, r + 7, -22.5), c(y + 33, r + 6, -24), c(y + 33, r - 3, -27)], 2.6), 1.25, 8, 'zinc')]
    o['front_caliper_bolts'] = [bolt(c(s * 79, 79, -67), (-1, 0, 0), 17, shaft=30, d=12) for s in (1, -1)]
    return o


# ================================================================ rear: two shoes in a drum
Q = lambda x, y: ((549 - x) / 3.315, (549 - y) / 3.315)          # the drawing of the left brake, seen from outside -> (z, y)
def W(p, m=1): return [(m * z, y) for z, y in (Q(*q) for q in p)]          # m = -1: the same on the rear shoe
RB, WEB = 127., (31., 35.)                  # radius of the drum, and where the webs of the shoes are
WIDE = (8., 58.)                            # the shoes, from edge to edge
CY, CZ = 94.4, 61.                          # height of the wheel cylinder and of the strut
MID = 33.
P1, P2 = Q(733, 262), Q(808, 505)           # the two pins of the parking brake's levers
PA = Q(281, 437)                            # pin of the adjust lever
PL = Q(377, 830)                            # pin of the lower strut
STAR = 13.3                                 # where the star wheel is, forward of the axle
HOLD = (102.6, 11.8)                        # pins that hold the shoes to the backing plate
SHOE = [(462, 226), (462, 247), (415, 262), (400, 300), (378, 340), (362, 372), (346, 400), (320, 440), (292, 472), (247, 500), (228, 556), (230, 610), (247, 665), (277, 715), (321, 760), (362, 786), (412, 806), (438, 848), (441, 872), (470, 896), (476, 922), (452, 932), (424, 921)]
def ring_part(r0, r1, a0, a1, m=1, n=40): t = np.radians(np.linspace(a0, a1, n)); return Polygon([(m * r1 * math.cos(q), r1 * math.sin(q)) for q in t] + [(m * r0 * math.cos(q), r0 * math.sin(q)) for q in t[::-1]])


def shoe(m, worn=0):
    """m = 1 the front shoe, -1 the rear one: { shoe, lining }"""
    web = Polygon(W(SHOE, m) + [(m * 118.7 * math.cos(q), 118.7 * math.sin(q)) for q in np.radians(np.linspace(-69, 65.5, 60))]).buffer(0); web = web.buffer(-1.5, 3).buffer(3, 3).buffer(-1.5, 3).intersection(disc_(118.8, 0, 64))
    for z, y, r in ((*HOLD, 4.2), (*Q(262, 347), 2.6), (*Q(368, 260), 3.6), (*Q(222, 697), 2.4), (*Q(190, 565), 2.6), (*Q(295, 740), 2.4), (*Q(446, 912), 2.4)) if m > 0 else ((*HOLD, 4.2), (*Q(262, 347), 2.6), (*Q(222, 697), 2.4), (*Q(293, 775), 2.4), (*Q(446, 912), 2.4)): web = web.difference(Point(m * z, y).buffer(r, 6))
    o = dict(shoe=[side(web, *WEB, mat='steel_dark', b=.4), side(ring_part(118, 121.3, 66, -69.5, m, 64), *WIDE, mat='steel_dark', b=.4)], lining=[side(ring_part(121.3, 126.6 - worn, 48.5, -59, m, 56), WIDE[0] + .6, WIDE[1] - .6, mat='friction', b=.7)])
    if m > 0: o['shoe'] += [cyl((WEB[1] - 1, PA[1], PA[0]), (42, PA[1], PA[0]), 4, .6, 14, 'steel'), cyl((WEB[1] - 1, PL[1], PL[0]), (47.6, PL[1], PL[0]), 4, .8, 14, 'steel')]
    return o


def solid_wheel_cylinder():
    return sdf.U(5, sdf.cyl((MID, CY, -33), (MID, CY, 33), 16.5, 2), sdf.cyl((MID, CY, -35), (MID, CY, -26), 18, 1), sdf.cyl((MID, CY, 26), (MID, CY, 35), 18, 1), sdf.box((12, CY + 3, 0), (20, 30, 46), 4))


def rear_brake(cyl_=None):
    """{ name: meshes }: everything between the backing plate and the drum. cyl_: another wheel cylinder than the closed one"""
    o = {}; sp = 'steel'
    # the backing plate, with six raised spots on which the shoes slide, and the anchor that the shoes push against below
    pads = [m for sgn in (1, -1) for x, y in ((355, 215), (163, 572), (350, 885)) for m in [side(shapely.affinity.rotate(Polygon(rrect(9, 22, 2, 2)), math.degrees(math.atan2(Q(x, y)[1], Q(x, y)[0])), origin=(0, 0)), 1, WIDE[0] - .1, mat='iron_dark', b=1.4).t(0, Q(x, y)[1], Q(x, y)[0])]] if False else []
    for sgn in (1, -1):
        for x, y in ((355, 215), (163, 572), (350, 885)): z, h = Q(x, y); pads.append(side(shapely.affinity.translate(shapely.affinity.rotate(Polygon(rrect(12, 24, 2.5, 2)), math.degrees(math.atan2(h, sgn * z)), origin=(0, 0)), sgn * z, h), 1, WIDE[0] - .1, mat='iron_dark', b=1.6))
    base = holes(disc_(141, 53, 48), (4, 62.2, 5, 44.6)); o['rear_backing_plate'] = [side(base, 0, 2.2, mat='iron_dark', b=.3), turned([(140, 0), (147, -7.4), (154.5, -7.4), (154.5, -5), (148, -5), (141, 2.2)], 72, 'iron_dark'), turned([(112, 2), (118, 4.6), (134, 4.6), (139, 2)], 72, 'iron_dark'), *pads]
    o['rear_brake_anchor'] = [side(Polygon(W([(440, 800), (655, 800), (667, 868), (640, 882), (575, 888), (573, 940), (525, 940), (523, 888), (455, 882), (430, 868)])).buffer(-2, 3).buffer(2, 3), 36, 38.6, mat='steel_dark', b=.4), side(Polygon(W([(447, 806), (650, 806), (656, 862), (642, 882), (455, 882), (441, 862)])).buffer(-2, 3).buffer(2, 3), 2, 36, mat='steel_dark', b=.4), *[ball((38.2, *Q(px, 847)[::-1]), 9.4, 18, 'steel_dark', .45) if False else lathe([(0, 0), (9.6, 0), (9, 2.4), (6, 4.6), (0, 5.4)], (38.5, Q(px, 847)[1], Q(px, 847)[0]), (1, 0, 0), 22, 'steel_dark') for px in (498, 597)]]
    z, y = Q(152, 440); o['rear_hole_plugs'] = [lathe([(0, -3), (9.6, -3), (10, -1.6), (10, -.4), (8, 0), (8, 4), (8.8, 5), (7, 6.4), (0, 6.4)], (0, y, z), (1, 0, 0), 20, 'rubber'), side(Polygon(rrect(25, 14, 6.5, 4)).buffer(0), -3, 0, mat='rubber', b=.8).t(0, CZ + 1, STAR), side(Polygon(rrect(21, 10, 4.6, 4)).buffer(0), -.2, 5, mat='rubber', b=.8).t(0, CZ + 1, STAR)]
    # hub end of the axle: the case of the bearing, bolted through the backing plate, and the flange that carries drum and wheel
    o['rear_axle_retainer'] = [side(Polygon(rrect(112, 104, 16, 4)).difference(disc_(47, 0, 24)), 2.4, 11, mat='steel_dark', b=.8), turned([(47, 3), (51, 3), (51, 24), (49, 26), (43, 26), (43, 22), (47, 20)], 48, 'steel_dark'), *[nut((11, a * 43.7, b * 44.3), (1, 0, 0), 14, 9, 9, 5) for a in (1, -1) for b in (1, -1)]]
    fl = holes(disc_(85, 0, 40), (6, 69.85, 5, -21), (2, 58, 9, 9)); o['rear_axle_flange'] = [side(fl, 51, 63.6, mat='cast_iron', b=1.2), turned([(0, 20), (33, 20), (40, 36), (44, 51.5), (0, 51.5)], 40, 'cast_iron'), turned([(0, 63), (53.6, 63), (53.6, 70), (51, 73), (34, 73), (30, 66), (0, 66)], 48, 'cast_iron'), *[cyl((50, 69.85 * math.sin(t), 69.85 * math.cos(t)), (107, 69.85 * math.sin(t), 69.85 * math.cos(t)), 6, 1, 14, 'steel') for t in np.radians(60 * np.arange(6) - 21)]]
    o['rear_drum_gasket'] = [side(holes(disc_(84, 54.4, 40), (6, 69.85, 7.6, -21), (6, 69.85, 4.4, 9)), 63.7, 64.1, mat='gasket', b=.05)]
    o['rear_drum'] = [turned([(127, 2), (127, 61.5), (124, 64.2), (118, 64.2), (118, 71.2), (128, 71.2), (134, 67), (138.5, 58), (139.5, 24), (144, 14), (150, 10), (153, 8), (153, -2.4), (149, -3.6), (146, -1.2), (130, -1.2), (128, .6)], 80, 'cast_iron'), side(holes(disc_(119, 54, 48), (6, 69.85, 7.2, -21), (2, 69.85, 4, 9), (6, 92, 4.6, 9)), 64.2, 71.2, mat='cast_iron', b=.6)]
    # the shoes, and what holds them to the plate
    for m, w in ((1, 'front'), (-1, 'rear')):
        s = shoe(m); o[f'rear_shoe_{w}'] = s['shoe']; o[f'rear_lining_{w}'] = s['lining']; z, y = m * HOLD[0], HOLD[1]
        o[f'rear_hold_down_{w}'] = [spring((WEB[1], y, z), (47, y, z), 7.6, 1.2, 4, 8, 18, sp), lathe([(3.2, 0), (10, 0), (10.6, 1), (10.6, 3), (9.4, 3), (8.6, 1.6), (3.2, 1.6), (3.2, 0)], (46.6, y, z), (1, 0, 0), 22, 'zinc'), cyl((-1.5, y, z), (50, y, z), 2.3, .4, 12, 'zinc'), rbox((49.6, y, z), (2.4, 8.4, 2.6), .6, 1, 'zinc'), lathe([(0, -1), (6, -1), (6, .6), (0, .6)], (-1.5, y, z), (1, 0, 0), 16, 'zinc')]
    # wheel cylinder with its boots
    o['rear_wheel_cylinder'] = [cyl_ or sdf.skin(solid_wheel_cylinder(), 2.2, 3600, 'cast_iron', 40), *[bolt((0, CY + 4, b * 17), (-1, 0, 0), 10, 6, True, 10) for b in (1, -1)]]
    o['rear_cylinder_boots'] = [lathe([(18.2, 27), (20, 27), (20.4, 31), (20, 40), (17, 44.4), (6, 44.4), (6, 42), (15.4, 42), (17.8, 38), (18.2, 34), (18.2, 27)], (MID, CY, 0), (0, 0, m), 30, 'rubber') for m in (1, -1)]
    # the strut between the shoes. Its middle is a bolt with a star wheel, which makes it longer
    fork = lambda z0, z1, e, xs: [side(Polygon([(z0, CZ - 7), (z0, CZ + 7), (e, CZ + 9), (z1, CZ + 9), (z1, CZ + 3.4), (e + (6 if z1 > e else -6), CZ + 3), (e + (6 if z1 > e else -6), CZ - 3), (z1, CZ - 3.4), (z1, CZ - 9), (e, CZ - 9)]), x0, x0 + 3, mat='steel', b=.4) for x0 in xs]
    o['rear_strut_front'] = [tube([(MID, CZ, 18), (MID, CZ, 55)], 7.4, 20, 'steel'), rbox((MID, CZ, 54), (18, 14, 12), 3, 1, 'steel'), *fork(52, 77, 60, (26.4, 38.4))]
    star = Polygon([((10.4 if i % 2 else 7.9) * math.cos(t), (10.4 if i % 2 else 7.9) * math.sin(t)) for i, t in enumerate(np.linspace(0, 2 * pi, 32, endpoint=False))]); o['rear_adjuster'] = [front(star, STAR - 2.4, STAR + 2.4, mat='steel', b=.5).t(MID, CZ, 0), cyl((MID, CZ, STAR), (MID, CZ, 34), 4.6, .8, 16, 'steel'), cyl((MID, CZ, STAR), (MID, CZ, -24), 5, .8, 16, 'steel_dark'), *[ring((MID, CZ, q), 4.9, .55, (0, 0, 1), 16, 5, 'steel_dark') for q in np.arange(10, -4, -1.6)]]
    o['rear_strut_rear'] = [tube([(MID, CZ, 7), (MID, CZ, -50)], 7.4, 20, 'steel'), rbox((MID, CZ, -49), (18, 14, 12), 3, 1, 'steel'), *fork(-47, -72, -56, (22.8, 35.6))]
    # its thick spring pulls both shoes together
    F, B = Q(262, 347), Q(836, 347); n = 9; t = np.linspace(0, 1, n * 18 + 1); w_ = t * n * 2 * pi + pi / 2; R = 10.4; helix = np.stack([MID + R * np.cos(w_), CZ + R * np.sin(w_), -2 - 41 * t], 1)
    o['rear_return_spring'] = [tube(np.concatenate([bend([(30, F[1], F[0]), (38.4, F[1], F[0]), (38.4, CZ + 9, F[0] - 7), (36, CZ + R, F[0] - 13), (MID, CZ + R, 3)], 3), helix, bend([(MID, CZ + R, -45), (39, CZ - 4, -50), (37.2, CZ - 9, -56), (37.2, CZ - 10, -72), (37.2, B[1] - 2, B[0] + 3), (30, B[1], B[0])], 2)]), 1.5, 8, sp)]
    # the lever that turns the star wheel by itself, on its pin at the front shoe
    lev = Polygon(W([(300, 420), (306, 398), (316, 352), (318, 326), (346, 322), (346, 372), (338, 400), (334, 424), (344, 486), (354, 512), (346, 526), (330, 524), (318, 500), (300, 466), (262, 462), (236, 452), (206, 462), (204, 424), (240, 426), (262, 414)])).buffer(1.2, 3).buffer(-1.2, 3); arm = Polygon(W([(318, 312), (346, 312), (420, 330), (529, 326), (529, 344), (430, 354), (346, 348), (318, 346)])).buffer(1, 3).buffer(-1, 3)
    o['rear_adjust_lever'] = [side(lev.difference(Point(*PA).buffer(4.2, 6)), 35.5, 37.9, mat='zinc_yellow', b=.4), side(arm, 42, 44.4, mat='zinc_yellow', b=.4), rbox((40, CZ + 9.6, 65.4), (9, 2.4, 8), .8, 1, 'zinc_yellow'), rbox((41.4, CZ + 4.6, STAR - 2.6), (5.6, 2.6, 9.2), .6, 1, 'zinc_yellow'), lathe([(4.2, 0), (6.4, 0), (6.4, 1), (4.2, 1), (4.2, 0)], (38.6, PA[1], PA[0]), (1, 0, 0), 16, 'steel')]
    a, b = Q(338, 514), Q(222, 697); o['rear_adjust_spring'] = [coil((40.2, a[1], a[0]), (39.4, b[1], b[0]), .32, .72, 4.2, .9, 8, sp), hook((36.6, a[1], a[0]), (0, b[1] - a[1], b[0] - a[0]), 1.6, .9), hook((36.4, b[1], b[0]), (0, a[1] - b[1], a[0] - b[0]), 1.6, .9)]
    # parking brake: the cable pulls the lower end of the lever forward
    lv = Polygon(W([(716, 240), (752, 240), (764, 262), (758, 300), (742, 326), (736, 330), (736, 364), (748, 372), (778, 424), (804, 500), (824, 590), (818, 676), (806, 706), (850, 712), (850, 748), (786, 752), (778, 712), (794, 660), (798, 600), (780, 524), (752, 436), (722, 372), (712, 330), (704, 288), (706, 254)])).buffer(1, 3).buffer(-1, 3); o['rear_parking_lever'] = [side(lv, 26.6, 30.2, mat='zinc_yellow', b=.4), cyl((26, P1[1], P1[0]), (46.4, P1[1], P1[0]), 4.6, .6, 16, 'steel')]
    rc = Polygon(W([(712, 246), (735, 236), (764, 244), (800, 290), (832, 345), (848, 420), (852, 505), (846, 590), (836, 650), (812, 720), (806, 776), (804, 800), (748, 846), (727, 830), (747, 794), (737, 772), (742, 748), (770, 722), (777, 640), (773, 560), (762, 480), (735, 380), (712, 310), (706, 272)])).buffer(1, 3).buffer(-1, 3); o['rear_reaction_lever'] = [side(rc, 39.4, 42.4, mat='zinc', b=.4), sdf.skin(sdf.caps((41.8, *Q(770, 380)[::-1]), (41.8, *Q(806, 640)[::-1]), 4.6, 4.6), 1.8, 500, 'zinc', 40), cyl((WEB[0] - 1, P2[1], P2[0]), (46.4, P2[1], P2[0]), 4.2, .6, 16, 'steel')]
    cw = Polygon([(7 * math.cos(t), 7 * math.sin(t)) for t in np.radians(np.linspace(-150, 150, 30))] + [(4.4 * math.cos(t), 4.4 * math.sin(t)) for t in np.radians(np.linspace(150, -150, 30))]); o['rear_c_washers'] = [side(shapely.affinity.rotate(cw, 90, origin=(0, 0)), 42.7, 44.1, mat='zinc', b=.3).t(0, y, z) for z, y in (P1, P2)]
    lo = Polygon(W([(347, 830), (354, 802), (380, 764), (420, 742), (480, 736), (630, 738), (690, 750), (742, 760), (728, 778), (738, 800), (726, 826), (700, 806), (660, 788), (600, 776), (480, 776), (428, 786), (404, 812), (406, 836), (392, 856), (366, 858)])).buffer(1.5, 3).buffer(-1.5, 3); o['rear_strut_lower'] = [side(lo.difference(Point(*PL).buffer(4.3, 6)), 39.4, 42.2, mat='zinc', b=.4)]
    a, b = Q(377, 830), Q(805, 775); o['rear_thin_spring'] = [coil((44.8, a[1], a[0]), (44.8, b[1] + .4, b[0] + 2), .7, .92, 3.4, .9, 11, sp), tube(bend([(44.8, a[1] + 1, a[0] - 3), (45, a[1] + 5, a[0] + 2), (45, a[1] + 2, a[0] + 5.4), (45, a[1] - 5, a[0] + 3), (45, a[1] - 6, a[0] - 6)], 3), .9, 7, sp), hook((40.6, b[1], b[0]), (0, 0, -1), 1.6, .9)]
    a, b = Q(446, 912), Q(652, 912); o['rear_tension_spring'] = [coil((WEB[1] + 2.6, a[1], a[0] - 1), (WEB[1] + 2.6, b[1], b[0] + 1), .26, .74, 4.4, 1.2, 9, sp).t(-4, 0, 0), *[tube(bend([(MID + .6, q[1], q[0] - sg * 5), (WEB[1] + 3, q[1], q[0] - sg * 2), (WEB[1] + 3, q[1], q[0]), (WEB[0] - 2, q[1], q[0])], 1.4), 1.2, 7, sp) for q, sg in ((a, 1), (b, -1))]]
    # cable No. 3 with the spring round it that pushes the lever back
    way = spline([(-70, -20, 150), (-34, -34, 112), (-8, -42, 88), (8, -46, 70), (22, -52, 40), (27, -55.6, 0), (28, -56.6, -40), (28, -56.6, -66)], 10); k = way[way[:, 0] > 2]; q = resample(k, 1.2); fr = frames(q); s = np.linspace(0, 1, len(q)); w_ = s * 30 * 2 * pi; o['rear_parking_cable'] = [tube(way, 1.6, 8, 'steel'), tube(way[way[:, 0] < 1], 6.4, 12, 'rubber'), tube(q + fr[:, :, 0] * (np.cos(w_) * 3.5)[:, None] + fr[:, :, 1] * (np.sin(w_) * 3.5)[:, None], .8, 6, sp), cyl((28.4, -56.6, -66), (28.4, -56.6, -75), 4, .8, 14, 'steel'), rbox((2.6, -43, 82), (3, 26, 22), 2, 1, 'zinc'), bolt((4, -53, 78), (1, 0, 0), 10, 5)]
    return o


if __name__ == '__main__':
    for f in (front_brake, rear_brake): o = f(); print(f.__name__, sum(len(m.f) for q in o.values() for m in q), {k: sum(len(m.f) for m in q) for k, q in o.items()})
