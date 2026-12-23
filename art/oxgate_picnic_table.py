"""Oxgate municipal park timber and galvanized-pipe picnic table (oxgate_picnic_table).

Asymmetrical small-town American park picnic table (~2.38 x 1.56 m, +Z front bench):
  * Heavy weathered cedar five-plank tabletop and twin two-plank benches bolted to a dark-green
    painted steel-pipe frame with sunken ground skids.
  * Extended accessible overhang at the east (+X) end for a wheelchair or stroller, paired with a
    shorter standard overhang at the west (-X) end.
  * One newer lighter-toned replacement plank installed by the parks crew, an off-center steel
    umbrella collar sleeve, and a stamped municipal property tag plate on the west leg.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "cedar": "#8e623c",
    "cedar_new": "#b88754",
    "cedar_dark": "#634227",
    "frame_green": "#254d38",
    "steel_galv": "#9aa3ab",
    "tag_brass": "#c99e38",
}


def build():
    oc.reset()
    shiny = ("steel_galv", "tag_brass")
    m = {k: oc.mat(k, v, rough=0.30 if k in shiny else 0.86) for k, v in COLOURS.items()}
    b = Build("oxgate_picnic_table")
    b.first = m["cedar"]

    # Asymmetrical X layout:
    # Steel A-frame legs at x = -0.82 and x = +0.54 (shifted west so east end has a 0.56 m accessible overhang!)
    # Tabletop spans x = -1.04 .. +1.14 (length 2.18 m, centre +0.05)
    # Benches span   x = -1.00 .. +0.76 (length 1.76 m, centre -0.12 — shorter on +X so wheelchair clears!)
    leg_xs = (-0.82, 0.54)
    top_cx, top_w = 0.05, 2.18
    ben_cx, ben_w = -0.12, 1.76

    # --- 1. Painted Dark-Green Steel-Pipe Walk-Through Park Frame (with sunken footing pins) ---
    for lx in leg_xs:
        # Sunken ground anchor tabs so skids never float on sloped park turf
        for fz in (-0.62, 0.62):
            b.box((lx, -0.09, fz), (0.08, 0.18, 0.12), m["frame_green"], solid=True)
        # Bottom runner skid pipe along Z
        b.box((lx, 0.035, 0.0), (0.065, 0.065, 1.36), m["frame_green"], solid=True)
        # Angled A-frame legs rising to under-table cross-bearer
        b.beam((lx, 0.05, -0.58), (lx, 0.72, -0.24), 0.065, 0.065, m["frame_green"], solid=True)
        b.beam((lx, 0.05, 0.58), (lx, 0.72, 0.24), 0.065, 0.065, m["frame_green"], solid=True)
        # Bench support cross-arm at y = 0.415
        b.box((lx, 0.415, 0.0), (0.065, 0.065, 1.48), m["frame_green"], solid=True)
        # Tabletop support cross-arm at y = 0.715
        b.box((lx, 0.715, 0.0), (0.065, 0.065, 0.76), m["frame_green"], solid=True)

    # Central longitudinal spine pipe & asymmetric diagonal sway braces (cantilever brace on +X overhang!)
    b.beam((-0.82, 0.36, 0.0), (0.54, 0.36, 0.0), 0.06, 0.06, m["frame_green"], solid=True)
    b.beam((-0.82, 0.70, 0.0), (-0.30, 0.38, 0.0), 0.055, 0.055, m["frame_green"])
    b.beam((0.54, 0.42, 0.0), (0.98, 0.71, 0.0), 0.055, 0.055, m["frame_green"], solid=True)

    # Small brass municipal park inventory plate riveted to west leg
    b.box((-0.86, 0.56, 0.36), (0.02, 0.06, 0.11), m["tag_brass"])

    # --- 2. Five-Plank Cedar Tabletop (y = 0.748 .. 0.804, one newer replacement plank!) ---
    plank_zs = (-0.32, -0.16, 0.0, 0.16, 0.32)
    for idx, pz in enumerate(plank_zs):
        p_mat = m["cedar_new"] if idx == 3 else m["cedar"]
        b.box((top_cx, 0.776, pz), (top_w, 0.056, 0.142), p_mat, solid=True)
        # Galvanized carriage bolt heads over the two A-frame crossbars
        for lx in leg_xs:
            b.box((lx, 0.810, pz), (0.03, 0.012, 0.03), m["steel_galv"])
    # End batten cleats under the two tabletop ends
    for ex in (-0.98, 1.06):
        b.box((ex, 0.725, 0.0), (0.07, 0.045, 0.74), m["cedar_dark"])

    # Off-center galvanized steel umbrella socket ring & lower guide collar at x = -0.22
    b.seen.disc(bl((-0.22, 0.816, 0.0)), 0.055, 0.028, m["steel_galv"], axis="z", sides=10)
    b.seen.disc(bl((-0.22, 0.36, 0.0)), 0.052, 0.07, m["steel_galv"], axis="z", sides=10)
    b.beam((-0.22, 0.36, 0.0), (-0.22, 0.76, 0.0), 0.05, 0.05, m["steel_galv"])

    # --- 3. Front (+Z) and Back (-Z) Attached Two-Plank Benches (shorter on +X for wheelchair access) ---
    for side in (-1, 1):
        bz_mid = side * 0.62
        for dz_i, dz in enumerate((-0.075, 0.075)):
            pz = bz_mid + dz
            # Slight wear variation: outer front plank in darker weathered cedar
            b_mat = m["cedar_dark"] if (side == 1 and dz_i == 1) else m["cedar"]
            b.box((ben_cx, 0.474, pz), (ben_w, 0.052, 0.136), b_mat, solid=True)
            for lx in leg_xs:
                b.box((lx, 0.506, pz), (0.028, 0.012, 0.028), m["steel_galv"])

    notes = (
        "Oxgate municipal park picnic table (oxgate_picnic_table, asymmetrical 2.18 x 1.53 m, +Z front): "
        "five-plank weathered cedar tabletop with one lighter replacement board, extended east accessible "
        "wheelchair overhang with diagonal cantilever brace, shorter two-plank side benches, painted green "
        "steel-pipe walk-through frame with sunken ground anchors, off-center galvanized umbrella collar, "
        "and municipal brass tag plate. Solid collider: solid-colonly."
    )
    return b.done(notes)


if __name__ == "__main__":
    build()
