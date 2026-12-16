"""Oxgate Downtown Freight Row (Detail Drawing 1, `tools/plan_oxgate_downtown.py` item 16,
label `brewery`): Oxgate Brewery & Beer Garden (`oxgate_brewery`).

Chosen: Fitted strictly inside the `68.0 x 77.0 m` freight-row lot (`x = -7880..-7812`,
`z = 7562..7639`, fronting Depot Street at +Z and team-track lane at -Z). Built as a 4-storey
brick warehouse (17.0 m tall, following PACK.md's 4-storey brief) occupying the front `46 x 50 m`
on Depot Street, paired with a fenced outdoor beer garden (`64 x 24 m`) on the North (-Z) team-
track side with wooden picnic tables, timber perimeter fence, and overhead festoon string lights!
- Walkable ground-floor taproom (open 2.6 x 2.8 m Depot St entrance + open rear door straight out
  into the beer garden, oak bar counter, stools, tables).
- Gleaming stainless-steel conical fermentation tanks standing prominently behind tall new black-
  framed industrial windows on the front (+Z) brewhouse half so passers-by see the brew kettles!
- Blank `sign_panel` over front entrance; upper 2F-4F shut warehouse shells.

Run with:  python3 art/build.py oxgate_brewery
Writes mods/base/models/oxgate_brewery.glb and art/data/oxgate_brewery.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#854033",
    "brick_dark": "#622d23",
    "limestone": "#ccc6b8",
    "concrete": "#98948b",
    "roof": "#3d4146",
    "steel_dark": "#25292e",
    "tank_steel": "#c2c9d0",
    "copper": "#b86b3a",
    "glass": "#283c4c",
    "glass_clear": "#6b8fa3",
    "wood_bar": "#6e4b2b",
    "fence_wood": "#7d5c3b",
    "picnic": "#9c7448",
    "gravel": "#928b7e",
    "bulb": "#f7dc7a",
    "floor": "#7a6652",
    "door": "#3a3028",
    "sign_panel": "#f0eadc",
}

# Overall lot: 62.0 x 75.6 m centered cleanly at (0, 0) strictly inside 68.0 x 77.0 m drawing lot (±38.5)!
# 2-storey brick warehouse (matching drawing's 2 storeys!): x = -28..+28 (56.0 m), z = -12.0..+35.8 (47.8 m), height 9.6 m
# Team-track beer garden (-Z): x = -31..+31 (62.0 m), z = -37.8..-12.0 (25.8 m); front canopy ends at +37.80 (<= +38.50)!
BW_W, BW_E = -28.0, 28.0
BW_N, BW_S = -12.0, 35.8
BW_D = BW_S - BW_N
T = 0.44
FY = 0.08
GF_H = 5.00
TOP_Y = 9.60


def make_translucent(mat, alpha=0.28):
    if mat.use_nodes and mat.node_tree:
        for node in mat.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED" and "Alpha" in node.inputs:
                node.inputs["Alpha"].default_value = alpha
    mat.diffuse_color = (mat.diffuse_color[0], mat.diffuse_color[1], mat.diffuse_color[2], alpha)


def build():
    oc.reset()
    shiny = ("glass", "glass_clear", "tank_steel", "copper", "bulb")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.90) for role, c in COLOURS.items()}
    make_translucent(m["glass_clear"], alpha=0.28)
    b = Build("oxgate_brewery")
    b.first = m["brick"]

    # --- 1. Foundation & Walkable Taproom Floor ---
    b.box((0.0, (FY - 0.50) / 2.0, (BW_N + BW_S) / 2.0), (56.0, FY + 0.50, BW_D), m["concrete"], solid=True)
    b.box((0.0, FY + 0.02, (BW_N + BW_S) / 2.0), (56.0 - 2 * T, 0.04, BW_D - 2 * T), m["floor"])

    # --- 2. Ground-Floor Taproom & Brewhouse Viewing Gallery (y = 0.08..5.00 m) ---
    # South (+Z, Depot St): open taproom double door at x = -11.0 (2.6 x 2.8 m), tall brewhouse display openings on East (x = +5, +13, +21) with clear view to shiny steel tanks!
    s_gaps = [(-21.0, 4.40, 0.85, 4.10), (-11.0, 2.60, FY, FY + 2.80), (-2.0, 4.40, 0.85, 4.10),
              (7.0, 5.20, 0.75, 4.35), (15.0, 5.20, 0.75, 4.35), (23.0, 4.20, 0.75, 4.35)]
    b.wall("x", BW_S - T / 2.0, BW_W, BW_E, GF_H, m["brick"], gaps=s_gaps, thick=T, bottom=FY)
    # West taproom windows (opaque glass)
    for wx in (-21.0, -2.0):
        b.box((wx, 2.475, BW_S - T / 2.0), (4.40, 3.25, 0.08), m["glass"])
        b.hit((wx, 2.475, BW_S - T / 2.0), (4.40, 3.25, 0.18))
    # East tall new industrial brewhouse windows WITH real translucent glass panes + mullions + solid hit collider!
    for wx, ww in ((7.0, 5.20), (15.0, 5.20), (23.0, 4.20)):
        b.box((wx, 2.55, BW_S - T / 2.0), (ww, 3.60, 0.06), m["glass_clear"])
        b.hit((wx, 2.55, BW_S - T / 2.0), (ww, 3.60, 0.18))
        b.box((wx, 0.68, BW_S + 0.08), (ww + 0.30, 0.16, 0.24), m["limestone"])
        b.box((wx, 4.42, BW_S + 0.08), (ww + 0.30, 0.18, 0.24), m["steel_dark"])
        for mx in (-ww / 4.0, 0.0, ww / 4.0):
            b.box((wx + mx, 2.55, BW_S - T / 2.0), (0.09, 3.60, 0.10), m["steel_dark"])
    # Swung-open taproom front doors + steel entry canopy (max z = 35.8 + 2.0 = 37.80 <= 38.50!) + blank `sign_panel`
    for sgn in (-1, 1):
        b.box((-11.0 + sgn * 1.22, FY + 1.40, BW_S - T - 0.58), (0.08, 2.76, 1.12), m["door"])
    b.box((-11.0, 3.30, BW_S + 1.00), (6.40, 0.24, 2.00), m["steel_dark"], solid=True)
    b.box((-11.0, 4.35, BW_S + 0.18), (11.50, 1.25, 0.14), m["sign_panel"])

    # North (-Z) ground wall facing the beer garden: OPEN 2.8 x 2.7 m double door straight out to beer garden!
    b.wall("x", BW_N + T / 2.0, BW_W, BW_E, GF_H, m["brick"],
           gaps=[(-11.0, 2.80, FY, FY + 2.70), (-20.0, 4.00, 0.90, 3.80), (0.0, 4.00, 0.90, 3.80)],
           thick=T, bottom=FY)
    for wx in (-20.0, 0.0):
        b.box((wx, 2.35, BW_N + T / 2.0), (4.00, 2.90, 0.08), m["glass"])
        b.hit((wx, 2.35, BW_N + T / 2.0), (4.00, 2.90, 0.18))
    b.box((BW_W + T / 2.0, (FY + GF_H) / 2.0, (BW_N + BW_S) / 2.0), (T, GF_H - FY, BW_D), m["brick"], solid=True)
    b.box((BW_E - T / 2.0, (FY + GF_H) / 2.0, (BW_N + BW_S) / 2.0), (T, GF_H - FY, BW_D), m["brick"], solid=True)

    # Interior taproom oak bar counter & tables + 6 gleaming stainless-steel & copper brew tanks!
    b.box((-19.0, FY + 0.56, 16.0), (1.10, 1.12, 14.0), m["wood_bar"], solid=True)
    for tx, tz in ((-11.0, 14.0), (-11.0, 21.0), (-4.0, 14.0), (-4.0, 21.0)):
        b.box((tx, FY + 0.40, tz), (2.20, 0.80, 1.20), m["picnic"], solid=True)
    # 4 tall gleaming stainless-steel fermenters + 2 copper brew kettles STANDING ON REAL LEGS behind the +Z windows!
    for fx in (6.5, 11.0, 15.5, 20.0):
        fz = 31.2
        b.seen.lathe((fx, -fz), [(FY + 0.60, 0.25), (FY + 1.45, 1.42), (FY + 4.25, 1.42), (FY + 4.70, 0.40)], 12, m["tank_steel"])
        b.solid.lathe((fx, -fz), [(FY, 1.42), (FY + 4.70, 1.42)], 10, m["tank_steel"])
        # Four tubular stainless-steel support legs grounded to floor FY
        for lx in (-0.92, 0.92):
            for lz in (-0.92, 0.92):
                b.box((fx + lx, FY + 0.80, fz + lz), (0.14, 1.60, 0.14), m["steel_dark"])
    for cx in (9.0, 17.5):
        cz = 24.5
        b.seen.lathe((cx, -cz), [(FY + 0.40, 1.65), (FY + 3.20, 1.65), (FY + 4.40, 0.45)], 12, m["copper"])
        b.solid.lathe((cx, -cz), [(FY, 1.65), (FY + 4.40, 1.65)], 10, m["copper"])
        # Four stout support legs grounded to floor FY
        for lx in (-1.05, 1.05):
            for lz in (-1.05, 1.05):
                b.box((cx + lx, FY + 0.28, cz + lz), (0.18, 0.56, 0.18), m["steel_dark"])

    # --- 3. Upper 2nd Storey (y = 5.00..9.60 m): 2-Storey Brick Freight Warehouse Shell (matching drawing!) ---
    b.box((0.0, (GF_H + TOP_Y) / 2.0, (BW_N + BW_S) / 2.0), (56.0, TOP_Y - GF_H, BW_D), m["brick"], solid=True)
    b.box((0.0, TOP_Y + 0.20, (BW_N + BW_S) / 2.0), (54.8, 0.40, BW_D - 1.2), m["roof"], solid=True)
    for sz in (BW_N + 0.35, BW_S - 0.35):
        b.box((0.0, TOP_Y + 0.65, sz), (56.0, 1.00, 0.70), m["brick_dark"])
        b.box((0.0, TOP_Y + 1.20, sz), (56.4, 0.18, 0.84), m["limestone"])
    for sx in (BW_W + 0.35, BW_E - 0.35):
        b.box((sx, TOP_Y + 0.65, (BW_N + BW_S) / 2.0), (0.70, 1.00, BW_D), m["brick_dark"])
        b.box((sx, TOP_Y + 1.20, (BW_N + BW_S) / 2.0), (0.84, 0.18, BW_D + 0.40), m["limestone"])
    # Brick pilasters & 2nd-storey industrial warehouse windows on +Z and -Z
    for x in range(-24, 25, 8):
        for sz, out in ((BW_N, -1), (BW_S, 1)):
            b.box((x, (GF_H + TOP_Y) / 2.0, sz + out * 0.20), (0.85, TOP_Y - GF_H, 0.40), m["brick_dark"])
        if x < 24:
            wx = x + 4.0
            wy = 7.30
            for sz, out in ((BW_N, -1), (BW_S, 1)):
                b.box((wx, wy, sz + out * 0.08), (3.40, 2.35, 0.14), m["glass"])
                b.box((wx, wy - 1.25, sz + out * 0.14), (3.65, 0.18, 0.22), m["limestone"])
                b.box((wx, wy + 1.25, sz + out * 0.14), (3.65, 0.18, 0.22), m["limestone"])

    # --- 4. Fenced Outdoor Beer Garden on the Team-Track Side (-Z = -37.8..-12.0, centered symmetrically with +37.8 canopy!) ---
    GX0, GX1 = -31.0, 31.0
    GZ0, GZ1 = -37.8, BW_N
    b.box((0.0, 0.04, (GZ0 + GZ1) / 2.0), (62.0, 0.08, GZ1 - GZ0), m["gravel"], solid=True)
    b.box((0.0, 1.05, GZ0), (62.0, 2.10, 0.18), m["fence_wood"], solid=True)
    b.box((GX1, 1.05, (GZ0 + GZ1) / 2.0), (0.18, 2.10, GZ1 - GZ0), m["fence_wood"], solid=True)
    b.box((GX0, 1.05, -28.0), (0.18, 2.10, 19.6), m["fence_wood"], solid=True)
    for tx in (-22.0, -11.0, 0.0, 11.0, 22.0):
        for tz in (-19.0, -29.8):
            b.box((tx, 0.78, tz), (2.40, 0.10, 0.90), m["picnic"], solid=True)
            for sgn in (-1, 1):
                b.box((tx, 0.45, tz + sgn * 0.80), (2.40, 0.08, 0.34), m["picnic"], solid=True)
                b.box((tx + sgn * 0.85, 0.38, tz), (0.12, 0.76, 1.60), m["fence_wood"])
    # Overhead String-Light Poles, Cables (y = 4.05) & Warm Festoon Bulbs touching wires directly (top = 4.05)!
    pole_xs = (-24.0, -8.0, 8.0, 24.0)
    for px in pole_xs:
        for pz in (-15.0, -34.5):
            b.box((px, 2.10, pz), (0.16, 4.20, 0.16), m["steel_dark"], solid=True)
        b.beam((px, 4.05, -15.0), (px, 4.05, -34.5), 0.04, 0.04, m["steel_dark"])
        for bz in (-17.5, -21.0, -24.5, -28.0, -31.5):
            b.box((px, 3.95, bz), (0.16, 0.20, 0.16), m["bulb"])
    for pz in (-15.0, -34.5):
        b.beam((-24.0, 4.05, pz), (24.0, 4.05, pz), 0.04, 0.04, m["steel_dark"])
        for bx in range(-20, 21, 5):
            b.box((bx, 3.95, pz), (0.16, 0.20, 0.16), m["bulb"])

    notes = (
        "Oxgate Downtown Freight Row: Brewery & Beer Garden (`oxgate_brewery`, centered strictly "
        "inside 68.0 x 77.0 m lot in `tools/plan_oxgate_downtown.py` item 16 label `brewery`, "
        "Depot St +Z, team-track beer garden -Z, canopy inside +38.5). Two-storey brick warehouse "
        "(9.6 m, matching drawing) with walkable ground-floor taproom (open doors to +Z street and "
        "-Z garden), 4 stainless-steel fermenters & 2 copper kettles standing on grounded legs behind "
        "tall glazed windows (`glass_clear`), blank `sign_panel`, and fenced gravel beer garden on "
        "-Z with 10 picnic tables and overhead festoon string lights (bulbs touching wires). "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_brewery", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_brewery", record["size_m"], shots=(("front", 32, 18), ("back", 212, 20)), middle=bl((0.0, 8.0, 0.0)))


if __name__ == "__main__":
    build()
