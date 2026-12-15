"""The tall signs of Oxgate's highway strip (docs/towns/oxgate.md, detail drawing 6, item 3: "outparcels facing the
highway behind a planted strip and their tall signs"; walaby, 2026-12-15, agreeing the strip lacked "a pylon sign and a
name for each business": "you pretty much nailed it").

Run with:  python art/build.py oxgate_pylons
Writes one model a pad to mods/base/models/oxgate_pylon_<pad>.glb (1w, 1e, ... 9e, as tools/make_oxgate_crossroads.py
names the pads) and their records to art/data/.

A pylon stands on the planted strip by the highway, square across it, so a driver reads it coming either way: two steel
posts 8 m tall on a concrete plinth, a lit cabinet at the top with the center's name, and under it a white panel with
its anchor's name; a center whose landlord still has bays to let says so on a third, "SPACE AVAILABLE" (a landlord
renting the rest of the building, as walaby described it, advertises the empty ones). The car lots' signs carry their
own names. The names are the town's own, no real brand. Lettered on both faces in the game's alphabet (art/lib/strokes.py).
Zero on the ground under the sign's middle; its faces to +Z and -Z. Measured the game's way (art/lib/oc_game.py).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl
import strokes
import make_oxgate_crossroads as M                           # the pads, their centers' titles and anchors

COLOURS = {"steel": "#5d6266", "concrete": "#a8a59c", "lamp_sign": "#fff4dc", "cabinet": "#20303a", "panel": "#f2efe6",
           "letter": "#8c1d18", "letter_dark": "#1d2a44", "letter_let": "#2e6b3a"}
# The anchors' names in Oxgate, one chain each, and the car lots'.
ANCHORS = {"drugstore": "HOLLIS DRUG", "pharmacy": "BELL PHARMACY", "medical supply": "PRAIRIE MEDICAL",
           "shoe outlet": "SHOE BARN", "furniture store": "OXGATE FURNITURE", "tire centre": "TRI-COUNTY TIRE", "motel": "VACANCY"}
SINGLES = {"car dealer": ("OXGATE MOTORS", "NEW AND USED"), "used cars": ("OAK STREET AUTO", "WE FINANCE")}
LETTING = 3                 # every third center still has bays to let
POST_X, POST_H = 2.4, 8.0
CAB_W, CAB_H, CAB_D, CAB_Y = 6.0, 1.6, 0.5, 7.2
PANEL_W, PANEL_H = 5.4, 0.8


def start():
    oc.reset()
    return {role: oc.mat(role, colour, rough=0.4 if role in ("lamp_sign", "panel") else 0.8) for role, colour in COLOURS.items()}


def words(row, side, n):
    """What the pad's sign says: (the cabinet's words, [the panels' words, top first])."""
    key = (row, side)
    if key in M.CENTERS:
        anchor = M.TABLE[key][1]
        panels = [ANCHORS[anchor]]
        if anchor != "motel" and n % LETTING == 0:
            panels.append("SPACE AVAILABLE")
        return M.TABLE[key][0].upper(), panels
    name = M.C.STRIP[row][0 if side == "west" else 1][0]
    top, under = SINGLES[name]
    return top, [under]


def pylon(name, top, panels):
    m = start()
    b = Build(name)
    b.box((0, 0.3, 0), (2 * POST_X + 1.0, 0.6, 0.9), m["concrete"], solid=True)          # the plinth
    for x in (-POST_X, POST_X):
        b.box((x, POST_H / 2, 0), (0.3, POST_H, 0.3), m["steel"], solid=True)
    b.box((0, CAB_Y, 0), (CAB_W, CAB_H, CAB_D), m["cabinet"], solid=True)                   # the cabinet, lit on both faces
    for s in (-1, 1):
        b.box((0, CAB_Y, s * (CAB_D / 2 + 0.01)), (CAB_W - 0.2, CAB_H - 0.2, 0.02), m["lamp_sign"])
        unit = strokes.fit(top, CAB_W - 0.6, 0.075)
        strokes.paint(b, m["letter"], top, (0, CAB_Y, s * (CAB_D / 2 + 0.03)), (s, 0), unit, unit * 0.9)
    y = CAB_Y - CAB_H / 2 - 0.15 - PANEL_H / 2
    for k, text in enumerate(panels):
        b.box((0, y, 0), (PANEL_W, PANEL_H, 0.36), m["panel"], solid=True)          # its faces in front of the posts (0.15 m)
        for s in (-1, 1):
            unit = strokes.fit(text, 2 * POST_X - 0.5, 0.05)                         # the words between the posts
            strokes.paint(b, m["letter_let"] if text == "SPACE AVAILABLE" else m["letter_dark"], text,
                          (0, y, s * 0.2), (s, 0), unit, unit * 0.9)
        y -= PANEL_H + 0.15
    b.done("Oxgate's highway strip: the tall sign of %s, %s on its lit cabinet and %s under it; two posts %.0f m tall on a plinth, "
           "lettered on both faces (+Z and -Z). Zero on the ground under its middle." % (name, top, ", ".join(panels), POST_H),
           shots=(("front", 20, 10), ("back", 200, 10)), middle=bl((0, 5.0, 0)))


for n, (row, side) in enumerate(M.ORDER):
    top, panels = words(row, side, n)
    pylon("oxgate_pylon_" + M.block_name(row, side)[len("oxgate_strip_"):], top, panels)
