"""Writes mods/base/blocks/omni_mart_quarry_road.tscn: the first Omni Mart filling station, on square
[22, 16], beside the Quarry Road just past its exit off the ring (the PC's item 376; walaby,
2026-12-09, afternoon: "I see omni mart being along the highway exits outside the city directly
competing with mega corp gas stations/mini marts"). The Quarry Road is the way to Stanehollow, the
town already built out; the station is on its south side, the right hand of the traffic leaving the
ring for the town.

    python tools/make_omni_mart.py

The Quarry Road crosses the squares on a slant, so the station is turned to face it: its four models
(art/omni_mart.py: forecourt, canopy, sign, shop, sharing one origin under the canopy's middle with the
road side at +Z) are stood with one transform, read from the road's own line in
mods/base/maps/region.json, and kept inside the square. Run it again if the road moves; do not edit
the scene by hand. tools/make_region.py's HAND_CELLS puts the block on the map.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
SQUARE = (22, 16)
CELL = 100.0
ROAD = "quarry_road"
BACK = 46.0          # the canopy's middle, in metres from the square's middle towards the road
ALONG = 4.0          # and along the road, away from the ring (keeps the forecourt inside the square)
OUT = os.path.join(ROOT, "mods", "base", "blocks", "omni_mart_quarry_road.tscn")
# The station's corners in its own frame (x across, z towards the road), for the check that it stays in.
REACH = [(-16.0, -26.0), (16.0, -26.0), (16.0, 6.0), (-16.0, 6.0), (-12.7, 5.0), (-12.7, 7.2)]


def road_frame():
    """The road's direction t (away from the ring) at the square, and f, the way from the square to the road."""
    with open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8") as fh:
        ways = {w["name"]: w for w in json.load(fh)["ways"]}
    run = ways[ROAD]["run"]
    mx, mz = SQUARE[0] * CELL, SQUARE[1] * CELL
    best = None
    for a, b in zip(run, run[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dz)
        tx, tz = dx / ln, dz / ln
        s = max(0.0, min(ln, (mx - a[0]) * tx + (mz - a[1]) * tz))
        px, pz = a[0] + tx * s, a[1] + tz * s
        d = math.hypot(mx - px, mz - pz)
        if best is None or d < best[0]:
            best = (d, (tx, tz), ((px - mx) / d, (pz - mz) / d))
    return best


def main():
    dist, t, f = road_frame()
    # The station's +Z is f; its +X is then (f.z, -f.x) turned... a turn about y by theta: +Z -> (sin, cos), +X -> (cos, -sin).
    sin, cos = f[0], f[1]
    bx = (cos, 0.0, -sin)
    bz = (sin, 0.0, cos)
    ox = f[0] * BACK + t[0] * ALONG
    oz = f[1] * BACK + t[1] * ALONG
    for x, z in REACH:
        wx, wz = ox + bx[0] * x + bz[0] * z, oz + bx[2] * x + bz[2] * z
        assert abs(wx) < 50.0 and abs(wz) < 50.0, "the station leaves its square at (%.1f, %.1f)" % (wx, wz)
    front = BACK + 6.0
    # A scene file writes a basis by rows (x.x, y.x, z.x, then x.y ..., then x.z ...), not by columns.
    tf = "Transform3D(%.5f, 0, %.5f, 0, 1, 0, %.5f, 0, %.5f, %.3f, 0, %.3f)" % (bx[0], bz[0], bx[2], bz[2], ox, oz)

    def at(x, y, z):
        return "Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, %.2f, %.2f, %.2f)" % (x, y, z)

    lights = []
    for x in (-7.5, -2.5, 2.5, 7.5):
        lights.append(("Canopy%d" % (len(lights) + 1), at(x, 4.9, 0.0), "Color(0.95, 0.97, 1, 1)", 2.2, 11.0))
    lights += [("Shop1", at(-3.5, 3.6, -19.0), "Color(0.95, 0.97, 1, 1)", 1.4, 8.0),
               ("Shop2", at(3.5, 3.6, -19.0), "Color(0.95, 0.97, 1, 1)", 1.4, 8.0),
               ("SignEast", at(-11.0, 15.4, 5.0), "Color(0.7, 1, 0.45, 1)", 1.2, 7.0),
               ("SignWest", at(-13.0, 15.4, 5.0), "Color(0.7, 1, 0.45, 1)", 1.2, 7.0)]
    glow = '{"canopy_light": Color(1, 0.98, 0.92, 1), "ring": Color(0.61, 0.81, 0.24, 1), "road": Color(0.95, 0.94, 0.9, 1)}'
    out = ['[gd_scene format=3]', '',
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]',
           '[ext_resource type="Script" path="res://core/blocks/glow.gd" id="glow"]',
           '[ext_resource type="Script" path="res://core/blocks/night_glass.gd" id="night_glass"]',
           '[ext_resource type="Script" path="res://core/blocks/night_light.gd" id="night_light"]',
           '[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]']
    for name in ("forecourt", "canopy", "sign", "shop"):
        out.append('[ext_resource type="PackedScene" path="res://mods/base/models/omni_mart_%s.glb" id="%s"]' % (name, name))
    out += ['', '[node name="omni_mart_quarry_road" type="Node3D"]', 'script = ExtResource("block")',
            'title = "Omni Mart, the Quarry Road"', 'ground_color = Color(0.37, 0.43, 0.28, 1)',
            'more = {"pavement_ring": false, "roads": false}',
            'metadata/_about = "The first Omni Mart filling station (1969), on the Quarry Road\'s south side just past its exit off '
            'the ring, the way to Stanehollow: the forecourt, the canopy over two islands of pumps, the tall sign for the motorway, '
            'the shop behind the pumps, walked into (DEVLOG, the PC\'s item 376; mods/base/brands/omni_mart.json). Turned to face '
            'the road, %.0f m from the square\'s middle; its front %.0f m of it. Written by tools/make_omni_mart.py: do not edit by hand."' % (dist, front),
            '', '[node name="Station" type="Node3D" parent="."]', 'transform = ' + tf, '']
    for name, pad, walk, height in (("Forecourt", True, False, 0.15), ("Canopy", True, False, 6.2), ("Sign", True, False, 17.5), ("Shop", True, True, 4.9)):
        low = name.lower()
        out += ['[node name="%s" type="Node3D" parent="Station"]' % name, 'script = ExtResource("glow")', 'roles = ' + glow, 'power = 2.0',
                'metadata/pad = "omni"']
        if walk:
            out.append('metadata/walk_in = true')
        out += ['metadata/height = %.2f' % height, '', '[node name="Model" parent="Station/%s" instance=ExtResource("%s")]' % (name, low), '']
        if walk:
            out += ['[node name="NightGlass" type="Node3D" parent="Station/%s"]' % name, 'script = ExtResource("night_glass")',
                    'target = NodePath("..")', 'share = 1.0', 'by_world = true', '']
    out += ['[node name="NightLights" type="Node3D" parent="Station"]', 'script = ExtResource("night_light")', '']
    for name, tr, col, energy, rng in lights:
        out += ['[node name="%s" type="OmniLight3D" parent="Station/NightLights"]' % name, 'transform = ' + tr,
                'light_color = ' + col, 'light_energy = %.1f' % energy, 'omni_range = %.1f' % rng, 'distance_fade_enabled = true',
                'distance_fade_begin = 250.0', '']
    out += ['[node name="Things" type="Node3D" parent="Station"]', '']
    side = "Transform3D(0, 0, -1, 0, 1, 0, 1, 0, 0, %.2f, %.2f, %.2f)"      # turned to lie along the islands
    for name, x, z, thing, tr in (("Car", 5.5, 2.6, "base:sedan", side), ("Bench", -3.0, -12.4, "base:bench", None),
                                  ("Bin", -9.4, 0.0, "base:trash_can", None)):
        out += ['[node name="%s" type="Node3D" parent="Station/Things"]' % name, 'transform = ' + ((tr % (x, 0.5, z)) if tr else at(x, 0.5, z)),
                'script = ExtResource("spawn")', 'thing = "%s"' % thing, '']
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out))
    print("wrote %s: road %.1f m from the square's middle, station at (%.1f, %.1f), facing (%.3f, %.3f)" % (
        os.path.relpath(OUT, ROOT), dist, ox, oz, f[0], f[1]))


if __name__ == "__main__":
    main()
