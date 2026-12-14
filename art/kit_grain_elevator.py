"""Midwest Kit: country grain elevator with twin concrete silos, corrugated steel bins,
drive-through truck dump shed and walk-in scale-house office.

Run with:  python3 art/build.py kit_grain_elevator
Writes mods/base/models/kit_grain_elevator.glb and art/data/kit_grain_elevator.json.

A classic American Midwest co-op grain elevator (~23.0 m wide x 11.4 m deep x 23.0 m tall):
  * Central concrete slip-form workhouse (6.6 x 6.6 m, 18.2 m high) topped by a stepped
    leg-headhouse cupola to 22.8 m with dust windows and gable metal cap.
  * Two tall concrete cylindrical storage silos (r = 2.5 m, 16.5 m high) joined on the west.
  * Two large corrugated galvanized steel grain bins (r = 3.0 m, 11.2 m eave, 13.6 m cone peak)
    on the east, ringed with horizontal stiffener ribs and fed by angled steel distributor spouts
    and an overhead steel catwalk truss from the headhouse.
  * Front (+Z) drive-through grain-truck dump shed (4.6 m wide x 4.4 m tall clear lane along X
    with recessed dark-iron floor grate) beside a walk-in scale-house office (1.10 x 2.15 m door,
    weigh-scale window facing the lane).

Measured the game's way (art/lib/oc_game.py): +X east, +Y up, +Z south (scale-house & truck
dump face +Z). Zero on the ground at grade in the centre of the concrete apron.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#b9b5aa",
    "concrete_dark": "#8f8c82",
    "galv": "#b4bcc2",
    "galv_rib": "#858e95",
    "roof": "#697177",
    "coop_green": "#2d523e",
    "trim": "#edeae0",
    "steel": "#474d52",
    "rust": "#6e4633",
    "glass": "#243038",
    "dark": "#1d1f21",
    "asphalt": "#5a5b59",
}


def build():
    oc.reset()
    shiny = ("galv", "roof", "glass", "steel")
    m = {role: oc.mat(role, c, rough=0.35 if role in shiny else 0.90) for role, c in COLOURS.items()}
    b = Build("kit_grain_elevator")
    b.first = m["concrete"]

    def cyl(gx, gz, profile, sides, mat, solid=True):
        """Turned vertical cylinder/cone at game (gx, gz), profile = [(y, r), ...]."""
        b.seen.lathe((gx, -gz), profile, sides, mat)
        if solid:
            b.solid.lathe((gx, -gz), profile, sides, b.first)

    # --- Concrete foundation pad (-0.50 .. 0.04 m) covering the whole symmetric elevator yard ---
    b.box((0.0, -0.23, 0.9), (26.8, 0.54, 11.0), m["concrete_dark"], solid=True)

    # --- Central slip-form concrete workhouse & stepped headhouse cupola ---
    # Workhouse centred at x = -2.2, z = -1.2 (6.4 x 6.4 m, 0 .. 18.2 m)
    WX_C, WZ_C = -2.2, -1.2
    b.box((WX_C, 9.1, WZ_C), (6.4, 18.2, 6.4), m["concrete"], solid=True)
    # Concrete vertical pilaster ribs & top collar band
    for sx in (-3.22, 3.22):
        for sz in (-2.2, 2.2):
            b.box((WX_C + sx, 9.1, WZ_C + sz), (0.14, 18.2, 0.36), m["concrete_dark"])
    b.box((WX_C, 18.05, WZ_C), (6.72, 0.34, 6.72), m["concrete_dark"])

    # Stepped upper headhouse cupola (4.4 x 4.8 m, y = 18.2 .. 22.0 m) + gable metal roof to 23.1 m
    b.box((WX_C, 20.1, WZ_C), (4.4, 3.8, 4.8), m["concrete"], solid=True)
    b.gable((WX_C, 22.0, WZ_C), (4.7, 5.1), 1.1, m["roof"], ridge="z", ends=m["galv"], solid=True)
    b.box((WX_C, 23.14, WZ_C), (0.24, 0.12, 5.15), m["steel"])
    # High cupola windows & painted co-op green stripe band on the workhouse face
    for dx in (-1.1, 1.1):
        b.box((WX_C + dx, 20.5, WZ_C + 2.42), (0.95, 0.85, 0.06), m["glass"])
        b.box((WX_C + dx, 20.5, WZ_C - 2.42), (0.95, 0.85, 0.06), m["glass"])
    # Co-op green identity band across the upper workhouse front & back (no lettering)
    b.box((WX_C, 15.8, WZ_C + 3.22), (5.8, 1.4, 0.06), m["coop_green"])
    b.box((WX_C, 15.8, WZ_C - 3.22), (5.8, 1.4, 0.06), m["coop_green"])
    b.box((WX_C, 15.8, WZ_C + 3.26), (5.4, 0.22, 0.03), m["trim"])
    b.box((WX_C, 15.8, WZ_C - 3.26), (5.4, 0.22, 0.03), m["trim"])

    # Exterior galvanized steel elevator leg tower + braced dust cyclone & drop-hopper on the back (-Z)
    b.box((WX_C + 2.4, 10.6, WZ_C - 3.55), (0.72, 21.2, 0.72), m["galv"], solid=True)
    b.beam((WX_C + 2.4, 20.6, WZ_C - 3.55), (WX_C + 2.1, 20.6, WZ_C - 2.3), 0.42, 0.42, m["galv"])
    cyl(WX_C - 1.4, WZ_C - 3.9, [(7.2, 0.18), (8.4, 0.85), (10.6, 0.85), (10.8, 0.35), (11.6, 0.35)], 12, m["galv"], solid=True)
    b.beam((WX_C - 1.4, 11.4, WZ_C - 3.9), (WX_C - 1.4, 14.5, WZ_C - 3.1), 0.34, 0.34, m["steel"])
    # Drop pipe and steel dust bin grounding the cyclone cleanly to the concrete pad
    cyl(WX_C - 1.4, WZ_C - 3.9, [(2.0, 0.16), (7.25, 0.16)], 10, m["steel"], solid=True)
    b.box((WX_C - 1.4, 1.0, WZ_C - 3.9), (1.35, 2.0, 1.35), m["steel"], solid=True)
    for by in (8.6, 10.4):
        b.box((WX_C - 1.4, by, WZ_C - 3.45), (0.14, 0.12, 0.90), m["steel"])

    # --- Twin concrete storage silos on the west side (-7.2 and -11.1, z = -1.2, r = 2.05, height = 16.4 m) ---
    silo_xs = (-7.2, -11.1)
    SILO_R, SILO_H = 2.05, 16.4
    for sx in silo_xs:
        cyl(sx, WZ_C, [(0.0, SILO_R), (SILO_H, SILO_R), (SILO_H + 0.25, SILO_R + 0.12), (SILO_H + 0.50, SILO_R + 0.12)], 18, m["concrete"])
        # Dark concrete cap rim + vent hatch
        cyl(sx, WZ_C, [(SILO_H + 0.50, SILO_R - 0.15), (SILO_H + 0.70, SILO_R - 0.15)], 18, m["concrete_dark"], solid=False)
        # Slip-form seam rings
        for ry in (4.5, 9.0, 13.5):
            cyl(sx, WZ_C, [(ry - 0.08, SILO_R + 0.04), (ry + 0.08, SILO_R + 0.04)], 18, m["concrete_dark"], solid=False)
    # Top concrete conveyor gallery running from workhouse across both concrete silos
    b.box((-7.8, SILO_H + 1.25, WZ_C), (8.2, 1.60, 1.85), m["concrete"], solid=True)
    b.box((-7.8, SILO_H + 2.12, WZ_C), (8.4, 0.16, 2.05), m["roof"])

    # --- Two large corrugated galvanized steel grain bins on the east side (+4.4 and +10.2, z = -1.2) ---
    bin_xs = (4.4, 10.2)
    BIN_R, BIN_EAVE, BIN_PEAK = 2.75, 10.6, 13.0
    for bx in bin_xs:
        # Concrete ring foundation kerb under each steel bin
        cyl(bx, WZ_C, [(0.0, BIN_R + 0.12), (0.65, BIN_R + 0.12)], 20, m["concrete"])
        # Galvanized corrugated cylinder wall + conical peaked roof + peak ventilator cap
        cyl(bx, WZ_C, [
            (0.65, BIN_R), (BIN_EAVE, BIN_R),
            (BIN_EAVE + 0.10, BIN_R + 0.14), (BIN_PEAK, 0.45),
            (BIN_PEAK + 0.45, 0.45), (BIN_PEAK + 0.72, 0.0),
        ], 20, m["galv"])
        # Horizontal corrugation / stiffener rings every 1.4 m up the bin wall
        for ry in [1.6 + 1.45 * k for k in range(7)]:
            cyl(bx, WZ_C, [(ry - 0.05, BIN_R + 0.04), (ry + 0.05, BIN_R + 0.04)], 20, m["galv_rib"], solid=False)
        # Vertical roof seam ribs (8 radial beams from eave to peak)
        import math
        for k in range(8):
            a = math.tau * k / 8
            x0, z0 = bx + math.cos(a) * (BIN_R + 0.08), WZ_C + math.sin(a) * (BIN_R + 0.08)
            x1, z1 = bx + math.cos(a) * 0.46, WZ_C + math.sin(a) * 0.46
            b.beam((x0, BIN_EAVE + 0.12, z0), (x1, BIN_PEAK + 0.04, z1), 0.06, 0.06, m["galv_rib"])
        # Steel inspection ladder up the front face of each bin
        for dx in (-0.22, 0.22):
            b.box((bx + dx, (0.65 + BIN_EAVE) / 2, WZ_C + BIN_R + 0.14), (0.05, BIN_EAVE - 0.65, 0.05), m["steel"])
        for ry in [1.1 + 0.55 * k for k in range(17)]:
            b.box((bx, ry, WZ_C + BIN_R + 0.14), (0.44, 0.04, 0.04), m["steel"])

    # --- Overhead steel catwalk truss & angled distributor grain spouts from headhouse to bins ---
    CAT_Y = BIN_PEAK + 1.15
    # Two horizontal truss girders from workhouse east face (x = +1.0) across both bin peaks to x = +10.5
    for dz in (-0.42, 0.42):
        b.box((5.7, CAT_Y, WZ_C + dz), (9.6, 0.14, 0.12), m["steel"])
        b.box((5.7, CAT_Y + 1.05, WZ_C + dz), (9.6, 0.08, 0.08), m["steel"])
        for kx in [1.6 + 1.45 * k for k in range(7)]:
            b.box((kx, CAT_Y + 0.52, WZ_C + dz), (0.07, 1.05, 0.07), m["steel"])
    b.box((5.7, CAT_Y + 0.02, WZ_C), (9.6, 0.06, 0.80), m["galv_rib"])
    # Support trestles sitting solidly on the bin peak rings
    for bx in bin_xs:
        for dx in (-0.32, 0.32):
            b.box((bx + dx, (BIN_PEAK + 0.35 + CAT_Y) / 2, WZ_C), (0.10, CAT_Y - (BIN_PEAK + 0.35), 0.80), m["steel"])
    # Angled galvanized distributor grain spouts fanning out from the headhouse cupola to every bin peak!
    for bx in bin_xs:
        b.beam((WX_C + 2.1, 21.0, WZ_C), (bx, BIN_PEAK + 0.30, WZ_C), 0.32, 0.32, m["galv"])
    # West spout to concrete silo gallery
    b.beam((WX_C - 2.1, 21.2, WZ_C), (-7.2, SILO_H + 1.9, WZ_C), 0.32, 0.32, m["galv"])

    # --- Front (+Z) drive-through grain truck dump shed (clear drive lane along X) ---
    # Sits right in front of the workhouse: x = -6.0 .. +2.6 (8.6 m long), z = +2.0 .. +6.2 (4.2 m wide)
    DS_X0, DS_X1 = -5.6, 2.2
    DS_Z0, DS_Z1 = 2.0, 6.2
    DS_CX, DS_CZ = (DS_X0 + DS_X1) / 2, (DS_Z0 + DS_Z1) / 2
    DS_H = 4.60                    # 4.4 m clear vertical truck height under lintel!
    T = 0.24
    # Front south wall of dump shed (+Z = 6.2, solid steel siding with high clerestory window strip)
    b.wall("x", DS_Z1 - T / 2, DS_X0, DS_X1, DS_H, m["galv"],
           gaps=[(DS_CX, 4.6, 3.0, 3.9)], thick=T)
    b.box((DS_CX, 3.45, DS_Z1 - T / 2), (4.6, 0.9, 0.05), m["glass"])
    b.hit((DS_CX, 3.45, DS_Z1 - T / 2), (4.6, 0.9, 0.12))
    # Rear north wall segments between workhouse and shed ends (west of workhouse edge x = -5.4)
    # Drive-through lane is OPEN at BOTH east (x = +2.2) and west (x = -5.6) ends: 3.7 m wide x 4.3 m high!
    for end_x in (DS_X0 + T / 2, DS_X1 - T / 2):
        # Overhead portal header beam, steel corner posts, and upper sloped cheek closing the shed roof
        b.box((end_x, DS_H - 0.22, DS_CZ), (T + 0.06, 0.44, DS_Z1 - DS_Z0), m["coop_green"], solid=True)
        for pz in (DS_Z0 + 0.16, DS_Z1 - 0.16):
            b.box((end_x, DS_H / 2, pz), (0.30, DS_H, 0.30), m["steel"], solid=True)
        b.slab(
            [(end_x - T / 2, DS_Z0), (end_x + T / 2, DS_Z0), (end_x + T / 2, DS_Z1), (end_x - T / 2, DS_Z1)],
            DS_H, DS_H + 1.0, m["galv"], solid=True,
            bottom_y=[DS_H, DS_H, DS_H, DS_H],
            top_y=[DS_H + 0.98, DS_H + 0.98, DS_H + 0.02, DS_H + 0.02],
        )
    # Sloped corrugated metal shed roof over the truck dump tunnel
    b.slab(
        [(DS_X0 - 0.30, DS_Z0), (DS_X1 + 0.30, DS_Z0), (DS_X1 + 0.30, DS_Z1 + 0.35), (DS_X0 - 0.30, DS_Z1 + 0.35)],
        DS_H, DS_H + 1.15, m["roof"], solid=True,
        bottom_y=[DS_H + 0.95, DS_H + 0.95, DS_H - 0.05, DS_H - 0.05],
        top_y=[DS_H + 1.12, DS_H + 1.12, DS_H + 0.12, DS_H + 0.12],
    )
    # Recessed dark-iron floor grain-dump grate right in the drive-through lane
    b.box((WX_C, 0.05, DS_CZ), (3.4, 0.04, 2.2), m["dark"])
    for gx in [WX_C - 1.5 + 0.30 * k for k in range(11)]:
        b.box((gx, 0.075, DS_CZ), (0.06, 0.03, 2.15), m["steel"])

    # --- Attached walk-in scale-house / co-op office on the south-west corner (x = -10.8..-6.2, z = +2.4..+6.0) ---
    OF_X0, OF_X1 = -10.6, -6.2     # 4.4 m wide (leaves clear gap? No, sits right beside west entry of dump lane!)
    # Wait: the truck lane runs along X through x = -5.6! If the office sat at x = -10.6..-6.2, z = +2.4..+6.0,
    # it would BLOCK trucks driving out the west end of the dump shed!
    # Put the scale-house office SOUTH-EAST or SOUTH of the dump shed? No: put it on the EAST side of the front yard
    # clear of the lane, OR put the scale-house attached to the FRONT-SOUTH face of the dump shed at x = -5.6..-1.2,
    # OR even better: put the scale-house right along the SOUTH-EAST apron at x = +3.6..+8.2, z = +2.4..+5.8
    # (Wait: trucks drive through x = -5.6..+2.2 along X! If we put the office at x = +3.6..+8.2 it would block east exit too!)
    # SOLUTION: Put the scale-house directly in FRONT (south) of the concrete silos at x = -11.4..-7.0, z = +2.2..+5.8,
    # AND orient the truck dump shed drive-through along Z? No — even cleaner:
    # Put the truck dump shed on the EAST front (x = +1.2..+5.8, z = +1.8..+6.2) with open drive-through along X? No, along Z!
    # Look how clean a north-south or front-facing office is:
    # Keep the dump shed at x = -5.6..+2.2, z = +2.0..+6.2 with open east AND west drive-through exits,
    # and attach the small walk-in scale-house office to the SOUTH wall of the dump shed (x = -5.4..-1.4, z = +6.2..+9.4)
    # facing +Z street, with a weigh-window looking straight north into the dump lane! Zero lane blockage!
    OF_X0, OF_X1 = -5.4, -1.2      # 4.2 m wide
    OF_Z0, OF_Z1 = 6.2, 9.4        # 3.2 m deep, attached cleanly to the dump shed's south wall
    OF_CX, OF_CZ = (OF_X0 + OF_X1) / 2, (OF_Z0 + OF_Z1) / 2
    OF_H = 3.15
    # Extend concrete pad under the scale-house office
    b.box((OF_CX, -0.23, OF_CZ), (OF_X1 - OF_X0 + 0.6, 0.54, OF_Z1 - OF_Z0 + 0.6), m["concrete_dark"], solid=True)
    b.box((OF_CX, 0.03, OF_CZ), (OF_X1 - OF_X0 - 0.3, 0.04, OF_Z1 - OF_Z0 - 0.3), m["asphalt"])
    # Office walls: open walk-in front door (1.10 x 2.15 m) + wide front window + east side window
    b.wall("x", OF_Z1 - T / 2, OF_X0, OF_X1, OF_H, m["trim"],
           gaps=[(-4.35, 1.10, 0.0, 2.15), (-2.35, 1.45, 0.95, 2.15)], thick=T)
    b.box((-2.35, 1.55, OF_Z1 - T / 2), (1.45, 1.20, 0.05), m["glass"])
    b.hit((-2.35, 1.55, OF_Z1 - T / 2), (1.45, 1.20, 0.12))
    b.wall("z", OF_X0 + T / 2, OF_Z0, OF_Z1 - T, OF_H, m["trim"], thick=T)
    b.wall("z", OF_X1 - T / 2, OF_Z0, OF_Z1 - T, OF_H, m["trim"],
           gaps=[(OF_CZ, 1.30, 0.95, 2.15)], thick=T)
    b.box((OF_X1 - T / 2, 1.55, OF_CZ), (0.05, 1.20, 1.30), m["glass"])
    b.hit((OF_X1 - T / 2, 1.55, OF_CZ), (0.12, 1.20, 1.30))
    # Door & window green trim + flat overhanging office roof with green fascia
    for sgn in (-1, 1):
        b.box((-4.35 + sgn * 0.60, 1.075, OF_Z1 + 0.02), (0.10, 2.15, 0.06), m["coop_green"])
    b.box((-4.35, 2.21, OF_Z1 + 0.02), (1.30, 0.12, 0.06), m["coop_green"])
    b.box((OF_CX, OF_H + 0.10, OF_CZ + 0.15), (OF_X1 - OF_X0 + 0.65, 0.22, OF_Z1 - OF_Z0 + 0.75), m["coop_green"], solid=True)
    b.box((OF_CX, OF_H + 0.24, OF_CZ + 0.15), (OF_X1 - OF_X0 + 0.55, 0.08, OF_Z1 - OF_Z0 + 0.65), m["roof"])

    notes = (
        "Midwest kit country grain elevator (~26.8 x 14.3 x 23.2 m): central slip-form concrete "
        "workhouse and 22.8 m headhouse cupola, twin 16.4 m concrete silos on the west, two 13.0 m "
        "corrugated galvanized steel grain bins on the east linked by an overhead catwalk truss and "
        "angled distributor spouts, open drive-through truck dump shed (4.4 m clearance along X) with "
        "floor grate, and walk-in south scale-house office (1.10 x 2.15 m doorway). Front faces +Z; "
        "zero on ground at apron centre. Solid collider: `solid-colonly`."
    )
    parts = [b.seen, b.solid]
    record = oc.export("kit_grain_elevator", parts, notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_grain_elevator", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0, 9.5, 0.5)))


if __name__ == "__main__":
    build()
