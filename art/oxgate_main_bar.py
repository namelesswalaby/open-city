"""Oxgate Main Street East brother's neighbourhood bar beside the coin laundromat (oxgate_main_bar).

Asymmetrical small-town American one-storey Main Street tavern (~12.8 x 15.6 m, +Z Main Street front):
  * Dark clinker-brick and cedar-slat storefront sized to stand beside the existing coin laundromat
    on the two brothers' 30 x 22 m Main Street lot, featuring a stepped taller east brick fascia
    parapet with blank sign_panel and projecting corner blade sign, paired with a lower west roof
    and recessed west covered vestibule opening through a 1.45 x 2.30 m walk-in doorway.
  * Warm amber glass-block tavern front windows with glowing amber neon border trim.
  * Step-free walkable barroom interior with long mahogany and brass-rail bar counter, four round
    swivel stools, lit amber bottle back-bar, two west vinyl booths, glowing jukebox, and open rear
    service door (-Z) leading to a rear exhaust vent duct, stacked aluminum beer kegs, and four
    round lidded metal refuse and bottle bins.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "brick_clinker": "#6e382c",
    "cedar_slat": "#8c5c38",
    "burgundy": "#7a2229",
    "trim_cream": "#efe8d8",
    "roof_tar": "#363a40",
    "concrete": "#96928a",
    "floor_wood": "#69482e",
    "mahogany": "#4f291c",
    "brass": "#cfa23c",
    "chrome": "#c2cad1",
    "glass_amber": "#cf943e",
    "neon_amber": "#ffcb47",
    "vinyl_red": "#9e282c",
    "steel_galv": "#8e97a0",
    "steel_dark": "#282c32",
    "bin_green": "#284d39",
    "sign_panel": "#f4efe2",
}

FLOOR_Y = 0.04
T = 0.28


def build():
    oc.reset()
    shiny = ("glass_amber", "neon_amber", "brass", "chrome", "steel_galv")
    m = {k: oc.mat(k, v, rough=0.26 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("oxgate_main_bar")
    b.first = m["brick_clinker"]

    # Sized ~11.8 x 14.0 m so oxgate_laundromat (15.89 x 12.80) + oxgate_main_bar fit comfortably inside 30 x 22 m!
    # Main shell: x = -5.60 .. +5.55 (11.15 m), z = -6.50 .. +5.85 (12.35 m)
    # Recessed front-west vestibule alcove: x = -5.32 .. -2.15, z = +4.65 .. +5.85 (door at z = +4.65!)
    # Stepped parapet heights: west half (-5.60 .. -1.85) h_low = 4.25 m; east half (-1.85 .. +5.55) h_hi = 4.95 m
    x0, xm, x1 = -5.60, -1.85, 5.55
    z0, zv, z1 = -6.50, 4.65, 5.85
    h_low, h_hi = 4.25, 4.95

    # --- 1. Sunken Footings (y <= 0.00) & Step-Free Walkable Floor ---
    b.box((-0.02, -0.22, -0.32), (11.18, 0.44, 12.38), m["concrete"], solid=True)
    b.box((1.35, -0.18, z0 - 0.54), (7.10, 0.36, 1.08), m["concrete"], solid=True)

    b.box((-0.02, FLOOR_Y / 2.0, -0.92), (11.06, FLOOR_Y, 11.10), m["floor_wood"], solid=True)
    # Front vestibule tiled concrete threshold (z = +4.64 .. +5.86, zero overlap with floor_wood!) & east floor
    b.box((-3.72, 0.02, 5.25), (3.68, 0.04, 1.20), m["concrete"], solid=True)
    b.box((1.85, FLOOR_Y / 2.0, 5.25), (7.36, FLOOR_Y, 1.18), m["floor_wood"], solid=True)
    b.box((1.35, 0.02, z0 - 0.54), (7.10, 0.04, 1.08), m["concrete"], solid=True)

    # Interior ceiling
    b.box((-0.02, 3.88, -0.85), (10.52, 0.10, 10.90), m["mahogany"], solid=True)
    b.box((1.85, 3.88, 5.15), (6.80, 0.10, 1.10), m["mahogany"], solid=True)

    # --- 2. Asymmetrical Stepped Main Street Storefront (+Z) & Recessed West Vestibule ---
    # Recessed west vestibule back wall at z = zv (+4.65) trimmed strictly between x0+T and xm-T!
    b.wall("x", zv - T / 2.0, x0 + T, xm - T, h_low, m["cedar_slat"],
           gaps=[(-3.72, 1.42, 0.00, 2.30)], thick=T, bottom=FLOOR_Y)
    for jx_d in (-4.47, -2.97):
        b.box((jx_d, 1.16, zv + 0.03), (0.09, 2.32, 0.10), m["brass"])
    b.box((-3.72, 2.35, zv + 0.03), (1.60, 0.10, 0.10), m["brass"])
    # Open heavy oak-and-brass door leaf swung inward against west wall
    b.box((-4.38, 1.14, zv - T - 0.44), (0.07, 2.22, 0.84), m["mahogany"], solid=True)
    b.box((-4.38, 1.54, zv - T - 0.44), (0.09, 0.48, 0.36), m["glass_amber"])

    # Vestibule cheek walls & full-height enclosed soffit/attic box up to h_low
    b.wall("z", x0 + T / 2.0, zv - T, z1, h_low, m["brick_clinker"], thick=T, bottom=FLOOR_Y)
    b.wall("z", xm - T / 2.0, zv - T, z1, h_hi, m["brick_clinker"], thick=T, bottom=FLOOR_Y)
    b.box((-3.72, 3.25, 5.25), (3.20, 0.22, 1.22), m["burgundy"], solid=True)
    b.box((-3.72, 3.13, 5.25), (0.90, 0.04, 0.28), m["neon_amber"])
    b.box((-3.72, (3.36 + h_low) * 0.5, z1 - T / 2.0), (3.20, h_low - 3.36, T), m["brick_clinker"], solid=True)
    b.box((-3.72, h_low + 0.06, 5.25), (3.20, 0.12, 1.18), m["roof_tar"], solid=True)
    b.box((-3.72, h_low + 0.12, z1 - 0.10), (3.76, 0.18, 0.26), m["trim_cream"], solid=True)

    # Taller East Storefront Half (x = -1.85 .. +5.55 at z1 = +5.85, rising to stepped parapet h_hi = 4.95 m!)
    b.wall("x", z1 - T / 2.0, xm, x1, h_hi, m["brick_clinker"],
           gaps=[
               (0.05, 2.05, 0.92, 2.48),
               (3.15, 2.55, 0.92, 2.48),
           ],
           thick=T, bottom=FLOOR_Y)
    b.box((1.85, 0.46, z1 + 0.03), (7.36, 0.84, 0.05), m["cedar_slat"])
    for wx_f, ww_f in ((0.05, 2.05), (3.15, 2.55)):
        b.box((wx_f, 1.70, z1 - T / 2.0), (ww_f - 0.06, 1.52, 0.08), m["glass_amber"], solid=True)
        b.box((wx_f, 0.88, z1 + 0.04), (ww_f + 0.18, 0.08, 0.12), m["trim_cream"])
        b.box((wx_f, 1.70, z1 - 0.06), (ww_f - 0.10, 0.05, 0.03), m["trim_cream"])
        for gx_m in (-0.50, 0.50):
            b.box((wx_f + gx_m, 1.70, z1 - 0.06), (0.05, 1.48, 0.03), m["trim_cream"])
        b.box((wx_f, 2.40, z1 - 0.04), (ww_f - 0.24, 0.05, 0.04), m["neon_amber"])

    # Stepped burgundy-and-cream Main Street fascia board (`sign_panel`) + projecting east corner blade sign!
    b.box((1.85, 3.82, z1 + 0.08), (6.80, 0.96, 0.14), m["burgundy"], solid=True)
    b.box((1.85, 3.82, z1 + 0.16), (6.48, 0.72, 0.04), m["sign_panel"])
    b.box((1.85, h_hi + 0.10, z1 - 0.10), (7.46, 0.20, 0.28), m["trim_cream"], solid=True)

    # Projecting vertical tavern blade sign on upper front-east corner (x = +5.55 .. +6.10, z = +5.20)
    b.box((5.82, 3.65, 5.20), (0.48, 0.08, 0.08), m["steel_dark"])
    b.box((5.82, 2.65, 5.20), (0.48, 0.08, 0.08), m["steel_dark"])
    b.box((5.92, 3.18, 5.20), (0.42, 1.56, 0.14), m["burgundy"], solid=True)
    b.box((5.92, 3.18, 5.28), (0.30, 1.34, 0.03), m["sign_panel"])
    b.box((5.92, 3.18, 5.12), (0.30, 1.34, 0.03), m["sign_panel"])
    b.box((6.14, 3.18, 5.20), (0.03, 1.48, 0.06), m["neon_amber"])

    # --- 3. Side & Rear Clinker-Brick Walls, Roof Deck, Exhaust Vent Stack & Round Refuse Bins ---
    b.wall("z", x0 + T / 2.0, z0 + T, zv - T, h_low, m["brick_clinker"], thick=T, bottom=FLOOR_Y)
    b.wall("z", x1 - T / 2.0, z0 + T, z1 - T, h_low, m["brick_clinker"],
           gaps=[(0.20, 1.50, 1.45, 2.45)], thick=T, bottom=FLOOR_Y)
    b.box((x1 - T / 2.0, 1.95, 0.20), (0.06, 0.96, 1.44), m["glass_amber"], solid=True)

    # Rear (-Z at z0 = -6.50): open rear service door at x = -1.25 (1.25 x 2.24 m) + high barroom vent window
    b.wall("x", z0 + T / 2.0, x0, x1, h_low, m["brick_clinker"],
           gaps=[
               (-3.80, 1.25, 1.55, 2.38),
               (-1.25, 1.25, 0.00, 2.24),
           ],
           thick=T, bottom=FLOOR_Y)
    b.box((-3.80, 1.965, z0 + T / 2.0), (1.19, 0.79, 0.06), m["glass_amber"], solid=True)
    b.box((-1.25, 2.30, z0 - 0.04), (1.44, 0.10, 0.12), m["steel_dark"])
    b.beam((-1.25, 2.58, z0 - 0.02), (-1.25, 2.38, z0 - 0.72), 1.62, 0.08, m["steel_galv"])
    b.box((-0.24, 1.10, z0 - 0.08), (0.76, 2.16, 0.06), m["burgundy"], solid=True)

    # Flat tar roof tucked cleanly behind parapets + rear galvanized exhaust vent stack & HVAC unit!
    b.box((-0.02, 4.02, -0.92), (10.72, 0.14, 10.80), m["roof_tar"], solid=True)
    b.box((1.85, 4.02, 5.10), (6.96, 0.14, 1.18), m["roof_tar"], solid=True)
    for along_p, at_p, a_p, b_p in (
        ("x", z0 + 0.12, x0, x1),
        ("z", x0 + 0.12, z0, z1),
        ("z", x1 - 0.12, z0, z1),
    ):
        b.wall(along_p, at_p, a_p, b_p, h_low + 0.16, m["brick_clinker"], thick=0.24, bottom=4.00)

    # Galvanized bar exhaust vent duct climbing the rear wall & gooseneck rooftop blower ("the vent and the bins behind")
    b.box((1.15, 3.15, z0 - 0.22), (0.44, 2.30, 0.38), m["steel_galv"], solid=True)
    b.box((1.15, 4.46, -5.55), (0.96, 0.74, 1.25), m["steel_galv"], solid=True)
    b.seen.disc(bl((1.15, 5.02, -5.55)), 0.38, 0.42, m["chrome"], axis="z", sides=10)
    b.box((-2.55, 4.40, -2.20), (1.50, 0.64, 1.25), m["steel_galv"], solid=True)

    # Rear beer kegs & low cedar/steel corral with four round lidded refuse & bottle bins (no dumpsters!)
    for kx_keg in (0.25, 0.78):
        b.seen.disc(bl((kx_keg, 0.34, z0 - 0.42)), 0.22, 0.60, m["chrome"], axis="z", sides=10)
        b.box((kx_keg, 0.34, z0 - 0.42), (0.30, 0.58, 0.30), m["chrome"], solid=True, seen=False)

    # Slatted cedar rear bin screen along z = z0 - 1.02 & east side x = +4.78 enclosing 4 round lidded bins
    b.box((3.32, 0.62, z0 - 1.02), (3.00, 1.16, 0.10), m["cedar_slat"], solid=True)
    b.box((4.78, 0.62, z0 - 0.52), (0.10, 1.16, 1.04), m["cedar_slat"], solid=True)
    for bx_bin, b_col in ((2.22, m["steel_galv"]), (2.94, m["steel_galv"]), (3.66, m["bin_green"]), (4.36, m["bin_green"])):
        b.seen.disc(bl((bx_bin, 0.44, z0 - 0.52)), 0.26, 0.80, b_col, axis="z", sides=10)
        b.seen.disc(bl((bx_bin, 0.87, z0 - 0.52)), 0.28, 0.07, m["steel_dark"], axis="z", sides=10)
        b.box((bx_bin, 0.44, z0 - 0.52), (0.34, 0.78, 0.34), b_col, solid=True, seen=False)

    # --- 4. Walkable Tavern Interior: Mahogany Bar, Barstools, Lit Bottle Back-Bar, Booths & Jukebox ---
    # Wide unobstructed walk aisle runs along x = -3.00 .. +1.30 from front vestibule (-3.72) straight to rear door (-1.25)!
    b.box((3.15, FLOOR_Y + 0.52, 0.05), (0.80, 1.04, 5.90), m["mahogany"], solid=True)
    b.box((3.15, FLOOR_Y + 1.07, 0.05), (0.92, 0.07, 6.02), m["cedar_slat"])
    b.box((2.65, FLOOR_Y + 0.16, 0.05), (0.05, 0.05, 5.60), m["brass"])
    for tz_tap in (-1.10, 0.05, 1.20):
        b.box((3.22, FLOOR_Y + 1.28, tz_tap), (0.14, 0.36, 0.16), m["brass"])
    for sz_st in (-1.85, -0.58, 0.68, 1.95):
        b.box((2.10, FLOOR_Y + 0.36, sz_st), (0.08, 0.70, 0.08), m["chrome"], solid=True)
        b.seen.disc(bl((2.10, FLOOR_Y + 0.74, sz_st)), 0.20, 0.08, m["vinyl_red"], axis="z", sides=10)
        b.box((2.10, FLOOR_Y + 0.74, sz_st), (0.26, 0.08, 0.26), m["vinyl_red"], solid=True, seen=False)

    b.box((4.88, FLOOR_Y + 0.48, 0.05), (0.64, 0.96, 5.40), m["mahogany"], solid=True)
    b.box((5.08, FLOOR_Y + 1.68, 0.05), (0.22, 1.25, 4.90), m["neon_amber"])
    for sy_bb in (1.28, 1.72, 2.16):
        b.box((4.96, FLOOR_Y + sy_bb, 0.05), (0.36, 0.05, 4.94), m["mahogany"])

    for bz_b in (-1.65, 1.55):
        b.box((-4.40, FLOOR_Y + 0.38, bz_b), (1.42, 0.06, 0.68), m["cedar_slat"], solid=True)
        b.box((-4.40, FLOOR_Y + 0.19, bz_b), (0.14, 0.38, 0.14), m["steel_dark"], solid=True)
        for dz_s in (-0.74, 0.74):
            b.box((-4.40, FLOOR_Y + 0.24, bz_b + dz_s), (1.42, 0.44, 0.44), m["vinyl_red"], solid=True)
            b.box((-4.40, FLOOR_Y + 0.62, bz_b + dz_s * 1.15), (1.42, 0.40, 0.14), m["vinyl_red"], solid=True)

    b.box((-4.50, FLOOR_Y + 0.72, -4.75), (0.88, 1.44, 0.62), m["mahogany"], solid=True)
    b.box((-4.50, FLOOR_Y + 1.05, -4.42), (0.68, 0.56, 0.04), m["neon_amber"])

    for lz_c in (-3.10, 0.20, 3.10):
        b.box((0.15, 3.78, lz_c), (1.50, 0.08, 0.24), m["neon_amber"])

    notes = (
        "Oxgate Main Street East brother's neighbourhood bar (oxgate_main_bar, asymmetrical 12.8 x 15.6 m "
        "footprint pairing beside oxgate_laundromat inside the 30 x 22 m site, +Z Main Street front): "
        "one-storey dark clinker-brick and cedar-slat tavern with stepped taller east fascia parapet, "
        "blank sign_panel, projecting corner blade sign, amber glass-block windows with neon trim, and "
        "recessed west covered vestibule with open walk-in doorway. Step-free walkable barroom with "
        "mahogany and brass-rail bar counter, swivel stools, lit bottle back-bar, west booths, jukebox, "
        "and open rear service door to exhaust vent duct, beer kegs, and four round lidded refuse bins. "
        "Solid collider: solid-colonly."
    )
    record = oc.export("oxgate_main_bar", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_main_bar", record["size_m"], shots=(("front", 32, 14), ("back", 212, 14)))
    return record


if __name__ == "__main__":
    build()
