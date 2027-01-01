"""NAM-184. Six plots from plan_oxgate_edges, off row_2_1 at (-7150,3150).
Run make_region.py first. The maker writes the squares and the game's routes.
--break=way, cell or lot spoils the checks in memory only.
"""
import json
import math
from pathlib import Path
import re
import sys

import make_oxgate_college as ground
import make_oxgate_south as south

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "mods/base"
KEY = "oxgate_sawmill"
LANE = KEY + "_lane"
SQUARES = [(x, z) for z in range(33, 39) for x in (-72, -71)]
MODELS = ("farmhouse", "long_house", "cabin", "mobile_home", "brick_house", "barn_home")
# Outside the steps, inside the door, parking side and finishes, in the models' own metres.
ENTRIES = [
    ((0, 9), (0, 3.5), -17, "gravel"),
    ((-1, 6.5), (-1, 1.2), 16, "drive"),
    ((0, 8), (0, 3), 12, "gravel"),
    ((7.5, 4.9), (0.8, 5.4), -12, "gravel"),
    ((3.25, 7.5), (3.25, 2.6), -16, "drive"),
    ((0, 11), (0, 5), -15, "gravel"),
]
FLOORS = [(0.6, 3.6), (0.3,), (0.45, 3.05), (0.6,), (0.5, 0.12), (0.2, 3.5)]
COLOURS = {"gravel": ("#998d74", .034), "drive": ("#565451", .034),
           "walk": ("#b8ae95", .042), "edge": ("#e1dbbd", .046),
           "pool": ("#4c9ba3", .045), "soil": ("#80674e", .034)}
BREAK = next((a[8:] for a in sys.argv if a.startswith("--break=")), "")


def name(k):
    return f"{KEY}_{-k[0]}_{k[1]}"


def cells():
    return [{"at": list(k), "block": "base:" + name(k)} for k in SQUARES]


def ways():
    # Import the drawing only when needed. It reads the previous region at import.
    import plan_oxgate_edges as E
    line = next(q for n, _, q, _, _ in E.LANES if n == "Sawmill Lane")
    return [{"name": LANE, "kind": "country", "look": "street", "lanes": 2, "lane_width": 2.75, "rank": 1,
             "speed": 9, "run": [list(p) for p in E.O.smooth(line, 20)]}]


def square(p):
    return tuple(math.floor(v / 100 + .5) for v in p)


def rooms(model, index):
    """Use the artists' standing points, one per room. The extra points are
    second positions in the same room, or the open part under the loft."""
    source = (HERE.parent / "art" / (model + ".py")).read_text()
    floor = 0
    points = {}
    for line in source.splitlines():
        if line.startswith("h.y = UP") or line.startswith("h.y = GY"):
            floor = 1
        elif line.startswith("h.y = FY"):
            floor = 0
        for label, x, z in re.findall(r'h.room\("([^"]+)", ([-.0-9]+), ([-.0-9]+)\)', line):
            if "," in label or label in ("under the loft", "chart table"):
                continue
            points[label] = [float(x), FLOORS[index][floor], float(z)]
    return points


def closest(p, road):
    def foot(a, b):
        t = sum((x - u) * (v - u) for x, u, v in zip(p, a, b)) / math.dist(a, b) ** 2
        return tuple(u + min(1, max(0, t)) * (v - u) for u, v in zip(a, b))
    return min((foot(a, b) for a, b in zip(road, road[1:])), key=lambda q: math.dist(p, q))


def toward(a, b, length):
    return tuple(u + (v - u) * length / math.dist(a, b) for u, v in zip(a, b))


class Paving(ground.Sheet):
    """Use the college's strips and the game's 2 m ground grid, including
    the diagonal in each grid square. A slanted drive has no stepped edges."""
    def lay(self, kind, q):
        for tile, x, z in ground.tiles(q, 2):
            k = square((x + 1, z + 1))
            for side in [ground.clip(tile, (-1, 1), z - x), ground.clip(tile, (1, -1), x - z)]:
                for a, b, c in ground.fan(side):
                    turn = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                    if abs(turn) > .0001:
                        self.at.setdefault(k, {}).setdefault(kind, []).extend((a, b, c) if turn > 0 else (a, c, b))


def build():
    import plan_oxgate_edges as E
    # Re-run the drawing with its original roads. Otherwise the new lane
    # itself counts as a competing road and moves the lots on the next run.
    E.G.MAP["ways"] = [w for w in E.G.MAP["ways"] if w["name"] != LANE]
    plots, lines = E.plots(E.O.Ground())
    road = next(q for n, _, q, _, _ in lines if n == "Sawmill Lane")
    plots = sorted((p for p in plots if p["lane"] == "Sawmill Lane"), key=lambda p: p["i"])
    sheet = Paving()
    homes, objects, cars, trees, lamps, details = [], [], [], [], [], []
    for plot in plots:
        i = plot["i"]
        model = KEY + "_" + MODELS[i]
        label = MODELS[i].title().replace("_", "")
        a, b, c, d = plot["house"]
        origin = E.mid(plot["house"])
        front = tuple((x - y) / math.dist(a, d) for x, y in zip(a, d))
        yaw = math.degrees(math.atan2(*front))

        def at(x, z):
            return tuple(u + v for u, v in zip(origin, south.turned(x, z, yaw)))

        def place(n, g, x, z, turn=0, who=""):
            pos = at(x, z)
            objects.append((n, g, pos, yaw + turn, who, i))

        def detail(n, x, z, pieces):
            details.append((n, at(x, z), yaw, pieces))

        place(label, model, 0, 0, who=E.HOUSES[i][1])
        entry, inside, offset, finish = ENTRIES[i]
        step = at(*entry)
        # Give the hoist and its drip tray a wide berth on the way to the side deck.
        approach = [at(7.5, 12), step] if i == 3 else [toward(step, closest(step, road), 6), step]
        kerb = closest(approach[0], road)
        walk = [toward(kerb, approach[0], 8.2)] + approach
        if i == 3:
            walk += [at(3.6, 4.9), at(3.6, 5.25), at(1.4, 5.25)]
        walk.append(at(*inside))
        path = [toward(kerb, approach[0], 6.1)] + approach
        sheet.strip("walk", path, 1.9)
        for a, b in zip(path, path[1:]):
            dx, dz = (b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)
            for side in [-1, 1]:
                sheet.strip("edge", [(p[0] - side * dz * .9, p[1] + side * dx * .9) for p in (a, b)], .12)
        end = at(offset, 1)
        mouth = closest(end, road)
        drive = [mouth, end]
        sheet.strip(finish, [toward(mouth, end, 4.8), at(offset, -3)], 5.8)
        count = E.HOUSES[i][5]
        side = 1 if offset > 0 else -1
        bays = 2 if i == 3 else count
        edge = 3 + bays * 3.3
        sheet.lay(finish, [at(offset + side * x, z) for x, z in [(-2.9, 0), (edge, 0), (edge, 13), (-2.9, 13)]])
        for j in range(count):
            position = at(offset + side * (4.5 + j % bays * 3.3), 4 + j // bays * 6)
            cars.append((position, yaw, ["pickup", "sedan", "van", "sedan"][j], (i + j) % 6, i))
        lamps.append((at(offset - side * 4.8, 15), yaw))
        for x, z in [(-18, -27), (17, -29), (12, 24), (-11, 27), (18, 15)]:
            p = at(x, z)
            if E.O.inside(p, plot["lot"]) and E.O.to_line(p, road) > 13 and abs(x - offset) > 5:
                trees.append(p)
        if i == 0:
            place("Barn", "kit_gambrel_barn", 13, -17)
            place("HenHouse", "kit_shed_painted", -13, -17)
            for j, (x, z, angle) in enumerate([(-13, -22, 0), (-18, -17, 90), (-8, -17, 90), (-13, -12, 0)]):
                place(f"HenRun{j}", "kit_board_fence_10", x, z, angle)
        elif i == 1:
            sheet.lay("pool", [at(x, z) for x, z in [(0, -11), (9, -11), (9, -16), (0, -16)]])
            place("PoolTable", "oxgate_picnic_table_painted", 13, -13)
            detail("Trampoline", -11, -14, [
                ("disc", (0, .82, 0), (4, .14, 4), "355f76"),
                ("disc", (0, .92, 0), (3.6, .07, 3.6), "252627"),
                *[("box", (x, .4, z), (.08, .8, .08), "949697") for x in (-1.2, 1.2) for z in (-1.2, 1.2)]])
            detail("PoolCoping", 4.5, -13.5, [
                ("box", (0, .08, z), (9.4, .16, .24), "d7cfb9") for z in (-2.5, 2.5)] +
                [("box", (x, .08, 0), (.24, .16, 5), "d7cfb9") for x in (-4.5, 4.5)])
        elif i == 2:
            place("Rowboat", "boat", -9, -4, 90)
            for j in range(5):
                place(f"Wood{j}", "park_timber_beam", 7 + j * .38, -5, 0)
        elif i == 3:
            place("EngineShed", "kit_machine_shed", 18, -16)
            place("Wreck", "pickup", 14, 2, 15)
            sheet.lay("gravel", [at(x, z) for x, z in [(3, -8), (27, -8), (27, 2), (3, 2)]])
        elif i == 4:
            place("Greenhouse", "mill_greenhouse", 3, -18)
            for j in range(2):
                detail(f"Hive{j}", -14 + j * 2, -23, [
                    ("box", (0, .15, 0), (.7, .3, .65), "70563d"),
                    ("box", (0, .55, 0), (.6, .5, .55), "e1c786"),
                    ("box", (0, .85, 0), (.64, .1, .59), "f4eac9"),
                    ("box", (0, .38, .28), (.28, .06, .06), "312c22")])
            for j in range(5):
                detail(f"Rose{j}", 6 + j, 8, [
                    ("disc", (0, .35, 0), (.68, .7, .68), "3a5b2b"),
                    *[("disc", (x, .78, z), (.18, .18, .18), "b82943") for x, z in [(-.15, .12), (.14, .08), (0, -.15)]]])
        elif i == 5:
            place("KilnShed", "kit_shed_painted_b", 12, -8)
            detail("Kiln", 12, -3, [
                ("disc", (0, .64, 0), (1.8, 1.28, 1.8), "a04f37"),
                ("disc", (0, 1.35, 0), (1.9, .16, 1.9), "514745"),
                ("disc", (0, 1.8, 0), (.35, .8, .35), "595451"),
                ("box", (0, .59, .87), (.62, .56, .12), "292824")])
            for j in range(2):
                detail(f"SteelBird{j}", 9 + j * 2, 9, [
                    ("box", (0, 1, 0), (.07, 2, .07), "454542"),
                    ("box", (0, 2, 0), (.24, .22, .56), "545954"),
                    ("box", (0, 2.15, .22), (.09, .33, .1), "545954"),
                    ("box", (0, 2.32, .42), (.08, .07, .34), "9a7245"),
                    *[("box", (x, 2.15, 0), (.82, .08, .34), "626868", x * .75) for x in (-.45, .45)]])
            detail("Goat", -7, -13, [
                ("box", (0, .72, 0), (.48, .44, 1.02), "e4d8b4"),
                ("box", (0, 1, .49), (.3, .57, .3), "cfbc95"),
                ("box", (0, 1.23, .68), (.31, .28, .5), "eddfc1"),
                ("box", (0, 1.17, .95), (.22, .13, .15), "564b42"),
                *[("box", (x, .29, z), (.1, .58, .1), "baad93") for x in (-.16, .16) for z in (-.33, .33)],
                *[("box", (x, 1.47, .54), (.07, .28, .08), "856f4c", x * 2) for x in (-.11, .11)]])
        low, high = south.oxgate_painted.model(model)["box"]
        bounds = [max(abs(a), abs(b), abs(start)) + 1 for a, b, start in zip(low[::2], high[::2], entry)]
        homes.append(dict(name=label, square=name(square(origin)), at=origin, front=front,
                          entry=entry, walk=walk, drive=drive, rooms=rooms(model, i), bounds=bounds))
        lit_floors = set()
        for j, (x, y, z) in enumerate(homes[-1]["rooms"].values()):
            if y not in lit_floors:
                details.append((f"RoomLight{i}_{j}", at(x, z), yaw, y + 1.85))
                lit_floors.add(y)
    return plots, road, sheet, homes, objects, cars, trees, lamps, details


def scene(k, sheet, objects, cars, trees, lamps, details):
    x0, z0 = (v * 100 for v in k)
    pieces = [p for p in objects if square(p[2]) == k]
    layers = sheet.at.get(k, {})
    planted = []
    for x, z in trees:
        if square((x, z)) == k:
            planted.append(dict(kind="tree", count=1, models=["models/tree_oak.glb", "models/tree_poplar.glb"],
                                leaves=["#5a8a4c", "#66944f", "#4f7e45"], area=[round(x-x0-.1, 2), round(z-z0-.1, 2),
                                round(x-x0+.1, 2), round(z-z0+.1, 2)], seed=6100 + len(planted), height=[7, 12],
                                gap=.5, clear=[], anywhere=True))
    more = dict(roads=False, pavement_ring=False, paint_reach=50, land_ground=True, scatter=planted)
    out = ["[gd_scene format=3]", ""]
    for script in ("block", "lamp", "spawn"):
        out.append(f'[ext_resource type="Script" path="res://core/blocks/{script}.gd" id="{script}"]')
    if layers:
        out.append('[ext_resource type="Script" path="res://mods/base/ways/laid_ground.gd" id="laid"]')
    for model in sorted({p[1] for p in pieces}):
        out.append(f'[ext_resource type="PackedScene" path="res://mods/base/models/{model}.glb" id="{model}"]')
    ornaments = [d for d in details if square(d[1]) == k]
    meshes = {}
    for label, pos, yaw, parts in ornaments:
        if label.startswith("RoomLight"):
            continue
        for shape, offset, size, colour, *angle in parts:
            key = (shape, size, colour)
            if key in meshes:
                continue
            index = len(meshes)
            meshes[key] = index
            out += ["", f'[sub_resource type="StandardMaterial3D" id="Paint{index}"]',
                    f'albedo_color = Color({", ".join(str(round(int(colour[n:n+2], 16)/255, 3)) for n in (0, 2, 4))}, 1)']
            kind = "BoxMesh" if shape == "box" else "CylinderMesh"
            out += ["", f'[sub_resource type="{kind}" id="Part{index}"]', f'material = SubResource("Paint{index}")']
            if shape == "box":
                out.append(f'size = Vector3{size}')
            else:
                out += [f'top_radius = {size[0]/2}', f'bottom_radius = {size[0]/2}', f'height = {size[1]}',
                        'radial_segments = 12', 'rings = 0']
    out += ["", f'[node name="{name(k)}" type="Node3D"]' , 'script = ExtResource("block")',
            'title = "Sawmill Lane, Oxgate"', 'ground_color = Color(0.36, 0.42, 0.27, 1)',
            "more = " + json.dumps(more), 'metadata/_about = "Written by tools/make_oxgate_sawmill_lane.py from the drawing. Do not edit by hand."',
            f'metadata/holds = {sum(bool(p[4]) for p in pieces)}', ""]
    if layers:
        rows = []
        for kind, (colour, lift) in COLOURS.items():
            if kind in layers:
                points = ", ".join("%g, %g" % (round(x-x0, 3), round(z-z0, 3)) for x, z in layers[kind])
                rows.append(f'{{"color": "{colour}", "lift": {lift}, "at": PackedVector2Array({points})}}')
        out += ['[node name="Laid" type="Node3D" parent="."]', 'script = ExtResource("laid")',
                'laid = [' + ",\n".join(rows) + ']', ""]
    if pieces or meshes:
        out += ['[node name="Buildings" type="Node3D" parent="."]', ""]
    if ornaments:
        out += ['[node name="Lights" type="Node3D" parent="."]', ""]
    for label, (x, z), yaw, parts in ornaments:
        if label.startswith("RoomLight"):
            out += [f'[node name="{label}" type="OmniLight3D" parent="Lights"]', ground.put(0, x-x0, z-z0, parts),
                    'light_color = Color(1, 0.81, 0.59, 1)', 'light_energy = 1.6', 'omni_range = 6.5', 'visible = false', ""]
            continue
        out += [f'[node name="{label}" type="StaticBody3D" parent="Buildings"]', ground.put(yaw, x-x0, z-z0),
                'metadata/pad = false', ""]
        for j, (shape, offset, size, colour, *angle) in enumerate(parts):
            index = meshes[shape, size, colour]
            out += [f'[node name="Piece{j}" type="MeshInstance3D" parent="Buildings/{label}"]',
                    f'position = Vector3{offset}', f'mesh = SubResource("Part{index}")']
            if angle:
                out.append(f'rotation = Vector3(0, 0, {angle[0]})')
            out.append("")
    for label, model, (x, z), yaw, who, _ in pieces:
        out += [f'[node name="{label}" parent="Buildings" instance=ExtResource("{model}")]',
                ground.put(yaw, x-x0, z-z0)]
        if label == "Rowboat":
            out[-1] = ground.put(yaw, x-x0, z-z0, .66)
            out.append('rotation = Vector3(0, %s, 3.14159)' % math.radians(yaw))
        if who or label in ("Barn", "EngineShed", "Greenhouse", "KilnShed"):
            out += [f'metadata/pad = "{label.lower()}"', f'metadata/height = {round(south.plan_of(model)[4], 2)}']
        else:
            out += ['metadata/pad = false']
        if who:
            out += ['metadata/walk_in = true', f'metadata/about = "{who}"']
        out.append("")
    for index, (pos, yaw) in enumerate(lamps):
        if square(pos) == k:
            out += [f'[node name="Lamp{index}" type="Node3D" parent="."]', ground.put(yaw, pos[0]-x0, pos[1]-z0),
                    'script = ExtResource("lamp")', ""]
    for index, (pos, yaw, car, colour, _) in enumerate(cars):
        if square(pos) == k:
            out += [f'[node name="Car{index}" type="Node3D" parent="."]', ground.put(yaw, pos[0]-x0, pos[1]-z0, .3),
                    'script = ExtResource("spawn")', f'thing = "base:{car}"', 'use_color = true',
                    f'color = {ground.COLOURS[colour]}', ""]
    return "\n".join(out)


def check():
    import plan_oxgate_edges as E
    plots, road, sheet, homes, objects, cars, trees, lamps, details = build()
    region = json.loads((BASE / "maps/region.json").read_text())
    errors = []

    def test(label, faults):
        print(f'  {label}: ' + ("FAIL " + ", ".join(faults) if faults else "pass"))
        if faults:
            errors.append(label)

    on_map = {tuple(c["at"]): c["block"] for c in region["cells"]}
    if BREAK == "cell":
        on_map.pop(SQUARES[0], None)
    test("missing square", [name(k) for k in SQUARES if on_map.get(k) != "base:" + name(k)])
    test("lane from row_2_1", [] if ways()[0] in region["ways"] and any(
        w["name"] == "row_2_1" and any(p[:2] == list(road[0]) for p in w["run"]) for w in region["ways"]) else [LANE])
    test("homes and rooms", [] if len(homes) == 6 and sum(len(h["rooms"]) for h in homes) == 45 else ["expected six and 45"])
    test("parking", [] if [sum(c[-1] == i for c in cars) for i in range(6)] == [2, 3, 1, 4, 2, 3] else ["wrong car count"])
    test("square coverage", [str(k) for k in set(sheet.at) | {square(p[2]) for p in objects} |
          {square(c[0]) for c in cars + lamps} | {square(p) for p in trees} if k not in SQUARES])
    off, obstacles = [], []
    for label, model, pos, yaw, who, i in objects:
        if BREAK == "lot" and label == "Farmhouse":
            pos = (pos[0] + 100, pos[1])
        outline = south.quad(model, *pos, yaw)
        if not all(E.O.inside(p, plots[i]["lot"]) for p in outline):
            off.append(label)
        if not who:
            obstacles.append((label, outline))
        if (BASE / "models" / (model + "_painted.glb")).exists():
            off.append(label + " has a painted version")
    for pos, yaw, car, _, i in cars:
        outline = [tuple(a+b for a, b in zip(pos, south.turned(x, z, yaw))) for x, z in south.rect(-1, -2.5, 1, 2.5)]
        if not all(E.O.inside(p, plots[i]["lot"]) for p in outline):
            off.append(car + " at " + homes[i]["name"])
        obstacles.append((car, outline))
    for label, pos, _, parts in details:
        if not label.startswith("RoomLight"):
            obstacles.append((label, south.rect(pos[0]-.5, pos[1]-.5, pos[0]+.5, pos[1]+.5)))
    test("outside drawn lot", off)
    for p in trees + [p for p, _ in lamps]:
        obstacles.append(("tree or lamp", south.rect(p[0]-.35, p[1]-.35, p[0]+.35, p[1]+.35)))
    mobile = homes[3]
    angle = math.degrees(math.atan2(*mobile["front"]))
    hoist = [tuple(a+b for a, b in zip(mobile["at"], south.turned(x, z, angle)))
             for x, z in south.rect(2.7, 7.85, 5, 9.35)]
    obstacles.append(("engine hoist", hoist))
    if BREAK == "way":
        x, z = homes[0]["walk"][1]
        obstacles.append(("made post", south.rect(x-.5, z-.5, x+.5, z+.5)))
    blocked = []
    for home in homes:
        for route, width in [("walk", .5), ("drive", 1.45)]:
            for part in south.strip(home[route], width):
                blocked.extend(f'{home["name"]} {route} by {n}' for n, q in obstacles if south.meet(part, q))
    test("blocked way", sorted(set(blocked)))
    if not errors and not BREAK:
        scenes = {k: scene(k, sheet, objects, cars, trees, lamps, details) for k in SQUARES}
        for k, text in scenes.items():
            (BASE / "blocks" / (name(k) + ".tscn")).write_text(text)
        data = {"_about": "Written by tools/make_oxgate_sawmill_lane.py. World metres except entry, bounds and room points.",
                "squares": {name(k): k for k in SQUARES}, "homes": homes}
        (HERE / (LANE + "_routes.json")).write_text(json.dumps(data, indent=2) + "\n")
    result = "FAIL (" + "; ".join(errors) + ")" if errors else f"PASS ({len(SQUARES)} squares, 6 homes, 45 rooms, 15 cars)"
    print("OXGATE_SAWMILL_LANE: " + result)
    return not errors


if __name__ == "__main__":
    if BREAK not in ("", "way", "lot", "cell"):
        sys.exit("Use --break=way, cell or lot")
    sys.exit(0 if check() else 1)
