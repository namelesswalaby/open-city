"""Branches Public Places — Roof Forest & Pond (34/36, <= 1500 tris, ONE SEEN PART):
Roof wind-gate warning post with chime set & blank sign plate (`kit_wind_chime_post`).

2.40 m weathered cedar timber post anchored in a precast concrete collar and dark-steel
base shoe, with a knee-braced gallows arm suspending a five-tube graduated brass & bronze
tubular wind chime set (with central wooden clapper & Branches-green wind sail) and an
eye-level framed blank warning sign plate (`sign_panel`) facing +Z.
Origin on ground at middle, +Z visitor front. Every member >= 3 cm. No text, brand, or logo.

Run with:  python3 art/build.py kit_wind_chime_post
Writes mods/base/models/kit_wind_chime_post.glb and art/data/kit_wind_chime_post.json.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "cedar": "#7d593a",           # main 2.4 m timber post, gallows arm & chime crown
    "cedar_dark": "#5c4028",      # knee brace & clapper disc
    "concrete": "#8e8c84",        # ground anchor collar block
    "steel": "#343b42",           # post base shoe, sign mount & hanger stems
    "branches_green": "#254a43",  # sign backing frame & lower wind sail paddle
    "brass": "#bd944c",           # post cap, sign trim & bright chime tubes
    "bronze": "#916d3e",          # alternating deeper bronze chime tubes
    "sign_panel": "#f2ece0",      # blank eye-level wind-gate warning sign plate
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.30 if role in ("brass", "bronze") else (0.36 if role == "sign_panel" else (0.48 if role == "steel" else 0.86)))
         for role, c in COLOURS.items()}
    b = Build("kit_wind_chime_post", solid_name=None)
    b.first = m["cedar"]

    # --- 1. Precast Footer, Steel Base Shoe & 2.40 m Cedar Post (centered at x = -0.16) ---
    PX = -0.16
    b.box((PX, 0.06, 0.0), (0.34, 0.12, 0.34), m["concrete"])         # concrete base collar
    b.box((PX, 0.17, 0.0), (0.20, 0.14, 0.20), m["steel"])            # galvanized/dark base shoe
    b.box((PX, 1.24, 0.0), (0.16, 2.28, 0.16), m["cedar"])            # 2.40 m cedar timber post
    b.box((PX, 2.40, 0.0), (0.20, 0.04, 0.20), m["brass"])            # beveled brass weather cap

    # --- 2. Cantilevered Gallows Arm & Five-Tube Brass/Bronze Wind Chime Set ---
    # Timber arm extending +X from post top + angled 45-deg knee brace.
    b.box((PX + 0.38, 2.22, 0.0), (0.76, 0.10, 0.10), m["cedar"])
    b.beam((PX + 0.06, 1.84, 0.0), (PX + 0.42, 2.20, 0.0), 0.08, 0.08, m["cedar_dark"])
    # Hanger stem & circular wooden chime crown disc at (CX, 2.02, 0.0).
    CX = PX + 0.58
    b.box((CX, 2.11, 0.0), (0.036, 0.18, 0.036), m["steel"])
    b.seen.disc(bl((CX, 2.01, 0.0)), 0.15, 0.045, m["cedar"], axis="z", sides=8)
    b.seen.disc(bl((CX, 2.035, 0.0)), 0.11, 0.032, m["brass"], axis="z", sides=8)
    # Five graduated metal chime tubes (>= 4.2 cm diameter) hung around the crown perimeter.
    tube_lens = (0.44, 0.50, 0.56, 0.62, 0.68)
    for i, tlen in enumerate(tube_lens):
        ang = math.tau * i / 5.0 + 0.35
        tx = CX + math.cos(ang) * 0.105
        tz = math.sin(ang) * 0.105
        tmat = m["brass"] if i % 2 == 0 else m["bronze"]
        # Short hanger cord/rod connecting crown down to tube top (3.2 cm).
        b.box((tx, 1.94, tz), (0.030, 0.11, 0.030), m["steel"])
        # Graduated cylindrical chime pipe.
        b.seen.disc(bl((tx, 1.90 - tlen * 0.5, tz)), 0.022, tlen, tmat, axis="z", sides=6)
    # Central suspension rod, wooden striker clapper disc & weighted Branches-green wind sail.
    b.box((CX, 1.48, 0.0), (0.030, 1.02, 0.030), m["steel"])
    b.seen.disc(bl((CX, 1.56, 0.0)), 0.068, 0.036, m["cedar_dark"], axis="z", sides=8)
    b.box((CX, 1.04, 0.0), (0.14, 0.22, 0.034), m["branches_green"])
    b.box((CX, 1.04, 0.0), (0.16, 0.036, 0.038), m["brass"])          # weighted sail trim

    # --- 3. Eye-Level Blank Wind-Gate Warning Sign Plate (facing +Z visitor front) ---
    b.box((PX, 1.44, 0.10), (0.50, 0.38, 0.040), m["branches_green"]) # framed backing plate
    b.box((PX, 1.44, 0.112), (0.52, 0.40, 0.032), m["brass"])         # brass border lip
    b.box((PX, 1.44, 0.120), (0.44, 0.32, 0.032), m["sign_panel"])    # blank face (no words)

    notes = (
        "Branches Roof Forest & Pond (34/36): Wind-gate warning post (`kit_wind_chime_post`, "
        "~1.02 x 0.34 x 2.42 m, +Z visitor front, <= 1500 tris). 2.40 m weathered cedar post "
        "with concrete collar, steel base shoe, knee-braced gallows arm suspending a five-tube "
        "brass & bronze wind chime set with clapper and green wind sail, plus eye-level blank sign plate."
    )
    record = oc.export("kit_wind_chime_post", [b.seen], notes=notes)
    oc.preview("kit_wind_chime_post", record["size_m"],
               shots=(("front", 28, 12), ("back", 208, 12)),
               middle=bl((0.05, 1.25, 0.0)))


if __name__ == "__main__":
    build()
