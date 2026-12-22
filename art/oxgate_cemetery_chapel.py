"""Oxgate municipal cemetery limestone and brick memorial chapel and columbarium wing (oxgate_cemetery_chapel).

Asymmetrical small-town American one-storey cemetery memorial chapel (~15.6 x 19.8 m, +Z loop-road front):
  * Main coursed Indiana-limestone and russet-brick chapel nave under a steep dark-slate gable roof,
    with an off-center front-west timber-and-stone mourners' porch canopy sheltering open double oak
    doors (+Z) and a blank memorial sign_panel notice board.
  * Asymmetrical front-east square limestone corner bell turret rising to a verdigris-copper spire
    and open louvered belfry housing a bronze funeral bell.
  * Lower east (+X) columbarium and flower-prep wing with brass niche wall plaques, interior passway,
    and an open rear garden door (-Z) beside an outdoor stone flower-watering basin.
  * Step-free walkable stone-flagged nave with oak memorial pews, apse lectern and floral urns, and
    amber stained-glass windows (fits strictly inside 20 x 24 m cemetery chapel site).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#cdc4b0",
    "stone_trim": "#afa692",
    "brick_russet": "#8c3d2e",
    "slate_roof": "#32373f",
    "copper_patina": "#4e8071",
    "oak_dark": "#5c3f27",
    "oak_pew": "#7a5333",
    "bronze": "#b88c3a",
    "glass_amber": "#c79244",
    "floor_flag": "#989389",
    "plaster": "#ebe6da",
    "iron_dark": "#262a30",
    "wreath_green": "#336142",
    "bulb_warm": "#fff0bd",
    "sign_panel": "#f3efe2",
}

FLOOR_Y = 0.04
T = 0.30


def build():
    oc.reset()
    shiny = ("glass_amber", "bronze", "copper_patina", "bulb_warm")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("oxgate_cemetery_chapel")
    b.first = m["limestone"]

    # Footprint strictly inside 20 x 24 m:
    # Main nave:          x = -5.60 .. +4.20 (9.80 m), z = -8.60 .. +7.60 (16.20 m), eaves 4.60 m
    # Front-west porch:   x = -7.30 .. -0.30 (7.00 m), z = +7.60 .. +9.90 (2.30 m)
    # Front-east turret:  x = +1.85 .. +4.65 (2.80 m), z = +5.05 .. +7.85 (2.80 m), belfry + spire to 9.85 m
    # East flower/niche wing: x = +4.20 .. +7.50 (3.30 m), z = -6.20 .. +1.80 (8.00 m), eaves 3.30 m
    xn0, xn1, xe1 = -5.60, 4.20, 7.50
    zn0, zn1 = -8.60, 7.60
    ze0, ze1 = -6.20, 1.80
    h_nave = 4.60
    h_wing = 3.30

    # --- 1. Sunken Stone Plinth Footings (y <= 0.00) & Step-Free Walkable Flagstone Floors ---
    b.box((-0.70, -0.24, -0.50), (9.84, 0.48, 16.24), m["stone_trim"], solid=True)
    b.box((-3.80, -0.22, 8.75), (7.04, 0.44, 2.32), m["stone_trim"], solid=True)
    b.box((5.85, -0.24, -2.20), (3.34, 0.48, 8.04), m["stone_trim"], solid=True)
    b.box((3.25, -0.24, 6.45), (2.84, 0.48, 2.84), m["stone_trim"], solid=True)

    b.box((-0.70, FLOOR_Y / 2.0, -0.50), (9.76, FLOOR_Y, 16.16), m["floor_flag"], solid=True)
    b.box((-3.80, FLOOR_Y / 2.0, 8.75), (6.98, FLOOR_Y, 2.28), m["floor_flag"], solid=True)
    b.box((5.85, FLOOR_Y / 2.0, -2.20), (3.26, FLOOR_Y, 7.96), m["floor_flag"], solid=True)
    b.box((5.85, 0.02, ze0 - 0.65), (2.80, 0.04, 1.28), m["floor_flag"], solid=True)

    # Interior ceilings
    b.box((-0.70, h_nave - 0.12, -0.50), (9.16, 0.10, 15.56), m["oak_dark"], solid=True)
    b.box((5.85, h_wing - 0.10, -2.20), (2.74, 0.10, 7.42), m["plaster"], solid=True)

    # --- 2. Main Limestone & Brick-Trimmed Chapel Nave Walls ---
    # Front (+Z at zn1 = +7.60): off-center double entrance at x = -2.10 (1.80 x 2.55 m) + west lancet window
    b.wall("x", zn1 - T / 2.0, xn0, 1.85, h_nave, m["limestone"],
           gaps=[
               (-4.35, 0.95, 1.15, 3.15),
               (-2.10, 1.80, 0.00, 2.55),
           ],
           thick=T, bottom=FLOOR_Y)
    b.box((-4.35, 2.15, zn1 - T / 2.0), (0.89, 1.96, 0.06), m["glass_amber"], solid=True)
    b.box((-4.35, 1.10, zn1 + 0.04), (1.12, 0.10, 0.14), m["stone_trim"])
    # Open oak entrance doors swung inward + russet-brick & stone portal surround
    for jx in (-3.06, -1.14):
        b.box((jx, 1.30, zn1 + 0.04), (0.14, 2.60, 0.14), m["brick_russet"])
    b.box((-2.10, 2.64, zn1 + 0.04), (2.10, 0.16, 0.16), m["stone_trim"])
    for side in (-1, 1):
        b.box((-2.10 + side * 0.83, 1.24, zn1 - T - 0.44), (0.07, 2.42, 0.84), m["oak_dark"], solid=True)

    # Rear (-Z at zn0 = -8.60) sanctuary wall with tall stained-glass altar triptych windows + stepped buttresses
    b.wall("x", zn0 + T / 2.0, xn0, xn1, h_nave, m["limestone"],
           gaps=[
               (-2.15, 0.80, 1.45, 3.45),
               (-0.70, 1.10, 1.35, 3.85),
               (0.75, 0.80, 1.45, 3.45),
           ],
           thick=T, bottom=FLOOR_Y)
    for wx, wy, wh, ww in ((-2.15, 2.45, 1.96, 0.74), (-0.70, 2.60, 2.46, 1.04), (0.75, 2.45, 1.96, 0.74)):
        b.box((wx, wy, zn0 + T / 2.0), (ww, wh, 0.06), m["glass_amber"], solid=True)
        b.box((wx, wy - wh * 0.5 - 0.06, zn0 - 0.04), (ww + 0.20, 0.10, 0.14), m["stone_trim"])
    for bx_rear in (-4.40, 2.95):
        b.box((bx_rear, 1.85, zn0 - 0.18), (0.48, 3.70, 0.36), m["stone_trim"], solid=True)

    # West (-X at xn0 = -5.60) nave wall: four tall stained-glass windows separated by stone buttress piers
    b.wall("z", xn0 + T / 2.0, zn0 + T, zn1 - T, h_nave, m["limestone"],
           gaps=[
               (-5.60, 1.05, 1.15, 3.35),
               (-2.20, 1.05, 1.15, 3.35),
               (1.20, 1.05, 1.15, 3.35),
               (4.50, 1.05, 1.15, 3.35),
           ],
           thick=T, bottom=FLOOR_Y)
    for wz in (-5.60, -2.20, 1.20, 4.50):
        b.box((xn0 + T / 2.0, 2.25, wz), (0.06, 2.16, 0.99), m["glass_amber"], solid=True)
        b.box((xn0 - 0.04, 1.10, wz), (0.14, 0.10, 1.22), m["stone_trim"])
        b.box((xn0 - 0.03, 3.41, wz), (0.12, 0.12, 1.20), m["brick_russet"])
    for bz_w in (-7.30, -3.90, -0.50, 2.90, 6.20):
        b.box((xn0 - 0.16, 1.80, bz_w), (0.34, 3.60, 0.44), m["stone_trim"], solid=True)

    # East (+X at xn1 = +4.20) nave wall: open interior passway (z = -2.10, 1.35 x 2.30 m) into columbarium wing
    # plus high clerestory windows and exposed south-east tower junction
    b.wall("z", xn1 - T / 2.0, zn0 + T, 5.05, h_nave, m["limestone"],
           gaps=[
               (-7.10, 0.95, 1.25, 3.30),
               (-2.10, 1.35, 0.00, 2.30),
               (3.35, 1.05, 1.25, 3.30),
           ],
           thick=T, bottom=FLOOR_Y)
    for wz, ww in ((-7.10, 0.95), (3.35, 1.05)):
        b.box((xn1 - T / 2.0, 2.275, wz), (0.06, 2.01, ww - 0.06), m["glass_amber"], solid=True)

    # Steep dark-slate nave gable roof (ridge along Z, eaves 4.60 -> peak 7.65; gable faces sit at z = -8.93 and +7.93)
    b.gable((-0.70, h_nave, -0.50), (10.48, 16.86), 3.05, m["slate_roof"], ridge="z", ends=m["limestone"])
    # Carved stone & amber rose window proud on the front gable face (+7.93)
    b.seen.disc(bl((-0.95, 5.82, 7.95)), 0.58, 0.10, m["stone_trim"], axis="y", sides=12)
    b.seen.disc(bl((-0.95, 5.82, 7.99)), 0.42, 0.06, m["glass_amber"], axis="y", sides=12)

    # --- 3. Asymmetrical Front-East Limestone Corner Bell Turret (x = +1.85..+4.65, z = +5.05..+7.85) ---
    tx, tz = 3.25, 6.45
    b.box((tx, 3.22, tz), (2.80, 6.36, 2.80), m["limestone"], solid=True)
    b.box((tx, 4.55, tz), (2.92, 0.18, 2.92), m["brick_russet"])
    b.box((tx, 6.44, tz), (2.96, 0.18, 2.96), m["stone_trim"], solid=True)
    # Narrow amber lancet slit windows on front & east faces of turret shaft
    b.box((tx, 2.65, 7.86), (0.48, 1.75, 0.05), m["glass_amber"])
    b.box((4.66, 2.65, tz), (0.05, 1.75, 0.48), m["glass_amber"])
    # Open four-cornered limestone belfry stage (y = 6.53 .. 7.95 m) housing hanging bronze tolling bell!
    for dx_p in (-1.12, 1.12):
        for dz_p in (-1.12, 1.12):
            b.box((tx + dx_p, 7.24, tz + dz_p), (0.46, 1.42, 0.46), m["limestone"], solid=True)
    # Hanging bronze bell inside open belfry
    b.box((tx, 7.82, tz), (1.80, 0.14, 0.16), m["oak_dark"])
    b.seen.lathe(
        (tx, -tz),
        [
            (6.95, 0.36),
            (7.12, 0.28),
            (7.42, 0.22),
            (7.62, 0.12),
        ],
        10,
        m["bronze"],
    )
    # Oxidized-copper pyramidal belfry spire rising to y = 9.78 m + bronze finial
    b.seen.prism((tx, -tz, 7.95, 3.04, 3.04), (tx, -tz, 9.56, 0.16, 0.16), m["copper_patina"])
    b.solid.prism((tx, -tz, 7.95, 3.04, 3.04), (tx, -tz, 9.56, 0.16, 0.16), b.first)
    b.box((tx, 9.76, tz), (0.08, 0.44, 0.08), m["bronze"])

    # --- 4. Off-Center Front-West Timber & Stone Mourners' Canopy Porch (x = -7.30..-0.30, z = +7.60..+9.90) ---
    for px_c in (-7.02, -4.05, -0.58):
        b.box((px_c, 0.42, 9.64), (0.52, 0.76, 0.52), m["limestone"], solid=True)
        b.box((px_c, 1.84, 9.64), (0.22, 2.08, 0.22), m["oak_dark"], solid=True)
        b.beam((px_c, 2.30, 9.64), (px_c, 2.82, 9.10), 0.12, 0.12, m["oak_dark"])
    b.box((-3.80, 2.94, 9.64), (6.92, 0.18, 0.24), m["oak_dark"], solid=True)
    b.slab(
        [(-7.46, zn1 - 0.05), (-0.16, zn1 - 0.05), (-0.16, 10.08), (-7.46, 10.08)],
        2.96,
        3.68,
        m["slate_roof"],
        solid=True,
        top_y=[3.68, 3.68, 3.10, 3.10],
        bottom_y=[3.54, 3.54, 2.96, 2.96],
    )
    # Blank memorial schedule & cemetery map sign_panel under west porch
    b.box((-5.75, 1.56, 9.64), (1.36, 0.92, 0.10), m["oak_dark"], solid=True)
    b.box((-5.75, 1.56, 9.70), (1.18, 0.74, 0.03), m["sign_panel"])

    # --- 5. Lower East (+X) Columbarium & Flower-Prep Wing (x = +4.20..+7.50, z = -6.20..+1.80) ---
    b.wall("x", ze1 - T / 2.0, xn1, xe1, h_wing, m["limestone"],
           gaps=[(5.85, 1.10, 1.05, 2.35)], thick=T, bottom=FLOOR_Y)
    b.box((5.85, 1.70, ze1 - T / 2.0), (1.04, 1.26, 0.06), m["glass_amber"], solid=True)

    b.wall("z", xe1 - T / 2.0, ze0 + T, ze1 - T, h_wing, m["limestone"],
           gaps=[(-3.60, 1.15, 1.05, 2.35), (-0.40, 1.15, 1.05, 2.35)], thick=T, bottom=FLOOR_Y)
    for wz_e in (-3.60, -0.40):
        b.box((xe1 - T / 2.0, 1.70, wz_e), (0.06, 1.26, 1.09), m["glass_amber"], solid=True)

    # Rear (-Z at ze0 = -6.20): open 1.25 x 2.22 m garden door at x = +5.85!
    b.wall("x", ze0 + T / 2.0, xn1, xe1, h_wing, m["limestone"],
           gaps=[(5.85, 1.25, 0.00, 2.22)], thick=T, bottom=FLOOR_Y)
    b.box((5.85, 2.28, ze0 - 0.04), (1.46, 0.12, 0.12), m["stone_trim"])
    b.box((6.86, 1.10, ze0 - 0.08), (0.76, 2.14, 0.06), m["oak_dark"], solid=True)

    # Close sloped triangular cheek walls above h_wing (3.30) up to sloped lean-to roof on front (ze1) and rear (ze0)
    for z_ck in (ze1 - T / 2.0, ze0 + T / 2.0):
        b.slab(
            [(xn1, z_ck - T / 2.0), (xe1, z_ck - T / 2.0), (xe1, z_ck + T / 2.0), (xn1, z_ck + T / 2.0)],
            3.25,
            3.96,
            m["limestone"],
            solid=True,
            top_y=[3.96, 3.29, 3.29, 3.96],
            bottom_y=[3.28, 3.25, 3.25, 3.28],
        )

    # Sloped dark-slate lean-to roof over east wing (3.92 against nave down to 3.24 at east eave)
    b.slab(
        [(xn1 - 0.04, ze0 - 0.22), (xe1 + 0.24, ze0 - 0.22), (xe1 + 0.24, ze1 + 0.22), (xn1 - 0.04, ze1 + 0.22)],
        3.22,
        4.04,
        m["slate_roof"],
        solid=True,
        top_y=[4.04, 3.36, 3.36, 4.04],
        bottom_y=[3.90, 3.22, 3.22, 3.90],
    )

    # Columbarium bronze niche grid along interior east wall & outdoor stone flower-watering basin at rear
    for nz_col in (-4.40, -2.20, 0.00):
        for ny_col in (1.15, 1.65, 2.15):
            b.box((xe1 - T - 0.03, ny_col, nz_col), (0.04, 0.36, 1.10), m["bronze"])
    # Outdoor carved limestone flower-watering basin & spigot beside rear garden door (x = +4.85, z = -6.85)
    b.box((4.85, 0.44, ze0 - 0.56), (0.76, 0.82, 0.62), m["stone_trim"], solid=True)
    b.box((4.85, 0.96, ze0 - 0.30), (0.14, 0.32, 0.14), m["bronze"])

    # --- 6. Walkable Chapel Nave Interior (wide 2.10 m aisle along x = -2.10!) ---
    # West oak pew bank (4 pews at x = -4.15, width 1.75 m) & East oak pew bank (3 pews at x = +0.75, width 2.40 m,
    # leaving z = -3.10 .. -1.00 completely clear for the east columbarium doorway!)
    for pz_w in (-3.60, -1.50, 0.60, 2.70):
        b.box((-4.15, FLOOR_Y + 0.44, pz_w), (1.75, 0.06, 0.44), m["oak_pew"], solid=True)
        b.box((-4.15, FLOOR_Y + 0.72, pz_w + 0.19), (1.75, 0.54, 0.06), m["oak_dark"], solid=True)
        for lx_p in (-4.92, -3.38):
            b.box((lx_p, FLOOR_Y + 0.24, pz_w), (0.08, 0.44, 0.42), m["oak_dark"], solid=True)

    for pz_e in (-4.30, 0.60, 2.70):
        b.box((0.85, FLOOR_Y + 0.44, pz_e), (2.40, 0.06, 0.44), m["oak_pew"], solid=True)
        b.box((0.85, FLOOR_Y + 0.72, pz_e + 0.19), (2.40, 0.54, 0.06), m["oak_dark"], solid=True)
        for lx_p in (-0.25, 1.95):
            b.box((lx_p, FLOOR_Y + 0.24, pz_e), (0.08, 0.44, 0.42), m["oak_dark"], solid=True)

    # Low 0.10 m walkable apse sanctuary step, oak memorial lectern & twin bronze wreath pedestals (-Z end)
    b.box((-0.70, FLOOR_Y + 0.05, -6.95), (6.40, 0.10, 2.40), m["stone_trim"], solid=True)
    b.box((-0.70, FLOOR_Y + 0.68, -6.60), (0.96, 1.16, 0.64), m["oak_dark"], solid=True)
    for ux_ped in (-2.45, 1.05):
        b.box((ux_ped, FLOOR_Y + 0.56, -7.25), (0.38, 0.92, 0.38), m["stone_trim"], solid=True)
        b.seen.disc(bl((ux_ped, FLOOR_Y + 1.14, -7.25)), 0.28, 0.24, m["wreath_green"], axis="z", sides=10)

    # Hanging warm brass globe lamps down nave
    for lz_lamp in (-4.80, -0.80, 3.20):
        b.box((-1.60, h_nave - 0.52, lz_lamp), (0.05, 0.76, 0.05), m["bronze"])
        b.seen.disc(bl((-1.60, h_nave - 0.96, lz_lamp)), 0.20, 0.24, m["bulb_warm"], axis="z", sides=10)

    notes = (
        "Oxgate municipal cemetery memorial chapel (oxgate_cemetery_chapel, asymmetrical 15.3 x 19.7 m "
        "footprint inside 20 x 24 m site, +Z cemetery road front): one-storey coursed Indiana-limestone "
        "and russet-brick chapel under a steep dark-slate gable roof, featuring an off-center front-west "
        "timber-and-stone mourners' canopy porch with blank sign_panel notice board, an asymmetrical "
        "front-east limestone corner bell turret with open belfry, hanging bronze bell, and verdigris "
        "copper spire, and a lower east columbarium and flower-prep wing with open rear garden door and "
        "stone watering basin. Step-free walkable flagstone nave with oak pews and sanctuary lectern. "
        "Solid collider: solid-colonly."
    )
    record = oc.export("oxgate_cemetery_chapel", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_cemetery_chapel", record["size_m"])
    return record


if __name__ == "__main__":
    build()
