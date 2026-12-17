"""Carnival on the Mall's Far Lot (Item 570): Travelling Crew Camp (Campers, Pickup, Table, String Lights).

`kit_carnival_camp`: where the carnival crew lives during the week (+Z toward midway) before
hitching up on Sunday night:
  * West worn camper trailer (2.35 x 6.40 m, faded cream with rust-orange & brown stripe, tandem
    axles, corner jacks on timber blocking, rolled-out striped side awning facing the central yard).
  * East older camper trailer (2.30 x 5.60 m, warm tan with faded teal stripe, single axle, jacks
    on blocking, propane tank on front tongue).
  * Worn crew heavy-duty tow pickup parked along the north edge (5.10 x 2.00 m, faded steel blue,
    cab glazing, rubber tyres, spare timber cribbing & red toolbox in the bed).
  * Central courtyard between the campers: grounded folding table with coffee thermos & cups,
    red-and-white hard cooler, 4 folding webbed lawn chairs, and two catenary string-light cables
    with 14 warm glowing bulbs draped between the two camper eaves.

Collider (`solid-colonly`): the two campers and the pickup truck.

Run with:  python3 art/build.py kit_carnival_camp
Writes mods/base/models/kit_carnival_camp.glb and art/data/kit_carnival_camp.json.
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
    "camper_cream": "#e8e0cc",
    "camper_tan": "#dfd3bb",
    "stripe_rust": "#b5522c",
    "stripe_brown": "#5c3d28",
    "stripe_teal": "#3e7874",
    "awning_gold": "#d8a83e",
    "awning_cream": "#efe7d5",
    "truck_blue": "#3d5975",
    "truck_trim": "#b5bcc2",
    "glass_dark": "#2f414d",
    "steel_dark": "#2d3237",
    "rubber": "#232527",
    "timber_block": "#6b4f34",
    "propane_white": "#e5e3dc",
    "table_top": "#e4e0d5",
    "cooler_red": "#c4342d",
    "cooler_white": "#ecebe4",
    "chair_teal": "#348e88",
    "chair_orange": "#d6722d",
    "chair_gold": "#dab236",
    "chair_navy": "#334d6e",
    "cord_dark": "#24272b",
    "bulb_warm": "#fff1b8",
    "toolbox_red": "#b8312a",
}


def add_camper(b, cx, cz, width, length, body_mat, stripe_a, stripe_b, door_side, tandem, m):
    """Worn travelling camper trailer oriented along Z (tongue on +Z), grounded on tyres & blocking."""
    y0, y1 = 0.54, 2.74
    h = y1 - y0
    # Chassis frame & corner stabiliser jacks on timber blocking
    b.box((cx, y0 - 0.07, cz), (width - 0.12, 0.14, length - 0.20), m["steel_dark"])
    for sx in (-1, 1):
        for sz in (-1, 1):
            jx = cx + sx * (width / 2.0 - 0.20)
            jz = cz + sz * (length / 2.0 - 0.45)
            b.box((jx, 0.08, jz), (0.32, 0.16, 0.32), m["timber_block"])
            b.box((jx, 0.32, jz), (0.09, 0.34, 0.09), m["steel_dark"])
    # Rubber tyres (tandem or single axle)
    axle_zs = (cz - 0.55, cz + 0.45) if tandem else (cz - 0.15,)
    for az in axle_zs:
        for sx in (-1, 1):
            b.seen.disc(bl((cx + sx * (width / 2.0 - 0.04), 0.36, az)), 0.36, 0.22, m["rubber"], axis="x", sides=10)
            b.seen.disc(bl((cx + sx * (width / 2.0 - 0.02), 0.36, az)), 0.17, 0.24, m["truck_trim"], axis="x", sides=8)
    # Main aluminium camper body + stripes + roof A/C
    b.box((cx, (y0 + y1) / 2.0, cz), (width, h, length), body_mat)
    b.box((cx, 1.38, cz), (width + 0.04, 0.24, length + 0.03), stripe_a)
    b.box((cx, 1.18, cz), (width + 0.04, 0.10, length + 0.03), stripe_b)
    b.box((cx, y1 + 0.14, cz - 0.35), (0.88, 0.28, 0.96), m["cooler_white"])
    # Entry door & metal step facing courtyard (`door_side`: +1 east or -1 west)
    dx = cx + door_side * (width / 2.0 + 0.02)
    b.box((dx, 1.50, cz + 0.85), (0.05, 1.78, 0.72), m["cooler_white"])
    b.box((dx + door_side * 0.02, 1.92, cz + 0.85), (0.04, 0.52, 0.42), m["glass_dark"])
    b.box((cx + door_side * (width / 2.0 + 0.22), 0.28, cz + 0.85), (0.36, 0.07, 0.72), m["steel_dark"])
    # Side windows on courtyard face & opposite face
    for wz in (cz - 1.55, cz - 0.25):
        b.box((dx, 1.82, wz), (0.05, 0.62, 0.96), m["glass_dark"])
        b.box((cx - door_side * (width / 2.0 + 0.02), 1.82, wz), (0.05, 0.62, 0.96), m["glass_dark"])
    # Front hitch tongue (+Z) + twin propane tank + tongue jack
    tz0 = cz + length / 2.0
    tz1 = tz0 + 1.25
    b.beam((cx - 0.58, 0.48, tz0), (cx, 0.48, tz1), 0.10, 0.10, m["steel_dark"])
    b.beam((cx + 0.58, 0.48, tz0), (cx, 0.48, tz1), 0.10, 0.10, m["steel_dark"])
    b.box((cx, 0.08, tz1 - 0.06), (0.28, 0.16, 0.28), m["timber_block"])
    b.box((cx, 0.34, tz1 - 0.06), (0.09, 0.40, 0.09), m["truck_trim"])
    b.seen.disc(bl((cx, 0.84, tz0 + 0.36)), 0.16, 0.62, m["propane_white"], axis="z", sides=8)
    # Solid collider for camper + tongue
    b.hit((cx, 1.48, cz + 0.45), (width + 0.10, 2.74, length + 1.20))


def add_lawn_chair(b, cx, cz, yaw_deg, web_mat, m):
    """Folding webbed aluminium lawn chair grounded cleanly at y = 0.00 (all bars >= 3.5 cm)."""
    a = math.radians(yaw_deg)
    ca, sa = math.cos(a), math.sin(a)

    def pt(lx, ly, lz):
        return (cx + lx * ca - lz * sa, ly, cz + lx * sa + lz * ca)

    # Four grounded U-legs & armrests
    for sx in (-0.26, 0.26):
        b.beam(pt(sx, 0.02, -0.24), pt(sx, 0.42, -0.24), 0.036, 0.036, m["truck_trim"])
        b.beam(pt(sx, 0.02, 0.24), pt(sx, 0.42, 0.24), 0.036, 0.036, m["truck_trim"])
        b.beam(pt(sx, 0.03, -0.24), pt(sx, 0.03, 0.24), 0.036, 0.036, m["truck_trim"])
        b.beam(pt(sx, 0.62, -0.26), pt(sx, 0.62, 0.24), 0.04, 0.04, m["truck_trim"])
        b.beam(pt(sx, 0.42, 0.22), pt(sx, 0.62, 0.22), 0.036, 0.036, m["truck_trim"])
        b.beam(pt(sx, 0.42, -0.24), pt(sx, 0.90, -0.32), 0.036, 0.036, m["truck_trim"])
    # Seat & backrest webbing slabs
    b.beam(pt(-0.24, 0.43, 0.0), pt(0.24, 0.43, 0.0), 0.46, 0.05, web_mat)
    b.beam(pt(-0.24, 0.68, -0.28), pt(0.24, 0.68, -0.28), 0.06, 0.44, web_mat)


def add_string_lights(b, x0, x1, z_line, y_end, sag, m):
    """Catenary festoon string-light cable (>= 3.5 cm) with 7 warm glowing bulbs between campers."""
    segs = 8
    pts = []
    for i in range(segs + 1):
        t = i / segs
        px = x0 + (x1 - x0) * t
        py = y_end - sag * 4.0 * t * (1.0 - t)
        pts.append((px, py, z_line))
    for i in range(segs):
        b.beam(pts[i], pts[i + 1], 0.035, 0.035, m["cord_dark"])
    for i in range(1, segs):
        px, py, pz = pts[i]
        b.seen.disc(bl((px, py - 0.07, pz)), 0.06, 0.11, m["bulb_warm"], axis="z", sides=6)


def build():
    oc.reset()
    shiny = ("glass_dark", "truck_trim", "bulb_warm")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("kit_carnival_camp")
    b.first = m["camper_cream"]

    # --- 1. West Worn Camper Trailer (x = -4.55, z = -0.35, 2.35 x 6.40 m, awning facing courtyard) ---
    add_camper(b, -4.55, -0.35, 2.35, 6.40, m["camper_cream"], m["stripe_rust"], m["stripe_brown"], +1, True, m)
    # Rolled-out gold/cream awning on east side of west camper (x = -3.38..-1.88, z = -1.90..+1.80)
    for k in range(6):
        az = -1.65 + k * 0.62
        amat = m["awning_gold"] if k % 2 == 0 else m["awning_cream"]
        b.beam((-3.38, 2.52, az), (-1.85, 2.22, az), 0.62, 0.06, amat)
    for pz in (-1.85, 1.65):
        b.beam((-1.88, 0.0, pz), (-1.88, 2.22, pz), 0.045, 0.045, m["truck_trim"])

    # --- 2. East Older Camper Trailer (x = +4.55, z = -0.15, 2.30 x 5.60 m) ---
    add_camper(b, 4.55, -0.15, 2.30, 5.60, m["camper_tan"], m["stripe_teal"], m["steel_dark"], -1, False, m)

    # --- 3. Worn Crew Heavy-Duty Pickup Truck (parked across north edge at x = +0.10, z = -4.30) ---
    px, pz = 0.10, -4.30  # oriented along X (nose pointing east +X, bed on west -X)
    # Lower chassis, chrome bumpers, and four grounded rubber tyres
    b.box((px, 0.56, pz), (5.00, 0.24, 1.88), m["steel_dark"])
    b.box((px + 2.58, 0.56, pz), (0.14, 0.22, 1.98), m["truck_trim"])
    b.box((px - 2.56, 0.56, pz), (0.14, 0.22, 1.98), m["truck_trim"])
    for wx in (px - 1.55, px + 1.55):
        for side in (-1, 1):
            b.seen.disc(bl((wx, 0.40, pz + side * 0.90)), 0.40, 0.26, m["rubber"], axis="y", sides=10)
            b.seen.disc(bl((wx, 0.40, pz + side * 0.92)), 0.20, 0.28, m["truck_trim"], axis="y", sides=8)
    # Hood (+X), crew cab (centre), and open pickup bed (-X)
    b.box((px + 1.68, 0.94, pz), (1.68, 0.56, 1.94), m["truck_blue"])     # engine hood
    b.box((px + 2.54, 0.92, pz), (0.06, 0.42, 1.68), m["truck_trim"])     # front grille
    b.box((px + 0.15, 0.96, pz), (1.50, 0.62, 1.94), m["truck_blue"])     # lower cab
    b.box((px + 0.12, 1.56, pz), (1.38, 0.62, 1.80), m["truck_blue"])     # upper cab roof
    b.box((px + 0.14, 1.54, pz), (1.42, 0.46, 1.68), m["glass_dark"])     # cab windshield & rear glass
    b.box((px + 0.14, 1.54, pz), (1.16, 0.46, 1.84), m["glass_dark"])     # side door glass
    # Open pickup bed side walls, tailgate & floor loaded with spare cribbing & red toolbox
    b.box((px - 1.55, 0.72, pz), (1.92, 0.12, 1.88), m["steel_dark"])
    for side in (-1, 1):
        b.box((px - 1.55, 1.00, pz + side * 0.90), (1.94, 0.50, 0.12), m["truck_blue"])
    b.box((px - 2.48, 1.00, pz), (0.12, 0.50, 1.92), m["truck_blue"])
    b.box((px - 0.92, 1.00, pz), (0.52, 0.44, 1.64), m["toolbox_red"])    # cross-bed steel toolbox
    b.box((px - 1.82, 0.88, pz - 0.22), (0.95, 0.22, 0.68), m["timber_block"])
    b.box((px - 1.78, 1.08, pz + 0.18), (0.85, 0.20, 0.56), m["timber_block"])
    # Solid collider for the pickup truck
    b.hit((px, 0.94, pz), (5.24, 1.88, 2.04))

    # --- 4. Central Courtyard: Folding Table, Cooler, 4 Lawn Chairs, Catenary String Lights ---
    # Folding table at (0.10, +0.45)
    tx, tz = 0.10, 0.45
    b.box((tx, 0.74, tz), (1.84, 0.06, 0.78), m["table_top"])
    for lx in (tx - 0.76, tx + 0.76):
        for lz in (tz - 0.30, tz + 0.30):
            b.box((lx, 0.36, lz), (0.04, 0.72, 0.04), m["steel_dark"])
        b.box((lx, 0.18, tz), (0.04, 0.04, 0.62), m["steel_dark"])
    # Coffee thermos & two camp mugs on folding table
    b.seen.disc(bl((tx - 0.35, 0.92, tz - 0.08)), 0.055, 0.28, m["cooler_red"], axis="z", sides=8)
    b.seen.disc(bl((tx + 0.22, 0.83, tz + 0.12)), 0.045, 0.11, m["awning_cream"], axis="z", sides=8)
    b.seen.disc(bl((tx + 0.44, 0.83, tz - 0.10)), 0.045, 0.11, m["chair_teal"], axis="z", sides=8)

    # Red-and-white hard camp cooler grounded beside folding table (-1.15, +0.35)
    b.box((-1.15, 0.20, 0.35), (0.68, 0.40, 0.44), m["cooler_red"])
    b.box((-1.15, 0.42, 0.35), (0.70, 0.08, 0.46), m["cooler_white"])

    # Four folding webbed lawn chairs grouped naturally around the table
    add_lawn_chair(b, -0.55, 1.55, 165.0, m["chair_teal"], m)
    add_lawn_chair(b, 0.85, 1.50, -155.0, m["chair_orange"], m)
    add_lawn_chair(b, -0.35, -0.70, 15.0, m["chair_gold"], m)
    add_lawn_chair(b, 1.55, -0.35, -75.0, m["chair_navy"], m)

    # Two warm catenary festoon string-light cables draped cleanly between the two camper roof eaves
    add_string_lights(b, -3.38, 3.40, -1.25, 2.70, 0.42, m)
    add_string_lights(b, -3.38, 3.40, 1.40, 2.70, 0.46, m)

    notes = (
        "Travelling carnival crew camp (`kit_carnival_camp`, +Z toward midway): two worn lived-in "
        "camper trailers (6.40 m rust-striped west camper with rolled-out awning & 5.60 m teal-striped "
        "east camper, both on tyres and timber-blocked jacks with propane tongues) plus a worn steel-blue "
        "crew pickup loaded with spare cribbing and a red toolbox along the north edge. Between them: "
        "folding table with thermos & mugs, red-and-white cooler, 4 webbed folding lawn chairs, and two "
        "catenary string-light cables with 14 warm glowing bulbs. `solid-colonly` covers the two campers "
        "and the pickup."
    )
    record = oc.export("kit_carnival_camp", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_carnival_camp", record["size_m"])
    return record


if __name__ == "__main__":
    build()
