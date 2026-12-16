"""Oxgate Downtown (Detail Drawing 1, `tools/plan_oxgate_downtown.py` item 23, label `paper`):
Oxgate Newspaper Office and Press Hall (`oxgate_newspaper`, exact 40.0 x 78.0 m drawing lot).

Chosen: Built strictly inside the `40.0 x 78.0 m` block (`x = -7439..-7399`, `z = 7761..7839`,
fronting Elm Street on the 40 m north side and Mill Street on the 78 m west side; canopies kept
strictly inside the lot).
- Front (+Z, `36.4 x 12.0 m`): **3-storey** red-brown brick newspaper office matching the drawing
  (12.2 m tall) with blank `sign_panel` over the entrance, walkable public front counter lobby
  (open 2.2 x 2.5 m door), AND a 14 m glazed viewing window looking straight into the press hall!
- Rear (-Z, `36.4 x 62.6 m`): Tall plain brick-and-concrete press hall (12.8 m high) housing all
  four green steel rotary web-press units and all four giant white paper rolls directly behind
  the viewing window inside the press hall, plus roll-up delivery van doors on West (-X, Mill St)
  and North (-Z) walls with canopies strictly inside the lot.

Run with:  python3 art/build.py oxgate_newspaper
Writes mods/base/models/oxgate_newspaper.glb and art/data/oxgate_newspaper.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#8c4538",
    "brick_dark": "#693228",
    "limestone": "#d0cabd",
    "concrete": "#9a968e",
    "roof": "#3f4348",
    "steel": "#454c54",
    "steel_dark": "#282c31",
    "press_green": "#3a544a",
    "paper_roll": "#ece8dc",
    "glass": "#293d4d",
    "glass_clear": "#6b8fa3",
    "floor": "#bfb9ad",
    "wood": "#6b4b2e",
    "door": "#424a52",
    "sign_panel": "#f0eadc",
}

WX, WZ = 36.4, 74.6  # inset so West (-X) and North (-Z) canopies stay strictly inside 40.0 x 78.0 m lot!
W, E = -WX / 2.0, WX / 2.0     # -18.20 .. +18.20 (lot ±20.0)
N, S = -WZ / 2.0, WZ / 2.0     # -37.30 .. +37.30 (lot ±39.0)
T = 0.40
FY = 0.08
SPLIT_Z = 25.3       # 3-storey front office z = +25.3..+37.3 (12 m deep); press hall z = -37.3..+25.3 (62.6 m deep)
OFF_H = 12.20        # 3 storeys matching drawing (GF 4.6 + 2F 3.8 + 3F 3.8)
HALL_H = 12.80


def make_translucent(mat, alpha=0.28):
    if mat.use_nodes and mat.node_tree:
        for node in mat.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED" and "Alpha" in node.inputs:
                node.inputs["Alpha"].default_value = alpha
    mat.diffuse_color = (mat.diffuse_color[0], mat.diffuse_color[1], mat.diffuse_color[2], alpha)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.28 if "glass" in role else 0.90) for role, c in COLOURS.items()}
    make_translucent(m["glass_clear"], alpha=0.28)
    b = Build("oxgate_newspaper")
    b.first = m["brick"]

    # --- 1. Concrete Foundation & Floor Slab ---
    b.box((0.0, (FY - 0.50) / 2.0, 0.0), (WX, FY + 0.50, WZ), m["concrete"], solid=True)
    b.box((0.0, FY + 0.02, 0.0), (WX - 2 * T, 0.04, WZ - 2 * T), m["floor"])

    # --- 2. Three-Storey Brick Front Office (+Z = +25.3..+37.3, 12.0 m deep, height 12.2 m) ---
    GF_H = 4.60
    OFF_CZ = (SPLIT_Z + S) / 2.0
    OFF_D = S - SPLIT_Z
    # Front (+Z) wall: open main door (-11.0), office window (-14.8), AND 14 m GLAZED PRESS-VIEWING WINDOW (+4.0)!
    s_gaps = [(-11.0, 2.20, FY, FY + 2.50), (-14.8, 2.80, 0.85, 3.40), (4.0, 14.00, 0.75, 3.95)]
    b.wall("x", S - T / 2.0, W, E, GF_H, m["brick"], gaps=s_gaps, thick=T, bottom=FY)
    b.box((-14.8, 2.125, S - T / 2.0), (2.80, 2.55, 0.08), m["glass"])
    b.hit((-14.8, 2.125, S - T / 2.0), (2.80, 2.55, 0.18))
    # Big 14 m viewing window WITH real translucent glass pane + mullions + solid collider!
    b.box((4.0, 2.35, S - T / 2.0), (14.00, 3.20, 0.06), m["glass_clear"])
    b.hit((4.0, 2.35, S - T / 2.0), (14.00, 3.20, 0.18))
    b.box((4.0, 0.68, S + 0.08), (14.40, 0.18, 0.26), m["limestone"])
    b.box((4.0, 4.02, S + 0.08), (14.40, 0.22, 0.26), m["limestone"])
    for mx in (-3.0, 0.5, 4.0, 7.5, 11.0):
        b.box((mx, 2.35, S - T / 2.0), (0.12, 3.20, 0.12), m["steel_dark"])
    # Swung-open front office door & reception counter inside West half of lobby
    b.box((-9.98, FY + 1.25, S - T - 0.56), (0.08, 2.46, 1.06), m["door"])
    b.box((-11.0, FY + 0.52, 30.5), (8.20, 1.04, 0.90), m["wood"], solid=True)
    # West & East front office ground walls
    b.box((W + T / 2.0, (FY + GF_H) / 2.0, OFF_CZ), (T, GF_H - FY, OFF_D), m["brick"], solid=True)
    b.box((E - T / 2.0, (FY + GF_H) / 2.0, OFF_CZ), (T, GF_H - FY, OFF_D), m["brick"], solid=True)
    # Upper 2F & 3F of front office (y = 4.60..12.20 m, shut editorial shell — 3 storeys total!)
    b.box((0.0, (GF_H + OFF_H) / 2.0, OFF_CZ), (WX, OFF_H - GF_H, OFF_D), m["brick"], solid=True)
    b.box((0.0, OFF_H + 0.16, OFF_CZ), (WX - 0.8, 0.32, OFF_D - 0.8), m["roof"], solid=True)
    b.box((0.0, OFF_H + 0.45, S - 0.24), (WX + 0.30, 0.55, 0.56), m["limestone"])
    # Blank newspaper masthead `sign_panel` prominently above ground floor on +Z!
    b.box((0.0, 5.10, S + 0.16), (22.0, 1.15, 0.14), m["sign_panel"])
    # Two rows of upstairs editorial windows (2F & 3F) on +Z!
    for wy in (7.15, 10.50):
        for wx in (-14.0, -8.4, -2.8, 2.8, 8.4, 14.0):
            b.box((wx, wy, S + 0.08), (2.60, 1.95, 0.14), m["glass"])
            b.box((wx, wy - 1.04, S + 0.14), (2.85, 0.15, 0.22), m["limestone"])
            b.box((wx, wy + 1.04, S + 0.14), (2.85, 0.16, 0.22), m["limestone"])

    # --- 3. Tall Plain Press Hall Behind (-Z = -37.3..+25.3, 62.6 m deep, height 12.8 m) ---
    HALL_CZ = (N + SPLIT_Z) / 2.0
    HALL_D = SPLIT_Z - N
    b.box((W + T / 2.0, HALL_H / 2.0, HALL_CZ), (T, HALL_H, HALL_D), m["brick_dark"], solid=True)
    b.box((E - T / 2.0, HALL_H / 2.0, HALL_CZ), (T, HALL_H, HALL_D), m["brick_dark"], solid=True)
    b.box((0.0, HALL_H / 2.0, N + T / 2.0), (WX, HALL_H, T), m["brick_dark"], solid=True)
    # Press hall flat roof, step-up south wall sealing y = 12.2..12.8 above 3-storey office, & raised skylight monitor
    b.box((0.0, (OFF_H + HALL_H) / 2.0, SPLIT_Z + T / 2.0), (WX, HALL_H - OFF_H + 0.20, T), m["brick_dark"], solid=True)
    b.box((0.0, HALL_H + 0.18, HALL_CZ), (WX, 0.36, HALL_D), m["roof"], solid=True)
    b.box((0.0, HALL_H + 1.15, HALL_CZ), (16.0, 1.70, 42.0), m["steel"], solid=True)
    for mx in (-8.08, 8.08):
        b.box((mx, HALL_H + 1.20, HALL_CZ), (0.12, 0.95, 38.0), m["glass"])
    # High clerestory windows along West & East press hall walls
    for wz in (-28.0, -14.0, 0.0, 14.0):
        for sx, out in ((W, -1), (E, 1)):
            b.box((sx + out * 0.08, 9.20, wz), (0.14, 2.60, 7.20), m["glass"])
            b.box((sx + out * 0.14, 7.82, wz), (0.24, 0.18, 7.40), m["limestone"])

    # Roll-up delivery van doors & canopies kept STRICTLY INSIDE 40 x 78 m lot (W-1.60 = -19.80 >= -20.0; N-1.60 = -38.90 >= -39.0)!
    b.box((W - 0.10, 1.88, -24.0), (0.18, 3.60, 3.80), m["door"])
    b.box((W - 0.80, 3.95, -24.0), (1.60, 0.22, 4.80), m["steel_dark"])
    b.box((0.0, 1.88, N - 0.10), (4.20, 3.60, 0.18), m["door"])
    b.box((0.0, 3.95, N - 0.80), (5.20, 0.22, 1.60), m["steel_dark"])

    # --- 4. ALL FOUR Rotary Web-Press Units & ALL FOUR Giant Newsprint Rolls STRICTLY INSIDE the Press Hall (z < SPLIT_Z = 25.3)! ---
    # Lined up right behind the viewing opening (z = +21.5, +16.0, +10.5, +5.0) directly visible through the 14 m front glass!
    for pz in (21.5, 16.0, 10.5, 5.0):
        b.box((4.0, FY + 1.55, pz), (3.40, 3.10, 3.20), m["press_green"], solid=True)
        b.box((4.0, FY + 3.25, pz), (2.60, 0.50, 2.40), m["steel_dark"])
        b.seen.lathe((8.60, -pz), [(FY, 0.85), (FY + 1.75, 0.85)], 12, m["paper_roll"])
        b.solid.lathe((8.60, -pz), [(FY, 0.85), (FY + 1.75, 0.85)], 10, m["paper_roll"])

    notes = (
        "Oxgate Downtown: Newspaper Office & Press Hall (`oxgate_newspaper`, strictly inside exact "
        "40.0 x 78.0 m lot in `tools/plan_oxgate_downtown.py` item 23 label `paper`, fronting Elm "
        "Street 40 m and Mill Street 78 m west; all canopies inside lot). Three-storey brick front "
        "office (12.2 m matching drawing) with blank masthead `sign_panel`, walkable front lobby, "
        "and a 14 m glazed viewing window (`glass_clear`) looking straight into the press hall "
        "(12.8 m) where all four rotary web-press units and all four giant newsprint rolls stand; "
        "roll-up delivery van doors on West (Mill St) and North walls. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_newspaper", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_newspaper", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
