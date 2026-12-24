"""Oxgate Glass & Bottling Works (Detail Drawing 3, `tools/plan_oxgate_flats.py` label `furnace`):
Glass Furnace Hall (`oxgate_glass_furnace_hall`, exact 170.0 x 86.0 m drawing footprint).

Chosen: Fits cleanly inside `x = -7830..-7660`, `z = 8339..8425` (`170.0 x 86.0 m`) from
`tools/plan_oxgate_flats.py`. Tall industrial brick & corrugated-steel furnace hall (16.5 m
eaves, 21.2 m full-length roof heat-monitor) with glowing orange emissive wall openings &
monitor vents (material named `glow`, Principled BSDF Emission Color orange, Emission Strength
3.5 so the river flats see it lit all night!), plus four huge open factory doorways along the
South (+Z) wall looking inside at glowing melting furnaces, forming machines, and long low
annealing lehr tunnels.

Run with:  python3 art/build.py oxgate_glass_furnace_hall
Writes mods/base/models/oxgate_glass_furnace_hall.glb and art/data/oxgate_glass_furnace_hall.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#6f3c33",
    "steel": "#454b52",
    "steel_dark": "#292d32",
    "steel_light": "#788088",
    "concrete": "#918d84",
    "roof": "#34383d",
    "lehr": "#585f66",
    "glass": "#263642",
    "glow": "#ff6a14",
    "sign_panel": "#ece6d8",
}

WX, WZ = 168.0, 84.0  # fits cleanly inside 170.0 x 86.0 m drawing rectangle
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.55
FY = 0.08
H_WALL = 16.40


def make_emissive_glow(mat):
    """Configure Principled BSDF emission on `glow` so glTF exports bright furnace-orange glow."""
    if mat.use_nodes and mat.node_tree:
        for node in mat.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                if "Emission Color" in node.inputs:
                    node.inputs["Emission Color"].default_value = (1.0, 0.34, 0.04, 1.0)
                if "Emission Strength" in node.inputs:
                    node.inputs["Emission Strength"].default_value = 3.5


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.35 if role in ("glass", "glow") else 0.90) for role, c in COLOURS.items()}
    make_emissive_glow(m["glow"])
    b = Build("oxgate_glass_furnace_hall")
    b.first = m["steel"]

    # --- 1. Concrete Factory Floor Slab & Perimeter Brick Base ---
    b.box((0.0, (FY - 0.50) / 2.0, 0.0), (WX, FY + 0.50, WZ), m["concrete"], solid=True)

    # --- 2. Outer Walls: South (+Z) Has 4 Huge Open Doorways Centered in 12 m Bays (Clear of Columns!) ---
    door_xs = (-60.0, -24.0, 24.0, 60.0)
    s_gaps = [(dx, 8.40, FY, 6.20) for dx in door_xs]
    # South wall lower brick dado (0.08..6.4 m) + upper corrugated steel cladding (6.4..16.4 m)
    b.wall("x", S - T / 2.0, W, E, 6.40, m["brick"], gaps=s_gaps, thick=T, bottom=FY)
    b.box((0.0, 11.40, S - T / 2.0), (WX, 10.00, T), m["steel"], solid=True)
    # North (-Z), West (-X), East (+X) walls
    b.box((0.0, 3.24, N + T / 2.0), (WX, 6.32, T), m["brick"], solid=True)
    b.box((0.0, 11.40, N + T / 2.0), (WX, 10.00, T), m["steel"], solid=True)
    b.box((W + T / 2.0, 3.24, 0.0), (T, 6.32, WZ - 2 * T), m["brick"], solid=True)
    b.box((W + T / 2.0, 11.40, 0.0), (T, 10.00, WZ - 2 * T), m["steel"], solid=True)
    b.box((E - T / 2.0, 3.24, 0.0), (T, 6.32, WZ - 2 * T), m["brick"], solid=True)
    b.box((E - T / 2.0, 11.40, 0.0), (T, 10.00, WZ - 2 * T), m["steel"], solid=True)

    # Heavy external steel columns & glowing orange furnace wall openings (`glow`) on ALL 4 sides!
    for x in range(-78, 79, 12):
        for sz, out in ((N, -1), (S, 1)):
            b.box((x, H_WALL / 2.0, sz + out * 0.25), (0.75, H_WALL, 0.50), m["steel_dark"])
    for x in range(-72, 73, 12):
        for sz, out in ((N, -1), (S, 1)):
            # Glowing orange upper wall vents / furnace gallery windows visible across the flats at night!
            b.box((x, 10.60, sz + out * 0.08), (7.20, 3.80, 0.16), m["glow"])
            # Horizontal dark louver bars across glowing opening (>= 0.14 m)
            for ly in (9.2, 10.2, 11.2, 12.1):
                b.box((x, ly, sz + out * 0.18), (7.30, 0.16, 0.12), m["steel_dark"])
    for z in range(-32, 33, 16):
        for sx, out in ((W, -1), (E, 1)):
            b.box((sx + out * 0.08, 10.60, z), (0.16, 3.80, 9.60), m["glow"])
            for ly in (9.2, 10.2, 11.2, 12.1):
                b.box((sx + out * 0.18, ly, z), (0.12, 0.16, 9.70), m["steel_dark"])

    # --- 3. Gable Steel Roof & Long Glowing Heat-Exhaust Roof Monitor (y = 16.4..22.8 m) ---
    b.gable((0.0, H_WALL, 0.0), (WX, WZ), 4.20, m["roof"], ridge="x", ends=m["steel"], solid=True)
    # Full-length raised roof monitor straddling the ridge (y = 19.6..23.2 m) with glowing orange louvers!
    b.box((0.0, 21.20, 0.0), (WX - 12.0, 3.20, 14.0), m["steel_dark"], solid=True)
    b.box((0.0, 22.95, 0.0), (WX - 10.0, 0.36, 15.6), m["roof"], solid=True)
    for mz in (-7.08, 7.08):
        b.box((0.0, 21.30, mz), (WX - 16.0, 1.85, 0.16), m["glow"])
    # 6 tall steel furnace regenerator stacks rising beside roof monitor (to 27.0 m)
    for sx in (-60.0, -36.0, -12.0, 12.0, 36.0, 60.0):
        b.seen.lathe((sx, 18.0), [(18.50, 1.45), (26.50, 1.15), (27.00, 1.32)], 10, m["steel_light"])
        b.solid.lathe((sx, 18.0), [(18.50, 1.30), (27.00, 1.30)], 8, m["steel_light"])       # as wide as the painted one is drawn

    # --- 4. Interior Forming Machines, Glowing Melting Furnaces & Long Low Annealing Lehrs! ---
    # Seen directly through the 4 huge 8.4 x 6.2 m open South (+Z) doorways!
    for dx in door_xs:
        # Door frame & rolled-up shutter housing
        b.box((dx, 6.45, S + 0.18), (9.20, 0.60, 0.45), m["steel_dark"], solid=True)
        # Long low annealing lehr tunnel extending back into hall (z = -6..+34, height 2.4 m)
        b.box((dx, FY + 1.20, 14.0), (4.40, 2.40, 34.0), m["lehr"], solid=True)
        # Glowing orange molten-glass gob throat / IS forming machine station directly inside doorway!
        b.box((dx, FY + 2.60, -12.0), (6.40, 5.20, 14.0), m["brick"], solid=True)
        b.box((dx, FY + 2.80, -4.85), (4.20, 2.20, 0.20), m["glow"])
        b.box((dx, FY + 1.60, 31.10), (2.80, 1.20, 0.16), m["glow"])

    # Blank `sign_panel` mounted cleanly proud of South steel columns
    b.box((0.0, 14.80, S + 0.56), (26.0, 2.00, 0.16), m["sign_panel"])

    notes = (
        "Oxgate Glass & Bottling Works: Furnace Hall (`oxgate_glass_furnace_hall`, fits exact "
        "170.0 x 86.0 m rectangle in `tools/plan_oxgate_flats.py` label `furnace`, +Z south). "
        "Tall brick & steel hall (16.4 m eaves, 23.1 m glowing roof monitor, 6 stacks to 27.0 m) "
        "with emissive furnace-orange openings (material `glow`, emission strength 3.5) around all "
        "four walls and roof monitor so the river flats see it lit all night; 4 huge open South "
        "doorways (8.4 x 6.2 m) showing glowing melting furnaces, forming machines, and long low "
        "annealing lehrs inside. Blank `sign_panel` on +Z. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_glass_furnace_hall", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_glass_furnace_hall", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 11.0, 0.0)))


if __name__ == "__main__":
    build()
