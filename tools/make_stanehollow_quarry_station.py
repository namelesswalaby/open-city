"""Writes mods/base/blocks/stanehollow_quarry_station.tscn: the quarry branch's station on the Old
Hole's station bench (DEVLOG Iteration 228, Part 5; Windows 84, Part 2 and Part 3's table; the PC's
item 66). Its models are art/stanehollow_quarry_station.py's (python art/build.py
stanehollow_quarry_station); its numbers are read from that script's text, and where the Drift's
headwall stands is read from the map: the place where the line's run crosses the pit's rim
(mods/base/maps/region.json, written by tools/make_region.py: run that first).

The scene is stood by core/lines.gd on the line at the station's place: zero on the rail's floor,
+z along the line, +x to its right (here the north, towards the rim). Its markers are core/blocks/:
two platforms and a board. A station in the open has no `mouth` (a stair's hole in the land) and no
`hall` (the space that counts as under the land, M1): the platforms stand on the bench, level with
the land. `drop` is 0: the land at the station is the rail's floor.

Run:  python tools/make_stanehollow_quarry_station.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "mods", "base", "blocks", "stanehollow_quarry_station.tscn")
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
LINE, STATION, PIT = "quarry_line", "stanehollow_quarry", "stanehollow_quarry"
EDGE = 3.32                     # a platform's edge from the line's middle: 6 cm from a car's side (item 235; two tracks 3.6 apart, a car 2.91 wide)
SHELTER_IN = 1.48               # the shelter's open front, back from the platform's edge (where it stood before item 235 moved the edge 0.88 m in)
SHELTER_Z = -6.0                # its middle along the platform
HALT_LAMPS = (-28.0, -12.0, 9.0, 26.0)  # item 217: a lamp at the back of each platform this far along it (clear of the shelter, -10.5 to -1.5)
HALT_GLOW = ("1", "0.9", "0.74")  # a works' light: whiter than the village's
HALT_ENERGY, HALT_RANGE = 6.5, 18.0
LAMP_LIGHT = (0.0, 5.72, 1.6)   # art/data/lamp_post.json: the light under the bowl, the arm to +z
BOARD_ON = 1.85                # the board on the shelter's back wall, inside: this far behind its open front


def art_numbers():
    nums = {}
    for line in open(os.path.join(ROOT, "art", "stanehollow_quarry_station.py"), encoding="utf-8"):
        if " = " in line and line[:1].isupper() and "," in line.split("=")[0]:
            keys = [k.strip() for k in line.split("=")[0].split(",")]
            vals = [float(v) for v in line.split("=")[1].split("#")[0].split(",")]
            nums.update(zip(keys, vals))
    return nums


def inside(p, poly):
    c = False
    for (x0, z0), (x1, z1) in zip(poly, poly[1:] + poly[:1]):
        if (z0 > p[1]) != (z1 > p[1]) and p[0] < x0 + (p[1] - z0) * (x1 - x0) / (z1 - z0):
            c = not c
    return c


def frame(run, n):
    """The station's frame as core/lines.gd makes it: origin at place n, +z along (n-1 to n+1), +x = (z.z, -z.x)."""
    a, b = run[max(n - 1, 0)], run[min(n + 1, len(run) - 1)]
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    zx, zz = dx / L, dz / L
    return (run[n][0], run[n][1], run[n][2]), (zz, -zx), (zx, zz)


def local(o, X, Z, x, z):
    return ((x - o[0]) * X[0] + (z - o[1]) * X[1], (x - o[0]) * Z[0] + (z - o[1]) * Z[1])


def main():
    nums = art_numbers()
    m = json.load(open(MAP, encoding="utf-8"))
    line = next(l for l in m["lines"] if l["name"] == LINE)
    st = next(s for s in line["stations"] if s["name"] == STATION)
    run = line["run"]
    rim = [tuple(p) for p in next(e for e in m["earthworks"] if e["name"] == PIT)["levels"][0]["line"]]
    o, X, Z = frame(run, st["at"])
    # The face: the stretch of the run that goes from outside the rim to inside it, before the station.
    face = None
    for n in range(st["at"]):
        a, b = run[n], run[n + 1]
        if not inside(a, rim) and inside(b, rim):
            lo, hi = 0.0, 1.0
            for _ in range(40):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if not inside((a[0] + (b[0] - a[0]) * mid, a[1] + (b[1] - a[1]) * mid), rim) else (lo, mid)
            t = (lo + hi) / 2
            face = ((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t), (b[0] - a[0], b[1] - a[1]))
    assert face is not None, "the quarry branch does not cross the Old Hole's rim before its station"
    (fx, fz, fy), (dx, dz) = face
    lx, lz = local(o, X, Z, fx, fz)
    # The portal's turn: its +z along the line at the face, in the station's space.
    ax, az = local((0.0, 0.0), X, Z, dx, dz)
    L = math.hypot(ax, az)
    ax, az = ax / L, az / L
    # (a basis whose z is (ax, 0, az) and y up: x = (az, 0, -ax))
    portal_xf = "Transform3D(%.5f, 0, %.5f, 0, 1, 0, %.5f, 0, %.5f, %.3f, %.3f, %.3f)" % (az, -ax, ax, az, lx, fy - o[2], lz)
    flat, ramp, w = nums["PLAT_FLAT"], nums["PLAT_RAMP"], nums["PLAT_W"]
    top = nums["PLAT_TOP"]
    s = []
    put = s.append
    put('[gd_scene format=3]\n')
    put('[ext_resource type="Script" path="res://core/blocks/platform.gd" id="platform"]')
    put('[ext_resource type="Script" path="res://core/blocks/board.gd" id="board"]')
    put('[ext_resource type="Script" path="res://core/blocks/cover.gd" id="cover"]')
    put('[ext_resource type="PackedScene" path="res://mods/base/models/quarry_platform.glb" id="platform_model"]')
    put('[ext_resource type="PackedScene" path="res://mods/base/models/quarry_shelter.glb" id="shelter_model"]')
    put('[ext_resource type="Script" path="res://core/blocks/night_light.gd" id="night"]')
    put('[ext_resource type="PackedScene" path="res://mods/base/models/lamp_post.glb" id="lamp_model"]')
    put('[ext_resource type="PackedScene" path="res://mods/base/models/drift_portal.glb" id="portal_model"]\n')
    put('[sub_resource type="SphereMesh" id="bowl"]')
    put('radius = 0.2')
    put('height = 0.3\n')
    put('[node name="stanehollow_quarry_station" type="Node3D"]')
    put('metadata/_about = "Stanehollow Quarry, the metro quarry branch\'s station on the Old Hole\'s station bench (DEVLOG Iteration 228, Part 5; '
        'Windows 84, Parts 2 and 3; the PC\'s item 66). Stood by core/lines.gd on the line at the station\'s place: zero on the rail\'s floor, '
        '+z along the line, +x to its right (the north, towards the rim). Two platforms, a stone shelter, the board, and the Drift\'s headwall '
        'over the line\'s cut in the north-west face, %.1f m back along the line. In the open: no mouth, no hall; drop 0. '
        'Written by tools/make_stanehollow_quarry_station.py: do not edit by hand."' % -lz)
    put('metadata/drop = 0.0\n')
    put('[node name="Platforms" type="Node3D" parent="."]\n')
    put('[node name="Right" parent="Platforms" instance=ExtResource("platform_model")]')
    put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.2f, 0, 0)\n' % EDGE)
    put('[node name="Left" parent="Platforms" instance=ExtResource("platform_model")]')
    put('transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %.2f, 0, 0)\n' % -EDGE)
    put('[node name="Shelter" parent="." instance=ExtResource("shelter_model")]')
    put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.2f, %.2f, %.2f)\n' % (EDGE + SHELTER_IN, top, SHELTER_Z))
    put('[node name="Drift" parent="." instance=ExtResource("portal_model")]')
    put('transform = ' + portal_xf + '\n')
    # The halt's lamps, lit as a works is (item 217, walaby and a playtester at night, 2026-12-07: "we need a flashlight"):
    # posts at the back of both platforms, their arms over the edge, a whiter, brighter light than the village's.
    put('[node name="Lamps" type="Node3D" parent="."]\n')
    put('[node name="NightLights" type="Node3D" parent="."]')
    put('script = ExtResource("night")')
    put('glow = Color(%s, %s, %s, 1)' % HALT_GLOW)
    put('metadata/_about = "The halt\'s lamps, lit while the street lamps are: a light and a glowing bowl under each post\'s head."\n')
    n = 0
    for zl in HALT_LAMPS:
        for side in (-1, 1):
            xl = side * (EDGE + w - 0.3)
            ux = -side                          # the arm over the platform, towards the line
            put('[node name="Lamp%d" parent="Lamps" instance=ExtResource("lamp_model")]' % n)
            # (rows: +z, the arm, along x by ux)
            put('transform = Transform3D(0, 0, %d, 0, 1, 0, %d, 0, 0, %.2f, %.2f, %.2f)\n' % (ux, -ux, xl, top, zl))
            lx, ly = xl + ux * LAMP_LIGHT[2], top + LAMP_LIGHT[1]
            put('[node name="Bowl%d" type="MeshInstance3D" parent="NightLights"]' % n)
            put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.3f, %.3f, %.3f)' % (lx, ly + 0.05, zl))
            put('mesh = SubResource("bowl")\n')
            put('[node name="Light%d" type="OmniLight3D" parent="NightLights"]' % n)
            put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.3f, %.3f, %.3f)' % (lx, ly - 0.2, zl))
            put('light_color = Color(%s, %s, %s, 1)' % HALT_GLOW)
            put('light_energy = %.1f' % HALT_ENERGY)
            put('omni_range = %.1f' % HALT_RANGE)
            put('omni_attenuation = 1.2')
            put('distance_fade_enabled = true')
            put('distance_fade_begin = 160.0')
            put('distance_fade_length = 40.0\n')
            n += 1
    put('[node name="ShelterLight" type="OmniLight3D" parent="NightLights"]')
    put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.2f, %.2f, %.2f)' % (EDGE + SHELTER_IN + 0.85, top + 2.6, SHELTER_Z))
    put('light_color = Color(%s, %s, %s, 1)' % HALT_GLOW)
    put('light_energy = 2.2')
    put('omni_range = 7.0\n')
    put('[node name="Markers" type="Node3D" parent="."]\n')
    put('[node name="PlatformRight" type="Node3D" parent="Markers"]')
    put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.2f, %.2f, 0)' % (EDGE, top))
    put('script = ExtResource("platform")')
    put('size = Vector2(%g, %g)\n' % (flat, w))
    put('[node name="PlatformLeft" type="Node3D" parent="Markers"]')
    put('transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %.2f, %.2f, 0)' % (-EDGE, top))
    put('script = ExtResource("platform")')
    put('size = Vector2(%g, %g)\n' % (flat, w))
    put('[node name="BoardRight" type="Node3D" parent="Markers"]')
    put('transform = Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %.2f, %.2f, %.2f)' % (EDGE + SHELTER_IN + BOARD_ON, top + 1.9, SHELTER_Z))
    put('script = ExtResource("board")')
    put('size = Vector2(2, 0.6)\n')
    # The shelter's dry floor, for waiting out the rain (core/blocks/cover.gd; Windows 100):
    # inside its open front, clear of the bench, its slate roof the ordinary roof's sound.
    put('[node name="ShelterFloor" type="Node3D" parent="Markers"]')
    put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.2f, %.2f, %.2f)' % (EDGE + SHELTER_IN + 0.85, top, SHELTER_Z))
    put('script = ExtResource("cover")')
    put('size = Vector2(1.5, 8.0)')
    put('kind = "shelter"')
    put('room = 6')
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s).rstrip() + "\n")
    print("wrote %s: the station at place %d (%.1f, %.1f) at %.2f; the Drift's face at (%.1f, %.1f), %.1f m back along the line, %.1f m to its side"
          % (os.path.relpath(OUT, ROOT), st["at"], o[0], o[1], o[2], fx, fz, -lz, lx))


if __name__ == "__main__":
    main()
