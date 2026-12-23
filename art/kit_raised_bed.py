"""Branches Public Places — Garden (26/36, <= 1500 tris, 2 PARTS: kit_raised_bed + Cloth):
Timber raised garden bed (`kit_raised_bed`) with half-drawn frost cloth (`Cloth`).

4 x 8 ft (1.22 x 2.44 m) cedar timber raised bed, 0.60 m high, with wide sit-on cap rim,
corner steel brackets, dark soil ridges, staked tomato plants & leafy greens, galvanized
garden hoops over the east half, and a translucent milky-white frost cloth half drawn over
the hoops as a separate toggleable part named `Cloth`.
Origin on floor/ground at middle, +Z visitor front. Every member >= 3 cm. No text or logo.

Run with:  python3 art/build.py kit_raised_bed
Writes mods/base/models/kit_raised_bed.glb and art/data/kit_raised_bed.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "cedar": "#7c5838",           # heavy timber raised-bed planks & corner posts
    "cedar_cap": "#8f6845",       # lighter weathered sit-on top ledge & garden stakes
    "steel": "#323940",           # corner L-brackets & frost-cloth weights
    "hoop_steel": "#8e969c",      # galvanized garden hoop arches
    "soil": "#3a291c",            # dark garden compost/soil bed
    "foliage_dark": "#2d5a38",    # tomato foliage & kale leaves
    "foliage_bright": "#558246",  # lettuce rosettes & tender shoots
    "tomato": "#b83a2c",          # heirloom tomatoes on staked vines
    "frost_cloth": "#eeede5",     # translucent spun agricultural frost cloth
}


def arch_pts(x, z_half, y_base, y_peak):
    """Five-point arch profile across Z at given X."""
    return [
        (x, y_base, -z_half),
        (x, y_base + (y_peak - y_base) * 0.68, -z_half * 0.72),
        (x, y_peak, 0.0),
        (x, y_base + (y_peak - y_base) * 0.68, z_half * 0.72),
        (x, y_base, z_half),
    ]


def build():
    oc.reset()
    m = {}
    for role, c in COLOURS.items():
        rough = 0.48 if role in ("steel", "hoop_steel") else (0.70 if role == "tomato" else 0.90)
        mat = oc.mat(role, c, rough=rough)
        if role == "frost_cloth":
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            bsdf.inputs["Alpha"].default_value = 0.74
            mat.diffuse_color = (mat.diffuse_color[0], mat.diffuse_color[1], mat.diffuse_color[2], 0.74)
        m[role] = mat

    b = Build("kit_raised_bed")
    b.first = m["cedar"]

    # --- 1. Timber Raised Bed Frame (2.44 m long x 1.22 m wide x 0.60 m high) ---
    # Three stacked horizontal timber courses on all four sides (leaving subtle 8 mm plank shadow lines).
    for cy in (0.095, 0.285, 0.475):
        for sz in (-0.58, 0.58):
            b.box((0.0, cy, sz), (2.40, 0.175, 0.06), m["cedar"])
        for sx in (-1.19, 1.19):
            b.box((sx, cy, 0.0), (0.06, 0.175, 1.16), m["cedar"])
    # Six interior structural timber posts tucked inside the plank walls + outer steel corner brackets.
    for sx in (-1.14, 0.0, 1.14):
        for sz in (-0.53, 0.53):
            b.box((sx, 0.29, sz), (0.08, 0.56, 0.08), m["cedar"])
    for sx in (-1.205, 1.205):
        for sz in (-0.595, 0.595):
            b.box((sx, 0.29, sz), (0.045, 0.56, 0.045), m["steel"])
    # Wide cedar sit-on cap ledge around top perimeter (y = 0.56 .. 0.60 m).
    for sz in (-0.56, 0.56):
        b.box((0.0, 0.58, sz), (2.44, 0.04, 0.10), m["cedar_cap"])
    for sx in (-1.17, 1.17):
        b.box((sx, 0.58, 0.0), (0.10, 0.04, 1.02), m["cedar_cap"])

    # --- 2. Dark Garden Soil & Planting Ridges ---
    b.box((0.0, 0.27, 0.0), (2.28, 0.52, 1.06), m["soil"])
    for rz in (-0.26, 0.26):
        b.box((0.0, 0.545, rz), (2.16, 0.05, 0.34), m["soil"])

    # --- 3. Garden Plant Shapes ---
    # West/open half (x = -0.92 .. -0.14): three staked tomato plants with organic faceted foliage & fruit.
    for tx, tz in ((-0.86, -0.24), (-0.50, 0.22), (-0.18, -0.20)):
        b.box((tx, 0.92, tz), (0.036, 0.84, 0.036), m["cedar_cap"])      # wooden garden stake
        b.seen.disc(bl((tx, 0.70, tz)), 0.17, 0.22, m["foliage_dark"], axis="z", sides=6)
        b.seen.disc(bl((tx + 0.03, 0.90, tz - 0.02)), 0.14, 0.20, m["foliage_bright"], axis="z", sides=6)
        b.seen.disc(bl((tx - 0.02, 1.06, tz + 0.02)), 0.10, 0.14, m["foliage_dark"], axis="z", sides=6)
        b.box((tx + 0.12, 0.78, tz + 0.10), (0.06, 0.06, 0.06), m["tomato"])
        b.box((tx - 0.10, 0.92, tz + 0.09), (0.055, 0.055, 0.055), m["tomato"])
    # Open-side low herb/lettuce rosettes.
    for lx, lz in ((-0.88, 0.26), (-0.54, -0.26), (-0.22, 0.26)):
        b.seen.disc(bl((lx, 0.61, lz)), 0.14, 0.11, m["foliage_bright"], axis="z", sides=6)
        b.seen.disc(bl((lx, 0.67, lz)), 0.09, 0.07, m["foliage_dark"], axis="z", sides=6)
    # East/covered half (x = +0.20 .. +0.96): neat rows of leafy greens under the frost cloth.
    for gx in (0.24, 0.58, 0.92):
        for gz, fmat in ((-0.26, m["foliage_dark"]), (0.26, m["foliage_bright"])):
            b.seen.disc(bl((gx, 0.62, gz)), 0.13, 0.12, fmat, axis="z", sides=6)

    # --- 4. Galvanized Hoop-Tunnel Arches (over east half of bed) ---
    for hx in (0.06, 0.58, 1.10):
        pts = arch_pts(hx, 0.54, 0.58, 1.20)
        for i in range(len(pts) - 1):
            b.beam(pts[i], pts[i + 1], 0.032, 0.032, m["hoop_steel"])

    # --- 5. Separate Part: `Cloth` (frost cloth half drawn over east hoops) ---
    cloth = oc.Part("Cloth", origin=bl((0.58, 0.60, 0.0)))
    # Four-panel arched canopy spanning x = +0.02 .. +1.14 (just outside the steel hoops).
    p_west = arch_pts(0.02, 0.565, 0.59, 1.23)
    p_east = arch_pts(1.14, 0.565, 0.59, 1.23)
    for i in range(len(p_west) - 1):
        # Midpoint & vector of this canopy facet across Z; span full X length 1.12 m.
        y0, z0 = p_west[i][1], p_west[i][2]
        y1, z1 = p_west[i + 1][1], p_west[i + 1][2]
        # Build thick cloth panel between (y0, z0) and (y1, z1) from x = 0.02 to 1.14 using beam along Z
        #Wait: beam takes 2 endpoints and cross-section (w, h); use beam from (0.58, y0, z0) to (0.58, y1, z1) with width 1.14 m and thickness 0.032 m!
        cloth.beam(bl((0.58, y0, z0)), bl((0.58, y1, z1)), 1.14, 0.032, m["frost_cloth"])
    # Closed east end flap (x = +1.12 .. +1.155) using exact arch outline in Y-Z plane.
    end_outline = [(bl(pt)[1], bl(pt)[2]) for pt in arch_pts(1.155, 0.555, 0.59, 1.22)]
    cloth.plate(1.155, end_outline, 0.035, m["frost_cloth"], side=1)
    # Bunched/folded frost-cloth gathering roll along the half-drawn west opening edge (x = +0.02).
    for i in range(len(p_west) - 1):
        cloth.beam(bl(p_west[i]), bl(p_west[i + 1]), 0.068, 0.055, m["frost_cloth"])
    # Dark steel anchor clips/bars holding the cloth edges along the timber rim.
    for sz in (-0.565, 0.565):
        cloth.box(bl((0.58, 0.615, sz)), (1.12, 0.036, 0.036), m["steel"])

    # --- 6. Solid: the bed to its cap, and the hoop tunnel under the cloth (until 2026-12-22 it had none, and a player
    # walked through the timber). The plants are soft. ---
    b.hit((0.0, 0.30, 0.0), (2.44, 0.60, 1.22))
    b.solid.plate(1.155, end_outline, 1.135, m["cedar"], side=1)

    notes = (
        "Branches Garden (26/36): Timber raised garden bed (`kit_raised_bed`, 2.44 x 1.22 x 1.25 m, "
        "+Z front, 2 parts: `kit_raised_bed` + `Cloth`, <= 1500 tris). 4 x 8 ft cedar raised bed "
        "0.60 m high with corner steel brackets, sit-on cap ledge, soil ridges, staked tomatoes "
        "and leafy greens, galvanized hoops, and a half-drawn translucent frost cloth (`Cloth`). "
        "Solid: the bed to its cap and the hoop tunnel."
    )
    record = oc.export("kit_raised_bed", [b.seen, cloth, b.solid], notes=notes)
    oc.preview("kit_raised_bed", record["size_m"],
               shots=(("front", 30, 22), ("back", 210, 22)),
               middle=bl((0.0, 0.58, 0.0)))


if __name__ == "__main__":
    build()
