"""Stanehollow's signature: the dry-stone wall (DEVLOG, Windows 84, Part 3: "a dry-stone wall (a 5 m
piece, gateposts, a stile: the town's signature, used by every block)"; built in Windows 86).

Run with:  python art/build.py dry_wall
Writes mods/base/models/<name>.glb and art/data/<name>.json for each of:

  dry_wall             5 m of wall: two battered faces of coursed stone, through-stones, a row of
                       cope stones set on edge along the top.
  dry_wall_gateposts   5 m with a field gateway in the middle: two tall stone posts, 3.08 m clear
                       between them (a car or a tractor goes through), a stub of wall either side.
  dry_wall_stile       5 m of wall with a step stile: three through-stones jutting out of each face
                       like a ladder, one side climbing east and the other west, and a flat stone
                       across the top where the copes stop.

Each is exactly LENGTH m along X, centred on the origin, so pieces set every LENGTH m meet end to
end with nothing poking into the next. The front (-Y here, +Z in the game) and the back are alike.
The solids the game gives them are in mods/base/street/<name>.json (as street things) and
mods/base/sets/<name>.tscn (as a set a block scene drops in); tools/check_town_look.py checks that
those, the numbers below and the built models agree.

The stone is the town's own, the colours of mods/base/districts/quarry_town.json's walls. Roles:
"stone" and "stone_light" (the face stones), "stone_dark" (the hearting seen between them, and the
shadowed joints), "cope" (the stones on edge along the top, a little darker and weathered),
"iron" (the gate's hinge pins).
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

LENGTH = 5.0          # one piece, end to end
BASE = 0.70           # through the wall at the ground
TOP = 0.42            # through the wall under the copes
BODY = 1.00           # the height to the top of the coursed stone
COPE = 0.30           # the copes' height on top of that (the whole wall 1.3 m)
COURSES = [0.0, 0.27, 0.52, 0.77, BODY]
POST = (0.42, 1.60)   # a gatepost's side and height above the ground
POST_X = 1.75         # each gatepost's middle from the piece's middle: 3.08 m clear between them
STEP_TOPS = [0.32, 0.64, 0.96]  # the stile's steps, each one's top surface
STEP_OUT = 0.30       # how far a step juts out of the face
STEP_LONG = 0.55      # a step's length along the wall
STEP_X = [-0.32, 0.0, 0.32]     # the front's steps climbing east; the back's are mirrored
STILE_GAP = 0.90      # where the copes stop for the stile's top stone


def start():
    oc.reset()
    return {
        "stone": oc.mat("stone", "#8e8c86", rough=0.95),
        "stone_light": oc.mat("stone_light", "#a3a098", rough=0.95),
        "stone_dark": oc.mat("stone_dark", "#56544f", rough=1.0),
        "cope": oc.mat("cope", "#77756f", rough=0.95),
        "iron": oc.mat("iron", "#2e2c2a", rough=0.6),
    }


def half(z):
    """Half the wall's thickness at height z: the faces lean in (the batter)."""
    return BASE / 2 - (BASE - TOP) / 2 * (min(max(z, 0.0), BODY) / BODY)


def done(name, part, notes):
    record = oc.export(name, [part], notes=notes)
    oc.preview(name, record["size_m"], shots=(("front", 25, 10), ("back", 205, 10)))


def body(p, m, x0, x1, rng, gap=None):
    """The coursed wall from x0 to x1: the hearting as one battered core per course, a lip at each
    course, face stones of two tones on both faces, and copes on edge along the top (none inside gap)."""
    for z0, z1 in zip(COURSES, COURSES[1:]):
        bottom = z0 - (0.15 if z0 == 0.0 else 0.0)        # the first course is sunk a little, for slopes
        p.prism(((x0 + x1) / 2, 0, bottom, x1 - x0, half(bottom) * 2), ((x0 + x1) / 2, 0, z1, x1 - x0, half(z1) * 2), m["stone_dark"])
    for n, (z0, z1) in enumerate(zip(COURSES, COURSES[1:])):
        h = z1 - z0 - 0.03
        zc = (z0 + z1) / 2
        big = n == 0                                      # the footing: bigger, darker stones (the copes' tone)
        for side in (-1, 1):
            x = x0 + rng.uniform(0.0, 0.25)
            while x < x1 - 0.12:
                ln = rng.uniform(0.55, 0.95) if big else rng.uniform(0.22, 0.70)
                a, b = x, min(x + ln, x1)
                if b - a > 0.12:
                    y = side * (half(zc) + 0.012)
                    tone = m["cope"] if big else (m["stone_light"] if rng.random() < 0.35 else m["stone"])
                    tall = h * (rng.uniform(0.9, 1.0) if big else rng.uniform(0.62, 1.0))
                    p.box(((a + b) / 2, y, zc + rng.uniform(-0.5, 0.5) * (h - tall)),   # a short stone sits anywhere in its course
                          (b - a - 0.035, 0.05, tall), tone)
                x = b + rng.uniform(0.03, 0.08)
    # Copes: slabs on edge across the top, each a little different, packed tight.
    n = max(1, round((x1 - x0) / 0.36))
    w = (x1 - x0) / n
    for i in range(n):
        xc = x0 + (i + 0.5) * w
        if gap and gap[0] - w / 2 < xc < gap[1] + w / 2:
            continue
        tall = COPE * rng.uniform(0.85, 1.0)
        thick = w - rng.uniform(0.03, 0.06)
        p.prism((xc, 0, BODY - 0.02, thick, TOP + 0.04), (xc + rng.uniform(-0.03, 0.03), 0, BODY + tall, thick * 0.9, TOP * 0.8),
                m["cope"])


def through_stones(p, m, xs, rng):
    """Long stones laid right through the wall, their ends showing on both faces."""
    for x in xs:
        z = COURSES[2] + 0.02
        p.box((x, 0, z), (0.24, half(z) * 2 + 0.16, 0.12), m["stone_light"])


# --- The wall: 5 m. ---
m = start()
rng = random.Random(1805)
p = oc.Part("dry_wall")
body(p, m, -LENGTH / 2, LENGTH / 2, rng)
through_stones(p, m, (-1.3, 1.1), rng)
done("dry_wall", p, "Dry-stone wall, 5 m piece along X: 0.70 m through at the ground, 0.42 m under the copes, 1.0 m of coursed stone and 0.3 m of copes on edge (1.3 m in all). Both faces alike. Pieces meet end to end.")

# --- The gateway: 5 m with two tall posts and 3.08 m clear between them. ---
m = start()
rng = random.Random(1806)
p = oc.Part("dry_wall_gateposts")
inner = POST_X + POST[0] / 2
body(p, m, -LENGTH / 2, -inner, rng)
body(p, m, inner, LENGTH / 2, rng)
for side in (-1, 1):
    x = side * POST_X
    p.prism((x, 0, -0.3, POST[0] + 0.04, POST[0] + 0.04), (x, 0, POST[1] - 0.06, POST[0], POST[0]), m["stone"])     # the post, one stone, sunk
    p.prism((x, 0, POST[1] - 0.06, POST[0] + 0.03, POST[0] + 0.03), (x, 0, POST[1], POST[0] - 0.06, POST[0] - 0.06), m["stone_light"])   # its rounded head
for z in (0.35, 1.05):
    p.box((-POST_X + POST[0] / 2 + 0.03, 0, z), (0.06, 0.05, 0.05), m["iron"])                                       # the hinge pins on the west post
done("dry_wall_gateposts", p, "Dry-stone wall, 5 m piece with a field gateway: two stone gateposts 0.42 m square and 1.6 m tall at x = +-1.75, 3.08 m clear between them, a stub of wall to each end. Hinge pins on the west post; no gate hung.")

# --- The stile: 5 m of wall with steps through it. ---
m = start()
rng = random.Random(1807)
p = oc.Part("dry_wall_stile")
body(p, m, -LENGTH / 2, LENGTH / 2, rng, gap=(-STILE_GAP / 2, STILE_GAP / 2))
p.box((0, 0, BODY + 0.04), (STILE_GAP + 0.1, TOP + 0.10, 0.08), m["stone_light"])                                  # the flat stone across the top
for side, xs in ((-1, STEP_X), (1, [-x for x in STEP_X])):
    for top, x in zip(STEP_TOPS, xs):
        face = half(top)
        p.box((x, side * (face + STEP_OUT / 2 - 0.10), top - 0.05), (STEP_LONG, STEP_OUT + 0.20, 0.10), m["stone_light"])   # a step, its inner end in the wall
done("dry_wall_stile", p, "Dry-stone wall, 5 m piece with a step stile in the middle: three steps out of each face, tops at 0.32, 0.64 and 0.96 m, jutting 0.3 m, the front's climbing east and the back's west; a flat stone across the top at 1.08 m where the copes stop (0.9 m).")
