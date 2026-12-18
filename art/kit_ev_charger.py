"""Trailhead Lot Kit (7/10, <= 800 tris, ONE SEEN PART):
2030 Dual-port public EV charging pedestal (`kit_ev_charger`).

About 1.62 m high, serving two cars with a looped charging cable & pistol handle holstered
on each side (-X and +X), a small blank 0.20 x 0.15 m screen panel (`sign_panel`) on the +Z
front face, subtle teal status crown bar, and a low chamfered precast concrete curb round
its foot. Origin on ground at middle, +Z front. No brand, text, or logo anywhere.

Run with:  python3 art/build.py kit_ev_charger
Writes mods/base/models/kit_ev_charger.glb and art/data/kit_ev_charger.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#a4a199",     # low chamfered concrete curb pad
    "body": "#d6dbe0",         # brushed light-silver aluminum pedestal housing
    "frame": "#2b323a",        # dark charcoal side chassis, bezel & base flange
    "status_teal": "#3aa696",  # 2030 EV status indicator bar & port accents
    "cable": "#1e2124",        # heavy black insulated EV charging cables & handles
    "holster": "#454e57",      # side handle docks & cable hooks
    "sign_panel": "#e8eff2",   # blank 0.20 x 0.15 m display screen panel
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role in ("status_teal", "sign_panel") else (0.50 if role in ("body", "frame", "holster") else 0.88))
         for role, c in COLOURS.items()}
    b = Build("kit_ev_charger", solid_name=None)
    b.first = m["body"]

    # --- 1. Low Chamfered Precast Concrete Curb Round the Foot (1.12 x 0.78 x 0.14 m) ---
    b.seen.prism((0.0, 0.0, 0.0, 1.12, 0.78), (0.0, 0.0, 0.14, 1.00, 0.66), m["concrete"])
    # Bolted steel mounting plinth on top of curb (y = 0.14 .. 0.20).
    b.box((0.0, 0.17, 0.0), (0.54, 0.06, 0.36), m["frame"])

    # --- 2. Dual-Port Charging Pedestal Tower (y = 0.20 .. 1.62 m) ---
    # Dark structural core/side cheeks + light-silver front/back aluminum faces.
    b.box((0.0, 0.88, 0.0), (0.44, 1.36, 0.24), m["frame"])
    b.box((0.0, 0.89, 0.0), (0.36, 1.32, 0.28), m["body"])
    # Top sloped weather crown + teal status light strip wrapping the crown.
    b.box((0.0, 1.56, 0.0), (0.45, 0.06, 0.26), m["status_teal"])
    b.box((0.0, 1.605, 0.0), (0.46, 0.04, 0.29), m["frame"])

    # --- 3. Front Interface (+Z face): Blank 0.20 x 0.15 m Screen Panel + Card Tap Pad ---
    b.box((0.0, 1.26, 0.142), (0.26, 0.21, 0.036), m["frame"])         # screen bezel
    b.box((0.0, 1.26, 0.150), (0.20, 0.15, 0.032), m["sign_panel"])    # EXACT 0.20 x 0.15 m screen
    # Tap-to-pay reader pad + twin port status indicator pills below screen.
    b.box((0.0, 1.04, 0.142), (0.14, 0.10, 0.034), m["frame"])
    for sx in (-1, 1):
        b.box((sx * 0.12, 1.04, 0.142), (0.045, 0.045, 0.034), m["status_teal"])
    # Lower front service access seam trim.
    b.box((0.0, 0.56, 0.138), (0.30, 0.46, 0.032), m["holster"])

    # --- 4. Two Holstered Charging Cables (one on each side: -X and +X) ---
    for sx in (-1, 1):
        # Side cable-management saddle hook & docked connector holster pocket.
        b.box((sx * 0.245, 1.12, 0.0), (0.08, 0.18, 0.12), m["holster"])
        # Docked charging nozzle / ergonomic handle seated in the holster.
        b.box((sx * 0.285, 1.15, 0.01), (0.07, 0.07, 0.12), m["cable"])
        b.beam((sx * 0.295, 1.12, -0.02), (sx * 0.315, 0.99, -0.06), 0.048, 0.048, m["cable"])
        # Lower side cable gland outlet (y = 0.78).
        b.box((sx * 0.245, 0.78, 0.04), (0.07, 0.08, 0.08), m["holster"])
        # Chunky looped heavy rubber EV charging cable (3.8 cm thick, hanging cleanly above curb).
        pts = [
            (sx * 0.26, 0.78, 0.04),
            (sx * 0.33, 0.60, 0.06),
            (sx * 0.35, 0.36, 0.03),
            (sx * 0.32, 0.31, -0.02),
            (sx * 0.34, 0.46, -0.07),
            (sx * 0.34, 0.74, -0.08),
            (sx * 0.315, 0.99, -0.06),
        ]
        for a, c_pt in zip(pts, pts[1:]):
            b.beam(a, c_pt, 0.038, 0.038, m["cable"])

    notes = (
        "Trailhead Lot Kit (7/10): 2030 dual-port public EV charging pedestal (`kit_ev_charger`, "
        "~1.12 x 0.78 x 1.63 m, +Z front, <= 800 tris). Light-silver & dark-charcoal tower with "
        "teal crown status bar, blank 0.20 x 0.15 m screen panel (`sign_panel`), looped heavy "
        "charging cable & docked handle holstered on each side, on a low chamfered concrete curb."
    )
    record = oc.export("kit_ev_charger", [b.seen], notes=notes)
    oc.preview("kit_ev_charger", record["size_m"],
               shots=(("front", 32, 16), ("back", 212, 16)),
               middle=bl((0.0, 0.82, 0.0)))


if __name__ == "__main__":
    build()
