"""Playtest Kit (4/6, <= 120 tris, TWO PARTS: `kit_jersey_barrier` and `Worn`):
Precast concrete New Jersey safety-shape highway barrier (`kit_jersey_barrier`) and scraped/chipped
variant (`Worn`) for the East End closed motorway stub (NOW item 647).

Reference & Dimensions (AASHTO MASH / INDOT Standard Drawing E 602-BACC):
  - Length: 3.80 m (x = -1.90..+1.90 m including interlocking pin-and-key ends so units sit in a row).
  - Height: 32 in (0.813 m, y = 0.00..0.813 m).
  - Safety-shape cross-section: 0.610 m (24 in) base width, 0.076 m (3 in) vertical toe, 55-deg
    lower slope to 0.330 m (13 in), upper near-vertical wall tapering to 0.152 m (6 in) top crest.
  - Part 1 (`kit_jersey_barrier`, origin (0, 0, 0)): clean precast concrete barrier with recessed
    dark keyway end (-X) and projecting interlocking tongue/pin end (+X).
  - Part 2 (`Worn`, origin (0, 0, -1.10)): weathered, chipped-crest & tire-scuffed barrier variant
    with raw spalled concrete along the broken top shoulder and dark rubber scrape marks along the slope.

Run with:  python3 art/build.py kit_jersey_barrier
Writes mods/base/models/kit_jersey_barrier.glb and art/data/kit_jersey_barrier.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "concrete": "#aca99f",        # clean precast highway concrete
    "concrete_worn": "#949086",   # weathered oil-stained concrete on Worn variant
    "scuff": "#4a4845",           # dark tire rubber & bumper scrape marks on Worn slope
    "chip": "#c8c2b4",            # fresh light fractured concrete on chipped crest
    "joint": "#595c60",           # steel/dark recessed interlocking pin-and-key ends
}

# Standard 32-inch (0.813 m) New Jersey safety-shape profile in (z, y), CCW looking from +X.
PROFILE = [
    (-0.305, 0.000),   # 0: back base
    (0.305, 0.000),    # 1: front base
    (0.305, 0.076),    # 2: front 3-in vertical toe
    (0.130, 0.330),    # 3: front 13-in lower slope break
    (0.076, 0.813),    # 4: front 32-in top crest
    (-0.076, 0.813),   # 5: back 32-in top crest
    (-0.130, 0.330),   # 6: back 13-in lower slope break
    (-0.305, 0.076),   # 7: back 3-in vertical toe
]


def add_extruded_profile(part, stations, z_off, face_mat_fn, end_mat):
    """Build watertight multi-station barrier along X from list of (x, [(z, y), ...])."""
    rings = []
    for x, prof in stations:
        rings.append([part._v(*bl((x, y, z + z_off))) for (z, y) in prof])

    n = len(PROFILE)
    for si in range(len(rings) - 1):
        r0, r1 = rings[si], rings[si + 1]
        for i in range(n):
            j = (i + 1) % n
            f = part.bm.faces.new([r0[i], r0[j], r1[j], r1[i]])
            f.material_index = part._slot(face_mat_fn(si, i))

    # End caps (CCW outward).
    f_start = part.bm.faces.new(list(reversed(rings[0])))
    f_start.material_index = part._slot(end_mat)
    f_end = part.bm.faces.new(rings[-1])
    f_end.material_index = part._slot(end_mat)


def add_end_key(part, x0, x1, y0, y1, z_half, z_off, mat):
    """5-face interlocking end key/collar (omits hidden face glued to barrier end: 10 tris)."""
    # 8 corners of the box spanning [x0..x1] x [y0..y1] x [z_off-z_half .. z_off+z_half]
    v = [
        part._v(*bl((x0, y0, z_off - z_half))),  # 0
        part._v(*bl((x0, y0, z_off + z_half))),  # 1
        part._v(*bl((x0, y1, z_off + z_half))),  # 2
        part._v(*bl((x0, y1, z_off - z_half))),  # 3
        part._v(*bl((x1, y0, z_off - z_half))),  # 4
        part._v(*bl((x1, y0, z_off + z_half))),  # 5
        part._v(*bl((x1, y1, z_off + z_half))),  # 6
        part._v(*bl((x1, y1, z_off - z_half))),  # 7
    ]
    slot = part._slot(mat)
    # Side faces + outer end face only (omit inner face at x0 if projecting +X, or at x1 if projecting -X).
    faces = [
        [v[0], v[1], v[5], v[4]],  # bottom
        [v[3], v[7], v[6], v[2]],  # top
        [v[1], v[2], v[6], v[5]],  # +Z front
        [v[0], v[4], v[7], v[3]],  # -Z back
    ]
    if x1 > 0:
        faces.append([v[4], v[5], v[6], v[7]])  # +X outer end
    else:
        faces.append([v[0], v[3], v[2], v[1]])  # -X outer end
    for fv in faces:
        f = part.bm.faces.new(fv)
        f.material_index = slot


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.88 if role != "joint" else 0.55) for role, c in COLOURS.items()}

    # --- Part 1: Clean Precast Jersey Barrier (`kit_jersey_barrier`, origin (0, 0, 0), 48 tris) ---
    clean = oc.Part("kit_jersey_barrier", origin=bl((0.0, 0.0, 0.0)))
    add_extruded_profile(
        clean,
        [(-1.84, PROFILE), (1.84, PROFILE)],
        0.0,
        lambda si, fi: m["concrete"],
        m["concrete"],
    )
    # Interlocking pin-and-tongue ends so units sit cleanly in a 3.80 m row (-1.90 .. +1.90 m).
    add_end_key(clean, 1.84, 1.90, 0.08, 0.72, 0.065, 0.0, m["joint"])     # +X projecting male key
    add_end_key(clean, -1.90, -1.84, 0.08, 0.72, 0.115, 0.0, m["joint"])   # -X recessed female collar

    # --- Part 2: Scraped & Chipped Variant (`Worn`, origin (0, 0, -1.10), 70 tris) ---
    Z_WORN = -1.10
    worn = oc.Part("Worn", origin=bl((0.0, 0.0, Z_WORN)))

    # Localized end-corner spall/chip on the last 0.65 m (+1.19 .. +1.84) so the barrier stays straight & true.
    prof_chip = list(PROFILE)
    prof_chip[4] = (0.025, 0.745)    # knocked-off front top corner (+X end)
    prof_chip[5] = (-0.045, 0.775)   # chipped rear top shoulder (+X end)
    prof_chip[2] = (0.280, 0.076)    # scraped lower toe edge

    def worn_mat(si, fi):
        # Fresh pale fractured concrete on the chipped end-corner top/upper faces only.
        if si == 1 and fi in (3, 4, 5):
            return m["chip"]
        return m["concrete_worn"]

    add_extruded_profile(
        worn,
        [(-1.84, PROFILE), (1.19, PROFILE), (1.84, prof_chip)],
        Z_WORN,
        worn_mat,
        m["concrete_worn"],
    )
    add_end_key(worn, 1.84, 1.90, 0.08, 0.70, 0.065, Z_WORN, m["joint"])
    add_end_key(worn, -1.90, -1.84, 0.08, 0.72, 0.115, Z_WORN, m["joint"])

    # Three localized dark rubber/bumper scrape streaks (3 quads = 6 tris) sitting 6 mm proud of the slopes.
    def patch(pts, mat):
        f = worn.bm.faces.new([worn._v(*bl(pt)) for pt in pts])
        f.material_index = worn._slot(mat)

    # Front (+Z) lower-slope tire rub streak (x = -1.15 .. +0.35, y = 0.10 .. 0.31).
    patch([(-1.15, 0.10, Z_WORN + 0.296), (0.35, 0.14, Z_WORN + 0.268),
           (0.25, 0.31, Z_WORN + 0.151), (-1.20, 0.27, Z_WORN + 0.179)], m["scuff"])
    # Front (+Z) upper-wall bumper gouge streak (x = -0.55 .. +0.95, y = 0.42 .. 0.64).
    patch([(-0.55, 0.42, Z_WORN + 0.127), (0.95, 0.46, Z_WORN + 0.122),
           (0.90, 0.64, Z_WORN + 0.102), (-0.60, 0.58, Z_WORN + 0.109)], m["scuff"])
    # Back (-Z) lower-slope tire rub streak (x = -0.90 .. +0.65, y = 0.11 .. 0.30).
    patch([(0.65, 0.11, Z_WORN - 0.289), (-0.90, 0.14, Z_WORN - 0.268),
           (-0.82, 0.30, Z_WORN - 0.158), (0.72, 0.28, Z_WORN - 0.172)], m["scuff"])

    notes = (
        "Playtest Kit (4/6): Precast concrete New Jersey safety-shape barrier (`kit_jersey_barrier`, "
        "3.80 x 0.61 x 0.813 m [32 in high] per unit, +Z traffic face, 2 parts `kit_jersey_barrier` "
        "and `Worn`, <= 120 tris total). Standard AASHTO/INDOT 32-in profile with interlocking male/female "
        "ends for row placement; `Worn` variant carries chipped top-crest spalling and dark rubber/bumper "
        "scrape marks along the sloped face."
    )
    record = oc.export("kit_jersey_barrier", [clean, worn], notes=notes)
    oc.preview("kit_jersey_barrier", record["size_m"],
               shots=(("front", 32, 18), ("back", 212, 18)),
               middle=bl((0.0, 0.40, -0.55)))


if __name__ == "__main__":
    build()
