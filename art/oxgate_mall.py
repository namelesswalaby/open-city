"""Oxgate Regional Enclosed Mall (`oxgate_mall`, 240.00 x 110.00 m, two storeys, zero on ground).

Run with:  python3 art/build.py oxgate_mall
Writes mods/base/models/oxgate_mall.glb and art/data/oxgate_mall.json.

Built to stand unturned on the mall rectangle in tools/plan_oxgate_crossroads.py
(x -6280..-6040, z 8190..8300; model-local X -120..+120, Z -55..+55, +Z south to Maple Street
and the water tower, -Z north to Court Street's car park):
  * West Department Store Anchor (x -120..-70, 50 x 110 m, 2 tall storeys, 13.20 m parapet):
    warm buff architectural precast & terracotta band, recessed West car-park entrance (4.20 x 3.20 m),
    walkable ground-floor department store with 8 m central aisle & 10.00 x 4.60 m mall portal.
  * East Department Store Anchor (x +70..+120, 50 x 110 m, 2 tall storeys, 12.80 m parapet):
    contrasting Midwest russet brick & limestone trim, recessed East car-park entrance (4.20 x 3.20 m),
    walkable ground-floor department store & 10.00 x 4.60 m mall portal.
  * Central Two-Storey Skylit Concourse (x -70..+70, 140 m long x 16 m wide wings, widening to a
    44 x 40 m Food Court atrium at the middle under a 16.40 m raised glass lantern skylight):
    20 walk-in ground-floor inline shops (8 / 10 / 12 m fronts, open 3.20 x 2.80 m storefronts with
    real counters, racks & aisles), 8 food-court stalls, dining clusters & central planter court;
    upper mezzanine gallery & 2nd floor are cleanly closed shells.
  * Entrances on ALL FOUR SIDES: North (Court St) & South (Maple St) glazed entry pavilions
    (4.80 x 3.20 m open portals into 12 m wide entry galleries) + West & East Anchor portals.
  * Four recessed Ring-Road Lorry Service Docks tucked at outer North/South flanks (x = -56, +56;
    z = -55, +55 — away from all 4 entrance middles): each with a 4.60 x 4.20 m drive-in bay
    (clear for Borg 220 at 0.00 m and +/-0.10 m with both +/-1.90 m exits OK) + raised freight deck.
  * Blank `sign_panel` boards over all 4 entrances and both anchors (names come later).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "precast": "#d9d2c5",
    "precast_dark": "#b8b0a2",
    "brick": "#8d4b3a",
    "brick_dark": "#6c372a",
    "limestone": "#dfd8ca",
    "terracotta": "#a3563c",
    "stucco": "#d3cabd",
    "concrete": "#9a9791",
    "terrazzo": "#e3dcd0",
    "terrazzo_accent": "#b99c7c",
    "tile_warm": "#cfc3b1",
    "glass": "#4b6b7d",
    "skylight": "#6d92a8",
    "steel": "#454c54",
    "brass": "#c29b48",
    "bronze": "#4a3f34",
    "roof": "#494d52",
    "sign_panel": "#ebe5d8",
    "plaster": "#ebe6dc",
    "wood_oak": "#8c5c38",
    "wood_dark": "#4e3322",
    "shop_green": "#355847",
    "shop_navy": "#2f445c",
    "shop_burgundy": "#6e3338",
    "shop_ochre": "#a8793d",
    "shop_teal": "#385e64",
    "counter_top": "#d8d1c5",
    "foliage": "#3d6b3c",
    "safety_yellow": "#d9a928",
    "lamp_warm": "#f5e3ba",
    "door": "#3e464e",
}

WX, WZ = 240.00, 110.00
W, E = -WX / 2.0, WX / 2.0        # -120.00 .. +120.00
N, S = -WZ / 2.0, WZ / 2.0        # -55.00 .. +55.00
WA_E = -70.00                     # West Anchor inner face (-120..-70 = 50 m)
EA_W = 70.00                      # East Anchor inner face (+70..+120 = 50 m)

FLOOR_Y = 0.04
SHOP_CEIL_Y = 4.60                # Ground-floor inline shops ceiling (2nd floor shell above)
ANCHOR_F2_Y = 5.40                # Anchor ground floor ceiling (2nd floor shell above)
MALL_H = 10.60                    # Inline 2-storey mall roof height
WA_H = 13.20                      # West Anchor parapet height
EA_H = 12.80                      # East Anchor parapet height
T = 0.44                          # Exterior wall thickness

# 5 varied shop fronts summing to 48.0 m per wing row (8 + 10 + 12 + 10 + 8 = 48 m)
SHOP_WIDTHS = (8.0, 10.0, 12.0, 10.0, 8.0)
SHOP_PALETTES = ("shop_green", "shop_navy", "shop_burgundy", "shop_ochre", "shop_teal")


def _anchor_facade_pilasters(b, m, x0, x1, z_face, sgn, h, mat_key, step=10.0):
    cx = (x0 + x1) / 2.0
    x = x0 + 5.0
    while x <= x1 - 4.9:
        if abs(x - cx) >= 9.5:
            b.box((x, h / 2.0, z_face + sgn * 0.08), (0.90, h - 0.40, 0.22), m[mat_key])
        x += step


def _inline_shop(b, m, x0, x1, z_front, sgn_in, pal_idx):
    """Build one walk-in inline mall shop (width 8-12 m, depth 18 m, ceiling 4.60 m).
    z_front is +/-8.00 (concourse face); sgn_in is +1 for South row (+8..+26) or -1 for North row (-8..-26).
    """
    w = x1 - x0
    cx = (x0 + x1) / 2.0
    depth = 18.0
    z_back = z_front + sgn_in * depth
    z_mid = (z_front + z_back) / 2.0
    accent = m[SHOP_PALETTES[pal_idx % len(SHOP_PALETTES)]]

    # Storefront wall along concourse (z = z_front) with OPEN 3.20 x 2.80 m walk-in portal!
    b.wall("x", z_front + sgn_in * 0.14, x0, x1, SHOP_CEIL_Y, m["plaster"],
           gaps=[(cx, 3.20, FLOOR_Y, FLOOR_Y + 2.80)], thick=0.28, bottom=FLOOR_Y)
    # Distinct storefront accent fascia band + blank shop sign board over doorway
    b.box((cx, FLOOR_Y + 3.55, z_front - sgn_in * 0.06), (w - 0.20, 1.15, 0.14), accent)
    b.box((cx, FLOOR_Y + 3.55, z_front - sgn_in * 0.14), (min(w - 1.40, 6.20), 0.62, 0.06), m["sign_panel"])
    # Storefront display glass flanking the 3.20 m open portal
    side_w = (w - 3.60) / 2.0
    if side_w > 0.60:
        for sx in (-1, 1):
            gx = cx + sx * (1.80 + side_w / 2.0)
            b.box((gx, FLOOR_Y + 1.55, z_front - sgn_in * 0.03), (side_w - 0.16, 2.20, 0.08), m["glass"])
            b.box((gx, FLOOR_Y + 0.35, z_front - sgn_in * 0.05), (side_w, 0.70, 0.12), accent)

    # Interior floor tile strip & solid rear demising wall (sealing back of shop)
    b.box((cx, FLOOR_Y + 0.01, z_mid), (w - 0.30, 0.02, depth - 0.30), m["tile_warm"])
    b.wall("x", z_back - sgn_in * 0.14, x0, x1, SHOP_CEIL_Y, m["plaster"], thick=0.28, bottom=FLOOR_Y)

    # Real interior furnishings (clear >= 2.2 m walk-in aisle from doorway to rear checkout counter!)
    # Rear checkout counter (width 3.4 m, 2.8 m ahead of rear wall)
    z_cnt = z_back - sgn_in * 3.20
    b.box((cx, FLOOR_Y + 0.50, z_cnt), (3.40, 1.00, 0.85), m["wood_oak"], solid=True)
    b.box((cx, FLOOR_Y + 1.03, z_cnt), (3.52, 0.06, 0.96), m["counter_top"])
    # Left & Right perimeter wall shelving units (tucked against side walls, leaving center wide open!)
    for sx in (-1, 1):
        rx = (x0 + 0.55) if sx < 0 else (x1 - 0.55)
        b.box((rx, FLOOR_Y + 1.05, z_mid), (0.65, 2.10, 10.50), m["wood_dark"], solid=True)
    # Central merchandise display table (offset slightly if narrow, clear >= 1.8 m on all sides)
    if w >= 10.0:
        b.box((cx, FLOOR_Y + 0.45, z_front + sgn_in * 7.80), (2.20, 0.90, 1.40), accent, solid=True)
    # Interior warm shop ceiling light strip
    b.box((cx, SHOP_CEIL_Y - 0.22, z_mid), (w * 0.45, 0.08, 6.00), m["lamp_warm"])


def _food_stall(b, m, cx, z_face, sgn_in, pal_idx):
    """Walk-up food court kitchen stall facing the central Food Court atrium."""
    accent = m[SHOP_PALETTES[pal_idx % len(SHOP_PALETTES)]]
    # Counter at z_face (4.2 m wide), back kitchen wall 3.6 m behind
    b.box((cx, FLOOR_Y + 0.52, z_face + sgn_in * 0.45), (4.40, 1.04, 0.90), accent, solid=True)
    b.box((cx, FLOOR_Y + 1.07, z_face + sgn_in * 0.45), (4.55, 0.06, 1.04), m["counter_top"])
    # Upper menu frieze & glowing blank menu board
    b.box((cx, FLOOR_Y + 3.45, z_face + sgn_in * 0.20), (4.80, 1.30, 0.35), accent, solid=True)
    b.box((cx, FLOOR_Y + 3.45, z_face - sgn_in * 0.02), (3.80, 0.72, 0.06), m["sign_panel"])
    b.box((cx, FLOOR_Y + 2.55, z_face + sgn_in * 3.40), (4.80, 4.10, 0.26), m["plaster"], solid=True)


def _dining_cluster(b, m, cx, cz):
    """Compact 4-seat food-court table with chairs (solid table core)."""
    b.box((cx, FLOOR_Y + 0.39, cz), (0.16, 0.78, 0.16), m["steel"], solid=True)
    b.box((cx, FLOOR_Y + 0.78, cz), (1.15, 0.06, 1.15), m["wood_oak"], solid=True)
    for dx, dz in ((-0.78, 0.0), (0.78, 0.0), (0.0, -0.78), (0.0, 0.78)):
        b.box((cx + dx, FLOOR_Y + 0.24, cz + dz), (0.42, 0.48, 0.42), m["terracotta"])


def _service_dock(b, m, cx, z_outer, sgn_out):
    """Recessed Ring-Road Lorry Service Dock (14.0 m wide x 11.0 m deep) at outer North/South flank.
    Contains ONE open 4.60 x 4.20 m drive-in lorry bay (Borg 220 clear at 0.00 & +/-0.10 m,
    both +/-1.90 m side exits OK) + flanking 1.10 m raised freight loading platform.
    sgn_out = +1 on South face (+55), -1 on North face (-55).
    """
    z_back = z_outer - sgn_out * 11.00
    z_mid = (z_outer + z_back) / 2.0
    # Solid side walls framing the 14.0 m recessed loading bay (x = cx-7..cx+7)
    for sx in (-1, 1):
        b.wall("z", cx + sx * 7.00, min(z_outer, z_back), max(z_outer, z_back), MALL_H,
               m["concrete"], thick=0.36, bottom=FLOOR_Y)
    # Solid rear concrete wall sealing the dock from inline shop backs
    b.wall("x", z_back, cx - 7.00, cx + 7.00, MALL_H, m["concrete"], thick=0.38, bottom=FLOOR_Y)
    # Overhead cover slab above the recessed dock (y = 4.60 .. MALL_H - 0.35 -> below dark roof deck!)
    b.box((cx, (SHOP_CEIL_Y + MALL_H - 0.35) / 2.0, z_mid), (14.00, MALL_H - 0.35 - SHOP_CEIL_Y, 11.00), m["stucco"], solid=True)
    b.box((cx, MALL_H - 0.22, z_mid), (13.60, 0.24, 10.60), m["roof"], solid=True)
    # Outer dock portal wall with OPEN 4.60 x 4.20 m drive-in bay on West half (cx - 2.20)
    bay_cx = cx - 2.20
    b.wall("x", z_outer - sgn_out * 0.22, cx - 7.00, cx + 7.00, SHOP_CEIL_Y, m["concrete"],
           gaps=[(bay_cx, 4.60, FLOOR_Y, FLOOR_Y + 4.20)], thick=0.44, bottom=FLOOR_Y)
    # Rolled overhead shutter & steel lintel over drive-in bay (visual bottom at y = 3.94 m -> 3.90 m clear)
    b.box((bay_cx, FLOOR_Y + 4.28, z_outer + sgn_out * 0.04), (4.90, 0.22, 0.16), m["steel"])
    b.box((bay_cx, FLOOR_Y + 4.04, z_outer - sgn_out * 0.56), (4.60, 0.28, 0.28), m["door"])
    # Yellow steel protective bollards OUTSIDE the 4.60 m jambs (at bay_cx +/- 2.58 m -> never narrows bay!)
    for sx in (-1, 1):
        b.box((bay_cx + sx * 2.58, FLOOR_Y + 0.52, z_outer + sgn_out * 0.14), (0.20, 1.04, 0.20), m["safety_yellow"], solid=True)
    # Flanking raised freight dock platform on East half of recess (cx + 1.80 .. cx + 6.60, y = 0.04..1.14 m)
    plat_cx = cx + 4.20
    b.box((plat_cx, FLOOR_Y + 0.55, z_back + sgn_out * 3.00), (4.60, 1.10, 5.60), m["concrete"], solid=True)
    # Closed dock freight shutter on East half outer wall (non-drive-in visual detail)
    b.box((plat_cx, FLOOR_Y + 2.45, z_outer + sgn_out * 0.03), (3.40, 2.60, 0.08), m["door"])
    b.box((plat_cx, FLOOR_Y + 1.02, z_outer + sgn_out * 0.08), (3.80, 0.28, 0.18), m["steel"])
    # Dock ceiling lighting
    b.box((bay_cx, SHOP_CEIL_Y - 0.14, z_mid), (2.20, 0.08, 4.00), m["lamp_warm"])


def _anchor_store(b, m, x0, x1, outer_x, inner_x, sgn_out, wall_mat, trim_mat, accent_mat, top_h):
    """Build a 50 x 110 m two-storey Department Store Anchor at West (-120..-70) or East (+70..+120)."""
    cx = (x0 + x1) / 2.0
    w = x1 - x0

    # Ground-floor solid ceiling slab (y = ANCHOR_F2_Y - 0.20 .. ANCHOR_F2_Y) sealing closed 2nd floor!
    b.box((cx, ANCHOR_F2_Y - 0.12, 0.0), (w - 0.40, 0.24, WZ - 0.40), m["plaster"], solid=True)
    # Closed 2nd-storey department-store upper mass (y = ANCHOR_F2_Y .. top_h - 0.45)
    b.box((cx, (ANCHOR_F2_Y + top_h - 0.45) / 2.0, 0.0), (w, top_h - 0.45 - ANCHOR_F2_Y, WZ), m[wall_mat], solid=True)
    # Perimeter parapet walls & recessed roof deck
    b.box((cx, top_h - 0.22, S - 0.22), (w, 0.45, 0.44), m[wall_mat], solid=True)
    b.box((cx, top_h - 0.22, N + 0.22), (w, 0.45, 0.44), m[wall_mat], solid=True)
    b.box((outer_x - sgn_out * 0.22, top_h - 0.22, 0.0), (0.44, 0.45, WZ - 0.88), m[wall_mat], solid=True)
    b.box((inner_x + sgn_out * 0.22, top_h - 0.22, 0.0), (0.44, 0.45, WZ - 0.88), m[wall_mat], solid=True)
    b.box((cx, top_h - 0.30, 0.0), (w - 0.90, 0.24, WZ - 0.90), m["roof"], solid=True)
    # Rooftop HVAC penthouses
    for hz in (-24.0, 24.0):
        b.box((cx, top_h + 0.85, hz), (14.0, 1.90, 10.0), m["precast_dark"], solid=True)

    # Ground-floor exterior walls (North, South, Outer car-park wall, Inner mall wall)
    b.wall("x", N + T / 2.0, x0, x1, ANCHOR_F2_Y, m[wall_mat], thick=T, bottom=FLOOR_Y)
    b.wall("x", S - T / 2.0, x0, x1, ANCHOR_F2_Y, m[wall_mat], thick=T, bottom=FLOOR_Y)
    # Outer Car-Park Wall with recessed glazed vestibule (10 m wide opening -> inner 4.20 x 3.20 m portal!)
    b.wall("z", outer_x - sgn_out * (T / 2.0), N + T, S - T, ANCHOR_F2_Y, m[wall_mat],
           gaps=[(0.0, 10.00, FLOOR_Y, FLOOR_Y + 4.40)], thick=T, bottom=FLOOR_Y)
    # Recessed vestibule portal at outer_x - sgn_out * 2.80 (OPEN 4.20 x 3.20 m walk-in double door!)
    vx = outer_x - sgn_out * 2.80
    b.wall("z", vx, -5.00, 5.00, ANCHOR_F2_Y, m["bronze"],
           gaps=[(0.0, 4.20, FLOOR_Y, FLOOR_Y + 3.20)], thick=0.22, bottom=FLOOR_Y)
    for sz in (-1, 1):
        # Vestibule side glazing walls & swung-in door leaves
        b.box((outer_x - sgn_out * 1.40, FLOOR_Y + 2.20, sz * 5.00), (2.80, 4.40, 0.22), m[trim_mat], solid=True)
        b.box((vx - sgn_out * 0.55, FLOOR_Y + 1.56, sz * 2.00), (0.96, 3.12, 0.08), m["door"])
        b.box((vx + sgn_out * 0.02, FLOOR_Y + 1.60, sz * 3.55), (0.08, 3.00, 2.60), m["glass"])
    # Inner Mall Wall (x = +/-70) with GRAND 10.00 x 4.60 m open mall concourse portal!
    b.wall("z", inner_x + sgn_out * (T / 2.0), N + T, S - T, ANCHOR_F2_Y, m["plaster"],
           gaps=[(0.0, 10.00, FLOOR_Y, FLOOR_Y + 4.60)], thick=T, bottom=FLOOR_Y)
    # Brass archway portal trim on concourse side
    b.box((inner_x - sgn_out * 0.06, FLOOR_Y + 4.82, 0.0), (0.20, 0.44, 10.60), m["brass"])

    # Exterior architectural pilasters, accent cornice band & BLANK `sign_panel` boards on 3 faces!
    _anchor_facade_pilasters(b, m, x0, x1, S, 1, top_h, trim_mat)
    _anchor_facade_pilasters(b, m, x0, x1, N, -1, top_h, trim_mat)
    for pz in range(-45, 50, 10):
        if abs(pz) >= 9.0:
            b.box((outer_x + sgn_out * 0.08, top_h / 2.0, pz), (0.22, top_h - 0.40, 0.90), m[trim_mat])
    # Accent fascia band near top of anchor
    b.box((cx, top_h - 1.35, S + 0.08), (w, 0.65, 0.14), m[accent_mat])
    b.box((cx, top_h - 1.35, N - 0.08), (w, 0.65, 0.14), m[accent_mat])
    b.box((outer_x + sgn_out * 0.08, top_h - 1.35, 0.0), (0.14, 0.65, WZ), m[accent_mat])
    # Blank anchor `sign_panel` boards (Outer entrance, North & South!)
    b.box((outer_x + sgn_out * 0.14, 7.80, 0.0), (0.16, 1.90, 16.00), m["sign_panel"])
    b.box((cx, 8.80, S + 0.14), (18.00, 1.90, 0.16), m["sign_panel"])
    b.box((cx, 8.80, N - 0.14), (18.00, 1.90, 0.16), m["sign_panel"])
    # Exterior glazed display vitrines flanking the outer car-park entrance
    for sz in (-1, 1):
        b.box((outer_x + sgn_out * 0.04, FLOOR_Y + 2.00, sz * 15.0), (0.10, 3.00, 12.00), m["glass"])

    # Walkable Ground-Floor Department Store Interior (8 m clear central aisle z = -4..+4!)
    b.box((cx, FLOOR_Y + 0.012, 0.0), (w - 1.0, 0.024, 8.00), m["terrazzo"])
    # Flanking department display islands & checkout counters (z = +/-10..+/-28, well clear of central aisle!)
    for sz in (-1, 1):
        # Register island
        b.box((cx, FLOOR_Y + 0.52, sz * 10.50), (8.00, 1.04, 2.20), m["wood_oak"], solid=True)
        b.box((cx, FLOOR_Y + 1.07, sz * 10.50), (8.20, 0.06, 2.40), m["counter_top"])
        # Apparel / home-goods rack rows
        for dx in (-14.0, 0.0, 14.0):
            b.box((cx + dx, FLOOR_Y + 0.68, sz * 18.00), (6.40, 1.36, 1.60), m[accent_mat], solid=True)
            b.box((cx + dx, FLOOR_Y + 0.68, sz * 26.00), (6.40, 1.36, 1.60), m["wood_dark"], solid=True)
    # Interior warm department store ceiling panels
    for dx in (-15.0, 0.0, 15.0):
        for dz in (-16.0, 0.0, 16.0):
            b.box((cx + dx, ANCHOR_F2_Y - 0.24, dz), (6.00, 0.08, 3.20), m["lamp_warm"])


def build():
    oc.reset()
    shiny = ("glass", "skylight", "brass", "terrazzo", "lamp_warm", "steel")
    m = {role: oc.mat(role, c, rough=0.24 if role in shiny else 0.86) for role, c in COLOURS.items()}
    b = Build("oxgate_mall")
    b.first = m["stucco"]

    # --- 1. Continuous Ground Foundation Slab (-0.50 .. +0.04 m, exact 240 x 110 m) ---
    b.box((0.0, (FLOOR_Y - 0.50) / 2.0, 0.0), (WX, FLOOR_Y + 0.50, WZ), m["concrete"], solid=True)
    # Polished terrazzo concourse & Food Court floor surface
    b.box((0.0, FLOOR_Y + 0.01, 0.0), (140.0, 0.02, 16.0), m["terrazzo"])
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (44.0, 0.024, 40.0), m["terrazzo"])
    b.box((0.0, FLOOR_Y + 0.01, 0.0), (12.0, 0.02, 109.0), m["terrazzo"])
    # Warm terrazzo centre runner inlay along the 140 m concourse
    b.box((0.0, FLOOR_Y + 0.018, 0.0), (138.0, 0.01, 3.40), m["terrazzo_accent"])
    b.box((0.0, FLOOR_Y + 0.018, 0.0), (3.40, 0.01, 106.0), m["terrazzo_accent"])

    # --- 2. Two Contrasting 50 x 110 m Department Store Anchors ---
    # West Anchor (-120..-70): warm buff precast & terracotta
    _anchor_store(b, m, W, WA_E, W, WA_E, -1, "precast", "precast_dark", "terracotta", WA_H)
    # East Anchor (+70..+120): Midwest russet brick & limestone trim
    _anchor_store(b, m, EA_W, E, E, EA_W, 1, "brick", "limestone", "brick_dark", EA_H)

    # --- 3. Central Mall Outer Shell Walls (x = -70..+70, z = +/-55) + 4 Ring-Road Service Docks ---
    # Service docks sit at x = -56 and +56 (width 14 m -> [-63..-49] and [+49..+63]) on BOTH North & South faces!
    # Main North (Court St) & South (Maple St) entrance pavilions sit at x = 0 (open 12 m portal bay [-6..+6])!
    for sgn_out, z_face in ((1, S), (-1, N)):
        # Solid outer wall segments spanning between anchors, docks, and central entrance pavilion:
        # [-70..-63], [-49..-6], [+6..+49], [+63..+70]
        for seg_x0, seg_x1 in ((-70.0, -63.0), (-49.0, -6.0), (6.0, 49.0), (63.0, 70.0)):
            b.wall("x", z_face - sgn_out * (T / 2.0), seg_x0, seg_x1, MALL_H, m["stucco"], thick=T, bottom=FLOOR_Y)
            # Decorative brick plinth & upper precast coping band cleanly proud of exterior wall (zero z-fighting)
            b.box(((seg_x0 + seg_x1) / 2.0, 1.35, z_face + sgn_out * 0.06), (seg_x1 - seg_x0, 2.60, 0.10), m["brick"])
            b.box(((seg_x0 + seg_x1) / 2.0, MALL_H - 0.35, z_face + sgn_out * 0.08), (seg_x1 - seg_x0, 0.70, 0.14), m["precast_dark"])
        # Two Recessed Ring-Road Service Docks on this face (x = -56 & x = +56)
        _service_dock(b, m, -56.0, z_face, sgn_out)
        _service_dock(b, m, 56.0, z_face, sgn_out)

        # Monumental North (Court St) / South (Maple St) Entrance Pavilion (x = -12..+12, height 12.60 m)
        # Tall framing piers flanking the 12 m glazed entry gallery
        for sx in (-1, 1):
            b.box((sx * 9.00, 6.30, z_face - sgn_out * 1.40), (6.00, 12.60, 2.80), m["precast"], solid=True)
            b.box((sx * 9.00, 12.20, z_face + sgn_out * 0.08), (6.40, 0.80, 0.30), m["terracotta"])
        # Entrance header transom & BLANK `sign_panel` (14.0 x 1.60 m) above entrance!
        b.box((0.0, 8.80, z_face - sgn_out * 0.40), (24.00, 7.20, 0.80), m["precast"], solid=True)
        b.box((0.0, 8.60, z_face + sgn_out * 0.08), (14.00, 1.60, 0.16), m["sign_panel"])
        b.box((0.0, 12.20, z_face + sgn_out * 0.06), (24.40, 0.75, 0.24), m["terracotta"])
        # Recessed entrance vestibule wall (z = z_face - sgn_out * 2.60) with OPEN 4.80 x 3.20 m walk-in portal!
        vz = z_face - sgn_out * 2.60
        b.wall("x", vz, -6.00, 6.00, 5.20, m["bronze"],
               gaps=[(0.0, 4.80, FLOOR_Y, FLOOR_Y + 3.20)], thick=0.22, bottom=FLOOR_Y)
        for sx in (-1, 1):
            b.box((sx * 2.30, FLOOR_Y + 1.56, vz - sgn_out * 0.56), (0.08, 3.12, 1.00), m["door"])
            b.box((sx * 4.20, FLOOR_Y + 1.60, vz + sgn_out * 0.02), (3.40, 3.00, 0.08), m["glass"])
        # Interior entry gallery side walls (x = +/-6.00, z = +/-20..+/-55)
        for sx in (-1, 1):
            b.wall("z", sx * 6.00, 20.0 if sgn_out > 0 else N + T, S - T if sgn_out > 0 else -20.0,
                   MALL_H, m["plaster"], thick=0.28, bottom=FLOOR_Y)

    # --- 4. 20 Walk-In Ground-Floor Inline Shops (5 per wing side x 4 rows!) ---
    shop_idx = 0
    for wing_x0 in (-70.0, 22.0):
        for sgn_in, z_front in ((1, 8.00), (-1, -8.00)):
            cur_x = wing_x0
            for sw in SHOP_WIDTHS:
                _inline_shop(b, m, cur_x, cur_x + sw, z_front, sgn_in, shop_idx)
                # Demising partition wall between adjacent shops
                if cur_x > wing_x0 + 0.1:
                    b.wall("z", cur_x, min(z_front, z_front + sgn_in * 18.0), max(z_front, z_front + sgn_in * 18.0),
                           SHOP_CEIL_Y, m["plaster"], thick=0.24, bottom=FLOOR_Y)
                cur_x += sw
                shop_idx += 1

    # --- 5. Solid 2nd-Storey Shell Masses Over All Inline Shops & Back-of-House Zones + Cleanly Separated Roof Decks ---
    # Closed 2nd-floor shells stop at MALL_H - 0.38; dark roof deck sits cleanly above (top at MALL_H - 0.12) with zero z-fighting!
    for bx0, bx1 in ((-70.0, -22.0), (22.0, 70.0)):
        bcx = (bx0 + bx1) / 2.0
        bw = bx1 - bx0
        for sgn_z in (-1, 1):
            b.box((bcx, (SHOP_CEIL_Y + MALL_H - 0.38) / 2.0, sgn_z * 26.0), (bw, MALL_H - 0.38 - SHOP_CEIL_Y, 36.0), m["plaster"], solid=True)
            b.box((bcx, MALL_H - 0.24, sgn_z * 26.0), (bw - 0.20, 0.24, 36.0), m["roof"], solid=True)
            # Outer back-of-house strip roof (|z| = 44..54.5, clear of recessed dock x = +/-56 +/-7)
            for rx0, rx1 in ((bx0, -63.0), (-49.0, bx1)) if bx0 < 0 else ((bx0, 49.0), (63.0, bx1)):
                b.box(((rx0 + rx1) / 2.0, (SHOP_CEIL_Y + MALL_H - 0.38) / 2.0, sgn_z * 49.25), (rx1 - rx0, MALL_H - 0.38 - SHOP_CEIL_Y, 10.5), m["stucco"], solid=True)
                b.box(((rx0 + rx1) / 2.0, MALL_H - 0.24, sgn_z * 49.25), (rx1 - rx0 - 0.10, 0.24, 10.3), m["roof"], solid=True)
            # Upper-floor mezzanine facade & visual closed shell shopfronts overlooking the double-height concourse
            b.box((bcx, SHOP_CEIL_Y + 0.55, sgn_z * 7.86), (bw, 1.10, 0.14), m["brass"])
            b.box((bcx, SHOP_CEIL_Y + 2.80, sgn_z * 8.12), (bw - 0.60, 2.80, 0.10), m["glass"])

    # Closed corner blocks flanking the North & South entry galleries (|x| = 6..22, |z| = 20..54.5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((sx * 14.0, (SHOP_CEIL_Y + MALL_H - 0.38) / 2.0, sz * 37.25), (15.8, MALL_H - 0.38 - SHOP_CEIL_Y, 34.4), m["plaster"], solid=True)
            b.box((sx * 14.0, MALL_H - 0.24, sz * 37.25), (15.6, 0.24, 34.2), m["roof"], solid=True)
            # Back-of-house solid infill behind food court stalls (|z| = 23.8..54.5)
            b.box((sx * 14.0, (FLOOR_Y + SHOP_CEIL_Y) / 2.0, sz * 39.2), (15.6, SHOP_CEIL_Y - FLOOR_Y, 30.6), m["stucco"], solid=True)
            # Mezzanine railing overlooking Food Court
            b.box((sx * 14.0, SHOP_CEIL_Y + 0.55, sz * 19.86), (16.0, 1.10, 0.14), m["brass"])

    # --- 6. Central Food Court (x = -22..+22, z = -20..+20): 8 Stalls, Dining Clusters & Planter Court ---
    # 8 Food-Court Kitchen Stalls along North (z = -20) & South (z = +20) edges
    stall_idx = 0
    for sgn_in, z_edge in ((1, 20.00), (-1, -20.00)):
        for sx in (-18.5, -13.5, -8.5, 8.5, 13.5, 18.5):
            if abs(sx) > 10.0:  # 8 crisp stalls (4 North, 4 South -> clean 16 m wide stalls!)
                _food_stall(b, m, sx, z_edge, sgn_in, stall_idx)
                stall_idx += 1
    # 12 Food-Court Dining Table Clusters in the 4 quadrants (keeping >= 8 m clear cruciform avenues!)
    for qx in (-15.0, -9.5, 9.5, 15.0):
        for qz in (-13.5, -8.0, 8.0, 13.5):
            if not (abs(qx) == 9.5 and abs(qz) == 8.0):
                _dining_cluster(b, m, qx, qz)
    # Central Low Brick & Brass Planter / Fountain Court at (0, 0) (5.4 x 5.4 m -> 5.3+ m clear lanes on all 4 sides!)
    b.box((0.0, FLOOR_Y + 0.38, 0.0), (5.40, 0.76, 5.40), m["brick"], solid=True)
    b.box((0.0, FLOOR_Y + 0.80, 0.0), (5.70, 0.10, 5.70), m["limestone"])
    b.box((0.0, FLOOR_Y + 1.25, 0.0), (3.80, 0.90, 3.80), m["foliage"])
    # Concourse benches & planters along the wide 16 m wings (kept at z = +/-4.8 -> 8.6 m clear center lane!)
    for bx in (-56.0, -38.0, 38.0, 56.0):
        for sz in (-1, 1):
            b.box((bx, FLOOR_Y + 0.28, sz * 5.20), (3.20, 0.56, 0.70), m["wood_oak"], solid=True)

    # --- 7. Iconic Skylit Barrel Concourse Roof & Raised Central Food-Court Atrium Lantern ---
    # Concourse Wing Gabled Skylights (x = -70..-22 and +22..+70, z = -8..+8, rising from 10.6 to 13.8 m!)
    for sx0, sx1 in ((-70.0, -22.0), (22.0, 70.0)):
        scx = (sx0 + sx1) / 2.0
        sw = sx1 - sx0
        # Stepped/tiered skylight glass & steel mullions (clean, low-tri, zero z-fighting!)
        b.box((scx, MALL_H + 0.65, 0.0), (sw, 1.30, 15.60), m["skylight"], solid=True)
        b.box((scx, MALL_H + 1.85, 0.0), (sw, 1.10, 10.40), m["skylight"], solid=True)
        b.box((scx, MALL_H + 2.80, 0.0), (sw, 0.80, 5.20), m["skylight"], solid=True)
        b.box((scx, MALL_H + 3.28, 0.0), (sw + 0.20, 0.20, 0.60), m["steel"], solid=True)
        # Transverse steel skylight portal ribs every 12 m
        for rx in range(int(sx0) + 6, int(sx1), 12):
            b.box((float(rx), MALL_H + 0.65, 0.0), (0.34, 1.42, 16.00), m["steel"])
            b.box((float(rx), MALL_H + 1.85, 0.0), (0.34, 1.22, 10.80), m["steel"])

    # North & South Entry Gallery Skylights (x = -6..+6, z = +/-20..+/-54)
    for sz in (-1, 1):
        b.box((0.0, MALL_H + 0.65, sz * 37.0), (12.0, 1.30, 33.6), m["skylight"], solid=True)
        b.box((0.0, MALL_H + 1.60, sz * 37.0), (7.20, 0.80, 33.6), m["skylight"], solid=True)
        b.box((0.0, MALL_H + 2.08, sz * 37.0), (0.50, 0.20, 33.6), m["steel"], solid=True)

    # Grand Raised Central Food-Court Atrium Lantern (x = -22..+22, z = -20..+20, rising to 16.40 m!)
    b.box((0.0, MALL_H + 0.90, 0.0), (44.0, 1.80, 40.0), m["steel"], solid=True)
    b.box((0.0, MALL_H + 2.55, 0.0), (36.0, 1.50, 32.0), m["skylight"], solid=True)
    b.box((0.0, MALL_H + 4.05, 0.0), (24.0, 1.50, 20.0), m["skylight"], solid=True)
    b.box((0.0, MALL_H + 5.25, 0.0), (12.0, 0.90, 10.0), m["skylight"], solid=True)
    b.box((0.0, MALL_H + 5.78, 0.0), (12.4, 0.18, 10.4), m["terracotta"], solid=True)

    # Exterior Mall Parapet Roofline Coping & Rooftop HVAC Units on Inline Wings
    for sx in (-46.0, 46.0):
        for sz in (-32.0, 32.0):
            b.box((sx, MALL_H + 0.75, sz), (10.0, 1.50, 7.0), m["precast_dark"], solid=True)

    notes = (
        "Oxgate Regional Enclosed Mall (`oxgate_mall`, exact 240.00 x 110.00 m footprint matching "
        "tools/plan_oxgate_crossroads.py mall rectangle x -6280..-6040, z 8190..8300; unturned, "
        "zero on ground at middle, +Z south to Maple Street & water tower, -Z north to Court Street). "
        "Two contrasting 50 x 110 m two-storey department-store anchors (West: warm buff precast & "
        "terracotta, 13.20 m; East: russet brick & limestone, 12.80 m) flanking a 140 m two-storey "
        "skylit concourse (16 m wings widening to a 44 x 40 m Food Court under a 16.40 m tiered glass "
        "atrium lantern). Walkable ground floor throughout: 4.80 x 3.20 m North & South glazed entry "
        "pavilions, 4.20 x 3.20 m West & East Anchor portals, 10.00 x 4.60 m anchor-to-mall portals, "
        "20 walk-in inline shops (8/10/12 m fronts, open 3.20 x 2.80 m portals, counters & racks), "
        "8 Food Court stalls, 12 dining clusters, and central planter court; 2nd floor is a cleanly "
        "closed shell. Four recessed Ring-Road Lorry Service Docks tucked at outer North/South flanks "
        "(x = +/-56, z = +/-55 — away from all 4 entrance middles), each with a 4.60 x 4.20 m drive-in "
        "bay clear for Borg 220 (0.00 & +/-0.10 m, both +/-1.90 m exits OK) + raised freight deck. "
        "Blank `sign_panel` boards over all 4 entrances and both anchors. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_mall", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_mall", record["size_m"], shots=(("front", 34, 20), ("back", 214, 20)), middle=bl((0.0, 8.0, 0.0)))


if __name__ == "__main__":
    build()
