"""Oxgate Downtown (Detail Drawing 1, `tools/plan_oxgate_downtown.py` item 23, label `paper`):
Oxgate Newspaper Office and Press Hall (`oxgate_newspaper`, exact 40.0 x 78.0 m drawing lot).

Chosen: Built strictly inside the `40.0 x 78.0 m` block (`x = -7439..-7399`, `z = 7761..7839`).
- Front (+Z, Cherry St, `38.6 x 22.0 m`): 2-storey red-brown brick newspaper office (9.6 m tall)
  with blank `sign_panel` over the entrance, walkable public front counter lobby (open 2.2 x 2.5 m
  door), AND a huge ground-floor plate-glass viewing window on the front & interior partition so
  passers-by on the street can look straight through into the press hall behind!
- Rear (-Z, `38.6 x 54.0 m`): Tall plain brick-and-concrete press hall (11.2 m high) housing
  long dark-steel rotary web-press units and giant white paper-roll spools visible through the
  front viewing gallery, plus a roll-up delivery van door (3.8 x 3.6 m) on the West (-X) Mill
  Street / alley side and rear loading dock.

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
    "floor": "#bfb9ad",
    "plaster": "#e8e2d5",
    "wood": "#6b4b2e",
    "door": "#424a52",
    "sign_panel": "#f0eadc",
}

WX, WZ = 38.6, 76.0  # fits cleanly inside 40.0 x 78.0 m drawing lot
W, E = -WX / 2.0, WX / 2.0
N, S = -WZ / 2.0, WZ / 2.0
T = 0.40
FY = 0.08
SPLIT_Z = 16.0       # front office z = +16..+38 (22 m deep); press hall z = -38..+16 (54 m deep)
OFF_H = 9.60
HALL_H = 11.40


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role == "glass" else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_newspaper")
    b.first = m["brick"]

    # --- 1. Concrete Foundation & Floor Slab ---
    b.box((0.0, (FY - 0.50) / 2.0, 0.0), (WX, FY + 0.50, WZ), m["concrete"], solid=True)
    b.box((0.0, FY + 0.02, 0.0), (WX - 2 * T, 0.04, WZ - 2 * T), m["floor"])

    # --- 2. Two-Storey Brick Front Office (+Z = +16..+38, height 9.6 m, walkable ground floor) ---
    GF_H = 4.60
    # Front (+Z) wall: open main door at x = -11.5 (2.20 x 2.50 m), office window on left, AND BIG PRESS-VIEWING WINDOW (14.0 x 3.2 m!) on right!
    s_gaps = [(-11.5, 2.20, FY, FY + 2.50), (-15.5, 3.00, 0.85, 3.40), (4.5, 14.00, 0.75, 3.95)]
    b.wall("x", S - T / 2.0, W, E, GF_H, m["brick"], gaps=s_gaps, thick=T, bottom=FY)
    b.box((-15.5, 2.125, S - T / 2.0), (3.00, 2.55, 0.08), m["glass"])
    b.hit((-15.5, 2.125, S - T / 2.0), (3.00, 2.55, 0.18))
    # Big viewing gallery window framing mullions (NO opaque glass blocking the view into the press room! Leave crystal-clear with mullions + solid glass hit collider!)
    b.hit((4.5, 2.35, S - T / 2.0), (14.00, 3.20, 0.18))
    b.box((4.5, 0.68, S + 0.08), (14.40, 0.18, 0.26), m["limestone"])
    b.box((4.5, 4.02, S + 0.08), (14.40, 0.22, 0.26), m["limestone"])
    for mx in (-2.5, 1.0, 4.5, 8.0, 11.5):
        b.box((mx, 2.35, S - T / 2.0), (0.12, 3.20, 0.12), m["steel_dark"])
    # Swung-open front office door & reception counter inside West half of lobby
    b.box((-10.48, FY + 1.25, S - T - 0.56), (0.08, 2.46, 1.06), m["door"])
    b.box((-11.5, FY + 0.52, 27.0), (8.60, 1.04, 0.90), m["wood"], solid=True)
    # West & East front office ground walls (East open into press gallery; West solid with windows)
    b.box((W + T / 2.0, (FY + GF_H) / 2.0, 27.0), (T, GF_H - FY, 22.0), m["brick"], solid=True)
    b.box((E - T / 2.0, (FY + GF_H) / 2.0, 27.0), (T, GF_H - FY, 22.0), m["brick"], solid=True)
    # Upper 2nd storey of front office (y = 4.60..9.60 m, shut editorial shell)
    b.box((0.0, (GF_H + OFF_H) / 2.0, 27.0), (WX, OFF_H - GF_H, 22.0), m["brick"], solid=True)
    b.box((0.0, OFF_H + 0.16, 27.0), (WX - 0.8, 0.32, 21.2), m["roof"], solid=True)
    b.box((0.0, OFF_H + 0.45, S - 0.24), (WX + 0.30, 0.55, 0.56), m["limestone"])
    # Blank newspaper masthead `sign_panel` prominently above the ground floor on +Z!
    b.box((0.0, 5.20, S + 0.16), (22.0, 1.35, 0.14), m["sign_panel"])
    # Upstairs editorial windows on +Z
    for wx in (-15.0, -9.0, -3.0, 3.0, 9.0, 15.0):
        b.box((wx, 7.65, S + 0.08), (2.80, 2.10, 0.14), m["glass"])
        b.box((wx, 6.54, S + 0.14), (3.05, 0.16, 0.22), m["limestone"])
        b.box((wx, 8.76, S + 0.14), (3.05, 0.18, 0.22), m["limestone"])

    # --- 3. Tall Plain Press Hall Behind (-Z = -38..+16, height 11.4 m) ---
    # Open view from front gallery directly into the press floor (press units stand at z = +2..+22 right behind the big window!)
    b.box((W + T / 2.0, HALL_H / 2.0, -11.0), (T, HALL_H, 54.0), m["brick_dark"], solid=True)
    b.box((E - T / 2.0, HALL_H / 2.0, -11.0), (T, HALL_H, 54.0), m["brick_dark"], solid=True)
    b.box((0.0, HALL_H / 2.0, N + T / 2.0), (WX, HALL_H, T), m["brick_dark"], solid=True)
    # Press hall flat roof, step-up south wall closing y = 9.6..11.4 above front office, & raised skylight monitor
    b.box((0.0, (OFF_H + HALL_H) / 2.0, SPLIT_Z + T / 2.0), (WX, HALL_H - OFF_H + 0.20, T), m["brick_dark"], solid=True)
    b.box((0.0, HALL_H + 0.18, -11.0), (WX, 0.36, 54.0), m["roof"], solid=True)
    b.box((0.0, HALL_H + 1.15, -11.0), (16.0, 1.70, 38.0), m["steel"], solid=True)
    for mx in (-8.08, 8.08):
        b.box((mx, HALL_H + 1.20, -11.0), (0.12, 0.95, 34.0), m["glass"])
    # High clerestory windows along West & East press hall walls
    for wz in (-30.0, -18.0, -6.0, 6.0):
        for sx, out in ((W, -1), (E, 1)):
            b.box((sx + out * 0.08, 8.40, wz), (0.14, 2.60, 7.20), m["glass"])
            b.box((sx + out * 0.14, 7.02, wz), (0.24, 0.18, 7.40), m["limestone"])

    # Roll-up delivery van door (3.8 x 3.6 m) on West (-X) Mill St side + rear (-Z) loading door
    b.box((W - 0.10, 1.88, -26.0), (0.18, 3.60, 3.80), m["door"])
    b.box((W - 0.85, 3.95, -26.0), (1.70, 0.22, 4.80), m["steel_dark"])
    b.box((0.0, 1.88, N - 0.10), (4.20, 3.60, 0.18), m["door"])
    b.box((0.0, 3.95, N - 0.95), (5.20, 0.22, 1.90), m["steel_dark"])

    # --- 4. Visible Rotary Web-Press Line & Giant Newsprint Paper Rolls Behind Big Front Window! ---
    # Positioned at x = +4.5, z = +18..+32 so you literally see the green steel press & giant white paper spools from the street!
    for pz in (28.0, 22.5, 17.0, 11.5):
        # Heavy painted-green offset rotary press tower unit
        b.box((4.5, FY + 1.55, pz), (3.40, 3.10, 3.20), m["press_green"], solid=True)
        b.box((4.5, FY + 3.25, pz), (2.60, 0.50, 2.40), m["steel_dark"])
        # Giant white cylindrical newsprint roll mounted beside press
        b.seen.lathe((9.20, -pz), [(FY, 0.85), (FY + 1.75, 0.85)], 12, m["paper_roll"])
        b.hit((9.20, FY + 0.88, pz), (1.70, 1.75, 1.70))

    notes = (
        "Oxgate Downtown: Newspaper Office & Press Hall (`oxgate_newspaper`, fits exact 40.0 x 78.0 m "
        "lot in `tools/plan_oxgate_downtown.py` item 23 label `paper`, +Z Cherry St front). Two-storey "
        "brick front office (9.6 m) with blank masthead `sign_panel`, walkable front lobby, and a huge "
        "14 m ground-floor viewing window looking straight at the rotary web-press towers and giant "
        "newsprint rolls inside the taller plain press hall (11.4 m) behind; roll-up van loading doors "
        "on West and North walls. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_newspaper", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_newspaper", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 6.0, 0.0)))


if __name__ == "__main__":
    build()
