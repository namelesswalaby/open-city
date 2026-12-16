"""Midwest Main Street Kit (Item 553): Vacant Narrow Shopfront (`kit_shopfront_vacant`, exact
7.50 x 30.00 m, `kit_shopfront_narrow` size & parapet 8.75 m, blank flat side party walls).
Brown kraft-papered display windows, blank "for lease" `sign_panel` in the right front window,
shut front door with brass mail slot and a heap of scattered mail on the dusty floor right behind
it, one upstairs window boarded over with plywood, and unlocked OPEN rear alley door (1.15 x 2.20 m)
so the player can still walk through the empty dusty shop. Game-painted roles: `trim`, `door`, `sign_panel`.

Run with:  python3 art/build.py kit_shopfront_vacant
Writes mods/base/models/kit_shopfront_vacant.glb and art/data/kit_shopfront_vacant.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#87473a",
    "brick_dark": "#68342a",
    "limestone": "#c9c2b2",
    "glass": "#253138",
    "kraft_paper": "#b89668",
    "plywood": "#9e8159",
    "sign_panel": "#ece6d8",
    "roof": "#424649",
    "concrete": "#929088",
    "floor_dust": "#7d7569",
    "plaster": "#dad4c8",
    "mail_white": "#e8e5dc",
    "mail_manila": "#d6be8a",
    "brass": "#b89242",
    "trim": "#3d4a46",
    "door": "#5c342e",
}

WX, WZ = 7.50, 30.00
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.28
FLOOR_Y = 0.08
FLOOR2_Y = 4.10
ROOF_Y = 7.75
PARAPET_Y = 8.75


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role in ("glass", "brass") else 0.92) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_vacant")
    b.first = m["brick"]

    # Foundation & dusty scuffed floor
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor_dust"])

    # Blank flat side party walls strictly at +/-3.75
    for xx in (W + T / 2.0, E - T / 2.0):
        b.box((xx, (FLOOR_Y + ROOF_Y + 0.45) / 2.0, 0.0), (T, ROOF_Y + 0.45 - FLOOR_Y, WZ), m["brick_dark"], solid=True)
        b.box((xx, (ROOF_Y + 0.45 + PARAPET_Y) / 2.0, S - 1.50), (T, PARAPET_Y - (ROOF_Y + 0.45), 3.00), m["brick"], solid=True)
        in_x = xx + (T / 2.0 + 0.01 if xx < 0 else -(T / 2.0 + 0.01))
        b.box((in_x, (FLOOR_Y + FLOOR2_Y - 0.15) / 2.0, 0.0), (0.02, FLOOR2_Y - 0.15 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- 1. Vacant Ground-Floor Storefront (+Z = +15.0): Papered Windows, Blank For-Lease Panel & Shut Front Door ---
    SHOP_X = -0.55
    STAIR_X = 2.85
    VES_Z = S - 1.10
    b.box((W + 0.20, (FLOOR_Y + FLOOR2_Y) / 2.0, S - T / 2.0), (0.40, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)
    b.box((E - 0.20, (FLOOR_Y + FLOOR2_Y) / 2.0, S - T / 2.0), (0.40, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)
    b.box((2.12, (FLOOR_Y + FLOOR2_Y) / 2.0, S - T / 2.0), (0.36, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)

    # Display windows papered from inside with brown kraft butcher paper (slight gap near top showing glass!)
    for wx, ww, has_lease in ((-2.30, 2.05, False), (1.05, 1.80, True)):
        b.box((wx, FLOOR_Y + 0.36, S - 0.14), (ww, 0.72, 0.22), m["trim"], solid=True)
        b.box((wx, 1.825, S - 0.14), (ww, 2.05, 0.05), m["glass"])
        b.hit((wx, 1.825, S - 0.14), (ww, 2.05, 0.14))
        # Brown kraft paper taped across display glass (leaves 30 cm uncovered glass band at top!)
        b.box((wx, 1.66, S - 0.10), (ww - 0.08, 1.72, 0.04), m["kraft_paper"])
        if has_lease:
            # Blank "for lease" `sign_panel` taped clearly on the right front window!
            b.box((wx, 1.88, S - 0.06), (1.18, 0.78, 0.04), m["sign_panel"])
        b.box((wx, 3.22, S - 0.14), (ww, 0.54, 0.05), m["glass"])
        b.box((wx, 2.90, S - 0.08), (ww + 0.08, 0.10, 0.12), m["trim"])
    for vx in (-1.28, 0.16):
        b.box((vx, FLOOR_Y + 0.36, (VES_Z + S) / 2.0), (0.12, 0.72, 1.10), m["trim"], solid=True)
        b.box((vx, 1.825, (VES_Z + S) / 2.0), (0.05, 2.05, 1.05), m["glass"])
        b.hit((vx, 1.825, (VES_Z + S) / 2.0), (0.12, 2.05, 1.05))
        b.box((vx + (-0.04 if vx > 0 else 0.04), 1.66, (VES_Z + S) / 2.0), (0.04, 1.72, 0.96), m["kraft_paper"])

    # SHUT locked front shop door (`door`) with brass mail slot + HEAP OF MAIL on floor right behind it!
    b.box((SHOP_X, 3.00, VES_Z), (1.50, 1.24, 0.16), m["trim"], solid=True)
    b.box((SHOP_X, FLOOR_Y + 1.15, VES_Z), (1.30, 2.30, 0.10), m["door"], solid=True)
    b.box((SHOP_X, FLOOR_Y + 0.98, VES_Z + 0.06), (0.34, 0.08, 0.04), m["brass"])  # brass mail slot!
    # Pile of accumulated mail & flyers lying on the dusty shop floor directly inside the shut front door!
    b.box((SHOP_X, FLOOR_Y + 0.06, VES_Z - 0.55), (0.95, 0.09, 0.65), m["mail_white"])
    b.box((SHOP_X - 0.18, FLOOR_Y + 0.12, VES_Z - 0.48), (0.48, 0.07, 0.36), m["mail_manila"])
    b.box((SHOP_X + 0.25, FLOOR_Y + 0.05, VES_Z - 0.88), (0.36, 0.04, 0.28), m["mail_white"])
    b.box((SHOP_X - 0.32, FLOOR_Y + 0.04, VES_Z - 0.96), (0.32, 0.04, 0.24), m["mail_manila"])

    # Shut upstairs stair door + empty weathered storefront sign frieze (`sign_panel`)
    b.box((STAIR_X, FLOOR_Y + 1.12, S - 0.16), (1.06, 2.24, 0.10), m["door"], solid=True)
    b.box((STAIR_X, 2.96, S - 0.14), (1.06, 0.62, 0.05), m["glass"])
    b.box((0.0, 3.58, S - 0.04), (WX, 0.22, 0.28), m["trim"], solid=True)
    b.box((0.0, 3.92, S + 0.02), (WX - 0.30, 0.48, 0.08), m["sign_panel"])
    b.box((0.0, FLOOR2_Y + 0.06, S + 0.02), (WX, 0.20, 0.26), m["limestone"])

    # --- 2. Upstairs Front (+Z, 4.10..8.75 m): 3 Windows, ONE BOARDED OVER WITH PLYWOOD! ---
    up_xs = (-2.30, 0.0, 2.30)
    b.wall("x", S - T / 2.0, W + T, E - T, PARAPET_Y, m["brick"],
           gaps=[(wx, 1.12, 4.95, 7.15) for wx in up_xs], thick=T, bottom=FLOOR2_Y)
    for idx, wx in enumerate(up_xs):
        b.box((wx, 6.05, S - T / 2.0), (1.12, 2.20, 0.06), m["glass"])
        b.hit((wx, 6.05, S - T / 2.0), (1.12, 2.20, 0.16))
        b.box((wx, 4.88, S + 0.05), (1.30, 0.14, 0.16), m["limestone"])
        b.box((wx, 7.22, S + 0.05), (1.32, 0.16, 0.16), m["limestone"])
        if idx == 0:
            # West upstairs window boarded over with weathered plywood!
            b.box((wx, 6.05, S + 0.04), (1.22, 2.26, 0.06), m["plywood"])
    # Standard bracketed cornice matching `kit_shopfront_narrow` (8.75 m)
    b.box((0.0, 8.58, S + 0.18), (WX, 0.34, 0.44), m["trim"], solid=True)
    for bx in (-3.2, -1.6, 0.0, 1.6, 3.2):
        b.box((bx, 8.26, S + 0.16), (0.18, 0.34, 0.28), m["trim"])

    # --- 3. Empty Walkable Interior & UNLOCKED OPEN Back Alley Door (-Z = -15.0) ---
    b.box((0.0, FLOOR2_Y - 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.26, WZ - 2 * T), m["roof"], solid=True)
    b.wall("x", N + T / 2.0, W + T, E - T, ROOF_Y + 0.45, m["brick_dark"],
           gaps=[(-1.65, 1.15, FLOOR_Y, FLOOR_Y + 2.20),
                 (-1.65, 1.10, 4.95, 6.95), (1.65, 1.10, 4.95, 6.95)],
           thick=T, bottom=FLOOR_Y)
    for wx in (-1.65, 1.65):
        b.box((wx, 5.95, N + T / 2.0), (1.10, 2.00, 0.06), m["glass"])
        b.hit((wx, 5.95, N + T / 2.0), (1.10, 2.00, 0.16))
    # Unlocked swung-in back alley door so player can walk right through the empty dusty shop!
    b.box((-1.15, FLOOR_Y + 1.10, N + T + 0.48), (0.06, 2.18, 0.94), m["door"])
    b.box((-1.65, 0.04, N - 0.45), (1.50, 0.12, 0.90), m["concrete"], solid=True)

    notes = (
        "Midwest Main Street Kit: Vacant Narrow Shopfront (`kit_shopfront_vacant`, exact 7.50 x "
        "30.00 m, parapet 8.75 m matching `kit_shopfront_narrow`, blank flat side party walls strictly "
        "+/-3.75 m, street +Z). Kraft-papered display windows, blank 'for lease' `sign_panel` in "
        "right front window, shut front door with brass mail slot and heap of scattered mail on dusty "
        "interior floor behind it, West upstairs window boarded with plywood; still walkable via "
        "unlocked open back alley door (-1.65, 0.08, -15.00, 1.15 x 2.20 m). Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_shopfront_vacant", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_vacant", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 4.4, 0.0)))


if __name__ == "__main__":
    build()
