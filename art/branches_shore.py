"""West 1, between the station ramp and Damhead's west apron. Survey at 1 m."""
from pathlib import Path
import json
import math
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from branches_canopy import planting, tree
from branches_homes import Shell
from branches_w1 import Land, ROOT

# Offsets from (6205,-5464). Keep the incoming ramp's crossfall, the
# reservoir to the left, and the whole 14 m apron edge open to the right.
RIM = [(0,0,35.04),(.9,-3.1,34.86),(3,-5.3,34.67),(6,-6,34.54),
       (12,-5.3,34.32),(19,-3,34.22),(25,-2,34.43),(31,-2.5,34.86),
       (39,-5,34.90),(47,-6,34.46),(54,-5,34.12),(61,-1.5,34.1),
       (66,2,34.18),(71,4,34.21),(76,4,34.22),(83,.4,34.21),
       (87,-1,34.19),(90,0,34.15),(91,3,34.035)]


def reservoir():
    s = Shell("ReservoirTurn")
    planting(s)
    b,m = s.b,s.m
    def at(i,d=0,rise=0):
        x,z,y = RIM[i]
        if i==0:
            return d,y-.105*d+rise,z
        if i==len(RIM)-1:
            return x-d,y+rise,z
        x0,z0,_ = RIM[i-1]
        x1,z1,_ = RIM[i+1]
        length = math.hypot(x1-x0,z1-z0)
        return x-d*(z1-z0)/length,y+rise,z+d*(x1-x0)/length
    def width(i):
        # Two places along the shore to step out of the stream of walkers.
        return -2-{4:.8,5:1.6,6:1.4,9:.8,10:1.9,11:1.1}.get(i,0)

    for i in range(1,len(RIM)):
        def strip(d0,d1,e0,e1,bot,top,role,hit=False):
            p = [at(i-1,e0),at(i,e1),at(i,d1),at(i-1,d0)]
            b.slab([(x,z) for x,y,z in p],0,0,m[role],solid=hit,
                   top_y=[y+top for x,y,z in p],bottom_y=[y+bot for x,y,z in p])
        a,c = width(i-1),width(i)
        strip(a,c,2,2,-2.6,0,"stone",True)
        strip(a,c,a+.24,c+.24,0,.012,"green")
        strip(1.8,1.8,2,2,0,.012,"tile")
        strip(1.68,1.68,1.755,1.755,0,.01,"brass")
        strip(a+.31,c+.31,a+.38,c+.38,0,.01,"brass")
        if i>1:
            b.beam(at(i-1,a+.4,.003),at(i-1,1.67,.003),.032,.005,m["vein"])
        for y,thick,role in ((.13,.16,"green"),(.59,.055,"green"),(1.08,.105,"brass")):
            p,q = at(i-1,a+.12,y),at(i,c+.12,y)
            b.beam(p,q,.115,thick,m[role])
        b.beam(at(i-1,a+.12,.56),at(i,c+.12,.56),.125,1.1,m["green"],solid=True,seen=False)
        n = math.ceil(math.dist(p,q)/2.35)
        for j in range(n):
            t = (j+1)/n
            b.box((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t-.55,p[2]+(q[2]-p[2])*t),
                  (.088,1.04,.088),m["green"])
        if i in (3,6,8,11,14,16):
            b.box(at(i,c+.12,1.17),(.19,.12,.19),m["lamp"])
            b.box(at(i,c+.12,1.25),(.23,.045,.23),m["green"])
    # Planted side stays open to the bank at both ends of the walk.
    for i in (4,5,10,11,13,15):
        x,y,z = at(i,3.65)
        b.seen.lathe((x,-z),[(y-2.35,1.4),(y+.12,1.75),(y+.56,1.07)],9,
                     [m["holly"],m["leaf"]],squash=(1.12,.77),turn=6)
        tree(s,x,z,y,1.6 if i%2 else 1.23,i+151)
        b.hit((x,y+.31,z),(.4,2.85,.4))
        for j in range(4):
            b.seen.lathe((x+math.cos(1.58*j)*1.2,-z+math.sin(1.58*j)*.88),
                         [(y-.45,.31),(y+.32,.48),(y+.68,.15)],6,
                         [m["holly"],m["sage" if j%2 else "bud"]],turn=i)
    s.save("branches_reservoir","Station ramp to the upper west apron, 4 m plus lookouts.",
           (46,34,0),(110,27,12))


def screen():
    # Enclose only West 1. Slats leave the space beneath the station ventilated.
    s = Shell("WestRootScreen")
    planting(s)
    b,m = s.b,s.m
    land = Land(json.loads((ROOT/"mods/base/maps/region.json").read_text(encoding="utf-8")))
    def ground(u,v):
        return land.at((6179.303+.985528318*u+.169510871*v,-5310.527-.169510871*u+.985528318*v))
    corners = [(-85.5,-60),(85.5,-60),(85.5,60),(-85.5,60)]
    for a,c in zip(corners,corners[1:]+corners[:1]):
        n = math.ceil(math.dist(a,c)/3)
        def post(i):
            x,z = (v+(w-v)*i/n for v,w in zip(a,c))
            return x,ground(x,z),z
        for i in range(n):
            x,y,z = post(i)
            u,h,v = post(i+1)
            # Return below the lowest grade including the bank's roughness.
            top = max(y,h)+3.25
            length = math.hypot(x-u,z-v)
            b.beam((x,top-3.4,z),(u,top-3.4,v),.21,6.8,m["green"],solid=True,seen=False)
            b.beam((x,top-2.8,z),(u,top-2.8,v),.24,3.85,m["tile"])
            b.beam((x,top,z),(u,top,v),.2,.11,m["brass"])
            b.box((x,top-1.55,z),(.24,3.24,.24),m["green"])
            for j in range(1,9):
                b.box((x+(u-x)*j/9,top-.45,z+(v-z)*j/9),(.094,.87,.094),m["green"])
            if i%5 in (0,1,4):
                for j in range(3):
                    t = (j+.55)/3
                    b.seen.lathe((x+(u-x)*t+.31*(v-z)/length,-z-(v-z)*t+.31*(u-x)/length),
                                 [(top-2.25,.18),(top-1.52,.62),(top-.6+.4*math.sin(i+j),.21)],6,
                                 [m["shade"],m["leaf" if j==0 else "holly"]],turn=i)
    s.save("branches_roots","Ventilated planted perimeter at grade, West 1 only.",
           (0,10,0),(206,159,30))


if __name__=="__main__":
    reservoir()
    screen()
