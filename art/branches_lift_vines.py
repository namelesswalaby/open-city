"""West 1. A growing wall centred on the pier between twin lift doors."""
from pathlib import Path
import random
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from branches_canopy import planting
from branches_homes import Shell, STOREY


def grow(s, side, end, floor):
    m,b = s.m,s.b
    y = floor*STOREY
    rng = random.Random(54400+floor*5+2*side+end)
    def at(x,h,z):
        return side*(54+x),y+h,end*49+z
    def pot(h,d,w,t,role,solid=False):
        b.box(at(.03+d/2,h,0),(d,t,w),m[role],solid=solid)
    # Door axes +/- 2.65 m, pier ends +/- 1.86. The frame folds over
    # the headers above the indicators and leaves both call points open.
    pot(.33,.35,2.66,.59,"green",True)
    pot(.645,.38,2.73,.058,"brass")
    pot(.71,.31,2.58,.072,"shade")
    for z in (-1.42,1.42):
        b.beam(at(.075,.23,z),at(.075,3.45,z),.062,.062,m["oak"])
    b.box(at(.092,3.45,0),(.17,.135,7.46),m["green"])
    b.box(at(.14,3.36,0),(.082,.04,7.37),m["brass"])
    # Broad sprays grow from the same roots on each floor. Change the
    # fork, height and trailing ends instead of reflecting the planting.
    lean = rng.uniform(-.44,.44)
    def spray(z,h,r,t,tip):
        x,v,w = at(.18,h,z)
        b.seen.lathe((x,-w),[(v-t*.49,r*.34),(v,r),(v+t*.58,r*.44)],6,
                     [m["holly"],m[tip]],turn=rng.randint(-25,25),squash=(.41,1))
    for i in range(3):
        z = (i-1)*.81
        split = z*.85+lean
        b.beam(at(.19,.73,z),at(.14,2.11,split),.088,.086,m["bark"])
        for k in range(4):
            h = .89+k*.46+rng.uniform(-.12,.12)
            spray(z+rng.uniform(-.21,.21),h,rng.uniform(.38,.56),.82,
                  rng.choice(("leaf","sage","holly","bud")))
        tip = (i-1)*rng.uniform(1.6,2.42)+lean
        b.beam(at(.14,2.11,split),at(.12,3.48,tip),.063,.068,m["oak"])
        spray((split+tip)*.5,2.73,.57,.93,"leaf")
        spray(tip,3.28,.45,.69,"sage")
    for d in (-1,1):
        for j in range(5):
            z = d*(.43+j*.68)+lean*.5
            spray(z,3.40,.49,.57,"bud" if j==3 else "leaf")
        for j in range(3):
            z = d*rng.uniform(.4,1.12)
            x,v,w = at(.377,rng.uniform(.96,1.88),z)
            b.seen.lathe((x,-w),[(v-.1,.035),(v,.098),(v+.092,.04)],5,m["flower"])


if __name__=="__main__":
    s = Shell("WestLiftVines")
    planting(s)
    for side in (-1,1):
        for end in (-1,1):
            for floor in range(12):
                grow(s,side,end,floor)
    s.save("branches_lift_vines","The four twin landings, West 1, floors 1 to 12.",
           (0,30,0),(131,131,78))
