#!/usr/bin/env python3
"""Oxgate, piece 1: the corner where Main Street meets the highway (-6450, 7950). The options of
docs/towns/oxgate_design.md, their turning paths, their checks and their drawings. A design tool: nothing in the
game reads it and it changes nothing in the map.

    python tools/plan_oxgate_corner.py                 the table and the checks (PLAN_CORNER: PASS / FAIL)
    python tools/plan_oxgate_corner.py --draw          ...and art/map/oxgate_corner_<option>.svg, from above, to scale
    python tools/plan_oxgate_corner.py --break=NAME    a made fault: radius (every corner square), median (option C's
                                                       median run through the junction), aim (today's steering) must FAIL

The seat views are drawn from the same numbers by tools/plan_oxgate_corner_seat.py (Blender); --sheet=FOLDER lays them
out four to a page as art/map/oxgate_seat_<highway|main>.png.

Turning paths. Each vehicle is its own file in mods/base/vehicles/ (body, wheel_base, track, max_steer), driven as a
kinematic bicycle on its back axle: no tyre slip, no body roll. Two ways of steering are drawn:
  aim    as mods/base/scripts/ambient.gd steers today: a point 10 m ahead, thrown into the next road from 9 m out
  arc    what the design asks for: one arc from lane to lane, the radius worked out for the corner and the vehicle
The aim model is held against 386 turns measured in the game (pictures/windows631/turns.txt) by a check below.

Everything is in metres in the junction's own frame: x east, z south, the middle at (0, 0).
"""
import argparse
import json
import math
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
AT = (-6450.0, 7950.0)
DT = 1.0 / 30.0           # the game steers 60 times a second; half that moves no result here by 5 cm and halves the run
G_HOLD = 12.0            # m/s2 a player's sedan holds in a corner without sliding: ASSUMED, half the 24 peak measured in DEVLOG ("up to 24 m/s2")
CAR_ROOM = 1.4           # a player's sedan keeps its middle this far from a kerb it clips: half its 1.8 m and 0.5 m
WALK = 1.6               # m/s, core/npc.gd walk_speed
WALK_MUTCD = 3.5 * 0.3048
GREEN, AMBER, ALL_RED = 12.0, 3.0, 1.5      # region.json traffic_lights

# hw: the highway's kerb from its middle; mw: Main's. lanes: middles of its lanes on one side, from the middle out.
# centre: the middle strip's width (0 none) and what it is. r: the corner's kerb radius. pocket: the middle of the lane
# the design turns left off the highway from (today's traffic knows no such lane and turns from its inner one).
OPTIONS = {
    "today": {"title": "Today", "hw": 7.0, "mw": 7.0, "h_lanes": [1.75], "m_lanes": [1.75], "centre": 0.0, "strip": None, "r": 0.0,
              "buffer": 0.0, "walk": 4.0, "paint": "country", "lights": None},
    "a": {"title": "A. Finish the street", "hw": 7.0, "mw": 7.0, "h_lanes": [1.75], "m_lanes": [1.75], "centre": 0.0, "strip": None, "r": 4.5,
          "buffer": 0.0, "walk": 3.7, "paint": "town", "lights": "post"},
    "b": {"title": "B. The strip", "hw": 9.75, "mw": 7.0, "h_lanes": [3.9, 7.4], "m_lanes": [1.75], "centre": 4.3, "strip": "turn", "r": 9.0,
          "buffer": 1.5, "walk": 2.5, "paint": "town", "lights": "mast", "pocket": 0.0},
    "c": {"title": "C. The boulevard", "hw": 13.5, "mw": 7.0, "h_lanes": [4.25, 7.75], "m_lanes": [1.75], "centre": 5.0, "strip": "raised", "r": 9.0,
          "buffer": 3.7, "walk": 2.5, "paint": "town", "lights": "mast"},
}
VEHICLES = ["sedan", "pickup", "borg_220", "bus"]
NAMES = {"sedan": "car", "pickup": "pickup", "borg_220": "Borg 220", "bus": "bus"}


def vehicle(name):
    d = json.load(open(os.path.join(ROOT, "mods", "base", "vehicles", name + ".json"), encoding="utf-8"))
    return {"name": name, "W": float(d["body"][0]), "L": float(d["body"][2]), "wb": float(d["wheel_base"]), "track": float(d["track"]),
            "lock": float(d["max_steer"])}


def ambient():
    src = open(os.path.join(ROOT, "mods", "base", "scripts", "ambient.gd"), encoding="utf-8").read()
    k = {n: float(re.search(r"^const %s := ([0-9.]+)" % n, src, re.M)[1]) for n in ("CORNER", "CAR_HALF")}
    if "else 10.0\n\t\tvar aim_at" not in src or "var turn_at := 9.0" not in src or "clampf(angle * 1.6, -1.0, 1.0)" not in src:
        sys.exit("PLAN_CORNER: FAIL: ambient.gd steers another way now: read it again and change this model with it")
    return k


class Mouth:
    """The junction as one turn sees it: the approach comes north up x = +la, half width wa; the road it enters runs
    east and west, half width wb, its lane lb from the middle. nose: a raised strip on the approach (half width, how far out)."""

    def __init__(self, o, from_highway, lane):
        h, m = (o["hw"], o["h_lanes"]), (o["mw"], o["m_lanes"])
        (self.wa, la), (self.wb, lb) = (h, m) if from_highway else (m, h)
        self.la = la[0] if lane == "inner" else la[-1]
        self.lb = lb[0] if lane == "inner" else lb[-1]
        self.r = o["r"]
        self.strip = o["centre"] / 2 if o["strip"] == "raised" else 0.0
        self.strip_on = "a" if from_highway else "b"
        self.nose = o.get("nose", 0.0)
        self.free = 0.0          # a painted turn lane may be driven over: half its width, on the highway's arms
        if o["strip"] == "turn":
            self.free = o["centre"] / 2

    def past_kerb(self, x, y):
        """Metres a point is onto the pavement, 0 on the road."""
        ax, ay = abs(x) - self.wa, abs(y) - self.wb
        if ax <= 0 or ay <= 0:
            return 0.0
        if ax < self.r and ay < self.r:
            return max(0.0, self.r - math.hypot(self.r - ax, self.r - ay))
        return min(ax, ay)

    def on_strip(self, x, y):
        if self.strip <= 0:
            return 0.0
        across, along = (x, y) if self.strip_on == "a" else (y, x)
        return max(0.0, self.strip - abs(across)) if abs(along) > self.nose else 0.0

    def over_middle(self, x, y, turn):
        """Metres past the middle line into the other direction's lane, on the arm left and on the arm entered. A painted
        turn lane in the middle is everybody's: only what is past its far line counts."""
        fa, fb = (self.free, 0.0) if self.strip_on == "a" else (0.0, self.free)
        out = [0.0, 0.0]
        if y < -self.wb - self.r:
            out[0] = max(0.0, -x - fa)
        if turn > 0 and x > self.wa + self.r:
            out[1] = max(0.0, y - fb)
        if turn < 0 and x < -self.wa - self.r:
            out[1] = max(0.0, -y - fb)
        return out


def outline(x, y, h, v, n=5):
    """The body's outline (points all along its sides, not its corners alone) from the back axle's place."""
    c, s = math.cos(h), math.sin(h)
    cx, cy = x + c * v["wb"] / 2, y + s * v["wb"] / 2
    L, W = v["L"] / 2, v["W"] / 2
    ring = [(L, W), (L, -W), (-L, -W), (-L, W)]
    pts = []
    for i in range(4):
        a, b = ring[i], ring[(i + 1) % 4]
        for k in range(n):
            t = k / n
            f, l = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            pts.append((cx + c * f - s * l, cy + s * f + c * l))
    return pts


def tyres(x, y, h, v):
    c, s = math.cos(h), math.sin(h)
    t = v["track"] / 2
    return [(x + c * f - s * l, y + s * f + c * l) for f in (0.0, v["wb"]) for l in (-t, t)]


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def drive(v, m, turn, how, R=None, k=None, wide=0.0):
    """One vehicle through one turn (turn +1 right, -1 left). Returns the worst of each measure and the poses."""
    ex = 1.0 if turn > 0 else -1.0
    ey = -m.lb if turn > 0 else m.lb
    x, y, h, steer = m.la, -34.0 - v["wb"], math.pi / 2, 0.0
    entered = False
    half = v["L"] / 2
    turn_at = 9.0 - (max(0.0, half - k["CAR_HALF"]) if turn < 0 else 0.0)
    path = arc_path(m, turn, R, wide) if how == "arc" else None
    speed = k["CORNER"]
    w = {"kerb": 0.0, "body": 0.0, "strip": 0.0, "left": 0.0, "entered": 0.0, "gap": 99.0}
    poses = []
    for _ in range(3000):
        c, s = math.cos(h), math.sin(h)
        mx, my = x + c * v["wb"] / 2, y + s * v["wb"] / 2
        if how == "arc":
            tx, ty = ahead(path, x, y, max(2.6, 0.75 * v["wb"]))
            lx, lz = -(tx - x) * s + (ty - y) * c, (tx - x) * c + (ty - y) * s
            want = math.atan(v["wb"] * 2 * lx / max(0.5, lx * lx + lz * lz))
        else:
            if not entered:
                to_go = -my
                tx, ty = (m.la, my + 10.0) if to_go > 10 else (ex * (10 - to_go), ey)
                entered = to_go < turn_at
            else:
                tx, ty = ex * max(mx * ex + 10, 7.0), ey
            want = max(-1.0, min(1.0, wrap(math.atan2(ty - my, tx - mx) - h) * 1.6)) * v["lock"]
        want = max(-v["lock"], min(v["lock"], want))
        steer += max(-2.5 * DT, min(2.5 * DT, want - steer))
        h += speed * math.tan(steer) / v["wb"] * DT
        x += math.cos(h) * speed * DT
        y += math.sin(h) * speed * DT
        poses.append((x, y, h))
        if y < -m.wb - m.r - 16:                 # still on the straight, far from anything
            continue
        body, wheels = outline(x, y, h, v), tyres(x, y, h, v)
        w["kerb"] = max(w["kerb"], max(m.past_kerb(*p) for p in wheels))
        w["body"] = max(w["body"], max(m.past_kerb(*p) for p in body))
        w["strip"] = max(w["strip"], max(m.on_strip(*p) for p in wheels))
        for p in body:
            a, b = m.over_middle(p[0], p[1], turn)
            w["left"], w["entered"] = max(w["left"], a), max(w["entered"], b)
        if (x + math.cos(h) * v["wb"] / 2) * ex > 32:
            break
    return w, poses


def arc_path(m, turn, R, wide=0.0):
    """Lane, arc, lane. wide: a long vehicle turning right comes out this far toward the kerb and eases back over 14 m."""
    ex, ey = (1.0, -m.lb - wide) if turn > 0 else (-1.0, m.lb)
    cx, cy = m.la + ex * R, ey - R
    pts = [(m.la, -80.0)]
    for i in range(25):
        a = math.pi / 2 * i / 24
        pts.append((cx - ex * R * math.cos(a), cy + R * math.sin(a)))
    if wide:
        pts += [(cx + ex * 5, ey), (cx + ex * 19, ey + wide)]
    pts.append((cx + ex * 90, ey + wide))
    return pts


def ahead(pts, x, y, d):
    best, at = 1e9, (0, 0.0)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        ux, uy = b[0] - a[0], b[1] - a[1]
        n2 = ux * ux + uy * uy
        t = max(0.0, min(1.0, ((x - a[0]) * ux + (y - a[1]) * uy) / n2)) if n2 > 1e-12 else 0.0
        q = math.hypot(x - a[0] - t * ux, y - a[1] - t * uy)
        if q < best:
            best, at = q, (i, t)
    i, t = at
    while i < len(pts) - 1:
        a, b = pts[i], pts[i + 1]
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        if n * (1 - t) >= d and n > 1e-9:
            t += d / n
            return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        d -= n * (1 - t)
        i, t = i + 1, 0.0
    return pts[-1]


def best_arc(v, m, turn, k):
    """The arc a driver should take here: the widest of those that do least harm, begun and ended no further out than
    the lines cars wait at. A long vehicle turning right may come out toward the kerb."""
    lo = v["wb"] / math.tan(v["lock"]) * 1.02
    hi = min(m.wb + m.r + 4.5 - turn * m.lb, m.wa + m.r + 4.5 - turn * m.la)
    got = None
    for wide in ((0.0,) if turn < 0 or v["L"] < 5.5 else (0.0, 1.75)):
        R = lo
        while R <= max(hi, lo):
            w, poses = drive(v, m, turn, "arc", R, k, wide)
            harm = 5 * w["kerb"] + 5 * w["strip"] + w["left"] + w["entered"] + 0.5 * w["body"]
            if got is None or harm < got[0] - 0.02 or (harm < 0.03 and wide == got[4]):
                got = (harm, R, w, poses, wide)
            R += 1.0
    return got[1], got[2], got[3]


TURNS = [("highway to Main, right", True, 1, "outer"), ("highway to Main, left", True, -1, "inner"),
         ("Main to highway, right", False, 1, "outer"), ("Main to highway, left", False, -1, "inner")]


def turns(o, how, k, names=VEHICLES):
    out = {}
    for label, hwy, turn, lane in TURNS:
        for n in names:
            v, m = vehicle(n), Mouth(o, hwy, lane)
            if how == "arc":
                if hwy and turn < 0:
                    m.la = o.get("pocket", m.la)
                R, w, poses = best_arc(v, m, turn, k)
            else:
                R, (w, poses) = None, drive(v, m, turn, "aim", None, k)
            out[(label, n)] = {"R": R, "w": w, "poses": poses, "hwy": hwy, "turn": turn, "m": m, "v": v}
    return out


def over_from(q, d):
    """The worst a turn's body is past the middle line, counted from d metres out from the junction's middle on both roads.
    The checks count from where the corner's curve ends, where others wait: further out the rounder and wider the junction.
    This is the same distance for every option, so it is the one to compare them by."""
    m, t, out = q["m"], q["turn"], 0.0
    fa, fb = (m.free, 0.0) if m.strip_on == "a" else (0.0, m.free)
    for p in q["poses"]:
        for x, y in outline(p[0], p[1], p[2], q["v"]):
            if y < -d:
                out = max(out, -x - fa)
            if t * x > d:
                out = max(out, t * y - fb)
    return out


# ---- what a player can do there ----
def player_right(o, hwy=True):
    """The widest line a player's sedan can take right without leaving its own side: in from the inside lane, past the
    kerb by CAR_ROOM, out to the middle line. Returns (radius, m/s at G_HOLD)."""
    e1 = (o["hw"] - o["h_lanes"][0]) if hwy else (o["mw"] - 1.4)
    e2 = (o["mw"] - 1.4) if hwy else (o["hw"] - o["h_lanes"][0])
    r, R = o["r"], 4.8
    while R < 60:
        cx, cy = R - e1, R - e2                      # the line's middle, from where the two kerb lines cross
        # nearest the line comes to the kerb: against the kerb's own arc, or its corner
        gap = min(kerb_gap(cx - R * math.cos(a), cy - R * math.sin(a), r) for a in [math.pi / 2 * i / 60 for i in range(61)])
        if gap < CAR_ROOM:
            break
        R += 0.05
    return R, math.sqrt(G_HOLD * R)


def kerb_gap(x, y, r):
    """How far a point on the road is from the kerb of the corner at the origin (pavement: x > 0 and y > 0, rounded r)."""
    if x <= r and y <= r and r > 0:
        return math.hypot(r - x, r - y) - r
    if x <= 0 and y <= 0:
        return math.hypot(x, y)
    return max(-x, -y) if x <= 0 or y <= 0 else -min(x, y)


def turn_round():
    """The room from kerb to kerb a player's sedan needs to go right round at full lock, and its back axle's radius."""
    v = vehicle("sedan")
    R = v["wb"] / math.tan(v["lock"])
    return 2 * math.hypot(R + v["W"] / 2, v["wb"] / 2 + v["L"] / 2), R


# ---- the corner as shapes, in the junction's frame (x east, z south): the drawing and the seat view both read these ----
KERB_W = 0.3
CROSS = (0.7, 3.3)              # a crossing lies this far out from the mouth, the game's own (ways_look.json)
LINE = (4.3, 4.75)              # ...and the line a lane waits at
LAMP_EVERY, BENCH_CLEAR = 40.0, 30.0
POCKET = 45.0                   # the left-turn pocket: from the line back this far (Indiana 46-5.02(02): at lights the turn lane becomes a pocket)
ASPHALT, WAY, LOT, GRASS, WALKC, KERBC, WHITE, YELLOW, BOX, SHRUB = ("#3a3a3d", "#4a4943", "#4d4d50", "#66793f", "#a3a199", "#c9c7be", "#e8e6df", "#d9b52f", "#2b2b2d", "#4f6a34")


def rect(x0, z0, x1, z1):
    return [(min(x0, x1), min(z0, z1)), (max(x0, x1), min(z0, z1)), (max(x0, x1), max(z0, z1)), (min(x0, x1), max(z0, z1))]


def mouth(o, highway):
    """How far out an arm is clear of the other road and its corners' curves."""
    return (o["mw"] if highway else o["hw"]) + o["r"]


def kerb_run(o, sx, sz, d, reach):
    """The corner's edge d metres behind the kerb face, from the highway's arm round to Main's."""
    r, hw, mw = o["r"], o["hw"], o["mw"]
    pts = [(hw + d, reach)]
    if r - d > 0.05:
        for i in range(19):
            a = math.pi / 2 * i / 18
            pts.append((hw + r - (r - d) * math.cos(a), mw + r - (r - d) * math.sin(a)))
    else:
        pts.append((hw + d, mw + d))
    pts.append((reach, mw + d))
    return [(sx * x, sz * z) for x, z in pts]


def foot(o):
    """Out from the highway's middle to the back of its pavement."""
    return o["hw"] + KERB_W + o["buffer"] + o["walk"]


def pieces(o, reach=160.0):
    """[(what, polygon, colour, height)], in the order they are laid."""
    out = []
    hw, mw, r = o["hw"], o["mw"], o["r"]
    town = o["paint"] == "town"
    add = lambda what, poly, col, y: out.append((what, poly, col, y))
    add("lot", rect(-reach, -reach, reach, reach), LOT, -0.02)
    main_back = mw + KERB_W + 3.7
    for sx in (1, -1):                                       # the lots' own grass strip, 11 to 23 m from the highway's middle, as the map has it
        for z0, z1 in ((19, 81), (119, reach)):
            for sz in (1, -1):
                add("grass", rect(sx * 11, sz * z0, sx * 23, sz * z1), GRASS, 0.0)
    for sx in (1, -1):
        for sz in (1, -1):
            if o["r"] > 5:                                   # the green corner: the strip carried on round, low
                b = foot(o)
                add("grass", rect(sx * b, sz * main_back, sx * 23, sz * 19), GRASS, 0.0)
                add("shrub", rect(sx * (b + 2.6), sz * (main_back + 2.6), sx * (b + 6.4), sz * (main_back + 4.0)), SHRUB, 0.5)
                add("shrub", rect(sx * (b + 2.6), sz * (main_back + 4.0), sx * (b + 4.0), sz * (main_back + 7.4)), SHRUB, 0.5)
            front, x_back, z_back = kerb_run(o, sx, sz, KERB_W, reach), sx * foot(o), sz * main_back
            add("walk", front + [(sx * reach, z_back), (x_back, z_back), (x_back, sz * reach)], WALKC, 0.15)
            add("kerb", kerb_run(o, sx, sz, 0.0, reach) + kerb_run(o, sx, sz, KERB_W, reach)[::-1], KERBC, 0.16)
            if o["buffer"]:
                add("grass", rect(sx * (hw + KERB_W), sz * (mw + r + 5.5), sx * (hw + KERB_W + o["buffer"]), sz * reach), GRASS, 0.17)
    road = []
    for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        run = kerb_run(o, sx, sz, 0.0, reach)
        road += run if sx * sz < 0 else run[::-1]
    add("road", road, ASPHALT, 0.0)
    paint = lambda poly, col=WHITE: add("paint", poly, col, 0.012)

    def along(hwy, side, a0, a1, c0, c1, col=WHITE):
        """A strip on an arm: a0..a1 out from the middle, c0..c1 across it (right of the way out)."""
        paint(rect(c0, side * a0, c1, side * a1) if hwy else rect(side * a0, c0, side * a1, c1), col)
    mh, mm = mouth(o, True), mouth(o, False)
    if not town:                                             # today: a country road's paint laid through a town
        add("way", rect(-3.8, -reach, 3.8, reach), WAY, 0.004)
        add("way", rect(-reach, -3.8, reach, 3.8), WAY, 0.004)
        add("box", rect(-3.8, -8.7, 3.8, 8.7), BOX, 0.008)
        add("box", rect(-8.7, -3.8, 8.7, 3.8), BOX, 0.008)
        for hwy in (True, False):
            for side in (1, -1):
                for e in (1, -1):
                    along(hwy, side, 8.7, reach, e * 3.45 - 0.06, e * 3.45 + 0.06)
                a = 12.0
                while a < reach:
                    along(hwy, side, a, a + 3.5, -0.06, 0.06)
                    a += 12.0
        return out
    # Main's arms: a double yellow line, the crossing, the line to wait at
    for side in (1, -1):
        for e in (1, -1):
            along(False, side, mm + LINE[0], reach, e * 0.2 - 0.08, e * 0.2 + 0.08, YELLOW)
        along(False, side, mm + LINE[0], mm + LINE[1], side * 0.35, side * (mw - 0.5))
        for w, half in ((mw, mw),):
            c = -half + 0.7
            while c + 0.7 <= half - 0.3:
                along(False, side, mm + CROSS[0], mm + CROSS[1], c, c + 0.7)
                c += 1.4
        a = mm + LINE[1] + 25                                # the kerb lane is for parking, but not this near the corner
        while a < reach:
            for e in (1, -1):
                along(False, side, a, a + 0.12, e * 3.6, e * (mw - 0.3))
            a += 6.0
    # the highway's arms
    half = o["centre"] / 2
    for side in (1, -1):
        c = -hw + 0.6
        while c + 0.7 <= hw - 0.3:
            if o["strip"] != "raised" or min(abs(c), abs(c + 0.7)) > half or c * (c + 0.7) > 0 and min(abs(c), abs(c + 0.7)) >= half:
                along(True, side, mh + CROSS[0], mh + CROSS[1], c, c + 0.7)
            c += 1.4
        near = -side                                         # traffic comes in on the far-side-of-the-page's right: south arm east, north arm west
        lo = -half if o["strip"] == "turn" else half + 0.1
        edge = hw - 0.5
        along(True, side, mh + LINE[0], mh + LINE[1], side * (lo if o["centre"] else 0.35), side * edge)
        if not o["centre"]:
            for e in (1, -1):
                along(True, side, mh + LINE[0], reach, e * 0.2 - 0.08, e * 0.2 + 0.08, YELLOW)
            a = mh + LINE[1] + 25
            while a < reach:
                for e in (1, -1):
                    along(True, side, a, a + 0.12, e * 3.6, e * (hw - 0.3))
                a += 6.0
        else:
            for e in (1, -1):                                # lane lines
                a = mh + LINE[1]
                n = 0
                while a < reach:
                    along(True, side, a, a + (8 if n == 0 else 3), e * (half + 3.5) - 0.06, e * (half + 3.5) + 0.06)
                    a += 14 if n == 0 else 9
                    n += 1
        if o["strip"] == "turn":
            p0, p1 = mh + LINE[0], mh + LINE[0] + POCKET
            along(True, side, p0, p1, side * half - 0.08, side * half + 0.08)                    # the pocket's right edge, white
            for q in (0.0, 0.28):
                along(True, side, p0, p1, -side * (half - q) - 0.06, -side * (half - q) + 0.06, YELLOW)     # and the double yellow on its left
            for e in (1, -1):                                # beyond it, the lane both ways may turn from: solid outside, broken inside
                along(True, side, p1 + 4, reach, e * half - 0.06, e * half + 0.06, YELLOW)
                a = p1 + 4
                while a < reach:
                    along(True, side, a, a + 3, e * (half - 0.28) - 0.06, e * (half - 0.28) + 0.06, YELLOW)
                    a += 9
            for a in (p0 + 5, p0 + 22):
                for poly in arrow(a, side):
                    paint(poly)
    if o["strip"] == "raised":
        for side in (1, -1):
            c0, c1 = mh + CROSS[0] - 0.2, mh + CROSS[1] + 0.2
            for a0, a1 in ((mh - 1.0, c0), (c1, reach)):
                add("kerb", rect(-half, side * a0, half, side * a1), KERBC, 0.16)
                if a1 - a0 > 3:
                    add("grass", rect(-half + 0.3, side * (a0 + 0.3), half - 0.3, side * a1), GRASS, 0.17)
    return out


def arrow(a, side):
    """A left-turn arrow in the middle lane, its foot a + 3 out, pointing to the driver's left. side +1: the south arm."""
    pts = [(-0.08, 3.0), (0.12, 3.0), (0.12, 0.9), (-0.08, 0.9)], [(0.12, 0.9), (0.12, 0.66), (-0.7, 0.66), (-0.7, 0.9)], [(-0.7, 0.3), (-0.7, 1.26), (-1.4, 0.78)]
    return [[(side * x * 1.0 + 0.0, side * (a + z)) for x, z in p] for p in pts]


def furniture(o, reach=150.0):
    """[(what, x, z, facing yaw)]: what stands at the corner. yaw 0 faces south (+z)."""
    out = []
    hw, mw = o["hw"], o["mw"]
    if o["paint"] != "town":
        for sx in (1, -1):
            for sz in (1, -1):
                out.append(("lamp_post", sx * (hw + 0.6), sz * (mw + 0.6), math.degrees(math.atan2(-sx, -sz))))
        return out
    mh, mm = mouth(o, True), mouth(o, False)
    back = KERB_W + 0.65
    if o["lights"] == "mast":                                # over the far side of the junction, facing the traffic
        out += [("mast", hw + back, -mh, 0.0), ("mast", -hw - back, mh, 180.0),
                ("mast_short", -mm, -mw - back, 90.0), ("mast_short", mm, mw + back, -90.0)]
    else:                                                    # beside the waiting line, where the game stands them now
        a, b = mh + LINE[0], mm + LINE[0]
        out += [("post", hw + back, a, 0.0), ("post", -hw - back, -a, 180.0), ("post", -b, mw + back, -90.0), ("post", b, -mw - back, 90.0)]
    lx = hw + KERB_W + (o["buffer"] / 2 if o["buffer"] else 0.4)
    a = mh + 14.0
    n = 0
    while a < reach:
        for side in (1, -1):
            sx = 1 if (n % 2 == 0) == (side > 0) else -1
            out.append(("cobra", sx * lx, side * a, -90.0 * sx))
        a += LAMP_EVERY / 2
        n += 1
    return out


def lots(rows=(7650, 7750, 7850, 7950, 8050)):
    """The buildings and tall signs of the blocks round the corner, from the script that builds them:
    [(what, x0, z0, x1, z1)] in the junction's frame."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import make_oxgate_crossroads as M
    out = []
    for row in rows:
        for side in ("west", "east"):
            cx, cz = M.square(row, side)[0] * M.CELL - AT[0], row + 50 - AT[1]
            c = M.center(row, side)
            if c is not None:
                for label, model, x, z, face, units, (x0, x1), w in c[0]:
                    out.append((label, cx + x0, cz + z - w / 2, cx + x1, cz + z + w / 2))
            px, pz = M.pylon_at(row, side)
            out.append(("sign", cx + px - M.PYLON_W / 2, cz + pz - M.PYLON_D / 2, cx + px + M.PYLON_W / 2, cz + pz + M.PYLON_D / 2))
    return out


# ---- the turns shown in the drawing: from the junction's turning frame to the page ----
def to_page(hwy, x, y):
    return (x, -y) if hwy else (-y, -x)           # north up the highway's south arm; west along Main's east arm


def player_line(o):
    """A player's sedan right from Main (going west) to the highway north, at the most it holds: [(x, z, heading)]."""
    R, v = player_right(o, False)
    e1, e2 = o["mw"] - 1.4, o["hw"] - o["h_lanes"][0]
    pts = [(o["hw"] - e2 + R + d, -(o["mw"] - e1)) for d in range(int(max(0, 42 - (o["hw"] - e2 + R))), 0, -1)]
    for i in range(41):
        a = math.pi / 2 * i / 40
        pts.append((o["hw"] - e2 + R - R * math.sin(a), -(o["mw"] - e1 + R - R * math.cos(a))))
    z = pts[-1][1]
    while z > -27:
        z -= 1
        pts.append((pts[-1][0], z))
    return pts, v


# ---- drawing ----
S = 15.0
VIEW = (-46.0, -40.0, 46.0, 33.0)
BLUE, AMBERC, PINK, RED = "#56c4ff", "#ffb23e", "#ff5fb0", "#ff3b30"
HEAD = {
    "today": ("Today", "Two country roads crossing in the middle of a town: no lights, no crossings, nobody has right of way."),
    "a": ("A.  Finish the street", "The kerbs stay where they are. Rounded corners, town paint, crossings, plain traffic lights."),
    "b": ("B.  The strip   (recommended)", "Four lanes and a shared turning lane down the middle. Big round corners, lights hung over the road."),
    "c": ("C.  The boulevard", "The plan you signed off on 14 December: four lanes with a raised, planted middle."),
}


def draw(key, k):
    o = OPTIONS[key]
    x0, z0, x1, z1 = VIEW
    W, H, TOP, FOOT_H = (x1 - x0) * S, (z1 - z0) * S, 118, 96
    X = lambda x: (x - x0) * S
    Z = lambda z: TOP + (z - z0) * S
    P = lambda poly: " ".join("%.1f,%.1f" % (X(a), Z(b)) for a, b in poly)
    o_ = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" font-family="Segoe UI, Helvetica, Arial, sans-serif">' % (W, TOP + H + FOOT_H),
          '<rect width="100%" height="100%" fill="#17181b"/>',
          '<defs><clipPath id="page"><rect x="0" y="%d" width="%d" height="%d"/></clipPath>' % (TOP, W, H)]
    how = "aim" if key == "today" else "arc"
    t = turns(o, how, k, ["sedan", "bus"])
    shown = [(t[("highway to Main, left", "sedan")], BLUE, "car"), (t[("highway to Main, right", "bus")], AMBERC, "bus")]
    # the wrong side of the road, where a turn past the middle line shows red
    wrong = {"car": rect(-60, 0, -o["hw"] - o["r"], 30), "bus": rect(o["hw"] + o["r"], -30, 60, 0)}
    wrong_a = rect(-60, mouth(o, True), -(o["centre"] / 2), 60)
    for n in wrong:
        o_.append('<clipPath id="w_%s"><polygon points="%s"/><polygon points="%s"/></clipPath>' % (n, P(wrong[n]), P(wrong_a)))
    o_.append('</defs><g clip-path="url(#page)">')
    for what, poly, col, y in pieces(o):
        o_.append('<polygon points="%s" fill="%s"/>' % (P(poly), col))
    # where each vehicle's body goes
    for got, col, n in shown:
        polys = ""
        for q in got["poses"][::2]:
            body = outline(q[0], q[1], q[2], got["v"], 1)
            polys += '<polygon points="%s"/>' % P([to_page(got["hwy"], a, b) for a, b in body])
        o_.append('<g opacity="0.42" fill="%s">%s</g>' % (col, polys))
        if got["w"]["left"] + got["w"]["entered"] > 0.05:
            o_.append('<g clip-path="url(#w_%s)"><g opacity="0.85" fill="%s">%s</g></g>' % (n, RED, polys))
    line, v = player_line(o)
    o_.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-opacity="0.42" stroke-linejoin="round"/>' % (P(line), PINK, 1.8 * S))
    # one of each, to scale, part of the way round
    for got, col, n in shown:
        at = min(range(len(got["poses"])), key=lambda i: abs(got["poses"][i][2] - (math.pi / 2 + ((1.2 if key == "today" else 0.62) if n == "car" else -0.5))))
        for i, a in ((at, 1.0),):
            q = got["poses"][i]
            o_.append(car_svg([to_page(got["hwy"], *p) for p in outline(q[0], q[1], q[2], got["v"], 1)], col, P))
    i = min(range(len(line)), key=lambda i: abs(line[i][0] - (o["hw"] + 5)))
    (xa, za), (xb, zb) = line[i], line[i + 1]
    h = math.atan2(zb - za, xb - xa)
    c, s = math.cos(h), math.sin(h)
    o_.append(car_svg([(xa + c * f - s * l, za + s * f + c * l) for f, l in ((2.1, 0.9), (2.1, -0.9), (-2.1, -0.9), (-2.1, 0.9))], PINK, P))
    # what stands there
    for what, x, z, yaw in furniture(o):
        a = math.radians(yaw)
        if what in ("mast", "mast_short"):
            L = 9.0 if what == "mast" else 5.0
            ax, az = -math.cos(a), math.sin(a)
            o_.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#101113" stroke-width="5"/>' % (X(x), Z(z), X(x + ax * L), Z(z + az * L)))
            for d in ((2.75, 6.25, 8.1) if what == "mast" else (2.75, 4.3)):
                o_.append('<circle cx="%.1f" cy="%.1f" r="6" fill="#36d873" stroke="#101113" stroke-width="2"/>' % (X(x + ax * d), Z(z + az * d))
                          if yaw in (0.0, 180.0) else '<circle cx="%.1f" cy="%.1f" r="6" fill="#ff4a3d" stroke="#101113" stroke-width="2"/>' % (X(x + ax * d), Z(z + az * d)))
        if what == "post":
            o_.append('<circle cx="%.1f" cy="%.1f" r="7" fill="%s" stroke="#101113" stroke-width="2.5"/>' % (X(x), Z(z), "#36d873" if yaw in (0.0, 180.0) else "#ff4a3d"))
        elif what in ("lamp_post", "cobra"):
            L = 2.0
            o_.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#101113" stroke-width="3.5"/>' % (X(x), Z(z), X(x + math.sin(a) * L), Z(z + math.cos(a) * L)))
        o_.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="#101113"/>' % (X(x), Z(z)))
    # the sizes
    zd = 29.5
    dims = [(-o["hw"], zd, o["hw"], zd, "%g m" % (2 * o["hw"]))]
    xd = -42.0
    dims.append((xd, -o["mw"], xd, o["mw"], "%g m" % (2 * o["mw"])))
    for ax, az, bx, bz, words in dims:
        o_.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#fff" stroke-width="2.5"/>' % (X(ax), Z(az), X(bx), Z(bz)))
        for ex, ez in ((ax, az), (bx, bz)):
            dx, dz = (0, 0.7) if az == bz else (0.7, 0)
            o_.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#fff" stroke-width="2.5"/>' % (X(ex - dx), Z(ez - dz), X(ex + dx), Z(ez + dz)))
        o_.append(tag((X((ax + bx) / 2), Z((az + bz) / 2) + 8), words, 23))
    if o["r"]:
        q = o["r"] * (1 - math.sqrt(0.5))
        o_.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#fff" stroke-width="2" stroke-dasharray="6 5"/>' % (
            X(-o["hw"] - q), Z(o["mw"] + q), X(-o["hw"] - o["r"]), Z(o["mw"] + o["r"])))
        o_.append(tag((X(-o["hw"] - o["r"] - 4.2), Z(o["mw"] + o["r"] + 1.6)), "corner %g m" % o["r"], 21))
    else:
        o_.append(tag((X(-o["hw"] - 7.0), Z(o["mw"] + 5.2)), "square corner", 21))
    o_.append(tag((X(-39.5), Z(-35.6)), "north  \u2191", 21))
    o_.append(tag((X(38.8), Z(o["mw"] + 2.7)), "Main Street", 21))
    o_.append(tag((X(-o["hw"] - 7.6), Z(-34.8)), "The highway", 21))
    o_.append("</g>")
    o_.append('<text x="28" y="52" font-size="38" font-weight="700" fill="#fff">%s</text>' % HEAD[key][0])
    o_.append('<text x="28" y="92" font-size="24" fill="#c9cbd1">%s</text>' % HEAD[key][1])
    y = TOP + H + 40
    lab = [(BLUE, "a car turning left"), (AMBERC, "a bus turning right"), (PINK, "you turning right, flat out: %d mph" % round(v * 2.237))]
    if key == "today":
        lab.append((RED, "on the wrong side"))
    x = 28
    for col, words in lab:
        o_.append('<rect x="%d" y="%d" width="30" height="22" rx="4" fill="%s"/><text x="%d" y="%d" font-size="23" fill="#fff">%s</text>' % (x, y - 18, col, x + 40, y, words))
        x += 78 + int(len(words) * 11.6)
    o_.append('<text x="28" y="%d" font-size="18" fill="#8f929a">%s 1 m is %d dots. %s</text>' % (
        TOP + H + 78, "To scale:", S, ("Traffic steers here as it does in the game today." if key == "today" else "Traffic is drawn turning on the smooth arc this design asks for.") + " The bus's path is worked out, not yet checked in the game."))
    o_.append("</svg>")
    path = os.path.join(ROOT, "art", "map", "oxgate_corner_%s.svg" % key)
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(o_) + "\n")
    print("  drew art/map/%s" % os.path.basename(path))


def tag(at, words, size):
    w = len(words) * size * 0.56 + 18
    return ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="5" fill="#101113" fill-opacity="0.82"/><text x="%.1f" y="%.1f" font-size="%d" fill="#fff" text-anchor="middle">%s</text>'
            % (at[0] - w / 2, at[1] - size * 1.02, w, size * 1.42, at[0], at[1], size, words))


def car_svg(q, col, P):
    """A vehicle from above: its body, and a darker windscreen toward its front. q: front-left, front-right, back-right, back-left."""
    f = lambda t, u: ((q[0][0] * (1 - u) + q[1][0] * u) * (1 - t) + (q[3][0] * (1 - u) + q[2][0] * u) * t,
                      (q[0][1] * (1 - u) + q[1][1] * u) * (1 - t) + (q[3][1] * (1 - u) + q[2][1] * u) * t)
    L = math.hypot(q[0][0] - q[3][0], q[0][1] - q[3][1])
    a, b = 1.1 / L, 1.9 / L
    return ('<polygon points="%s" fill="%s" stroke="#101113" stroke-width="2" stroke-linejoin="round"/><polygon points="%s" fill="#1d2126"/>'
            % (P(q), col, P([f(a, 0.1), f(a, 0.9), f(b, 0.9), f(b, 0.1)])))


# ---- the checks ----
def check(k, brk=""):
    ok = True

    def res(name, good, why):
        nonlocal ok
        ok = ok and bool(good)
        print("  %-42s %s  %s" % (name, "pass" if good else "FAIL", why))
    m = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
    w = {q["name"]: q for q in m["ways"]}
    res("the two roads are where they were", all([AT[0], AT[1]] in [p[:2] for p in w[n]["run"]] and (w[n]["lanes"], w[n]["kind"]) == want
                                                    for n, want in (("oxgate_strip", (4, "highway_strip")), ("row_5_1", (2, "country")))),
        "both pass (%g, %g): the strip as built, four lanes; Main still two" % AT)
    got = {key: {how: turns(o, how, k) for how in ("aim", "arc")} for key, o in OPTIONS.items()}
    if brk == "aim":
        for key in got:
            got[key]["arc"] = got[key]["aim"]
    seen = got["today"]["aim"]
    e = lambda label, n: seen[(label, n)]["w"]["entered"]
    like = (max(e("highway to Main, right", "sedan"), e("Main to highway, right", "sedan")) < 0.3 and e("highway to Main, left", "sedan") > 0.5 and
            e("highway to Main, right", "borg_220") > 0.3 and max(t["w"]["kerb"] for t in seen.values()) == 0)
    res("the steering model against the game", like, "as measured: cars clean turning right, over the middle turning left (%.1f m; 1.45 to 2.04 measured), the Borg over it "
        "turning right (%.1f m; 2.1 measured), no tyre on a pavement" % (e("highway to Main, left", "sedan"), e("highway to Main, right", "borg_220")))
    for key in ("a", "b", "c"):
        o, t = OPTIONS[key], got[key]["arc"]
        bad = ["%s %s" % (NAMES[n], label) for (label, n), q in t.items() if q["w"]["kerb"] > 0.02 or q["w"]["strip"] > 0.02 or q["w"]["left"] > 0.05 or q["w"]["entered"] > 0.05]
        res("%s: every turn, every vehicle" % key.upper(), not bad, "on the arc, 16 turns: no tyre on a kerb or the median, nobody over the middle" if not bad else "; ".join(bad[:4]))
        aim = [q for q in got[key]["aim"].values() if q["w"]["kerb"] > 0.02 or q["w"]["strip"] > 0.02 or q["w"]["left"] + q["w"]["entered"] > 0.25]
        cars = [q for (label, n), q in got[key]["aim"].items() if n in ("sedan", "pickup") and q in aim]
        print("      (steered as today: %d of 16 go wrong, %d of the 8 by a car or pickup; onto the median by up to %.1f m)" % (len(aim), len(cars), max(q["w"]["strip"] for q in got[key]["aim"].values())))
    for key in OPTIONS:                                      # one rule for all, today's steering
        q = [(n, over_from(t, 7.0) > 0.25 or t["w"]["strip"] > 0.02 or t["w"]["kerb"] > 0.02) for (label, n), t in got[key]["aim"].items()]
        print("      %-5s steered as today, all counted from 7 m out: %d of 16 go wrong, %d of the 8 by a car or pickup" % (
            key, sum(b for n, b in q), sum(b for n, b in q if n in ("sedan", "pickup"))))
    built = lots()
    for key in ("a", "b", "c"):
        o = OPTIONS[key]
        f = foot(o)
        hit = [b[0] for b in built if min(abs(b[1]), abs(b[3])) < f]
        res("%s: fits between the buildings" % key.upper(), not hit and f <= 20.01 and o["mw"] + KERB_W + 3.7 <= 11.01,
            "its pavement ends %.2f m out; the drawing holds 20 m, the nearest building or sign is %.1f m out" % (f, min(min(abs(b[1]), abs(b[3])) for b in built)))
        legs = (o["hw"] - o["centre"] / 2) if o["strip"] == "raised" else 2 * o["hw"]
        res("%s: a person gets over in one green" % key.upper(), legs / WALK <= GREEN + AMBER, "%.1f m at the game's %.1f m/s: %.0f s of %.0f; at the manual's 3.5 ft/s, %.0f s and 7 s to step off" % (
            legs, WALK, legs / WALK, GREEN + AMBER, legs / WALK_MUTCD))
        # from the line, a driver sees a car 60 m off (3 s at 20 m/s) along the other road, both ways
        blind = []
        for hwy in (True, False):
            for sx in (1, -1):
                eye = ((o["h_lanes"][-1], mouth(o, True) + LINE[1] + 1.5) if hwy else (-(mouth(o, False) + LINE[1] + 1.5), o["m_lanes"][0]))
                far = (sx * 60, sx * -1 * o["m_lanes"][0] * -1) if hwy else (o["h_lanes"][0] * sx, sx * 60)
                blind += [b[0] for b in built if seg_hits(eye, far, b[1:])]
        res("%s: a clear look both ways from the line" % key.upper(), not blind, "a car 60 m off is in plain view on all four looks" if not blind else str(blind))
        if o["lights"] == "mast":
            d = 2 * mouth(o, True) + LINE[0]
            res("%s: the lights are where you look" % key.upper(), 12.2 <= d <= 54.9, "%.0f m past the line on the highway, %.0f m on Main (Indiana: 12.2 to 54.9)" % (d, 2 * mouth(o, False) + LINE[0]))
        d, R = turn_round()
        res("%s: right round in one go" % key.upper(), 2 * o["hw"] >= d, "a sedan needs %.1f m kerb to kerb, the highway has %.1f%s" % (d, 2 * o["hw"], ", but only at the junction: the middle is raised" if o["strip"] == "raised" else ""))
    print("PLAN_CORNER: %s" % ("PASS" if ok else "FAIL"))
    return ok


def seg_hits(a, b, box):
    """Does the line from a to b cross the box (x0, z0, x1, z1)?"""
    t0, t1 = 0.0, 1.0
    for i, (lo, hi) in enumerate(((min(box[0], box[2]), max(box[0], box[2])), (min(box[1], box[3]), max(box[1], box[3])))):
        d = b[i] - a[i]
        if abs(d) < 1e-9:
            if not lo <= a[i] <= hi:
                return False
            continue
        u, v = sorted(((lo - a[i]) / d, (hi - a[i]) / d))
        t0, t1 = max(t0, u), min(t1, v)
    return t0 <= t1


def set_up(brk=""):
    for key, o in OPTIONS.items():
        if brk == "radius" and key != "today":
            o["r"] = 0.0
        o["nose"] = o["mw"] + o["r"] - 1.0
        if brk == "median":
            o["nose"] = 0.0


def sheet(folder, view):
    """The four seat views on one page, named: art/map/oxgate_seat_<view>.png."""
    from PIL import Image, ImageDraw, ImageFont
    W, H, BAR, GAP = 960, 540, 52, 8
    page = Image.new("RGB", (2 * W + GAP, 2 * (H + BAR) + GAP), "#17181b")
    pen = ImageDraw.Draw(page)
    try:
        font = ImageFont.truetype("segoeuib.ttf", 28)
    except OSError:
        font = ImageFont.load_default(28)
    for i, key in enumerate(OPTIONS):
        x, y = (i % 2) * (W + GAP), (i // 2) * (H + BAR + GAP)
        pen.text((x + 16, y + 8), HEAD[key][0], fill="#fff", font=font)
        page.paste(Image.open(os.path.join(folder, "oxgate_seat_%s_%s.png" % (view, key))).convert("RGB").resize((W, H), Image.LANCZOS), (x, y + BAR))
    page.save(os.path.join(ROOT, "art", "map", "oxgate_seat_%s.png" % view), optimize=True)
    print("  drew art/map/oxgate_seat_%s.png" % view)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet", default="", metavar="FOLDER", help="lay the seat views in this folder out on two pages, and stop")
    ap.add_argument("--draw", action="store_true")
    ap.add_argument("--break", dest="brk", default="", choices=["", "radius", "median", "aim"])
    args = ap.parse_args()
    if args.sheet:
        for view in ("highway", "main"):
            sheet(args.sheet, view)
        return 0
    k = ambient()
    set_up(args.brk)
    for key, o in OPTIONS.items():
        R, v = player_right(o)
        R2, v2 = player_right(o, False)
        print("  %-22s highway %.1f m, Main %.1f m, corner %.1f m; a player's right turn: %.1f m round, %.0f mph (%.0f km/h)" % (o["title"], 2 * o["hw"], 2 * o["mw"], o["r"], R, v * 2.237, v * 3.6))
    ok = check(k, args.brk)
    if args.draw:
        for key in OPTIONS:
            draw(key, k)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
