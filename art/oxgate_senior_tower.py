"""Oxgate Tall Building (Item 552): 1972 Housing Authority Senior Apartments Slab
(`oxgate_senior_tower`, 11-storey 50.0 x 16.0 m brick-and-concrete slab, height 38.6 m to roof
penthouse — the tallest plain thing in town; overall 50.6 x 29.4 m inside a 78 x 40 m downtown lot).

Run with:  python3 art/build.py oxgate_senior_tower
Writes mods/base/models/oxgate_senior_tower.glb and art/data/oxgate_senior_tower.json.

Origin at ground centre, main street +Z.
  * Eleven storeys (ground lobby + 10 residential floors, each 3.10 m) of plain 1972 buff housing
    brick divided by stark continuous exposed precast concrete floor bands.
  * Honest housing-authority flat rhythm: 8 apartments per long face x 10 upper floors, each flat
    with ONE aluminum-framed double window and ONE small projecting precast concrete balcony.
  * Single-storey glazed Common Room wing projecting forward on +Z (32.0 x 8.0 m, z = +6.0..+14.0)
    with step-free grade-level main entrance at (0.00, 0.04, +14.00) (2.20 x 2.40 m clear opening),
    covered by a wide 1972 precast concrete Canopied Drop-Off portico (11.8 m clear span x 3.60 m
    clear height — Borg 220 & shuttle van clear) and blank fascia `sign_panel` (5.40 x 0.62 m).
  * Solid collider: `solid-colonly`.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_70s": "#9a826a",
    "brick_dark": "#7d6854",
    "concrete_band": "#bab6ad",
    "concrete_dark": "#8c8880",
    "concrete_walk": "#b4b0a6",
    "glass": "#253640",
    "shade_warm": "#d9d1bf",
    "aluminum": "#a4acb3",
    "steel_dark": "#353a3f",
    "roof": "#3d4146",
    "sign_panel": "#ece6d8",
    "terrazzo": "#dad4c7",
    "plaster": "#ece7dc",
    "wood_oak": "#865d38",
    "lamp_warm": "#f5e3ba",
}

W, E = -25.00, 25.00          # 50.00 m long slab
SLAB_N, SLAB_S = -10.00, 6.00 # 16.00 m deep slab
CR_W, CR_E = -16.00, 16.00    # 32.00 m wide single-storey common room
CR_S = 14.00                  # Common room front (+6.0..+14.0 = 8.0 m deep)
CANOPY_S = 19.20              # Drop-off canopy projection (+14.0..+19.2 = 5.2 m deep)

FLOOR_Y = 0.04                # Step-free grade-level ground floor for seniors!
STOREY = 3.10
N_FLOORS = 11
ROOF_Y = FLOOR_Y + N_FLOORS * STOREY  # 34.14 m
PARAPET_Y = 35.10
CR_ROOF_Y = 2.86              # Common room roof sits below Floor 2 (y = 3.14 m) so all 8 south F2 balconies sit clear
T = 0.38


def _flat_bay(b, m, cx, z_face, sgn, fy, shade=0.0):
    """One 1972 senior flat module (6.0 m wide): ONE window + ONE small projecting concrete balcony."""
    # Aluminum-framed apartment window on left half of bay (cx - 1.35)
    wx = cx - 1.35 * sgn
    wy = fy + 1.65
    b.box((wx, wy, z_face + sgn * 0.02), (2.10, 1.48, 0.06), m["glass"])
    if shade > 0.05:
        sh = 1.44 * shade
        b.box((wx, fy + 2.38 - sh / 2.0, z_face - sgn * 0.03), (2.02, sh, 0.04), m["shade_warm"])
    b.box((wx, wy, z_face + sgn * 0.05), (0.07, 1.48, 0.05), m["aluminum"])
    b.box((wx, fy + 0.88, z_face + sgn * 0.07), (2.18, 0.09, 0.14), m["concrete_band"])

    # Small projecting precast concrete balcony on right half of bay (cx + 1.35, 2.20 m wide x 1.15 m deep)
    bx = cx + 1.35 * sgn
    bd = 1.15
    bz_mid = z_face + sgn * (bd / 2.0)
    # Sliding glass balcony door
    b.box((bx, fy + 1.25, z_face + sgn * 0.02), (1.76, 2.22, 0.06), m["glass"])
    b.box((bx, fy + 1.25, z_face + sgn * 0.05), (0.07, 2.22, 0.05), m["aluminum"])
    # Balcony floor slab + solid 1972 precast concrete parapet rail (1.00 m tall)
    b.box((bx, fy + 0.09, bz_mid), (2.26, 0.18, bd), m["concrete_band"])
    b.box((bx, fy + 0.58, z_face + sgn * (bd - 0.07)), (2.26, 0.88, 0.12), m["concrete_band"])
    b.box((bx, fy + 1.05, z_face + sgn * (bd - 0.07)), (2.28, 0.06, 0.14), m["steel_dark"])
    for sx in (-1.07, 1.07):
        b.box((bx + sx, fy + 0.58, bz_mid), (0.12, 0.88, bd), m["concrete_band"])


def build():
    oc.reset()
    shiny = ("glass", "aluminum", "terrazzo", "lamp_warm")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_senior_tower")
    b.first = m["brick_70s"]

    # --- 1. Concrete Foundation & Grade-Level Ground Floor (-0.25..+0.04 m) ---
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, (SLAB_N + SLAB_S) / 2.0),
          (E - W + 0.20, FLOOR_Y + 0.25, SLAB_S - SLAB_N + 0.20), m["concrete_dark"], solid=True)
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, (SLAB_S + CR_S) / 2.0),
          (CR_E - CR_W + 0.20, FLOOR_Y + 0.25, CR_S - SLAB_S + 0.20), m["concrete_dark"], solid=True)
    b.box((0.0, FLOOR_Y + 0.015, (SLAB_S + CR_S) / 2.0), (CR_E - CR_W - 2 * T, 0.03, CR_S - SLAB_S - 2 * T), m["terrazzo"])

    # --- 2. Plain 11-Storey Brick & Concrete Residential Slab (50.0 x 16.0 m, Floors 2..11 solid upper core) ---
    # Upper 10 residential storeys (y = 3.14..ROOF_Y) as one clean solid masonry core
    b.box((0.0, (FLOOR_Y + STOREY + ROOF_Y) / 2.0, (SLAB_N + SLAB_S) / 2.0),
          (E - W, ROOF_Y - (FLOOR_Y + STOREY), SLAB_S - SLAB_N), m["brick_70s"], solid=True)
    # Recessed perimeter brick parapet walls (ROOF_Y..PARAPET_Y) so the dark roof membrane shows cleanly from above
    pt = 0.42
    ph = PARAPET_Y - ROOF_Y
    py_mid = (ROOF_Y + PARAPET_Y) / 2.0
    b.box((0.0, py_mid, SLAB_S - pt / 2.0), (E - W, ph, pt), m["brick_70s"], solid=True)
    b.box((0.0, py_mid, SLAB_N + pt / 2.0), (E - W, ph, pt), m["brick_70s"], solid=True)
    b.box((W + pt / 2.0, py_mid, (SLAB_N + SLAB_S) / 2.0), (pt, ph, SLAB_S - SLAB_N - 2 * pt), m["brick_70s"], solid=True)
    b.box((E - pt / 2.0, py_mid, (SLAB_N + SLAB_S) / 2.0), (pt, ph, SLAB_S - SLAB_N - 2 * pt), m["brick_70s"], solid=True)
    # Ground storey of slab: walkable elevator lobby & back garden exit (x = 0.0, z = -10.0)
    b.wall("x", SLAB_N + T / 2.0, W, E, FLOOR_Y + STOREY, m["brick_70s"],
           gaps=[(0.0, 2.00, FLOOR_Y, FLOOR_Y + 2.35)], thick=T, bottom=FLOOR_Y)
    b.wall("x", SLAB_S - T / 2.0, W, CR_W, FLOOR_Y + STOREY, m["brick_70s"], thick=T, bottom=FLOOR_Y)
    b.wall("x", SLAB_S - T / 2.0, CR_E, E, FLOOR_Y + STOREY, m["brick_70s"], thick=T, bottom=FLOOR_Y)
    # Open passage from Common Room into Ground-Floor Elevator Lobby (4.00 x 2.60 m clear!)
    b.wall("x", SLAB_S - T / 2.0, CR_W, CR_E, FLOOR_Y + STOREY, m["brick_70s"],
           gaps=[(0.0, 4.00, FLOOR_Y, FLOOR_Y + 2.60)], thick=T, bottom=FLOOR_Y)
    b.wall("z", W + T / 2.0, SLAB_N + T, SLAB_S - T, FLOOR_Y + STOREY, m["brick_70s"], thick=T, bottom=FLOOR_Y)
    b.wall("z", E - T / 2.0, SLAB_N + T, SLAB_S - T, FLOOR_Y + STOREY, m["brick_70s"], thick=T, bottom=FLOOR_Y)
    b.box((0.0, FLOOR_Y + 0.015, (SLAB_N + SLAB_S) / 2.0), (E - W - 2 * T, 0.03, SLAB_S - SLAB_N - 2 * T), m["terrazzo"])

    # Stark continuous horizontal precast concrete floor bands at all 11 storeys + perimeter coping!
    for f_i in range(1, N_FLOORS + 1):
        by = FLOOR_Y + f_i * STOREY
        b.box((0.0, by, (SLAB_N + SLAB_S) / 2.0), (E - W + 0.24, 0.34, SLAB_S - SLAB_N + 0.24), m["concrete_band"])
    # Four perimeter concrete coping strips framing the exposed dark roof membrane
    cw = 0.60
    b.box((0.0, PARAPET_Y, SLAB_S - cw / 2.0 + 0.15), (E - W + 0.30, 0.28, cw), m["concrete_band"])
    b.box((0.0, PARAPET_Y, SLAB_N + cw / 2.0 - 0.15), (E - W + 0.30, 0.28, cw), m["concrete_band"])
    b.box((W + cw / 2.0 - 0.15, PARAPET_Y, (SLAB_N + SLAB_S) / 2.0), (cw, 0.28, SLAB_S - SLAB_N + 0.30), m["concrete_band"])
    b.box((E - cw / 2.0 + 0.15, PARAPET_Y, (SLAB_N + SLAB_S) / 2.0), (cw, 0.28, SLAB_S - SLAB_N + 0.30), m["concrete_band"])
    b.box((0.0, ROOF_Y + 0.18, (SLAB_N + SLAB_S) / 2.0), (E - W - 2 * pt, 0.16, SLAB_S - SLAB_N - 2 * pt), m["roof"])

    # 8 flats per long face x 10 upper storeys (Floors 2..11): ONE window + ONE small concrete balcony each!
    bay_xs = [-21.0 + i * 6.0 for i in range(8)]  # -21, -15, -9, -3, +3, +9, +15, +21
    for f_i in range(1, N_FLOORS):
        fy = FLOOR_Y + f_i * STOREY
        for idx, bx in enumerate(bay_xs):
            sh = (0.0, 0.30, 0.55, 0.20)[(idx + f_i) % 4]
            _flat_bay(b, m, bx, SLAB_S, 1, fy, shade=sh)
            _flat_bay(b, m, bx, SLAB_N, -1, fy, shade=sh)
        # Plain stairwell slit windows on West (-25) & East (+25) end walls
        for sx, sgn in ((W, -1), (E, 1)):
            b.box((sx + sgn * 0.03, fy + 1.60, -2.00), (0.06, 1.80, 1.40), m["glass"])
            b.box((sx + sgn * 0.06, fy + 1.60, -2.00), (0.05, 1.80, 0.07), m["aluminum"])

    # Plain 1972 rooftop concrete elevator machine-room penthouse (grounded on ROOF_Y, rises to 38.77 m)
    b.box((0.0, (ROOF_Y + PARAPET_Y + 3.50) / 2.0, -2.00), (13.00, (PARAPET_Y + 3.50) - ROOF_Y, 7.60), m["concrete_dark"], solid=True)
    b.box((0.0, PARAPET_Y + 3.55, -2.00), (13.30, 0.24, 7.90), m["concrete_band"])

    # --- 3. Single-Storey Glazed Common Room Wing (+Z = +6.0..+14.0, 32.0 x 8.0 m, top 3.06 m clear of F2 balconies) ---
    # South front wall with grade-level open 2.20 x 2.40 m main entrance at x = 0.0 + broad lounge glazing
    cr_s_gaps = [
        (0.0, 2.20, FLOOR_Y, FLOOR_Y + 2.40),
        (-9.50, 8.80, FLOOR_Y + 0.55, FLOOR_Y + 2.42),
        (9.50, 8.80, FLOOR_Y + 0.55, FLOOR_Y + 2.42),
    ]
    b.wall("x", CR_S - T / 2.0, CR_W, CR_E, CR_ROOF_Y, m["brick_70s"], gaps=cr_s_gaps, thick=T, bottom=FLOOR_Y)
    b.wall("z", CR_W + T / 2.0, SLAB_S, CR_S - T, CR_ROOF_Y, m["brick_70s"],
           gaps=[(10.00, 4.40, FLOOR_Y + 0.55, FLOOR_Y + 2.42)], thick=T, bottom=FLOOR_Y)
    b.wall("z", CR_E - T / 2.0, SLAB_S, CR_S - T, CR_ROOF_Y, m["brick_70s"],
           gaps=[(10.00, 4.40, FLOOR_Y + 0.55, FLOOR_Y + 2.42)], thick=T, bottom=FLOOR_Y)
    # Common room lounge windows & mullions
    for lx in (-9.50, 9.50):
        b.box((lx, FLOOR_Y + 1.485, CR_S - T / 2.0), (8.80, 1.87, 0.06), m["glass"])
        b.hit((lx, FLOOR_Y + 1.485, CR_S - T / 2.0), (8.80, 1.87, 0.16))
        for mx in (-2.9, 0.0, 2.9):
            b.box((lx + mx, FLOOR_Y + 1.485, CR_S - 0.08), (0.08, 1.88, 0.08), m["aluminum"])
    for sx, sgn in ((CR_W, -1), (CR_E, 1)):
        b.box((sx - sgn * T / 2.0, FLOOR_Y + 1.485, 10.00), (0.06, 1.87, 4.40), m["glass"])
        b.hit((sx - sgn * T / 2.0, FLOOR_Y + 1.485, 10.00), (0.16, 1.87, 4.40))
    # Flat 1972 precast concrete fascia & roof over Common Room (top 3.09 m, cleanly below Floor 2 slab at 3.14 m)
    b.box((0.0, CR_ROOF_Y + 0.02, (SLAB_S + CR_S) / 2.0), (CR_E - CR_W + 0.60, 0.22, CR_S - SLAB_S + 0.60), m["concrete_band"], solid=True)
    b.box((0.0, CR_ROOF_Y + 0.19, (SLAB_S + CR_S) / 2.0), (CR_E - CR_W - 0.40, 0.08, CR_S - SLAB_S - 0.40), m["roof"])
    # Swung-in aluminum entry doors + interior community tables & resident mailboxes (clear of central path!)
    for sx in (-1, 1):
        b.box((sx * 1.05, FLOOR_Y + 1.18, CR_S - T - 0.48), (0.06, 2.34, 0.94), m["aluminum"])
    b.box((-8.50, FLOOR_Y + 0.38, 10.00), (2.40, 0.76, 1.40), m["wood_oak"], solid=True)
    b.box((8.50, FLOOR_Y + 0.38, 10.00), (2.40, 0.76, 1.40), m["wood_oak"], solid=True)
    b.box((5.20, FLOOR_Y + 1.15, 6.45), (3.40, 1.35, 0.42), m["aluminum"], solid=True)

    # --- 4. Canopied Drop-Off Portico at Front Door (+Z = +14.0..+19.2, Borg 220 & shuttle van clear!) ---
    # Raised concrete header over front wall joining canopy to common room (keeps 3.62 m vehicle clearance)
    b.box((0.0, 3.55, CR_S - 0.10), (13.40, 1.18, 0.44), m["concrete_band"], solid=True)
    b.box((0.0, 3.88, (CR_S + CANOPY_S) / 2.0), (13.40, 0.52, CANOPY_S - CR_S), m["concrete_band"], solid=True)
    for px in (-6.20, 6.20):
        b.box((px, 1.82, CANOPY_S - 0.45), (0.56, 3.88, 0.56), m["concrete_dark"], solid=True)
    # Warm soffit light panel & blank concrete-framed `sign_panel` (5.40 x 0.62 m) on canopy front
    b.box((0.0, 3.59, CR_S + 2.40), (3.60, 0.05, 1.80), m["lamp_warm"])
    b.box((0.0, 3.92, CANOPY_S + 0.04), (5.40, 0.62, 0.08), m["sign_panel"])
    # Level concrete entry apron under canopy (step-free!) & small rear garden stoop (-Z = -10.0)
    b.box((0.0, -0.04, CR_S + 1.10), (7.60, 0.14, 2.20), m["concrete_walk"], solid=True)
    b.box((0.0, -0.04, SLAB_N - 1.00), (3.20, 0.14, 2.00), m["concrete_walk"], solid=True)

    notes = (
        "Oxgate Tall Building (Item 552): 1972 Housing Authority Senior Apartments Slab "
        "(`oxgate_senior_tower`, 50.3 x 31.3 m overall, 39.0 m high to elevator penthouse — the "
        "tallest plain thing in town; inside a 78 x 40 m downtown lot; origin at ground centre, main "
        "street +Z). Plain buff 1972 housing brick banded by 11 stark precast concrete floor slabs "
        "with exposed dark roof membrane inside a recessed parapet; 8 flats per long face x 10 upper "
        "floors each with ONE aluminum window and ONE projecting precast concrete balcony (all 8 "
        "south Floor-2 balconies clear above the common room roof). Single-storey glazed Common Room "
        "wing (32 x 8 m, z = +6.0..+14.0) with step-free main entrance at (0.00, 0.04, +14.00) "
        "(2.20 x 2.40 m clear) under a 1972 concrete Drop-Off Canopy (11.8 m clear span x 3.62 m "
        "clear height — Borg 220 & shuttle clear) and blank `sign_panel` (5.40 x 0.62 m). Rear "
        "garden door at (0.00, 0.04, -10.00) (2.00 x 2.35 m clear). Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_senior_tower", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_senior_tower", record["size_m"], shots=(("front", 38, 20), ("back", 218, 20)), middle=bl((0.0, 17.5, 0.0)))


if __name__ == "__main__":
    build()
