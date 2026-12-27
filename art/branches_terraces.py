"""Downstream foundation gardens. Build in West4/East4 coordinates.
The last tower bay ends at v=60. The planting stops on the outer banks,
well beyond the riverwalk, the abutments and their approaches."""
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
sys.path.insert(0,str(ROOT/"art"))
from check_earth import Land
from branches_homes import Shell
import oc_build as oc

COLOURS = {"ledge":"#a19179","rock":"#887d69","chalk":"#b7a88e","turf":"#798951",
           "needle":"#234835","pine":"#335d42","bark":"#65513c","pale":"#dfd4b5",
           "sage":"#829858","olive":"#596f39","willow":"#687f4f","sedge":"#ada865"}


def build(side):
    bank = "w" if side<0 else "e"
    land = Land(json.loads((ROOT/"mods/base/maps/region.json").read_text(encoding="utf-8")))
    s = Shell("Terraces"+bank.upper())
    m = {key:oc.mat(key,value) for key,value in COLOURS.items()}
    s.b.first = m["rock"]
    rng = random.Random(144+side)
    def grade(u,v):
        return land.at((6510.668+side*250+.985528318*u+.169510871*v,
                        -4837.473-.169510871*u+.985528318*v))

    def terrace_step_module(u,v,h):
        # Battered riser and turf cap. Return the 4.5 m ends at 15 degrees.
        cut = 4.5*math.tan(math.radians(15))
        outline = [(u-8,v),(u+8,v),(u+8-cut,v+4.5),(u-8+cut,v+4.5)]
        # Carry the fill below the lower edge of the sloping bank. Only
        # the 1.8 m face above the next turf shelf wears stone courses.
        buried = min(grade(x,z) for x,z in outline)-.45
        s.b.slab(outline,buried,h-.09,m["rock"],solid=True)
        s.b.slab(outline,h-.09,h,m["turf"],solid=True)
        # Irregular faceted stone courses on the outer face. Solid: they stand
        # out past the riser and their tops are 0.57, 1.14 and 1.71 m over the next shelf.
        for j in range(3):
            left = u-8+cut
            while left<u+8-cut-.02:
                end = min(u+8-cut,left+rng.uniform(1.5,3.3))
                a,b = h-1.80+.57*j,h-1.80+.57*(j+1)
                toe = v+4.5+.12*(3-j)
                s.b.slab([(left,v+4.42),(end,v+4.42),(end-.02,toe),(left+.02,toe+.035)],
                         a,b,m[rng.choice(("ledge","chalk","rock"))],solid=True)
                left = end

    def bush(x,z,y,r,h,role):
        s.b.seen.lathe((x,-z),[(y,.44*r),(y+.35*h,r),(y+.79*h,.84*r),(y+h,.28*r)],
                       7,m[role],turn=7,squash=(1,.84))

    def shrub_drift_low(x,z,y):
        for j in (-1,0,1):
            bush(x+.65*j,z+rng.uniform(-.22,.22),y-.03,.59,.87-.15*abs(j),"willow")
        for i in range(6):
            a = rng.uniform(-1.1,1.1)
            s.b.seen.lathe((x+a,-z-.66),[(y,.06),(y+.18,.13),(y+.55,0)],5,m["sedge"],lean=(a*.25,0))

    def tree(x,z,y,kind):
        birch = kind=="birch"
        height = rng.uniform(5.5,7.5) if birch else rng.uniform(7,9.5)
        radius = .17 if birch else .27
        s.b.solid.lathe((x,-z),[(y-.1,radius),(y+height*.68,radius)],8,m["rock"])
        for j in range(3 if birch else 1):
            dx,dz = (math.cos(j*2.094)*1.05,math.sin(j*2.094)*1.05) if birch else (0,0)
            r = .095 if birch else .25
            s.b.seen.lathe((x+dx*.18,-z-dz*.18),[(y-.14,r*1.3),(y+height*.75,r*.54)],7,
                           m["pale" if birch or kind=="sycamore" else "bark"],
                           lean=(dx/(height*.85),-dz/(height*.85)))
            if kind=="pine":
                for k in range(3):
                    bottom = y+height*(.2+.205*k)
                    span = height*(.27-.052*k)
                    s.b.seen.lathe((x,-z),[(bottom,.7*span),(bottom+.28,span),(bottom+.39*height,0)],
                                   8,m["pine" if k==1 else "needle"],turn=5)
            elif birch:
                bush(x+dx,z+dz,y+height*.44,1.42,height*(.56-.065*j),"sage" if j==0 else "olive")
            else:
                for k in range(4):
                    a = k*math.pi*.5
                    bush(x+1.65*math.cos(a),z+1.18*math.sin(a),y+height*.39,2.41,
                         height*(.53+.05*math.sin(a)),"olive" if k%2 else "willow")
                bush(x,z,y+height*.60,2.9,height*.40,"sage")

    # The nearest edge is 226 m out in the bank frame. The two spring
    # lines are at 160 m and the centre of the promenade is about 142 m.
    for i in range(6):
        u = side*(-16+16*i)
        base = grade(u,72)
        tiers = 2 if i in (0,1,4) else 3
        for k in range(tiers):
            v = 60.05+4.5*k
            h = base + (tiers-k)*1.8-.61
            terrace_step_module(u,v,h)
            if k==0 and i>=2:
                tree(u-3.1*side,v+2.4,h,"oak" if i%2 else "pine")
                if i>=4:
                    tree(u+2.8*side,v+2.15,h,"pine")
            elif k==1 and i in (1,2,3,5):
                tree(u-1.8*side,v+1.85,h,"birch")
                tree(u+1.6*side,v+2.55,h,"sycamore" if i==3 else "birch")
            shrub_drift_low(u+rng.uniform(3.9,5.2)*side,v+3,h)
        for dx in (-5.2,-1.2,2.2):
            z = 61.5+4.5*tiers+rng.random()*1.7
            shrub_drift_low(u+dx,z,grade(u+dx,z))
    # The inboard approach stays low.
    for u in range(30,59,5):
        v = 61 + rng.random()*5.4
        shrub_drift_low(-side*u,v,grade(-side*u,v))
    s.save("branches_terraces_"+bank,"Downstream bank "+bank.upper()+". Outer foundation ledges and riparian planting.",
           (24*side,-67,14),(116,39,46))


if __name__=="__main__":
    build(-1)
    build(1)
