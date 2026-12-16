"""Oxgate Industrial Works Gate & Time Office (`oxgate_works_gate`).

One shared model for BOTH the Beepis Cereal Works (`tools/plan_oxgate_works.py` label `gate`,
59 x 49 m) AND the Beepis Glass & Bottling Works on Second Street (`tools/plan_oxgate_flats.py`
label `gate`, 30 x 39 m). Built compact at `24.0 x 14.0 m` so it fits comfortably inside both lots.

Features: small brick time office with walkable lobby and round analog works clock on its front
gable, covered steel canopy sheltering four full-height stainless-steel shift turnstiles, a
security pedestal with red-and-white lifting vehicle barrier arm across the adjacent 6.2 m works
lane (separate named movable part `boom` with child `boom-colonly` collider that raises with it),
and a shift notice board (`sign_panel`).

Run with:  python3 art/build.py oxgate_works_gate
Writes mods/base/models/oxgate_works_gate.glb and art/data/oxgate_works_gate.json.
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
    "brick": "#8c4438",
    "brick_dark": "#683228",
    "limestone": "#cdc7b8",
    "concrete": "#a4a097",
    "roof": "#3b4045",
    "steel": "#485058",
    "steel_light": "#a8b0b8",
    "steel_dark": "#2b3035",
    "glass": "#283d4d",
    "clock_face": "#f2eee4",
    "clock_hand": "#1e2022",
    "yellow": "#d4a428",
    "red": "#b8322c",
    "white": "#f0eee8",
    "door": "#424a52",
    "sign_panel": "#efeae0",
    "counter": "#7a5838",
}

FY = 0.08


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.32 if role in ("glass", "steel_light") else 0.90) for role, c in COLOURS.items()}
    b = Build("oxgate_works_gate")
    b.first = m["brick"]

    # Concrete apron pad under time office + pedestrian turnstile lane (x = -12.0..+3.5, z = -6.0..+6.0)
    b.box((-4.25, (FY - 0.40) / 2.0, 0.0), (15.5, FY + 0.40, 12.0), m["concrete"], solid=True)

    # --- 1. Small Brick Time Office (x = -11.4..-3.4, z = -3.4..+3.4, height 3.85 m + parapet/clock gable) ---
    OX0, OX1 = -11.40, -3.40
    OZ0, OZ1 = -3.40, 3.40
    OCX, OCZ = (OX0 + OX1) / 2.0, 0.0
    T = 0.30
    H = 3.85
    # Walkable walls: OPEN door facing turnstile walkway (+X) and big time-clerk window facing +Z & +X
    b.wall("x", OZ1 - T / 2.0, OX0, OX1, H, m["brick"],
           gaps=[(OCX - 1.5, 2.20, 1.00, 2.55), (OCX + 1.6, 1.40, FY, FY + 2.25)], thick=T, bottom=FY)
    b.box((OCX - 1.5, 1.775, OZ1 - T / 2.0), (2.20, 1.55, 0.06), m["glass"])
    b.hit((OCX - 1.5, 1.775, OZ1 - T / 2.0), (2.20, 1.55, 0.16))
    b.box((OCX - 1.5, 0.94, OZ1 + 0.05), (2.40, 0.14, 0.18), m["limestone"])
    b.box((OCX - 1.5, 2.62, OZ1 + 0.05), (2.42, 0.16, 0.18), m["limestone"])
    # Back (-Z) and West (-X) walls
    b.wall("x", OZ0 + T / 2.0, OX0, OX1, H, m["brick"],
           gaps=[(OCX, 2.60, 1.10, 2.50)], thick=T, bottom=FY)
    b.box((OCX, 1.80, OZ0 + T / 2.0), (2.60, 1.40, 0.06), m["glass"])
    b.hit((OCX, 1.80, OZ0 + T / 2.0), (2.60, 1.40, 0.16))
    b.box((OX0 + T / 2.0, (FY + H) / 2.0, OCZ), (T, H - FY, OZ1 - OZ0), m["brick"], solid=True)
    # East wall (+X) facing turnstiles: big guard observation window
    b.wall("z", OX1 - T / 2.0, OZ0, OZ1, H, m["brick"],
           gaps=[(0.0, 3.60, 1.00, 2.55)], thick=T, bottom=FY)
    b.box((OX1 - T / 2.0, 1.775, 0.0), (0.06, 1.55, 3.60), m["glass"])
    b.hit((OX1 - T / 2.0, 1.775, 0.0), (0.16, 1.55, 3.60))
    # Inside timekeeper counter & punch-card rack
    b.box((OX1 - 1.10, FY + 0.52, -0.50), (1.10, 1.04, 3.80), m["counter"], solid=True)
    # Flat roof + stepped front brick clock gable (y = 3.85..5.75 m)!
    b.box((OCX, H + 0.15, OCZ), (8.20, 0.30, 7.00), m["roof"], solid=True)
    b.box((OCX, H + 0.45, OZ1 - 0.18), (8.20, 0.55, 0.36), m["brick_dark"])
    b.box((OCX, H + 0.78, OZ1 - 0.18), (8.40, 0.14, 0.44), m["limestone"])
    # Raised brick clock pediment (x = -9.1..-5.7, y = 4.4..5.9)
    b.box((OCX, 5.15, OZ1 - 0.18), (3.40, 1.50, 0.42), m["brick"], solid=True)
    b.box((OCX, 5.96, OZ1 - 0.18), (3.64, 0.16, 0.50), m["limestone"])
    # Prominent round analog works clock on front face (+Z = +3.45)!
    CK_Y, CK_Z = 5.05, OZ1 + 0.08
    b.seen.disc((OCX, -CK_Z, CK_Y), 0.68, 0.14, m["steel_dark"], axis="y", sides=16)
    b.seen.disc((OCX, -(CK_Z + 0.06), CK_Y), 0.56, 0.06, m["clock_face"], axis="y", sides=16)
    # Clock hands set to 6:55 (just before the 7 o'clock morning shift!)
    b.beam((OCX, CK_Y, CK_Z + 0.10), (OCX, CK_Y - 0.34, CK_Z + 0.10), 0.05, 0.05, m["clock_hand"])
    b.beam((OCX, CK_Y, CK_Z + 0.10), (OCX - 0.24, CK_Y + 0.38, CK_Z + 0.10), 0.04, 0.04, m["clock_hand"])

    # --- 2. Steel Pedestrian Shift Canopy & Four Full-Height Turnstiles (x = -3.4..+3.4) ---
    # Canopy spans x = -3.4..+3.6, z = -3.6..+3.6, y = 3.45 m
    b.box((0.10, 3.50, 0.0), (7.20, 0.28, 7.20), m["steel_dark"], solid=True)
    b.box((0.10, 3.68, 0.0), (7.40, 0.12, 7.40), m["steel"])
    for px in (3.20,):
        for pz in (-3.20, 3.20):
            b.box((px, 1.75, pz), (0.24, 3.50, 0.24), m["steel"], solid=True)
    # Four stainless-steel shift turnstile booths along z = 0.0 (closed at BOTH ends so nobody can walk around!)
    for tx in (-2.25, -0.75, 0.75, 2.25):
        b.box((tx, 2.28, 0.0), (1.35, 0.24, 1.35), m["steel"])
        b.box((tx - 0.56, 1.15, 0.0), (0.12, 2.20, 0.12), m["steel_light"], solid=True)
        b.box((tx + 0.56, 1.15, 0.0), (0.12, 2.20, 0.12), m["steel_light"], solid=True)
        b.box((tx, 1.15, 0.0), (0.10, 2.20, 0.10), m["steel_light"])
        for ry in (0.65, 1.15, 1.65):
            b.box((tx, ry, 0.0), (0.96, 0.05, 0.05), m["steel_light"])
            b.box((tx, ry, 0.0), (0.05, 0.05, 0.96), m["steel_light"])
    # Solid steel barrier fencing closing BOTH ends of the turnstile row (West to office wall -3.40; East to barrier pedestal +4.20!)
    b.box((-3.10, 1.15, 0.0), (0.62, 2.20, 0.12), m["steel_dark"], solid=True)
    b.box((3.50, 1.15, 0.0), (1.42, 2.20, 0.12), m["steel_dark"], solid=True)
    b.box((4.20, 1.15, 0.70), (0.12, 2.20, 1.44), m["steel_dark"], solid=True)

    # --- 3. Lifting Vehicle Barrier Across Adjacent 6.2 m Works Lane (x = +3.5..+11.5) ---
    # Yellow guard pedestal island at x = +4.2, z = +1.4
    b.box((4.20, 0.12, 1.40), (1.10, 0.24, 2.60), m["concrete"], solid=True)
    b.box((4.20, 0.78, 1.40), (0.48, 1.15, 0.48), m["yellow"], solid=True)
    b.box((4.20, 1.42, 1.40), (0.54, 0.16, 0.54), m["steel_dark"])
    # Separate named part `boom` with pivot AT THE POST (4.20, 1.12, 1.40) + child `boom-colonly` collider so it blocks foot bypass when closed & raises with the boom!
    boom_origin = bl((4.20, 1.12, 1.40))
    boom = oc.Part("boom", origin=boom_origin, parent=b.seen)
    boom_col = oc.Part("boom-colonly", origin=boom_origin, parent=boom)
    bx0, by0 = 4.20, 1.12
    for seg in range(6):
        t0, t1 = seg * 1.10, (seg + 1) * 1.10
        boom.beam(bl((bx0 + t0, by0, 1.40)), bl((bx0 + t1, by0, 1.40)), 0.10, 0.08,
                  m["red"] if seg % 2 == 0 else m["white"])
    boom.beam(bl((bx0 - 0.55, by0, 1.40)), bl((bx0, by0, 1.40)), 0.14, 0.12, m["steel_dark"])
    # Solid barrier collider attached directly to `boom` (closes the 6.2 m lane when horizontal, lifts clear when raised!)
    boom_col.beam(bl((bx0, by0, 1.40)), bl((bx0 + 6.60, by0, 1.40)), 0.16, 1.20, b.first)
    # Far-side catch post at x = +10.90 (clear 6.2 m roadway x = +4.6..+10.8!)
    b.box((10.90, 0.65, 1.40), (0.22, 1.30, 0.22), m["yellow"], solid=True)

    # --- 4. Shift Notice Board (`sign_panel`) Beside Office (Clear of Window & Open Door!) ---
    b.box((-11.20, 1.25, 4.90), (0.14, 2.50, 0.14), m["steel_dark"], solid=True)
    b.box((-8.60, 1.25, 4.90), (0.14, 2.50, 0.14), m["steel_dark"], solid=True)
    b.box((-9.90, 1.85, 4.90), (2.80, 1.24, 0.16), m["steel_dark"], solid=True)
    b.box((-9.90, 1.85, 4.99), (2.52, 0.98, 0.04), m["sign_panel"])

    notes = (
        "Oxgate Industrial Works Gate & Time Office (`oxgate_works_gate`, compact 23.0 x 12.0 m "
        "fitting both `plan_oxgate_works.py` gate 59 x 49 m and `plan_oxgate_flats.py` Second St "
        "gate 30 x 39 m, street/shift side +Z). Walkable small brick time office with round analog "
        "works clock on front gable, covered steel canopy sheltering 4 stainless-steel turnstiles "
        "(both West and East turnstile flanks sealed with solid steel fencing so pedestrians cannot "
        "walk around), 6.2 m truck lane with yellow pedestal & separate named movable part `boom` "
        "(pivot at post (+4.20, 1.12, +1.40) so the game can raise/lower the arm), and blank shift "
        "notice board (`sign_panel`). Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_works_gate", [b.seen, b.solid, boom, boom_col], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    boom_col.obj.hide_render = True
    boom_col.obj.hide_viewport = True
    oc.preview("oxgate_works_gate", record["size_m"], shots=(("front", 28, 16), ("back", 208, 16)), middle=bl((0.0, 2.6, 0.0)))


if __name__ == "__main__":
    build()
