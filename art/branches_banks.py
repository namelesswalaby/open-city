"""The Branches. Build the surveyed garden bays and links in study 36, sheet 03."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from branches_w1 import build, COLOURS, ROOT
from branches_homes import Shell, H, STOREY, gallery
from oc_game import bl
from strokes import paint
import oc_build as oc


def link(school, south=False, west=False):
    """Study 11A, at the midpoint of the 60 m space between two bays."""
    s = Shell("GardenSchool" if school else "LocalShops")
    box = s.box
    for role in ("grass","bark","leaf","shade","holly","sage","bud"):
        s.m[role] = oc.mat(role, COLOURS[role])
    # Leave the track beneath this floor intact. Continue the four bearing
    # walls to the next wall line. The walks on both ends are 5 m wide.
    box(-84.6,84.6,-30,30,-.68,0,"stone",True)
    box(-84.6,84.6,-30,30,H,STOREY,"soffit",True)
    for u in (-84,-65,65,84):
        box(u-.6,u+.6,-30,30,-15.24,-.68,"vein",True)
        if (u>0)==school and not west:
            # The bank turns 9.76 degrees against the east-west crossing.
            # Keep six metres clear over the whole depth of the 1.2 m wall.
            v = ((420.527 if south else 100.527)+.169510871*u)/.985528318-(390 if south else 90)
            box(u-.6,u+.6,-30,v-3.17,0,H,"stone",True)
            box(u-.6,u+.6,v+3.17,30,0,H,"stone",True)
        else:
            box(u-.6,u+.6,-30,30,0,H,"stone",True)
    for a,b in ((-84,-65),(65,84)):
        for v in (-30,30):
            box(a,b,v-.05,v+.05,0,H,"stone",True)
    for u in (-62.5,-57.5,57.5,62.5):
        box(u-.12,u+.12,-30,30,H-.036,H,"green")
        for v in range(-28,30,4):
            box(u-.07,u+.07,v-1.56,v+1.56,H-.046,H-.036,"lamp")
    for u in (-56,56,-64,64):
        box(u-.09,u+.09,-30,30,0,.005,"tile")
    for v in range(-30,30,2):
        box(-65,65,v,v+.022,0,.003,"vein")
    for v in (-27.5,27.5):
        for u in range(-52,53,4):
            box(u-1.53,u+1.53,v-.11,v+.11,H-.05,H,"lamp")
    for v in range(-24,25,4):
        box(-.72,.72,v-.11,v+.11,H-.06,H,"lamp")
    for u in range(-52,0 if school else 53,4):
        if abs(u)>4:
            box(u-.14,u+.14,-1,1,H-.05,H,"lamp")

    def front(a,b,v,door,out,word,colour):
        # Faces the viewer. The clear back of the glazing looks out.
        for low,high in ((a,door-2),(door+2,b)):
            box(low,high,v-.08,v+.08,0,.68,colour,True)
            box(low,high,v-.08,v+.08,2.85,H,"stone",True)
            box(low,high,v-.09,v+.09,.68,.75,"brass")
            box(low,high,v-.03,v+.03,.68,2.85,"clear",True,
                {"front" if out>0 else "back":s.m["tint"]})
            count = max(1,round((high-low)/2.5))
            for i in range(count+1):
                x = low+(high-low)*i/count
                box(x-.05,x+.05,v-.10,v+.10,.67,2.87,colour)
        box(door-2,door+2,v-.10,v+.10,2.85,H,colour,True)
        box(door-2,door+2,v-.22,v+.22,0,.012,"brass")
        paint(s.b,s.m["lamp"],word,(door,3.32,v+out*.14),(out,0),.083,.054)

    for side in (1,-1):
        a,b = (4,53) if side>0 else (-53,-4)
        # The school and clinic share a wall. There is no east through passage.
        if school and side>0:
            box(4,53,-25,-24.84,0,H,"stone",True)
            box(4,53,3.92,4.08,0,H,"stone",True)
            box(52.84,53,-25,25,0,H,"stone",True)
            box(4,4.16,-25,-13,0,H,"tile",True)
            box(4,4.16,-9,25,0,H,"tile",True)
            box(4,4.16,-13,-9,2.85,H,"green",True)
            box(3.9,4.20,-13,-9,0,.012,"brass")
            paint(s.b,s.m["lamp"],"CLINIC",(3.96,3.32,-11),(0,1),.083,.054)
            front(4,53,25,10,1,"SCHOOL","green")
            box(4.16,52.84,-24.84,3.92,.003,.009,"wash")
            box(4.16,52.84,4.08,24.9,.003,.009,"boards")
        else:
            mid = side*28.5
            for end in (-1,1):
                v0,v1 = sorted((4*end,25*end))
                for x in (a,b-.16):
                    box(x,x+.16,v0,v1,0,H,"stone",True)
                back = end*24.92
                box(a,b,back-.08,back+.08,0,H,"stone",True)
                cafe = end>0
                front(a,b,end*4,mid,-end,"CAFE" if cafe else "GROCERY",
                      "walnut" if cafe else "green")
                box(a+.16,b-.16,v0+.17,v1-.17,.003,.009,"boards" if cafe else "plaster")
        for u in range(8,53,6):
            for v in (-20,-14,-8,8,14,20):
                box(u*side-1.42,u*side+1.42,v-.13,v+.13,H-.048,H,"lamp")

    if school:
        # Red walk to the clinic and the short route outward to the school.
        box(-.90,.90,-29.98,0,.004,.009,"oak")
        box(-28.5,0,-.90,.90,.009,.013,"oak")
        box(0,4,-11.9,-10.1,.009,.013,"oak")
        box(-29.4,-27.6,0,4,.014,.018,"oak")
        box(-.85,.85,0,30,.014,.018,"tile")
        box(9.15,10.85,25,32.25,.012,.017,"tile")
        box(0,10.85,31.4,33.10,.017,.020,"tile")
        # The lawn extends into the second court. Retain its asymmetric edge.
        outline = [(2.2,34.55),(29,34.55),(35,36),(37.3,39),(36.6,42.9),
                   (39.9,48),(39.9,50.8),(2.2,50.8)]
        s.b.slab(outline[::-1],.004,.018,s.m["grass"])
        for x,z,r in ((5,42,1.8),(10,48,1.5),(33,45,3.7),(27,40,2.3),(36,49,2),(23,51,1.6)):
            s.b.seen.lathe((x,-z),[(.018,r),(.30,r*.91),(.51,r*.43)],8,
                           [s.m["holly"],s.m["sage"]],turn=x,squash=(1,.68))
        for x,z,r in ((24.5,38.5,2.36),(30.35,40.15,3.25),(18.5,50.6,3.96)):
            s.b.seen.lathe((x,-z),[(0,.32),(2.2,.22),(4.8,.14)],8,[s.m["bark"]])
            s.b.hit((x,2.4,z),(.49,4.8,.49))
            s.b.seen.lathe((x,-z),[(2.8,r*.32),(4,r),(5.5,r*.81),(6.8+r*.26,r*.37)],
                           9,[s.m["shade"],s.m["holly"],s.m["leaf"]],turn=x,
                           lean=(.6,-.25),squash=(1,.86))
    s.save("branches_school" if school else "branches_w_shops" if west else "branches_s_shops" if south else "branches_shops",
           "Garden-facing school and clinic, study 11A." if school else "Garden link, study 32.",
           (0,0,0),(185,125,40))


if __name__ == "__main__":
    build("W2")
    gallery(school=True)
    link(True)
    build("E1")
    build("E2")
    link(False)
    for site in ("W3","E3","W4","E4"):
        build(site)
    link(False,south=True)
    link(False,south=True,west=True)
    # Replace the omitted B shells at each joint with a flush landing.
    s = Shell("GalleryApproach")
    s.box(-9.8,9.8,-15,15,-.13,0,"stone",True)
    s.box(-9.8,9.8,-15,15,H,STOREY,"soffit",True)
    for v in range(-12,15,4):
        s.box(-1.6,1.6,v-.10,v+.10,H-.04,H,"lamp")
    s.save("branches_approach","Half of the 60 m bank landing.",(0,0,0),(39,35,7))
