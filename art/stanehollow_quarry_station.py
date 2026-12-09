"""Stanehollow Quarry, the metro's quarry branch's station on the Old Hole's station bench (Ada's
designs: DEVLOG Iteration 228, Part 5 "Stanehollow", and Windows 84, Part 2 "the station bench" and
Part 3's table: "the platform on the station bench, a stone shelter, the Drift's headwall"; the PC's
item 66). The quarry's own stone: the colours are art/quarry_pit.py's.

Run with:  python art/build.py stanehollow_quarry_station
Writes these models to mods/base/models/ and their records to art/data/:

  quarry_platform   one platform: stone flags on a stone wall, PLAT_W wide and PLAT_TOP over the rail's
                    floor, PLAT_FLAT long and level, with a ramp PLAT_RAMP long down to the floor at
                    each end; a pale coping along its track edge. Zero on the rail's floor at the track
                    edge's middle; the platform runs along z and lies to +x of zero.
  quarry_shelter    a stone shelter for the platform: a back wall and two ends of rough block, a slate
                    roof falling to the back, a timber bench along the back wall. Zero on the platform's
                    top at the middle of its open front; it lies to +x, SHELTER_L long along z.
  drift_portal      the Drift's headwall, opened: the bricked-up wall of art/quarry_pit.py's
                    drift_headwall taken down and built again over the line's cut, a round arch
                    PORTAL_OPEN wide, wing walls splayed out into the pit's face, a coping. Zero on the
                    rail's floor in the middle of the arch, its face at z = 0 looking along +z (into the
                    pit); the cut is behind it, to -z.

The capitals below are what tools/make_stanehollow_quarry_station.py uses: change both together.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "stone": "#a7a49c", "stone_dark": "#7f7c74", "flag": "#8f8b82", "coping": "#d4cfc2", "slate": "#3b4046",
    "timber": "#5a4532", "iron": "#2f3133", "dark": "#0d0d0e",
}

PLAT_W, PLAT_TOP, PLAT_FLAT, PLAT_RAMP = 3.88, 1.0, 60.0, 4.0     # item 235: 3.88 wide, so with its edge 3.32 m from the line (6 cm from a car) its back stays at 7.2
SHELTER_L, SHELTER_D, SHELTER_H = 9.0, 2.3, 2.9
PORTAL_W, PORTAL_H, PORTAL_T = 18.0, 8.6, 1.6
PORTAL_OPEN, PORTAL_SPRING = 9.2, 2.4


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.9) for role, colour in COLOURS.items()}


# ---------------------------------------------------------------------------------------
# A platform.
m = start()
p = Build("quarry_platform")
half = PLAT_FLAT / 2
p.box((PLAT_W / 2, PLAT_TOP / 2, 0), (PLAT_W, PLAT_TOP, PLAT_FLAT), m["stone_dark"], solid=True)
p.box((PLAT_W / 2 + 0.2, PLAT_TOP + 0.02, 0), (PLAT_W - 0.4, 0.04, PLAT_FLAT), m["flag"])               # the flags
p.box((0.2, PLAT_TOP + 0.03, 0), (0.4, 0.06, PLAT_FLAT), m["coping"])                                  # the edge's coping
for k in range(int(PLAT_FLAT / 1.5)):                                                                 # the flags' joints
    p.box((PLAT_W / 2 + 0.2, PLAT_TOP + 0.045, -half + 0.75 + k * 1.5), (PLAT_W - 0.4, 0.01, 0.04), m["stone_dark"])
for s in (-1, 1):                                                                                     # a ramp down at each end
    z0, z1 = s * half, s * (half + PLAT_RAMP)
    p.slab([(0.0, z0), (PLAT_W, z0), (PLAT_W, z1), (0.0, z1)], 0.0, PLAT_TOP, m["stone_dark"], solid=True,
           top_y=[PLAT_TOP, PLAT_TOP, 0.02, 0.02])
p.done("Stanehollow Quarry's platform: stone flags on a stone wall 3.88 m wide and 1 m over the rail's floor, 60 m level and a 4 m ramp "
       "at each end, a pale coping on its track edge. Zero on the rail's floor at the track edge's middle; it lies to +x, along z. "
       "Solid shape: 'solid-colonly'.", shots=(("front", 60, 20), ("back", 240, 20)), middle=bl((PLAT_W / 2, 0.5, 0)))


# ---------------------------------------------------------------------------------------
# The shelter.
m = start()
h = Build("quarry_shelter")
L2 = SHELTER_L / 2
h.wall("z", SHELTER_D - 0.2, -L2, L2, SHELTER_H - 0.3, m["stone"], thick=0.4)                         # the back wall
for s in (-1, 1):
    h.wall("x", s * (L2 - 0.2), 0.6, SHELTER_D, SHELTER_H - 0.3, m["stone"], thick=0.4)                # the ends, open at the front corner
h.slab([(-0.5, -L2 - 0.3), (SHELTER_D + 0.3, -L2 - 0.3), (SHELTER_D + 0.3, L2 + 0.3), (-0.5, L2 + 0.3)],
       SHELTER_H - 0.3, SHELTER_H - 0.15, m["slate"], solid=True,
       top_y=[SHELTER_H, SHELTER_H - 0.45, SHELTER_H - 0.45, SHELTER_H],
       bottom_y=[SHELTER_H - 0.15, SHELTER_H - 0.6, SHELTER_H - 0.6, SHELTER_H - 0.15])                              # the slate roof, falling to the back
h.box((SHELTER_D - 0.2, SHELTER_H - 0.3, 0), (0.5, 0.12, SHELTER_L + 0.2), m["stone_dark"])          # the wall's top course
h.box((SHELTER_D - 0.65, 0.45, 0), (0.45, 0.06, SHELTER_L - 1.4), m["timber"], solid=True)           # the bench
for z in (-L2 + 1.2, 0.0, L2 - 1.2):
    h.box((SHELTER_D - 0.65, 0.21, z), (0.35, 0.42, 0.12), m["iron"])
h.done("Stanehollow Quarry's shelter: rough stone walls at the back and ends, a slate roof falling to the back, a timber bench. Zero "
       "on the platform's top at the middle of its open front; it lies to +x, 9 m long along z. Solid shape: 'solid-colonly'.",
       shots=(("front", 70, 10), ("back", 250, 15)), middle=bl((SHELTER_D / 2, 1.4, 0)))


# ---------------------------------------------------------------------------------------
# The Drift's headwall, opened over the cut.
m = start()
d = Build("drift_portal")
r = PORTAL_OPEN / 2
crown = PORTAL_SPRING + r
zc = -PORTAL_T / 2
for s in (-1, 1):                                                                                     # the piers beside the opening
    w = PORTAL_W / 2 - r
    d.box((s * (r + w / 2), PORTAL_H / 2, zc), (w, PORTAL_H, PORTAL_T), m["stone"], solid=True)
d.box((0, (crown + PORTAL_H) / 2 + 0.25, zc), (PORTAL_OPEN, PORTAL_H - crown - 0.5, PORTAL_T), m["stone"], solid=True)   # over the crown
steps = 18
for k in range(steps):                                                                                # the spandrels over the arch, in slices
    x0, x1 = -r + k * PORTAL_OPEN / steps, -r + (k + 1) * PORTAL_OPEN / steps
    xm = max(abs(x0), abs(x1))
    y0 = PORTAL_SPRING + math.sqrt(max(0.0, r * r - xm * xm))
    top = crown + 0.25
    if top - y0 > 0.05:
        d.box(((x0 + x1) / 2, (y0 + top) / 2, zc), (x1 - x0, top - y0, PORTAL_T), m["stone"], solid=True)
d.box((0, PORTAL_H + 0.2, zc + 0.15), (PORTAL_W + 0.6, 0.4, PORTAL_T + 0.6), m["stone_dark"], solid=True)   # the coping
n = 13
for k in range(n):                                                                                    # the arch's ring of voussoirs
    a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
    pa = (math.cos(a0) * (r + 0.3), PORTAL_SPRING + math.sin(a0) * (r + 0.3), 0.04)
    pb = (math.cos(a1) * (r + 0.3), PORTAL_SPRING + math.sin(a1) * (r + 0.3), 0.04)
    d.beam(pa, pb, 0.08, 0.6, m["stone_dark"])
for s in (-1, 1):                                                                                     # wing walls, splayed out into the face
    x0 = s * PORTAL_W / 2
    d.beam((x0, PORTAL_H / 2 - 0.6, zc), (x0 + s * 3.2, PORTAL_H / 2 - 0.6, zc + 3.0), 1.2, PORTAL_H - 1.2, m["stone"], solid=True)
d.done("The Drift's headwall at Stanehollow's pit, opened for the metro: stone, 18 m wide, 8.6 m high, a round arch 9.2 m wide over "
       "the line's cut, wing walls, a coping. Zero on the rail's floor in the middle of the arch, the face at z = 0 looking along +z; "
       "the cut behind. Solid shape: 'solid-colonly'.", shots=(("front", 20, 10), ("back", 200, 10)), middle=bl((0, 4.3, 0)))
