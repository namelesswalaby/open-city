"""Branches Public Places — Station Level (19/36, <= 1500 tris, ONE SEEN PART):
Lake Line ticket and parcel desk (`kit_branches_ticket_desk`).

4.00 m long station ticket & parcel counter (+Z visitor side) with two staff places
(terminals, card pads, brass pass trays, and staff chairs behind), a central stainless
parcel scale, a 3.80 m stocked parcel shelving unit behind a 0.95 m staff walkway, and
a stanchion-mounted blank 2.00 x 0.60 m departures board (`sign_panel`) overhead.
Origin on floor at middle, +Z front. Palette matches The Branches (deep green, warm oak,
brushed brass, terrazzo). No text, brand, or logo anywhere.

Run with:  python3 art/build.py kit_branches_ticket_desk
Writes mods/base/models/kit_branches_ticket_desk.glb and art/data/kit_branches_ticket_desk.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "oak": "#856242",          # warm oak counter panels & parcel shelves
    "branches_green": "#254a43",  # Branches architectural deep green
    "brass": "#bd944c",        # fine brass trim rails & stanchions
    "terrazzo": "#d8d4c8",     # pale terrazzo counter top
    "steel": "#323940",        # dark steel shelf uprights, monitors & plinth
    "screen": "#4a6c7a",       # muted slate ticket-terminal displays
    "crate": "#a8875b",        # kraft cardboard parcels on rear shelf
    "tub": "#526575",          # Lake Line grey-blue freight/mail tubs
    "sign_panel": "#f2ece0",   # blank 2.00 x 0.60 m overhead departures board
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role in ("brass", "screen", "sign_panel") else (0.50 if role in ("steel", "terrazzo") else 0.84))
         for role, c in COLOURS.items()}
    b = Build("kit_branches_ticket_desk", solid_name=None)
    b.first = m["oak"]

    # --- 1. 4.00 m Ticket & Parcel Counter (front at z = +0.55 m, visitor faces +Z) ---
    CZ = 0.55
    # Recessed dark toe-kick plinth & main counter carcass.
    b.box((0.0, 0.06, CZ - 0.02), (3.92, 0.12, 0.72), m["steel"])
    b.box((0.0, 0.54, CZ), (3.96, 0.86, 0.76), m["branches_green"])
    # Warm oak vertical front wainscot panels & brass trim bands on +Z visitor face.
    for x in (-1.30, 0.0, 1.30):
        b.box((x, 0.54, CZ + 0.375), (1.16, 0.72, 0.04), m["oak"])
    b.box((0.0, 0.93, CZ + 0.39), (3.98, 0.04, 0.04), m["brass"])
    b.box((0.0, 0.16, CZ + 0.39), (3.98, 0.04, 0.04), m["brass"])
    # Pale terrazzo countertop (4.04 x 0.86 m, y = 0.97 .. 1.03 m) + raised parcel transaction lip.
    b.box((0.0, 1.00, CZ + 0.02), (4.04, 0.06, 0.86), m["terrazzo"])
    # Central flush stainless parcel weigh-plate (x = 0.0).
    b.box((0.0, 1.035, CZ + 0.04), (0.56, 0.036, 0.44), m["steel"])

    # --- 2. Two Staff Places (x = -1.05 and x = +1.05) + Staff Stools Behind Counter ---
    for sx in (-1, 1):
        px = sx * 1.05
        # Ticket terminal monitor on stand + keyboard block + customer card-tap pad.
        b.box((px - 0.18, 1.09, CZ - 0.10), (0.14, 0.12, 0.14), m["steel"])
        b.box((px - 0.18, 1.24, CZ - 0.10), (0.42, 0.28, 0.06), m["steel"])
        b.box((px - 0.18, 1.24, CZ - 0.12), (0.36, 0.22, 0.04), m["screen"])
        b.box((px + 0.18, 1.05, CZ + 0.18), (0.14, 0.05, 0.18), m["steel"])   # card reader
        b.box((px, 1.04, CZ + 0.24), (0.32, 0.032, 0.16), m["brass"])         # coin/ticket pass tray
        # Staff swivel stool tucked behind counter (z = -0.10 m).
        sz = -0.10
        b.box((px, 0.03, sz), (0.44, 0.05, 0.08), m["steel"])
        b.box((px, 0.03, sz), (0.08, 0.05, 0.44), m["steel"])
        b.box((px, 0.34, sz), (0.07, 0.60, 0.07), m["steel"])
        b.box((px, 0.66, sz), (0.42, 0.08, 0.40), m["branches_green"])
        b.box((px, 0.90, sz - 0.17), (0.40, 0.36, 0.06), m["branches_green"])

    # --- 3. Rear Parcel Shelving Unit (z = -0.95 m, 3.80 m wide x 2.05 m high) ---
    RZ = -0.95
    # Four dark steel vertical frame ladders + rear modesty panel.
    for x in (-1.86, -0.62, 0.62, 1.86):
        b.box((x, 1.02, RZ - 0.24), (0.06, 2.04, 0.06), m["steel"])
        b.box((x, 1.02, RZ + 0.24), (0.06, 2.04, 0.06), m["steel"])
        for y in (0.24, 0.92, 1.56, 2.00):
            b.box((x, y, RZ), (0.06, 0.05, 0.48), m["steel"])
    b.box((0.0, 1.02, RZ - 0.27), (3.78, 2.04, 0.04), m["branches_green"])
    # Three oak parcel shelves + top crown shelf.
    for y in (0.24, 0.92, 1.56, 2.02):
        b.box((0.0, y, RZ), (3.76, 0.04, 0.50), m["oak"])

    # Stocked parcels & Lake Line freight tubs on rear shelves (simple chunky boxes, zero text).
    parcels = [
        (-1.45, 0.44, 0.44, 0.36, 0.38, "crate"),
        (-0.98, 0.40, 0.34, 0.28, 0.34, "crate"),
        (-0.20, 0.41, 0.48, 0.30, 0.40, "tub"),
        (0.32, 0.41, 0.44, 0.30, 0.40, "tub"),
        (1.18, 0.46, 0.54, 0.40, 0.40, "crate"),
        (-1.30, 1.12, 0.46, 0.36, 0.36, "tub"),
        (-0.35, 1.08, 0.36, 0.28, 0.32, "crate"),
        (0.18, 1.14, 0.42, 0.40, 0.34, "crate"),
        (1.02, 1.10, 0.44, 0.32, 0.38, "tub"),
        (1.52, 1.07, 0.32, 0.26, 0.30, "crate"),
        (-1.10, 1.72, 0.42, 0.28, 0.34, "crate"),
        (0.05, 1.72, 0.48, 0.28, 0.36, "tub"),
        (1.25, 1.74, 0.46, 0.32, 0.36, "crate"),
    ]
    for px, py, pw, ph, pd, role in parcels:
        b.box((px, py, RZ + 0.02), (pw, ph, pd), m[role])

    # --- 4. Overhead Blank Departures Board (EXACT 2.00 x 0.60 m `sign_panel`, y = 2.25..2.85) ---
    # Two vertical brass/steel stanchion poles rising from the counter edges to support the board.
    for sx in (-1, 1):
        b.box((sx * 1.48, 1.88, CZ - 0.12), (0.06, 1.72, 0.06), m["steel"])
        b.box((sx * 1.48, 1.12, CZ - 0.12), (0.10, 0.16, 0.10), m["brass"])
    b.box((0.0, 2.55, CZ - 0.12), (3.04, 0.07, 0.07), m["steel"])
    # Branches deep-green & brass-trimmed departures display housing centered overhead.
    b.box((0.0, 2.55, CZ - 0.08), (2.12, 0.72, 0.09), m["branches_green"])
    b.box((0.0, 2.91, CZ - 0.06), (2.14, 0.036, 0.11), m["brass"])
    b.box((0.0, 2.19, CZ - 0.06), (2.14, 0.036, 0.11), m["brass"])
    # EXACT 2.00 x 0.60 m blank departures board face (`sign_panel`, facing +Z).
    b.box((0.0, 2.55, CZ - 0.028), (2.00, 0.60, 0.032), m["sign_panel"])

    notes = (
        "Branches Station Level (19/36): Lake Line ticket & parcel desk (`kit_branches_ticket_desk`, "
        "~4.04 x 2.24 x 2.93 m, +Z visitor front, <= 1500 tris). 4.00 m oak-and-green counter with "
        "terrazzo top, two staff places with terminals & stools, central parcel scale, stocked "
        "rear parcel shelves, and stanchion-mounted blank 2.00 x 0.60 m departures board (`sign_panel`)."
    )
    record = oc.export("kit_branches_ticket_desk", [b.seen], notes=notes)
    oc.preview("kit_branches_ticket_desk", record["size_m"],
               shots=(("front", 28, 14), ("back", 208, 16)),
               middle=bl((0.0, 1.40, 0.0)))


if __name__ == "__main__":
    build()
