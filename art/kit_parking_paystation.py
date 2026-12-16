"""Oxgate Street Kit (Section H, <= 400 tris, ONE SEEN PART, NO COLLIDER):
2030 Solar Parking Pay Station & Plate-Reader Camera Pole (`kit_parking_paystation`).

Downtown street-parking pay station (how parking pays for itself in 2030): dark steel solar-
powered parking kiosk on a post with screen, keypad, card slot & angled solar panel, paired
with a slim dark-steel pole beside it carrying an angled license-plate-reader camera.
Strict street-thing rules: ONE seen part ONLY, NO collider, <= 400 tris, nothing < 3 cm.

Run with:  python3 art/build.py kit_parking_paystation
Writes mods/base/models/kit_parking_paystation.glb and art/data/kit_parking_paystation.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "body": "#2b323a",
    "trim": "#49545e",
    "screen": "#5691a8",
    "solar": "#22344d",
    "card_yellow": "#d8a828",
    "camera_white": "#e0ded8",
    "lens": "#181a1c",
    "sign_panel": "#f0eadc",
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role in ("screen", "solar", "lens") else 0.85) for role, c in COLOURS.items()}
    b = Build("kit_parking_paystation", solid_name=None)
    b.first = m["body"]

    # --- 1. Solar Parking Pay Station Kiosk (left side, x = -0.45) ---
    KX = -0.45
    b.box((KX, 0.04, 0.0), (0.48, 0.08, 0.42), m["trim"])          # bolted base flange
    b.box((KX, 0.42, 0.0), (0.20, 0.72, 0.18), m["body"])          # pedestal post
    b.box((KX, 1.18, 0.0), (0.40, 0.86, 0.34), m["body"])          # pay station cabinet
    b.box((KX, 1.32, 0.18), (0.24, 0.18, 0.04), m["screen"])       # glowing LCD screen
    b.box((KX, 1.06, 0.18), (0.22, 0.16, 0.04), m["trim"])         # keypad panel
    b.box((KX + 0.11, 1.18, 0.18), (0.08, 0.06, 0.04), m["card_yellow"])  # tap/card reader
    b.box((KX, 1.54, 0.18), (0.34, 0.10, 0.04), m["sign_panel"])   # blank "PAY HERE" header
    # Top solar mast seated cleanly into the underside of the tilted photovoltaic panel (top 2.12 inside 2.097..2.157!)
    b.box((KX, 1.86, -0.04), (0.08, 0.52, 0.08), m["trim"])
    b.slab([(KX - 0.24, -0.22), (KX + 0.24, -0.22), (KX + 0.24, 0.18), (KX - 0.24, 0.18)],
           2.02, 2.24, m["solar"],
           bottom_y=[2.16, 2.16, 2.02, 2.02], top_y=[2.22, 2.22, 2.08, 2.08])

    # --- 2. Slim Plate-Reader Camera Pole Beside Kiosk (right side, x = +0.55, height 3.2 m!) ---
    PX = 0.55
    b.box((PX, 0.04, 0.0), (0.26, 0.08, 0.26), m["trim"])
    b.box((PX, 1.62, 0.0), (0.09, 3.20, 0.09), m["body"])
    # Short angled arm + white 2030 ALPR license-plate-reader camera housing + dark lens hood!
    b.beam((PX, 3.02, 0.0), (PX, 3.12, 0.34), 0.06, 0.06, m["trim"])
    b.box((PX, 3.06, 0.42), (0.20, 0.16, 0.32), m["camera_white"])
    b.box((PX, 3.04, 0.59), (0.14, 0.10, 0.04), m["lens"])

    notes = (
        "Oxgate Street Kit: 2030 Solar Parking Pay Station & Plate-Reader Pole (`kit_parking_paystation`, "
        "~1.5 x 0.9 x 3.2 m, +Z street face, ONE SEEN PART, NO COLLIDER, <= 400 tris). Solar-powered "
        "kiosk with LCD screen, keypad, card slot, blank `sign_panel` header & tilted solar panel, plus "
        "adjacent 3.2 m slim pole with angled plate-reader camera."
    )
    record = oc.export("kit_parking_paystation", [b.seen], notes=notes)
    oc.preview("kit_parking_paystation", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 1.4, 0.0)))


if __name__ == "__main__":
    build()
