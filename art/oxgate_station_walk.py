"""Oxgate Union Station north car park covered passenger walkway and taxi drop-off shelter (oxgate_station_walk).

Asymmetrical small-town American railroad covered platform walkway (~5.5 x 16.0 m, +Z taxi-loop front, -Z platform):
  * Step-free walkable concrete and brick-trimmed promenade running 15.8 m from the north taxi and
    bus turning loop (+Z) straight to the passenger station platform (-Z), with yellow tactile warning
    strips at both ends and a 2.10 m mid-walk side opening from the west car park.
  * Flared front-east (+X/+Z) taxi drop-off waiting alcove enclosed on two sides by red-brick and
    mullioned-glass windbreaks, equipped with an oak waiting bench, timetable sign_panel board, and a
    projecting double-sided depot bracket clock.
  * Asymmetrical colonnade: west car-park side protected by a low brick-and-limestone splash wall and
    partial glazed wind panels; east lane side open on cast-iron columns with iron knee brackets under
    a dark-slate gable canopy roof with warm hanging globe lamps and portal sign_panel headers.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_depot": "#8c3b2b",
    "limestone": "#cdc4b0",
    "iron_green": "#223b31",
    "slate_roof": "#31363e",
    "timber_oak": "#7c5534",
    "concrete": "#9c9890",
    "paver_walk": "#8a7b70",
    "tactile_yellow": "#e0ab26",
    "brass": "#c89c3a",
    "clock_face": "#f7f4eb",
    "glass": "#324c5e",
    "bulb_warm": "#fff1bd",
    "sign_panel": "#f4f0e4",
}

FLOOR_Y = 0.04


def build():
    oc.reset()
    shiny = ("glass", "brass", "tactile_yellow", "bulb_warm", "clock_face")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("oxgate_station_walk")
    b.first = m["brick_depot"]

    # Main walkway promenade: x = -2.00 .. +1.60 (width 3.60 m), z = -8.00 .. +3.20 (11.20 m)
    # Flared front-east taxi/bus drop-off pavilion head: x = -2.00 .. +3.05 (width 5.05 m), z = +3.20 .. +7.60 (4.40 m)
    z_plat, z_neck, z_taxi = -8.00, 3.20, 7.60
    h_eave = 3.05

    # --- 1. Sunken Footing & Step-Free Walkable Promenade Deck (y = 0.00 .. 0.04) ---
    b.box((-0.20, -0.20, -2.40), (3.64, 0.40, 11.24), m["concrete"], solid=True)
    b.box((0.52, -0.20, 5.40), (5.08, 0.40, 4.44), m["concrete"], solid=True)

    b.box((-0.20, FLOOR_Y / 2.0, -2.40), (3.60, FLOOR_Y, 11.20), m["paver_walk"], solid=True)
    b.box((0.52, FLOOR_Y / 2.0, 5.40), (5.04, FLOOR_Y, 4.40), m["paver_walk"], solid=True)

    # Concrete edge kerbs & bright yellow tactile platform/kerb warning strips at +Z and -Z thresholds
    b.box((0.52, 0.045, z_taxi - 0.24), (4.70, 0.012, 0.36), m["tactile_yellow"])
    b.box((-0.20, 0.045, z_plat + 0.24), (3.20, 0.012, 0.36), m["tactile_yellow"])

    # --- 2. Asymmetrical West (-X) Car-Park Windbreak Wall & Mid-Walk Side Entry ---
    # West line stands at xw = -1.84. Four 2.80 m bays from -8.00 to +3.20 plus front bay +3.20..+7.60:
    #   * z = -8.00 .. -2.50: brick-and-limestone splash wall (0.92 m) + upper glazed windscreens in rear bay!
    #   * z = -2.50 .. -0.30: WIDE OPEN 2.20 m step-free car-park pedestrian entry gap!
    #   * z = -0.30 .. +7.60: brick-and-limestone splash wall (0.92 m) + glazed windscreen near taxi head!
    xw = -1.84
    for zp_w in (-7.84, -5.20, -2.56, -0.24, 3.20, 5.40, 7.44):
        b.box((xw, 0.32, zp_w), (0.34, 0.56, 0.34), m["limestone"], solid=True)
        b.box((xw, (0.56 + h_eave) * 0.5, zp_w), (0.15, h_eave - 0.56, 0.15), m["iron_green"], solid=True)
        # Decorative iron knee braces along Z
        if zp_w < 7.0:
            b.beam((xw, h_eave - 0.52, zp_w), (xw, h_eave - 0.08, zp_w + 0.44), 0.07, 0.07, m["iron_green"])

    # Low brick splash walls with limestone coping (leaving z = -2.56 .. -0.24 wide open!)
    for za_w, zb_w in ((-7.70, -2.70), (-0.10, 7.30)):
        mid_z, len_z = (za_w + zb_w) * 0.5, zb_w - za_w
        b.box((xw, 0.44, mid_z), (0.24, 0.80, len_z), m["brick_depot"], solid=True)
        b.box((xw, 0.88, mid_z), (0.30, 0.08, len_z + 0.04), m["limestone"], solid=True)

    # Glazed upper wind-shield panels in two exposed bays (z = -7.70..-5.34 and z = +3.34..+7.30)
    for za_g, zb_g in ((-7.68, -5.36), (3.36, 5.24), (5.56, 7.28)):
        mid_g, len_g = (za_g + zb_g) * 0.5, zb_g - za_g
        b.box((xw, 1.82, mid_g), (0.06, 1.72, len_g), m["glass"], solid=True)
        b.box((xw, 2.70, mid_g), (0.10, 0.08, len_g), m["iron_green"])

    # --- 3. Open East (+X) Taxi-Lane Iron Colonnade & Flared Waiting Alcove (+3.20 .. +7.60) ---
    xe_walk = 1.44
    for zp_e in (-7.84, -5.20, -2.56, 0.08, 3.04):
        b.box((xe_walk, 0.28, zp_e), (0.32, 0.48, 0.32), m["limestone"], solid=True)
        b.box((xe_walk, (0.48 + h_eave) * 0.5, zp_e), (0.15, h_eave - 0.48, 0.15), m["iron_green"], solid=True)
        b.beam((xe_walk, h_eave - 0.48, zp_e), (xe_walk - 0.44, h_eave - 0.08, zp_e), 0.07, 0.07, m["iron_green"])

    # Flared front-east waiting pavilion alcove (x = +1.44 .. +2.90, z = +3.20 .. +7.44):
    # Brick-and-glass east windbreak wall at xe_pav = +2.88 and short south-east return wall, leaving
    # wide 3.15 m open front portal (x = -1.70 .. +1.45) at z = +7.60 for taxis & buses!
    xe_pav = 2.88
    for zp_p in (3.28, 5.36, 7.44):
        b.box((xe_pav, 0.32, zp_p), (0.34, 0.56, 0.34), m["limestone"], solid=True)
        b.box((xe_pav, (0.56 + h_eave) * 0.5, zp_p), (0.15, h_eave - 0.56, 0.15), m["iron_green"], solid=True)

    b.box((xe_pav, 0.44, 5.36), (0.24, 0.80, 3.84), m["brick_depot"], solid=True)
    b.box((xe_pav, 0.88, 5.36), (0.30, 0.08, 3.90), m["limestone"], solid=True)
    for za_pg, zb_pg in ((3.44, 5.20), (5.52, 7.28)):
        b.box((xe_pav, 1.82, (za_pg + zb_pg) * 0.5), (0.06, 1.72, zb_pg - za_pg), m["glass"], solid=True)
        b.box((xe_pav, 2.70, (za_pg + zb_pg) * 0.5), (0.10, 0.08, zb_pg - za_pg), m["iron_green"])

    # Short return wall at z = 3.28 closing back of flared east waiting pocket (x = +1.44 .. +2.88)
    b.box((2.16, 0.44, 3.28), (1.20, 0.80, 0.24), m["brick_depot"], solid=True)
    b.box((2.16, 0.88, 3.28), (1.24, 0.08, 0.30), m["limestone"], solid=True)
    b.box((2.16, 1.82, 3.28), (1.16, 1.72, 0.06), m["glass"], solid=True)

    # Oak station waiting bench inside flared east waiting pocket (x = +2.38, z = +5.36) + timetable board!
    b.box((2.38, FLOOR_Y + 0.43, 5.36), (0.46, 0.06, 2.60), m["timber_oak"], solid=True)
    b.box((2.64, FLOOR_Y + 0.72, 5.36), (0.06, 0.48, 2.60), m["timber_oak"], solid=True)
    for lz_b in (4.30, 6.42):
        b.box((2.38, FLOOR_Y + 0.22, lz_b), (0.42, 0.40, 0.10), m["iron_green"], solid=True)

    # Departure timetable & taxi-call sign_panel mounted inside waiting alcove + round depot bracket clock!
    b.box((2.16, 1.72, 3.36), (0.96, 0.76, 0.06), m["iron_green"])
    b.box((2.16, 1.72, 3.40), (0.82, 0.62, 0.03), m["sign_panel"])

    # Projecting double-sided brass & iron depot clock forward (+Z) off front-east corner post (+2.88, z = +7.96)
    b.beam((2.88, 2.70, 7.44), (2.88, 2.70, 8.04), 0.07, 0.07, m["iron_green"])
    b.beam((2.88, 2.36, 7.44), (2.88, 2.68, 7.90), 0.05, 0.05, m["iron_green"])
    b.seen.disc(bl((2.88, 2.42, 7.98)), 0.28, 0.12, m["brass"], axis="x", sides=12)
    b.seen.disc(bl((2.88, 2.42, 7.98)), 0.22, 0.15, m["clock_face"], axis="x", sides=12)

    # --- 4. Overhead Iron Tie Beams, Dark-Slate Gable Canopy Roofs, Portal Signs & Globe Lamps ---
    # Structural iron eaves plates & cross-ties
    b.box((xw, h_eave, -0.20), (0.18, 0.16, 15.60), m["iron_green"], solid=True)
    b.box((xe_walk, h_eave, -2.40), (0.18, 0.16, 11.20), m["iron_green"], solid=True)
    b.box((xe_pav, h_eave, 5.36), (0.18, 0.16, 4.40), m["iron_green"], solid=True)
    for zt_tie in (-7.84, -5.20, -2.56, 0.08, 3.04):
        b.box((-0.20, h_eave, zt_tie), (3.40, 0.14, 0.14), m["iron_green"])
    for zt_pav in (3.28, 5.36, 7.44):
        b.box((0.52, h_eave, zt_pav), (4.86, 0.14, 0.14), m["iron_green"])

    # Main walkway dark-slate gable canopy (z = -8.25 .. +3.30, x = -2.28 .. +1.88, rise 0.92 m)
    b.gable((-0.20, h_eave + 0.08, -2.48), (4.16, 11.56), 0.92, m["slate_roof"], ridge="z", ends=m["iron_green"])
    # Wider front drop-off pavilion gable canopy (z = +3.10 .. +7.85, x = -2.28 .. +3.32, rise 1.16 m)
    b.gable((0.52, h_eave + 0.08, 5.48), (5.60, 4.76), 1.16, m["slate_roof"], ridge="z", ends=m["iron_green"])

    # Blank destination / TRAINS & TAXIS sign_panel boards over both +Z taxi portal and -Z platform portal!
    b.box((0.52, h_eave + 0.42, 7.90), (3.10, 0.44, 0.08), m["brass"])
    b.box((0.52, h_eave + 0.42, 7.95), (2.92, 0.30, 0.03), m["sign_panel"])
    b.box((-0.20, h_eave + 0.36, -8.30), (2.50, 0.40, 0.08), m["brass"])
    b.box((-0.20, h_eave + 0.36, -8.35), (2.32, 0.28, 0.03), m["sign_panel"])

    # Warm hanging station globe lamps down the covered walk & waiting pavilion
    for lx_l, lz_l in ((-0.20, -6.50), (-0.20, -3.85), (-0.20, -1.20), (-0.20, 1.55), (0.45, 5.40)):
        b.box((lx_l, h_eave - 0.14, lz_l), (0.05, 0.36, 0.05), m["brass"])
        b.seen.disc(bl((lx_l, h_eave - 0.36, lz_l)), 0.16, 0.20, m["bulb_warm"], axis="z", sides=10)

    # Round dark-green station litter bin beside platform end post (+1.10, z = -7.30, no dumpsters!)
    b.seen.disc(bl((1.08, FLOOR_Y + 0.38, -7.25)), 0.22, 0.72, m["iron_green"], axis="z", sides=10)
    b.seen.disc(bl((1.08, FLOOR_Y + 0.76, -7.25)), 0.24, 0.06, m["brass"], axis="z", sides=10)
    b.box((1.08, FLOOR_Y + 0.38, -7.25), (0.28, 0.70, 0.28), m["iron_green"], solid=True, seen=False)

    notes = (
        "Oxgate Union Station north car park covered passenger walkway and taxi drop-off shelter "
        "(oxgate_station_walk, asymmetrical 6.1 x 16.3 m footprint, +Z taxi and bus turning loop front, "
        "-Z station platform): step-free 15.8 m brick-paved promenade with yellow tactile warning strips, "
        "west car-park brick-and-limestone splash wall with glazed windscreens and 2.20 m mid-walk entry "
        "gap, open east cast-iron colonnade, and a flared front-east enclosed glass waiting alcove with "
        "oak bench, timetable sign_panel, and projecting brass depot bracket clock under a dark-slate "
        "gable canopy roof with warm hanging globe lamps and portal sign_panel headers. Solid collider: "
        "solid-colonly."
    )
    record = oc.export("oxgate_station_walk", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_station_walk", record["size_m"])
    return record


if __name__ == "__main__":
    build()
