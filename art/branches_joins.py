"""Upper approaches to the two crossings. Dimensions from studies 32, 33 and 36."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.extend([str(HERE),str(HERE.parent/"tools")])
from branches_homes import Shell, H, STOREY, gallery
from branches_layout import row, OMIT
from branches_rings import gallery_ring
from branches_outline import cuts, outline, width


def build(site):
    s = Shell("UpperApproach"+site)
    bank = site[0]
    west = bank=="W"
    north = site[1]!="4"
    origin = (0,180,300,480)[int(site[1])-1]
    face = 1 if west else -1
    crossings = outline(bank,16 if north else 18)

    for n in range(1,12):
        y = n*STOREY
        r = n//3
        contour = outline(bank,8+2*r)
        def floor(x,u,v,z):
            s.box(x,u,v,z,y-.13,y,"stone",True)
            s.box(x,u,v,z,y+H,y+STOREY-.13,"soffit",True)

        if site!="E1":
            # The level above the school and shops joins both end walks.
            # Keep the passage over the roof of each of the retail strips.
            l,h = width(contour,origin-90)
            if r==0:
                l,h = -84.6,84.6
            elif r==1:
                if west:
                    h = 84.6 if north else 76
                else:
                    l = -84.6
            floor(l,h,-120,-60)
            for v in range(-117,-60,6):
                for u in range(-42,45,6):
                    s.box(u-1.9,u+1.9,v-.09,v+.09,y+H-.05,y+H,"lamp")
            for u in range(-40,41,10):
                s.box(u-.07,u+.07,-120,-60,y,y+.005,"tile")

        # Extend the missing family positions out to the skewed bridge
        # joint. Higher up, the former landings follow the stepped wing.
        _,_,middle,end = row(r,True)
        for i in OMIT[site]:
            v = 30*i-60
            inner = middle if i in (1,2) else end
            if n>=6:
                # No bridge on these levels. Stop the open landing at its
                # actual guard, not the outer line of an omitted 19 m home.
                for a,b,l,h,p,q in cuts(contour,origin+v,origin+v+30):
                    x,u = (h,q) if west else (-l,-p)
                    if min(x,u)<=inner+.01:
                        continue  # the gallery itself reaches the rail
                    corners = [(face*inner,a-origin),(face*inner,b-origin),
                               (face*u,b-origin),(face*x,a-origin)]
                    if not west:
                        corners.reverse()
                    for low,high,role in ((y-.13,y,"stone"),(y+H,y+STOREY-.13,"soffit")):
                        s.b.slab(corners,low,high,s.m[role],solid=True)
                continue
            outer = 84.6
            floor(*sorted((face*inner,face*outer)),v,v+30)
            for z in range(v+3,v+30,6):
                mid = face*(outer+inner)*.5
                s.box(mid-1.6,mid+1.6,z-.08,z+.08,y+H-.04,y+H,"lamp")

        # The two brass margins mark the edge of the six-metre route.
        # W4 turns around the south face of the stair on floors 4-6.
        if n<6 and site!="E1":
            points = crossings
            if site=="W4" and r==0:
                points = [(u,(420.527+.169510871*u+d)/.985528318)
                          for u,d in ((60,-3),(84.6,-3),(84.6,3),(60,3))]
                for x,d in ((57,3),(63,-3)):
                    s.box(x-.05,x+.05,-57.75,(420.527+.169510871*60+d)/.985528318-origin,
                          y+.005,y+.013,"brass")
            for a,b in zip(points,points[1:]+points[:1]):
                if abs(a[0]-b[0])<.03:
                    continue
                def p(pt):
                    u,v = pt
                    return u,y+.009,v-origin
                s.b.beam(p(a),p(b),.10,.008,s.m["brass"])
    s.save("branches_joint_"+site.lower(),"Upper approaches, "+site+".",
           (0,25,25),(222,222,78))


if __name__=="__main__":
    gallery(school=True,tall=True)
    gallery_ring(0,school=True)
    for key in OMIT:
        build(key)
