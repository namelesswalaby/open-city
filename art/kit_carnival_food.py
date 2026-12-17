"""Carnival on the Mall's Far Lot (Item 570): Concession Food Trailer (8 x 2.5 m) & Picnic Table.

`kit_carnival_food`: travelling carnival food trailer (8.0 x 2.5 m body, +Z to midway) resting on
tandem axles and corner stabiliser jacks over timber blocking, with its wide front serving hatch
propped open on twin hydraulic struts, fold-down stainless serving shelf, visible interior fry hood,
rooftop carnival marquee (`sign_panel`) and window-side menu board (`sign_panel`), portable
generator and twin LP propane cylinders mounted on the east A-frame tongue, and a grounded wooden
picnic table in front on the midway.

Collider (`solid-colonly`): the trailer (with tongue/generator) and the picnic table.

Run with:  python3 art/build.py kit_carnival_food
Writes mods/base/models/kit_carnival_food.glb and art/data/kit_carnival_food.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "trailer_cream": "#ebe4d2",
    "trailer_red": "#c4352c",
    "trailer_gold": "#e2b238",
    "stainless": "#aeb6bd",
    "steel_dark": "#2f3439",
    "interior_dark": "#3d4247",
    "rubber": "#232527",
    "timber_block": "#6b4f34",
    "picnic_wood": "#8f6942",
    "propane_white": "#e5e3dc",
    "gen_red": "#b52d26",
    "condiment_red": "#c92e28",
    "condiment_yel": "#e6bc2c",
    "bulb_warm": "#fff1b8",
    "sign_panel": "#f2eee2",
}


def build():
    oc.reset()
    shiny = ("stainless", "bulb_warm", "trailer_gold")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("kit_carnival_food")
    b.first = m["trailer_cream"]

    # Trailer centred at x = -0.40 (so 8.0 m body + 1.55 m east tongue balance nicely around X=0)
    TX = -0.40
    TZ = -0.35      # body spans z = -1.60 .. +0.90 (2.50 m deep), picnic table sits at z = +2.65
    W = 8.00
    D = 2.50
    Y0 = 0.62       # trailer chassis underside / floor
    Y1 = 3.04       # trailer roofline

    # --- 1. Chassis Frame, Tandem Axles, Corner Jacks on Timber Blocking ---
    b.box((TX, Y0 - 0.08, TZ), (W - 0.06, 0.16, D - 0.12), m["steel_dark"], solid=True)
    for ax in (TX - 1.15, TX - 0.10):
        for side in (-1, 1):
            b.seen.disc(bl((ax, 0.38, TZ + side * (D / 2.0 - 0.10))), 0.38, 0.24, m["rubber"], axis="y", sides=10)
            b.seen.disc(bl((ax, 0.38, TZ + side * (D / 2.0 - 0.08))), 0.18, 0.26, m["stainless"], axis="y", sides=8)
    for jx in (TX - 3.65, TX + 3.65):
        for jz in (TZ - 1.05, TZ + 1.05):
            b.box((jx, 0.09, jz), (0.36, 0.18, 0.36), m["timber_block"])
            b.box((jx, 0.36, jz), (0.10, 0.36, 0.10), m["steel_dark"])

    # --- 2. Food Trailer Shell (8.0 x 2.5 m) with Recessed Open Serving Window (+Z) ---
    # Back, left, right, and roof panels + recessed serving bay interior
    b.box((TX, (Y0 + Y1) / 2.0, TZ - D / 2.0 + 0.08), (W, Y1 - Y0, 0.16), m["trailer_cream"])
    b.box((TX - W / 2.0 + 0.08, (Y0 + Y1) / 2.0, TZ), (0.16, Y1 - Y0, D), m["trailer_cream"])
    b.box((TX + W / 2.0 - 0.08, (Y0 + Y1) / 2.0, TZ), (0.16, Y1 - Y0, D), m["trailer_cream"])
    b.box((TX, Y1 - 0.07, TZ), (W, 0.14, D), m["trailer_cream"])
    # Front wall (+Z, z = +0.90): lower apron below serving window (y = 0.62..1.48), upper header (2.56..3.04),
    # and left/right cheek panels flanking the wide 4.20 m open serving window (x = TX - 2.30 .. TX + 1.90)
    fz = TZ + D / 2.0 - 0.06
    b.box((TX, 1.05, fz), (W, 0.86, 0.12), m["trailer_red"])
    b.box((TX, 2.80, fz), (W, 0.48, 0.12), m["trailer_cream"])
    b.box((TX - 3.15, 2.02, fz), (1.70, 1.08, 0.12), m["trailer_cream"])
    b.box((TX + 2.95, 2.02, fz), (2.10, 1.08, 0.12), m["trailer_cream"])
    # Carnival red/gold wraparound lower waist stripe & diamond-plate bottom skirt
    b.box((TX, 1.05, TZ - D / 2.0 - 0.01), (W + 0.04, 0.82, 0.04), m["trailer_red"])
    for side in (-1, 1):
        b.box((TX + side * (W / 2.0 + 0.01), 1.05, TZ), (0.04, 0.82, D + 0.04), m["trailer_red"])
    b.box((TX, 1.46, TZ + D / 2.0 + 0.01), (W + 0.04, 0.09, 0.04), m["trailer_gold"])
    b.box((TX, 0.72, TZ + D / 2.0 + 0.01), (W + 0.04, 0.18, 0.04), m["stainless"])
    # Solid collider for the full 8.0 x 2.5 m trailer body
    b.hit((TX, 1.62, TZ), (W, 2.84, D))

    # Visible recessed concession interior inside the open serving window
    win_cx = TX - 0.20
    b.box((win_cx, 1.98, TZ - 0.45), (4.20, 1.24, 0.85), m["interior_dark"])
    b.box((win_cx, 2.36, TZ - 0.20), (3.60, 0.42, 0.52), m["stainless"])   # interior exhaust hood
    b.box((win_cx, 2.54, TZ + 0.42), (3.80, 0.06, 0.14), m["bulb_warm"])   # warm counter strip light

    # --- 3. Propped-Open Serving Hatch Awning, Struts & Fold-Down Stainless Shelf ---
    # Hinged at top of window (y = 2.56, z = +0.90), propped open outward to (y = 2.94, z = +1.96)
    b.beam((win_cx, 2.56, TZ + D / 2.0), (win_cx, 2.96, TZ + D / 2.0 + 1.08), 4.24, 0.07, m["trailer_red"])
    # Twin angled steel hydraulic support struts holding hatch open (>= 4 cm thick)
    for sx in (win_cx - 1.98, win_cx + 1.98):
        b.beam((sx, 1.72, TZ + D / 2.0 + 0.02), (sx, 2.86, TZ + D / 2.0 + 0.84), 0.045, 0.045, m["stainless"])
    # Fold-down exterior stainless serving shelf + condiment bottles
    shelf_z = TZ + D / 2.0 + 0.22
    b.box((win_cx, 1.44, shelf_z), (4.24, 0.06, 0.42), m["stainless"])
    for bx in (win_cx - 1.60, win_cx, win_cx + 1.60):
        b.beam((bx, 1.06, TZ + D / 2.0), (bx, 1.42, shelf_z + 0.12), 0.045, 0.045, m["steel_dark"])
    # Ketchup & mustard bottles + stainless napkin box on serving shelf
    b.seen.disc(bl((win_cx - 1.45, 1.58, shelf_z + 0.04)), 0.04, 0.20, m["condiment_red"], axis="z", sides=6)
    b.seen.disc(bl((win_cx - 1.32, 1.58, shelf_z + 0.04)), 0.04, 0.20, m["condiment_yel"], axis="z", sides=6)
    b.box((win_cx + 1.45, 1.55, shelf_z + 0.04), (0.16, 0.18, 0.14), m["stainless"])

    # --- 4. Rooftop Marquee (`sign_panel`), Side Menu Board (`sign_panel`), Exhaust & A/C ---
    # Folding carnival roof sign board facing +Z midway
    b.box((TX, 3.48, TZ + D / 2.0 - 0.10), (6.20, 0.86, 0.14), m["trailer_red"])
    b.box((TX, 3.48, TZ + D / 2.0 - 0.02), (5.68, 0.64, 0.04), m["sign_panel"])
    for k in range(11):
        b.box((TX - 2.90 + k * 0.58, 3.92, TZ + D / 2.0 - 0.02), (0.10, 0.10, 0.08), m["bulb_warm"])
    # Side menu board (`sign_panel`) mounted cleanly on right front cheek beside serving window
    b.box((TX + 2.95, 2.02, TZ + D / 2.0 + 0.05), (1.52, 0.96, 0.07), m["steel_dark"])
    b.box((TX + 2.95, 2.02, TZ + D / 2.0 + 0.095), (1.36, 0.80, 0.04), m["sign_panel"])
    # Rooftop grease hood vent & A/C unit
    b.box((TX - 1.40, 3.26, TZ - 0.30), (0.90, 0.44, 0.85), m["stainless"])
    b.box((TX + 1.85, 3.20, TZ - 0.25), (1.05, 0.32, 0.95), m["trailer_cream"])

    # --- 5. East A-Frame Trailer Tongue (+X), Portable Generator & Twin LP Propane Tanks ---
    t_x0 = TX + W / 2.0     # +3.60
    t_x1 = t_x0 + 1.58      # +5.18
    b.beam((t_x0, 0.56, TZ - 0.72), (t_x1, 0.56, TZ), 0.12, 0.12, m["steel_dark"])
    b.beam((t_x0, 0.56, TZ + 0.72), (t_x1, 0.56, TZ), 0.12, 0.12, m["steel_dark"])
    b.box(((t_x0 + t_x1) / 2.0 - 0.18, 0.62, TZ), (1.15, 0.06, 1.18), m["steel_dark"])
    # Tongue screw jack on timber block
    b.box((t_x1 - 0.06, 0.09, TZ), (0.34, 0.18, 0.34), m["timber_block"])
    b.box((t_x1 - 0.06, 0.42, TZ), (0.10, 0.50, 0.10), m["stainless"])
    # Portable carnival generator bolted onto the A-frame tongue deck
    gx, gz = t_x0 + 0.78, TZ + 0.04
    b.box((gx, 0.96, gz), (0.80, 0.58, 0.56), m["steel_dark"])
    b.box((gx, 1.24, gz), (0.76, 0.14, 0.52), m["gen_red"])          # red fuel tank top
    b.box((gx - 0.20, 0.94, gz + 0.30), (0.28, 0.34, 0.06), m["stainless"])  # outlet control panel
    # Twin upright LP propane cylinders tucked behind generator against trailer nose
    for pz in (TZ - 0.42, TZ - 0.02):
        b.seen.disc(bl((t_x0 + 0.24, 1.02, pz)), 0.16, 0.68, m["propane_white"], axis="z", sides=8)
        b.seen.disc(bl((t_x0 + 0.24, 1.38, pz)), 0.10, 0.10, m["stainless"], axis="z", sides=8)
    # Collider covering tongue + generator
    b.hit((t_x0 + 0.72, 0.72, TZ), (1.52, 1.38, 1.40))

    # --- 6. Grounded Wooden Picnic Table in Front (+Z Midway, z = +2.75) ---
    px, pz = TX, 2.75
    # Plank tabletop (2.10 x 0.80 m at y = 0.74 m)
    b.box((px, 0.74, pz), (2.10, 0.07, 0.80), m["picnic_wood"])
    # Twin attached bench seats (2.10 x 0.30 m at y = 0.44 m, z = pz +- 0.62)
    for side in (-1, 1):
        b.box((px, 0.44, pz + side * 0.62), (2.10, 0.06, 0.30), m["picnic_wood"])
    # A-frame timber legs & horizontal seat cross-bearers (grounded at y = 0.00)
    for lx in (px - 0.76, px + 0.76):
        b.box((lx, 0.40, pz), (0.09, 0.09, 1.48), m["picnic_wood"])
        b.beam((lx, 0.0, pz - 0.54), (lx, 0.72, pz - 0.26), 0.09, 0.09, m["picnic_wood"])
        b.beam((lx, 0.0, pz + 0.54), (lx, 0.72, pz + 0.26), 0.09, 0.09, m["picnic_wood"])
    # Solid collider for the picnic table
    b.hit((px, 0.39, pz), (2.12, 0.78, 1.54))

    notes = (
        "Travelling carnival food trailer (`kit_carnival_food`, 8.0 x 2.5 m trailer + east tongue + "
        "front picnic table, +Z to midway): tandem-axle concession trailer on timber-blocked corner "
        "jacks, wide front serving hatch propped open on twin hydraulic struts over a fold-down "
        "stainless counter shelf with condiments and visible fry hood, rooftop marquee (`sign_panel`) "
        "plus window-side menu board (`sign_panel`), portable generator and twin LP propane cylinders "
        "on the east A-frame tongue, and a grounded wooden picnic table in front. `solid-colonly` "
        "covers the trailer, tongue/generator, and picnic table."
    )
    record = oc.export("kit_carnival_food", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_carnival_food", record["size_m"])
    return record


if __name__ == "__main__":
    build()
