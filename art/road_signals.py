"""The arterial road's things (item 282): signals on mast arms, wooden utility poles with their
wires, and a cobra-head street lamp on a steel pole.

Run with:  python art/build.py road_signals
Writes four models to mods/base/models/ and their records to art/data/:

  traffic_light_mast        a steel pole at the corner with an arm 9 m over the lanes, for a road
                            of four lanes: two heads over the through lanes, a head with a
                            left-turn arrow over the turn lane, a small LEFT ONLY sign, a green
                            street-name sign at the arm's end, a pedestrian signal on the pole,
                            a grey control cabinet on the verge behind it.
  traffic_light_mast_short  the same for a road of two lanes: an arm of 5 m, one head and the
                            arrow head.
  utility_pole              a tall wooden pole with a cross-arm, three wires on top and two
                            lower ones, each reaching 20 m both ways along the road with a sag
                            (poles stand 40 m apart, so the next pole's wires meet them), and a
                            cobra-head lamp on a curved steel arm reaching over the road.
  cobra_lamp                the cobra-head lamp alone on a steel pole, for the other side.

Like art/traffic_light.py, a signal's front (-Y here, +Z in the game) faces the traffic it is for
and zero is the foot of its pole; the lanes lie to its left as the driver sees it (-X here). The
signals' lenses carry the roles "lamp_red", "lamp_amber" and "lamp_green", which core/city.gd
lights one at a time, so every head on an arm shows what the plain post shows: the look changes,
not the rule traffic obeys. A pole or lamp stood along a way (mods/base/ways/ways_look.json,
"lamps") has its front to the road too, and runs along X.

Roles: "metal" (galvanised steel), "dark" (the backs of the heads), "housing" (the heads' yellow),
"lamp_*" (the lenses), "sign_green", "sign_white", "sign_black", "walk" (the pedestrian head's
hand), "cabinet", "wood", "wire", "lamp" (the cobra head's lens: the game makes it glow at night).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def start():
    oc.reset()
    return {
        "metal": oc.mat("metal", "#8e9396", rough=0.55),
        "dark": oc.mat("dark", "#191b1d"),
        "housing": oc.mat("housing", "#d9a91c", rough=0.6),
        "red": oc.mat("lamp_red", "#5a1712", rough=0.3),
        "amber": oc.mat("lamp_amber", "#5a4310", rough=0.3),
        "green": oc.mat("lamp_green", "#123f20", rough=0.3),
        "sign_green": oc.mat("sign_green", "#1d6b3a", rough=0.5),
        "sign_white": oc.mat("sign_white", "#ecebe6", rough=0.5),
        "sign_black": oc.mat("sign_black", "#151515", rough=0.6),
        "walk": oc.mat("walk", "#c4561c", rough=0.4),
        "cabinet": oc.mat("cabinet", "#9fa49f", rough=0.7),
        "wood": oc.mat("wood", "#5e4a36", rough=0.95),
        "wire": oc.mat("wire", "#1b1b1c", rough=0.8),
        "lamp": oc.mat("lamp", "#e6e0cc", rough=0.4),
    }


def done(name, parts, notes, shots=(("front", 25, 10), ("back", 205, 12))):
    record = oc.export(name, parts, notes=notes)
    oc.preview(name, record["size_m"], shots=shots)


ARM_Z = 6.4          # the arm's height at the pole; the heads hang under it, their bottoms over 4.7 m


def head(p, m, x, arrow=False):
    """A signal head hanging from the arm at x: a yellow housing of three lamps facing the front,
    red over amber over green, with hoods and a black back plate. arrow: the green lamp is a
    left-turn arrow (a lens with an arrow-shaped surround painted dark)."""
    top = ARM_Z - 0.18
    p.box((x, 0.0, top + 0.12), (0.06, 0.06, 0.24), m["metal"])                            # the hanger
    p.box((x, -0.06, top - 0.62), (0.42, 0.26, 1.24), m["housing"])                         # the housing
    p.box((x, 0.09, top - 0.62), (0.62, 0.03, 1.42), m["dark"])                             # its back plate
    for i, lamp in enumerate((m["red"], m["amber"], m["green"])):
        z = top - 0.22 - i * 0.40
        p.box((x, -0.195, z), (0.28, 0.03, 0.28), lamp)
        p.prism((x, -0.27, z + 0.15, 0.32, 0.15), (x, -0.23, z + 0.19, 0.32, 0.09), m["housing"])
        if arrow and i == 2:                                                                # the arrow: dark lens corners round a left-pointing shape
            p.box((x + 0.09, -0.212, z + 0.09), (0.10, 0.01, 0.10), m["dark"])
            p.box((x + 0.09, -0.212, z - 0.09), (0.10, 0.01, 0.10), m["dark"])
            p.box((x - 0.11, -0.212, z + 0.10), (0.06, 0.01, 0.08), m["dark"])
            p.box((x - 0.11, -0.212, z - 0.10), (0.06, 0.01, 0.08), m["dark"])


def mast(name, reach, through, turn_x, notes):
    """A mast-arm signal: the pole at zero, the arm out to -reach along X; heads over `through`
    (x of each), the arrow head at turn_x."""
    m = start()
    p = oc.Part(name)
    p.prism((0, 0, -0.3, 0.62, 0.62), (0, 0, 0.35, 0.56, 0.56), m["metal"])                # the base and its anchor plate
    p.lathe((0, 0), [(0.35, 0.17), (ARM_Z + 0.5, 0.12)], 8, m["metal"])                    # the pole, tapering
    p.lathe((0, 0), [(ARM_Z + 0.5, 0.12), (ARM_Z + 0.62, 0.0)], 8, m["metal"])             # its cap
    p.beam((0, 0, ARM_Z), (-reach, 0, ARM_Z + 0.28), 0.22, 0.22, m["metal"], end_width=0.11, end_height=0.11)   # the arm, rising a little as it tapers
    p.beam((0, 0, ARM_Z - 1.0), (-1.6, 0, ARM_Z - 0.02), 0.08, 0.08, m["metal"])           # a strut under it at the pole
    for x in through:
        head(p, m, x)
    head(p, m, turn_x, arrow=True)
    sx = turn_x + 1.05                                                                      # the LEFT ONLY sign, beside the arrow head
    p.box((sx, -0.02, ARM_Z - 0.62), (0.62, 0.03, 0.78), m["sign_white"])
    p.box((sx, -0.04, ARM_Z - 0.40), (0.42, 0.01, 0.07), m["sign_black"])                   # LEFT
    p.box((sx, -0.04, ARM_Z - 0.53), (0.42, 0.01, 0.07), m["sign_black"])                   # ONLY
    p.box((sx + 0.04, -0.04, ARM_Z - 0.78), (0.30, 0.01, 0.06), m["sign_black"])            # the arrow's shaft...
    p.prism((sx - 0.14, -0.04, ARM_Z - 0.86, 0.02, 0.01), (sx - 0.14, -0.04, ARM_Z - 0.70, 0.14, 0.01), m["sign_black"])  # ...and head
    nx = -reach + 0.95                                                                      # the street-name sign at the arm's end
    p.box((nx, -0.04, ARM_Z + 0.62), (1.9, 0.04, 0.46), m["sign_green"])
    p.box((nx, -0.065, ARM_Z + 0.62), (1.82, 0.01, 0.40), m["sign_white"])
    p.box((nx, -0.07, ARM_Z + 0.62), (1.74, 0.01, 0.34), m["sign_green"])                   # a white border, then the letters:
    for i in range(7):
        p.box((nx - 0.66 + i * 0.22, -0.08, ARM_Z + 0.62), (0.13, 0.01, 0.20), m["sign_white"])
    p.box((nx, 0.0, ARM_Z + 0.30), (0.05, 0.05, 0.30), m["metal"])                          # its bracket
    p.box((0.0, -0.22, 2.75), (0.38, 0.22, 0.42), m["dark"])                                # the pedestrian signal, facing the crossing
    p.box((0.0, -0.335, 2.75), (0.28, 0.01, 0.30), m["walk"])                               # its hand
    p.box((0.22, 0.0, 1.15), (0.14, 0.12, 0.18), m["sign_black"])                           # the push button
    p.box((1.15, 1.25, 0.75), (0.95, 0.55, 1.5), m["cabinet"])                              # the control cabinet on the verge behind
    p.box((1.15, 1.25, 1.53), (1.0, 0.6, 0.06), m["cabinet"])
    p.box((1.15, 1.25, 0.02), (1.1, 0.7, 0.1), m["metal"])                                  # its plinth
    done(name, [p], notes, shots=(("front", 20, 8), ("back", 200, 10)))


mast("traffic_light_mast", 9.0, (-2.75, -6.25), -8.1,
     "Signal on a mast arm, for four lanes: pole 7 m, arm 9 m to -X (the lanes, on the driver's left), heads over x -2.75 and -6.25, "
     "a left-turn arrow head at -8.1, LEFT ONLY sign, green street-name sign at the arm's end, pedestrian signal and a grey cabinet. "
     "Front -Y here (+Z in the game), at the traffic. Zero is the foot of the pole.")
mast("traffic_light_mast_short", 5.0, (-2.75,), -4.3,
     "Signal on a mast arm, for two lanes: as traffic_light_mast with an arm of 5 m, one head over x -2.75 and the arrow head at -4.3.")


# --- The wooden utility pole: wires along the road, a cobra-head lamp over it. ---
SPAN = 40.0          # poles stand this far apart (ways_look.json's "every"); each carries half a span both ways
m = start()
p = oc.Part("utility_pole")
TOP = 10.4
p.lathe((0, 0.3), [(-0.6, 0.17), (TOP, 0.12)], 7, m["wood"], turn=13)                  # the pole, set back from the lamp's arm
p.box((0, 0.3, TOP - 0.55), (0.12, 2.4, 0.12), m["wood"])                               # the cross-arm, across the road (Y)
p.beam((0, 0.3, TOP - 1.25), (0, -0.55, TOP - 0.58), 0.05, 0.05, m["metal"])           # its braces
p.beam((0, 0.3, TOP - 1.25), (0, 1.15, TOP - 0.58), 0.05, 0.05, m["metal"])
p.lathe((0.0, 0.62), [(TOP - 2.6, 0.26), (TOP - 1.6, 0.26), (TOP - 1.5, 0.0)], 7, m["cabinet"])   # a transformer can
wires = []           # (y across, z at the pole, sag)
for y in (-0.95, 0.3, 1.0):
    p.box((0, y, TOP - 0.42), (0.08, 0.08, 0.14), m["sign_white"])                      # an insulator
    wires.append((y, TOP - 0.36, 0.9))
wires += [(0.42, TOP - 3.2, 0.7), (0.42, TOP - 3.75, 0.8)]                              # the telephone and cable lines, lower
for y, z, sag in wires:
    pts = []
    for i in range(-4, 5):
        u = abs(i) / 4.0
        pts.append((i * SPAN / 8.0, y, z - sag * (1.0 - (1.0 - u) ** 2)))
    for a, b in zip(pts, pts[1:]):
        p.beam(a, b, 0.045, 0.045, m["wire"])
p.box((0, 0.3, TOP - 3.45), (0.1, 0.24, 0.6), m["wire"])                                # a cable box where they meet the pole
LAMP_Z = 8.3
p.beam((0, 0.18, LAMP_Z - 0.6), (0, -0.9, LAMP_Z + 0.1), 0.09, 0.09, m["metal"])       # the steel arm, curving up...
p.beam((0, -0.9, LAMP_Z + 0.1), (0, -2.1, LAMP_Z + 0.28), 0.08, 0.08, m["metal"])      # ...and out over the road
p.prism((0, -2.65, LAMP_Z + 0.06, 0.34, 0.9), (0, -2.6, LAMP_Z + 0.36, 0.26, 0.7), m["metal"])   # the cobra head
p.prism((0, -2.7, LAMP_Z - 0.04, 0.22, 0.62), (0, -2.7, LAMP_Z + 0.06, 0.32, 0.86), m["lamp"])    # its lens, under
done("utility_pole", [p], "Wooden utility pole, 10.4 m, cross-arm across the road, three wires on top and two lower, each 20 m both ways along X with a sag "
     "(poles 40 m apart meet), and a cobra-head lamp 2.7 m to the front (-Y here, +Z in the game) at 8.3 m: the game hangs its light just under the lens.",
     shots=(("front", 30, 8), ("side", 100, 6)))

m = start()
p = oc.Part("cobra_lamp")
p.prism((0, 0, -0.3, 0.4, 0.4), (0, 0, 0.5, 0.34, 0.34), m["metal"])
p.lathe((0, 0), [(0.5, 0.11), (8.0, 0.075)], 7, m["metal"])
p.beam((0, 0, 7.7), (0, -0.9, 8.35), 0.09, 0.09, m["metal"])
p.beam((0, -0.9, 8.35), (0, -2.1, 8.5), 0.08, 0.08, m["metal"])
p.prism((0, -2.65, 8.28, 0.34, 0.9), (0, -2.6, 8.58, 0.26, 0.7), m["metal"])
p.prism((0, -2.7, 8.18, 0.22, 0.62), (0, -2.7, 8.28, 0.32, 0.86), m["lamp"])
done("cobra_lamp", [p], "Cobra-head street lamp on a steel pole, 8.6 m, the head 2.7 m to the front (-Y here, +Z in the game). The game hangs its light just under the lens.")
