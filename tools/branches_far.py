"""The Branches from outside the active squares. BlockScene 'piece' records
supply FarView and Middle with coloured boxes. They never level the hillside,
spawn a second wall or add collisions to the ten playable scenes.
"""
from functools import lru_cache
import json
from pathlib import Path

from branches_outline import outline, width
from check_earth import Land

CREAM, GLASS, FOOT = "#e1d5bc", "#506f6d", "#b3a388"


@lru_cache(maxsize=1)
def land():
    path = Path(__file__).resolve().parents[1]/"mods/base/maps/region.json"
    return Land(json.loads(path.read_text(encoding="utf-8")))


def far_boxes(site, cx, cz):
    tx,tz = round(cx/100)*100,round(cz/100)*100
    result = []
    def box(a,b,p,q,lo,hi,colour):
        x,z = cx+(a+b)/2,cz+(p+q)/2
        ground = land().at((x,z))
        y = lo-ground if lo is not None else 1
        if hi-ground-y<2.5:
            return
        result.append(dict(id="Distance"+str(len(result)),piece=True,pad=False,
                           pos=[round(x-tx,3),round(y,3),round(z-tz,3)],
                           size=[round(b-a,3),round(hi-ground-y,3),round(q-p,3)],
                           color=colour,windows=False,detail=False,footing=False))

    if site in ("north","south"):
        # The underside stays open. Even from far down the valley the
        # arch fits behind its neighbour and the dam shows through.
        for i in range(-160,160,16):
            h = 41-32*((i+8)/160)**2
            box(i,i+16,-30,30,h,49.59,CREAM)
        for i in (-172,160):
            box(i,i+12,-30,30,None,49.59,FOOT)
        for i in range(3):
            y = 49.59+i*10.16
            box(-182,182,-29,29,y,y+7.5,GLASS)
            box(-182,182,-30,30,y+7.5,y+10.16,CREAM)
        return result

    # Cut the four real outlines into short runs parallel to the map axes.
    # Split around the skylight, with a recessed top to suggest the garden.
    origin = (0,180,300,480)[int(site[1])-1]
    glass = outline(site[0],26+11*(int(site[1])-1))
    near = min(z for u,z in glass)-origin
    far = max(z for u,z in glass)-origin
    for r in range(4):
        edges = outline(site[0],8+2*r)
        z0,z1 = -60,60
        if site[1]=="1":
            z0 = min(z for u,z in edges)
        if site[1]=="4":
            z1 = max(z for u,z in edges)-origin
        stops = [z0,-60,-40,-20,0,20,40,60,z1]
        # The two third courts are short at the upstream end. Keep
        # their first strip closed right up to the surveyed glass.
        if near>-39:
            stops.insert(3,near)
        if site[1] in "24":
            stops = [-120,-100,-80]+stops
        for a,b in zip(stops,stops[1:]):
            if b-a<1:
                continue
            z = (a+b)*.5
            west,east = width(edges,origin+z)
            def skew(u):
                return (u+.169510871*z)/.985528318
            u0,u1 = skew(west),skew(east)
            if r==0 and -120<=z<=60:
                box(u0+3,u1-3,a,b,None,49.59,FOOT)
            pairs = [(u0,u1)]
            if near<=z<far:
                l,h = width(glass,origin+z)
                pairs = [(u0,skew(l)),(skew(h),u1)]
                if r==3:
                    box(skew(l),skew(h),a,b,102,108,"#86aba5")
            for left,right in pairs:
                y = 49.59+r*15.24
                box(left,right,a,b,y,y+12.44,GLASS)
                box(left-.35,right+.35,a,b,y+12.44,y+15.24,CREAM)
    return result
