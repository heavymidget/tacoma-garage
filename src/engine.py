"""The engine and what surrounds it under the hood. Engine space: x left, y above the crankshaft, z forward of the belt plane."""
from geo import *
from dims import *
import sdf

P = Parts()
def put(name, *ms): P.put(name, *[eng(q) for m in ms for q in (m if isinstance(m, (list, tuple)) else [m])])
BANK = lambda s: rot((0, 0, 1), -30 * s)            # turns `up` onto a bank: s=+1 driver's side
def B(s, u, v, z): return BANK(s) @ A(u, v, 0) + A(0, 0, z)     # across and along the bank's axis
ZF, ZR_ = -46, -600                                  # front of the timing cover, back of the block


# castings as solids, from the outside. engine_in.py hollows them out for the view inside
Z0 = -132                                            # back of the timing cover: block, heads and valve covers start behind it
def ends(s): z = bank(s)[-1] - 70; return (Z0 - 4 + z) / 2, Z0 - 4 - z        # middle and length of a bank
def solid_block():
    b = sdf.U(14, sdf.box((0, 40, -364), (330, 230, 456), 20), *[sdf.box(B(s, 0, DECK - 71, ends(s)[0]), (186, 142, ends(s)[1]), 12, BANK(s)) for s in (1, -1)])
    ribs = [sdf.box((s * 168, 24, z), (10, 150, 12), 3) for s in (1, -1) for z in range(-540, -150, 70)] + [sdf.box((s * 166, y, -364), (12, 9, 440), 3) for s in (1, -1) for y in (-40, 40, 96)]
    rear = sdf.I(3, sdf.cyl((0, 0, ZR_), (0, 0, ZR_ + 20), 204, 3), sdf.box((0, 80, ZR_ + 10), (420, 306, 24), 2))          # flange for the transmission
    return sdf.U(7, b, rear, *ribs, *[sdf.box((s * 182, 34, -300), (44, 84, 116), 8) for s in (1, -1)])
def outlets(rows):
    """the exhaust manifold is part of the head: the ports of a bank meet inside the casting and leave through one opening beside the middle cylinder. Their ways, and that opening: across the bank, along it, forward"""
    m = rows[1]; return [[(78, 267, z), (99, 268, z + (m - z) * .42), (118, 266, z + (m - z) * .86)] for z in rows], [(108, 266, m), (152, 264, m)]
def solid_head(s):
    z, L = ends(s); ways, (o0, o1) = outlets(bank(s)); at = lambda p: B(s, s * p[0], p[1], p[2]); return sdf.U(8, sdf.box(B(s, 0, DECK + 63, z), (206, 125, L), 8, BANK(s)), sdf.box(B(s, 0, DECK + 7, z), (210, 13, L + 2), 4, BANK(s)), sdf.box(B(s, 0, DECK + 120, z), (214, 12, L + 2), 4, BANK(s)), *[sdf.path([at(p) for p in w], [25, 27, 29]) for w in ways], sdf.cyl(at(o0), at((139, 264.6, o1[2])), 32, 1), sdf.box(at((145, 264.3, o1[2])), (13, 86, 86), 4, BANK(s)))
def solid_cover(s):
    z, L = ends(s); return sdf.U(12, sdf.box(B(s, 0, 373, z), (210, 56, L - 4), 15, BANK(s)), *[sdf.box(B(s, u, 395, z), (78, 36, L - 14), 16, BANK(s)) for u in (-CAM[0], CAM[0])])
EDGE = [B(s, u, v, 0) for s in (1, -1) for u, v in ((s * 120, 392), (s * 116, 300), (s * 112, 214))] + [A(s * 118, y, 0) for s in (1, -1) for y in (-48, 0, 54)]
RAIL = -70                                           # top of the oil pan
PAN_BOLTS = [(s * (152 if z < -140 else 117), z) for s in (1, -1) for z in range(-560, -70, 80)]
def outline_timing(z0, z1, d=0):                     # the timing cover without its bosses, d mm smaller all round
    return sdf.U(20, sdf.slab((0, -20), (0, 120), 118 - d, 150 - d, z0, z1, 7), *[q for s in (1, -1) for q in (sdf.slab((0, 60), B(s, 0, 310, 0)[:2], 140 - d, 100 - d, z0, z1, 7), sdf.slab(B(s, -CAM[0], CAM[1], 0)[:2], B(s, CAM[0], CAM[1], 0)[:2], 69 - d, 69 - d, z0, z1, 7), sdf.slab((0, 258), B(s, -s * CAM[0], CAM[1], 0)[:2], 44 - d, 69 - d, z0, z1, 7))])
def recess(d=0): x, y, r = PUL['pump']; return sdf.cyl((x, y, -170), (x, y, ZF - 1), 50 + d, 3)          # room for the steering pump beside the timing cover
def solid_timing():
    boss = [sdf.cyl((x, y, ZF - 8), (x, y, ZF + 16), 26, 4) for x, y, r in (PUL['idU'], PUL['idL'], PUL['id1'])] + [sdf.cyl((0, 143, ZF - 8), (0, 143, ZF + 12), 74, 6), sdf.cyl((0, 0, ZF - 10), (0, 0, ZF + 8), 52, 5)]
    pads = [sdf.cyl(B(s, u, CAM[1], ZF - 6), B(s, u, CAM[1], ZF + 14), 40, 6) for s in (1, -1) for u in (-CAM[0], CAM[0])]; rib = [sdf.box((0, 70, ZF - 2), (8, 300, 14), 3, rot((0, 0, 1), a)) for a in (-52, -28, 28, 52)] + [sdf.slab((80, 0), PUL['id1'][:2], 40, 27, ZF - 26, ZF - 2, 5)]
    return sdf.D(3, sdf.U(8, outline_timing(Z0, ZF), *boss, *pads, *rib, *[sdf.cyl(A(e[0], e[1], ZF - 34), A(e[0], e[1], ZF + 2), 13, 3) for e in EDGE]), sdf.box((0, RAIL - 50, -90), (400, 100, 160), 0), recess())
FILTER = (62, 26)          # middle of the oil filter: x, z
def solid_filter(): fx, fz = FILTER; return sdf.U(12, sdf.cyl((fx, -166, fz), (fx, -96, fz), 52, 8), sdf.box((fx, -112, -20), (104, 60, 80), 12), sdf.cyl((fx + 46, -128, fz + 6), (fx + 70, -128, fz + 6), 16, 3), sdf.cyl((fx - 36, -98, fz - 14), (fx - 36, -72, fz - 14), 16, 3), sdf.cyl((fx + 40, -100, fz - 20), (fx + 40, -70, fz - 20), 16, 3))
def solid_pan():                                     # aluminum pan under block and timing cover
    p = sdf.U(12, sdf.box((0, -93, -364), (318, 46, 456), 12), sdf.box((0, -93, -100), (250, 46, 104), 12), sdf.box((-20, -124, -330), (250, 60, 470), 22), sdf.box((-46, -160, -516), (240, 90, 156), 20)); f = [sdf.cyl((x, -76, z), (x, -104, z), 12, 2) for x, z in PAN_BOLTS]; r = [sdf.box((0, -120, z), (270, 40, 8), 2) for z in (-180, -250, -320, -390)]
    return sdf.U(7, p, *f, *r)


def block():
    put('engine_block', sdf.skin(solid_block(), 6, 12000, 'cast_alu2', 44))
    for s in (1, -1):
        n = '' if s > 0 else '_r'; z, L = ends(s); F = BANK(s); u = F @ A(0, 1, 0); put('cylinder_head' + n, sdf.skin(solid_head(s), 6, 5000, 'cast_alu', 44))
        put('valve_cover' + n, sdf.skin(solid_cover(s), 5, 6000, 'black_plastic', 40), *[bolt(B(s, s * 107, 348, z + q * L), u, 10) for q in (-.42, -.14, .14, .42)], *[bolt(B(s, -s * 103, 372, z + q * L), u, 10) for q in (-.42, .42)])
        for q in bank(s): # one coil over each cylinder
            c = B(s, 0, 402, q); put('ignition_coils' + n, rbox((0, 0, 0), (46, 26, 40), 6, 2, 'black_plastic').x(F, c + u * 12), rbox((0, 0, 0), (26, 22, 26), 4, 1, 'connector').x(F, c + u * 14 + F @ A(s * 34, 0, 0)), cyl(c - u * 30, c + u * 2, 15, 1, 18, 'rubber'), bolt(c + F @ A(-s * 30, 4, 0), u, 10))
    put('timing_cover', sdf.skin(solid_timing(), 4.6, 22000, 'cast_alu', 44), *[bolt((e[0], e[1], ZF + 1), (0, 0, 1), 10) for e in EDGE])
    # actuators on the camshaft fronts
    put('cam_actuators', *[lathe([(0, 0), (34, 0), (38, 4), (38, 26), (30, 34), (0, 34)], B(s, u, CAM[1], ZF + 12), (0, 0, 1), 30, 'cast_alu2') for s in (1, -1) for u in (-CAM[0], CAM[0])], *[rbox(B(s, u, CAM[1], ZF + 34) + A(0, 40, -8), (24, 26, 22), 4, 1, 'connector') for s in (1, -1) for u in (-CAM[0], CAM[0])])


def belt_drive():
    bl, L = belt([(PUL[k][0], PUL[k][1], PUL[k][2], s) for k, s in [('pump', 1), ('wp', 1), ('idU', -1), ('gen', 1), ('ac', 1), ('id1', -1), ('crank', 1), ('ten', -1), ('wp', 1), ('idL', -1)][::-1]], 24.5, 4.6); put('drive_belt', bl)
    x, y, r = PUL['crank']; put('crank_pulley', pulley((x, y, 0), r, 30, dish=9, hub=26), lathe([(r - 14, -17), (r - 9, -17), (r - 9, 13), (r - 14, 13)], (0, 0, 0), (0, 0, 1), 40, 'rubber')); put('crank_bolt', bolt((0, 0, 9), (0, 0, 1), 30, 15, True, washer=0))
    x, y, r = PUL['wp']; put('water_pump_pulley', pulley((x, y, 0), r, 30, dish=7, hub=36), *[bolt((x + 26 * math.cos(a), y + 26 * math.sin(a), 11), (0, 0, 1), 12) for a in np.radians((45, 135, 225, 315))]); put('water_pump', sdf.skin(sdf.U(12, sdf.cyl((0, 143, ZF - 4), (0, 143, -16), 40, 5), sdf.cyl((0, 143, ZF - 4), (0, 143, ZF + 14), 80, 5), sdf.box((58, 104, ZF + 4), (60, 50, 22), 7)), 4, 4500, 'cast_alu2'), *[bolt((74 * math.cos(a), 143 + 74 * math.sin(a), ZF + 13), (0, 0, 1), 10) for a in np.radians((20, 75, 130, 185, 240, 295))])
    for n, k in (('idler_upper', 'idU'), ('idler_lower', 'idL'), ('idler_1', 'id1')): x, y, r = PUL[k]; put(n, smooth_pulley((x, y, 0), r - 2.3, 29), lathe([(0, 0), (16, 0), (16, 5), (0, 5)], (x, y, 8), (0, 0, 1), 24, 'steel'), cyl((x, y, ZF + 10), (x, y, -12), 14, 1, 20, 'cast_alu2'), bolt((x, y, 13), (0, 0, 1), 14))
    # tensioner: spring drum, arm and pulley; the mark for oil is on its drum
    x, y, r = PUL['ten']; dx, dy = 66, 36; put('belt_tensioner', sdf.skin(sdf.U(10, sdf.cyl((dx, dy, ZF - 2), (dx, dy, -17), 27, 4), sdf.path([(dx, dy, -24), (x, y, -24)], 14), sdf.cyl((x, y, -30), (x, y, -17), 20, 3), sdf.cyl((dx + 34, dy + 2, ZF), (dx + 34, dy + 2, -30), 11, 2)), 3, 5000, 'cast_alu2'), bolt((dx, dy, -17), (0, 0, 1), 14), rbox((dx + 20, dy - 18, -24), (16, 12, 12), 2, 1, 'cast_alu')); put('tensioner_pulley', smooth_pulley((x, y, 0), r - 2.3, 29), lathe([(0, 0), (16, 0), (16, 5), (0, 5)], (x, y, 8), (0, 0, 1), 24, 'steel')); put('tensioner_bolt', bolt((x, y, 13), (0, 0, 1), 14)); put('tensioner_lock_hole', lathe([(0, 0), (3, 0), (3, .6), (0, .6)], (dx + 34, dy + 2, -30), (0, 0, 1), 16, 'dark'))
    # lock pin: only shown when a step uses it
    put('tensioner_pin', cyl((dx + 34, dy + 2, -44), (dx + 34, dy + 2, 60), 2.6, .5, 12, 'steel'), cyl((dx + 34, dy + 2, 60), (dx + 62, dy + 2, 60), 2.6, .5, 12, 'steel'))
    # generator
    x, y, r = PUL['gen']; g = sdf.U(8, sdf.cyl((x, y, -142), (x, y, -30), 66, 12), sdf.cyl((x, y, -36), (x, y, -20), 26, 5), *[sdf.box((x + 56 * math.cos(a), y + 56 * math.sin(a), -86), (22, 9, 100), 3, rot((0, 0, 1), math.degrees(a))) for a in np.radians(range(0, 360, 30))], sdf.cyl((x - 4, y + 76, -110), (x - 4, y + 76, -44), 15, 3), sdf.cyl((x - 30, y - 74, -110), (x - 30, y - 74, -44), 15, 3)); g = sdf.D(3, g, *[sdf.box((x + 44 * math.cos(a), y + 44 * math.sin(a), -30), (24, 8, 14), 3, rot((0, 0, 1), math.degrees(a))) for a in np.radians(range(0, 360, 30))])
    put('generator', sdf.skin(g, 3.6, 14000, 'cast_alu', 42), pulley((x, y, 0), r, 30, dish=5, hub=12), rbox((x + 24, y + 48, -152), (46, 34, 20), 5, 2, 'black_plastic'), cyl((x - 30, y + 30, -142), (x - 30, y + 30, -164), 7, 1, 14, 'copper'), bolt((x - 4, y + 76, -44), (0, 0, 1), 14), bolt((x - 30, y - 74, -44), (0, 0, 1), 14), rbox((x - 34, y + 34, -160), (30, 36, 14), 4, 2, 'red')); put('generator_bracket', sdf.skin(sdf.U(12, sdf.box((x - 70, y - 40, -70), (60, 120, 34), 8), sdf.box((x - 40, y + 72, -78), (90, 22, 34), 6), sdf.box((x - 60, y - 86, -78), (90, 22, 34), 6)), 5, 1800, 'cast_alu2'))
    # A/C compressor
    x, y, r = PUL['ac']; a_ = sdf.U(9, sdf.cyl((x, y, -214), (x, y, -34), 58, 9), sdf.cyl((x, y, -120), (x, y, -96), 64, 4), *[sdf.cyl((x - 30 + k * 0, y + s * 62, -190 + q), (x - 30, y + s * 62, -164 + q), 12, 2) for k, s, q in ((0, 1, 0), (0, -1, 0), (0, 1, 110), (0, -1, 110))], sdf.box((x + 18, y + 54, -160), (56, 34, 66), 8)); put('ac_compressor', sdf.skin(a_, 4, 8000, 'cast_alu', 42), lathe([(0, 0), (20, 0), (22, 3), (r - 14, 3), (r - 14, 0), (r - 12, 0), (r - 12, 6), (0, 6)], (x, y, 12), (0, 0, 1), 36, 'steel_dark'), pulley((x, y, 0), r, 30, dish=2, hub=r - 14), *[bolt((x + 20 * math.cos(q), y + 20 * math.sin(q), 17), (0, 0, 1), 10) for q in np.radians((90, 210, 330))])
    put('ac_hoses', tube(spline([(x + 24, y + 74, -150), (x + 30, y + 110, -146), (x + 70, y + 170, -40), (x + 110, y + 260, 90), (x + 60, y + 330, 200)], 9), 11, 14, 'hose'), tube(spline([(x + 10, y + 74, -178), (x + 30, y + 130, -200), (x + 112, y + 230, -260), (x + 104, y + 320, -420), (x + 40, y + 380, -600), (x - 70, y + 392, -760), (x - 90, y + 392, -838)], 9), 14, 14, 'hose'), *[cyl((x + dx_, y + 70, z), (x + dx_, y + 88, z), 14, 2, 18, 'alu') for dx_, z in ((24, -150), (10, -178))])


def solid_ps_pump():                                 # the power steering pump from the outside. steer_in.py hollows it out
    x, y, r = PUL['pump']; return sdf.U(10, sdf.cyl((x, y, -128), (x, y, -30), 44, 8), sdf.cyl((x, y, -40), (x, y, -20), 24, 4), sdf.box((x - 30, y + 34, -92), (54, 40, 60), 9), sdf.cyl((x - 24, y + 29, -48), (x - 58, y + 54, -48), 11, 2), sdf.box((x + 26, y - 40, -84), (60, 26, 64), 7))
def pump():
    x, y, r = PUL['pump']; put('ps_pump', sdf.skin(solid_ps_pump(), 3.4, 9000, 'cast_alu', 42), lathe([(0, 0), (30, 0), (32, 3), (32, 10), (26, 14), (0, 14)], (x, y, -128), (0, 0, -1), 28, 'cast_alu2'), *[bolt((x + 34 * math.cos(q), y + 34 * math.sin(q), -136), (0, 0, -1), 10) for q in np.radians((45, 135, 225, 315))]); put('ps_pump_pulley', pulley((x, y, 0), r, 30, dish=9, hub=20), nut((x, y, 9), (0, 0, 1), 22, stud=6))
    put('ps_pump_bolts', bolt((x + 52, y - 40, -52), (0, 0, 1), 14), bolt((x - 8, y + 58, -62), (0, 0, 1), 14)); put('ps_pump_bracket', sdf.skin(sdf.U(12, sdf.box((x + 70, y - 34, -84), (74, 60, 50), 8), sdf.box((x + 60, y + 44, -90), (110, 26, 40), 7)), 5, 1600, 'cast_alu2'))
    # pressure hose: banjo union on the pump, down to the steering gear
    q = A(x - 48, y + 44, -92); put('ps_pressure_union', cyl(q, q + A(-22, 0, 0), 12.5, 1, 20, 'steel'), bolt(q + A(-22, 0, 0), (-1, 0, 0), 19), lathe([(8, 0), (13.4, 0), (13.4, 1.6), (8, 1.6), (8, 0)], q + A(-1, 0, 0), (-1, 0, 0), 24, 'copper'))
    return E(*(q + A(-11, 0, 0)))


def hoses_ps(u):
    from chassis import RY, RZ
    # high pressure: steel pipe, rubber hose, steel pipe to the gear
    g1, g2 = A(236, RY + 62, RZ - 22), A(224, RY + 78, RZ - 26)
    a = [u + A(0, 0, 10), u + A(-4, -30, 26), A(-300, 730, 330), A(-318, 640, 350), A(-300, 560, 360)]; P.put('ps_pressure_hose', tube(bend(a[:3], 24), 6, 12, 'steel'), tube(spline([a[2], a[3], a[4], A(-270, 492, 344)], 9), 10.5, 14, 'hose'), cyl(a[2] + A(4, 14, 4), a[2] + A(-2, -14, -2), 11.6, 1, 16, 'steel'), cyl(A(-272, 500, 345), A(-262, 480, 342), 11.6, 1, 16, 'steel'), tube(bend([A(-264, 484, 342), A(-240, 462, 336), A(-60, 456, 330), A(120, 456, 326), A(190, 470, 316), A(230, 480, 300), g1 + A(-2, 18, -30), g1 + A(0, 0, -20), g1], 22), 5, 10, 'steel'))
    r0 = A(-452, 906, 556); P.put('ps_return_hose', tube(bend([g2, g2 + A(0, 0, -16), g2 + A(-10, 22, -20), A(196, 500, 330), A(120, 476, 340), A(-60, 476, 344), A(-250, 482, 356), A(-330, 520, 380)], 22), 5, 10, 'steel'), tube(spline([A(-322, 512, 376), A(-392, 590, 430), A(-440, 720, 500), A(-464, 840, 548), r0 + A(-14, 2, 0)], 9), 9, 14, 'hose')); P.put('ps_return_clamps', clamp(A(-338, 526, 386), (-.6, .7, .4), 10, 8, 1.2, 'zinc'), clamp(r0 + A(-15, -14, -2), (0, 1, 0), 10, 8, 1.2, 'zinc', True, 200))
    s1 = E(PUL['pump'][0] - 48, PUL['pump'][1] + 46.6, -48); w = unit(A(-.806, .592, -.03)); P.put('ps_supply_hose', tube(spline([r0 + A(16, 2, 0), r0 + A(18, -30, -6), A(-404, 838, 500), A(-354, 838, 424), A(-316, 852, 360), s1 + w * 26, s1 - w * 3], 9), 13.2, 16, 'hose')); P.put('ps_supply_clamps', clamp(s1 + w * 9, w, 14, 9, 1.3, 'zinc', True, 60), clamp(r0 + A(16.5, -13, -2), (0, 1, 0), 12.4, 9, 1.3, 'zinc', True, -20))
    # reservoir with its marks
    c = A(-452, 0, 556); P.put('ps_reservoir', lathe([(0, 908), (24, 908), (33, 916), (35, 930), (35, 1030), (30, 1042), (22, 1046), (22, 1052)], c, (0, 1, 0), 40, 'reservoir'), cyl(c + A(16, 911, 0), c + A(16, 892, 0), 8, 1, 14, 'reservoir'), cyl(c + A(-14, 911, 0), c + A(-14, 892, 0), 7, 1, 14, 'reservoir')); P.put('ps_reservoir_bracket', rbox(c + A(0, 968, -38), (84, 26, 5), 1.5, 1, 'black_plastic'), lathe([(35.4, 958), (38, 958), (38, 978), (35.4, 978), (35.4, 958)], c, (0, 1, 0), 36, 'black_plastic'), bolt(c + A(34, 968, -35), (0, 0, 1), 10))
    P.put('ps_fluid', lathe([(0, 912), (23, 912), (31.4, 918), (33, 930), (33, 940), (0, 940)], c, (0, 1, 0), 36, 'fluid_red')); P.put('ps_marks', *[rbox((0, y, 35.4), (w, 1.8, .9), .3, 0, 'label_k').r((0, 1, 0), 148, (0, 0, 0)).t(c) for y, w in ((1012, 22), (1000, 14), (982, 22), (970, 14))], *[text(t, 5.6, .7, 'label_k', at=(0, y, 35.2)).r((0, 1, 0), 148 + 36, (0, 0, 0)).t(c) for t, y in (('HOT', 1006), ('COLD', 976))])
    P.put('ps_cap', lathe([(0, 1050), (28, 1050), (31, 1053), (31, 1066), (28, 1070), (0, 1071)], c, (0, 1, 0), 36, 'black_plastic'), *[rbox(c + A(31 * math.cos(q), 1059, 31 * math.sin(q)), (3, 12, 4), .8, 0, 'black_plastic', rot((0, 1, 0), -math.degrees(q))) for q in np.linspace(0, 2 * pi, 18, endpoint=False)], rbox(c + A(0, 1072, 0), (44, 5, 8), 1.5, 1, 'black_plastic'))


def oil():
    # aluminum pan under the block, steel sump below its rear half
    put('oil_pan', sdf.skin(solid_pan(), 5, 15000, 'cast_alu', 44), *[bolt((x, -104, z), (0, -1, 0), 10) for x, z in PAN_BOLTS])
    g = Polygon([(-150, -590), (54, -590), (70, -560), (70, -474), (40, -440), (-140, -440), (-158, -470), (-158, -566)]).buffer(-14).buffer(14, 6); rs = rings_of(shapely.segmentize(g, 20))[0]; mid = np.array([-44, -515.]); kk = lambda d: mid + (rs - mid) * (1 - d / 100); lv = [(-9, 0), (-9, -4), (3, -5), (8, -11), (15, -46), (21, -57), (32, -62), (44, -63)]; yp = -204; V = np.concatenate([np.column_stack([kk(d)[:, 0], np.full(len(rs), yp + h), kk(d)[:, 1]]) for d, h in lv]); n = len(rs); fa = grid_faces(len(lv), n, wrap_v=True); fa = np.concatenate([fa, tri2d([kk(44)]) + (len(lv) - 1) * n]); m = M(V, fa, 'black_gloss', 36); m.f = m.f if signed(m) > 0 else m.f[:, ::-1]
    ring_ = kk(-3); put('oil_sump', m, *[bolt((x, yp - 4.6, z), (0, -1, 0), 10) for x, z in resample2(ring_, 13)])
    d = A(2, yp - 62, -494); n = unit(A(0, -1, .0)); put('oil_sump', lathe([(0, 0), (17, 0), (17, 3), (0, 3)], d + A(0, 2, 0), n, 24, 'black_gloss')); put('oil_drain_gasket', lathe([(6.6, 0), (11.5, 0), (11.5, 1.8), (6.6, 1.8), (6.6, 0)], d + n * 1.2, n, 26, 'alu')); put('oil_drain_plug', bolt(d + n * 3, n, 14, 9, True, 15, 12))
    # the valve he fitted in place of the plug: body, ball lever, nipple
    q = d + n * 3; put('drain_valve', bolt(q, n, 17, 9, True, 13, 12, 'brass'), lathe([(0, 9), (11, 9), (12, 11), (12, 30), (10, 33), (7.5, 34), (7.5, 40), (9, 41), (9, 43), (7.5, 45), (7.5, 49), (4, 49), (4, 44), (0, 44)], q, n, 24, 'brass'), cyl(q + A(0, -20, 0), q + A(0, -20, 15), 6, 1, 14, 'brass')); put('drain_valve_lever', rbox(q + A(-14, -20, 17), (40, 9, 2.6), 1, 1, 'zinc'), rbox(q + A(-34, -20, 13), (3, 9, 10), 1, 1, 'zinc'), cyl(q + A(0, -20, 15), q + A(0, -20, 20), 4, 1, 12, 'zinc')); put('drain_valve_clip', rbox(q + A(-8, -29, 17), (18, 4, 9), 1, 1, 'orange'), rbox(q + A(-8, -20, 22), (6, 18, 2.6), 1, 1, 'orange'))
    # filter: housing on the front of the engine, cap from below with an element inside
    fx, fz = FILTER; put('oil_filter_housing', sdf.skin(solid_filter(), 4, 5500, 'cast_alu', 42), bolt((fx - 36, -120, fz + 28), (0, 0, 1), 12), bolt((fx + 36, -110, fz + 30), (0, 0, 1), 12), cyl((fx + 70, -128, fz + 6), (fx + 92, -128, fz + 6), 11, 2, 16, 'black_plastic'))
    a = A(fx, -167, fz); w = [(0, -88)] ; pr = [(12, -84), (30, -84), (33, -81), (33, -62), (40, -58), (45, -54), (46.5, -12), (49, -10), (49, 0), (43, 0), (43, 20), (40, 22), (40, 0), (38, -4), (36, -50), (26, -58), (12, -58), (12, -84)]
    put('oil_filter_cap', lathe(pr, a, (0, 1, 0), 56, 'cast_alu2', 30), *[rbox(a + A(46.6 * math.cos(t), -33, 46.6 * math.sin(t)), (4.4, 40, 7.4), 1.2, 1, 'cast_alu2', rot((0, 1, 0), -math.degrees(t))) for t in np.linspace(0, 2 * pi, 14, endpoint=False)], M(*prism6(30, -84, -96), 'cast_alu2', 25).t(a) if False else plate(Polygon(hexa(24)).difference(Point(0, 0).buffer(9)), 0, 11, 1, 'cast_alu2', frame((0, -1, 0)), a + A(0, -84, 0)))
    put('oil_filter_clip', rbox(a + A(0, -8, 51), (30, 24, 2.6), 1, 1, 'zinc'), rbox(a + A(0, 6, 49), (10, 20, 2.4), .8, 1, 'zinc')); put('oil_filter_drain_plug', lathe([(0, 0), (13.5, 0), (13.5, 5), (0, 5)], a + A(0, -95, 0), (0, -1, 0), 26, 'cast_alu2'), plate(Polygon(rrect(17, 17, 2, 2)).difference(Polygon(rrect(9.6, 9.6, .6, 1))), 5, 14, .8, 'cast_alu2', frame((0, -1, 0)), a + A(0, -95, 0)), cyl(a + A(0, -95, 0), a + A(0, -70, 0), 9, 1, 18, 'cast_alu2'))
    put('oil_filter_drain_oring', ring(a + A(0, -90, 0), 10, 1.6, (0, 1, 0), 26, 8, 'rubber')); put('oil_filter_cap_oring', ring(a + A(0, 8, 0), 43.4, 2, (0, 1, 0), 48, 8, 'rubber'))
    k = 46; t = np.linspace(0, 2 * pi, k * 2, endpoint=False); zz = np.stack([np.where(np.arange(k * 2) % 2, 34, 24) * np.cos(t), np.where(np.arange(k * 2) % 2, 34, 24) * np.sin(t)], 1); put('oil_filter', plate(Polygon(zz), -48, 44, 0, 'filter_paper', frame((0, 1, 0)), a, crease=20, tol=0), *[lathe([(13, 0), (36, 0), (36, 4), (13, 4), (13, 0)], a + A(0, y, 0), (0, 1, 0), 40, 'yellow') for y in (-52, 43)], lathe([(13, -48), (14.5, -48), (14.5, 44), (13, 44), (13, -48)], a, (0, 1, 0), 24, 'black_plastic'))
    # drain pipe that comes with the filter
    put('oil_filter_pipe', cyl(a + A(0, -118, 0), a + A(0, -62, 0), 7.4, .5, 18, 'white_plastic', bore=5.4), lathe([(7, 0), (12, 0), (12, 3), (7, 3)], a + A(0, -100, 0), (0, -1, 0), 20, 'white_plastic'))
    # filler cap and dipstick
    c = A(126, 0, -96); put('oil_filler_neck', lathe([(24, 372), (27, 372), (27, 452), (24, 452), (24, 372)], c, (0, 1, 0), 30, 'black_plastic')); put('oil_filler_cap', lathe([(0, 450), (32, 450), (35, 453), (35, 463), (32, 467), (0, 467)], c, (0, 1, 0), 40, 'black_plastic'), rbox(c + A(0, 473, 0), (56, 15, 13), 4, 2, 'black_plastic'), *[rbox(c + A(35 * math.cos(q), 458, 35 * math.sin(q)), (3, 10, 5), .8, 0, 'black_plastic', rot((0, 1, 0), -math.degrees(q))) for q in np.linspace(0, 2 * pi, 20, endpoint=False)], text('0W-20', 8, .8, 'label_w', R=np.array([[1., 0, 0], [0, 0, 1.], [0, -1., 0]]), at=c + A(0, 467, 23)))
    tb = [(-176, -84, -150), (-206, 50, -138), (-290, 178, -138), (-316, 283, -108), (-300, 372, -94), (-267, 414, -89), (-262, 430, -88)]; put('dipstick_tube', tube(spline(tb, 8), 5, 10, 'steel'), rbox((-308, 252, -115), (26, 14, 4), 1, 1, 'zinc')); put('dipstick', lathe([(0, 0), (7, 0), (7, 12), (4, 14), (0, 14)], (-262, 428, -88), (0, 1, 0), 16, 'yellow'), tube(np.array([(-262 + 15 * math.cos(q), 458 + 15 * math.sin(q), -88) for q in np.linspace(-pi / 2, 1.5 * pi, 20)]), 3.4, 8, 'yellow'), tube(spline(tb, 8)[::-1], 1.6, 6, 'steel'))


def signed(m): v = m.v - m.mid; return np.einsum('ij,ij->i', v[m.f[:, 0]], np.cross(v[m.f[:, 1]], v[m.f[:, 2]])).sum()
def resample2(r, n): p = np.concatenate([r, r[:1]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.linspace(0, s[-1], n, endpoint=False); return np.stack([np.interp(t, s, p[:, k]) for k in (0, 1)], 1)


block(); belt_drive(); U_ = pump(); oil(); hoses_ps(U_)
if __name__ == '__main__':
    import sys
    from pv import Shot, sheet
    print(P.tris(), 'tris'); S = Shot(P)
    V = {'e1': [((700, 1150, 1500), (0, 780, 200)), ((-900, 900, 1200), (-60, 760, 250)), ((500, 100, 1100), (40, 560, 200), True), ((260, -200, -300), (0, 420, 0), True)]}
    for k in sys.argv[1:] or V: sheet([S.pic(v[0], v[1], size=(900, 640), ao=8, under=len(v) > 2) for v in V[k]], f'/tmp/{k}.jpg')
