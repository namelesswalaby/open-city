"""Branches Public Places — Roof Forest & Pond (31/36, <= 1500 tris, ONE SEEN PART):
Concrete pond weir with debris screen & walkway plank (`kit_pond_weir`).

3.00 m wide concrete roof-pond spillway weir with flared end abutments, stepped spill
apron and translucent cascading water film, a slanted galvanized-steel debris/leaf screen
spanning the 2.16 m spillway notch, and a three-plank weathered cedar walkway bridging the
abutments with a single downstream steel-and-cedar safety rail.
Origin on ground/pond-bed at middle, +Z downstream front. Every member >= 3 cm. No words.

Run with:  python3 art/build.py kit_pond_weir
Writes mods/base/models/kit_pond_weir.glb and art/data/kit_pond_weir.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9a9890",        # cast concrete abutments & weir crest
    "concrete_wet": "#6d6f6a",    # damp lower apron & stilling basin
    "steel": "#343b42",           # walkway stringers, rail posts & mounting plates
    "galv_steel": "#8d969c",      # slanted trash/debris screen bars & frame
    "cedar": "#7d5b3e",           # timber walkway planks & handrail
    "cedar_weathered": "#907052", # alternating sun-weathered center plank
    "water": "#5690a3",           # translucent pond spill & cascade sheet
}


def build():
    oc.reset()
    m = {}
    for role, c in COLOURS.items():
        rough = 0.12 if role == "water" else (0.45 if role in ("steel", "galv_steel") else 0.88)
        mat = oc.mat(role, c, rough=rough)
        if role == "water":
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            bsdf.inputs["Alpha"].default_value = 0.62
            mat.diffuse_color = (mat.diffuse_color[0], mat.diffuse_color[1], mat.diffuse_color[2], 0.62)
        m[role] = mat

    b = Build("kit_pond_weir", solid_name=None)
    b.first = m["concrete"]

    # --- 1. Concrete Weir Apron, Wing Abutments & Stepped Spillway (3.00 m wide) ---
    b.box((0.0, 0.07, 0.02), (3.00, 0.14, 1.32), m["concrete_wet"])     # foundation apron
    b.box((0.0, 0.15, 0.63), (2.26, 0.14, 0.10), m["concrete_wet"])     # downstream basin lip
    # Left & right concrete abutment wing walls framing the 2.16 m central spillway.
    for sx in (-1.29, 1.29):
        b.box((sx, 0.44, 0.02), (0.42, 0.86, 1.26), m["concrete"])
        b.box((sx, 0.875, 0.02), (0.46, 0.04, 1.30), m["concrete"])     # beveled coping cap
    # Central spillway crest & two-step cascade blocks.
    b.box((0.0, 0.34, -0.30), (2.18, 0.46, 0.46), m["concrete"])        # weir crest (top y = 0.57)
    b.box((0.0, 0.25, 0.04), (2.18, 0.28, 0.26), m["concrete_wet"])     # mid spill step (top y = 0.39)
    b.box((0.0, 0.16, 0.30), (2.18, 0.12, 0.28), m["concrete_wet"])     # lower chute (top y = 0.22)

    # Translucent flowing water film pooling upstream and cascading over the weir steps.
    b.box((0.0, 0.59, -0.44), (2.14, 0.04, 0.34), m["water"])           # upstream crest pool
    b.slab([(-1.07, -0.10), (1.07, -0.10), (1.07, 0.48), (-1.07, 0.48)],
           0.16, 0.60, m["water"],
           bottom_y=[0.55, 0.55, 0.18, 0.18],
           top_y=[0.60, 0.60, 0.23, 0.23])
    b.box((0.0, 0.19, 0.52), (2.14, 0.04, 0.20), m["water"])            # stilling pool sheet

    # --- 2. Slanted Galvanized-Steel Debris / Trash Screen Across the 2.16 m Spill ---
    # Perimeter frame spanning between the abutments, angled gently backward (-Z to +Z).
    b.box((0.0, 0.59, -0.44), (2.18, 0.045, 0.045), m["galv_steel"])    # bottom screen sill
    b.box((0.0, 0.84, -0.18), (2.18, 0.045, 0.045), m["galv_steel"])    # top screen header
    for sx in (-1.06, 1.06):
        b.beam((sx, 0.59, -0.44), (sx, 0.84, -0.18), 0.042, 0.042, m["galv_steel"])
    # Thirteen slanted vertical debris-screen bars spaced 0.16 m on center.
    for i in range(13):
        bx = -0.96 + i * 0.16
        b.beam((bx, 0.59, -0.44), (bx, 0.84, -0.18), 0.032, 0.032, m["galv_steel"])

    # --- 3. Timber Walkway Plank Over the Weir (+Z side of crest, y = 0.94 m) ---
    WZ = 0.24
    # Two dark-steel bridge stringers bolted onto the concrete abutments.
    for dz in (-0.22, 0.22):
        b.box((0.0, 0.91, WZ + dz), (2.96, 0.065, 0.065), m["steel"])
    # Three wide cedar walkway planks spanning 3.12 m across the weir with 2 cm drainage slots.
    for dz, pmat in ((-0.20, m["cedar"]), (0.0, m["cedar_weathered"]), (0.20, m["cedar"])):
        b.box((0.0, 0.965, WZ + dz), (3.12, 0.048, 0.18), pmat)
    # Steel hold-down tie plates on both abutments.
    for sx in (-1.29, 1.29):
        b.box((sx, 0.91, WZ), (0.14, 0.04, 0.62), m["steel"])
    # Single downstream safety handrail along the +Z edge of the walkway plank.
    RZ = WZ + 0.30
    for px in (-1.29, 0.0, 1.29):
        b.box((px, 1.44, RZ), (0.048, 0.98, 0.048), m["steel"])
    b.box((0.0, 1.94, RZ), (2.78, 0.05, 0.09), m["cedar"])              # cedar top rail
    b.box((0.0, 1.48, RZ), (2.62, 0.034, 0.034), m["steel"])            # mid steel rail

    notes = (
        "Branches Roof Forest & Pond (31/36): Concrete pond weir (`kit_pond_weir`, "
        "3.12 x 1.32 x 1.97 m, +Z downstream front, <= 1500 tris). 3.00 m wide concrete weir "
        "with flared abutments, stepped spill & translucent water sheet, slanted galvanized "
        "debris screen across the spill, and a timber walkway plank with downstream rail over it."
    )
    record = oc.export("kit_pond_weir", [b.seen], notes=notes)
    oc.preview("kit_pond_weir", record["size_m"],
               shots=(("front", 32, 22), ("back", 212, 22)),
               middle=bl((0.0, 0.78, 0.0)))


if __name__ == "__main__":
    build()
