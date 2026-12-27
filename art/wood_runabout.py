"""A classic 1950s barrel-back mahogany inboard speedboat: 5.8 m long, 2.04 m across the beam,
varnished planked mahogany deck with pale seam strips, raked split V-windscreen in a chrome frame,
twin upholstered cockpits, chrome bow burgee staff and deck cleats, and twin transom exhaust ports.

Run with: python art/build.py wood_runabout
Writes mods/base/models/wood_runabout.glb, art/data/wood_runabout.json and front/back previews.

Conventions match art/motorboat.py:
- Model faces Blender -Y (arrives in game as +Z). +X is the boat's left.
- Zero is the middle of the hull bottom (z = 0).
- Parts:
    hull         deep-V forefoot fairing to planing stern, barrel-back tumblehome transom, twin cockpits,
                 mahogany foredeck & engine hatch, chrome hardware & submerged rudder/prop gear.
    windscreen   raked split glass screen ("glass" role) so a hard crash shatters it.
- Roles: "paint" (waterline/hull accent band, tintable per boat: antique cream, regatta teal, racing red,
  navy), "wood" (rich varnished mahogany topsides & planking), "deck" (blond holly/maple seam king-plank),
  "seat" (tuck-and-roll upholstery), "chrome" (cutwater, cleats, screen frame, exhausts), "engine", "glass".
"""
import os
import sys

sys.dont_write_bytecode = True

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

STERN = 2.90
BOW = -2.90
FLOOR = 0.34
SHEER = 0.94
SIDE = 0.07


def build():
    oc.reset()
    wood = oc.mat("wood", "#6e2c14", rough=0.26)     # gloss varnished mahogany
    paint = oc.mat("paint", "#efe8d5", rough=0.35)   # boot-top & hull cove accent (tinted by vehicle color)
    deck = oc.mat("deck", "#d8be92", rough=0.38)     # blond king-plank & seam accent
    seat = oc.mat("seat", "#1f5e5b", rough=0.62)     # deep regatta teal leather upholstery
    chrome = oc.mat("chrome", "#cfd5da", rough=0.18) # brightwork, cutwater, cleats, vents
    engine = oc.mat("engine", "#1c1e21", rough=0.45) # dash panel, underwater strut & shaft
    glass = oc.mat("glass", "#8fb4c8", rough=0.10)   # split V-windscreen panes

    hull = oc.Part("hull", (0, 0, 0))
    # Stations from barrel-back stern (+Y) to sharp flared bow (-Y): (y, bottom_z, half_width)
    stations = [
        (STERN,  0.06, 0.84),
        (1.80,   0.00, 0.98),
        (0.40,   0.00, 1.02),
        (-0.90,  0.04, 0.94),
        (-1.85,  0.14, 0.70),
        (-2.45,  0.28, 0.36),
        (BOW,    0.46, 0.05),
    ]
    for (ya, za, ha), (yb, zb, hb) in zip(stations, stations[1:]):
        # Lower hull chine painted in tintable accent role ("paint"), floor inside in blond decking
        hull.loft((ya, za, FLOOR + 0.08, ha), (yb, zb, FLOOR + 0.08, hb), paint, faces={"top": deck})
        # Mahogany topsides from waterline belt up to sheerline
        for s in (1, -1):
            hull.beam(
                (s * (ha - SIDE * 0.5), ya, (FLOOR + 0.08 + SHEER) * 0.5),
                (s * (hb - SIDE * 0.5), yb, (FLOOR + 0.08 + SHEER) * 0.5),
                SIDE, SHEER - (FLOOR + 0.08), wood,
            )
            # Chrome sheer rub-strake
            hull.beam((s * ha, ya, SHEER - 0.025), (s * hb, yb, SHEER - 0.025), 0.045, 0.045, chrome)

    # Long mahogany foredeck (from bow back to y = -0.85) with blond king-plank strip
    fore = [
        (-0.85, 0.94),
        (-1.85, 0.70),
        (-2.45, 0.36),
        (BOW,   0.05),
    ]
    for (ya, ha), (yb, hb) in zip(fore, fore[1:]):
        hull.loft((ya, SHEER - 0.07, SHEER + 0.02, ha), (yb, SHEER - 0.07, SHEER + 0.02, hb), wood)
        hull.loft((ya, SHEER + 0.021, SHEER + 0.028, min(0.08, ha * 0.6)), (yb, SHEER + 0.021, SHEER + 0.028, min(0.08, hb * 0.6)), deck)

    # Chrome stem cutwater, bow navigation lamp & pennant staff
    hull.beam((0, BOW - 0.03, 0.44), (0, BOW - 0.01, SHEER + 0.04), 0.05, 0.05, chrome)
    hull.box((0, -2.52, SHEER + 0.06), (0.10, 0.14, 0.07), chrome)
    hull.beam((0, -2.55, SHEER + 0.08), (0, -2.50, SHEER + 0.36), 0.02, 0.02, chrome)
    hull.prism((0, -2.44, SHEER + 0.28, 0.015, 0.14), (0, -2.38, SHEER + 0.34, 0.015, 0.04), paint)

    # Amidships bridge deck + V8 twin gullwing engine hatch (y = 0.35 to 1.45) + aft barrel-back deck
    hull.loft((0.32, SHEER - 0.08, SHEER + 0.02, 1.00), (1.48, SHEER - 0.08, SHEER + 0.02, 0.99), wood)
    for s in (1, -1):
        hull.box((s * 0.36, 0.90, SHEER + 0.045), (0.64, 0.96, 0.05), wood)
        hull.box((s * 0.68, 0.90, SHEER + 0.065), (0.04, 0.80, 0.025), chrome)
    hull.box((0, 0.90, SHEER + 0.05), (0.07, 0.98, 0.055), deck)
    hull.box((0, 0.90, SHEER + 0.09), (0.24, 0.32, 0.06), chrome)  # chrome cowl scoop

    # Barrel-back rounded stern deck & curved transom + twin wet-exhaust ports
    hull.loft((2.28, SHEER - 0.08, SHEER + 0.01, 0.92), (STERN, SHEER - 0.22, SHEER - 0.08, 0.84), wood)
    hull.box((0, STERN - 0.04, (FLOOR + SHEER - 0.08) * 0.5), (1.68, 0.08, SHEER - FLOOR - 0.06), wood)
    for s in (1, -1):
        hull.disc((s * 0.46, STERN + 0.01, 0.24), 0.065, 0.06, chrome, axis="y", sides=10, cap=engine)
        hull.box((s * 0.72, 2.55, SHEER + 0.03), (0.05, 0.16, 0.04), chrome)  # stern mooring cleats
        hull.box((s * 0.64, -1.75, SHEER + 0.05), (0.05, 0.16, 0.04), chrome) # bow cleats

    # Forward cockpit (y = -0.85 to 0.32): mahogany dash, chrome gauge fascia, wheel, bench seat
    hull.box((0, -0.82, (FLOOR + SHEER) * 0.5), (1.80, 0.08, SHEER - FLOOR), wood)
    hull.box((0, -0.76, SHEER - 0.16), (1.56, 0.04, 0.18), chrome)
    hull.disc((-0.40, -0.66, SHEER - 0.14), 0.19, 0.03, chrome, axis="y", sides=12)
    hull.beam((-0.40, -0.78, SHEER - 0.18), (-0.40, -0.66, SHEER - 0.14), 0.05, 0.05, chrome)
    # Forward bench (driver at x=-0.40, front passenger at x=+0.40)
    hull.box((0, -0.10, FLOOR + 0.20), (1.76, 0.48, 0.28), seat)
    hull.box((0, 0.20, FLOOR + 0.46), (1.76, 0.14, 0.38), seat)

    # Aft passenger cockpit (y = 1.48 to 2.28)
    hull.box((0, 1.50, (FLOOR + SHEER) * 0.5), (1.80, 0.06, SHEER - FLOOR), wood)
    hull.box((0, 1.94, FLOOR + 0.20), (1.68, 0.46, 0.28), seat)
    hull.box((0, 2.20, FLOOR + 0.44), (1.68, 0.14, 0.36), seat)

    # Underwater inboard shaft, strut, bronze/metal propeller & rudder
    hull.beam((0, 1.10, 0.02), (0, 2.35, -0.18), 0.04, 0.04, engine)
    hull.beam((0, 2.25, 0.02), (0, 2.25, -0.18), 0.04, 0.08, engine)
    hull.box((0, 2.38, -0.18), (0.34, 0.03, 0.34), chrome)
    hull.box((0, 2.66, -0.14), (0.03, 0.22, 0.28), engine)

    # Split raked V-windscreen (breakable glass part)
    screen = oc.Part("windscreen", (0, -0.82, SHEER + 0.02))
    for s in (1, -1):
        screen.beam((0, -0.94, SHEER + 0.16), (s * 0.84, -0.68, SHEER + 0.14), 0.03, 0.26, glass)
        screen.beam((0, -0.95, SHEER + 0.29), (s * 0.85, -0.68, SHEER + 0.27), 0.035, 0.035, chrome)
    screen.beam((0, -0.96, SHEER + 0.02), (0, -0.94, SHEER + 0.30), 0.04, 0.04, chrome)

    parts = [hull, screen]
    record = oc.export("wood_runabout", parts, notes=(
        "1950s barrel-back mahogany inboard speedboat: 5.8 x 2.04 m, sheer 0.94 m, floor 0.34 m. "
        "Parts: hull (paint cove/boot-top tinted per boat), windscreen (breakable glass)."
    ))
    oc.preview("wood_runabout", record["size_m"], shots=(("front", 35, 18), ("back", 215, 18)), middle=(0, 0, 0.45))


build()
