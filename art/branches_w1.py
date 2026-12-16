"""The Branches, West 1 station and garden. Build with python art/build.py branches_w1.

See staging/chatgpt/branches_foundation_west.svg, revision B. Local X runs from D to E,
local Z from row 6 downstream to 7. The origin is below D6 at river level.
The cut faces are temporary. Adjacent bays share their boundary supports.
"""
import csv
import json
import math
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art/lib"))
sys.path.insert(0, str(ROOT / "tools"))
import oc_build as oc
from check_earth import Land
from oc_game import Build, bl


TRACK = 7.314837768
EDGE = TRACK + 1.45 + .10
BACK = 24.068819167
BED = TRACK - 2.50
FLOOR = 34.35
COLOURS = {
    "concrete": "#a09983", "shadow": "#665f50", "cap": "#bfb69c",
    "stone": "#e4d6b7", "joint": "#857e69", "soffit": "#ebdfc4",
    "green": "#254a43", "tile": "#61827a", "brass": "#c4994f",
    "bed": "#59584e", "sleeper": "#383e3a", "steel": "#969c97",
    "lamp": "#ffe7ac", "edge": "#edbb53", "soil": "#897254",
    "paving": "#e8d4ab", "cart": "#a87d59",
    "grass": "#9eb277", "bark": "#72513c", "terracotta": "#a86c49",
    "shade": "#315a45", "holly": "#43755a", "leaf": "#63905a",
    "bud": "#95b966", "sage": "#86a978", "liner": "#245969",
}


def foundations(slab, site="W1"):
    """Study 35. Plan offsets use the pond centre. D6 is 18 m east and 10 m downstream."""
    with (ROOT / "mods/base/maps/region.json").open(encoding="utf-8") as f:
        land = Land(json.load(f))

    with (ROOT / "staging/chatgpt/branches_foundation_pads.csv").open(encoding="utf-8") as f:
        rows = [p for p in csv.DictReader(f) if p["garden"] == site]
    assert len({p["pad"] for p in rows}) == len(rows) == 45
    centre = next(p for p in rows if p["pad"] == site+"-C5")
    river = 1 if site[0] == "W" else -1

    def grade(x, z):
        u,v = x+18,z+10
        return land.at((float(centre["map_x_m"])+.985528318*u+.169510871*v,
                        float(centre["map_z_m"])-.169510871*u+.985528318*v))

    for p in rows:
        x = float(p["toward_river_m"])*river - 18
        z = float(p["downstream_m"]) - 10
        pad = float(p["pad_top_y_m"])
        low = min(grade(x+i, z+j) for i in (-2, 0, 2) for j in (-2, 0, 2))
        assert math.floor(low * 2) / 2 == pad, p["pad"]
        slab(x-2, x+2, z-2, z+2, float(p["pad_base_y_m"]), pad, "concrete", True)
        slab(x-.65, x+.65, z-.65, z+.65, pad, 33, "concrete", True)
        slab(x-1.5, x+1.5, z-1.5, z+1.5, 33, 33.95, "cap", True)
        for y in range(10, 33, 4):
            if y > pad:
                slab(x-.656, x+.656, z-.656, z+.656, y, y+.045, "joint")
        slab(x-1.504, x+1.504, z-1.504, z+1.504, 33.10, 33.18, "shadow")

    # Four 13 x 12 m core plates. Keep the assembly drawing's top levels and
    # deepen the buried face where the bank falls away across the footprint.
    for u in (-47.5, 47.5):
        for v in (-49, 49):
            x, z = u-18, v-10
            top = grade(x, z) + .4
            low = min(grade(x-6.5+i, z-6+j) for i in range(14) for j in range(13))
            slab(x-6.5, x+6.5, z-6, z+6, min(top-1, low-.1), top, "concrete", True)
            # Carry the closed core through the undercroft. Leave the shoulder
            # of its plate visible at grade and meet the entire core at the cap.
            slab(x-6, x+6, z-5.5, z+5.5, top, 33.0, "concrete", True)
            slab(x-6.5, x+6.5, z-6, z+6, 33.0, 33.95, "cap", True)
            for y in range(6, 33, 4):
                if y > top:
                    slab(x-6.006, x+6.006, z-5.506, z+5.506, y, y+.045, "joint")

    # First 120 m of each continuous strip. One collision surface per wall.
    for u in (-84, -65, 65, 84):
        x = u - 18
        top = grade(x, -10)
        slab(x-2, x+2, -70, 50, top-1.5, top, "concrete", True)
        slab(x-.6, x+.6, -70, 50, top, 33.95, "concrete", True)
        for y in range(6, 33, 4):
            if y > top:
                slab(x-.606, x+.606, -69.99, 49.99, y, y+.045, "joint")
        for z in range(-60, 50, 10):
            slab(x-.61, x+.61, z-.032, z+.032, top+.01, 33.94, "joint")


def station(b, mats, slab):
    """Studies 35B and 36. Set out from the pond centre in cross-bank u and downstream v."""
    bed, edge, back, centre = BED+18, EDGE+18, BACK+18, TRACK+18
    def rect(u0, u1, v0, v1, y0, y1, role, solid=False):
        slab(u0-18, u1-18, v0-10, v1-10, y0, y1, role, solid)

    def shape(points, y0, y1, role, solid=False):
        b.slab([(u-18, v-10) for u, v in points], y0, y1, mats[role], solid=solid)

    def line(a, c, w, h, y, role, solid=False):
        b.beam((a[0]-18, y, a[1]-10), (c[0]-18, y, c[1]-10), w, h, mats[role], solid=solid)

    # Sheet 02 cuts the hall just beyond the walls. Continue only the platform,
    # track and approaches past the cut so the angled ends in 35B remain intact.
    north = -82.161
    shape([(-84.6, -60), (-84.6, 60), (18, 60), (18, 84), (bed, 84),
           (bed, -66.568), (edge, -65.873), (edge, north), (18, north), (18, -60)],
          33.95, FLOOR, "stone", True)
    shape([(edge, north), (edge, 84), (45, 84), (45, 60), (84.6, 60), (84.6, -60),
           (65, -60), (65, north)], 33.95, FLOOR, "stone", True)

    # Recessed track and solid end stop. Rail heads are one metre below the sill.
    shape([(bed-.3, -66.62), (bed-.3, 84), (edge+.3, 84), (edge+.3, -65.82)],
          32.84, 33.19, "bed", True)
    for a in (bed-.3, edge):
        rect(a, a+.3, -66.14, 84, 33.19, 33.95, "concrete", True)
    rect(bed, edge, -66.65, -65.78, 33.19, 33.95, "concrete", True)
    rect(bed-.25, edge+.25, -66.75, -65.72, 33.95, 34.8, "green", True)
    rect(bed-.25, edge+.25, -65.72, -65.69, 34.55, 34.69, "edge")
    for i in range(240):
        v = (i+.5)*.625 - 66
        rect(centre-1.14, centre+1.14, v-.115, v+.115, 33.19, 33.253, "sleeper")
    for u in (centre-.72, centre+.72):
        rect(u-.082, u+.082, -66.14, 84, 33.19, 33.35, "steel", True)

    # Flush floor finishes sit on one walking surface. The back of the platform
    # pulls in at each lift core. Leave the spur open through its back border.
    outline = [(edge,-50.652), (40.5,-48.306), (40.5,-43), (back,-43), (back,43),
               (40.5,43), (40.5,55), (back,55), (back,73.725), (edge,71.109)]
    shape(outline[::-1], FLOOR, FLOOR+.005, "paving")
    for a, c in zip(outline, outline[1:]):
        if a[0] == c[0]:
            # Keep the entire border inside the recess. The outside edge is
            # exactly 500 mm from the face of each core.
            spans = [(-43, -27), (-23, 43)] if a == (back, -43) else [(a[1], c[1])]
            for v0, v1 in spans:
                rect(a[0]-.15, a[0], v0, v1, FLOOR+.007, FLOOR+.011, "green")
        else:
            line(a, c, .15, .004, FLOOR+.009, "green")
    # Floor joints follow the support grid. Keep the track itself clear.
    for u in (-65, -43, -20, 0, 18, 43, 65):
        rect(u-.055, u+.055, -60, 60, FLOOR, FLOOR+.002, "joint")
    for v in range(-50, 60, 10):
        for a, c in [(-84.6, bed), (back+.1, 84.6)]:
            rect(a, c, v-.042, v+.042, FLOOR, FLOOR+.002, "joint")
    for v in range(-50, 74):
        u0 = max(edge, back + (v-73.725)/.172)
        u1 = min(40.5 if -51 <= v <= -43 or 43 <= v <= 55 else back,
                 edge + (v+50.652)/.172)
        if u0 < u1:
            rect(u0, u1, v-.012, v+.012, FLOOR+.005, FLOOR+.007, "joint")
    for i in range(1, 14):
        u = edge+i
        rect(u-.012, u+.012, -50.652+i*.172, 71.109+i*.172,
             FLOOR+.005, FLOOR+.007, "joint")
    rect(bed-.24, bed, -65.72, 84, FLOOR, FLOOR+.008, "green")
    rect(edge-.002, edge, -50.65, 71.11, 33.95, 34.19, "green")
    for a, c, role in [(0,.28,"green"), (.32,.53,"edge"), (.59,.63,"green")]:
        rect(edge+a, edge+c, -50.53, 71.10, FLOOR+.007, FLOOR+.012, role)
    for i in range(243):
        v = i*.5 - 50.5
        rect(edge+.04, edge+.24, v+.04, v+.46, FLOOR+.012, FLOOR+.017, "tile")
    for a, c in [(-65.72,-50.65), (71.11,84)]:
        rect(edge, edge+.24, a, c, FLOOR, FLOOR+.006, "green")

    # The stair and lift cores now rise from this floor in branches_homes.

    # Six-metre service lane and four-metre cart spur. Give both edges a
    # contrasting kerb flush with the platform so a cart can roll across.
    rect(56, 62, north, -23, FLOOR+.002, FLOOR+.006, "cart")
    rect(back, 56, -27, -23, FLOOR+.002, FLOOR+.006, "cart")
    for u in (56, 62):
        rect(u-.08, u+.08, north, -27 if u == 56 else -23, FLOOR+.006, FLOOR+.01, "brass")
    for v, end in [(-27,56),(-23,62)]:
        rect(back, end, v-.08, v+.08, FLOOR+.006, FLOOR+.01, "brass")
    for v in range(-79, -28, 4):
        rect(58.94, 59.06, v, v+1.4, FLOOR+.006, FLOOR+.01, "cap")
    for u in (44, 49, 54):
        rect(u, u+1.6, -25.06, -24.94, FLOOR+.006, FLOOR+.01, "cap")

    # Study 02 runs straight north in world space after the turn at (6205, -5364).
    # Keep this path on the platform side of the track and west of the cart lane.
    cos, sin = .985528318, .169510871
    def wing(x, z):
        dx, dz = x-6198.737444, z+5303.722709
        return 18 + dx*cos - dz*sin, 10 + dx*sin + dz*cos

    def start(x):
        return -5303.722709 + (north-10-(x-6198.737444)*sin)/cos

    turn = wing(6205, -5364)
    begin = wing(6214.046, -5316)
    end = wing(6205, start(6205))
    for a, c in [(begin, turn), (turn, end)]:
        line(a, c, 1.60, .006, FLOOR+.012, "tile")
        line(a, c, .10, .004, FLOOR+.017, "brass")
    # Arrowheads repeat on the stone inlay at walking scale.
    for a, c in [(begin, turn), (turn, end)]:
        length = math.dist(a, c)
        dx, dz = (c[0]-a[0])/length, (c[1]-a[1])/length
        for i in range(6, int(length), 12):
            p = a[0]+dx*i, a[1]+dz*i
            for side in (-.42, .42):
                line((p[0]-dx*.57-dz*side, p[1]-dz*.57+dx*side), p, .11, .004,
                     FLOOR+.017, "brass")

    # Cross sections at the actual bank, sampled from the region's collision
    # at world X 6203 and 6207. The far end settles onto the uneven ground.
    rim = [(None, FLOOR, FLOOR), (-5454,36.27,36.27), (-5458,36.26,36.00),
           (-5460,36.05,35.71), (-5462,35.72,35.30), (-5464,35.25,34.83)]

    def point(x, section):
        z, west, east = section
        a, c = wing(x, start(x) if z is None else z)
        return a-18, west+(east-west)*(x-6203)/4, c-10

    for first, last in zip(rim, rim[1:]):
        corners = [point(6203, first), point(6207, first), point(6207, last), point(6203, last)]
        heights = [p[1] for p in corners]
        b.slab([(x,z) for x,y,z in corners], 0, 0, mats["stone"], solid=True,
               top_y=heights, bottom_y=[y-.45 for y in heights])
        for x in (6203.12, 6206.88):
            a, y, c = point(x, first)
            d, h, e = point(x, last)
            b.beam((a,y+.09,c), (d,h+.09,e), .24, .22, mats["green"], solid=True)
            b.beam((a,y+1.08,c), (d,h+1.08,e), .14, .12, mats["brass"], solid=True)
            n = math.ceil(math.hypot(a-d,c-e)/2.5)
            for i in range(n+int(last == rim[-1])):
                t = i/n
                b.box((a+(d-a)*t, y+(h-y)*t+.60, c+(e-c)*t),
                      (.11,.98,.11), mats["green"], solid=True)
    # Return the cheeks of the elevated walk into the slope. Their bottoms
    # stay below grade. The ground mesh and water level are untouched.
    for x in (6203.25, 6206.75):
        left, right = x-.2, x+.2
        p = [wing(left, start(left)), wing(right, start(right)),
             wing(right, -5443), wing(left, -5443)]
        b.slab([(u-18,v-10) for u,v in p], 15, 0, mats["concrete"], solid=True,
               top_y=[33.90,33.90,35.44,35.44], bottom_y=[15,15,32,32])


def garden(b, mats, slab, seed=544):
    """Study 05. The pond centre is (0, 0) on both the planting and framing plans."""
    def rect(u0, u1, v0, v1, y0, y1, role, solid=False):
        slab(u0-18, u1-18, v0-10, v1-10, y0, y1, role, solid)

    # Grow the first two beam stubs to A-E. Reuse the first bay's lighting
    # across the 25 m rail span. Keep the service positions in the hall clear.
    for v in range(-40, 41, 10):
        rect(-43.36, 43.36, v-.60, v+.60, 45.99, 47.19, "green", True)
        rect(-43.36, 43.36, v-.606, v+.606, 46.10, 46.18, "brass")
        if v == 40:
            break
        for u in (-37, -25, -17, -5, 5, 15, 20.5, 25.5, 30.5, 35.5, 40.5):
            rect(u-.34, u+.34, v+.6, v+9.4, 47.10, 47.19, "green")
            for mid in (v+2.5, v+5, v+7.5):
                rect(u-.20, u+.20, mid-1.08, mid+1.08, 47.07, 47.10, "lamp")
    rect(-43.36, 43.36, -40.6, 40.6, 47.19, 48.18, "soffit", True)

    # Four strips leave a true recess for the basin. Walking surfaces share
    # the same collision height under all of the flush stone and brass inlays.
    for u0, u1 in ((-43.36,-7), (7,43.36)):
        rect(u0, u1, -40.6, 40.6, 48.18, 49.59, "soil", True)
    for v0, v1 in ((-40.6,-18), (18,40.6)):
        rect(-7, 7, v0, v1, 48.18, 49.59, "soil", True)
    for u0, u1 in ((-40,-7), (7,40)):
        rect(u0, u1, -40, 40, 49.59, 49.593, "grass")
    for v0, v1 in ((-40,-18), (18,40)):
        rect(-7, 7, v0, v1, 49.59, 49.593, "grass")

    # D2. Basin bottom, 160 mm sides, paving margin and the water plane.
    rect(-7, 7, -18, 18, 48.18, 48.52, "concrete")
    rect(-7, 7, -18, 18, 48.52, 48.69, "liner", True)
    # The sheet itself is a held water surface in make_branches.py.
    # Broad stone entries line up with the two cross paths and rise
    # 900 mm over 3 metres. Stop just below the liner at the low end.
    for x0,x1,lo,hi in [(-6.84,-3.84,49.59,48.69),(3.84,6.84,48.69,49.59)]:
        points = [(x-18,z-10) for x,z in [(x0,-1.85),(x0,1.85),(x1,1.85),(x1,-1.85)]]
        b.slab(points,48.64,49.59,mats["tile"],solid=True,top_y=[lo,lo,hi,hi])
    for i in range(-16,17,2):
        if abs(i)>1:
            rect(-6.83,6.83,i-.025,i+.025,48.69,48.698,"tile")
    for side in (-1, 1):
        def strip(a, c):
            return sorted((a*side, c*side))
        rect(*strip(6.84,7), -18, 18, 48.69, 49.59, "liner", True)
        rect(-6.84, 6.84, *strip(17.84,18), 48.69, 49.59, "liner", True)
        rect(*strip(7,8.5), -18, 18, 49.59, 49.60, "soffit")
        rect(-8.5, 8.5, *strip(18,19.5), 49.59, 49.60, "soffit")
        for v in range(-17, 18):
            rect(*strip(7,8.5), v-.012, v+.012, 49.60, 49.603, "joint")
        for u in range(-8, 9):
            rect(u-.012, u+.012, *strip(18,19.5), 49.60, 49.603, "joint")

        # Loop centred at 32 m. North and south entries and both cross walks.
        rect(*strip(30.4,33.6), -30.4, 30.4, 49.59, 49.599, "stone")
        rect(-33.6, 33.6, *strip(30.4,33.6), 49.59, 49.599, "stone")
        rect(-2, 2, *strip(33.6,40.6), 49.59, 49.599, "stone")
        rect(*strip(8.5,30.4), -2, 2, 49.59, 49.599, "stone")
        for r in (30.4,33.6):
            rect(*strip(r-.08,r+.08), -r, r, 49.599, 49.605, "tile")
            for start, end in ((-r,-2), (2,r)):
                rect(start, end, *strip(r-.08,r+.08), 49.599, 49.605, "tile")
        for p in range(-30, 31, 2):
            rect(*strip(30.4,33.6), p-.012, p+.012, 49.599, 49.602, "joint")
            rect(p-.012, p+.012, *strip(30.4,33.6), 49.599, 49.602, "joint")
        for v0, v1 in ((-5.85,-2), (2,5.85)):
            rect(*strip(11,13), v0, v1, 49.59, 49.599, "stone")

    # D3. Only the service covers are visible. Keep the fifth one distinct.
    rect(-11, -8.5, 4.15, 5.85, 49.59, 49.599, "stone")
    for u, v in [(-12,-5), (-12,5), (12,-5), (12,5), (-10,5)]:
        rect(u-.62, u+.62, v-.62, v+.62, 49.599, 49.604, "brass")
        rect(u-.54, u+.54, v-.54, v+.54, 49.604, 49.607, "liner" if u == -10 else "green")
        for i in range(-3, 4):
            rect(u-.42, u+.42, v+i*.13-.025, v+i*.13+.025, 49.607, 49.610, "steel")
    rng = random.Random(seed)
    # Keep the approved planting sequence after removing the painted waves.
    for _ in range(44*3):
        rng.random()

    planting(b, mats, rect, rng)


def planting(b, mats, rect, rng):
    """D1. Keep the surveyed trunk positions. Vary the forks and the crown silhouettes."""
    def form(u, v, profile, sides, colours, **opts):
        b.seen.lathe((u-18, 10-v), profile, sides, [mats[c] for c in colours], **opts)

    def shrub(u, v, base, radius, high):
        form(u, v, [(base, radius*.8), (base+high*.55, radius), (base+high, radius*.51)],
             6, ["holly", rng.choice(("leaf", "bud", "sage"))], turn=rng.uniform(9,25),
             squash=(1, rng.uniform(.68,1.3)))

    def tree(u, v):
        h = rng.uniform(55.7,57.1)
        form(u, v, [(50.08,.45),(50.48,.31),(52.54,.23),(h-.5,.12)], 8, ["bark"], turn=9)
        b.hit((u-18, 52.48, v-10), (.52,4.8,.52))
        turn = rng.random()*math.tau
        top = rng.choice(("leaf","bud","sage"))
        for j in range(3):
            a = turn + j*math.tau/3
            x, z = u+1.54*math.cos(a), v+1.54*math.sin(a)
            y = h + rng.uniform(-1.25,.28)
            b.seen.beam(bl((u-18,52.18+.36*j,v-10)), bl((x-18,y,z-10)),
                        .29,.29,mats["bark"],end_width=.12,end_height=.12)
            form(x, z, [(y-1.42,.52), (y-.56,1.74), (y+.46,1.90), (y+1.68,.77)],
                 7, ["shade","holly",top], turn=rng.uniform(8,22), squash=(1,.92))
        form(u, v, [(h-.8,1.43),(h+.75,2.4),(h+2.18,1.85),(h+2.9,.72)],
             8, ["holly","leaf",top], turn=16, lean=(.16*math.cos(turn),.16*math.sin(turn)))

    for u in (-20,18):
        for v in (-15,15):
            # One solid envelope under the planting, with a terracotta rim.
            b.hit((u-18, 49.835, v-10), (8,.49,18))
            rect(u-4, u+4, v-9, v+9, 49.59, 50, "terracotta")
            rect(u-4, u+4, v-9, v+9, 50, 50.08, "cap")
            rect(u-3.78, u+3.78, v-8.80, v+8.80, 50.08, 50.084, "leaf")
            for z in (v-5,v+5):
                tree(u,z)
            for i in range(19):
                shrub(u+rng.uniform(-3,3), v+rng.uniform(-8,8), 50.08,
                      rng.uniform(.37,.86), rng.uniform(.34,.83))

    # Low planting on the four narrow beds at the ends of the pond.
    for u in (-6.45,6.45):
        for side in (-1,1):
            for i in range(9):
                shrub(u+rng.uniform(-.4,.4), side*(20+i*.55), 49.59,
                      rng.uniform(.42,.76), rng.uniform(.27,.57))


def porches(b, mats, slab):
    """West 1, the three garden front doors nearest the west lift."""
    def trim(a,c,x,z,lo,hi,role,solid=False):
        slab(-73-c,-73-a,centre+x-10,centre+z-10,49.59+lo,49.59+hi,role,solid)

    def pot(offset,r,h,colour):
        u,v = -73.58,10-centre-offset
        def rings(profile,roles,sides=8):
            b.seen.lathe((u,v),[(49.59+y,w) for y,w in profile],sides,[mats[k] for k in roles])
        rings([(.021,.70*r),(h-.06,r),(h,r+.035)],[colour,"brass"])
        b.hit((u,49.59+h/2,-v),(1.65*r,h,1.65*r))
        rings([(h,.6*r),(h+.23,1.15*r),(h+.40,.5*r)],["shade","holly"],7)
        for i in range(7):
            angle = (i*2.4+offset)
            end = (u+r*math.cos(angle),v+r*math.sin(angle),49.59+h+.52+.12*(i%4))
            b.seen.beam((u,v,49.59+h+.16),end,.14,.08,mats[["leaf","sage","bud"][i%3]],
                        end_width=.025,end_height=.022)

    for n,centre in enumerate((-30.6,-10.6,9.4)):
        rug,finish = [("tile","terracotta"),("terracotta","green"),("green","tile")][n]
        # Keep the opening and call plate clear. Each porch has its own
        # glazed ceramic inset between walnut stiles and a brass picture rail.
        for side in (-1,1):
            def panel(a,c,d,e,y,h,role):
                trim(d,e,*sorted((a*side,c*side)),y,h,role)
            panel(1.13,3.66,.015,.054,.13,3.13,"bark")
            panel(1.22,3.57,.054,.074,.25,2.99,finish)
            panel(1.33,3.46,.074,.094,1.19,2.88,"cart")
            panel(1.35,3.44,.094,.11,1.36,2.72,rug)
            for j in range(7):
                t = 1.45+j*.31
                panel(t,t+.047,.11,.155,1.36,2.72,"bark")
            panel(1.16,3.63,.054,.155,1.07,1.12,"brass")
        trim(.015,.18,-3.67,3.67,3.13,3.24,"bark")
        trim(.04,.21,-3.67,3.67,3.24,3.29,"brass")
        # Shallow oak deck, inset welcome mat and a brass light over it.
        trim(.04,1.32,-3.66,3.66,.006,.019,"cart")
        for t in (-3.2,-2.6,-2,-1.4,1.4,2,2.6,3.2):
            trim(.04,1.32,t-.009,t+.009,.019,.022,"shadow")
        trim(.09,1.16,-.93,.93,.019,.026,rug)
        for t in (-.81,.81):
            trim(.13,1.12,t-.025,t+.025,.026,.030,"paving")
        trim(.06,.56,-1.07,1.07,2.92,3.02,"green")
        trim(.21,.46,-.81,.81,2.90,2.92,"lamp")
        pot(-3.1,.34,.55+.15*n,finish)
        if n==1:
            pot(-2.16,.26,.37,"terracotta")
            pot(2.61,.40,.62,"terracotta")
            continue
        # A shoe bench by the entrance. One resident keeps a second pot.
        for t in (1.65,2.75):
            trim(.12,.67,t-.05,t+.05,.02,.39,"green",True)
        trim(.1,.71,1.44,2.97,.39,.47,"cart",True)
        trim(.13,.69,1.46,2.95,.47,.55,rug)
        if n==0:
            pot(-2.12,.22,.32,"tile")
        else:
            for t in (1.58,1.79,2.0,2.21,2.42,2.63,2.84):
                trim(.06,.15,t-.09,t+.09,.55,1.08,"cart",True)


def build(site="W1"):
    oc.reset()
    b = Build("WestOne" if site=="W1" else "Garden"+site)
    mats = {k: oc.mat(k, v) for k, v in COLOURS.items()}

    def slab(x0, x1, z0, z1, y0, y1, role, solid=False):
        b.box(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2),
              (x1-x0, y1-y0, z1-z0), mats[role], solid=solid)

    foundations(slab,site)
    if site=="W1":
        station(b, mats, slab)
        porches(b,mats,slab)
    else:
        slab(-102.6,66.6,-70,50,33.95,FLOOR,"stone",True)
    river = 1 if site[0]=="W" else -1
    for u in (-43,-20,0,18,43):
        x = river*u-18
        for z in range(-50, 31, 10):
            def square(width, bottom, top, role, solid=False):
                r = width/2
                slab(x-r, x+r, z-r, z+r, bottom, top, role, solid)

            # A single uninterrupted collision face under the stone and green bands.
            b.hit((x, (33.95+45.99)/2, z), (.72, 45.99-33.95, .72))
            for low, high, role in [(33.95, 35.04, "green"), (35.04, 35.10, "brass"),
                                    (35.10, 44.97, "stone"), (44.97, 45.05, "brass"),
                                    (45.05, 45.99, "green")]:
                square(.72, low, high, role)
            for side in [-1, 1]:
                slab(x-.132, x+.132, z+side*.36-.005, z+side*.36+.005, 35.1, 44.97, "tile")
                slab(x+side*.36-.005, x+side*.36+.005, z-.132, z+.132, 35.1, 44.97, "tile")

    garden(b, mats, slab,544+int(site[1])-1+(4 if river<0 else 0))
    name = "branches_"+site.lower()
    notes = ("West 1. Reversing track +33.35, platform +34.35 and walk to the lake. " if site=="W1"
             else site+". Study 35 footings and lower hall +34.35 m. ")
    record = oc.export(name, [b.seen, b.solid],notes=notes+"Garden +49.59, pond +49.50 m.")
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    # Allow for the long walls crossing the corners of the portrait previews.
    framing = [s * 1.35 for s in record["size_m"]]
    oc.preview(name, framing, shots=(("front", 22, 32), ("back", 204, 24)),
               middle=bl((-18, 24, -40)))


if __name__ == "__main__":
    build()
