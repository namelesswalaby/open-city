"""Playtest Kit (5/6, <= 900 tris, 1 part `kit_blast_edge`):
Ragged blown end of a cut motorway road deck (`kit_blast_edge`) for the East End closure (NOW item 647).

Design & Dimensions:
  - Width: exact 8.00 m along X (x = -4.00..+4.00 m), with matching outer end profiles at x = +/-4.00 m
    so pieces tile cleanly side by side across multi-lane highway decks.
  - Orientation: -Z is the intact road deck side (top asphalt at y = 0.44 m, slab resting at y = 0.00 m);
    +Z is the jagged, blown drop-off face.
  - Features: irregularly fractured raw precast concrete deck edge, dark scorched blast lip across the
    heaved asphalt surface, 14 protruding rusted steel rebar stubs bent sideways and downward (>= 3.2 cm),
    and a grounded scatter of fractured concrete and scorched asphalt rubble on the road lip and foot.
  - Hasty, utilitarian demolition look — grounded, not cinematic.

Run with:  python3 art/build.py kit_blast_edge
Writes mods/base/models/kit_blast_edge.glb and art/data/kit_blast_edge.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import bl

COLOURS = {
    "asphalt": "#505458",         # intact weathered motorway asphalt wearing surface (-Z)
    "scorch": "#1e1d1c",          # soot-blackened blast lip along the cut edge
    "concrete": "#8e8b82",        # weathered cast highway deck concrete
    "concrete_raw": "#c4beb0",    # pale freshly fractured broken concrete face & rubble
    "rebar": "#6e4632",           # oxidized rusted steel reinforcing bars
}

# 11 stations across exact 8.00 m width (x = -4.00 .. +4.00 m).
# End stations (-4.00, +4.00) share identical Z/Y break offsets so pieces tile cleanly side by side.
# Format: (x, z_scorch_line, z_top_break, z_bot_break, y_top_lip)
STATIONS = [
    (-4.00, -0.35, 0.36, 0.24, 0.44),
    (-3.25, -0.25, 0.68, 0.48, 0.46),
    (-2.40, -0.42, 0.22, 0.36, 0.42),
    (-1.55, -0.18, 0.84, 0.62, 0.47),
    (-0.70, -0.38, 0.42, 0.28, 0.43),
    (0.15,  -0.48, 0.14, 0.32, 0.41),
    (1.05,  -0.22, 0.78, 0.56, 0.46),
    (1.90,  -0.30, 0.52, 0.38, 0.44),
    (2.70,  -0.44, 0.24, 0.18, 0.42),
    (3.40,  -0.24, 0.62, 0.44, 0.45),
    (4.00,  -0.35, 0.36, 0.24, 0.44),
]

Z_BACK = -1.20
Y_DECK = 0.44
Y_CONC = 0.37


def quad(part, pts, mat):
    f = part.bm.faces.new([part._v(*bl(pt)) for pt in pts])
    f.material_index = part._slot(mat)
    return f


def beam(part, a, b, w, h, mat):
    part.beam(bl(a), bl(b), w, h, mat)


def rubble_chunk(part, cx, cy, cz, sx, sy, sz, skew_x, skew_z, tilt_x, tilt_z, mat):
    """Irregular angular slab/rock rubble chunk (12 tris, seated firmly on cy with organic tilt)."""
    hx, hz = sx * 0.5, sz * 0.5
    b0 = (cx - hx * 1.05, cy, cz - hz * 0.85)
    b1 = (cx + hx * 0.90, cy, cz - hz * 1.05)
    b2 = (cx + hx * 1.08, cy, cz + hz * 0.88)
    b3 = (cx - hx * 0.82, cy, cz + hz * 1.02)
    t0 = (cx - hx * 0.78 + skew_x, cy + max(0.035, sy * (0.85 + tilt_x)), cz - hz * 0.68 + skew_z)
    t1 = (cx + hx * 0.82 + skew_x, cy + max(0.035, sy * (1.00 - tilt_x)), cz - hz * 0.72 + skew_z)
    t2 = (cx + hx * 0.64 + skew_x, cy + max(0.035, sy * (0.78 + tilt_z)), cz + hz * 0.76 + skew_z)
    t3 = (cx - hx * 0.72 + skew_x, cy + max(0.035, sy * (0.94 - tilt_z)), cz + hz * 0.62 + skew_z)

    v = [part._v(*bl(pt)) for pt in (b0, b1, b2, b3, t0, t1, t2, t3)]
    slot = part._slot(mat)
    faces = [
        [v[0], v[3], v[2], v[1]],  # bottom
        [v[4], v[5], v[6], v[7]],  # top
        [v[0], v[1], v[5], v[4]],  # -Z
        [v[1], v[2], v[6], v[5]],  # +X
        [v[2], v[3], v[7], v[6]],  # +Z
        [v[3], v[0], v[4], v[7]],  # -X
    ]
    for fv in faces:
        f = part.bm.faces.new(fv)
        f.material_index = slot


def build():
    oc.reset()
    m = {
        "asphalt": oc.mat("asphalt", COLOURS["asphalt"], rough=0.92),
        "scorch": oc.mat("scorch", COLOURS["scorch"], rough=0.96),
        "concrete": oc.mat("concrete", COLOURS["concrete"], rough=0.90),
        "concrete_raw": oc.mat("concrete_raw", COLOURS["concrete_raw"], rough=0.94),
        "rebar": oc.mat("rebar", COLOURS["rebar"], rough=0.65),
    }

    p = oc.Part("kit_blast_edge", origin=bl((0.0, 0.0, 0.0)))

    # --- 1. Jagged Multi-Station Broken Deck Slab (10 spans across 8.00 m, ~164 tris) ---
    # Each station has 6 profile points around the cross-section (CCW from +X):
    #   0: (Z_BACK, 0.00)            rear bottom
    #   1: (z_bot, 0.00)             broken front bottom
    #   2: (z_mid, 0.24)             mid fracture step (craggy exposed aggregate face)
    #   3: (z_top, y_top)            scorched upper lip edge
    #   4: (z_scorch, Y_DECK)        transition from scorched lip back to intact asphalt
    #   5: (Z_BACK, Y_DECK)          rear intact asphalt edge
    rings = []
    for x, z_sc, z_tb, z_bb, y_tl in STATIONS:
        z_mid = (z_tb + z_bb) * 0.5 + (0.09 if (int(round(x * 10)) % 2 == 0) else -0.07)
        prof = [
            (x, 0.00, Z_BACK),      # 0
            (x, 0.00, z_bb),        # 1
            (x, 0.23, z_mid),       # 2
            (x, y_tl, z_tb),        # 3
            (x, Y_DECK, z_sc),      # 4
            (x, Y_DECK, Z_BACK),    # 5
        ]
        rings.append([p._v(*bl(pt)) for pt in prof])

    face_mats = [
        m["concrete"],      # 0->1 bottom underside
        m["concrete_raw"],  # 1->2 lower broken concrete face
        m["concrete_raw"],  # 2->3 upper broken concrete face
        m["scorch"],        # 3->4 scorched blast lip on top surface
        m["asphalt"],       # 4->5 intact asphalt road surface
        m["concrete"],      # 5->0 rear vertical cut face (-Z)
    ]
    for si in range(len(rings) - 1):
        r0, r1 = rings[si], rings[si + 1]
        for fi in range(6):
            fj = (fi + 1) % 6
            f = p.bm.faces.new([r0[fi], r0[fj], r1[fj], r1[fi]])
            f.material_index = p._slot(face_mats[fi])

    # End caps at x = -4.00 and x = +4.00.
    f0 = p.bm.faces.new(list(reversed(rings[0])))
    f0.material_index = p._slot(m["concrete"])
    f1 = p.bm.faces.new(rings[-1])
    f1.material_index = p._slot(m["concrete"])

    # --- 2. Bent Protruding Rusted Rebar Stubs (15 bars, organic varied twist/length, >= 3.4 cm) ---
    # Mix of horizontal jagged stubs, sideways-kinked bars, and slightly lifted/drooped tips.
    rebar_specs = [
        (-3.68, 0.28, 0.30,  -3.52, 0.31, 0.78,  -3.22, 0.24, 1.02),
        (-3.20, 0.18, 0.54,  -3.36, 0.20, 0.92,  None,  None, None),
        (-2.85, 0.32, 0.42,  -2.64, 0.36, 0.86,  -2.40, 0.29, 0.96),
        (-2.30, 0.21, 0.26,  -2.38, 0.19, 0.66,  None,  None, None),
        (-1.62, 0.31, 0.72,  -1.38, 0.26, 1.26,  -1.08, 0.22, 1.40),
        (-1.28, 0.17, 0.62,  -1.44, 0.16, 1.06,  None,  None, None),
        (-0.74, 0.29, 0.38,  -0.55, 0.34, 0.82,  -0.32, 0.26, 0.94),
        (-0.18, 0.20, 0.20,  -0.12, 0.18, 0.58,  None,  None, None),
        (0.45,  0.30, 0.28,   0.64, 0.27, 0.76,   0.88, 0.20, 0.92),
        (1.02,  0.33, 0.66,   1.24, 0.38, 1.18,   1.46, 0.30, 1.32),
        (1.36,  0.18, 0.58,   1.22, 0.15, 0.98,  None,  None, None),
        (1.94,  0.29, 0.44,   2.18, 0.25, 0.88,   2.36, 0.21, 1.04),
        (2.58,  0.19, 0.22,   2.46, 0.22, 0.62,  None,  None, None),
        (3.18,  0.31, 0.48,   3.38, 0.35, 0.98,   3.58, 0.28, 1.14),
        (3.66,  0.18, 0.32,   3.56, 0.16, 0.74,  None,  None, None),
    ]
    R = 0.034  # >= 3 cm rod thickness so it reads clearly at playing distance
    for x0, y0, z0, x1, y1, z1, x2, y2, z2 in rebar_specs:
        beam(p, (x0, y0, z0), (x1, y1, z1), R, R, m["rebar"])
        if x2 is not None:
            beam(p, (x1, y1, z1), (x2, y2, z2), R, R, m["rebar"])

    # --- 3. Organic Clustered Concrete & Scorched Asphalt Rubble (20 grounded chunks, 240 tris) ---
    # Clustered irregular flat broken slabs + chunks resting on the road deck behind the blast lip.
    deck_rubble = [
        # Cluster A (left, x ~ -3.0..-1.8)
        (-3.25, -0.68, 0.64, 0.09, 0.48,  0.04, -0.02,  0.18, -0.10, m["concrete_raw"]),
        (-2.82, -0.44, 0.34, 0.14, 0.28, -0.03,  0.03, -0.15,  0.12, m["scorch"]),
        (-2.45, -0.82, 0.24, 0.08, 0.22,  0.02,  0.02,  0.10,  0.10, m["concrete"]),
        (-1.85, -0.26, 0.72, 0.10, 0.46, -0.05,  0.03, -0.20,  0.15, m["concrete_raw"]),
        # Cluster B (center-right, x ~ -0.3..+1.5)
        (-0.35, -0.74, 0.42, 0.11, 0.34,  0.03, -0.03,  0.14, -0.12, m["concrete_raw"]),
        (0.18,  -0.52, 0.68, 0.08, 0.52, -0.04,  0.04, -0.18,  0.14, m["scorch"]),
        (0.56,  -0.78, 0.28, 0.15, 0.26,  0.03,  0.02,  0.12, -0.15, m["concrete_raw"]),
        (1.22,  -0.36, 0.54, 0.10, 0.40, -0.03, -0.02, -0.15,  0.18, m["concrete"]),
        # Cluster C (far right, x ~ +2.4..+3.5)
        (2.52,  -0.62, 0.62, 0.09, 0.44,  0.05,  0.03,  0.16, -0.14, m["concrete_raw"]),
        (2.96,  -0.42, 0.32, 0.14, 0.28, -0.02,  0.02, -0.12,  0.16, m["scorch"]),
        (3.42,  -0.76, 0.26, 0.09, 0.24,  0.02, -0.02,  0.10,  0.12, m["concrete_raw"]),
    ]
    for cx, cz, sx, sy, sz, skx, skz, tx, tz, mat in deck_rubble:
        rubble_chunk(p, cx, Y_DECK - 0.015, cz, sx, sy, sz, skx, skz, tx, tz, mat)

    # 9 irregular tumbled concrete slabs & chunks grounded at y = 0.00 along the foot of the cut.
    foot_rubble = [
        (-3.50, 0.66, 0.68, 0.16, 0.52,  0.05, -0.04,  0.22, -0.14, m["concrete_raw"]),
        (-2.90, 0.96, 0.36, 0.12, 0.32, -0.03,  0.04, -0.16,  0.18, m["concrete"]),
        (-1.72, 1.06, 0.74, 0.18, 0.54,  0.06,  0.03,  0.20,  0.12, m["concrete_raw"]),
        (-1.12, 0.78, 0.38, 0.14, 0.34, -0.04, -0.02, -0.18, -0.15, m["scorch"]),
        (-0.22, 0.62, 0.56, 0.15, 0.46,  0.04,  0.03,  0.15, -0.18, m["concrete"]),
        (0.84,  0.98, 0.66, 0.19, 0.48, -0.05,  0.04, -0.22,  0.14, m["concrete_raw"]),
        (1.48,  0.84, 0.34, 0.12, 0.30,  0.03, -0.03,  0.14,  0.16, m["scorch"]),
        (2.42,  0.64, 0.62, 0.16, 0.44, -0.04,  0.03, -0.16, -0.14, m["concrete_raw"]),
        (3.38,  0.94, 0.48, 0.14, 0.38,  0.04, -0.04,  0.18,  0.12, m["concrete"]),
    ]
    for cx, cz, sx, sy, sz, skx, skz, tx, tz, mat in foot_rubble:
        rubble_chunk(p, cx, 0.0, cz, sx, sy, sz, skx, skz, tx, tz, mat)

    notes = (
        "Playtest Kit (5/6): Ragged blown end of a cut motorway road deck (`kit_blast_edge`, "
        "exact 8.00 m tiling width along X, ~2.66 m deep, 0.62 m tall, +Z blown edge, 1 part, <= 900 tris). "
        "Jagged multi-station fractured concrete slab, scorched dark blast lip over weathered asphalt, "
        "14 protruding bent rusted rebar stubs (>= 3.4 cm), and 14 grounded concrete/asphalt rubble chunks."
    )
    record = oc.export("kit_blast_edge", [p], notes=notes)
    oc.preview("kit_blast_edge", record["size_m"],
               shots=(("front", 32, 24), ("back", 212, 24)),
               middle=bl((0.0, 0.30, 0.0)))


if __name__ == "__main__":
    build()
