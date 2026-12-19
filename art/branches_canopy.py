"""West 1 / West 2. Low spreading trees at the third floor crossing."""
import math
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from branches_homes import Shell
from branches_w1 import COLOURS
from oc_game import bl
import oc_build as oc


def planting(shell):
    for name in ("shade","holly","leaf","bud","sage","bark","terracotta"):
        shell.m[name] = oc.mat(name,COLOURS[name])
    shell.m["flower"] = oc.mat("flower","#ffc783")


def tree(s, x, z, y, radius, seed):
    """Flared root, forked crown, asymmetric layers of leaves and trailing shoots."""
    rng = random.Random(seed)
    m, mesh = s.m, s.b.seen
    def leaves(u, v, h, r, t, faces):
        mesh.lathe((u,-v),[(h-t*.45,r*.28),(h,r),(h+t*.41,r*.81),(h+t*.68,r*.27)],
                   7,[m[key] for key in faces],turn=rng.uniform(8,24),
                   lean=(.13,-.09),squash=(1,rng.uniform(.6,.96)))
    def limb(a, b, w):
        mesh.beam(bl(a),bl(b),w,w,m["bark"],end_width=w*.55,end_height=w*.55)
    fork = (x+.18,y+1.81,z-.08)
    mesh.lathe((x,-z),[(y+.36,.31),(y+.84,.165),(y+1.91,.11)],8,m["bark"],lean=(.11,.06))
    for i in range(5):
        a = i*math.tau/5 + seed*.8
        c, d = math.cos(a), math.sin(a)
        span = rng.uniform(.65,1.34)*radius
        tip = (x+span*c, y+2.55+rng.random()*.44, z+span*d)
        elbow = (x+span*c*.5, y+2.34, z+span*d*.5)
        limb(fork,elbow,.145)
        limb(elbow,tip,.095)
        limb((x,y+.71,z),(x+.67*c,y+.42,z+.67*d),.13)
        leaves(tip[0],tip[2],tip[1],radius*.84,.76,
               ("shade","holly","leaf") if i%2 else ("holly","leaf","sage"))
        if i in (1,4):
            for j in range(2):
                u,v = tip[0]+c*.29-d*j*.16,tip[2]+d*.29+c*j*.16
                end = y+rng.uniform(2.15,2.49)
                # Keep the shoulder between the point and its branch even on short shoots.
                shoulder = end+min(.25,(tip[1]-end)*.75)
                mesh.lathe((u,-v),[(end,0),(shoulder,.14),(tip[1],.18)],5,
                           [m["bud"],m["leaf"]],turn=17,lean=(.06,-.05))
    leaves(x+.17,z-.16,y+3.18,radius,.63,("holly","leaf","bud"))


def bed(s, x, z, r, seed):
    """Raised stone bed with a timber lip. Only its base and trunk are solid."""
    m, b = s.m, s.b
    rng = random.Random(seed)
    def rim(w, bottom, top, material, solid=False):
        outline = [(x+r*w*math.cos(i*math.tau/12),z-r*w*.72*math.sin(i*math.tau/12))
                   for i in range(12)]
        b.slab(outline,bottom,top,m[material],solid=solid)
    rim(.94,.007,.36,"green",True)
    rim(.97,.36,.385,"brass")
    rim(1,.385,.47,"oak")
    rim(.80,.47,.49,"shade")
    if r>1.45:
        b.hit((x,1.30,z),(.33,2.0,.33))
        tree(s,x,z,0,r*.75,seed)
    else:
        for j in range(5):
            a = j*math.tau/5
            h = rng.uniform(1.2,1.78)
            b.seen.lathe((x+.34*math.cos(a),-z+.34*math.sin(a)),
                         [(.48,.11),(.82,.36),(h,.025)],6,
                         [m["holly"],m["bud" if j%2 else "sage"]],turn=13,
                         lean=(.28*math.cos(a),.28*math.sin(a)))
    for i in range(10):
        a = i*math.tau/10
        u,v = x+math.cos(a)*r*.59,z+math.sin(a)*r*.44
        h = rng.uniform(.65,.99)
        b.seen.lathe((u,-v),[(.48,.23),(h-.11,.46),(h,.16)],5,
                     [m["holly"],m[rng.choice(("sage","leaf","bud"))]],turn=i)
        if i%5==0:
            b.seen.lathe((u,-v),[(h-.02,.04),(h+.12,.12),(h+.17,.055)],5,m["flower"])


def trailing(s, a, b, seed):
    # Narrow hanging beds between the light strips. Keep the lowest tip
    # above heads, with longer tendrils where the growth is well established.
    rng = random.Random(seed)
    m = s.m
    count = math.ceil(math.dist(a,b)/.30)
    def point(t,y):
        return a[0]+(b[0]-a[0])*t,y,a[1]+(b[1]-a[1])*t
    s.b.beam(point(0,3.56),point(1,3.56),.47,.21,m["green"])
    s.b.beam(point(0,3.43),point(1,3.43),.49,.05,m["brass"])
    for t in (.05,.5,.95):
        s.b.box(point(t,3.73),(.08,.14,.08),m["brass"])
    for i in range(count):
        t = i/count
        x,y,z = point(t,3.54)
        lean = rng.uniform(-.12,.12)
        for side in (-1,1):
            h = 3.32-rng.uniform(.06,.7)*(.71+.29*math.cos(t*16+seed+side))
            # Lathe turns each ring relative to the previous one, not the whole plant.
            shoulder = h+min(.24,(3.53-h)*.75)
            s.b.seen.lathe((x,-z+side*.36),[(h,0),(shoulder,.18),(3.53,.34),(3.72,.14)],5,
                           [m["leaf" if i%3 else "bud"],m["holly"],m["sage"]],
                           turn=7,lean=(lean,-side*.15))


def hall():
    s = Shell("WestCanopy")
    planting(s)
    # Coordinates from the centre of the upper approach. The through
    # route turns across the floor at z = 11.998 + .172*x.
    sites = [(51,14,2.0),(47,12,1.34),(44,25.6,2.15),(38,24.4,1.27),
             (37,10,1.7),(27,10,1.32),(19,25.5,1.52),(6,25,2.2),
             (-8,4,1.74),(-19,3,1.53),(-32,-.5,1.8),(-37,17,1.63),
             (-48,-2,2),(-44,13,1.48),(-50,14.5,1.99),(-56,-7,2.09),
             (48,-13,2.2),(43,-19,1.5),(39,-21,1.9),(18,-26,1.7),
             (53,28.1,1.58),(50,27.4,1.23),(54,15.4,1.29),(32,9,1.22),
             (9,-24,2.1),(-7,-26,1.72),(-35,-19,1.84),(-47,-14,2.1)]
    for i,(x,z,r) in enumerate(sites):
        assert abs(z-12-.172*x)>3.1+r
        bed(s,x,z,r,i+51)
    for i,(a,b) in enumerate([((57,27),(44,26)),((53,13),(44,14)),((44,14),(38,12)),
                              ((39,24),(26,23)),((28,6),(15,6)),((18,24),(9,24)),
                              ((-10,0),(-25,0)),((-25,0),(-33,-.7)),((-20,18),(-31,18)),
                              ((-47,13),(-57,15)),((-51,-4),(-43,-6)),
                              ((36,-24),(20,-24)),((-6,-24),(-19,-24))]):
        trailing(s,a,b,i+6)
    s.save("branches_canopy","West landing. Retain the brass margins and both stair returns.",
           (0,1.8,0),(130,70,8))


if __name__=="__main__":
    hall()
