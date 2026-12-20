"""East 1 parking, in the local survey frame of branches_parking.
Keep new piers inside the yellow guard footprints. The piers, overhead
beams and the missing north ramp parapet are structural. The inset fittings don't affect movement."""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from branches_parking import (oc, Build, bl, P1, P2, COLUMN_U, COLUMN_V,
                              ROWS, HOLE, FIRST, STALL_W, WALK_SHIFT, SLAB, stall_runs)
from branches_access import MOUTH, LANDINGS

COLOURS = {
    "limestone": "#d8c9aa", "basalt": "#555a55", "pine": "#254a43",
    "bronze": "#bd944c", "enamel": "#ffebbd", "lamp": "#ffda98",
    "metal": "#394846", "tread": "#598378", "clay": "#aa6848",
    "ochre": "#f0c766", "porcelain": "#eee7d6"
}
AISLES = [(a[1]+b[0])/2 for a,b in zip(ROWS[::2], ROWS[1::2])]


def branch_outline():
    """Sample the approved portal's brass inlay, in its own millimetres.
    Only this one closed outline is used. The letterforms stay in the SVG."""
    artwork = Path(__file__).resolve().parents[1]/"mods/base/sets/branches_signs/riverwalk.svg"
    tokens = iter(ET.parse(artwork).find(".//*[@id='motif-forked-branch']").get("d").split())
    def point():
        return complex(float(next(tokens)), float(next(tokens)))
    if next(tokens) != "M":
        raise ValueError("Expected an absolute move at the start of the brass outline")
    points = [point()]
    for op in tokens:
        if op == "Z":
            break
        if op == "L":
            points.append(point())
            continue
        # Quadratic and cubic Bezier segments, sampled by de Casteljau.
        controls = [points[-1]]+[point() for _ in range({"Q":2,"C":3}[op])]
        for i in range(1,6):
            t = i/5
            pts = controls
            while len(pts)>1:
                pts = [p*(1-t)+q*t for p,q in zip(pts,pts[1:])]
            points.append(pts[0])
    left,right = min(p.real for p in points),max(p.real for p in points)
    top,bottom = min(p.imag for p in points),max(p.imag for p in points)
    centre = complex((left+right)/2,(top+bottom)/2)
    return [(p-centre)/(bottom-top) for p in points]


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=.82) for role,c in COLOURS.items()}
    b = Build("Fittings")
    b.first = m["limestone"]
    frame = Build("UpperFrame",solid_name=None)
    outline = branch_outline()

    def inlay(x,y,z,h,depth):
        section = [(h*p.real,y-h*p.imag) for p in outline]
        b.extrude([(x,z),(x+depth,z)],section,m["bronze"])

    def block(x,y,z,w,h,d,role,solid=False):
        if solid:
            frame.box((x,y,z),(w,h,d),m[role])
            b.hit((x,y,z),(w,h,d))
        else:
            b.box((x,y,z),(w,h,d),m[role])

    def rail(a,c,w,h,role):
        b.beam(a,c,w,h,m[role])

    def capital(x,v):
        # P2 rises to the actual underside of the East 1 link. Its eastern
        # edge is at u=84.6. Leave the last, open-air strip free of columns.
        block(x,27.475,v,.58,12.95,.58,"limestone",True)
        for y in (24.35,28.0,31.65):
            block(x,y,v,.605,.065,.605,"basalt")
        block(x,33.53,v,1.86,.84,1.86,"basalt",True)
        block(x,33.10,v,1.59,.14,1.59,"bronze")
        for side in (-1,1):
            rail((x,31.45,v),(x+side*1.65,33.54,v),.37,.40,"limestone")

    def posts():
        for x in COLUMN_U:
            for v in COLUMN_V:
                above = x < 84 and not (v==COLUMN_V[0] and HOLE[0]-1<x<HOLE[1]+1)
                if above:
                    capital(x,v)
                for y in (P1,P2):
                    # Impact boots, two enamel reflectors and a collar in
                    # each floor's colour wrap the existing yellow sleeves.
                    block(x,y+.119,v,.685,.23,.685,"metal")
                    for h in (.74,1.02):
                        block(x,y+h,v,.679,.076,.679,"basalt")
                    block(x,y+.884,v,.687,.07,.687,"enamel")
                    if y==P1 or above:
                        block(x,y+1.47,v,.627,.53,.627,"pine" if y==P1 else "clay")
                        block(x,y+1.77,v,.633,.055,.633,"bronze")
                    else:
                        block(x,y+1.22,v,.672,.054,.672,"metal")
                if v != COLUMN_V[0] or x < HOLE[0] or x > HOLE[1]:
                    block(x,P2-SLAB-.125,v,1.28,.24,1.26,"basalt")
        for v in COLUMN_V:
            block(44,33.48,v,80,.84,.62,"limestone",True)

    def lights():
        # A painted steel raceway over each lane. The lower ones fit against
        # the P2 slab. The upper ones hang from the underside of the hall.
        for v in AISLES:
            for y in (20.44,25.55):
                block(43.5,y,v,79,.10,.14,"metal")
                for i in range(10):
                    x=8.125+i*8.25
                    if y>21:
                        for s in (-1,1):
                            block(x+1.15*s,29.765,v,.045,8.37,.045,"metal")
                            block(x+1.15*s,33.885,v,.27,.1,.20,"metal")
                    block(x,y-.095,v,2.78,.10,.48,"basalt")
                    block(x,y-.147,v,2.58,.064,.346,"lamp")
                    for dx in (-1.26,1.26):
                        block(x+dx,y-.15,v,.065,.078,.36,"bronze")
            # Small rainwater return pipes along the upper edge of P1.
            for dv in (-2.64,2.64):
                block(45.5,20.355,v+dv,85,.147,.147,"pine")
                for x in COLUMN_U[1:]:
                    block(x,20.374,v+dv,.085,.225,.186,"bronze")

        # Separate pools mark the entire west walk, including the stair.
        for y in (20.41,25.45):
            block(2.94,y,87,.13,.085,41,"metal")
            for v in range(69,106,6):
                if y>21:
                    block(2.94,29.69,v,.057,8.51,.057,"metal")
                block(2.94,y-.07,v,.34,.093,1.51,"pine")
                block(2.94,y-.13,v,.24,.049,1.42,"lamp")
                oc.marker(f"Walk_{int(y)}_{v}", bl((2.94,y-.24,v)))

    def incline():
        # Close the gap under the north rail and the floating guards at
        # the ramp. The inside face ends at v=62.60, the existing slab edge.
        lo,hi=HOLE
        block((lo+hi)/2,(P1+P2)/2,62.30,hi-lo,P2-P1,.6,"limestone",True)
        block((lo+hi)/2,P2-.19,62.38,hi-lo,.36,.62,"pine")
        block((lo+hi)/2,24.77,65.49,hi-lo+3,.12,.14,"metal")
        for i in range(5):
            x=lo+2.5+6.25*i
            for dx in (-.87,.87):
                block(x+dx,29.36,65.49,.052,9.18,.052,"metal")
            block(x,24.66,65.49,2.21,.14,.47,"metal")
            block(x,24.57,65.49,2.06,.06,.34,"lamp")
            oc.marker("Incline_"+str(i), bl((x,24.44,65.49)))
        for v in (62.98,68.03):
            rail((lo,P2+.023,v),(hi,P1+.023,v),.12,.018,"ochre")
        for i in range(10):
            x=lo+.88+3*i
            y=P2-(x-lo)*(P2-P1)/(hi-lo)
            rail((x,y+.02,65.49),(x+1.24,y-.125,65.49),.11,.017,"enamel")
            if x>lo+2:
                block(x,21.22,68.559,.48,.176,.071,"bronze")
                block(x,21.22,68.504,.35,.11,.05,"lamp")

    def arrival(y):
        # Flush path along the noses of the cars and around to the lift.
        # The nearest column sleeve starts at v=117.26.
        paint = "tread" if y == P1 else "clay"
        back = ROWS[5][1]-WALK_SHIFT
        end = 92 if y == P1 else 85.75
        block((2.18+end)/2,y+.007,back+.73,end-2.18,.014,1.40,paint)
        block(2.88,y+.007,(back+.03+111.67)/2,1.4,.014,back+.03-111.67,paint)
        for z,start in ((back+.06,3.58),(back+1.4,2.18)):
            block((start+end)/2,y+.018,z,end-start,.008,.06,"enamel")
        for x,finish in ((2.22,back+1.4),(3.535,back+.06)):
            block(x,y+.018,(finish+111.67)/2,.059,.008,finish-111.67,"enamel")
        for x in (5,13.2,21.45,29.7):
            for s in (-1,1):
                rail((x-.26,y+.022,back+.73),(x+.17,y+.022,back+.73+s*.42),.10,.009,"enamel")
        for n in (1,4,7):
            x = FIRST+(n+.5)*STALL_W
            for j in range(8):
                z = back-5.37+.598*j
                rail((x-1.26,y+.012,z),(x+1.26,y+.012,z+1.03),.105,.012,"ochre")
            block(x,y+.012,back-5.43,2.63,.013,.09,"ochre")
        # One socket per run, never one node per parking place. Both the
        # painted boundaries and the rubber-free walking zones use stall_runs.
        for row, first, count, shift, accessible in stall_runs(y):
            front = ROWS[row][row%2]+shift
            z = front+(1 if row%2==0 else -1)*(1.04 if accessible else .8)
            x = FIRST+(first+.5)*STALL_W
            oc.marker(f"Stops_{int(y)}_{row}_{first}_{count}",bl((x,y,z)))
            if accessible:
                # Behind the path on the rear guard. Even a tall van can
                # use the full stall depth without passing under a sign.
                block(x,y+1.49,117.55,.075,1.42,.075,"metal")
                block(x,y+2.18,117.55,.56,.66,.066,"metal")
                block(x,y+2.18,117.515,.511,.61,.012,"bronze")
                oc.marker(f"Access_{int(y)}_{first}",bl((x,y+2.18,117.505)))
        if y == P2:
            block(18.36,25.32,back-.39,24.8,.14,.12,"metal")
            for x in (6.2,18.36,30.5):
                block(x,29.64,back-.39,.054,8.51,.054,"metal")
        for i in range(11 if y == P1 else 4):
            x = 6.8+7.65*i
            z = back+.74
            h = 20.31 if y==P1 else 25.28
            if y == P2:
                rail((x,h+.12,back-.39),(x,h+.12,z),.07,.07,"metal")
            else:
                block(x,h+.14,z,.24,.1,.21,"metal")
            block(x,h,z,1.78,.18,.32,"pine")
            block(x,h-.105,z,1.62,.046,.20,"lamp")
            oc.marker(f"AccessLight_{int(y)}_{i}",bl((x,h-.18,z)))

    def apron():
        # The east sidewalk is 1.40 m wide all the way round to the lift.
        # Its top drains flush to the apron. There is no raised threshold.
        x = 103.50
        block(x,P1+.023,92.99,1.40,.014,48.38,"tread")
        block(103.47,P1+.034,68.77,1.33,.008,.068,"enamel")
        for u,finish in ((102.835,115.81),(104.14,117.15)):
            block(u,P1+.034,(68.8+finish)/2,.065,.009,finish-68.8,"enamel")
        block(97.4,P1+.023,116.48,10.8,.014,1.40,"tread")
        for z,finish in ((115.81,102.835),(117.15,104.14)):
            block((92+finish)/2,P1+.035,z,finish-92,.009,.06,"enamel")
        # Center dashes and arrows continue the two-way flow from the cut.
        for z in (80,83,86,96,99,102):
            block(97.34,P1+.028,z,.106,.014,1.58,"porcelain")
        for u,s in ((95.65,1),(99.04,-1)):
            for z in (81.4,98.9):
                block(u,P1+.03,z,.17,.014,1.94,"enamel")
                for side in (-1,1):
                    rail((u,P1+.031,z+s*.95),(u+.54*side,P1+.031,z+s*.29),.17,.014,"enamel")
        for z in (71,79,87,95,103,111):
            for side in (-1,1):
                rail((x,P1+.039,z-.27),(x+.42*side,P1+.039,z+.18),.087,.008,"enamel")
            block(104.23,P1+.55,z,.13,.89,.59,"pine")
            block(104.15,P1+.63,z,.042,.23,.40,"lamp")
            block(104.13,P1+.79,z,.16,.065,.47,"bronze")
            oc.marker("Verge_"+str(z),bl((103.92,P1+.61,z)))
        for z in (77.6,83.7,95.6,101.7,113.0):
            # Chamfered bollards are on the traffic side of the line.
            b.seen.lathe((102.43,-z),[(P1,.18),(P1+.13,.18),(P1+.20,.13),
                                        (P1+.85,.13),(P1+.91,.09)],8,m["pine"])
            b.solid.lathe((102.43,-z),[(P1,.15),(P1+.91,.15)],8,m["pine"])
            block(102.43,P1+.72,z,.258,.09,.258,"bronze")
        for z in (80.5,98.6):
            block(102.15,P1+.03,z,.10,.015,7.3,"ochre")
        # Dress the slab edge above the entrance, clear of the swept lane.
        block(92.046,20.735,89.99,.09,.433,55.94,"pine")
        for y in (20.55,20.92):
            block(92.10,y,89.99,.027,.040,55.94,"bronze")
        for z in AISLES:
            block(92.11,20.73,z,.057,.12,6.1,"lamp")
            oc.marker("Entry_"+str(int(z)),bl((92.49,20.24,z)))

    def ramp_turn(y):
        # Keep the painted turn inside the cleared landing. The driver
        # arriving on P1 bends to the right. On P2 the bend turns left.
        x = 74.1 if y == P1 else 34.55
        s = 1 if y == P1 else -1
        for j in range(4):
            z = 65.22+j*.71
            u = x+s*(j+.3)*.76
            rail((u-.44,y+.014,z),(u+.44,y+.014,z),.12,.014,"porcelain")
        u = x-s*1.95
        z = 64.38 if y==P1 else 66.7
        arrow = -1 if y==P1 else 1
        rail((u-arrow*.85,y+.014,z),(u+arrow*.85,y+.014,z),.16,.014,"ochre")
        for dv in (-.51,.51):
            rail((u+arrow*.85,y+.014,z),(u+arrow*.15,y+.014,z+dv),.16,.014,"ochre")

    def floor(y):
        # Connect the three aisle crossings, the river stair and the lift
        # on the inboard side of the first column line (u=4).
        z0,z1=66.9,111.67
        block(2.88,y+.007,(z0+z1)/2,1.4,.014,z1-z0,"tread" if y==P1 else "clay")
        for x in (2.22,3.535):
            block(x,y+.018,(z0+z1)/2,.059,.008,z1-z0,"enamel")
        for z in AISLES:
            for i in range(-4,5):
                if (z==108 and i>=3) or (z==90 and y==P1 and i==0):
                    continue
                block(2.877,y+.019,z+.68*i,1.08,.008,.246,"porcelain")
            # Inbound on the northern half, outbound on the southern.
            for x in (10,42.5,75):
                for direction in (-1,1):
                    v=z+direction*1.57
                    if z==108:
                        v=z-WALK_SHIFT/2+direction*1.42
                    block(x,y+.009,v,1.65,.016,.16,"enamel")
                    for s in (-1,1):
                        rail((x+direction*.87,y+.012,v),(x+direction*.18,y+.012,v+s*.50),
                             .185,.014,"enamel")
        for z in (110.62,90) if y==P1 else (110.62,):
            for x in (2.46,2.78,3.1):
                for s in (-1,1):
                    rail((x-.145,y+.027,z),(x+.132,y+.027,z+s*.39),.074,.009,"ochre")
        arrival(y)
        ramp_turn(y)
        # Long, flush slot drains with a contrasting iron surround.
        for z in AISLES:
            for x in (5.25,86.71):
                block(x,y+.009,z,.24,.016,5.9,"metal")
                for j in range(16):
                    block(x,y+.021,z-2.77+j*.37,.19,.009,.054,"basalt")

    def lobby(y):
        # Fluted jambs, brass shadow lines and two protected wall lamps.
        paint="pine" if y!=P2 else "clay"
        height=2.95 if y==P1 else 3.44
        for z0,z1 in ((106.965,MOUTH[0]),(MOUTH[1],114.735)):
            w=z1-z0
            z=(z1+z0)*.5
            block(2.023,y+height*.5,z,.045,height,w-.01,paint)
            block(2.066,y+.19,z,.052,.38,w-.018,"basalt")
            for dy in (.41,1.07,height-.10):
                block(2.074,y+dy,z,.061,.041,w-.008,"bronze")
            for k in range(5):
                v=z0+.16+(w-.32)*k/4
                block(2.064,y+(height+1.16)/2,v,.042,height-1.48,.066,"tread")
            v=z1-.47 if z0<109 else z0+.47
            block(2.109,y+1.79,v,.12,.84,.36,"metal")
            block(2.178,y+1.79,v,.041,.60,.16,"lamp")
            for dy in (1.43,2.15):
                block(2.154,y+dy,v,.156,.064,.33,"bronze")
        for v in (109.42,111.83):
            block(2.12,y+1.18,v,.15,2.36,.19,"limestone")
            block(2.196,y+1.18,v,.014,2.36,.032,"bronze")
        block(2.08,y+2.38,110.625,.215,.084,2.50,"metal")
        block(2.12,y+2.33,110.625,.126,.021,2.06,"lamp")
        block(1.24,y+.011,110.625,1.42,.014,1.94,"basalt")
        for i in range(14):
            block(.61+.097*i,y+.021,110.625,.035,.009,1.82,"metal")

    def shaft():
        for y in LANDINGS:
            for z0,z1 in ((107.2,107.70),(108.8,109.37)):
                z=(z0+z1)/2
                block(-1.022,y+1.08,z,.05,2.16,z1-z0,"limestone")
                block(-.99,y+.142,z,.023,.282,z1-z0,"basalt")
            block(-.981,y+1.19,109.06,.054,.412,.165,"metal")
            for dy in (1.10,1.26):
                block(-.949,y+dy,109.06,.022,.075,.074,"lamp")
            for x in (-.74,-.32,.10,.52,.94,1.36):
                block(x,y+2.748,109.42,.06,.055,1.86,"bronze")
            if y>10.5:
                lobby(y)
                # Continue the wainscot across the otherwise blank back wall.
                block(-1.028,y+.55,110.625,.05,1.10,2.12,"pine" if y!=P2 else "clay")
                block(-.989,y+1.13,110.625,.051,.066,2.10,"bronze")
                block(-1.018,y+1.89,110.625,.075,1.44,1.23,"pine")
                inlay(-.985,y+1.89,110.625,1.15,.049)
        # The P2 lobby rises a second storey to meet the link. Pick it
        # out from the ramp with the same fork as the downstream piers.
        block(2.036,29.16,110.85,.09,9.47,7.74,"pine")
        for v in (107.14,108.62,113.08,114.54):
            block(2.126,29.15,v,.15,9.48,.26,"limestone")
            block(2.216,29.15,v,.034,9.31,.068,"bronze")
        for v in (108.11,113.59):
            block(2.104,28.96,v,.114,8.90,.13,"tread")
            block(2.18,27.03,v,.066,3.68,.103,"lamp")
        inlay(2.07,29.09,110.85,5.66,.156)
        for z in (109.58,111.67):
            block(-4.43,10.661,z,6.57,.32,.036,"basalt")
            block(-4.43,11.57,z,6.57,.29,.036,"pine")
            block(-4.43,11.74,z,6.57,.026,.039,"bronze")
        for z in (109.20,112.04):
            block(-7.968,12.11,z,.12,1.43,.32,"metal")
            block(-8.045,12.13,z,.054,1.15,.163,"lamp")
        for y in (10.81,11.40,13.01,14.60,15.6,16.60):
            for a,c in ((106.97,109.39),(111.86,114.73)):
                block(-7.81,y,(a+c)*.5,.034,.073,c-a,"basalt")
        for u in (-7.94,-7.72):
            block(u,14.48,110.625,.34,.104,2.96,"pine")

    posts()
    apron()
    lights()
    incline()
    for h in (P1,P2):
        floor(h)
    shaft()
    record=oc.export("branches_garage",[b.seen,frame.seen,b.solid],
                     notes="East 1: parking interior, aisle lights, west footway and four landing surrounds.")
    oc.preview("branches_garage",record["size_m"],shots=(("east",84,12),("west",-86,16)),
               middle=bl((45,22,90)))


if __name__=="__main__":
    build()
