"""Midwest Edge Landmark: Oxgate Drive-In Picture House (`oxgate_drive_in`, still open: 24 x 12 m
braced screen tower with billboard back face, walkable central concession & projection hut,
mid-century ticket booth & dual-lane canopy gate, and inner fan speaker posts).

Run with:  python3 art/build.py oxgate_drive_in
Writes mods/base/models/oxgate_drive_in.glb and art/data/oxgate_drive_in.json.

Built to stand on gravel or grass at any rotation angle (zero on ground at middle of viewing field;
foundations extend to -0.25 m; screen faces +Z South).
Fan Ramp Geometry (for the builder to paint gravel ramps on the site — a fan, not rows):
  * Fan apex: (0.0, -34.0) (screen center)
  * Fan sweep: +/-38 deg (76 deg total fan centered on +Z)
  * 6 concentric curved parking ramps at radii R = 24, 34, 44, 54, 64, 74 m (10.0 m radial pitch;
    omit center arc at R = 47..57 m, |theta| < 12 deg around the 14 x 9 m concession hut at (0, +18))
  * Speaker-post angular pitch: 10 deg along each arc (inner arc R = 24 m modeled with vintage posts).

Solid collider: `solid-colonly`.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "screen_white": "#f2f0ea",
    "screen_frame": "#b83a32",
    "billboard_teal": "#396e75",
    "cream": "#e8e0cf",
    "steel": "#4c535a",
    "steel_galv": "#8f979e",
    "cmu_tan": "#c9c0b1",
    "aqua_trim": "#498f8c",
    "roof": "#494d52",
    "concrete": "#9a9791",
    "glass": "#28414f",
    "sign_panel": "#efe9dc",
    "counter": "#d6cfc2",
    "wood_oak": "#8c603c",
    "safety_yellow": "#dba82a",
    "door": "#3d444b",
    "lamp_warm": "#f5e3ba",
}

FLOOR_Y = 0.06


def build():
    oc.reset()
    shiny = ("glass", "lamp_warm", "steel_galv")
    m = {role: oc.mat(role, c, rough=0.25 if role in shiny else 0.87) for role, c in COLOURS.items()}
    b = Build("oxgate_drive_in")
    b.first = m["screen_white"]

    # --- 1. Monumental 24.0 x 12.0 m Drive-In Screen Tower (z = -34.00, faces +Z, billboard back -Z!) ---
    SZ = -34.00
    SC_W, SC_H = 24.00, 12.00
    SC_Y0 = 4.60                  # Bottom of screen above braced tower legs (top at 16.60 m!)
    SC_Y1 = SC_Y0 + SC_H
    SC_YM = (SC_Y0 + SC_Y1) / 2.0

    # Main white projection screen box (24.0 x 12.0 x 0.90 m) + retro crimson screen border
    b.box((0.0, SC_YM, SZ), (SC_W, SC_H, 0.86), m["billboard_teal"], solid=True)
    b.box((0.0, SC_YM, SZ + 0.45), (SC_W - 0.60, SC_H - 0.60, 0.06), m["screen_white"])
    # Crimson border frame on projection face (+Z)
    b.box((0.0, SC_Y1 - 0.16, SZ + 0.48), (SC_W + 0.20, 0.36, 0.14), m["screen_frame"])
    b.box((0.0, SC_Y0 + 0.16, SZ + 0.48), (SC_W + 0.20, 0.36, 0.14), m["screen_frame"])
    for sx in (-1, 1):
        b.box((sx * (SC_W / 2.0 - 0.16), SC_YM, SZ + 0.48), (0.36, SC_H, 0.14), m["screen_frame"])
    # Back Billboard Face (-Z road-facing side): huge 100% UNOBSTRUCTED blank `sign_panel` (18.4 x 5.2 m, y = 9.8..15.0 m)!
    b.box((0.0, 12.40, SZ - 0.47), (18.40, 5.20, 0.10), m["sign_panel"])
    b.box((0.0, SC_Y1 - 0.22, SZ - 0.48), (SC_W + 0.24, 0.44, 0.14), m["cream"])
    b.box((0.0, SC_Y0 + 0.22, SZ - 0.48), (SC_W + 0.24, 0.44, 0.14), m["cream"])

    # Heavy Cross-Braced Steel A-Frame Support Tower (6 columns + diagonal kicker struts tucked cleanly below y = 9.0 m!)
    col_xs = (-11.2, -6.7, -2.2, 2.2, 6.7, 11.2)
    for cx in col_xs:
        # Concrete pier footing (-0.25 .. +0.45 m)
        b.box((cx, 0.10, SZ), (0.85, 0.70, 0.95), m["concrete"], solid=True)
        b.box((cx, 0.10, SZ - 4.80), (0.85, 0.70, 0.95), m["concrete"], solid=True)
        # Main vertical steel H-column inside tower plane (0.0 .. 16.4 m)
        b.box((cx, 8.20, SZ), (0.36, 16.40, 0.36), m["steel"], solid=True)
        # Rear angled steel A-frame kicker strut bracing cleanly to lower girder (y = 0.4..8.4 -> never crosses billboard!)
        for seg in range(6):
            u = (seg + 0.5) / 6.0
            sy = 0.40 + u * 8.00
            sz = (SZ - 4.80) + u * 4.50
            b.box((cx, sy, sz), (0.24, 1.48, 0.85), m["steel"])
        # Horizontal tie beams at y = 2.4 & y = 4.6 m
        b.box((cx, 2.40, SZ - 2.00), (0.20, 0.22, 4.00), m["steel"])
    # Transverse X-bracing chords across the front tower legs
    b.box((0.0, 2.30, SZ), (22.60, 0.24, 0.24), m["steel"])
    b.box((0.0, 4.50, SZ), (22.60, 0.28, 0.28), m["steel"])

    # --- 2. Walkable Central Concession & Projection Hut (x = 0.0, z = +18.00, 14.0 x 9.0 m) ---
    HZ = 18.00
    HW, HD, HH = 14.00, 9.00, 3.60
    b.box((0.0, (FLOOR_Y - 0.25) / 2.0, HZ), (HW, FLOOR_Y + 0.25, HD), m["concrete"], solid=True)
    # West & East Walls with OPEN 2.00 x 2.30 m snack-bar entrances!
    b.wall("z", -HW / 2.0 + 0.16, HZ - HD / 2.0, HZ + HD / 2.0, HH, m["cmu_tan"],
           gaps=[(HZ, 2.00, FLOOR_Y, FLOOR_Y + 2.30)], thick=0.32, bottom=FLOOR_Y)
    b.wall("z", HW / 2.0 - 0.16, HZ - HD / 2.0, HZ + HD / 2.0, HH, m["cmu_tan"],
           gaps=[(HZ, 2.00, FLOOR_Y, FLOOR_Y + 2.30)], thick=0.32, bottom=FLOOR_Y)
    b.wall("x", HZ - HD / 2.0 + 0.16, -HW / 2.0 + 0.32, HW / 2.0 - 0.32, HH, m["cmu_tan"], thick=0.32, bottom=FLOOR_Y)
    b.wall("x", HZ + HD / 2.0 - 0.16, -HW / 2.0 + 0.32, HW / 2.0 - 0.32, HH, m["cmu_tan"], thick=0.32, bottom=FLOOR_Y)
    # Flat overhang roof + retro aqua fascia + blank snack-bar `sign_panel`
    b.box((0.0, HH + 0.16, HZ), (HW + 1.40, 0.32, HD + 1.40), m["roof"], solid=True)
    b.box((0.0, HH + 0.12, HZ + HD / 2.0 + 0.74), (HW + 1.44, 0.44, 0.08), m["aqua_trim"])
    b.box((0.0, HH + 0.12, HZ - HD / 2.0 - 0.74), (HW + 1.44, 0.44, 0.08), m["aqua_trim"])
    b.box((0.0, HH + 0.62, HZ + HD / 2.0 + 0.66), (7.60, 0.70, 0.10), m["sign_panel"])
    # Raised Projection Booth Penthouse on North (-Z) edge aimed straight at the 24 x 12 m screen!
    b.box((0.0, HH + 0.90, HZ - 1.60), (5.20, 1.30, 3.40), m["cmu_tan"], solid=True)
    b.box((0.0, HH + 1.62, HZ - 1.60), (5.60, 0.20, 3.80), m["roof"], solid=True)
    for px in (-1.2, 0.0, 1.2):
        b.box((px, HH + 0.98, HZ - 3.33), (0.65, 0.55, 0.08), m["glass"])  # Twin projector portholes!
    # Interior Snack Bar Counter along North wall (z = HZ - 2.40 -> clear 4.5 m cross-hall W<->E!)
    b.box((0.0, FLOOR_Y + 0.50, HZ - 2.40), (8.40, 1.00, 0.95), m["aqua_trim"], solid=True)
    b.box((0.0, FLOOR_Y + 1.03, HZ - 2.40), (8.56, 0.06, 1.08), m["counter"])
    b.box((0.0, HH - 0.16, HZ), (6.00, 0.08, 3.00), m["lamp_warm"])

    # --- 3. Mid-Century Ticket Booth & Dual-Lane Entry Canopy Gate (x = +16.0, z = +42.0) ---
    GX, GZ = 16.00, 42.00
    # Concrete booth island (2.60 x 5.20 m) flanked by TWO clear 4.40 m drive-in entry lanes!
    b.box((GX, 0.08, GZ), (2.60, 0.16, 5.20), m["concrete"], solid=True)
    b.box((GX, 1.38, GZ), (2.00, 2.50, 3.60), m["aqua_trim"], solid=True)
    b.box((GX, 1.72, GZ), (2.08, 1.15, 2.80), m["glass"])
    # Outer canopy steel piers (at GX +/- 6.20 -> clear 4.70 m drive lane on BOTH sides of booth!)
    for sx in (-1, 1):
        b.box((GX + sx * 6.20, 2.25, GZ), (0.42, 4.50, 0.55), m["steel"], solid=True)
        b.box((GX + sx * 6.20, 0.50, GZ + 0.50), (0.20, 1.00, 0.20), m["safety_yellow"], solid=True)
    # Swept mid-century butterfly entry canopy (y = 4.50 m clear overhead!) + BLANK Marquee `sign_panel`!
    b.box((GX, 4.68, GZ), (14.40, 0.36, 4.60), m["cream"], solid=True)
    b.box((GX, 4.68, GZ + 2.34), (14.44, 0.44, 0.08), m["screen_frame"])
    b.box((GX, 5.45, GZ + 2.26), (10.40, 1.15, 0.14), m["sign_panel"])

    # --- 4. Inner Fan Arc Vintage Speaker Posts (R = 24 m from screen (0,-34), +/-10, 22, 34 deg) ---
    for deg in (-34, -22, -10, 10, 22, 34):
        rad = math.radians(deg)
        px = 24.0 * math.sin(rad)
        pz = SZ + 24.0 * math.cos(rad)
        b.box((px, 0.58, pz), (0.09, 1.16, 0.09), m["steel_galv"], solid=True)
        b.box((px, 1.12, pz), (0.44, 0.18, 0.16), m["steel"])

    notes = (
        "Midwest Edge Landmark: Oxgate Drive-In Picture House (`oxgate_drive_in`, zero on ground at "
        "field middle, built for gravel at any angle). Monumental 24.0 x 12.0 m matte-white projection "
        "screen tower (top 16.60 m, crimson frame, cross-braced steel A-frame struts, back billboard face "
        "with 18.4 x 5.4 m blank `sign_panel` at z = -34.0), walkable 14.0 x 9.0 m central Concession & "
        "Projection Hut (z = +18.0, twin open 2.00 x 2.30 m entries, snack counter, raised twin-porthole "
        "projection booth), and SE Mid-Century Ticket Booth Gate (x = +16.0, z = +42.0, dual 4.70 x 4.50 m "
        "Borg 220 clear entry lanes under butterfly canopy & 10.4 x 1.15 m blank marquee `sign_panel`). "
        "Builder fan paint spec: apex (0,-34), sweep +/-38 deg (76 deg), 6 curved ramps at R = 24, 34, "
        "44, 54, 64, 74 m (10 m radial pitch, 10 deg speaker spacing; inner R = 24 m posts modeled). "
        "Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_drive_in", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_drive_in", record["size_m"], shots=(("front", 34, 22), ("back", 214, 22)), middle=bl((2.0, 5.5, 4.0)))


if __name__ == "__main__":
    build()
