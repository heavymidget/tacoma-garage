"""The whole drivetrain on the truck, for the view "Look inside": no shapes of its own, the page copies those of the other 3D files (`copy`: new name -> object).
What turns about which line, and the way of the drive from the transmission to the four wheels."""
from geo import *
from dims import *
import chassis as out

P, KIT = Parts(), Parts(); IN, OUT = E(0, 0, -1300), E(0, 0, out.ZX1 - 28); FA, RA = A(112, FD[1], FD[2]), RD + A(0, 2, 0); h = lambda v: [round(float(x) / 100, 4) for x in v]; back = lambda p, q: [round(float(x), 5) for x in unit(A(q) - A(p))]
a, b, e = E(0, 0, out.ZX1 - 62), out.CB + unit(out.CB - E(0, 0, out.ZX1 - 62)) * 110, RD + A(0, 4, 352); cv0, cv1 = FD + A(104, 0, 0), A(TF - 122, WY + 2, 0); cr0, cr1 = A(-300, FD[1], FD[2]), A(-cv1[0], cv1[1], cv1[2])
SHOW = dict(transfer_case='transfer_case transfer_actuator', front_diff='front_diff front_diff_tube front_axle_actuator', rear_axle='rear_axle', rear_carrier='rear_diff_carrier', front_shaft='front_driveshaft front_driveshaft_nuts front_diff_flange', rear_shaft='rear_driveshaft transfer_flange_rear', rear_shaft_2='rear_driveshaft_rear', center_bearing='center_bearing', cv='cv_shaft', cv_r='cv_shaft_r', trans='trans_case trans_pan', frame='frame',
            wheel_fl='wheel_front lugs_front', wheel_fr='wheel_front_r lugs_front_r', wheel_rl='wheel_rear lugs_rear', wheel_rr='wheel_rear_r lugs_rear_r')
ax = lambda p, d, m, **k: dict(p=h(p), d=[round(float(x), 5) for x in d], m=m, **k); X = (1, 0, 0); steer = lambda s: dict(steer=h((s * (TF - 90), WY, 0)))
line = lambda *p: [h(q) for q in p]
RIG = dict(kind='drive', at=[0, 0, 0], tilt=0, copy={'dr_' + k: ['%s' % n for n in v.split()] for k, v in SHOW.items()}, ghost=['dr_trans', 'dr_frame'],
           turn=dict(dr_front_shaft=ax(out.PIN, back(out.PIN, out.TFO), 'fprop'), dr_rear_shaft=ax(a, back(a, out.CB), 'out'), dr_rear_shaft_2=ax(b, back(b, e), 'out'), dr_cv=ax(cv0, back(cv0, cv1), 'fl'), dr_cv_r=ax(cr1, back(cr1, cr0), 'fr'),
                     dr_wheel_fl=ax((TF, WY, 0), X, 'fl', **steer(1)), dr_wheel_fr=ax((-TF, WY, 0), X, 'fr', **steer(-1)), dr_wheel_rl=ax((TR, WY, ZR), X, 'rl'), dr_wheel_rr=ax((-TR, WY, ZR), X, 'rr')),
           flow=dict(power=dict(hue=0x1fd17a, size=.24, gap=.95, pace=6, top=1, lines=[dict(p=line(E(0, 0, -640), IN, OUT), by='out'), dict(p=line(OUT, out.CB, e, RA), by='prop'), dict(p=line(RA, (TR + 40, WY, ZR)), by='rl'), dict(p=line(RA, (-TR - 40, WY, ZR)), by='rr'),
                                                                                     dict(p=line(E(0, 0, out.ZX0 - 151), E(171, -144, out.ZX0 - 151), out.TFO, out.PIN, FA), by='fprop'), dict(p=line(FA, cv0, cv1, (TF + 40, WY, 0)), by='fl'), dict(p=line(FA, cr0, cr1, (-TF - 40, WY, 0)), by='fr')])))
