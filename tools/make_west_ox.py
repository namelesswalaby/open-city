#!/usr/bin/env python3
"""West Ox, the first layer (NAM-92): the ground, the levee, the sloughs and the roads, from the approved map
docs/towns/west_ox/west_ox_v4.webp. tools/make_region.py calls apply(m) last, on the finished map.

    python3 tools/make_west_ox.py                the stored map against this tool: WEST_OX: PASS or FAIL
    python3 tools/make_west_ox.py --audit        the squares and metres of every part, from the stored map
    python3 tools/make_west_ox.py --break=NAME   a made fault, which must FAIL: bridge (the north bridge still there),
                                                 gap (the levee opened at one place), dry (the sloughs' water taken out),
                                                 loose (a lane that starts 30 m off its road), stale (one place moved in the map),
                                                 narrow (the bridge back to two lanes), missing (the east block loses a side)

The picture is read at 2.93 m to its dot, with x -9650 (the town's west road) at dot 250 and z 7950 (Main Street) at dot 613:
the town's streets then fall on the map's 100 m squares, so its blocks can be squares like every other town's.

  Crossings   One bridge, Main Street's. Bottom Road and the north mile road end on Oxgate's side where they meet the river
              road (x -8050), and the west road's own bridge to the north (x -9650, z 5600) goes too: it ends at z 4750.
  Main Street four lanes from Water Street to the west road. Split at Water Street so Oxgate keeps two lanes.
  Town        ten streets east and west and eight north and south, on the squares' corners (the map's "roads"). The land keeps
              its own gentle fall (24 to 28 m); `west_ox_town` only takes the open country's roll and fields off it.
  Levee       `west_ox_levee`: a bank round the north, east and south, 14 m across its top at 29.2 m, the height of the bridge,
              down to the west road at both ends. The Levee Trail (west_ox_levee_trail) runs along it, with no cars.
  Sloughs     three basins outside the levee, their floor a hand over the water, and pools in them. The water is the map's
              "waters", at its own level like the reservoir's: the river is 24 m lower, and does not reach here.
  Roads       two winding country roads and their gravel lanes, north and south; both end in the fields.
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "..", "mods", "base", "maps", "region.json")
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""
FAULTS = ("bridge", "gap", "dry", "loose", "stale", "narrow", "missing")

RIM, MAIN, WIDE, RIVER_ROAD = -9650.0, 7950.0, -8550.0, -8050.0
CREST, CREST_HALF, LEVEE_FACE = 29.2, 7.0, 13.0
FALL = 75.0                 # the levee comes down to the west road over this
MARSH = 0.25                # a slough's floor stands this far over its water
DEEP = 1.3                  # and its pools this far under it


def px(x, y):
    return [round(RIM + (x - 250) * 2.93, 1), round(MAIN + (y - 613) * 2.93, 1)]


# ---- lines ------------------------------------------------------------------------------------------------------------
def curve(knots, step=32.0):
    """A smooth line through every knot (Catmull-Rom, centripetal), a place about every `step` metres; the knots stay places."""
    p = [tuple(k) for k in knots]
    p = [(2 * p[0][0] - p[1][0], 2 * p[0][1] - p[1][1])] + p + [(2 * p[-1][0] - p[-2][0], 2 * p[-1][1] - p[-2][1])]
    out = [list(p[1])]
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        t = [0.0]
        for u, v in ((a, b), (b, c), (c, d)):
            t.append(t[-1] + math.sqrt(math.dist(u, v)))
        n = max(1, round(math.dist(b, c) / step))
        for k in range(1, n + 1):
            s = t[1] + (t[2] - t[1]) * k / n
            mix = lambda u, v, t0, t1: tuple(((t1 - s) * m + (s - t0) * w) / (t1 - t0) for m, w in zip(u, v))
            a1, a2, a3 = mix(a, b, t[0], t[1]), mix(b, c, t[1], t[2]), mix(c, d, t[2], t[3])
            q = mix(mix(a1, a2, t[0], t[2]), mix(a2, a3, t[1], t[3]), t[1], t[2])
            out.append([round(q[0], 1), round(q[1], 1)] if k < n else list(c))
    return out


def eased(line, pins, most=17.0):
    """A line's places moved until none bends more than `most` degrees; its ends and the places in `pins` stay."""
    p = [list(q) for q in line]
    held = [k in (0, len(p) - 1) or any(math.dist(q, s) < 1.0 for s in pins) for k, q in enumerate(p)]
    turn = lambda k: abs((math.degrees(math.atan2(p[k + 1][1] - p[k][1], p[k + 1][0] - p[k][0]) - math.atan2(p[k][1] - p[k - 1][1], p[k][0] - p[k - 1][0])) + 180) % 360 - 180)
    for _ in range(400):
        sharp = [k for k in range(1, len(p) - 1) if turn(k) > most]
        if not sharp:
            break
        for k in sharp:
            for n in (k - 1, k, k + 1):
                if not held[n]:
                    p[n] = [p[n][v] + 0.25 * ((p[n - 1][v] + p[n + 1][v]) / 2 - p[n][v]) for v in (0, 1)]
    return [[round(q[0], 1), round(q[1], 1)] for q in p]


def along(line):
    s = [0.0]
    for a, b in zip(line, line[1:]):
        s.append(s[-1] + math.dist(a, b))
    return s


def at(line, d):
    s = along(line)
    for k in range(len(line) - 1):
        if d <= s[k + 1]:
            t = (d - s[k]) / (s[k + 1] - s[k])
            return [round(line[k][0] + t * (line[k + 1][0] - line[k][0]), 1), round(line[k][1] + t * (line[k + 1][1] - line[k][1]), 1)]
    return list(line[-1])


def between(line, d0, d1):
    s = along(line)
    return [at(line, d0)] + [p for p, d in zip(line, s) if d0 + 1 < d < d1 - 1] + [at(line, d1)]


def band(line, half):
    """The closed outline of a strip `half` metres each side of a line."""
    left, right = [], []
    for k, p in enumerate(line):
        a, b = line[max(0, k - 1)], line[min(len(line) - 1, k + 1)]
        n = math.dist(a, b)
        nx, nz = -(b[1] - a[1]) / n, (b[0] - a[0]) / n
        left.append([round(p[0] + nx * half, 1), round(p[1] + nz * half, 1)])
        right.append([round(p[0] - nx * half, 1), round(p[1] - nz * half, 1)])
    return left + right[::-1]


def inside(p, line):
    c = False
    for a, b in zip(line, line[1:] + line[:1]):
        if (a[1] > p[1]) != (b[1] > p[1]) and p[0] < a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1]):
            c = not c
    return c


def off(p, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    n = dx * dx + dz * dz
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / n)) if n else 0.0
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dz)


def deep_in(p, line):
    d = min(off(p, a, b) for a, b in zip(line, line[1:] + line[:1]))
    return d if inside(p, line) else -d


def blob(cx, cz, rx, rz, seed):
    """A pool's edge: an oval that wanders, never the same twice."""
    out = []
    for k in range(20):
        a = k * math.pi / 10
        w = 1 + 0.13 * math.sin(2 * a + seed) + 0.10 * math.sin(3 * a + 2.1 * seed) + 0.05 * math.sin(5 * a + 0.7 * seed)
        out.append([round(cx + rx * w * math.cos(a), 1), round(cz + rz * w * math.sin(a), 1)])
    return out


# ---- the plan ---------------------------------------------------------------------------------------------------------
LEVEE = curve([[RIM, 7516.0], [-9595.0, 7490.0], [-9533.0, 7448.0], [-9400.0, 7432.0], [-9269.0, 7434.0], [-9152.0, 7470.0], [-9020.0, 7478.0], [-8890.0, 7486.0],
               [-8822.0, 7540.0], [-8793.0, 7630.0], [-8790.0, 7790.0], [-8790.0, MAIN], [-8790.0, 8110.0], [-8793.0, 8260.0], [-8820.0, 8390.0],
               [-8915.0, 8480.0], [-9064.0, 8540.0], [-9210.0, 8546.0], [-9357.0, 8540.0], [-9474.0, 8475.0], [-9560.0, 8438.0], [RIM, 8428.0]], 30.0)
RIM_ROAD = [[RIM, 7950.0 + 100 * k] for k in range(-5, 6)]          # z 7450 to 8450, on the squares' corners
NORTH_ROAD = curve([px(250, 0), px(250, 30), px(262, 55), px(290, 69), px(355, 72), px(381, 95), px(387, 140), [-9248.6, 6754.6], px(387, 260), px(372, 292),
                    px(345, 324), px(320, 340), px(290, 348), px(264, 368), px(252, 400), [RIM, 7450.0]])
SOUTH_ROAD = curve([[RIM, 8450.0], px(250, 795), px(260, 835), px(290, 885), px(313, 935), px(318, 985), px(340, 1013), px(385, 1022), px(412, 1043), px(422, 1080),
                    px(425, 1120), px(445, 1148), px(485, 1157), px(548, 1157), px(566, 1178), px(568, 1205)])
LANES = {                                                                        # gravel: each starts at a place of its road, or ends at one
    "north_loop": [px(387, 205), px(430, 206), px(495, 208), px(516, 222), px(521, 250), px(521, 290), px(508, 314), px(485, 316), px(462, 303), px(435, 297), px(400, 295), px(372, 292)],
    "north_top": [px(381, 95), px(400, 80), px(440, 71), px(484, 70)],
    "north_west": [px(387, 205), px(345, 205), px(308, 206), px(292, 216), px(287, 236)],
    "north_strip": [px(264, 368), px(240, 325), px(231, 290), px(214, 262), px(198, 252)],
    "south_farm": [px(260, 835), px(243, 858), px(236, 885), px(234, 903)],
    "south_fork": [px(318, 985), px(290, 1018), px(264, 1036), px(252, 1060), px(237, 1085), px(198, 1090)],
    "south_bow": [px(264, 1036), px(243, 1018), px(233, 992), px(241, 967), px(264, 957), px(288, 962)],
    "south_wall": [px(237, 1085), px(250, 1110), px(251, 1135), px(240, 1165), px(233, 1200)],
    "south_low": [px(425, 1120), px(390, 1148), px(340, 1159), px(316, 1175), px(310, 1200)],
    "toad_hop": [px(548, 1157), px(548, 1122)],
    "toad_hop_row": [px(513, 1122), px(548, 1122), px(590, 1122)],
}
# the town's streets, by corner: [first, last]
STREETS = [[[-92, 76], [-88, 76]]] + [[[-95, j], [-88, j]] for j in (77, 78, 79, 81, 82, 83)] + [[[-96, 84], [-88, 84]], [[-93, 85], [-90, 85]]] \
    + [[[i, 77], [i, 84]] for i in (-95, -94)] + [[[-93, 77], [-93, 85]]] + [[[i, 76], [i, 85]] for i in (-92, -91, -90)] + [[[i, 76], [i, 84]] for i in (-89, -88)]
TOWN = [[-9680, 7400], [-9240, 7395], [-9000, 7440], [-8860, 7450], [-8765, 7560], [-8765, 8330], [-8860, 8500], [-9060, 8580], [-9380, 8580], [-9560, 8490], [-9680, 8490]]
SLOUGHS = [
    {"name": "north", "water": 23.6, "face": 55.0,
     "line": [[-9540, 7290], [-9455, 7215], [-9390, 7175], [-9310, 7100], [-9220, 7140], [-9080, 7170], [-8930, 7160], [-8800, 7185], [-8735, 7120], [-8690, 7130], [-8640, 7210],
              [-8585, 7320], [-8550, 7460], [-8545, 7690], [-8590, 7790], [-8740, 7790], [-8756, 7700], [-8752, 7600], [-8790, 7510], [-8870, 7452], [-9010, 7446], [-9145, 7438],
              [-9262, 7400], [-9400, 7398], [-9530, 7410], [-9580, 7370]],
     "pools": [[-9470, 7320, 42, 38, 1.0], [-9290, 7290, 92, 58, 2.2], [-9065, 7355, 88, 40, 3.1], [-8985, 7255, 52, 36, 4.4], [-8800, 7345, 105, 68, 5.3], [-8665, 7265, 38, 48, 0.4],
               [-8640, 7600, 42, 88, 1.9], [-8700, 7455, 40, 34, 2.8]]},
    {"name": "east", "water": 23.6, "face": 45.0,
     "line": [[-8752, 8100], [-8680, 8085], [-8570, 8100], [-8552, 8200], [-8570, 8300], [-8640, 8335], [-8740, 8330], [-8752, 8240]],
     "pools": [[-8665, 8210, 52, 72, 0.9]]},
    {"name": "south", "water": 22.4, "face": 55.0,
     "line": [[-9430, 8640], [-9355, 8600], [-9200, 8590], [-9060, 8596], [-8940, 8570], [-8850, 8580], [-8828, 8700], [-8835, 8880], [-8880, 9040], [-8980, 9090], [-9100, 9050],
              [-9230, 9060], [-9330, 9030], [-9380, 8920], [-9410, 8780]],
     "pools": [[-9280, 8730, 88, 62, 1.3], [-9150, 8850, 98, 55, 2.6], [-8990, 8905, 90, 62, 3.9], [-9000, 8670, 80, 34, 5.0], [-8895, 8770, 34, 52, 0.2]]},
]
OUR = "west_ox_"


LAYOUT = "B"  # Set to A for the original lots, then run this tool with --main-street.
MAIN_BLOCK = (-9000, 7950)
EAST_BLOCK = (-8900, 7950)


def main_cells():
    for column, suffix in [(-90, ""), (-89, "_east")]:
        for side, row in [("s", 79), ("n", 80)]:
            yield {"at": [column, row], "block": "base:west_ox_main" + suffix + "_" + side}


# Local metres from the east block's road centre. The ten shop fronts are all
# spoken for on the first block. Leave the west half of the hall site open
# for the fish fry, with the entrance off the side street.
EAST_FRONTAGE = [
    ("Bend Church Hall", "strip_hall", "S", 12, -27),
    ("Shotgun house", "shotgun_house", "S", 32, -20),
    ("Double-wide", "doublewide", "N", -24, 23),
    ("Lean-to", "corrugated_leanto", "N", 17, 32),
]


def east_lots(plan, lots):
    x, z = EAST_BLOCK
    lots[:] = [lot for lot in lots if not (lot["zone"] == "Main Street"
               and abs(lot["parts"][0]["x"] - x) < 50)]
    east = []
    for kind, name, facing, dx, dz in EAST_FRONTAGE:
        model = OUR + name
        width, depth = plan["models"][model]["size"]
        part = dict(kind=kind, model=model, facing=facing, footprint=[width, depth + 2],
                    x=x + dx, z=z + dz)
        east.append(dict(zone="Main Street", road=OUR + "main", parts=[part]))
    lots.extend(east)
    return east


def main_lots(plan):
    lots = copy.deepcopy(plan["lots"])
    x, z = MAIN_BLOCK
    row = [lot for lot in lots if lot["zone"] == "Main Street" and abs(lot["parts"][0]["x"] - x) < 50]
    if LAYOUT == "B":
        boarded, garage, diner = [lot["parts"][0] for lot in row]
        market = dict(kind="Low Bank Market", model="west_ox_strip_market", facing="N")
        width, depth = plan["models"][market["model"]]["size"]
        market["footprint"] = [width, depth + 2]
        extra = dict(zone="Main Street", road=OUR + "main", parts=[market])
        row.append(extra)
        lots.append(extra)
        # The footprint already includes a meter of clearance on each end.
        for part, east in [(boarded, -11), (garage, 4), (diner, -8), (market, 6)]:
            side = -1 if part["facing"] == "S" else 1
            part.update(x=x + east, z=z + side * (12.1 + part["footprint"][1] / 2))
        # The side streets serve the parking behind the shops. Keep their corners open.
        for kind, name, facing, east in [
                ("Bait and pawn", "bait_pawn", "S", -32),
                ("Hardware store", "shops_hardware", "S", 19),
                ("Corner market", "corner_market", "S", 33),
                ("Dive bar", "dive_bar", "N", -35),
                ("Laundromat", "homes_laundromat", "N", -21),
                ("Slough Tackle", "strip_tackle", "N", 19)]:
            model = OUR + name
            width, depth = plan["models"][model]["size"]
            side = -1 if facing == "S" else 1
            part = dict(kind=kind, model=model, facing=facing, footprint=[width, depth + 2],
                        x=x + east, z=z + side * (12.1 + (depth + 2) / 2))
            extra = dict(zone="Main Street", road=OUR + "main", parts=[part])
            row.append(extra)
            lots.append(extra)
        garage["z"] -= 3.5  # Two cars can wait beside the bay without covering its opening.
        for lot, east in zip(row, (-8, 15, -33)):
            lot["parts"][1]["x"] = x + east
            lot["parts"][1]["z"] = z + (-40 if lot["parts"][1]["facing"] == "S" else 26)
    return lots, row, east_lots(plan, lots)


def main_scenes():
    root = os.path.join(HERE, "..")
    with open(os.path.join(root, "docs/towns/west_ox/lots.json")) as f:
        plan = json.load(f)
    _, row, east = main_lots(plan)
    write_frontage(root, plan, row, MAIN_BLOCK, "")
    write_frontage(root, plan, east, EAST_BLOCK, "_east")


def write_frontage(root, plan, row, center, suffix):
    for side, facing in [(-1, "S"), (1, "N")]:
        parts = [p for lot in row for p in lot["parts"] if p["facing"] == facing]
        lines = ['[gd_scene format=3]', '',
                 '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]']
        for model in sorted({p["model"] for p in parts}):
            lines.append(f'[ext_resource type="PackedScene" path="res://mods/base/models/{model}.glb" id="{model}"]')
        if LAYOUT == "B" or suffix:
            lines.append('[ext_resource type="Script" path="res://core/blocks/paint.gd" id="paint"]')
            lines += ['[ext_resource type="Script" path="res://core/blocks/lamp.gd" id="lamp"]',
                      '[ext_resource type="Script" path="res://core/blocks/spawn.gd" id="spawn"]']
            if side == -1 and not suffix:
                lines += ['[ext_resource type="PackedScene" path="res://mods/base/models/west_ox_shops_parking.glb" id="parking"]']
        lines += ['', '[node name="MainStreet" type="Node3D"]', 'script = ExtResource("block")',
                  'title = "West Ox Main Street"', 'ground_color = Color(0.38, 0.4, 0.26, 1)']
        if suffix:
            lines.append('level = true')
            if side == -1:
                lines.append('more = {"lamps_out": ["w"]}')
        elif side == 1 and LAYOUT == "B":
            # The shop floors sit just above grade. A single level keeps the land out of the doors.
            lines.append('level = true')
            # The mid-block post would stand across the market's exit.
            lines.append('more = {"lamps_out": ["e"]}')
        for i, p in enumerate(parts):
            model = p["model"]
            # Lots mark the bounds center, which can be well away from a pole's foot.
            cx, cz = plan["models"][model]["center"]
            dx = p["x"] - center[0] + side * cx
            dz = p["z"] - center[1] - side * 50 + side * cz
            # The road lifts the ground at the market door above the south block's pad.
            lift = 0.068 if model == "west_ox_strip_market" else 0
            lines += ['', f'[node name="Piece{i}" parent="." instance=ExtResource("{model}")]',
                      f'position = Vector3({dx:g}, {lift:g}, {dz:g})']
            if side == 1:
                lines.append('rotation = Vector3(0, 3.14159265, 0)')
            if p["kind"] not in ("Boarded storefront", "Utility pole", "Street light"):
                lines.append('metadata/walk_in = true')
        if LAYOUT == "B" or suffix:
            def paint(name, east, north, width, depth, color, stripes=0, feather=0):
                lines.extend(['', f'[node name="{name}" type="Node3D" parent="."]',
                              'script = ExtResource("paint")', f'position = Vector3({east}, 0, {north})',
                              f'size = Vector2({width}, {depth})', f'color = Color({color}, 1)'])
                if feather:
                    lines.append(f'feather = {feather}')
                if stripes:
                    lines.append(f'stripes = {stripes}')

            dirt = "0.53, 0.43, 0.31"
            gravel = "0.46, 0.43, 0.38"
            if suffix and side == -1:
                paint("HallApron", 12, 34, 19, 17, "0.54, 0.52, 0.47")
                paint("HouseWalk", 31, 33, 3, 18, gravel, feather=0.5)
                paint("FishFryLot", -19, 20, 46, 37, dirt, feather=2)
                paint("Footpath", -5, 35, 16, 7, gravel, feather=1)
                cars = [("sedan", -9, 34, 0), ("borg_220", -15, 34, 0),
                        ("van", -10, 6, 0)]
                lamps = [-33, -7, 24]
            elif suffix:
                paint("TrailerApron", -24, -31, 12, 23, gravel, feather=1)
                paint("Yard", 13, -20, 46, 38, dirt, feather=2)
                paint("YardTrack", 2, -33, 7, 16, gravel, feather=1)
                cars = [("pickup", -34, -29, 0), ("sedan", 27, -23, 0)]
                lamps = [-37, -12, 19]
            else:
                paint("Frontage", 0, -side * 32, 85, 22, "0.54, 0.52, 0.47")
            if suffix and side == 1:
                lines += ['', '[node name="ProjectTruck" type="Node3D" parent="."]',
                          'script = ExtResource("spawn")', 'thing = "base:west_ox_pickup_on_blocks"',
                          'position = Vector3(7, 0.85, -16)', 'frozen = true']
            if not suffix and side == 1:
                paint("DirtLot", 33, -16, 18, 42, dirt, feather=1.7)
                paint("WornEdge", 33, -33, 18, 0.6, gravel, feather=0.5)
                paint("DinerPullIn", -19, -16, 46, 20, gravel, feather=1.5)
                paint("Bays", -10, -22, 12, 5, "0.76, 0.72, 0.6", 3)
                cars = [("sedan", -9, -22, 0), ("borg_220", -24, -21, 0), ("van", 34, -31, 90)]
                lamps = [-28, 0, 13.6]
            elif not suffix:
                paint("SharedStrip", 0, 14, 84, 20, gravel, feather=1.5)
                paint("GarageApron", 4, 35, 12, 6, gravel)
                lines += ['', '[node name="TruckParking" parent="." instance=ExtResource("parking")]',
                          'position = Vector3(-29, 0, 16)', 'rotation = Vector3(0, -1.57079633, 0)']
                cars = [("sedan", 0, 35.5, 0), ("pickup", 8, 35.5, 0),
                        ("van", -26, 11, 90), ("borg_220", 21, 11, 90)]
                lamps = [-22, 12, 25.1]
            for i, (vehicle, x, z, yaw) in enumerate(cars):
                lines += ['', f'[node name="Parked{i}" type="Node3D" parent="."]',
                          'script = ExtResource("spawn")', f'thing = "base:{vehicle}"',
                          f'position = Vector3({x}, 0.3, {z})', f'rotation_degrees = Vector3(0, {yaw}, 0)']
            for i, x in enumerate(lamps):
                lines += ['', f'[node name="Lamp{i}" type="Node3D" parent="."]',
                          'script = ExtResource("lamp")', f'position = Vector3({x}, 0, {-side * 38})',
                          f'rotation_degrees = Vector3(0, {180 if side == 1 else 0}, 0)']
        with open(os.path.join(root, "mods/base/blocks", f"west_ox_main{suffix}_{facing.lower()}.tscn"), "w") as f:
            f.write("\n".join(lines) + "\n")


def ways():
    road = {"kind": "country", "lanes": 2, "speed": 14, "rank": 1}
    drawn = NORTH_ROAD[:-1] + RIM_ROAD[:1] + sorted(RIM_ROAD[1:-1] + [LEVEE[0], LEVEE[-1]], key=lambda p: p[1]) + SOUTH_ROAD
    lane = {"kind": "dirt_track", "lanes": 2, "speed": 8, "rank": 1}
    out = [{"name": OUR + "main", "kind": "main_street", "run": [[x, MAIN] for x in (WIDE, -8650.0, -8720.0, -8790.0, -8850.0)] + [[-8950.0 - 100 * k, MAIN] for k in range(8)],
            "lanes": 4, "speed": 13, "rank": 2, "shoulder": 0,
            "look": "main_street_bridge", "continues": OUR + "bridge"},
           dict(road, name=OUR + "west_road", run=drawn)]
    out[1]["run"] = eased(out[1]["run"], RIM_ROAD + [LEVEE[0], LEVEE[-1]])
    laid = [(p, q) for p, q in zip(drawn, out[1]["run"])]                           # (where the picture has a place, and where it went when the bends were eased)
    for name, knots in LANES.items():
        meet = lambda k: next((q for p, q in laid if math.dist(p, k) < 1.0), k)     # (a lane meets its road, or an earlier lane, where that place is now)
        raw = curve([meet(k) for k in knots], 30.0)
        out.append(dict(lane, name=OUR + "lane_" + name, run=eased(raw, [])))
        laid += [(k, min(out[-1]["run"], key=lambda q: math.dist(q, meet(k)))) for k in knots[1:]]
    out.append({"name": OUR + "levee_trail", "kind": "levee_trail", "run": copy.deepcopy(LEVEE), "lanes": 1, "one_way": True, "speed": 6, "rank": 1, "traffic": False})
    return out


def pools(s):
    return [blob(*p) for p in s["pools"]]


def earthworks(land):
    """`land(p)`: the map's own height at p."""
    own = [w["name"] for w in ways()] + ["row_5_1", "west_ox_bridge"]
    n = along(LEVEE)[-1]
    bank = between(LEVEE, FALL, n - FALL)
    lines = [band(bank, CREST_HALF + LEVEE_FACE)]
    if BREAK == "gap":
        lines = [band(between(LEVEE, FALL, 900), CREST_HALF + LEVEE_FACE), band(between(LEVEE, 980, n - FALL), CREST_HALF + LEVEE_FACE)]
    work = {"kind": "works", "ways": own, "bare": True, "ramps": []}
    out = [dict(work, name=OUR + "town", face=24.0, levels=[{"y": 200.0, "how": "cut", "line": TOWN}])]
    for s in SLOUGHS:
        out.append(dict(work, name=OUR + "slough_" + s["name"], face=s["face"], levels=[{"y": round(s["water"] + MARSH, 2), "how": "set", "line": s["line"]}]))
        out.append(dict(work, name=OUR + "pools_" + s["name"], face=16.0, levels=[{"y": round(s["water"] - DEEP, 2), "how": "cut", "line": l} for l in pools(s)]))
    ramps = []
    for a, b in ((at(LEVEE, FALL + LEVEE_FACE), at(LEVEE, 12)), (at(LEVEE, n - FALL - LEVEE_FACE), at(LEVEE, n - 12))):
        ramps.append({"width": 2 * CREST_HALF - 2, "run": [a + [CREST], b + [round(land(b), 2)]]})
    out.append(dict(work, name=OUR + "levee", face=LEVEE_FACE, levels=[{"y": CREST, "how": "fill", "line": l} for l in lines], ramps=ramps))
    return copy.deepcopy(out)


def wet_squares(s):
    out = set()
    for line in pools(s):
        for i in range(-98, -83):
            for j in range(68, 95):
                x, z = i * 100.0, j * 100.0
                if any(inside(p, line) for p in ((x + u, z + v) for u in range(-50, 51, 10) for v in range(-50, 51, 10))):
                    out.add((i, j))
    return sorted(out)


def apply(m):
    """Everything above, put into a finished map."""
    h = m["heights"]
    i0, j0 = h["origin"]
    corner = lambda i, j: h["rows"][j - j0][i - i0]

    def land(p):
        i, j = math.floor(p[0] / 100 + 0.5), math.floor(p[1] / 100 + 0.5)
        u, v = p[0] / 100 + 0.5 - i, p[1] / 100 + 0.5 - j
        return (corner(i, j) * (1 - u) + corner(i + 1, j) * u) * (1 - v) + (corner(i, j + 1) * (1 - u) + corner(i + 1, j + 1) * u) * v
    byname = {w["name"]: w for w in m["ways"]}
    keep = {"row_4_1": lambda p: p[0] >= RIVER_ROAD - 0.1, "row_6_1": lambda p: p[0] >= RIVER_ROAD - 0.1, "col_-6_1": lambda p: p[1] <= 4750.1, "row_5_1": lambda p: p[0] >= WIDE - 0.1}
    if BREAK == "bridge":
        del keep["row_4_1"]
    for name, ok in keep.items():
        w = byname[name]
        w["run"] = [p for p in w["run"] if ok(p)]
        w["look"] = [v for v in w.get("look", []) if any(math.dist(p[:2], v["within"][:2]) <= v["within"][2] for p in w["run"][1:-1])]
        if not w["look"]:
            del w["look"]
    # Share Water Street's junction. Only the bridge side owns a height on the deck.
    east = byname["row_5_1"]
    split = next(i for i, p in enumerate(east["run"]) if p[0] == RIVER_ROAD)
    bridge = dict(east, name="west_ox_bridge", lanes=4, shoulder=0,
                  run=east["run"][:split+1], look=[v for v in east["look"] if v["name"] == "main_street_bridge"])
    east["run"] = [east["run"][split][:2]] + east["run"][split+1:]
    east["look"] = [v for v in east["look"] if v not in bridge["look"]]
    m["ways"].append(bridge)
    m["earthworks"] += earthworks(land)
    for s in SLOUGHS:
        for i in range(-98, -83):
            for j in range(68, 95):
                p = ((i - 0.5) * 100, (j - 0.5) * 100)
                pool = max(deep_in(p, l) for l in pools(s))
                if pool >= 12:
                    h["rows"][j - j0][i - i0] = round(s["water"] - DEEP, 2)
                elif deep_in(p, s["line"]) >= s["face"] * 0.6:
                    h["rows"][j - j0][i - i0] = round(s["water"] + MARSH, 2)
        if BREAK != "dry":
            m["waters"].append({"name": "The %s slough" % s["name"], "level": s["water"], "cells": [list(k) for k in wet_squares(s)]})
    new = ways()
    if BREAK == "loose":
        new[2]["run"][0][0] += 30.0
    m["ways"] += new
    m["roads"] = m["roads"] + copy.deepcopy(STREETS)
    m["cells"].extend(main_cells())
    return m


# ---- the check --------------------------------------------------------------------------------------------------------
def check(m):
    bad = []

    def say(name, ok, detail):
        print("%-5s %s: %s" % ("ok" if ok else "FAIL", name, detail))
        if not ok:
            bad.append(name)
    expected = list(main_cells())
    squares = [e["at"] for e in expected]
    actual = [c for c in m["cells"] if c["at"] in squares]
    if BREAK == "missing":
        actual = [c for c in actual if c["at"] != [-89, 80]]
    say("both sides of both Main Street blocks", len(actual) == len(expected) and all(c in actual for c in expected), str(actual))
    w = {v["name"]: v for v in m["ways"]}
    e = {v["name"]: v for v in m["earthworks"]}
    want = json.loads(json.dumps(ways()))
    if BREAK == "stale":
        w[OUR + "main"]["run"][3][0] += 5.0
    if BREAK == "narrow":
        w[OUR + "bridge"]["lanes"] = 2
    say("the map holds this tool's roads and streets", all(w.get(v["name"]) == v for v in want) and all(s in m["roads"] for s in STREETS), "%d roads, %d streets" % (len(want), len(STREETS)))
    # one way over
    wet = [e[n]["levels"][0]["line"] for n in ("oxgate_bigriver", "oxgate_gorge", "oxgate_gorge_south")]
    over = set()
    for v in m["ways"]:
        for a, b in zip(v["run"], v["run"][1:]):
            if a[0] > -7900 and b[0] > -7900 or max(a[1], b[1]) < 5200:
                continue
            for k in range(11):
                p = (a[0] + (b[0] - a[0]) * k / 10, a[1] + (b[1] - a[1]) * k / 10)
                if any(deep_in(p, l) > 60 for l in wet):
                    over.add(v["name"])
    say("one bridge crosses into the west", over <= {"west_ox_bridge", "oxgate_park_road"} and OUR + "bridge" in over, "over the water: %s (the park's road goes down to it)" % sorted(over))
    bridge, east = w["west_ox_bridge"], w["row_5_1"]
    deck = bridge["run"]
    say("four lanes up to Water Street", bridge["lanes"] == 4 and east["lanes"] == 2
        and deck[0] == w[OUR + "main"]["run"][0] and deck[-1][:2] == east["run"][0] == [RIVER_ROAD, MAIN]
        and deck[1][0] == -8450 and all(len(p) == 3 and p[1] == MAIN for p in deck[1:]),
        "bridge %d, Oxgate %d" % (bridge["lanes"], east["lanes"]))
    # every road is on the network
    seen, places = set(), {}
    for v in m["ways"]:
        for p in v["run"]:
            places.setdefault((round(p[0]), round(p[1])), set()).add(v["name"])
    go = ["row_5_1"]
    while go:
        n = go.pop()
        if n in seen:
            continue
        seen.add(n)
        go += [o for p in w[n]["run"] for o in places[(round(p[0]), round(p[1]))]]
    say("every new road is reached from the bridge", all(v["name"] in seen for v in want), "cut off: %s" % [v["name"] for v in want if v["name"] not in seen])
    bend = max((math.degrees(abs((math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0]) + math.pi) % (2 * math.pi) - math.pi)), v["name"], b)
               for v in want for a, b, c in zip(v["run"], v["run"][1:], v["run"][2:]))
    say("no road bends more than 20 degrees at a place", bend[0] <= 20.0, "%.1f at %s %s" % bend)
    # the levee
    lines = [l["line"] for l in e.get(OUR + "levee", {"levels": []})["levels"]]
    n = along(LEVEE)[-1]
    top = [at(LEVEE, d) for d in range(int(FALL) + 14, int(n - FALL) - 13, 10)]
    low = [p for p in top if not any(deep_in(p, l) >= LEVEE_FACE - 0.6 for l in lines)]
    say("the levee's top runs on round the north, east and south", not low, "%d places at %.1f m over %.0f m%s" % (len(top), CREST, n, ", open at %s" % low[0] if low else ""))
    # the water
    held = {q["name"]: q for q in m["waters"]}
    dry = [s["name"] for s in SLOUGHS if "The %s slough" % s["name"] not in held or held["The %s slough" % s["name"]]["cells"] != [list(k) for k in wet_squares(s)]]
    say("the sloughs hold water, over every pool", not dry, "%d pools, dry: %s" % (sum(len(s["pools"]) for s in SLOUGHS), dry))
    near = min((min(off(p, a, b) for a, b in zip(v["run"], v["run"][1:])), s["name"], v["name"]) for s in SLOUGHS for l in pools(s) for p in l for v in want)
    say("no road is within 15 m of a pool", near[0] >= 15.0, "nearest %.0f m: %s, %s" % near)
    tight = min((deep_in(p, s["line"]), s["name"], p) for s in SLOUGHS for l in pools(s) for p in l)
    say("every pool lies in its slough", tight[0] >= 0, "least %.0f m in: %s %s" % tight)
    cells = [tuple(c["at"]) for c in m["cells"]]
    hit = [(c, s["name"]) for s in SLOUGHS for c in cells if any(inside((c[0] * 100 + u, c[1] * 100 + v), s["line"]) for u in (-50, 0, 50) for v in (-50, 0, 50))]
    say("no slough reaches a built square", not hit, str(hit[:3]))
    print("WEST_OX: %s" % ("FAIL: " + "; ".join(bad) if bad else "PASS"))
    return not bad


def audit(m):
    sq = lambda x, z: "[%d, %d]" % (round(x / 100), round(z / 100))
    for v in ways():
        r = v["run"]
        print("%-30s %-12s %d lanes  %5.0f m  from %s in %s to %s in %s" % (v["name"], v["kind"], v["lanes"], along([p[:2] for p in r])[-1], r[0][:2], sq(*r[0][:2]), r[-1][:2], sq(*r[-1][:2])))
    for s in SLOUGHS:
        print("The %s slough: water %.1f m, %d squares, %d pools" % (s["name"], s["water"], len(wet_squares(s)), len(s["pools"])))
    left = [(i, j) for i in range(-95, -88) for j in range(76, 85)]
    print("town squares inside the streets: %d by 9, %d" % (7, len(left)))
    print("built squares west of the river already:", [(c["at"], c["block"]) for c in m["cells"] if c["at"][0] <= -85 and c["at"][1] >= 55])
    print("the bridge's east end, cells on the line of Main Street:", [(c["at"], c["block"]) for c in m["cells"] if -85 < c["at"][0] <= -80 and c["at"][1] in (79, 80)])


if __name__ == "__main__":
    if "--main-street" in sys.argv:
        main_scenes()
        print("West Ox Main Street layout", LAYOUT)
        sys.exit(0)
    if BREAK and BREAK not in FAULTS:
        sys.exit("WEST_OX: no such fault: %s (%s)" % (BREAK, ", ".join(FAULTS)))
    with open(MAP, encoding="utf-8") as f:
        the_map = json.load(f)
    if BREAK in ("bridge", "gap", "dry", "loose"):              # (made in the tool: the map without West Ox, and it put in again wrong)
        good = json.load(open(os.path.join(HERE, "..", "mods", "base", "maps", "region.json"), encoding="utf-8"))
        whole = {v["name"]: v for v in the_map["ways"]}      # (the bridge back on the end of Oxgate's road, as make_region.py hands it over)
        whole["row_5_1"]["run"] = whole[OUR + "bridge"]["run"] + whole["row_5_1"]["run"][1:]
        whole["row_5_1"]["look"] = whole["row_5_1"]["look"] + whole[OUR + "bridge"]["look"]
        the_map["ways"] = [v for v in the_map["ways"] if not v["name"].startswith(OUR)]
        the_map["earthworks"] = [v for v in the_map["earthworks"] if not v["name"].startswith(OUR)]
        the_map["waters"] = [v for v in the_map["waters"] if not v["name"].endswith(" slough")]
        if BREAK == "bridge":
            next(v for v in the_map["ways"] if v["name"] == "row_4_1")["run"][:0] = [[-9650.0, 6350.0], [-8950.0, 6350.0], [-8700.0, 6350.0], [-8450.0, 6350.0]]
        the_map["cells"] = [c for c in the_map["cells"] if not c["block"].startswith("base:west_ox_main_")]
        apply(the_map)
        the_map["roads"] = good["roads"]
    if "--audit" in sys.argv:
        audit(the_map)
        sys.exit(0)
    sys.exit(0 if check(the_map) else 1)
