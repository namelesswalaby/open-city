"""Oxgate highway boat and caravan sales lot (oxgate_boat_caravan_sales).

Asymmetrical small-town American roadside boat and camper dealer (~16.4 x 18.2 m, +Z highway front):
  * Front-west corrugated cream-and-teal marine sales office under an asymmetric forward-cantilevered
    shed roof with blank sign_panel fascia, pennant bunting pole, and an attached lower open-front
    outboard and trailer-hitch rigging bay.
  * Two distinct boats on steel trailers parked asymmetrically on the east display gravel: a white-and-teal
    fiberglass runabout with windscreen and outboard motor up front, and an aluminum flat-bottom river
    fishing skiff behind it.
  * Two lived-in family travel caravans parked asymmetrically behind the shop around a small domestic
    courtyard with cinderblock jacks, twin propane bottles, striped patio awning, wooden steps, warm
    curtained windows, and a picnic table.
  * Step-free walkable sales shop floor through open 1.45 x 2.30 m front door and open 1.20 x 2.20 m
    rear courtyard door.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "gravel": "#918b7e",
    "concrete": "#a29e95",
    "siding_cream": "#eae3d2",
    "cedar_trim": "#7d5636",
    "teal_marine": "#266873",
    "navy_hull": "#203b59",
    "hull_white": "#f2f0ea",
    "alum_skiff": "#aeb6bd",
    "outboard_red": "#b5332a",
    "caravan_gold": "#c9963b",
    "caravan_mint": "#5b8c7a",
    "awning_stripe": "#c44934",
    "roof_tin": "#4c545c",
    "floor_wood": "#8f6b47",
    "plaster": "#e8e2d5",
    "steel": "#7b838b",
    "steel_dark": "#262a30",
    "tyre": "#1f2226",
    "propane_white": "#e5e8eb",
    "bunting_gold": "#e3ae2e",
    "glass": "#2b4354",
    "glass_warm": "#dfb468",
    "sign_panel": "#f3efe4",
}

FLOOR_Y = 0.04
T = 0.24


def add_runabout_on_trailer(b, cx, cz, m):
    """White-and-teal fiberglass runabout boat sitting on a galvanized single-axle trailer (+Z bow)."""
    # Steel trailer A-frame tongue (+Z), axle, wheels, winch post
    b.beam((cx - 0.58, 0.40, cz - 2.10), (cx, 0.40, cz + 2.75), 0.10, 0.10, m["steel"], solid=True)
    b.beam((cx + 0.58, 0.40, cz - 2.10), (cx, 0.40, cz + 2.75), 0.10, 0.10, m["steel"], solid=True)
    b.box((cx, 0.40, cz - 0.45), (1.76, 0.09, 0.12), m["steel_dark"], solid=True)
    b.box((cx, 0.40, cz - 2.05), (1.36, 0.09, 0.12), m["steel"], solid=True)
    b.box((cx, 0.24, cz + 2.35), (0.08, 0.44, 0.08), m["steel_dark"], solid=True)
    b.beam((cx, 0.42, cz + 2.15), (cx, 0.98, cz + 2.32), 0.09, 0.09, m["steel"], solid=True)
    for side in (-1, 1):
        wx = cx + side * 0.92
        b.seen.disc(bl((wx, 0.34, cz - 0.45)), 0.34, 0.20, m["tyre"], axis="x", sides=10)
        b.seen.disc(bl((wx + side * 0.02, 0.34, cz - 0.45)), 0.18, 0.21, m["steel"], axis="x", sides=8)
        b.box((wx, 0.72, cz - 0.45), (0.24, 0.10, 0.76), m["steel"])

    # Tapered V-bow fiberglass hull (outline in x, z from stern cz-2.20 to bow tip cz+2.25)
    hull_pts = [
        (cx - 0.84, cz - 2.20),
        (cx + 0.84, cz - 2.20),
        (cx + 0.88, cz - 0.40),
        (cx + 0.72, cz + 1.15),
        (cx, cz + 2.22),
        (cx - 0.72, cz + 1.15),
        (cx - 0.88, cz - 0.40),
    ]
    b.slab(hull_pts, 0.50, 0.86, m["navy_hull"], solid=True,
           top_y=[0.88, 0.88, 0.92, 0.98, 1.10, 0.98, 0.92],
           bottom_y=[0.52, 0.52, 0.48, 0.54, 0.72, 0.54, 0.48])
    b.slab(hull_pts, 0.88, 1.14, m["hull_white"], solid=True,
           top_y=[1.14, 1.14, 1.18, 1.24, 1.34, 1.24, 1.18],
           bottom_y=[0.88, 0.88, 0.92, 0.98, 1.10, 0.98, 0.92])
    # Foredeck, cockpit well, raked windscreen, seats, and stern outboard motor
    fore_pts = [
        (cx - 0.80, cz + 0.35),
        (cx + 0.80, cz + 0.35),
        (cx + 0.68, cz + 1.15),
        (cx, cz + 2.16),
        (cx - 0.68, cz + 1.15),
    ]
    b.slab(fore_pts, 1.16, 1.28, m["teal_marine"], solid=True,
           top_y=[1.26, 1.26, 1.30, 1.38, 1.30],
           bottom_y=[1.14, 1.14, 1.18, 1.26, 1.18])
    b.beam((cx, 1.26, cz + 0.42), (cx, 1.62, cz + 0.14), 1.44, 0.06, m["glass"])
    for sx in (-0.38, 0.38):
        b.box((cx + sx, 1.06, cz - 0.38), (0.44, 0.36, 0.42), m["hull_white"])
    b.box((cx, 1.04, cz - 1.55), (1.36, 0.34, 0.44), m["teal_marine"])
    # Outboard motor on transom (-Z)
    b.box((cx, 1.26, cz - 2.38), (0.38, 0.48, 0.44), m["navy_hull"], solid=True)
    b.box((cx, 0.78, cz - 2.36), (0.12, 0.56, 0.22), m["steel_dark"])


def add_skiff_on_trailer(b, cx, cz, m):
    """Smaller aluminum flat-bottom river fishing skiff on black tubular trailer."""
    b.beam((cx - 0.46, 0.34, cz - 1.70), (cx, 0.34, cz + 2.20), 0.08, 0.08, m["steel_dark"], solid=True)
    b.beam((cx + 0.46, 0.34, cz - 1.70), (cx, 0.34, cz + 2.20), 0.08, 0.08, m["steel_dark"], solid=True)
    b.box((cx, 0.34, cz - 0.30), (1.52, 0.08, 0.10), m["steel_dark"], solid=True)
    for side in (-1, 1):
        wx = cx + side * 0.80
        b.seen.disc(bl((wx, 0.28, cz - 0.30)), 0.28, 0.18, m["tyre"], axis="x", sides=10)
        b.seen.disc(bl((wx + side * 0.02, 0.28, cz - 0.30)), 0.14, 0.19, m["steel"], axis="x", sides=8)

    skiff_pts = [
        (cx - 0.68, cz - 1.75),
        (cx + 0.68, cz - 1.75),
        (cx + 0.70, cz + 0.70),
        (cx + 0.42, cz + 1.75),
        (cx - 0.42, cz + 1.75),
        (cx - 0.70, cz + 0.70),
    ]
    b.slab(skiff_pts, 0.44, 0.90, m["alum_skiff"], solid=True,
           top_y=[0.90, 0.90, 0.94, 1.02, 1.02, 0.94],
           bottom_y=[0.44, 0.44, 0.44, 0.56, 0.56, 0.44])
    for bz_seat in (-1.15, -0.15, 0.85):
        b.box((cx, 0.88, cz + bz_seat), (1.24, 0.08, 0.34), m["cedar_trim"])
    b.box((cx, 1.08, cz - 1.88), (0.30, 0.36, 0.34), m["outboard_red"], solid=True)
    b.box((cx, 0.70, cz - 1.86), (0.10, 0.44, 0.18), m["steel_dark"])


def add_lived_in_caravan(b, cx, cz, length_x, width_z, stripe_mat, hitch_dir, has_awning, m):
    """Vintage lived-in rounded-roof travel caravan on cinderblock jacks with propane & warm windows."""
    y0, yh = 0.46, 2.52
    # Cinderblock corner jacks + axle & wheels
    for dx in (-length_x * 0.38, length_x * 0.38):
        for dz in (-width_z * 0.40, width_z * 0.40):
            b.box((cx + dx, 0.23, cz + dz), (0.28, 0.46, 0.24), m["concrete"], solid=True)
    for sz in (-1, 1):
        wz = cz + sz * (width_z / 2.0 + 0.05)
        b.seen.disc(bl((cx - hitch_dir * 0.35, 0.34, wz)), 0.34, 0.20, m["tyre"], axis="y", sides=10)
        b.seen.disc(bl((cx - hitch_dir * 0.35, 0.34, wz + sz * 0.02)), 0.17, 0.21, m["steel"], axis="y", sides=8)

    # Main cream body + bold retro mid-stripe + gently arched roof crown
    b.box((cx, (y0 + yh) / 2.0, cz), (length_x, yh - y0, width_z), m["siding_cream"], solid=True)
    b.box((cx, 1.24, cz), (length_x + 0.04, 0.44, width_z + 0.04), stripe_mat)
    b.seen.prism((cx, -cz, yh, length_x + 0.02, width_z + 0.02),
                 (cx, -cz, yh + 0.24, length_x - 0.55, width_z - 0.45), m["hull_white"])
    b.solid.prism((cx, -cz, yh, length_x + 0.02, width_z + 0.02),
                  (cx, -cz, yh + 0.24, length_x - 0.55, width_z - 0.45), b.first)
    # Roof vent hatch
    b.box((cx + 0.65, yh + 0.28, cz), (0.58, 0.12, 0.58), m["propane_white"])

    # Hitch A-frame tongue + twin white propane bottles at hitch_dir end
    hx = cx + hitch_dir * (length_x / 2.0)
    b.beam((hx, 0.50, cz - 0.55), (hx + hitch_dir * 1.15, 0.50, cz), 0.09, 0.09, m["steel_dark"], solid=True)
    b.beam((hx, 0.50, cz + 0.55), (hx + hitch_dir * 1.15, 0.50, cz), 0.09, 0.09, m["steel_dark"], solid=True)
    b.box((hx + hitch_dir * 1.05, 0.26, cz), (0.08, 0.52, 0.08), m["steel_dark"], solid=True)
    for pz_off in (-0.24, 0.24):
        b.seen.disc(bl((hx + hitch_dir * 0.42, 0.84, cz + pz_off)), 0.20, 0.62, m["propane_white"], axis="z", sides=10)

    # Warm lit curtained windows on both long sides (+Z courtyard face & -Z back face) and door + wooden steps
    for face_s in (-1, 1):
        fz = cz + face_s * (width_z / 2.0 + 0.02)
        b.box((cx - 1.15, 1.66, fz), (1.35, 0.72, 0.05), m["glass_warm"])
        b.box((cx + 1.35, 1.66, fz), (1.10, 0.72, 0.05), m["glass_warm"])
    # Courtyard-side camper door (+Z face) & two wooden steps
    door_x = cx + 0.18
    cz_door = cz + width_z / 2.0
    b.box((door_x, 1.44, cz_door + 0.02), (0.78, 1.76, 0.05), m["teal_marine"])
    b.box((door_x, 1.72, cz_door + 0.04), (0.46, 0.46, 0.04), m["glass_warm"])
    b.box((door_x, 0.16, cz_door + 0.32), (0.86, 0.32, 0.54), m["cedar_trim"], solid=True)

    if has_awning:
        # Roll-out patio awning facing the courtyard (+Z) supported on slender aluminum poles
        b.beam((cx - 0.10, 2.42, cz_door + 0.02), (cx - 0.10, 2.12, cz_door + 1.68), length_x * 0.76, 0.07, m["awning_stripe"])
        for px_a in (cx - length_x * 0.36, cx + length_x * 0.32):
            b.beam((px_a, 0.02, cz_door + 1.62), (px_a, 2.12, cz_door + 1.62), 0.07, 0.07, m["steel"], solid=True)


def build():
    oc.reset()
    shiny = ("glass", "glass_warm", "hull_white", "teal_marine", "alum_skiff", "steel")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_boat_caravan_sales")
    b.first = m["cedar_trim"]

    # Compact gravel yard pad: x = -7.90 .. +7.90 (15.8 m), z = -8.90 .. +7.90 (16.8 m)
    # Tucked footing skirt under main shop only + thin 2 cm gravel yard surface
    b.box((-2.70, -0.22, 2.15), (9.80, 0.44, 6.80), m["concrete"], solid=True)
    b.box((0.00, 0.01, -0.50), (15.80, 0.02, 16.80), m["gravel"], solid=False)

    # --- 1. Asymmetrical Marine & Caravan Sales Shop + Open Hitch Rigging Bay ---
    # Closed sales office: x = -7.60 .. -1.30 (6.30 m), z = -1.20 .. +5.50 (6.70 m)
    # Attached open-front rigging lean-to: x = -1.30 .. +2.20 (3.50 m), z = -1.00 .. +4.70 (5.70 m)
    xs0, xs1, xs2 = -7.60, -1.30, 2.20
    zs0, zs1 = -1.20, 5.50
    h_back, h_front = 3.35, 4.15

    # Step-free interior wood floor (y = 0.00 .. 0.04) & concrete rigging slab
    b.box((-4.45, FLOOR_Y / 2.0, 2.15), (6.16, FLOOR_Y, 6.56), m["floor_wood"], solid=True)
    b.box((0.45, FLOOR_Y / 2.0, 1.85), (3.44, FLOOR_Y, 5.64), m["concrete"], solid=True)
    b.box((-4.45, 0.02, zs1 + 0.65), (6.26, 0.04, 1.26), m["concrete"], solid=True)
    b.box((-4.45, h_back - 0.10, 2.15), (6.00, 0.10, 6.30), m["plaster"], solid=True)

    # Sales office walls: front (+Z) has wide boat-accessory display glass (-6.00) and open entrance (-3.15, 1.45 x 2.30)
    b.wall("x", zs1 - T / 2.0, xs0, xs1, h_back, m["siding_cream"],
           gaps=[
               (-5.85, 2.35, 0.68, 2.48),
               (-3.15, 1.45, 0.00, 2.30),
           ],
           thick=T, bottom=0.0)
    b.box((-5.85, 1.58, zs1 - T / 2.0), (2.29, 1.76, 0.05), m["glass"], solid=True)
    b.box((-5.85, 0.64, zs1 + 0.04), (2.48, 0.08, 0.12), m["teal_marine"])
    # Open front door frame + inward-swung door leaf
    for jx in (-3.91, -2.39):
        b.box((jx, 1.16, zs1 + 0.03), (0.08, 2.32, 0.10), m["teal_marine"])
    b.box((-3.15, 2.35, zs1 + 0.03), (1.60, 0.10, 0.10), m["teal_marine"])
    b.box((-2.46, 1.13, zs1 - T - 0.42), (0.06, 2.22, 0.80), m["teal_marine"], solid=True)

    # Rear (-Z) office wall: open back door (-4.85, 1.20 x 2.20) leading straight out to the family's caravans!
    b.wall("x", zs0 + T / 2.0, xs0, xs1, h_back, m["siding_cream"],
           gaps=[
               (-4.85, 1.20, 0.00, 2.20),
               (-2.55, 1.40, 0.96, 2.28),
           ],
           thick=T, bottom=0.0)
    b.box((-2.55, 1.62, zs0 + T / 2.0), (1.34, 1.28, 0.05), m["glass"], solid=True)
    b.box((-4.85, 2.25, zs0 - 0.03), (1.38, 0.10, 0.10), m["teal_marine"])
    b.box((-5.82, 1.09, zs0 - 0.07), (0.76, 2.14, 0.06), m["teal_marine"], solid=True)

    # West (-X) & dividing East (+X) walls of sales office
    b.wall("z", xs0 + T / 2.0, zs0 + T, zs1 - T, h_back, m["siding_cream"],
           gaps=[(2.20, 2.10, 0.86, 2.38)], thick=T, bottom=0.0)
    b.box((xs0 + T / 2.0, 1.62, 2.20), (0.05, 1.48, 2.04), m["glass"], solid=True)
    b.wall("z", xs1 - T / 2.0, zs0 + T, zs1 - T, h_back, m["siding_cream"],
           gaps=[(1.85, 1.40, 0.96, 2.30)], thick=T, bottom=0.0)
    b.box((xs1 - T / 2.0, 1.63, 1.85), (0.05, 1.30, 1.34), m["glass"], solid=True)

    # Upper sloped clerestory walls rising from h_back (3.35) at zs0 to h_front (4.15) at zs1
    b.box((-4.45, (h_back + h_front) / 2.0, zs1 - T / 2.0), (6.30, h_front - h_back, T), m["teal_marine"], solid=True)
    for x_ch in (xs0 + T / 2.0, xs1 - T / 2.0):
        b.slab(
            [(x_ch - T / 2.0, zs0), (x_ch + T / 2.0, zs0), (x_ch + T / 2.0, zs1), (x_ch - T / 2.0, zs1)],
            h_back,
            h_front,
            m["siding_cream"],
            solid=True,
            top_y=[h_back + 0.02, h_back + 0.02, h_front, h_front],
            bottom_y=[h_back, h_back, h_back, h_back],
        )

    # Forward-cantilevered teal standing-seam shed roof over sales office + large blank highway sign_panel
    b.slab(
        [(xs0 - 0.32, zs0 - 0.36), (xs1 + 0.24, zs0 - 0.36), (xs1 + 0.24, zs1 + 1.35), (xs0 - 0.32, zs1 + 1.35)],
        h_back,
        h_front + 0.36,
        m["teal_marine"],
        solid=True,
        top_y=[h_back + 0.14, h_back + 0.14, h_front + 0.38, h_front + 0.38],
        bottom_y=[h_back, h_back, h_front + 0.22, h_front + 0.22],
    )
    b.box((-4.45, h_front + 0.68, zs1 + 1.18), (5.80, 0.86, 0.12), m["cedar_trim"], solid=True)
    b.box((-4.45, h_front + 0.68, zs1 + 1.26), (5.54, 0.68, 0.04), m["sign_panel"])

    # Attached lower open-front Outboard & Hitch Rigging Lean-To (x = -1.30 .. +2.20, open toward +Z)
    b.wall("x", -0.88, xs1, xs2, 2.86, m["siding_cream"], thick=0.22, bottom=0.0)
    b.wall("z", xs2 - 0.11, -0.88, 4.65, 2.86, m["siding_cream"],
           gaps=[(1.95, 1.40, 1.10, 2.20)], thick=0.22, bottom=0.0)
    b.box((xs2 - 0.11, 1.65, 1.95), (0.05, 1.06, 1.34), m["glass"], solid=True)
    b.box((xs2 - 0.12, 1.43, 4.58), (0.20, 2.86, 0.20), m["cedar_trim"], solid=True)
    b.slab(
        [(xs1 - 0.04, -1.15), (xs2 + 0.26, -1.15), (xs2 + 0.26, 4.88), (xs1 - 0.04, 4.88)],
        2.84,
        3.32,
        m["roof_tin"],
        solid=True,
        top_y=[3.32, 2.96, 2.96, 3.32],
        bottom_y=[3.18, 2.84, 2.84, 3.18],
    )
    # Outboard display rack & hitch parts inside the open rigging bay
    b.box((0.45, FLOOR_Y + 0.56, 0.15), (2.30, 0.10, 0.54), m["cedar_trim"], solid=True)
    for ox_m, o_mat in ((-0.25, m["navy_hull"]), (0.55, m["outboard_red"]), (1.25, m["teal_marine"])):
        b.box((ox_m, FLOOR_Y + 0.84, 0.15), (0.34, 0.42, 0.36), o_mat, solid=True)
        b.box((ox_m, FLOOR_Y + 0.40, 0.18), (0.10, 0.48, 0.18), m["steel_dark"])

    # Walkable Sales Shop Interior: L-desk on west side (-6.40), leaving wide straight walk-through aisle (-4.90..-2.30)
    b.box((-6.35, FLOOR_Y + 0.44, 1.35), (1.30, 0.88, 2.40), m["cedar_trim"], solid=True)
    b.box((-6.35, FLOOR_Y + 0.90, 1.35), (1.38, 0.05, 2.48), m["siding_cream"])
    # Life-vest & marine supply rack along east interior wall (-1.65)
    b.box((-1.72, FLOOR_Y + 0.92, 3.55), (0.44, 1.80, 1.90), m["cedar_trim"], solid=True)
    for vz in (2.95, 3.55, 4.15):
        b.box((-1.96, FLOOR_Y + 1.24, vz), (0.12, 0.46, 0.38), m["outboard_red"])

    # Roadside display flag post & pennant bunting line to roof corner
    fx_p, fz_p = 2.45, 6.95
    b.seen.disc(bl((fx_p, 2.35, fz_p)), 0.07, 4.70, m["steel"], axis="z", sides=8)
    b.beam((xs1 + 0.15, h_front + 0.25, zs1 + 1.25), (fx_p, 4.45, fz_p), 0.05, 0.05, m["steel_dark"])
    for k in range(7):
        t = (k + 0.5) / 7.0
        px = (xs1 + 0.15) * (1.0 - t) + fx_p * t
        py = (h_front + 0.25) * (1.0 - t) + 4.45 * t - 0.14
        pz = (zs1 + 1.25) * (1.0 - t) + fz_p * t
        b.box((px, py, pz), (0.18, 0.24, 0.05), m["bunting_gold"] if k % 2 == 0 else m["awning_stripe"])

    # --- 2. Boats on Trailers Displayed on the East Gravel Lot ---
    add_runabout_on_trailer(b, 5.45, 3.55, m)
    add_skiff_on_trailer(b, 5.75, -2.55, m)

    # --- 3. Two Lived-In Family Caravans Behind (-Z Courtyard) ---
    # Caravan 1 (west-rear, larger gold-striped caravan with patio awning facing shop back door)
    add_lived_in_caravan(b, -3.45, -6.55, 6.20, 2.36, m["caravan_gold"], -1, True, m)
    # Caravan 2 (east-rear, offset smaller mint-striped caravan)
    add_lived_in_caravan(b, 3.35, -7.25, 4.80, 2.24, m["caravan_mint"], 1, False, m)

    # Shared family picnic table between the two caravans & the shop back door
    tx, tz = 0.25, -4.35
    b.box((tx, 0.74, tz), (1.76, 0.08, 0.84), m["cedar_trim"], solid=True)
    for sz_b in (-0.64, 0.64):
        b.box((tx, 0.44, tz + sz_b), (1.76, 0.07, 0.30), m["cedar_trim"], solid=True)
    for lx_b in (-0.62, 0.62):
        b.box((tx + lx_b, 0.36, tz), (0.10, 0.72, 1.44), m["cedar_trim"], solid=True)

    notes = (
        "Oxgate highway boat and caravan sales lot (oxgate_boat_caravan_sales, asymmetrical 16.4 x 18.2 m "
        "compound, +Z highway front): cream-and-teal marine sales shop with forward-cantilevered shed roof, "
        "blank sign_panel, pennant bunting line, and lower open-front outboard rigging bay; two distinct "
        "boats on trailers on the east display gravel (fiberglass runabout and aluminum river skiff); and "
        "two lived-in family travel caravans behind on cinderblock jacks with propane tanks, patio awning, "
        "steps, warm windows, and picnic table. Step-free walkable office with open front and rear doors. "
        "Solid collider: solid-colonly."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
