"""Floor jack, stands, chocks and drain pans. They show only while a step uses them."""
from geo import *
from dims import *
import sdf, json

P = Parts()
ARM = 430
def jack(tag, z, y, d):
    """z, y: the lift point; d: +1 the jack comes from the front, -1 from the rear"""
    py, sy = 120, y - 42; a0 = math.asin((sy - py) / ARM); zp = z + d * ARM * math.cos(a0); T = lambda *p: A(p[0], p[1], zp + d * p[2])     # jack space: 0 at the arm's pivot, forward = towards the handle
    fr = []
    for s in (1, -1): fr += [side(rp_([(T(0, 0, z_)[2], y_) for z_, y_ in ((-520, 40), (-520, 66), (-330, 74), (-60, 150), (60, 158), (130, 120), (150, 60), (100, 44))], 8), s * 118, s * 126, mat='jack_red', b=1.6)]
    for z_, r, w in ((-486, 38, 44), (104, 34, 30)): fr += [q for s in (1, -1) for q in (lathe(disc_profile(r, -w / 2, w / 2, 4), T(s * 148, r, z_), (1, 0, 0), 30, 'steel_dark'), lathe([(0, 0), (14, 0), (12, 6), (0, 6)], T(s * (148 + w / 2), r, z_), (s, 0, 0), 18, 'zinc'))]
    fr += [cyl(T(-170, 38, -486), T(170, 38, -486), 9, 1, 16, 'steel'), rbox(T(0, 104, 60), (232, 76, 120), 10, 2, 'jack_red'), cyl(T(-124, 120, 0), T(124, 120, 0), 15, 2, 22, 'steel'), rbox(T(0, 62, -250), (232, 9, 420), 3, 1, 'jack_red'), cyl(T(0, 96, -30), T(0, 86, -210), 30, 3, 26, 'steel_dark'), cyl(T(0, 86, -210), T(0, 84, -260), 13, 1, 18, 'chrome'), text('3 TON', 34, 1.2, 'label_w', R=np.array([[0, 0, 1.], [0, 1., 0], [-1., 0, 0]]), at=T(127, 98, -20))]; P.put('jack_' + tag, *fr)
    u = A(0, math.sin(a0), -d * math.cos(a0)); p0 = A(0, py, zp); p1 = p0 + u * ARM; P.put('jack_' + tag + '_arm', *[bar(p0 + A(s * 74, 0, 0), p1 + A(s * 46, 0, 0), 14, 58, 4, 'jack_red') for s in (1, -1)], cyl(p1 + A(-60, 0, 0), p1 + A(60, 0, 0), 12, 1, 18, 'steel'), rbox(p0 + u * 130 + A(0, 4, 0), (140, 40, 90), 8, 1, 'jack_red', frame(u)))
    P.put('jack_' + tag + '_saddle', lathe([(0, -34), (30, -34), (30, -20), (62, -10), (66, 0), (66, 8), (60, 10), (56, 2), (0, 0)], (0, y - 2, z), (0, 1, 0), 40, 'steel_dark'), *[rbox(A(61 * math.cos(q), y + 5, z + 61 * math.sin(q)), (10, 10, 14), 2, 1, 'steel_dark', rot((0, 1, 0), -math.degrees(q))) for q in np.linspace(0, 2 * pi, 8, endpoint=False)], lathe([(0, 0), (52, 0), (52, 3), (0, 3)], (0, y - 2, z), (0, 1, 0), 36, 'rubber'))
    h0, h1 = T(0, 150, 96), T(0, 900, 760); P.put('jack_' + tag + '_handle', cyl(h0, h0 + (h1 - h0) * .12, 24, 2, 22, 'steel_dark'), cyl(h0 + (h1 - h0) * .08, h1, 15, 2, 20, 'jack_red'), cyl(h0 + (h1 - h0) * .82, h1 + (h1 - h0) * .01, 19, 4, 20, 'rubber'))
    def pose(H, drop=0):
        s = (sy + H - drop - py) / ARM; a1 = math.asin(s); dz = ARM * (math.cos(a0) - math.cos(a1)); return {'deg': round(math.degrees(a1 - a0) * d, 2), 'move': [0, round(-H / 100, 3), round(-dz * d / 100, 4)], 'saddle': round(-drop / 100, 3)}
    return {'pivot': [0, py / 100, round(zp / 100, 4)], 'pose': pose}


def rp_(p, r): return Polygon(p).buffer(-r, 4).buffer(2 * r, 4).buffer(-r, 4)


def stand(name, x, z, top, base):
    h = top - base; ms = [rbox((x, base + 4, z), (250, 8, 250), 3, 1, 'stand_gray')] if False else []
    for sx in (1, -1):
        for sz in (1, -1): ms.append(bar((x + sx * 128, base + 8, z + sz * 128), (x + sx * 30, base + h * .62, z + sz * 30), 34, 7, 2, 'stand_gray', up=(sx, 0, sz))); ms.append(rbox((x + sx * 130, base + 4, z + sz * 130), (56, 8, 56), 3, 1, 'stand_gray'))
    for a, b in (((1, 1), (1, -1)), ((1, -1), (-1, -1)), ((-1, -1), (-1, 1)), ((-1, 1), (1, 1))): t = .3; k = 128 - (128 - 30) * t; y = base + h * .62 * t; ms.append(bar((x + a[0] * k, y, z + a[1] * k), (x + b[0] * k, y, z + b[1] * k), 5, 26, 1.5, 'stand_gray'))
    ms += [plate(Polygon(rrect(72, 72, 8, 2)).difference(Polygon(rrect(46, 46, 4, 1))), 0, h * .2, 2, 'stand_gray', frame((0, 1, 0)), (x, base + h * .46, z)), rbox((x, base + h * .36 + h * .32, z), (38, h * .62, 38), 4, 1, 'steel_dark'), *[rbox((x + 20, base + h * .52 + i * 24, z), (6, 9, 30), 1, 0, 'steel_dark') for i in range(int(h * .4 / 24))], rbox((x, top - 13, z), (62, 10, 108), 3, 1, 'steel_dark'), *[rbox((x, top - 4, z + s * 48), (62, 18, 9), 3, 1, 'steel_dark') for s in (1, -1)], bar((x - 34, base + h * .62, z), (x - 34, base + h * .66, z + 120), 12, 8, 2, 'steel'), rbox((x, top - 4, z), (60, 7, 84), 2, 1, 'rubber')]
    P.put(name, *ms); P.twin(name)


def chocks(name, z, x):
    ms = []
    for s in (1, -1): w = [(0, 0), (200, 0), (200, 22), (150, 40), (60, 128), (28, 150), (0, 150)]; q = Polygon([(z + s * (196 + a * 1.0) if False else z + s * (400 - a), b) for a, b in w]).buffer(-6).buffer(6); ms.append(side(q, x - 60, x + 60, mat='yellow', b=4)); ms += [rbox((x, 3 + 0, z + s * 300), (118, 6, 190), 2, 1, 'rubber')]
    P.put(name, *ms); P.twin(name)


def pan(name, x, z, r=215, y=0):
    P.put(name, lathe([(0, 6), (r - 40, 6), (r - 26, 10), (r - 2, 92), (r + 8, 96), (r + 12, 92), (r + 6, 88), (r + 2, 86), (r - 20, 4), (r - 34, 0), (0, 0)], (x, y, z), (0, 1, 0), 48, 'pan', 40), rbox((x + r - 2, y + 92, z), (60, 14, 70), 6, 1, 'pan'))


HF, HR = 150, 130    # how far each end is raised
J = {'Front': jack('front', 189, 306, 1), 'Rear': jack('rear', ZR + 4, 212, -1)}
from chassis import rail_at
cf, _, hf = rail_at(-627); cr, _, hr = rail_at(ZR - 350)
stand('stand_front', cf[0], -627, cf[1] - hf / 2 - 1, -HF); stand('stand_rear', cr[0], ZR - 350, cr[1] - hr / 2 - 1, -HR); chocks('chocks_front', 0, TF); chocks('chocks_rear', ZR, TR)
for n, x, z, r in (('pan_engine', 0, -120, 215), ('pan_filter', 62, 400, 215), ('pan_front_diff', 210, -60, 190), ('pan_trans', 40, -760, 215), ('pan_transfer', 150, -1090, 200), ('pan_rear_diff', -90, ZR - 30, 215), ('pan_radiator', 306, 560, 215)): pan(n, x, z, r)
POSES = {k: {'pivot': v['pivot'], 'under': v['pose'](0, 34), 'touch': v['pose'](0), 'up': v['pose'](HF if k == 'Front' else HR), 'free': v['pose'](HF if k == 'Front' else HR, 110)} for k, v in J.items()}
STANDS = {'front': [round(cf[0]), round(cf[1] - hf / 2)], 'rear': [round(cr[0]), round(cr[1] - hr / 2)]}
if __name__ == '__main__':
    import sys, chassis, wheels
    from pv import Shot, sheet
    print(P.tris(), 'tris', json.dumps(POSES), STANDS); Q = Parts({**P, **{k: v for k, v in chassis.P.items()}}); S = Shot(Q)
    sheet([S.pic((2200, 700, 1700), (100, 200, 300), size=(900, 640)), S.pic((2600, 500, -5400), (0, 250, -3800), size=(900, 640))], '/tmp/s1.jpg')
