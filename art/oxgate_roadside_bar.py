"""Oxgate south-highway roadside bar (oxgate_roadside_bar).

Asymmetrical small-town American single-storey highway roadhouse (~16.6 x 14.8 m, +Z gravel lot front):
  * Painted weathered-sage cinderblock main taproom under a corrugated galvanized gable roof with
    stovepipe chimney, offset deep covered timber front porch with gentle walkable plank ramp, railings,
    and bench, plus a roadside timber-post sign topped by twin chrome semi-truck air horns.
  * Later-built horizontal pine-clapboard pool-room addition jutting forward on the east side under a
    lower sloped tin roof, and a corrugated-steel walk-in beer cooler lean-to with stacked aluminum
    kegs at the rear-west corner.
  * Flush walkable timber porch and hardwood taproom floor (y = 0.16 m) reached by smooth front and
    rear ramps, open 1.50 x 2.30 m front door and open 1.25 x 2.25 m rear door, long oak bar with
    red-vinyl stools, lighted jukebox, booth, and open archway into the east pool-table room.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "block_sage": "#9aa392",
    "pine_clapboard": "#8c633e",
    "porch_wood": "#755233",
    "floor_oak": "#6b492b",
    "tin_galv": "#677078",
    "roof_rust": "#5a463c",
    "cooler_steel": "#8f98a0",
    "concrete": "#969289",
    "plaster": "#ded7c8",
    "bar_oak": "#4f331d",
    "vinyl_red": "#ad2e26",
    "felt_green": "#256b42",
    "chrome": "#c4ccd4",
    "steel_dark": "#25292e",
    "glass": "#253642",
    "neon_red": "#e34234",
    "neon_amber": "#f0ad32",
    "bulb_warm": "#ffefb2",
    "sign_panel": "#f0eadc",
}

DECK_Y = 0.16
T = 0.26


def add_trucker_sign(b, sx, sz, m):
    """Asymmetrical roadside timber-post roadhouse sign topped with twin chrome truck air horns."""
    for px_off in (-0.88, 0.88):
        b.box((sx + px_off, 2.33, sz), (0.20, 5.54, 0.20), m["porch_wood"], solid=True)
    b.box((sx, 4.35, sz), (2.40, 1.32, 0.30), m["vinyl_red"], solid=True)
    b.box((sx, 4.35, sz + 0.17), (2.16, 1.08, 0.04), m["sign_panel"])
    b.box((sx, 4.35, sz - 0.17), (2.16, 1.08, 0.04), m["sign_panel"])
    b.box((sx, 5.05, sz), (2.52, 0.10, 0.38), m["chrome"])
    # Twin tapered chrome semi-truck air horns mounted atop the sign cabinet (facing +Z)
    for hx_off, h_len in ((-0.42, 0.96), (0.38, 0.82)):
        hx = sx + hx_off
        b.box((hx, 5.18, sz - 0.15), (0.10, 0.18, 0.12), m["steel_dark"])
        b.beam((hx, 5.28, sz - 0.32), (hx, 5.32, sz + h_len - 0.32),
               0.11, 0.11, m["chrome"])
        b.seen.disc(bl((hx, 5.32, sz + h_len - 0.30)), 0.14, 0.10, m["chrome"], axis="y", sides=10)


def build():
    oc.reset()
    shiny = ("glass", "chrome", "cooler_steel", "neon_red", "neon_amber", "bulb_warm")
    m = {k: oc.mat(k, v, rough=0.26 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_roadside_bar")
    b.first = m["block_sage"]

    # Main cinderblock roadhouse: x = -6.80 .. +4.40 (11.20 m), z = -5.20 .. +3.80 (9.00 m), eaves 3.45 m
    # Offset covered front porch: x = -6.80 .. +2.70 ( 9.50 m), z = +3.80 .. +6.10 (2.30 m)
    # East pine-clapboard pool-room addition: x = +4.40 .. +8.10 (3.70 m), z = -4.20 .. +4.55 (8.75 m), sloped roof 3.35->2.90 m
    # Rear-west galvanized beer cooler lean-to: x = -6.60 .. -2.60 (4.00 m), z = -7.10 .. -5.20 (1.90 m), height 2.68 m
    x0, x1, x2 = -6.80, 4.40, 8.10
    z0, z1 = -5.20, 3.80
    zp = 6.10
    za0, za1 = -4.20, 4.55
    h_main = 3.48

    # --- 1. Tucked Ground Footings (y <= 0.00) & Walkable Floors / Ramps (DECK_Y = 0.16 m) ---
    b.box((-1.20, -0.22, -0.70), (11.12, 0.44, 8.92), m["concrete"], solid=True)
    b.box((6.22, -0.22, 0.18), (3.64, 0.44, 8.68), m["concrete"], solid=True)
    b.box((-2.05, -0.22, 4.94), (9.42, 0.44, 2.24), m["concrete"], solid=True)
    b.box((-4.60, -0.22, -6.14), (3.94, 0.44, 1.84), m["concrete"], solid=True)

    # Flush interior hardwood floors & front timber porch deck (y = 0.00 .. 0.16)
    b.box((-1.20, DECK_Y / 2.0, -0.70), (11.08, DECK_Y, 8.88), m["floor_oak"], solid=True)
    b.box((6.20, DECK_Y / 2.0, 0.18), (3.62, DECK_Y, 8.64), m["floor_oak"], solid=True)
    b.box((-2.05, DECK_Y / 2.0, 4.95), (9.46, DECK_Y, 2.30), m["porch_wood"], solid=True)

    # Gentle walkable front timber ramp (x = -0.55, width 2.10 m, z = +6.10 .. +7.25, 8 deg slope)
    b.slab(
        [(-1.60, zp), (0.50, zp), (0.50, zp + 1.15), (-1.60, zp + 1.15)],
        0.00,
        DECK_Y,
        m["porch_wood"],
        solid=True,
        top_y=[DECK_Y, DECK_Y, 0.02, 0.02],
        bottom_y=[0.00, 0.00, 0.00, 0.00],
    )
    # Gentle walkable rear concrete ramp outside back door (x = +1.75, width 1.75 m, z = -5.20 .. -6.25)
    b.slab(
        [(0.88, z0 - 1.05), (2.62, z0 - 1.05), (2.62, z0), (0.88, z0)],
        0.00,
        DECK_Y,
        m["concrete"],
        solid=True,
        top_y=[0.02, 0.02, DECK_Y, DECK_Y],
        bottom_y=[0.00, 0.00, 0.00, 0.00],
    )

    # Interior ceilings
    b.box((-1.20, h_main - 0.10, -0.70), (10.70, 0.10, 8.50), m["plaster"], solid=True)
    b.box((6.20, 2.82, 0.18), (3.40, 0.08, 8.30), m["plaster"], solid=True)

    # --- 2. Main Cinderblock Roadhouse Walls ---
    # Front (+Z at z1 = +3.80) wall: two small neon-lit roadhouse windows (-4.35, +2.35) + open oak door (-0.55, 1.50 x 2.30)
    b.wall("x", z1 - T / 2.0, x0, x1, h_main, m["block_sage"],
           gaps=[
               (-4.35, 2.10, 1.12, 2.32),
               (-0.55, 1.50, DECK_Y, DECK_Y + 2.30),
               (2.35, 1.55, 1.18, 2.32),
           ],
           thick=T, bottom=DECK_Y)

    # Front roadhouse windows with neon beer-sign glowing frames inside
    for wx, ww, neon_mat in ((-4.35, 2.10, m["neon_red"]), (2.35, 1.55, m["neon_amber"])):
        b.box((wx, 1.72, z1 - T / 2.0), (ww - 0.04, 1.16, 0.05), m["glass"], solid=True)
        b.box((wx, 1.08, z1 + 0.04), (ww + 0.18, 0.08, 0.12), m["concrete"])
        b.box((wx, 1.72, z1 - T / 2.0 + 0.04), (ww * 0.56, 0.44, 0.04), neon_mat)

    # Open front timber roadhouse door frame & inward-swung oak door leaf
    for jx in (-1.34, 0.24):
        b.box((jx, DECK_Y + 1.16, z1 + 0.03), (0.09, 2.32, 0.12), m["porch_wood"])
    b.box((-0.55, DECK_Y + 2.35, z1 + 0.03), (1.68, 0.10, 0.12), m["porch_wood"])
    b.box((-1.24, DECK_Y + 1.13, z1 - T - 0.44), (0.07, 2.22, 0.84), m["bar_oak"], solid=True)

    # West (-X) end wall: high small horizontal bar slit window
    b.wall("z", x0 + T / 2.0, z0 + T, z1 - T, h_main, m["block_sage"],
           gaps=[(-0.50, 1.80, 1.95, 2.55)], thick=T, bottom=DECK_Y)
    b.box((x0 + T / 2.0, 2.25, -0.50), (0.05, 0.56, 1.74), m["glass"], solid=True)

    # Rear (-Z at z0 = -5.20) wall: open parking/delivery door (+1.75, 1.25 x 2.25) & high toilet vent window
    b.wall("x", z0 + T / 2.0, x0, x1, h_main, m["block_sage"],
           gaps=[
               (-0.85, 0.95, 1.85, 2.45),
               (1.75, 1.25, DECK_Y, DECK_Y + 2.25),
           ],
           thick=T, bottom=DECK_Y)
    b.box((-0.85, 2.15, z0 + T / 2.0), (0.89, 0.56, 0.05), m["glass"], solid=True)
    b.box((1.75, DECK_Y + 2.30, z0 - 0.03), (1.44, 0.10, 0.12), m["porch_wood"])
    b.beam((1.75, DECK_Y + 2.56, z0 - 0.02), (1.75, DECK_Y + 2.36, z0 - 0.82), 1.68, 0.08, m["tin_galv"])
    b.box((2.78, DECK_Y + 1.10, z0 - 0.08), (0.78, 2.18, 0.07), m["bar_oak"], solid=True)

    # Dividing East wall between main taproom and east pool-room addition: wide open 3.10 m archway!
    b.wall("z", x1 - T / 2.0, z0 + T, z1 - T, h_main, m["block_sage"],
           gaps=[(0.15, 3.10, DECK_Y, DECK_Y + 2.45)], thick=T, bottom=DECK_Y)

    # --- 3. Offset Covered Timber Front Porch & Retired Trucker's Air-Horn Sign ---
    # Four timber porch posts, open ramp gap between -1.65 and +0.55, timber railings on outer bays
    for px in (-6.55, -1.75, 0.65, 2.52):
        b.box((px, DECK_Y + 1.32, zp - 0.14), (0.16, 2.64, 0.16), m["porch_wood"], solid=True)
    # West porch railing (-6.55 .. -1.75) & short east railing (+0.65 .. +2.52)
    b.box((-4.15, DECK_Y + 0.92, zp - 0.14), (4.66, 0.09, 0.10), m["porch_wood"], solid=True)
    b.box((-4.15, DECK_Y + 0.48, zp - 0.14), (4.66, 0.07, 0.08), m["porch_wood"])
    b.box((1.58, DECK_Y + 0.92, zp - 0.14), (1.72, 0.09, 0.10), m["porch_wood"], solid=True)
    b.box((x0 + 0.14, DECK_Y + 0.92, 4.95), (0.10, 0.09, 2.10), m["porch_wood"], solid=True)
    # Weathered porch bench on west side of porch
    b.box((-3.90, DECK_Y + 0.42, z1 + 0.52), (2.10, 0.07, 0.46), m["pine_clapboard"], solid=True)
    for lx_b in (-4.75, -3.05):
        b.box((lx_b, DECK_Y + 0.21, z1 + 0.52), (0.10, 0.42, 0.42), m["porch_wood"], solid=True)

    # Sloped corrugated tin porch roof + blank porch fascia signboard + warm bug light
    b.slab(
        [(x0 - 0.24, z1 - 0.05), (2.82, z1 - 0.05), (2.82, zp + 0.22), (x0 - 0.24, zp + 0.22)],
        DECK_Y + 2.60,
        3.32,
        m["roof_rust"],
        solid=True,
        top_y=[3.32, 3.32, DECK_Y + 2.74, DECK_Y + 2.74],
        bottom_y=[3.18, 3.18, DECK_Y + 2.60, DECK_Y + 2.60],
    )
    b.box((-1.95, DECK_Y + 2.98, zp + 0.20), (5.40, 0.62, 0.10), m["bar_oak"])
    b.box((-1.95, DECK_Y + 2.98, zp + 0.27), (5.16, 0.46, 0.04), m["sign_panel"])
    b.box((-0.55, DECK_Y + 2.62, z1 + 0.35), (0.20, 0.16, 0.20), m["bulb_warm"])

    # Freestanding roadside timber sign with twin chrome semi-truck air horns clear of porch eave
    add_trucker_sign(b, 3.62, zp + 0.52, m)

    # --- 4. East Pine-Clapboard Pool-Room Addition (juts forward to z = +4.55, no porch) ---
    h_pool = 2.92
    b.wall("x", za1 - 0.12, x1 - 0.10, x2, h_pool, m["pine_clapboard"],
           gaps=[(6.25, 1.85, 1.12, 2.28)], thick=0.24, bottom=DECK_Y)
    b.box((6.25, 1.70, za1 - 0.12), (1.79, 1.12, 0.05), m["glass"], solid=True)
    b.box((6.25, 1.70, za1 - 0.08), (1.05, 0.38, 0.04), m["neon_amber"])
    b.box((6.25, 1.08, za1 + 0.03), (2.02, 0.08, 0.10), m["porch_wood"])

    b.wall("z", x1 + 0.02, z1, za1, h_pool, m["pine_clapboard"], thick=0.24, bottom=DECK_Y)
    b.wall("z", x2 - 0.12, za0 + 0.24, za1 - 0.24, h_pool, m["pine_clapboard"],
           gaps=[(0.20, 1.65, 1.20, 2.28)], thick=0.24, bottom=DECK_Y)
    b.box((x2 - 0.12, 1.74, 0.20), (0.05, 1.04, 1.59), m["glass"], solid=True)
    b.wall("x", za0 + 0.12, x1, x2, h_pool, m["pine_clapboard"], thick=0.24, bottom=DECK_Y)

    # Cheek wedges & sloped corrugated shed roof over east pool-room addition (3.36 down to 2.92)
    for z_ch in (za1 - 0.12, za0 + 0.12):
        b.slab(
            [(x1, z_ch - 0.12), (x2, z_ch - 0.12), (x2, z_ch + 0.12), (x1, z_ch + 0.12)],
            h_pool,
            3.36,
            m["pine_clapboard"],
            solid=True,
            top_y=[3.36, h_pool + 0.02, h_pool + 0.02, 3.36],
            bottom_y=[h_pool, h_pool, h_pool, h_pool],
        )
    b.slab(
        [(x1 - 0.06, za0 - 0.22), (x2 + 0.28, za0 - 0.22), (x2 + 0.28, za1 + 0.26), (x1 - 0.06, za1 + 0.26)],
        2.88,
        3.50,
        m["tin_galv"],
        solid=True,
        top_y=[3.50, 3.00, 3.00, 3.50],
        bottom_y=[3.36, 2.88, 2.88, 3.36],
    )

    # --- 5. Main Corrugated Gable Roof, Stovepipe Chimney & Rear-West Walk-In Beer Cooler ---
    b.gable((-1.20, h_main, -0.70), (11.68, 9.48), 1.48, m["tin_galv"], ridge="x", ends=m["pine_clapboard"])

    # Offset galvanized stovepipe chimney stack with rain cap on rear roof slope
    b.seen.disc(bl((-3.60, 5.15, -2.10)), 0.16, 1.70, m["steel_dark"], axis="z", sides=10)
    b.seen.disc(bl((-3.60, 6.06, -2.10)), 0.28, 0.10, m["tin_galv"], axis="z", sides=10)

    # Rear-west corrugated steel walk-in beer cooler lean-to + compressor & stacked aluminum beer kegs
    b.box((-4.60, 1.34, -6.15), (4.00, 2.68, 1.90), m["cooler_steel"], solid=True)
    b.slab(
        [(-6.72, -7.24), (-2.48, -7.24), (-2.48, -5.18), (-6.72, -5.18)],
        2.64,
        2.94,
        m["roof_rust"],
        solid=True,
        top_y=[2.76, 2.76, 2.96, 2.96],
        bottom_y=[2.64, 2.64, 2.84, 2.84],
    )
    b.box((-4.60, 1.75, -7.16), (0.86, 0.72, 0.44), m["tin_galv"], solid=True)
    # Pallet with three aluminum beer kegs stacked beside cooler
    b.box((-1.80, 0.07, -5.85), (1.20, 0.14, 0.90), m["porch_wood"], solid=True)
    for kx, ky in ((-2.10, 0.44), (-1.52, 0.44), (-1.81, 1.02)):
        b.seen.disc(bl((kx, ky, -5.85)), 0.24, 0.58, m["chrome"], axis="z", sides=10)
        b.hit((kx, ky, -5.85), (0.30, 0.54, 0.30))

    # --- 6. Walkable Roadhouse Taproom & Pool-Room Interior ---
    # Long scarred oak bar counter along west-north (-5.80 .. -1.40 at z = -1.65), leaving wide open floor!
    b.box((-3.60, DECK_Y + 0.52, -1.65), (4.40, 1.04, 0.72), m["bar_oak"], solid=True)
    b.box((-3.60, DECK_Y + 1.07, -1.65), (4.52, 0.06, 0.84), m["pine_clapboard"])
    b.box((-3.60, DECK_Y + 0.18, -1.18), (4.30, 0.06, 0.06), m["chrome"])
    # Backbar bottle shelf & draft tap tower
    b.box((-3.80, DECK_Y + 1.05, -4.72), (3.80, 1.90, 0.44), m["bar_oak"], solid=True)
    b.box((-3.80, DECK_Y + 1.48, -4.48), (3.20, 0.76, 0.04), m["neon_amber"])
    b.box((-3.40, DECK_Y + 1.26, -1.65), (0.38, 0.34, 0.22), m["chrome"])

    # Five red-vinyl & chrome barstools in front of the bar
    for k in range(5):
        sx_st = -5.20 + k * 0.82
        b.seen.disc(bl((sx_st, DECK_Y + 0.72, -0.78)), 0.18, 0.08, m["vinyl_red"], axis="z", sides=8)
        b.box((sx_st, DECK_Y + 0.35, -0.78), (0.08, 0.70, 0.08), m["chrome"], solid=True)

    # Lighted retro jukebox against north taproom wall (x = -0.15, z = -4.60)
    b.box((-0.15, DECK_Y + 0.70, -4.62), (0.92, 1.40, 0.56), m["bar_oak"], solid=True)
    b.box((-0.15, DECK_Y + 0.98, -4.32), (0.72, 0.68, 0.05), m["neon_amber"])
    b.box((-0.15, DECK_Y + 1.36, -4.32), (0.76, 0.12, 0.06), m["neon_red"])

    # Front-west roadhouse booth (-4.55, z = +2.15)
    b.box((-4.55, DECK_Y + 0.38, 2.15), (1.60, 0.06, 0.74), m["pine_clapboard"], solid=True)
    b.box((-4.55, DECK_Y + 0.19, 2.15), (0.14, 0.38, 0.14), m["steel_dark"], solid=True)
    for sz_bt in (-0.80, 0.80):
        b.box((-4.55, DECK_Y + 0.24, 2.15 + sz_bt), (1.60, 0.44, 0.46), m["vinyl_red"], solid=True)
        b.box((-4.55, DECK_Y + 0.60, 2.15 + sz_bt * 1.18), (1.60, 0.40, 0.14), m["vinyl_red"], solid=True)

    # Green-felt pool table centered in east Pool Room addition (x = +6.25, z = +0.20, plenty of walk room around)
    b.box((6.25, DECK_Y + 0.76, 0.20), (1.42, 0.18, 2.52), m["bar_oak"], solid=True)
    b.box((6.25, DECK_Y + 0.87, 0.20), (1.18, 0.04, 2.28), m["felt_green"])
    for px_l in (5.72, 6.78):
        for pz_l in (-0.86, 1.26):
            b.box((px_l, DECK_Y + 0.36, pz_l), (0.14, 0.72, 0.14), m["bar_oak"], solid=True)
    # Hanging red billiard shade lamp over pool table (y = 2.25 m)
    b.seen.prism((6.25, -0.20, 2.24, 0.56, 1.36), (6.25, -0.20, 2.46, 0.24, 0.96), m["vinyl_red"])
    b.box((6.25, 2.22, 0.20), (0.42, 0.05, 1.16), m["bulb_warm"])

    notes = (
        "Oxgate south-highway roadside bar (oxgate_roadside_bar, asymmetrical 16.6 x 14.8 m footprint, "
        "+Z gravel lot front): painted sage cinderblock taproom under a corrugated galvanized gable roof "
        "with stovepipe chimney, offset covered timber front porch with walkable ramp, bench, and "
        "roadside timber sign topped by twin chrome semi-truck air horns; east pine-clapboard pool-room "
        "addition jutting forward under a sloped tin roof; and rear-west corrugated walk-in beer cooler "
        "lean-to with stacked aluminum kegs. Walkable porch and oak floor through open front and rear "
        "doors, oak bar with stools, lighted jukebox, booth, and green-felt pool table. "
        "Solid collider: solid-colonly."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
