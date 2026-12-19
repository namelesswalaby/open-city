"""Close the twelve-storey wings on the measured perimeter in study 33.
Use horizontal strips at changes of slope to leave the eight lights open.
"""
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.extend([str(HERE),str(HERE.parent/"tools")])
from branches_homes import Shell, H, STOREY
from branches_outline import outline, cuts, width
from branches_layout import OMIT, row
import oc_build as oc

ROOF = 12*STOREY
PONDS = (0,180,300,480)


def strip(s,a,b,l,r,p,q,low,high,mat,hit=True):
    # Positive x to the east. Blender's Y points *up* the bank.
    if b-a<.001 or max(r-l,q-p)<.003:
        return
    poly = [(l,a),(p,b)]
    if q-p>.003:
        poly.append((q,b))
    if r-l>.003:
        poly.append((r,a))
    s.b.slab(poly,low,high,s.m[mat],solid=hit)


def beam(s,a,b,y,w,h,mat,solid=False):
    if math.dist(a,b)>.025:
        s.b.beam((a[0],y,a[1]),(b[0],y,b[1]),w,h,s.m[mat],solid=solid)


def lite(s,mat,name,alpha):
    pane = oc.mat(name,mat)
    pane.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = alpha
    pane.diffuse_color[3] = alpha
    pane.use_backface_culling = True
    s.m[name] = pane


def roof(bank):
    s = Shell("AtriumRoof"+bank)
    lite(s,"#83c6c6","daylight",.26)
    perimeter = outline(bank,14)
    gardens = [outline(bank,i) for i in (26,37,48,59)]
    pts = sorted(set(v for panel in [perimeter]+gardens for u,v in panel))
    for a,b in zip(pts,pts[1:]):
        if b-a<.001:
            continue
        l,r = width(perimeter,a+.0001)
        p,q = width(perimeter,b-.0001)
        hole = next((g for g in gardens if min(v for u,v in g)<(a+b)/2<max(v for u,v in g)),None)
        if hole is None:
            strip(s,a,b,l,r,p,q,ROOF-.14,ROOF,"stone")
        else:
            x1,x2 = width(hole,a+.0001)
            x3,x4 = width(hole,b-.0001)
            strip(s,a,b,l,x1,p,x3,ROOF-.14,ROOF,"stone")
            strip(s,a,b,x2,r,x4,q,ROOF-.14,ROOF,"stone")
            strip(s,a,b,x1,x2,x3,x4,ROOF-.18,ROOF-.10,"daylight")
    for garden in gardens:
        for a,b in zip(garden,garden[1:]+garden[:1]):
            beam(s,a,b,ROOF-.25,.72,.50,"green",True)
            beam(s,a,b,ROOF-.018,.16,.036,"brass")
        # Glazing bars follow each asymmetric opening. Space the trusses
        # from the ends of the actual glass, including the clipped W3/E3.
        z0,z1 = min(v for u,v in garden),max(v for u,v in garden)
        n = math.ceil((z1-z0)/4)
        for i in range(1,n):
            v = z0+i*(z1-z0)/n
            l,r = width(garden,v)
            deep = i%3==1
            s.box(l,r,v-.095,v+.095,ROOF-(.62 if deep else .31),ROOF,"green")
            if deep:
                s.box(l,r,v-.16,v+.16,ROOF-.66,ROOF-.61,"brass")
        for a,b,l,r,p,q in cuts(garden,z0,z1):
            for k in (.25,.5,.75):
                beam(s,(l+(r-l)*k,a),(p+(q-p)*k,b),ROOF-.13,.11,.19,"green")
    # Close the space over each stair without blocking the top flight.
    for origin in PONDS:
        for u in (-47.5,47.5):
            for v in (origin-49,origin+49):
                s.box(u-6.5,u+6.5,v-6,v+6,ROOF-STOREY+H,ROOF-.14,"soffit",True)
    s.save("branches_roof_"+bank.lower(),"Study 33. Four glazed openings at +110.55.",
           (0,ROOF,-240),(810,810,115))

def outside(s,a,b,y,guard=True):
    # Limestone band seats on the ceiling zone below the terrace.
    beam(s,a,b,y-.36,.24,.69,"stone")
    beam(s,a,b,y-.62,.28,.13,"green")
    beam(s,a,b,y-.10,.26,.06,"brass")
    if guard:
        beam(s,a,b,y+.53,.095,1.06,"clear",True)
        beam(s,a,b,y+1.10,.13,.08,"brass")
        beam(s,a,b,y+.08,.14,.16,"green")
        length = math.dist(a,b)
        n = max(1,round(length/3))
        for i in range(n):
            u,v = (l+(r-l)*i/n for l,r in zip(a,b))
            s.box(u-.042,u+.042,v-.042,v+.042,y,y+1.10,"green")


def loggia(s,p,q,y,south):
    # A garden box is hung OUTSIDE the rail. Keep the full gallery clear.
    # The back of the seat sits well inboard, facing the valley.
    length = math.dist(p,q)
    if length<13 or abs(q[0]-p[0])<.85*length:
        return
    if p[0]>q[0]:
        p,q = q,p
    dx,dz = (q[0]-p[0])/length,(q[1]-p[1])/length
    side = 1 if south else -1
    seed = int(abs(p[0]+q[1]+y)*100)
    centre = length*(.40+.04*(seed%6))
    def point(t,d):
        return p[0]+dx*(centre+t)+dz*side*d, p[1]+dz*(centre+t)-dx*side*d
    def bar(l,r,d,h,w,thick,material,hit=False):
        beam(s,point(l,d),point(r,d),y+h,w,thick,material,hit)
    bar(-1.65,1.65,-.27,.16,.54,.38,"green")
    bar(-1.68,1.68,-.29,.38,.53,.06,"brass")
    for i in range(5):
        t = (i-2)*.61
        x,z = point(t,-.36)
        h = y+.60+.055*((seed+i*7)%5)
        s.b.seen.lathe((x,-z),[(y+.38,.20),(h-.12,.36),(h,.12)],5,
                       [s.m["laurel"],s.m["sage" if (seed+i)%3 else "bud"]],turn=i*9)
        if (seed+i)%3==1:
            x,z = point(t,-.56)
            s.b.seen.lathe((x,-z),[(y-.37-.12*(i%4),.05),(y+.20,.21),(y+.56,.22)],
                           5,[s.m["laurel"],s.m["sage"]],turn=18)
    # Avoid the junction with the last row of apartments at the narrow tip.
    if length<18 or abs(p[0]+q[0])>42 or any(
            (point(t,4.7)[1]-(540 if south else -60))*side<2 for t in (-2,2)):
        return
    bar(-2.92,2.66,3.12,.009,3.27,.018,"green")
    bar(-2.84,2.58,3.12,.021,3.11,.006,"tile")
    for offset in (1.69,4.55):
        bar(-2.75,2.48,offset,.027,.045,.006,"brass")
    bar(-1.95,1.95,3.8,H-.065,1.58,.13,"walnut")
    bar(-1.68,1.68,3.22,H-.14,.065,.03,"lamp")
    for t in [-1.2,.94]:
        bar(t-.07,t+.07,3.78,.17,.58,.31,"brass")
    bar(-1.59,1.34,3.81,.33,.77,.12,"walnut")
    # Collision follows the bench. Keep the gap visible between the feet.
    a,b = point(-1.59,3.81),point(1.34,3.81)
    s.b.beam((a[0],y+.28,a[1]),(b[0],y+.28,b[1]),.77,.5,s.m["walnut"],solid=True,seen=False)
    for i in range(4):
        t = -1.56+.72*i
        bar(t,t+.70,3.70,.445,.64,.165,"tile")
        # Back pads slope 11 degrees away from the occupant.
        x,z = point(t+.35,3.94)
        a,b = point(t+.35,4.07)
        s.b.beam((x,y+.46,z),(a,y+1.08,b),.69,.17,s.m["green"],solid=True)
    for t in [-1.59,1.34]:
        bar(t-.042,t+.042,3.77,.54,.66,.31,"oak")
    bar(1.46,1.78,3.75,.25,.32,.46,"green")
    bar(1.42,1.82,3.75,.51,.45,.06,"stone",True)
    # A ceramic planter anchors one end of the bay, beside the seat.
    x,z = point(-2.22,3.82)
    s.b.seen.lathe((x,-z),[(y+.024,.31),(y+.55,.42),(y+.62,.43)],8,
                   [s.m["walnut"],s.m["brass"]])
    s.b.hit((x,y+.32,z),(.68,.6,.68))
    for j in range(4):
        h = .94+.25*((j+seed)%4)
        a,b = point(-2.22+.26*math.cos(2.4*j),3.82+.32*math.sin(2.4*j))
        s.b.seen.lathe((a,-b),[(y+.56,.105),(y+h-.24,.28),(y+h,.09)],6,
                       [s.m["laurel"],s.m["sage" if j%2 else "bud"]],turn=18*j)


def cap(s,perimeter,a,b,y):
    """Round the end of the bank on the actual line of its setbacks."""
    for v,z,l,r,p,q in cuts(perimeter,a,b):
        strip(s,v,z,l,r,p,q,y-.68,y,"boards")
        strip(s,v,z,l,r,p,q,y+H,y+STOREY-.14,"soffit")
        # Set a darker border back from the glass and keep the long
        # timber runs readable from the side without adding a texture.
        if min(r-l,q-p)>4:
            for edge,sign in (((l,p),1),((r,q),-1)):
                x,u = edge
                a0,a1 = sorted((x+sign*.24,x+sign*.90))
                b0,b1 = sorted((u+sign*.24,u+sign*.90))
                strip(s,v,z,a0,a1,b0,b1,y+.002,y+.012,"oak",False)
        if z-v>1.2 and min(r-l,q-p)>4:
            strip(s,v,v+.028,l+.95,r-.95,l+.95,r-.95,y+.001,y+.006,"oak",False)
        for x,u in ((l,p),(r,q)):
            outside(s,(x,v),(u,z),y)
            # Leave the curved terraces open to the view. Slender piers
            # frame the last windows at the river and forest.
            s.box(x-.16,x+.16,v-.16,v+.16,y,y+H,"green",True)
    for u,v in zip(perimeter,perimeter[1:]+perimeter[:1]):
        if a<=u[1]<=b and a<=v[1]<=b:
            loggia(s,u,v,y,a==540)
        if a<=u[1]<=b and not -60<=u[1]<=540 and abs(v[1]-u[1])<.001:
            outside(s,u,v,y)


def bounds(station):
    for i,c in enumerate(PONDS):
        if abs(station-c)<60:
            return i+1, int((station-c+60)//30)
    return 0,0


def lower(s,bank):
    """Close the exposed hall ends at +34.35, clear of the track and lake walk."""
    y = -15.24
    box = s.box
    for v in (60,360):
        # Continue the hall floor under the link. At W1 the existing
        # platform and depressed track already run 24 m beyond the bay.
        if bank=="W" and v==60:
            box(-84.6,18,v,84,y-.4,y,"stone",True)
            box(45,84.6,v,84,y-.4,y,"stone",True)
            box(-84.6,84.6,84,120,y-.4,y,"stone",True)
        elif bank=="E" and v==60:
            from branches_access import upper_floor
            upper_floor(box, y)
        else:
            box(-84.6,84.6,v,v+60,y-.4,y,"stone",True)
        for z in range(v+5,v+60,10):
            for u in range(-56,57,8):
                box(u-2.6,u+2.6,z-.10,z+.10,-.76,-.68,"lamp")
    for v in (-60,540):
        out = 1 if v>0 else -1
        def screen(left,right,z):
            c = math.ceil((right-left)/4)
            box(left,right,z-.18,z+.18,y,y+1.12,"green",True)
            box(left,right,z-.21,z+.21,y+1.12,y+1.20,"brass")
            box(left,right,z-.18,z+.18,-3.60,-.68,"stone",True)
            for i in range(c):
                a = left+(right-left)*i/c
                b = left+(right-left)*(i+1)/c
                box(a,b,z-.07,z+.07,y+1.20,-3.60,"clear",True,
                    {"front" if out>0 else "back":s.m["tint"]})
                box(a,a+.18,z-.25,z+.25,y+1.22,-3.60,"green")
            for h in (-10.2,-6.92):
                box(left,right,z-.20,z+.20,h,h+.14,"green")
        if bank=="W" and v<0:
            screen(-84.6,18,-59.8)
            screen(65,84.6,-59.8)
            # Full headroom on both walks at the north turn.
            box(18,65,-60.06,-59.60,-3.6,-.68,"stone",True)
            for u in (18,65):
                box(u-.10,u+.10,-82.161,-60,y,y+1.1,"green",True)
                box(u-.13,u+.13,-82.161,-60,y+1.1,y+1.17,"brass")
            x = (6205-6179.303+.169510871*82.161)/.985528318
            for a,b in ((18,x-2.12),(x+2.12,55.8),(62.2,65)):
                box(a,b,-82.16,-82.01,y,y+1.1,"green",True)
                box(a,b,-82.17,-82,y+1.1,y+1.17,"brass")
        else:
            screen(-84.6,84.6,v-out*.20)


def edges(bank):
    s = Shell("BankEdge"+bank)
    for name,colour in [("laurel","#315a45"),("sage","#86a978"),("bud","#95b966")]:
        s.m[name] = oc.mat(name,colour)
    lower(s,bank)
    for r in range(4):
        # The drawn 540 m joint rounds to 540.027 on two outlines.
        # Merge it with the end of the straight slab before taking cuts,
        # or the first strip across that setback becomes a diagonal.
        contour = [(u,540 if abs(v-540)<.03 else v)
                   for u,v in outline(bank,8+2*r)]
        north,south = min(v for u,v in contour),max(v for u,v in contour)
        for level in range(3*r,3*r+3):
            y = level*STOREY
            cap(s,contour,north,-60,y)
            cap(s,contour,540,south,y)
        # Horizontal returns beside projecting rooms or end terraces.
        for a,b in zip(contour,contour[1:]+contour[:1]):
            if abs(a[1]-b[1])>.001 or abs(a[0]-b[0])<.04 or not -60<=a[1]<=540:
                continue
            for level in range(3*r,3*r+3):
                # A change in setback leaves a transverse drop even if both
                # longitudinal terraces already have their own glass guards.
                outside(s,a,b,level*STOREY)
        u0 = 84.6 if bank=="W" else -84.6
        steps = [(d+.169510871*u0+sign*30)/.985528318
                 for d in (100.527,420.527) for sign in (-1,1)]
        for v,z,l,h,p,q in cuts(contour,-60,540,steps):
            mid = (v+z)/2
            bay,i = bounds(mid)
            for side,x,u in ((-1,l,p),(1,h,q)):
                river = (side>0)==(bank=="W")
                target = (x+u)/2
                # Keep the skewed joints open, including the full depth of
                # the bridges. The guard returns to the two bridge rails.
                if river and r<2:
                    world_z = .985528318*mid-.169510871*side*84.6
                    if min(abs(world_z-100.527),abs(world_z-420.527))<30:
                        continue
                if bay:
                    _,_,middle,end = row(r,river)
                    inner = (middle if i in (1,2) else end)+19
                    if river and i in OMIT.get(bank+str(bay),()) and r<2:
                        inner = 84.6
                else:
                    inner = 84.6 if r==0 else abs(target)
                for level in range(3*r,3*r+3):
                    y = level*STOREY
                    if level==0 and bay:
                        inner = 84.6
                    elif level==1 and bay and not (river and i in OMIT.get(bank+str(bay),())):
                        inner = 84
                    if min(abs(x),abs(u))>inner+.03:
                        a,b = sorted((side*inner,x))
                        c,d = sorted((side*inner,u))
                        strip(s,v,z,a,b,c,d,y-.68,y,"stone")
                    outside(s,(x,v),(u,z),y,not bay or abs(target)>inner+.05 or
                            (river and i in OMIT.get(bank+str(bay),())))
    s.save("branches_edge_"+bank.lower(),"Plan contours and return terraces of the four rings.",
           (0,30,-240),(810,810,155))

def over_bridge(south):
    # The same straight 60 m depth as the bridge. The last few metres at
    # each end meet the skewed bank, following the line of the landings.
    s = Shell("CrossingRoof")
    cx,cz = (6501.69,-4890) if south else (6446.47,-5210)
    top = STOREY*6
    def edge(side,z):
        origin = 6179.303 if side<0 else 6679.303
        return origin-cx+(-side*84.6+.169510871*(cz+z+5310.527))/.985528318
    strip(s,-30,30,edge(-1,-30),edge(1,-30),edge(-1,30),edge(1,30),
          top-.14,top,"stone")
    for sign in (-1,1):
        a,b = sorted((144*sign,edge(sign,-30)))
        c,d = sorted((144*sign,edge(sign,30)))
        strip(s,-30,30,a,b,c,d,top-1.28,top-.14,"soffit")
        # Cap the outside fascia on the level-seven datum.
        z = sign*29.91
        outside(s,(edge(-1,z),z),(edge(1,z),z),top)
        for i in range(6):
            y = STOREY*i
            u = 158*sign
            for dz in (-25,25):
                s.box(u-.42,u+.42,dz-.42,dz+.42,y,y+STOREY-.68,"stone",True)
                s.box(u-.47,u+.47,dz-.47,dz+.47,y+.22,y+.31,"green")
            beam(s,(-144,sign*30),(144,sign*30),y-.19,.16,.19,"green")
            beam(s,(-144,sign*30),(144,sign*30),y-.31,.19,.05,"brass")
    s.save("branches_crown_"+("s" if south else "n"),
           "Crossing roof, +80.07 at level 7.",(0,top,0),(390,160,95))


if __name__=="__main__":
    for bank in ("W","E"):
        roof(bank)
        edges(bank)
    over_bridge(False)
    over_bridge(True)
