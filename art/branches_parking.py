"""The Branches: the parking decks under East 1's deck (item 602; walaby, 2026-12-18: "this should be
parking under here for the public reservoir and branches public trail access", "public parking to be
close to ground level and for resident parking to be above it", "build draft 2").

Built in East 1's own frame (the node East1 in mods/base/blocks/branches_e1.tscn: turned 9.76 degrees,
heights as the world's), so it lines up with the deck above and its piers. Surveyed in the game
(DEVLOG, Windows 481): between v 62 and v 118 nothing stands from the ground to the deck's underside
at 33.9 m; the opening is at about u 96, where the lake-side ramp (tools/make_region.py,
BRANCHES_LAKE_RAMP) arrives at 17.5 m.

    P1, public:    slab top 17.5 m, u 2 to 92, v 62 to 118, apron to u 104.2 on the east.
    P2, residents: slab top 21.0 m over the same footprint (3.0 m clear under it, more than the 2.49 m
                   a van-accessible space needs), reached by a ramp inside, up from P1 along the north
                   side through an opening in P2 (the turn-off straight off the road, in draft 2, was
                   blocked by the cutting's west wall: DEVLOG, Windows 481).

Three aisles run east-west (along u); six rows of stalls, 2.75 m wide and 5.5 m deep, between them.
Columns stand at every third stall along the rows' backs and the decks' edges. A stair and lift core
connects the riverwalk, both parking decks and the hall at 34.35 m.

Run with:  python art/build.py branches_parking
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl
import branches_access as access

COLOURS = {
    "deck": "#8d8a84",       # cast concrete, weathered
    "column": "#a8a39a",
    "paint": "#e9e6dc",      # stall lines
    "paint_blue": "#2f5d9e", # accessible stalls
    "guard": "#d8b23a",      # column guards and the parapet's top rail, safety yellow
    "rail": "#5c6066",
    "core": "#b3a388",       # the Branches' own warm stone, as East 1's base
    "door": "#3b4148",
    "path": "#c7bfae",       # sheltered landings
    "concrete": "#c7bfae",   # the exposed spur uses the weather's wet concrete pass
    "green": "#254a43",
    "turf": "#657a48",
    "brass": "#bd944c",
    "lamp": "#ffebbd",
    "tile": "#61827a",
    "mesh": "#2e3338",       # welded wire mesh in the guards, drawn as a see-through panel (MESH_ALPHA)
}
MESH_ALPHA = 0.45        # how much of the view the guards' wire mesh hides

U0, U1 = 2.0, 92.0       # (u 96 put P2's corner over the ramp's last 15 m: 4 m back, the ramp runs clear past it)
V0, V1 = 62.0, 118.0
P1, P2 = 17.5, 21.0
SLAB = 0.5
STALL_W, STALL_D, AISLE = 2.75, 5.5, 7.0
# Column grid before the last row moves 1.25 m north for the lift walk.
# Painted stalls leave 7 m, 7 m and 5.75 m between opposing rows.
ROWS = []
v = V0 + 1.0
for k in range(3):
    ROWS.append((v, v + STALL_D))
    v += STALL_D + AISLE
    ROWS.append((v, v + STALL_D))
    v += STALL_D
COLUMN_V = [V0 + 0.4, ROWS[1][1], ROWS[3][1], V1 - 0.4]          # the decks' edges and the backs of back-to-back rows
COLUMN_U = [U0 + 2.0 + 3 * STALL_W * k for k in range(12) if U0 + 2.0 + 3 * STALL_W * k < U1 - 1.0]
GROUND = 7.0          # the columns' feet: below the lowest ground in the hollow (about 8 m); the land hides the rest


HOLE = (40.0, 70.0)    # u from and to: the internal ramp, under an opening in P2, along the north side over the first row of stalls
RAMP_V = (V0 + 0.6, ROWS[0][1])


# Each uninterrupted run supplies both the stall markings and stop positions.
# The final row leaves a continuous path behind the stops on both decks.
# Each tuple is (row, first bay, count, southward offset, accessible).
FIRST = U0 + 4
N_BAYS = int((U1 - 6 - FIRST) / STALL_W)
WALK_SHIFT = 1.25


def stall_runs(top):
    # Leave both turns into the ramp clear even with every bay occupied.
    # On P1 keep the ramp and its entry clear east of u=39. On P2 the
    # turning apron is at the west end of the opening in the slab.
    yield 0, 0, 12 if top == P1 else 9, 0, False
    if top == P2:
        yield 0, 24, N_BAYS - 24, 0, False
    for row in range(1, 5):
        yield row, 0, N_BAYS, 0, False
    # Three pairs, each sharing a full-length 2.75 m striped aisle. Shift
    # the bays forward so the lift walk passes in front of the parked cars.
    for first in (0, 3, 6):
        yield 5, first, 1, -WALK_SHIFT, True
        yield 5, first+2, 1, -WALK_SHIFT, True
    yield 5, 9, N_BAYS-9, -WALK_SHIFT, False


def stalls(b, m, top):
    y = top + .007
    edges = set()
    for row, first, count, shift, accessible in stall_runs(top):
        a, c = ROWS[row]
        v = (a+c)/2 + shift
        for i in range(first, first+count+1):
            if (row,i) not in edges:
                b.box((FIRST+i*STALL_W,y,v),(.10,.012,STALL_D),m["paint"])
                edges.add((row,i))
            if accessible and i < first+count:
                b.box((FIRST+(i+.5)*STALL_W,y,v),(STALL_W-.19,.012,STALL_D-.1),m["paint_blue"])


# The public trail to the riverwalk (item 602; walaby, 2026-12-18: "the riverwalk should be a public part of the
# branches"): a stair down from P1's west edge to the hollow's floor, and a path over the floor, through the passage
# in the bridge's east abutment (art/branches_span.py), to the east riverwalk. The floor's heights were measured in
# the game along the path's line (art/data/branches_trail_heights.json: world x, z, height, at its middle and 1 m
# either side).
STAIR_V = (89.0, 91.0)
O = (6679.303, -5310.527)
EX = (0.985528, -0.169511)
EZ = (0.169511, 0.985528)


def local(x, z):
    """World metres to East 1's frame (u, v)."""
    dx, dz = x - O[0], z - O[1]
    return (dx * EX[0] + dz * EX[1], dx * EZ[0] + dz * EZ[1])


def trail(b, m):
    data = json.load(open(os.path.join(HERE, "data", "branches_trail_heights.json"), encoding="utf-8"))
    line = data["line"]
    foot = line[0][1][2]                          # the floor where the stair comes down
    rise = P1 - foot
    risers = math.ceil(rise / 0.178)             # 7 in at most (IBC 1011.5.2)
    r = rise / risers
    TREAD, LAND = 0.28, 1.5                      # 11 in at least; a landing as long as the stair is wide, and more
    flights = math.ceil(rise / 3.66)             # 12 ft of rise at most between landings (IBC 1011.8)
    per = math.ceil(risers / flights)
    v0, v1 = STAIR_V
    u, y, n = U0, P1, 0
    walk = []                                    # the walking line: each flight's slope and each landing's level, (u, y) to (u, y)
    for f in range(flights):
        top = (u, y)
        for k in range(per):
            if n >= risers:
                break
            y -= r
            b.box((u - TREAD / 2, y - 0.1, (v0 + v1) / 2), (TREAD, 0.2 + r, v1 - v0), m["deck"], solid=True)
            u -= TREAD
            n += 1
        walk.append((top, (u, y)))
        if n < risers:
            b.box((u - LAND / 2, y - 0.15, (v0 + v1) / 2), (LAND, 0.3, v1 - v0), m["deck"], solid=True)
            b.box((u - LAND / 2, (foot + y - 0.3) / 2, v0 + 0.15), (0.3, y - 0.3 - foot + 0.5, 0.3), m["column"], solid=True)
            b.box((u - LAND / 2, (foot + y - 0.3) / 2, v1 - 0.15), (0.3, y - 0.3 - foot + 0.5, 0.3), m["column"], solid=True)
            walk.append(((u, y), (u - LAND, y)))
            u -= LAND
    stair_foot = u
    # Its sides (IBC 1014 and 1015, staging/gemini_desktop/reply_29_code_research_checked.md): a stringer under the
    # steps; on each open side a guard whose top rail is 42 in (1.07 m) over the nosings and the landings, with a
    # middle rail; and inside it a handrail with its top at 35 in (0.90 m), carried 12 in level onto the deck at the
    # top and one tread on down the slope at the foot. Until 2026-12-18 the only rails were at 0.95 m and 0.5 m.
    hand = [((U0 + 0.305, P1), (U0, P1))] + walk + [((stair_foot, foot), (stair_foot - TREAD, foot - r))]
    for vv, vh in ((v0 - 0.06, v0 + 0.05), (v1 + 0.06, v1 - 0.05)):
        b.beam((U0, P1 - 0.3, vv), (stair_foot, foot - 0.3, vv), 0.12, 0.5, m["column"])
        for (ua, ya), (ub, yb) in walk:
            b.beam((ua, ya + 1.04, vv), (ub, yb + 1.04, vv), 0.06, 0.06, m["guard"], solid=True)
            b.beam((ua, ya + 0.5, vv), (ub, yb + 0.5, vv), 0.05, 0.05, m["rail"])
            # Welded mesh from the stringer to the top rail, so no opening passes a 4 in sphere (IBC 1015.4); solid,
            # so nobody slips between the rails. Its top and foot follow the slope; its sides stand plumb.
            b.slab([(ua, vv - 0.01), (ub, vv - 0.01), (ub, vv + 0.01), (ua, vv + 0.01)], 0, 0, m["mesh"], solid=True,
                   top_y=[ya + 1.01, yb + 1.01, yb + 1.01, ya + 1.01], bottom_y=[ya - 0.15, yb - 0.15, yb - 0.15, ya - 0.15])
        for (ua, ya), (ub, yb) in hand:
            b.beam((ua, ya + 0.875, vh), (ub, yb + 0.875, vh), 0.05, 0.05, m["rail"])
    print("OC_NOTE stair: %d risers of %.3f m, %d flights, from u %.1f to u %.2f, foot at %.2f m" % (risers, r, flights, U0, stair_foot, foot))
    # A level turn off the stair. The first survey section cut diagonally
    # through the last tread. Start square and meet the surveyed line at 4.
    toe = stair_foot - 2.4
    b.box(((stair_foot + toe) / 2, 8.79, 90), (2.4, .32, 2), m["path"], solid=True)
    access.approach(b,m,toe,promenade)
    sections = [[(toe, 8.95, v) for v in (91, 90, 89)]]
    # Set the walk above both edges of the measured hollow. Split long
    # climbs with flat rests, including the one inside the passage.
    profile = [(6676, 8.95), (6667, 8.24), (6665, 8.24), (6656, 7.54),
               (6654, 7.54), (6640, 6.96), (6626.8, 6.93), (6618.7, 6.28),
               (6617, 6.28), (6608.2, 5.57), (6606.5, 5.57), (6602.5, 5.245),
               (6597.7, 4.855), (6596, 4.855)]
    for (x, h), (xx, hh) in zip(profile, profile[1:]):
        assert abs(h - hh) * 12 <= x - xx
        for row in line:
            q = row[1][0]
            if xx <= q <= x:
                y = h + (hh-h) * (x-q) / (x-xx)
                assert y > max(sample[2] for sample in row) + .02, (q, y, row)
    for x, h in profile:
        # Interpolate the surveyed edges at the grade breaks.
        a, c = next((a, c) for a, c in zip(line, line[1:]) if a[1][0] >= x >= c[1][0])
        t = (x-a[1][0]) / (c[1][0]-a[1][0])
        row = []
        for i, (p, q) in enumerate(zip(a, c)):
            px, pz = p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t
            if x <= 6618.7:
                # The abutment is skew to the bank. Keep both edges on the
                # jambs until the whole width has cleared the west face.
                px = x
                pz = -5229 + 2*(1-i) - min(1, max(0, (6602.5-x)/13.5))
            u, v = local(px, pz)
            row.append((u, h, v))
        sections.append(row)
    walk_junction_throat(b, m, sections)
    promenade(b, m, sections, guards=next(i+1 for i, (x,h) in enumerate(profile) if x<=6618.7))


def walk_junction_throat(b, m, sections):
    """Meet both facets of the east bank at survey 32, outside its tile strip."""
    # A 1.2 m return each side, clipped at +/-2.8 m by the edge of the walk.
    angle = math.acos(1/3)
    for step in range(7):
        theta = angle*step/6
        half = 2 + 1.2*(1-math.cos(theta))
        run = 1.2*(math.sin(angle)-math.sin(theta))
        section = []
        for dz in (half, 0, -half):
            edge_x = 6587.0112 + dz*(.4864 if dz>0 else .4868)/2.8105
            edge_y = 4.144 + dz*(-.0124 if dz>0 else -.1848)/2.8105
            u, v = local(edge_x+run, -5230+dz)
            section.append((u, edge_y + run*.076, v))
        sections.append(section)
    for a, c in zip(sections[-9:], sections[-8:]):
        for i in (0, 2):
            u, y, v = a[i]
            x, h, z = c[i]
            b.beam((u,y+.005,v), (x,h+.005,z), .18, .012, m["tile"])


def promenade(b, m, sections, guards=None):
    """Leave the four-metre portal apron clear of handrails."""
    if guards is None:
        guards = len(sections)-1
    for index, (a, c) in enumerate(zip(sections, sections[1:])):
        for i in (0, 1):
            corners = [a[i], a[i+1], c[i+1], c[i]]
            material = m["concrete"] if index >= guards else m["path"]
            b.slab([(u, v) for u, y, v in corners], 0, 0, material, solid=True,
                   top_y=[p[1] for p in corners], bottom_y=[p[1]-2.2 for p in corners])
        if index >= guards:
            continue
        for side in (0, -1):
            u, y, v = a[side]
            x, h, z = c[side]
            def rail(offset, width, thick, role):
                b.beam((u,y+offset,v), (x,h+offset,z), width, thick, m[role])
            rail(.09, .12, .18, "green")
            rail(.89, .055, .055, "brass")
            rail(1.065, .085, .09, "green")
            b.beam((u,y+.54,v), (x,h+.54,z), .025, 1.08, m["mesh"], solid=True)
            count = math.ceil(math.hypot(x-u, z-v)/2.3)
            for i in range(count):
                t = i/count
                px, py, pz = u+t*(x-u), y+t*(h-y), v+t*(z-v)
                b.box((px,py+.55,pz), (.075,1.1,.075), m["green"])
                if i == 0:
                    b.box((px,py+1.15,pz), (.13,.10,.13), m["lamp"])
    for u, y, v in (sections[guards][0], sections[guards][-1]):
        b.box((u,y+.55,v), (.10,1.1,.10), m["green"])
        b.box((u,y+1.15,v), (.14,.1,.14), m["lamp"])


def forecourt(b, m):
    """Join the last cut-road section and its sidewalk to the garage.

    Read the same surveyed end and tangent as branches_lake_walk.py. In
    East 1 coordinates its road runs about 4.6 degrees across the apron.
    """
    path = os.path.join(HERE, "..", "mods", "base", "maps", "region.json")
    with open(path, encoding="utf-8") as file:
        ways = json.load(file)["ways"]
    a, c = next(w["run"] for w in ways if w["name"] == "branches_lake_ramp")[-2:]
    assert c[2] == P1
    angle = math.atan2(c[0]-a[0], c[1]-a[1]) - math.atan2(.169510871, .985528318)
    x, z = c[0]-6679.303, c[1]+5310.527
    u, v = .985528318*x-.169510871*z, .169510871*x+.985528318*z
    def seam(offset):
        return u+offset*math.cos(angle), v-offset*math.sin(angle)
    left, right = seam(4.7), seam(6.1)
    west = (U1, v+(u-U1)*math.tan(angle))
    # The asphalt is drawn 8 cm over ground. Fade to the deck in the
    # first 3 m. The concrete top stays above the road's rounded end.
    b.slab([west,left,(102.8,68.8),(U1,68.8)],P1-.52,0,m["deck"],solid=True,
           top_y=[P1+.078,P1+.078,P1+.016,P1+.016])
    b.slab([(U1,68.8),(102.8,68.8),(102.8,V1),(U1,V1)],P1-.52,P1+.016,m["deck"],solid=True)
    b.slab([left,right,(104.2,68.8),(102.8,68.8)],P1-.30,0,m["path"],solid=True,
           top_y=[P1+.15,P1+.15,P1+.016,P1+.016])
    b.slab([(102.8,68.8),(104.2,68.8),(104.2,V1),(102.8,V1)],P1-.52,P1+.016,m["path"],solid=True)
    # A low coping separates the walk from the uphill cut. Close the
    # exposed ends so the apron doesn't float above the hollow either.
    b.box((104.52,P1-.13,91.5),(.64,2.25,53),m["core"],solid=True)
    b.box((104.52,P1+1.02,91.5),(.70,.09,53),m["green"])
    b.box((98.42,P1+.49,117.84),(12.84,1.04,.28),m["core"],solid=True)
    b.box((98.42,P1+1.04,117.84),(12.84,.10,.30),m["green"])
    b.box((81,P1+1.50,62.3),(22,3.0,.60),m["core"],solid=True)
    b.box((81,P1+.55,62.625),(22,.17,.05),m["guard"])

    # The cut draws a road face and a five-metre coping, open at the
    # end. Return the wall into the bank in three short planted steps.
    # The first pier starts outside the mitred sidewalk and overlaps
    # the corner of the low parapet. Leave the full walk in front.
    inner = right[0] + .17
    for i in range(3):
        x0 = inner + .44*i
        x1 = inner + 6.6 + .30*i
        z0 = 63.6 + i*2.35
        z1 = z0 + 2.35
        top = P1 + 5.30 - i*1.80
        mid = (x0+x1)*.5
        z = (z0+z1)*.5
        b.box((mid,(top+16)*.5,z),(x1-x0,top-16,2.35),m["core"],solid=True)
        b.box((mid,top-.12,z),(x1-x0+.10,.19,2.45),m["deck"])
        b.box((mid,top+.04,z),(x1-x0-.18,.10,2.15),m["turf"])
        for j in range(1, 6):
            h = 1.40 if i < 2 else .98
            b.box((x0+j*1.06,top-.25-h*.5,z1+.045),(.18,h,.11),m["path"])


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.9) for role, c in COLOURS.items()}
    m["mesh"].node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = MESH_ALPHA
    m["mesh"].diffuse_color[3] = MESH_ALPHA
    b = Build("branches_parking")
    b.first = m["deck"]
    outline = [(U0, V0), (U1, V0), (U1, V1), (U0, V1)]

    # The two decks.
    b.slab(outline, P1 - SLAB, P1, m["deck"], solid=True)
    # P2 with an opening over the ramp: the main part south of the first row, and the north strip either side of the opening.
    b.slab([(U0, RAMP_V[1]), (U1, RAMP_V[1]), (U1, V1), (U0, V1)], P2 - SLAB, P2, m["deck"], solid=True)
    b.slab([(U0, V0), (HOLE[0], V0), (HOLE[0], RAMP_V[1]), (U0, RAMP_V[1])], P2 - SLAB, P2, m["deck"], solid=True)
    b.slab([(HOLE[1], V0), (U1, V0), (U1, RAMP_V[1]), (HOLE[1], RAMP_V[1])], P2 - SLAB, P2, m["deck"], solid=True)
    # The ramp: from P1 at u 70 up to P2 at u 40, 3.5 m over 30 m (about 12 %), between the north parapet and a kerb.
    b.slab([(HOLE[0], RAMP_V[0]), (HOLE[1], RAMP_V[0]), (HOLE[1], RAMP_V[1]), (HOLE[0], RAMP_V[1])], P1 - 0.3, P2, m["deck"], solid=True,
           top_y=[P2, P1, P1, P2], bottom_y=[P2 - SLAB, P1 - 0.3, P1 - 0.3, P2 - SLAB])
    b.beam((HOLE[0], P2 + 0.15, RAMP_V[1] - 0.1), (HOLE[1], P1 + 0.15, RAMP_V[1] - 0.1), 0.2, 0.3, m["guard"], solid=True)       # the ramp's kerb on the aisle side
    b.beam((HOLE[0] + 2.0, P2 + 0.55, RAMP_V[1] + 0.15), (HOLE[1], P2 + 0.55, RAMP_V[1] + 0.15), 0.15, 1.1, m["rail"], solid=True)  # P2's guard round the opening
    b.beam((HOLE[1], P2 + 0.55, RAMP_V[0]), (HOLE[1], P2 + 0.55, RAMP_V[1] + 0.15), 0.15, 1.1, m["rail"], solid=True)

    # Columns, from below the land to the upper deck's underside, with yellow guards at bumper height on P1.
    for u in COLUMN_U:
        for v in COLUMN_V:
            b.box((u, (GROUND + P2 - SLAB) / 2, v), (0.6, P2 - SLAB - GROUND, 0.6), m["column"], solid=True)
            b.box((u, P1 + 0.6, v), (0.66, 1.2, 0.66), m["guard"])
            b.box((u, P2 + 0.6, v), (0.66, 1.2, 0.66), m["guard"])

    # P2's edges: a low concrete upstand with a rail to 1.07 m (42 in), and a vehicle-stop rail at bumper height.
    # Left open: the short slab in from the ramp at its north-east corner.
    def parapet(a, c, y):
        (ua, va), (uc, vc) = a, c
        b.beam((ua, y + 0.2, va), (uc, y + 0.2, vc), 0.2, 0.4, m["deck"], solid=True)
        b.beam((ua, y + 0.55, va), (uc, y + 0.55, vc), 0.12, 0.1, m["rail"])
        b.beam((ua, y + 1.03, va), (uc, y + 1.03, vc), 0.08, 0.08, m["guard"], solid=True)   # its top at 1.07 m: 42 in (IBC 1015.3)
        b.beam((ua, y + 0.695, va), (uc, y + 0.695, vc), 0.02, 0.59, m["mesh"], solid=True)   # welded mesh, upstand to top rail (IBC 1015.4)
    parapet((U0, V0), (U1, V0), P2)
    parapet((U0, V1), (U1, V1), P2)
    parapet((U0, V0), (U0, access.MOUTH[0]), P2)
    parapet((U0, access.MOUTH[1]), (U0, V1), P2)
    parapet((U1, V0 + 0.2), (U1, V1), P2)
    parapet((U0, V0), (U0, STAIR_V[0]), P1)    # P1's west edge stands 8 m over the hollow's floor; open where the stair goes down
    parapet((U0, STAIR_V[1]), (U0, access.MOUTH[0]), P1)
    parapet((U0, access.MOUTH[1]), (U0, V1), P1)
    trail(b, m)
    forecourt(b, m)

    # Continue P1's guard behind the footway, which overlooks the hollow.
    parapet((U0, V1), (U1, V1), P1)
    stalls(b, m, P1)
    stalls(b, m, P2)

    access.core(b, m)

    notes = ("East 1, u 2 to 92, v 62 to 118. P1 public at 17.5 m and P2 residents at 21 m, joined "
             "by the north ramp. Six accessible bays beside the lift on each deck.")
    record = oc.export("branches_parking", [b.seen, b.solid], notes=notes)
    oc.preview("branches_parking", record["size_m"], shots=(("east", 70, 24), ("north", 160, 28)), middle=bl(((U0 + U1) / 2, 19.0, (V0 + V1) / 2)))


if __name__ == "__main__":
    build()
