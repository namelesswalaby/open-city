"""A person, 1.75 m, built from separate parts so limbs can swing and come off, with a face
and a choice of hair.

Run with:  python art/build.py person
Writes mods/base/models/person.glb and art/data/person.json.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

skin = oc.mat("skin", "#d9a77f")
hair = oc.mat("hair", "#3a2a1e")
shirt = oc.mat("shirt", "#3b6ea5")
trousers = oc.mat("trousers", "#2f3440")
shoes = oc.mat("shoes", "#1c1c1f")
eyes = oc.mat("eyes", "#1b1512")
eye_white = oc.mat("eye_white", "#e6dfd2")
mouth = oc.mat("mouth", "#7a4038")
hat = oc.mat("hat", "#3d4a5c")
belt = oc.mat("belt", "#1f1a17")

parts = []


def part(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


# Heights of the joints, in metres from the ground.
ANKLE, KNEE, HIP, WAIST, SHOULDER, NECK, TOP = 0.08, 0.48, 0.90, 1.04, 1.44, 1.50, 1.75
ELBOW, WRIST, FINGERTIPS = 1.14, 0.87, 0.76

hips = part("hips", (0, 0, HIP + 0.07))
hips.prism((0, 0, HIP - 0.04, 0.33, 0.19), (0, 0, WAIST, 0.34, 0.20), trousers)
hips.box((0, 0, WAIST - 0.012), (0.35, 0.21, 0.035), belt)

torso = part("torso", (0, 0, WAIST), hips)
torso.prism((0, 0, WAIST, 0.34, 0.20), (0, 0.005, SHOULDER + 0.04, 0.42, 0.23), shirt)
torso.prism((0, 0, SHOULDER + 0.04, 0.12, 0.12), (0, 0, NECK + 0.02, 0.11, 0.11), skin)       # neck
torso.prism((0, 0.006, SHOULDER + 0.035, 0.16, 0.15), (0, 0.010, SHOULDER + 0.062, 0.135, 0.13), shirt)   # the collar, over the neck's seam

head = part("head", (0, 0, NECK), torso)
# The skull: slightly narrower at the jaw, with a bare scalp on top. Hair is separate (below).
head.prism((0, -0.005, NECK + 0.02, 0.17, 0.19), (0, 0, TOP - 0.07, 0.21, 0.23), skin)
head.prism((0, 0, TOP - 0.07, 0.21, 0.23), (0, 0.005, TOP - 0.012, 0.18, 0.20), skin)
# The face (front is -Y). Every feature is a small box standing a centimetre proud of the
# skin, in its own colour: no texture, and it survives the game's coarse picture close up.
# An eye is its white with a dark iris standing a few millimetres proud of it, not one black
# block: a block that size read as sunglasses at two metres (P90, Windows 157).
for x in (-0.047, 0.047):
    head.box((x, -0.110, 1.632), (0.036, 0.010, 0.017), eye_white)
    head.box((x, -0.114, 1.632), (0.015, 0.008, 0.016), eyes)                                  # the iris
    head.box((x, -0.114, 1.659), (0.050, 0.012, 0.009), hair)                                  # brows, in the hair's colour
    head.box((x * 2.25, 0.0, 1.612), (0.022, 0.045, 0.052), skin)                              # ears
head.prism((0, -0.112, 1.572, 0.036, 0.030), (0, -0.110, 1.632, 0.022, 0.012), skin)          # nose: a wedge, widest at the tip
head.box((0, -0.104, 1.546), (0.072, 0.012, 0.012), mouth)


def hair_part(name):
    """A style of hair (or a hat, or a beard): a part of its own hanging from the head.
    The figure file lists them under "variants"; the game keeps one of each group."""
    return part(name, (0, 0, NECK), head)


def cap(p, lift=0.0, material=None):
    """Hair over the top of the head and down the back of it."""
    p.prism((0, 0, TOP - 0.078, 0.224, 0.244), (0, 0.005, TOP + 0.004 + lift, 0.194, 0.214), material or hair)
    p.prism((0, 0.108, 1.555, 0.198, 0.022), (0, 0.114, TOP - 0.07, 0.224, 0.022), hair)       # the back of the head


cap(hair_part("hair_short"))

long_hair = hair_part("hair_long")
cap(long_hair)
long_hair.prism((0, 0.118, 1.40, 0.25, 0.05), (0, 0.118, 1.69, 0.232, 0.04), hair)             # a curtain down to the shoulders
for x in (-0.113, 0.113):
    long_hair.box((x, 0.035, 1.555), (0.024, 0.15, 0.25), hair)                                # and down past the ears

bun = hair_part("hair_bun")
cap(bun)
bun.box((0, 0.150, 1.685), (0.095, 0.085, 0.095), hair)

tall = hair_part("hair_top")
cap(tall, lift=0.05)
tall.prism((0, 0, TOP - 0.02, 0.236, 0.256), (0, 0.005, TOP + 0.06, 0.20, 0.22), hair)         # a big top

hat_part = hair_part("hat")
cap(hat_part, lift=0.03, material=hat)                                                         # the crown (hair still shows at the back)
hat_part.box((0, -0.175, TOP - 0.055), (0.19, 0.13, 0.016), hat)                               # the peak

beard = hair_part("beard")
beard.prism((0, -0.082, NECK + 0.012, 0.15, 0.05), (0, -0.096, 1.538, 0.185, 0.03), hair)      # over the chin and jaw
beard.box((0, -0.108, 1.562), (0.085, 0.012, 0.016), hair)                                     # moustache

for side, name in ((1, "l"), (-1, "r")):          # +X is the person's own left
    x = side * 0.265
    upper = part("upper_arm_" + name, (x, 0, SHOULDER), torso)
    upper.prism((x, 0, ELBOW, 0.09, 0.095), (x, 0, SHOULDER + 0.03, 0.11, 0.12), shirt)
    # The shoulder: a cap sloping in to the collar, so the arm does not sit beside the body
    # like a box stood next to it.
    upper.prism((x, 0, SHOULDER - 0.09, 0.118, 0.126), (x - side * 0.035, 0.002, SHOULDER + 0.05, 0.10, 0.13), shirt)
    upper.prism((x, 0, ELBOW + 0.015, 0.098, 0.103), (x, 0, ELBOW + 0.04, 0.098, 0.103), shirt)  # the sleeve's hem
    fore = part("forearm_" + name, (x, 0, ELBOW), upper)
    fore.prism((x, -0.005, WRIST, 0.066, 0.07), (x, 0, ELBOW, 0.088, 0.092), skin)
    # The hand: a flat palm, the fingers together and narrower, and a thumb in front, so it
    # reads as a hand and not as the arm going on (P90).
    fore.prism((x, -0.01, 0.80, 0.036, 0.088), (x, -0.006, WRIST, 0.048, 0.08), skin)          # palm
    fore.prism((x, -0.012, FINGERTIPS, 0.026, 0.07), (x, -0.012, 0.80, 0.034, 0.085), skin)      # fingers
    fore.prism((x - side * 0.012, -0.058, 0.805, 0.022, 0.022), (x - side * 0.008, -0.05, 0.852, 0.026, 0.026), skin)   # thumb

    x = side * 0.09
    thigh = part("thigh_" + name, (x, 0, HIP), hips)
    thigh.prism((x, 0, KNEE, 0.125, 0.135), (x, 0, HIP + 0.02, 0.16, 0.18), trousers)
    shin = part("shin_" + name, (x, 0, KNEE), thigh)
    shin.prism((x, 0.005, ANKLE, 0.095, 0.10), (x, 0, KNEE, 0.123, 0.132), trousers)
    shin.prism((x, -0.05, 0.0, 0.11, 0.26), (x, -0.04, ANKLE, 0.10, 0.22), shoes)            # foot, toes forward

record = oc.export("person", parts, notes="Eleven body parts with origins at the joints, plus six swappable pieces on the head (four hair styles, a hat, a beard). The face is small boxes: eyes (a white and an iris), brows, nose, mouth, ears. Hands have a palm, fingers and a thumb; a collar and shoulder caps cover the seams.")
oc.preview("person", record["size_m"])
