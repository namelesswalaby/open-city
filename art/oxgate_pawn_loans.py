"""Oxgate highway pawn and title loans shop (oxgate_pawn_loans).

Asymmetrical small-town American single-storey security masonry pawnshop (~13.4 x 16.4 m, +Z front):
  * Stepped mustard-buff split-face block west pawn storefront with tall royal-blue highway parapet,
    blank sign_panel, cantilevered wrought-iron three-gold-balls pawnbroker bracket on the front-west
    corner, and steel-barred display window showing pawned guitars and tools.
  * Setback lower charcoal-and-buff east loan wing with barred high teller glass and a rear-east
    windowless reinforced concrete vault room bump-out, plus a rooftop AC unit inside a welded steel
    anti-theft cage.
  * Exactly one exterior door and one camera: a single open 1.45 x 2.30 m steel-framed front doorway
    watched by one bracket-mounted white security camera with lens hood and red status light.
  * Step-free walkable interior with glass jewelry showcase, pegged guitar and tool racks, steel-grilled
    loan counter, clerk passway, and heavy rear vault safe.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "block_mustard": "#cbb682",
    "block_charcoal": "#45494f",
    "concrete_vault": "#8c8b84",
    "royal_blue": "#22467a",
    "gold_trim": "#d6a12c",
    "pawn_brass": "#e0ad32",
    "roof_tar": "#32363b",
    "concrete": "#98948b",
    "linoleum": "#b8b2a2",
    "plaster": "#e6e1d5",
    "steel": "#7b838b",
    "steel_dark": "#23272c",
    "camera_white": "#eaedf0",
    "led_red": "#df2929",
    "glass": "#263a47",
    "glass_case": "#587b8c",
    "wood_dark": "#573c26",
    "guitar_red": "#b82d28",
    "guitar_sun": "#d4882a",
    "tool_yellow": "#dfb028",
    "bulb_warm": "#fff0ba",
    "sign_panel": "#f2eee2",
}

FLOOR_Y = 0.04
T = 0.30


def add_pawn_balls(b, wx, wy, wz, m):
    """Classic cantilevered three-golden-balls pawnbroker bracket on stepped front corner."""
    b.box((wx, wy, wz + 0.06), (0.14, 0.74, 0.14), m["steel_dark"], solid=True)
    b.beam((wx, wy + 0.24, wz + 0.08), (wx + 0.34, wy + 0.24, wz + 0.78), 0.08, 0.08, m["steel_dark"])
    b.beam((wx, wy - 0.22, wz + 0.08), (wx + 0.26, wy + 0.22, wz + 0.62), 0.07, 0.07, m["steel_dark"])
    for ox, oy, oz in (
        (0.34, -0.02, 0.78),
        (0.14, -0.34, 0.64),
        (0.54, -0.34, 0.64),
    ):
        b.beam((wx + 0.33, wy + 0.24, wz + 0.76), (wx + ox, wy + oy + 0.16, wz + oz), 0.04, 0.04, m["steel_dark"])
        b.seen.lathe(
            (wx + ox, -(wz + oz)),
            [
                (wy + oy - 0.19, 0.05),
                (wy + oy - 0.12, 0.16),
                (wy + oy, 0.20),
                (wy + oy + 0.12, 0.16),
                (wy + oy + 0.19, 0.05),
            ],
            10,
            m["pawn_brass"],
        )


def build():
    oc.reset()
    shiny = ("glass", "glass_case", "pawn_brass", "gold_trim", "led_red", "bulb_warm")
    m = {k: oc.mat(k, v, rough=0.26 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_pawn_loans")
    b.first = m["block_mustard"]

    # Asymmetrical stepped shell:
    # West pawn hall: x = -6.10 .. +0.85, z = -7.60 .. +7.40 (parapet steps up to 5.40 m on +Z)
    # East setback loan wing: x = +0.85 .. +5.30, z = -2.40 .. +6.20 (wall height 4.15 m)
    # Rear-east windowless reinforced concrete vault bump-out: x = +0.85 .. +6.15, z = -7.60 .. -2.40 (height 3.70 m)
    xw, xm, xe, xv = -6.10, 0.85, 5.30, 6.15
    zn, zv, ze_front, zs = -7.60, -2.40, 6.20, 7.40
    h_main, h_east, h_vault = 4.25, 3.95, 3.65

    # --- 1. Tucked Ground Footing Skirt (y <= 0.00) & Step-Free Walkable Floor ---
    b.box((-2.62, -0.22, -0.10), (6.88, 0.44, 14.92), m["concrete"], solid=True)
    b.box((3.05, -0.22, 1.90), (4.38, 0.44, 8.52), m["concrete"], solid=True)
    b.box((3.48, -0.22, -5.00), (5.22, 0.44, 5.14), m["concrete"], solid=True)

    # Interior linoleum floor (y = 0.00 .. 0.04) + front entrance threshold slab
    b.box((-2.62, FLOOR_Y / 2.0, -0.10), (6.76, FLOOR_Y, 14.80), m["linoleum"], solid=True)
    b.box((3.02, FLOOR_Y / 2.0, 1.90), (4.30, FLOOR_Y, 8.40), m["linoleum"], solid=True)
    b.box((3.45, FLOOR_Y / 2.0, -5.00), (5.10, FLOOR_Y, 5.00), m["concrete"], solid=True)
    b.box((-0.20, 0.02, zs + 0.68), (2.50, 0.04, 1.30), m["concrete"], solid=True)

    # Interior ceilings
    b.box((-2.62, h_main - 0.12, -0.10), (6.50, 0.10, 14.40), m["plaster"], solid=True)
    b.box((3.02, h_east - 0.12, 1.90), (4.10, 0.10, 8.10), m["plaster"], solid=True)
    b.box((3.45, h_vault - 0.12, -5.00), (4.90, 0.10, 4.70), m["concrete_vault"], solid=True)

    # --- 2. Exterior Security Masonry Walls (ONE DOOR ONLY on the entire building!) ---
    # Dark charcoal wainscot band along front & sides
    b.box((-3.58, 0.40, zs + 0.03), (5.04, 0.80, 0.06), m["block_charcoal"])
    b.box((3.08, 0.40, ze_front + 0.03), (4.46, 0.80, 0.06), m["block_charcoal"])
    b.box((xw - 0.03, 0.40, -0.10), (0.06, 0.80, 15.02), m["block_charcoal"])

    # West-front (+Z at zs = +7.40) wall: barred pawn display window (-3.35) + THE ONE DOOR (-0.20, 1.45 x 2.30)
    b.wall("x", zs - T / 2.0, xw, xm, h_main, m["block_mustard"],
           gaps=[
               (-3.35, 3.50, 0.82, 2.48),
               (-0.20, 1.45, 0.00, 2.30),
           ],
           thick=T, bottom=0.0)

    # Barred pawn display window (-3.35): glass + exterior vertical security bars + gold trim sill
    b.box((-3.35, 1.65, zs - T / 2.0), (3.44, 1.62, 0.05), m["glass"], solid=True)
    b.box((-3.35, 0.78, zs + 0.05), (3.68, 0.09, 0.14), m["gold_trim"])
    b.box((-3.35, 2.52, zs + 0.04), (3.68, 0.09, 0.12), m["royal_blue"])
    for k in range(8):
        bx_bar = -4.89 + k * 0.44
        b.box((bx_bar, 1.65, zs + 0.02), (0.05, 1.62, 0.05), m["steel_dark"])
    b.box((-3.35, 1.65, zs + 0.02), (3.46, 0.05, 0.06), m["steel_dark"])

    # THE ONE DOOR (-0.20): heavy dark-steel security frame, steel security gate leaf swung open inside,
    # short steel rain awning, and THE ONE CAMERA watching the threshold!
    for jx in (-0.96, 0.56):
        b.box((jx, 1.16, zs + 0.04), (0.10, 2.32, 0.14), m["steel_dark"])
    b.box((-0.20, 2.37, zs + 0.04), (1.64, 0.12, 0.14), m["steel_dark"])
    b.beam((-0.20, 2.66, zs + 0.02), (-0.20, 2.48, zs + 0.96), 1.96, 0.10, m["royal_blue"])
    b.box((-0.20, 2.49, zs + 0.99), (2.02, 0.16, 0.07), m["gold_trim"])
    # Open heavy steel door leaf swung 90 deg inward against the east jamb (leaves 1.34 m clear width)
    b.box((0.46, 1.13, zs - T - 0.44), (0.07, 2.22, 0.84), m["steel_dark"], solid=True)

    # THE ONE CAMERA: prominent white boxed CCTV camera on angled arm at (x = +0.68, y = 2.96, z = zs + 0.34)
    cx_cam, cy_cam, cz_cam = 0.68, 2.98, zs + 0.32
    b.box((cx_cam, cy_cam + 0.06, zs + 0.04), (0.18, 0.22, 0.08), m["steel_dark"])
    b.beam((cx_cam, cy_cam + 0.06, zs + 0.06), (cx_cam - 0.08, cy_cam - 0.02, cz_cam), 0.07, 0.07, m["steel_dark"])
    b.beam((cx_cam - 0.04, cy_cam + 0.04, cz_cam - 0.10), (cx_cam - 0.24, cy_cam - 0.12, cz_cam + 0.26),
           0.22, 0.20, m["camera_white"])
    b.beam((cx_cam - 0.03, cy_cam + 0.14, cz_cam - 0.12), (cx_cam - 0.26, cy_cam - 0.03, cz_cam + 0.30),
           0.26, 0.05, m["steel"])
    b.box((cx_cam - 0.25, cy_cam - 0.13, cz_cam + 0.28), (0.14, 0.14, 0.05), m["steel_dark"])
    b.box((cx_cam - 0.19, cy_cam - 0.06, cz_cam + 0.29), (0.05, 0.05, 0.05), m["led_red"])

    # Step-back cheek wall connecting zs (+7.40) back to ze_front (+6.20) at x = xm (+0.85)
    b.wall("z", xm - T / 2.0, ze_front, zs, h_main, m["block_mustard"], thick=T, bottom=0.0)

    # Setback East Loan Wing front wall (+Z at ze_front = +6.20): high barred loan window
    b.wall("x", ze_front - T / 2.0, xm, xe, h_east, m["block_mustard"],
           gaps=[(3.08, 2.20, 1.04, 2.34)], thick=T, bottom=0.0)
    b.box((3.08, 1.69, ze_front - T / 2.0), (2.14, 1.26, 0.05), m["glass"], solid=True)
    b.box((3.08, 1.00, ze_front + 0.04), (2.36, 0.08, 0.12), m["gold_trim"])
    for k in range(6):
        b.box((2.18 + k * 0.36, 1.69, ze_front + 0.02), (0.05, 1.26, 0.05), m["steel_dark"])

    # East side walls: loan wing (x = xe = +5.30, z = -2.40..+6.20, blind except 1 high glass-block slit)
    # and projecting concrete vault bump-out (x = xv = +6.15, z = -7.60..-2.40, solid windowless fortress!)
    b.wall("z", xe - T / 2.0, zv, ze_front - T, h_east, m["block_mustard"],
           gaps=[(2.20, 1.40, 2.15, 2.75)], thick=T, bottom=0.0)
    b.box((xe - T / 2.0, 2.45, 2.20), (0.06, 0.56, 1.34), m["glass_case"], solid=True)
    for k in range(4):
        b.box((xe + 0.02, 2.45, 1.72 + k * 0.32), (0.05, 0.56, 0.05), m["steel_dark"])

    # Vault bump-out walls (windowless thick grey concrete, 3.65 m high, steel vent grille)
    b.wall("x", zv + T / 2.0, xe - T, xv, h_vault, m["concrete_vault"], thick=T, bottom=0.0)
    b.wall("z", xv - T / 2.0, zn + T, zv, h_vault, m["concrete_vault"], thick=T, bottom=0.0)
    b.wall("x", zn + T / 2.0, xm, xv, h_vault, m["concrete_vault"], thick=T, bottom=0.0)
    b.box((xv + 0.03, 2.85, -5.00), (0.06, 0.42, 0.90), m["steel_dark"])

    # Rear (-Z at zn = -7.60) & West (-X at xw = -6.10) blind security walls (NO rear door!)
    b.wall("x", zn + T / 2.0, xw, xm, h_main, m["block_mustard"], thick=T, bottom=0.0)
    b.wall("z", xw + T / 2.0, zn + T, zs - T, h_main, m["block_mustard"],
           gaps=[(1.60, 1.60, 2.25, 2.85)], thick=T, bottom=0.0)
    b.box((xw + T / 2.0, 2.55, 1.60), (0.06, 0.56, 1.54), m["glass_case"], solid=True)
    for k in range(5):
        b.box((xw - 0.02, 2.55, 1.00 + k * 0.30), (0.05, 0.56, 0.05), m["steel_dark"])

    # Step-up wall segments closing height steps between vault (3.65), east wing (3.95), and main hall (4.25)
    b.box((xm - 0.14, (h_east + h_main) / 2.0, 1.90), (0.28, h_main - h_east, 8.60), m["block_mustard"], solid=True)
    b.box((xm - 0.14, (h_vault + h_main) / 2.0, -5.00), (0.28, h_main - h_vault, 5.20), m["block_mustard"], solid=True)
    b.box((3.08, (h_vault + h_east) / 2.0, zv + 0.14), (4.46, h_east - h_vault, 0.28), m["block_mustard"], solid=True)

    # --- 3. Stepped Highway False-Front Parapet, Blank Sign Panels & Three Golden Pawn Balls ---
    # Tall royal-blue & gold stepped highway billboard parapet on west pawn wing (rises to 5.55 m!)
    b.box((-2.62, 4.90, zs - 0.16), (6.96, 1.30, 0.32), m["royal_blue"], solid=True)
    b.box((-2.62, 5.60, zs - 0.16), (7.12, 0.12, 0.42), m["gold_trim"], solid=True)
    b.box((-2.62, 4.92, zs + 0.04), (5.80, 0.96, 0.08), m["gold_trim"])
    b.box((-2.62, 4.92, zs + 0.10), (5.56, 0.78, 0.04), m["sign_panel"])

    # Lower fascia signboard on setback east loan wing
    b.box((3.08, 4.26, ze_front - 0.15), (4.46, 0.62, 0.30), m["block_charcoal"], solid=True)
    b.box((3.08, 4.60, ze_front - 0.15), (4.58, 0.10, 0.38), m["gold_trim"], solid=True)
    b.box((3.08, 4.26, ze_front + 0.04), (3.60, 0.46, 0.06), m["royal_blue"])
    b.box((3.08, 4.26, ze_front + 0.09), (3.40, 0.34, 0.04), m["sign_panel"])

    # Iconic three-golden-balls pawnbroker bracket on stepped central front corner
    add_pawn_balls(b, xm - 0.12, 3.88, zs, m)

    # Flat tar roofs, copings, caged rooftop AC unit, and rear electrical service mast
    b.box((-2.62, h_main + 0.06, -0.22), (6.92, 0.12, 14.72), m["roof_tar"], solid=True)
    b.box((3.08, h_east + 0.06, 1.82), (4.42, 0.12, 8.36), m["roof_tar"], solid=True)
    b.box((3.50, h_vault + 0.08, -5.00), (5.34, 0.16, 5.24), m["concrete_vault"], solid=True)
    for px_p, py_p, pz_p, sx_p, sz_p in (
        (xw + 0.14, h_main + 0.20, -0.22, 0.30, 14.76),
        (-2.62, h_main + 0.20, zn + 0.14, 6.96, 0.30),
        (xe - 0.14, h_east + 0.18, 1.82, 0.30, 8.36),
    ):
        b.box((px_p, py_p, pz_p), (sx_p, 0.18, sz_p), m["concrete"], solid=True)

    # Rooftop HVAC condenser inside anti-burglar steel bar cage (x = -2.80, z = -3.60)
    ac_x, ac_y, ac_z = -2.80, h_main + 0.12, -3.60
    b.box((ac_x, ac_y + 0.42, ac_z), (1.40, 0.84, 1.15), m["steel"], solid=True)
    for dx_c in (-0.90, -0.30, 0.30, 0.90):
        for sz_c in (-0.75, 0.75):
            b.box((ac_x + dx_c, ac_y + 0.56, ac_z + sz_c), (0.06, 1.12, 0.06), m["steel_dark"])
    b.box((ac_x, ac_y + 1.14, ac_z), (1.92, 0.06, 1.60), m["steel_dark"])

    # Rear-west electrical meter box, steel conduit mast & security wall pack lamp
    b.box((-3.80, 1.60, zn - 0.08), (0.52, 0.68, 0.16), m["steel"])
    b.box((-3.80, 3.15, zn - 0.05), (0.09, 2.50, 0.08), m["steel_dark"])
    b.box((-1.20, 3.45, zn - 0.10), (0.38, 0.26, 0.22), m["bulb_warm"])

    # --- 4. Walkable Pawnshop & Loan Interior ---
    # Window display riser (-3.35, z = +6.65) with hanging guitars & yellow power-tool case visible from front
    b.box((-3.35, FLOOR_Y + 0.36, zs - 0.68), (3.20, 0.72, 0.62), m["wood_dark"], solid=True)
    for gx, gmat in ((-4.35, m["guitar_red"]), (-3.45, m["guitar_sun"])):
        b.box((gx, FLOOR_Y + 1.18, zs - 0.66), (0.42, 0.54, 0.10), gmat)
        b.box((gx, FLOOR_Y + 1.68, zs - 0.66), (0.10, 0.56, 0.06), m["wood_dark"])
    b.box((-2.35, FLOOR_Y + 0.94, zs - 0.66), (0.62, 0.38, 0.32), m["tool_yellow"])

    # Glass jewelry & watch showcase along west side (x = -4.25, z = +2.20), leaving wide central floor
    b.box((-4.25, FLOOR_Y + 0.32, 2.20), (0.86, 0.64, 3.60), m["wood_dark"], solid=True)
    b.box((-4.25, FLOOR_Y + 0.84, 2.20), (0.84, 0.40, 3.56), m["glass_case"], solid=True)
    # West wall pegboard with pawned guitars & tool shelves
    b.box((xw + T + 0.04, FLOOR_Y + 1.65, 2.00), (0.06, 1.80, 5.20), m["plaster"])
    for gz, gmat in ((0.40, m["guitar_red"]), (2.00, m["guitar_sun"]), (3.60, m["tool_yellow"])):
        b.box((xw + T + 0.12, FLOOR_Y + 1.62, gz), (0.10, 0.54, 0.40), gmat)
        b.box((xw + T + 0.12, FLOOR_Y + 2.12, gz), (0.06, 0.52, 0.10), m["wood_dark"])

    # Armored Loans & Appraisal Teller Counter across z = -1.10 from x = -2.60 to +4.95
    # Leaves wide 1.65 m clerk walk-around passway on the west (x = -4.50 .. -2.75) into the back!
    b.box((1.18, FLOOR_Y + 0.52, -1.10), (7.56, 1.04, 0.76), m["wood_dark"], solid=True)
    b.box((1.18, FLOOR_Y + 1.07, -1.10), (7.68, 0.06, 0.86), m["gold_trim"])
    for k in range(11):
        b.box((-2.30 + k * 0.68, FLOOR_Y + 1.56, -1.10), (0.06, 0.92, 0.06), m["steel_dark"])
    b.box((1.18, FLOOR_Y + 2.04, -1.10), (7.56, 0.10, 0.12), m["royal_blue"])

    # Rear-east vault partition wall with open doorway (x = +1.90, 1.35 x 2.30) and massive steel safe inside
    b.wall("x", zv, xm, xe - T, h_vault - 0.12, m["concrete_vault"],
           gaps=[(1.95, 1.35, 0.00, 2.30)], thick=0.26, bottom=FLOOR_Y)
    b.box((4.45, FLOOR_Y + 1.08, -5.20), (1.70, 2.16, 1.55), m["block_charcoal"], solid=True)
    b.seen.disc(bl((3.58, FLOOR_Y + 1.18, -5.20)), 0.24, 0.08, m["pawn_brass"], axis="x", sides=10)
    b.box((3.56, FLOOR_Y + 1.18, -4.75), (0.08, 0.36, 0.08), m["steel"])

    # Warm ceiling light fixtures
    for lx, lz in ((-1.80, 3.60), (-1.80, -3.80), (2.90, 2.60)):
        b.box((lx, 3.72, lz), (2.10, 0.08, 0.24), m["bulb_warm"])

    notes = (
        "Oxgate highway pawn and title loans shop (oxgate_pawn_loans, asymmetrical 13.4 x 16.4 m "
        "footprint, +Z highway front): stepped mustard-buff security block west pawn storefront with "
        "royal-blue and gold parapet, blank sign_panel, cantilevered three-gold-balls pawnbroker "
        "bracket, and steel-barred display window, paired with a setback lower east loan wing, "
        "windowless rear-east concrete vault bump-out, and caged rooftop AC unit. Strictly one "
        "open 1.45 x 2.30 m front security door watched by one bracketed white CCTV camera with red "
        "LED. Step-free walkable floor with showcase, guitar racks, barred loan counter, clerk "
        "passway, and rear vault safe. Solid collider: solid-colonly."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
