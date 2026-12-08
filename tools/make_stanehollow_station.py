"""Writes mods/base/blocks/stanehollow_station.tscn: Stanehollow's own station on the quarry branch (the PC's
item 207; walaby, playing, 2026-12-07 17:47: "the train stations to other towns like the quarry probably
don't empty directly into an industrial zone, right?"). It stands on the long straight north of the village,
at the foot of the village's north-south street carried on north as the station road
(stanehollow_station_road, tools/make_region.py QUARRY "town"): off the train, up the road, and the cross is
some 450 m down one straight street.

Its models are the Old Hole Halt's platforms and shelter (art/stanehollow_quarry_station.py) and the ramp up
from the road (art/stanehollow_station.py). Where the road ends, and the land under each lamp, are read from
the map (mods/base/maps/region.json, written by tools/make_region.py: run that first).

The scene is stood by core/lines.gd on the line at the station's place: zero on the rail's floor, +z along the
line, +x to its right (the north-east, away from the village). Its markers are core/blocks/: two platforms, a
board in the shelter, the shelter's dry floor. In the open: no mouth, no hall; drop 0. The lamps (on the
platforms and along the station road's east pavement, down to the village's own) are lit with the street
lamps (core/blocks/night_light.gd).

Run:  python tools/make_stanehollow_station.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "mods", "base", "blocks", "stanehollow_station.tscn")
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
LINE, STATION, ROAD = "quarry_line", "stanehollow", "stanehollow_station_road"
CELL = 100.0
EDGE = 3.32                     # a platform's edge from the line's middle: 6 cm from a car's side (item 235; as the Old Hole Halt's)
PLAT_W, PLAT_TOP = 3.88, 1.0    # art/stanehollow_quarry_station.py
SHELTER_IN, SHELTER_Z, BOARD_ON = 1.48, 14.0, 1.85     # (the shelter where it stood before item 235 moved the edge 0.88 m in)
RAMP_L = 10.0                   # art/stanehollow_station.py
LAMP_SIDE = 9.6                 # the road's lamps: this far east of its middle, on the pavement (main_street: kerb at 7.0, lot edge 11.0)
LAMP_EVERY = 32.0               # ...and this far apart, from the station down to the village's edge
LAMP_LIGHT = (0.0, 5.72, 1.6)   # art/data/lamp_post.json: the light under the bowl, the arm to +z
PLATFORM_LAMPS = (-27.0, -9.0, 9.0, 27.0)  # a lamp at the back of each platform this far along it (and one at the ramp's foot)
# How bright the lamps are (item 217, walaby and a playtester at night, 2026-12-07: "your train station needs to be lit
# better"): at 1.6 they were a third of a street lamp's 7.0 (core/square.gd, _hang_light) and the platforms lay dark between.
LAMP_ENERGY, LAMP_RANGE = 5.5, 16.0
SHELTER_LIGHT = (2.6, 2.2, 7.0)  # a lamp under the shelter's roof: its height over the platform, energy, range


def read_map():
    m = json.load(open(MAP, encoding="utf-8"))
    first, rows = m["heights"]["origin"], m["heights"]["rows"]

    def corner(i, j):
        return rows[j - first[1]][i - first[0]]

    def land(x, z):
        fx, fz = x / CELL + 0.5, z / CELL + 0.5
        i, j = int(math.floor(fx)), int(math.floor(fz))
        tx, tz = fx - i, fz - j
        return ((corner(i, j) * (1 - tx) + corner(i + 1, j) * tx) * (1 - tz)
                + (corner(i, j + 1) * (1 - tx) + corner(i + 1, j + 1) * tx) * tz)
    return m, land


def frame(run, n):
    """The station's frame as core/lines.gd makes it: origin at place n, +z along (n-1 to n+1), +x = (z.z, -z.x)."""
    a, b = run[max(n - 1, 0)], run[min(n + 1, len(run) - 1)]
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    zx, zz = dx / L, dz / L
    return (run[n][0], run[n][1], run[n][2]), (zz, -zx), (zx, zz)


def local(o, X, Z, x, z):
    return ((x - o[0]) * X[0] + (z - o[1]) * X[1], (x - o[0]) * Z[0] + (z - o[1]) * Z[1])


def yaw_xf(dx, dz, x, y, z):
    """A Transform3D whose +z points along (dx, dz) (station space), y up, at (x, y, z)."""
    L = math.hypot(dx, dz)
    ax, az = dx / L, dz / L
    # (A scene's Transform3D is written by the basis's rows, so +z = (ax, 0, az) is the third column. Until item 217 this
    # wrote the columns, and every post's arm pointed away from its own light and bowl.)
    return "Transform3D(%.5f, 0, %.5f, 0, 1, 0, %.5f, 0, %.5f, %.3f, %.3f, %.3f)" % (az, ax, -ax, az, x, y, z)


def main():
    m, land = read_map()
    line = next(l for l in m["lines"] if l["name"] == LINE)
    st = next(s for s in line["stations"] if s["name"] == STATION)
    road = next(w for w in m["ways"] if w["name"] == ROAD)
    o, X, Z = frame(line["run"], st["at"])
    end = min(road["run"], key=lambda q: q[1])          # the road's north end, by the station
    town = max(road["run"], key=lambda q: q[1])         # its south end, the village's street
    ex, ez = local(o, X, Z, end[0], end[1])
    assert ex < -(EDGE + PLAT_W + RAMP_L + 4.0), "the station road ends on the station (%.1f m from the line)" % -ex
    # The ramp: from the town platform's back edge straight out towards the road's end, its foot on the land.
    ramp_top = (-(EDGE + PLAT_W), 0.0)
    foot_w = (o[0] + X[0] * (ramp_top[0] - RAMP_L), o[1] + X[1] * (ramp_top[0] - RAMP_L))
    foot_drop = land(foot_w[0], foot_w[1]) - o[2]
    assert abs(foot_drop) < 0.35, "the ramp's foot %.2f m off the land" % foot_drop
    # The lamps: world places, each with the land under it and the way its arm points (world).
    lamps = []
    for zl in PLATFORM_LAMPS:                       # at the back of each platform, the arm over it
        for side in (-1, 1):
            xl = side * (EDGE + PLAT_W - 0.3)
            lamps.append(("platform", (xl, PLAT_TOP, zl), (-side, 0.0)))
    lamps.append(("ramp", (ramp_top[0] - RAMP_L - 1.2, None, 2.6), (1.0, 0.0)))       # at the ramp's foot, the arm up it
    length = town[1] - end[1]
    k = 0
    while k * LAMP_EVERY < length - 10.0:           # down the road's east pavement to the village's edge
        wz = end[1] + 6.0 + k * LAMP_EVERY
        wx = end[0] + LAMP_SIDE
        xl, zl = local(o, X, Z, wx, wz)
        ax, az = local((0.0, 0.0), X, Z, -1.0, 0.0)     # the arm west, over the road
        lamps.append(("road", (xl, None, zl), (ax, az)))
        k += 1
    road_lamps = sum(1 for l in lamps if l[0] == "road")

    s = []
    put = s.append
    put('[gd_scene format=3]\n')
    put('[ext_resource type="Script" path="res://core/blocks/platform.gd" id="platform"]')
    put('[ext_resource type="Script" path="res://core/blocks/board.gd" id="board"]')
    put('[ext_resource type="Script" path="res://core/blocks/cover.gd" id="cover"]')
    put('[ext_resource type="Script" path="res://core/blocks/night_light.gd" id="night"]')
    put('[ext_resource type="PackedScene" path="res://mods/base/models/quarry_platform.glb" id="platform_model"]')
    put('[ext_resource type="PackedScene" path="res://mods/base/models/quarry_shelter.glb" id="shelter_model"]')
    put('[ext_resource type="PackedScene" path="res://mods/base/models/station_ramp.glb" id="ramp_model"]')
    put('[ext_resource type="PackedScene" path="res://mods/base/models/lamp_post.glb" id="lamp_model"]\n')
    put('[sub_resource type="SphereMesh" id="bowl"]')
    put('radius = 0.2')
    put('height = 0.3\n')
    put('[node name="stanehollow_station" type="Node3D"]')
    put('metadata/_about = "Stanehollow, the quarry branch\'s station for the village (the PC\'s item 207), on the straight north of it at the foot '
        'of the station road, the village\'s north-south street carried on north (its end %.1f m to the left of the line). Stood by core/lines.gd '
        'on the line at the station\'s place: zero on the rail\'s floor, +z along the line, +x to its right (the north-east). Two platforms, the '
        'stone shelter and its board on the village side, a ramp from that platform down to the road, lamps on the platforms and %d down the '
        'road\'s east pavement to the village. In the open: no mouth, no hall; drop 0. Written by tools/make_stanehollow_station.py: do not '
        'edit by hand."' % (-ex, road_lamps))
    put('metadata/drop = 0.0\n')
    put('[node name="Platforms" type="Node3D" parent="."]\n')
    put('[node name="Right" parent="Platforms" instance=ExtResource("platform_model")]')
    put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.2f, 0, 0)\n' % EDGE)
    put('[node name="Left" parent="Platforms" instance=ExtResource("platform_model")]')
    put('transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %.2f, 0, 0)\n' % -EDGE)
    put('[node name="Shelter" parent="." instance=ExtResource("shelter_model")]')
    put('transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %.2f, %.2f, %.2f)\n' % (-(EDGE + SHELTER_IN), PLAT_TOP, SHELTER_Z))
    put('[node name="Ramp" parent="." instance=ExtResource("ramp_model")]')
    put('transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %.2f, 0, %.2f)\n' % ramp_top)
    put('[node name="Lamps" type="Node3D" parent="."]\n')
    put('[node name="NightLights" type="Node3D" parent="."]')
    put('script = ExtResource("night")')
    put('metadata/_about = "The station\'s lamps, lit while the street lamps are: a light and a glowing bowl under each post\'s head."\n')
    for n, (kind, (xl, yl, zl), (ax, az)) in enumerate(lamps):
        if yl is None:
            wx, wz = o[0] + X[0] * xl + Z[0] * zl, o[1] + X[1] * xl + Z[1] * zl
            yl = land(wx, wz) - o[2]
        L = math.hypot(ax, az)
        ux, uz = ax / L, az / L
        lx, ly, lz = xl + ux * LAMP_LIGHT[2], yl + LAMP_LIGHT[1], zl + uz * LAMP_LIGHT[2]
        put('[node name="Lamp%d" parent="Lamps" instance=ExtResource("lamp_model")]' % n)
        put('transform = ' + yaw_xf(ax, az, xl, yl, zl) + '\n')
        put('[node name="Bowl%d" type="MeshInstance3D" parent="NightLights"]' % n)
        put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.3f, %.3f, %.3f)' % (lx, ly + 0.05, lz))
        put('mesh = SubResource("bowl")\n')
        put('[node name="Light%d" type="OmniLight3D" parent="NightLights"]' % n)
        put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.3f, %.3f, %.3f)' % (lx, ly - 0.2, lz))
        put('light_color = Color(1, 0.82, 0.55, 1)')
        put('light_energy = %.1f' % LAMP_ENERGY)
        put('omni_range = %.1f' % LAMP_RANGE)
        put('omni_attenuation = 1.2')
        put('distance_fade_enabled = true')
        put('distance_fade_begin = 160.0')
        put('distance_fade_length = 40.0\n')
    put('[node name="ShelterLight" type="OmniLight3D" parent="NightLights"]')     # (item 217: the shelter's own lamp, under its roof)
    put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.2f, %.2f, %.2f)' % (-(EDGE + SHELTER_IN + 0.85), PLAT_TOP + SHELTER_LIGHT[0], SHELTER_Z))
    put('light_color = Color(1, 0.82, 0.55, 1)')
    put('light_energy = %.1f' % SHELTER_LIGHT[1])
    put('omni_range = %.1f' % SHELTER_LIGHT[2])
    put('distance_fade_enabled = true')
    put('distance_fade_begin = 120.0')
    put('distance_fade_length = 30.0\n')
    put('[node name="Markers" type="Node3D" parent="."]\n')
    put('[node name="PlatformRight" type="Node3D" parent="Markers"]')
    put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.2f, %.2f, 0)' % (EDGE, PLAT_TOP))
    put('script = ExtResource("platform")')
    put('size = Vector2(60, %g)\n' % PLAT_W)
    put('[node name="PlatformLeft" type="Node3D" parent="Markers"]')
    put('transform = Transform3D(-1, 0, 0, 0, 1, 0, 0, 0, -1, %.2f, %.2f, 0)' % (-EDGE, PLAT_TOP))
    put('script = ExtResource("platform")')
    put('size = Vector2(60, %g)\n' % PLAT_W)
    put('[node name="BoardLeft" type="Node3D" parent="Markers"]')
    put('transform = Transform3D(0, 0, 1, 0, 1, 0, -1, 0, 0, %.2f, %.2f, %.2f)' % (-(EDGE + SHELTER_IN + BOARD_ON), PLAT_TOP + 1.9, SHELTER_Z))
    put('script = ExtResource("board")')
    put('size = Vector2(2, 0.6)\n')
    put('[node name="ShelterFloor" type="Node3D" parent="Markers"]')
    put('transform = Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.2f, %.2f, %.2f)' % (-(EDGE + SHELTER_IN + 0.85), PLAT_TOP, SHELTER_Z))
    put('script = ExtResource("cover")')
    put('size = Vector2(1.5, 8.0)')
    put('kind = "shelter"')
    put('room = 6')
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(s).rstrip() + "\n")
    print("wrote %s: the station at place %d (%.1f, %.1f) at %.2f; the road's end %.1f m to its left; the ramp's foot %.2f m off the land; "
          "%d lamps (%d down the road, %.0f m of it)" % (os.path.relpath(OUT, ROOT).replace(os.sep, "/"), st["at"], o[0], o[1], o[2], -ex,
                                                           foot_drop, len(lamps), road_lamps, length))


if __name__ == "__main__":
    main()
