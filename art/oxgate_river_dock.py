"""Oxgate riverside floating dock: timber deck on pontoon floats with hinged gangway and two berths.

Measured in game axes (+Z land entry from river walk, -Z out into the river, +X along shore, +Y up):
  * Vertical datum matches the riverside boat ramp: bank abutment top at y = 0.00 m, nominal river
    waterline at y = -0.85 m, floating dock deck top at y = -0.46 m (0.39 m freeboard) riding on
    15 black HDPE pontoon floats (y = -1.14 .. -0.58 m).
  * Walkable path from shore to water:
      - Concrete and limestone bank abutment (z = +5.20 .. +7.40 m, footing to y = -2.20 m) with
        an east life-ring safety post and open step-free walk entry.
      - 6.40 m hinged galvanized-steel truss gangway (z = +5.20 m down to -1.20 m, 1 in 13.9 slope,
        1.44 m clear inside dual handrails) with diamond-plate transition apron.
  * Asymmetric non-mirrored layout for two moored motorboats:
      - 15.40 m main outer float header (x = -6.40 .. +9.00 m, z = -3.80 .. -1.20 m).
      - Shorter west finger float (x = -6.40 .. -4.80 m, z = -1.20 .. +3.20 m) forming West Berth 1.
      - Wider east finger float (x = +6.80 .. +8.60 m, z = -3.80 .. +2.60 m) with corner gear chest,
        iron mooring cleats, white rub strakes, three hung rubber tyre fenders, and five steel pipe
        guide pilings reaching down to y = -4.20 m.
  * Solid collider (solid-colonly) covers abutment, sloped gangway, handrails, all floating decks,
    guide pilings, and gear chest while leaving all berthing edges open to board boats.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9a968d",
    "limestone": "#c6bda8",
    "limestone_dark": "#9d9481",
    "deck_plank": "#967856",
    "deck_weathered": "#826749",
    "timber_frame": "#5d4630",
    "pontoon": "#22252a",
    "bumper_white": "#dfddd4",
    "tyre_black": "#2b2d30",
    "galv_steel": "#949ea6",
    "piling_steel": "#3c464d",
    "iron": "#282c30",
    "ring_orange": "#d95b26",
    "chest_green": "#395246",
    "lamp": "#f3e4b2",
    "sign_panel": "#ece7da",
}

WATER_Y = -0.85
DECK_Y = -0.46


def _float_section(b, m, x0, x1, z0, z1, plank_along="x"):
    """Framed timber floating dock section on black HDPE pontoons with walkable solid deck."""
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    wx, wz = x1 - x0, z1 - z0

    # Walkable solid collider + dark timber frame skirt (y = -0.60 .. -0.46 m)
    b.box((cx, DECK_Y - 0.08, cz), (wx, 0.16, wz), m["timber_frame"], solid=True)

    # Individual weathered cedar deck planks on top (y = -0.46 m, alternating subtle tone)
    if plank_along == "x":
        step = 0.26
        n_pl = max(2, int(wz / step))
        pw = wz / n_pl
        for i in range(n_pl):
            pz = z0 + (i + 0.5) * pw
            mat = m["deck_plank"] if (i % 3 != 1) else m["deck_weathered"]
            b.box((cx, DECK_Y - 0.015, pz), (wx - 0.04, 0.035, pw - 0.022), mat)
    else:
        step = 0.26
        n_pl = max(2, int(wx / step))
        pw = wx / n_pl
        for i in range(n_pl):
            px = x0 + (i + 0.5) * pw
            mat = m["deck_plank"] if (i % 4 != 2) else m["deck_weathered"]
            b.box((px, DECK_Y - 0.015, cz), (pw - 0.022, 0.035, wz - 0.04), mat)

    # White vinyl rubbing bumper strake round outer perimeter
    b.box((cx, DECK_Y - 0.07, z0 - 0.02), (wx + 0.04, 0.09, 0.04), m["bumper_white"])
    b.box((cx, DECK_Y - 0.07, z1 + 0.02), (wx + 0.04, 0.09, 0.04), m["bumper_white"])
    b.box((x0 - 0.02, DECK_Y - 0.07, cz), (0.04, 0.09, wz + 0.04), m["bumper_white"])
    b.box((x1 + 0.02, DECK_Y - 0.07, cz), (0.04, 0.09, wz + 0.04), m["bumper_white"])

    # Black rotational-molded HDPE pontoon floats underneath (y = -1.16 .. -0.58 m)
    nx = max(1, int(round(wx / 2.6)))
    nz = max(1, int(round(wz / 1.8)))
    dx, dz = wx / nx, wz / nz
    for ix in range(nx):
        for iz in range(nz):
            fx = x0 + (ix + 0.5) * dx
            fz = z0 + (iz + 0.5) * dz
            b.box((fx, -0.87, fz), (dx - 0.34, 0.56, dz - 0.28), m["pontoon"])


def _cleat(b, m, x, z, along="x"):
    """Cast-iron double-horn mooring cleat bolted to dock edge."""
    if along == "x":
        b.box((x, DECK_Y + 0.02, z), (0.22, 0.04, 0.08), m["iron"])
        b.box((x, DECK_Y + 0.08, z), (0.36, 0.05, 0.06), m["iron"])
    else:
        b.box((x, DECK_Y + 0.02, z), (0.08, 0.04, 0.22), m["iron"])
        b.box((x, DECK_Y + 0.08, z), (0.06, 0.05, 0.36), m["iron"])


def _guide_piling(b, m, x, z, collar_dir, has_beacon=False):
    """Driven steel pipe guide piling with sliding galvanized roller hoop and conical cap."""
    # 8-sided driven steel pipe from riverbed y = -4.20 m up to y = +1.35 m
    b.seen.lathe((x, -z), [(-4.20, 0.14), (1.32, 0.14), (1.46, 0.0)], 8,
                 [m["piling_steel"], m["bumper_white"]])
    b.hit((x, (-4.20 + 1.40) / 2.0, z), (0.28, 5.60, 0.28))
    # Galvanized sliding guide hoop collar connecting piling to dock frame
    ox = x + collar_dir[0] * 0.18
    oz = z + collar_dir[1] * 0.18
    b.box((ox, DECK_Y - 0.06, oz), (0.44, 0.12, 0.44), m["galv_steel"])
    if has_beacon:
        b.box((x, 1.54, z), (0.22, 0.20, 0.22), m["lamp"])
        b.box((x, 1.66, z), (0.28, 0.06, 0.28), m["piling_steel"])


def build():
    oc.reset()
    m = {}
    for role, col in COLOURS.items():
        rough = 0.26 if role == "lamp" else (0.42 if "steel" in role or role == "iron" else 0.86)
        m[role] = oc.mat(role, col, rough=rough)

    b = Build("oxgate_river_dock")
    b.first = m["timber_frame"]

    # --- 1. Shore Abutment & Safety Life-Ring Post (z = +5.20 .. +7.40 m, top flush at y = 0.00 m) ---
    b.box((0.0, -1.10, 6.30), (3.40, 2.20, 2.20), m["limestone_dark"], solid=True)
    b.box((0.0, -0.04, 6.30), (3.20, 0.10, 2.20), m["concrete"], solid=True)
    # Flanking low limestone edge kerbs (leaving full 2.30 m clear central walk entry)
    for sx in (-1.38, 1.38):
        b.box((sx, 0.16, 6.30), (0.42, 0.34, 2.16), m["limestone"], solid=True)

    # Asymmetric east-side life-ring safety stand & blank rules board (x = +1.38, z = +5.65 m)
    b.box((1.38, 1.05, 5.65), (0.12, 1.50, 0.12), m["piling_steel"], solid=True)
    b.box((1.38, 1.48, 5.58), (0.64, 0.44, 0.05), m["sign_panel"])
    b.seen.disc((1.38, -5.74, 0.95), 0.30, 0.09, m["ring_orange"], axis="y", sides=10, cap=m["bumper_white"])

    # --- 2. Hinged Galvanized-Steel Truss Gangway (z = +5.20 -> -1.20 m, y = 0.00 -> -0.46 m) ---
    gw_outline = [(-0.82, 5.24), (0.82, 5.24), (0.82, -1.22), (-0.82, -1.22)]
    b.slab(gw_outline, 0.0, 0.0, m["galv_steel"], solid=True,
           top_y=[0.00, 0.00, DECK_Y, DECK_Y],
           bottom_y=[-0.14, -0.14, DECK_Y - 0.14, DECK_Y - 0.14])
    # Hinged transition Toe-Plate on floating deck at z = -1.45 m
    b.box((0.0, DECK_Y + 0.012, -1.42), (1.60, 0.025, 0.46), m["galv_steel"])

    # Gangway truss side handrails (1.44 m clear between inner faces at x = +-0.72 m)
    for sx in (-0.77, 0.77):
        b.beam((sx, 0.96, 5.20), (sx, DECK_Y + 0.96, -1.18), 0.07, 0.07, m["galv_steel"], solid=True)
        b.beam((sx, 0.50, 5.20), (sx, DECK_Y + 0.50, -1.18), 0.05, 0.05, m["galv_steel"])
        N_TR = 6
        for i in range(N_TR + 1):
            t = i / N_TR
            pz = 5.20 + (-1.18 - 5.20) * t
            py = 0.0 + DECK_Y * t
            b.box((sx, py + 0.48, pz), (0.06, 0.96, 0.06), m["galv_steel"])
            if i < N_TR:
                t2 = (i + 1) / N_TR
                pz2 = 5.20 + (-1.18 - 5.20) * t2
                py2 = 0.0 + DECK_Y * t2
                if i % 2 == 0:
                    b.beam((sx, py + 0.04, pz), (sx, py2 + 0.92, pz2), 0.045, 0.045, m["galv_steel"])
                else:
                    b.beam((sx, py + 0.92, pz), (sx, py2 + 0.04, pz2), 0.045, 0.045, m["galv_steel"])

    # --- 3. Asymmetric Main Floating Header & Two Unequal Finger Berths (y = -0.46 m) ---
    # Main riverfront header float: 15.40 m long (x = -6.40 .. +9.00 m), 2.60 m wide (z = -3.80 .. -1.20 m)
    _float_section(b, m, -6.40, 9.00, -3.80, -1.20, plank_along="z")

    # West shorter finger float (x = -6.40 .. -4.80 m, z = -1.20 .. +3.20 m -> West Berth 1)
    _float_section(b, m, -6.40, -4.80, -1.20, 3.20, plank_along="x")

    # East wider finger float (x = +6.80 .. +9.00 m, z = -1.20 .. +2.60 m -> East Berth 2)
    _float_section(b, m, 6.80, 9.00, -1.20, 2.60, plank_along="x")

    # Corner diagonal timber gusset knee braces inside both slip corners
    b.slab([(-4.80, -1.20), (-4.05, -1.20), (-4.80, -0.45)], DECK_Y - 0.14, DECK_Y - 0.01, m["deck_weathered"], solid=True)
    b.slab([(6.05, -1.20), (6.80, -1.20), (6.80, -0.45)], DECK_Y - 0.14, DECK_Y - 0.01, m["deck_weathered"], solid=True)

    # --- 4. Five Non-Mirrored Driven Steel Guide Pilings ---
    _guide_piling(b, m, -6.62, -3.55, (1.0, 0.0), has_beacon=True)   # outer west corner with warm dock beacon!
    _guide_piling(b, m, -5.60, 3.42, (0.0, -1.0), has_beacon=False)  # shoreward tip of west finger
    _guide_piling(b, m, 1.85, -4.02, (0.0, 1.0), has_beacon=False)   # mid-river outer piling (off-centre)
    _guide_piling(b, m, 9.22, -3.45, (-1.0, 0.0), has_beacon=False)  # outer east corner
    _guide_piling(b, m, 7.90, 2.82, (0.0, -1.0), has_beacon=False)   # shoreward tip of east finger

    # --- 5. Mooring Cleats, Hung Rubber Tyre Fenders & Dockside Gear Box ---
    # Outer river face cleats & inner slip cleats for two 5.8 m motorboats
    for cx in (-5.20, -1.80, 2.60, 6.20):
        _cleat(b, m, cx, -3.66, along="x")
    for cz in (-0.40, 2.20):
        _cleat(b, m, -4.94, cz, along="z")
    for cz in (-0.30, 1.80):
        _cleat(b, m, 6.94, cz, along="z")
    _cleat(b, m, 3.20, -1.34, along="x")

    # Three black rubber tyre fenders hung unevenly along the outer river face (-Z)
    for tx in (-4.10, 0.45, 5.15):
        b.seen.disc((tx, 3.92, DECK_Y - 0.24), 0.28, 0.14, m["tyre_black"], axis="y", sides=10, cap=m["iron"])

    # Weathered green timber dock-box and life-jacket chest tucked on wide east corner (+7.95, -2.95)
    b.box((8.05, DECK_Y + 0.30, -2.95), (1.35, 0.60, 0.68), m["chest_green"], solid=True)
    b.box((8.05, DECK_Y + 0.63, -2.95), (1.42, 0.07, 0.74), m["timber_frame"], solid=True)

    notes = (
        "Riverside park floating boat dock (15.88 x 11.44 m footprint, shore abutment top at "
        "y = 0.00 m on +Z, nominal waterline y = -0.85 m, floating cedar deck at y = -0.46 m on "
        "15 black HDPE pontoons). Hinged 6.40 m steel truss gangway (1.44 m clear width) leads to "
        "an asymmetric 15.40 m main outer float header with unequal west and east finger floats "
        "forming berths for two motorboats. Fitted with five driven steel pipe guide pilings "
        "(footings to y = -4.20 m, west corner solar beacon), cast-iron mooring cleats, white "
        "rubbing strakes, hung tyre fenders, east gear chest, and shore life-ring stand. Solid "
        "shape: solid-colonly."
    )
    record = oc.export("oxgate_river_dock", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview(
        "oxgate_river_dock",
        (19.5, 13.0, 6.2),
        shots=(("front", 36, 22), ("back", 216, 22)),
        middle=bl((1.4, -0.6, 1.0)),
    )


if __name__ == "__main__":
    build()
