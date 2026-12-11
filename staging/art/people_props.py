"""Handheld items carried by people on the street (for core/npc.gd's errands, phones and rain):
a paper grocery sack with produce showing, a retail carrier bag with rope handles, a smartphone,
an open rain umbrella, and a hard-shell commuter briefcase.

Run with: python art/build.py people_props
Writes five ultra-light models (18 to 76 triangles each) to mods/base/models/ and art/data/:

  shopping_bag      a retail carrier bag (0.34 x 0.14 x 0.38 m) hanging from its looped handles
                    at zero (0, 0, 0), tinted via the "bag" role per shop brand.
  grocery_sack      a tall brown kraft-paper grocery sack (0.28 x 0.18 x 0.40 m), cradled from
                    its bottom/middle (zero at the carrier's forearm cradle), baguette & greens on top.
  hand_phone        a pocket smartphone (0.075 x 0.010 x 0.152 m) with a lit "screen" face and
                    rear camera lens, zero at the palm grip (for "phone" and "film" poses).
  umbrella_open     an open eight-rib rain umbrella (1.06 m across, 0.78 m shaft), zero at the
                    hand grip near the crooked handle; canopy tinted via the "canopy" role.
  briefcase         an office commuter's hard attaché case (0.44 x 0.11 x 0.32 m) with brass
                    latches, zero at the top handle grip.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def done(name, part, notes, shots=(("front", 35, 16), ("back", 215, 16)), middle=(0, 0, 0)):
    record = oc.export(name, [part], notes=notes)
    oc.preview(name, record["size_m"], shots=shots, middle=middle)


# --- 1. Retail carrier bag (shopping_bag): hangs below grip at (0, 0, 0) ---
oc.reset()
bag_mat = oc.mat("bag", "#d94f38", rough=0.75)       # tinted per shop (Mega Mart navy, Steve's cream/red, etc.)
band_mat = oc.mat("stripe", "#f2efe6", rough=0.75)
handle_mat = oc.mat("handle", "#2b2d30", rough=0.65)
tissue_mat = oc.mat("paper", "#f5f3ec", rough=0.85)

p = oc.Part("shopping_bag", (0, 0, 0))
# Looped handles meeting at zero
for sy in (-0.045, 0.045):
    p.beam((-0.075, sy, -0.09), (-0.04, sy * 0.5, 0.0), 0.014, 0.014, handle_mat)
    p.beam((0.075, sy, -0.09), (0.04, sy * 0.5, 0.0), 0.014, 0.014, handle_mat)
    p.beam((-0.04, sy * 0.5, 0.0), (0.04, sy * 0.5, 0.0), 0.014, 0.014, handle_mat)
# Tapered gusseted bag body below handles (z = -0.09 down to -0.45)
p.prism((0, 0, -0.45, 0.32, 0.15), (0, 0, -0.09, 0.35, 0.12), bag_mat)
p.box((0, 0, -0.24), (0.342, 0.138, 0.07), band_mat)
p.prism((0, 0, -0.10, 0.24, 0.07), (0, 0, -0.05, 0.28, 0.04), tissue_mat)
done("shopping_bag", p, "Retail shopping carrier bag: zero at top handle grip, hangs to -0.45 m. Role 'bag' tintable.", middle=(0, 0, -0.24))


# --- 2. Brown paper grocery sack (grocery_sack): cradled against chest/hip, zero at lower cradle ---
oc.reset()
kraft = oc.mat("kraft", "#a88354", rough=0.92)
bread = oc.mat("bread", "#d49b4b", rough=0.80)
greens = oc.mat("greens", "#3e7a38", rough=0.85)
box_top = oc.mat("goods", "#c8382c", rough=0.70)

p = oc.Part("grocery_sack", (0, 0, 0))
p.prism((0, 0, 0.0, 0.26, 0.17), (0, 0, 0.36, 0.28, 0.18), kraft)
# Baguette, leafy greens, and cereal box corner poking out the top
p.beam((-0.05, 0.01, 0.28), (-0.08, -0.02, 0.49), 0.065, 0.055, bread)
p.prism((0.06, 0.02, 0.34, 0.10, 0.09), (0.08, 0.03, 0.44, 0.14, 0.12), greens)
p.box((0.01, -0.03, 0.38), (0.11, 0.05, 0.09), box_top)
done("grocery_sack", p, "Kraft paper grocery sack with bread and greens: zero at bottom cradle, 0.49 m tall.", middle=(0, 0, 0.22))


# --- 3. Smartphone (hand_phone): zero at palm centre, screen faces +Y (towards holder) or -Y when filming ---
oc.reset()
case = oc.mat("case", "#1e2229", rough=0.45)
screen = oc.mat("screen", "#7fd4f5", rough=0.15)
lens = oc.mat("lens", "#0b0d10", rough=0.10)

p = oc.Part("hand_phone", (0, 0, 0))
p.box((0, 0, 0.01), (0.076, 0.011, 0.154), case)
p.box((0, 0.006, 0.01), (0.068, 0.002, 0.138), screen)    # lit display on +Y face
p.box((-0.020, -0.006, 0.058), (0.024, 0.003, 0.028), lens) # camera island on -Y face
done("hand_phone", p, "Handheld smartphone: 0.076 x 0.011 x 0.154 m, zero at palm grip, lit 'screen' role.", middle=(0, 0, 0.01))


# --- 4. Open rain umbrella (umbrella_open): zero at hand grip, canopy 0.62 m overhead ---
oc.reset()
canopy = oc.mat("canopy", "#233954", rough=0.65)     # tinted per walker (navy, burgundy, black, mustard, forest)
shaft = oc.mat("metal", "#8c939a", rough=0.35)
handle = oc.mat("handle", "#3b281a", rough=0.60)

p = oc.Part("umbrella_open", (0, 0, 0))
# Grip & J-hook handle below zero, steel shaft up to ferrule
p.box((0, 0, -0.03), (0.028, 0.028, 0.12), handle)
p.beam((0, 0, -0.09), (0, -0.045, -0.125), 0.024, 0.024, handle)
p.beam((0, -0.045, -0.125), (0, -0.075, -0.085), 0.024, 0.024, handle)
p.beam((0, 0, 0.03), (0, 0, 0.68), 0.016, 0.016, shaft)
# Eight-sided domed canopy (lathe from rim z = 0.50 up to crown z = 0.65 and ferrule z = 0.71)
p.lathe((0, 0), [(0.50, 0.54), (0.59, 0.40), (0.65, 0.12), (0.655, 0.0)], 8, canopy)
p.lathe((0, 0), [(0.65, 0.02), (0.71, 0.006)], 6, shaft)
done("umbrella_open", p, "Open 8-rib rain umbrella: 1.08 m across, zero at hand grip, 'canopy' role tintable.", middle=(0, 0, 0.32))


# --- 5. Commuter briefcase (briefcase): zero at top handle grip, hangs to -0.35 m ---
oc.reset()
leather = oc.mat("case", "#3a2a1e", rough=0.58)
brass = oc.mat("metal", "#bfa054", rough=0.30)

p = oc.Part("briefcase", (0, 0, 0))
p.beam((-0.065, 0, -0.04), (-0.05, 0, 0.0), 0.018, 0.018, leather)
p.beam((0.065, 0, -0.04), (0.05, 0, 0.0), 0.018, 0.018, leather)
p.beam((-0.05, 0, 0.0), (0.05, 0, 0.0), 0.020, 0.022, leather)
p.box((0, 0, -0.20), (0.44, 0.105, 0.31), leather)
for sx in (-0.13, 0.13):
    p.box((sx, -0.055, -0.07), (0.035, 0.012, 0.045), brass)
    p.box((sx, 0.055, -0.07), (0.035, 0.012, 0.045), brass)
done("briefcase", p, "Hard-shell commuter briefcase: 0.44 x 0.105 x 0.31 m, zero at top handle.", middle=(0, 0, -0.18))
