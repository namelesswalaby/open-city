"""Oxgate Edge Kit: roadside farm produce stand with honour box and solar card reader.

Run with:  python3 art/build.py kit_farm_stand
Writes mods/base/models/kit_farm_stand.glb and art/data/kit_farm_stand.json.

Built for farm gates along the edge of Oxgate (PACK.md, 16 December late afternoon, item 2):
  * Weathered timber plank counter (2.72 x 0.98 x 0.91 m) under a sloped corrugated-tin roof
    on four grounded posts.
  * Wooden crates of sweet corn (yellow cobs + green husks) and squash/pumpkins on the counter
    and one crate resting at the front-west foot.
  * Hand-painted upper price board (`sign_panel` role material, blank for the builder).
  * Honour-system painted-steel cash box on the east counter end with a 2030 One Note Different
    contactless card reader zip-tied to its front and a tilted small solar panel facing south (+Z).
  * One seen part (`kit_farm_stand`), collider (`solid-colonly`) covering the counter box only.
  * Origin on ground at middle, +Z to road (south), <= 400 triangles, nothing thinner than 3 cm.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import bmesh
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "wood_dark": "#5c422c",
    "wood_plank": "#8c6947",
    "wood_crate": "#a68054",
    "tin_roof": "#7a8085",
    "sign_panel": "#f2eee0",       # blank hand-painted price board
    "corn": "#e0b83a",
    "husk": "#4b753c",
    "squash_orange": "#cf6c2a",
    "squash_green": "#395932",
    "cashbox": "#2d4c39",
    "reader": "#d9dde0",
    "ziptie": "#1d2024",
    "led_cyan": "#36c9c2",
    "solar": "#1d2d45",
}


def sloped_roof_z(part, x0, x1, z_front, y_front, z_back, y_back, thick, mat):
    """Sloped tin roof slab spanning x in [x0, x1] from front (+Z) to back (-Z)."""
    dz = z_back - z_front
    dy = y_back - y_front
    length = math.hypot(dz, dy)
    nz = -dy / length
    ny = dz / length
    if ny < 0:
        nz, ny = -nz, -ny
    prof = [
        (z_front, y_front),
        (z_back, y_back),
        (z_back + nz * thick, y_back + ny * thick),
        (z_front + nz * thick, y_front + ny * thick),
    ]
    slot = part._slot(mat)
    v0 = [part._v(*bl((x0, py, pz))) for (pz, py) in prof]
    v1 = [part._v(*bl((x1, py, pz))) for (pz, py) in prof]
    created = [
        part.bm.faces.new(v0),
        part.bm.faces.new(list(reversed(v1))),
    ]
    for i in range(4):
        j = (i + 1) % 4
        created.append(part.bm.faces.new([v0[i], v0[j], v1[j], v1[i]]))
    for f in created:
        f.material_index = slot
    bmesh.ops.recalc_face_normals(part.bm, faces=created)


def build():
    oc.reset()
    m = {k: oc.mat(k, v, rough=0.45 if k in ("tin_roof", "solar", "led_cyan") else 0.84)
         for k, v in COLOURS.items()}
    b = Build("kit_farm_stand")

    # 1. Plank counter body (y = 0.00..0.91 m) — SINGLE COUNTER COLLIDER BOX ONLY
    b.box((0.0, 0.425, 0.0), (2.56, 0.85, 0.86), m["wood_plank"])
    b.box((0.0, 0.88, 0.0), (2.72, 0.06, 0.98), m["wood_dark"])
    # Single clean collider for the counter's box
    b.hit((0.0, 0.455, 0.0), (2.72, 0.91, 0.98))

    # 2. Four grounded corner posts & sloped corrugated-tin roof
    for px in (-1.22, 1.22):
        # Front posts (y = 0.00..2.38 m)
        b.box((px, 1.19, 0.39), (0.09, 2.38, 0.09), m["wood_dark"])
        # Rear posts (y = 0.00..2.02 m)
        b.box((px, 1.01, -0.39), (0.09, 2.02, 0.09), m["wood_dark"])
    # Front and rear roof header purlins
    b.box((0.0, 2.34, 0.39), (2.60, 0.09, 0.09), m["wood_dark"])
    b.box((0.0, 1.98, -0.39), (2.60, 0.09, 0.09), m["wood_dark"])
    # Sloped tin roof overhanging front (+Z) and back (-Z)
    sloped_roof_z(b.seen, -1.56, 1.56, 0.78, 2.48, -0.78, 1.96, 0.05, m["tin_roof"])

    # 3. Hand-painted upper price board (`sign_panel`, blank for the builder)
    b.box((0.0, 2.08, 0.455), (2.28, 0.42, 0.04), m["wood_dark"])
    b.box((0.0, 2.08, 0.495), (2.14, 0.32, 0.04), m["sign_panel"])

    # 4. Produce crates on counter (resting cleanly on y = 0.91 m) + one crate on ground
    CY = 0.91
    # West crate: sweet corn (wooden box + husk base + yellow corn cobs)
    b.box((-0.84, CY + 0.11, 0.04), (0.64, 0.22, 0.50), m["wood_crate"])
    b.box((-0.84, CY + 0.23, 0.04), (0.54, 0.06, 0.40), m["husk"])
    for ox, oz in ((-0.98, -0.05), (-0.84, 0.06), (-0.70, -0.02)):
        b.box((ox, CY + 0.29, oz), (0.10, 0.08, 0.28), m["corn"])

    # Middle crate: squash (wooden box + orange & dark-green squash)
    b.box((-0.08, CY + 0.11, 0.04), (0.64, 0.22, 0.50), m["wood_crate"])
    b.box((-0.22, CY + 0.28, -0.02), (0.20, 0.16, 0.20), m["squash_orange"])
    b.box((0.06, CY + 0.27, 0.08), (0.22, 0.14, 0.18), m["squash_green"])
    b.box((-0.04, CY + 0.29, -0.10), (0.18, 0.16, 0.18), m["squash_orange"])

    # Ground-level squash crate tucked at front-west foot (y = 0.00..0.24 m)
    b.box((-0.88, 0.12, 0.72), (0.60, 0.24, 0.44), m["wood_crate"])
    b.box((-1.00, 0.30, 0.72), (0.22, 0.18, 0.22), m["squash_orange"])
    b.box((-0.74, 0.29, 0.72), (0.20, 0.16, 0.22), m["squash_green"])

    # 5. Honour-system steel cash box + 2030 card reader zip-tied to it + south-facing (+Z) solar panel
    bx, bz = 0.90, 0.08
    # Green steel cash box (y = 0.91..1.13 m)
    b.box((bx, CY + 0.11, bz), (0.30, 0.22, 0.24), m["cashbox"])
    # Contactless card reader strapped to front face of cash box (+Z)
    b.box((bx, CY + 0.11, bz + 0.15), (0.13, 0.15, 0.06), m["reader"])
    b.box((bx, CY + 0.15, bz + 0.19), (0.09, 0.04, 0.032), m["led_cyan"])
    # Black zip-tie strap binding card reader cleanly around cash box (>= 3.2 cm)
    b.box((bx, CY + 0.11, bz + 0.03), (0.33, 0.035, 0.30), m["ziptie"])
    # Small solar panel bracket rising from top of cash box (CY+0.22..CY+0.38, seated cleanly into tilted solar panel)
    b.box((bx, CY + 0.30, bz - 0.02), (0.04, 0.16, 0.04), m["ziptie"])
    sloped_roof_z(b.seen, bx - 0.11, bx + 0.11, bz + 0.08, CY + 0.30, bz - 0.08, CY + 0.40, 0.035, m["solar"])

    notes = (
        "Oxgate edge farm produce stand (`kit_farm_stand`): timber plank counter (2.72 x 0.98 x 0.91 m, "
        "collider on counter box only) under a sloped corrugated-tin roof, wooden crates of corn and "
        "squash, blank hand-painted price board (`sign_panel`), and an honour-system cash box with a "
        "zip-tied 2030 contactless card reader and south-facing (+Z) small solar panel. Origin on "
        "ground at middle, +Z to road."
    )
    record = oc.export("kit_farm_stand", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_farm_stand", record["size_m"])
    return record


if __name__ == "__main__":
    build()
