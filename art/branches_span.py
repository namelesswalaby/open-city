"""The Branches. River spans in studies 12, 30, 31, 32 and 35.
Local x runs east. z=0 is the centre of the 6 m shared walk.
"""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0,str(Path(__file__).resolve().parent))
from branches_homes import Shell, H, STOREY
from branches_w1 import ROOT
import oc_build as oc
from strokes import paint


def estate(reverse):
    """Read the dimensioned study 32 wall rectangles. The gallery is at z=0."""
    s = Shell("SpanEstate")
    def ends(a,b):
        return (48-b,48-a) if reverse else (a,b)

    def rect(a,b,c,d,lo,hi,role,solid=False):
        s.box(*ends(a,b),c,d,lo,hi,role,solid)

    rect(0,48,0,18,-.13,0,"boards",True)
    rect(0,48,18,24,-.13,0,"stone",True)
    rect(0,48,0,24,H,STOREY-.13,"soffit",True)
    plate = ET.parse(ROOT/"staging/chatgpt/branches_master_shells.svg")
    drawing = plate.find(".//*[@id='rooms-C']")
    # Sheet origin and scale are fixed by the surveyed 48 x 18 m interior.
    scale = 1010.10/48
    def coords(poly):
        pts = [p.split(",") for p in poly.get("points").split()]
        xs = [round((float(x)-151)/scale,2) for x,z in pts]
        zs = [round((float(z)-803)/scale,2) for x,z in pts]
        return min(xs),max(xs),min(zs),max(zs)

    assert coords(drawing[0]) == (0,48,0,18)
    walls = []
    for poly in drawing:
        if not poly.tag.endswith("polygon"):
            continue
        a,b,c,d = coords(poly)
        if poly.get("fill") in ("#d0e4e4","#d3e5e2"):
            rect(a,b,c,d,0,.007,"wash")
        if poly.get("fill")!="#173b40" or d<=0 or c<0:
            continue
        if not any(a>=l and b<=r and c>=v and d<=w for l,r,v,w in walls):
            walls.append((a,b,c,d))
    assert len(walls)>45
    for a,b,c,d in walls:
        rect(a,b,c,d,0,H,"plaster",True)
        rect(a-.008,b+.008,c-.008,d+.008,0,.11,"walnut")
    # Two entrances independent of one another. The service door is in
    # the prep kitchen. The private landing opens straight into the foyer.
    for a,b in ((0,22.95),(25.05,36.07),(37.33,48)):
        rect(a,b,0,.14,0,H,"stone",True)
        rect(a,b,-.02,0,0,.21,"green")
    for a,b in ((22.95,25.05),(36.07,37.33)):
        rect(a,b,0,.14,2.58,H,"walnut",True)
        rect(a,b,-.04,.19,0,.009,"brass")
        rect(a,b,-.016,.14,2.53,2.58,"brass")
    for x in (3,9,15,24,30,35,41,45):
        for z in (2,10,15):
            rect(x-.78,x+.78,z-.1,z+.1,H-.045,H,"lamp")
    for x in (0,16,32):
        rect(x,x+15.95,6.65,6.79,H-.045,H,"lamp")
    for a,b,l,r in ((0,6,.50,2.70),(6,12,6.5,8.7),(12,18,12.5,14.7),
                    (18,30,23.45,25.65),(30,38,33.30,35.50),(38,48,40.15,42.35)):
        s.glazing(18,[(*ends(a,b),ends(l,r))])
    # Study 29, detail A. The estate uses a thinner brass cap than A or B.
    # The first edge is 2.77 m from the seated eye at local z=21.12.
    rect(0,48,23.90,23.94,0,1.12,"clear",True)
    rect(0,48,23.89,23.96,1.09,1.12,"brass")
    rect(0,48,23.87,24,0,.115,"green")
    for x in range(0,49,2):
        rect(x-.03,x+.03,23.89,23.96,0,1.09,"green")
    for a in (0,47.89):
        rect(a,a+.11,18,24,0,1.12,"green",True)
    rect(0,48,23.98,24.05,H+.05,H+.16,"green")
    s.save("branches_c_east" if reverse else "branches_c",
           "Study 32 C. Four suites, private gallery, lift foyer, service door and 48 x 6 m terrace.",
           (24,-12,2),(58,36,12))


def arch(north=False):
    s = Shell("RiverArch")
    b = s.b
    # Both spring lines follow the banks. The crown moves 5.19 m east
    # of the lounge axis at the downstream face, as in study 30.
    def rise(x):
        return 9+32*(1-(x/160)**2)-49.59

    def segment(a,bx,near,far,y0,y1,role):
        corner = [(x+z*.173,z) for x,z in ((a,near),(a,far),(bx,far),(bx,near))]
        heights = [rise(a)+y0]*2+[rise(bx)+y0]*2
        tops = [y1]*4 if y1<0 else [h+y1 for h in heights]
        b.slab(corner,0,0,s.m[role],solid=role=="stone",bottom_y=heights,top_y=tops)

    for a in range(-160,160,4):
        segment(a,a+4,-30,30,0,-.68,"stone")
        for z in (-30.11,30):
            segment(a,a+4,z,z+.11,.03,1.35,"green")
            segment(a,a+4,z-.015,z+.125,1.38,.17,"brass")
    # The north crossing carries East 1's graded public walk. Keep headroom
    # above its highest tread under the abutment and below the 9 m spring.
    PASS = (-21.0, -17.0, -42.59)
    if north:
        from branches_portal import dress
        dress(s)
    for side in (-1,1):
        a,bx = sorted((side*160,side*172))
        parts = [(-30, 30, -48.59)] if side < 0 else [(-30, PASS[0], -48.59), (PASS[0], PASS[1], PASS[2]), (PASS[1], 30, -48.59)]
        for z0, z1, y0 in parts:
            if north and z0 == PASS[0]:
                continue  # the three recessed lighting bays form this lintel
            corner = [(x+z*.173,z) for x,z in ((a,z0),(a,z1),(bx,z1),(bx,z0))]
            b.slab(corner,y0,-.68,s.m["vein"],solid=True)
    s.save("branches_arch_n" if north else "branches_arch",
           "Studies 30 and 35. 320 m clear span, 60 m depth and 12 m abutments.",
           (0,0,-22),(435,132,87))


def lounge():
    """Study 13. Four-metre door, 62 x 21 m room, unbroken view to the other arch."""
    s = Shell("RiverLounge")
    box = s.box
    box(-31,31,0,21,-.13,0,"boards",True)
    box(-31,31,0,21,H,STOREY-.13,"soffit",True)
    for side in (-1,1):
        a,b = sorted((2*side,31*side))
        box(a,b,0,.14,0,H,"stone",True)
        box(a,b,-.02,0,0,.23,"green")
        box(a,b,-.025,0,.23,.26,"brass")
        a,b = sorted((30.82*side,31*side))
        box(a,b,.14,21,0,H,"stone",True)
    box(-2,2,0,.14,3,H,"green",True)
    paint(s.b,s.m["lamp"],"RIVER LOUNGE",(0,3.4,-.04),(-1,0),.062,.04)
    box(-31,31,20.95,21,0,H,"clear",True,{"front":s.m["tint"]})
    for x in range(-30,31,4):
        box(x-.055,x+.055,20.87,21.04,0,H,"green")
        for z in (3,10,17):
            box(x-.10,x+.10,z-1.60,z+1.60,H-.049,H,"lamp")
    for y in (.03,H-.10):
        box(-31,31,20.87,21.04,y,y+.07,"brass")
    for x in (-1.2,1.2):
        box(x-.025,x+.025,0,19,0,.006,"brass")
    s.save("branches_lounge","Study 13. Centre sightline and two metre window walk.",
           (0,-10,2),(69,36,11))


def promenade():
    s = Shell("SharedWalk")
    box = s.box
    # The slab fills to the sill under the walk and the spaces between homes.
    # The rooms have their own 130 mm finish. Avoid a second face below them.
    # Leave the four small shafts open through every intermediate deck.
    for a,b in ((-144,-59.5),(-56.5,56.5),(59.5,144)):
        box(a,b,-30,30,-.68,-.13,"soffit",True)
    for x in (-58,58):
        for c,d in ((-30,-6),(-3,3),(6,30)):
            box(x-1.5,x+1.5,c,d,-.68,-.13,"soffit",True)
    def fill(a,b,c,d):
        box(a,b,c,d,-.13,0,"stone",True)
        box(a,b,c,d,H,STOREY-.13,"soffit",True)
    for a,b in ((-144,-59.5),(-56.5,56.5),(59.5,144)):
        fill(a,b,-6,6)
    for x in (-58,58):
        fill(x-1.5,x+1.5,-3,3)
    for side in (-1,1):
        def depth(c,d):
            return sorted((c*side,d*side))
        fill(-31,31,*depth(6,7))
        fill(-31,31,*depth(28,30))
        for end in (-1,1):
            def between(x,y):
                return sorted((end*x,end*y))
            fill(*between(31,34),*depth(6,30))
            fill(*between(82,84),*depth(6,30))
            fill(*between(84,144),*depth(6,11))
            for x in (32.5,83):
                box(*between(x-1,x+1),*depth(29.9,30),0,1.1,"green",True)
        box(-144,144,*depth(2.9,3),0,.006,"brass")
        box(-31,31,*depth(29.90,30),0,1.12,"clear",True)
        box(-31,31,*depth(29.87,30),1.12,1.18,"brass")
    for x in range(-143,144,3):
        if 56.4<=abs(x)<=59.6:
            continue
        box(x-.014,x+.014,-6,6,0,.003,"vein")
    for x in range(-141,142,6):
        for z in (-2.4,2.4):
            box(x-2.35,x+2.35,z-.09,z+.09,H-.04,H,"lamp")
    s.save("branches_walk","Study 12. Centre walk with both lounge entrances.",
           (0,0,0),(355,140,28))


def landing(south):
    """Fit each end to its own bank line, without a step between the galleries."""
    s = Shell("SpanEnds")
    box = s.box
    cx,cz = (6501.69,-4890) if south else (6446.47,-5210)
    c,t = .985528318,.169510871
    for side in (-1,1):
        origin = 6179.303 if side<0 else 6679.303
        def edge(z):
            return origin-cx+(-side*84.6+t*(cz+z+5310.527))/c
        def part(l,r,a,b):
            def pos(x,z):
                return edge(z) if x is None else side*x
            pts = [(pos(x,z),z) for x,z in ((l,a),(l,b),(r,b),(r,a))]
            if side<0:
                pts.reverse()
            s.b.slab(pts,-.68,0,s.m["stone"],solid=True)
        # A shaft and stair on either side of the through walk. The opening
        # between the two flights is clear on every upper floor.
        part(144,147,-30,30)
        part(155,None,-30,30)
        for a,b in ((-30,-18),(-6,6),(18,30)):
            part(147,155,a,b)
        for z in (-30,30):
            l,r=sorted((144*side,edge(z)))
            box(l,r,z-.06,z+.06,0,1.10,"green",True)
            box(l,r,z-.08,z+.08,1.10,1.16,"brass")
        for z in (-2.95,2.95):
            l,r=sorted((side*144,edge(z)))
            box(l,r,z-.05,z+.05,0,.006,"brass")
    s.save("branches_s_end" if south else "branches_n_end",
           "Fitted crossing ends at the 84.6 m bank line.",(0,0,0),(375,170,18))


def stack():
    """Study 31 west end. The whole stack is 8 by 12 m, including its lift."""
    s = Shell("SharedStair")
    box = s.box
    top = STOREY*6
    box(0,8,0,12,-.68,0,"stone",True)
    box(0,8,0,12,top-1.28,top,"soffit",True)
    box(0,.2,0,12,0,top,"green",True)
    box(7.8,8,0,12,0,top,"stone",True)
    box(.2,7.8,10.67,12,0,top,"stone",True)
    box(4.8,5,3.69,10.67,0,top,"green",True)
    box(2.4,2.6,3.69,8.19,0,top,"green",True)
    box(5,7.8,6.69,10.67,0,top,"slate",True)
    for a,b in ((5,5.9),(7.1,7.8)):
        box(a,b,3.69,4.12,0,top,"green",True)
    for i in range(6):
        y = i*STOREY
        if i:
            box(.2,7.8,0,3.69,y-.68,y,"stone",True)
        box(5.9,7.1,3.69,4.12,y+2.10,y+STOREY-.15,"green",True)
        box(5.9,7.1,3.69,4.12,y+STOREY-.15,y+STOREY,"brass",True)
        box(5.6,7.4,3.60,3.69,y+2.17,y+2.30,"brass")
        box(.6,7.4,1,1.16,y+3.71,y+3.80,"lamp")
        if i==5:
            break
        box(.2,4.8,8.19,10.67,y+2.34,y+2.54,"stone",True)
        box(.7,4.3,9.3,9.47,y+2.28,y+2.34,"lamp")
        for k in (0,1):
            a = .2+2.4*k
            b = a+2.2
            z0,z1 = (8.19,3.69) if k else (3.69,8.19)
            y0 = y+k*2.54
            y1 = y0+2.54
            corners = [(a,z0),(a,z1),(b,z1),(b,z0)]
            heights = [y0,y1,y1,y0]
            if k:
                corners.reverse()
            s.b.slab(corners,0,0,s.m["soffit"],solid=True,
                     top_y=heights,bottom_y=[h-.20 for h in heights])
            for j in range(16):
                lo,hi = sorted((z0+(z1-z0)*j/16,z0+(z1-z0)*(j+1)/16))
                h = y0+(j+1)*.15875
                box(a,b,lo,hi,h-.174,h,"stone")
                nose = hi if k else lo
                box(a,b,nose-.02,nose+.02,h-.022,h+.005,"slate")
            for x in (a+.08,b-.08):
                s.b.beam((x,y0+.94,z0),(x,y1+.94,z1),.065,.065,s.m["brass"])
                for t in (.1,.5,.9):
                    z,h=z0+t*(z1-z0),y0+2.54*t
                    box(x-.03,x+.03,z-.03,z+.03,h,h+.94,"slate")
    for a,b,y in ((2.6,4.8,0),(.2,2.4,5*STOREY)):
        box(a,b,3.57,3.69,y,y+1.09,"green",True)
        box(a,b,3.55,3.71,y+1.09,y+1.16,"brass")
    s.save("branches_stair","Study 31. Ten flights, six landings and a 3 m shaft.",
           (4,-6,14),(24,26,39))


def shaft():
    """A gallery entrance at level one and a second door onto every private foyer."""
    s = Shell("EstateShaft")
    box = s.box
    top = STOREY*6
    for x in (-1.5,1.28):
        box(x,x+.22,-1.5,1.5,0,top,"green",True)
    for a,b in ((-1.28,-.60),(.60,1.28)):
        for z in (-1.5,1.07):
            box(a,b,z,z+.43,0,top,"walnut",True)
    # The car is 1.60 m wide. Keep its path clear behind the front jambs.
    box(-.60,.60,-1.5,-1.07,2.10,top,"green",True)
    for i in range(6):
        y = i*STOREY
        box(-.6,.6,1.07,1.50,y+2.10,y+STOREY-.16,"walnut",True)
        box(-.6,.6,1.07,1.50,y+STOREY-.16,y+STOREY,"stone",True)
        for x in (-1.44,1.37):
            box(x,x+.07,-1.52,-1.5,y+.20,y+3.1,"brass")
        box(-1.5,1.5,-1.52,-1.50,y+3.1,y+3.17,"brass")
    box(-1.5,1.5,-1.5,1.5,-.68,0,"stone",True)
    box(-1.5,1.5,-1.5,1.5,top-.68,top,"stone",True)
    box(-.59,.59,-1.56,-1.50,2.30,2.4,"lamp")
    s.save("branches_estate_shaft","Study 15. Private lift through six estate landings.",
           (0,0,15),(17,18,36))


def cabin():
    for door in (False,True):
        name = "branches_leaf" if door else "branches_car"
        s = Shell("BronzeDoor" if door else "PrivateCar")
        box = s.box
        if door:
            box(-.03,.03,-.6,.6,0,2.10,"walnut")
            for z in (-.59,-.013,.55):
                box(-.038,.038,z,z+.035,0,2.1,"brass")
            box(-.04,.04,-.59,.59,1,1.05,"brass")
        else:
            box(-1.05,1.05,-.80,.80,-.12,0,"boards")
            box(-1.05,1.05,-.80,.80,2.32,2.40,"green")
            box(-.78,.78,-.50,.50,2.29,2.32,"lamp")
            for z in (-.80,.74):
                box(-1.05,1.05,z,z+.06,0,2.32,"walnut")
                box(-.95,.95,z-.03,z+.09,1,1.06,"brass")
        oc.export(name,[s.b.seen],notes="Study 15. Collision supplied by the lift.")
        oc.preview(name,(5,5,4),shots=(("front",25,20),("back",205,24)),middle=(0,0,1))


if __name__ == "__main__":
    estate(False)
    estate(True)
    arch()
    arch(north=True)
    lounge()
    promenade()
    landing(False)
    landing(True)
    stack()
    shaft()
    cabin()
