"""The Branches, East 1. In the garage's u/v frame. The stair kit and cab
are instanced in branches_trail_access.tscn. This makes the stationary
structure, landings, walking surfaces and cut through the upper hall."""
# Typeset faces are separate, replaceable SVGs in branches_access_faces.

LANDINGS = (10.5,17.5,21.0,34.35)
# Three 3.5 m pairs, then four shorter pairs under the tower's hall.
PAIRS = (10.5,14,17.5,21,24.3375,27.675,31.0125,34.35)
WEST, EAST, NORTH, SOUTH = -7.8, 2, 106.95, 114.75
MOUTH = (109.55,111.7)


def upper_floor(box, y):
    # Only cut around the vertical circulation. Keep the hall across the
    # rest of the link. A continuous apron meets the top landing on the east.
    box(-84.6,84.6,60,NORTH,y-.4,y,"stone",True)
    box(-84.6,84.6,SOUTH,120,y-.4,y,"stone",True)
    box(-84.6,WEST,NORTH,SOUTH,y-.4,y,"stone",True)
    box(-1.05,84.6,NORTH,SOUTH,y-.4,y,"stone",True)


def approach(b,m,toe,pave):
    # Fork off the level turn at the foot of the P1 stair.
    def cross(v,y):
        return [(toe+d,y,v) for d in (0,1.2,2.4)]
    pave(b,m,[cross(v,y) for v,y in ((91,8.95),(99,9.51),(101,9.51),(109.55,10.10))])
    b.box((toe+1.2,9.0,110.625),(2.4,2.2,2.15),m["path"],solid=True)
    for u1,v1,u2,v2 in ((toe,109.55,toe,111.7),(toe,111.7,toe+2.4,111.7)):
        b.beam((u1,10.64,v1),(u2,10.64,v2),.06,1.08,m["mesh"],solid=True)
        b.beam((u1,11.165,v1),(u2,11.165,v2),.09,.09,m["green"])
    def across(u,y):
        return [(u,y,v) for v in (109.55,110.625,111.7)]
    pave(b,m,[across(toe+2.4,10.10),across(-9.5,10.5),across(WEST,10.5)])


def core(b,m):
    def rect(u,U,v,V,y,Y,role="core",solid=True,seen=True):
        assert u<U and v<V and y<Y
        b.box(((u+U)/2,(y+Y)/2,(v+V)/2),(U-u,Y-y,V-v),m[role],solid=solid,seen=seen)
    def panel(x,z,y,side,width=1.72):
        b.box((x,y,z),(.062,.5,width),m["brass"])
        b.box((x+side*.032,y,z),(.018,.45,width-.05),m["green"])
    roof = 38.0
    # North and south skins. A series of recessed, vertically divided
    # lights picks the tower out from the piers in the hollow.
    rect(WEST,EAST,NORTH,107.11,8.5,roof)
    rect(WEST,EAST,114.60,SOUTH,8.5,roof)
    rect(WEST,EAST,NORTH,SOUTH,roof,roof+.32,"green")
    for a,c in ((NORTH,MOUTH[0]),(MOUTH[1],SOUTH)):
        rect(WEST,WEST+.16,a,c,8.5,roof)
        rect(1.84,EAST,a,c,8.5,roof)
        for z in (a+.21,c-.21):
            rect(WEST-.13,WEST,z-.14,z+.14,8.5,roof,"green",False)
            rect(WEST-.15,WEST-.13,z-.026,z+.026,9,roof,"brass",False)
    rect(WEST,WEST+.16,*MOUTH,13.18,roof)
    # No shaft left open above the trail entrance or at the deck edges.
    rect(WEST,-1.05,109.55,111.70,9.1,10.5,"path")
    rect(WEST,-1.05,109.55,111.70,13.18,34.35,"core")
    rect(WEST,-3.06,NORTH,109.55,8.5,34.35)
    rect(-3.06,-2.98,107.1,109.55,8.5,roof,"green")
    rect(-3.06,-1.05,109.40,109.55,8.5,roof,"green")
    # The lift doors slide inside the reveals. Four clear 940 mm openings.
    for a,c in ((107.11,107.78),(108.72,109.40)):
        rect(-1.08,-1.05,a,c,8.5,roof,"green")
    sill = 8.5
    for y in LANDINGS:
        rect(-1.08,-1.05,107.78,108.72,sill,y,"green")
        rect(-1.23,-1.05,107.78,108.72,y-.1,y,"brass")
        for z in (107.745,108.755):
            rect(-1.05,-.995,z-.03,z+.03,y,y+2.15,"brass",False)
        rect(-1.05,-.995,107.72,108.78,y+2.1,y+2.14,"lamp",False)
        sill = y+2.10
    rect(-1.08,-1.05,107.78,108.72,sill,roof,"green")
    rect(1.84,2,*MOUTH,8.5,17.5)
    for y,Y in ((20.25,21),(23.75,34.35),(37.10,roof)):
        rect(1.84,2,*MOUTH,y,Y)
    rect(-1.05,1.84,107.11,107.19,10.5,roof,"green")
    rect(-1.05,1.84,114.50,114.6,10.5,roof,"green")
    # End walls at the lower and upper limits of the stairs. All the
    # intermediate east turns have side walls in lieu of open drops.
    rect(WEST,-1.05,111.70,111.84,8.5,roof)
    rect(-1.33,-1.05,113.20,114.6,10.5,13.78,"green")
    rect(-1.29,-1.05,111.84,113.2,34.35,roof,"green")
    rect(-5.97,-1.05,113.12,113.28,9.95,roof,"green")
    rect(WEST,-1.05,111.70,114.60,9.46,10.50,"deck")
    rect(WEST,-5.97,111.84,114.60,37.64,roof,"deck")
    for y in LANDINGS[:-1]:
        rect(-1.05,2,NORTH,SOUTH,y-.32,y,"path")
    # Each kit flight includes its own head landing and rail returns.
    # Take the turns beyond those returns. Keep the invisible slopes
    # within a single riser of the nosings.
    for y,Y in zip(PAIRS,PAIRS[1:]):
        mid = (y+Y)*.5
        for a,c,z,lo,hi in ((-2.25,-4.77,112.48,y,mid),(-4.77,-2.25,113.92,mid,Y)):
            h = lo+(hi-lo)/10
            b.slab([(a,z-.64),(c,z-.64),(c,z+.64),(a,z+.64)],0,0,m["deck"],
                   solid=True,seen=False,top_y=[h,hi,hi,h],bottom_y=[h-.25,hi-.25,hi-.25,h-.25])
        for a,c,top,active in ((-5.97,-4.77,mid,112.48),(-2.25,-1.05,y,113.92)):
            if top == LANDINGS[0]:
                continue
            for z in (112.48,113.92):
                rect(a,c,z-.64,z+.64,top-.22,top,"deck",True,z!=active)
        rect(WEST+.16,-5.97,111.84,114.60,mid-.23,mid,"deck")
        if y not in LANDINGS:
            rect(-1.05,.65,111.7,114.6,y-.25,y,"deck")
            rect(.65,.79,111.7,114.6,y-.25,Y-.25,"green")
            rect(-1.05,.65,111.70,111.84,y-.25,Y-.25,"green")
        for x,z,h in ((-7.5,113.2,mid+2.62),(-.1,114.47,y+2.57)):
            b.box((x,h,z),(1.18 if x> -1 else .10,.075,.10 if x> -1 else 1.72),m["lamp"])
    rect(-2.25,-1.05,113.28,114.56,34.13,34.35,"deck",True,False)
    rect(-2.25,-1.05,111.84,113.12,34.13,34.35,"deck")
    # The lift lobby and the stair turn are open to each other at stops only.
    for y in LANDINGS:
        panel(-.99,108.25,y+2.44,1)
        rect(-1.05,1.84,107.11,111.70,y+2.78,y+2.9,"green")
        rect(-.52,1.35,108.05,108.22,y+2.75,y+2.78,"lamp",False)
        rect(-.52,1.35,110.52,110.69,y+2.75,y+2.78,"lamp",False)
        if y>10.5:
            panel(2.05,110.625,y+2.69,1,2.52)
            panel(1.79,110.625,y+2.50,-1,2.52)
    for x in (-6.6,-4.6,-2.6):
        b.box((x,13.14,110.62),(.18,.08,1.62),m["lamp"])
    panel(-7.953,110.625,13.50,-1,2.7)
    panel(-7.953,110.625,14.03,-1,2.7)
    panel(1.77,110.625,12.10,-1,2.15)
