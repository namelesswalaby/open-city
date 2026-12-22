"""Oxgate neighbourhood park playground with swings, donor plaque, climbing fort and slide (oxgate_playground).

Asymmetrical small-town American municipal park playground (~11.0 x 7.2 m mulch pit, +Z park walk front):
  * West tripod painted steel-pipe swing frame carrying three unequal swings (low adult belt seat,
    mid child belt seat, and higher toddler bucket seat) crowned by a Beepis-sponsored blank
    sign_panel header plaque.
  * Offset east heavy-timber climbing tower under a pitched shed canopy with steel rung ladder,
    slatted guardrails, play steering wheel, and a forward stainless-steel slide chute with painted
    side rails and level runout.
  * South-east coil-spring park rider and low timber balance beam inside a curbed woodchip border
    with wide step-free walk-in openings on the front and back.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "mulch": "#7a5334",
    "timber": "#8c623d",
    "timber_dark": "#5c3f26",
    "pipe_green": "#28593f",
    "pipe_red": "#c43828",
    "pipe_gold": "#dea028",
    "chain_galv": "#9aa3ab",
    "stainless": "#c8d0d6",
    "rubber_dark": "#26292e",
    "roof_cedar": "#6e472b",
    "concrete": "#9a968d",
    "sign_panel": "#f3efe2",
}


def add_tripod(b, cx, top_y, m_leg, m_foot):
    """Splayed three-legged park swing end-support sunk below ground."""
    b.beam((cx - 0.18, -0.25, 1.38), (cx, top_y, 0.0), 0.11, 0.11, m_leg, solid=True)
    b.beam((cx - 0.18, -0.25, -1.38), (cx, top_y, 0.0), 0.11, 0.11, m_leg, solid=True)
    spread = -0.78 if cx < -2.5 else 0.78
    b.beam((cx + spread, -0.25, 0.0), (cx, top_y, 0.0), 0.11, 0.11, m_leg, solid=True)
    b.beam((cx - 0.12, 0.95, -0.88), (cx - 0.12, 0.95, 0.88), 0.08, 0.08, m_leg)
    for fx, fz in ((cx - 0.18, 1.38), (cx - 0.18, -1.38), (cx + spread, 0.0)):
        b.box((fx, -0.14, fz), (0.26, 0.28, 0.26), m_foot, solid=True)


def build():
    oc.reset()
    shiny = ("stainless", "pipe_red", "pipe_gold", "chain_galv")
    m = {k: oc.mat(k, v, rough=0.28 if k in shiny else 0.88) for k, v in COLOURS.items()}
    b = Build("oxgate_playground")
    b.first = m["timber"]

    # --- 1. Sunken ground bed & curbed woodchip safety pit (asymmetrical L-notched rectangle) ---
    # Overall pit x = -5.40 .. +5.30 (10.70 m), z = -3.20 .. +3.40 (6.60 m)
    b.box((-0.05, -0.16, 0.10), (10.64, 0.32, 6.54), m["concrete"], solid=True)
    b.box((-0.05, 0.02, 0.10), (10.52, 0.04, 6.42), m["mulch"], solid=True)

    # Low heavy timber border curbs resting cleanly on top of y = 0.04 bed with wide step-free openings
    b.box((-3.00, 0.11, 3.22), (4.76, 0.14, 0.18), m["timber_dark"], solid=True)
    b.box((3.50, 0.11, 3.22), (3.52, 0.14, 0.18), m["timber_dark"], solid=True)
    b.box((-3.80, 0.11, -3.02), (3.12, 0.14, 0.18), m["timber_dark"], solid=True)
    b.box((2.40, 0.11, -3.02), (5.72, 0.14, 0.18), m["timber_dark"], solid=True)
    b.box((-5.22, 0.11, 0.10), (0.18, 0.14, 6.06), m["timber_dark"], solid=True)
    b.box((5.12, 0.11, 0.10), (0.18, 0.14, 6.06), m["timber_dark"], solid=True)

    # --- 2. West Steel-Pipe Swing Set with Sponsor Plaque (x = -4.60 .. -0.35, z = -0.25) ---
    sz = -0.25
    top_y = 2.86
    # Shift tripod centers to z = sz by building header and legs around sz
    for cx, spread in ((-4.45, -0.74), (-0.45, 0.68)):
        b.beam((cx, -0.26, sz + 1.38), (cx, top_y, sz), 0.11, 0.11, m["pipe_green"], solid=True)
        b.beam((cx, -0.26, sz - 1.38), (cx, top_y, sz), 0.11, 0.11, m["pipe_green"], solid=True)
        b.beam((cx + spread, -0.26, sz), (cx, top_y, sz), 0.11, 0.11, m["pipe_green"], solid=True)
        b.beam((cx, 1.15, sz - 0.82), (cx, 1.15, sz + 0.82), 0.08, 0.08, m["pipe_green"])

    # Top header pipe & cast fittings
    b.beam((-4.60, top_y, sz), (-0.30, top_y, sz), 0.13, 0.13, m["pipe_red"], solid=True)
    for jx in (-4.45, -0.45):
        b.box((jx, top_y, sz), (0.22, 0.22, 0.22), m["pipe_gold"])

    # Sponsor donor plaque mounted prominently atop header beam (blank sign_panel both sides)
    b.box((-2.55, top_y + 0.34, sz), (2.36, 0.46, 0.10), m["pipe_red"], solid=True)
    b.box((-2.55, top_y + 0.34, sz), (2.44, 0.52, 0.06), m["pipe_gold"])
    b.box((-2.55, top_y + 0.34, sz + 0.06), (2.18, 0.34, 0.03), m["sign_panel"])
    b.box((-2.55, top_y + 0.34, sz - 0.06), (2.18, 0.34, 0.03), m["sign_panel"])

    # Three asymmetrical swings: two belt seats at different heights + one toddler bucket seat
    for sx, sy, kind in ((-3.55, 0.52, "belt"), (-2.35, 0.64, "belt"), (-1.22, 0.80, "bucket")):
        for dx in (-0.24, 0.24):
            b.box((sx + dx, top_y - 0.04, sz), (0.07, 0.10, 0.09), m["chain_galv"])
            b.beam((sx + dx, top_y - 0.06, sz), (sx + dx, sy + 0.03, sz), 0.04, 0.04, m["chain_galv"], solid=True)
        if kind == "belt":
            b.box((sx, sy, sz), (0.54, 0.06, 0.24), m["rubber_dark"], solid=True)
        else:
            b.box((sx, sy, sz), (0.44, 0.28, 0.38), m["pipe_gold"], solid=True)
            b.box((sx, sy + 0.09, sz), (0.34, 0.16, 0.28), m["rubber_dark"])

    # --- 3. East Timber Play Fort & Stainless Park Slide (offset at x = +1.35 .. +3.05, z = -1.95 .. -0.35) ---
    tx0, tx1 = 1.35, 3.05
    tz0, tz1 = -1.95, -0.35
    txm, tzm = (tx0 + tx1) / 2.0, (tz0 + tz1) / 2.0
    deck_y = 1.46

    # Four heavy timber corner posts of unequal heights supporting a tilted playhouse shed roof
    for px, top_p in ((tx0 + 0.10, 3.22), (tx1 - 0.10, 2.84)):
        for pz in (tz0 + 0.10, tz1 - 0.10):
            b.box((px, (top_p + 0.24) / 2.0 - 0.24, pz), (0.16, top_p + 0.24, 0.16), m["timber"], solid=True)

    # Platform deck & under-deck crawl cross-braces
    b.box((txm, deck_y, tzm), (1.72, 0.12, 1.62), m["timber_dark"], solid=True)
    b.box((txm, deck_y - 0.10, tz0 + 0.10), (1.68, 0.12, 0.12), m["timber"])
    b.box((txm, deck_y - 0.10, tz1 - 0.10), (1.68, 0.12, 0.12), m["timber"])

    # Sloped timber shed canopy roof over the climbing tower (high on west 3.30, low on east 2.88)
    b.slab(
        [(tx0 - 0.20, tz0 - 0.22), (tx1 + 0.24, tz0 - 0.22), (tx1 + 0.24, tz1 + 0.22), (tx0 - 0.20, tz1 + 0.22)],
        2.80,
        3.36,
        m["roof_cedar"],
        solid=True,
        top_y=[3.36, 2.92, 2.92, 3.36],
        bottom_y=[3.24, 2.80, 2.80, 3.24],
    )

    # Guardrail slats on East (+X) and West (-X)
    b.box((tx1 - 0.08, deck_y + 0.78, tzm), (0.09, 0.09, 1.24), m["pipe_gold"], solid=True)
    for gz in (-1.62, -1.36, -1.10, -0.84, -0.62):
        b.box((tx1 - 0.08, deck_y + 0.40, gz), (0.06, 0.64, 0.10), m["timber"], solid=True)
    # West guardrail (+ play steering wheel mounted facing inside/out)
    b.box((tx0 + 0.08, deck_y + 0.78, tzm), (0.09, 0.09, 1.24), m["pipe_gold"], solid=True)
    for gz in (-1.62, -1.36, -1.10, -0.84, -0.62):
        b.box((tx0 + 0.08, deck_y + 0.40, gz), (0.06, 0.64, 0.10), m["timber"], solid=True)
    b.seen.disc(bl((tx0 - 0.04, deck_y + 0.64, -0.95)), 0.22, 0.05, m["pipe_red"], axis="x", sides=10)
    b.beam((tx0 + 0.06, deck_y + 0.64, -0.95), (tx0 - 0.04, deck_y + 0.64, -0.95), 0.06, 0.06, m["chain_galv"])

    # Rear (-Z) half-guardrail on east half, leaving west half (-Z at x = 1.48..2.18) for steel climbing ladder
    b.box((2.58, deck_y + 0.78, tz0 + 0.08), (0.62, 0.09, 0.09), m["pipe_gold"], solid=True)
    for gx in (2.34, 2.58, 2.82):
        b.box((gx, deck_y + 0.40, tz0 + 0.08), (0.10, 0.64, 0.06), m["timber"], solid=True)

    # Angled steel rung ladder on rear-west (-Z) from z = -2.65 up to tz0 = -1.95
    for lx in (1.56, 2.10):
        b.beam((lx, -0.10, -2.66), (lx, deck_y + 0.04, tz0 + 0.06), 0.08, 0.08, m["pipe_red"], solid=True)
        b.box((lx, deck_y + 0.44, tz0 + 0.06), (0.08, 0.80, 0.08), m["pipe_red"], solid=True)
    for step_i in range(5):
        frac = (step_i + 1) / 6.0
        ry = 0.05 + frac * (deck_y - 0.05)
        rz = -2.62 + frac * (-1.96 - (-2.62))
        b.beam((1.56, ry, rz), (2.10, ry, rz), 0.06, 0.06, m["chain_galv"], solid=True)

    # Front (+Z) slide hood bar & stainless-steel chute running slightly angled toward +X/+Z
    # (from x = 2.20, z = -0.35, y = 1.44 down to x = 2.55, z = +2.25, y = 0.30, then level runout to z = +2.85)
    b.box((txm, deck_y + 0.96, tz1 - 0.08), (1.52, 0.08, 0.08), m["pipe_red"], solid=True)
    b.beam((2.20, deck_y - 0.02, -0.36), (2.52, 0.30, 2.22), 0.66, 0.07, m["stainless"], solid=True)
    for side in (-1, 1):
        ox = side * 0.35
        b.beam((2.20 + ox, deck_y + 0.14, -0.36), (2.52 + ox, 0.44, 2.22), 0.07, 0.22, m["pipe_red"], solid=True)
        b.beam((2.52 + ox, 0.42, 2.20), (2.56 + ox, 0.40, 2.84), 0.07, 0.18, m["pipe_red"], solid=True)
    b.beam((2.52, 0.30, 2.20), (2.56, 0.28, 2.84), 0.66, 0.07, m["stainless"], solid=True)
    for sx_leg in (2.26, 2.86):
        b.box((sx_leg, 0.06, 2.66), (0.09, 0.44, 0.09), m["pipe_green"], solid=True)

    # --- 4. South-East Coil-Spring Park Rider & Low Timber Balance Beam ---
    # Spring bumblebee / pony rider at (4.15, z = -0.85)
    rx, rz = 4.15, -0.85
    b.box((rx, -0.05, rz), (0.38, 0.24, 0.38), m["concrete"], solid=True)
    b.seen.disc(bl((rx, 0.24, rz)), 0.13, 0.36, m["rubber_dark"], axis="z", sides=8)
    b.box((rx, 0.24, rz), (0.15, 0.34, 0.15), m["rubber_dark"], solid=True)
    b.box((rx, 0.54, rz), (0.30, 0.26, 0.78), m["pipe_gold"], solid=True)
    b.box((rx, 0.56, rz - 0.05), (0.32, 0.25, 0.16), m["rubber_dark"])
    b.box((rx, 0.72, rz + 0.28), (0.24, 0.26, 0.24), m["pipe_red"], solid=True)
    b.beam((rx - 0.22, 0.74, rz + 0.28), (rx + 0.22, 0.74, rz + 0.28), 0.05, 0.05, m["chain_galv"])

    # Low asymmetrical timber balance beam along east edge (x = 4.35, z = +0.55 .. +2.55)
    b.beam((4.38, 0.30, 0.55), (4.22, 0.30, 2.55), 0.16, 0.14, m["timber"], solid=True)
    for bz_p, bx_p in ((0.75, 4.36), (2.35, 4.24)):
        b.box((bx_p, 0.06, bz_p), (0.22, 0.36, 0.22), m["timber_dark"], solid=True)

    notes = (
        "Oxgate neighbourhood park playground (oxgate_playground, asymmetrical 10.7 x 6.6 m curbed "
        "woodchip pit, +Z park walk front): painted steel tripod swing frame with two belt swings at "
        "unequal heights, one toddler bucket swing, and a top blank sign_panel sponsor plaque, paired "
        "with an offset east timber climbing fort under a tilted shed canopy, rear steel rung ladder, "
        "play steering wheel, forward stainless-steel slide chute, coil-spring rider, and low balance "
        "beam. Step-free walk-in curb openings front and rear. Solid collider: solid-colonly."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
