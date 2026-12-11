"""A 2030 Tier-7 Planetary Directorate autonomous/crewed containment VTOL aircraft:
an angular stealth-faceted fuselage (9.4 m long, 8.6 m across the twin armored wingtip nacelles,
2.85 m high), twin shrouded tilt-duct fans, forward electro-optical targeting chin turret, ventral
containment searchlight housing, twin canted V-tail fins, and heavy landing skids.

Run with: python art/build.py planetary_vtol
Writes mods/base/models/planetary_vtol.glb, art/data/planetary_vtol.json and previews.

Conventions match art/helicopter.py so core/vehicle.gd's rotor flight physics work out of the box:
- Front is Blender -Y (game +Z). +X is the aircraft's left.
- Parts:
    chassis      faceted stealth fuselage, armored cockpit canopy, wing pylons, twin fan shrouds,
                 V-tail fins, landing skids, chin sensor turret.
    rotor        central lift-fan / coax rotor hub (or linked fan blades; origin on upright axis).
    tail_rotor   aft vectored thruster vane / tail fan (origin on X axis).
    canopy       breakable tinted ballistic cockpit glass.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

paint = oc.mat("paint", "#dce2e8", rough=0.38)       # Planetary Directorate clinical white/ice grey (tinted by vehicle color)
dark = oc.mat("roof", "#181d24", rough=0.65)         # carbon composite belly, nacelles & leading edges
stripe = oc.mat("stripe", "#00b8d4", rough=0.30)     # cyan-amber Directorate identification chevron band
glass = oc.mat("glass", "#386880", rough=0.08)       # polarized armored canopy panes
metal = oc.mat("metal", "#6a727c", rough=0.35)       # landing skids, struts, gun/sensor barrels
prop = oc.mat("prop", "#141619", rough=0.55)         # ducted rotor blades
inside = oc.mat("interior", "#1c2026")
seat = oc.mat("seat", "#2c323b")
dial = oc.mat("dial", "#4ef2e0", rough=0.25)
headlight = oc.mat("headlight", "#e6f7ff", rough=0.20)
taillight = oc.mat("taillight", "#ff2820", rough=0.25)

parts = []


def part(name, origin, parent=None):
    p = oc.Part(name, origin, parent)
    parts.append(p)
    return p


FLOOR, WAIST, ROOF = 0.52, 1.18, 2.08
NOSE, FRONT, MID, BACK, TAIL = -3.30, -2.05, -0.35, 1.25, 5.80

chassis = part("chassis", (0, 0, 0))
# Chiseled stealth nose & chin sensor pod
chassis.loft((NOSE, 0.78, 1.12, 0.24), (FRONT, FLOOR, WAIST, 0.84), paint, faces={"bottom": dark})
chassis.box((0, NOSE + 0.42, 0.62), (0.34, 0.38, 0.26), dark)
chassis.box((0, NOSE + 0.21, 0.62), (0.20, 0.05, 0.14), headlight)  # searchlight / targeting array lens

# Armored forward fuselage & troop/drone bay
chassis.loft((FRONT, FLOOR, WAIST, 0.84), (MID, FLOOR - 0.04, ROOF, 1.02), paint, faces={"bottom": dark})
chassis.loft((MID, FLOOR - 0.04, ROOF + 0.12, 1.02), (BACK, FLOOR + 0.06, ROOF + 0.06, 0.88), paint, faces={"bottom": dark})
# Tapering faceted tailboom
chassis.loft((BACK, 1.12, ROOF - 0.06, 0.62), (TAIL, 1.54, 1.96, 0.14), paint, faces={"bottom": dark})

# Cockpit interior
chassis.box((0, (FRONT + MID) * 0.5, FLOOR + 0.04), (1.42, MID - FRONT, 0.06), inside)
SEAT = (0.38, -1.30, 1.16)
oc.front_seat(chassis, SEAT, seat, width=0.44)
oc.front_seat(chassis, (-SEAT[0], SEAT[1], SEAT[2]), seat, width=0.44)
oc.binnacle(chassis, SEAT, WAIST, inside, dial)

# Stub anhedral/dihedral shoulder wings out to twin armored ducted-fan nacelles + skids
DUCT_X, DUCT_Y, DUCT_Z, DUCT_R = 2.95, -0.15, 1.68, 1.22
for side in (1, -1):
    # Identification stripe along flank
    chassis.box((side * 0.98, (FRONT + BACK) * 0.5, 1.32), (0.03, 2.60, 0.14), stripe)
    # Heavy wing spar out to nacelle
    chassis.beam((side * 0.92, DUCT_Y, 1.76), (side * (DUCT_X - DUCT_R + 0.12), DUCT_Y, DUCT_Z + 0.08), 1.15, 0.22, paint)
    # Octagonal armored fan shroud ring (12 segments)
    cx = side * DUCT_X
    steps = 12
    for i in range(steps):
        a0 = 2.0 * math.pi * i / steps
        a1 = 2.0 * math.pi * (i + 1) / steps
        p0 = (cx + math.cos(a0) * DUCT_R, DUCT_Y + math.sin(a0) * DUCT_R, DUCT_Z)
        p1 = (cx + math.cos(a1) * DUCT_R, DUCT_Y + math.sin(a1) * DUCT_R, DUCT_Z)
        chassis.beam(p0, p1, 0.18, 0.52, dark)
    # Central stator hub + cross-struts inside each shroud + fixed fan disc detail
    chassis.disc((cx, DUCT_Y, DUCT_Z), 0.28, 0.44, metal, axis="z", sides=8)
    for ang in (0, 60, 120):
        rad = math.radians(ang)
        chassis.beam(
            (cx - math.cos(rad) * (DUCT_R - 0.08), DUCT_Y - math.sin(rad) * (DUCT_R - 0.08), DUCT_Z),
            (cx + math.cos(rad) * (DUCT_R - 0.08), DUCT_Y + math.sin(rad) * (DUCT_R - 0.08), DUCT_Z),
            0.12, 0.04, prop,
        )
    # Heavy tactical landing skids
    chassis.beam((side * 1.18, -2.25, 0.08), (side * 1.18, 1.55, 0.08), 0.10, 0.10, metal)
    chassis.beam((side * 1.18, -2.25, 0.08), (side * 1.18, -2.65, 0.26), 0.10, 0.10, metal)
    for sy in (-1.50, 0.45):
        chassis.beam((side * 0.72, sy, FLOOR + 0.04), (side * 1.18, sy, 0.10), 0.09, 0.08, metal)
    # Canted V-tail stabilizer fins
    chassis.beam((side * 0.12, TAIL - 0.55, 1.78), (side * 1.15, TAIL + 0.15, 2.78), 0.58, 0.07, paint)
    chassis.box((side * 1.16, TAIL + 0.18, 2.80), (0.08, 0.14, 0.08), taillight)

# Breakable faceted armored glass canopy
canopy = part("canopy", (0, FRONT, WAIST), chassis)
canopy.loft((FRONT + 0.04, WAIST - 0.02, 1.56, 0.76), (MID - 0.15, WAIST + 0.08, ROOF - 0.04, 0.86), glass)
canopy.beam((0, FRONT + 0.02, 1.52), (0, MID - 0.15, ROOF - 0.02), 0.07, 0.07, dark)

# Upper coaxial lift/radar rotor assembly (spins with core/vehicle.gd's helicopter rotor logic)
MAST_Y, TOP_Z = -0.15, 2.42
rotor = part("rotor", (0, MAST_Y, TOP_Z), chassis)
rotor.disc((0, MAST_Y, TOP_Z), 0.42, 0.12, dark, axis="z", sides=10)
for i in range(4):
    a = math.radians(45 + 90 * i)
    rotor.beam(
        (math.cos(a) * 0.35, MAST_Y + math.sin(a) * 0.35, TOP_Z),
        (math.cos(a) * 3.85, MAST_Y + math.sin(a) * 3.85, TOP_Z),
        0.24, 0.04, prop, end_width=0.16, end_height=0.025,
    )

tail_rotor = part("tail_rotor", (0.16, TAIL - 0.15, 1.76), chassis)
tail_rotor.disc((0.16, TAIL - 0.15, 1.76), 0.12, 0.10, metal, axis="x", sides=8)
for s in (1, -1):
    tail_rotor.beam((0.16, TAIL - 0.15, 1.76), (0.16, TAIL - 0.15 + s * 0.62, 1.76), 0.03, 0.12, prop)

record = oc.export("planetary_vtol", parts, notes=(
    "2030 Tier-7 Planetary Containment tilt-duct VTOL: 9.4 m long, 8.34 m span, 2.84 m high. "
    "Parts: chassis, canopy (breakable glass), rotor, tail_rotor."
))
oc.preview("planetary_vtol", record["size_m"], shots=(("front", 34, 18), ("back", 214, 18)))
