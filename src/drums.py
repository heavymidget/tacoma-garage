"""What is inside the drums of the rear brakes, on both sides"""
from geo import *
import brakes as B
from chassis import RB_AT, REAR_OUT

P = Parts(); o = B.rear_brake()
for n in o:
    if n not in REAR_OUT: P.put(n, *[m.t(*RB_AT) for m in o[n]]); P.twin(n)
if __name__ == '__main__': print(P.tris(), {k: sum(len(m.f) for m in v) for k, v in P.items()})
