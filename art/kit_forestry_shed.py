"""Branches Public Places — Roof Forest & Pond (32/36, <= 2500 tris, 2 PARTS: kit_forestry_shed + Door):
Roof forestry technician's timber tool shed (`kit_forestry_shed`) with hinged `Door`.

3.00 x 4.00 m weathered cedar board-and-batten timber shed with standing-seam Branches-green
metal roof extending east into an integrated lean-to shelter, walk-in doorway (0.96 x 2.06 m
clear) with hinged Z-brace plank door (`Door`, pivoted on left hinge edge), multi-pane window
with translucent glazing, interior potting/tool workbench, and an exterior lean-to rack
holding five recognizable forestry hand tools (shovel, rake, loppers, bow saw, pulaski axe).
Origin on ground at middle, +Z entry front. Every member >= 3 cm. At most 2,500 triangles.

Run with:  python3 art/build.py kit_forestry_shed
Writes mods/base/models/kit_forestry_shed.glb and art/data/kit_forestry_shed.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "cedar": "#7d593a",           # board-and-batten shed walls & framing
    "cedar_dark": "#5c4028",      # corner trim, vertical battens, door Z-brace & rafters
    "ash": "#b39062",             # wooden hand-tool handles & interior workbench
    "branches_green": "#254a43",  # standing-seam metal roof, window frame & tool bucket
    "steel": "#343b42",           # hinges, latch, shovel/rake/axe blades & tool pegs
    "brass": "#bd944c",           # door handle accent & padlock hasp
    "concrete": "#8e8c84",        # corner pier foundation blocks
    "glass": "#a8ced4",           # translucent window & door-lite glazing
}


def build():
    oc.reset()
    m = {}
    for role, c in COLOURS.items():
        rough = 0.12 if role == "glass" else (0.36 if role == "brass" else (0.48 if role in ("steel", "branches_green") else 0.88))
        mat = oc.mat(role, c, rough=rough)
        if role == "glass":
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            bsdf.inputs["Alpha"].default_value = 0.28
            mat.diffuse_color = (mat.diffuse_color[0], mat.diffuse_color[1], mat.diffuse_color[2], 0.28)
        m[role] = mat

    b = Build("kit_forestry_shed", solid_name=None)
    b.first = m["cedar"]

    # Shed body spans X: -2.00..+2.00 (4.00 m), Z: -1.50..+1.50 (3.00 m).
    # Lean-to tool shelter extends east to X: +2.84.
    # --- 1. Concrete Foundation Piers, Timber Floor Deck & Entry Step ---
    for px in (-1.86, 0.0, 1.86, 2.74):
        for pz in (-1.36, 1.36):
            b.box((px, 0.04, pz), (0.24, 0.08, 0.24), m["concrete"])
    b.box((0.0, 0.11, 0.0), (4.00, 0.08, 3.00), m["cedar_dark"])        # shed floor deck (top y = 0.15)
    b.box((-0.62, 0.06, 1.72), (1.16, 0.12, 0.44), m["cedar_dark"])     # front entry timber step
    b.box((2.40, 0.08, 0.0), (0.80, 0.06, 2.72), m["cedar_dark"])       # lean-to tool duckboard

    # --- 2. Timber Walls (sloped roof height: y = 2.92 at +Z front -> y = 2.46 at -Z back) ---
    # Rear wall (z = -1.44, y = 0.15..2.48).
    b.box((0.0, 1.315, -1.44), (4.00, 2.33, 0.12), m["cedar"])
    # Left (-X) & Right (+X) tapered side walls matching roof slope.
    for sx in (-1.94, 1.94):
        b.slab([(sx - 0.06, -1.50), (sx + 0.06, -1.50), (sx + 0.06, 1.50), (sx - 0.06, 1.50)],
               0.15, 2.92, m["cedar"],
               bottom_y=[0.15, 0.15, 0.15, 0.15],
               top_y=[2.48, 2.48, 2.92, 2.92])
    # Front wall (+Z = +1.44, y = 0.15..2.92) with clear doorway (-1.10..-0.14, y = 0.15..2.20)
    # and window opening (+0.42..+1.42, y = 1.12..2.02).
    b.box((-1.55, 1.535, 1.44), (0.90, 2.77, 0.12), m["cedar"])         # left of door
    b.box((-0.62, 2.56, 1.44), (0.96, 0.72, 0.12), m["cedar"])          # lintel over door
    b.box((0.14, 1.535, 1.44), (0.56, 2.77, 0.12), m["cedar"])          # pier between door & window
    b.box((0.92, 0.635, 1.44), (1.00, 0.97, 0.12), m["cedar"])          # sill wall under window
    b.box((0.92, 2.47, 1.44), (1.00, 0.90, 0.12), m["cedar"])           # header above window
    b.box((1.71, 1.535, 1.44), (0.58, 2.77, 0.12), m["cedar"])          # right of window

    # Corner vertical trim boards & exterior board-and-batten ribs.
    for sx in (-1.99, 1.99):
        b.box((sx, 1.535, 1.49), (0.09, 2.77, 0.09), m["cedar_dark"])
        b.box((sx, 1.315, -1.49), (0.09, 2.33, 0.09), m["cedar_dark"])
    for bx in (-1.62, -1.26, 0.12, 1.66):
        b.box((bx, 1.535, 1.505), (0.038, 2.74, 0.032), m["cedar_dark"])
    for bx in (-1.34, -0.67, 0.0, 0.67, 1.34):
        b.box((bx, 1.315, -1.505), (0.038, 2.30, 0.032), m["cedar_dark"])
    for bz in (-0.90, -0.30, 0.30, 0.90):
        hy = 2.48 + (bz + 1.50) / 3.00 * 0.44
        b.box((-2.005, 0.15 + (hy - 0.15) * 0.5, bz), (0.032, hy - 0.18, 0.038), m["cedar_dark"])

    # --- 3. Front Door Frame & Multi-Pane Window ---
    # Door jambs & header framing clear 0.96 x 2.05 m opening.
    b.box((-1.12, 1.18, 1.46), (0.055, 2.06, 0.14), m["cedar_dark"])
    b.box((-0.12, 1.18, 1.46), (0.055, 2.06, 0.14), m["cedar_dark"])
    b.box((-0.62, 2.22, 1.46), (1.06, 0.06, 0.15), m["cedar_dark"])
    # Branches-green framed 4-pane shed window (x = +0.42..+1.42, y = 1.12..2.02).
    WX = 0.92
    b.box((WX, 1.11, 1.48), (1.08, 0.055, 0.18), m["branches_green"])   # sill
    b.box((WX, 2.03, 1.46), (1.08, 0.055, 0.15), m["branches_green"])   # head
    for sx in (0.41, 1.43):
        b.box((sx, 1.57, 1.46), (0.055, 0.90, 0.15), m["branches_green"])
    b.box((WX, 1.57, 1.46), (0.036, 0.88, 0.045), m["branches_green"])  # vertical muntin
    b.box((WX, 1.57, 1.46), (0.98, 0.036, 0.045), m["branches_green"])  # horizontal muntin
    b.box((WX, 1.57, 1.44), (0.96, 0.86, 0.030), m["glass"])            # translucent window pane

    # --- 4. Standing-Seam Branches-Green Metal Roof & East Lean-To Shelter ---
    # Roof spans X: -2.28 .. +2.98 (covering both the 4 m shed & the 0.85 m east lean-to)
    # and Z: -1.82 .. +1.86, sloping from y = 3.04 at front to y = 2.48 at rear.
    b.slab([(-2.28, -1.82), (2.98, -1.82), (2.98, 1.86), (-2.28, 1.86)],
           2.44, 3.12, m["branches_green"],
           bottom_y=[2.44, 2.44, 2.98, 2.98],
           top_y=[2.52, 2.52, 3.06, 3.06])
    # Standing-seam roof ribs running along Z slope.
    for rx in (-2.00, -1.25, -0.50, 0.25, 1.00, 1.75, 2.50):
        b.beam((rx, 2.53, -1.80), (rx, 3.07, 1.84), 0.036, 0.042, m["branches_green"])
    # Cedar front & rear fascia boards.
    b.box((0.35, 2.96, 1.84), (5.24, 0.14, 0.045), m["cedar_dark"])
    b.box((0.35, 2.43, -1.80), (5.24, 0.12, 0.045), m["cedar_dark"])
    # Two stout cedar posts + top plate beam supporting the east lean-to roof overhang.
    b.box((2.74, 1.52, 1.36), (0.11, 2.82, 0.11), m["cedar_dark"])
    b.box((2.74, 1.29, -1.36), (0.11, 2.38, 0.11), m["cedar_dark"])
    b.beam((2.74, 2.46, -1.42), (2.74, 2.90, 1.42), 0.11, 0.12, m["cedar_dark"])

    # --- 5. Interior Forestry Workbench (visible when Door opens) ---
    b.box((0.0, 0.88, -1.04), (3.60, 0.055, 0.66), m["ash"])
    for lx in (-1.68, 0.0, 1.68):
        b.box((lx, 0.50, -0.76), (0.07, 0.72, 0.07), m["cedar_dark"])
    b.box((0.0, 0.36, -1.04), (3.44, 0.04, 0.56), m["cedar_dark"])      # lower shelf

    # --- 6. Exterior Lean-To Rack of Forestry Hand Tools (east wall, x = +2.04..+2.42) ---
    # Wall-mounted horizontal cedar tool-rack rail & lower cleat.
    b.box((2.04, 1.58, 0.0), (0.06, 0.10, 2.44), m["cedar_dark"])
    b.box((2.04, 0.72, 0.0), (0.06, 0.08, 2.44), m["cedar_dark"])
    for tz in (-0.90, -0.44, 0.02, 0.48, 0.94):
        b.box((2.10, 1.58, tz), (0.10, 0.036, 0.036), m["steel"])       # steel tool hanger peg
    # Tool 1: Round-point forestry shovel (z = -0.90).
    b.box((2.14, 0.96, -0.90), (0.038, 1.34, 0.038), m["ash"])
    b.box((2.14, 1.66, -0.90), (0.036, 0.12, 0.14), m["steel"])         # D-grip handle
    b.box((2.14, 0.24, -0.90), (0.034, 0.28, 0.22), m["steel"])         # spade blade
    # Tool 2: Steel bow garden rake (z = -0.44).
    b.box((2.14, 1.00, -0.44), (0.038, 1.52, 0.038), m["ash"])
    b.box((2.14, 0.22, -0.44), (0.038, 0.045, 0.36), m["steel"])        # rake crossbar
    for rz in (-0.58, -0.51, -0.44, -0.37, -0.30):
        b.box((2.18, 0.18, rz), (0.07, 0.08, 0.032), m["steel"])        # rake tines
    # Tool 3: Long-handled pruning loppers / shears (z = +0.02).
    b.beam((2.14, 0.74, -0.04), (2.14, 1.48, 0.02), 0.036, 0.036, m["ash"])
    b.beam((2.14, 0.74, 0.08), (2.14, 1.48, 0.02), 0.036, 0.036, m["ash"])
    b.box((2.14, 1.58, 0.02), (0.034, 0.18, 0.14), m["steel"])          # shear blades
    # Tool 4: Hanging forestry bow saw (z = +0.48).
    b.box((2.14, 1.24, 0.48), (0.034, 0.62, 0.034), m["steel"])         # vertical blade
    b.box((2.14, 1.24, 0.64), (0.034, 0.56, 0.034), m["branches_green"])# tubular bow back
    b.box((2.14, 1.54, 0.56), (0.034, 0.036, 0.18), m["branches_green"])
    b.box((2.14, 0.94, 0.56), (0.034, 0.036, 0.18), m["branches_green"])
    # Tool 5: Pulaski forestry axe/mattock (z = +0.94).
    b.box((2.14, 0.98, 0.94), (0.040, 1.12, 0.040), m["ash"])
    b.box((2.14, 1.54, 0.94), (0.042, 0.10, 0.34), m["steel"])          # axe + adze head
    # Two dark-green forestry buckets/fuel cans on duckboard beside front lean-to post.
    b.seen.disc(bl((2.50, 0.28, 0.94)), 0.14, 0.34, m["branches_green"], axis="z", sides=8)
    b.seen.disc(bl((2.50, 0.28, 0.52)), 0.14, 0.34, m["branches_green"], axis="z", sides=8)

    # --- 7. Separate Hinged Part: `Door` (pivoted on left jamb edge (-1.08, 0.15, 1.48)) ---
    door = oc.Part("Door", origin=bl((-1.08, 0.15, 1.48)))
    DCX = -0.62
    # Main cedar plank door leaf (0.92 x 2.02 x 0.05 m), split around small upper vision lite.
    door.box(bl((DCX, 0.82, 1.46)), (0.92, 0.050, 1.32), m["cedar"])    # lower solid panel
    door.box(bl((DCX, 2.06, 1.46)), (0.92, 0.050, 0.22), m["cedar"])    # top rail
    door.box(bl((-0.97, 1.71, 1.46)), (0.22, 0.050, 0.48), m["cedar"])  # left stile beside lite
    door.box(bl((-0.27, 1.71, 1.46)), (0.22, 0.050, 0.48), m["cedar"])  # right stile beside lite
    door.box(bl((DCX, 1.71, 1.46)), (0.48, 0.032, 0.48), m["glass"])    # upper door vision lite
    # Traditional dark-cedar Z-brace rails on exterior door face.
    door.box(bl((DCX, 1.40, 1.495)), (0.86, 0.032, 0.11), m["cedar_dark"])
    door.box(bl((DCX, 0.34, 1.495)), (0.86, 0.032, 0.11), m["cedar_dark"])
    door.beam(bl((-1.00, 0.36, 1.495)), bl((-0.24, 1.38, 1.495)), 0.09, 0.032, m["cedar_dark"])
    # Steel strap hinges on left edge + brass latch & handle on right edge.
    for hy in (0.48, 1.88):
        door.box(bl((-0.90, hy, 1.50)), (0.36, 0.032, 0.065), m["steel"])
    door.box(bl((-0.22, 1.06, 1.51)), (0.045, 0.055, 0.16), m["brass"])

    notes = (
        "Branches Roof Forest & Pond (32/36): Forestry technician's timber tool shed "
        "(`kit_forestry_shed`, 5.26 x 3.74 x 3.12 m, +Z front, 2 parts: `kit_forestry_shed` + "
        "`Door`, <= 2500 tris). 3 x 4 m cedar board-and-batten shed with standing-seam green "
        "metal roof extending east into an integrated lean-to rack of 5 hand tools (shovel, "
        "rake, loppers, bow saw, pulaski axe), multi-pane window, interior workbench, and hinged `Door`."
    )
    record = oc.export("kit_forestry_shed", [b.seen, door], notes=notes)
    oc.preview("kit_forestry_shed", record["size_m"],
               shots=(("front", 36, 18), ("back", 216, 18)),
               middle=bl((0.30, 1.45, 0.0)))


if __name__ == "__main__":
    build()
