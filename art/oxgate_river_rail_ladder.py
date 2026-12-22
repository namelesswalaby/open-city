"""Oxgate river walk ladder bay: 6.00 m rail section with off-centre opening and water ladder.

Measured in game axes (length along X = -3.00 .. +3.00 m, +Z walk side, -Z water side, +Y up):
  * Drops seamlessly in place of any 6.00 m river walk rail bay (matching end rail heights at
    y = 0.34, 0.65, and 1.05 m, and limestone coping kerb y = -0.35 .. +0.20 m).
  * Off-centre 1.10 m clear walkthrough opening (x = -0.25 .. +0.85 m, leaving unequal 2.75 m west
    and 2.15 m east rail wings) with flush anti-slip threshold plate at walk grade y = 0.00 m.
  * Heavy galvanized-steel seawall rescue ladder descending the river face (z = -0.26 m) from
    gooseneck grab loops at y = +1.26 m down to y = -2.45 m (1.60 m below the -0.85 m nominal
    waterline), anchored against a coursed limestone seawall panel with dark waterline staining.
  * Asymmetric orange life-ring and yellow rescue canister mounted on the wider west rail wing.
  * Solid collider (solid-colonly) covers both flanking rail wings and the submerged seawall below
    y = 0.00 m while keeping the 1.10 m walk opening completely unobstructed.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "limestone": "#c7bea9",
    "limestone_dark": "#9b927f",
    "stone_wet": "#635e52",
    "iron_green": "#2d3b36",
    "iron_dark": "#212826",
    "galv_steel": "#adb6be",
    "ring_orange": "#d95b26",
    "rope_yellow": "#d8aa2e",
    "bumper_white": "#e3e0d6",
}

LENGTH = 6.00
GAP_L = -0.25
GAP_R = 0.85    # 1.10 m clear walkthrough opening, shifted east of centre


def _rail_wing(b, m, x0, x1, posts, pickets):
    """Flanking river walk rail wing matching the 6 m standard rail end-profile."""
    cx, ln = (x0 + x1) / 2.0, x1 - x0
    b.box((cx, -0.175, 0.0), (ln, 0.35, 0.36), m["limestone_dark"])
    b.box((cx, 0.10, 0.0), (ln, 0.20, 0.34), m["limestone"])
    for px in posts:
        b.box((px, 0.22, 0.0), (0.16, 0.04, 0.16), m["iron_dark"])
        b.box((px, 0.64, 0.0), (0.085, 0.84, 0.085), m["iron_green"])
        b.box((px, 1.07, 0.0), (0.11, 0.05, 0.11), m["iron_dark"])
    b.box((cx, 1.05, 0.0), (ln, 0.065, 0.095), m["iron_green"])
    b.box((cx, 0.65, 0.0), (ln, 0.048, 0.055), m["iron_green"])
    b.box((cx, 0.34, 0.0), (ln, 0.048, 0.055), m["iron_dark"])
    for vx in pickets:
        b.box((vx, 0.685, 0.0), (0.042, 0.68, 0.042), m["iron_dark"])
    b.hit((cx, 0.54, 0.0), (ln, 1.08, 0.34))


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.38 if "steel" in role else (0.48 if "iron" in role else 0.88)
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("oxgate_river_rail_ladder")
    b.first = m["limestone"]

    # --- 1. Unequal West (-3.00 .. -0.25 m) and East (+0.85 .. +3.00 m) Rail Wings ---
    _rail_wing(
        b, m, -3.00, GAP_L,
        posts=(-2.25, -0.75, GAP_L + 0.06),
        pickets=(-2.75, -2.50, -1.95, -1.65, -1.35, -1.05, -0.52),
    )
    _rail_wing(
        b, m, GAP_R, 3.00,
        posts=(GAP_R - 0.06, 2.25),
        pickets=(1.15, 1.45, 1.75, 2.00, 2.50, 2.75),
    )

    # --- 2. Seawall Buttress Apron & Flush Walk Threshold at Opening (x = -0.45 .. +1.05 m) ---
    gap_mid = (GAP_L + GAP_R) / 2.0   # +0.30 m
    # Dry upper seawall stone (y = -0.75 .. 0.00 m) and dark waterline-stained lower courses (-2.55 .. -0.75 m)
    b.box((gap_mid, -0.375, -0.02), (1.56, 0.75, 0.38), m["limestone_dark"], solid=True)
    b.box((gap_mid, -1.65, -0.02), (1.56, 1.80, 0.38), m["stone_wet"], solid=True)
    # Grooved galvanized anti-slip step plate flush at y = 0.00 m inside the 1.10 m gap
    b.box((gap_mid, 0.012, -0.02), (1.08, 0.025, 0.38), m["galv_steel"])

    # --- 3. Galvanized-Steel Seawall Rescue Ladder & Gooseneck Grab Loops ---
    lad_l, lad_r = -0.06, 0.66   # 0.72 m ladder stringer spacing centered at +0.30 m
    for lx in (lad_l, lad_r):
        # Vertical outer ladder stringer down river face (z = -0.29 m, y = -2.45 .. +1.22 m)
        b.box((lx, (-2.45 + 1.22) / 2.0, -0.29), (0.06, 3.67, 0.06), m["galv_steel"])
        # Gooseneck top return arch looping back over coping to anchor at walk side (z = +0.10 m)
        b.box((lx, 1.24, -0.095), (0.06, 0.06, 0.45), m["galv_steel"])
        b.box((lx, 0.62, 0.10), (0.06, 1.24, 0.06), m["galv_steel"])
        # Four heavy stand-off wall anchor brackets down the seawall face
        for by in (-0.18, -0.92, -1.66, -2.36):
            b.box((lx, by, -0.22), (0.08, 0.07, 0.14), m["iron_dark"])

    # 9 stout anti-slip ladder rungs from y = -2.30 m up to y = -0.06 m (0.28 m pitch)
    for k in range(9):
        ry = -2.30 + k * 0.28
        b.box((gap_mid, ry, -0.29), (lad_r - lad_l - 0.04, 0.048, 0.048), m["galv_steel"])

    # --- 4. Asymmetric West-Wing Life-Ring Bracket & Throw-Rope Canister (x = -1.50 m) ---
    b.box((-1.50, 0.66, 0.06), (0.14, 0.62, 0.06), m["iron_dark"])
    b.seen.disc((-1.50, -0.12, 0.68), 0.28, 0.08, m["ring_orange"], axis="y", sides=12)
    b.seen.disc((-1.50, -0.12, 0.68), 0.14, 0.092, m["iron_dark"], axis="y", sides=12)
    for dx, dy in ((0.0, 0.21), (0.0, -0.21), (0.21, 0.0), (-0.21, 0.0)):
        b.box((-1.50 + dx, 0.68 + dy, 0.12), (0.06, 0.07, 0.09), m["bumper_white"])
    b.box((-1.02, 0.56, 0.09), (0.16, 0.34, 0.14), m["rope_yellow"])

    notes = (
        "Riverside walk rail bay with water rescue ladder (6.00 m along X, matching standard "
        "oxgate_river_rail end profiles). Off-centre 1.10 m clear walkthrough opening (x = -0.25 "
        ".. +0.85 m) with flush galvanized threshold plate, gooseneck grab loops to y = 1.26 m, "
        "and a 9-rung galvanized steel ladder descending the limestone seawall face to y = -2.45 m "
        "(1.60 m below nominal river level), plus a life-ring and throw-line canister on the west "
        "wing. Solid shape: solid-colonly."
    )
    record = oc.export("oxgate_river_rail_ladder", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(
        "oxgate_river_rail_ladder",
        (6.5, 2.0, 4.1),
        shots=(("front", 32, 16), ("back", 212, 16)),
        middle=bl((0.0, -0.45, 0.0)),
    )


if __name__ == "__main__":
    build()
