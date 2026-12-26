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
import strokes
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
    "sign": "#193638", "ivory": "#fff3d3", "boards": "#996542",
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
        if site == "W1":
            # Option C: the track bed passes through at z = v - 10.
            gap = (MID-HALF-.26-10, MID+HALF+.26-10)
            for z0, z1 in ((-70, gap[0]), (gap[1], 50)):
                slab(x-.6, x+.6, z0, z1, top, 33.95, "concrete", True)
            slab(x-.6, x+.6, *gap, top, 32.84, "concrete", True)
        else:
            slab(x-.6, x+.6, -70, 50, top, 33.95, "concrete", True)
        for y in range(6, 33, 4):
            if y > top:
                slab(x-.606, x+.606, -69.99, 49.99, y, y+.045, "joint")
        for z in range(-60, 50, 10):
            slab(x-.61, x+.61, z-.032, z+.032, top+.01, 33.94, "joint")


MID, HALF = 15.0, 3.32   # Option C: the middle of the two tracks in v, and half the bed
PLATFORM = (-37.75, 42.25)   # 80 m, centred at u = 2.25
LIFTS = (MID-12.0, MID+12.0)   # the crossing's stairs and elevators, in v
UPPER = 39.35   # the crossing's walking surface


def board(b, mats, rect, u, v, y, face, w, h, text, unit, ground="sign"):
    """A hung board lettered on both faces. face "u": read walking along u; "v": along v."""
    t = .07
    if face == "u":
        rect(u-t, u+t, v-w/2, v+w/2, y-h/2, y+h/2, ground)
        rect(u-t-.004, u+t+.004, v-w/2, v+w/2, y-h/2, y-h/2+.07, "brass")
        sides = [((u+t+.02-18, y, v-10), (0, -1)), ((u-t-.02-18, y, v-10), (0, 1))]
    else:
        rect(u-w/2, u+w/2, v-t, v+t, y-h/2, y+h/2, ground)
        rect(u-w/2, u+w/2, v-t-.004, v+t+.004, y-h/2, y-h/2+.07, "brass")
        sides = [((u-18, y, v+t+.02-10), (1, 0)), ((u-18, y, v-t-.02-10), (-1, 0))]
    size = strokes.fit(text, w-.3, unit)
    for at, right in sides:
        strokes.paint(b, mats["ivory"], text, at, right, size, size*.9)


def platforms(b, mats, rect):
    a, c = PLATFORM
    for k in (-1, 1):
        def v(d):
            return MID + k*d
        def strip(d, e, u0, u1, y0, y1, role, solid=False):
            rect(u0, u1, *sorted((v(d), v(e))), y0, y1, role, solid)
        strip(HALF, 9.74, a, c, FLOOR, FLOOR+.005, "paving")
        strip(HALF, HALF+.06, a, c, FLOOR+.012, FLOOR+.015, "cap")
        strip(HALF+.06, HALF+.54, a, c, FLOOR+.008, FLOOR+.013, "edge")
        strip(9.66, 9.74, a, c, FLOOR+.008, FLOOR+.012, "green")
        for i in range(int((c-a)*2)):
            u = a + .25 + i*.5
            strip(HALF+.1, HALF+.5, u-.02, u+.02, FLOOR+.013, FLOOR+.017, "tile")
        for i in range(1, int((c-a)/2)):
            strip(HALF+.6, 9.6, a+i*2-.008, a+i*2+.008, FLOOR+.006, FLOOR+.007, "joint")
        for d in (4, 6, 8):
            strip(d-.008, d+.008, a, c, FLOOR+.006, FLOOR+.007, "joint")
        # A rail keeps people off the bed past each end of the platform.
        for u0, u1 in ((-84.6, a), (c, 84.6)):
            for y in (34.95, 35.4):
                strip(3.5, 3.6, u0, u1, y, y+.07, "green", True)
            n = int((u1-u0)//2.4)+1
            for i in range(n+1):
                u = u0 + (u1-u0-.09)*i/n
                strip(3.505, 3.595, u, u+.09, FLOOR, 35.4, "green", True)
        for u in (-27, -7, 12):
            for end in (-1.5, 1.5):
                strip(8.7, 9.3, u+end-.07, u+end+.07, FLOOR, 34.84, "green", True)
            for i in (-1, 0, 1):
                strip(9+i*.2-.09, 9+i*.2+.09, u-1.9, u+1.9, 34.84, 34.93, "boards", True)
            for i in (0, 1):
                strip(9.24, 9.33, u-1.9, u+1.9, 35.03+i*.22, 35.22+i*.22, "boards", True)
        name = "1  DOWNTOWN" if k < 0 else "2  CIVIC CAMPUS"
        for u in (-31, -10, 9):
            board(b, mats, rect, u, v(6.25), 37.63, "u", 4.6, .91, name, .075)
            for end in (-1.7, 1.7):
                rect(u-.035, u+.035, v(6.25)+end-.035, v(6.25)+end+.035, 38.08, 47.19, "green")
        board(b, mats, rect, -20, v(6.25), 37.63, "u", 4.6, .7, "LAKE LINE OPENING SOON", .05)
        for end in (-1.7, 1.7):
            rect(-20.035, -19.965, v(6.25)+end-.035, v(6.25)+end+.035, 37.98, 47.19, "green")
        for u in (-32, -12, 8, 31):
            for d in (6.2, 9.6):
                # The crossing passes through this run at u = 30.
                if u == 31:
                    continue
                strip(d-.18, d+.18, u-7.5, u+7.5, 40.12, 40.37, "green")
                strip(d-.135, d+.135, u-7.42, u+7.42, 40.065, 40.12, "lamp")
                for end in (-6, 6):
                    rect(u+end-.025, u+end+.025, v(d)-.025, v(d)+.025, 40.37, 47.19, "steel")
        for u in (-20, 0, 18):
            for side in (-1, 1):
                x = u + side*.41
                rect(x-.025, x+.025, v(10.15)-.345, v(10.15)+.345, 35.5, 36.82, "sign")
                rect(x-.03, x+.03, v(10.15)-.345, v(10.15)+.345, 35.74, 35.8, "brass")
                strokes.paint(b, mats["ivory"], "W1", (u+side*.45-18, 36.3, v(10.15)-10),
                              (0, -side), .055, .045)
    board(b, mats, rect, 35, .2, 37.8, "v", 5.0, .8, "EXIT  LAKE WALK", .075)
    board(b, mats, rect, 35, 29.9, 37.8, "v", 5.6, .8, "LAKE WALK - USE CROSSING", .055)
    for u, v_ in ((35, .2), (35, 29.9)):
        for end in (-2.0, 2.0):
            rect(u+end-.035, u+end+.035, v_-.035, v_+.035, 38.2, 47.19, "green")


def crossing(b, mats, rect, shape):
    """Stairs and an elevator on each platform, joined above the trains."""
    n, s = LIFTS
    rect(28, 32, n+1.55, s-1.55, 38.6, UPPER-.04, "green", True)
    rect(28, 32, n+1.55, s-1.55, UPPER-.04, UPPER, "stone", True)
    for u in (28.06, 31.94):
        for y, h, role in ((39.95, .08, "green"), (40.45, .1, "brass")):
            rect(u-.06, u+.06, n+1.55, s-1.55, y, y+h, role, True)
        v = n+1.6
        while v < s-1.55:
            rect(u-.03, u+.03, v-.03, v+.03, UPPER, 40.45, "green")
            v += .7
    for u, face in ((27.9, (0, 1)), (32.1, (0, -1))):
        rect(u-.06, u+.06, MID-4.75, MID+4.75, 38.66, 39.3, "sign")
        strokes.paint(b, mats["ivory"], "THE BRANCHES  WEST 1", (u+(-.08 if u < 30 else .08)-18, 38.98, MID-10),
                      face, .068, .06)
    for u in (29, 31):
        rect(u-.12, u+.12, n+1.8, s-1.8, 38.55, 38.6, "lamp")
    for v in LIFTS:
        outer = v-MID > 0 and 1 or -1
        # The landing.
        rect(28, 32, v-1.55, v+1.55, 38.6, UPPER, "stone", True)
        rect(28, 32, v+outer*1.49-.06, v+outer*1.49+.06, 40.45, 40.55, "brass", True)
        rect(28, 32, v+outer*1.49-.04, v+outer*1.49+.04, UPPER, 40.45, "green", True)
        # One smooth ramp to walk on; the treads are only drawn.
        corners = [(20.5, v-1.4), (28, v-1.4), (28, v+1.4), (20.5, v+1.4)]
        heights = [FLOOR, UPPER, UPPER, FLOOR]
        b.slab([(u-18, w-10) for u, w in corners], 0, 0, mats["stone"], solid=True, seen=False,
               top_y=heights, bottom_y=[y-.3 for y in heights])
        for j in range(30):
            u = 20.5+j*.25
            y = FLOOR+(j+1)/6
            rect(u, u+.25, v-1.4, v+1.4, y-.3, y-.06, "stone")
            rect(u, u+.045, v-1.4, v+1.4, y-.06, y-.044, "brass")
        for side in (-1, 1):
            w = v+side*1.46
            for rise, high, role in ((-.1, .35, "green"), (1.0, .1, "brass")):
                b.beam((20.5-18, FLOOR+rise, w-10), (28-18, UPPER+rise, w-10), .13, high, mats[role], solid=True)
            for i in range(11):
                u = 20.5+i*.75
                y = FLOOR+i*.5
                rect(u-.04, u+.04, w-.04, w+.04, y, y+1.0, "green")
        # The elevator's shaft. The car and its doors are the block's own.
        for w in (v-1.45, v+1.45):
            rect(32, 35.5, w-.06, w+.06, FLOOR, 36.0, "tile", True)
            b.hit((33.75-18, (36+42.85)/2, w-10), (3.5, 6.85, .12))
            for y in (38.45, 39.35, 41.75):
                rect(32, 35.5, w-.07, w+.07, y-.09, y+.09, "green")
        rect(35.38, 35.5, v-1.51, v+1.51, FLOOR, 36.0, "tile", True)
        b.hit((35.44-18, (36+42.85)/2, v-10), (.12, 6.85, 3.02))
        for u in (32.08, 35.42):
            for w in (v-1.45, v+1.45):
                rect(u-.08, u+.08, w-.08, w+.08, FLOOR, 42.85, "green", True)
        for u0, u1 in ((v-1.45, v-.62), (v+.62, v+1.45)):
            rect(32, 32.1, u0, u1, FLOOR, 36.65, "tile", True)
            rect(32, 32.1, u0, u1, UPPER, 41.65, "tile", True)
        rect(32, 32.1, v-1.45, v+1.45, 36.65, UPPER-.12, "green", True)
        rect(32, 32.1, v-1.45, v+1.45, 41.65, 42.85, "green", True)
        rect(32, 32.53, v-.62, v+.62, UPPER-.12, UPPER, "brass", True)
        rect(31.9, 35.6, v-1.6, v+1.6, 42.85, 43.15, "green", True)
        for y in (FLOOR+2.5, UPPER+2.45):
            rect(31.96, 32.0, v-.55, v+.55, y, y+.12, "lamp")
        board(b, mats, rect, 31.9, v, 37.3, "u", 2.6, .5, "ELEVATOR", .06)


def cafe(b, mats, rect, line):
    """Overlook Coffee behind the south platform. The counter itself is its own model."""
    u, v = 6.5, 28.65
    b.hit((u-18, FLOOR+.52, v-10), (3.66, 1.04, .95))
    rect(u-3, u+3, v-1.45, v+1.35, FLOOR+.002, FLOOR+.012, "boards")
    for x in (u-2.55, u+2.55):
        rect(x-.07, x+.07, v+.95, v+1.09, FLOOR, 37.55, "green", True)
    rect(u-2.9, u+2.9, v-.75, v+1.2, 37.55, 37.75, "green", True)
    rect(u-2.7, u+2.7, v-.6, v+1.05, 37.5, 37.55, "lamp")
    rect(u-2.9, u+2.9, v-.87, v-.75, 37.45, 38.15, "sign")
    rect(u-2.9, u+2.9, v-.89, v-.75, 37.45, 37.52, "lamp")
    strokes.paint(b, mats["ivory"], "OVERLOOK COFFEE", (u-18, 37.84, v-.9-10), (-1, 0), .058, .052)
    board(b, mats, rect, u-1.9, v-.55, 37.05, "v", 1.3, .42, "ORDER", .045)
    board(b, mats, rect, u+1.9, v-.55, 37.05, "v", 1.3, .42, "PICK UP", .04)


def menu(b, mats, rect):
    """The counter's blank board, lettered on the side the platform reads."""
    rect(5.72, 7.28, 28.815, 28.842, 36.29, 36.97, "sign")
    for i, text in enumerate(("DRIP COFFEE  $2", "CAFE LATTE  $4", "CIDER DONUT  $2")):
        strokes.paint(b, mats["ivory"], text, (6.5-18, 36.82-i*.2, 28.808-10), (-1, 0), .017, .016)


def station(b, mats, slab):
    """Studies 35B and 36. Set out from the pond centre in cross-bank u and downstream v."""
    bed, edge, back, centre = BED+18, EDGE+18, BACK+18, TRACK+18
    def rect(u0, u1, v0, v1, y0, y1, role, solid=False):
        slab(u0-18, u1-18, v0-10, v1-10, y0, y1, role, solid)

    def shape(points, y0, y1, role, solid=False):
        b.slab([(u-18, v-10) for u, v in points], y0, y1, mats[role], solid=solid)

    def line(a, c, w, h, y, role, solid=False):
        b.beam((a[0]-18, y, a[1]-10), (c[0]-18, y, c[1]-10), w, h, mats[role], solid=solid)

    # Option C (2026-12-26): two through tracks run along u across the hall, at
    # v = 13.2 and 16.8, between opposing platforms. Rail heads stay one metre
    # below the boarding surface. The old reversing track is floored over.
    north = -82.161
    lo, hi = MID-HALF, MID+HALF
    shape([(-84.6,-60), (-84.6,lo), (84.6,lo), (84.6,-60), (65,-60), (65,north),
           (18,north), (18,-60)][::-1], 33.95, FLOOR, "stone", True)
    shape([(-84.6,hi), (-84.6,60), (18,60), (18,84), (45,84), (45,60), (84.6,60),
           (84.6,hi)][::-1], 33.95, FLOOR, "stone", True)
    # The recessed bed, its two side walls and the rails.
    rect(-84.6, 84.6, lo-.26, hi+.26, 32.84, 33.19, "bed", True)
    for a in (lo-.26, hi):
        rect(-84.6, 84.6, a, a+.26, 33.19, 33.95, "green", True)
    for track in (MID-1.8, MID+1.8):
        for i in range(270):
            u = -84.6 + (i+.5)*(169.2/270)
            rect(u-.115, u+.115, track-1.23, track+1.23, 33.19, 33.253, "sleeper")
        for v in (track-.72, track+.72):
            rect(-84.6, 84.6, v-.082, v+.082, 33.19, 33.35, "steel", True)
    # Until the Lake Line runs, a low gate closes each mouth of the bed, so
    # nobody walks out of the hall into the air. Take these out with the line.
    for u in (-84.6, 84.45):
        rect(u, u+.15, lo, hi, 33.19, 35.2, "green", True)
        rect(u-.005, u+.155, lo, hi, 34.95, 35.05, "edge")
    platforms(b, mats, rect)
    crossing(b, mats, rect, shape)
    cafe(b, mats, rect, line)
    menu(b, mats, rect)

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
            # Option C: the six posts beside the tracks stand 5.15 m further out.
            moved = site == "W1" and u in (-20, 0, 18) and z in (0, 10)
            if moved:
                z = 4.85-10 if z == 0 else 25.15-10
            def square(width, bottom, top, role, solid=False):
                r = width/2
                slab(x-r, x+r, z-r, z+r, bottom, top, role, solid)

            # A single uninterrupted collision face under the stone and green bands.
            b.hit((x, (33.95+45.99)/2, z), (.72, 45.99-33.95, .72))
            for low, high, role in [(33.95, 35.04, "green"), (35.04, 35.10, "brass"),
                                    (35.10, 44.97, "stone"), (44.97, 45.05, "brass"),
                                    (45.05, 45.99, "green")]:
                square(.72, low, high, role)
            if moved:
                # Off the beam grid: carry the post on up to the soffit.
                square(.72, 45.99, 47.19, "green", True)
            for side in [-1, 1]:
                slab(x-.132, x+.132, z+side*.36-.005, z+side*.36+.005, 35.1, 44.97, "tile")
                slab(x+side*.36-.005, x+side*.36+.005, z-.132, z+.132, 35.1, 44.97, "tile")

    garden(b, mats, slab,544+int(site[1])-1+(4 if river<0 else 0))
    name = "branches_"+site.lower()
    notes = ("West 1. Two through tracks +33.35, platforms +34.35, crossing and walk to the lake. " if site=="W1"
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
