"""Oxgate Downtown (Detail Drawing 1, `tools/plan_oxgate_downtown.py` item 12, label `county`):
County Building and Jail (`oxgate_county_building`, exact 78.0 x 35.9 m drawing lot).

Chosen: Built strictly inside the `78.0 x 35.9 m` north half of block `(4, 5)` (`x = -7639..-7561`,
`z = 8061.0..8096.9`), oriented with the 1970s pale precast 3-storey County Office front facing
`+Z` (the builder rotates 180 deg to front Court Street across from the Courthouse Green, keeping
our standard `+Z` main-street convention).
- Front half (+Z): 3-storey 1970s pale precast concrete office block (12.8 m high) with vertical
  precast sun-fin piers, recessed dark bronze glass bands, blank `sign_panel`, and a walkable
  ground-floor public lobby (open 3.4 x 2.8 m front portal, reception counter, seating benches).
- Rear half (-Z): 2-storey dark brick county jail (8.8 m high, shut interior) with narrow vertical
  slit windows, a steel-fenced rooftop exercise yard (basketball hoop & corner guard cage, y =
  8.8..12.2 m), and a patrol-car sally port garage bay on the rear (-Z) alley face (open 4.6 x
  3.8 m outer door revealing a heavy closed steel inner security door 8.0 m inside).

Run with:  python3 art/build.py oxgate_county_building
Writes mods/base/models/oxgate_county_building.glb and art/data/oxgate_county_building.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "precast": "#d8d4c8",
    "precast_shade": "#bcb7aa",
    "brick": "#6d3b32",
    "brick_dark": "#522b24",
    "concrete": "#9c988f",
    "roof": "#42464b",
    "yard_floor": "#7a7c7e",
    "glass": "#25343f",
    "bronze": "#4a3f32",
    "steel": "#454c54",
    "steel_light": "#8e969e",
    "steel_dark": "#262a2e",
    "terrazzo": "#cfc9be",
    "plaster": "#ebe6da",
    "wood": "#735032",
    "door": "#3b4249",
    "sign_panel": "#f0eadc",
    "orange": "#c95b2a",
}

WX, WZ = 76.0, 35.0  # fits cleanly inside 78.0 x 35.9 m drawing rectangle
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.42
FY = 0.08
OFF_H = 12.60
JAIL_H = 8.80


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role in ("glass", "bronze") else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_county_building")
    b.first = m["precast"]

    # --- 1. Front Half (+Z = +0.0..+17.5): 3-Storey 1970s Pale Precast County Office ---
    b.box((0.0, (FY - 0.50) / 2.0, 8.75), (WX, FY + 0.50, 17.50), m["concrete"], solid=True)
    b.box((0.0, FY + 0.02, 8.75), (WX - 2 * T, 0.04, 16.60), m["terrazzo"])

    # Walkable Ground-Floor Office Lobby (y = 0.08..4.40 m) with open +Z portal (3.40 x 2.80 m)
    GF_H = 4.40
    win_xs = (-28.0, -18.0, -9.0, 9.0, 18.0, 28.0)
    s_gaps = [(0.0, 3.40, FY, FY + 2.80)] + [(x, 5.60, 0.90, 3.30) for x in win_xs]
    b.wall("x", S - T / 2.0, W, E, GF_H, m["precast"], gaps=s_gaps, thick=T, bottom=FY)
    for x in win_xs:
        b.box((x, 2.10, S - T / 2.0), (5.60, 2.40, 0.08), m["glass"])
        b.hit((x, 2.10, S - T / 2.0), (5.60, 2.40, 0.18))
    # Front lobby side walls, back wall separating jail, & interior county reception desk + benches
    for xx in (W + T / 2.0, E - T / 2.0):
        b.box((xx, (FY + GF_H) / 2.0, 8.75), (T, GF_H - FY, 17.50), m["precast"], solid=True)
    b.box((0.0, (FY + GF_H) / 2.0, 0.25), (WX, GF_H - FY, 0.50), m["plaster"], solid=True)
    # Swung-open lobby doors, concrete entrance canopy & blank `sign_panel` header
    for sgn in (-1, 1):
        b.box((sgn * 1.62, FY + 1.40, S - T - 0.60), (0.08, 2.76, 1.20), m["bronze"])
    b.box((0.0, 3.65, S + 1.15), (9.60, 0.55, 2.30), m["precast_shade"], solid=True)
    b.box((0.0, 3.68, S + 2.34), (7.60, 0.44, 0.06), m["sign_panel"])
    for cx in (-4.40, 4.40):
        b.box((cx, 1.75, S + 2.00), (0.42, 3.50, 0.42), m["precast_shade"], solid=True)
    # Interior county counter & waiting benches
    b.box((0.0, FY + 0.55, 4.20), (14.0, 1.10, 1.00), m["wood"], solid=True)
    for bx in (-14.0, 14.0):
        b.box((bx, FY + 0.24, 9.50), (4.80, 0.48, 0.70), m["wood"], solid=True)

    # Upper 2 Storeys (2F–3F, y = 4.40..12.60 m): Shut 1970s Precast Shell with Deep Vertical Sun-Fins!
    b.box((0.0, (GF_H + OFF_H) / 2.0, 8.75), (WX, OFF_H - GF_H, 17.50), m["precast"], solid=True)
    b.box((0.0, OFF_H + 0.18, 8.75), (WX - 1.0, 0.36, 16.50), m["roof"], solid=True)
    # Precast roof parapet + mechanical penthouse
    for sz in (0.30, S - 0.30):
        b.box((0.0, OFF_H + 0.55, sz), (WX, 0.90, 0.60), m["precast_shade"])
    for sx in (W + 0.30, E - 0.30):
        b.box((sx, OFF_H + 0.55, 8.75), (0.60, 0.90, 17.50), m["precast_shade"])
    b.box((-20.0, OFF_H + 1.55, 8.50), (12.0, 2.50, 7.00), m["precast_shade"], solid=True)
    # Continuous recessed dark bronze ribbon windows & rhythmic 1970s vertical precast sun-fins on +Z!
    for wy in (6.40, 10.20):
        b.box((0.0, wy, S + 0.06), (WX - 4.0, 1.95, 0.12), m["glass"])
    for fx in range(-36, 37, 4):
        b.box((fx, (GF_H + OFF_H) / 2.0, S + 0.36), (0.48, OFF_H - GF_H + 0.20, 0.72), m["precast"])
    # Blank upper `sign_panel` mounted cleanly proud of precast fins above center entrance
    b.box((0.0, 11.95, S + 0.80), (18.0, 1.35, 0.14), m["sign_panel"])

    # --- 2. Rear Half (-Z = -17.5..0.0): 2-Storey Brick County Jail, Slit Windows, Sally Port & Roof Exercise Yard ---
    # Jail main solid mass split cleanly around the -Z Sally Port garage bay (x = +18.0..+23.4, z = -17.5..-7.5)!
    SP_X = 20.70
    # West & Center brick jail block (x = -38.0..+17.5, z = -17.5..0.0, height 8.80 m)
    b.box((-10.25, JAIL_H / 2.0, -8.75), (55.5, JAIL_H, 17.50), m["brick"], solid=True)
    # East brick jail wing past sally port (x = +23.9..+38.0)
    b.box((30.95, JAIL_H / 2.0, -8.75), (14.1, JAIL_H, 17.50), m["brick"], solid=True)
    # Upper 2nd floor over sally port (x = +17.5..+23.9, y = 4.20..8.80 m) + rear half behind inner gate (z = -8.5..0.0)
    b.box((SP_X, 6.50, -8.75), (6.40, 4.60, 17.50), m["brick"], solid=True)
    b.box((SP_X, 2.10, -4.00), (6.40, 4.20, 8.00), m["brick"], solid=True)
    # Sally Port concrete floor, OPEN outer patrol garage portal (4.8 x 3.9 m at z=-17.5) & VISIBLE CLOSED STEEL INNER DOOR (z=-8.2)!
    b.box((SP_X, 0.04, -12.75), (6.40, 0.16, 9.50), m["concrete"], solid=True)
    b.box((SP_X, 2.05, -8.15), (4.80, 3.90, 0.22), m["steel_dark"], solid=True)  # second security door inside!
    b.box((SP_X, 4.05, N - 0.14), (5.60, 0.34, 0.28), m["steel"])  # rolled-up outer door lintel
    for sx in (SP_X - 2.75, SP_X + 2.75):
        b.box((sx, 0.55, N - 0.35), (0.22, 1.10, 0.22), m["orange"], solid=True)  # sally port guard bollards
    # Narrow vertical jail slit windows (0.28 x 1.50 m!) along -Z, -X, +X brick walls
    for jx in range(-33, 15, 4):
        for jy in (2.60, 6.40):
            b.box((jx, jy, N - 0.08), (0.30, 1.55, 0.16), m["glass"])
            b.box((jx, jy - 0.82, N - 0.12), (0.46, 0.12, 0.22), m["concrete"])
    for jz in (-14.5, -10.5, -6.5, -2.5):
        for jy in (2.60, 6.40):
            b.box((W - 0.08, jy, jz), (0.16, 1.55, 0.30), m["glass"])
            b.box((E + 0.08, jy, jz), (0.16, 1.55, 0.30), m["glass"])

    # --- 3. Fenced Rooftop Exercise Yard Atop the 2-Storey Jail (y = 8.80..12.30 m, x = -30..+16, z = -15.5..-2.0)! ---
    YX0, YX1 = -30.0, 16.0
    YZ0, YZ1 = -15.5, -2.0
    b.box(((YX0 + YX1) / 2.0, JAIL_H + 0.10, (YZ0 + YZ1) / 2.0), (YX1 - YX0, 0.20, YZ1 - YZ0), m["yard_floor"], solid=True)
    # Heavy perimeter security fence posts & top/mid horizontal steel rails + angled anti-climb overhang (>= 0.08 m)
    F_TOP = JAIL_H + 3.40
    for fx in range(-30, 17, 4):
        for fz in (YZ0, YZ1):
            b.box((fx, JAIL_H + 1.70, fz), (0.12, 3.40, 0.12), m["steel_light"])
    for fz in (-15.5, -12.0, -8.5, -5.0, -2.0):
        for fx in (YX0, YX1):
            b.box((fx, JAIL_H + 1.70, fz), (0.12, 3.40, 0.12), m["steel_light"])
    for fy in (JAIL_H + 1.10, JAIL_H + 2.25, F_TOP):
        b.box(((YX0 + YX1) / 2.0, fy, YZ0), (YX1 - YX0, 0.09, 0.09), m["steel_light"])
        b.box(((YX0 + YX1) / 2.0, fy, YZ1), (YX1 - YX0, 0.09, 0.09), m["steel_light"])
        b.box((YX0, fy, (YZ0 + YZ1) / 2.0), (0.09, 0.09, YZ1 - YZ0), m["steel_light"])
        b.box((YX1, fy, (YZ0 + YZ1) / 2.0), (0.09, 0.09, YZ1 - YZ0), m["steel_light"])
    # Basketball hoop on rooftop yard (reads unmistakably as a jail rec yard from 105 m above!)
    b.box((-27.5, JAIL_H + 1.65, -8.75), (0.18, 3.30, 0.18), m["steel_dark"])
    b.box((-26.8, JAIL_H + 3.15, -8.75), (0.10, 1.10, 1.65), m["precast"])
    b.box((-26.35, JAIL_H + 2.85, -8.75), (0.55, 0.08, 0.55), m["orange"])

    notes = (
        "Oxgate Downtown: County Building & Jail (`oxgate_county_building`, fits exact 78.0 x 35.9 m "
        "lot in `tools/plan_oxgate_downtown.py` item 12 label `county`, main office front +Z). "
        "3-storey 1970s pale precast concrete office block (12.6 m) with vertical sun-fin piers, "
        "walkable public ground-floor lobby (open 3.4 x 2.8 m portal) & blank `sign_panel`; 2-storey "
        "dark brick county jail behind (-Z, shut) with narrow vertical slit windows, steel-fenced "
        "rooftop exercise yard with basketball hoop, and rear patrol-car sally port showing a closed "
        "inner steel security door inside the open garage bay. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_county_building", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_county_building", record["size_m"], shots=(("front", 32, 18), ("back", 212, 20)), middle=bl((0.0, 7.0, 0.0)))


if __name__ == "__main__":
    build()
