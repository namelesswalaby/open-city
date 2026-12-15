"""Back-of-Shop Kit: Fenced Dumpster Pen (`kit_dumpster_pen`, 4.00 x 6.00 m concrete pad, three
2.10 m privacy enclosure walls, twin swung-open steel-framed wooden gates at +Z, yellow bollards,
and two 6-yard steel dumpsters with black plastic lids inside).

Run with:  python3 art/build.py kit_dumpster_pen
Writes mods/base/models/kit_dumpster_pen.glb and art/data/kit_dumpster_pen.json.
Zero on ground at pen centre; open gate faces +Z. Solid collider: `solid-colonly`.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

COLOURS = {
    "concrete": "#9a9791",
    "cmu_block": "#b8b0a2",
    "wood_slat": "#7a583b",
    "steel_dark": "#3d4349",
    "dumpster_green": "#2b5239",
    "lid_black": "#222528",
    "safety_yellow": "#dba92a",
}

WX, WZ = 4.00, 6.00
W, E = -WX / 2.0, WX / 2.0        # -2.00 .. +2.00
N, S = -WZ / 2.0, WZ / 2.0        # -3.00 .. +3.00
WH = 2.10
T = 0.22


def _dumpster(b, m, cz):
    """Classic 6-yard rear-load dark-green steel commercial dumpster with black plastic lids."""
    # Main steel tub (2.00 wide x 1.30 tall x 1.65 deep) + forklift side pockets
    b.box((0.0, 0.74, cz), (2.05, 1.32, 1.65), m["dumpster_green"], solid=True)
    for sx in (-1, 1):
        b.box((sx * 1.08, 0.65, cz), (0.14, 0.20, 0.45), m["steel_dark"])
    # Twin black plastic sloped lids (one slightly ajar!)
    b.box((-0.52, 1.44, cz), (0.98, 0.08, 1.68), m["lid_black"], solid=True)
    b.box((0.52, 1.46, cz - 0.04), (0.98, 0.08, 1.68), m["lid_black"], solid=True)


def build():
    oc.reset()
    m = {role: oc.mat(role, c, rough=0.35 if role == "lid_black" else 0.88) for role, c in COLOURS.items()}
    b = Build("kit_dumpster_pen")
    b.first = m["cmu_block"]

    # Concrete pad (-0.15 .. +0.06 m, exact 4.00 x 6.00 m)
    b.box((0.0, -0.045, 0.0), (WX, 0.21, WZ), m["concrete"], solid=True)
    # Three 2.10 m split-face concrete/wood privacy enclosure walls (West, North, East)
    b.wall("x", N + T / 2.0, W, E, WH, m["cmu_block"], thick=T, bottom=0.06)
    b.wall("z", W + T / 2.0, N + T, S, WH, m["cmu_block"], thick=T, bottom=0.06)
    b.wall("z", E - T / 2.0, N + T, S, WH, m["cmu_block"], thick=T, bottom=0.06)
    # Wall top steel coping cap
    b.box((0.0, WH + 0.04, N + T / 2.0), (WX + 0.06, 0.08, T + 0.06), m["steel_dark"])
    for sx in (-1, 1):
        b.box((sx * (WX / 2.0 - T / 2.0), WH + 0.04, 0.0), (T + 0.06, 0.08, WZ), m["steel_dark"])

    # Twin Heavy Steel-Framed Slatted Wood Gates SWUNG OPEN 90 deg outward at +Z (clear 3.40 m width!)
    for sx in (-1, 1):
        gx = sx * (WX / 2.0 - 0.14)
        # Gate hinge steel post
        b.box((gx, WH / 2.0, S), (0.14, WH, 0.14), m["steel_dark"], solid=True)
        # Swung-open gate leaf projecting +1.70 m outward along +Z (leaving 3.40 m clear inside!)
        b.box((gx, 1.06, S + 0.90), (0.10, 1.96, 1.72), m["wood_slat"], solid=True)
        b.box((gx, 2.04, S + 0.90), (0.12, 0.08, 1.76), m["steel_dark"])
        b.box((gx, 0.14, S + 0.90), (0.12, 0.08, 1.76), m["steel_dark"])
        # Yellow corner steel protective bollards
        b.box((sx * (WX / 2.0 + 0.22), 0.56, S + 0.12), (0.18, 1.12, 0.18), m["safety_yellow"], solid=True)

    # Two dark-green 6-yard commercial dumpsters tucked cleanly inside the 4 x 6 m pen
    _dumpster(b, m, -1.65)
    _dumpster(b, m, 0.65)

    notes = (
        "Back-of-Shop Kit: Fenced Dumpster Pen (`kit_dumpster_pen`, 4.00 x 6.00 m concrete pad, "
        "overall 4.62 x 7.78 x 2.14 m with swung-open gates & corner bollards). Three 2.10 m CMU "
        "privacy walls, twin steel-framed wooden gates swung open at +Z (3.40 m clear opening), "
        "yellow protective bollards, and two dark-green 6-yard dumpsters with black lids inside. "
        "Zero on ground at pad centre. Solid collider: `solid-colonly`."
    )
    record = oc.export("kit_dumpster_pen", [b.seen, b.solid], notes=notes)
    b.solid.obj.hide_render = True
    b.solid.obj.hide_viewport = True
    oc.preview("kit_dumpster_pen", record["size_m"], shots=(("front", 35, 22), ("back", 215, 22)), middle=bl((0.0, 1.0, 0.0)))


if __name__ == "__main__":
    build()
