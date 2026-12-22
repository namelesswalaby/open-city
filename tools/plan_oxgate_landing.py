#!/usr/bin/env python3
"""The way down to the water by downtown Oxgate, if the town stays up on its bluffs (New Crucible row 376: "Can you drive
down, launch, miss the landing and get back on foot?"). A river road drops off Water Street at each end of the riverside
park, runs down the face of the bluff and meets at a landing under Main's bridge; a stair comes straight back up to Main, and steps
come up out of the water. walaby chose the gorge (2026-12-21), so this is the way down.
Numbers and drawings: nothing in the game reads it.

    python tools/plan_oxgate_landing.py            the numbers and the checks (PLAN_LANDING: PASS or FAIL)
    python tools/plan_oxgate_landing.py --draw     and art/map/oxgate_landing.png (from above, and cut through)
    blender -b --factory-startup -P tools/plan_oxgate_landing.py      art/map/oxgate_landing_view.png (from the water)
    --break=steep | quay | ramp | stair | buried | hidden    made faults, each must FAIL

The ground is tools/plan_oxgate_ground.py's "gorge": item 777's channel laid in the game's own height grid with the land
left standing. If the river's level or course is chosen otherwise, this is worked out again.
x east, z south, metres; heights over the water, which is 0.
"""
import json
import math
import os
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.dont_write_bytecode = True
import plan_oxgate_ground as G              # noqa: E402

BREAK = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--break=")), "")
FOOT = json.load(open(os.path.join(ROOT, "mods", "base", "movement", "on_foot.json"), encoding="utf-8"))
FT = 0.3048

MAIN = 7950.0
KERB = -8057.0                              # Water Street's west kerb
PARK = (7560.0, 8320.0)                     # the signed drawing's riverside park, north to south
GRADE = 0.13 if BREAK == "steep" else 0.095 # the Branches' lake ramp, in the game, falls 9.1 to 9.6 in 100
MOUTH = 16.0                                # near the street it falls 3 in 100 for this far
MOUTH_GRADE = 0.03
EASE = 12.0                                 # and this far to ease into the grade and out of it
HALF = 4.0                                  # two 3.5 m lanes and half a metre each side
LEVEL = 1.6 if BREAK == "quay" else 1.0     # the landing over the water: a swimmer pulls out over an edge of "climb_out" or less
SHELF = (-8134.0, -8108.0, 7900.0, 8000.0)  # the landing: x from, to, z from, to
RAMP_Z = (7982.0, 7982.0 + 2 * 15 * FT)     # two launch lanes, 15 ft each, far enough along that a truck on them does not hide the stair
RAMP_GRADE = 0.14
RAMP_TOE = -1.5
STAIR_Z = 7966.5                            # on Main's south side
RISER, TREAD, FLIGHT, REST = 7 * 0.0254, 11 * 0.0254, 12 * FT, 1.22
STAIR_HALF = 1.5                            # the stair is 3 m wide
SEAT = 0.15                                 # its bed is this far under the treads, and level this far past each side, as the game's 2 m ground needs
SEAT_WIDE = STAIR_HALF + 2.0
STEPS_Z = (7944.0, 7950.0)                  # the steps out of the water, in line with the foot of the stair
STEPS_DOWN = 13                             # risers, from the landing down into the water
if BREAK == "ramp":
    RAMP_GRADE = 0.03

land = G.Ground(0.0)


def contour(h, z):
    """Where the bluff itself stands h over the water at z: a road there is cut in as much as it is built out."""
    a, b = -8128.0, KERB - 3.0
    for _ in range(30):
        m = (a + b) / 2
        a, b = (m, b) if land.at(m, z) < h else (a, m)
    return a


def leg(side):
    """One river road, from the landing up to Water Street: [(x, z, height, metres from the landing)]. side 1 south, -1 north."""
    top = land.at(KERB, MAIN + side * 340)
    z = SHELF[3] if side > 0 else SHELF[2]
    x, h, s, out = contour(LEVEL + 1.0, z), LEVEL, 0.0, []
    need = MOUTH * MOUTH_GRADE + EASE * (GRADE + MOUTH_GRADE) / 2      # what is climbed after the steady part ends
    while h < top - 0.02 and s < 900:
        out.append((x, z, h, s))
        left = top - h
        g = GRADE * min(1.0, (s + 1) / EASE) if left > need else max(MOUTH_GRADE, min(GRADE, MOUTH_GRADE + (left - MOUTH * MOUTH_GRADE) / EASE * 1.6))
        h, s = min(top, h + g), s + 1.0
        want = contour(max(LEVEL + 1.0, h), z) if left > MOUTH * MOUTH_GRADE else x + 1.0
        if left > MOUTH * MOUTH_GRADE:
            dx = max(-0.35, min(0.35, want - x))
            x, z = x + dx, z + side * math.sqrt(1 - dx * dx)
        else:                                                         # the last few metres turn square to the street
            turn = min(1.0, (MOUTH * MOUTH_GRADE - left) / (MOUTH * MOUTH_GRADE) * 2.0) * math.pi / 2
            x, z = x + math.sin(turn), z + side * math.cos(turn)
    while x < KERB:
        out.append((x, z, h, s))
        x, s = x + 1.0, s + 1.0
    return out


LEGS = [leg(1), leg(-1)]


def shaped(x, z):
    """The ground with the landing and the roads in it, as core/earthworks.gd would make it: a level first, then the ramps."""
    h = land.at(x, z)
    t = min(x - SHELF[0], SHELF[1] - x, z - SHELF[2], SHELF[3] - z)
    if t > 0:
        k = min(1.0, t / 1.0)
        h += (LEVEL - h) * k * k * (3 - 2 * k)
    if RAMP_Z[0] <= z <= RAMP_Z[1] and x < SHELF[0] + 1:
        r = LEVEL - (SHELF[0] + 1 - x) * RAMP_GRADE
        if r >= RAMP_TOE:
            h = r
    if -8140 < x < KERB + 1:
        for run in LEGS:
            if (z - MAIN) * (run[-1][1] - MAIN) > 0:
                i = min(range(0, len(run), 6), key=lambda n: (run[n][0] - x) ** 2 + (run[n][1] - z) ** 2)
                p = min(run[max(0, i - 6):i + 7], key=lambda q: (q[0] - x) ** 2 + (q[1] - z) ** 2)
                d = math.hypot(p[0] - x, p[1] - z)
                if d < HALF + 2.0:
                    k = min(1.0, (HALF + 2.0 - d) / 2.0)
                    h += (p[2] - h) * k * k * (3 - 2 * k)
    return seated(x, z, h)


def seated(x, z, h):
    """The stair's bed: cut under its treads, full width, and never over them."""
    if BREAK == "buried":
        return h
    for x0, x1, z0, z1, top in TREADS:
        if x0 - .01 <= x <= x1 + .01 and z0 - SEAT_WIDE + STAIR_HALF <= z <= z1 + SEAT_WIDE - STAIR_HALF and top - SEAT < h < top + 3:
            out = max(z0 - z, z - z1, 0.0)
            h = min(h, top - SEAT) if out <= SEAT_WIDE - STAIR_HALF else h
    if STEPS_Z[0] <= z <= STEPS_Z[1] and SHELF[0] - STEPS_DOWN * TREAD <= x < SHELF[0]:
        h = min(h, LEVEL - math.ceil((SHELF[0] - x) / TREAD) * RISER - SEAT)
    return h


def stair():
    """[(x, height, z)] from the pavement on Main to the landing: down the face of the bluff in flights of 12 ft or less
    with rests long enough to keep to its slope, then along the foot wall, under the bridge. And the riser, and the flights."""
    x, z, h = KERB - 5.0, STAIR_Z, land.at(KERB - 5.0, STAIR_Z)      # a lookout's width in from the kerb
    foot = SHELF[1] + 1.8                                             # just behind the top of the wall
    knee = land.at(foot, z)
    out, flights, r = [(x, h, z)], 0, 0.0
    for drop, room, face in ((h - knee, x - foot, True), (knee - LEVEL, 0.0, False)):
        n = math.ceil(drop / RISER)
        r, count = drop / n, math.ceil(drop / FLIGHT)
        rest = max(REST, (room - n * TREAD) / count) if face else REST
        for k in range(count):
            step = n // count + (k < n % count)
            if face:                                                  # a rest, then a flight
                x -= rest
                out.append((x, h, z))
                x, h = x - step * TREAD, h - step * r
            else:
                z, h = z - step * TREAD, h - step * r
            out.append((x, h, z))
            if not face:
                if k < count - 1:
                    z -= rest
                    out.append((x, h, z))
            elif k == count - 1:                                      # the turn at the top of the wall
                x -= 4.5                                          # clear of the wall's foot
                out.append((x, h, z))
        flights += count
    return out, r, flights


def treads():
    """Every level piece of the stair, treads and rests: [(x from, x to, z from, z to, height)]. The ground, the check and the
    pictures all use these."""
    out, w = [], STAIR_HALF
    pts = stair()[0]
    for a, b in zip(pts, pts[1:]):
        n = math.ceil((a[1] - b[1]) / RISER - 1e-6)
        for k in range(1, max(n, 1) + 1):
            f0, f1 = (k - 1) / max(n, 1), k / max(n, 1)
            h = a[1] + (b[1] - a[1]) * f1
            if a[2] == b[2]:                                          # down the face
                out.append((a[0] + (b[0] - a[0]) * f1, a[0] + (b[0] - a[0]) * f0, a[2] - w, a[2] + w, h))
            else:                                                     # along the wall
                out.append((a[0] - w, a[0] + w, a[2] + (b[2] - a[2]) * f1, a[2] + (b[2] - a[2]) * f0, h))
    foot = next(p for p, q in zip(pts, pts[1:]) if p[2] != q[2])
    out.append((foot[0] - w, foot[0] + w, foot[2] - w, foot[2] + w, foot[1]))        # the corner where it turns
    return out


TREADS = treads()


def seen(x, z, eye=0.3):
    """From a swimmer's eye at (x, z), with a truck and boat blocking the launch: the share of the stair's levels in sight, and
    whether any of the lowest flight is."""
    def clear(t):
        tx, tz, th = (t[0] + t[1]) / 2, (t[2] + t[3]) / 2, t[4] + 0.3
        n = int(math.hypot(tx - x, tz - z))
        for k in range(1, n):
            f = k / n
            px, pz, ph = x + (tx - x) * f, z + (tz - z) * f, eye + (th - eye) * f
            if shaped(px, pz) > ph or -8136 < px < -8122 and RAMP_Z[0] <= pz <= RAMP_Z[1] and ph < LEVEL + 3.5:
                return False
            if BREAK == "hidden" and SHELF[0] <= px < SHELF[0] + 1.5 and ph < LEVEL + 4 and SHELF[2] < pz < SHELF[3]:
                return False
        return True
    low = [t for t in TREADS if t[4] < LEVEL + FLIGHT]
    pick = TREADS[::6]
    return sum(clear(t) for t in pick) / len(pick), any(clear(t) for t in low[::2])


def study():
    bad = []

    def ok(name, good, why):
        print("  %-42s %s  %s" % (name, "pass" if good else "FAIL", why))
        if not good:
            bad.append(name)
    deck = land.at(KERB, MAIN)
    for run, name in zip(LEGS, ("south", "north")):
        fall = [(b[2] - a[2]) / (b[3] - a[3]) for a, b in zip(run, run[1:])]
        near = [f for f, p in zip(fall, run) if run[-1][3] - p[3] <= 50 * FT]
        ok("%s road: no steeper than 1 in 10" % name, max(fall) <= 0.10, "%.0f m long, climbs %.1f m, steepest %.1f in 100" % (run[-1][3], run[-1][2] - run[0][2], 100 * max(fall)))
        ok("%s road: gentle at Water Street" % name, max(near) <= 0.05, "%.1f in 100 at most in the last 50 ft; it meets the street at z %.0f" % (100 * max(near), run[-1][1]))
        ok("%s road: inside the riverside park" % name, PARK[0] <= run[-1][1] - HALF and run[-1][1] + HALF <= PARK[1], "z %.0f to %.0f of %.0f to %.0f" % (min(p[1] for p in run), max(p[1] for p in run), *PARK))
        cut = max(land.at(p[0] + HALF, p[1]) - p[2] for p in run[8:-12])
        out = max(p[2] - land.at(p[0] - HALF, p[1]) for p in run[8:-12])
        ok("%s road: low walls" % name, max(cut, out) <= 4.0, "cut into the bluff up to %.1f m on the town side, built out up to %.1f m on the river side" % (cut, out))
    wall = max(land.at(SHELF[1], z) - LEVEL for z in range(int(SHELF[2]), int(SHELF[3]) + 1, 10))
    deep = SHELF[1] - SHELF[0]
    ok("the landing: room to turn and back", deep >= 50 * FT + 7 and SHELF[3] - SHELF[2] >= 90, "%.0f m by %.0f; behind each launch lane 50 ft to back in and 7 m to drive past; a wall %.1f m high behind it" % (SHELF[3] - SHELF[2], deep, wall))
    low = STEPS_DOWN * RISER - LEVEL
    ok("a swimmer can walk out of the water", low >= FOOT["swim"]["deep"] and RISER <= FOOT["step"]["height"], "the steps go down to %.2f m under it, and the game's player swims only where it is deeper than %.1f; %.0f m wide, clear of the launch" % (low, FOOT["swim"]["deep"], STEPS_Z[1] - STEPS_Z[0]))
    print("  the rest of the landing's edge is %.1f m over the water; the player climbs out over %.1f where there is a sheer face and room (not tried)" % (LEVEL, FOOT["swim"]["climb_out"]))
    ok("the landing: under Main's bridge", deck - G.W.DEPTH - LEVEL >= 5.0, "the bridge's underside is about %.0f m overhead" % (deck - G.W.DEPTH - LEVEL))
    toe = SHELF[0] + 1 - (LEVEL - RAMP_TOE) / RAMP_GRADE
    ok("the launch ramp's slope", 0.12 <= RAMP_GRADE <= 0.15, "%.0f in 100, two lanes, its foot %.1f m under the water" % (100 * RAMP_GRADE, -RAMP_TOE))
    west = next(x for x in range(-8200, -8400, -1) if land.at(x, MAIN) >= 0)
    free = toe - west
    ok("boats still have the channel", free >= 100, "%.0f m of water is left beside the ramp's foot, of %.0f" % (free, -8128 - west))
    pts, r, flights = stair()
    long = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    down = next(n for n, p in enumerate(pts) if p[2] != STAIR_Z)
    off = [p[1] - land.at(p[0], p[2]) for p in pts[:down - 1]]
    if BREAK == "stair":
        pts = pts[:-4]
    ok("the stair reaches the landing", abs(pts[-1][1] - LEVEL) < 0.01 and SHELF[0] < pts[-1][0] < SHELF[1] and SHELF[2] < pts[-1][2] < SHELF[3], "%.0f m down in %d flights, about %d steps, none over 7 inches; it ends at (%.0f, %.0f)" % (pts[0][1] - LEVEL, flights, round((pts[0][1] - LEVEL) / r), pts[-1][0], pts[-1][2]))
    ok("the stair keeps to the bluff", max(abs(v) for v in off) <= 1.5, "from %.1f m under its face to %.1f m over it" % (-min(off), max(off)))
    deepest = max(((shaped(x0 + (x1 - x0) * i / 4, z0 + (z1 - z0) * j / 6) - h, x0, z0) for x0, x1, z0, z1, h in TREADS for i in range(1, 4) for j in range(7)))
    ok("no step is buried, across its full width", deepest[0] <= 0.0, "%d levels, each looked at in 21 places: the ground is at least %.2f m under every one" % (len(TREADS), -deepest[0]) if deepest[0] <= 0 else "%.2f m of ground over the one at (%.0f, %.0f)" % deepest)
    rises = sorted(set(round(t[4], 6) for t in TREADS), reverse=True)
    ok("every rise is a step", max(a - b for a, b in zip(rises, rises[1:])) <= RISER + 1e-6, "%d of them, %.0f mm at most" % (len(rises), 1000 * max(a - b for a, b in zip(rises, rises[1:]))))
    looks = [(x, z) + seen(x, z) for x in (-8145, -8165, -8200) for z in (7930, 7990)]
    worst = min(looks, key=lambda v: (v[3], v[2]))
    ok("the foot of the stair shows from the water", all(v[3] for v in looks), "the launch blocked, a swimmer's eye in six places; of the whole stair, %d in 100 is in sight in the middle case and %d right behind the truck, at (%d, %d)" % (100 * sorted(v[2] for v in looks)[3], 100 * worst[2], worst[0], worst[1]))
    ok("the stair is clear of the launch lanes", max(p[2] for p in pts) + 1.5 <= RAMP_Z[0], "it stands north of z %.0f, the lanes begin at %.0f" % (max(p[2] for p in pts) + 1.5, RAMP_Z[0]))
    print("  off the top of the wall behind the landing it is %.1f m down, %.0f m/s: it hurts (over %.1f) and does not kill (%.0f), so its top has a rail" % (wall, math.sqrt(2 * 9.8 * wall), FOOT["fall"]["safe"], FOOT["fall"]["dead"]))
    print("  back up to Main by the stair: %.0f s at the game's walk, %.0f s at a sprint; by the road from the landing: %.0f s at 25 mph" % (long / FOOT["walk"], long / FOOT["sprint"], LEGS[0][-1][3] / 11.18))
    steep = max((land.at(x + 1, z) - land.at(x, z)) for z in (7600, 7950, 8300) for x in range(-8140, -8058))
    ok("the bluff can be walked where there is no wall", math.degrees(math.atan(steep)) < 45, "%.0f degrees at its steepest; the game's player stands on 50" % math.degrees(math.atan(steep)))
    print("  miss the landing: from mid-channel, the worst place, %.0f m to swim to either shore, %.0f s" % ((-8128 - west) / 2, (-8128 - west) / 2 / FOOT["swim"]["speed"]))
    moved = [0.0, 0.0]
    for x in range(-8160, -8056, 4):
        for z in range(int(PARK[0]), int(PARK[1]), 4):
            d = shaped(x, z) - land.at(x, z)
            moved[d > 0] += abs(d) * 16
    print("  ground moved: %.0f thousand m3 dug, %.0f thousand filled" % (moved[0] / 1000, moved[1] / 1000))
    return bad


def draw():
    from PIL import Image, ImageDraw, ImageFont
    font = lambda n, bold=False: ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", n)
    INK, SOFT, PAGE = (255, 255, 255), (195, 194, 183), (26, 26, 25)
    LOW, HIGH, WET, ROAD, EARTH = (66, 50, 28), (232, 211, 163), (57, 135, 229), (74, 76, 82), (150, 126, 82)
    x0, x1, z0, z1, S = -8290.0, -8000.0, 7540.0, 8340.0, 1.95        # north to the left, so it lies along the page
    W_, TOP, MW, MH = 1600, 170, int((z1 - z0) * S), int((x1 - x0) * S)
    im = Image.new("RGB", (W_, TOP + MH + 830), PAGE)
    d = ImageDraw.Draw(im)
    ox = (W_ - MW) // 2
    P = lambda x, z: (ox + (z - z0) * S, TOP + (x1 - x) * S)
    d.text((20, 14), "The way down into the gorge, by downtown: a proposal", INK, font(40, True))
    d.text((20, 68), "A river road drops off Water Street at each end of the park and the two meet at a landing under Main's bridge.", SOFT, font(22))
    d.text((20, 100), "From above. North is left, the river is at the bottom.", SOFT, font(20))
    land_c = lambda h: tuple(round(a + (b - a) * min(1.0, max(0.0, h / 31.0))) for a, b in zip(LOW, HIGH))
    step = 3
    for px in range(0, MW, step):
        for py in range(0, MH, step):
            x, z = x1 - (py + 1.5) / S, z0 + (px + 1.5) / S
            h = shaped(x, z)
            if h < 0:
                c = (57, 135, 229) if h < -2 else (92, 160, 236)
            else:
                k = max(-.4, min(.4, (h - shaped(x - 3, z)) / 3 * .5))
                c = tuple(int(max(0, min(255, v * (1 + k)))) for v in land_c(h))
            d.rectangle((ox + px, TOP + py, ox + px + step - 1, TOP + py + step - 1), fill=c)

    def road(run, wide, col=ROAD):
        q = [P(p[0], p[1]) for p in run]
        d.line(q, fill=(18, 18, 18), width=round(wide * S) + 4, joint="curve")
        d.line(q, fill=col, width=round(wide * S), joint="curve")
    d.rectangle(P(SHELF[1], SHELF[2]) + P(SHELF[0], SHELF[3]), fill=(128, 128, 124), outline=(18, 18, 18), width=2)
    toe = SHELF[0] + 1 - (LEVEL - RAMP_TOE) / RAMP_GRADE
    d.rectangle(P(SHELF[0], RAMP_Z[0]) + P(toe, RAMP_Z[1]), fill=(176, 178, 176), outline=(18, 18, 18), width=2)
    for run in LEGS:
        road(run, 2 * HALF)
        d.line([P(p[0], p[1]) for p in run], fill=(214, 178, 60), width=2)
    d.rectangle(P(SHELF[0], 7912) + P(SHELF[0] - 2.5, 7940), fill=(140, 100, 62), outline=(18, 18, 18), width=2)
    road([(-8050, z0), (-8050, z1)], 14)
    road([(x0, MAIN), (x1, MAIN)], 14, (96, 98, 104))
    pts, _, _ = stair()
    d.line([P(p[0], p[2]) for p in pts], fill=(18, 18, 18), width=12)
    d.line([P(p[0], p[2]) for p in pts], fill=(240, 240, 236), width=7)

    def tag(p, words, anchor="mm", size=20):
        f = font(size, True)
        b = d.textbbox(p, words, font=f, anchor=anchor)
        d.rectangle((b[0] - 6, b[1] - 4, b[2] + 6, b[3] + 4), fill=PAGE)
        d.text(p, words, INK, f, anchor=anchor)
    tag(P(-8022, 7700), "Water Street")
    tag(P(-8022, 8130), "Downtown (planned) is this side")
    tag(P(-8240, 7950), "Main's bridge")
    tag(P(-8092, 7672), "north road, 1 in 10.5")
    tag(P(-8092, 8232), "south road, 1 in 10.5")
    tag(P(-8172, 7893), "landing, dock and steps", "rm")
    tag(P(-8172, 8010), "boat launch", "lm")
    tag(P(-8078, 7976), "stair to Main", "lm")
    d.rectangle(P(SHELF[0], STEPS_Z[0]) + P(SHELF[0] - 3.6, STEPS_Z[1]), fill=(240, 240, 236), outline=(18, 18, 18), width=1)
    tag(P(-8215, 7640), "the second channel")
    y = TOP + MH + 26

    def panel(y, words, lo, hi, tall):
        d.text((20, y), words, INK, font(28, True))
        K, base = (W_ - 130) / (hi - lo), y + 58 + 32 * tall
        Q = lambda u, h: (100 + (u - lo) * K, base - h * tall)
        for h in (0, 10, 20, 30):
            d.line([Q(lo, h), Q(hi, h)], fill=(58, 58, 55), width=1)
            d.text((90, Q(lo, h)[1]), "%d m" % h, SOFT, font(18), anchor="rm")
        return Q, K
    Q, K = panel(y, "Cut through beside Main, true to scale: the stair and the landing", -8210.0, -8020.0, (W_ - 130) / 190.0)
    d.polygon([Q(-8210, 0), Q(-8110, 0), Q(-8110, -5), Q(-8210, -5)], fill=WET)
    zc = STAIR_Z
    xs = [-8210 + k * .5 for k in range(381)]
    d.polygon([Q(x, max(-5, shaped(x, zc))) for x in xs] + [Q(-8020, -5), Q(-8210, -5)], fill=EARTH)
    d.line([Q(x, land.at(x, zc)) for x in xs if land.at(x, zc) > -5], fill=INK, width=2)
    d.line([Q(*p[:2]) for p in pts], fill=(18, 18, 18), width=9)
    d.line([Q(*p[:2]) for p in pts], fill=(240, 240, 236), width=5)
    top = land.at(KERB, MAIN)
    d.rectangle(Q(-8210, top) + Q(KERB, top - 2), fill=(96, 98, 104))
    tag(Q(-8165, top - 5), "Main's bridge, behind")
    tag(Q(-8043, top + 4), "Water Street")
    tag(Q(-8121, 6), "landing")
    tag((Q(-8094, 0)[0], Q(0, 21)[1]), "stair, on the face of the bluff", "rm")
    y = Q(0, -5)[1] + 12
    d.text((W_ - 20, y), "White line: the bluff as it would stand with nothing built.", SOFT, font(18), anchor="ra")
    im = im.crop((0, 0, W_, int(y) + 40))
    im.quantize(200).save(os.path.join(ROOT, "art", "map", "oxgate_landing.png"), optimize=True)
    print("  drawn: art/map/oxgate_landing.png")


def view():
    """In Blender: the landing from a boat on the channel."""
    import bpy
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    V = lambda x, h, z: (x + 8100.0, -(z - MAIN), h)                  # Blender: z up, y north

    def mat(name, rgb, rough=0.9):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*[c ** 2.2 for c in rgb], 1)
        b.inputs["Roughness"].default_value = rough
        return m
    GRASS, ROCK, ROAD, WALL, WATER, DECK, WOOD, PALE = (mat(*a) for a in (("grass", (.42, .52, .28)), ("rock", (.60, .52, .40)), ("road", (.30, .31, .33)), ("wall", (.66, .62, .55)),
                                                        ("water", (.16, .33, .42), .12), ("deck", (.52, .54, .56)), ("wood", (.50, .37, .24)), ("pale", (.86, .85, .80))))

    def mesh(name, vs, fs, mats, pick=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(vs, [], fs)
        for m in mats:
            me.materials.append(m)
        if pick:
            for f in me.polygons:
                f.material_index = pick(f)
        o = bpy.data.objects.new(name, me)
        sc.collection.objects.link(o)
        return o

    def box(x0, x1, h0, h1, z0, z1, m):
        vs = [V(x, h, z) for x in (x0, x1) for h in (h0, h1) for z in (z0, z1)]
        mesh("box", vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], [m])
    nx, nz, st = 190, 840, 0.5
    X0, Z0 = -8150.0, 7950.0 - 210
    vs = [V(X0 + i, shaped(X0 + i, Z0 + j * st), Z0 + j * st) for j in range(nz + 1) for i in range(nx + 1)]
    fs = [(j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1) for j in range(nz) for i in range(nx)]

    def kind(f):
        c = f.center
        x, z = c[0] - 8100.0, MAIN - c[1]
        if SHELF[0] < x < SHELF[1] - .5 and SHELF[2] < z < SHELF[3] or RAMP_Z[0] <= z <= RAMP_Z[1] and x <= SHELF[0]:
            return 3
        if x > KERB and x < -8043:
            return 2
        for run in LEGS:
            for p in run[::3]:
                if (p[0] - x) ** 2 + (p[1] - z) ** 2 < HALF ** 2 + 2:
                    return 2
        return 0 if f.normal[2] > 0.80 else 1
    mesh("land", vs, fs, [GRASS, ROCK, ROAD, WALL], kind)
    mesh("water", [V(-8273, 0, 5000), V(-8273, 0, 9900), V(-8110, 0, 9900), V(-8110, 0, 5000)], [(0, 1, 2, 3)], [WATER])
    top = land.at(KERB, MAIN)
    for z0, z1 in ((5000, Z0), (Z0 + nz * st, 9900)):                  # the same bluff, on past the park, and the far bank
        prof = [(x, land.at(x, 7700)) for x in range(-8150, -7959, 5)]
        n = len(prof)
        mesh("bluff", [V(x, h, z) for z in (z0, z1) for x, h in prof], [(i, i + n, i + n + 1, i + 1) for i in range(n - 1)], [GRASS])
    prof = [(x, land.at(x, 7700)) for x in range(-8420, -8259, 5)]
    mesh("far", [V(x, h, z) for z in (5000, 9900) for x, h in prof], [(i, i + len(prof), i + len(prof) + 1, i + 1) for i in range(len(prof) - 1)], [GRASS])
    box(-8290, KERB, top - 1.6, top, MAIN - 9, MAIN + 9, DECK)
    for s in (-1, 1):
        box(-8290, KERB, top, top + 1.0, MAIN + s * 9 - .15, MAIN + s * 9 + .15, PALE)
    for x in (-8088, -8152, -8216, -8280):                            # stand-in piers: the bridge itself is not designed
        for s in (-1, 1):
            box(x - 1.6, x + 1.6, -5, top - 1.6, MAIN + s * 5 - 1.4, MAIN + s * 5 + 1.4, DECK)
    for x0, x1, z0, z1, h in TREADS:                                  # the same treads the checks measure
        box(x0, x1, h - 1.2 if z0 > MAIN + 14 else LEVEL, h, z0, z1, PALE)
    for a, b in zip(stair()[0], stair()[0][1:]):                      # its rails
        for side in (-1, 1):
            o = (0, side * STAIR_HALF) if a[2] == b[2] else (side * STAIR_HALF, 0)
            q = [(a[0] + o[0], a[1], a[2] + o[1]), (b[0] + o[0], b[1], b[2] + o[1])]
            mesh("rail", [V(q[0][0], q[0][1] + .85, q[0][2]), V(q[1][0], q[1][1] + .85, q[1][2]), V(q[1][0], q[1][1] + 1.0, q[1][2]), V(q[0][0], q[0][1] + 1.0, q[0][2])], [(0, 1, 2, 3)], [DECK])
    for k in range(1, STEPS_DOWN + 1):                                # out of the water
        box(SHELF[0] - k * TREAD, SHELF[0] - (k - 1) * TREAD, -3, LEVEL - k * RISER, *STEPS_Z, PALE)
    for z in range(int(SHELF[2]), int(SHELF[3]), 5):                  # the rail along the top of the wall
        if not STAIR_Z - 5 < z < STAIR_Z + 2:
            g0, g1 = land.at(SHELF[1] + .5, z), land.at(SHELF[1] + .5, z + 5)
            mesh("rail", [V(SHELF[1] + .5, g0, z), V(SHELF[1] + .5, g1, z + 5), V(SHELF[1] + .5, g1 + 1.1, z + 5), V(SHELF[1] + .5, g0 + 1.1, z)], [(0, 1, 2, 3)], [DECK])
    box(SHELF[0] - 2.5, SHELF[0], .3, .7, 7905, 7938, WOOD)
    for run in LEGS:                                                  # a low wall on the river side
        for p, q in list(zip(run[::4], run[4::4]))[1:-5]:
            L = math.hypot(q[0] - p[0], q[1] - p[1])
            side = -1 if (q[1] - p[1]) > 0 else 1
            ax, az = side * (q[1] - p[1]) / L * HALF, -side * (q[0] - p[0]) / L * HALF
            w = [(p[0] + ax, p[2], p[1] + az), (q[0] + ax, q[2], q[1] + az)]
            mesh("wall", [V(w[0][0], w[0][1] - 1, w[0][2]), V(w[1][0], w[1][1] - 1, w[1][2]), V(w[1][0], w[1][1] + .8, w[1][2]), V(w[0][0], w[0][1] + .8, w[0][2])], [(0, 1, 2, 3)], [WALL])
    for b in G.W.D.layout()["buildings"]:                             # downtown as drawn, plain boxes
        xs, zs = [p[0] for p in b["poly"]], [p[1] for p in b["poly"]]
        if max(xs) < -7850 and 7700 < min(zs) and max(zs) < 8200:
            g = land.at(sum(xs) / len(xs), sum(zs) / len(zs))
            box(min(xs), max(xs), g, g + 3.6 * (b.get("storeys") or 2), min(zs), max(zs), mat("b", ((.62, .42, .34), (.70, .60, .48), (.55, .38, .32))[int(min(xs)) % 3]))
    mesh("town", [V(-8060 + 101, 29.2, 7000), V(-8060 + 101, 29.2, 8900), V(-7000, 29.4, 8900), V(-7000, 29.4, 7000)], [(0, 1, 2, 3)], [GRASS])

    def model(name, x, h, z, yaw):
        path = os.path.join(ROOT, "mods", "base", "models", name + ".glb")
        if os.path.exists(path):
            had = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=path)
            hold = bpy.data.objects.new(name, None)
            sc.collection.objects.link(hold)
            for o in set(bpy.data.objects) - had:
                if o.parent is None and o is not hold:
                    o.parent = hold
            hold.location, hold.rotation_euler = V(x, h, z), (0, 0, math.radians(yaw))
        else:
            print("  no model", name)
    model("pickup", -8128, LEVEL + .34, 7986, 90)
    model("sedan", -8118, LEVEL + .24, 7925, 0)
    r = LEGS[0][90]
    model("sedan", r[0] + 1.75, r[2] + .24, r[1], 10)
    model("motorboat", -8140.5, 0.1, 7922, 0)
    sc.render.engine = next(e for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES") if e in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items])
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.rotation_euler = 3.6, .02, (math.radians(52), 0, math.radians(-128 + 90))
    sc.collection.objects.link(sun)
    sc.world = bpy.data.worlds.new("sky")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.50, .66, .84, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = .75
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens, cam.data.clip_end = 22, 3000
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.location = V(-8192, 14, 8010)
    cam.rotation_euler = (Vector(V(-8096, 11, 7955)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = os.path.join(ROOT, "art", "map", "oxgate_landing_view.png")
    bpy.ops.render.render(write_still=True)
    print("  drawn: art/map/oxgate_landing_view.png")


if __name__ == "__main__":
    try:
        import bpy                                                     # noqa: F401
        view()
        sys.exit(0)
    except ImportError:
        pass
    faults = study()
    if "--draw" in sys.argv:
        draw()
    print("PLAN_LANDING: %s" % ("PASS" if not faults else "FAIL " + ", ".join(faults)))
    sys.exit(1 if faults else 0)
