"""Stanehollow's own station on the quarry branch, at the foot of the village's north street (the PC's item
207; walaby, playing, 2026-12-07 17:47: "the train stations to other towns like the quarry probably don't
empty directly into an industrial zone, right?"). Its platforms and shelter are the Old Hole Halt's
(art/stanehollow_quarry_station.py: the same stone, the same builders); this script makes only what that
station did not need: the way up from the street.

Run with:  python art/build.py stanehollow_station
Writes this model to mods/base/models/ and its record to art/data/:

  station_ramp   a stone ramp from the land up to a platform's back edge, RAMP_W wide and RAMP_L long,
                 rising PLAT_TOP (1 in 10), low stone kerbs and an iron handrail along both sides, a pale
                 coping at its top. Zero on the land at the ramp's top end, in the middle of its width
                 (the platform's back edge); it runs down along +x, RAMP_W across z.

The capitals below are what tools/make_stanehollow_station.py uses: change both together.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {"stone": "#a7a49c", "stone_dark": "#7f7c74", "flag": "#8f8b82", "coping": "#d4cfc2", "iron": "#2f3133"}

PLAT_TOP = 1.0                  # art/stanehollow_quarry_station.py's PLAT_TOP
RAMP_W, RAMP_L = 3.0, 10.0
RAIL_H = 0.95


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.9) for role, colour in COLOURS.items()}


m = start()
r = Build("station_ramp")
hw = RAMP_W / 2
r.slab([(0.0, -hw), (RAMP_L, -hw), (RAMP_L, hw), (0.0, hw)], 0.0, PLAT_TOP, m["stone_dark"], solid=True,
       top_y=[PLAT_TOP, 0.02, 0.02, PLAT_TOP])                                                      # the ramp's body
r.slab([(0.0, -hw + 0.25), (RAMP_L, -hw + 0.25), (RAMP_L, hw - 0.25), (0.0, hw - 0.25)], PLAT_TOP - 0.1, PLAT_TOP + 0.02, m["flag"],
       top_y=[PLAT_TOP + 0.02, 0.04, 0.04, PLAT_TOP + 0.02], bottom_y=[PLAT_TOP - 0.1, -0.08, -0.08, PLAT_TOP - 0.1])                                         # its flags
r.box((0.2, PLAT_TOP + 0.03, 0), (0.4, 0.06, RAMP_W), m["coping"])                                  # the coping at its top
for s in (-1, 1):
    z = s * (hw - 0.12)
    r.slab([(0.0, z - 0.12), (RAMP_L, z - 0.12), (RAMP_L, z + 0.12), (0.0, z + 0.12)], 0.0, PLAT_TOP + 0.2, m["stone"], solid=True,
           top_y=[PLAT_TOP + 0.2, 0.2, 0.2, PLAT_TOP + 0.2])                                          # a low kerb each side
    r.beam((0.15, PLAT_TOP + RAIL_H, z), (RAMP_L - 0.15, RAIL_H, z), 0.05, 0.05, m["iron"])           # the handrail
    for k in range(5):
        x = 0.15 + k * (RAMP_L - 0.3) / 4
        y = PLAT_TOP * (1 - x / RAMP_L)
        r.box((x, y + RAIL_H / 2 + 0.1, z), (0.05, RAIL_H - 0.2, 0.05), m["iron"])
r.done("Stanehollow station's ramp: stone, 3 m wide and 10 m long, from the land up 1 m to a platform's back edge, low kerbs and an "
       "iron handrail each side. Zero on the land at its top end, the middle of its width; it runs down along +x. Solid shape: "
       "'solid-colonly'.", shots=(("front", 60, 20), ("back", 240, 20)), middle=bl((RAMP_L / 2, 0.5, 0)))
