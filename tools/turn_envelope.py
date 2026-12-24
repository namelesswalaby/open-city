#!/usr/bin/env python3
"""Turn envelope bench at Oxgate's Main and the highway (item 782, Oxgate Piece 0; Gemini row 320 after walaby's
row 310: "I wonder if our intersctions are too small"). A measurement for walaby's design call: no map change, and
the game's own driving is not touched. Every variant lives only inside this bench.

    python3 tools/turn_envelope.py                  the table, then TURN_ENVELOPE: PASS or FAIL
    python3 tools/turn_envelope.py --csv=FILE       every tick of every run as well (all four tyres and body corners)
    python3 tools/turn_envelope.py --break=corners  a made fault: the body corners are not checked (the verdict must change)
    python3 tools/turn_envelope.py --break=footprint  a made fault: four corners only, not the whole outline (Sherry's case is then missed: FAIL)

What it drives. The junction at (-6450, 7950): the highway (col_-4_2, north to south) crosses Main (row_5_1, east to
west), both two-lane ways in region.json (one 3.5 m lane each way, no median: core/ways.gd LANE, lane_offset) and a
corner radius of 0 m, as Codex (row 315), Sherry (row 317) and Gemini (row 320) measured it. Run 2 (Codex rows 330
and 333, Sherry row 328): three boundaries, reported apart: the lane edge at 3.50 m, the country surface at 3.80 m
(core/ways.gd paved_of), and the kerb at 7 m, where the asphalt ends (pictures/windows631/main_from_above.jpg). Only
the kerb is the pavement, and only it is judged. Run 1 put the kerb at 3.5 m, a road not built. The body is measured
by its whole outline, not its corners (Sherry's case, checked every run: a side from (6, 9) to (9, 6) whose corners
are clear and whose middle is 0.5 m on the pavement). A vehicle comes north up the highway's south arm and
turns right (east onto Main) or left (west onto Main), traffic keeping right.

How it drives: mods/base/scripts/ambient.gd's own law, step for step at 60 steps a second (its constants are read
from that file, so this bench follows it if it changes): aim 10 m ahead in its lane, and past the junction into the
next road's lane (a way: look = max(10, 0.7 v)); move on to the next road 9 m short of the middle (a vehicle longer
than a car turning left later by what it is longer: turn_at -= half - CAR_HALF); steer clamp(1.6 x bearing) of
max_steer, the wheels following at the game's drivers' 2.5 rad/s (core/vehicle.gd AI_STEERING); cornering at CORNER
m/s once the bearing passes 0.3 rad. Each vehicle is its file in mods/base/vehicles/: body length and width,
wheel_base, track, max_steer, its wheels at half the wheel base each side of the middle. The body is a kinematic
bicycle on its back axle: no tyre slip, no body roll. So this says where the driving law puts a vehicle, not where
the physics lets it slide.

Each run is driven empty, then occupied: a sedan waiting at the line on the road it turns into (in the lane opposite
the one it turns into: what a wide swing meets) and a person standing 0.8 m in from the kerb at the inside corner.
Occupied, the driver brakes for either when its one look along the nose meets them (ambient.gd _ahead); standing
HOLD_SECS for the same thing it is "held" (the game backs up and goes round: not modelled, the bench lets it on).
Empty, the gaps to where they would stand are printed and not judged.

The variants, one change at a time, each only here:
  default     the game as it is
  a6, a14     (a) the aim distance alone: 6 m, then 14 m, instead of 10
  b_arc       (b) a tangent arc between the two lanes with pure pursuit on the back axle (the lock ambient.gd already
              uses on a ring, item 774): radius at least 1.2 times the vehicle's own turning circle at its back axle
  c_r7.5, c_r10.5         (c) the kerb return's radius alone, 3.5 m lanes (local 6 to 7.5 m, arterial 9 to 10.5 m)
  c_lane3.75, c_lane4.0   (c) the lane width alone, a true corner
  c_local     (c) both: 7.5 m radius, 3.75 m lanes
  c_arterial  (c) both: 10.5 m radius, 4.0 m lanes
  (with a wider return the line moves out with the mouth, as the game paints it: max(LINE_AT, mouth + 4.5))

The limits, written before the first run (2026-12-21) and not moved after it, but for BODY_KERB, set for run 2 before
its first run (below):
"""
import argparse
import csv
import json
import math
import os
import re
import sys

# ---- The limits (metres). A tyre is its contact point; a body corner is the body box's corner, seen from above.
TYRE_KERB = 0.0          # no tyre past the kerb face onto the pavement
BODY_KERB = 0.0          # run 2: no part of the body over the pavement (run 1 allowed 0.5 m with the kerb at the lanes'
                         # edge; at the 7 m kerb there are 3.5 m of asphalt outside the lane to swing in, and Sherry's
                         # case, a side 0.5 m onto the pavement, must fail). Written before run 2's first run.
TYRE_ONCOMING = 0.0      # no tyre past the centre line into the oncoming lane of the road it leaves or enters
BODY_ONCOMING = 0.5      # a body corner may cross the centre line this far
WAIT_CLEAR = 0.5         # the body keeps this far from the sedan waiting at its line
PED_CLEAR = 0.5          # ...and from the person at the corner (0.3 m across)
LIMITS_NOTE = ("limits: tyre past kerb <= %.1f, body corner past kerb <= %.1f, tyre into oncoming <= %.1f, body corner into oncoming <= %.1f, "
               "gap to the waiting sedan >= %.1f, gap to the person >= %.1f (m)" % (TYRE_KERB, BODY_KERB, TYRE_ONCOMING, BODY_ONCOMING, WAIT_CLEAR, PED_CLEAR))
HOLD_SECS = 4.0          # stood this long for the same thing, it is "held" (ambient.gd backs up and goes round: not modelled)
EPS = 0.02               # numbers this near a limit are on it

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
VEHICLES = ["sedan", "pickup", "van", "borg_220", "bus"]
JUNCTION = (-6450.0, 7950.0)
WAYS = ("col_-4_2", "row_5_1")       # the highway and Main
DT = 1.0 / 60.0
STEER_RATE = 2.5                     # rad/s: core/vehicle.gd AI_STEERING "rate" (Controls.steer_step's floor)
ACCEL = 2.5                          # m/s each second, speeding up (the bench's; slowing follows the plan's want)
KERB_AT = 7.0                        # the kerb, from the middle: core/square.gd ROAD_HALF (run 2: not the lanes' edge)
SHOULDER = 0.3                       # the country surface past the lane edge: 3.80 m (core/ways.gd paved_of)
FAULT_CORNERS_ONLY = False           # --break=footprint: measure the four corners only, as run 1 did


def ambient_consts():
    """The driving law's numbers, from ambient.gd itself."""
    src = open(os.path.join(ROOT, "mods", "base", "scripts", "ambient.gd"), encoding="utf-8").read()
    got = {}
    for name in ["CAR_HALF", "LINE_AT", "BOX", "CORNER", "SLOWING", "SLOW_FROM"]:
        m = re.search(r"^const %s := ([0-9.]+)" % name, src, re.M)
        if not m:
            sys.exit("TURN_ENVELOPE: FAIL: %s not found in ambient.gd" % name)
        got[name] = float(m.group(1))
    # the aim, the turn point and the steering gain, as written in the loop
    for key, pat in [("AIM", r'else 10\.0\n\t\tvar aim_at'), ("TURN_AT", r"var turn_at := 9\.0"), ("GAIN", r"v\.in_steer = clampf\(angle \* 1\.6, -1\.0, 1\.0\)")]:
        if not re.search(pat, src):
            sys.exit("TURN_ENVELOPE: FAIL: ambient.gd's %s has changed: read it again and change this bench with it" % key)
    got.update({"AIM": 10.0, "TURN_AT": 9.0, "GAIN": 1.6})
    return got


def map_roads():
    """Both roads at the junction, from region.json: kind, lanes, speed."""
    d = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
    out = {}
    for w in d["ways"]:
        if w["name"] in WAYS:
            if not any(abs(p[0] - JUNCTION[0]) < 1 and abs(p[1] - JUNCTION[1]) < 1 for p in w.get("run", [])):
                sys.exit("TURN_ENVELOPE: FAIL: %s no longer passes (-6450, 7950)" % w["name"])
            out[w["name"]] = w
    if len(out) != 2:
        sys.exit("TURN_ENVELOPE: FAIL: the highway and Main are not both in region.json")
    return out


def vehicle(name):
    d = json.load(open(os.path.join(ROOT, "mods", "base", "vehicles", name + ".json"), encoding="utf-8"))
    return {"name": name, "W": float(d["body"][0]), "L": float(d["body"][2]), "wb": float(d.get("wheel_base", 2.6)),
            "track": float(d.get("track", 1.6)), "max_steer": float(d.get("max_steer", 0.5)), "pace": float(d.get("traffic_speed", 1.0))}


# ---- The junction: middle at (0, 0), x east, y north. Three boundaries apart (run 2, Codex rows 330 and 333):
# the lane edge (lane_w * lanes each way), the country surface (core/ways.gd paved_of: the lanes and a 0.3 m
# shoulder), and the kerb, at the street's 7 m edge (core/square.gd ROAD_HALF; the asphalt runs on to it,
# pictures/windows631/main_from_above.jpg). Only the kerb is the pavement. A corner radius r rounds the kerb.
class Junction:
    def __init__(self, lane_w, lanes_each, r, k):
        self.lane_w = lane_w
        self.lane_edge = lane_w * lanes_each
        self.surface = self.lane_edge + SHOULDER
        self.w = KERB_AT                              # the kerb
        self.lo = lane_w * 0.5                       # lane_offset: one lane each way, no median
        self.r = r
        self.line = max(k["LINE_AT"], self.w + r + 4.5)   # a way's line: mouth + 4.5, never under LINE_AT

    def pen(self, x, y, b=None, r=0.0):
        """How far a point is inside a corner beyond boundary b (the kerb, rounded by r, if b is None): 0 if not.
        Inside a corner is past b on both axes; its depth is to the nearer boundary (min(|x|, |y|) - b at a true corner)."""
        if b is None:
            b, r = self.w, self.r
        ax, ay = abs(x), abs(y)
        if ax <= b or ay <= b:
            return 0.0
        if r > 0 and ax < b + r and ay < b + r:
            return max(0.0, r - math.hypot(ax - (b + r), ay - (b + r)))
        return min(ax - b, ay - b)

    def past_kerb(self, x, y):
        return self.pen(x, y)


def footprint(poly, step=0.05):
    """The box's whole outline, not only its corners: its corners, points every step along each side, and where each
    side crosses a diagonal |x| = |y| (at a true corner the deepest point of a side is at an end or on a diagonal,
    Sherry's case, New Crucible row 328). The deepest point of a box in a corner is on its outline: the depth only
    grows going further in."""
    if FAULT_CORNERS_ONLY:
        return list(poly)
    pts = []
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        ln = math.hypot(x2 - x1, y2 - y1)
        k = max(1, int(ln / step))
        ts = [j / k for j in range(k)]
        for sgn in (1.0, -1.0):          # x = y and x = -y
            d = (x2 - x1) - sgn * (y2 - y1)
            if abs(d) > 1e-9:
                t = (sgn * y1 - x1) / d
                if 0.0 < t < 1.0:
                    ts.append(t)
        pts += [(x1 + t * (x2 - x1), y1 + t * (y2 - y1)) for t in ts]
    return pts


def reaches_corner(poly, b):
    """Whether the box's bounds reach past b on both axes at some corner (else no point of it can be in one)."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    return (max(xs) > b or min(xs) < -b) and (max(ys) > b or min(ys) < -b)


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / max(dx * dx + dy * dy, 1e-9)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def rect(cx, cy, h, L, W):
    """Corners of a box of length L, width W, middle (cx, cy), heading h (radians from +x): front-left, front-right, back-right, back-left."""
    fx, fy, rx, ry = math.cos(h), math.sin(h), math.sin(h), -math.cos(h)
    return [(cx + fx * L / 2 - rx * W / 2, cy + fy * L / 2 - ry * W / 2), (cx + fx * L / 2 + rx * W / 2, cy + fy * L / 2 + ry * W / 2),
            (cx - fx * L / 2 + rx * W / 2, cy - fy * L / 2 + ry * W / 2), (cx - fx * L / 2 - rx * W / 2, cy - fy * L / 2 - ry * W / 2)]


def poly_gap(a, b):
    """The gap between two convex boxes (negative: they overlap, by the separating axes)."""
    best = -1e9
    for poly in (a, b):
        for i in range(4):
            e = (poly[(i + 1) % 4][0] - poly[i][0], poly[(i + 1) % 4][1] - poly[i][1])
            n = (-e[1], e[0])
            ln = math.hypot(*n)
            n = (n[0] / ln, n[1] / ln)
            pa = [p[0] * n[0] + p[1] * n[1] for p in a]
            pb = [p[0] * n[0] + p[1] * n[1] for p in b]
            best = max(best, min(pb) - max(pa), min(pa) - max(pb))
    if best > 0:      # apart: the true gap is at least the axis gap; take the nearest corner to edge for a better reading
        d = min(min(seg_dist(p, q[i], q[(i + 1) % 4]) for i in range(4)) for p, q in ((p, b) for p in a))
        d = min(d, min(min(seg_dist(p, q[i], q[(i + 1) % 4]) for i in range(4)) for p, q in ((p, a) for p in b)))
        return d
    return best


def seg_box_hit(a, b, box):
    """Whether the segment a-b meets the box (an end inside it, or crossing a side)."""
    if point_box_gap(a, box) <= 0 or point_box_gap(b, box) <= 0:
        return True
    def cross(o, p, q):
        return (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])
    for i in range(4):
        c, d = box[i], box[(i + 1) % 4]
        if cross(a, b, c) * cross(a, b, d) < 0 and cross(c, d, a) * cross(c, d, b) < 0:
            return True
    return False


def point_box_gap(p, box):
    inside = True
    for i in range(4):
        a, b = box[i], box[(i + 1) % 4]
        if (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) > 0:
            inside = False
    d = min(seg_dist(p, box[i], box[(i + 1) % 4]) for i in range(4))
    return -d if inside else d


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


# ---- One drive through one turn.
def drive(v, j, turn, k, variant, cruise, occupied, rows=None):
    """turn: +1 right (east), -1 left (west). occupied: a sedan waits at the line of the road it turns into and a
    person stands at the inside corner, and the driver brakes for either when its look meets them (ambient.gd
    _ahead: one look along the nose, from max(2.4, half its length - 1) out, max(4, 1.1 speed) long); empty: nothing
    there, and the gaps to where they would stand are still measured. Returns the worst of each measure."""
    lo = j.lo
    # roads as (start point, direction): the approach north up the south arm in the east half; the exit east (right,
    # in the south half) or west (left, in the north half)
    ex = (1.0, 0.0) if turn > 0 else (-1.0, 0.0)
    ex_lane = (0.0, -lo) if turn > 0 else (0.0, lo)          # keep right: right of (1,0) is (0,-1); of (-1,0) is (0,1)
    aim = {"a6": 6.0, "a14": 14.0}.get(variant, k["AIM"])
    half = v["L"] * 0.5
    turn_at = k["TURN_AT"] - (max(0.0, half - k["CAR_HALF"]) if turn < 0 else 0.0)
    # a tangent arc for b_arc: on the back axle's path
    r_min = v["wb"] / math.tan(v["max_steer"])
    R = max(1.2 * r_min, (j.lane_edge + lo) if turn < 0 else (j.lane_edge - lo + 2.0))
    # back axle state
    x, y, h = lo, -60.0, math.pi / 2
    speed = min(cruise, k["CORNER"] + 2.0)
    steer = 0.0
    stage = 0                     # 0 on the approach, 1 on the road it turns into
    t = 0.0
    worst = {"tyre_kerb": 0.0, "body_kerb": 0.0, "tyre_onc": 0.0, "body_onc": 0.0, "wait_gap": 99.0, "ped_gap": 99.0, "time": 0.0, "lost": False,
             "tyre_lane": 0.0, "body_lane": 0.0, "tyre_surf": 0.0, "body_surf": 0.0, "stood": 0.0, "held": ""}
    nose = max(2.4, half - 1.0)
    standing = 0.0
    # the sedan waiting at its line in the lane opposite the one turned into, facing the junction; the person at the inside corner
    wait_c = (ex[0] * (j.line + 2.1), -ex_lane[1])
    wait_box = rect(wait_c[0], wait_c[1], math.atan2(0.0, -ex[0]), 4.2, 1.8)
    sx = 1.0 if turn > 0 else -1.0                           # the inside corner: south-east turning right, north-west turning left
    sy = -1.0 if turn > 0 else 1.0
    if j.r > 0:
        m = j.w + j.r - j.r / math.sqrt(2)
        back = 0.8 / math.sqrt(2)
        ped = (sx * (m + back), sy * (m + back))
    else:
        ped = (sx * (j.w + 0.8), sy * (j.w + 0.8))
    while t < 40.0:
        hx, hy = math.cos(h), math.sin(h)
        cxm, cym = x + hx * v["wb"] / 2, y + hy * v["wb"] / 2       # the body's middle
        # where it is on its road
        if stage == 0:
            done_to = -cym                     # metres to the junction's middle
            dist = done_to
            look = max(aim, speed * 0.7)
            if dist - look < 0:                # the aim is past the middle: into the next road, in its lane
                past = look - dist
                tx, ty = ex[0] * past + ex_lane[0], ex[1] * past + ex_lane[1]
            else:
                tx, ty = lo, cym + look
            if dist < turn_at:
                stage = 1
        if stage == 1:
            done = cxm * ex[0]
            look = max(aim, speed * 0.7)
            at = max(done + look, 7.0)
            tx, ty = ex[0] * at + ex_lane[0], ex_lane[1]
            dist = 1e9
        # the bearing to the aim, as ambient.gd's atan2(local.x, local.z) (positive: to the left)
        bear = wrap(math.atan2(ty - cym, tx - cxm) - h)
        if variant == "b_arc":
            px, py = path_aim(x, y, turn, lo, R, max(4.0, 1.2 * v["wb"]), j)
            lx = -(px - x) * math.sin(h) + (py - y) * math.cos(h)        # to the left
            lz = (px - x) * math.cos(h) + (py - y) * math.sin(h)         # ahead of the back axle
            want_steer = math.atan(v["wb"] * 2.0 * lx / max(1.0, lx * lx + lz * lz)) if lz > 0 else math.copysign(v["max_steer"], lx)
            want_steer = max(-v["max_steer"], min(v["max_steer"], want_steer))
            bear = math.atan2(lx, max(lz, 0.01))
        else:
            want_steer = max(-1.0, min(1.0, bear * k["GAIN"])) * v["max_steer"]
        steer += max(-STEER_RATE * DT, min(STEER_RATE * DT, want_steer - steer))
        # the pace: down to cornering speed by the junction, cornering speed while the bearing is wide
        want = cruise
        if stage == 0:
            bx = j.line
            want = min(cruise, math.sqrt(k["CORNER"] ** 2 + 2 * k["SLOWING"] * max(0.0, dist - k["SLOW_FROM"] - (bx - k["BOX"]))))
        if abs(bear) >= 0.3:
            want = min(want, k["CORNER"])
        if occupied:
            # the look along the nose (ambient.gd _ahead): the sedan at its line, the person at the corner
            fx, fy = math.cos(h), math.sin(h)
            cx0, cy0 = x + fx * v["wb"] / 2, y + fy * v["wb"] / 2
            a0 = (cx0 + fx * nose, cy0 + fy * nose)
            reach = max(4.0, speed * 1.1)
            a1 = (cx0 + fx * (nose + reach), cy0 + fy * (nose + reach))
            hit = ""
            if seg_dist(ped, a0, a1) < 0.15:
                hit = "the person"
            elif seg_box_hit(a0, a1, wait_box):
                hit = "the waiting sedan"
            if hit and standing < HOLD_SECS:
                want = 0.0
                if speed < 0.05:
                    standing += DT
                    worst["stood"] += DT
                    if standing >= HOLD_SECS:
                        worst["held"] = hit        # ambient.gd would back up and go round (not modelled): the bench lets it on
            elif not hit:
                standing = 0.0
        speed = min(want, speed + ACCEL * DT) if want > speed else max(want, speed - 4.0 * DT)
        # move the back axle
        h += speed * math.tan(steer) / v["wb"] * DT
        x += math.cos(h) * speed * DT
        y += math.sin(h) * speed * DT
        t += DT
        # measure
        hx, hy = math.cos(h), math.sin(h)
        cxm, cym = x + hx * v["wb"] / 2, y + hy * v["wb"] / 2
        body = rect(cxm, cym, h, v["L"], v["W"])
        tyres = rect(cxm, cym, h, v["wb"], v["track"])
        tk = [j.past_kerb(*p) for p in tyres]
        to = [oncoming(p, turn, j) for p in tyres]
        near = reaches_corner(body, j.lane_edge)
        fp = footprint(body, 0.1) if near else body
        bk = [j.past_kerb(*p) for p in body]           # (each corner, for the CSV)
        bo = [oncoming(p, turn, j) for p in body]
        bk_all = max(j.past_kerb(*p) for p in fp) if near else max(bk)
        bo_all = max(oncoming(p, turn, j) for p in fp) if near else max(bo)
        if near:
            worst["tyre_lane"] = max(worst["tyre_lane"], max(j.pen(px, py, j.lane_edge) for px, py in tyres))
            worst["tyre_surf"] = max(worst["tyre_surf"], max(j.pen(px, py, j.surface) for px, py in tyres))
            worst["body_lane"] = max(worst["body_lane"], max(j.pen(px, py, j.lane_edge) for px, py in fp))
            worst["body_surf"] = max(worst["body_surf"], max(j.pen(px, py, j.surface) for px, py in fp))
        wg = poly_gap(body, wait_box)
        pg = point_box_gap(ped, body) - 0.15
        worst["tyre_kerb"] = max(worst["tyre_kerb"], max(tk))
        worst["body_kerb"] = max(worst["body_kerb"], bk_all)
        worst["tyre_onc"] = max(worst["tyre_onc"], max(to))
        worst["body_onc"] = max(worst["body_onc"], bo_all)
        worst["wait_gap"] = min(worst["wait_gap"], wg)
        worst["ped_gap"] = min(worst["ped_gap"], pg)
        if rows is not None:
            rows.append([v["name"], variant, "occupied" if occupied else "empty", "right" if turn > 0 else "left", round(t, 3), round(speed, 2), round(math.degrees(steer), 1)]
                        + [round(c, 3) for p in tyres for c in p] + [round(c, 3) for p in body for c in p]
                        + [round(q, 3) for q in tk + bk + to + bo] + [round(wg, 3), round(pg, 3)])
        if stage == 1 and cxm * ex[0] > 40.0:
            worst["time"] = t
            break
        if abs(cxm) > 80 or abs(cym) > 80:
            worst["lost"] = True
            break
    else:
        worst["lost"] = True
    return worst


def oncoming(p, turn, j):
    """How far a point is past the centre line into the oncoming lane, on the arm it leaves or the arm it enters."""
    x, y = p
    if j.pen(x, y) > 0:
        return 0.0
    worst = 0.0
    e = j.lane_edge                    # the arms' centre lines run to the crossing road's lane edge
    if y < -e:                       # the south arm: northbound keeps east, oncoming is west of the line
        worst = max(worst, -x)
    if turn > 0 and x > e:           # the east arm, eastbound in the south half
        worst = max(worst, y)
    if turn < 0 and x < -e:          # the west arm, westbound in the north half
        worst = max(worst, -y)
    return worst


def path_aim(x, y, turn, lo, R, ld, j):
    """b_arc: the point ld ahead along the lane-arc-lane path of the back axle, from its nearest point."""
    # the path: up x = lo to the arc's start, the arc, then along the exit lane
    if turn > 0:
        c = (lo + R, -lo - R)
        a0, a1 = math.pi, math.pi / 2          # from (lo, -lo-R) round to (lo+R, -lo), clockwise
    else:
        c = (lo - R, lo - R)
        a0, a1 = 0.0, math.pi / 2              # from (lo, lo-R) round to (lo-R, lo), anticlockwise
    pts = [(lo, -80.0)]
    for i in range(33):
        a = a0 + (a1 - a0) * i / 32.0
        pts.append((c[0] + R * math.cos(a), c[1] + R * math.sin(a)))
    pts.append((c[0] + (80.0 if turn > 0 else -80.0), pts[-1][1]))
    # nearest place on the path, then ld along it
    best, bi, bt = 1e9, 0, 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        t = max(0.0, min(1.0, ((x - a[0]) * dx + (y - a[1]) * dy) / max(dx * dx + dy * dy, 1e-9)))
        d = math.hypot(x - a[0] - t * dx, y - a[1] - t * dy)
        if d < best:
            best, bi, bt = d, i, t
    left = ld
    i, t = bi, bt
    while i < len(pts) - 1:
        a, b = pts[i], pts[i + 1]
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        rest = seg * (1 - t)
        if rest >= left:
            f = t + left / max(seg, 1e-9)
            return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        left -= rest
        i, t = i + 1, 0.0
    return pts[-1]


def judge(w, corners=True, occupied=True):
    """The gaps count only where the sedan and the person are there (occupied); empty, they are where they would stand."""
    why = []
    if w["lost"]:
        why.append("never through")
    if w["tyre_kerb"] > TYRE_KERB + EPS:
        why.append("tyre on the pavement")
    if corners and w["body_kerb"] > BODY_KERB + EPS:
        why.append("body over the pavement")
    if w["tyre_onc"] > TYRE_ONCOMING + EPS:
        why.append("tyre in the oncoming lane")
    if corners and w["body_onc"] > BODY_ONCOMING + EPS:
        why.append("body in the oncoming lane")
    if occupied and corners and w["wait_gap"] < WAIT_CLEAR - EPS:
        why.append("near the waiting sedan")
    if occupied and corners and w["ped_gap"] < PED_CLEAR - EPS:
        why.append("near the person")
    return why


def sherry_case(j):
    """The made fault every run carries (Sherry, New Crucible row 328): a body whose side runs from (6, 9) to (9, 6) m
    from Main's corner. Both ends are off the pavement; the middle of the side, (7.5, 7.5), is 0.5 m onto it. Measured
    by the whole outline it must be over the limit."""
    box = [(6.0, 9.0), (9.0, 6.0), (5.0, 2.0), (2.0, 5.0)]
    ends = max(j.past_kerb(*p) for p in box)
    whole = max(j.past_kerb(*p) for p in footprint(box))
    return ends, whole


def main():
    global FAULT_CORNERS_ONLY
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="")
    ap.add_argument("--break", dest="brk", default="")
    ap.add_argument("--only", default="", help="variants, comma-separated")
    args = ap.parse_args()
    k = ambient_consts()
    roads = map_roads()
    lanes_each = max(1, int(roads["col_-4_2"].get("lanes", 2)) // 2)
    corners = args.brk != "corners"
    FAULT_CORNERS_ONLY = args.brk == "footprint"
    # one change at a time: radius alone and lane width alone before the two together (Codex row 333)
    variants = {"default": (3.5, 0.0), "a6": (3.5, 0.0), "a14": (3.5, 0.0), "b_arc": (3.5, 0.0),
                "c_r7.5": (3.5, 7.5), "c_r10.5": (3.5, 10.5), "c_lane3.75": (3.75, 0.0), "c_lane4.0": (4.0, 0.0),
                "c_local": (3.75, 7.5), "c_arterial": (4.0, 10.5)}
    if args.only:
        variants = {n: variants[n] for n in args.only.split(",")}
    rows = [] if args.csv else None
    print("TURN_ENVELOPE at Main and the highway (-6450, 7950): %s %s lanes, %s %s lanes; driving law from ambient.gd (aim %.0f m, turn %.0f m short, gain %.1f, corner %.1f m/s)"
          % ("col_-4_2", roads["col_-4_2"].get("lanes"), "row_5_1", roads["row_5_1"].get("lanes"), k["AIM"], k["TURN_AT"], k["GAIN"], k["CORNER"]))
    print("TURN_ENVELOPE " + LIMITS_NOTE + ("; MADE FAULT: body corners not checked" if not corners else "")
          + ("; MADE FAULT: corners only, not the whole outline" if FAULT_CORNERS_ONLY else ""))
    j0 = Junction(3.5, lanes_each, 0.0, k)
    print("TURN_ENVELOPE boundaries from the middle: lane edge %.2f m, country surface %.2f m, kerb %.2f m (the pavement; only it is judged)" % (j0.lane_edge, j0.surface, j0.w))
    ends, whole = sherry_case(j0)
    sherry_ok = whole > BODY_KERB + EPS and abs(whole - 0.5) < 0.01
    print("TURN_ENVELOPE Sherry's case, a side from (6, 9) to (9, 6): corners %.2f m onto the pavement, whole outline %.2f m: %s"
          % (ends, whole, "OVER, as it must be" if sherry_ok else "NOT SEEN: the bench misses a side across the corner"))
    print("TURN_ENVELOPE columns, m: past the lane edge, the country surface and the kerb (tyre/body), into oncoming (tyre/body), "
          "gap to the waiting sedan, gap to the person, seconds stood for them, seconds from 60 m out to 40 m along")
    failed_default = []
    counts = {}
    for name, (lane_w, r) in variants.items():
        j = Junction(lane_w, lanes_each, r, k)
        print("TURN_ENVELOPE variant %-11s lanes %.2f m (lane edge %.2f, surface %.2f), kerb %.2f m, corner radius %.1f m, line %.1f m out"
              % (name, lane_w, j.lane_edge, j.surface, j.w, r, j.line))
        print("  %-9s %-5s %-8s | lane t/b  | surf t/b  | kerb t/b  | onc t/b   | waiting | person | stood | secs | verdict" % ("vehicle", "turn", "approach"))
        for occupied in (False, True):
            over = alone = 0
            for vn in VEHICLES:
                v = vehicle(vn)
                cruise = float(roads["col_-4_2"].get("speed", 20)) * v["pace"]
                for turn in (1, -1):
                    w = drive(v, j, turn, k, name, cruise, occupied, rows)
                    why = judge(w, corners, occupied)
                    if w["held"]:
                        why.append("held by " + w["held"])
                    over += 1 if why else 0
                    alone += 1 if why and not judge(w, False, occupied) and not w["held"] else 0
                    tn = "right" if turn > 0 else "left"
                    ap_ = "occupied" if occupied else "empty"
                    if name == "default" and why:
                        failed_default.append("%s %s %s: %s" % (vn, tn, ap_, ", ".join(why)))
                    print("  %-9s %-5s %-8s | %4.2f %4.2f | %4.2f %4.2f | %4.2f %4.2f | %4.2f %4.2f | %7.2f | %6.2f | %5.1f | %4.1f | %s" % (
                        vn, tn, ap_, w["tyre_lane"], w["body_lane"], w["tyre_surf"], w["body_surf"], w["tyre_kerb"], w["body_kerb"],
                        w["tyre_onc"], w["body_onc"], w["wait_gap"], w["ped_gap"], w["stood"], w["time"], "ok" if not why else "OVER: " + ", ".join(why)))
            counts[(name, occupied)] = (over, alone)
            print("  %s %s: %d of %d runs over the limits, %d of them by the body alone" % (name, "occupied" if occupied else "empty", over, 2 * len(VEHICLES), alone))
    if rows is not None:
        with open(args.csv, "w", newline="") as f:
            wr = csv.writer(f)
            head = ["vehicle", "variant", "approach", "turn", "t", "speed", "steer_deg"]
            for what in ("tyre", "body"):
                for c in ("fl", "fr", "br", "bl"):
                    head += ["%s_%s_x" % (what, c), "%s_%s_y" % (what, c)]
            for what in ("tyre_kerb", "body_kerb", "tyre_onc", "body_onc"):
                head += ["%s_%s" % (what, c) for c in ("fl", "fr", "br", "bl")]
            wr.writerow(head + ["wait_gap", "ped_gap"])
            wr.writerows(rows)
        print("TURN_ENVELOPE wrote %d ticks to %s" % (len(rows), os.path.basename(args.csv)))
    print("TURN_ENVELOPE variants with every vehicle in both turns inside the limits, empty and occupied: %s"
          % (", ".join(n for n in variants if counts[(n, False)][0] == 0 and counts[(n, True)][0] == 0) or "none"))
    print("TURN_ENVELOPE runs over (empty/occupied, of %d each): " % (2 * len(VEHICLES))
          + ", ".join("%s %d/%d" % (n, counts[(n, False)][0], counts[(n, True)][0]) for n in variants))
    if not sherry_ok:
        print("TURN_ENVELOPE: FAIL: Sherry's case is not seen: a body side across the corner reads %.2f m (it is 0.50 m onto the pavement)" % whole)
        return 1
    elif "default" in variants:
        if failed_default:
            print("TURN_ENVELOPE: FAIL: the default driving at the junction as built: " + "; ".join(failed_default))
            return 1
        else:
            print("TURN_ENVELOPE: PASS: every vehicle, both turns, empty and occupied, inside the limits with the default driving")
    return 0


if __name__ == "__main__":
    sys.exit(main())
