"""The downstream face of West 4 and East 4. The original walls, core
plates and columns in branches_w1.foundations carry the structure. This
dresses their exposed faces up to the existing capitals. Run in Blender."""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art"))
from branches_w1 import oc, Build, bl, Land

COLOURS = {
    "ashlar": "#b8a88e", "ledge": "#a09179", "rock": "#81735f",
    "limestone": "#e4d6b7", "reveal": "#5b605a", "green": "#254a43",
    "brass": "#bd944c", "lamp": "#ffda98", "moss": "#708356", "olive": "#87944e",
    "holly": "#335d42", "bark": "#80684d", "willow": "#587843", "sage": "#a2b372",
    "blade": "#3e655d", "lip": "#769285"
}


def build(side):
    oc.reset()
    site = "W4" if side < 0 else "E4"
    b = Build("Stonework" + site)
    screens = Build("Louvers",solid_name=None)
    m = {role: oc.mat(role, colour, rough=.82) for role, colour in COLOURS.items()}
    land = Land(json.loads((ROOT/"mods/base/maps/region.json").read_text(encoding="utf-8")))
    with (ROOT/"staging/chatgpt/branches_foundation_pads.csv").open(encoding="utf-8") as f:
        pads = [p for p in csv.DictReader(f) if p["garden"] == site]
    centre = next(p for p in pads if p["pad"] == site+"-C5")

    def grade(u,v):
        return land.at((float(centre["map_x_m"])+.985528318*u+.169510871*v,
                        float(centre["map_z_m"])-.169510871*u+.985528318*v))

    def band(x,z,y0,y1,w,d,role,solid=False):
        b.box((x,(y0+y1)*.5,z),(w,y1-y0,d),m[role],solid=solid)

    def core(x):
        # The original pad stands half a metre proud of the core. Keep
        # the new skirt on its shoulder and the service gaps open.
        foot = grade(x,49)+.4
        spring = foot+3.55
        band(x,49,foot,foot+.46,12.32,11.32,"rock")
        for j in range(4):
            y = foot+.46+.68*j
            for k in range(6):
                role = ("rock","ledge","ashlar","ledge","ashlar")[(2*j+k)%5]
                band(x-5.1+k*2.04,54.55,y,y+.656,2.02,.14+.025*((k+j)%3),role)
            for sign in (-1,1):
                band(x+sign*6.04,49,y,y+.656,.155,11.02,"ledge" if j%2 else "ashlar")
        band(x,49,spring-.38,spring-.13,12.38,11.38,"limestone")
        band(x,49,spring-.13,spring,12.29,11.29,"reveal")
        # Deep light and shade across the flutes, with angle returns
        # down each flank. The cap stops below the original soffit.
        for i in range(-3,4):
            u = x+1.76*i
            b.slab([(u-.48,54.48),(u+.48,54.48),(u+.31,54.67),(u-.31,54.67)],
                   spring,32.68,m["limestone"])
            band(u,54.675,spring+.31,32.28,.13,.029,"ledge")
            band(u,54.58,32.22,32.68,1.18,.34,"ashlar")
        for sign in (-1,1):
            for z in (45,47,49,51,53):
                band(x+sign*6.047,z,spring,32.68,.135,.75,"ashlar")
                band(x+sign*6.12,z,spring,32.68,.04,.47,"limestone")
            # A green recess and shielded amber sconces either side of
            # the access lane. Face the terraces, away from the river.
            u=x+sign*3.52
            band(u,54.685,spring+.03,spring+3.72,.74,.08,"green")
            band(u,54.774,spring+.90,spring+2.97,.34,.12,"lamp")
            for dy in (.77,2.99):
                band(u,54.81,spring+dy,spring+dy+.14,.65,.36,"brass")
            band(u,54.838,spring+.88,spring+3.01,.063,.046,"green")
            oc.marker(f"Wash_{int(x+50)}_{sign+1}",bl((u,spring+1.91,55.99)))
        band(x,49,32.66,32.95,12.63,11.63,"green")
        band(x,49,32.95,33,12.69,11.69,"brass")

    def garden():
        # Work outwards from the river. Match the old ledges on the line
        # v=60.05. The land rises under them, particularly on the east.
        # A planted return on the river side leaves access under the hall.
        def bush(u,v,y,r,h,role):
            b.seen.lathe((u*side,-v),[(y-.06,.48*r),(y+.4*h,r),(y+.78*h,.83*r),
                                        (y+h,.32*r)],7,m[role],turn=16,squash=(1,.79))

        def tree(u,v,y,scale):
            # Open multi-stem canopies on the two shelves nearest daylight.
            b.solid.lathe((side*u,-v),[(y-.08,.21),(y+3.66*scale,.18)],7,m["rock"])
            for j,(dx,dv,h) in enumerate(((-1.12,.22,4.48),(.14,-.38,5.59),(1.25,.05,3.98))):
                b.seen.lathe((side*u,-v),[(y-.06,.134*scale),(y+h*scale,.061)],7,m["bark"],
                             lean=(side*dx/h,-dv/h))
                bush(u+dx*scale,v+dv*scale,y+(h-1.26)*scale,1.79*scale,2.48*scale,
                     ("willow","olive","holly")[j])

        for i in range(4):
            u = 16*i-16
            base = grade(side*u,72) + (2 if i<2 else 3)*1.8-.61
            for k in range(5):
                edge = 60.05-4.58*k
                rear = edge-4.58
                lo = u-8
                hi = u+8 if i<3 else 41.42
                h = base+1.8*(k+1)
                bottom = min(grade(side*p,z) for p in (lo,hi) for z in (edge,rear))-.32
                # A splayed leading corner and a heavy cap, with no turf
                # below the stone. Carry collision through the entire fill.
                corners = [(lo,rear),(hi,rear),(hi,edge),(lo,edge)]
                plan = [(side*x,z) for x,z in corners]
                b.slab(plan,bottom,h-.16,m["ledge"],solid=True)
                b.slab(plan,h-.16,h,m["moss"],solid=True)
                start=lo+.02
                count=5+(k+i)%2
                step=(hi-start)/count
                for n in range(count):
                    mid=start+(n+.5)*step
                    band(side*mid,edge+.054,h-1.79,h-.37,step-.033,.17+.046*((n+k)%3),
                         ("ledge","ashlar","rock","ashlar","ledge")[(3*n+i+k)%5])
                band(side*(start+hi)*.5,edge+.10,h-.39,h-.145,hi-start-.012,.35,"limestone")
                # Vary the length and density of each planted run. Pale new
                # growth on the lip reads against the darker plants behind.
                for n in range(4):
                    x = u-5.9+3.74*n+.37*((i+k+n)%3)
                    if (i+2*k+3*n)%5==0:
                        continue
                    v = edge-1.04-.34*((n+i)%3)
                    size=1.13+.36*((n+k+i)%3)
                    bush(x,v,h,size,.71+size*.43,"holly" if k>1 else "willow")
                    bush(x+.73,v+.47,h,size*.66,.84,"olive" if n%2 else "sage")
                if k==0 and i in (1,2,3):
                    tree(u-2.37,edge-2.62,h,.95 if i==1 else 1.12)
                if k==1 and i in (0,2):
                    tree(u+3.29,edge-2.51,h,.88)
                if k==2 and i in (1,3):
                    tree(u+2.06,edge-2.66,h,.82)
                if i == 0:
                    # Wrap the planting down the river-facing end. Leave
                    # more than six metres between the toe and the core.
                    for j in range(1,k+3):
                        x0 = lo-j*1.76
                        x1 = x0+1.76
                        step_h = h-1.8*j
                        floor = min(grade(side*x0,z) for z in (rear,edge))-.4
                        outline = [(x0,rear),(x1,rear),(x1,edge),(x0+.46,edge),(x0,edge-.46)]
                        ring = [(x*side,v) for x,v in outline]
                        b.slab(ring,floor,step_h-.14,m["ashlar" if j%2 else "ledge"],solid=True)
                        b.slab(ring,step_h-.14,step_h,m["moss"],solid=True)
                        band(side*(x0+.88),edge+.04,step_h-.34,step_h-.14,1.73,.23,"limestone")
                        band(side*(x0-.02),edge-2.51,step_h-.34,step_h-.14,.21,4.11,"limestone")
                        if (k+j)%4 != 1:
                            bush(x0+.92,edge-1.94,step_h,.88,1.02,"willow")
                            bush(x0+.82,edge-2.86,step_h,.75,.86,"sage")
        # The gap between the outer cores and the continuous outer wall
        # is a through route. Leave the ground there and behind v=37 clear.

    def arcade(piers):
        # Four shallow openings link the existing front supports. A single
        # swept spandrel per bay has a faceted soffit, with no overlapping
        # stacked blocks. The river arch and its abutments are separate.
        for left,right in zip(piers,piers[1:]):
            start,end=left+.96,right-.96
            curve=[]
            for n in range(13):
                t=n/12
                curve.append((start+(end-start)*t,27.55+4.36*4*t*(1-t)))
            b.extrude([(0,40.49),(0,42.20)],curve+[(end,33.95),(start,33.95)],
                      m["ashlar"],solid=True)
            for dy,height,z,role in ((0,.52,42.31,"limestone"),(.54,.16,42.28,"reveal")):
                strip=[(x,y+dy) for x,y in curve]+[(x,y+dy+height) for x,y in reversed(curve)]
                b.extrude([(0,42.17),(0,z)],strip,m[role])
            # High ventilation screens sit back from the arches. Their
            # downward-turned blades break the sightline into the rows
            # behind, while the through route at grade stays open.
            x=(left+right)/2
            foot=18.52 if x*side<0 else 21.68
            span=right-left
            for i in range(18):
                y=33.41-i*.86
                if y<foot+.32:
                    break
                shape=[(-.33,y-.35),(.33,y+.11),(.33,y+.29),(-.33,y-.17)]
                screens.extrude([(left,37.86),(right,37.86)],shape,m["blade"],faces={3:m["lip"]})
            for j in range(5):
                u=left+span*j/5
                screens.box((u,(33.95+foot)/2,38.25),(.21,33.95-foot,.29),m["green"])
            screens.box((x,foot,37.86),(span,.44,.87),m["green"])
            b.hit((x,(33.95+foot)/2,37.86),(span,33.95-foot,.69))
        band(0,42.18,33.31,33.75,88.13,.49,"green")
        band(0,42.32,33.25,33.32,88.19,.30,"brass")
        for x in piers:
            # A fluted pier on the existing bearing, returning around the
            # ends. Its lower section is buried in the planted bank.
            floor = grade(x,41)-.34
            band(x,41.29,floor,33.95,1.92,1.85,"ashlar",True)
            band(x,41.36,27.21,27.61,2.85,2.55,"limestone")
            band(x,41.36,26.97,27.21,2.53,2.34,"green")
            for offset in (-.73,.73):
                band(x+offset,42.26,floor+.16,26.97,.29,.24,"limestone")
            h = 24.4 if abs(x)<40 else 18.7
            if x*side<0 and abs(x)<40:
                h=22.13
            band(x,42.31,h-1.41,h+1.41,.67,.24,"green")
            band(x,42.48,h-1.14,h+1.14,.34,.16,"lamp")
            for dy in (-1.28,1.16):
                band(x,42.50,h+dy,h+dy+.12,.64,.44,"brass")
            oc.marker("Wash_Pier_"+str(int(x+50)),bl((x,h,43.71)))

    def pier(p):
        x = -side*float(p["toward_river_m"])
        z = float(p["downstream_m"])
        y = float(p["pad_top_y_m"])
        band(x,z,y,y+.82,1.61,1.61,"rock")
        band(x,z,y+.82,y+2.15,1.50,1.50,"ashlar")
        band(x,z,y+2.15,y+2.43,1.58,1.58,"green")
        band(x,z,y+2.43,y+2.50,1.55,1.55,"brass")
        # Paired haunches echo the fork of the riverwalk light. Only the
        # projecting concrete high above the pedestrian lane adds collision.
        for sign in (-1,1):
            b.beam((x,28.12,z),(x+sign*4.04,33.48,z),1.02,1.04,m["limestone"],solid=True)
            b.beam((x,28.12,z+.52),(x+sign*4.04,33.48,z+.52),.09,.27,m["ledge"])
            band(x+sign*4.04,z,33.05,33.95,2.12,1.64,"ashlar",True)
        band(x,z,27.91,28.35,1.66,1.66,"green")
        band(x,z,28.35,28.47,1.64,1.64,"brass")
        band(x,z,32.85,33,2.78,2.78,"reveal")

    for x in (-47.5,47.5):
        core(x)
    row = [p for p in pads if float(p["downstream_m"]) == 40]
    assert len(row) == 5
    for pad in row:
        pier(pad)
    garden()
    arcade(sorted(-side*float(p["toward_river_m"]) for p in row))
    name = "branches_masonry_"+site[0].lower()
    record = oc.export(name,[b.seen,screens.seen,b.solid],
                       notes=site+" downstream cores, planted retaining walls and open garden arcade.")
    oc.preview(name,record["size_m"],shots=(("bank",16,10),("flank",-60,18)),
               middle=bl((0,20,48)))


if __name__ == "__main__":
    build(-1)
    build(1)
