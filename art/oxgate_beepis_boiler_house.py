"""Oxgate Beepis Cereal Works (Detail Drawing 2, `tools/plan_oxgate_works.py` label `boiler`):
Boiler House (`oxgate_beepis_boiler_house`, exact 99.0 x 38.5 m drawing footprint).

Chosen: Built to fit strictly inside `x = -7439..-7340 (99.0 m)`, `z = 7381.5..7420.0 (38.5 m)` from
`tools/plan_oxgate_works.py` (one tall 16.2 m industrial brick hall standing for the drawing's 2
storeys, shifted to `x = -42.5..+25.5`). Features 7 true semicircular-arched steel-sash windows
along both long faces, grade-level door on West Mill Street (`-X, z = -10.5`), raised clerestory
monitor, East coal bunker/conveyor and East flue breeching reaching `+49.2` toward external
`kit_smokestack` (`octagon(-7320, 7400, 5)`), and West insulated main steam pipe on the drawn steam
line (`z = -0.75`) with its steel trestle gantry strictly inside the West rectangle line (`-49.2`).

Run with:  python3 art/build.py oxgate_beepis_boiler_house
Writes mods/base/models/oxgate_beepis_boiler_house.glb and art/data/oxgate_beepis_boiler_house.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick": "#874135",
    "brick_dark": "#652f25",
    "limestone": "#cbc4b5",
    "concrete": "#98948b",
    "roof": "#3d4146",
    "steel": "#495057",
    "steel_light": "#788088",
    "steel_dark": "#2d3238",
    "pipe": "#b8bcc0",
    "coal": "#242628",
    "glass": "#283a47",
    "door": "#404850",
    "sign_panel": "#efeae0",
}

# Drawing footprint 99.0 x 38.5 m (x = -49.5..+49.5, z = -19.25..+19.25; drawing storeys = 2).
# Chosen: one tall 16.2 m industrial boiler hall standing for the drawing's 2 storeys, shifted slightly East
# (x = -42.5..+25.5, 68.0 m long x 33.0 m wide) so BOTH the West (-X) steam pipe + trestle gantry (-49.2..-42.5)
# AND the East (+X) coal bunker/conveyor (+25.5..+48.0) + flue stub (+49.2) stay strictly INSIDE the 99.0 x 38.5 m
# rectangle! Per `plan_oxgate_works.py`, `kit_smokestack` stands outside the rectangle to the East (world x = -7320).
HX0, HX1 = -42.5, 25.5
HCX = (HX0 + HX1) / 2.0
HW = HX1 - HX0  # 68.0 m
HZ0, HZ1 = -16.5, 16.5
HD = HZ1 - HZ0  # 33.0 m
H_WALL = 16.20


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.34 if role in ("glass", "pipe") else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_beepis_boiler_house")
    b.first = m["brick"]

    # --- 1. Tall Brick Boiler Hall ---
    b.box((HCX, 0.35, 0.0), (HW + 0.60, 1.70, HD + 0.60), m["concrete"], solid=True)
    b.box((HCX, (1.20 + H_WALL) / 2.0, 0.0), (HW, H_WALL - 1.20, HD), m["brick"], solid=True)
    # Brick parapet + limestone cornice + dark roof slab + clerestory roof monitor
    b.box((HCX, H_WALL + 0.50, 0.0), (HW + 0.50, 0.42, HD + 0.50), m["limestone"])
    b.box((HCX, H_WALL + 0.76, 0.0), (HW - 1.20, 0.30, HD - 1.20), m["roof"], solid=True)
    b.box((HCX, H_WALL + 1.05, HZ0 + 0.32), (HW, 0.90, 0.64), m["brick_dark"])
    b.box((HCX, H_WALL + 1.05, HZ1 - 0.32), (HW, 0.90, 0.64), m["brick_dark"])
    b.box((HX0 + 0.32, H_WALL + 1.05, 0.0), (0.64, 0.90, HD), m["brick_dark"])
    b.box((HX1 - 0.32, H_WALL + 1.05, 0.0), (0.64, 0.90, HD), m["brick_dark"])
    # Tall roof monitor (y = 16.5..19.4 m)
    b.box((HCX, 17.85, 0.0), (HW - 10.0, 2.70, 11.0), m["steel"], solid=True)
    b.box((HCX, 19.35, 0.0), (HW - 9.0, 0.30, 11.8), m["roof"])
    for mz in (-5.56, 5.56):
        b.box((HCX, 17.95, mz), (HW - 12.0, 1.45, 0.12), m["glass"])

    # --- 2. Big TRUE Semicircular-Arched Industrial Windows & Brick Pilasters on Both Long Faces (+Z & -Z) ---
    for i in range(8):
        px = HX0 + 2.5 + i * 9.0
        for sz, out in ((HZ0, -1), (HZ1, 1)):
            b.box((px, H_WALL / 2.0, sz + out * 0.22), (1.10, H_WALL - 0.6, 0.44), m["brick_dark"])
        if i < 7:
            wx = px + 4.5
            r_arch = 2.30
            y_spring = 11.10  # semicircular crown reaches 13.40 m!
            for sz, out in ((HZ0, -1), (HZ1, 1)):
                # Rectangular lower sash (3.60..11.10) + true 10-segment semicircular arched glazed head (11.10..13.40)
                b.box((wx, (3.60 + y_spring) / 2.0, sz + out * 0.08), (4.60, y_spring - 3.60, 0.14), m["glass"])
                gslot = b.seen._slot(m["glass"])
                segs = 10
                zf = sz + out * 0.14
                vc = b.seen._v(*bl((wx, y_spring, zf)))
                arc_vs = [
                    b.seen._v(*bl((wx + math.cos(math.pi * k / segs) * r_arch,
                                   y_spring + math.sin(math.pi * k / segs) * r_arch, zf)))
                    for k in range(segs + 1)
                ]
                for k in range(segs):
                    tri = (vc, arc_vs[k], arc_vs[k + 1]) if out > 0 else (vc, arc_vs[k + 1], arc_vs[k])
                    f = b.seen.bm.faces.new(tri)
                    f.material_index = gslot
                    f.smooth = False
                # Curved semicircular limestone arch ring & keystone + stone sill
                b.box((wx, 3.52, sz + out * 0.14), (4.95, 0.24, 0.28), m["limestone"])
                for k in range(segs):
                    a0, a1 = math.pi * k / segs, math.pi * (k + 1) / segs
                    p0 = (wx + math.cos(a0) * (r_arch + 0.18), y_spring + math.sin(a0) * (r_arch + 0.18), sz + out * 0.18)
                    p1 = (wx + math.cos(a1) * (r_arch + 0.18), y_spring + math.sin(a1) * (r_arch + 0.18), sz + out * 0.18)
                    b.beam(p0, p1, 0.34, 0.30, m["limestone"])
                b.box((wx, y_spring + r_arch + 0.24, sz + out * 0.22), (0.65, 0.60, 0.34), m["limestone"])
                # Dark steel industrial window mullions (>= 0.08 m)
                for mx in (-1.50, 0.0, 1.50):
                    mh = (y_spring + math.sqrt(max(0.0, r_arch ** 2 - mx ** 2))) - 3.60
                    b.box((wx + mx, 3.60 + mh / 2.0, sz + out * 0.16), (0.10, mh, 0.08), m["steel_dark"])
                for my in (5.4, 7.6, 9.8, y_spring):
                    b.box((wx, my, sz + out * 0.16), (4.60, 0.10, 0.08), m["steel_dark"])

    # Grade-level industrial service door + personnel door on WEST Mill Street (-X) face (clear of plinth & windows!)
    # Plinth is cut clean / ramped at grade (y = 0.04) right outside the West wall (z = -10.5, clear of steam pipe at z=+0.5)
    b.box((HX0 - 0.32, 2.04, -10.50), (0.24, 4.00, 3.80), m["door"])
    b.box((HX0 - 0.36, 4.18, -10.50), (0.34, 0.28, 4.20), m["limestone"])
    b.box((HX0 - 0.70, 0.02, -10.50), (1.00, 0.08, 4.40), m["concrete"], solid=True)
    # Blank `sign_panel` on Works Road (-Z) and South (+Z) faces
    b.box((HCX, 15.10, HZ1 + 0.48), (18.0, 1.40, 0.14), m["sign_panel"])
    b.box((HCX, 15.10, HZ0 - 0.48), (18.0, 1.40, 0.14), m["sign_panel"])

    # --- 3. External Coal Bunker, Conveyor & East Flue Stub (ALL strictly inside x <= +49.50!) ---
    # Concrete coal pit & black coal heap at x = +38..+47, z = -12..-2
    b.box((42.5, 1.60, -7.0), (9.0, 3.20, 10.0), m["concrete"], solid=True)
    b.box((42.5, 3.45, -7.0), (7.6, 1.20, 8.4), m["coal"])
    # Elevated steel coal bunker attached to East wall (x = +25.5..+32.5, y = 7.5..15.2, z = -11..-3)
    b.box((29.0, 11.60, -7.0), (7.0, 7.20, 8.0), m["steel"], solid=True)
    b.box((29.0, 15.40, -7.0), (7.4, 0.36, 8.4), m["steel_dark"])
    for sx in (26.2, 31.8):
        for sz in (-10.4, -3.6):
            b.box((sx, 4.00, sz), (0.50, 8.00, 0.50), m["steel_dark"], solid=True)
    # Inclined enclosed steel coal conveyor climbing from coal hopper (+42.5, 3.4) up to top of bunker (+29.5, 14.2)
    b.beam((42.5, 3.40, -7.0), (29.5, 14.20, -7.0), 1.80, 1.80, m["steel_light"], solid=True)
    b.box((36.5, 4.20, -7.0), (0.45, 8.40, 2.40), m["steel_dark"], solid=True)
    # Steel flue breeching duct running East from boiler hall (+25.5) to East rectangle edge (+49.2) toward external `kit_smokestack`!
    b.box((37.35, 5.80, 0.75), (23.70, 3.20, 3.60), m["steel_dark"], solid=True)
    for fx in (32.0, 40.5, 48.6):
        b.box((fx, 2.10, 0.75), (0.65, 4.20, 3.20), m["concrete"], solid=True)

    # --- 4. Main Steam Pipe's First Span & Gantry Strictly INSIDE West Rectangle Line (x >= -49.50)! ---
    # Insulated steam main on the exact drawn steam line (model z = -0.75, world z = 7400) from West wall (-42.5) to -49.2!
    PIPE_Z = -0.75
    b.beam((-42.2, 7.00, PIPE_Z), (-49.2, 7.00, PIPE_Z), 1.15, 1.15, m["pipe"], solid=True)
    b.beam((-42.2, 5.70, PIPE_Z), (-49.2, 5.70, PIPE_Z), 0.55, 0.55, m["pipe"])
    # Steel pipe-bridge support gantry straddling z = -0.75 (posts at -2.15 & +0.65, strictly clear of steam line!)
    for pz in (PIPE_Z - 1.40, PIPE_Z + 1.40):
        b.box((-47.8, 3.80, pz), (0.36, 7.60, 0.36), m["steel_dark"], solid=True)
    b.box((-47.8, 5.20, PIPE_Z), (0.36, 0.32, 3.10), m["steel_dark"])
    b.box((-47.8, 7.60, PIPE_Z), (0.36, 0.32, 3.10), m["steel_dark"])
    for fx in (-44.0, -46.5, -48.9):
        b.box((fx, 7.00, PIPE_Z), (0.18, 1.42, 1.42), m["steel"])

    notes = (
        "Oxgate Beepis Cereal Works: Boiler House (`oxgate_beepis_boiler_house`, strictly inside "
        "exact 99.0 x 38.5 m rectangle in `tools/plan_oxgate_works.py` label `boiler`). Chosen: "
        "one tall 16.2 m industrial brick hall (19.5 m clerestory monitor) standing for the "
        "drawing's 2 storeys, with 7 true semicircular-arched steel-sash industrial windows along "
        "both +Z and -Z walls, grade-level service door on West Mill Street (-X, z=-10.5, clear of "
        "plinth and windows), external steel coal bunker & conveyor on the East side, East steel "
        "flue breeching duct to the East rectangle edge (+49.2) meeting the external drawing "
        "`kit_smokestack`, and insulated main steam pipe + steel trestle gantry kept strictly "
        "inside the West rectangle line (-49.2 >= -49.5). Blank `sign_panel` on +Z and -Z. "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_beepis_boiler_house", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_beepis_boiler_house", record["size_m"], shots=(("front", 30, 18), ("back", 210, 18)), middle=bl((0.0, 9.0, 0.0)))


if __name__ == "__main__":
    build()
