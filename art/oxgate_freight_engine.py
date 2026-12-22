"""Oxgate's freight engine: the diesel that brings the freight train up from the south and stands with
its cars across Main. An original six-axle road engine, after no real make; nothing lettered.

Run with:  python3 art/build.py oxgate_freight_engine
Writes mods/base/models/oxgate_freight_engine.glb and its record to art/data/.

18.0 m over the couplers (the plan's engine length), 3.2 m wide, 4.7 m to the cab roof. A short
hood in front, the cab, a long hood behind with its radiators and fans at the far end, two
three-axle trucks and a fuel tank slung between them. Not alike end to end: the cab sits forward,
the stack, the brake blister and the fans along the long hood are each in one place, the bell is on
the short hood's left, the horn on the cab roof's right, and the cab has two back doors but only
one front door (on the left; the control stand fills the right-hand front corner).

Walk-on: a step well at each of the four corners (five treads of 0.26 m: the body steps up 0.5 m),
end platforms, walkways 0.8 m wide down both sides behind handrails, and three cab
doors 0.84 m wide (0.76 clear) and 2.05 m high. The cab has its floor, two seats and the control stand.

Axes like the metro car (art/metro_car.py): zero on the rail's top in the middle of the engine,
the front (the short hood) towards Blender -Y, which is the game's +Z.

Parts:
  body              frame, deck, hoods, cab, tank, rails, lamps.
  solid-colonly     what is stood on and bumped into (Godot makes it a static body); hangs from body.
  bogie_a, bogie_b  the trucks, origin at their pivot: bogie_a at the back (Blender +Y, the game's -z).
  axle_<a|b>_<1..3> each wheelset, origin on its axle, hanging from its truck; counted towards the front.
Markers: coupler_a / coupler_b (each coupler's face), seat (the engineer's seat point), bell.

Roles: "paint" (the body: the game may tint it), "stripe", "roof", "frame", "deck", "under", "metal",
"wheel", "rail" (handrails and step edges), "glass", "lamp" (head and ditch lamps), "tail",
"interior", "seat", "dark".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()
C = {
    "paint": "#2e4b3c", "stripe": "#d9c88e", "roof": "#2a302d", "frame": "#3a2c26", "deck": "#4a4743",
    "under": "#252423", "metal": "#5a5d5e", "wheel": "#3b3a38", "rail": "#e0b52c", "glass": "#22303a",
    "lamp": "#f3ecc8", "tail": "#7a1d18", "interior": "#8c9a8e", "seat": "#3b3d40", "dark": "#141516",
}
m = {r: oc.mat(r, c, rough=0.3 if r in ("glass", "lamp") else 0.75) for r, c in C.items()}

LEN = 18.0
END = 8.6                     # the frame's ends
DECK = 1.55                   # the walkway's top over the rail
HW = 0.8                      # the hoods' half width (walkways 0.8 wide either side)
DW = 1.6                      # the deck's half width
CAB0, CAB1 = -4.6, -1.8       # the cab, along y (front is -y)
SH0 = -6.9                    # the short hood's front
LH1 = 6.9                     # the long hood's back
WELL = 7.7                    # each corner's step well runs from here to the end
PIVOT = 4.6
AXLES = 1.75
WR = 0.52                     # wheel radius

body = oc.Part("body", (0, 0, 0))
solid = oc.Part("solid-colonly", (0, 0, 0), parent=body)


def box(c, s, mat, hit=False, faces=None):
    body.box(c, s, m[mat], faces=faces)
    if hit:
        solid.box(c, s, m["paint"])


def hit(c, s):
    solid.box(c, s, m["paint"])


# ---- frame and deck -------------------------------------------------------------------------
# the deck: whole down the middle, and down each side only between the step wells
box((0, 0, DECK - 0.03), (2 * HW, 2 * END, 0.06), "deck")
hit((0, 0, DECK - 0.15), (2 * HW, 2 * END - 0.01, 0.3))
for sx in (-1, 1):
    box((sx * (HW + DW) / 2, 0, DECK - 0.03), (DW - HW, 2 * WELL, 0.06), "deck")
    hit((sx * (HW + DW) / 2, 0, DECK - 0.15), (DW - HW, 2 * WELL, 0.3))
    box((sx * (DW - 0.01), 0, DECK - 0.2), (0.04, 2 * WELL, 0.28), "frame")  # the sill, the frame's side
box((0, 0, DECK - 0.2), (2 * HW, 2 * END, 0.28), "frame")
box((0, 0, DECK - 0.5), (2.2, 2 * END - 0.4, 0.34), "under")
for e in (-1, 1):                                                         # end beams, pilots, couplers
    y = e * END
    box((0, y - e * 0.08, DECK - 0.45), (2 * HW, 0.16, 0.9), "frame")
    body.prism((0, y - e * 0.25, 0.22, 1.3, 0.12), (0, y - e * 0.1, 1.0, 1.55, 0.2), m["under"])          # the plow
    for k in range(3):                                                    # diagonal safety stripes on the end beam
        x = -0.5 + k * 0.5
        body.beam((x - 0.15, y + e * 0.005, DECK - 0.8), (x + 0.15, y + e * 0.005, DECK - 0.1), 0.12, 0.02, m["rail"])
    box((0, y + e * 0.25, 0.95), (0.3, 0.5, 0.28), "metal")              # draft gear and knuckle
    box((0, y + e * 0.45, 0.95), (0.36, 0.12, 0.34), "metal")
    for sx in (-1, 1):                                                    # air hoses, ditch lamps
        body.beam((sx * 0.4, y + e * 0.1, 0.9), (sx * 0.45, y + e * 0.3, 0.55), 0.06, 0.06, m["dark"])
        box((sx * 0.62, y + e * 0.06, 0.75), (0.18, 0.06, 0.16), "lamp")
oc.marker("coupler_a", (0, END + 0.4, 0.95), body)
oc.marker("coupler_b", (0, -END - 0.4, 0.95), body)

# ---- the fuel tank and air reservoirs ----------------------------------------------------------
box((0, 0, 0.82), (2.6, 3.8, 0.76), "under")
box((0, 0, 0.42), (2.3, 3.6, 0.08), "under")
for e in (-1, 1):
    body.prism((0, e * 1.9, 0.46, 2.3, 0.2), (0, e * 2.0, 1.2, 2.6, 0.06), m["under"])
box((1.31, -0.8, 0.9), (0.02, 0.5, 0.2), "metal")                          # the filler and a gauge on one side only
box((1.31, -0.8, 0.62), (0.03, 0.1, 0.1), "dark")
for x, y0, y1 in ((-1.42, -1.7, 1.1), (1.42, -0.2, 1.8)):                 # air reservoirs under the sill, not opposite
    body.loft((y0, 0.95, 1.19, 0.13), (y1, 0.95, 1.19, 0.13), m["metal"], cx=x)

# ---- the trucks: three axles each ---------------------------------------------------------------
parts = [body, solid]
for tag, py in (("a", PIVOT), ("b", -PIVOT)):
    bg = oc.Part("bogie_" + tag, (0, py, 1.0), parent=body)
    for sx in (-1, 1):
        bg.box((sx * 1.05, py, 0.62), (0.16, 2 * AXLES + 1.3, 0.36), m["under"])           # side frame
        for dy in (-AXLES, 0.0, AXLES):
            bg.box((sx * 1.05, py + dy, WR), (0.22, 0.42, 0.3), m["metal"])                  # journal box
        for dy in (-AXLES / 2, AXLES / 2):
            bg.box((sx * 1.05, py + dy, 0.6), (0.22, 0.5, 0.34), m["dark"])                  # springs
    bg.box((0, py, 0.95), (2.1, 0.8, 0.22), m["under"])                                       # bolster
    for k, dy in enumerate((AXLES, 0.0, -AXLES)):
        ax = oc.Part("axle_%s_%d" % (tag, k + 1), (0, py + dy, WR), parent=bg)
        for sx in (-1, 1):
            ax.wheel((sx * 0.72, py + dy, WR), WR, 0.14, m["wheel"], m["metal"], sides=12, outer=sx)
        ax.box((0, py + dy, WR), (1.3, 0.14, 0.14), m["metal"])
        parts.append(ax)
    parts.append(bg)

# ---- the short hood ------------------------------------------------------------------------------
SHT = 3.35
box((0, (SH0 + CAB0) / 2, (DECK + SHT) / 2), (2 * HW, CAB0 - SH0, SHT - DECK), "paint", hit=True)
body.prism((0, (SH0 + CAB0) / 2, SHT, 2 * HW, CAB0 - SH0), (0, (SH0 + CAB0) / 2 + 0.05, SHT + 0.12, 2 * HW - 0.2, CAB0 - SH0 - 0.2), m["paint"])
box((0, SH0 - 0.005, SHT - 0.25), (0.95, 0.02, 0.3), "dark")                # number board (blank)
for sx in (-0.22, 0.22):
    box((sx, SH0 - 0.02, SHT - 0.62), (0.22, 0.05, 0.22), "lamp")
box((0, SH0 - 0.01, SHT - 0.62), (0.75, 0.02, 0.36), "dark")
box((0, SH0 - 0.006, DECK + 0.55), (2 * HW, 0.02, 0.22), "stripe")
for sx in (-1, 1):
    box((sx * (HW + 0.005), (SH0 + CAB0) / 2, DECK + 0.55), (0.02, CAB0 - SH0, 0.22), "stripe")
    for y in (-6.2, -5.4):
        box((sx * (HW + 0.006), y, (DECK + SHT) / 2 + 0.1), (0.01, 0.02, SHT - DECK - 0.5), "dark")   # door seams
body.lathe((0.42, -6.3), [(SHT + 0.1, 0.06), (SHT + 0.3, 0.06), (SHT + 0.32, 0.18), (SHT + 0.62, 0.13), (SHT + 0.64, 0.0)], 8, m["rail"])  # the bell
oc.marker("bell", (0.42, -6.3, SHT + 0.5), body)

# ---- the cab --------------------------------------------------------------------------------------
CT = 4.45
WT = 0.08
DH = DECK + 2.05
WS, WH = DECK + 1.45, DECK + 2.45


def wall_y(y, gaps, mat="paint"):
    """A cab wall across the engine at y, from x -DW to DW, with gaps (x middle, width, bottom, top)."""
    xs = sorted({-DW, DW} | {g[0] - g[1] / 2 for g in gaps} | {g[0] + g[1] / 2 for g in gaps})
    for x0, x1 in zip(xs, xs[1:]):
        cuts = sorted((g[2], g[3]) for g in gaps if g[0] - g[1] / 2 <= x0 + 1e-6 and g[0] + g[1] / 2 >= x1 - 1e-6)
        z = DECK
        for z0, z1 in cuts + [(CT, CT)]:
            if z0 > z + 1e-6:
                box(((x0 + x1) / 2, y, (z + z0) / 2), (x1 - x0, WT, z0 - z), mat, hit=True,
                    faces={"front" if y < 0 and y < (CAB0 + CAB1) / 2 else "back": m["paint"], "back" if y < (CAB0 + CAB1) / 2 else "front": m["interior"]})
            z = max(z, z1)


def wall_x(x, gaps):
    ys = sorted({CAB0, CAB1} | {g[0] - g[1] / 2 for g in gaps} | {g[0] + g[1] / 2 for g in gaps})
    for y0, y1 in zip(ys, ys[1:]):
        cuts = sorted((g[2], g[3]) for g in gaps if g[0] - g[1] / 2 <= y0 + 1e-6 and g[0] + g[1] / 2 >= y1 - 1e-6)
        z = DECK
        for z0, z1 in cuts + [(CT, CT)]:
            if z0 > z + 1e-6:
                box((x, (y0 + y1) / 2, (z + z0) / 2), (WT, y1 - y0, z0 - z), "paint", hit=True,
                    faces={"left" if x < 0 else "right": m["interior"]})
            z = max(z, z1)


DOOR_X, DOOR_W = 1.16, 0.84                    # 0.76 m clear inside the side wall's lining
front_gaps = [(DOOR_X, DOOR_W, DECK, DH), (-0.95, 0.9, WS + 0.2, WH), (0.2, 0.75, WS + 0.2, WH)]
back_gaps = [(DOOR_X, DOOR_W, DECK, DH), (-DOOR_X, DOOR_W, DECK, DH), (0.0, 0.8, WS + 0.1, WH)]
side_gaps = [(-3.75, 0.9, WS, WH), (-2.65, 0.9, WS, WH)]
wall_y(CAB0 + WT / 2, front_gaps)
wall_y(CAB1 - WT / 2, back_gaps)
wall_x(DW - WT / 2, side_gaps)
wall_x(-DW + WT / 2, side_gaps)
for x, w, z0, z1 in front_gaps[1:]:
    box((x, CAB0 + WT / 2, (z0 + z1) / 2), (w, 0.1, z1 - z0), "glass")
for x, w, z0, z1 in back_gaps[2:]:
    box((x, CAB1 - WT / 2, (z0 + z1) / 2), (w, 0.1, z1 - z0), "glass")
for sx in (-1, 1):
    for y, w, z0, z1 in side_gaps:
        box((sx * (DW - WT / 2), y, (z0 + z1) / 2), (0.1, w, z1 - z0), "glass")
        box((sx * (DW + 0.01), y + 0.02, (z0 + z1) / 2), (0.03, 0.05, z1 - z0), "metal")    # the sliding sash's edge
    box((sx * (DW + 0.005), (CAB0 + CAB1) / 2, DECK + 0.55), (0.02, CAB1 - CAB0, 0.22), "stripe")
    hit((sx * (DW - WT / 2), (CAB0 + CAB1) / 2, (WS + WH) / 2), (0.1, CAB1 - CAB0, WH - WS))
hit((-0.95, CAB0 + WT / 2, (WS + 0.2 + WH) / 2), (0.9, 0.1, WH - WS - 0.2))
hit((0.2, CAB0 + WT / 2, (WS + 0.2 + WH) / 2), (0.75, 0.1, WH - WS - 0.2))
hit((0.0, CAB1 - WT / 2, (WS + 0.1 + WH) / 2), (0.8, 0.1, WH - WS - 0.1))
# the doors: the front one has a window; all three stand open, folded back against the cab
box((DOOR_X, CAB0 + WT / 2 - 0.005, DH + 0.07), (DOOR_W + 0.12, 0.1, 0.14), "stripe")
box((DW - 0.04, CAB0 - 0.42, (DECK + DH) / 2), (0.05, 0.76, DH - DECK - 0.04), "paint")
box((DW - 0.07, CAB0 - 0.42, DH - 0.6), (0.02, 0.42, 0.5), "glass")
for sx in (-1, 1):
    box((sx * (DW - 0.04), CAB1 + 0.42, (DECK + DH) / 2), (0.05, 0.76, DH - DECK - 0.04), "paint")
# roof: a shallow crown over the walls, with the horn on the right and a lamp on the back
box((0, (CAB0 + CAB1) / 2, CT + 0.06), (2 * DW + 0.12, CAB1 - CAB0 + 0.12, 0.12), "roof", hit=True)
body.prism((0, (CAB0 + CAB1) / 2, CT + 0.12, 2 * DW + 0.12, CAB1 - CAB0 + 0.12), (0, (CAB0 + CAB1) / 2, CT + 0.27, 2 * DW - 0.7, CAB1 - CAB0 - 0.1), m["roof"])
box((-0.85, -2.9, CT + 0.36), (0.12, 0.5, 0.12), "metal")                    # the horn: three bells of three lengths
for dx, ln in ((-0.12, 0.35), (0.0, 0.45), (0.12, 0.3)):
    box((-0.85 + dx, -2.9 - ln / 2, CT + 0.48), (0.1, ln, 0.1), "metal")
box((0, CAB0 - 0.04, CT - 0.2), (0.24, 0.06, 0.18), "lamp")                  # a lamp over the front windows
box((0, CAB0 - 0.03, CT - 0.2), (0.4, 0.04, 0.3), "dark")
# inside: floor, the control stand on the right at the front, two seats
box((0, (CAB0 + CAB1) / 2, DECK + 0.01), (2 * DW - 0.2, CAB1 - CAB0 - 0.2, 0.02), "interior")
box((-1.27, -4.05, DECK + 0.55), (0.5, 0.8, 1.1), "dark", hit=True)
box((-1.2, -4.0, DECK + 1.12), (0.55, 0.85, 0.05), "metal")
for x, y, mat in ((-1.1, -3.05, "seat"), (0.95, -3.55, "seat")):
    body.lathe((x, y), [(DECK, 0.06), (DECK + 0.45, 0.04)], 6, m["metal"])
    box((x, y, DECK + 0.5), (0.5, 0.5, 0.1), mat)
    box((x, y + 0.24, DECK + 0.82), (0.48, 0.07, 0.55), mat)
oc.marker("seat", (-1.1, -3.05, DECK + 0.55), body)
box((0.0, CAB0 + 0.5, WS - 0.05), (1.3, 0.35, 0.06), "interior")                # the dash under the front windows

# ---- the long hood --------------------------------------------------------------------------------
LHT = 4.05
box((0, (CAB1 + LH1) / 2, (DECK + LHT) / 2), (2 * HW, LH1 - CAB1, LHT - DECK), "paint", hit=True)
body.prism((0, (CAB1 + LH1) / 2, LHT, 2 * HW, LH1 - CAB1), (0, (CAB1 + LH1) / 2, LHT + 0.1, 2 * HW - 0.22, LH1 - CAB1 - 0.1), m["paint"])
for sx in (-1, 1):
    box((sx * (HW + 0.005), (CAB1 + LH1) / 2, DECK + 0.55), (0.02, LH1 - CAB1, 0.22), "stripe")
    for k, y in enumerate((-0.8, 0.4, 1.6, 2.8, 4.0)):
        box((sx * (HW + 0.006), y, (DECK + LHT) / 2 + 0.15), (0.01, 0.02, LHT - DECK - 0.6), "dark")     # door seams
        if (k + (sx > 0)) % 3 == 0:
            box((sx * (HW + 0.012), y + 0.6, DECK + 1.5), (0.02, 0.06, 0.14), "metal")             # a latch here and there
    box((sx * (HW + 0.008), 5.6, 3.05), (0.02, 2.4, 1.3), "dark")                                  # radiator grilles at the back
    for k in range(7):
        box((sx * (HW + 0.014), 4.55 + k * 0.35, 3.05), (0.01, 0.04, 1.24), "metal")
    box((sx * (HW + 0.008), -1.1 if sx > 0 else 2.4, 3.4), (0.02, 0.9, 0.35), "dark")             # an intake louvre, not the same place each side
box((0, LH1 + 0.005, DECK + 0.55), (2 * HW, 0.02, 0.22), "stripe")
box((0, LH1 + 0.005, LHT - 0.3), (0.9, 0.02, 0.3), "dark")
box((0, LH1 + 0.02, LHT - 0.68), (0.22, 0.05, 0.22), "lamp")
for sx in (-0.5, 0.5):
    box((sx, LH1 + 0.02, LHT - 0.68), (0.14, 0.04, 0.14), "tail")
box((0, 1.6, LHT + 0.22), (1.3, 2.6, 0.3), "paint", hit=True)                # the brake blister, off the middle
box((0, 1.6, LHT + 0.38), (1.0, 2.2, 0.03), "dark")
for y, ring in ((4.85, False), (6.15, True)):                                  # two fans, unlike: one has a guard ring
    body.lathe((0, y), [(LHT + 0.08, 0.55), (LHT + 0.2, 0.55), (LHT + 0.21, 0.0)], 12, m["dark"])
    if ring:
        body.lathe((0, y), [(LHT + 0.21, 0.6), (LHT + 0.27, 0.6), (LHT + 0.28, 0.0)], 12, m["metal"])
body.lathe((0.15, -0.6), [(LHT + 0.05, 0.2), (LHT + 0.42, 0.17), (LHT + 0.44, 0.0)], 8, m["dark"])  # the stack, off-centre
box((0.15, -0.6, LHT + 0.1), (0.7, 0.5, 0.1), "metal")

# ---- the four corner step wells and the handrails -----------------------------------------------
# Each well: five treads falling 0.26 m each towards the end (the body steps up 0.5 m), boxed in like
# a pilot's step well, so the stairs are solid blocks; the walkway passes inside it to the end platform.
RISE = (DECK - 0.25) / 5
RUN = (END - WELL) / 5
for e in (-1, 1):
    for sx in (-1, 1):
        xc = sx * (HW + DW) / 2
        for k in range(5):
            top = DECK - RISE * (k + 1)
            y = e * (WELL + RUN * (k + 0.5))
            box((xc, y, (top + 0.05) / 2), (DW - HW - 0.04, RUN, top - 0.05), "deck", hit=True)
            box((xc, y + e * (RUN / 2 - 0.02), top + 0.01), (DW - HW - 0.04, 0.04, 0.03), "rail")
        box((sx * (DW + 0.01), e * (WELL + END) / 2, DECK - 0.45), (0.04, END - WELL, 0.9), "frame")
        body.beam((sx * (DW + 0.03), e * (WELL - 0.1), DECK + 1.0), (sx * (DW + 0.03), e * (END - 0.1), DECK - 0.6), 0.04, 0.04, m["rail"])
TOP = WELL
# handrails: along both sides from stair to stair, across each end platform
for sx in (-1, 1):
    x = sx * (DW - 0.04)
    for y0, y1 in ((-TOP, CAB0), (CAB1, TOP)):
        box((x, (y0 + y1) / 2, DECK + 1.0), (0.05, y1 - y0, 0.05), "rail", hit=True)
        box((x, (y0 + y1) / 2, DECK + 0.5), (0.04, y1 - y0, 0.04), "rail")
        n = max(1, int((y1 - y0) / 1.5))
        for k in range(n + 1):
            box((x, y0 + k * (y1 - y0) / n, DECK + 0.5), (0.05, 0.05, 1.0), "rail")
for e in (-1, 1):
    y = e * (END - 0.06)
    box((0, y, DECK + 1.0), (2 * HW + 0.1, 0.05, 0.05), "rail", hit=True)
    box((0, y, DECK + 0.5), (2 * HW + 0.1, 0.04, 0.04), "rail")
    for x in (-HW, 0.0, HW):
        box((x, y, DECK + 0.5), (0.05, 0.05, 1.0), "rail")

oc.export("oxgate_freight_engine", parts, notes=(
    "Oxgate freight engine: an original six-axle road diesel, 18.0 m over the couplers, 3.2 m wide, cab roof 4.7 m. "
    "Zero on the rail in the middle, front (short hood) to Blender -Y (the game's +Z). Corner stairs, 0.8 m walkways "
    "and three 0.84 x 2.05 m cab doors; its solid is 'solid-colonly', hanging from the body. Parts: body, "
    "solid-colonly, bogie_a/b (origin at the pivot), axle_<a|b>_<1..3> (origin on the axle). Markers: coupler_a/b, seat, bell."))
oc.preview("oxgate_freight_engine", (3.2, LEN, 4.7), shots=(("front", 32, 12), ("back", 212, 12)), middle=(0, 0, 2.2))
