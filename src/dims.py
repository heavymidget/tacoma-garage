"""Where things are on the truck, in mm: x left, y up, z forward, from the middle of the front axle on the ground.
2018 Tacoma Double Cab, long bed: 5727 long, 1890 wide, 1792 high, wheelbase 3582."""
import numpy as np
from geo import A, rot, unit
WB = 3582
ZR = -WB                       # rear axle
WY = 381                       # wheel centers above the ground
TF, TR = 799.5, 803            # half tread
TIRE_R, TIRE_W = 388.5, 262
# engine, transmission and transfer case share one axis that drops 3 degrees to the rear
TILT = 3.0
PZ, CY = 392, 640              # plane of the belt, and the crankshaft's height there
AX = A(0, -np.sin(np.radians(TILT)), -np.cos(np.radians(TILT)))    # rearwards along the crankshaft
RE = rot((1, 0, 0), -TILT)     # turns a level engine into the truck
def E(x, y, z):
    """engine space -> truck: x left, y above the crankshaft, z forward of the belt plane"""
    return RE @ A(x, y, z) + A(0, CY, PZ)
def eng(m): return m.x(RE, (0, CY, PZ))
# belt drive, from the manual's drawing scaled to the belt's length of 2120 mm: x, y from the crankshaft, radius
PUL = {'pump': (-217, 140, 59), 'wp': (0, 143, 60), 'idU': (176, 184, 31), 'idL': (-109, 76, 32), 'gen': (326, 165, 30), 'ac': (282, -5, 49), 'id1': (152, -22, 31), 'crank': (0, 0, 66), 'ten': (104, 97, 36)}
FD = A(118, 392, -12)          # front differential: middle of the ring gear's housing
RD = A(0, WY, ZR)
