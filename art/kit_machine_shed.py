"""Farmstead Edge Kit: Open-Front Pole Barn Machine Shed (`kit_machine_shed`, 24.00 x 12.00 m,
one long side (+Z) open in three 8.00 m bays with 4.35 m clear height for Borg 220 & farm rigs).

Run with:  python3 art/build.py kit_machine_shed
Writes mods/base/models/kit_machine_shed.glb and art/data/kit_machine_shed.json.

Built to stand beside `kit_farmhouse` and `kit_grain_bin` on gravel or grass at any angle (zero on
ground at shed middle; pole footings & foundation skirt extend to -0.25 m; no painted lot).
  * Three wide open drive-in bays along the +Z front (x = -12..-4, -4..+4, +4..+12; each clear
    7.60 m wide x 4.35 m tall) framed by stout treated timber poles and exposed interior trusses.
  * Corrugated barn-red steel walls on North (-Z), West (-X), and East (+X) with charcoal steel
    wainscot skirt, galvanized corrugated gable roof, white corner trim, and a walk-in East side
    man-door (1.10 x 2.20 m). Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "barn_red": "#8f3428",
    "barn_rib": "#6e251c",
    "wainscot": "#454a4f",
    "roof_galv": "#969ea6",
    "roof_rib": "#7b838b",
    "trim": "#edeae2",
    "timber": "#6b543d",
    "concrete": "#929088",
    "door": "#40464c",
    "safety_yellow": "#dba92a",
}

WX, WZ = 24.00, 12.00
W, E = -WX / 2.0, WX / 2.0     # -12.00 .. +12.00
N, S = -WZ / 2.0, WZ / 2.0     # -6.00 .. +6.00
T = 0.24
EAVE_Y = 4.60
RIDGE_Y = 6.90                  # Clear 4.35 m under trusses along all three open bays!


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.38 if role in ("roof_galv", "roof_rib") else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_machine_shed")
    b.first = m["barn_red"]

    # --- 1. Packed Gravel/Concrete Floor Apron Pad (-0.25..+0.04 m) ---
    b.box((0.0, -0.105, 0.0), (WX + 0.16, 0.29, WZ + 0.16), m["concrete"], solid=True)

    # --- 2. Three Enclosed Steel Walls (North -Z, West -X, East +X with walk-in man-door) ---
    # North back wall (-Z = -6.00)
    b.wall("x", N + T / 2.0, W, E, EAVE_Y, m["barn_red"], thick=T, bottom=0.04)
    # West gable wall (-X = -12.00)
    b.wall("z", W + T / 2.0, N + T, S - 0.14, EAVE_Y, m["barn_red"], thick=T, bottom=0.04)
    # East gable wall (+X = +12.00) with open 1.10 x 2.20 m walk-in service door at z = +2.60
    b.wall("z", E - T / 2.0, N + T, S - 0.14, EAVE_Y, m["barn_red"],
           gaps=[(2.60, 1.10, 0.04, 2.24)], thick=T, bottom=0.04)
    b.box((E - T - 0.45, 1.14, 2.08), (0.88, 2.18, 0.06), m["door"])
    b.box((E + 0.02, 2.30, 2.60), (0.10, 0.12, 1.30), m["trim"])

    # Darker steel wainscot skirt (0.04..1.25 m) + vertical panel rib shadow strips
    b.box((0.0, 0.65, N - 0.02), (WX + 0.04, 1.22, 0.04), m["wainscot"])
    b.box((W - 0.02, 0.65, 0.0), (0.04, 1.22, WZ), m["wainscot"])
    b.box((E + 0.02, 0.65, -2.10), (0.04, 1.22, 7.80), m["wainscot"])
    b.box((E + 0.02, 0.65, 4.60), (0.04, 1.22, 2.80), m["wainscot"])
    for rx in range(-10, 11, 2):
        b.box((float(rx), 2.92, N - 0.02), (0.06, 3.30, 0.03), m["barn_rib"])
    for rz in (-4.0, -2.0, 0.0, 2.0, 4.0):
        b.box((W - 0.02, 2.92, rz), (0.03, 3.30, 0.06), m["barn_rib"])
        if abs(rz - 2.60) > 0.8:
            b.box((E + 0.02, 2.92, rz), (0.03, 3.30, 0.06), m["barn_rib"])

    # --- 3. Open +Z Front Elevation: Three Clear 8.00 m Drive-In Bays! ---
    # Four stout timber pole columns along +Z (x = -12, -4, +4, +12; clear opening 7.68 m each!)
    for px in (-12.0, -4.0, 4.0, 12.0):
        b.box((px, (EAVE_Y - 0.25) / 2.0, S - 0.14), (0.28, EAVE_Y + 0.25, 0.28), m["timber"], solid=True)
        # Yellow steel corner/post bumper guards on the two middle posts
        if abs(px) < 10.0:
            b.box((px, 0.55, S + 0.12), (0.22, 1.10, 0.18), m["safety_yellow"], solid=True)
    # Heavy laminated timber header beam across all 3 open bays (bottom at y = 4.35 m -> Borg 220 clear!)
    b.box((0.0, 4.50, S - 0.14), (WX + 0.08, 0.30, 0.28), m["timber"], solid=True)
    b.box((0.0, 4.52, S + 0.04), (WX + 0.14, 0.34, 0.06), m["trim"])
    # Diagonal timber knee braces tucked high at top of each bay post (y = 3.85..4.35 m, never blocking trucks)
    for px in (-12.0, -4.0, 4.0, 12.0):
        for dx in (-1, 1):
            if px + dx * 0.7 < W - 0.05 or px + dx * 0.7 > E + 0.05:
                continue
            b.beam((px, 3.72, S - 0.14), (px + dx * 0.65, 4.38, S - 0.14), 0.14, 0.14, m["timber"])

    # --- 4. Exposed Interior Timber Roof Trusses (every 4.0 m) ---
    for tx in (-8.0, -4.0, 0.0, 4.0, 8.0):
        # Bottom chord at y = 4.52 m, king post, and diagonal web struts
        b.box((tx, 4.52, 0.0), (0.14, 0.16, WZ - 0.40), m["timber"])
        b.box((tx, 5.65, 0.0), (0.14, 2.20, 0.14), m["timber"])
        for sz in (-1, 1):
            b.beam((tx, 4.56, 0.0), (tx, 5.62, sz * 2.90), 0.12, 0.12, m["timber"])

    # --- 5. Flush Triangular Gable End Walls (West & East) & Corrugated Galvanized Steel Roof ---
    gable_tri = [(-WZ / 2.0, EAVE_Y), (WZ / 2.0, EAVE_Y), (0.0, RIDGE_Y)]
    b.seen.plate(W, gable_tri, T, m["barn_red"], side=-1)
    b.seen.plate(E, gable_tri, T, m["barn_red"], side=1)
    b.solid.plate(W, gable_tri, T, m["barn_red"], side=-1)
    b.solid.plate(E, gable_tri, T, m["barn_red"], side=1)

    roof_len = WX + 0.72
    for sz in (-1, 1):
        b.beam((0.0, RIDGE_Y + 0.08, 0.0), (0.0, EAVE_Y - 0.14, sz * (WZ / 2.0 + 0.45)),
               roof_len, 0.18, m["roof_galv"], solid=True)
        b.box((0.0, EAVE_Y - 0.12, sz * (WZ / 2.0 + 0.48)), (roof_len + 0.04, 0.18, 0.08), m["trim"])
    b.box((0.0, RIDGE_Y + 0.16, 0.0), (roof_len + 0.04, 0.14, 0.22), m["trim"])

    # White corner trim boards
    for sx in (W, E):
        b.box((sx, EAVE_Y / 2.0, N), (0.16, EAVE_Y, 0.16), m["trim"])

    notes = (
        "Farmstead Edge Kit: Open-Front Pole Barn Machine Shed (`kit_machine_shed`, 24.00 x 12.00 m, "
        "ridge 7.05 m, zero on ground at middle, built for gravel/grass at any angle). Long +Z front "
        "completely open in three 8.00 m drive-in bays (7.68 m wide x 4.35 m clear height under timber "
        "headers — Borg 220 & implement clear), exposed interior timber roof trusses, corrugated barn-red "
        "steel back/end walls with charcoal wainscot, galvanized gable roof, and open East man-door "
        "(1.10 x 2.20 m). Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_machine_shed", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_machine_shed", record["size_m"], shots=(("front", 34, 20), ("back", 214, 20)), middle=bl((0.0, 2.8, 0.0)))


if __name__ == "__main__":
    build()
