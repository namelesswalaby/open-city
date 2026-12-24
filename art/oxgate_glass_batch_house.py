"""Oxgate Glass & Bottling Works (Detail Drawing 3, `tools/plan_oxgate_flats.py` labels `batch`
and `receiving`): Glass Batch House & Rail Receiving Shed (`oxgate_glass_batch_house`).

Chosen: Fits combined drawing lots `batch` (`38.0 x 32.0 m`, `z = 8430..8462`) + `receiving`
over the siding (`38.0 x 24.0 m`, `z = 8468..8492`) = `38.0 x 62.0 m` footprint centered at
`(-7621, 8461)`. Features:
- Three tall cylindrical steel batch bins (sand, soda ash, lime) in an E-W row rising to 26.5 m
  over a reinforced concrete/brick mixing base on the north half (-Z),
- A steel-clad rail receiving shed straddling the E-W rail siding on the south half (+Z) with
  wide open 6.0 x 6.4 m pass-through track portals on both -X and +X,
- A tall vertical steel bucket elevator leg climbing to 29.8 m on the side with distribution
  chutes into all three bins,
- A 5.0..9.3 m-high open batch conveyor collar on the West (-X) wall toward the furnace hall
  (`conveyors`: `[-7662, 8450]` to `[-7638, 8450]`, 0.95 m proud, no outside ground post).

Run with:  python3 art/build.py oxgate_glass_batch_house
Writes mods/base/models/oxgate_glass_batch_house.glb and art/data/oxgate_glass_batch_house.json.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "steel": "#6a727a",
    "steel_light": "#9aa2aa",
    "steel_dark": "#363b40",
    "bin_sand": "#b8b09e",
    "bin_soda": "#9fa8b0",
    "bin_lime": "#c4c2b8",
    "concrete": "#969289",
    "roof": "#3d4247",
    "brick": "#7d4035",
    "sign_panel": "#efeae0",
}


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.88) for role, c in COLOURS.items()}
    b = Build("oxgate_glass_batch_house")
    b.first = m["steel"]

    # --- 1. Concrete Mixing House Base (0..9.60 m, clear above 5.0..9.3 m collar!) & Three Tall Steel Batch Bins ---
    b.box((0.0, 4.55, -15.0), (36.0, 10.10, 26.0), m["concrete"], solid=True)
    b.box((0.0, 9.75, -15.0), (36.6, 0.34, 26.6), m["steel_dark"], solid=True)      # the roof you stand on, out to its lip
    # Three tall steel batch silos in an E-W row (sand, soda ash, lime) rising from y = 9.60 to y = 27.6 m!
    bin_specs = [
        (-11.2, m["bin_sand"]),
        (0.0, m["bin_soda"]),
        (11.2, m["bin_lime"]),
    ]
    for bx, bmat in bin_specs:
        b.seen.lathe((bx, 15.0), [(9.60, 4.90), (25.80, 4.90), (27.60, 0.40)], 14, bmat)
        b.solid.lathe((bx, 15.0), [(9.60, 4.90), (25.80, 4.90), (27.60, 0.40)], 10, bmat, start=90.0)     # (its ten corners where the painted one draws them)
        for ry in (13.2, 18.0, 22.8):
            b.seen.lathe((bx, 15.0), [(ry - 0.14, 5.05), (ry + 0.14, 5.05)], 14, m["steel_dark"])
    # Enclosed steel penthouse gallery bridging across the tops of all three bins (y = 26.6..29.8 m)
    b.box((0.0, 28.20, -15.0), (28.0, 3.20, 4.40), m["steel"], solid=True)
    b.box((0.0, 29.95, -15.0), (28.6, 0.30, 5.00), m["roof"], solid=True)

    # --- 2. Steel Rail Receiving Shed Straddling the Siding (South half, z = +7..+29, E-W track at z = +18!) ---
    SZ = 18.0
    SW, SD, SH = 36.0, 22.0, 9.20
    # North & South shed walls flanking the E-W rail siding (wide open 7.6 x 6.8 m rail tunnel through -X and +X!)
    b.box((0.0, SH / 2.0, SZ - SD / 2.0 + 0.30), (SW, SH, 0.60), m["steel"], solid=True)
    b.box((0.0, SH / 2.0, SZ + SD / 2.0 - 0.30), (SW, SH, 0.60), m["steel"], solid=True)
    # West & East gable end walls WITH open rail portals (7.6 m wide x 6.8 m high clear for hopper cars!)
    for ex in (-SW / 2.0 + 0.30, SW / 2.0 - 0.30):
        b.wall("z", ex, SZ - SD / 2.0, SZ + SD / 2.0, SH, m["steel"],
               gaps=[(SZ, 7.60, 0.0, 6.80)], thick=0.60, bottom=0.0)
    # Gable roof over rail receiving shed
    b.gable((0.0, SH, SZ), (SW, SD), 3.40, m["roof"], ridge="x", ends=m["steel_dark"], solid=True)
    # Under-track hopper concrete pit aprons flanking the siding
    for hz in (SZ - 6.8, SZ + 6.8):
        b.box((0.0, 0.40, hz), (SW - 1.2, 0.80, 6.20), m["concrete"], solid=True)

    # --- 3. Tall Steel Bucket Elevator Up the Side + Inclined Feed Chutes ---
    # Vertical enclosed steel bucket-elevator leg rising at (x = +17.5, z = +2.5) from pit to y = 30.2 m!
    EX, EZ = 17.20, 2.00
    b.box((EX, 15.10, EZ), (2.40, 30.20, 2.60), m["steel_light"], solid=True)
    b.box((EX, 30.45, EZ), (3.10, 0.90, 3.20), m["steel_dark"], solid=True)
    # Structural lattice-style bracing collar struts tying elevator to bin house & receiving shed
    for cy in (8.0, 16.0, 24.0):
        b.beam((EX, cy, EZ), (11.2, cy, -10.5), 0.36, 0.36, m["steel_dark"])
    # Feed conveyor bridge from receiving shed pit (+17.2, 2.0, +16.0) to elevator boot
    b.beam((0.0, 1.80, SZ - 6.0), (EX, 2.20, EZ), 1.60, 1.40, m["steel_dark"], solid=True)
    # Steep steel distributor chute from top of bucket elevator (29.8 m) into top penthouse (27.4 m)
    b.beam((EX, 29.60, EZ), (10.5, 27.40, -15.0), 1.10, 1.10, m["steel_light"], solid=True)
    b.beam((EX, 29.60, EZ), (0.0, 27.60, -15.0), 0.95, 0.95, m["steel_light"], solid=True)

    # --- 4. Elevated 5.0..9.3 m Open Batch Conveyor Collar on West (-X) Wall (<= 0.95 m proud, clear below 9.60 m roof cap!) ---
    # West wall is at local x = -18.0 (world x = -7639.0); collar opens cleanly 5.00..9.30 m x 3.96 m wide!
    b.box((-18.475, 4.88, -11.0), (0.95, 0.24, 4.50), m["steel_light"], solid=True)
    b.box((-18.475, 9.42, -11.0), (0.95, 0.24, 4.50), m["steel_light"], solid=True)
    for sz_c in (-13.12, -8.88):
        b.box((-18.475, 7.15, sz_c), (0.95, 4.54, 0.28), m["steel_light"], solid=True)
    b.box((-18.02, 7.15, -11.0), (0.14, 4.30, 3.96), m["steel_dark"])

    # Blank `sign_panel` seated cleanly flush on South (+Z) receiving shed wall (zero gap!)
    b.box((0.0, 7.60, SZ + SD / 2.0 + 0.04), (14.0, 1.60, 0.14), m["sign_panel"])

    notes = (
        "Oxgate Glass & Bottling Works: Batch House & Rail Receiving Shed (`oxgate_glass_batch_house`, "
        "strictly inside combined `batch` + `receiving` lots 38.0 x 62.0 m in `tools/plan_oxgate_flats.py`, "
        "West mixing wall world x = -7639.0, +Z south). Three tall steel batch bins (sand, soda ash, "
        "lime to 26.6 m) with round 10-sided lathe colliders over concrete mixing house on north half, "
        "steel rail receiving shed straddling the E-W siding on south half with open 7.6 x 6.8 m track "
        "portals, 30.4 m vertical bucket elevator leg + distributor chutes on East side, and open 5.0 m "
        "batch conveyor collar (0.95 m proud, no outside ground post) on West (-X) wall. Blank "
        "`sign_panel` on +Z. Solid collider: `solid-colonly`."
    )
    record = oc.export("oxgate_glass_batch_house", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("oxgate_glass_batch_house", record["size_m"], shots=(("front", 32, 18), ("back", 212, 18)), middle=bl((0.0, 13.0, 0.0)))


if __name__ == "__main__":
    build()
