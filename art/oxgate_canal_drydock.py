"""Standing List Round 9: Oxgate 1849 Canal Dry Dock & Trailhead Overlook (`oxgate_canal_drydock`).

Design sheet: staging/gemini/design_oxgate_canal_drydock.md
Marks the filled-in 1849 canal dry dock along Oxgate's canal trail into Riverside Park
(`docs/towns/oxgate.md:61`, item 9):
  * `9.2 x 20.0 m` stepped Indiana-limestone dry-dock basin resting cleanly on grade
    (origin y = 0.00 m, no terrain cut required): 3-tier interior stone altar walls with
    dressed coping & 4 cast-iron mooring bollards, north arched culvert headwall with
    iron grate, compacted gravel floor with 5 weathered oak shipwright keel blocks, south
    weathered-oak lock-gate stubs with iron hinge straps, and SE cast-iron capstan winch.
  * Walkable `2.80 m` wide cedar-and-steel-truss footbridge spanning across the basin
    (`z ∈ [-1.4, +1.4]`) with gentle west/east timber approach ramps (`y = 0.04 -> 1.55 m`).
  * SW heavy-timber gable trailhead interpretive shelter (`3.8 x 2.6 m`) holding a slanted
    historic plaque (`sign_panel`), grounded bench, and 3-loop bike rack, plus an SE
    historic marker post (`sign_panel`).
  * Blank `sign_panel` faces only (zero text). 2 parts: `oxgate_canal_drydock` + `solid-colonly`.

Run with:  python3 art/build.py oxgate_canal_drydock
Writes mods/base/models/oxgate_canal_drydock.glb and art/data/oxgate_canal_drydock_*.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build

COLOURS = {
    "limestone": "#b7b0a0",
    "limestone_light": "#d1cab9",
    "limestone_dark": "#878175",
    "gravel": "#8d8a82",
    "oak_old": "#66513c",
    "cedar": "#936741",
    "timber_dark": "#4e3826",
    "truss_green": "#2b4b3f",
    "roof_seam": "#36444a",
    "iron": "#2e3136",
    "iron_rust": "#6e4633",
    "concrete": "#9a968e",
    "bronze": "#6a593d",
    "sign_panel": "#f1ede2",
}


def build():
    oc.reset()
    shiny = ("bronze",)
    m = {k: oc.mat(k, v, rough=0.45 if k in shiny else 0.90) for k, v in COLOURS.items()}

    b = Build("oxgate_canal_drydock")
    b.first = m["limestone"]

    # ---- Layout Constants (origin on grade y = 0.00 m, +Z riverside park front, -Z north trail) ----
    WALL_H = 1.45
    BRIDGE_Y = 1.56

    # ---- 1. Dry-Dock Basin Floor & Stepped 1849 Indiana-Limestone Altar Walls ----
    # Compacted gravel basin floor (x: -4.4..+4.4, z: -9.8..+10.0) + outer stone aprons
    b.box((0.0, 0.02, 0.10), (8.80, 0.04, 19.80), m["gravel"])
    b.box((-7.70, 0.02, 5.80), (4.40, 0.04, 3.60), m["concrete"])      # SW shelter pad
    b.box(( 6.60, 0.02, 8.80), (1.80, 0.04, 1.40), m["concrete"])      # SE marker pad

    # Stepped limestone dry-dock walls on West (x = -4.2) and East (x = +4.2), Z: -10.0..+9.6
    for side in (-1.0, 1.0):
        # Outer main limestone masonry wall (width 1.15 m, height 1.45 m)
        b.box((side * 4.10, WALL_H / 2, -0.20), (1.15, WALL_H, 19.60), m["limestone"], solid=True)
        # Broad dressed limestone coping stones capping the quay rim (y = 1.45..1.58)
        b.box((side * 4.10, WALL_H + 0.065, -0.20), (1.32, 0.13, 19.80), m["limestone_light"], solid=True)
        # Three classic stepped inner dry-dock altar ledges descending into the basin
        b.box((side * 3.38, 0.50, -0.40), (0.34, 1.00, 17.60), m["limestone_dark"], solid=True)
        b.box((side * 3.04, 0.28, -0.40), (0.34, 0.56, 17.60), m["limestone"], solid=True)
        # Pair of cast-iron canal mooring bollards along each quay wall (clear of bridge!)
        for bz in (-6.60, 5.40):
            b.box((side * 4.10, WALL_H + 0.34, bz), (0.28, 0.44, 0.28), m["iron"], solid=True)
            b.box((side * 4.10, WALL_H + 0.58, bz), (0.38, 0.12, 0.38), m["iron_rust"])

    # North Arched Culvert Headwall (z = -9.60, x = -4.7..+4.7, height 1.75 m)
    b.box((0.0, 0.88, -9.60), (9.40, 1.76, 0.90), m["limestone"], solid=True)
    b.box((0.0, 1.82, -9.60), (9.60, 0.16, 1.06), m["limestone_light"])
    # Recessed dark feeder-culvert arch & vertical wrought-iron drainage grate bars
    b.box((0.0, 0.68, -9.12), (2.40, 1.24, 0.14), m["iron"])
    b.box((0.0, 1.38, -9.08), (2.66, 0.22, 0.20), m["limestone_light"])  # arch keystone lintel
    for gx in (-0.90, -0.45, 0.0, 0.45, 0.90):
        b.box((gx, 0.68, -9.04), (0.06, 1.20, 0.06), m["iron_rust"])

    # Five Heavy Weathered-Oak Shipwright Keel Blocks along the basin centerline (walkable all round!)
    for kz in (-6.80, -4.10, 2.80, 5.20, 7.20):
        b.box((0.0, 0.22, kz), (2.20, 0.38, 0.46), m["oak_old"], solid=True)
        b.box((0.0, 0.48, kz), (1.45, 0.20, 0.36), m["timber_dark"], solid=True)

    # South Angled 1849 Oak Mitre Lock-Gate Stubs & Iron Hinge Pintles (open 4.2 m clear center!)
    for side in (-1.0, 1.0):
        # Heavy stone gate quoins at z = +9.40
        b.box((side * 3.85, 0.96, 9.45), (1.45, 1.92, 1.10), m["limestone_dark"], solid=True)
        b.box((side * 3.85, 1.98, 9.45), (1.58, 0.14, 1.22), m["limestone_light"])
        # Open weathered-oak lock-gate leaf stub angled gently inward along wall (clear of 4.2 m center!)
        b.beam((side * 3.15, 0.72, 9.20), (side * 2.40, 0.72, 7.65), 0.24, 1.32, m["oak_old"], solid=True)
        # Surviving iron hinge strap & projecting timber balance beam stub
        b.box((side * 3.10, 1.18, 9.15), (0.50, 0.12, 0.32), m["iron_rust"])
        b.beam((side * 2.55, 1.50, 8.20), (side * 3.65, 1.66, 9.85), 0.18, 0.18, m["timber_dark"])

    # Cast-Iron Canal Capstan Winch mounted on SE limestone quay (x = +4.10, z = +7.40)
    b.box((4.10, WALL_H + 0.22, 7.40), (0.64, 0.20, 0.64), m["iron"], solid=True)
    b.box((4.10, WALL_H + 0.68, 7.40), (0.36, 0.76, 0.36), m["iron_rust"], solid=True)
    b.box((4.10, WALL_H + 1.08, 7.40), (0.58, 0.14, 0.58), m["iron"])
    b.box((4.10, WALL_H + 1.08, 7.40), (1.36, 0.08, 0.08), m["oak_old"])      # capstan turning bar

    # ---- 2. WALKABLE TIMBER & STEEL-TRUSS TRAIL OVERLOOK FOOTBRIDGE (Z: -1.40..+1.40) ----
    BW = 2.80
    # Center horizontal cedar-plank bridge span resting cleanly atop both limestone quay walls (x -4.7..+4.7)
    b.box((0.0, BRIDGE_Y, 0.0), (9.40, 0.18, BW), m["cedar"], solid=True)
    for rz in (-BW / 2 + 0.10, BW / 2 - 0.10):
        # Twin dark-green steel Warren-truss bridge side railings (y = 1.65..2.68)
        b.box((0.0, BRIDGE_Y + 1.04, rz), (9.40, 0.10, 0.10), m["truss_green"], solid=True)
        b.box((0.0, BRIDGE_Y + 0.54, rz), (9.40, 0.06, 0.06), m["truss_green"])
        for px in (-4.60, -2.30, 0.0, 2.30, 4.60):
            b.box((px, BRIDGE_Y + 0.54, rz), (0.10, 1.04, 0.10), m["truss_green"])
        # Diagonal Warren-truss struts between verticals
        for x0, x1 in ((-4.60, -2.30), (-2.30, 0.0), (0.0, 2.30), (2.30, 4.60)):
            b.beam((x0, BRIDGE_Y + 0.10, rz), (x1, BRIDGE_Y + 1.02, rz), 0.06, 0.06, m["truss_green"])

    # Gentle West & East Walkable Sloped Timber Approach Ramps (x: ±4.65 -> ±10.05, y: 1.56 -> 0.04)
    for side in (-1.0, 1.0):
        x_hi = side * 4.65
        x_lo = side * 10.05
        # Solid sloped ramp deck (b.beam solid=True so player walks smoothly right up onto bridge!)
        b.beam((x_hi, BRIDGE_Y, 0.0), (x_lo, 0.08, 0.0), BW, 0.18, m["cedar"], solid=True)
        # Grounded timber ramp support piers midway
        b.box((side * 7.20, 0.42, -1.10), (0.24, 0.84, 0.24), m["timber_dark"], solid=True)
        b.box((side * 7.20, 0.42,  1.10), (0.24, 0.84, 0.24), m["timber_dark"], solid=True)
        # Sloped side handrails matching bridge rail height
        for rz in (-BW / 2 + 0.10, BW / 2 - 0.10):
            b.beam((x_hi, BRIDGE_Y + 1.04, rz), (x_lo, 1.08, rz), 0.08, 0.08, m["truss_green"])
            b.beam((x_hi, BRIDGE_Y + 0.54, rz), (x_lo, 0.58, rz), 0.05, 0.05, m["truss_green"])
            b.box((side * 7.35, 1.32, rz), (0.08, 1.04, 0.08), m["truss_green"])
            b.box((x_lo, 0.58, rz), (0.09, 1.06, 0.09), m["truss_green"])

    # ---- 3. SW HEAVY-TIMBER TRAILHEAD INTERPRETIVE SHELTER, BENCH & BIKE RACK ----
    SX, SZ = -7.70, 5.80
    SW, SD = 3.80, 2.60
    # Four timber posts on limestone pier shoes
    for px in (-SW / 2 + 0.18, SW / 2 - 0.18):
        for pz in (-SD / 2 + 0.18, SD / 2 - 0.18):
            b.box((SX + px, 0.24, SZ + pz), (0.30, 0.48, 0.30), m["limestone_dark"], solid=True)
            b.box((SX + px, 1.46, SZ + pz), (0.18, 2.02, 0.18), m["timber_dark"], solid=True)
    # Eaves tie beams & standing-seam gable roof (ridge along X, peak 3.60 m)
    b.box((SX, 2.48, SZ - SD / 2 + 0.18), (SW, 0.18, 0.18), m["timber_dark"])
    b.box((SX, 2.48, SZ + SD / 2 - 0.18), (SW, 0.18, 0.18), m["timber_dark"])
    b.gable((SX, 2.54, SZ), (SW + 0.64, SD + 0.64), 1.04, m["roof_seam"], ridge="x", ends=m["cedar"], solid=True)
    # Slanted bronze-framed historic canal-map plaque (`sign_panel`, 1.50 x 0.85 m) inside shelter
    for lx in (-0.56, 0.56):
        b.box((SX + lx, 0.54, SZ - 0.35), (0.10, 1.04, 0.10), m["bronze"], solid=True)
    b.beam((SX, 0.94, SZ - 0.08), (SX, 1.38, SZ - 0.62), 1.62, 0.08, m["bronze"], solid=True)
    b.beam((SX, 0.98, SZ - 0.04), (SX, 1.42, SZ - 0.58), 1.50, 0.04, m["sign_panel"])
    # Grounded oak-and-iron trailside bench beside shelter (x = -7.70, z = +7.95, solid backrest stanchions)
    for bx in (-0.68, 0.68):
        b.box((SX + bx, 0.23, 7.95), (0.06, 0.46, 0.42), m["iron"])
        b.box((SX + bx, 0.66, 7.77), (0.055, 0.44, 0.055), m["iron"])
    b.box((SX, 0.47, 7.95), (1.72, 0.06, 0.40), m["cedar"], solid=True)
    b.box((SX, 0.78, 7.80), (1.72, 0.24, 0.05), m["cedar"])
    # 3-loop green steel bike hitch rack (x = -7.70, z = +3.10)
    b.box((SX, 0.06, 2.86), (1.90, 0.05, 0.06), m["iron"])
    b.box((SX, 0.06, 3.34), (1.90, 0.05, 0.06), m["iron"])
    for ix in (-0.64, 0.0, 0.64):
        b.box((SX + ix, 0.40, 2.86), (0.05, 0.68, 0.05), m["truss_green"])
        b.box((SX + ix, 0.40, 3.34), (0.05, 0.68, 0.05), m["truss_green"])
        b.box((SX + ix, 0.72, 3.10), (0.05, 0.05, 0.53), m["truss_green"], solid=True)

    # ---- 4. SE FREESTANDING HISTORIC CANAL MARKER POST (`sign_panel`, 0.96 x 0.72 m) ----
    MX, MZ = 6.60, 8.80
    b.box((MX, 0.98, MZ), (0.14, 1.96, 0.14), m["iron"], solid=True)
    b.box((MX, 1.88, MZ), (1.08, 0.84, 0.10), m["bronze"], solid=True)
    b.box((MX, 1.88, MZ + 0.055), (0.96, 0.72, 0.04), m["sign_panel"])
    b.box((MX, 1.88, MZ - 0.055), (0.96, 0.72, 0.04), m["sign_panel"])

    parts = [b.seen, b.solid]
    record = oc.export(
        b.name,
        parts,
        notes="Oxgate 1849 Canal Dry Dock & Trailhead Overlook: stepped limestone basin, keel blocks, lock-gate stubs, capstan, steel-truss footbridge & SW interpretive shelter.",
    )
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
