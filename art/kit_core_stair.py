"""Playtest Kit (2/6, <= 500 tris, 1 part `kit_core_stair`):
Stackable concrete stairwell core flight (`kit_core_stair`) for The Branches riverwalk-to-parking core.

Dimensions (ADA 2010 §504 / IBC §1011 compliant, made to stack 2 flights per 3.50 m storey):
  - Total vertical rise: 1.75 m (y = 0.00 ground to y = 1.75 m top of head landing).
  - 10 risers x 0.175 m (6.89 in <= 7.0 in max); 9 treads x 0.280 m (11.02 in >= 11.0 in min).
  - Horizontal stair run: 2.52 m (z = +1.86 foot riser to z = -0.66 top riser).
  - Head landing: 1.20 m long (z = -0.66..-1.86) x 1.28 m wide (1.20 m clear between handrails),
    slab thickness 0.22 m (y = 1.53..1.75 m).
  - Bilateral tubular steel handrails with tops strictly 0.90 m (35.4 in, within 34-38 in)
    vertically above every step nosing and continuing level across the 1.20 m head landing.
  - Origin at ground center (0, 0, 0); +Z faces the foot of the flight.

Run with:  python3 art/build.py kit_core_stair
Writes mods/base/models/kit_core_stair.glb and art/data/kit_core_stair.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "concrete": "#9d9b93",      # cast-in-place precast concrete steps, waist slab & landing
    "stringer": "#7c7b75",      # darker concrete/steel side stringer curbs & underside soffit
    "nosing": "#d4a828",        # high-visibility safety-yellow abrasive top & bottom nosing strips
    "post": "#32383f",          # dark charcoal coated steel handrail stanchions
    "rail": "#aeb6bc",          # galvanized steel top handrail & mid guard bar
}

RISERS = 10
RISER_H = 0.175      # 6.89 in (<= 7.0 in max); 10 x 0.175 = 1.750 m exact half-storey
TREAD_D = 0.280      # 11.02 in (>= 11.0 in min); 9 x 0.280 = 2.520 m horizontal run
STAIR_W = 1.28       # 1.20 m clear walk width between handrails at x = +/-0.61
LAND_L = 1.20        # head landing length == 1.20 m clear stair width
Z_FOOT = 1.86        # z of bottom riser face (+Z foot approach)
Z_TOP = Z_FOOT - (RISERS - 1) * TREAD_D   # -0.66 m (top riser onto landing)
Z_BACK = Z_TOP - LAND_L                   # -1.86 m (rear edge of head landing)
LAND_Y = RISERS * RISER_H                 # 1.75 m exact
RAIL_TOP_OVER_NOSE = 0.90                 # 35.4 in (strictly inside 34-38 in)


def box(part, c, s, mat):
    part.box(bl(c), (s[0], s[2], s[1]), mat)


def beam(part, a, b, w, h, mat):
    part.beam(bl(a), bl(b), w, h, mat)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.40 if role in ("rail", "nosing") else (0.55 if role == "post" else 0.90))
         for role, c in COLOURS.items()}

    p = oc.Part("kit_core_stair", origin=bl((0.0, 0.0, 0.0)))

    # --- 1. Solid Concrete Steps (9 treads, crisp & flush atop the sloped waist soffit slab) ---
    for i in range(RISERS - 1):
        y_top = (i + 1) * RISER_H
        z_front = Z_FOOT - i * TREAD_D
        step_h = RISER_H
        step_d = TREAD_D
        yc = y_top - step_h * 0.5
        zc = z_front - step_d * 0.5
        box(p, (0.0, yc, zc), (STAIR_W, step_h, step_d), m["concrete"])

    # --- 2. Sloped Structural Concrete Waist/Soffit Carriage & Head Landing ---
    # Throat line (step inner corners) runs (Z_FOOT - TREAD_D, RISER_H) -> (Z_TOP, LAND_Y - RISER_H).
    # Centering a 0.18 m waist beam 0.112 m vertically below throat puts its top flush with inner
    # corners (zero tread clipping) and its bottom cleanly below every step's rear edge (smooth soffit).
    beam(p, (0.0, 0.08, Z_FOOT - 0.18), (0.0, LAND_Y - 0.285, Z_TOP - 0.02), STAIR_W, 0.18, m["stringer"])
    # Head landing slab: 1.20 m long (z = -0.66..-1.86) x 1.28 m wide, top strictly at y = 1.75 m.
    box(p, (0.0, LAND_Y - 0.11, (Z_TOP + Z_BACK) * 0.5), (STAIR_W, 0.22, LAND_L), m["concrete"])

    # High-contrast safety nosing bands on bottom step (step 1) & top landing edge (riser 10).
    box(p, (0.0, RISER_H - 0.015, Z_FOOT - 0.025), (STAIR_W - 0.08, 0.032, 0.05), m["nosing"])
    box(p, (0.0, LAND_Y - 0.015, Z_TOP - 0.025), (STAIR_W - 0.08, 0.032, 0.05), m["nosing"])

    # --- 3. Bilateral Steel Handrails (top strictly 0.90 m / 35.4 in above every nosing) ---
    # Nosing line passes through (Z_FOOT, RISER_H) = (+1.86, 0.175) and (Z_TOP, LAND_Y) = (-0.66, 1.750).
    # Top of 0.044 m rail is at y_nose + 0.90 m => center is at y_nose + 0.90 - 0.022 = y_nose + 0.878 m.
    RAIL_R = 0.044
    MID_OFF = 0.45
    for sx in (-1.0, 1.0):
        rx = sx * 0.615
        # Sloped top handrail (meets front post cleanly at Z_FOOT - 0.06 and top post at Z_TOP - 0.04).
        slope = RISER_H / TREAD_D
        z_p0 = Z_FOOT - 0.06
        z_p2 = Z_TOP - 0.04
        z_p3 = Z_BACK + 0.05
        y_foot_rail = RISER_H + (Z_FOOT - z_p0) * slope + RAIL_TOP_OVER_NOSE - RAIL_R * 0.5
        y_top_rail = LAND_Y + RAIL_TOP_OVER_NOSE - RAIL_R * 0.5
        beam(p, (rx, y_foot_rail, z_p0), (rx, y_top_rail, z_p2), RAIL_R, RAIL_R, m["rail"])
        # Level landing top handrail (z_p2 .. z_p3).
        beam(p, (rx, y_top_rail, z_p2), (rx, y_top_rail, z_p3), RAIL_R, RAIL_R, m["rail"])

        # Sloped & level mid guard bar (0.45 m below top rail, flush between posts).
        beam(p, (rx, y_foot_rail - MID_OFF, z_p0), (rx, y_top_rail - MID_OFF, z_p2), 0.034, 0.034, m["rail"])
        beam(p, (rx, y_top_rail - MID_OFF, z_p2), (rx, y_top_rail - MID_OFF, z_p3), 0.034, 0.034, m["rail"])

        # Four vertical steel stanchion posts seated cleanly on concrete edges.
        posts = [
            (z_p0, RISER_H, y_foot_rail),
            (0.60, RISER_H + (Z_FOOT - 0.60) * slope, y_foot_rail + (z_p0 - 0.60) * slope),
            (z_p2, LAND_Y, y_top_rail),
            (z_p3, LAND_Y, y_top_rail),
        ]
        for pz, y0, y1 in posts:
            h = y1 - y0
            box(p, (rx, y0 + h * 0.5, pz), (0.044, h, 0.044), m["post"])

    notes = (
        "Playtest Kit (2/6): Stackable concrete stair-core flight (`kit_core_stair`, 1.28 x 3.72 x 2.65 m, "
        "+Z foot approach, 1 part, <= 500 tris). Rises 1.75 m (half of a 3.50 m storey) on 10 risers of "
        "0.175 m (6.89 in <= 7 in) and 9 treads of 0.280 m (11.02 in >= 11 in), with a 1.20 m head landing "
        "matching the 1.20 m clear stair width and bilateral steel handrails with tops 0.90 m (35.4 in, "
        "inside 34-38 in) over every nosing."
    )
    record = oc.export("kit_core_stair", [p], notes=notes)
    oc.preview("kit_core_stair", record["size_m"],
               shots=(("front", 42, 20), ("back", 222, 20)),
               middle=bl((0.0, 1.32, 0.0)))


if __name__ == "__main__":
    build()
