"""Midwest Edge Landmark: Oxgate Farm Implement Dealer (`oxgate_implement_dealer`, 30.00 x 20.00 m
steel agricultural equipment shed, two tall 4.80 x 4.60 m service doors, glazed SE showroom & parts
counter corner, steel roof-edge sign frame with blank `sign_panel`, and concrete gravel-yard kerb;
no machinery).

Run with:  python3 art/build.py oxgate_implement_dealer
Writes mods/base/models/oxgate_implement_dealer.glb and art/data/oxgate_implement_dealer.json.

Built to stand on gravel or grass at any rotation angle (zero on ground at building middle;
foundations extend to -0.25 m; front showroom & tall tractor service bays face +Z).
  * Two tall open service bays (x = -9.0 & x = -1.5 on +Z wall, each 4.80 m wide x 4.60 m tall,
    rolled-up overhead drums at 4.30 m, clear interior depth 18.8 m -> Borg 220 & farm equipment clear
    at 0.00 and +/-0.10 m with both +/-1.90 m exits OK).
  * Glazed SE Showroom & Parts Counter Corner (x = +4.0..+15.0, z = -2.0..+10.0) with wrap-around
    glass on +Z and +X, open 2.20 x 2.50 m showroom entrance (+9.5, +10.0), walkable parts counter,
    shelving, and 1.40 x 2.30 m interior shop passage door.
  * Elevated Roof-Edge Steel Truss Sign Frame along +Z eave (14.0 x 1.50 m blank `sign_panel` on
    open steel struts) + low concrete display-yard kerb framing the front/East gravel apron.
Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel_cream": "#dfd9cc",
    "ag_green": "#2b5e36",
    "ag_yellow": "#d8a828",
    "steel_roof": "#7b8289",
    "steel_dark": "#3e454b",
    "concrete": "#9f9b93",
    "concrete_light": "#bab6ae",
    "glass": "#28414f",
    "sign_panel": "#ede7d9",
    "plaster": "#ebe6dc",
    "wood_oak": "#8c603c",
    "door": "#3b434a",
    "lamp_cool": "#e4eef5",
    "lamp_warm": "#f5e3ba",
}

WX, WZ = 30.00, 20.00
W, E = -15.00, 15.00
N, S = -10.00, 10.00
FLOOR_Y = 0.06
EAVE_Y = 5.80
RIDGE_Y = 7.40
SHOW_CEIL = 3.40
T = 0.34


def build():
    oc.reset()
    shiny = ("glass", "lamp_cool", "lamp_warm", "steel_dark")
    m = {role: oc.mat(role, c, rough=0.28 if role in shiny else 0.85) for role, c in COLOURS.items()}
    b = Build("oxgate_implement_dealer")
    b.first = m["steel_cream"]

    # --- 1. Heavy Concrete Shop Floor Slab (-0.25 .. +0.06 m, 30 x 20 m) & Gravel-Yard Kerb ---
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, 0.0), (WX, FLOOR_Y + 0.25, WZ), m["concrete"], solid=True)
    # Low concrete gravel-yard display kerb framing the front-East display apron (z = +10..+15, x = +3.5..+18.0)
    # Split cleanly at x = +9.50 (+/-1.40 m) for a wide 2.80 m level pedestrian walk to the showroom door!
    b.box((5.80, 0.08, 15.00), (4.60, 0.16, 0.24), m["concrete_light"], solid=True)
    b.box((14.45, 0.08, 15.00), (7.10, 0.16, 0.24), m["concrete_light"], solid=True)
    b.box((18.00, 0.08, 6.00), (0.24, 0.16, 18.24), m["concrete_light"], solid=True)
    b.box((3.62, 0.08, 12.60), (0.24, 0.16, 4.80), m["concrete_light"], solid=True)

    # --- 2. Steel Shed Outer Walls (y = 0.06 .. 5.80 m) ---
    # South Front Wall (+Z = +10.00):
    #   Bay 1 (-9.0, 4.80 x 4.60 m), Bay 2 (-1.5, 4.80 x 4.60 m), Showroom Door (+9.5, 2.20 x 2.50 m)!
    b.wall("x", S - T / 2.0, W, E, EAVE_Y, m["steel_cream"],
           gaps=[(-9.00, 4.80, FLOOR_Y, FLOOR_Y + 4.60),
                 (-1.50, 4.80, FLOOR_Y, FLOOR_Y + 4.60),
                 (9.50, 2.20, FLOOR_Y, FLOOR_Y + 2.50)],
           thick=T, bottom=FLOOR_Y)
    # Rolled-up sectional door drums & yellow protective bay bollards OUTSIDE the 4.80 m openings!
    for bx in (-9.00, -1.50):
        b.box((bx, FLOOR_Y + 4.70, S + 0.04), (5.10, 0.22, 0.16), m["ag_green"])
        b.box((bx, FLOOR_Y + 4.46, S - T - 0.18), (4.80, 0.30, 0.28), m["door"])
        for sx in (-1, 1):
            b.box((bx + sx * 2.66, FLOOR_Y + 0.55, S + 0.18), (0.20, 1.10, 0.20), m["ag_yellow"], solid=True)

    # Glazed Showroom Corner Wrap (+Z x = +4.2..+14.8 & +X z = -1.8..+9.8)
    for gx, gw in ((6.20, 3.80), (12.80, 3.80)):
        b.box((gx, FLOOR_Y + 1.55, S + 0.03), (gw, 2.30, 0.08), m["glass"])
        b.box((gx, FLOOR_Y + 0.30, S + 0.05), (gw + 0.10, 0.60, 0.10), m["ag_green"])
    for sx in (-1, 1):
        b.box((9.50 + sx * 1.02, FLOOR_Y + 1.22, S - T - 0.48), (0.07, 2.44, 0.90), m["door"])
    # Showroom awning hood over SE corner
    b.box((9.50, FLOOR_Y + 3.10, S + 0.55), (11.20, 0.26, 1.10), m["ag_green"], solid=True)
    b.box((9.50, FLOOR_Y + 3.10, S + 1.12), (11.24, 0.14, 0.06), m["ag_yellow"])

    # North (-10.0), West (-15.0) & East (+15.0) Steel Walls
    b.wall("x", N + T / 2.0, W, E, EAVE_Y, m["steel_cream"],
           gaps=[(-12.0, 1.20, FLOOR_Y, FLOOR_Y + 2.25)], thick=T, bottom=FLOOR_Y)
    b.wall("z", W + T / 2.0, N + T, S - T, EAVE_Y, m["steel_cream"], thick=T, bottom=FLOOR_Y)
    b.wall("z", E - T / 2.0, N + T, S - T, EAVE_Y, m["steel_cream"], thick=T, bottom=FLOOR_Y)
    # East showroom corner glass wrap (+X = +15.0, z = -1.5..+9.5)
    b.box((E + 0.03, FLOOR_Y + 1.55, 4.20), (0.08, 2.30, 9.80), m["glass"])
    b.box((E + 0.05, FLOOR_Y + 0.30, 4.20), (0.10, 0.60, 10.00), m["ag_green"])

    # Agricultural Green Wainscot & Safety-Yellow Belt Stripe wrapping steel shed
    b.box((0.0, 0.68, N - 0.03), (WX + 0.08, 1.24, 0.06), m["ag_green"])
    b.box((W - 0.03, 0.68, 0.0), (0.06, 1.24, WZ + 0.08), m["ag_green"])
    b.box((E + 0.03, 0.68, -5.80), (0.06, 1.24, 8.40), m["ag_green"])
    b.box((0.0, EAVE_Y - 0.22, S + 0.04), (WX + 0.12, 0.42, 0.08), m["ag_green"])
    b.box((0.0, EAVE_Y - 0.48, S + 0.05), (WX + 0.14, 0.12, 0.08), m["ag_yellow"])
    b.box((0.0, EAVE_Y - 0.22, N - 0.04), (WX + 0.12, 0.42, 0.08), m["ag_green"])

    # --- 3. Low-Pitched Steel Gable Roof (y = 5.80 .. 7.40 m) & Roof-Edge Truss Sign Frame! ---
    b.box((0.0, EAVE_Y + 0.18, 0.0), (WX + 0.60, 0.36, WZ + 0.60), m["steel_roof"], solid=True)
    b.box((0.0, EAVE_Y + 0.62, 0.0), (WX + 0.30, 0.56, WZ * 0.66), m["steel_roof"], solid=True)
    b.box((0.0, EAVE_Y + 1.14, 0.0), (WX + 0.10, 0.52, WZ * 0.34), m["steel_roof"], solid=True)
    # Monumental Roof-Edge Steel Sign Frame along +Z Front Eave (x = -5.0..+11.0, y = 6.20..8.10 m!)
    for sx in (-4.5, -0.5, 3.5, 7.5, 10.5):
        b.box((sx, 7.05, S + 0.05), (0.14, 2.15, 0.14), m["steel_dark"], solid=True)
        b.box((sx, 6.75, S - 0.60), (0.10, 0.12, 1.35), m["steel_dark"])
    b.box((3.00, 7.35, S + 0.12), (16.00, 1.65, 0.14), m["ag_green"], solid=True)
    b.box((3.00, 7.35, S + 0.22), (14.80, 1.32, 0.06), m["sign_panel"])

    # --- 4. Walkable Showroom & Parts Counter + Open Service Shop Floor ---
    # Partition separating SE Showroom (x = +4.0..+15.0, z = -2.0..+10.0) from tall service shop,
    # with an OPEN 1.40 x 2.30 m shop passage door at (+4.0, +4.0)!
    b.wall("z", 4.00, -2.00, S - T, SHOW_CEIL, m["plaster"],
           gaps=[(4.00, 1.40, FLOOR_Y, FLOOR_Y + 2.30)], thick=0.22, bottom=FLOOR_Y)
    b.wall("x", -2.00, 4.00, E - T, SHOW_CEIL, m["plaster"], thick=0.22, bottom=FLOOR_Y)
    b.box((9.50, SHOW_CEIL + 0.08, 4.00), (10.80, 0.18, 11.80), m["plaster"], solid=True)
    # Long Parts & Service Counter along North showroom wall (x = +6.0..+13.5, z = -0.20)
    b.box((9.75, FLOOR_Y + 0.50, 0.20), (7.20, 1.00, 0.90), m["ag_green"], solid=True)
    b.box((9.75, FLOOR_Y + 1.03, 0.20), (7.36, 0.06, 1.02), m["wood_oak"])
    # Tool / parts wall racks along rear shop wall (z = -9.2, leaving 18.0 m deep clear bays and the back door free)
    b.box((-3.90, FLOOR_Y + 1.20, N + 0.70), (13.80, 2.40, 0.70), m["steel_dark"], solid=True)
    # Shop & Showroom Ceiling Lighting
    for lx in (-9.0, -1.5):
        b.box((lx, EAVE_Y - 0.16, 0.0), (1.20, 0.08, 12.00), m["lamp_cool"])
    b.box((9.50, SHOW_CEIL - 0.12, 4.50), (6.00, 0.08, 5.00), m["lamp_warm"])

    notes = (
        "Midwest Edge Landmark: Oxgate Farm Implement Dealer (`oxgate_implement_dealer`, 30.00 x 20.00 m "
        "steel agricultural equipment shed; overall 33.12 x 25.12 x 8.18 m including front-East concrete "
        "gravel-yard display kerb and roof-edge steel truss sign frame; zero on ground at shed middle, "
        "foundations to -0.25 m for gravel at any angle; no machinery). Two tall open service doors "
        "(x = -9.0 & -1.5, each 4.80 x 4.60 m, Borg 220 & tractor clear at 0.00 and +/-0.10 m, both "
        "exits OK), glazed SE showroom corner (open 2.20 x 2.50 m door, parts counter, 1.40 x 2.30 m "
        "shop passage), and an elevated 14.80 x 1.32 m blank `sign_panel` on open steel roof-edge struts. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_implement_dealer", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_implement_dealer", record["size_m"], shots=(("front", 34, 18), ("back", 214, 18)), middle=bl((1.0, 3.2, 1.0)))


if __name__ == "__main__":
    build()
