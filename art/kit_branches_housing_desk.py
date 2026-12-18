"""Branches Public Places — Station Level (25/36, <= 1500 tris, ONE SEEN PART):
Housing office desk, chairs, tower model under acrylic hood & leaflet rack (`kit_branches_housing_desk`).

Center: warm-oak & Branches-green housing office desk with side drawer pedestals, monitor,
desk lamp, staff chair behind, and two visitor chairs facing the desk from the +Z visitor side.
Right: gallery plinth supporting a full octagonal stepped scale model of a Branches tower under
a clear translucent acrylic hood.
Left: standing oak-and-steel leaflet rack with three tiered pockets stocked with blank brochures.
Origin on floor at middle, +Z visitor front. Every member >= 3 cm. No text, brand, or logo.

Run with:  python3 art/build.py kit_branches_housing_desk
Writes mods/base/models/kit_branches_housing_desk.glb and art/data/kit_branches_housing_desk.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "oak": "#856242",             # desk top, plinth accents, chair frames & rack sides
    "branches_green": "#254a43",  # desk apron, chair upholstery & plinth body
    "brass": "#bd944c",           # drawer pulls, desk lamp & plinth collar
    "terrazzo": "#dad5c9",        # plinth top & tower model floor slabs
    "steel": "#323940",           # toe-kicks, monitor, chair legs & rack frame
    "stone": "#6e7372",           # model site base
    "forest_green": "#3a6b48",    # model roof forest & brochure accent
    "pond_blue": "#4c869c",       # model roof pond
    "acrylic": "#b8dae0",         # clear translucent acrylic model hood
    "sign_panel": "#f2ece0",      # blank leaflets, desktop folders & rack header
}


def chair(b, m, cx, cz, face_sign):
    """Sturdy Branches office chair facing `face_sign` along Z (+1 = +Z, -1 = -Z)."""
    # Four oak legs (4.2 cm square) from y = 0 to y = 0.44.
    for sx in (-0.21, 0.21):
        for sz in (-0.21, 0.21):
            b.box((cx + sx, 0.22, cz + sz), (0.042, 0.44, 0.042), m["oak"])
    # Upholstered seat cushion & frame.
    b.box((cx, 0.46, cz), (0.48, 0.07, 0.48), m["branches_green"])
    # Backrest posts & upholstered back pad on the -face_sign edge.
    bz = cz - face_sign * 0.21
    for sx in (-0.21, 0.21):
        b.box((cx + sx, 0.68, bz), (0.042, 0.42, 0.042), m["oak"])
    b.box((cx, 0.75, bz + face_sign * 0.015), (0.44, 0.26, 0.05), m["branches_green"])
    # Side armrests.
    for sx in (-0.22, 0.22):
        b.box((cx + sx, 0.62, cz), (0.042, 0.04, 0.44), m["oak"])


def build():
    oc.reset()
    m = {}
    for role, c in COLOURS.items():
        rough = 0.08 if role == "acrylic" else (0.34 if role in ("brass", "sign_panel", "pond_blue") else (0.50 if role in ("steel", "terrazzo") else 0.84))
        mat = oc.mat(role, c, rough=rough)
        if role == "acrylic":
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            bsdf.inputs["Alpha"].default_value = 0.20
            mat.diffuse_color = (mat.diffuse_color[0], mat.diffuse_color[1], mat.diffuse_color[2], 0.20)
        m[role] = mat

    b = Build("kit_branches_housing_desk", solid_name=None)
    b.first = m["oak"]

    # --- 1. Housing Office Desk (center, x = -0.25, z = -0.18, 1.84 x 0.84 x 0.76 m) ---
    DX, DZ = -0.25, -0.18
    # Left & right drawer pedestals (steel plinth + green cabinet + brass pulls).
    for sx in (-0.66, 0.66):
        b.box((DX + sx, 0.05, DZ), (0.44, 0.10, 0.74), m["steel"])
        b.box((DX + sx, 0.41, DZ), (0.46, 0.62, 0.76), m["branches_green"])
        # Drawer pulls on staff side (-Z).
        for py in (0.26, 0.44, 0.60):
            b.box((DX + sx, py, DZ - 0.385), (0.14, 0.032, 0.032), m["brass"])
    # Front modesty panel on visitor side (+Z) with oak inlay.
    b.box((DX, 0.44, DZ + 0.32), (0.94, 0.56, 0.04), m["branches_green"])
    b.box((DX, 0.44, DZ + 0.345), (0.78, 0.44, 0.032), m["oak"])
    # Warm oak desktop (y = 0.72 .. 0.77 m).
    b.box((DX, 0.745, DZ), (1.88, 0.05, 0.84), m["oak"])
    # Desktop fittings: monitor, brass desk lamp & blank brochure folder stack.
    b.box((DX - 0.34, 0.80, DZ - 0.10), (0.16, 0.06, 0.16), m["steel"])
    b.box((DX - 0.34, 0.90, DZ - 0.14), (0.04, 0.18, 0.04), m["steel"])
    b.box((DX - 0.34, 1.03, DZ - 0.12), (0.46, 0.28, 0.036), m["steel"])
    # Brass banker/office lamp on right corner of desk.
    b.seen.disc(bl((DX + 0.66, 0.79, DZ - 0.18)), 0.08, 0.04, m["brass"], axis="z", sides=8)
    b.box((DX + 0.66, 0.94, DZ - 0.18), (0.034, 0.28, 0.034), m["brass"])
    b.box((DX + 0.60, 1.07, DZ - 0.14), (0.18, 0.07, 0.12), m["branches_green"])
    # Blank application folder stack near front edge.
    b.box((DX + 0.20, 0.79, DZ + 0.18), (0.24, 0.04, 0.30), m["sign_panel"])

    # Two visitor chairs facing the desk (-Z) + one staff chair behind desk (+Z).
    chair(b, m, DX - 0.44, DZ + 0.74, -1)
    chair(b, m, DX + 0.44, DZ + 0.74, -1)
    chair(b, m, DX, DZ - 0.72, 1)

    # --- 2. Tower Model Under Acrylic Hood on Plinth (right side, x = +1.34, z = -0.10) ---
    PX, PZ = 1.34, -0.10
    b.box((PX, 0.06, PZ), (0.76, 0.12, 0.76), m["steel"])            # toe-kick
    b.box((PX, 0.50, PZ), (0.82, 0.76, 0.82), m["branches_green"])   # plinth carcass
    b.box((PX, 0.50, PZ + 0.405), (0.64, 0.58, 0.036), m["oak"])     # front oak panel
    b.box((PX, 0.885, PZ), (0.84, 0.034, 0.84), m["brass"])          # brass collar
    b.box((PX, 0.925, PZ), (0.86, 0.045, 0.86), m["terrazzo"])       # display deck
    # Full octagonal scale model of a Branches tower (y = 0.95 .. 1.66 m).
    b.seen.disc(bl((PX, 0.975, PZ)), 0.31, 0.05, m["stone"], axis="z", sides=8)
    b.seen.disc(bl((PX, 1.045, PZ)), 0.27, 0.09, m["branches_green"], axis="z", sides=8)
    # Four stepped residential rings alternating cream slabs and warm oak facades.
    for ry, rr in ((1.135, 0.25), (1.245, 0.23), (1.355, 0.21), (1.465, 0.19)):
        b.seen.disc(bl((PX, ry, PZ)), rr, 0.075, m["oak"], axis="z", sides=8)
        b.seen.disc(bl((PX, ry + 0.052, PZ)), rr + 0.012, 0.032, m["terrazzo"], axis="z", sides=8)
    # Miniature roof forest crown & blue pond.
    b.box((PX + 0.04, 1.545, PZ + 0.03), (0.12, 0.032, 0.12), m["pond_blue"])
    for tx, tz, th in ((-0.08, -0.06, 0.11), (0.01, -0.09, 0.13), (-0.09, 0.06, 0.09), (0.09, -0.06, 0.10)):
        b.box((PX + tx, 1.53 + th * 0.5, PZ + tz), (0.075, th, 0.075), m["forest_green"])
    # Clear frameless acrylic hood (brass seating trim at base + 5 translucent panes).
    HR = 0.37
    HH = 0.84
    HYC = 0.95 + HH * 0.5
    b.box((PX, 0.965, PZ), (HR * 2 + 0.02, 0.032, HR * 2 + 0.02), m["brass"])
    b.box((PX, HYC, PZ + HR), (HR * 2, HH, 0.030), m["acrylic"])
    b.box((PX, HYC, PZ - HR), (HR * 2, HH, 0.030), m["acrylic"])
    b.box((PX - HR, HYC, PZ), (0.030, HH, HR * 2), m["acrylic"])
    b.box((PX + HR, HYC, PZ), (0.030, HH, HR * 2), m["acrylic"])
    b.box((PX, 0.95 + HH, PZ), (HR * 2, 0.030, HR * 2), m["acrylic"])

    # --- 3. Standing Rack of Blank Leaflets (left side, x = -1.68, z = -0.08) ---
    LX, LZ = -1.68, -0.08
    b.box((LX, 0.03, LZ), (0.62, 0.06, 0.42), m["steel"])            # weighted base
    for sx in (-0.27, 0.27):
        b.box((LX + sx, 0.72, LZ - 0.06), (0.042, 1.38, 0.05), m["oak"])
    b.box((LX, 0.76, LZ - 0.10), (0.52, 1.18, 0.032), m["branches_green"])  # backboard
    # Three tiered brochure pockets stocked with blank folded leaflets.
    for ty in (0.46, 0.76, 1.06):
        b.box((LX, ty, LZ + 0.02), (0.52, 0.036, 0.16), m["steel"])
        b.box((LX, ty + 0.06, LZ + 0.09), (0.52, 0.08, 0.032), m["brass"])  # front retainer bar
        for px, pmat in ((-0.15, m["sign_panel"]), (0.0, m["forest_green"]), (0.15, m["sign_panel"])):
            b.box((LX + px, ty + 0.12, LZ + 0.02), (0.12, 0.20, 0.045), pmat)
    # Blank top header card on leaflet rack.
    b.box((LX, 1.42, LZ - 0.06), (0.58, 0.18, 0.036), m["sign_panel"])

    notes = (
        "Branches Station Level (25/36): Housing office set (`kit_branches_housing_desk`, "
        "~3.76 x 1.96 x 1.81 m, +Z visitor front, <= 1500 tris). Warm oak & deep green office "
        "desk with monitor, lamp, staff chair & two visitor chairs facing it, an octagonal "
        "Branches tower scale model under a clear acrylic hood on a plinth, and a standing "
        "tiered rack of blank leaflets."
    )
    record = oc.export("kit_branches_housing_desk", [b.seen], notes=notes)
    oc.preview("kit_branches_housing_desk", record["size_m"],
               shots=(("front", 28, 18), ("back", 208, 18)),
               middle=bl((-0.10, 0.85, -0.05)))


if __name__ == "__main__":
    build()
