"""Trailhead Lot Kit (1/10, <= 1500 tris, collider: posts & back wall):
Three-sided timber trailhead information kiosk (`kit_trailhead_kiosk`).

About 2.4 m wide, 1.2 m deep (with shallow gabled roof overhang to ~2.5 x 1.44 m), and 3.0 m high.
Origin on ground at middle, +Z front. Under the roof's front shade: a blank 1.60 x 1.00 m map
board (`sign_panel`), a weatherproof trail-leaflet box beside it, and a blank 1.80 x 0.30 m name
panel (`sign_panel`) on the roof's front edge. No text, brand, or logo anywhere.

Run with:  python3 art/build.py kit_trailhead_kiosk
Writes mods/base/models/kit_trailhead_kiosk.glb and art/data/kit_trailhead_kiosk.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "timber": "#6d4e35",       # weathered cedar posts & framing
    "timber_dark": "#4c3523",  # trim, header beams, frames, knee braces
    "plank": "#846244",        # tongue-and-groove cedar back/side siding
    "roof": "#354a3e",         # forest-green standing-seam metal roof
    "roof_rib": "#28392f",     # raised standing-seam ribs & ridge cap
    "concrete": "#9a9891",     # precast post pier footings
    "steel": "#343a40",        # dark bronze/steel map case & leaflet hardware
    "paper": "#ebe5d6",        # blank trail brochures inside leaflet box
    "sign_panel": "#f2ece0",   # blank map board (1.6 x 1.0 m) & name panel (1.8 x 0.3 m)
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.45 if role in ("roof", "steel") else 0.88)
         for role, c in COLOURS.items()}
    b = Build("kit_trailhead_kiosk", solid_name="solid-colonly")
    b.first = m["timber"]

    # --- 1. Four timber corner posts on concrete pier footings (2.26 x 1.06 m frame) ---
    PX = 1.06
    ZB = -0.46
    ZF = 0.44
    POST_H = 2.46
    for sx in (-1, 1):
        for z in (ZB, ZF):
            x = sx * PX
            b.box((x, 0.08, z), (0.20, 0.16, 0.20), m["concrete"])
            b.box((x, 0.16 + (POST_H - 0.16) / 2, z), (0.14, POST_H - 0.16, 0.14), m["timber"], solid=True)

    # --- 2. Back wall & two three-sided timber side wing walls (open +Z front bay) ---
    # Back wall spanning between rear posts (y = 0.18 .. 2.38, solid collider).
    b.box((0.0, 1.28, ZB), (2.06, 2.20, 0.10), m["plank"], solid=True)
    # Rear vertical timber battens so the trail-facing back reads as framed park-service woodwork.
    for bx in (-0.54, 0.0, 0.54):
        b.box((bx, 1.28, ZB - 0.05), (0.06, 2.06, 0.04), m["timber_dark"])
    # Horizontal timber sill, mid-ledge, and top header on back wall.
    b.box((0.0, 0.22, ZB), (2.12, 0.10, 0.14), m["timber_dark"])
    b.box((0.0, 2.36, ZB), (2.26, 0.14, 0.16), m["timber_dark"])
    # Reading / water-bottle ledge across back wall beneath map board.
    b.box((0.0, 0.88, ZB + 0.11), (1.98, 0.06, 0.16), m["timber"])

    # Two side wing walls (closing -X and +X between rear & front posts for a three-sided kiosk).
    for sx in (-1, 1):
        x = sx * PX
        b.box((x, 1.28, (ZB + ZF) / 2), (0.08, 2.16, ZF - ZB - 0.10), m["plank"], solid=True)
        b.box((x, 0.22, (ZB + ZF) / 2), (0.12, 0.10, ZF - ZB - 0.04), m["timber_dark"])
        b.box((x, 2.36, (ZB + ZF) / 2), (0.16, 0.14, ZF - ZB + 0.14), m["timber_dark"])

    # Front top header beam & timber knee braces framing the open front entrance (clear headroom 2.28 m).
    b.box((0.0, 2.38, ZF), (2.26, 0.14, 0.16), m["timber_dark"])
    for sx in (-1, 1):
        b.beam((sx * (PX - 0.04), 2.02, ZF), (sx * (PX - 0.34), 2.36, ZF), 0.08, 0.08, m["timber_dark"])

    # --- 3. Blank Map Board (EXACT 1.60 x 1.00 m) under roof shade on +Z face of back wall ---
    MX = -0.15
    MY = 1.48
    MZ = ZB + 0.09
    # Dark steel weatherproof case frame surrounding the 1.60 x 1.00 m map board.
    b.box((MX, MY, MZ - 0.01), (1.70, 1.10, 0.05), m["steel"])
    # Blank map display panel: strictly 1.60 m wide x 1.00 m tall, proud of frame for clean reading.
    b.box((MX, MY, MZ + 0.01), (1.60, 1.00, 0.04), m["sign_panel"])
    # Protective top drip visor bar over the map case.
    b.box((MX, MY + 0.56, MZ + 0.04), (1.72, 0.04, 0.10), m["steel"])

    # --- 4. Small Weatherproof Trail Leaflet Box beside the map board (right side, x = +0.83) ---
    LX = 0.83
    LY = 1.32
    LZ = ZB + 0.13
    b.box((LX, LY, LZ), (0.24, 0.34, 0.12), m["timber_dark"])      # outer cedar box
    b.box((LX, LY - 0.02, LZ + 0.04), (0.18, 0.24, 0.06), m["paper"])  # stack of blank trail maps
    b.box((LX, LY - 0.11, LZ + 0.06), (0.24, 0.10, 0.04), m["steel"])  # front retaining lip
    # Sloped rain-shedding hinged lid on top of leaflet box.
    b.slab([(LX - 0.14, LZ - 0.07), (LX + 0.14, LZ - 0.07),
            (LX + 0.14, LZ + 0.09), (LX - 0.14, LZ + 0.09)],
           LY + 0.16, LY + 0.24, m["steel"],
           bottom_y=[LY + 0.20, LY + 0.20, LY + 0.16, LY + 0.16],
           top_y=[LY + 0.24, LY + 0.24, LY + 0.20, LY + 0.20])

    # --- 5. Shallow Gabled Roof (ridge along X, eaves y = 2.44, ridge y = 2.98, 2.52 x 1.44 m) ---
    RW = 2.52
    RD = 1.44
    EAVE_Y = 2.44
    RISE = 0.54
    # Gable timber infill body (ridge along X) + standing-seam metal roof deck slabs.
    b.gable((0.0, EAVE_Y, 0.0), (2.28, 1.06), RISE - 0.04, m["timber"], ridge="x", ends=m["plank"], solid=False)
    # Front (+Z) and back (-Z) overhanging roof slope slabs (thickness 0.06 m).
    b.slab([(-RW / 2, 0.0), (RW / 2, 0.0), (RW / 2, RD / 2), (-RW / 2, RD / 2)],
           EAVE_Y - 0.02, EAVE_Y + RISE + 0.04, m["roof"],
           bottom_y=[EAVE_Y + RISE - 0.02, EAVE_Y + RISE - 0.02, EAVE_Y - 0.02, EAVE_Y - 0.02],
           top_y=[EAVE_Y + RISE + 0.04, EAVE_Y + RISE + 0.04, EAVE_Y + 0.04, EAVE_Y + 0.04])
    b.slab([(-RW / 2, -RD / 2), (RW / 2, -RD / 2), (RW / 2, 0.0), (-RW / 2, 0.0)],
           EAVE_Y - 0.02, EAVE_Y + RISE + 0.04, m["roof"],
           bottom_y=[EAVE_Y - 0.02, EAVE_Y - 0.02, EAVE_Y + RISE - 0.02, EAVE_Y + RISE - 0.02],
           top_y=[EAVE_Y + 0.04, EAVE_Y + 0.04, EAVE_Y + RISE + 0.04, EAVE_Y + RISE + 0.04])
    # Standing-seam ribs across both roof slopes (every 0.48 m) + ridge cap.
    for x in (-1.20, -0.72, -0.24, 0.24, 0.72, 1.20):
        b.beam((x, EAVE_Y + RISE + 0.05, 0.0), (x, EAVE_Y + 0.05, RD / 2 - 0.02), 0.036, 0.036, m["roof_rib"])
        b.beam((x, EAVE_Y + RISE + 0.05, 0.0), (x, EAVE_Y + 0.05, -RD / 2 + 0.02), 0.036, 0.036, m["roof_rib"])
    b.box((0.0, EAVE_Y + RISE + 0.06, 0.0), (RW + 0.04, 0.05, 0.12), m["roof_rib"])

    # --- 6. Blank Name Panel (EXACT 1.80 x 0.30 m) on the roof's front edge (+Z fascia) ---
    # Timber fascia backing board along front eave + blank 1.80 x 0.30 m sign_panel centered at y = 2.45.
    b.box((0.0, 2.44, RD / 2 - 0.02), (RW - 0.04, 0.12, 0.05), m["timber_dark"])
    b.box((0.0, 2.45, RD / 2 + 0.02), (1.88, 0.36, 0.05), m["timber_dark"])
    b.box((0.0, 2.45, RD / 2 + 0.04), (1.80, 0.30, 0.04), m["sign_panel"])

    notes = (
        "Trailhead Lot Kit (1/10): Three-sided cedar trailhead kiosk (`kit_trailhead_kiosk`, "
        "~2.52 x 1.50 x 3.06 m, +Z front, <= 1500 tris, collider on posts & walls). Shallow "
        "standing-seam gable roof shading a blank 1.60 x 1.00 m map board (`sign_panel`), "
        "weatherproof leaflet box beside it, and a blank 1.80 x 0.30 m name panel (`sign_panel`) "
        "on the front eave."
    )
    record = oc.export("kit_trailhead_kiosk", [b.seen, b.solid], notes=notes)
    oc.preview("kit_trailhead_kiosk", record["size_m"],
               shots=(("front", -24, 12), ("back", 208, 16)),
               middle=bl((0.0, 1.45, 0.0)))


if __name__ == "__main__":
    build()
