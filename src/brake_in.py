"""Inside the front and the rear brake of the left side, for the view "Look inside". The shapes are those of brakes.py, with caliper, wheel cylinder and hub made hollow.
Everything is drawn with the brake on: pads and shoes touch. The gap that they rest at is drawn larger than it is, or nobody would see it. Bores, seals, passages and the bearing are estimated."""
from types import SimpleNamespace
from geo import *
from dims import *
from gears import seal
import sdf, brakes as B, chassis as out
from axles_in import oil_seal

X_ = lambda z=0: np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]])          # something made round z -> round x, with its z along x
def on_x(ms, y=0, z=0): return [m.x(X_()).t(0, y, z) for m in ms]
h = lambda pts: [[round(float(v) / 100, 4) for v in p] for p in pts]
def smooth(pts, n=8): return h(spline(pts, n))


# ================================================================ front
def hollow_caliper():
    """four bores, the grooves for seals and boots, and the passages: in from the pipe, from bore to bore, and over to the outer half through the lower bridge"""
    c, T, R, r = B.c, B.PT, B.PR, 2.7; bores = [q for s in (1, -1) for t in (T, -T) for q in (sdf.cyl(c(t, R, s * 30), c(t, R, s * B.DEEP), B.PB + .2, 1), sdf.cyl(c(t, R, s * 42.5), c(t, R, s * 47), B.PB + 3.4, .2), sdf.cone(c(t, R, s * 39.4), c(t, R, s * 42.7), B.PB, B.PB + 3.2), sdf.cyl(c(t, R, s * 34), c(t, R, s * 38.4), B.PB + 4, .2))]
    way = [sdf.path([c(T, R, s * 54), c(-T, R, s * 54)], r) for s in (1, -1)] + [sdf.path([c(6, 150, -76), c(6, 150, -54), c(6, R, -54)], r), sdf.path([c(-T, R, -54), c(-76, 156, -54), c(-76, 156, 54), c(-T, R, 54)], r), sdf.path([c(T, R, -54), c(84, 152, -52), c(100, 153, -53)], r)]
    return sdf.D(.4, B.solid_caliper(), *bores, *way)


def front_():
    P = Parts(); O = A(TF - 92, WY, 0); o = B.front_brake(sdf.skin(hollow_caliper(), 1.9, 42000, 'cast_iron', 44, snap=3, agg=6, crumbs=400)); c, T, R = B.c, B.PT, B.PR
    put = lambda n, *ms: P.put(n, *[m.t(*O) for m in ms])
    put('bf_disc', *o['front_rotor']); put('bf_hub', lathe([(0, -26), (34, -26), (44, -20), (54, 10), (54, 18), (84, 20), (86, 32), (84, 44.9), (53.4, 44.9), (52, 50), (45, 51), (42, 64), (0, 64)], (0, 0, 0), (1, 0, 0), 48, 'cast_iron'), *[cyl((28, 69.85 * math.sin(t), 69.85 * math.cos(t)), (95, 69.85 * math.sin(t), 69.85 * math.cos(t)), 6, 1, 14, 'steel') for t in np.radians(60 * np.arange(6) + 14)])
    put('bf_caliper', *o['front_caliper']); put('bf_join_bolts', *o['front_caliper_join_bolts']); put('bf_bleeder', *o['front_bleeder']); put('bf_bolts', *o['front_caliper_bolts']); put('bf_pins', *o['front_pad_pins']); put('bf_clip', *o['front_pad_clip']); put('bf_spring', *o['front_pad_spring'])
    for s, w in ((1, 'out'), (-1, 'in')):
        p = B.front_pad(s); put(f'bf_pad_{w}', *p['back'], *p.get('wear', [])); put(f'bf_lining_{w}', *p['lining']); put(f'bf_shims_{w}', *p['shims'])
        for t in (T, -T):
            q = c(t, R, 0); ax = (s, 0, 0); put(f'bf_pistons_{w}', lathe([(0, 51), (16, 51), (16, 32.5), (20.6, 32.5), (21.2, 33.2), (21.2, 35.4), (19.6, 36), (19.6, 38), (21.2, 38.6), (21.2, 57), (20.4, 58), (0, 58), (0, 51)], q, ax, 40, 'steel'))
            put('bf_seals', lathe([(21.2, 42.9), (24.8, 42.6), (24.8, 46.9), (21.2, 46.6), (21.2, 42.9)], q, ax, 40, 'orange')); put('bf_boots', lathe([(19.8, 36.2), (21.6, 34.9), (22.8, 37), (23.8, 34.7), (25.2, 34.7), (25.2, 38), (24, 38.2), (23.2, 36.6), (22.8, 38.4), (21.4, 37.6), (19.8, 37.8), (19.8, 36.2)], q, ax, 40, 'rubber'))
    sh = Point(0, 0).buffer(166, 24).difference(Point(0, 0).buffer(62, 16)).difference(Polygon([(0, 0), (-260, 190), (-260, -190)])); put('bf_shield', side(sh, -34, -32.4, mat='steel_dark', b=.4))
    e = A(634, 474, -54) - O; q = c(6, 150, -74); pipe = bend([e + A(0, -20, 0), e + A(0, -44, -14), q + A(-22, 22, 18), q + A(-20, 0, 0), q], 12); hose = spline([e + A(0, 2, 0), e + A(-3, 34, -8), e + A(-30, 78, -40)], 8)
    put('bf_hose', tube(hose, 5.6, 14, 'rubber'), cyl(e + A(0, -14, 0), e + A(0, 16, 0), 7.4, 1, 14, 'steel'), cyl(e + A(-1.4, 14, -3), e + A(-3, 28, -7), 7, 1, 14, 'steel'), tube(pipe, 2.6, 12, 'steel'), nut(e + A(0, -14, 0), (0, -1, 0), 10, 11, 7, 1, 'steel', False), nut(q + A(3, 0, 0), (-1, 0, 0), 10, 12, 7, 1, 'steel', False))
    # brake fluid from the hose to all four pistons, and air through the disc
    inn = list(hose[::-1]) + list(pipe) + [c(6, 150, -54), c(6, 130, -54)]; fl = [inn] + [[c(6 * (t > 0), R, -54), c(t, R, -54), c(t, R, -60)] for t in (T, -T)] + [[c(-T, R, -54), c(-76, 156, -54), c(-76, 156, 0), c(-76, 156, 54), c(-T, R, 54), c(-T, R, 60)], [c(-T, R, 54), c(T, R, 54), c(T, R, 60)]]
    air = [[(-30, 82 * math.sin(a), 82 * math.cos(a)), (-12, 90 * math.sin(a + .05), 90 * math.cos(a + .05)), (0, 104 * math.sin(a + .12), 104 * math.cos(a + .12)), (0, 156 * math.sin(a + .34), 156 * math.cos(a + .34)), (0, 190 * math.sin(a + .62), 190 * math.cos(a + .62))] for a in np.arange(16) * 2 * pi / 16]
    leak = [[c(t, R - 22.6, s * 54), c(t, R - 22.6, s * 38), c(t - 3, R - 26, s * 34.4), c(t - 40, R - 28, s * 33.6), c(t - 92, R - 28, s * 33.6)] for s in (1, -1) for t in (T, -T)] + [[e + A(0, -22, 0), e + A(1, -40, 0), e + A(1, -80, 0), e + A(1, -120, 0)], [q + A(-6, -4, 0), q + A(-6, -30, 0), q + A(-6, -76, 0)]]
    x = lambda v: round(v / 100, 4); go = {'bf_hub': (250, 0, 0, 0, .5), 'bf_disc': (130, 0, 120, .1, .6), 'bf_shield': (-90, 0, 190, .1, .6), 'bf_caliper': (0, 0, -60, 0, .4), 'bf_join_bolts': (-190, 0, -60, 0, .4), 'bf_bolts': (-150, 0, 20, 0, .4), 'bf_bleeder': (0, 90, -60, 0, .4), 'bf_hose': (-150, 60, 0, 0, .5), 'bf_pins': (190, 0, -170, 0, .35), 'bf_clip': (-120, 0, -190, 0, .3), 'bf_spring': (0, 30, -300, .05, .4),
          'bf_pad_out': (78, 0, -250, .3, .9), 'bf_lining_out': (52, 0, -250, .3, .9), 'bf_shims_out': (108, 0, -250, .3, .9), 'bf_pistons_out': (190, 0, -250, .35, 1), 'bf_seals': (0, -150, -160, .35, 1), 'bf_boots': (0, -170, -290, .35, 1), 'bf_pad_in': (-78, 0, -250, .3, .9), 'bf_lining_in': (-52, 0, -250, .3, .9), 'bf_shims_in': (-108, 0, -250, .3, .9), 'bf_pistons_in': (-190, 0, -250, .35, 1)}
    BLUE, RED = 0x3f7dff, 0xff3d2e
    RIG = dict(kind='brake', type='disc', at=[x(v) for v in O], tilt=0, turn={n: dict(d=[1, 0, 0], m='wheel') for n in ('bf_disc', 'bf_hub')}, stroke=.02,
               pads={**{f'bf_{n}_{w}': s for w, s in (('out', 1), ('in', -1)) for n in ('pad', 'shims', 'pistons')}}, linings=dict(bf_lining_out=1, bf_lining_in=-1), lining=[x(B.HT + .15), x(B.LIN), .08],
               rooms=[dict(at=[x(t), x(-R)], r=x(B.PB - .1), s=s, ends=[x(58), x(B.DEEP - .2)]) for s in (1, -1) for t in (T, -T)], glow=dict(node='bf_disc', mat='rotor'), seals=dict(node='bf_seals', r=[x(21.2), x(24.8)]), # from the piston to the bottom of the groove
               cut={'iron': ['bf_caliper'], 'steel': ['bf_disc', 'bf_hub', 'bf_pistons_out', 'bf_pistons_in', 'bf_pad_out', 'bf_pad_in', 'bf_shims_out', 'bf_shims_in'], 'lining': ['bf_lining_out', 'bf_lining_in'], 'rubber': ['bf_seals'], 'boot': ['bf_boots']}, clear=[['bf_caliper'], ['bf_disc', 'bf_shield']],
               apart={k: [round(v / 100, 3) for v in q[:3]] + list(q[3:]) for k, q in go.items()}, flow=dict(fluid=dict(hue=RED, cold=BLUE, size=.045, gap=.17, pace=0, lines=[dict(p=h(q), by=b_, hue=u_) for q in fl for b_, u_ in (('free', BLUE), ('press', RED))]), air=dict(hue=0x6fc3ff, size=.05, gap=.2, pace=2.2, lines=[dict(p=smooth(q), by='wheel') for q in air]), leak=dict(hue=0xffc400, size=.036, gap=.15, pace=0, lines=[dict(p=h(q), by='leak') for q in leak]))); seal(P, RIG); return SimpleNamespace(P=P, KIT=Parts(), RIG=RIG)


# ================================================================ rear
def hollow_cylinder():
    c = B.CY; return sdf.D(.4, B.solid_wheel_cylinder(), sdf.cyl((B.MID, c, -60), (B.MID, c, 60), 11.2, 0), sdf.path([(-6, c - 4, -9), (12, c - 4, -9), (22, c - 4, -4), (B.MID - 6, c, 0)], 2.4), sdf.path([(-6, c + 6, 10), (12, c + 6, 10), (24, c + 3, 3)], 2.4))


def rear_():
    P = Parts(); O = A(*out.RB_AT); o = B.rear_brake(sdf.skin(hollow_cylinder(), 1.3, 12000, 'cast_iron', 44, snap=3, agg=6, crumbs=100)); M_, CY, CZ = B.MID, B.CY, B.CZ
    put = lambda n, *ms: P.put(n, *[m.t(*O) for m in ms]); names = {'rear_backing_plate': 'br_plate', 'rear_brake_anchor': 'br_anchor', 'rear_hole_plugs': 'br_plugs', 'rear_drum_gasket': 'br_gasket', 'rear_drum': 'br_drum', 'rear_shoe_front': 'br_shoe_f', 'rear_shoe_rear': 'br_shoe_r', 'rear_lining_front': 'br_lining_f', 'rear_lining_rear': 'br_lining_r', 'rear_hold_down_front': 'br_hold_f', 'rear_hold_down_rear': 'br_hold_r', 'rear_wheel_cylinder': 'br_cylinder', 'rear_strut_front': 'br_strut_f', 'rear_adjuster': 'br_star', 'rear_strut_rear': 'br_strut_r', 'rear_return_spring': 'br_spring', 'rear_adjust_lever': 'br_adjust_lever', 'rear_adjust_spring': 'br_adjust_spring', 'rear_parking_lever': 'br_lever', 'rear_reaction_lever': 'br_reaction', 'rear_c_washers': 'br_c_washers', 'rear_strut_lower': 'br_strut_low', 'rear_thin_spring': 'br_thin_spring', 'rear_tension_spring': 'br_tension_spring', 'rear_parking_cable': 'br_cable'}
    for a, b in names.items(): put(b, *[m.of('drum') for m in o[a]] if b == 'br_drum' else o[a])
    # hub and axle shaft, with the bearing and the seal behind them
    t6 = np.radians(60 * np.arange(6) - 21); put('br_hub', side(B.holes(B.disc_(85, 0, 40), (6, 69.85, 5, -21), (2, 58, 9, 9)), 51, 63.6, mat='cast_iron', b=1.2), lathe([(0, -96), (17, -96), (19, -90), (19.6, 8), (21, 20), (33, 22), (40, 36), (44, 52), (53.6, 52), (53.6, 70), (51, 73), (34, 73), (30, 66), (0, 66), (0, -96)], (0, 0, 0), (1, 0, 0), 48, 'steel'), *[cyl((50, 69.85 * math.sin(t), 69.85 * math.cos(t)), (107, 69.85 * math.sin(t), 69.85 * math.cos(t)), 6, 1, 14, 'steel') for t in t6])
    ln = lambda pr, mat, n=48: lathe(pr + [pr[0]], (0, 0, 0), (1, 0, 0), n, mat)
    put('br_case', side(Polygon(rrect(112, 104, 16, 4)).difference(B.disc_(41.5, 0, 24)), 2.4, 11, mat='steel_dark', b=.8), ln([(41.4, -24), (45, -24), (45, 2), (51, 2), (51, 24), (49, 26), (42, 26), (41.4, 25)], 'steel_dark'), *[nut((11, a * 43.7, b * 44.3), (1, 0, 0), 14, 9, 9, 5) for a in (1, -1) for b in (1, -1)])
    put('br_bearing', ln([(19.7, -20), (26, -20), (26, -13), (24.4, -9), (26, -5), (26, 2), (19.7, 2)], 'steel'), ln([(41.3, -20), (35, -20), (35, -13), (36.6, -9), (35, -5), (35, 2), (41.3, 2)][::-1], 'steel'), *[ball((-9, 30.5 * math.sin(t), 30.5 * math.cos(t)), 5.8, 14, 'chrome') for t in np.arange(12) * 2 * pi / 12]); put('br_seal', *[m for m in on_x(oil_seal(14, 20.4, 41.3, 1))])
    put('br_axle', ln([(41, -96), (50, -96), (50, -14), (45.4, -14), (45.4, -26), (41, -26)], 'iron_dark'), side(Polygon(rrect(112, 104, 16, 4)).difference(B.disc_(45.4, 0, 24)), -12, -.2, mat='iron_dark', b=1))
    # in the wheel cylinder: two pistons with their cups and a spring in between
    for m, w in ((1, 'f'), (-1, 'r')):
        ax = (0, 0, m); q = (M_, CY, 0); put(f'br_piston_{w}', lathe([(0, 16), (10.9, 16), (10.9, 30), (9.6, 31), (9.6, 41), (8.6, 42), (3.4, 42), (3.4, 34), (0, 34), (0, 16)], q, ax, 32, 'alu')); put(f'br_cup_{w}', lathe([(0, 12.4), (7, 12.4), (8.6, 8.6), (11.1, 8), (11.1, 15.8), (0, 15.8), (0, 12.4)], q, ax, 32, 'orange'))
        put(f'br_boot_{w}', lathe([(18.2, 27), (20, 27), (20.4, 31), (20, 40), (17, 44.4), (6, 44.4), (6, 42), (15.4, 42), (17.8, 38), (18.2, 34), (18.2, 27)], q, ax, 30, 'rubber'))
    put('br_cyl_spring', spring((M_, CY, -12.2), (M_, CY, 12.2), 6.4, 1.15, 5, 8, 16, 'steel')); b = A(-1, 100, 10); put('br_bleeder', bolt(b, (-1, .1, 0), 10, 7, False, 12, 7, 'zinc'), cyl(b + A(-6, .6, 0), b + A(-18, 1.8, 0), 3.2, .6, 12, 'zinc'), lathe([(0, -4), (5, -4), (5.4, 0), (5.4, 6), (4, 9), (0, 9.6)], b + A(-16, 1.6, 0), (-1, .1, 0), 14, 'rubber'))
    pipe = bend([(-96, 58, -40), (-60, 58, -30), (-34, 88, -9), (0, 90, -9)], 14); put('br_pipe', tube(pipe, 3, 12, 'steel'), nut((-1, 90, -9), (-1, 0, 0), 10, 12, 7, 1, 'steel', False))
    # brake fluid, the force of the parking brake, and where fluid and oil get out
    fl = [list(pipe) + [(12, CY - 4, -9), (22, CY - 4, -4), (M_ - 4, CY, 0)]]; z1, y1 = B.P1; z2, y2 = B.P2; zl, yl = B.PL; cab = spline([(-70, -20, 150), (-34, -34, 112), (-8, -42, 88), (8, -46, 70), (22, -52, 40), (27, -55.6, 0), (28, -56.6, -40), (28, -56.6, -72)], 6)
    hand = [list(cab)[::-1], [(28.4, -52, -75), (28.4, -10, -80), (28.4, 30, -72), (28.4, CZ, -60)], [(M_, CZ, -56), (M_, CZ, 30), (M_, CZ, 72), (M_, CZ, 100)], [(41, y1, z1), (41, 60, -66), (41, y2, z2), (41, -30, -80), (41, -66, -62)], [(41, -62, -54), (41, -58, 0), (41, -62, 30), (41, yl, zl), (41, yl - 2, zl + 26)], [(38, y2, z2), (38, y2 - 2, z2 - 34)]]
    drag = [[(M_ - 6, 121 * math.sin(t), 121 * math.cos(t)) for t in np.radians(np.linspace(q0, q0 - 104, 14))] for q0 in (52, 232)]
    leak = [[(M_, CY - 11, m * 6), (M_, CY - 11.4, m * 26), (M_, CY - 17, m * 41), (M_ + 1, CY - 30, m * 44), (M_ + 2, CY - 60, m * 45), (M_ + 2, -4, m * 46)] for m in (1, -1)] + [[(-6, 24 * math.sin(a), 24 * math.cos(a)), (10, 20.6 * math.sin(a), 20.6 * math.cos(a)), (20, 21.6 * math.sin(a), 21.6 * math.cos(a)), (25, 40 * math.sin(a), 40 * math.cos(a)), (28, -58, 40 * math.cos(a)), (24, -112, 34 * math.cos(a))] for a in (-1.2, -1.57, -1.94)]
    go = {'br_drum': (400, 0, 0, 0, .5), 'br_gasket': (335, 0, 0, .02, .5), 'br_hub': (262, 0, 0, .05, .55), 'br_plate': (-50, 0, 0, .3, .85), 'br_plugs': (-90, 0, 0, .3, .85), 'br_case': (-130, 0, 0, .3, .85), 'br_seal': (-165, 0, 0, .3, .85), 'br_bearing': (-190, 0, 0, .3, .85), 'br_axle': (-215, 0, 0, .3, .85), 'br_pipe': (-130, 40, 0, .3, .85), 'br_bleeder': (-120, 40, 0, .3, .85), 'br_anchor': (0, -70, 0, .3, .85), 'br_cylinder': (10, 110, 0, .25, .8), 'br_piston_f': (10, 110, 72, .25, .8), 'br_cup_f': (10, 110, 46, .25, .8), 'br_boot_f': (10, 110, 100, .25, .8), 'br_piston_r': (10, 110, -72, .25, .8), 'br_cup_r': (10, 110, -46, .25, .8), 'br_boot_r': (10, 110, -100, .25, .8), 'br_cyl_spring': (10, 150, 0, .25, .8),
          'br_shoe_f': (90, 0, 120, .15, .7), 'br_lining_f': (90, 0, 165, .15, .7), 'br_shoe_r': (90, 0, -120, .15, .7), 'br_lining_r': (90, 0, -165, .15, .7), 'br_hold_f': (200, 0, 120, .05, .5), 'br_hold_r': (200, 0, -120, .05, .5), 'br_strut_f': (120, 0, 50, .1, .6), 'br_star': (120, 0, 16, .1, .6), 'br_strut_r': (120, 0, -36, .1, .6), 'br_spring': (190, 24, 0, .05, .5), 'br_adjust_lever': (190, 0, 90, .05, .5), 'br_adjust_spring': (190, -30, 130, .05, .5), 'br_lever': (120, 0, -70, .1, .6), 'br_reaction': (190, 0, -90, .05, .5), 'br_c_washers': (250, 0, -90, .02, .45), 'br_strut_low': (190, -50, 0, .05, .5), 'br_thin_spring': (240, -80, 0, .02, .45), 'br_tension_spring': (150, -120, 0, .05, .5), 'br_cable': (60, -20, 0, .1, .6)}
    x = lambda v: round(float(v) / 100, 4); BLUE, RED = 0x3f7dff, 0xff3d2e
    RIG = dict(kind='brake', type='drum', at=[x(v) for v in O], tilt=0, turn={n: dict(d=[1, 0, 0], m='wheel') for n in ('br_drum', 'br_hub', 'br_gasket')},
               # the shoes swing about their lower ends: rest: by how many degrees they let go, worn: how much farther they have to swing with thin linings, notch: what one tooth of the star wheel makes up for
               swing=dict(front=[x(-94), x(32.5)], rear=[x(-94), x(-32.5)], rest=1.25, worn=1.5, notch=.15, thin=.0205), strut=dict(y=x(CZ), x=x(M_), teeth=16), lever=dict(at=[x(y1), x(z1)], arm=x(y1 - CZ)), adjust=dict(at=[x(B.PA[1]), x(B.PA[0])], arm=x(CZ - B.PA[1])), cable=dict(ends=[x(86), x(-73)], y=x(-56.6)), cylinder=dict(at=[x(M_), x(CY)], r=.111, half=.08, y=x(CY)),
               moves=dict(front=['br_shoe_f', 'br_adjust_spring'], rear=['br_shoe_r', 'br_reaction', 'br_c_washers'], linings=['br_lining_f', 'br_lining_r'], lever=['br_lever'], strutF=['br_strut_f'], star=['br_star'], strutR=['br_strut_r'], adjust=['br_adjust_lever'], pistonF=['br_piston_f', 'br_cup_f'], pistonR=['br_piston_r', 'br_cup_r'], boots=['br_boot_f', 'br_boot_r'], cable=['br_cable'], spring=['br_spring'], coil=['br_cyl_spring']),
               glow=dict(node='br_drum', mat='drum'),
               cut={'iron': ['br_drum', 'br_cylinder', 'br_axle'], 'steel': ['br_gasket', 'br_hub', 'br_case', 'br_bearing', 'br_piston_f', 'br_piston_r'], 'rubber': ['br_seal', 'br_cup_f', 'br_cup_r'], 'boot': ['br_boot_f', 'br_boot_r']}, clear=[['br_drum', 'br_gasket'], ['br_hub', 'br_case', 'br_cylinder', 'br_boot_f', 'br_boot_r'], ['br_shoe_r', 'br_reaction']],
               apart={k: [round(v / 100, 3) for v in q[:3]] + list(q[3:]) for k, q in go.items()}, flow=dict(fluid=dict(hue=RED, cold=BLUE, size=.045, gap=.15, pace=0, lines=[dict(p=h(q), by=b_, hue=u_) for q in fl for b_, u_ in (('free', BLUE), ('press', RED))]), hand=dict(hue=0xffc400, size=.05, gap=.16, pace=0, lines=[dict(p=h(q), by='hand') for q in hand]), drag=dict(hue=0xffc400, size=.06, gap=.22, pace=2.2, lines=[dict(p=smooth(q, 3), by='wheel') for q in drag]), leak=dict(hue=0xffc400, size=.036, gap=.15, pace=0, lines=[dict(p=h(q), by='leak') for q in leak]))); seal(P, RIG); return SimpleNamespace(P=P, KIT=Parts(), RIG=RIG)


FRONT, REAR = front_(), rear_()
if __name__ == '__main__':
    for n, u in (('front', FRONT), ('rear', REAR)): print(n, u.P.tris(), {k: sum(len(m.f) for m in v) for k, v in u.P.items()})
