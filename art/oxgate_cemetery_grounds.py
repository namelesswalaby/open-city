"""Old cemetery on the road out of Oxgate. python3 art/build.py oxgate_cemetery_grounds

Front is +Z. Repeat the railings every 3 m along X. The gate leaves the lodge's
4.2 m carriage way clear. Each row of three graves has its own walkable gaps.
"""
import math
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))

import oc_build as oc
from oc_painter import Sheet, Skin, ramp, export_painted

NAME = "oxgate_cemetery_grounds"
STYLES = ("arches", "obelisks", "markers")


def paint():
    sheet = Sheet(512, 256, seed=106)
    pieces = {}
    for key, base in zip(("stone", "courses", "iron", "bronze", "oak", "dawn", "flower", "star"),
                         ("#b6ac96", "#c6bca7", "#324044", "#52776b", "#985936",
                          "#d6ceba", "#acaeaa", "#c6ab9a")):
        r = pieces[key] = sheet.place(112, 112, 1, 1, name=key)
        r.fill(base)
        grain = r.noise(.45, .023) if key == "oak" else r.noise(.08, .14)
        r.shade(1 - grain, "#392e29", .39)
        r.light(r.noise(.018, .018), "#ecdab5", .13)
        tide = 1 - ramp(r.Y + .25 * grain, .12, .44)
        r.fill("#595d38", tide, .55)
        r.light(r.box(0, .978, 1, 1), "#fff1cc", .42)
        if key == "courses":
            for i in range(1, 6):
                y = i / 6
                r.shade(r.box(0, y, 1, y+.015), "#332820", .83)
                r.light(r.box(0, y-.012, 1, y), "#fff6d3", .49)
        elif key in ("iron", "bronze"):
            r.fill("#984e28" if key == "iron" else "#86bc98",
                   ramp(grain - .26*r.Y, .56, .74), .8)
            for x in (.08, .84):
                r.light(r.box(x, 0, x+.055, 1), "#f2d296", .32)
        elif key == "oak":
            for x in (.105, .895):
                r.fill("#352923", r.oval(x, .48, .014, .13))
                r.fill("#b1a18c", r.oval(x, .52, .009, .09))
            r.light(r.box(.24, .65, .77, .95, .12), "#ffd28c", .27)
        elif key in ("dawn", "flower", "star"):
            # Cut a narrow light-catching lower lip under each sunk relief.
            for dy, col in ((-.014, "#fff3cf"), (0, "#504a42")):
                def stroke(x, y, u, v, width=.017):
                    r.fill(col, r.line(x, y+dy, u, v+dy, width), .82)
                for y, w in ((.19, .17), (.25, .29), (.78, .24)):
                    stroke(.5-w, y, .5+w, y)
                for x in (.11, .89):
                    stroke(x, .2, x, .73)
                count = {"dawn": 9, "flower": 6, "star": 8}[key]
                cy = .41 if key == "dawn" else .51
                for i in range(count):
                    a = i*math.pi/8 if key == "dawn" else i*math.tau/count
                    dx, dz = math.cos(a), math.sin(a)
                    length = .22 if i % 2 == 0 else .16
                    if key == "flower":
                        r.fill(col, r.oval(.5+.15*dx, cy+dy+.13*dz, .054, .045), .8)
                    else:
                        stroke(.5+.08*dx, cy+.08*dz, .5+length*dx, cy+length*dz, .027)
                r.fill(col, r.oval(.5, cy+dy, .064, .053))
                if key == "dawn":
                    stroke(.22, .39, .78, .39, .028)
    return sheet, pieces


def build(key, sheet, pieces, far):
    k = Skin(sheet)
    uv = {name: r.uv() for name, r in pieces.items()}
    # Reuse the painted material for the invisible collision mesh.
    boxes = []

    def block(x, z, w, d, lo, hi, finish="stone", solid=False, sides="NSEWUD"):
        k.box(x-w/2, x+w/2, lo, hi, z-d/2, z+d/2, uv[finish], sides)
        if solid:
            boxes.append((x, z, w, d, lo, hi))

    def taper(x, z, profile, finish="stone", panel=None):
        # Rings (height, width, depth). Keep the carving continuous up the face.
        def ring(y, w, d):
            return [(x+i*w/2, y, z+j*d/2) for i, j in ((-1,1),(1,1),(1,-1),(-1,-1))]
        bottom, width, _ = profile[0]
        top, w, d = profile[-1]
        for low, high in zip(profile, profile[1:]):
            a, b = ring(*low), ring(*high)
            for i in range(4):
                j = (i+1) % 4
                points = (a[i], a[j], b[j], b[i])
                if panel and i == 0:
                    corners = [pieces[panel].uv(.5+(px-x)/width, (py-bottom)/(top-bottom))[:2]
                               for px, py, pz in points]
                    k.quad_uv(points, corners)
                else:
                    k.quad(points, uv[finish])
        k.up(x-w/2, x+w/2, z-d/2, z+d/2, top, uv[finish])

    if key in STYLES:
        for i, (x, z, h) in enumerate(((-1.48, .08, .87), (0, -.12, 1), (1.51, .16, .76))):
            badge = ("dawn", "flower", "star")[(i+STYLES.index(key)) % 3]
            if key == "arches":
                profile = [(0,.92,.4), (.85,.76,.2), (1.14,.34,.2)] if far else [
                    (.13,.76,.2), (.83,.76,.2), (.99,.65,.2), (1.1,.42,.2), (1.14,.16,.2)]
                foot = (.92,.4,.13)
            elif key == "obelisks":
                profile = [(0,.79,.72), (1.55,.29,.27), (1.84,.04,.04)] if far else [
                    (.36,.48,.44), (1.54,.29,.27), (1.84,.04,.04)]
                foot = (.79,.72,.36)
                if not far:
                    block(x,z,.66,.61,.28*h,.36*h,"bronze")
            else:
                profile = [(0,1.12,.53) if far else (.09,1,.39), (.35,.96,.32), (.45,.78,.3)]
                foot = (1.12,.53,.09)
            w,d,y = foot
            if not far:
                block(x,z,w,d,0,y*h,sides="NSEWU")
            taper(x,z,[(a*h,b,c) for a,b,c in profile], panel=badge)
            boxes.append((x,z,w,d,0,y*h))
            boxes.append((x,z,profile[0][1],profile[0][2],y*h,profile[-1][0]*h))
    elif key == "piers":
        for x in (-2.56, 2.56):
            block(x,0,.78,.78,0,1.93,"courses",False,"NSEW")
            boxes.extend([(x,0,.92,.92,0,.27), (x,0,.78,.78,.27,1.91),
                          (x,0,.92,.92,1.91,2.06), (x,0,.5,.5,2.06,2.38)])
            if not far:
                block(x,0,.92,.92,0,.27,sides="NSEWU")
                block(x,0,.83,.83,1.71,1.82,"bronze")
            block(x,0,.92,.92,1.91,2.06)
            taper(x,0,[(2.06,.85,.85),(2.38,.15,.15)])
    elif key == "fence":
        boxes.append((0,0,3,.1,0,1.45))
        for y in (.23,1.21):
            block(0,0,3,.075,y,y+.062,"iron")
        block(-1.44,0,.12,.12,0,1.56,"iron",sides="NSEWU")
        for i in range(1,13):
            x = -1.44+i*3/13
            y = 1.54 if i%3 == 1 else 1.43
            if far:
                k.south(x-.024,x+.024,.1,y,0,uv["iron"])
                k.north(x-.024,x+.024,.1,y,0,uv["iron"])
            else:
                block(x,0,.037,.037,.1,y-.14,"iron",sides="NSEWD")
                taper(x,0,[(y-.14,.088,.06),(y,.012,.012)],"iron")
        if not far:
            block(-1.44,0,.15,.15,1.39,1.45,"bronze")
    elif key == "bench":
        for x in (-.71,.71):
            block(x,0,.09,.46,0,.4,"iron",True,"NSEWU")
            block(x,-.25,.066,.065,.34,.94,"iron",True)
            if not far:
                block(x,.17,.05,.05,.46,.66,"iron")
                block(x,0,.075,.47,.65,.7,"bronze")
        for back, n in ((False, 1 if far else 4), (True, 1 if far else 3)):
            for i in range(n):
                if back:
                    block(0,-.18,1.8,.075,.58+i*.36/n,.58+(i+1)*.36/n-.012,"oak")
                else:
                    block(0,-.22+(i+.5)*.5/n,1.8,.5/n-.009,.4,.47,"oak")
        boxes.extend([(0,0,1.8,.5,.4,.47),(0,-.18,1.8,.075,.58,.94)])
    else:
        urn(k, uv, far, boxes)
    k.bake(strength=.4, ground=(.8,1.2))
    return k, boxes


def urn(k, uv, far, boxes):
    """Fluted bronze cup with a rolled lip and recessed soil."""
    k.box(-.27,.27,0,.22,-.27,.27,uv["stone"],"NSEWU")
    boxes.extend([(0,0,.54,.54,0,.22), (0,0,.27,.27,.22,.52), (0,0,.51,.51,.52,.94)])
    profile = [(.22,.2),(.43,.105),(.68,.32),(.89,.23),(.95,.29)] if far else [
        (.22,.21),(.28,.21),(.32,.12),(.45,.09),(.51,.19),(.64,.31),(.73,.32),
        (.83,.235),(.88,.235),(.9,.29),(.95,.29),(.95,.215),(.86,.19)]
    n = 8 if far else 10
    for y, radius in profile:
        ring = [(radius*math.sin(math.tau*i/n), y, radius*math.cos(math.tau*i/n)) for i in range(n)]
        if y > .22:
            for i in range(n):
                k.quad((prev[i-1],prev[i],ring[i],ring[i-1]),uv["bronze"])
        prev = ring
    for i in range(1,n-1,2):
        k.quad((ring[0],ring[i],ring[i+1],ring[i+2]),uv["iron"])


def main():
    sheet, pieces = paint()
    for far in (False, True):
        png = os.path.join(HERE, "data", NAME + ("_far" if far else "") + "_sheet.png")
        sheet.save(png, shrink=4 if far else 1)
        for key in (*STYLES, "fence", "piers", "bench", "urn"):
            oc.reset()
            name = NAME + "_" + key + ("_far" if far else "")
            k, boxes = build(key, sheet, pieces, far)
            obj = k.make(name, png)
            if not far:
                solid = oc.Part("solid-colonly")
                for x,z,w,d,lo,hi in boxes:
                    solid.box((x,-z,(lo+hi)/2), (w,d,hi-lo), obj.data.materials[0])
                solid.finish()
                solid.mesh.materials.clear()  # Collision needs neither a texture nor UVs.
            rec = export_painted(name, ROOT, "Old Oxgate cemetery " + key + ", faces +Z.")
            assert rec["triangles_drawn"] <= (100 if far else 300)
            assert rec["surfaces_drawn"] == 1 and bool(rec["triangles_solid"]) != far


if __name__ == "__main__":
    main()
