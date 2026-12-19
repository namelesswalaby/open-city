"""The public walks under the arches, using the in-game bank survey in study 36."""
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from branches_homes import Shell
from branches_canopy import planting, tree


def path(bank):
    centre = 6446.47+(-142 if bank=="W" else 142)
    with (HERE.parent/"staging/chatgpt/branches_walk_heights.csv").open(encoding="utf-8") as f:
        points = [d for d in csv.DictReader(f) if d["bank"]==bank]
    assert len(points)==233
    s = Shell("RiverWalk"+bank)
    turns = {}
    if bank=="W":
        planting(s)
        with (HERE.parent/"staging/chatgpt/branches_west_turn.csv").open(encoding="utf-8") as f:
            for d in csv.DictReader(f):
                turns[int(d["sample"])] = (float(d["map_x"])-centre,
                                           float(d["map_z"])+5210,float(d["deck_y"]))

    # The midsection has a level crossfall on a low retaining wall. Ease
    # both ends down onto the existing shore over five survey intervals.
    def section(i):
        if i in turns:
            x,z,y = turns[i]
            return x,z,lambda u:y
        d = points[i]
        west,middle,east = (float(d[k]) for k in ("west_m","centre_m","east_m"))
        t = min(i,len(points)-1-i,5)/5
        def grade(u):
            local = west+(east-west)*(.5+u/4)
            camber = max(0,middle-(west+east)/2)
            return .075+max(west,middle,east)*t+(local+camber)*(1-t)
        return float(d["x"])-centre,float(d["z"])+5210,grade

    for i in range(len(points)-1):
        x,z,y = section(i)
        u,v,h = section(i+1)
        def strip(a,b,low,high,role,solid=False):
            top = [y(a),h(a),h(b),y(b)]
            s.b.slab([(x+a,z),(u+a,v),(u+b,v),(x+b,z)],0,0,s.m[role],solid=solid,
                     bottom_y=[n+low for n in top],top_y=[n+high for n in top])
        strip(-2,2,-2.4 if i in turns else -1.35,0,"stone",True)
        if bank=="W" and 5<=i<39:
            strip(-1.74,-1.68,0,.009,"brass")
            strip(1.68,1.74,0,.009,"brass")
            if 7<=i<14 or 23<=i<33:
                for offset,thick,role in ((.13,.19,"green"),(.68,.07,"green"),(1.07,.12,"brass")):
                    s.b.beam((x+1.92,y(2)+offset,z),(u+1.92,h(2)+offset,v),
                             .12,thick,s.m[role])
                s.b.beam((x+1.92,y(2)+.54,z),(u+1.92,h(2)+.54,v),
                         .12,1.08,s.m["green"],solid=True,seen=False)
                for a,t,k in [(x,z,y)]+([(u,v,h)] if i in (13,32) else []):
                    s.b.box((a+1.92,k(2)+.55,t),(.12,1.07,.12),s.m["green"])
                    s.b.box((a+1.92,k(2)+1.17,t),(.18,.13,.18),s.m["lamp"])
            if i in (6,7,11,16,17,20,26,27,31,35,36):
                height = y(0)
                s.b.seen.lathe((x-3.75,-z),[(height-2.7,1.32),(height+.12,1.4),(height+.7,.75)],
                               8,[s.m["holly"],s.m["leaf"]],turn=i)
                if i in (6,11,17,26,31,36):
                    tree(s,x-3.75,z,height,1.65,i+80)
                    s.b.hit((x-3.75,height+.25,z),(.44,3.05,.44))
                for j in range(3):
                    s.b.seen.lathe((x-2.9,-z+.5*j-.5),[(height-.20,.28),(height+.46,.38),
                                   (height+.67+.13*j,.12)],6,[s.m["leaf"],s.m["bud"]],turn=i+j)
        for edge in (-1.91,1.91):
            # The east curb turns onto the parking spur here. Its two
            # short remainders at samples 31 and 33 are each 10.5 mm.
            if not (bank=="E" and edge>0 and i in (31,32)):
                strip(edge-.09,edge+.09,0,.012,"tile")
        s.b.beam((x-1.81,y(-1.81)+.005,z),(x+1.81,y(1.81)+.005,z),.026,.009,s.m["vein"])
    s.save("branches_path_"+bank.lower(),"Public walk below both crossings. Study 36.",
           (41,4,-210),(775,740,80))


if __name__=="__main__":
    path("W")
    path("E")
