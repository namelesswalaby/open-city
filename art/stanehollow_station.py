"""Standing List Round 12: Stanehollow Branch Station (`stanehollow_station`).

Design sheet: staging/gemini/design_stanehollow_station.md
1868 Stanehollow branch-line quarry stone station and stone-loading dock
(`mods/base/lore/city.md:656-663`: "The station is at the top of the hill and the village at
the bottom. The line was laid for the stone, to the pit's level; the passengers were an
afterthought"):
  * Raised flagged limestone platform (x = -10.0..+10.0, z = -4.8..-1.6, y = 0.48 m) with
    dressed limestone coping, gentle walkable sloped access ramps at both west & east ends,
    Victorian cast-iron platform lamps, slatted oak waiting bench, and freestanding blank
    running-in station nameboard (`sign_panel`).
  * 10.2 x 5.6 m coursed quarry-limestone station house (x = -8.2..+2.0, z = -1.8..+3.8)
    with alternating dressed quoins, split Welsh-slate gable roof, paired stone gable
    chimneys with terracotta pots, projecting +Z entrance gable porch with walkable sloped
    stone ramp & blank station signboard (`sign_panel`), and -Z timber-bracketed Welsh-slate
    passenger canopy with scalloped cream valance.
  * Walkable ticket & waiting room (`DECK_Y = 0.48 m`) via open front (+Z) and trackside (-Z)
    doorways: timber-and-glass ticket window & parcel counter, cast-iron potbelly stove with
    flue, oak waiting benches, and blank timetable board (`sign_panel`).
  * East dressed-stone freight loading dock (x = +2.0..+8.2, z = -4.6..+2.6, y = 1.08 m)
    stocked with strapped cut-limestone ashlar blocks, served by a towering 7.55 m
    hand-cranked heavy-timber & wrought-iron quarry jib crane with winding drum, chain hook,
    and diagonal backstays.
  * Origin on ground at middle (y = 0.00 m), +Z Station Street approach, -Z branch trackside.
  * Blank `sign_panel` geometry only (zero text). 2 parts: `stanehollow_station` + `solid-colonly`.

Run with:  python3 art/build.py stanehollow_station
Writes mods/base/models/stanehollow_station.glb and art/data/stanehollow_station_*.
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build

COLOURS = {
    "stone": "#8b8982",
    "stone_dark": "#696761",
    "stone_dressed": "#b7b3a8",
    "ashlar_cut": "#c8c4b8",
    "flags": "#7e7c74",
    "slate": "#383e45",
    "terracotta": "#a45740",
    "rail_green": "#234031",
    "cream": "#ece5d5",
    "timber": "#664b33",
    "timber_dark": "#423020",
    "oak": "#96714a",
    "iron": "#282c32",
    "brass": "#c89f3d",
    "glass": "#3e5665",
    "lamp": "#f9ebb4",
    "sign_panel": "#f0ebe0",
}


class StationBuild(Build):
    def __init__(self, name, mats):
        super().__init__(name)
        self.mats = mats
        self.first = mats["stone"]

    def _m(self, mat):
        return self.mats[mat] if isinstance(mat, str) else mat

    def box(self, c, s, material, solid=False, seen=True):
        super().box(c, s, self._m(material), solid=solid, seen=seen)

    def beam(self, a, b, width, height, material, solid=False, seen=True):
        super().beam(a, b, width, height, self._m(material), solid=solid, seen=seen)

    def slab(self, outline, y0, y1, material, solid=False, seen=True, top_y=None, bottom_y=None):
        super().slab(outline, y0, y1, self._m(material), solid=solid, seen=seen, top_y=top_y, bottom_y=bottom_y)

    def gable(self, c, s, rise, material, ridge="x", ends=None, solid=True):
        super().gable(c, s, rise, self._m(material), ridge=ridge, ends=self._m(ends) if ends else None, solid=solid)


def _seg(b, axis, fixed, a0, a1, y0, y1, thick, mat, solid=True):
    am = 0.5 * (a0 + a1)
    al = a1 - a0
    ym = 0.5 * (y0 + y1)
    yh = y1 - y0
    if al < 0.03 or yh < 0.03:
        return
    if axis == "x":
        b.box((am, ym, fixed), (al, yh, thick), mat, solid=solid)
    else:
        b.box((fixed, ym, am), (thick, yh, al), mat, solid=solid)


def _wall_with_openings(b, axis, fixed, lo, hi, y0, y1, thick, mat, openings, solid=True):
    ops = sorted(openings, key=lambda o: o[0])
    cur = lo
    for a0, a1, oy0, oy1 in ops:
        if a0 > cur + 0.01:
            _seg(b, axis, fixed, cur, a0, y0, y1, thick, mat, solid)
        if oy0 > y0 + 0.01:
            _seg(b, axis, fixed, a0, a1, y0, oy0, thick, mat, solid)
        if oy1 < y1 - 0.01:
            _seg(b, axis, fixed, a0, a1, oy1, y1, thick, mat, solid)
        cur = a1
    if cur < hi - 0.01:
        _seg(b, axis, fixed, cur, hi, y0, y1, thick, mat, solid)


def _station_window(b, axis, fixed, center, y0, y1, width, wall_thick, sign_out=1.0):
    ym = 0.5 * (y0 + y1)
    h = y1 - y0
    f = 0.07
    if axis == "x":
        b.box((center, y1 + 0.11, fixed + sign_out * 0.03), (width + 0.34, 0.20, wall_thick + 0.08), "stone_dressed", solid=False)
        b.box((center, y0 - 0.06, fixed + sign_out * 0.05), (width + 0.24, 0.12, wall_thick + 0.12), "stone_dressed", solid=False)
        b.box((center, ym, fixed), (width - 0.08, h - 0.08, 0.04), "glass", solid=False)
        for sx in (-1, 1):
            b.box((center + sx * (width * 0.5 - f * 0.5), ym, fixed), (f, h, wall_thick * 0.55), "cream", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5, ym):
            b.box((center, sy, fixed), (width, 0.055, wall_thick * 0.55), "cream", solid=False)
        b.box((center, ym, fixed), (0.05, h - 0.08, 0.07), "cream", solid=False)
    else:
        b.box((fixed + sign_out * 0.03, y1 + 0.11, center), (wall_thick + 0.08, 0.20, width + 0.34), "stone_dressed", solid=False)
        b.box((fixed + sign_out * 0.05, y0 - 0.06, center), (wall_thick + 0.12, 0.12, width + 0.24), "stone_dressed", solid=False)
        b.box((fixed, ym, center), (0.04, h - 0.08, width - 0.08), "glass", solid=False)
        for sz in (-1, 1):
            b.box((fixed, ym, center + sz * (width * 0.5 - f * 0.5)), (wall_thick * 0.55, h, f), "cream", solid=False)
        for sy in (y0 + f * 0.5, y1 - f * 0.5, ym):
            b.box((fixed, sy, center), (wall_thick * 0.55, 0.055, width), "cream", solid=False)
        b.box((fixed, ym, center), (0.07, h - 0.08, 0.05), "cream", solid=False)


def _platform_lamp(b, x, y0, z):
    """Victorian cast-iron branch-line station lamp post with glowing lantern."""
    b.box((x, y0 + 0.28, z), (0.24, 0.56, 0.24), "iron", solid=True)
    b.box((x, y0 + 1.55, z), (0.10, 2.05, 0.10), "iron", solid=True)
    b.box((x, y0 + 2.58, z), (0.42, 0.06, 0.06), "iron", solid=False)
    b.box((x, y0 + 2.86, z), (0.34, 0.42, 0.34), "lamp", solid=False)
    b.box((x, y0 + 3.10, z), (0.44, 0.10, 0.44), "iron", solid=False)
    b.box((x, y0 + 3.22, z), (0.12, 0.16, 0.12), "iron", solid=False)


def _station_bench(b, cx, y0, cz):
    """Cast-iron and slatted-oak branch-line waiting bench facing -Z."""
    b.box((cx, y0 + 0.44, cz), (2.10, 0.07, 0.48), "oak", solid=True)
    b.box((cx, y0 + 0.80, cz + 0.20), (2.10, 0.36, 0.06), "oak", solid=False)
    for sx in (-0.88, 0.0, 0.88):
        b.box((cx + sx, y0 + 0.22, cz), (0.08, 0.44, 0.44), "iron", solid=False)


def _quarry_jib_crane(b, cx, y_dock, cz):
    """Towering 7.55 m hand-cranked heavy-timber & wrought-iron quarry jib crane on stone dock."""
    # Heavy cast-iron slewing base pedestal bolted to dock top (y_dock = 1.08 m)
    b.box((cx, y_dock + 0.14, cz), (1.16, 0.28, 1.16), "iron", solid=True)
    # Main vertical heavy-oak crane king-post mast (y = y_dock+0.28 .. y_dock+5.10 -> 6.18 m)
    mast_top = y_dock + 5.10
    b.box((cx, 0.5 * (y_dock + 0.28 + mast_top), cz), (0.36, 4.84, 0.36), "timber_dark", solid=True)
    # Cast-iron collar straps around mast
    for hy in (y_dock + 1.10, y_dock + 2.60, mast_top - 0.18):
        b.box((cx, hy, cz), (0.42, 0.14, 0.42), "iron", solid=False)
    # Two heavy timber diagonal backstays anchored firmly to the stone dock (+X and +Z corners)
    b.beam((cx, mast_top - 0.20, cz), (cx + 2.40, y_dock + 0.08, cz + 1.65), 0.22, 0.22, "timber", solid=True)
    b.beam((cx, mast_top - 0.20, cz), (cx - 2.10, y_dock + 0.08, cz + 2.05), 0.22, 0.22, "timber", solid=True)
    # Iron anchor shoes at the feet of the backstays
    b.box((cx + 2.40, y_dock + 0.10, cz + 1.65), (0.44, 0.20, 0.44), "iron", solid=False)
    b.box((cx - 2.10, y_dock + 0.10, cz + 2.05), (0.44, 0.20, 0.44), "iron", solid=False)

    # Long angled oak jib boom swinging out over the -Z branch track (up to y = 7.55 m!)
    tip_x = cx - 0.45
    tip_y = y_dock + 6.45  # 7.53 m
    tip_z = cz - 3.65
    b.beam((cx, y_dock + 0.85, cz - 0.12), (tip_x, tip_y, tip_z), 0.24, 0.26, "timber", solid=False)
    # Iron tie rod from mast head to jib boom tip
    b.beam((cx, mast_top, cz), (tip_x, tip_y, tip_z), 0.06, 0.06, "iron", solid=False)
    # Pulley sheave wheel at boom tip + hanging iron lifting chain & quarry ashlar block sling!
    b.box((tip_x, tip_y - 0.08, tip_z), (0.14, 0.44, 0.44), "iron", solid=False)
    b.box((tip_x, tip_y - 1.50, tip_z), (0.06, 2.75, 0.06), "iron", solid=False)
    b.box((tip_x, tip_y - 2.95, tip_z), (0.24, 0.34, 0.24), "iron", solid=False)

    # Hand-cranked cast-iron winch gear drum & crank handle on mast base
    b.box((cx + 0.28, y_dock + 1.08, cz - 0.22), (0.48, 0.42, 0.42), "iron", solid=False)
    b.box((cx + 0.56, y_dock + 1.08, cz - 0.22), (0.08, 0.68, 0.68), "iron", solid=False)
    b.box((cx + 0.66, y_dock + 1.32, cz - 0.22), (0.24, 0.06, 0.06), "brass", solid=False)


def build():
    oc.reset()
    shiny = ("glass", "brass", "lamp")
    mats = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.90) for k, v in COLOURS.items()}
    for role, col, strength in (
        ("glass", (0.44, 0.58, 0.68, 1.0), 0.14),
        ("lamp", (1.00, 0.92, 0.66, 1.0), 1.90),
    ):
        bsdf = mats[role].node_tree.nodes.get("Principled BSDF")
        for inp in ("Emission Color", "Emission"):
            if inp in bsdf.inputs:
                bsdf.inputs[inp].default_value = col
                break
        if "Emission Strength" in bsdf.inputs:
            bsdf.inputs["Emission Strength"].default_value = strength

    b = StationBuild("stanehollow_station", mats)

    DECK_Y = 0.48   # continuous raised platform & station floor level
    DOCK_Y = 1.08   # east stone-loading freight dock level
    EAVE_Y = 3.85
    RIDGE_Y = 5.95
    WT = 0.38

    # Station House: x = -8.20..+2.00 (10.2 m), z = -1.80..+3.80 (5.6 m)
    SX0, SX1 = -8.20, 2.00
    SZ0, SZ1 = -1.80, 3.80
    SCX = 0.5 * (SX0 + SX1)  # -3.10
    SCZ = 0.5 * (SZ0 + SZ1)  # +1.00
    SW = SX1 - SX0           # 10.20
    SD = SZ1 - SZ0           #  5.60

    # ── 1. Ground Apron, Raised Limestone Platform & Walkable Sloped Ramps ────────
    # Ground gravel/flagged arrival pad under entire footprint
    b.box((0.0, 0.02, 0.25), (21.0, 0.04, 10.8), "stone_dark", solid=True)

    # Raised Flagged Limestone Platform (-Z trackside, x = -8.40..+8.40, z = -4.80..+3.80 -> under station & platform)
    # Platform strip along trackside (-Z, x = -8.40..+2.00, z = -4.80..-1.80, y = 0.00..0.48)
    b.box((-3.20, DECK_Y * 0.5, -3.30), (10.40, DECK_Y, 3.00), "flags", solid=True)
    # Station house raised stone plinth slab (x = -8.20..+2.00, z = -1.80..+3.80, y = 0.00..0.48)
    b.box((SCX, DECK_Y * 0.5, SCZ), (SW + 0.16, DECK_Y, SD + 0.16), "stone_dark", solid=True)
    b.box((SCX, DECK_Y - 0.02, SCZ), (SW - 0.30, 0.04, SD - 0.30), "flags", solid=True)
    # Dressed limestone platform trackside coping edge (z = -4.80, y = 0.44..0.50)
    b.box((-3.20, DECK_Y - 0.02, -4.64), (10.50, 0.10, 0.36), "stone_dressed", solid=False)

    # West (-X) walkable sloped limestone platform access ramp (x = -10.20..-8.40, z = -4.80..-1.80, y = 0.04..0.48)
    b.slab(
        [(-10.20, -1.80), (-8.40, -1.80), (-8.40, -4.80), (-10.20, -4.80)],
        y0=0.0,
        y1=DECK_Y,
        material="flags",
        solid=True,
        seen=True,
        bottom_y=[0.0, 0.0, 0.0, 0.0],
        top_y=[0.04, DECK_Y, DECK_Y, 0.04],
    )
    # Front (+Z) Station Street wide sloped stone entrance ramp up to waiting-room door (x = -4.40..-1.80, z = +3.80..+5.30)
    b.slab(
        [(-4.40, 5.30), (-1.80, 5.30), (-1.80, 3.80), (-4.40, 3.80)],
        y0=0.0,
        y1=DECK_Y,
        material="stone_dressed",
        solid=True,
        seen=True,
        bottom_y=[0.0, 0.0, 0.0, 0.0],
        top_y=[0.04, 0.04, DECK_Y, DECK_Y],
    )
    # Cheek curbs flanking front entrance ramp
    for rx in (-4.48, -1.72):
        b.box((rx, 0.28, 4.55), (0.18, 0.56, 1.52), "stone_dressed", solid=True)

    # ── 2. Coursed Quarry-Limestone Station House Walls (y = 0.48..3.85 m) ───────
    # Front (+Z) Station Street wall: open 1.50 x 2.30 m main doorway (x = -3.85..-2.35) + two waiting windows
    _wall_with_openings(
        b, "x", SZ1 - WT * 0.5, SX0, SX1, DECK_Y, EAVE_Y, WT, "stone",
        openings=[
            (-7.00, -5.60, DECK_Y + 0.90, DECK_Y + 2.25),
            (-3.85, -2.35, DECK_Y, DECK_Y + 2.30),
            (-0.40, 1.00, DECK_Y + 0.90, DECK_Y + 2.25),
        ],
    )
    # Rear (-Z) trackside platform wall: open 1.50 x 2.30 m platform doorway (-3.85..-2.35) + two platform windows
    _wall_with_openings(
        b, "x", SZ0 + WT * 0.5, SX0, SX1, DECK_Y, EAVE_Y, WT, "stone",
        openings=[
            (-7.00, -5.60, DECK_Y + 0.90, DECK_Y + 2.25),
            (-3.85, -2.35, DECK_Y, DECK_Y + 2.30),
            (-0.40, 1.00, DECK_Y + 0.90, DECK_Y + 2.25),
        ],
    )
    # West (-X) gable wall: centered waiting-room window
    _wall_with_openings(
        b, "z", SX0 + WT * 0.5, SZ0, SZ1, DECK_Y, EAVE_Y, WT, "stone",
        openings=[(0.30, 1.70, DECK_Y + 0.90, DECK_Y + 2.25)],
    )
    # East (+X) gable wall facing the stone-loading dock: solid stone with freight checker's window
    _wall_with_openings(
        b, "z", SX1 - WT * 0.5, SZ0, SZ1, DECK_Y, EAVE_Y, WT, "stone",
        openings=[(0.30, 1.70, DECK_Y + 1.05, DECK_Y + 2.30)],
    )

    # Dressed limestone corner quoins on all 4 station house corners
    for iy in range(8):
        qy = DECK_Y + 0.24 + iy * 0.42
        lx = 0.44 if iy % 2 == 0 else 0.26
        lz = 0.26 if iy % 2 == 0 else 0.44
        for sx, cx in ((-1, SX0), (1, SX1)):
            for sz, cz in ((-1, SZ0), (1, SZ1)):
                b.box((cx - sx * (lx * 0.5 - 0.02), qy, cz - sz * (lz * 0.5 - 0.02)), (lx, 0.34, lz), "stone_dressed", solid=False)

    # Windows
    for wx in (-6.30, 0.30):
        _station_window(b, "x", SZ1 - WT * 0.5, wx, DECK_Y + 0.90, DECK_Y + 2.25, 1.40, WT, sign_out=1.0)
        _station_window(b, "x", SZ0 + WT * 0.5, wx, DECK_Y + 0.90, DECK_Y + 2.25, 1.40, WT, sign_out=-1.0)
    _station_window(b, "z", SX0 + WT * 0.5, 1.00, DECK_Y + 0.90, DECK_Y + 2.25, 1.40, WT, sign_out=-1.0)
    _station_window(b, "z", SX1 - WT * 0.5, 1.00, DECK_Y + 1.05, DECK_Y + 2.30, 1.40, WT, sign_out=1.0)

    # Open Station Street (+Z) & Trackside (-Z) railway-green doorway frames & pinned doors
    for sz, fz in ((1.0, SZ1), (-1.0, SZ0)):
        b.box((-3.10, DECK_Y + 2.40, fz + sz * 0.03), (1.92, 0.22, WT + 0.10), "stone_dressed", solid=False)
        for dx in (-3.85, -2.35):
            b.box((dx, DECK_Y + 1.15, fz - sz * 0.14), (0.09, 2.30, 0.30), "rail_green", solid=False)
        b.box((-4.52, DECK_Y + 1.14, fz + sz * 0.06), (1.24, 2.26, 0.07), "rail_green", solid=False)

    # ── 3. Split Welsh-Slate Gable Roof, Paired Stone Chimneys, Front Porch & Track Canopy ─
    b.gable((SCX, EAVE_Y, SCZ), (SW, SD), RIDGE_Y - EAVE_Y, "stone", ridge="x", ends="stone", solid=True)
    # Front (+Z) Welsh-slate slope
    b.slab(
        [(SX0 - 0.30, SZ1 + 0.38), (SX1 + 0.30, SZ1 + 0.38), (SX1 + 0.30, SCZ), (SX0 - 0.30, SCZ)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[EAVE_Y - 0.10, EAVE_Y - 0.10, RIDGE_Y, RIDGE_Y],
        top_y=[EAVE_Y + 0.06, EAVE_Y + 0.06, RIDGE_Y + 0.16, RIDGE_Y + 0.16],
    )
    # Rear (-Z) Welsh-slate slope
    b.slab(
        [(SX0 - 0.30, SCZ), (SX1 + 0.30, SCZ), (SX1 + 0.30, SZ0 - 0.38), (SX0 - 0.30, SZ0 - 0.38)],
        y0=EAVE_Y - 0.10,
        y1=RIDGE_Y + 0.16,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[RIDGE_Y, RIDGE_Y, EAVE_Y - 0.10, EAVE_Y - 0.10],
        top_y=[RIDGE_Y + 0.16, RIDGE_Y + 0.16, EAVE_Y + 0.06, EAVE_Y + 0.06],
    )
    b.box((SCX, RIDGE_Y + 0.18, SCZ), (SW + 0.64, 0.14, 0.24), "stone_dressed", solid=False)

    # Paired Dressed Quarry-Stone Gable Chimneys with Terracotta Pots (y = 5.40..6.90 m)
    for chx in (SX0 + 0.52, SX1 - 0.52):
        b.box((chx, 5.95, SCZ), (0.86, 1.70, 1.06), "stone", solid=True)
        b.box((chx, 6.84, SCZ), (0.98, 0.14, 1.18), "stone_dressed", solid=False)
        for pz in (-0.24, 0.24):
            b.box((chx, 7.06, SCZ + pz), (0.24, 0.36, 0.24), "terracotta", solid=False)

    # Front (+Z) Station Street Projecting Gable Porch Canopy over Entrance Ramp (x = -5.10..-1.10, z = +3.80..+5.30)
    for px in (-4.85, -1.35):
        b.box((px, 0.28, 5.12), (0.34, 0.48, 0.34), "stone_dressed", solid=True)
        b.box((px, 1.98, 5.12), (0.18, 2.94, 0.18), "rail_green", solid=True)
    b.box((-3.10, 3.48, 5.12), (3.92, 0.22, 0.22), "rail_green", solid=True)
    b.gable((-3.10, 3.58, 4.52), (4.10, 1.66), 1.12, "slate", ridge="z", ends="cream", solid=True)

    # Rear (-Z) Trackside Timber-Bracketed Passenger Canopy with Scalloped Cream Valance (x = -8.40..+2.20, z = -4.55..-1.75)
    for px in (-7.90, -4.70, -1.50, 1.70):
        b.box((px, DECK_Y + 0.18, -4.35), (0.28, 0.36, 0.28), "stone_dressed", solid=True)
        b.box((px, DECK_Y + 1.62, -4.35), (0.16, 2.58, 0.16), "rail_green", solid=True)
        b.beam((px, DECK_Y + 2.30, -4.35), (px, DECK_Y + 2.95, -3.55), 0.10, 0.10, "rail_green", solid=False)
    b.box((-3.10, DECK_Y + 2.95, -4.35), (10.50, 0.20, 0.18), "rail_green", solid=True)
    # Sloped Welsh-slate trackside canopy roof
    b.slab(
        [(-8.40, -1.72), (2.20, -1.72), (2.20, -4.65), (-8.40, -4.65)],
        y0=DECK_Y + 2.85,
        y1=DECK_Y + 3.52,
        material="slate",
        solid=True,
        seen=True,
        bottom_y=[DECK_Y + 3.38, DECK_Y + 3.38, DECK_Y + 2.88, DECK_Y + 2.88],
        top_y=[DECK_Y + 3.52, DECK_Y + 3.52, DECK_Y + 3.02, DECK_Y + 3.02],
    )
    # Signature Victorian railway cream serrated valance along trackside canopy edge!
    b.box((-3.10, DECK_Y + 2.80, -4.62), (10.56, 0.22, 0.05), "cream", solid=False)
    for vx in range(-8, 3):
        b.box((vx + 0.10, DECK_Y + 2.66, -4.62), (0.18, 0.12, 0.05), "cream", solid=False)

    # Trackside Platform Furnishings: Under-canopy pendant globes, flanking Victorian lamps & benches
    for lx in (-6.20, -3.10, -0.10):
        b.box((lx, DECK_Y + 2.86, -3.15), (0.06, 0.36, 0.06), "iron", solid=False)
        b.box((lx, DECK_Y + 2.62, -3.15), (0.24, 0.24, 0.24), "lamp", solid=False)
    _platform_lamp(b, -8.55, 0.04, -4.55)
    _platform_lamp(b, 2.45, DOCK_Y, -4.25)
    _station_bench(b, -6.20, DECK_Y, -2.35)
    _station_bench(b, -0.10, DECK_Y, -2.35)

    # ── 4. Walkable Station Waiting Room & Ticket Office Interior (y = 0.48 m) ───
    # Timber-and-glass ticket office partition & parcel counter along east end (x = -0.70..+1.60)
    b.box((-0.70, DECK_Y + 0.56, 1.00), (0.42, 1.08, 4.60), "oak", solid=True)
    b.box((-0.70, DECK_Y + 1.12, 1.00), (0.56, 0.08, 4.72), "timber_dark", solid=False)
    # Cast-iron potbelly coal stove & vertical flue pipe along west interior wall
    b.box((-7.25, DECK_Y + 0.62, 2.55), (0.58, 1.16, 0.58), "iron", solid=True)
    b.box((-7.25, DECK_Y + 2.35, 2.55), (0.16, 2.40, 0.16), "iron", solid=False)
    # Interior oak waiting benches against north & south walls
    b.box((-6.20, DECK_Y + 0.44, 3.10), (2.10, 0.07, 0.48), "oak", solid=True)
    b.box((-6.20, DECK_Y + 0.44, -1.10), (2.10, 0.07, 0.48), "oak", solid=True)

    # ── 5. East Dressed-Stone Loading Dock & Towering 7.55 m Quarry Jib Crane ────
    # Heavy dressed-limestone freight loading dock (x = +2.00..+8.20, z = -4.60..+2.60, y = 0.04..1.08 m)
    b.box((5.10, DOCK_Y * 0.5, -1.00), (6.20, DOCK_Y, 7.20), "stone", solid=True)
    b.box((5.10, DOCK_Y - 0.04, -1.00), (6.36, 0.12, 7.36), "stone_dressed", solid=False)
    # East (+X) walkable sloped cart/ramp access up onto the stone dock (x = +8.20..+10.20, z = -1.60..+2.60)
    b.slab(
        [(8.20, 2.60), (10.20, 2.60), (10.20, -1.60), (8.20, -1.60)],
        y0=0.0,
        y1=DOCK_Y,
        material="flags",
        solid=True,
        seen=True,
        bottom_y=[0.0, 0.0, 0.0, 0.0],
        top_y=[DOCK_Y, 0.04, 0.04, DOCK_Y],
    )
    # Stacked strapped cut-limestone ashlar quarry blocks awaiting flatcars on the dock!
    for bx, bz, bw, bh, bd in (
        (3.25, -3.15, 1.35, 0.72, 0.88),
        (3.25, -1.95, 1.35, 0.72, 0.88),
        (3.25, -2.55, 1.25, 0.68, 0.82),
        (7.05, 1.45, 1.40, 0.76, 0.92),
    ):
        by = DOCK_Y + bh * 0.5 + (0.72 if bz == -2.55 else 0.0)
        b.box((bx, by, bz), (bw, bh, bd), "ashlar_cut", solid=True)
        # Iron shipping bands around cut stone blocks
        b.box((bx - 0.34, by, bz), (0.05, bh + 0.04, bd + 0.04), "iron", solid=False)
        b.box((bx + 0.34, by, bz), (0.05, bh + 0.04, bd + 0.04), "iron", solid=False)

    # Towering 7.55 m hand-cranked heavy-timber & wrought-iron quarry jib crane!
    _quarry_jib_crane(b, 5.45, DOCK_Y, -2.25)

    # ── 6. Blank Sign Panels (Zero Text) ──────────────────────────────────────────
    # sign_panel 1: forest-green-framed station nameboard centered over +Z entrance porch gable
    b.box((-3.10, 3.66, 5.38), (3.54, 0.52, 0.06), "rail_green", solid=False)
    b.box((-3.10, 3.66, 5.42), (3.40, 0.44, 0.04), "sign_panel", solid=False)

    # sign_panel 2: freestanding Victorian trackside running-in station nameboard grounded beside west ramp (-Z)
    BX, BZ = -9.15, -1.25
    for dx in (-1.10, 1.10):
        b.box((BX + dx, 1.24, BZ), (0.10, 2.48, 0.10), "iron", solid=True)
    b.box((BX, 2.08, BZ), (2.56, 0.58, 0.08), "rail_green", solid=True)
    b.box((BX, 2.08, BZ - 0.05), (2.42, 0.46, 0.04), "sign_panel", solid=False)
    b.box((BX, 2.08, BZ + 0.05), (2.42, 0.46, 0.04), "sign_panel", solid=False)

    # sign_panel 3: blank timetable notice board mounted beside +Z waiting-room doorway
    b.box((-1.36, DECK_Y + 1.55, SZ1 + 0.05), (1.16, 0.88, 0.06), "rail_green", solid=False)
    b.box((-1.36, DECK_Y + 1.55, SZ1 + 0.09), (1.04, 0.76, 0.04), "sign_panel", solid=False)

    # ── Export & preview (hide solid-colonly before rendering previews) ──────────
    notes = (
        "1868 Stanehollow Branch Station: coursed quarry-limestone depot with paired chimneys, "
        "walkable waiting & ticket room, trackside bracketed Welsh-slate canopy with cream "
        "valance, Victorian platform lamps & benches, raised platform with sloped ramps, east "
        "dressed-stone loading dock with stacked ashlar blocks & 7.55 m quarry jib crane, and blank signs."
    )
    record = oc.export(b.name, [b.seen, b.solid], notes=notes)
    col_obj = bpy.data.objects.get("solid-colonly")
    if col_obj is not None:
        col_obj.hide_render = True
        col_obj.hide_viewport = True
    oc.preview(b.name, record["size_m"])


if __name__ == "__main__":
    build()
