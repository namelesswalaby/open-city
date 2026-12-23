"""Oxgate Edge Kit: 12 m V-shaped roadside ditch lining with corrugated culvert pipe and cattails.

Run with:  python3 art/build.py kit_ditch_culvert
Writes mods/base/models/kit_ditch_culvert.glb and art/data/kit_ditch_culvert.json.

Built for road edges and field drains around Oxgate (PACK.md, 16 December late afternoon, item 3):
  * 12.0 m total run along X (-6.00..+6.00 m), +Z facing the road, 3.10 m cross-section width.
  * Open V-shaped ditch lining (x = -6.00..+3.20 m) stepping from upper grass slopes down through
    darker damp bank grass to a dark silty bottom invert, dotted with five cattail reeds.
  * East field-entrance embankment (x = +3.20..+6.00 m) topped with a gravel drive pad over a
    corrugated galvanized-steel culvert pipe mouth emerging into the ditch.
  * Chosen sinking rule for the builder: the ditch invert bottom rests at y = 0.00 m and the
    outer shoulder lips sit at y = 0.68 m (gravel drive top y = 0.74 m), so the model stands
    cleanly on y = 0 for previewing; when placing in a cut roadside swale, sink the instance
    by -0.68 m in Y so the shoulder lips and gravel entrance meet road grade flush.
  * One seen part (`kit_ditch_culvert`), <= 420 triangles, nothing thinner than 3 cm, and one solid part: the bottom,
    the banks and the drive (until 2026-12-22 none, and a player walked through the banks); the pipe and reeds are soft.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import bmesh
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "grass_upper": "#567542",
    "grass_damp": "#3d5731",
    "ditch_silt": "#3a3a2b",
    "earth": "#635542",
    "gravel": "#9c9689",
    "culvert_steel": "#7b8287",
    "culvert_dark": "#1d2022",
    "cattail_stalk": "#4c6b35",
    "cattail_head": "#593b25",
}


TOE = 0.12                  # metres the drive's slopes run on under the ground


def sloped_strip_x(part, x0, x1, z_a, y_a, z_b, y_b, thick, mat):
    """Sloped ditch-lining slab spanning x in [x0, x1] from (z_a, y_a) to (z_b, y_b), extruded downward."""
    dz = z_b - z_a
    dy = y_b - y_a
    length = math.hypot(dz, dy)
    # Normal pointing downward into earth so top face sits cleanly at (y_a..y_b)
    nz = dy / length
    ny = -dz / length
    if ny > 0:
        nz, ny = -nz, -ny
    prof = [
        (z_a, y_a),
        (z_b, y_b),
        (z_b + nz * thick, y_b + ny * thick),
        (z_a + nz * thick, y_a + ny * thick),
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


def slope_z(part, x0, x1, z_a, y_a, z_b, y_b, mat):
    """A solid wedge of fill, its top running from (z_a, y_a) down to (z_b, y_b) and its foot level at y_b."""
    slot = part._slot(mat)
    prof = [(z_a, y_a), (z_b, y_b), (z_a, y_b)]
    v0 = [part._v(*bl((x0, py, pz))) for (pz, py) in prof]
    v1 = [part._v(*bl((x1, py, pz))) for (pz, py) in prof]
    created = [part.bm.faces.new(v0), part.bm.faces.new(list(reversed(v1)))]
    for i in range(3):
        j = (i + 1) % 3
        created.append(part.bm.faces.new([v0[i], v0[j], v1[j], v1[i]]))
    for f in created:
        f.material_index = slot
    bmesh.ops.recalc_face_normals(part.bm, faces=created)


def build():
    oc.reset()
    m = {k: oc.mat(k, v, rough=0.48 if k == "culvert_steel" else 0.90) for k, v in COLOURS.items()}
    b = Build("kit_ditch_culvert")
    b.first = m["ditch_silt"]

    # 1. Open V-shaped ditch lining (x = -6.00 .. +3.40 m, invert bottom y = 0.00..0.06, shoulders y = 0.68)
    X0, X1 = -6.00, 3.40
    # Dark silty flat invert along bottom (z = -0.34..+0.34, y = 0.00..0.06)
    b.box(((X0 + X1) / 2.0, 0.03, 0.0), (X1 - X0, 0.06, 0.68), m["ditch_silt"], solid=True)
    # Lower damp grass slopes (z = +-0.32..+-0.92, y = 0.06..0.37)
    for part in (b.seen, b.solid):
        mat = m["grass_damp"] if part is b.seen else b.first
        sloped_strip_x(part, X0, X1, 0.32, 0.06, 0.92, 0.37, 0.06, mat)
        sloped_strip_x(part, X0, X1, -0.32, 0.06, -0.92, 0.37, 0.06, mat)
    # Upper roadside & field-edge grass slopes (z = +-0.90..+-1.55, y = 0.36..0.68)
    for part in (b.seen, b.solid):
        mat = m["grass_upper"] if part is b.seen else b.first
        sloped_strip_x(part, X0, X1, 0.90, 0.36, 1.55, 0.68, 0.06, mat)
        sloped_strip_x(part, X0, X1, -0.90, 0.36, -1.55, 0.68, 0.06, mat)

    # 2. East field-entrance embankment & gravel driveway over the culvert (x = +3.40 .. +6.00 m)
    # Earth embankment shoulders flanking the pipe mouth (x = +3.40..+6.00)
    b.box((4.70, 0.34, -0.96), (2.60, 0.68, 1.20), m["earth"], solid=True)
    b.box((4.70, 0.34, 0.96), (2.60, 0.68, 1.20), m["earth"], solid=True)
    # Earth crown directly over the pipe barrel
    b.box((4.70, 0.61, 0.0), (2.60, 0.14, 0.80), m["earth"], solid=True)
    # Gravel field-entrance drive pad sitting across top (y = 0.66..0.74 m)
    b.box((4.70, 0.70, 0.0), (2.60, 0.08, 3.16), m["gravel"], solid=True)
    # A gravel slope up to it at each end, 1 in 6, its toe TOE m under the ground so that no lip is left where the land falls a
    # little (until 2026-12-23 the drive was a 0.74 m block: solid, it stopped a car and a person)
    end, run = 1.58, 6.0 * (0.74 + TOE)
    for part in (b.seen, b.solid):
        for way in (-1, 1):
            slope_z(part, 3.40, 6.00, way * end, 0.74, way * (end + run), -TOE, m["gravel"] if part is b.seen else b.first)

    # 3. Corrugated galvanized-steel culvert pipe mouth emerging at x = +3.02 .. +3.46 m
    # Three alternating rib rings (sides=8, axis="x" along the ditch) + dark hollow bore recess
    CY = 0.31
    b.seen.disc(bl((3.36, CY, 0.0)), 0.27, 0.12, m["culvert_steel"], axis="x", sides=8)
    b.seen.disc(bl((3.24, CY, 0.0)), 0.295, 0.08, m["culvert_steel"], axis="x", sides=8)
    b.seen.disc(bl((3.12, CY, 0.0)), 0.275, 0.10, m["culvert_steel"], axis="x", sides=8)
    # Dark interior bore cap recessed slightly inside pipe lip (x = +3.04, clear of outer lip flicker)
    b.seen.disc(bl((3.04, CY, 0.0)), 0.22, 0.05, m["culvert_dark"], axis="x", sides=8)

    # 4. Five cattail reeds in two clumps along the damp lower ditch bank (grounded solidly into slope)
    cattails = [
        (-4.10, 0.42, 0.10, 0.96),
        (-3.82, 0.56, 0.16, 0.84),
        (-0.85, -0.46, 0.12, 1.02),
        (-0.58, -0.38, 0.08, 0.86),
        (1.65, 0.48, 0.13, 0.92),
    ]
    for cx, cz, y0, h in cattails:
        b.box((cx, y0 + h / 2.0, cz), (0.036, h, 0.036), m["cattail_stalk"])
        b.box((cx, y0 + h - 0.18, cz), (0.056, 0.22, 0.056), m["cattail_head"])

    notes = (
        "Oxgate edge roadside ditch & culvert (`kit_ditch_culvert`): 12.0 m V-shaped ditch lining "
        "(upper grass, damp lower grass, dark silty bottom, 5 cattails) meeting an east gravel field "
        "entrance over a corrugated steel culvert pipe mouth. Chosen sinking rule: invert sits at "
        "y = 0.00 m and shoulders at y = 0.68 m; sink -0.68 m in Y in a cut swale so shoulders and "
        "gravel pad sit flush at road grade. One seen part; solid: the bottom, the banks and the drive. "
        "The drive has a gravel slope at each end, 1 in 6, 4.4 m long over the ground (12.0 m from toe to toe)."
    )
    record = oc.export("kit_ditch_culvert", [b.seen, b.solid], notes=notes)
    oc.preview("kit_ditch_culvert", record["size_m"])
    return record


if __name__ == "__main__":
    build()
