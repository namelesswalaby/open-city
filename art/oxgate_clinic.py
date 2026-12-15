"""Oxgate Medical Campus: Outpatient Specialty Clinic (`oxgate_clinic`, 72.00 x 36.00 m, three storeys).

Built to the exact 72.00 x 36.00 m clinic rectangle east of Sixteenth Street in
`tools/plan_oxgate_crossroads.py` (x = -6036..-5964, z = 7664..7700; Station Street to North -Z,
clinic parking lot to South +Z; no lot).

Features:
  * Exact wall footprint: 72.00 x 36.00 m (three storeys, parapet 13.00 m, central atrium crest
    14.20 m; level zero-step 4 cm threshold for wheelchair access).
  * Distinct from `kit_medical_offices`: clean white precast concrete, vertical steel-blue glass
    bays, cobalt healthcare trim stripe, and a raised central 3-storey glazed atrium pavilion
    with blank `sign_panel` boards (13.00 x 0.95 m) on both South (parking) and North (Station St).
  * Recessed 1.80 m sheltered level portals strictly inside the footprint: open 2.80 x 2.55 m
    South (+Z) and 2.60 x 2.50 m North (-Z) double doors opening into a walkable 28 x 32 m
    Outpatient Reception Lobby with a 9.6 m maple-and-stone registration desk, 4 slate-blue
    waiting clusters, blank directory kiosk, and shut elevator/exam-wing doors; upper 2 storeys
    are closed shells.

Front faces +Z (clinic parking); Station Street faces -Z. Zero on ground at centre. Solid
collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "precast": "#e5e3dc",         # Crisp clean architectural white precast concrete
    "precast_dark": "#c5c2b8",    # Subtle vertical pilaster relief
    "cobalt": "#26527a",          # Outpatient clinic architectural blue accent stripe
    "sign_panel": "#f6f5f0",      # Blank clinic entrance sign panels
    "glass": "#203444",
    "mullion": "#4c5660",
    "concrete": "#90918e",
    "terrazzo": "#e4e2dc",        # Clean clinic reception terrazzo floor
    "carpet": "#5c6d7d",          # Quiet waiting area carpet pads
    "maple": "#b68c60",           # Warm maple clinic reception desk & trim
    "chair": "#34506b",           # Patient waiting chairs
    "plaster": "#f3f1ec",
    "steel": "#7b848e",           # Shut clinic elevator doors
    "door": "#3f4952",
    "roof": "#494c50",
    "lamp_cool": "#eff6ff",
}

WX, WZ = 72.00, 36.00             # Exact 72.00 x 36.00 m clinic footprint
W, E = -WX / 2.0, WX / 2.0        # -36.00 .. +36.00
N, S = -WZ / 2.0, WZ / 2.0        # -18.00 .. +18.00
T = 0.36
FLOOR_Y = 0.04                    # Level zero-step wheelchair-accessible entry
F2_Y = 4.40
PARAPET_Y = 13.00
CREST_Y = 14.20


def _vert_bay_x(b, m, x, z_face, sgn):
    """Three-storey vertical architectural clinic window bay."""
    b.box((x, 6.70, z_face + sgn * 0.02), (3.40, 10.60, 0.08), m["glass"])
    for sy in (4.35, 8.65):
        b.box((x, sy, z_face + sgn * 0.05), (3.46, 0.86, 0.12), m["precast_dark"])
    b.box((x, 6.70, z_face + sgn * 0.05), (0.08, 10.60, 0.08), m["mullion"])


def _vert_bay_z(b, m, z, x_face, sgn):
    b.box((x_face + sgn * 0.02, 6.70, z), (0.08, 10.60, 3.40), m["glass"])
    for sy in (4.35, 8.65):
        b.box((x_face + sgn * 0.05, sy, z), (0.12, 0.86, 3.46), m["precast_dark"])
    b.box((x_face + sgn * 0.05, 6.70, z), (0.08, 10.60, 0.08), m["mullion"])


def _wait_cluster(b, m, cx, cz):
    b.box((cx, FLOOR_Y + 0.014, cz), (4.40, 0.014, 4.20), m["carpet"])
    for sx in (-1.30, 1.30):
        for sz in (-1.15, 1.15):
            b.box((cx + sx, FLOOR_Y + 0.42, cz + sz), (0.76, 0.84, 0.76), m["chair"], solid=True)
    b.box((cx, FLOOR_Y + 0.26, cz), (1.15, 0.46, 0.84), m["maple"], solid=True)


def build():
    oc.reset()
    shiny = ("glass", "lamp_cool")
    m = {role: oc.mat(role, c, rough=0.26 if role in shiny else 0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_clinic")
    b.first = m["precast"]

    # --- 1. Level Concrete Foundation (-0.45 .. +0.04 m) & Terrazzo Reception Floor ---
    b.box((0.0, (FLOOR_Y - 0.45) / 2.0, 0.0), (WX, FLOOR_Y + 0.45, WZ), m["concrete"], solid=True)
    b.box((0.0, FLOOR_Y + 0.012, 0.0), (WX - 4.00, 0.024, WZ - 4.00), m["terrazzo"])

    # --- 2. Three-Storey White Precast Concrete Shell & Central Raised Glazed Atrium ---
    for sgn, zf, dw in ((1, S, 2.80), (-1, N, 2.60)):
        z_in = zf - sgn * 1.80
        b.wall("x", zf - sgn * (T / 2.0), W, -7.50, PARAPET_Y, m["precast"], thick=T, bottom=FLOOR_Y)
        b.wall("x", zf - sgn * (T / 2.0), 7.50, E, PARAPET_Y, m["precast"], thick=T, bottom=FLOOR_Y)
        # Raised central 3-storey atrium crest (x = -7.5..+7.5, y = 4.05 .. CREST_Y)
        b.wall("x", zf - sgn * (T / 2.0), -7.50, 7.50, CREST_Y, m["precast"], thick=T, bottom=4.05)
        b.box((0.0, 4.18, (z_in + zf) / 2.0), (15.00, 0.26, 1.80), m["precast"], solid=True)
        for cx in (-6.80, -2.60, 2.60, 6.80):
            b.box((cx, (FLOOR_Y + 4.05) / 2.0, zf - sgn * 0.34), (0.48, 4.05 - FLOOR_Y, 0.48), m["precast_dark"], solid=True)
        # Recessed entrance wall with OPEN level double doors + sidelights
        b.wall("x", z_in - sgn * (T / 2.0), -7.70, 7.70, 4.15, m["precast"],
               gaps=[(-4.50, 2.60, 0.25, 3.55), (0.0, dw, FLOOR_Y, FLOOR_Y + 2.55),
                     (0.0, dw, FLOOR_Y + 2.67, 3.55), (4.50, 2.60, 0.25, 3.55)],
               thick=T, bottom=FLOOR_Y)
        for sx in (-4.50, 4.50):
            b.box((sx, 1.90, z_in - sgn * (T / 2.0)), (2.60, 3.30, 0.05), m["glass"])
            b.hit((sx, 1.90, z_in - sgn * (T / 2.0)), (2.60, 3.30, 0.12))
        b.box((0.0, 3.13, z_in - sgn * (T / 2.0)), (dw, 0.84, 0.05), m["glass"])
        b.hit((0.0, 3.13, z_in - sgn * (T / 2.0)), (dw, 0.84, 0.12))
        for ds in (-1, 1):
            b.box((ds * (dw / 2.0 - 0.08), FLOOR_Y + 1.25, z_in - sgn * (T + 0.58)), (0.06, 2.46, 1.12), m["door"])
        for cs in (-1, 1):
            b.wall("z", cs * (7.50 - T / 2.0), min(z_in, zf - sgn * T), max(z_in, zf - sgn * T),
                   4.15, m["precast"], thick=T, bottom=FLOOR_Y)
        # Cobalt accent band, BLANK `sign_panel` (13.00 x 0.95 m) & upper central atrium curtain glass
        b.box((0.0, 4.30, zf + sgn * 0.03), (WX - 0.10, 0.28, 0.08), m["cobalt"])
        b.box((0.0, 5.10, zf + sgn * 0.05), (13.00, 0.95, 0.10), m["sign_panel"])
        b.box((0.0, 9.60, zf + sgn * 0.02), (12.40, 6.40, 0.08), m["glass"])
        for mx in (-3.10, 0.0, 3.10):
            b.box((mx, 9.60, zf + sgn * 0.05), (0.09, 6.40, 0.08), m["mullion"])
        b.box((0.0, 9.60, zf + sgn * 0.05), (12.40, 0.12, 0.08), m["mullion"])
        b.box((0.0, 4.02, (z_in + zf) / 2.0), (5.00, 0.05, 0.48), m["lamp_cool"])
        # Vertical 3-storey precast window bays across West & East wings
        for wx in (-31.5, -25.5, -19.5, -13.5, 13.5, 19.5, 25.5, 31.5):
            _vert_bay_x(b, m, wx, zf, sgn)

    # West (-36.00) & East (+36.00) End Walls
    for sgn, xf in ((-1, W), (1, E)):
        b.wall("z", xf - sgn * (T / 2.0), N + T, S - T, PARAPET_Y, m["precast"], thick=T, bottom=FLOOR_Y)
        for wz in (-12.0, -4.5, 4.5, 12.0):
            _vert_bay_z(b, m, wz, xf, sgn)

    # Parapet Coping, Raised Central Crest Cap, Closed Upper Storeys Slab & Roof Deck
    b.box((0.0, CREST_Y + 0.10, S - 0.18), (15.40, 0.20, 0.48), m["cobalt"])
    b.box((0.0, CREST_Y + 0.10, N + 0.18), (15.40, 0.20, 0.48), m["cobalt"])
    for sx in (-1, 1):
        b.box((sx * 21.75, PARAPET_Y + 0.10, S - 0.18), (28.60, 0.20, 0.46), m["precast_dark"])
        b.box((sx * 21.75, PARAPET_Y + 0.10, N + 0.18), (28.60, 0.20, 0.46), m["precast_dark"])
    for xf in (W + 0.18, E - 0.18):
        b.box((xf, PARAPET_Y + 0.10, 0.0), (0.46, 0.20, WZ - 0.74), m["precast_dark"])
    b.box((0.0, F2_Y, 0.0), (WX - 4.00, 0.32, WZ - 4.00), m["plaster"], solid=True)
    b.box((0.0, PARAPET_Y - 0.50, 0.0), (WX - 2 * T, 0.30, WZ - 2 * T), m["roof"], solid=True)
    b.box((0.0, 13.45, 0.0), (15.00, 1.30, WZ - 0.70), m["roof"], solid=True)

    # --- 3. Walkable Outpatient Reception & Triage Hall (x = -14..+14, z = -16..+16) ---
    for sgn in (-1, 1):
        b.wall("z", sgn * 14.00, N + T, S - T, F2_Y, m["plaster"], thick=0.24, bottom=FLOOR_Y)
        # Shut clinic elevators & outpatient department doors
        for ez in (-6.0, -3.0):
            b.box((sgn * 13.86, FLOOR_Y + 1.15, ez), (0.06, 2.30, 1.50), m["steel"])
        b.box((sgn * 13.86, FLOOR_Y + 1.15, 7.50), (0.06, 2.30, 1.80), m["maple"])
    # 9.6 m Maple-and-Stone Outpatient Registration & Reception Desk tucked cleanly East (+9.60, z = +1.0 -> 11 m clear center!)
    b.box((9.60, FLOOR_Y + 0.52, 1.00), (1.20, 1.04, 9.60), m["maple"], solid=True)
    b.box((9.60, FLOOR_Y + 1.07, 1.00), (1.36, 0.06, 9.76), m["precast"])
    # 4 Calm Patient Waiting Clusters flanking West (-8.20) & East corners
    _wait_cluster(b, m, -8.20, 7.50)
    _wait_cluster(b, m, -8.20, -7.50)
    _wait_cluster(b, m, 8.20, 10.60)
    _wait_cluster(b, m, 8.20, -10.60)
    # Blank Clinic Directory Kiosk slightly off-center West (-3.80, z = +9.50 -> 6+ m straight entry clear!)
    b.box((-3.80, FLOOR_Y + 0.95, 9.50), (0.90, 1.90, 0.30), m["cobalt"], solid=True)
    b.box((-3.80, FLOOR_Y + 1.25, 9.66), (0.74, 0.96, 0.04), m["sign_panel"])
    # Bright cool-white clinic lighting
    for lx in (-7.5, 0.0, 7.5):
        for lz in (-11.0, 0.0, 11.0):
            b.box((lx, F2_Y - 0.18, lz), (2.40, 0.06, 2.40), m["lamp_cool"])

    notes = (
        "Oxgate Medical Campus Outpatient Specialty Clinic (`oxgate_clinic`, exact 72.00 x 36.00 m "
        "footprint east of Sixteenth Street in `tools/plan_oxgate_crossroads.py`; three storeys, "
        "parapet 13.00 m, raised central atrium crest 14.20 m; level 4 cm floor; no lot). Clean "
        "white precast concrete with vertical 3-storey window bays, cobalt healthcare accent stripe, "
        "and blank `sign_panel` boards (13.00 x 0.95 m) on South (parking) and North (Station St). "
        "Recessed 1.80 m sheltered level portals with open 2.80 x 2.55 m (+Z) and 2.60 x 2.50 m "
        "(-Z) double doors opening into a walkable 28 x 32 m Outpatient Reception Lobby with a 9.6 m "
        "maple registration desk, 4 slate-blue waiting groups, blank directory kiosk, and shut "
        "elevators; upper 2 storeys are closed shells. Front faces +Z; zero on ground. Solid "
        "collider: `solid-colonly`."
    )
    record = oc.export("oxgate_clinic", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_clinic", record["size_m"], shots=(("front", 32, 16), ("back", 212, 16)), middle=bl((0.0, 6.2, 0.0)))


if __name__ == "__main__":
    build()
