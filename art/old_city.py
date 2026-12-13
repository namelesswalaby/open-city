"""The old city in its quarry stone (the PC's item 277; walaby, 2026-12-08: "in many of the civic
buildings and downtown apartments would be made of stone and would be old"). The Plat was built by
the state's masons with Stanehollow stone from 1831 (mods/base/lore/city.md, "The Fronts",
"Statehouse Square", "Clerks' Rows", "Ditch Walk"); this is Stanehollow's stone (art/stone_row.py's
colours) cut and laid to a city's pattern: taller, in long fronts, with columns, arcades and railings.

Run with:  python art/build.py old_city
Writes to mods/base/models/, each part twice, _new and _old (art/lib/oc_wear.py: the Plat is
listed and kept up, so nothing here is derelict; "old" is a hundred and ninety years of soot):

  city_fronts_72_<wear>   the Circle's fronts (1831 to 1846), one side of a square: four fronts of
                          18 m, of 4, 3, 5 and 4 floors, stone and render, shops behind an open
                          arcade 3 m deep (walked through), flats and offices over, a cornice and a
                          parapet. 72 x 14 m.
  city_fronts_36_<wear>   the same, two fronts (4 and 3 floors): the short sides of a square.
  city_hall_<wear>        a stone public building with columns (Statehouse Square, 1839 to 1852):
                          40 x 22 m, three floors, a portico of six columns under a pediment, steps.
  city_library_<wear>     a public building of the Works years (Ditch Walk, 1908 to 1924): stone
                          below, brick above, three floors, round-arched ground windows, a doorway
                          between two columns. 36 x 18 m.
  city_terrace_<wear>     Clerks' Rows (1840 to 1855): four houses of three floors over a basement,
                          stone below and render above, steps over the area to each door, iron
                          railings along the area. 24 x 10 m.

They are shells: the walls, the arcade and the steps are solid, the rooms are not built (the city's
generated blocks are not entered either). Few materials (stone, render or brick, dark, lead, iron)
so that a square of them costs few draw calls: the frame rate is short this week.

Zero on the ground at the middle of the front face; the building to the north (-z), its front to
+z, as Stanehollow's and Oxgate's kits (a block scene turns them to face the street). Measured the
game's way (art/lib/oc_game.py): x east, y up, z south. tools/make_old_city.py places them.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
import oc_wear as ow
from oc_game import Build, bl

WEARS = ("new", "old")
STONE, STONE_LIGHT, RENDER, BRICK = "#8e8c86", "#a7a49c", "#dcc9a0", "#8a4b36"


def mats(wear):
    oc.reset()
    cols = {
        "stone": ow.grime(STONE_LIGHT, wear), "render": ow.paint(RENDER, wear, to="#a8997c"),
        "brick": ow.grime(BRICK, wear), "dark": "#15191c", "lead": ow.grime("#4a4e52", wear), "iron": "#1d1f21",
    }
    return {role: oc.mat(role, c, rough=0.4 if role == "dark" else 0.92) for role, c in cols.items()}


def windows(b, m, x0, x1, z, out, floors, bay=3.6, w=1.25, h=2.0, sill=True):
    """A dark window a bay on each floor (y of each floor's window foot), on a face at z."""
    n = max(1, int(round((x1 - x0) / bay)))
    step = (x1 - x0) / n
    for k in range(n):
        x = x0 + step * (k + 0.5)
        for y in floors:
            b.box((x, y + h / 2, z + out * 0.03), (w, h, 0.06), m["dark"])
            if sill:
                b.box((x, y - 0.06, z + out * 0.09), (w + 0.3, 0.12, 0.18), m["stone"])
                b.box((x, y + h + 0.12, z + out * 0.05), (w + 0.4, 0.24, 0.1), m["stone"])


def column(b, x, z, r, y0, y1, mat, solid=True):
    """A round column (an eight-sided shaft), with a square base and capital."""
    ring = [(x + math.cos(2 * math.pi * (k + 0.5) / 8) * r, z + math.sin(2 * math.pi * (k + 0.5) / 8) * r) for k in range(8)]
    b.slab(ring, y0 + 0.4, y1 - 0.5, mat, solid=solid)
    b.box((x, y0 + 0.2, z), (2.4 * r, 0.4, 2.4 * r), mat)
    b.box((x, y1 - 0.25, z), (2.5 * r, 0.5, 2.5 * r), mat)


# ---------------------------------------------------------------------------------------
# The Circle's fronts: a ground floor of 4.5 m behind an open arcade, upper floors of 3.3 m.
GROUND, FLOOR, DEPTH, ARCADE, BAY = 4.5, 3.3, 14.0, 3.0, 3.6


def fronts(length, plan, wear):
    m = mats(wear)
    c = Build("city_fronts_%d_%s" % (length, wear))
    unit = length / len(plan)
    x0 = -length / 2
    # The shops' wall behind the arcade, and the ground storey's body (solid); the shop windows.
    c.box((0, GROUND / 2, -ARCADE - 0.15), (length, GROUND, 0.3), m["stone"], solid=True)
    c.box((0, GROUND / 2, -(ARCADE + DEPTH) / 2 - 0.15), (length, GROUND, DEPTH - ARCADE - 0.3), m["stone"], solid=True, seen=False)
    c.box((0, GROUND / 2, -DEPTH + 0.15), (length, GROUND, 0.3), m["stone"])
    n = int(round(length / BAY))
    for k in range(n):
        x = x0 + BAY * (k + 0.5)
        if k % 5 == 2:
            c.box((x, 1.2, -ARCADE + 0.02), (1.3, 2.4, 0.06), m["dark"])                                # a shop door
        else:
            c.box((x, 2.0, -ARCADE + 0.02), (2.6, 2.8, 0.06), m["dark"])                                # a shop window
        c.box((x, 3.75, -ARCADE + 0.04), (2.9, 0.5, 0.08), m["render"])                                 # its fascia
    windows(c, m, x0, -x0, -DEPTH, -1, [0.9], sill=False)                                                # the backs' ground windows
    # The arcade: square piers on the front line, the band of stone over them, its ceiling.
    for k in range(n + 1):
        x = x0 + BAY * k
        x = min(max(x, x0 + 0.45), -x0 - 0.45)
        c.box((x, (GROUND - 0.6) / 2, -0.45), (0.9, GROUND - 0.6, 0.9), m["stone"], solid=True)
        c.box((x, GROUND - 0.45, -0.45), (1.2, 0.3, 1.1), m["stone"])                                   # the capital
    for k in range(n):                                                                                  # a shallow arch's spandrels
        x = x0 + BAY * (k + 0.5)
        for s in (-1, 1):
            c.beam((x + s * (BAY / 2 - 0.45), GROUND - 0.6, -0.45), (x + s * 0.7, GROUND - 0.3, -0.45), 0.9, 0.3, m["stone"])
    # The upper floors of each front: render over a stone string course, a cornice and a parapet.
    for u, floors in enumerate(plan):
        ux0, ux1 = x0 + unit * u, x0 + unit * (u + 1)
        top = GROUND + FLOOR * (floors - 1)
        mid = (ux0 + ux1) / 2
        body = m["render"] if u % 2 == 0 else m["stone"]
        c.box((mid, (GROUND + top) / 2, -DEPTH / 2), (unit, top - GROUND, DEPTH), body, solid=True)
        c.box((mid, GROUND + 0.2, 0.05), (unit, 0.4, 0.2), m["stone"])                                  # the string course
        c.box((mid, top + 0.25, -DEPTH / 2), (unit + 0.05, 0.5, DEPTH + 0.8), m["stone"], solid=True)   # the cornice
        c.box((mid, top + 0.95, -0.15), (unit, 0.9, 0.3), body, solid=True)                              # the parapet, front
        c.box((mid, top + 0.95, -DEPTH + 0.15), (unit, 0.9, 0.3), body, solid=True)                      # and back
        c.box((mid, top + 0.52, -DEPTH / 2), (unit - 0.5, 0.04, DEPTH - 0.6), m["lead"], solid=True)    # the flat roof
        c.box((ux0 + 0.3, (GROUND + top) / 2, 0.08), (0.6, top - GROUND, 0.16), m["stone"])              # a pilaster at its edge
        ups = [GROUND + 0.9 + FLOOR * f for f in range(floors - 1)]
        windows(c, m, ux0 + 0.6, ux1, 0.0, 1, ups)
        windows(c, m, ux0 + 0.6, ux1, -DEPTH, -1, ups, sill=False)
        c.box((ux0 + 3.0, top + 2.0, -DEPTH + 2.5), (1.2, 2.2, 0.7), m["stone"], solid=True)             # a chimney stack
    c.done("The Circle's fronts, %d m, %s: %s floors of stone and render over an open arcade 3 m deep (shops behind it), cornice and parapet. "
           "Zero on the ground at the middle of the arcade's front line; the building to -z. Solid shape: 'solid-colonly'." % (length, wear, "/".join(map(str, plan))),
           shots=(("front", 25, 30), ("back", 205, 30)), middle=bl((0, 7.0, -7.0)))


for wear in WEARS:
    fronts(72, (4, 3, 5, 4), wear)
    fronts(36, (4, 3), wear)


# ---------------------------------------------------------------------------------------
# The stone hall with columns: 40 x 22 m, three floors to 14 m, a portico of six columns.
for wear in WEARS:
    m = mats(wear)
    c = Build("city_hall_" + wear)
    W, D, H, P = 40.0, 22.0, 14.0, 5.0          # P: the portico's depth in front of the wall (the wall at z = -P)
    c.box((0, 0.6, -P - D / 2), (W + 1.0, 1.2, D + 1.0), m["stone"], solid=True)          # the plinth
    c.box((0, 1.2 + (H - 1.2) / 2, -P - D / 2), (W, H - 1.2, D), m["stone"], solid=True)    # the body
    c.box((0, H + 0.4, -P - D / 2), (W + 0.8, 0.8, D + 0.8), m["stone"])                    # the cornice
    c.box((0, H + 1.5, -P - D / 2), (W - 2.0, 1.6, D - 2.0), m["stone"], solid=True)         # the attic storey
    c.box((0, H + 2.32, -P - D / 2), (W - 2.4, 0.04, D - 2.4), m["lead"])
    for y in (5.0, 9.2):                                                                      # string courses
        c.box((0, y, -P - D / 2), (W + 0.2, 0.3, D + 0.2), m["stone"])
    for a, b in ((-W / 2, -8.0), (8.0, W / 2)):                                               # the wings either side of the portico
        windows(c, m, a, b, -P, 1, [2.2, 6.0, 10.2], bay=4.0, w=1.4, h=2.4)
    windows(c, m, -W / 2, W / 2, -P - D, -1, [2.2, 6.0, 10.2], bay=4.0, w=1.4, h=2.4, sill=False)
    windows(c, m, -2.0, 2.0, -P, 1, [6.0, 10.2], bay=4.0, w=1.6, h=2.4)                        # over the door
    c.box((0, 2.9, -P + 0.03), (3.0, 4.6, 0.06), m["dark"])                                    # the great door
    # The portico: steps up to its floor, six columns, the entablature and pediment.
    c.box((0, 0.6, -P / 2 - 0.5), (16.0, 1.2, P - 1.0), m["stone"], solid=True)            # the portico's floor
    for k in range(4):                                                                        # four steps of 0.3 m down to the street
        c.box((0, 0.15 * (k + 1), -0.25 - 0.25 * k), (18.0, 0.3 * (k + 1), 0.5), m["stone"], solid=True)
    for k in range(6):
        column(c, -7.5 + 3.0 * k, -1.2, 0.55, 1.2, H - 1.4, m["stone"])
    c.box((0, H - 0.7, -P / 2 - 0.3), (17.0, 1.4, P + 0.6), m["stone"], solid=True)          # the entablature
    c.gable((0, H, -P / 2 - 0.3), (17.4, P + 0.8), 2.8, m["stone"], ridge="z")                # a ridge back from the front: the pediment faces +z
    c.done("A stone public building with columns (Statehouse Square), %s: 40 x 22 m, three floors to 14 m and an attic, a portico of six columns "
           "under a pediment, steps. Zero on the ground at the middle of the steps' front; the building to -z. Solid shape: 'solid-colonly'." % wear,
           shots=(("front", 25, 40), ("back", 205, 40)), middle=bl((0, 8.0, -14.0)))


# ---------------------------------------------------------------------------------------
# The Works years' hall on Ditch Walk: stone below, brick above, 36 x 18 m, three floors.
for wear in WEARS:
    m = mats(wear)
    c = Build("city_library_" + wear)
    W, D = 36.0, 18.0
    c.box((0, 2.75, -D / 2), (W, 5.5, D), m["stone"], solid=True)                             # the stone storey
    c.box((0, 5.5 + 4.25, -D / 2), (W, 8.5, D), m["brick"], solid=True)                      # two of brick
    c.box((0, 5.6, -D / 2), (W + 0.3, 0.3, D + 0.3), m["stone"])
    c.box((0, 14.3, -D / 2), (W + 0.7, 0.6, D + 0.7), m["stone"], solid=True)                  # the cornice
    c.box((0, 14.62, -D / 2), (W - 0.5, 0.04, D - 0.5), m["lead"], solid=True)
    c.box((0, 15.2, -0.2), (W, 1.2, 0.4), m["brick"], solid=True)                              # the parapet
    for s in (-1, 1):                                                                          # stone quoins at the corners
        c.box((s * (W / 2 - 0.3), 10.0, -0.2), (0.7, 8.5, 0.5), m["stone"])
    for k in range(8):                                                                         # round-arched ground windows
        x = -15.75 + 4.5 * k
        if k in (3, 4):
            continue
        c.arch("x", 0.0, x, 2.0, 1.0, 3.6, m["dark"], m["stone"], depth=0.12, ring=0.3)
    windows(c, m, -W / 2, W / 2, 0.0, 1, [6.6, 10.6], bay=4.5, w=1.6, h=2.6)
    windows(c, m, -W / 2, W / 2, -D, -1, [1.2, 6.6, 10.6], bay=4.5, w=1.6, h=2.6, sill=False)
    c.box((0, 2.0, 0.03), (2.6, 4.0, 0.06), m["dark"])                                         # the doorway
    c.box((0, 4.6, 0.25), (6.0, 0.9, 1.4), m["stone"])                                         # its hood
    for s in (-1, 1):
        column(c, s * 2.3, 0.6, 0.35, 0.4, 4.2, m["stone"])
    for k in range(3):                                                                         # the steps
        c.box((0, 0.07 + 0.13 * k, 1.9 - 0.45 * k), (6.0 - 0.3 * k, 0.14 + 0.26 * k if k == 0 else 0.13, 0.9), m["stone"], solid=True)
    c.box((0, 0.2, 0.9), (5.6, 0.4, 1.4), m["stone"], solid=True)
    c.done("A public building of the Works years on Ditch Walk, %s: stone below and brick above, 36 x 18 m, three floors, round-arched ground "
           "windows, a doorway between two columns under a hood. Zero on the ground at the middle of the front; the building to -z. "
           "Solid shape: 'solid-colonly'." % wear, shots=(("front", 25, 32), ("back", 205, 32)), middle=bl((0, 7.5, -9.0)))


# ---------------------------------------------------------------------------------------
# Clerks' Rows: four houses, 6 m each, three floors over a basement; the area before them.
for wear in WEARS:
    m = mats(wear)
    c = Build("city_terrace_" + wear)
    W, D, AREA = 24.0, 10.0, 1.8              # AREA: the basement's light well before the front
    c.box((0, 1.6, -D / 2), (W, 3.2, D), m["stone"], solid=True)                               # the ground storey (raised: the basement under it)
    c.box((0, 3.2 + 3.2, -D / 2), (W, 6.4, D), m["render"], solid=True)                       # two rendered floors
    c.box((0, 3.25, 0.05), (W, 0.3, 0.2), m["stone"])
    c.box((0, 9.85, -D / 2), (W + 0.1, 0.5, D + 0.6), m["stone"])                              # the cornice
    c.gable((0, 10.1, -D / 2), (W, D), 2.6, m["lead"], ridge="x")                              # a slate roof along the row
    c.box((0, 0.35, AREA / 2), (W, 0.02, AREA), m["dark"])                                     # the area's floor seen below the rail
    for h in range(4):
        hx = -W / 2 + 3.0 + 6.0 * h
        door = hx - 1.6
        c.box((door, 1.0 + 1.2, 0.03), (1.1, 2.3, 0.06), m["dark"])                            # the front door, up its steps
        c.box((door, 3.5, 0.05), (1.6, 0.4, 0.1), m["stone"])                                  # its fanlight's head
        c.box((hx + 1.2, 2.0, 0.03), (1.3, 1.9, 0.06), m["dark"])                              # the parlour window
        c.box((hx + 1.2, 0.6, 0.03), (1.3, 0.7, 0.06), m["dark"])                              # the basement's window, in the area
        for y in (4.2, 7.4):
            windows(c, m, hx - 3.0, hx + 3.0, 0.0, 1, [y], bay=3.0, w=1.1, h=2.0)
        windows(c, m, hx - 3.0, hx + 3.0, -D, -1, [0.9, 4.2, 7.4], bay=3.0, w=1.1, h=1.9, sill=False)
        for k in range(3):                                                                     # the steps over the area to the door
            c.box((door, 0.2 + 0.3 * k, AREA + 0.3 - 0.6 * k), (1.6, 0.4 + 0.6 * k if k == 0 else 0.3, 0.6), m["stone"], solid=True)
        c.box((door, 0.5, AREA / 2 - 0.3), (1.6, 1.0, AREA - 0.6), m["stone"], solid=True)
        c.box((hx + 2.5, 11.6, -D / 2), (0.8, 2.4, 1.4), m["brick"])                           # a chimney on the party wall
    # The railings along the area's edge, broken at each flight of steps: one solid rail.
    rail_z = AREA + 0.05
    gaps = [-W / 2 + 3.0 + 6.0 * h - 1.6 for h in range(4)]
    x = -W / 2
    for g in gaps + [W / 2 + 1.0]:
        a, b = x, min(g - 0.85, W / 2)
        if b - a > 0.2:
            c.box(((a + b) / 2, 1.0, rail_z), (b - a, 0.05, 0.05), m["iron"])
            c.box(((a + b) / 2, 0.2, rail_z), (b - a, 0.05, 0.05), m["iron"])
            for k in range(int((b - a) / 0.25) + 1):
                c.box((a + k * 0.25, 0.55, rail_z), (0.025, 1.1, 0.025), m["iron"])
            c.hit(((a + b) / 2, 0.55, rail_z), (b - a, 1.1, 0.1))
        x = g + 0.85
    c.done("Clerks' Rows, %s: four houses of three floors over a basement, stone below and render above, a slate roof, steps over the area "
           "to each door and iron railings along it. 24 x 10 m; the area 1.8 m deep before the front. Zero on the ground at the middle of the "
           "front wall; the building to -z, the area and railings to +z. Solid shape: 'solid-colonly'." % wear,
           shots=(("front", 25, 22), ("back", 205, 22)), middle=bl((0, 6.0, -4.0)))
