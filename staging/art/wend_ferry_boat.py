"""The Wend passenger river ferry (for mods/base/routes/wend_ferry.json: Coldacre, Yards, The Meet):
an 18.0 m steel-hulled river launch, 5.30 m across the beam (half-beam 2.65 m, snugging 0.35 m off
each landing stage's 3.0 m berth line), built specifically to clear the Wend's three 4.2 m low
bridges while meeting every landing stage's 2.1 m deck level on the level.

Run with: python art/build.py wend_ferry_boat
Writes mods/base/models/wend_ferry_boat.glb, art/data/wend_ferry_boat.json and front/back previews.

Measurements matched to wend_ferry.json:
- Draft: 0.70 m (least_depth is 1.5 m), so model zero (hull bottom z = 0) floats at y = -0.70 m.
- Boarding & passenger main deck: z = 2.80 m above hull bottom -> +2.10 m above water (= stop deck_y 2.1).
- Saloon roof: z = 4.35 m (+3.65 m above water); low forward wheelhouse top: z = 4.65 m (+3.95 m above
  water, 0.25 m clear under east_west, west_bridge and north_west_bridge's 4.2 m clearance).
- Open 3.0 m boarding gates amidships on both port (+X) and starboard (-X) rails, matching ferry_stage's
  GAP, so Coldacre/Yards (east bank) and The Meet (west bank) board flush from either flank.
- Parts:
    hull          steel displacement hull, rubbing strakes, main timber passenger deck, glazed saloon
                  with slatted benches, forward wheelhouse, lifebuoys, bollards, twin rudders & props.
    windscreen    wheelhouse front glass ("glass" role).
    gate_port     sliding/hinged port boarding gate leaf (origin at forward gate post).
    gate_starboard starboard boarding gate leaf (origin at forward gate post).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

HALF = 2.65
STERN = 9.00
BOW = -9.00
CHINE = 1.15
DECK = 2.80
RAIL = 3.75
SALOON_ROOF = 4.35
BRIDGE_ROOF = 4.65
GATE_HALF = 1.50  # 3.0 m clear boarding opening amidships (y = -1.50 to +1.50)


def build():
    oc.reset()
    hull_blue = oc.mat("paint", "#1c3f60", rough=0.52)     # river-navy hull (tinted by vehicle color)
    cabin = oc.mat("roof", "#f0ece1", rough=0.55)          # cream cabin & wheelhouse superstructure
    stripe = oc.mat("stripe", "#c99738", rough=0.48)       # ochre-gold Wend Ferry sheer band
    deck = oc.mat("deck", "#7d6448", rough=0.85)           # planked passenger deck
    trim = oc.mat("trim", "#26282b", rough=0.78)           # heavy tarred rubbing strakes & tires
    wood = oc.mat("seat", "#8f6239", rough=0.72)           # slatted passenger benches
    metal = oc.mat("metal", "#9aa1a8", rough=0.38)         # bollards, rails, props, radar bar
    glass = oc.mat("glass", "#82acc2", rough=0.10)         # saloon & wheelhouse windows
    lifebuoy = oc.mat("hazard", "#d64527", rough=0.50)     # orange-red lifebuoy rings
    lamp = oc.mat("lamp", "#fff2cf", rough=0.25)           # warm cabin & deck ceiling lamps

    hull = oc.Part("hull", (0, 0, 0))
    # Hull stations from cruiser stern (+Y) to flared river bow (-Y): (y, bottom_z, half_beam)
    stations = [
        (STERN,  0.30, 2.15),
        (7.20,   0.00, 2.58),
        (3.50,   0.00, HALF),
        (-3.50,  0.00, HALF),
        (-6.20,  0.08, 2.28),
        (-7.80,  0.32, 1.45),
        (BOW,    0.75, 0.28),
    ]
    for (ya, za, ha), (yb, zb, hb) in zip(stations, stations[1:]):
        # Lower hull up to waterline/chine
        hull.loft((ya, za, CHINE, ha * 0.94), (yb, zb, CHINE, hb * 0.94), trim)
        # Topsides up to main boarding deck (z = 2.80), planked deck on top
        hull.loft((ya, CHINE, DECK, ha), (yb, CHINE, DECK, hb), hull_blue, faces={"top": deck})
        for s in (1, -1):
            # Ochre sheer band & heavy timber fender strake at landing stage height (z = 2.55..2.80)
            hull.beam((s * (ha + 0.02), ya, DECK - 0.34), (s * (hb + 0.02), yb, DECK - 0.34), 0.05, 0.20, stripe)
            hull.beam((s * (ha + 0.05), ya, DECK - 0.08), (s * (hb + 0.05), yb, DECK - 0.08), 0.12, 0.18, trim)

    # Perimeter bulwarks & white deck railings (leaving 3.0 m boarding gap amidships y = -1.5 to +1.5 on both sides)
    for s in (1, -1):
        rx = s * (HALF - 0.08)
        for y0, y1 in ((GATE_HALF, 7.10), (-6.10, -GATE_HALF)):
            hull.beam((rx, y0, DECK + 0.48), (rx, y1, DECK + 0.48), 0.06, 0.06, cabin)
            hull.beam((rx, y0, RAIL), (rx, y1, RAIL), 0.08, 0.08, cabin)
            posts = max(2, int(round((y1 - y0) / 1.4)))
            for k in range(posts + 1):
                py = y0 + (y1 - y0) * k / posts
                hull.box((rx, py, (DECK + RAIL) * 0.5), (0.08, 0.08, RAIL - DECK), cabin)
        # Boarding gate threshold coaming & twin mooring bollards fore and aft
        hull.box((s * (HALF - 0.12), 0.0, DECK + 0.02), (0.24, GATE_HALF * 2, 0.04), metal)
        for by in (-6.40, 7.35):
            hull.box((s * 2.05, by, DECK + 0.18), (0.22, 0.46, 0.36), metal)

    # Bow & stern curved/mitred bulwarks
    hull.beam((-2.15, STERN - 0.08, RAIL - 0.25), (2.15, STERN - 0.08, RAIL - 0.25), 0.10, 0.50, cabin)
    for s in (1, -1):
        hull.beam((s * 2.22, -6.10, RAIL - 0.15), (s * 0.28, BOW + 0.08, RAIL - 0.05), 0.10, 0.65, cabin)

    # Aft passenger saloon (y = +1.85 to +6.75, clear of amidships cross-deck boarding concourse)
    SW = 1.92  # leaves 0.73 m side promenade walkways
    SY0, SY1 = 1.85, 6.75
    hull.box((0, (SY0 + SY1) * 0.5, DECK + 0.42), (SW * 2, SY1 - SY0, 0.84), cabin)
    # Saloon roof overhang + warm ceiling lamps
    hull.box((0, (SY0 - 0.25 + SY1 + 0.35) * 0.5, SALOON_ROOF - 0.06), (SW * 2 + 0.36, SY1 - SY0 + 0.60, 0.12), cabin)
    for ly in (2.80, 4.30, 5.80):
        hull.box((0, ly, SALOON_ROOF - 0.14), (0.75, 0.30, 0.05), lamp)
    # Saloon window mullions & glazed side ribbons + open double doorway facing amidships concourse
    for s in (1, -1):
        for wy in (2.55, 3.70, 4.85, 6.00):
            hull.box((s * (SW - 0.03), wy, DECK + 1.16), (0.04, 0.96, 0.64), glass)
        for py in (1.88, 3.12, 4.28, 5.42, 6.70):
            hull.box((s * (SW - 0.02), py, (DECK + 0.84 + SALOON_ROOF - 0.12) * 0.5), (0.08, 0.14, SALOON_ROOF - DECK - 0.96), cabin)
        # Lifebuoys mounted on saloon exterior walls
        hull.disc((s * (SW + 0.05), 4.28, DECK + 0.52), 0.32, 0.08, lifebuoy, axis="x", sides=10, cap=cabin)
    # Saloon interior & open aft deck benches
    for s in (1, -1):
        for by in (2.65, 3.95, 5.25, 6.35):
            hull.box((s * 1.18, by, DECK + 0.24), (1.10, 0.44, 0.44), wood)
        hull.box((s * 1.35, 7.65, DECK + 0.24), (1.30, 0.46, 0.44), wood)

    # Low-clearance forward wheelhouse (y = -4.90 to -2.10, roof at z = 4.65 m -> 3.95 m above water, clears 4.2 m bridges)
    WY0, WY1, WW = -4.90, -2.10, 1.68
    hull.box((0, (WY0 + WY1) * 0.5, DECK + 0.52), (WW * 2, WY1 - WY0, 1.04), cabin)
    hull.box((0, (WY0 - 0.18 + WY1 + 0.15) * 0.5, BRIDGE_ROOF - 0.06), (WW * 2 + 0.28, WY1 - WY0 + 0.33, 0.12), cabin)
    hull.box((0, (WY0 + WY1) * 0.5, BRIDGE_ROOF + 0.04), (1.10, 0.28, 0.10), stripe)  # low navigation lamp bar (4.05 m above water!)
    hull.box((0, WY0 - 0.16, BRIDGE_ROOF - 0.06), (0.28, 0.08, 0.10), lamp)           # forward river searchlamp
    for s in (1, -1):
        hull.box((s * (WW - 0.03), (WY0 + WY1) * 0.5, DECK + 1.40), (0.04, WY1 - WY0 - 0.36, 0.72), glass)
        for py in (WY0 + 0.08, (WY0 + WY1) * 0.5, WY1 - 0.08):
            hull.box((s * (WW - 0.02), py, DECK + 1.40), (0.08, 0.12, 0.74), cabin)
        # Forward open-air bow benches ahead of wheelhouse
        hull.box((s * 1.05, -5.65, DECK + 0.24), (1.15, 0.46, 0.44), wood)
    # Wheelhouse helm console (captain stands/sits on centreline at x = 0.0, y = -3.65)
    hull.box((0, -4.35, DECK + 0.55), (1.30, 0.48, 0.96), trim)
    hull.disc((0, -4.06, DECK + 1.02), 0.26, 0.04, metal, axis="y", sides=12)

    # Twin submerged bronze/steel propellers & twin rudders under cruiser stern
    for s in (1, -1):
        px = s * 0.95
        hull.beam((px, 5.20, 0.18), (px, 7.60, -0.22), 0.07, 0.07, metal)
        hull.disc((px, 7.68, -0.22), 0.38, 0.05, metal, axis="y", sides=10)
        hull.box((px, 8.20, -0.18), (0.06, 0.46, 0.56), trim)

    # Separate raked wheelhouse front glass
    screen = oc.Part("windscreen", (0, WY0, DECK + 1.04), hull)
    screen.prism((0, WY0 + 0.03, DECK + 1.04, WW * 2 - 0.18, 0.04), (0, WY0 + 0.16, BRIDGE_ROOF - 0.12, WW * 2 - 0.22, 0.04), glass)

    # Port & starboard sliding/hinged boarding gates
    gate_l = oc.Part("gate_port", (HALF - 0.08, -GATE_HALF, DECK), hull)
    gate_l.box((HALF - 0.08, 0.0, DECK + 0.46), (0.06, GATE_HALF * 2 - 0.08, 0.86), cabin)
    gate_l.box((HALF - 0.06, 0.0, DECK + 0.52), (0.08, GATE_HALF * 2 - 0.24, 0.14), stripe)

    gate_r = oc.Part("gate_starboard", (-(HALF - 0.08), -GATE_HALF, DECK), hull)
    gate_r.box((-(HALF - 0.08), 0.0, DECK + 0.46), (0.06, GATE_HALF * 2 - 0.08, 0.86), cabin)
    gate_r.box((-(HALF - 0.06), 0.0, DECK + 0.52), (0.08, GATE_HALF * 2 - 0.24, 0.14), stripe)

    parts = [hull, screen, gate_l, gate_r]
    record = oc.export("wend_ferry_boat", parts, notes=(
        "Wend passenger river ferry: 18.0 x 5.30 m, draft 0.70 m, main boarding deck at z 2.80 m (+2.10 m over water = "
        "wend_ferry.json deck_y), wheelhouse top at z 4.65 m (+3.95 m over water, clearing 4.2 m bridges). "
        "Parts: hull, windscreen, gate_port, gate_starboard."
    ))
    oc.preview("wend_ferry_boat", record["size_m"], shots=(("front", 34, 16), ("back", 214, 16)), middle=(0, 0, 2.4))


build()
