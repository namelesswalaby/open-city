"""Standing List Round 24 (4/4, Oxgate): 1968 Strip 4-Bay Coin Car Wash (`oxgate_car_wash`).

Design sheet: `staging/gemini/design_oxgate_car_wash.md`.
Canonical lore (`docs/towns/oxgate.md:74, 80`): Postwar Midwest highway-strip 4-bay self-serve
coin car wash & vacuum island — four unobstructed drive-through bays (4.05 m wide x 3.45 m high
clear) with glazed ceramic-block divider walls, yellow bumper bollards, central floor trench
drains, overhead chrome wash booms, wall-mounted coin-selector boxes & fluorescent bay lights;
west mechanical/boiler bay with recessed bill-changer/vending alcove & 6.85 m Googie highway
pylon sign (`sign_panel`); sweeping cantilevered aqua-and-coral canopy with blank +Z/-Z fascia
`sign_panel`s; and an east concrete-curbed dual stainless coin-vacuum island.

Key dimensions:
  - Overall: ~24.60 m wide (x = -12.30..+12.30 m) x 11.40 m deep (z = -5.60..+5.80 m)
    x 6.85 m tall to front-west Googie highway pylon sign.
  - Canopy & wash structure: x = -11.80..+9.60 m, z = -5.10..+5.10 m, clear drive height 3.45 m.
  - East vacuum island: x = +10.60..+12.10 m, z = -3.60..+3.60 m (dual stainless coin vacuums).
  - Two parts: `oxgate_car_wash` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_car_wash
Check:     python3 tools/model_holes.py oxgate_car_wash
Writes mods/base/models/oxgate_car_wash.glb and art/data/oxgate_car_wash.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "block_cream": "#e5dfd0",    # glazed cream ceramic-block bay partitions & mechanical room
    "aqua": "#1f8f9b",           # bright 1968 car-wash aqua canopy fascia & tile racing stripe
    "coral": "#d64e39",          # retro coral-red speed trim, pylon cabinet, selectors & vac domes
    "yellow": "#e0b02c",         # high-visibility safety crash bollards & towel vendor trim
    "chrome": "#c4cbd0",         # overhead wash booms, stainless coin vacuums, pylon posts & changer
    "concrete": "#9c9a92",       # brushed concrete drive-through wash slab & vacuum island curb
    "drain_grate": "#353a40",    # recessed dark steel bay trench drain grates
    "roof": "#606469",           # flat built-up commercial canopy roof membrane
    "steel": "#2e3338",          # vacuum hoses, rear mechanical door, trash bins & lamp mast
    "lamp": "#fbf0be",           # bright waterproof bay fluorescent lights & island lot lamp
    "sign_panel": "#f5f1e6",     # blank Googie pylon & +Z/-Z cantilevered canopy fascia boards
}

MECH_X0, MECH_X1 = -11.40, -8.20  # 3.20 m west mechanical/boiler room
BAY_W = 4.35                      # 4 bays of 4.35 m c/c -> x = -8.20..+9.20 m (4.05 m clear!)
BAY_X1 = MECH_X1 + 4 * BAY_W      # +9.20 m
Z_WALL = 4.20                     # divider walls run z = -4.20..+4.20 m (8.40 m long)
H_CLEAR = 3.50                    # 3.50 m clear drive-through headroom under canopy soffit
H_ROOF = 4.55                     # top of aqua canopy fascia


def add_vacuum_station(b, cx, cz, m):
    """Gleaming stainless-steel coin car-wash vacuum station with coral dome & hanging hose."""
    # Cylindrical-look octagonal/square stainless pedestal body + coral dome top
    b.box((cx, 0.84, cz), (0.64, 1.32, 0.64), m["chrome"])
    b.box((cx, 1.56, cz), (0.68, 0.22, 0.68), m["coral"])
    b.box((cx, 1.04, cz + 0.33), (0.28, 0.42, 0.05), m["aqua"])    # coin slot plate
    # Curved overhead vacuum hose boom & hanging dark hose + steel waste bin beside it
    b.box((cx, 2.02, cz), (0.07, 0.72, 0.07), m["chrome"])
    b.box((cx - 0.34, 2.34, cz), (0.72, 0.07, 0.07), m["chrome"])
    b.box((cx - 0.64, 1.54, cz), (0.07, 1.56, 0.07), m["steel"])   # flexible black vacuum hose drop
    b.box((cx, 0.56, cz + 0.84), (0.52, 0.76, 0.52), m["steel"])   # island trash receptacle
    b.hit((cx, 0.90, cz + 0.24), (0.80, 1.80, 1.52))


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        if role in ("lamp", "chrome"):
            rough = 0.20
        elif role in ("aqua", "coral", "yellow", "sign_panel"):
            rough = 0.40
        else:
            rough = 0.84
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("oxgate_car_wash", solid_name="solid-colonly")
    b.first = m["block_cream"]

    # --- 1. Full Drive-Through Brushed Concrete Forecourt Slab ---
    b.box((0.20, 0.02, 0.0), (24.40, 0.04, 10.80), m["concrete"])
    b.hit((0.20, 0.02, 0.0), (24.40, 0.04, 10.80))

    # --- 2. West Mechanical / Boiler Bay & Recessed Front Bill-Changer / Vending Alcove ---
    MC_X = (MECH_X0 + MECH_X1) * 0.5  # -9.80 m
    # Solid rear/main mechanical room box (z = -4.20..+3.30 m) leaving a 0.90 m deep +Z vending alcove!
    b.box((MC_X, H_CLEAR * 0.5, -0.45), (MECH_X1 - MECH_X0, H_CLEAR, 7.50), m["block_cream"])
    # Side cheeks of front vending alcove (z = +3.30..+4.20 m)
    for sx in (MECH_X0 + 0.16, MECH_X1 - 0.16):
        b.box((sx, H_CLEAR * 0.5, 3.75), (0.32, H_CLEAR, 0.90), m["block_cream"])
    # Aqua glazed ceramic racing stripe wrapping the west mechanical bay wall
    b.box((MECH_X0 - 0.02, 1.80, 0.0), (0.06, 0.52, Z_WALL * 2.0), m["aqua"])
    b.box((MECH_X0 - 0.02, 2.16, 0.0), (0.06, 0.14, Z_WALL * 2.0), m["coral"])
    # Recessed +Z bill-changer & vending dispensers inside alcove (z = +3.55 m)
    b.box((-10.55, 1.24, 3.55), (0.76, 1.48, 0.44), m["chrome"])   # stainless dollar-bill coin changer
    b.box((-9.70, 1.20, 3.55), (0.64, 1.38, 0.44), m["coral"])     # towel & armor-all vending machine
    b.box((-8.95, 1.20, 3.55), (0.60, 1.38, 0.44), m["yellow"])    # air-freshener & wax dispenser
    b.box((MC_X, 3.36, 3.78), (2.40, 0.08, 0.36), m["lamp"])       # bright alcove ceiling light
    # Closed rear steel boiler-room door (-Z)
    b.box((MC_X, 1.12, -Z_WALL - 0.03), (1.10, 2.18, 0.06), m["steel"])
    b.hit((MC_X, H_CLEAR * 0.5, 0.0), (MECH_X1 - MECH_X0, H_CLEAR, Z_WALL * 2.0))

    # --- 3. Five Glazed Ceramic-Block Bay Divider Walls, Yellow Bollards & 4 Drive-Through Bays ---
    # Wall X stations: -8.20 (mech east wall), -3.85, +0.50, +4.85, +9.20 m
    DIV_XS = [MECH_X1 + i * BAY_W for i in range(5)]
    for idx, dx in enumerate(DIV_XS):
        if idx > 0:
            # Glazed cream ceramic-block bay divider wall (0.30 m thick, z = -4.20..+4.20 m)
            b.box((dx, H_CLEAR * 0.5, 0.0), (0.30, H_CLEAR, Z_WALL * 2.0), m["block_cream"])
            # Signature mid-century aqua ceramic splash tile band along both sides of divider wall!
            b.box((dx, 1.65, 0.0), (0.34, 0.44, Z_WALL * 2.0 - 0.06), m["aqua"])
            b.hit((dx, H_CLEAR * 0.5, 0.0), (0.34, H_CLEAR, Z_WALL * 2.0))
        # High-visibility yellow safety crash bollards guarding +Z and -Z noses of every divider wall
        for bz in (-Z_WALL - 0.36, Z_WALL + 0.36):
            b.box((dx, 0.56, bz), (0.20, 1.08, 0.20), m["yellow"])
            b.box((dx, 0.94, bz), (0.22, 0.14, 0.22), m["coral"])
            b.hit((dx, 0.56, bz), (0.24, 1.12, 0.24))

    # Equip all 4 unobstructed drive-through wash bays (clear 4.05 m wide x 3.45 m tall!)
    for bay_i in range(4):
        bx_c = DIV_XS[bay_i] + BAY_W * 0.5
        bx_left = DIV_XS[bay_i] + 0.16
        # Central dark-steel grated trench wash drain running front-to-back (3.4 cm solid flush to 8 mm proud)
        b.box((bx_c, 0.025, 0.0), (0.48, 0.034, 6.80), m["drain_grate"])
        # Overhead swinging chrome high-pressure wash boom (mounted high at y = 3.24 m — clear of trucks!)
        b.box((bx_c, H_CLEAR - 0.14, 0.0), (0.18, 0.22, 0.18), m["chrome"])
        b.box((bx_c + 0.55, H_CLEAR - 0.24, 0.10), (1.35, 0.07, 0.07), m["chrome"])
        # Waterproof bright fluorescent ceiling bay light strips (two per bay)
        for lz in (-2.20, 2.20):
            b.box((bx_c, H_CLEAR - 0.08, lz), (0.46, 0.08, 1.60), m["chrome"])
            b.box((bx_c, H_CLEAR - 0.12, lz), (0.36, 0.05, 1.50), m["lamp"])
        # Wall-mounted coral-and-chrome coin-operated wash-selector meter box & spray-wand holster
        b.box((bx_left + 0.09, 1.42, 0.45), (0.18, 0.56, 0.46), m["coral"])
        b.box((bx_left + 0.18, 1.42, 0.45), (0.04, 0.36, 0.30), m["chrome"])
        b.box((bx_left + 0.08, 1.15, -0.35), (0.14, 0.84, 0.14), m["chrome"])  # spray-wand holster tube

    # --- 4. Sweeping Cantilevered Aqua-and-Coral Canopy Roof & Blank +Z/-Z Fascia Signboards ---
    CAN_X0, CAN_X1 = MECH_X0 - 0.45, BAY_X1 + 0.45   # -11.85..+9.65 m (21.50 m long canopy!)
    CAN_XC = (CAN_X0 + CAN_X1) * 0.5                  # -1.10 m
    CAN_W = CAN_X1 - CAN_X0
    CAN_Z = 5.05                                      # projects 0.85 m past bay divider walls front & back!
    # Structural canopy fascia box (y = 3.50..4.55 m) + cream soffit & dark roof deck
    b.box((CAN_XC, (H_CLEAR + H_ROOF) * 0.5, 0.0), (CAN_W, H_ROOF - H_CLEAR, CAN_Z * 2.0), m["aqua"])
    b.box((CAN_XC, H_CLEAR + 0.04, 0.0), (CAN_W - 0.20, 0.08, CAN_Z * 2.0 - 0.20), m["block_cream"])
    b.box((CAN_XC, H_ROOF + 0.03, 0.0), (CAN_W - 0.24, 0.08, CAN_Z * 2.0 - 0.24), m["roof"])
    # Retro coral-red horizontal speedline stripes wrapping all 4 canopy edges!
    b.box((CAN_XC, H_CLEAR + 0.12, 0.0), (CAN_W + 0.10, 0.14, CAN_Z * 2.0 + 0.10), m["coral"])
    b.box((CAN_XC, H_ROOF - 0.08, 0.0), (CAN_W + 0.12, 0.16, CAN_Z * 2.0 + 0.12), m["coral"])
    # Prominent Blank Front (+Z) & Rear (-Z) Canopy Fascia Signboards (`sign_panel`)
    b.box((0.20, (H_CLEAR + H_ROOF) * 0.5, CAN_Z + 0.05), (14.80, 0.84, 0.08), m["block_cream"])
    b.box((0.20, (H_CLEAR + H_ROOF) * 0.5, CAN_Z + 0.095), (14.60, 0.72, 0.04), m["sign_panel"])
    b.box((0.20, (H_CLEAR + H_ROOF) * 0.5, -CAN_Z - 0.05), (11.40, 0.78, 0.08), m["block_cream"])
    b.box((0.20, (H_CLEAR + H_ROOF) * 0.5, -CAN_Z - 0.095), (11.20, 0.66, 0.04), m["sign_panel"])

    # --- 5. Signature 6.95 m Roof-Mounted Googie Highway Sign (`sign_panel`) & Boiler Flues ---
    # Twin chrome stanchions rise cleanly from flanged roof collars over the west mechanical bay
    # (clear of the canopy fascia & unobstructed in front of the +Z vending/bill-changer alcove!).
    PY_X, PY_Z = MC_X, 3.85
    for px_p in (PY_X - 0.84, PY_X + 0.84):
        b.box((px_p, H_ROOF + 0.08, PY_Z), (0.30, 0.14, 0.30), m["steel"])     # roof flashing collar
        b.box((px_p, H_ROOF + 0.44, PY_Z), (0.14, 0.68, 0.14), m["chrome"])    # upper pylon stanchion
    # Double-sided backlit-style Googie highway sign cabinet (y = 5.10..6.96 m) framed in coral & aqua
    b.box((PY_X, 6.03, PY_Z), (2.54, 1.82, 0.34), m["coral"])
    b.box((PY_X, 6.03, PY_Z), (2.64, 1.90, 0.20), m["aqua"])
    b.box((PY_X, 6.03, PY_Z + 0.175), (2.28, 1.56, 0.04), m["sign_panel"])
    b.box((PY_X, 6.03, PY_Z - 0.175), (2.28, 1.56, 0.04), m["sign_panel"])

    # Rooftop mechanical/boiler ventilation unit & twin hot-water heater exhaust flues over west bay
    b.box((MC_X, H_ROOF + 0.38, -1.65), (1.76, 0.68, 1.90), m["chrome"])
    b.box((MC_X, H_ROOF + 0.74, -1.65), (1.84, 0.08, 1.98), m["steel"])
    for fz in (0.35, 1.25):
        b.box((MC_X - 0.45, H_ROOF + 0.08, fz), (0.38, 0.14, 0.38), m["steel"])
        b.box((MC_X - 0.45, H_ROOF + 0.56, fz), (0.24, 0.96, 0.24), m["chrome"])
        b.box((MC_X - 0.45, H_ROOF + 1.08, fz), (0.34, 0.08, 0.34), m["steel"])  # rain cap

    # --- 6. East Concrete-Curbed Dual Coin-Vacuum Island (x = +10.65..+12.15 m, z = -3.60..+3.60 m) ---
    VI_X = 11.40
    b.box((VI_X, 0.11, 0.0), (1.44, 0.18, 7.20), m["concrete"])
    b.box((VI_X, 0.19, 0.0), (1.48, 0.04, 7.24), m["yellow"])       # painted safety-yellow island curb rim
    b.hit((VI_X, 0.11, 0.0), (1.46, 0.22, 7.24))
    add_vacuum_station(b, VI_X, -2.05, m)
    add_vacuum_station(b, VI_X, 1.65, m)
    # Tall central vacuum-island twin floodlight pole (y = 0.20..5.75 m, clear above canopy corner)
    b.box((VI_X, 2.95, 0.0), (0.14, 5.50, 0.14), m["steel"])
    b.box((VI_X, 5.72, 0.0), (0.44, 0.12, 1.18), m["chrome"])
    for fz in (-0.36, 0.36):
        b.box((VI_X, 5.64, fz), (0.32, 0.06, 0.34), m["lamp"])

    # --- 7. Export & Previews ---
    notes = (
        "Standing List Round 24 (4/4): 1968 Oxgate Strip 4-Bay Coin Car Wash (`oxgate_car_wash`, "
        "~24.60 x 11.40 x 6.85 m, +Z highway-strip front, 2 parts `oxgate_car_wash` + `solid-colonly`, "
        "role `sign_panel`). Postwar Midwest self-serve car wash with 4 unobstructed drive-through "
        "bays (4.05 m clear width x 3.50 m headroom) separated by glazed cream-and-aqua ceramic-block "
        "partitions with yellow crash bollards, floor trench drains, overhead chrome wash booms, "
        "wall-mounted coral coin selectors & bay fluorescent lights; west mechanical bay with recessed "
        "bill-changer/vending alcove & 6.85 m double-sided Googie corner pylon sign (`sign_panel`); "
        "cantilevered aqua-and-coral canopy with blank +Z/-Z fascia `sign_panel`s; and an east "
        "concrete-curbed dual stainless coin-vacuum island with hoses, trash bins & floodlight pole."
    )
    record = oc.export("oxgate_car_wash", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    oc.preview("oxgate_car_wash", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.20, 2.70, 0.0)))
    print(f"Built oxgate_car_wash: {record['triangles']} tris, size_m={record['size_m']}")


if __name__ == "__main__":
    build()
