"""Midwest Kit: narrow two-storey Main Street brick shopfront (exact 7.50 x 30.00 m), flat
blank party walls to tile wall-to-wall along Main Street.

Run with:  python3 art/build.py kit_shopfront_narrow
Writes mods/base/models/kit_shopfront_narrow.glb and art/data/kit_shopfront_narrow.json.

A classic 1895 Midwest Main Street narrow commercial row building (exact 7.50 m wide along X
by 30.00 m deep along Z, zero projections past +-3.75 m so copies tile flush brick-to-brick):
  * Two storeys: ground-floor walk-in shop (ceiling 4.00 m) and second-floor apartment
    (parapet and bracketed cornice to 8.85 m).
  * Main Street front (+Z): recessed shop entry vestibule with open walk-in doorway
    (1.30 x 2.30 m, swung-in `door` leaf inside) flanked by display windows, upper transom
    glass, blank storefront sign frieze, shut street-level stair door (`door`) to the upstairs
    flat, three tall upstairs windows with limestone sills and keystones, and a bracketed
    cornice.
  * Rear alley face (-Z): open walk-in alley delivery door (1.15 x 2.20 m) with concrete
    stoop and two upstairs flat windows. Both side walls blank and flat.
  * Game-painted roles: `trim` and `door` (brick, limestone, glass keep their own colour).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (Main Street front
faces +Z, alley faces -Z). Zero on ground at grade in the centre of the 7.50 x 30.00 m lot.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    # Fixed masonry / glazing / interior roles
    "brick": "#8e4839",
    "brick_dark": "#6d3428",
    "limestone": "#cfc8b8",
    "glass": "#23323b",
    "transom": "#c89640",
    "sign_panel": "#e6dfd0",
    "roof": "#424649",
    "concrete": "#929088",
    "floor": "#826242",
    "plaster": "#ebe6da",
    "counter": "#5c4129",
    "shelf": "#6b5540",
    "dark": "#1d1f21",
    # Game-painted roles for shopfronts
    "trim": "#294238",
    "door": "#6e2c26",
}

WX, WZ = 7.50, 30.00               # EXACT 7.50 m tiling pitch along X!
W, E = -WX / 2, WX / 2             # -3.75 .. +3.75
N, S = -WZ / 2, WZ / 2             # -15.00 .. +15.00
T = 0.28                           # brick wall thickness
FLOOR_Y = 0.08
FLOOR2_Y = 4.10
ROOF_Y = 7.75
PARAPET_Y = 8.75


def build():
    oc.reset()
    shiny = ("glass", "transom")
    m = {role: oc.mat(role, c, rough=0.32 if role in shiny else 0.89) for role, c in COLOURS.items()}
    b = Build("kit_shopfront_narrow")
    b.first = m["brick"]

    # --- Concrete foundation slab (-0.45 .. +0.08 m, strictly +-3.75) & shop hardwood floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 2 * T, 0.024, WZ - 2 * T), m["floor"])

    # --- Blank flat side party walls (strictly flush at x = -3.75 and +3.75, zero projections!) ---
    for xx in (W + T / 2, E - T / 2):
        b.box((xx, (FLOOR_Y + ROOF_Y + 0.45) / 2, 0.0), (T, ROOF_Y + 0.45 - FLOOR_Y, WZ), m["brick_dark"], solid=True)
        # Raised front parapet cheek stepping up to PARAPET_Y at the street end
        b.box((xx, (ROOF_Y + 0.45 + PARAPET_Y) / 2, S - 1.50), (T, PARAPET_Y - (ROOF_Y + 0.45), 3.00), m["brick"], solid=True)
        # Interior plaster wall lining on ground floor
        in_x = xx + (T / 2 + 0.01 if xx < 0 else -(T / 2 + 0.01))
        b.box((in_x, (FLOOR_Y + FLOOR2_Y - 0.15) / 2, 0.0), (0.02, FLOOR2_Y - 0.15 - FLOOR_Y, WZ - 2 * T), m["plaster"])

    # --- Main Street ground-floor storefront (+Z = +15.00, recessed central shop entry) ---
    # Shop doorway centred at x = -0.55 (leaving room for upstairs flat stair door at x = +2.85!)
    SHOP_X = -0.55
    STAIR_X = 2.85
    # Flush edge brick piers strictly inside +-3.75
    b.box((W + 0.20, (FLOOR_Y + FLOOR2_Y) / 2, S - T / 2), (0.40, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)
    b.box((E - 0.20, (FLOOR_Y + FLOOR2_Y) / 2, S - T / 2), (0.40, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)
    # Brick pier separating the shopfront from the upstairs flat stair entrance
    b.box((2.12, (FLOOR_Y + FLOOR2_Y) / 2, S - T / 2), (0.36, FLOOR2_Y - FLOOR_Y, T), m["brick"], solid=True)

    # Recessed shop entry vestibule walls (z = +13.90 .. +15.00, x = -1.25 .. +0.15)
    VES_Z = S - 1.10
    # Left & right angled/recessed display windows flanking the vestibule
    for wx, ww in ((-2.30, 2.05), (1.05, 1.80)):
        # Painted timber bulkhead under display window (`trim`)
        b.box((wx, FLOOR_Y + 0.36, S - 0.14), (ww, 0.72, 0.22), m["trim"], solid=True)
        # Tall display plate glass (y = 0.80 .. 2.85) + amber prism transom (y = 2.95 .. 3.50)
        b.box((wx, 1.825, S - 0.14), (ww, 2.05, 0.05), m["glass"])
        b.hit((wx, 1.825, S - 0.14), (ww, 2.05, 0.12))
        b.box((wx, 3.22, S - 0.14), (ww, 0.54, 0.05), m["transom"])
        b.hit((wx, 3.22, S - 0.14), (ww, 0.54, 0.12))
        b.box((wx, 2.90, S - 0.08), (ww + 0.08, 0.10, 0.12), m["trim"])
    # Vestibule side glazing cheeks returning from z = +15.00 back to VES_Z = +13.90
    for vx in (-1.28, 0.16):
        b.box((vx, FLOOR_Y + 0.36, (VES_Z + S) / 2), (0.12, 0.72, 1.10), m["trim"], solid=True)
        b.box((vx, 1.825, (VES_Z + S) / 2), (0.05, 2.05, 1.05), m["glass"])
        b.hit((vx, 1.825, (VES_Z + S) / 2), (0.12, 2.05, 1.05))
    # Recessed back vestibule wall with OPEN walk-in shop doorway (1.30 x 2.30 m) & swung-in `door`
    b.box((SHOP_X, 3.00, VES_Z), (1.50, 1.24, 0.16), m["trim"], solid=True)
    b.box((SHOP_X, 3.22, S - 0.14), (1.44, 0.54, 0.05), m["transom"])
    b.box((SHOP_X + 0.58, FLOOR_Y + 1.15, VES_Z - 0.54), (0.06, 2.26, 0.96), m["door"])   # swung-in open door leaf
    # Upstairs flat street-level stair door (x = +2.85, shut painted `door` + transom)
    b.box((STAIR_X, FLOOR_Y + 1.12, S - 0.16), (1.06, 2.24, 0.10), m["door"], solid=True)
    b.box((STAIR_X, 2.96, S - 0.14), (1.06, 0.62, 0.05), m["glass"])
    b.box((STAIR_X, 2.40, S - 0.08), (1.14, 0.12, 0.14), m["trim"])
    # Storefront cast-iron / timber entablature lintel & blank sign frieze (strictly width = 7.50)
    b.box((0.0, 3.58, S - 0.08), (WX, 0.22, 0.24), m["trim"], solid=True)
    b.box((0.0, 3.92, S - 0.04), (WX - 0.30, 0.48, 0.08), m["sign_panel"])
    b.box((0.0, FLOOR2_Y + 0.06, S - 0.02), (WX, 0.20, 0.22), m["limestone"])

    # --- Second floor Main Street front (+Z, y = 4.10 .. 8.75, 3 tall arched/hooded windows) ---
    uf_xs = (-2.25, 0.0, 2.25)
    b.wall("x", S - T / 2, W, E, PARAPET_Y, m["brick"],
           gaps=[(x, 1.08, 4.95, 6.95) for x in uf_xs], thick=T, bottom=FLOOR2_Y)
    for ux in uf_xs:
        b.box((ux, 5.95, S - T / 2), (1.08, 2.00, 0.05), m["glass"])
        b.hit((ux, 5.95, S - T / 2), (1.08, 2.00, 0.12))
        b.box((ux, 4.89, S + 0.04), (1.28, 0.13, 0.12), m["limestone"])
        b.box((ux, 7.06, S + 0.03), (1.32, 0.22, 0.10), m["limestone"])
        b.box((ux, 7.10, S + 0.05), (0.22, 0.30, 0.12), m["limestone"])
        b.box((ux, 5.95, S - 0.05), (1.08, 0.05, 0.05), m["trim"])
        b.box((ux, 5.95, S - 0.05), (0.05, 2.00, 0.05), m["trim"])
    # Corbelled bracketed pressed-tin front cornice (strictly width = WX = 7.50, projects only along +Z!)
    b.box((0.0, PARAPET_Y - 0.16, S + 0.24), (WX, 0.38, 0.52), m["trim"], solid=True)
    b.box((0.0, PARAPET_Y - 0.56, S + 0.08), (WX, 0.12, 0.18), m["trim"])
    for bx in [-3.40 + 0.85 * k for k in range(9)]:
        b.box((bx, PARAPET_Y - 0.42, S + 0.14), (0.14, 0.28, 0.26), m["trim"])
    # Subtle brick recessed parapet panel between cornice and upper windows
    b.box((0.0, 7.72, S + 0.02), (WX - 0.60, 0.55, 0.04), m["brick_dark"])

    # --- Rear alley facade (-Z = -15.00): open walk-in alley door + two upstairs windows ---
    b.wall("x", N + T / 2, W, E, FLOOR2_Y, m["brick_dark"],
           gaps=[(-1.40, 1.15, FLOOR_Y, FLOOR_Y + 2.20), (1.45, 1.10, 1.25, 2.65)], thick=T, bottom=FLOOR_Y)
    b.box((1.45, 1.95, N + T / 2), (1.10, 1.40, 0.05), m["glass"])
    b.hit((1.45, 1.95, N + T / 2), (1.10, 1.40, 0.12))
    b.box((-1.40, FLOOR_Y + 2.28, N - 0.02), (1.36, 0.15, 0.10), m["limestone"])
    b.box((-1.40 + 0.52, FLOOR_Y + 1.10, N + T + 0.48), (0.06, 2.16, 0.94), m["door"])   # swung-in alley door
    b.box((-1.40, FLOOR_Y / 2, N - 0.45), (1.60, FLOOR_Y, 0.90), m["concrete"], solid=True)
    # Upstairs alley wall & windows
    b.wall("x", N + T / 2, W, E, ROOF_Y + 0.45, m["brick_dark"],
           gaps=[(-1.60, 1.02, 4.95, 6.65), (1.60, 1.02, 4.95, 6.65)], thick=T, bottom=FLOOR2_Y)
    for ux in (-1.60, 1.60):
        b.box((ux, 5.80, N + T / 2), (1.02, 1.70, 0.05), m["glass"])
        b.hit((ux, 5.80, N + T / 2), (1.02, 1.70, 0.12))
        b.box((ux, 4.90, N - 0.03), (1.18, 0.11, 0.10), m["limestone"])
        b.box((ux, 6.72, N - 0.03), (1.20, 0.14, 0.10), m["limestone"])

    # --- Floor slabs, flat roof, and walkable ground-floor shop interior ---
    b.box((0.0, FLOOR2_Y - 0.12, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["plaster"], solid=True)
    b.box((0.0, ROOF_Y, 0.0), (WX - 2 * T, 0.24, WZ - 2 * T), m["roof"], solid=True)
    # Interior retail counter along east wall + two merchandise shelf islands + rear stockroom partition
    b.box((2.10, FLOOR_Y + 0.48, 4.50), (0.85, 0.96, 4.80), m["counter"], solid=True)
    b.box((-1.60, FLOOR_Y + 0.85, 5.50), (0.75, 1.70, 4.20), m["shelf"], solid=True)
    b.box((-1.60, FLOOR_Y + 0.85, -1.50), (0.75, 1.70, 4.20), m["shelf"], solid=True)
    b.wall("x", -7.50, W + T, E - T, FLOOR2_Y - 0.24, m["plaster"],
           gaps=[(-0.50, 1.85, FLOOR_Y, FLOOR_Y + 2.30)], thick=0.18, bottom=FLOOR_Y)

    notes = (
        "Midwest kit narrow two-storey Main Street brick shopfront (exact 7.50 m wide along X "
        "by 30.00 m deep along Z, flat blank party walls so copies tile wall-to-wall; cornice "
        "8.75 m). Recessed Main Street entry vestibule with open walk-in shop doorway (1.30 x 2.30 m), "
        "display windows, transom glass, blank sign frieze, street-level flat stair door, three "
        "upstairs flat windows, open walk-in rear alley delivery door (1.15 x 2.20 m), and walkable "
        "ground-floor shop with counter, shelves and stockroom. Game-painted roles: `trim`, `door`. "
        "Front faces +Z; zero on ground at lot centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_shopfront_narrow", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_shopfront_narrow", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0, 4.0, 0.0)))


if __name__ == "__main__":
    build()
