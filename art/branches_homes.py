"""West 1 at garden level. Build the two reusable shells and the gallery in Blender.

Study 32, sheet 03 uses x along each frontage and z from the gallery to the view.
The gallery itself uses study 05's pond centre. All three floors start at y=0.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import oc_build as oc
from oc_game import Build, wall_pieces


H = 3.80
STOREY = 5.08
PALETTE = {
    "stone": "#e1d5bc", "vein": "#bcab8e", "plaster": "#efe6d3",
    "soffit": "#fff4da", "green": "#254a43", "tile": "#61827a",
    "brass": "#bd944c", "oak": "#ad7951", "walnut": "#694634",
    "boards": "#d2a874", "wash": "#9ebbb2", "slate": "#57665e",
    "lamp": "#ffebbd", "silver": "#a4aca4", "shadow": "#333d39",
    "tint": "#477878", "sky": "#83aca9", "clear": "#d2ece8",
}


class Shell:
    def __init__(self, name):
        oc.reset()
        self.b = Build(name)
        self.partitions = []
        self.lights = []
        self.m = {k: oc.mat(k, c) for k, c in PALETTE.items()}
        # Cull the outside tint from indoors. Keep the reverse of the closed
        # glass mesh transparent without a second camera or a reflection pass.
        for k in ("tint", "sky", "clear"):
            self.m[k].use_backface_culling = True
        clear = self.m["clear"]
        clear.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.0
        clear.diffuse_color[3] = 0.0

    def box(self, x0, x1, z0, z1, y0, y1, role, solid=False, faces=None):
        assert x0 < x1 and z0 < z1 and y0 < y1, (role, x0, x1, z0, z1, y0, y1)
        self.b.box(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2),
                   (x1-x0, y1-y0, z1-z0), self.m[role], solid=solid, faces=faces)

    def wall(self, axis, at, start, end, doors=(), outer=False):
        """Openings are edge pairs. Swing panels stay parked against the jamb."""
        width = .14 if outer else .08
        head = 2.60 if outer else 2.35
        def bar(a, c, s, t, bottom, top, role, solid=False):
            self.box(*( (a,c,s,t) if axis == "x" else (s,t,a,c) ), bottom, top, role, solid)
        if not outer and start==0:
            start=.14 if axis=="z" else .07  # entrance wall or party wall
        if not outer and axis=="x" and end==self.width:
            end-=.07
        self.partitions.append((axis,at,start,end))
        # Cut through the finish and wall for the timber/green architrave.
        # The jambs themselves now fill the last 75 mm either side.
        gaps = [((a+c)/2, c-a+.15, 0, head+.11) for a,c in doors]
        for a,c,y,h in wall_pieces(start, end, 0, H, gaps):
            if y == 0:
                # The entrance skirting returns onto the party walls.
                inset = .07 if outer else 0
                bar(a+inset if a==start else a,c-inset if c==end else c,
                    at-width/2-.012,at+width/2+.012,0,.125,"vein",True)
                y = .125
            bar(a, c, at-width/2, at+width/2, y, h, "stone" if outer else "plaster", True)
        for a,c in doors:
            role = "green" if outer else "oak"
            d = width/2+.03
            for l,r in [(a-.075,a),(c,c+.075)]:
                bar(l,r,at-d,at+d,0,head,role,True)
            bar(a-.075,c+.075,at-d,at+d,head,head+.11,role,True)
            bar(a,c,at-d,at+d,.002,.009,"brass")
            if outer:
                # Entry leaves open inward. The gallery remains clear.
                bar(a,a+.045,at+.08,at+c-a,.01,head-.02,"walnut",True)
                bar(a+.045,a+.054,at+.15,at+c-a-.07,.18,head-.15,"oak")
                bar(a-.14,c+.14,at-.12,at-.08,head+.14,head+.18,"brass")
                bar(c+.18,c+.39,at-.11,at-.07,1.28,1.65,"brass")
                bar(c+.21,c+.36,at-.12,at-.11,1.31,1.62,"green")

    def glazing(self, depth, bays):
        """All fixed lights face +Z. Each slider has one open half."""
        base = .011 if depth>self.depth else .005
        for a,c,opening in bays:
            # Split at architectural mullions, including the open panel jambs.
            cuts = [a,c] + ([] if not opening else list(opening))
            cuts.sort()
            for left,right in zip(cuts,cuts[1:]):
                if opening and (left,right) == opening:
                    continue
                n = max(1,round((right-left)/2))
                # One physical light. The visible glass stops inside the
                # frame, including the last stile at each sliding opening.
                self.b.hit(((left+right)/2,1.4,depth-.02),(right-left,2.8,.04))
                for i in range(n):
                    x = left+i*(right-left)/n
                    r = left+(i+1)*(right-left)/n-(.065 if i==n-1 else 0)
                    self.box(x+.065,r,depth-.04,depth,.10,2.77,"clear",False,{"front":self.m["tint"]})
                    self.box(x,x+.065,depth-.10,depth+.025,base,2.77,"green")
                    self.box(x+.065,r,depth-.075,depth+.015,base,.10,"green")
                self.box(right-.065,right,depth-.10,depth+.025,base,2.77,"green")
            self.box(a,c,depth-.04,depth,2.85,H-.09,"clear",True,{"front":self.m["sky"]})
            self.box(a,c,depth-.10,depth+.025,2.77,2.85,"green",True)
            self.box(a,c,depth-.08,depth+.025,H-.09,H,"green",True)
            if opening:
                self.box(*opening,depth-.12,depth+.02,.005,.01,"brass")

    def rail(self, a, c, depth):
        self.b.hit(((a+c)/2,.56,depth-.05),(c-a,1.12,.10))
        self.box(a-.035,c+.035,depth-.13,depth+.01,1.06,1.12,"brass")
        self.box(a,c,depth-.13,depth,.005,.115,"green")
        n = round((c-a)/2)
        for i in range(n+1):
            x = a+i*(c-a)/n
            self.box(x-.03,x+.03,depth-.12,depth,.115,1.06,"green")
            if i<n:
                self.box(x+.03,x+(c-a)/n-.03,depth-.10,depth-.04,.115,1.06,"clear")

    def room(self, width, depth, terrace, entry, wet):
        box = self.box
        self.width, self.depth = width,depth
        # Finish, slab and ceiling zone from section 04. The gallery carries
        # the structural floor under the homes, including the private terraces.
        # The inner 3.36 m of A already has a solid floor on the garden deck.
        if width == 20:
            box(0,width,0,11.64,-.13,0,"boards",True)
            box(.07,width-.07,11.64,depth,.001,.004,"boards")
            for x in (0,14):
                box(x,x+6,depth,depth+terrace,0,.005,"stone")
        else:
            box(0,width,0,depth,-.13,0,"boards",True)
            box(0,width,depth,depth+terrace,-.13,0,"stone",True)
        # Leave the final 13 cm for the next floor's finish.
        box(0,width,0,depth,H,STOREY-.13,"soffit",True)
        box(0,width,depth,depth+terrace,H,STOREY-.13,"oak",True)
        box(0,width,depth+terrace,depth+terrace+.03,H,STOREY,"stone")
        box(0,width,depth+terrace+.03,depth+terrace+.05,H+.08,H+.18,"green")
        for a,c,l,r in wet:
            box(max(a,.07)+.01,min(c,width-.07)-.01,max(l,.14)+.01,r-.01,.001,.006,"wash")
        # Put the full 140 mm wall on the home side of the ten-metre gallery.
        self.wall("x",.07,0,width,[entry],True)
        for x in (.035,width-.035):
            box(x-.035,x+.035,0,.14,0,.125,"vein",True)
            box(x-.035,x+.035,.14,depth-.10,0,H,"plaster",True)
            box(x-.035,x+.035,depth+.025,depth+terrace,.005,2.40,"green",True)
            for i in range(round(terrace*5)):
                p = depth+i*.2+.04
                box(x-.055,x+.055,p,p+.075,.008,2.38,"oak")
        for x in range(1,width):
            if width!=20 or x<6 or x>14:
                box(x-.008,x+.008,depth+.025,depth+terrace-.13,.005,.008,"vein")
        for x in range(2,width,4):
            for z in range(2,depth,4):
                self.lights.append((x,z))

    def save(self, name, notes, centre, bounds):
        # Only hang ceiling strips that fit between the completed partitions.
        for x,z in self.lights:
            def blocked(axis,at,start,end):
                along,across,w,d = (x,z,.32,.07) if axis=="x" else (z,x,.07,.32)
                return start-w<=along<=end+w and abs(across-at)<d+.07
            if not any(blocked(*part) for part in self.partitions):
                self.box(x-.32,x+.32,z-.07,z+.07,H-.025,H,"lamp")
        oc.export(name,[self.b.seen,self.b.solid],notes=notes)
        self.b.solid.obj.hide_render = True
        self.b.solid.obj.hide_viewport = True
        oc.preview(name,bounds,shots=(("front",25,20),("back",205,24)),middle=centre)


def apartment():
    s = Shell("GardenApartment")
    s.room(20,12,3,(9.9,11.3),[(0,3.1,0,4.2),(16.9,20,0,4.2),(11.6,14,0,4.2)])
    for x in (3.1,16.9):
        s.wall("z",x,0,4.2)
    for x in (0,14):
        s.wall("x",4.2,x,x+6,[(x+1.2,x+2.1),(x+3.9,x+4.8)])
        s.rail(x,x+6,15)
    for x in (6,14):
        s.wall("z",x,0,11.9,[(4.78,5.78)])
        s.box(x-.04,x+.04,11.90,12.025,.012,H-.015,"green",True)
        # Slide the inner half back to give a 1.45 m passage to each terrace.
        s.box(x-.025,x+.025,13.56,14.90,.012,2.8,"clear",True,
              {"right" if x==6 else "left":s.m["tint"]})
        s.box(x-.045,x+.045,12.025,14.90,2.8,H-.015,"green",True)
        s.box(x-.055,x+.055,13.49,13.56,.012,2.8,"green",True)
        s.box(x-.055,x+.055,12.025,14.87,.006,.012,"brass")
    s.wall("z",11.6,0,4.2,[(.55,1.46),(2.62,3.53)])
    for z in (2.1,4.2):
        s.wall("x",z,11.6,14)
    s.box(6,14,12,15,0,.011,"boards")
    s.box(6.045,13.955,12.025,14.9,H-.015,H,"soffit")
    s.glazing(12,[(0,6,(3.55,4.65)),(14,20,(15.3,16.4))])
    s.glazing(15,[(6,14,None)])
    s.save("branches_a","Study 32 A. Garden apartment, 264 square metres inside, two 18 square metre terraces.",
           (10,2,-7.5),(24,19,7))


def family():
    s = Shell("FamilyResidence")
    s.room(30,15,4,(12.83,14.37),[(0,4.1,0,5.55),(15,21,0,4),(18,21,6,10.22),(27,30,6,10.22)])
    s.wall("z",4.1,0,5.55)
    s.wall("x",5.55,0,7.5,[(1.95,2.95),(4.75,5.75)])
    s.wall("z",7.5,0,14.9,[(6.78,7.92)])
    s.wall("z",15,0,4,[(.67,1.53),(2.57,3.43)])
    s.wall("x",2.04,15,18)
    for x in (18,21,25):
        s.wall("z",x,0,4)
    s.wall("x",4,15,30,[(19.1,20.1),(21.95,22.95),(26.7,27.7)])
    s.wall("x",6,18,30,[(21.75,22.75),(25.21,26.21)])
    for x in (18,24):
        s.wall("z",x,6,14.9)
    for x in (21,27):
        s.wall("z",x,6,10.22,[(8.4,9.4)])
    s.wall("x",10.22,18,21)
    s.wall("x",10.22,27,30)
    s.glazing(15,[(0,7.5,(2.90,4)),(7.5,18,(11.65,12.75)),
                     (18,24,(21.62,22.72)),(24,30,(26.95,28.05))])
    s.rail(0,30,19)
    s.save("branches_b","Study 32 B. Family residence, 450 square metres inside and one 30 by 4 metre terrace.",
           (15,2,-9.5),(36,23,8))


RISE = 3 * STOREY


def connection(s, side, end, floors=1):
    """Study 09. Local x runs in from the long gallery, z from the end link.
    Keep the two shafts and the switchback entirely inside the 13 x 12 plate.
    Mirror vertices, never the physics body's transform.
    """
    def u(x):
        return side*(54-x)

    def v(z):
        return end*(55-z)

    def box(a,b,c,d,low,high,role,solid=False):
        s.box(*sorted((u(a),u(b))),*sorted((v(c),v(d))),low-RISE,high-RISE,role,solid)

    stops = [0]+[RISE+i*STOREY for i in range(floors)]
    top = stops[-1]+H
    # The original outer face stays flush on the platform side. The stair
    # opens to the end link on both floors, clear of both lift queues.
    for a,b in ((0,7.12),(11.50,13)):
        box(a,b,0,.24,0,top,"stone",True)
    for y,lintel in zip(stops,stops[1:]+[top]):
        box(7.12,11.50,0,.24,y+3.22,lintel,"stone",True)
    box(0,13,11.76,12,0,top,"stone",True)
    box(5.40,7,.24,11.76,0,top,"green",True)
    box(11.6,13,.24,11.76,0,top,"stone",True)
    # Continue the station bands without projecting into the 500 mm
    # platform clearance at x=13. Frame both stair doors like the garden.
    for y in (.69,10.65,12.84):
        box(.02,12.98,12,12.018,y,y+.07,"brass")
        if y > 3.22:
            box(.02,12.98,-.018,0,y,y+.07,"brass")
    for y in stops:
        for x in (6.72,11.50):
            box(x,x+.40,-.06,0,y,y+3.22,"green")
            box(x,x+.40,-.075,-.06,y+2.84,y+2.93,"brass")
        box(6.72,11.90,-.06,0,y+3.22,y+3.64,"green")
        box(6.72,11.90,-.075,-.06,y+3.3,y+3.36,"brass")
        box(7.7,10.92,-.07,.47,y+3.16,y+3.22,"lamp")
        for a,b in ((0,6.72),(11.90,13)):
            box(a,b,-.028,0,y,y+.22,"green")
            box(a,b,-.034,0,y+.22,y+.25,"brass")
    # Fit the station's standard sliding leaf behind each 1.58 x 2.55 reveal.
    # The sill ends 20 mm before the moving car. No floor crosses either shaft.
    for a,b in ((.24,2.56),(4.14,7.86),(9.44,11.76)):
        box(0,2.13,a,b,0,top,"green",True)
        for y in stops:
            box(-.02,0,a,b,y+.15,y+.21,"brass")
    for a,b in ((.24,1.3),(5.4,6.6),(10.7,11.76)):
        box(2.13,5.40,a,b,0,top,"slate",True)
    for z in (3.35,8.65):
        for y,next_y in zip(stops,stops[1:]):
            box(0,2.13,z-.79,z+.79,y+2.55,next_y-.18,"green",True)
            box(0,2.13,z-.79,z+.79,next_y-.18,next_y,"stone",True)
        box(0,2.13,z-.79,z+.79,stops[-1]+2.55,top,"green",True)
        for y in stops:
            for a,b in ((-.79,-.60),(.60,.79)):
                box(1.30,2.13,z+a,z+b,y,y+2.30,"silver",True)
            box(1.30,2.13,z-.79,z+.79,y+2.30,y+2.55,"silver",True)
            box(-.04,0,z-.95,z+.95,y+2.55,y+2.65,"brass")
            box(-.04,0,z-.31,z+.31,y+2.76,y+2.83,"lamp")
            # Leave the full sill under the reveal. Only the 1.20 m
            # opening continues between the two stainless steel jambs.
            box(0,1.30,z-.79,z+.79,y,y+.009,"brass")
            box(1.30,2.13,z-.60,z+.60,y,y+.009,"brass")
        for y in range(1,int(top),2):
            box(5.34,5.40,z-1.5,z+1.5,y,y+.065,"tile")
    # Sixteen risers per flight. The walking surface and underside are
    # continuous inclines. The steps and brass handrails are visual only.
    box(9.22,9.40,3.65,8.15,0,top,"green",True)
    flights = 6+2*(floors-1)
    for i in range(flights+1):
        y = i*STOREY/2
        a,b = (8.15,11.76) if i%2 else (.24,3.65)
        if i:
            box(7,11.6,a,b,y-.20,y,"stone",True)
            box(7.65,10.97,(a+b)/2-.09,(a+b)/2+.09,y-.26,y-.20,"lamp")
        if i == flights:
            break
        left,right = (9.40,11.6) if i%2 else (7,9.22)
        start,stop = (8.15,3.65) if i%2 else (3.65,8.15)
        def point(t):
            return start+(stop-start)*t, y+t*STOREY/2

        corners = [(u(x),v(z),h-RISE) for x,t in ((left,0),(left,1),(right,1),(right,0))
                   for z,h in [point(t)]]
        if (side == end) == bool(i%2):
            corners.reverse()
        hs = [h for x,z,h in corners]
        s.b.slab([(x,z) for x,z,h in corners],0,0,s.m["soffit"],solid=True,
                 top_y=hs,bottom_y=[h-.22 for h in hs])
        for j in range(16):
            z0,h0 = point(j/16)
            z1,h1 = point((j+1)/16)
            # End the skin under the nosing where the inclined soffit
            # meets the landing at either end. Keep one continuous ramp.
            gap = (z1-z0)*.014
            face = z0+gap if j==0 else z0
            back = z1-gap if j==15 else z1
            box(left+.008,right-.008,*sorted((face,back)),h0-.01,h1,"stone")
            lip = (z1-z0)*.04
            box(left+.006,right-.006,*sorted((z0-lip,z0+lip*3)),h1-.032,h1+.005,"slate")
        for x in (left+.09,right-.09):
            s.b.beam((u(x),y+.94-RISE,v(start)),(u(x),y+.94+STOREY/2-RISE,v(stop)),
                     .07,.07,s.m["brass"])
            for t in (.1,.5,.9):
                z,h = point(t)
                box(x-.025,x+.025,z-.025,z+.025,h,h+.94,"slate")
    # Close the blind side below the stairs and guard the drop at the top.
    for left,right,y in ((9.4,11.6,0),(7,9.22,stops[-1])):
        box(left,right,3.52,3.65,y,y+1.10,"green",True)
        box(left,right,3.51,3.66,y+1.10,y+1.16,"brass")


def gallery(school=False, tall=False, through=False):
    """Studies 09 and 10. The 10 m galleries turn into a 4.5 m link north and south."""
    s = Shell("WestGallery")
    box = s.box
    above = STOREY-.13 if tall else STOREY
    for side in (-1,1):
        def span(a,b):
            return sorted((a*side,b*side))

        # The original garden slab ends at +/-43.36 and +/-40.60. Stop the
        # extensions at the stepped edge and leave the core plates undisturbed.
        # Foundation section A-A. The four strips below the station continue
        # through the hall to the underside of the 550 mm residential slab.
        for u in (65,84):
            # West 1 (through): the trains pass each wall. The opening is in
            # z = v - 0 of the West 1 frame, 8.88 m wide, from the station floor
            # to 5.61 m over it, between green jambs under a green header.
            opening = (10.56, 19.44) if through else None
            head = -15.24+5.61
            runs = [(-60, opening[0]), (opening[1], 60)] if opening else [(-60, 60)]
            for v0,v1 in runs:
                box(*span(u-.6,u+.6),v0,v1,-15.24,-.68,"vein",True)
            if opening:
                box(*span(u-.6,u+.6),*opening,head,-.68,"vein",True)
                for v0,v1 in ((opening[0],opening[0]+.56),(opening[1]-.56,opening[1])):
                    box(*span(u-.71,u+.71),v0,v1,-15.24,head,"green",True)
                box(*span(u-.76,u+.76),10,20,head,head+1.18,"green",True)
                box(*span(u-.79,u+.79),10,20,head+.12,head+.255,"brass")
                box(*span(u-.21,u+.21),11.2,18.8,head-.08,head,"lamp")
            for y in (-14.5,-10.5,-6.5,-2.5):
                for v0,v1 in (runs if y < head+1.2 else [(-59.99, 59.99)]):
                    box(*span(u-.606,u+.606),max(v0,-59.99),min(v1,59.99),y,y+.045,"slate")
            for v in range(-50,60,10):
                box(*span(u-.61,u+.61),v-.032,v+.032,-15.23,-.69,"slate")
        box(*span(43.36,84.6),-40,40,-.68,-.13,"soffit",True)
        for u0,u1 in ((-84.6,-54),(54,84.6)):
            box(u0,u1,*span(40,60),-.68,-.13,"soffit",True)
        for u0,u1 in ((-54,-43.36),(43.36,54)):
            box(u0,u1,*span(40,43),-.68,-.13,"soffit",True)
        for u0,u1 in ((-43.36,-41),(41,43.36)):
            box(u0,u1,*span(40.60,43),-.68,-.13,"soffit",True)
        box(-41,41,*span(40.60,55),-.68,-.13,"soffit",True)
        box(-54,54,*span(55,60),-.68,-.13,"soffit",True)
        # Gallery and north/south links.
        box(*span(55,65),-60,60,-.13,0,"stone",True)
        box(*span(55,65),-60,60,H,above,"soffit",True)
        box(-55,55,*span(40.6,43),-.13,0,"stone",True)
        box(-55,55,*span(55,60),-.13,0,"stone",True)
        box(-41,41,*span(43,55),-.13,0,"stone",True)
        for a,b in ((-55,-54),(54,55)):
            box(a,b,*span(43,55),-.13,0,"stone",True)
        for u0,u1 in ((-55,-43.36),(43.36,55)):
            box(u0,u1,*span(40,40.6),-.13,0,"stone",True)
        lawn = school and side < 0
        if tall:
            # Keep the 13 by 12 m cores open right up to the roof.
            for a,b in ((-55,-54),(-41,2.2 if lawn else 41),(54,55)):
                box(a,b,*span(43,55),H,above,"soffit",True)
            for a,b in ([(-55,2.2),(40,55)] if lawn else [(-55,55)]):
                box(a,b,*span(40,43),H,above,"soffit",True)
            box(-55,55,*span(55,60),H,above,"soffit",True)
        elif lawn:
            for a,b in ((-55,2.2),(40,55)):
                box(a,b,*span(40,60),H,STOREY,"soffit",True)
            box(2.2,40,*span(55.5,60),H,STOREY,"soffit",True)
        else:
            box(-55,55,*span(40,60),H,STOREY,"soffit",True)
        for a in (56,64):
            box(*span(a-.09,a+.09),-60,60,0,.005,"tile")
        for v in range(-58,60,2):
            # Cut the grout at each inset runner. The two finishes meet
            # edge to edge instead of crossing under the polished strips.
            for lo,hi in ((55,55.91),(56.09,63.91),(64.09,65)):
                box(*span(lo,hi),v-.014,v+.014,0,.003,"vein")
        for u in range(-54,55,2):
            box(u-.014,u+.014,*span(55.5,60),0,.003,"vein")
        for u in (57.5,62.5):
            box(*span(u-.12,u+.12),-60,60,H-.036,H,"green")
            for v in range(-58,60,4):
                box(*span(u-.07,u+.07),v-1.56,v+1.56,H-.046,H-.036,"lamp")
        for u in range(-52,53,4):
            box(u-1.54,u+1.54,*span(57.63,57.87),H-.035,H,"lamp")
        # Frame the 4 m opening at the courtyard. The path at the north
        # threshold continues on the original centre line all the way to the loop.
        for u0,u1 in ((-55,-2.46),(2.46,55)):
            if lawn and u0>0:
                u0=40
            # One solid wall. Stack the finishes so the garden face has
            # exactly one material at each height, including at the jambs.
            s.b.hit(((u0+u1)/2,H/2,side*40.09),(u1-u0,H,.18))
            box(u0,u1,*span(40,40.20),0,.22,"green")
            # Flush on the garden side. At both ends the homes meet
            # this wall at 40 m, with their stone face on the same return.
            box(u0,u1,*span(40,40.21),.22,.25,"brass")
            box(u0,u1,*span(40,40.18),.25,H,"stone")
            # Warm linings to the end walls. The ribs turn into the
            # handrail above, clear of both the path and the school lawn.
            if tall and abs(u0+u1)<60:
                sign = 1 if u0>0 else -1
                def veneer(a,c,d,e,y,h,role):
                    box(*sorted((sign*a,sign*c)),*span(d,e),y,h,role)
                veneer(2.48,39.79,39.90,40,.26,.86,"walnut")
                veneer(2.48,39.79,39.87,39.99,.86,.91,"brass")
                for i in range(5):
                    x = 6.17+i*7.44
                    veneer(x-3.55,x+3.55,39.95,40,.94,3.65,"oak")
                    veneer(x-3.38,x+3.38,39.91,39.95,1.10,3.50,"boards")
                    # Slatted screens at alternating bays. The intervening
                    # stone insets pick up light under the balcony.
                    if (i+side*sign)%3:
                        for j in range(-6,7):
                            t = x+j*.50
                            veneer(t-.065,t+.065,39.81,39.91,1.13,3.47,"walnut")
                    else:
                        veneer(x-3.09,x+3.09,39.84,39.91,1.28,3.31,"tile")
                        for j in (-1,0,1):
                            veneer(x+j*1.86-.80,x+j*1.86+.80,39.81,39.84,1.55,3.05,"wash")
                    veneer(x-3.6,x+3.6,39.72,39.98,3.65,3.76,"green")
                    veneer(x-3.32,x+3.32,39.77,39.90,3.61,3.65,"lamp")
        for u0,u1 in ((-41,-2),(2,41)):
            if lawn and u0>0:
                u0=40
            box(u0,u1,*span(55.34,55.50),0,H,"stone",True)
        for u0,u1 in ((-2.16,-2),(2,2.16)):
            box(u0,u1,*span(40.37,55.34),0,H,"plaster",True)
        for u0,u1 in ((-2.46,-2),(2,2.46)):
            box(u0,u1,*span(39.90,40.37),0,H,"green",True)
            box(u0,u1,*span(39.885,39.90),2.84,2.93,"brass")
        box(-2,2,*span(39.90,40.37),3.22,H,"green",True)
        box(-2.45,2.45,*span(39.885,39.90),3.30,3.36,"brass")
        for v in range(41,55,2):
            box(-2,2,*span(v-.014,v+.014),0,.004,"vein")
        for v in (42,46,50,54):
            box(-.65,.65,*span(v-.09,v+.09),H-.04,H,"lamp")
        for end in (-1,1):
            if not tall:
                connection(s,side,end)
    name = "branches_school_gallery" if school else "branches_gallery"
    if through:
        name = "branches_station_gallery"
    s.save(name+("_base" if tall else ""),
           "Long galleries, paired lift lobbies and 4 m entrances on the pond axis.",
           (0,1,0),(202,148,14))


if __name__ == "__main__":
    apartment()
    family()
    gallery()
