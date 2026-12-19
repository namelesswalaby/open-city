"""Playtest Kit (6/6, <= 828 tris [civilian helicopter 528 + 300], 3 parts: `chassis`, `rotor`, `tail_rotor`):
Police helicopter (`police_helicopter`) for Windows 503 police air support.

Built on the exact airframe, dimensions, part hierarchy, and joint origins of `art/helicopter.py`
so it flies identically:
  - `chassis`    cabin, engine housing, boom, fin, skids, seats, under-nose searchlight pod,
                 and separate crisp 3D geometric `POLICE` lettering on both fuselage sides.
  - `rotor`      mast head and two blades; origin at (0, 0.10, 2.50) (spins about Blender Z).
  - `tail_rotor` two small blades; origin at (0.14, 6.25, 1.90) (spins about Blender X).

Livery: dark Open City Police navy blue (`#1f2a44`) and crisp police white (`#f0efe9`) roof,
side stripe, tail fin cap, and bold raised 3D `POLICE` lettering on both port (+X) and
starboard (-X) cabin flanks, reading left-to-right on each side.

Run with:  python3 art/build.py police_helicopter
Writes mods/base/models/police_helicopter.glb and art/data/police_helicopter.json.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
sys.dont_write_bytecode = True
import oc_build as oc

oc.reset()

# Police livery matching Open City Police (`police_car.json` #1f2a44 navy + crisp white).
paint = oc.mat("paint", "#1f2a44", rough=0.45)
stripe = oc.mat("stripe", "#f0efe9", rough=0.45)
glass = oc.mat("glass", "#8fb4c8", rough=0.1)
metal = oc.mat("metal", "#55595f", rough=0.5)
prop = oc.mat("prop", "#1c1d1f", rough=0.6)
inside = oc.mat("interior", "#2a2a2e")
seat = oc.mat("seat", "#4a4238")
dial = oc.mat("dial", "#cfc8ae", rough=0.5)
headlight = oc.mat("headlight", "#f5f0d8", rough=0.2)
taillight = oc.mat("taillight", "#8f1410", rough=0.3)

parts = []


_SHARED = {}


def _sv(part, xyz):
    """One vertex for each point of a part, shared by every face that meets there (2026-12-19:
    fresh vertices per quad let the builder's normal pass turn each quad its own way: model_holes
    found 78 flipped faces on the chassis)."""
    key = (id(part), round(xyz[0], 5), round(xyz[1], 5), round(xyz[2], 5))
    if key not in _SHARED:
        _SHARED[key] = part._v(*xyz)
    return _SHARED[key]


def part(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


def add_extruded_letter(p, side, y_left, z_bot, w, h, depth, front_quads, rim_edges, mat):
    """Build a solid 3D raised letter on cabin side `x = side * HALF` (no hidden back face).

    2D letter coords (u, v) in [0..1] x [0..1] map left-to-right when viewed from outside:
      - side = +1 (port / +X): left-to-right runs from nose (-Y) toward tail (+Y): y = y_left + u * w
      - side = -1 (starboard / -X): left-to-right runs from tail (+Y) toward nose (-Y): y = y_left - u * w
    """
    x_base = side * HALF
    x_out = side * (HALF + depth)
    slot = p._slot(mat)

    def pt(u, v, x):
        y = y_left + side * u * w
        z = z_bot + v * h
        return (x, y, z)

    # Front outward faces (strictly outward normal = (side, 0, 0)).
    for q in front_quads:
        # q = [(u0, v0), (u1, v1), (u2, v2), (u3, v3)] in CCW 2D (u right, v up).
        # On +X side, (u right = +Y, v up = +Z) -> (+Y) x (+Z) = +X (outward!).
        # On -X side, (u right = -Y, v up = +Z) -> (-Y) x (+Z) = -X (outward!).
        # So CCW in (u, v) is ALWAYS outward on BOTH sides!
        verts = [_sv(p, pt(u, v, x_out)) for (u, v) in q]
        f = p.bm.faces.new(verts)
        f.material_index = slot

    # Perimeter extruded side walls connecting x_out back to x_base.
    # For directed 2D edge (a -> b) with interior to the left (CCW outer boundary, CW hole boundary),
    # outward side quad is [a_base, b_base, b_out, a_out].
    for (u0, v0), (u1, v1) in rim_edges:
        verts = [
            _sv(p, pt(u0, v0, x_base)),
            _sv(p, pt(u1, v1, x_base)),
            _sv(p, pt(u1, v1, x_out)),
            _sv(p, pt(u0, v0, x_out)),
        ]
        f = p.bm.faces.new(verts)
        f.material_index = slot


def letter_spec(ch):
    """Return (front_quads, rim_edges) in [0..1]^2 for crisp, clean sans-serif P, O, L, I, C, E."""
    t = 0.24   # stroke thickness in normalized letter width
    th = 0.20  # horizontal stroke thickness in normalized height

    if ch == "I":
        x0, x1 = 0.34, 0.66
        fq = [[(x0, 0), (x1, 0), (x1, 1), (x0, 1)]]
        re = [((x0, 0), (x1, 0)), ((x1, 0), (x1, 1)), ((x1, 1), (x0, 1)), ((x0, 1), (x0, 0))]
        return fq, re

    if ch == "L":
        fq = [
            [(0, 0), (t, 0), (t, 1), (0, 1)],
            [(t, 0), (1, 0), (1, th), (t, th)],
        ]
        re = [
            ((0, 0), (1, 0)), ((1, 0), (1, th)), ((1, th), (t, th)),
            ((t, th), (t, 1)), ((t, 1), (0, 1)), ((0, 1), (0, 0)),
        ]
        return fq, re

    if ch == "C":
        fq = [
            [(0, 0), (t, 0), (t, 1), (0, 1)],
            [(t, 0), (1, 0), (1, th), (t, th)],
            [(t, 1 - th), (1, 1 - th), (1, 1), (t, 1)],
        ]
        re = [
            ((0, 0), (1, 0)), ((1, 0), (1, th)), ((1, th), (t, th)),
            ((t, th), (t, 1 - th)), ((t, 1 - th), (1, 1 - th)),
            ((1, 1 - th), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0)),
        ]
        return fq, re

    if ch == "E":
        m0, m1 = 0.5 - th * 0.45, 0.5 + th * 0.45
        mx = 0.84
        fq = [
            [(0, 0), (t, 0), (t, 1), (0, 1)],
            [(t, 0), (1, 0), (1, th), (t, th)],
            [(t, m0), (mx, m0), (mx, m1), (t, m1)],
            [(t, 1 - th), (1, 1 - th), (1, 1), (t, 1)],
        ]
        re = [
            ((0, 0), (1, 0)), ((1, 0), (1, th)), ((1, th), (t, th)),
            ((t, th), (t, m0)), ((t, m0), (mx, m0)), ((mx, m0), (mx, m1)),
            ((mx, m1), (t, m1)), ((t, m1), (t, 1 - th)), ((t, 1 - th), (1, 1 - th)),
            ((1, 1 - th), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0)),
        ]
        return fq, re

    if ch == "O":
        # 4 clean mitered quads + 4 outer CCW edges + 4 inner CW hole edges (24 tris total!).
        fq = [
            [(0, 0), (1, 0), (1 - t, th), (t, th)],
            [(1, 0), (1, 1), (1 - t, 1 - th), (1 - t, th)],
            [(1, 1), (0, 1), (t, 1 - th), (1 - t, 1 - th)],
            [(0, 1), (0, 0), (t, th), (t, 1 - th)],
        ]
        re = [
            ((0, 0), (1, 0)), ((1, 0), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0)),
            ((t, th), (t, 1 - th)), ((t, 1 - th), (1 - t, 1 - th)),
            ((1 - t, 1 - th), (1 - t, th)), ((1 - t, th), (t, th)),
        ]
        return fq, re

    if ch == "P":
        # Stem + upper bowl (5 front quads + 6 outer CCW edges + 4 inner CW hole edges = 30 tris!).
        by = 0.44
        fq = [
            [(0, 0), (t, 0), (t, 1), (0, 1)],
            [(t, by), (1, by), (1 - t, by + th), (t, by + th)],
            [(1, by), (1, 1), (1 - t, 1 - th), (1 - t, by + th)],
            [(1, 1), (t, 1), (t, 1 - th), (1 - t, 1 - th)],
        ]
        re = [
            ((0, 0), (t, 0)), ((t, 0), (t, by)), ((t, by), (1, by)),
            ((1, by), (1, 1)), ((1, 1), (0, 1)), ((0, 1), (0, 0)),
            ((t, by + th), (t, 1 - th)), ((t, 1 - th), (1 - t, 1 - th)),
            ((1 - t, 1 - th), (1 - t, by + th)), ((1 - t, by + th), (t, by + th)),
        ]
        return fq, re

    raise ValueError(ch)


# --- Exact Airframe Constants from `art/helicopter.py` ---
FLOOR, WAIST, ROOF, HALF = 0.50, 1.15, 2.05, 0.78      # the cabin
NOSE, FRONT, BACK = -2.90, -2.10, 0.50                 # the tip of the nose, where the cabin is full width, its back wall
MAST = (0, 0.10)                                       # where the rotor stands (x, y)
TOP = 2.50                                             # the height of the blades

chassis = part("chassis", (0, 0, 0))
chassis.loft((NOSE, 0.72, WAIST - 0.05, 0.40), (FRONT, FLOOR, WAIST, HALF), paint)          # navy nose, below glass
chassis.loft((NOSE + 0.04, WAIST - 0.05, 1.52, 0.38), (FRONT, WAIST, ROOF - 0.08, HALF - 0.02), glass)   # bubble canopy
chassis.loft((FRONT, FLOOR, WAIST, HALF), (BACK, FLOOR + 0.04, WAIST, HALF), paint)         # navy lower cabin
chassis.box((0, (FRONT + BACK) / 2, ROOF - 0.03), (HALF * 2, BACK - FRONT, 0.06), stripe)   # crisp police-white roof
chassis.box((0, BACK - 0.02, (WAIST + ROOF) / 2), (HALF * 2, 0.04, ROOF - WAIST), paint)    # navy back wall
chassis.box((0, (FRONT + BACK) / 2, FLOOR + 0.03), (HALF * 2 - 0.1, BACK - FRONT, 0.06), inside)   # floor
chassis.box((0, FRONT + 0.25, WAIST - 0.10), (HALF * 2 - 0.1, 0.36, 0.20), inside)          # dash
for side in (1, -1):
    chassis.box((side * (HALF - 0.01), (FRONT + BACK) / 2, (WAIST + ROOF) / 2 - 0.03), (0.02, BACK - FRONT, ROOF - WAIST - 0.06), glass)   # side windows
    chassis.box((side * (HALF - 0.005), -0.75, (WAIST + ROOF) / 2), (0.035, 0.07, ROOF - WAIST), paint)                                  # door post
    chassis.box((side * (HALF + 0.004), (FRONT + BACK) / 2, WAIST - 0.08), (0.012, BACK - FRONT, 0.10), stripe)                          # police white waist stripe
    # Skids and struts (identical to helicopter.py).
    chassis.beam((side * 1.00, -2.10, 0.06), (side * 1.00, 1.30, 0.06), 0.08, 0.08, metal)
    chassis.beam((side * 1.00, -2.10, 0.06), (side * 1.00, -2.45, 0.22), 0.08, 0.08, metal)         # turned-up toe
    for y in (-1.45, 0.25):
        chassis.beam((side * 0.55, y, FLOOR + 0.02), (side * 1.00, y, 0.08), 0.07, 0.06, metal)

# Under-nose gimballed searchlight pod (aligned with helicopter.json searchlight beam at y_bl ~ -2.25).
chassis.box((0, -2.25, 0.52), (0.14, 0.16, 0.16), metal)        # under-nose mounting yoke bracket
chassis.box((0, -2.30, 0.36), (0.28, 0.34, 0.24), prop)         # dark searchlight pod housing
chassis.box((0, -2.48, 0.36), (0.22, 0.06, 0.18), headlight)    # forward-facing searchlight lens

# Engine housing, mast, boom and tail fin (navy with white dorsal fairing & fin cap).
chassis.loft((BACK, 0.80, ROOF + 0.12, 0.55), (2.00, 1.20, ROOF - 0.05, 0.30), paint, faces={"back": metal})
chassis.box((0, 0.10, ROOF + 0.10), (0.70, 1.50, 0.20), stripe)                             # crisp white upper fairing
chassis.beam((MAST[0], MAST[1], ROOF + 0.15), (MAST[0], MAST[1], TOP - 0.04), 0.10, 0.10, metal)
chassis.loft((2.00, 1.42, 1.78, 0.20), (6.30, 1.62, 1.82, 0.07), paint)                     # navy tail boom
chassis.prism((0, 6.05, 1.10, 0.07, 0.70), (0, 6.40, 2.65, 0.05, 0.40), paint, faces={"top": stripe})      # tail fin
chassis.box((0, 5.60, 1.72), (1.50, 0.45, 0.05), paint)                                     # tailplane
chassis.box((0, 6.42, 2.67), (0.06, 0.08, 0.05), taillight)

SEAT = (0.36, -1.25, 1.17)
oc.front_seat(chassis, SEAT, seat, width=0.44)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat, width=0.44)
oc.binnacle(chassis, SEAT, WAIST, inside, dial)

# Crisp 3D geometric `POLICE` lettering on both left (+X) and right (-X) cabin flanks.
# Sits clearly on the flat navy panel below the white waist stripe (y_bl = -1.92 .. +0.34, z_bl = 0.58 .. 0.94).
WORD = "POLICE"
LETTER_W = 0.28
LETTER_H = 0.35
GAP = 0.10
TOTAL_W = len(WORD) * LETTER_W + (len(WORD) - 1) * GAP   # 2.18 m centered along y = -0.80
Y_CENTER = -0.80
Z_BOT = 0.59
DEPTH = 0.022

for side in (1, -1):
    # Port (+1): starts near nose (Y_CENTER - TOTAL_W/2) and runs toward tail (+Y).
    # Starboard (-1): starts near tail (Y_CENTER + TOTAL_W/2) and runs toward nose (-Y).
    y_cursor = Y_CENTER - side * (TOTAL_W * 0.5)
    for ch in WORD:
        fq, re = letter_spec(ch)
        add_extruded_letter(chassis, side, y_cursor, Z_BOT, LETTER_W, LETTER_H, DEPTH, fq, re, stripe)
        y_cursor += side * (LETTER_W + GAP)

# Identical rotor and tail_rotor parts & joint origins from `art/helicopter.py`.
rotor = part("rotor", (MAST[0], MAST[1], TOP), chassis)
rotor.box((MAST[0], MAST[1], TOP), (0.30, 0.30, 0.10), metal)
for side in (1, -1):
    rotor.beam((MAST[0] + side * 0.15, MAST[1], TOP), (MAST[0] + side * 4.50, MAST[1], TOP), 0.30, 0.05, prop, end_width=0.24, end_height=0.03)

tail_rotor = part("tail_rotor", (0.14, 6.25, 1.90), chassis)
tail_rotor.box((0.14, 6.25, 1.90), (0.08, 0.10, 0.10), metal)
for up in (1, -1):
    tail_rotor.beam((0.16, 6.25, 1.90 + up * 0.05), (0.16, 6.25, 1.90 + up * 0.62), 0.03, 0.14, prop)

notes = (
    "Playtest Kit (6/6): Police air-support helicopter (`police_helicopter`, 9.0 x 9.5 x 2.68 m, "
    "identical airframe and `chassis`/`rotor`/`tail_rotor` part hierarchy/origins to `helicopter.py`, "
    "<= 828 tris [civilian 528 + 300]). Dark police navy (#1f2a44) and crisp white livery, under-nose "
    "gimballed searchlight pod aligned with helicopter.json searchlight beam, and separate raised 3D "
    "geometric `POLICE` lettering reading left-to-right on both fuselage sides."
)
record = oc.export("police_helicopter", parts, notes=notes)
oc.preview("police_helicopter", record["size_m"],
           shots=(("front", 35, 16), ("back", 215, 16), ("side", 90, 6), ("top", 35, 70)))
