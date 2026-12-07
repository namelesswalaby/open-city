"""Writes the larger block files (towers, offices, shops, houses, docks, field, woods).

Run once:  python tools/make_blocks.py
The block files it writes are ordinary data and can be edited by hand afterwards;
this script is kept so the arithmetic behind them (rows of bays, stacks, fences) is on record.
"""
import json, os, random, re
import furnish
import gardens

OUT = os.path.join(os.path.dirname(__file__), "..", "mods", "base", "blocks")
WHITE = "#d8d8d0"


def save(name, block):
    furnish.fit(name, block)      # the furniture of its rooms, and everything stood on the floor (tools/furnish.py)
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
        text = json.dumps(block, indent=1).replace("\n   ", " ").replace("\n  ]", " ]").replace("\n  }", " }")
        f.write(re.sub(r"(?<=\S) +", " ", text) + "\n")
    print(name, len(block.get("buildings", [])), "buildings,", len(block.get("entities", [])), "things")


def bays(x0, x1, z, depth, count):
    """White parking lines between x0 and x1, each `depth` long, centred on z."""
    step = (x1 - x0) / count
    return [{"pos": [round(x0 + i * step, 2), 0, z], "size": [0.2, 0, depth], "color": WHITE} for i in range(count + 1)]


# --- towers: four office towers round a small square ---
# Grass beds between each tower and the street (P59, Windows 120:"flat, bare" by picture),
# two along each side, the square's cross left open; trees grow only on green paint.
BED = "#557a48"
TOWER_BEDS = []
for _s in (-1, 1):
    for _c in (-21, 21):
        TOWER_BEDS.append({"pos": [_c, 0, _s * 37.4], "size": [22, 0, 3.2], "color": BED})
        TOWER_BEDS.append({"pos": [_s * 37.4, 0, _c], "size": [3.2, 0, 22], "color": BED})


def bed_trees(beds, count, seed, gap=6.0, height=(6, 9)):
    """One scatter for each bed, drawn inside that bed: a scatter over the whole cell lands
    most of its tries on paving, where nothing is planted (P59: 4 trees of 18 asked)."""
    out = []
    for i, b in enumerate(beds):
        (x, _, z), (w, _, d) = b["pos"], b["size"]
        out.append({"kind": "tree", "count": count, "area": [x - w / 2 + 0.6, z - d / 2 + 0.6, x + w / 2 - 0.6, z + d / 2 - 0.6],
                    "gap": gap, "height": list(height), "seed": seed + i, "models": ["models/tree_oak.glb", "models/tree_poplar.glb"]})
    return out
towers = {
    "name": "Towers",
    "ground_color": "#8a8a86",
    "lamps": [[-5, -5], [5, 5], [-5, 30], [5, -30]],
    "paint": [
        {"pos": [0, 0, 0], "size": [10, 0, 76], "color": "#9c978c"},
        {"pos": [0, 0, 0], "size": [76, 0, 10], "color": "#9c978c"},
        {"pos": [0, 0, 0], "size": [6, 0, 6], "color": "#6f8f6a"},
    ] + TOWER_BEDS,
    "scatter": bed_trees(TOWER_BEDS, 3, 59, 6.5),      # P59: street trees along the four streets; the towers stood on bare paving
    "paths": {"pavement": [[-3, 0, -34], [-3, 0, 34], [3, 0, 34], [3, 0, -34]]},
    "buildings": [
        {"id": "tower_nw", "pos": [-21, 0, -21], "size": [28, 46, 28], "color": "#7f8a94", "floor_height": 3.6, "window_spacing": 3.2},
        {"id": "tower_ne", "pos": [21, 0, -21], "size": [26, 62, 26], "color": "#5f6f80", "floor_height": 3.6, "window_spacing": 2.6},
        {"id": "tower_sw", "pos": [-21, 0, 21], "size": [28, 34, 26], "color": "#9a8f80", "floor_height": 3.4, "window_spacing": 3.0},
        {"id": "tower_se", "pos": [21, 0, 21], "size": [24, 52, 28], "color": "#6b7a78", "floor_height": 3.8, "window_spacing": 2.8},
        {"id": "plinth", "pos": [0, 0, 0], "size": [2, 1.2, 2], "color": "#b8b4aa", "windows": False},
    ],
    "entities": [
        {"id": "base:bench", "pos": [-3.6, 0.25, 12], "yaw": 90},
        {"id": "base:bench", "pos": [3.6, 0.25, -12], "yaw": 90},
        {"id": "base:bench", "pos": [12, 0.25, 3.6]},
        {"id": "base:trash_can", "pos": [-4, 0.4, -4]},
        {"id": "base:trash_can", "pos": [4, 0.4, 20]},
        {"id": "base:barrier", "pos": [0, 0.45, -36]},
        {"id": "base:barrier", "pos": [0, 0.45, 36]},
    ],
}
save("towers", towers)

# --- offices: mid-rise blocks round a car park ---
# P59: grass between the car park and the buildings, and in the four open corners outside them
# (seen from the street they were the bare grey of the whole block)
OFFICE_BEDS = [
    {"pos": [-13, 0, 19], "size": [16, 0, 6], "color": BED},
    {"pos": [13, 0, 19], "size": [16, 0, 6], "color": BED},
    {"pos": [-13.5, 0, -20.5], "size": [13, 0, 4.5], "color": BED},
    {"pos": [13.5, 0, -20.5], "size": [13, 0, 4.5], "color": BED},
] + [{"pos": [sx * 31.5, 0, sz * 31.5], "size": [11, 0, 11], "color": BED} for sx in (-1, 1) for sz in (-1, 1)]
offices = {
    "name": "Offices",
    "ground_color": "#55555a",
    "lamps": [[-14, 0], [14, 0], [0, -12], [0, 12]],
    "paint": bays(-18, 18, -7, 8, 9) + bays(-18, 18, 7, 8, 9) + [
        {"pos": [0, 0, -34], "size": [8, 0, 10], "color": "#3a3a3d"},
        # P59: grass between the car park and the buildings, where there was only grey
    ] + OFFICE_BEDS,
    "scatter": bed_trees(OFFICE_BEDS, 3, 59, 5.5, (5, 8)),
    "paths": {"pavement": [[-22, 0, -13], [22, 0, -13], [22, 0, 13], [-22, 0, 13]]},
    "buildings": [
        {"id": "office_w", "pos": [-31, 0, 0], "size": [12, 18, 44], "color": "#8f8478"},
        {"id": "office_e", "pos": [31, 0, 0], "size": [12, 22, 44], "color": "#74808a"},
        {"id": "office_s", "pos": [0, 0, 30], "size": [44, 14, 12], "color": "#a09684"},
        {"id": "office_nw", "pos": [-15, 0, -30], "size": [18, 12, 12], "color": "#7d7468"},
        {"id": "office_ne", "pos": [15, 0, -30], "size": [18, 16, 12], "color": "#868c80"},
        {
            "id": "gatehouse", "pos": [0, 0, -17], "size": [5, 3, 4], "color": "#b3a88e",
            "enterable": True, "floor_color": "#6f6a60",
            "openings": [
                {"wall": "south", "center": 0, "width": 1.4, "height": 2.2},
                {"wall": "north", "center": 0, "width": 3, "height": 1.2, "sill": 1.0, "glass": "base:glass_pane"},
            ],
            "interior": [{"id": "base:crate", "pos": [-1.6, 0.5, -1]}],
        },
    ],
    "entities": [
        {"id": "base:sedan", "pos": [-14, 0.3, -7], "asleep": False, "color": "#56606b"},
        {"id": "base:sedan", "pos": [2, 0.3, -7], "yaw": 180, "asleep": False, "color": "#7a3b3b"},
        {"id": "base:sedan", "pos": [10, 0.3, 7], "asleep": False, "color": "#c9c6b8"},
        {"id": "base:sedan", "pos": [-6, 0.3, 7], "yaw": 180, "asleep": False, "color": "#2f4f6b"},
        # P59: a car park in working hours is mostly full (four cars in eighteen bays read as empty)
        {"id": "base:sedan", "pos": [-10, 0.3, -7], "yaw": 180, "asleep": False, "color": "#3d6b4a"},
        {"id": "base:pickup", "pos": [6, 0.3, -7], "asleep": False, "color": "#8f7a2f"},
        {"id": "base:sedan", "pos": [14, 0.3, -7], "yaw": 180, "asleep": False, "color": "#2b2f3a"},
        {"id": "base:van", "pos": [-14, 0.3, 7], "yaw": 180, "asleep": False, "color": "#c9c6b8"},
        {"id": "base:sedan", "pos": [2, 0.3, 7], "asleep": False, "color": "#a85a2a"},
        {"id": "base:sedan", "pos": [14, 0.3, 7], "yaw": 180, "asleep": False, "color": "#56606b"},
        {"id": "base:dumpster", "pos": [-22, 0.7, 20]},
        {"id": "base:trash_can", "pos": [20, 0.4, -13]},
        {"id": "base:cone", "pos": [-3, 0.35, -24]},
        {"id": "base:cone", "pos": [3, 0.35, -24]},
    ],
}
offices["street_things"] = [["base:ticket_machine", 16, 14.4, 180]]      # on the car park's south side, facing the cars
save("offices", offices)

# --- shops: two rows of shops facing a car park ---
shop_colours = ["#b8a27a", "#8c5a4a", "#7f8a8f", "#a3785e", "#6f7f6a", "#b59a7c", "#93705c", "#807a8c", "#a8805f", "#6b7a80"]
shops = {
    "name": "Shops",
    "ground_color": "#4a4a4e",
    "lamps": [[-24, 0], [0, 0], [24, 0]],
    "paint": [
        {"pos": [0, 0, -15.5], "size": [76, 0, 5], "color": "#8d8d88"},
        {"pos": [0, 0, 15.5], "size": [76, 0, 5], "color": "#8d8d88"},
    ] + bays(-30, 30, -8.5, 8, 12) + bays(-30, 30, 8.5, 8, 12),
    "paths": {"pavement": [[-34, 0, -15.5], [34, 0, -15.5], [34, 0, 15.5], [-34, 0, 15.5]]},
    "buildings": [],
    "entities": [
        {"id": "base:sedan", "pos": [-27.5, 0.3, -8.5], "asleep": False, "color": "#8f2f2f"},
        {"id": "base:sedan", "pos": [-2.5, 0.3, -8.5], "yaw": 180, "asleep": False, "color": "#3d6b4a"},
        {"id": "base:pickup", "pos": [17.5, 0.3, 8.5], "asleep": False, "color": "#d0c8a8"},
        {"id": "base:van", "pos": [7.5, 0.3, -8.5], "yaw": 180, "asleep": False, "color": "#d8d4c8"},
        {"id": "base:sedan", "pos": [-12.5, 0.3, 8.5], "yaw": 180, "asleep": False, "color": "#30466b"},
        {"id": "base:bench", "pos": [-20, 0.25, -14.6]},
        {"id": "base:bench", "pos": [20, 0.25, 14.6]},
        {"id": "base:trash_can", "pos": [-6, 0.4, -14.4]},
        {"id": "base:trash_can", "pos": [6, 0.4, 14.4]},
        {"id": "base:dumpster", "pos": [37.3, 0.7, -26], "yaw": 90},       # down the side of the end shop (the row ends at x = 36)
        {"id": "base:crate", "pos": [-36.8, 0.5, 26]},
        {"id": "base:crate", "pos": [-36.8, 0.5, 24.6]},
    ],
}
random.seed(7)
for row, z, facing in (("n", -25.5, "south"), ("s", 25.5, "north")):
    for i in range(6):
        x = -30 + i * 12
        shop = {"id": "shop_%s%d" % (row, i + 1), "pos": [x, 0, z], "size": [12, random.choice([4.5, 5, 6, 7.5, 9]), 15],
                "color": shop_colours[(i + (0 if row == "n" else 5)) % len(shop_colours)], "floor_height": 3.0,
                "roof": "flat", "front": "shop"}
        shops["buildings"].append(shop)
# The shops face the streets; their backs are to the car park. Against the back wall of
# each (but not the two with a door there) is one of a few heaps of what shops put out.
# And most fronts have an awning ("awning": the game's own dice give one to six in ten).
alley = random.Random(41)               # (its own dice: the shops' heights above are not changed by this)
HEAPS = [
    [("base:dumpster", 0.0, 0.7, 0.0)],
    [("base:crate", -0.6, 0.5, 0.0), ("base:crate", 0.5, 0.5, 0.0), ("base:crate", 0.5, 1.5, 0.0)],
    [("base:barrel", -0.5, 0.45, 0.0), ("base:barrel", 0.4, 0.45, 0.1), ("base:tire", 1.4, 0.15, 0.2)],
    [("base:trash_can", -0.4, 0.5, 0.0), ("base:trash_can", 0.4, 0.5, 0.0), ("base:crate", 1.6, 0.5, 0.0)],
    [("base:crate", 0.0, 0.5, 0.0), ("base:plank", 1.8, 0.1, 0.3)],
    [],
]
for row, s in enumerate((-1, 1)):
    for i in range(6):
        shops["buildings"][row * 6 + i]["awning"] = alley.random() < 0.85
        x = -30 + i * 12 + alley.uniform(-3, 3)
        heap = alley.choice(HEAPS)
        if (row, i) in ((0, 2), (1, 3)):
            continue                    # the grocer and the cafe: their doors and windows are here
        for kind, dx, y, dz in heap:
            shops["entities"].append({"id": kind, "pos": [round(x + dx, 1), y, round(s * (17.3 - dz), 1)]})
# Two of them can be walked into: a grocer on the north row, a cafe on the south row.
grocer = shops["buildings"][2]
grocer.update({
    "size": [12, 4.2, 15], "enterable": True, "floor_color": "#8a7f6a",
    "openings": [
        {"wall": "south", "center": -4, "width": 1.4, "height": 2.2},
        {"wall": "south", "center": 1.5, "width": 5.5, "height": 2.6, "glass": "base:glass_pane"},
    ],
    "interior": [
        {"id": "base:counter", "pos": [-3.6, 0.5, 4.2]},
        {"id": "base:shelf", "pos": [1, 0.9, -6.8]},
        {"id": "base:shelf", "pos": [-3, 0.9, -6.8]},
        {"id": "base:shelf", "pos": [5.2, 0.9, -2], "yaw": 90},
        {"id": "base:shelf", "pos": [0, 0.9, -1.5]},
        {"id": "base:crate", "pos": [3.8, 0.5, 4]},
    ],
})
cafe = shops["buildings"][6 + 3]
cafe.update({
    "size": [12, 4.0, 15], "enterable": True, "floor_color": "#6a5a4a",
    "openings": [
        {"wall": "north", "center": 4, "width": 1.4, "height": 2.2},
        {"wall": "north", "center": -1.5, "width": 5.5, "height": 2.0, "sill": 0.7, "glass": "base:glass_pane"},
    ],
    "interior": [
        {"id": "base:counter", "pos": [3, 0.5, 4.5]},
        {"id": "base:bench", "pos": [-3, 0.25, -3]},
        {"id": "base:bench", "pos": [-3, 0.25, 0.5]},
        {"id": "base:bench", "pos": [1.5, 0.25, -3]},
        {"id": "base:barrel", "pos": [5, 0.45, 6.4]},
    ],
})
# The car park: a trolley bay in one of the bays with trolleys in it, one left out, and a ticket machine.
shops["street_things"] = [["base:trolley_bay", 22.5, -8.5, 0], ["base:ticket_machine", 27, -13.6, 0]]
shops["entities"] += [{"id": "base:shopping_trolley", "pos": [22.5, 0.51, z]} for z in (-10.2, -9.1, -8.0)]
shops["entities"].append({"id": "base:shopping_trolley", "pos": [13, 0.51, -3.5], "yaw": 40})
save("shops", shops)

# --- houses: detached houses with gardens, following the slope of the land ---
house_colours = ["#c9b99a", "#a3785e", "#b7a48c", "#8f7a66", "#c2a07c", "#9c8f80", "#b08b6a", "#d0c2a6"]
car_colours = ["#7a3b3b", "#2f4f6b", "#c9c6b8", "#3d6b4a", "#56606b", "#8f7a2f"]
houses = {
    "name": "Houses",
    "rough": 0.8,
    "road_speed": 8,                    # quiet streets
    # Quiet streets: fewer things on the pavement, and more post boxes than bus shelters.
    "street_mix": {"fill": 0.3, "kinds": {"base:bin": 2, "base:hydrant": 2, "base:post_box": 2, "base:sign": 2, "base:bench": 1, "base:bus_shelter": 0.3}},
    "ground_color": "#5f8450",
    "verge_color": "#5f8450",
    "lamps": [],
    "paint": [],
    "buildings": [],
    "entities": [],
    "scatter": [{"kind": "tree", "count": 9, "area": [-36, -7, 36, 7], "gap": 6, "height": [5, 8], "seed": 2,
                 "models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"]}],
}
random.seed(11)
extras = random.Random(23)              # (its own dice, so what it adds does not change which houses have cars and bins)
n = 0
for z, front in ((-27, -1), (27, 1)):
    for i in range(4):
        x = -28.5 + i * 19
        tall = random.choice([5.5, 6, 6.5, 8.5])
        houses["buildings"].append({"id": "house_%d" % n, "pos": [x - 2, 0, z], "size": [10, tall, 9],
                                    "color": house_colours[n % len(house_colours)], "floor_height": 2.9, "window_spacing": 2.5})
        # Drive beside the house, running out to the pavement, with the family car on it.
        houses["paint"].append({"pos": [x + 5.5, 0, z + front * 3.5], "size": [3.4, 0, 16], "color": "#8d8d88"})
        # A hedge along the back of the plot.
        houses["buildings"].append({"id": "hedge_%d" % n, "pos": [x, 0, z - front * 8.5], "size": [17, 1.3, 0.7],
                                    "color": "#3f6b3a", "windows": False})
        if random.random() < 0.75:
            houses["entities"].append({"id": "base:pickup" if n % 4 == 2 else "base:sedan", "pos": [x + 5.5, 0.4, z + front * 1.0], "yaw": 0 if front > 0 else 180,
                                       "asleep": False, "color": random.choice(car_colours)})
        houses["entities"].append({"id": "base:trash_can", "pos": [x + 3.2, 0.5, z + front * 9.5]} if random.random() < 0.5
                                  else {"id": "base:trash_can", "pos": [x + 8.0, 0.5, z + front * 10.4]})       # the bin: by the gate, or out by the drive
        # A flagged path from the front door to the pavement. The door is on the wall nearest the
        # edge of the block (building_detail.street_wall): the end houses face the side street.
        hx = x - 2
        to_side, to_front = 50 - (abs(hx) + 5), 50 - (27 + 4.5)
        if to_side < to_front:
            side = -1 if hx < 0 else 1
            houses["paint"].append({"pos": [side * (abs(hx) + 5 + 39.5) / 2, 0, z], "size": [39.5 - (abs(hx) + 5), 0, 1.4], "color": "#b0aa9c"})
        else:
            houses["paint"].append({"pos": [hx, 0, front * (31.5 + 39.5) / 2], "size": [1.4, 0, 8], "color": "#b0aa9c"})
        # The front garden: most have a low wall or a hedge along the pavement, from the plot's
        # edge to the drive, with a way through where the path is.
        if extras.random() < 0.85:
            made, _ = gardens.boundary("front_%d" % n, x - 9.3, front * 38.6, x + 3.6, front * 38.6, extras,
                                       gap=None if to_side < to_front else (hx - 1.0, hx + 1.0))
            houses["buildings"] += made
        # Behind: a washing line, or a table and chairs, in the strip between the house and the back hedge.
        dice = extras.random()
        if dice < 0.4:
            houses["buildings"] += gardens.washing_line("washing_%d" % n, x - 1.6, z - front * 6.3, 3.6, True, extras)[0]
        elif dice < 0.75:
            houses["entities"] += gardens.table_and_chairs(x - 1.5, z - front * 6.4, True, extras)[1]
        # Some have a garage at the top of the drive, some a shed in the back corner.
        dice = extras.random()
        if dice < 0.45:
            houses["buildings"].append({"id": "garage_%d" % n, "pos": [x + 5.5, 0, z - front * 6.2], "size": [3.6, 2.5, 3.2], "color": "#b7b0a2",
                                        "windows": False, "roof": "flat", "clutter": False, "front": "none"})
        elif dice < 0.8:
            houses["buildings"].append({"id": "shed_%d" % n, "pos": [x - 5.6, 0, z - front * 6.6], "size": [2.4, 2.1, 2.0], "color": "#6b5038",
                                        "windows": False, "roof": "flat", "clutter": False, "front": "none", "detail": False})
        n += 1
save("houses", houses)

# --- docks: a warehouse, stacks of containers and a gantry ---
box_colours = ["#a6452f", "#2f5f8a", "#3f7a52", "#c9a227", "#8a8f94", "#7a3b5a"]
docks = {
    "name": "Docks",
    "level": True,                      # a quay is one level slab
    "street_mix": {"fill": 0.3, "kinds": {"base:hydrant": 3, "base:sign": 3, "base:bin": 1}},      # working streets: no benches
    "ground_color": "#4b4d50",
    "lamps": [[-36, 4], [-12, 4], [12, 4], [36, 4]],
    "paint": [
        {"pos": [0, 0, 4], "size": [78, 0, 0.25], "color": "#c9b037"},
        {"pos": [0, 0, 22], "size": [70, 0, 0.25], "color": WHITE},
    ],
    "buildings": [
        {"id": "shed", "pos": [-12, 0, -22], "size": [48, 11, 26], "color": "#6b6f5e", "windows": False, "facade": "base:sheet"},
        {"id": "shed_office", "pos": [24, 0, -27], "size": [14, 6.5, 14], "color": "#9a927e", "facade": "base:brick"},
        {"id": "gantry_leg_w", "pos": [-30, 0, 30], "size": [1.2, 16, 1.2], "color": "#b06a2a", "windows": False},
        {"id": "gantry_leg_e", "pos": [-12, 0, 30], "size": [1.2, 16, 1.2], "color": "#b06a2a", "windows": False},
        {"id": "gantry_beam", "pos": [-21, 16, 30], "size": [24, 1.4, 1.6], "color": "#b06a2a", "windows": False, "footing": False},
        {"id": "gantry_cab", "pos": [-24, 13.2, 30], "size": [3, 2.8, 2.6], "color": "#d8d0b8", "windows": False, "footing": False},
    ],
    "entities": [
        {"id": "base:crate", "pos": [14, 0.5, -6]},
        {"id": "base:crate", "pos": [15.3, 0.5, -6.3]},
        {"id": "base:crate", "pos": [14.6, 1.5, -6.1]},
        {"id": "base:barrel", "pos": [-34, 0.45, -6]},
        {"id": "base:barrel", "pos": [-33, 0.45, -6.4]},
        {"id": "base:barrel", "pos": [-34.2, 0.45, -7.2]},
        {"id": "base:dumpster", "pos": [34, 0.7, -14]},
        {"id": "base:barrier", "pos": [-36, 0.45, 9]},
        {"id": "base:barrier", "pos": [36, 0.45, 9]},
        {"id": "base:tire", "pos": [20, 0.11, -8]},
        {"id": "base:tire", "pos": [20, 0.33, -8]},
        {"id": "base:pickup", "pos": [30, 0.3, -6], "yaw": 90, "asleep": False, "color": "#56606b"},
    ],
}
random.seed(5)
n = 0
for row, z in enumerate((12, 16, 26, 30)):
    for col in range(3 if z > 20 else 5):
        x = (6 if z > 20 else -26) + col * 13       # the longest row ends 38 m out: clear of the pavement
        for level in range(random.choice([1, 1, 2, 2, 3])):
            docks["buildings"].append({"id": "box_%d" % n, "pos": [x, level * 2.6, z], "size": [12.2, 2.6, 2.44],
                                       "color": random.choice(box_colours), "windows": False, "footing": level == 0,
                                       "facade": "base:sheet"})
            n += 1
save("docks", docks)

# --- field: farmland that follows the land, with a barn and fences ---
field = {
    "name": "Field",
    "roads": False,
    "road_speed": 14,                   # open road: traffic goes faster out here (the usual is 9 m/s)
    "rough": 2.5,
    "pavement_ring": False,
    "ground_color": "#7d8a4a",
    "verge_color": "#66783f",
    "paint": [{"pos": [0, 0, -39 + 6 + i * 12], "size": [78, 0, 6], "color": "#8f8a4c" if i % 2 else "#6f7f3f", "plant": True} for i in range(6)]
    + [{"pos": [24, 0, 20], "size": [22, 0, 20], "color": "#7a6a52"}],
    "buildings": [
        {"id": "barn", "pos": [26, 0, 22], "size": [14, 7.5, 10], "color": "#8a3a2c", "windows": False, "facade": "base:planks"},
        {"id": "silo", "pos": [16, 0, 26], "size": [3.4, 10, 3.4], "color": "#a8a8a0", "windows": False, "facade": "base:sheet"},
    ],
    "entities": [
        {"id": "base:barrel", "pos": [18, 0.5, 18]},
        {"id": "base:crate", "pos": [33, 0.55, 15]},
        {"id": "base:plank", "pos": [33.5, 0.3, 22], "yaw": 90},   # along the barn's east wall, on its level strip (out in the yard it lay on the bank: item 34)
    ],
    "scatter": [{"kind": "tree", "count": 7, "area": [-40, -40, 40, -34], "gap": 5, "height": [9, 13], "seed": 4,
                 "models": ["models/tree_poplar.glb"], "leaves": ["#4a7a40", "#527f3e", "#44733c"]}],      # a windbreak along the top edge
}
# Post-and-rail fence (mods/base/street/fence.json) down two sides whatever is there, and
# along the other two where a road runs. Each run has a gate standing open somewhere in it.
FENCE = {"id": "base:fence", "every": 5, "reach": 42.5, "back": 1.7, "gate": {"id": "base:field_gate", "at": [-20, 10, 25]}}
field["roadside"] = [dict(FENCE, sides=["west", "south"], always=True), dict(FENCE, sides=["north", "east"])]
save("field", field)

# --- woods: trees, a clearing and a hut ---
woods = {
    "name": "Woods",
    "roads": False,
    "road_speed": 14,                   # open road: traffic goes faster out here (the usual is 9 m/s)
    "rough": 4.0,
    "pavement_ring": False,
    "ground_color": "#4d6b3c",
    "verge_color": "#4d6b3c",
    "roadside": True,                   # the map's telegraph poles pass
    "paint": [
        {"pos": [-8, 0, 6], "size": [18, 0, 14], "color": "#6a6248"},
        {"pos": [-8, 0, 26], "size": [3, 0, 26], "color": "#6a6248"},
    ],
    "buildings": [
        {"id": "hut", "pos": [-12, 0, 4], "size": [6, 3.2, 5], "color": "#6b5038", "floor_height": 3.2, "window_spacing": 3.0},
    ],
    "entities": [
        {"id": "base:crate", "pos": [-6, 0.55, 8]},
        {"id": "base:barrel", "pos": [-4.5, 0.5, 3]},
        {"id": "base:plank", "pos": [-15.5, 0.3, 4], "yaw": 90},  # along the hut's west wall, on its level strip (item 34)
    ],
    "scatter": [{"kind": "tree", "count": 64, "area": [-41, -41, 41, 41], "gap": 4.2, "height": [6, 12], "seed": 1,
                 "clear": [[-8, 6, 13], [-8, 30, 5]], "leaves": ["#3a6a3a", "#44733c"],
                 "models": [{"model": "models/tree_pine.glb", "leaves": ["#27503a", "#2f5a40", "#2a4f33"]},
                            "models/tree_oak.glb",
                            {"model": "models/tree_pine.glb", "leaves": ["#2f5a40", "#27503a"], "width": 1.15}]}],
}
save("woods", woods)
