"""Branches Public Places — Station Level (24/36, <= 1500 tris, ONE SEEN PART):
Exhibit room glass vitrine with cutaway tower model & wall board case (`kit_branches_exhibit_case`).

Left/center: gallery plinth in Branches deep green, warm oak, brushed brass, and terrazzo
supporting a translucent glass display case housing a stacked cutaway scale model of a
Branches tower (stepped residential rings sliced open toward +Z to reveal the stacked decks,
central steel-and-brass core shaft, garden terrace, roof forest, and pond).
Right: matching museum wall display cabinet on a grounded console holding a framed blank
exhibit board (`sign_panel`) behind glass beneath a gallery light valance.
Origin on floor at middle, +Z visitor front. Every member >= 3 cm. No text, brand, or logo.

Run with:  python3 art/build.py kit_branches_exhibit_case
Writes mods/base/models/kit_branches_exhibit_case.glb and art/data/kit_branches_exhibit_case.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "branches_green": "#254a43",  # gallery plinth & wall case carcass
    "oak": "#856242",             # oak plinth panels & model timber accents
    "brass": "#bd944c",           # gallery trim, vitrine collar & frame
    "terrazzo": "#dad5c9",        # display deck & tower model concrete slabs
    "steel": "#323940",           # toe-kick, vitrine mullions & core shaft
    "stone": "#6e7372",           # tower model site plinth
    "forest_green": "#3a6b48",    # cutaway model garden terrace & roof forest
    "pond_blue": "#4c869c",       # cutaway model roof pond
    "glass": "#a8ced4",           # translucent vitrine & wall-case glazing
    "sign_panel": "#f2ece0",      # blank framed exhibit board & plinth label
}


def build():
    oc.reset()
    m = {}
    for role, c in COLOURS.items():
        rough = 0.10 if role == "glass" else (0.34 if role in ("brass", "sign_panel", "pond_blue") else (0.50 if role in ("steel", "terrazzo") else 0.84))
        mat = oc.mat(role, c, rough=rough)
        if role == "glass":
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            bsdf.inputs["Alpha"].default_value = 0.22
            mat.diffuse_color = (mat.diffuse_color[0], mat.diffuse_color[1], mat.diffuse_color[2], 0.22)
        m[role] = mat

    b = Build("kit_branches_exhibit_case", solid_name=None)
    b.first = m["branches_green"]

    # --- 1. Freestanding Glass Vitrine on Plinth (left/center, x = -0.72, z = 0.06) ---
    VX, VZ = -0.72, 0.06
    b.box((VX, 0.07, VZ), (1.24, 0.14, 1.24), m["steel"])            # recessed toe-kick
    b.box((VX, 0.53, VZ), (1.32, 0.78, 1.32), m["branches_green"])   # main plinth body
    b.box((VX, 0.53, VZ + 0.65), (1.08, 0.62, 0.04), m["oak"])       # front oak inset panel
    b.box((VX - 0.65, 0.53, VZ), (0.04, 0.62, 1.08), m["oak"])       # left oak inset panel
    b.box((VX + 0.65, 0.53, VZ), (0.04, 0.62, 1.08), m["oak"])       # right oak inset panel
    b.box((VX, 0.91, VZ), (1.34, 0.036, 1.34), m["brass"])           # brass reveal band
    b.box((VX, 0.955, VZ), (1.36, 0.05, 1.36), m["terrazzo"])        # terrazzo display deck
    # Blank museum label plaque on front deck edge.
    b.box((VX, 0.995, VZ + 0.56), (0.38, 0.034, 0.14), m["sign_panel"])

    # --- 2. Cutaway Architectural Scale Model of a Branches Tower (inside vitrine) ---
    # Site base & station-level podium (octagonal discs).
    b.seen.disc(bl((VX, 1.01, VZ)), 0.46, 0.06, m["stone"], axis="z", sides=8)
    b.seen.disc(bl((VX, 1.09, VZ)), 0.40, 0.10, m["branches_green"], axis="z", sides=8)
    # Central vertical lift & utilities core shaft visible through the +Z cutaway slice.
    b.box((VX, 1.48, VZ - 0.02), (0.14, 0.80, 0.14), m["steel"])
    b.box((VX, 1.48, VZ + 0.055), (0.05, 0.74, 0.032), m["brass"])   # exposed elevator rail
    # Five stacked C-shaped cutaway residential rings (sliced open toward +Z).
    tiers = [
        (1.17, 0.37, 0.13, m["oak"]),
        (1.31, 0.35, 0.13, m["oak"]),
        (1.45, 0.32, 0.13, m["oak"]),
        (1.59, 0.29, 0.13, m["oak"]),
        (1.73, 0.26, 0.13, m["oak"]),
    ]
    for y_floor, rad, h_tier, wall_mat in tiers:
        # C-shaped terrazzo floor plate (back + left + right wings, leaving +Z core open).
        b.box((VX, y_floor, VZ - rad * 0.48), (rad * 2.0, 0.032, rad * 0.92), m["terrazzo"])
        for sx in (-1, 1):
            b.box((VX + sx * rad * 0.62, y_floor, VZ + rad * 0.18), (rad * 0.76, 0.032, rad * 0.62), m["terrazzo"])
        # Back & side perimeter ring walls rising from floor slab.
        yw = y_floor + h_tier * 0.5 + 0.01
        b.box((VX, yw, VZ - rad * 0.90), (rad * 1.92, h_tier, 0.045), wall_mat)
        for sx in (-1, 1):
            b.box((VX + sx * rad * 0.94, yw, VZ - rad * 0.18), (0.045, h_tier, rad * 1.44), wall_mat)
            # Clean cream cut-face strips along the front cutaway plane.
            b.box((VX + sx * rad * 0.78, yw, VZ + rad * 0.48), (rad * 0.36, h_tier * 0.88, 0.036), m["terrazzo"])
    # Miniature garden terrace greenery on tier 1 (+Z side shelves) and lush roof forest + pond on top.
    for sx in (-1, 1):
        b.box((VX + sx * 0.24, 1.215, VZ + 0.10), (0.14, 0.055, 0.12), m["forest_green"])
    b.box((VX, 1.86, VZ - 0.06), (0.54, 0.04, 0.48), m["terrazzo"])  # roof slab
    b.box((VX + 0.08, 1.895, VZ - 0.02), (0.20, 0.034, 0.22), m["pond_blue"])  # roof pond
    for tx, tz, th in ((-0.14, -0.14, 0.14), (-0.04, -0.18, 0.17), (-0.16, 0.04, 0.12), (0.16, -0.16, 0.13)):
        b.box((VX + tx, 1.88 + th * 0.5, VZ + tz), (0.11, th, 0.11), m["forest_green"])

    # --- 3. Glass Vitrine Hood (framed corner mullions + translucent panes) ---
    VH = 1.18
    VY0 = 0.98
    VYC = VY0 + VH * 0.5
    HR = 0.62
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.box((VX + sx * HR, VYC, VZ + sz * HR), (0.036, VH, 0.036), m["steel"])
    # Top frame collar.
    for sz in (-1, 1):
        b.box((VX, VY0 + VH, VZ + sz * HR), (HR * 2 + 0.04, 0.036, 0.036), m["steel"])
    for sx in (-1, 1):
        b.box((VX + sx * HR, VY0 + VH, VZ), (0.036, 0.036, HR * 2 + 0.04), m["steel"])
    # Five translucent glass hood panes (3.0 cm).
    b.box((VX, VYC, VZ + HR), (HR * 2 - 0.04, VH - 0.04, 0.030), m["glass"])
    b.box((VX, VYC, VZ - HR), (HR * 2 - 0.04, VH - 0.04, 0.030), m["glass"])
    b.box((VX - HR, VYC, VZ), (0.030, VH - 0.04, HR * 2 - 0.04), m["glass"])
    b.box((VX + HR, VYC, VZ), (0.030, VH - 0.04, HR * 2 - 0.04), m["glass"])
    b.box((VX, VY0 + VH, VZ), (HR * 2 - 0.04, 0.030, HR * 2 - 0.04), m["glass"])

    # --- 4. Wall Display Case Beside Vitrine for a Framed Board (right, x = +0.86, z = -0.32) ---
    WX, WZ = 0.86, -0.32
    b.box((WX, 0.07, WZ), (1.28, 0.14, 0.34), m["steel"])             # console toe-kick
    b.box((WX, 0.49, WZ), (1.34, 0.70, 0.38), m["branches_green"])    # lower console
    b.box((WX, 0.49, WZ + 0.185), (1.14, 0.54, 0.036), m["oak"])      # oak console panel
    b.box((WX, 0.86, WZ + 0.01), (1.38, 0.045, 0.42), m["terrazzo"])  # console ledge
    # Recessed wall-case cabinet box & top gallery light valance.
    b.box((WX, 1.50, WZ - 0.14), (1.34, 1.24, 0.045), m["branches_green"])  # rear backing
    for sx in (-1, 1):
        b.box((WX + sx * 0.65, 1.50, WZ - 0.04), (0.045, 1.24, 0.24), m["oak"])
    b.box((WX, 2.13, WZ + 0.02), (1.38, 0.055, 0.34), m["oak"])       # overhanging hood
    b.box((WX, 2.11, WZ + 0.175), (1.36, 0.034, 0.034), m["brass"])   # brass hood trim
    # Framed blank exhibit board inside the wall case (steel frame + blank sign_panel).
    b.box((WX, 1.49, WZ - 0.095), (1.10, 0.86, 0.040), m["steel"])
    b.box((WX, 1.49, WZ - 0.075), (1.00, 0.76, 0.036), m["sign_panel"])
    # Translucent glass front over the wall display case.
    b.box((WX, 1.49, WZ + 0.065), (1.24, 1.18, 0.030), m["glass"])

    notes = (
        "Branches Station Level (24/36): Exhibit room glass vitrine & wall board case "
        "(`kit_branches_exhibit_case`, ~2.95 x 1.38 x 2.18 m, +Z visitor front, <= 1500 tris). "
        "Glass case on plinth holding a stacked cutaway model of a Branches tower (central core, "
        "stepped C-shaped decks, roof forest & pond) beside a grounded wall case with framed blank board."
    )
    record = oc.export("kit_branches_exhibit_case", [b.seen], notes=notes)
    oc.preview("kit_branches_exhibit_case", record["size_m"],
               shots=(("front", 28, 16), ("back", 208, 16)),
               middle=bl((0.05, 1.05, -0.05)))


if __name__ == "__main__":
    build()
