"""Oxgate Downtown (Detail Drawing 1, `tools/plan_oxgate_downtown.py` item 7, label `beepis`):
Beepis Head Offices and Free Cereal Museum (`oxgate_beepis_head_office`).

Chosen:
- Footprint & height: Fitted strictly inside the drawing rectangle (`x = -7539.0..-7497.0`,
  `z = 7903.1..7939.0` = `42.0 x 35.9 m`, North side of Main Street facing the Courthouse
  Green at +Z, Fifth Street corner on -X, flush party wall right on the `+X = +21.00 m` party line).
  Built as **5 storeys** (`20.6 m` cornice + `1.4 m` terracotta parapet = `22.0 m`, matching the
  drawing and corrections).
- Original Company Mascot Statue (in lobby): **Toasty the Golden Oat-Sheaf** — an original
  stylized golden-bronze sheaf-of-oats figure wearing a white miller's cap, red neck sash,
  and sturdy boots, waving one arm in welcome from a round marble pedestal right inside the
  main museum lobby.
- Ground floor (+Z Main Street open bronze portal `3.40 x 3.20 m`) is 100% walkable free museum:
  terrazzo floor, 4 oak-and-glass display vitrines, long historical timeline wall along the north
  (-Z) wall, Toasty mascot statue on marble plinth in center lobby, and a giant colorful blank-
  panelled cereal box (`5.2 x 3.4 x 4.4 m`) with a wide walk-in cutout portal (`2.1 x 2.8 m`)!
- Upper storeys (2F–5F) are shut office shells. Blank terracotta header `sign_panel` over entrance.

Run with:  python3 art/build.py oxgate_beepis_head_office
Writes mods/base/models/oxgate_beepis_head_office.glb and art/data/oxgate_beepis_head_office.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#914e3d",
    "brick_dark": "#6e382b",
    "terracotta": "#e6dcc8",
    "terracotta_shade": "#cfc2aa",
    "marble": "#dfd9ce",
    "terrazzo": "#cfc9be",
    "plaster": "#ebe5d8",
    "roof": "#3f4348",
    "glass": "#283c4c",
    "glass_case": "#587b91",
    "bronze": "#5e4a2f",
    "gold_statue": "#d4a63e",
    "cap_white": "#f4f1e8",
    "sash_red": "#b52d28",
    "box_yellow": "#e0b531",
    "box_red": "#bd352c",
    "box_cream": "#f2ead8",
    "oak": "#6e4d2e",
    "sign_panel": "#f0eadc",
    "door": "#4d3822",
}

W, E = -20.40, 21.00           # +X party wall sits right ON the +21.00 party line; -X cornice reaches -20.95 >= -21.00!
CX = (W + E) / 2.0             # +0.30
WX, WZ = E - W, 34.40          # 41.40 x 34.40 m masonry core strictly inside 42.0 x 35.9 m lot
N, S = -WZ / 2.0, WZ / 2.0     # -17.20 .. +17.20
T = 0.44
FY = 0.08
GF_H = 5.20      # lofty 1920s museum ground floor
TOP_Y = 20.60    # 5 storeys total (ground museum 5.20 m + 4 upper office storeys x 3.85 m, matching drawing!)
PARA_Y = 22.00


def build():
    oc.reset()
    shiny = ("glass", "glass_case", "bronze", "gold_statue", "terracotta")
    m = {role: oc.mat(role, c, rough=0.30 if role in shiny else 0.90) for role, c in COLOURS.items()}
    case = m["glass_case"]
    case.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value = 0.22
    case.diffuse_color = (*case.diffuse_color[:3], 0.22)
    b = Build("oxgate_beepis_head_office")
    b.first = m["brick"]

    # --- 1. Foundation & Walkable Terrazzo Museum Floor ---
    b.box((CX, (FY - 0.50) / 2.0, 0.0), (WX, FY + 0.50, WZ), m["terracotta_shade"], solid=True)
    b.box((CX, FY + 0.02, 0.0), (WX - 2 * T, 0.04, WZ - 2 * T), m["terrazzo"])

    # --- 2. Ground-Floor Terracotta Base Walls (Walkable Museum, y = 0.08..5.40 m) ---
    # South (+Z, Main St): wide open bronze portal (3.60 x 3.20 m) + 4 big museum display windows
    s_win_xs = (-14.8, -8.2, 8.2, 14.8)
    s_gaps = [(0.0, 3.60, FY, FY + 3.20)] + [(x, 4.40, 0.85, 3.85) for x in s_win_xs]
    b.wall("x", S - T / 2.0, W, E, GF_H, m["terracotta"], gaps=s_gaps, thick=T, bottom=FY)
    for x in s_win_xs:
        b.box((x, 2.35, S - T / 2.0), (4.40, 3.00, 0.08), m["glass"])
        b.hit((x, 2.35, S - T / 2.0), (4.40, 3.00, 0.18))
        b.box((x, 0.78, S + 0.06), (4.70, 0.18, 0.22), m["terracotta_shade"])
    # Swung-open bronze doors & grand bronze entrance surround + blank `sign_panel` header
    for sgn in (-1, 1):
        b.box((sgn * 1.72, FY + 1.60, S - T - 0.65), (0.10, 3.16, 1.30), m["door"])
        b.box((sgn * 2.15, 2.55, S + 0.16), (0.72, 4.95, 0.36), m["terracotta_shade"])
    b.box((0.0, 4.25, S + 0.18), (9.60, 1.35, 0.34), m["terracotta"], solid=True)
    b.box((0.0, 4.30, S + 0.36), (8.20, 0.96, 0.06), m["sign_panel"])

    # West (-X, Fifth St corner): 4 big ground-floor museum windows
    w_win_zs = (-11.0, -3.7, 3.7, 11.0)
    b.wall("z", W + T / 2.0, N + T, S - T, GF_H, m["terracotta"],
           gaps=[(z, 4.40, 0.85, 3.85) for z in w_win_zs], thick=T, bottom=FY)
    for z in w_win_zs:
        b.box((W + T / 2.0, 2.35, z), (0.08, 3.00, 4.40), m["glass"])
        b.hit((W + T / 2.0, 2.35, z), (0.18, 3.00, 4.40))
    # East (+X = +21.00 party wall) & North (-Z) ground-floor walls (solid masonry; North wall holds the museum timeline inside!)
    b.box((E - T / 2.0, (FY + GF_H) / 2.0, 0.0), (T, GF_H - FY, WZ - 2 * T), m["brick_dark"], solid=True)
    b.box((CX, (FY + GF_H) / 2.0, N + T / 2.0), (WX, GF_H - FY, T), m["brick_dark"], solid=True)
    # Interior warm museum plaster lining on North & East walls
    b.box((CX, (FY + GF_H) / 2.0, N + T + 0.04), (WX - 2 * T, GF_H - FY, 0.08), m["plaster"])
    b.box((E - T - 0.04, (FY + GF_H) / 2.0, 0.0), (0.08, GF_H - FY, WZ - 2 * T), m["plaster"])
    # Terracotta belt cornice separating ground floor museum from 2F-5F offices (flush on +X = +21.00, projects 0.45 m on -X/+Z/-Z!)
    b.box((CX - 0.225, GF_H + 0.16, 0.0), (WX + 0.45, 0.44, WZ + 0.90), m["terracotta"], solid=True)

    # --- 3. Upper 4 Storeys (2F-5F, y = 5.20..22.00 m): Shut 1920s Brick & Terracotta Office Shell ---
    b.box((CX, (GF_H + TOP_Y) / 2.0, 0.0), (WX, TOP_Y - GF_H, WZ), m["brick"], solid=True)
    # Prominent projecting 1920s glazed terracotta cornice (flush on +X = +21.00, 0.55 m overhang on -X/+Z/-Z) + dark roof above!
    b.box((CX - 0.275, TOP_Y + 0.25, 0.0), (WX + 0.55, 0.68, WZ + 1.10), m["terracotta"], solid=True)
    b.box((CX, TOP_Y + 0.72, 0.0), (WX - 1.4, 0.30, WZ - 1.4), m["roof"], solid=True)
    # Rooftop brick elevator penthouse & HVAC screen so roof reads distinctively from above
    b.box((8.0, TOP_Y + 2.35, -7.0), (9.5, 3.00, 7.5), m["brick_dark"], solid=True)
    b.box((8.0, TOP_Y + 3.92, -7.0), (9.9, 0.22, 7.9), m["terracotta"], solid=True)
    b.box((-8.0, TOP_Y + 1.45, -2.0), (7.0, 1.20, 5.0), m["bronze"], solid=True)
    b.box((CX, TOP_Y + 1.15, S - 0.35), (WX, 1.30, 0.70), m["terracotta"], solid=True)
    b.box((CX, TOP_Y + 1.15, N + 0.35), (WX, 1.30, 0.70), m["brick_dark"], solid=True)
    b.box((W + 0.35, TOP_Y + 1.15, 0.0), (0.70, 1.30, WZ), m["terracotta"], solid=True)
    b.box((E - 0.35, TOP_Y + 1.15, 0.0), (0.70, 1.30, WZ), m["brick_dark"], solid=True)
    # Crown center terracotta crest panel (`sign_panel`) above Main Street cornice
    b.box((0.0, PARA_Y + 0.55, S - 0.20), (12.0, 1.40, 0.60), m["terracotta"], solid=True)
    b.box((0.0, PARA_Y + 0.55, S + 0.14), (10.2, 0.92, 0.06), m["sign_panel"])

    # Fluted terracotta corner pilasters & 4 upper floors (2F-5F) of bronze-framed office windows on Main (+Z) & Fifth (-X)
    win_ys = (7.12, 10.97, 14.82, 18.67)
    for x in (-17.5, -11.5, -5.5, 5.5, 11.5, 17.5):
        b.box((x, (GF_H + TOP_Y) / 2.0, S + 0.14), (1.10, TOP_Y - GF_H, 0.28), m["terracotta"])
    for wx in (-14.5, -8.5, -2.5, 2.5, 8.5, 14.5):
        for wy in win_ys:
            b.box((wx, wy, S + 0.08), (2.70, 2.35, 0.14), m["glass"])
            b.box((wx, wy - 1.24, S + 0.14), (2.96, 0.18, 0.22), m["terracotta_shade"])
            b.box((wx, wy + 1.24, S + 0.14), (2.96, 0.18, 0.22), m["terracotta_shade"])
            b.box((wx, wy, S + 0.14), (0.10, 2.35, 0.08), m["bronze"])
    for z in (-14.0, -7.0, 0.0, 7.0, 14.0):
        b.box((W - 0.14, (GF_H + TOP_Y) / 2.0, z), (0.28, TOP_Y - GF_H, 1.10), m["terracotta"])
    for wz in (-10.5, -3.5, 3.5, 10.5):
        for wy in win_ys:
            b.box((W - 0.08, wy, wz), (0.14, 2.35, 2.70), m["glass"])
            b.box((W - 0.14, wy - 1.24, wz), (0.22, 0.18, 2.96), m["terracotta_shade"])
            b.box((W - 0.14, wy + 1.24, wz), (0.22, 0.18, 2.96), m["terracotta_shade"])
            b.box((W - 0.14, wy, wz), (0.08, 2.35, 0.10), m["bronze"])

    # --- 4. Walkable Ground-Floor Free Cereal Museum Exhibits! ---
    # 4a. Original Mascot Statue in Lobby Center: "Toasty the Golden Oat-Sheaf" on round marble plinth with ROUND collider!
    MX, MZ = 0.0, 6.50
    b.seen.lathe((MX, -MZ), [(FY, 1.55), (FY + 0.25, 1.48), (FY + 1.05, 1.18), (FY + 1.15, 1.28)], 12, m["marble"])
    b.solid.lathe((MX, -MZ), [(FY, 1.55), (FY + 1.15, 1.28)], 10, m["marble"])
    # Toasty's boots, waist-cinched golden oat-sheaf body, red neck sash, smiling head, white miller's cap, waving arm!
    PY = FY + 1.15
    for bx in (-0.34, 0.34):
        b.box((MX + bx, PY + 0.22, MZ + 0.08), (0.34, 0.44, 0.56), m["bronze"])
    b.seen.lathe((MX, -MZ), [(PY + 0.40, 0.72), (PY + 1.15, 0.44), (PY + 1.95, 0.66), (PY + 2.35, 0.54), (PY + 2.60, 0.38)], 12, m["gold_statue"])
    b.seen.lathe((MX, -MZ), [(PY + 1.10, 0.48), (PY + 1.30, 0.48)], 12, m["sash_red"])  # red sash belt
    # White puffy miller's cap tilted jauntily on top
    b.seen.lathe((MX, -MZ), [(PY + 2.52, 0.48), (PY + 2.75, 0.62), (PY + 3.02, 0.50), (PY + 3.12, 0.15)], 12, m["cap_white"])
    # Waving right arm & resting left arm
    b.beam((MX + 0.52, PY + 1.85, MZ), (MX + 1.18, PY + 2.55, MZ + 0.15), 0.22, 0.22, m["gold_statue"])
    b.beam((MX - 0.52, PY + 1.85, MZ), (MX - 0.88, PY + 1.25, MZ + 0.10), 0.22, 0.22, m["gold_statue"])

    # 4b. Four Oak-and-Glass Museum Display Vitrines (West half of museum)
    for vx, vz in ((-11.5, 4.5), (-11.5, -3.5), (-5.5, 0.5), (-5.5, -7.5)):
        b.box((vx, FY + 0.48, vz), (2.60, 0.96, 1.30), m["oak"], solid=True)
        b.box((vx, FY + 1.42, vz), (2.46, 0.92, 1.16), m["glass_case"])
        b.hit((vx, FY + 1.42, vz), (2.46, 0.92, 1.16))
        # Vintage miniature cereal boxes inside case (seen through / resting on oak base)
        b.box((vx - 0.55, FY + 1.22, vz), (0.36, 0.50, 0.16), m["box_yellow"])
        b.box((vx + 0.45, FY + 1.26, vz), (0.40, 0.56, 0.18), m["box_red"])

    # 4c. Long Historical Timeline Wall Along North (-Z) Museum Wall (x = -16..+16)
    b.box((0.0, FY + 0.42, N + T + 0.60), (32.0, 0.84, 0.70), m["oak"], solid=True)
    for ti in range(7):
        tx = -13.5 + ti * 4.5
        b.box((tx, FY + 2.20, N + T + 0.16), (3.40, 1.90, 0.10), m["oak"])
        b.box((tx, FY + 2.20, N + T + 0.23), (3.10, 1.60, 0.05), m["sign_panel"])

    # 4d. Giant Walk-In Cereal Box in East Half of Museum (x = +9.5..+15.0, z = -4.5..+2.0, height 4.4 m)!
    # Open 2.20 x 2.85 m walk-in portal on its West (-X) face so the player can walk right inside!
    BX, BZ = 12.20, -1.20
    BW, BD, BH = 3.80, 5.60, 4.40
    BT = 0.24
    # Giant box walls: East, North, South solid; West has wide 2.20 x 2.85 m open walk-in doorway!
    b.box((BX + BW / 2.0 - BT / 2.0, FY + BH / 2.0, BZ), (BT, BH, BD), m["box_yellow"], solid=True)
    b.box((BX, FY + BH / 2.0, BZ - BD / 2.0 + BT / 2.0), (BW, BH, BT), m["box_red"], solid=True)
    b.box((BX, FY + BH / 2.0, BZ + BD / 2.0 - BT / 2.0), (BW, BH, BT), m["box_red"], solid=True)
    b.wall("z", BX - BW / 2.0 + BT / 2.0, BZ - BD / 2.0, BZ + BD / 2.0, FY + BH, m["box_yellow"],
           gaps=[(BZ, 2.20, FY, FY + 2.85)], thick=BT, bottom=FY)
    # Top flaps of giant cereal box + blank emblem oval/panel on front face
    b.box((BX, FY + BH - 0.10, BZ), (BW, 0.20, BD), m["box_cream"], solid=True)
    b.box((BX - BW / 2.0 - 0.04, FY + 3.55, BZ), (0.06, 1.00, 3.80), m["box_cream"])
    # Giant cereal-flake bench inside the walk-in box
    b.box((BX + 0.90, FY + 0.35, BZ), (0.80, 0.50, 3.20), m["box_cream"], solid=True)

    # Interior museum support columns (wide clear walkways everywhere!)
    for cx in (-10.0, 10.0):
        for cz in (-9.5, 9.5):
            b.box((cx, (FY + GF_H) / 2.0, cz), (0.75, GF_H - FY, 0.75), m["marble"], solid=True)

    notes = (
        "Oxgate Downtown: Beepis Head Offices & Free Cereal Museum (`oxgate_beepis_head_office`, "
        "strictly inside 42.0 x 35.9 m corner lot in `tools/plan_oxgate_downtown.py` label `beepis` "
        "on Main St +Z / Fifth St -X facing Courthouse Green; 5 storeys matching drawing, 22.0 m "
        "parapet, cornices flush on +X party wall). Walkable ground-floor museum (open 3.60 x 3.20 m "
        "bronze portal on Main) featuring 4 glass display vitrines, 32 m historical timeline wall, "
        "giant walk-in cereal box (open 2.20 x 2.85 m portal), and original lobby mascot statue "
        "'Toasty the Golden Oat-Sheaf' on round marble plinth with round collider. Upper 2F-5F shut "
        "office shells; blank `sign_panel` over entrance & crown. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_beepis_head_office", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_beepis_head_office", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 9.5, 0.0)))


if __name__ == "__main__":
    build()
