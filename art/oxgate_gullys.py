"""Oxgate's highway strip: what makes one drive-in cafe Gully's Burgers & Fries (NOW.md item 555; walaby, 2026-12-15:
"we just had to place a restaurant in oxford for a music video"). Not a building: the dress of one, stood at the same
place and turn as a `kit_drive_in_cafe` (tools/make_oxgate_crossroads.py, DRESS), over that model's two blank panels.

Run with:  python art/build.py oxgate_gullys
Writes mods/base/models/oxgate_gullys.glb and art/data/oxgate_gullys.json.

Matched to the film's outside shot and its counter (the name, the gull and the prices are walaby's):
  * the fascia: red over the cafe's blank 9.20 x 0.85 m sign face (middle 3.98 m up, front +Z), gold trim top and
    bottom, GULLY'S in heavy cream letters, BURGERS & FRIES smaller in gold at its right, a small gull at its left;
  * the gull on the roof above it, 4.7 m tall, white with an orange bill, a bunch of fries held crosswise in it;
  * three menu panels over the blank 6.40 x 0.86 m board behind the counter (middle 2.48 m up, facing the door):
    01 DOUBLE $4.99 on red, 02 FRIES $1.99 on teal, 03 THE BAG $39.99 on red. The prices are artwork: nothing is sold.
Lettered in the game's alphabet (art/lib/strokes.py). Only the roof gull is solid.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl
import strokes

COLOURS = {"sign_red": "#b3261e", "sign_teal": "#1f6f6b", "lamp_sign": "#fff4dc", "sign_gold": "#f2c230",
           "gull": "#f4f4f1", "gull_wing": "#dfe2e6", "gull_bill": "#f08a1c", "gull_eye": "#15161a", "fries": "#f3d24a"}
S = 10.0                    # the cafe's front, metres from its middle (art/kit_drive_in_cafe.py)
SIGN_Y, SIGN_W, SIGN_H = 3.98, 9.20, 0.85
SIGN_Z = S + 0.06           # the blank panel's face
MENU_AT, MENU_W, MENU_H = (-0.10, 2.48, -2.13), 6.40, 0.86        # the blank board's face, behind the counter
CROWN_Y = 4.55              # the roof's flat top
MENU = (("01 DOUBLE", "$4.99", "sign_red"), ("02 FRIES", "$1.99", "sign_teal"), ("03 THE BAG", "$39.99", "sign_red"))


def gull(b, m, at, k, solid=False):
    """A gull standing at `at` (x, y, z), looking +Z, `k` times 3.75 m tall, fries in its bill."""
    x, y, z = at
    p = b.seen

    def g(dx, dy, dz):
        return (x + dx * k, y + dy * k, z + dz * k)

    def turned(dx, dz, profile, material, squash, sides=8):
        cx, cy, _ = bl(g(dx, 0, dz))
        p.lathe((cx, cy), [(y + h * k, r * k) for h, r in profile], sides, material, turn=0.0, squash=squash)

    turned(0, 0, [(0.45, 0.0), (0.55, 0.55), (1.0, 1.0), (1.7, 1.15), (2.3, 0.95), (2.75, 0.55)], m["gull"], (1.0, 0.92))          # the body
    turned(0, 0.22, [(2.6, 0.45), (2.9, 0.70), (3.3, 0.72), (3.6, 0.48), (3.75, 0.0)], m["gull"], (1.0, 1.0))                     # the head
    for sx in (-1, 1):
        turned(sx * 1.08, -0.1, [(0.95, 0.12), (1.4, 0.55), (2.0, 0.6), (2.45, 0.2)], m["gull_wing"], (0.28, 0.9), sides=6)       # a wing
        p.disc(bl(g(sx * 0.68, 3.24, 0.5)), 0.16 * k, 0.06 * k, m["gull_eye"], axis="x", sides=8)                                 # an eye
        p.beam(bl(g(sx * 0.36, 0.5, 0.05)), bl(g(sx * 0.36, 0.06, 0.05)), 0.14 * k, 0.14 * k, m["gull_bill"])                     # a leg
        p.box(bl(g(sx * 0.36, 0.04, 0.28)), (0.5 * k, 0.75 * k, 0.08 * k), m["gull_bill"])                                        # its foot
        for n in range(3):                                                                                                      # fries
            p.beam(bl(g(sx * 0.08, 2.95, 1.18 + 0.12 * n)), bl(g(sx * (0.85 + 0.12 * n), 2.5 - 0.12 * n, 1.12 + 0.12 * n)), 0.13 * k, 0.13 * k, m["fries"])
    p.beam(bl(g(0, 3.08, 0.8)), bl(g(0, 3.02, 1.68)), 0.62 * k, 0.26 * k, m["gull_bill"], end_width=0.26 * k, end_height=0.12 * k)  # the bill, top
    p.beam(bl(g(0, 2.88, 0.8)), bl(g(0, 2.9, 1.5)), 0.5 * k, 0.14 * k, m["gull_bill"], end_width=0.22 * k, end_height=0.08 * k)     # and bottom
    if solid:
        b.hit(g(0, 1.9, 0.1), (2.2 * k, 3.6 * k, 2.0 * k))


oc.reset()
m = {role: oc.mat(role, colour, rough=0.4 if role == "lamp_sign" else 0.85) for role, colour in COLOURS.items()}
b = Build("oxgate_gullys")

# The fascia.
b.box((0, SIGN_Y, SIGN_Z + 0.02), (SIGN_W, SIGN_H, 0.04), m["sign_red"])
for dy in (-1, 1):
    b.box((0, SIGN_Y + dy * (SIGN_H / 2 - 0.03), SIGN_Z + 0.05), (SIGN_W, 0.05, 0.03), m["sign_gold"])
strokes.paint(b, m["lamp_sign"], "GULLY'S", (-1.35, SIGN_Y, SIGN_Z + 0.06), (1, 0), 0.098, 0.115)
unit = strokes.fit("BURGERS & FRIES", 3.4, 0.045)
strokes.paint(b, m["sign_gold"], "BURGERS & FRIES", (2.75, SIGN_Y - 0.02, SIGN_Z + 0.06), (1, 0), unit, unit * 0.95)
b.box((-4.1, SIGN_Y - SIGN_H / 2 + 0.05, SIGN_Z + 0.2), (0.6, 0.05, 0.36), m["sign_gold"])           # the small gull's ledge
gull(b, m, (-4.1, SIGN_Y - SIGN_H / 2 + 0.05, SIGN_Z + 0.16), 0.19)

# The gull on the roof, behind the fascia, over the name.
gull(b, m, (-2.3, CROWN_Y - 0.02, S - 1.7), 1.25, solid=True)

# The menu, three panels across the board.
panel_w = (MENU_W - 0.2) / 3
for n, (item, price, colour) in enumerate(MENU):
    px = MENU_AT[0] + (n - 1) * (panel_w + 0.1)
    b.box((px, MENU_AT[1], MENU_AT[2] + 0.02), (panel_w, MENU_H - 0.04, 0.03), m[colour])
    unit = strokes.fit(item, panel_w - 0.4, 0.036)
    strokes.paint(b, m["lamp_sign"], item, (px, MENU_AT[1] + 0.18, MENU_AT[2] + 0.05), (1, 0), unit, unit * 0.9)
    unit = strokes.fit(price, panel_w - 0.4, 0.046)
    strokes.paint(b, m["sign_gold"], price, (px, MENU_AT[1] - 0.19, MENU_AT[2] + 0.05), (1, 0), unit, unit)

b.done("Oxgate's highway strip: the dress that makes one `kit_drive_in_cafe` Gully's Burgers & Fries (walaby's name, from his "
       "film): a red fascia over the cafe's blank 9.20 x 0.85 m sign face with GULLY'S in cream and BURGERS & FRIES in gold, a "
       "small gull at its left; a gull 4.7 m tall on the roof above it with fries in its bill; three menu panels over the blank "
       "board behind the counter (01 DOUBLE $4.99, 02 FRIES $1.99, 03 THE BAG $39.99; artwork, nothing is sold). Stood at the "
       "cafe's own place and turn (front +Z, zero on the ground at the cafe's middle). Only the roof gull is solid.",
       shots=(("front", 12, 8), ("back", 192, 8)), middle=bl((0, 4.5, 6.0)))
