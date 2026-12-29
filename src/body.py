"""The outside: painted panels on shared surfaces, so that they meet with even gaps. Driver's side is made, the other one is its mirror image."""
from geo import *
from dims import *
import sdf
from scipy.interpolate import PchipInterpolator as Pch

P = Parts()
def mir(p): return shapely.affinity.scale(p, -1, 1, origin=(0, 0))
def rp(pts, r=10, k=5, sym=False):
    p = Polygon(pts) if not hasattr(pts, 'geom_type') else pts
    if sym: p = p.union(mir(p)).buffer(.3).buffer(-.3)
    return p.buffer(-r, k).buffer(2 * r, k).buffer(-r, k)
def rs(pts, r=10, k=5): return rp(pts, r, k, True)
def I1(x, y): f = Pch(x, y, extrapolate=True); return lambda t: f(np.clip(t, x[0], x[-1]))
def lip(a, b, k): return .5 * (a + b - np.sqrt((a - b) ** 2 + k * k))    # soft minimum
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
G = 2.6    # half a panel gap

# ---------------------------------------------------------------- the side of the body: half width at a height
_w = I1([470, 500, 560, 650, 760, 822, 838, 900, 1000, 1100, 1180, 1240, 1285, 1318], [872, 896, 918, 933, 940, 942.5, 942, 936, 933, 929, 921, 907, 882, 842])
_plan = I1([-4840, -4700, -4400, -3300, -2000, -700, 0, 380], [-26, -12, -3, 0, 0, 0, 0, -4])
def bulge(y, z, z0): # the arches stand out a little over the wheels
    return 13 * np.exp(-np.maximum(0, np.hypot((z - z0) / 560, (y - 520) / 520) - .82) ** 2 / .06) * sm((y - 480) / 200)
def side_x(y, z): return _w(y) + _plan(z) + bulge(y, z, 0) * (z < 700) + bulge(y, z, ZR)
yh = I1([-560, -513, -300, -20, 200, 441, 560, 704, 760], [1318, 1312, 1306, 1292, 1277, 1254, 1228, 1170, 1140])   # hood along its middle
xh = I1([-560, -400, 0, 200, 330, 420, 520, 640], [752, 748, 738, 722, 704, 682, 650, 604])        # where the hood meets the fender
def edge_y(z): return yh(z) - 34 - 10 * sm((z - 100) / 400)
def fender_s(q): # (z, u): u is the height up to the shoulder, then runs over it to the hood
    z, u = q[:, 0], q[:, 1]; ye, xe = edge_y(z), xh(z); ys = ye - 78; L = 175; t = np.clip((u - ys) / L, 0, 1.25); x0 = side_x(ys, z); low = u <= ys
    x = np.where(low, side_x(np.minimum(u, ys), z), x0 - (x0 - xe) * (1 - np.cos(np.minimum(t, 1) * pi / 2)) - np.maximum(t - 1, 0) * L); y = np.where(low, u, ys + (ye - ys) * np.sin(np.minimum(t, 1) * pi / 2)); return np.column_stack([x, y, z])
side_s = lambda q: np.column_stack([side_x(q[:, 1], q[:, 0]), q[:, 1], q[:, 0]])
def glass_x(y, z, d=0): t = (y - 1312) / 430; return 826 - 168 * t - 14 * (1 - (2 * t - 1) ** 2) * -1 - 10 * ((z + 1700) / 1000) ** 2 - d
glass_s = lambda d=0: (lambda q: np.column_stack([glass_x(q[:, 1], q[:, 0], d), q[:, 1], q[:, 0]]))
# ---------------------------------------------------------------- the nose: s runs from the middle along the front and round the corner
def nose(zc, X1=946, ze=380, p=3.1):
    """surface (s, y) -> 3D; zc(y) = how far forward the middle is"""
    th = np.linspace(0, pi / 2, 400); a = np.sin(th) ** (2 / p); b = np.cos(th) ** (2 / p)
    x = X1 * a; z = b * 508; s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(z)))])
    def f(q):
        S, y = np.abs(q[:, 0]), q[:, 1]; k = np.interp(S, s, a); m = np.interp(S, s, b); over = np.maximum(0, S - s[-1]); X = side_x(y, np.full(len(y), 380.)); return np.column_stack([np.sign(q[:, 0] + 1e-9) * X * k, y, ze + (zc(y) - ze) * m - over])
    f.L = s[-1]; f.s_of_x = lambda x_: np.interp(x_ / X1, a, s); return f
N1 = nose(I1([420, 480, 540, 590, 625, 700, 770, 806, 836, 880, 950, 1012], [770, 806, 850, 876, 886, 888, 886, 872, 846, 832, 820, 806]))
N2 = nose(I1([780, 850, 950, 1050, 1100, 1140, 1180], [828, 822, 809, 794, 782, 762, 726]))
sx = N1.s_of_x; SE = N1.L                              # s where the nose becomes the side, at z = 380
_hx = I1([sx(470), sx(560), 720, 860, 1000, 1110, SE], [466, 552, 618, 648, 668, 682, float(xh(380))]); _hz = I1([sx(470), sx(560), 720, 860, 1000, 1110, SE], [724, 712, 676, 610, 526, 450, 380])
def hood_line(S): return np.where(S < SE, _hx(S), xh(380 + SE - S)), np.where(S < SE, _hz(S), 380 + SE - S)
def corner_h(S): X, Z = hood_line(S); ye = edge_y(Z); d = np.interp(S, [sx(470), 700, 1000, SE], [40, 46, 66, 78]); return X, Z, ye, ye - d
CL = 175
def corner(q):
    """(s, u): below the shoulder the nose or the side, above it round to the hood's edge at u = shoulder + 175"""
    S, u = np.maximum(q[:, 0], 0), q[:, 1]; X, Z, ye, ys = corner_h(S); t = np.clip((u - ys) / CL, 0, 1.2); lo = np.minimum(u, ys); bx, bz = np.empty(len(S)), np.empty(len(S)); n = S < SE; p = N2(np.column_stack([S, lo])); w = np.column_stack([side_x(lo, 380 + SE - S), lo, 380 + SE - S]); base = np.where(n[:, None], p, w); c = 1 - np.cos(np.minimum(t, 1) * pi / 2); e = np.maximum(t - 1, 0) * CL; dx, dz = X - base[:, 0], Z - base[:, 2]; y = np.where(u <= ys, u, ys + (ye - ys) * np.sin(np.minimum(t, 1) * pi / 2)); return np.column_stack([base[:, 0] + dx * c - e, y, base[:, 2] + dz * c])
def u_at(S, y): X, Z, ye, ys = corner_h(np.atleast_1d(np.asarray(S, float))); r = np.clip((y - ys) / (ye - ys), 0, 1); return np.where(y <= ys, y, ys + CL * np.arcsin(r) * 2 / pi)
def u_edge(S): return corner_h(np.atleast_1d(np.asarray(S, float)))[3] + CL


def add(name, *ms, twin=True):
    P.put(name, *ms)
    if twin: P[name + '_r'] = [m.mirror() for m in P[name]]


def both(poly_, fn, *a, **k):
    """a panel across the middle: the outline is given for the driver's half and mirrored"""
    g = poly_.union(mir(poly_)); return panel(g.buffer(9, 6).buffer(-9, 6) if g.geom_type != 'Polygon' or poly_.bounds[0] > -8 else g, fn, *a, **k)


soft = lambda p, r: Polygon(p).buffer(-r, 10).buffer(r, 10)
ARCH_F = soft([(-540, 300), (-505, 560), (-452, 720), (-318, 890), (-190, 918), (180, 918), (306, 890), (440, 720), (490, 560), (524, 300)], 90)
ARCH_R = shapely.affinity.translate(soft([(-520, 300), (-488, 560), (-436, 720), (-306, 890), (-180, 918), (190, 918), (316, 890), (448, 720), (496, 560), (528, 300)], 90), ZR, 0)
FL_F, FL_R = ARCH_F.buffer(92, 12), ARCH_R.buffer(92, 12)
hood_edge_u = lambda z: edge_y(z) - 78 + 175


def fenders():
    zs_ = lambda z: SE + 380 - z; ss = np.linspace(700, zs_(-560), 44); top = [(q, float(u_edge(q)[0]) - G) for q in ss]; lamp_top = [(q, float(u_at(q, 1158 - 6 * (1000 - q) / 300 * (q < 1000))[0]) + 2 * G) for q in np.linspace(1240, 716, 16)]
    A1 = shapely.affinity.affine_transform(ARCH_F, [-1, 0, 0, 1, SE + 380, 0]); g = Polygon([(zs_(-592 + G), 505), (zs_(-592 + G), 900), (zs_(-600 + G), 1240), (zs_(-606 + G), float(u_edge(zs_(-560))[0]))] + top[::-1] + lamp_top[::-1] + [(1262, 1150), (1268, 1090), (1244, 990), (zs_(300), 962), (zs_(300), 505)]).buffer(0); g = g.difference(A1.buffer(30)); g = max(g.geoms, key=lambda a: a.area) if hasattr(g, 'geoms') else g
    add('fender', *panel(g, corner, (26, 20), 3, 14, 'paint', turn=1))
    # black flares
    def flare(name, A_, F_, clip, fn):
        g = F_.difference(A_).intersection(clip); c = lambda q: shapely.distance(A_, shapely.points(q)); add(name, *panel(g, lambda q: fn(q) + np.column_stack([5 + 13 * np.sin(np.clip(c(q) / 92, 0, 1) * pi) ** .7, 0 * q[:, 0], 0 * q[:, 0]]), 17, 4, 16, 'overfender', turn=-1), *panel(A_.buffer(3).difference(A_.buffer(-30)).intersection(clip), lambda q: fn(q) - A(10, 0, 0) - np.column_stack([c(q) * 0, 0 * q[:, 0], 0 * q[:, 0]]), 26, 0, 0, 'overfender', turn=-1) if False else [])
    flare('over_fender_front', ARCH_F, FL_F, sbox(-592 + G, 512, 1000, 1300), side_s); flare('over_fender_rear', ARCH_R, FL_R, sbox(ZR - 900, 532, ZR + 900, 1300), side_s)
    # liners in the wheel wells
    for n, z0, r in (('fender_liner_front', 0, 470), ('fender_liner_rear', ZR, 470)):
        t = np.radians(np.linspace(-12, 192, 30)); pts = np.stack([np.zeros(30), WY + 12 + r * np.sin(t) * 1.17, z0 + r * np.cos(t) * 1.02], 1); v = np.concatenate([pts + A(x, 0, 0) for x in (650, 740, 830, 918)]); f = grid_faces(4, 30); add(n, M(v, f, 'black_trim', 50), M(v + A(0, 2, 0), f[:, ::-1], 'black_trim', 50))
        if n.endswith('front'): add(n, *[q for s in (0, 1) for q in panel(Polygon([(-440, 480), (-470, 700), (-300, 900), (-120, 960), (-130, 640), (-240, 520)]), lambda q, s=s: np.column_stack([np.full(len(q), 652. + s * 2), q[:, 1], q[:, 0]]), 50, 0, 0, 'black_trim', turn=(1 if s == 0 else -1))])
    for n, z0, y0 in (('mud_guard_front', -556, 512), ('mud_guard_rear', ZR - 540, 540)): add(n, front(rp([(748, y0 + 60), (930, y0 + 60), (934, y0 - 20), (918, y0 - 160), (756, y0 - 160)], 12), z0 - 4, z0, mat='black_trim', b=1))


def hood():
    S0 = sx(470); f_ = [(x, 748 - 24 * (x / 466) ** 2) for x in np.linspace(0, 440, 8)]; g = Polygon([(-1, -556), (0, -556), (float(xh(-556)) - G, -520)] + [(float(xh(z)) - G, z) for z in np.linspace(-500, 380, 22)] + [(float(hood_line(np.array([q]))[0][0]) - G * .8, float(hood_line(np.array([q]))[1][0]) - G) for q in np.linspace(SE - 10, S0 + 20, 26)] + f_[::-1] + [(-1, 748)]).buffer(-5).buffer(5)
    _k = np.array([hood_line(np.array([q])) for q in np.linspace(SE, S0, 40)])[:, :, 0]; xe_ = I1(np.concatenate([[-560, -300, 0, 200], _k[:, 1], [735, 760]]), np.concatenate([xh(np.array([-560, -300, 0, 200])), _k[:, 0], [440, 400]]))
    def top(q): # crown, with a raised middle between two creases
        x, z = q[:, 0], q[:, 1]; a = np.abs(x); xe = xe_(z); ye = edge_y(z); yc = yh(z) - 6; k = np.clip(a / xe, 0, 1.05); y = yc - (yc - ye) * (k ** 2.6); cr = 455 - 70 * np.clip((z + 100) / 800, 0, 1); y = y + 9 * (1 - sm((a - cr + 26) / 52)) * sm((740 - z) / 160) - 3; nose_ = np.maximum(0, z - 690); return np.column_stack([x, y - nose_ ** 2 / 190, z])
    P.put('hood', *both(g, top, (30, 26), 4, 14, 'paint', turn=-1)); inner = g.buffer(-24); under = lambda q: top(q) - A(0, 14, 0)
    P.put('hood', *both(inner, under, 60, 0, 0, 'paint_in', turn=1)); ribs = [Polygon([(20, -500), (300, -500), (300, -440), (20, -440)]), Polygon([(560, -480), (640, -480), (600, 380), (520, 380)]), Polygon([(20, 560), (420, 560), (420, 630), (20, 630)]), Polygon([(20, -40), (560, -40), (560, 20), (20, 20)]), Polygon([(180, -440), (240, -440), (430, 560), (370, 560)])]; P.put('hood', *both(rs(unary_union(ribs).buffer(8), 14), lambda q: under(q) - A(0, 12, 0), 60, 6, 12, 'paint_in', turn=1)); P.put('hood_insulation', *both(rs([(0, -420), (520, -420), (480, 400), (0, 470)], 40), lambda q: under(q) - A(0, 5, 0), 70, 3, 5, 'foam', turn=1))
    P.put('hood', tube([(0, 1150, 700), (0, 1112, 716), (0, 1112, 740), (0, 1150, 744)], 5, 10, 'zinc'))   # striker
    add('hood_hinge', rbox((690, 1268, -500), (7, 46, 90), 2, 1, 'paint_in'), rbox((700, 1240, -520), (6, 70, 50), 2, 1, 'paint_in'), bolt((680, 1266, -480), (-1, 0, 0), 12), bolt((680, 1266, -520), (-1, 0, 0), 12)); P.put('hood_prop', tube(bend([(600, 1112, 650), (600, 1122, 640), (-240, 1108, 668), (-262, 1096, 668)], 12), 4.4, 10, 'zinc'), rbox((-120, 1111, 664), (120, 13, 13), 4, 2, 'black_plastic'))


def nose_parts():
    # bumper: painted cover with a dark lower mouth and lamp pockets
    E_ = SE + 78; out = Polygon([(0, 803), (sx(466), 803), (sx(541), 876), (sx(560), 950), (sx(576), 953), (sx(612), 961), (sx(690), 987), (900, 979), (1130, 973), (1238, 996), (E_, 958), (E_, 560), (1180, 520), (900, 470), (0, 470)]); mouth = rs([(0, 640), (500, 640), (560, 612), (590, 520), (560, 440), (0, 440)], 16); lamp = rp([(640, 806), (800, 816), (838, 760), (822, 668), (690, 640), (640, 690)], 18); s0 = ARCH_F.buffer(14)
    # the wheel opening cut into the corner, in s
    L = N1.L; arch = shapely.affinity.affine_transform(s0, [-1, 0, 0, 1, L + 380, 0]); g = out.difference(arch).difference(mouth); g = g.difference(lamp); g = max(g.geoms, key=lambda a: a.area) if hasattr(g, 'geoms') else g
    P.put('front_bumper', *both(g, N1, 26, 4, 30, 'paint', turn=1)); back = lambda d: (lambda q: N1(q) - A(0, 0, d))
    P.put('lower_grille', *both(mouth.buffer(8), back(40), 40, 0, 0, 'black_trim', turn=1)); P.put('lower_grille', *[bar(N1(np.array([[-sx(490), y]]))[0] - A(0, 0, 26), N1(np.array([[0., y]]))[0] - A(0, 0, 26), 12, 9, 3, 'black_trim') for y in (520, 556, 592)], *[bar(N1(np.array([[0., y]]))[0] - A(0, 0, 26), N1(np.array([[sx(490), y]]))[0] - A(0, 0, 26), 12, 9, 3, 'black_trim') for y in (520, 556, 592)])
    P.put('air_dam', *both(rs([(0, 482), (880, 482), (1010, 500), (980, 420), (860, 372), (560, 352), (0, 352)], 14), lambda q: N1(q) - np.column_stack([0 * q[:, 0], 0 * q[:, 0], 34 + (482 - q[:, 1]) * .5]), 36, 4, 20, 'black_trim', turn=1))
    fg = lambda d: (lambda q: N1(q) - unit(A(.35, 0, 1)) * d); add('fog_lamp', *panel(lamp.buffer(-1), fg(26), 26, 2, 4, 'black_trim', turn=1), *panel(lamp.buffer(2).difference(lamp.buffer(-9)), fg(4), 16, 3, 24, 'black_trim', turn=1)); c = N1(np.array([[738., 730.]]))[0]; d = unit(A(.35, 0, 1)); add('fog_lamp', lathe([(0, 0), (44, 0), (52, 6), (52, 22), (47, 24), (47, 14), (0, 12)], c - d * 24, d, 40, 'black_gloss'), lathe([(0, 11), (45, 11), (45, 20), (30, 25), (0, 27)], c - d * 24, d, 36, 'lens'), lathe([(0, 1), (30, 6), (44, 14)], c - d * 24, d, 36, 'reflector'), *[bar(N1(np.array([[660., y]]))[0] - d * 18, N1(np.array([[690., y - 4]]))[0] - d * 18, 5, 6, 1.5, 'black_trim') for y in (690, 720, 750)])
    # grille: hexagon in a frame, dark bars inside
    hexg = rs([(0, 1150), (400, 1138), (sx(486), 1120), (sx(556), 960), (sx(540), 880), (sx(470), 806), (0, 806)], 14); wide = 46; opening = rs([(0, 1112), (380, 1100), (sx(448), 1084), (sx(505), 955), (sx(492), 896), (sx(438), 846), (0, 846)], 12)
    P.put('grille_frame', *both(hexg.buffer(-1).difference(opening), lambda q: N2(q) + A(0, 0, 12), 20, 6, 34, 'gray_trim', turn=1)); P.put('grille', *both(opening.buffer(6), lambda q: N2(q) - A(0, 0, 34), 50, 0, 0, 'dark', turn=1))
    full = opening
    for y in np.arange(866, 1110, 33):
        seg = full.buffer(5).intersection(LineString([(-900, y), (900, y)])); 
        if seg.is_empty: continue
        a, b = seg.bounds[0], seg.bounds[2]; q = N2(np.column_stack([np.linspace(a, b, 15), np.full(15, y)])) - A(0, 0, 13); P.put('grille', sweep(q, rrect(12, 15, 3, 2), 'black_gloss', up=(0, 1, 0), fixed=True))
    for s in (-330, -220, -110, 110, 220, 330): 
        seg = full.buffer(4).intersection(LineString([(s, 700), (s, 1300)])); a, b = seg.bounds[1], seg.bounds[3]; q = N2(np.column_stack([np.full(6, s), np.linspace(a, b, 6)])) - A(0, 0, 17); P.put('grille', sweep(q, rrect(9, 12, 2, 1), 'black_gloss', up=(0, 0, 1), fixed=True))
    P.put('grille', *both(rs([(0, 1010), (120, 1010), (150, 975), (120, 940), (0, 940)], 10), lambda q: N2(q) - A(0, 0, 2), 24, 4, 14, 'black_gloss', turn=1))   # plain badge plate
    # headlights
    tp = lambda q, y: (q, float(u_at(q, y)[0])); lampg = rp([tp(sx(498), 1116), tp(sx(560), 1122)] + [tp(q, 1158 - 6 * (1000 - q) / 300 * (q < 1000)) for q in np.linspace(700, 1240, 12)] + [(1262, 1144), (1266, 1090), (1240, 1006), (1130, 978), (900, 984), (sx(690), 992), (sx(610), 966), (sx(566), 958)], 9); add('headlight', *panel(lampg.buffer(-G), corner, 22, 5, 12, 'lens', turn=1)); inn = lambda d: (lambda q: corner(q) - np.column_stack([.45 * d * sm((q[:, 0] - 500) / 500), 0 * q[:, 0], d * (1 - .5 * sm((q[:, 0] - 700) / 500))])); add('headlight', *panel(lampg.buffer(-3), inn(52), 60, 0, 0, 'black_gloss', turn=1), *panel(lampg.buffer(-G).difference(lampg.buffer(-15)), inn(11), 24, 0, 0, 'black_gloss', turn=1), *panel(rp([(sx(626), 1006), (sx(690), 1012), (900, 1004), (1120, 1000), (1120, 1013), (900, 1018), (sx(690), 1026), (sx(626), 1019)], 5), inn(16), 20, 2, 6, 'led', turn=1), *panel(rp([(1150, 1010), (1226, 1018), (1244, 1100), (1244, 1140), (1160, 1140)], 9), inn(17), 24, 2, 6, 'lens_amber', turn=1))
    for s, y, r in ((sx(690), 1074, 40), (sx(786), 1080, 36)): c = N2(np.array([[s, y]]))[0]; d = unit(A(.18, 0, 1)); add('headlight', lathe([(r - 4, 8), (r + 4, 11), (r + 4, 0), (r - 10, -14), (0, -18)], c - d * 44, d, 40, 'gray_trim'), ball(c - d * 48, r * .72, 24, 'lens'), lathe([(r * .7, 0), (r * .9, 4), (r * .9, -14)], c - d * 32, d, 36, 'chrome'))
    # plate that closes the space between hood, lamps and grille
    P.put('front_bumper', *both(Polygon([(0, 1150), (400, 1138), (sx(470), 1122), (sx(470), 1140), (0, 1160)]), lambda q: N2(q) - A(0, 0, 14), 40, 0, 0, 'black_trim', turn=1))


def greenhouse():
    # windshield: x across, t up the glass
    def ws(d=0):
        def f(q): x, t = q[:, 0], q[:, 1]; y = 1300 + 452 * t - 26 * (np.abs(x) / 700) ** 2 * t; z = -566 - 412 * t - 270 * t ** 2 - (np.abs(x) / 790) ** 2.2 * (78 - 10 * t); return np.column_stack([x, y - d * .8, z - d * .45])
        return f
    g = Polygon([(0, 0), (700, .02), (600, 1.0), (0, 1.0)]); S = lambda p, k=1: shapely.affinity.scale(p, 1, 1, origin=(0, 0))
    un = lambda f: (lambda q: f(np.column_stack([q[:, 0], q[:, 1] / 700]))); W = un(ws()); W1 = un(ws(6)); w7 = rs([(0, 0), (796, 24), (640, 700), (0, 700)], 20); P.put('windshield', *both(w7.buffer(-4), W, 60, 3, 5, 'glass', turn=1)); P.put('windshield_band', *both(w7.buffer(-5).difference(rs([(0, 52), (728, 72), (590, 662), (120, 662), (96, 612), (0, 612)], 12)), lambda q: W1(q) + A(0, 2, 1), 40, 0, 0, 'black_gloss', turn=1))
    # roof
    yr = I1([-2680, -2619, -2400, -2191, -1900, -1665, -1450, -1290, -1230], [1728, 1757, 1782, 1794, 1801, 1800, 1788, 1764, 1748]); xr = I1([-2680, -2500, -1900, -1400, -1230], [596, 606, 612, 606, 596]); roof = lambda q: np.column_stack([q[:, 0], yr(q[:, 1]) - 34 * (np.abs(q[:, 0]) / 620) ** 2.4 - 3.5 * (1 - sm((np.abs(np.abs(q[:, 0]) - 250) - 60) / 26)) * sm((q[:, 1] + 2560) / 80) * sm((-1420 - q[:, 1]) / 80), q[:, 1]])
    zf = lambda x: -1256 - 68 * (x / 790) ** 2.2; g = Polygon([(0, -1262)] + [(x, zf(x)) for x in np.linspace(60, 592, 10)] + [(float(xr(z)), z) for z in np.linspace(-1400, -2560, 10)] + [(560, -2652), (0, -2660)]); P.put('roof', *both(rs(g, 8).buffer(-1), roof, (44, 40), 4, 16, 'paint', turn=-1)); add('roof_strip', sweep(np.array([roof(np.array([[float(xr(z)) + 2, z]]))[0] + A(1, 1, 0) for z in np.linspace(-1352, -2600, 26)]), rrect(13, 9, 3, 1), 'black_trim', up=(0, 1, 0), fixed=True))
    # frame of the cab side above the belt, with the door openings
    sil = Polygon([(-600, 1302), (-642, 1340), (-1012, 1650), (-1130, 1712), (-1290, 1746), (-1480, 1764), (-2200, 1768), (-2500, 1752), (-2650, 1722), (-2700, 1560), (-2748, 1302)]); D1 = rp([(-690, 1296), (-1080, 1628), (-1180, 1686), (-1320, 1712), (-1702, 1718), (-1702, 1280), (-690, 1280)], 6); D2 = rp([(-1708, 1280), (-1708, 1718), (-2260, 1712), (-2390, 1680), (-2482, 1500), (-2520, 1280)], 6); gf = glass_s()
    def rail(q): p = gf(q); k = sm((q[:, 1] - 1700) / 75); p[:, 0] -= 34 * k ** 1.6; return p
    side_f = sil.difference(D1.buffer(G * 2)).difference(D2.buffer(G * 2)); add('cab_side', *panel(side_f, rail, 24, 3, 26, 'paint', turn=-1))
    W1_ = rp([(-862, 1330), (-1150, 1604), (-1232, 1656), (-1340, 1676), (-1640, 1680), (-1640, 1306), (-880, 1306)], 9); W2_ = rp([(-1770, 1306), (-1770, 1680), (-2230, 1674), (-2330, 1650), (-2412, 1480), (-2432, 1306)], 9)
    zb = np.array([-1702, -1602]); 
    def door(name, D_, W_, low, bp):
        add(name, *panel(D_.difference(W_), rail, 24, 3, 24, 'paint', turn=-1)); add(name, *panel(rp(low, 9), side_s, (34, 22), 3, 20, 'paint', turn=-1)); add(name, *panel(bp, lambda q: rail(q) + A(1.2, 0, 0), 40, .6, 1.4, 'black_gloss', turn=-1)); add(name + '_trim', *panel(rp(low, 9).buffer(-22), lambda q: side_s(q) * [0, 1, 1] + np.column_stack([782 - 26 * sm((900 - q[:, 1]) / 200), 0 * q[:, 0], 0 * q[:, 0]]), 60, 10, 30, 'dash', turn=1)); b = low[0:0]
        z0, z1 = Polygon(low).bounds[0] + 8, Polygon(low).bounds[2] - 8; zz = np.linspace(z0, z1, 14); add(name + '_belt', sweep(np.stack([glass_x(np.full(14, 1300.), zz) + 8, np.full(14, 1300.), zz], 1), rrect(11, 20, 3, 1), 'black_trim', up=(0, 1, 0), fixed=True)); add(name + '_inner_belt', sweep(np.stack([glass_x(np.full(14, 1296.), zz) - 22, np.full(14, 1292.), zz], 1), rrect(26, 22, 6, 1), 'dash', up=(0, 1, 0), fixed=True))
    low1 = [(-606 - G, 1290), (-600 - G, 1200), (-592 - G, 900), (-594 - G, 565), (-612, 549), (-1690, 549), (-1702 + G, 560), (-1702 + G, 1290)]; low2 = [(-1708 - G, 1290), (-1708 - G, 560), (-1722, 549), (-2480, 549), (-2512, 570), (-2546, 700), (-2556, 900), (-2548, 1100), (-2524, 1290)]
    door('door_front', D1, W1_, low1, Polygon([(-1640, 1309), (-1700, 1309), (-1700, 1690), (-1640, 1690)])); door('door_rear', D2, W2_, low2, Polygon([(-1710, 1309), (-1770, 1309), (-1770, 1690), (-1710, 1690)]))
    add('door_front', *panel(rp([(-706, 1312), (-862, 1322), (-862, 1330), (-900, 1372), (-776, 1372)], 4), lambda q: rail(q) + A(1.4, 0, 0), 30, .6, 1.4, 'black_trim', turn=-1)); add('window_front', *panel(W1_.buffer(7), glass_s(7), 60, 1, 3, 'glass_dark', turn=-1)); add('window_rear', *panel(W2_.buffer(7), glass_s(7), 60, 1, 3, 'glass_dark', turn=-1)); add('door_rear', bar(rail(np.array([[-2262., 1306]]))[0] - A(2, 0, 0), rail(np.array([[-2262., 1674]]))[0] - A(2, 0, 0), 16, 10, 2, 'black_trim'))
    # handles
    for n, z in (('door_front', -1560), ('door_rear', -2400)):
        y = 1118; h = [side_s(np.array([[z + d, y + e]]))[0] + A(o, 0, 0) for d, e, o in ((108, 0, 4), (84, 1, 30), (0, 2, 38), (-70, 1, 32), (-92, 0, 6))]; add(n + '_handle', sweep(spline(h, 6), rrect(17, 27, 7, 3), 'paint', up=(0, 1, 0), fixed=True)); add(n + '_handle', *panel(rp([(z - 104, y - 26), (z + 116, y - 26), (z + 116, y + 28), (z - 104, y + 28)], 20), lambda q: side_s(q) + np.column_stack([1.5 - 15 * np.exp(-(((q[:, 0] - z) / 70) ** 2 + ((q[:, 1] - y) / 20) ** 2) ** 2), 0 * q[:, 0], 0 * q[:, 0]]), 13, .8, 1.6, 'paint', turn=-1))
        if z == -1560: p = side_s(np.array([[z - 86., y]]))[0]; add(n + '_handle', cyl(p + A(0, 0, 0), p + A(33, 0, 0), 9, 1, 20, 'chrome'))
    # sills, rear wall and window
    add('sill', *panel(rp([(-596, 541), (-2560, 541), (-2730, 541), (-2730, 500), (-600, 500)], 8), side_s, (90, 14), 4, 60, 'paint', turn=-1)); quarter = Polygon([(-2560 - G, 541), (-2560 - G, 700), (-2562 - G, 900), (-2556 - G, 1100), (-2532 - G, 1290), (-2532 - G, 1300), (-2749, 1300), (-2745, 541)]); add('cab_side', *panel(rp(quarter, 6), side_s, (34, 24), 3, 26, 'paint', turn=-1)); add('cab_side', *panel(rp([(-596, 1296), (-606, 1296), (-606, 1300), (-560, 1318), (-560, 1296)], 1), rail, 20, 0, 0, 'paint', turn=-1) if False else [])
    bk = lambda d=0: (lambda q: np.column_stack([q[:, 0], q[:, 1], np.interp(q[:, 1], [500, 1312, 1560, 1717, 1760], [-2738, -2750, -2704, -2672, -2650]) + 34 * (np.abs(q[:, 0]) / 760) ** 3 + d])); rw = rs([(0, 1330), (590, 1330), (606, 1350), (560, 1650), (540, 1664), (0, 1672)], 14); wall = Polygon([(0, 520), (800, 520), (846, 700), (850, 1230), (818, 1300), (784, 1420), (650, 1690), (600, 1722), (0, 1742)]); P.put('cab_back', *both(rs(wall, 10).difference(rw), bk(), 50, 4, 24, 'paint', turn=-1)); P.put('rear_window', *both(rw.buffer(6), bk(8), 80, 2, 4, 'glass_dark', turn=-1)); P.put('cab_back', *[bar(bk(-1)(np.array([[s * 212., 1334]]))[0], bk(-1)(np.array([[s * 212., 1668]]))[0], 14, 10, 2, 'black_trim') for s in (1, -1)]); P.put('high_brake_lamp', *both(rs([(0, 1688), (150, 1686), (150, 1710), (0, 1712)], 5), bk(-5), 40, 3, 8, 'lens_red', turn=-1))
    # mirrors
    c = A(985, 1350, -812); m = sdf.U(26, sdf.box(c + A(0, 0, -22), (196, 158, 64), 30), sdf.box(c + A(-10, -2, 16), (150, 118, 96), 46)); add('mirror', sdf.skin(sdf.D(2, m, sdf.box(c + A(0, 0, -72), (300, 300, 50), 1)), 5, 4600, 'paint', 60)); fr = rp([(c[0] - 96, c[1] - 76), (c[0] + 95, c[1] - 74), (c[0] + 95, c[1] + 74), (c[0] - 94, c[1] + 76)], 28); add('mirror', *panel(fr, lambda q: np.column_stack([q[:, 0], q[:, 1], np.full(len(q), c[2] - 50)]), 40, 4, 16, 'black_trim', turn=-1), *panel(fr.buffer(-10), lambda q: np.column_stack([q[:, 0], q[:, 1], np.full(len(q), c[2] - 52)]), 60, 1, 1.5, 'mirror', turn=-1)); add('mirror', sdf.skin(sdf.U(14, sdf.path([(812, 1326, -770), (870, 1318, -782), (930, 1318, -796)], [24, 20, 24])), 5, 1200, 'black_trim', 50), rbox((c[0] + 60, 1330, c[2] + 72), (70, 10, 12), 4, 1, 'lens_amber') if False else ball(c, 1, 4, 'black_trim'))
    # wipers and aerial
    for x0, x1, s in ((560, -40, 1), (-60, -560, 1)): a = W(np.array([[x0 * .98, 16.]]))[0] + A(0, 8, 6); b = W(np.array([[(x0 + x1) / 2, 74.]]))[0] + A(0, 12, 10); P.put('wipers', cyl(a - A(0, 10, 0), a + A(0, 10, 0), 11, 2, 16, 'black_trim'), bar(a, b, 9, 7, 2, 'black_trim'), sweep(np.array([W(np.array([[x0 - 40 + (x1 - x0) * t, 40. + 44 * t]]))[0] + A(0, 6, 5) for t in np.linspace(0, 1, 9)]), rrect(7, 11, 2, 1), 'black_trim', up=(0, 1, 0), fixed=True))
    P.put('antenna', lathe([(0, 0), (30, 0), (26, 10), (10, 16), (6, 26), (0, 26)], (0, 1748, -2560) + A(0, 14, 0), (0, 1, 0), 24, 'black_trim'), rbox((0, 1786, -2584), (26, 56, 110), 12, 3, 'paint', rot((1, 0, 0), -14)))


def bed():
    zf, zr = -2768, -4806; L = Polygon([(zf, 540), (zf, 1308), (zr + 14, 1296), (zr + 14, 1238), (zr + 104, 1236), (zr + 104, 868), (zr + 14, 862), (zr + 20, 600), (zr + 60, 566), (ZR - 560, 548)]); g = rp(L, 7).difference(ARCH_R.buffer(30)); g = g.difference(sbox(ZR - 440, 400, ZR + 440, 700)); g = max(g.geoms, key=lambda a: a.area) if hasattr(g, 'geoms') else g; fuel = Point(-3198, 1138).buffer(98, 16).intersection(sbox(-3290, 1046, -3106, 1230)); fuel = rp([(-3294, 1048), (-3102, 1048), (-3102, 1230), (-3294, 1230)], 40)
    P.put('bed_side', *panel(g.difference(fuel.buffer(G)), side_s, (36, 24), 3, 20, 'paint', turn=-1)); P.put('fuel_door', *panel(fuel, lambda q: side_s(q) - A(1, 0, 0), 30, 3, 10, 'paint', turn=-1)); P['bed_side_r'] = [m.mirror() for m in panel(g, side_s, (36, 24), 3, 20, 'paint', turn=-1)]
    # rails, inner walls, floor, wells
    top = np.array([(side_x(1306, np.array([z]))[0] - 42, 1310 - 13 * (z - zf) / (zr - zf), z) for z in np.linspace(zf + 4, zr + 20, 24)]); add('bed_rail', sweep(top, rrect(92, 22, 8, 2), 'black_trim', up=(0, 1, 0), fixed=True), sweep(np.array([(742, 1262, z) for z in (zf - 60, zr + 160)]), rrect(20, 40, 4, 1), 'steel_dark', up=(0, 1, 0)))
    w = lambda y, z: 722 + 0 * y; add('bed_wall', *panel(Polygon([(zf - 6, 826), (zr + 30, 826), (zr + 30, 1290), (zf - 6, 1300)]), lambda q: np.column_stack([726 + 10 * sm((q[:, 1] - 1080) / 60), q[:, 1], q[:, 0]]), (120, 40), 2, 4, 'bedliner', turn=1)); P.put('bed_floor', *panel(sbox(-728, zr + 20, 728, zf - 4), lambda q: np.column_stack([q[:, 0], np.full(len(q), 826.), q[:, 1]]), 120, 1, 4, 'bedliner', turn=-1), *[rbox((x, 829, (zf + zr) / 2), (52, 9, zf - zr - 60), 3, 1, 'bedliner') for x in np.linspace(-468, 468, 10)], *panel(sbox(-728, zr + 20, 728, zf - 4), lambda q: np.column_stack([q[:, 0], np.full(len(q), 806.), q[:, 1]]), 150, 1, 4, 'iron_dark', turn=1), *[rbox((0, 784, z), (1300, 40, 60), 6, 1, 'iron_dark') for z in (-2900, -3240, -3920, -4330, -4660)])
    P.put('bed_front', *panel(sbox(-728, 826, 728, 1296), lambda q: np.column_stack([q[:, 0], q[:, 1], np.full(len(q), zf - 8.)]), 80, 3, 10, 'bedliner', turn=-1), *panel(sbox(-880, 548, 880, 1300), lambda q: np.column_stack([q[:, 0], q[:, 1], np.full(len(q), zf + 1.)]), 120, 3, 10, 'paint', turn=1), rbox((0, 1306, zf - 16), (1500, 20, 52), 7, 2, 'black_trim')); ws = np.linspace(0, pi, 17); wv = [(ZR + 470 * math.cos(t) * (1 if True else 1), 830 + 205 * min(1, math.sin(t) * 1.5)) for t in ws]; add('bed_well', side(Polygon(wv).buffer(-14).buffer(14, 6), 527, 726, mat='bedliner', b=12))
    # tail lamps
    tl = rp([(zr + 101, 1233), (zr + 101, 871), (zr + 2, 866), (zr + 2, 1236)], 14); 
    def corner(q): z = q[:, 0]; t = np.clip((zr + 60 - z) / 70, 0, 1); p = side_s(np.column_stack([np.maximum(z, zr + 2), q[:, 1]])); p[:, 0] -= 26 * t ** 2; return p
    add('tail_lamp', *panel(tl, corner, 18, 4, 16, 'lens_red', turn=-1), *panel(rp([(zr + 90, 1030), (zr + 90, 960), (zr + 8, 960), (zr + 8, 1030)], 7), lambda q: corner(q) + A(1.4, 0, 0), 18, .8, 1.6, 'lens', turn=-1)); rf = rp([(750, 872), (892, 872), (904, 1000), (900, 1150), (884, 1232), (750, 1236)], 12); add('tail_lamp', *panel(rf, lambda q: np.column_stack([q[:, 0], q[:, 1], zr + 2 + 26 * (np.maximum(0, q[:, 0] - 750) / 150) ** 2.4]), 22, 4, 40, 'lens_red', turn=-1), *panel(rp([(762, 962), (880, 962), (880, 1030), (762, 1030)], 8), lambda q: np.column_stack([q[:, 0], q[:, 1], zr + .6 + 26 * (np.maximum(0, q[:, 0] - 750) / 150) ** 2.4]), 24, .8, 1.6, 'lens', turn=-1))
    # tailgate: pressed panel, handle with the camera, small spoiler edge
    tg = rs([(0, 1306), (742, 1306), (745, 1290), (745, 800), (738, 786), (0, 786)], 6)
    def gate(q): x, y = np.abs(q[:, 0]), q[:, 1]; z = zr - 4 + 10 * (x / 745) ** 4 + 7 * sm((1010 - y) / 40) * sm((y - 806) / 30) * sm((700 - x) / 40) - 16 * sm((y - 1250) / 50); return np.column_stack([q[:, 0], y, z])
    P.put('tailgate', *both(tg, gate, (44, 20), 4, 30, 'paint', turn=-1), *panel(sbox(-730, 800, 730, 1290), lambda q: np.column_stack([q[:, 0], q[:, 1], np.full(len(q), zr + 34.)]), 90, 3, 8, 'bedliner', turn=1), rbox((0, 1309, zr + 6), (1480, 12, 62), 5, 2, 'black_trim')); P.put('tailgate_handle', *both(rs([(0, 1236), (118, 1234), (124, 1160), (0, 1156)], 12), lambda q: gate(q) - A(0, 0, 3), 24, 4, 10, 'black_trim', turn=-1), rbox((0, 1212, zr - 18), (170, 34, 16), 7, 2, 'black_gloss'), cyl((0, 1172, zr - 8), (0, 1170, zr - 26), 11, 2, 20, 'black_gloss'), ball((0, 1170, zr - 25), 6, 12, 'screen'))
    # bumper with its step, plate and tow receiver
    rb = nose_r = lambda q: np.column_stack([q[:, 0], q[:, 1], -4878 + 90 * (np.abs(q[:, 0]) / 930) ** 3.2 + 26 * sm((640 - q[:, 1]) / 80)]); bp = rs([(0, 760), (905, 760), (924, 740), (916, 600), (880, 560), (420, 556), (360, 580), (0, 580)], 10); P.put('rear_bumper', *both(bp.difference(rs([(0, 600), (176, 600), (176, 724), (0, 724)], 8)), rb, 28, 6, 30, 'chrome', turn=-1)); P.put('rear_bumper', *both(rs([(0, 600), (180, 600), (180, 728), (0, 728)], 6), lambda q: rb(q) + A(0, 0, 20), 40, 0, 0, 'black_trim', turn=-1), *both(rs([(0, -4870), (330, -4866), (900, -4800), (905, -4730), (0, -4730)], 6), lambda q: np.column_stack([q[:, 0], np.full(len(q), 764.), q[:, 1]]), 60, 4, 16, 'black_trim', turn=-1), *[rbox((x, 767, -4796 - 40 * (1 - (abs(x) / 900) ** 2)), (8, 4, 70), 1.5, 0, 'black_trim') for x in np.linspace(-780, 780, 53)]); P.put('rear_bumper', *[rbox((s * 400, 640, -4780), (12, 90, 150), 4, 1, 'iron_dark') for s in (1, -1)]); P.put('license_plate', rbox((0, 662, -4862), (305, 152, 2.4), 1, 0, 'label_w'), *[bolt((s * 89, 722, -4863), (0, 0, -1), 6, 3) for s in (1, -1)])
    P.put('tow_hitch', bar((-470, 548, -4700), (470, 548, -4700), 62, 62, 8, 'iron_dark', n=2), bar((0, 530, -4690), (0, 530, -4868), 64, 64, 6, 'iron_dark', n=2), rbox((0, 530, -4869), (50, 50, 3), 3, 1, 'dark'), *[rbox((s * 420, 572, -4660), (12, 70, 160), 4, 1, 'iron_dark') for s in (1, -1)])


fenders(); hood(); nose_parts(); greenhouse(); bed()
if __name__ == '__main__':
    import sys
    import wheels
    Q = Parts({**wheels.P, **P})
    from pv import Shot, sheet
    print(P.tris(), 'tris'); S = Shot(Q)
    V = {'x1': [((4600, 2300, 5200), (0, 760, -1900)), ((6500, 1300, -1900), (0, 800, -1980)), ((900, 1300, 4600), (0, 850, 300)), ((-3600, 2500, -8200), (0, 800, -2700))], 'x2': [((2300, 1500, 2300), (500, 850, 300)), ((2600, 1500, -500), (780, 1050, -1500)), ((0, 5200, -600), (0, 900, -601)), ((0, 1250, -8200), (0, 900, -4800))]}
    for k in sys.argv[1:] or V: sheet([S.pic(v[0], v[1], size=(900, 640), ao=6, under=len(v) > 2) for v in V[k]], f'/tmp/{k}.jpg')
