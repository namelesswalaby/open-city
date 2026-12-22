"""Stainless-steel street hot dog pushcart with striped market umbrella.

Single-part small-town lunch pushcart facing -Y (+Z in game, customer side):
- Customer front (-Y) with painted body, menu sign_panel, fold-out wooden serving shelf, glass
  sneeze-guard showcase, and an off-centre condiment rack with mustard, ketchup, and relish jars.
- Vendor back (+Y) with three stainless steam-table pan wells (one lid propped ajar), cooler lid,
  cash box, and sliding lower cabinet doors.
- Asymmetric running gear: two large rubber-tyred main wheels towards the tongue (-X) end, two
  rubber-footed drop legs at the handle (+X) end, a strapped propane bottle on the -X hitch, a
  tubular push handle on +X, a short steamer vent pipe, and an off-centre tilted eight-gore
  striped umbrella rising to 2.34 m with 1.90 m rim clearance.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc


def build():
    oc.reset()
    m = {
        "paint": oc.mat("paint", "#b8332a", rough=0.55),
        "steel": oc.mat("steel", "#c4cbd0", rough=0.35),
        "metal": oc.mat("metal", "#464b50", rough=0.60),
        "trim": oc.mat("trim", "#e0a82e", rough=0.55),
        "sign_panel": oc.mat("sign_panel", "#f4eedc", rough=0.80),
        "glass": oc.mat("glass", "#8fb4c8", rough=0.22),
        "wood": oc.mat("wood", "#966c44", rough=0.82),
        "wheel": oc.mat("wheel", "#222427", rough=0.88),
        "propane": oc.mat("propane", "#e5e3dc", rough=0.55),
        "brass": oc.mat("brass", "#c79c3b", rough=0.40),
        "umbrella_a": oc.mat("umbrella_a", "#c43028", rough=0.78),
        "umbrella_b": oc.mat("umbrella_b", "#f2ead8", rough=0.78),
        "mustard": oc.mat("mustard", "#e0b422", rough=0.55),
        "ketchup": oc.mat("ketchup", "#b82922", rough=0.55),
        "relish": oc.mat("relish", "#4c7a38", rough=0.60),
        "dark": oc.mat("dark", "#1c1e21", rough=0.90),
    }

    p = oc.Part("hot_dog_cart")

    # --- 1. Running Gear Resting Strictly on Z = 0.00 ---
    # Two large main wheels at x = -0.32, y = +/-0.43 (radius 0.26 -> bottom at z = 0.00)
    WHEEL_R = 0.26
    for sgn in (-1, 1):
        wy = sgn * 0.43
        p.disc((-0.32, wy, WHEEL_R), WHEEL_R, 0.07, m["wheel"], axis="y", sides=12)
        p.disc((-0.32, wy + sgn * 0.028, WHEEL_R), 0.13, 0.03, m["steel"], axis="y", sides=10)
        # Mudguard fender over each wheel
        p.box((-0.32, wy, 0.54), (0.58, 0.10, 0.04), m["steel"])
    p.box((-0.32, 0.0, WHEEL_R), (0.06, 0.84, 0.06), m["metal"])

    # Two sturdy drop legs at +X end (x = +0.52, y = +/-0.31) with rubber feet at z = 0.00
    for wy in (-0.31, 0.31):
        p.box((0.52, wy, 0.02), (0.10, 0.10, 0.04), m["wheel"])
        p.box((0.52, wy, 0.19), (0.05, 0.05, 0.30), m["metal"])
    p.box((0.52, 0.0, 0.14), (0.04, 0.62, 0.04), m["metal"])

    # Hitch tongue & strapped propane bottle on -X end (x = -0.68 .. -0.98)
    p.box((-0.80, 0.0, 0.34), (0.32, 0.42, 0.05), m["metal"])
    p.beam((-0.96, 0.0, 0.34), (-1.12, 0.0, 0.30), 0.07, 0.05, m["metal"])
    # Off-centre propane tank at (-0.82, +0.06)
    p.lathe((-0.82, 0.06), [(0.36, 0.13), (0.38, 0.15), (0.74, 0.15), (0.81, 0.08), (0.83, 0.0)],
            10, m["propane"])
    p.lathe((-0.82, 0.06), [(0.81, 0.07), (0.89, 0.07), (0.89, 0.0)], 8, m["steel"])
    p.box((-0.82, 0.06, 0.85), (0.05, 0.05, 0.06), m["brass"])
    p.box((-0.82, 0.06, 0.56), (0.32, 0.32, 0.04), m["metal"])

    # --- 2. Main Cart Box & Stainless Steam Deck ---
    # Painted lower body (x = -0.66..+0.66, y = -0.38..+0.38, z = 0.34..0.88)
    p.box((0.0, 0.0, 0.61), (1.32, 0.76, 0.54), m["paint"])
    # Corner stainless angle trims & yellow accent bumper band
    p.box((0.0, 0.0, 0.36), (1.35, 0.79, 0.06), m["steel"])
    p.box((0.0, -0.385, 0.50), (1.28, 0.02, 0.07), m["trim"])
    for cx in (-0.65, 0.65):
        for cy in (-0.37, 0.37):
            p.box((cx, cy, 0.62), (0.05, 0.05, 0.54), m["steel"])

    # Stainless counter deck (z = 0.88..0.95)
    p.box((0.0, 0.0, 0.915), (1.38, 0.82, 0.07), m["steel"])

    # Push handle bar on +X end (x = +0.68 .. +0.88)
    for hy in (-0.30, 0.30):
        p.beam((0.68, hy, 0.89), (0.87, hy, 0.93), 0.04, 0.04, m["metal"])
    p.box((0.88, 0.0, 0.93), (0.05, 0.68, 0.05), m["wood"])

    # --- 3. Customer Front (-Y): Sign Board, Wood Serving Shelf, Sneeze Guard & Condiments ---
    p.box((-0.04, -0.39, 0.68), (1.06, 0.03, 0.28), m["trim"])
    p.box((-0.04, -0.402, 0.68), (1.00, 0.02, 0.22), m["sign_panel"])
    # Fold-out slatted wooden customer shelf along front (-Y = -0.39 .. -0.57)
    p.box((0.04, -0.48, 0.86), (1.18, 0.16, 0.035), m["wood"])
    for bx in (-0.42, 0.04, 0.50):
        p.beam((bx, -0.38, 0.75), (bx, -0.52, 0.85), 0.03, 0.03, m["metal"])

    # Glass sneeze-guard display box on front-left/centre (x = -0.54 .. +0.26, y = -0.36 .. -0.04)
    p.box((-0.14, -0.20, 0.96), (0.80, 0.30, 0.03), m["steel"])
    p.box((-0.14, -0.34, 1.11), (0.78, 0.03, 0.28), m["glass"])
    p.box((-0.14, -0.20, 1.26), (0.80, 0.32, 0.03), m["glass"])
    for sx in (-0.53, 0.25):
        p.box((sx, -0.20, 1.11), (0.03, 0.30, 0.28), m["glass"])
        p.box((sx, -0.34, 1.11), (0.04, 0.04, 0.30), m["steel"])
    # Bun box & raised front menu header strip atop sneeze guard
    p.box((-0.26, -0.18, 1.02), (0.34, 0.20, 0.10), m["wood"])
    p.box((-0.14, -0.34, 1.32), (0.80, 0.04, 0.11), m["paint"])
    p.box((-0.14, -0.362, 1.32), (0.72, 0.02, 0.07), m["sign_panel"])

    # Asymmetric condiment tray on front-right (+0.32 .. +0.62, y = -0.24)
    p.box((0.47, -0.24, 0.97), (0.28, 0.22, 0.05), m["steel"])
    p.lathe((0.39, -0.27), [(0.98, 0.034), (1.11, 0.034), (1.16, 0.01), (1.18, 0.0)], 7, m["mustard"])
    p.lathe((0.48, -0.26), [(0.98, 0.034), (1.11, 0.034), (1.16, 0.01), (1.18, 0.0)], 7, m["ketchup"])
    p.lathe((0.56, -0.25), [(0.98, 0.036), (1.07, 0.036), (1.08, 0.0)], 7, m["relish"])
    p.box((0.49, -0.16, 1.03), (0.12, 0.08, 0.11), m["steel"])

    # --- 4. Vendor Back (+Y): Steam Wells, Propped Lid, Cash Box, Vent Stack & Cabinet Doors ---
    # Two closed steam-well pans + one propped-ajar pan lid + drink cooler lid + dark cash box
    for wx in (-0.42, -0.12):
        p.box((wx, 0.14, 0.965), (0.24, 0.34, 0.03), m["steel"])
        p.box((wx, 0.14, 0.995), (0.05, 0.04, 0.03), m["dark"])
    # Open third steam well at x = +0.18 with tilted lid propped ajar
    p.box((0.18, 0.14, 0.955), (0.24, 0.34, 0.02), m["dark"])
    p.prism((0.18, 0.02, 0.96, 0.24, 0.10), (0.18, 0.26, 1.08, 0.24, 0.10), m["steel"])
    # Short stainless boiler chimney pipe on +X/+Y corner (x = +0.52, y = +0.22)
    p.lathe((0.52, 0.22), [(0.95, 0.045), (1.30, 0.042), (1.30, 0.0)], 8, m["steel"])
    p.lathe((0.52, 0.22), [(1.30, 0.02), (1.34, 0.08), (1.37, 0.0)], 8, m["metal"])
    # Small cash box at (+0.38, +0.22) & vendor sliding cabinet doors below
    p.box((0.38, 0.22, 0.985), (0.14, 0.16, 0.07), m["dark"])
    for dx, dy in ((-0.26, 0.385), (0.24, 0.392)):
        p.box((dx, dy, 0.60), (0.52, 0.02, 0.40), m["steel"])
        p.box((dx + 0.18, dy + 0.015, 0.60), (0.03, 0.02, 0.10), m["dark"])

    # --- 5. Off-Centre Tilted Striped Market Umbrella (x = -0.26, y = +0.08, top ~2.34 m) ---
    UX0, UY0 = -0.26, 0.08
    UX1, UY1 = -0.32, 0.03    # slight human lean forward & towards the tongue end!
    p.beam((UX0, UY0, 0.94), (UX1, UY1, 2.28), 0.045, 0.045, m["metal"])
    p.box((UX0, UY0, 0.98), (0.09, 0.09, 0.08), m["metal"])

    # Eight alternating red/cream triangular canopy gores + hanging valance flaps
    GORES = 8
    RIM_R = 1.04
    RIM_Z = 1.94
    PEAK_Z = 2.30
    peak_v = p._v(UX1, UY1, PEAK_Z)
    hub_v = p._v(UX1 - 0.01, UY1 + 0.01, RIM_Z - 0.06)
    rim_pts = []
    val_pts = []
    for i in range(GORES):
        ang = math.tau * i / GORES + 0.20
        rx = UX1 + math.cos(ang) * RIM_R
        ry = UY1 + math.sin(ang) * RIM_R
        rz = RIM_Z + 0.03 * math.cos(ang) - 0.02 * math.sin(ang)
        rim_pts.append((rx, ry, rz))
        val_pts.append((rx * 1.01 - UX1 * 0.01, ry * 1.01 - UY1 * 0.01, rz - 0.11))

    for i in range(GORES):
        j = (i + 1) % GORES
        gore_mat = m["umbrella_a"] if i % 2 == 0 else m["umbrella_b"]
        slot = p._slot(gore_mat)
        # Top face of canopy gore (outward normal +Z) and underside face (so visible from below!)
        v_a = p._v(*rim_pts[i])
        v_b = p._v(*rim_pts[j])
        f_top = p.bm.faces.new((v_a, v_b, peak_v))
        f_top.material_index = slot
        u_a = p._v(rim_pts[i][0], rim_pts[i][1], rim_pts[i][2] - 0.012)
        u_b = p._v(rim_pts[j][0], rim_pts[j][1], rim_pts[j][2] - 0.012)
        f_bot = p.bm.faces.new((u_b, u_a, hub_v))
        f_bot.material_index = slot
        # Hanging valance skirt panel around rim (closed double-sided thin flap)
        w_a = p._v(*val_pts[i])
        w_b = p._v(*val_pts[j])
        f_vo = p.bm.faces.new((w_a, w_b, v_b, v_a))
        f_vo.material_index = slot
        wi_a = p._v(val_pts[i][0] * 0.99 + UX1 * 0.01, val_pts[i][1] * 0.99 + UY1 * 0.01, val_pts[i][2])
        wi_b = p._v(val_pts[j][0] * 0.99 + UX1 * 0.01, val_pts[j][1] * 0.99 + UY1 * 0.01, val_pts[j][2])
        f_vi = p.bm.faces.new((u_a, u_b, wi_b, wi_a))
        f_vi.material_index = slot
        # Four umbrella stretcher ribs tucked cleanly under the canopy gores
        if i % 2 == 0:
            rx_in = UX1 + (rim_pts[i][0] - UX1) * 0.86
            ry_in = UY1 + (rim_pts[i][1] - UY1) * 0.86
            rz_in = RIM_Z + (PEAK_Z - RIM_Z) * 0.14 - 0.03
            p.beam((UX1, UY1, 1.72), (rx_in, ry_in, rz_in), 0.024, 0.024, m["metal"])

    p.lathe((UX1, UY1), [(2.28, 0.05), (2.35, 0.02), (2.37, 0.0)], 8, m["brass"])

    notes = (
        "Single-part stainless-steel street hot dog pushcart with off-centre tilted striped "
        "umbrella (2.00 x 1.05 x 2.37 m, customer front -Y / +Z in game). Painted lower cart "
        "body with menu sign_panel, fold-out wood customer shelf, glass sneeze guard, mustard "
        "and ketchup condiment rack, three vendor steam wells (one lid propped ajar), boiler "
        "chimney, strapped propane tank on hitch, wooden push bar, two rubber wheels and drop "
        "legs grounded at Z = 0."
    )
    record = oc.export("hot_dog_cart", [p], notes=notes)
    oc.preview("hot_dog_cart", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)))


if __name__ == "__main__":
    build()
