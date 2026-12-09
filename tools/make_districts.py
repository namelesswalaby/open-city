"""Writes the block files for the wider town's districts: a close of bungalows, a housing
estate, a retail park, a works, warehouses, a container terminal, a farm, a village green,
a filling station and a sports ground.

Run:  python tools/make_districts.py
Each block is drawn with its front to the south (+Z); the map turns it (tools/make_map.py).
The files it writes are ordinary data and can be edited by hand afterwards; this script
keeps the arithmetic on record, like make_blocks.py and make_civic.py.

These are what the edges of a town have, as plain shapes: nothing here copies a real place
or one from another game.
"""
import json, os, random, re
import furnish
import gardens

OUT = os.path.join(os.path.dirname(__file__), "..", "mods", "base", "blocks")
WHITE = "#d8d8d0"
YELLOW = "#d9b23a"
TARMAC = "#3f3f44"
GREEN = "#3f6b3a"
CARS = ["#7a3b3b", "#2f4f6b", "#c9c6b8", "#3d6b4a", "#56606b", "#8f7a2f", "#2b2f3a", "#a85a2a"]
WORKING = {"fill": 0.3, "kinds": {"base:hydrant": 3, "base:sign": 3, "base:bin": 1}}      # working streets: no benches


def save(name, block):
    furnish.fit(name, block)      # the furniture of its rooms, and everything stood on the floor (tools/furnish.py)
    assert len(block.get("paint", [])) <= 40, (name, len(block["paint"]))      # the ground shader takes 40 slabs a block
    ids = [b["id"] for b in block.get("buildings", [])]
    assert len(ids) == len(set(ids)), (name, [i for i in ids if ids.count(i) > 1])
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
        text = json.dumps(block, indent=1).replace("\n   ", " ").replace("\n  ]", " ]").replace("\n  }", " }")
        f.write(re.sub(r"(?<=\S) +", " ", text) + "\n")
    print(name, len(block.get("buildings", [])), "buildings,", len(block.get("entities", [])), "things,", len(block.get("paint", [])), "paint")


def bays(x0, x1, z, depth, count, color=WHITE):
    """Parking lines between x0 and x1, each `depth` long, centred on z."""
    step = (x1 - x0) / count
    return [{"pos": [round(x0 + i * step, 2), 0, z], "size": [0.2, 0, depth], "color": color} for i in range(count + 1)]


def plain(name, x, y, z, w, h, d, color, **more):
    """A plain box: no windows, no roof, not on a pad of its own."""
    out = {"id": name, "pos": [x, y, z], "size": [w, h, d], "color": color, "windows": False, "detail": False, "pad": False}
    if y > 0:
        out["footing"] = False
    out.update(more)
    return out


def post(name, x, z, height, color, thick=0.3):
    return plain(name, x, 0, z, thick, height, thick, color)


def wall(name, x, z, length, along_x, height=2.0, color="#8a8478"):
    return plain(name, x, 0, z, length if along_x else 0.35, height, 0.35 if along_x else length, color)


def car(x, z, yaw=0, kind="base:sedan", color=None):
    return {"id": kind, "pos": [x, 0.35, z], "yaw": yaw, "asleep": False, "color": color or random.choice(CARS)}


def canopy(name, x, z, w, d, height, color, posts="#c8c8c8"):
    """A flat roof on four posts, open underneath."""
    out = [plain(name, x, height, z, w, 0.5, d, color)]
    for n, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        out.append(post("%s_post%d" % (name, n), x + sx * (w * 0.5 - 0.6), z + sz * (d * 0.5 - 0.6), height, posts, 0.35))
    return out


# --- Bungalows: a close of low houses round a turning head, each with a drive and a garage. ---
random.seed(31)
render = ["#d9d0bc", "#cfc3a8", "#c9b99a", "#d6c7b4", "#b9c2bd", "#c8b6a6", "#d2cfc4", "#bfae96", "#c4c9b6"]
close = {
    "name": "Bungalows",
    "rough": 0.8,
    "road_speed": 8,
    "street_mix": {"fill": 0.3, "kinds": {"base:bin": 2, "base:post_box": 2, "base:sign": 2, "base:bench": 1, "base:hydrant": 1}},
    "ground_color": "#628a52",
    "verge_color": "#5f8450",
    "lamps": [[4.5, 30], [-4.5, 8], [4.5, -12]],
    "paint": [
        {"pos": [0, 0, 12], "size": [6.5, 0, 56], "color": "#55555a"},          # the close itself, in from the south
        {"pos": [0, 0, -17], "size": [15, 0, 13], "color": "#55555a"},          # its turning head
    ],
    "paths": {"pavement": [[4.6, 0, 38], [4.6, 0, -9], [-4.6, 0, -9], [-4.6, 0, 38]]},
    "buildings": [],
    "entities": [],
    "scatter": [{"kind": "tree", "count": 7, "area": [-38, -38, 38, 38], "gap": 7, "height": [4, 7], "seed": 31,
                 "clear": [[-33, -37, 33, 39]], "models": ["models/tree_oak.glb", "models/tree_poplar.glb"]},
                {"kind": "tree", "count": 2, "area": [-3, -22, 3, -14], "gap": 4, "height": [4, 6], "seed": 32, "models": ["models/tree_oak.glb"],
                 "anywhere": True}],        # the island in the turning head
}
plots = random.Random(37)               # (its own dice, so the gardens do not change which drives have cars)
n = 0
for side in (-1, 1):
    for i, z in enumerate((-27, -8, 11, 30)):
        if i == 0:
            continue                    # the head of the close has its own house (below)
        x = side * 21.5
        close["buildings"].append({"id": "bungalow_%d" % n, "pos": [x, 0, z], "size": [13, 3.4, 10.5], "color": render[n % len(render)],
                                   "floor_height": 3.0, "window_spacing": 2.6, "roof": "pitched", "door": "east" if side < 0 else "west",
                                   "facade": "base:render"})
        close["buildings"].append({"id": "garage_%d" % n, "pos": [x - side * 1.5, 0, z - 8.2], "size": [6, 2.6, 5.2], "color": "#b7b0a2",
                                   "windows": False, "roof": "flat", "clutter": False, "front": "none"})
        close["paint"].append({"pos": [side * 9.5, 0, z - 8.2], "size": [13, 0, 3.2], "color": "#8d8d88"})      # the drive
        close["buildings"].append(plain("hedge_%d" % n, side * 33.5, 0, z, 0.7, 1.3, 15, GREEN))
        if random.random() < 0.8:
            close["entities"].append(car(side * 9.0, z - 8.2, 90 if side < 0 else -90, "base:pickup" if n == 3 else "base:sedan"))
        close["entities"].append({"id": "base:trash_can", "pos": [side * 5.2, 0.5, z - 5.4]} if random.random() < 0.5
                                 else {"id": "base:trash_can", "pos": [side * 14.2, 0.5, z - 6.1]})       # the bin: out by the close, or up by the house
        # The plot's far boundary, from the close back to the hedge, and a short return along
        # the close (the door and the drive are on the other half of the front).
        kind = "wall" if plots.random() < 0.5 else "hedge"
        close["buildings"] += gardens.boundary("side_%d" % n, side * 6.4, z + 7.4, side * 33.1, z + 7.4, plots, kind)[0]
        close["buildings"] += gardens.boundary("front_%d" % n, side * 5.8, z + 4.2, side * 5.8, z + 7.7, plots, kind)[0]
        # Behind the bungalow: a washing line, or a table and chairs.
        dice = plots.random()
        if dice < 0.4:
            close["buildings"] += gardens.washing_line("washing_%d" % n, side * 30.6, z - 1.5, 3.6, False, plots)[0]
        elif dice < 0.8:
            close["entities"] += gardens.table_and_chairs(side * 30.6, z + 2.5, False, plots)[1]
        n += 1
for side in (-1, 1):
    close["buildings"].append({"id": "head_%s" % ("w" if side < 0 else "e"), "pos": [side * 14, 0, -31], "size": [14, 3.4, 10], "color": render[(n + 4) % len(render)],
                               "floor_height": 3.0, "window_spacing": 2.6, "roof": "pitched", "door": "south", "facade": "base:render"})
    close["paint"].append({"pos": [side * 10, 0, -24.5], "size": [3.2, 0, 3.5], "color": "#8d8d88"})
    n += 1
close["entities"].append(car(10, -23.6, 180))          # on the east head house's drive
close["entities"].append({"id": "base:ball", "pos": [-12, 0.3, 20]})
save("bungalows", close)

# --- Estate: three slabs of flats round a green and a car park. ---
random.seed(32)
estate = {
    "name": "Estate",
    "ground_color": "#5c7f52",
    "street_mix": {"fill": 0.4, "kinds": {"base:bin": 3, "base:bench": 2, "base:sign": 2, "base:bus_shelter": 1, "base:post_box": 1}},
    "lamps": [[-4, -8], [-4, 12], [14, -30], [30, 26], [-30, 4]],
    "paint": [
        {"pos": [20, 0, 27], "size": [34, 0, 17], "color": TARMAC},              # the car park
        {"pos": [-4, 0, 2], "size": [3, 0, 44], "color": "#9a938a"},             # paths
        {"pos": [-12, 0, 3], "size": [16, 0, 3], "color": "#9a938a"},
        {"pos": [6, 0, -8], "size": [20, 0, 3], "color": "#9a938a"},
        {"pos": [-22, 0, 14], "size": [14, 0, 12], "color": "#b59a6a"},          # the play area
    ] + bays(5, 35, 31, 8, 10),
    "paths": {"pavement": [[-4, 0, -19], [-4, 0, 24], [3, 0, 24], [3, 0, -19]]},
    "scatter": [{"kind": "tree", "count": 8, "area": [-36, -8, 14, 36], "gap": 8, "height": [6, 10], "seed": 33,
                 "clear": [[-30, 7, -14, 21], [-6, -20, -2, 25], [-37, -37, 1, -2]], "models": ["models/tree_oak.glb", "models/tree_poplar.glb"]}],
    "buildings": [
        {"id": "slab_north", "pos": [-16, 0, -27], "size": [38, 22, 12], "color": "#b4aea0", "facade": "base:panels", "floor_height": 2.9,
         "window_spacing": 2.7, "roof": "flat", "front": "none"},
        {"id": "slab_east", "pos": [27, 0, -8], "size": [12, 28, 36], "color": "#9aa3a8", "facade": "base:panels", "floor_height": 2.9,
         "window_spacing": 2.7, "roof": "flat", "front": "none"},
        {"id": "slab_west", "pos": [-30, 0, -8], "size": [11, 16, 20], "color": "#b8a892", "facade": "base:panels", "floor_height": 2.9,
         "window_spacing": 2.7, "roof": "flat", "front": "none"},
        {"id": "lobby", "pos": [16, 0, -8], "size": [9, 3.4, 7], "color": "#c9c2b0", "enterable": True, "floor_color": "#6f6a60",
         "openings": [
             {"wall": "west", "center": 0, "width": 2.4, "height": 2.4},
             {"wall": "south", "center": 0, "width": 4.5, "height": 1.6, "sill": 0.9, "glass": "base:glass_pane"},
         ],
         "interior": [{"id": "base:bench", "pos": [1.5, 0.25, -2.6]}, {"id": "base:shelf", "pos": [3.6, 0.9, 0.5], "yaw": 90}]},
        plain("bin_store", 3, 0, 18, 6, 2.2, 4, "#8a8478"),
        post("swing_a", -26, 12, 2.6, "#c94a3a", 0.2), post("swing_b", -22, 12, 2.6, "#c94a3a", 0.2),
        plain("swing_bar", -24, 2.6, 12, 4.4, 0.2, 0.2, "#c94a3a"),
        plain("slide", -19, 0, 17, 1.2, 1.8, 4.5, "#3a7fc9"),
        plain("frame", -26, 0, 18, 3, 2.2, 3, "#d9b23a"),
    ],
    "entities": [
        car(6.5, 31, 0), car(12.5, 31, 180), car(21.5, 31, 0), car(27.5, 31, 0, "base:van"), car(33.5, 31, 180),
        {"id": "base:bench", "pos": [-13, 0.25, 16], "yaw": 90}, {"id": "base:bench", "pos": [-1.5, 0.25, 6], "yaw": 90},
        {"id": "base:dumpster", "pos": [3, 0.7, 13]}, {"id": "base:trash_can", "pos": [-6, 0.4, -6]},
        {"id": "base:ball", "pos": [-20, 0.3, 10]},
    ],
}
save("estate", estate)

# --- Retail park: one big shop you can walk round, with its car park in front. ---
random.seed(33)
shelves = []
for row, sx in enumerate((-22, -14, -6, 2, 10)):
    for sz in (-7, -1, 5):
        shelves.append({"id": "base:shelf", "pos": [sx, 0.9, sz], "yaw": 90})
retail = {
    "name": "Retail Park",
    "level": True,                      # one big floor and its car park
    "ground_color": TARMAC,
    "street_mix": {"fill": 0.35, "kinds": {"base:sign": 3, "base:bin": 2, "base:bus_shelter": 1}},
    "lamps": [[-23, 14], [1, 14], [25, 14], [-23, 32], [1, 32], [25, 32]],      # on the lines between bays
    "paint": [
        {"pos": [0, 0, 2.5], "size": [70, 0, 5], "color": "#9a938a"},            # the walk along the shop front
        {"pos": [0, 0, 23], "size": [0.3, 0, 26], "color": YELLOW},              # the lane up the middle
        {"pos": [3, 0, 3.5], "size": [8, 0, 1], "color": YELLOW},                # hatching at the door
        {"pos": [3, 0, 5.5], "size": [8, 0, 1], "color": YELLOW},
    ] + bays(-34, -4, 15, 9, 10) + bays(-34, -4, 31, 9, 10) + bays(4, 34, 15, 9, 10)[:8],
    "paths": {"pavement": [[-33, 0, 2.5], [33, 0, 2.5], [33, 0, 6], [-33, 0, 6]]},
    "buildings": [
        {"id": "store", "pos": [0, 0, -15.5], "size": [70, 7, 31], "color": "#d6d2c6", "enterable": True, "floor_color": "#b9b4a6",
         "openings": [
             {"wall": "south", "center": 3, "width": 6, "height": 3.0},
             {"wall": "south", "center": -14, "width": 16, "height": 2.4, "sill": 0.8, "glass": "base:glass_pane"},
             {"wall": "south", "center": 20, "width": 16, "height": 2.4, "sill": 0.8, "glass": "base:glass_pane"},
             {"wall": "north", "center": 26, "width": 4, "height": 3.2},
         ],
         "interior": shelves + [
             {"id": "base:counter", "pos": [20, 0.5, 9]}, {"id": "base:counter", "pos": [25, 0.5, 9]}, {"id": "base:counter", "pos": [30, 0.5, 9]},
             {"id": "base:crate", "pos": [28, 0.5, -13.6]}, {"id": "base:crate", "pos": [29.3, 0.5, -13.8]}, {"id": "base:crate", "pos": [28.6, 1.5, -13.6]},
             {"id": "base:crate", "pos": [12, 0.5, -13.6]}, {"id": "base:barrel", "pos": [6, 0.6, -13.8]}, {"id": "base:barrel", "pos": [7.1, 0.6, -13.6]},
             {"id": "base:shelf", "pos": [-12, 0.9, -14.7]}, {"id": "base:shelf", "pos": [-24, 0.9, -14.7]}, {"id": "base:crate", "pos": [-31, 0.5, -13.5]},
             {"id": "base:bench", "pos": [-30, 0.25, 12]},
         ],
         "lights": {"rooms": [[-26, -13.4], [-9, -13.4], [9, -13.4], [26, -13.4]], "room_reach": 10},
         "walls": [      # the stock room along the back, in two halves; the delivery door opens into the eastern one
             {"from": [-34.75, -11.5], "to": [34.75, -11.5], "doors": [{"at": 14.75, "width": 2.0, "height": 2.4}, {"at": 56.75, "width": 2.0, "height": 2.4}]},
             {"from": [0, -15.25], "to": [0, -11.5]},
         ]},
        plain("fascia", 3, 7.0, 0.3, 30, 2.2, 0.5, "#b5452f"),                   # the sign band over the door
        plain("fascia_name", 3, 7.5, 0.6, 16, 1.2, 0.2, "#e9e4d4"),
        post("pylon", 36, 36, 9, "#c8c8c8", 0.6), plain("pylon_sign", 36, 9, 36, 4.5, 3, 0.6, "#b5452f"),
    ] + canopy("trolleys_w", -19, 23, 5, 3, 2.3, "#8f9aa0") + canopy("trolleys_e", 19, 23, 5, 3, 2.3, "#8f9aa0")
      + [plain("loading_dock", 17.5, 0, -33.5, 12, 1.1, 5, "#8a8478")],          # beside the back door, not across it
    "entities": [
        car(-32.5, 15, 0), car(-26.5, 15, 180), car(-17.5, 15, 0), car(-8.5, 15, 0, "base:pickup"),
        car(-29.5, 31, 0), car(-14.5, 31, 180), car(8.5, 15, 0), car(17.5, 15, 180, "base:van"), car(23.5, 15, 0),
        {"id": "base:trash_can", "pos": [-8, 0.4, 4]}, {"id": "base:trash_can", "pos": [12, 0.4, 4]},
        {"id": "base:dumpster", "pos": [33, 0.7, -33]}, {"id": "base:barrier", "pos": [-36, 0.45, 8]},
        {"id": "base:cone", "pos": [8, 0.3, 8]}, {"id": "base:cone", "pos": [-2, 0.3, 8]},
    ],
}
# Ticket machines on the walk along the front, trolleys under the two shelters and one left among the cars.
retail["street_things"] = [["base:ticket_machine", -10, 7.2, 0], ["base:ticket_machine", 16, 7.2, 0]]
retail["entities"] += [{"id": "base:shopping_trolley", "pos": [x, 0.51, 23], "yaw": 90} for x in (-20.2, -19.1, -18.0, 18.0, 19.1)]
retail["entities"].append({"id": "base:shopping_trolley", "pos": [9, 0.51, 12.2], "yaw": 30})
save("retail", retail)

# --- Works: a factory shed with a chimney, a boiler house, tanks, an office, a yard. ---
random.seed(34)
works = {
    "name": "Works",
    "ground_color": "#4a4a4e",
    "street_mix": WORKING,
    "lamps": [[-30, 30], [0, 30], [32.3, 30], [34, -8], [15, -16]],
    "paint": [
        {"pos": [0, 0, 22], "size": [74, 0, 0.25], "color": YELLOW},
        {"pos": [-22, 0, 9.5], "size": [8, 0, 7], "color": "#5a5a5e"}, {"pos": [-6, 0, 9.5], "size": [8, 0, 7], "color": "#5a5a5e"},      # aprons at the shed doors
        {"pos": [24, 0, 30], "size": [22, 0, 10], "color": TARMAC},
        # P59: rough grass where a works keeps none of its yard (behind the shed, the corner inside
        # the south fence, the east edge), so the block is not one sheet of grey from the street
        {"pos": [-12, 0, -36.5], "size": [46, 0, 5], "color": "#5d7448"},
        {"pos": [-21, 0, 31.5], "size": [20, 0, 7], "color": "#5d7448"},
        {"pos": [38.3, 0, -6], "size": [3.2, 0, 26], "color": "#5d7448"},
    ] + bays(14, 34, 30, 8, 6),
    "scatter": [      # one for each grass bed, drawn inside it (drawn over the whole cell, most tries fall on tarmac)
        {"kind": "tree", "count": n, "area": [x - w / 2 + 0.6, z - d / 2 + 0.6, x + w / 2 - 0.6, z + d / 2 - 0.6], "gap": 6, "height": [6, 10],
         "seed": 59 + i, "models": ["models/tree_poplar.glb", "models/tree_oak.glb"]}
        for i, (x, z, w, d, n) in enumerate(((-12, -36.5, 46, 5, 6), (-21, 31.5, 20, 7, 3), (38.3, -6, 3.2, 26, 4)))
    ],
    "buildings": [
        {"id": "shed", "pos": [-12, 0, -13], "size": [50, 12, 38], "color": "#7c8288", "windows": False, "facade": "base:sheet", "roof": "pitched",
         "roof_color": "#5d6268", "front": "none"},
        plain("door_w", -22, 0, 6.1, 7, 5.5, 0.3, "#3a4a5a"), plain("door_e", -6, 0, 6.1, 7, 5.5, 0.3, "#3a4a5a"),
        {"id": "office", "pos": [26, 0, -27], "size": [18, 9.5, 14], "color": "#9a6a52", "facade": "base:brick", "floor_height": 3.2, "roof": "flat"},
        {"id": "boiler_house", "pos": [26, 0, -6], "size": [14, 8, 12], "color": "#8a5a48", "facade": "base:brick", "windows": False, "roof": "pitched",
         "front": "none"},
        plain("chimney", 26, 0, 5, 3.2, 34, 3.2, "#8a5a48", facade="base:brick"),
        plain("chimney_cap", 26, 34, 5, 3.8, 0.8, 3.8, "#3f3f44"),
        plain("tank_a", -31, 0, 14, 7, 8, 7, "#b9bcc0", facade="base:sheet"), plain("tank_b", -31, 0, 24, 7, 6, 7, "#a9adb2", facade="base:sheet"),
        plain("pipe", -31, 7, 8.25, 0.5, 0.5, 4.5, "#b06a2a"), plain("pipe_between", -31, 5, 19, 0.5, 0.5, 3, "#b06a2a"),
        {"id": "gatehouse", "pos": [6, 0, 31], "size": [5, 3, 5], "color": "#b0a894", "enterable": True, "floor_color": "#6f6a60",
         "openings": [{"wall": "west", "center": 0, "width": 1.3, "height": 2.2}, {"wall": "south", "center": 0, "width": 3, "height": 1.3, "sill": 0.9, "glass": "base:glass_pane"}],
         "interior": [{"id": "base:counter", "pos": [0.6, 0.5, -1.4]}]},
        wall("fence_sw", -22, 37, 32, True, 2.2, "#6f7478"), wall("fence_se", 24, 37, 28, True, 2.2, "#6f7478"),
        wall("fence_w", -38, 6, 62, False, 2.2, "#6f7478"),
    ],
    "entities": [
        car(15.7, 30, 0), car(22.3, 30, 180), car(29, 30, 0, "base:pickup"),
        car(-14, 15, 90, "base:van", "#d8d4c8"),
        {"id": "base:crate", "pos": [2, 0.5, 10]}, {"id": "base:crate", "pos": [3.3, 0.5, 10.4]}, {"id": "base:crate", "pos": [2.6, 1.5, 10.1]},
        {"id": "base:crate", "pos": [5, 0.5, 9]}, {"id": "base:barrel", "pos": [-25, 0.45, 20]}, {"id": "base:barrel", "pos": [-24, 0.45, 20.6]},
        {"id": "base:barrel", "pos": [-25.3, 0.45, 21.4]}, {"id": "base:dumpster", "pos": [14, 0.7, 4]}, {"id": "base:barrier", "pos": [-2, 0.45, 36]},
        {"id": "base:tire", "pos": [12, 0.11, 12]}, {"id": "base:tire", "pos": [12, 0.33, 12]}, {"id": "base:plank", "pos": [-34, 0.2, 32]},
        # P59: the yard at work, not swept: a pickup at the shed door, stock waiting by the boiler house
        car(-4, 13, 0, "base:pickup"),
        {"id": "base:crate", "pos": [16, 0.5, -14]}, {"id": "base:crate", "pos": [16, 0.5, -12.7]}, {"id": "base:crate", "pos": [16, 1.5, -13.3]},
        {"id": "base:barrel", "pos": [17.5, 0.45, -2]}, {"id": "base:barrel", "pos": [17.6, 0.45, -1]}, {"id": "base:barrel", "pos": [16.7, 0.45, -1.5]},
        {"id": "base:plank", "pos": [8, 0.2, 14]},
    ],
}
save("works", works)

# --- Warehouses: three sheds with loading docks, trailers waiting in the yard. ---
random.seed(35)
box_colours = ["#a6452f", "#2f5f8a", "#3f7a52", "#c9a227", "#8a8f94", "#7a3b5a"]
sheds = {
    "name": "Warehouses",
    "ground_color": "#48484c",
    "street_mix": WORKING,
    "lamps": [[-36, 14], [-12, 14], [12, 14], [36, 14], [0, 34]],
    "paint": [{"pos": [0, 0, 12], "size": [76, 0, 0.25], "color": YELLOW}] + bays(-36, 36, 4.5, 9, 12, WHITE),
    "buildings": [],
    "entities": [
        car(30, 31, 90, "base:van", "#d8d4c8"), car(-31, 30, 0, "base:pickup"),
        {"id": "base:dumpster", "pos": [37.3, 0.7, 2], "yaw": 90}, {"id": "base:barrier", "pos": [0, 0.45, 37]},
        {"id": "base:cone", "pos": [-8, 0.3, 14]}, {"id": "base:cone", "pos": [8, 0.3, 14]},
    ],
}
# How far each small thing is drawn (item 371; docs/lessons/what_we_missed.md row 2): it fades out over
# "seen_margin" metres past "seen_to" and is not drawn beyond (core/prop.gd, _seen). The cars and the
# buildings are not given one: a car hides its own small parts, and the block's boxes are one mesh.
SEEN_SMALL = {"base:cone": 45, "base:crate": 60, "base:dumpster": 90, "base:barrier": 90}
for i, (x, colour, roof) in enumerate(((-25, "#6b7a8a", "#4f5a66"), (0, "#8a8170", "#5f584c"), (25, "#5f7a6a", "#465a4e"))):
    sheds["buildings"].append({"id": "shed_%d" % i, "pos": [x, 0, -18], "size": [23, 10.5, 36], "color": colour, "windows": False,
                               "facade": "base:sheet", "roof": "pitched", "roof_color": roof, "front": "none"})
    sheds["buildings"].append(plain("dock_%d" % i, x, 0, 1.6, 21, 1.2, 3.2, "#8a8478"))
    for d in (-6.5, 0, 6.5):
        sheds["buildings"].append(plain("door_%d_%d" % (i, int(d + 7)), x + d, 1.2, 0.1, 4.2, 3.6, 0.3, "#d0ccc0"))
    sheds["buildings"].append(plain("number_%d" % i, x, 7.5, 0.15, 3, 2.2, 0.2, "#e9e4d4"))
    for k in range(4):
        sheds["entities"].append({"id": "base:crate", "pos": [x - 9 + k * 1.4, 1.75, 1.8 + (k % 2) * 0.5]})
for i, (x, z) in enumerate(((-14, 24), (-14, 28), (6, 24), (6, 30), (-14, 33))):      # trailers: boxes left in the yard
    sheds["buildings"].append(plain("trailer_%d" % i, x, 1.1, z, 12.2, 2.6, 2.44, random.choice(box_colours), facade="base:sheet", footing=False))
    sheds["buildings"].append(plain("trailer_%d_wheels" % i, x + 3.8, 0, z, 3.4, 1.1, 2.2, "#26262a"))
    sheds["buildings"].append(plain("trailer_%d_legs" % i, x - 4.6, 0, z, 0.4, 1.1, 1.8, "#55555a"))
for e in sheds["entities"]:
    if e["id"] in SEEN_SMALL:
        e["seen_to"] = SEEN_SMALL[e["id"]]
        e["seen_margin"] = 10
save("warehouses", sheds)

# --- Container terminal: stacks four high and two cranes along the quay (drawn with the water to the south). ---
random.seed(36)
terminal = {
    "name": "Container Terminal",
    "level": True,
    "street_mix": WORKING,
    "ground_color": "#4b4d50",
    "lamps": [[-36, -36], [0, -36], [36, -36], [-36, 14], [36, 14]],
    "paint": [
        {"pos": [0, 0, 19], "size": [78, 0, 0.3], "color": YELLOW},              # the crane rails
        {"pos": [0, 0, 35], "size": [78, 0, 0.3], "color": YELLOW},
        {"pos": [0, 0, -31], "size": [78, 0, 0.25], "color": WHITE},
    ],
    "buildings": [],
    "entities": [
        car(-33, -34.5, 90, "base:pickup", "#c9a227"), car(20, -34.5, 90, "base:van", "#d8d4c8"),
        {"id": "base:barrier", "pos": [-37, 0.45, 12]}, {"id": "base:barrier", "pos": [37, 0.45, 12]},
        {"id": "base:barrel", "pos": [30, 0.45, 14]}, {"id": "base:barrel", "pos": [31, 0.45, 14.4]},
    ],
}
n = 0
for z in (-26, -20.5, -15, -5, 0.5, 6):
    for col in range(5):
        x = -27 + col * 13.5
        for level in range(random.choice([1, 2, 2, 3, 3, 4])):
            terminal["buildings"].append({"id": "box_%d" % n, "pos": [x, level * 2.6, z], "size": [12.2, 2.6, 2.44], "color": random.choice(box_colours),
                                          "windows": False, "footing": level == 0, "facade": "base:sheet"})
            n += 1
for c, x in enumerate((-20, 20)):
    for k, (lx, lz) in enumerate(((-7, 19), (7, 19), (-7, 35), (7, 35))):
        terminal["buildings"].append(plain("crane%d_leg%d" % (c, k), x + lx, 0, lz, 1.4, 27, 1.4, "#b06a2a"))
    terminal["buildings"].append(plain("crane%d_frame_n" % c, x, 13, 19, 15.4, 1.2, 1.2, "#b06a2a"))
    terminal["buildings"].append(plain("crane%d_frame_s" % c, x, 13, 35, 15.4, 1.2, 1.2, "#b06a2a"))
    terminal["buildings"].append(plain("crane%d_boom" % c, x, 27, 22, 2.4, 1.8, 34, "#b06a2a"))        # reaching back over the stacks and out over the quay
    terminal["buildings"].append(plain("crane%d_house" % c, x, 28.8, 27, 6, 4, 9, "#c9c2b0"))
    terminal["buildings"].append(plain("crane%d_cab" % c, x, 23.6, 12, 2.6, 2.6, 3, "#d8d0b8"))
    terminal["buildings"].append(plain("crane%d_hung_box" % c, x, 15, 12, 2.44, 2.6, 12.2, random.choice(box_colours), facade="base:sheet"))
    terminal["buildings"].append(plain("crane%d_cable" % c, x, 17.6, 12, 0.15, 6, 0.15, "#2a2a2e"))
save("terminal", terminal)

# --- Farm: a farmhouse, a barn, a cow shed and a silo round a yard, its fields beyond. Open country: no streets. ---
random.seed(37)
farm = {
    "name": "Farm",
    "roads": False, "road_speed": 14, "rough": 2.0, "pavement_ring": False,
    "ground_color": "#7d8a4a", "verge_color": "#66783f",
    "paint": [
        {"pos": [-20, 0, -33], "size": [38, 0, 6], "color": "#6f7f3f"}, {"pos": [-20, 0, -21], "size": [38, 0, 6], "color": "#8f8a4c"},
        {"pos": [-20, 0, -9], "size": [38, 0, 6], "color": "#6f7f3f"}, {"pos": [-20, 0, 3], "size": [38, 0, 6], "color": "#8f8a4c"},
        {"pos": [-20, 0, 15], "size": [38, 0, 6], "color": "#6f7f3f"}, {"pos": [-20, 0, 27], "size": [38, 0, 6], "color": "#8f8a4c"},
        {"pos": [20, 0, -4], "size": [36, 0, 40], "color": "#7a6a52"},           # the yard
        {"pos": [20, 0, 32], "size": [4, 0, 34], "color": "#8a7a5e"},            # the track out to the lane
        {"pos": [30, 0, 30], "size": [13, 0, 16], "color": "#5f8a4a"},           # the paddock
    ],
    "buildings": [
        {"id": "farmhouse", "pos": [8, 0, 8], "size": [11, 6.5, 8.5], "color": "#cfc6b0", "facade": "base:render", "roof": "pitched", "roof_color": "#5a4636",
         "floor_height": 2.9, "door": "east", "pad": "yard"},
        {"id": "barn", "pos": [30, 0, -10], "size": [13, 8.5, 24], "color": "#8a3a2c", "windows": False, "facade": "base:planks", "roof": "pitched",
         "roof_color": "#4a4f57", "front": "none", "pad": "yard"},
        {"id": "cow_shed", "pos": [12, 0, -19], "size": [20, 4.6, 9], "color": "#7c8288", "windows": False, "facade": "base:sheet", "roof": "pitched", "front": "none",
         "pad": "yard"},
        # The yard is one level floor: a slab of packed earth under all of it, so the ground between
        # the buildings does not roll (a pickup stood across a bank there, nose down).
        plain("yard_floor", 20, -0.32, -4, 36, 0.3, 40, "#7a6a52", pad="yard", footing=False, on_map=False),      # (just under the ground: it is there to level it)
        plain("silo", 4, 0, -8, 4.4, 13, 4.4, "#a8a8a0", facade="base:sheet"), plain("silo_cap", 4, 13, -8, 3.4, 1.4, 3.4, "#8f9296"),
        plain("trough", 16, 0, -11, 4, 0.7, 1, "#6f7478"),
        plain("paddock_s", 30, 0, 38, 13, 1.1, 0.18, "#6b5a44"), plain("paddock_w", 23.5, 0, 30, 0.18, 1.1, 16, "#6b5a44"),
        plain("paddock_e", 36.5, 0, 30, 0.18, 1.1, 16, "#6b5a44"),
        plain("wall_w", 1.5, 0, -6, 0.5, 1.2, 36, "#8f897a"),
    ] + [plain("bale_%d" % i, 22 + (i % 3) * 1.8, (i // 3) * 1.3, 4 + (i % 2) * 0.3, 1.6, 1.3, 1.4, "#c9b25a") for i in range(8)],
    "entities": [
        car(20, 0, 20, "base:pickup", "#3d6b4a"), car(13, 14, 90, "base:sedan"),
        {"id": "base:barrel", "pos": [31, 0.45, 2.6]}, {"id": "base:barrel", "pos": [32, 0.45, 3.0]},       # against the barn's south end
        {"id": "base:crate", "pos": [20, 0.5, -13.7]}, {"id": "base:tire", "pos": [28.5, 0.11, 2.6]}, {"id": "base:plank", "pos": [26, 0.2, 6.6]},
    ],
    "scatter": [{"kind": "tree", "count": 6, "area": [0, -38, 38, 22], "gap": 6, "height": [6, 10], "seed": 37,
                 "clear": [[2.5, -26, 38, 20]], "models": ["models/tree_oak.glb", "models/tree_poplar.glb"]}],
}
# The paddock: fenced on its fourth side with a gate standing open, a trough, a hay feeder,
# and a field shelter in its far corner (three walls and a roof, open to the yard).
PLANK, TIN = "#6b5038", "#4a4f57"
farm["buildings"] += [
    plain("paddock_nw", 25.6, 0, 22, 4.2, 1.1, 0.18, "#6b5a44"), plain("paddock_ne", 34.4, 0, 22, 4.2, 1.1, 0.18, "#6b5a44"),
    plain("paddock_trough", 26, 0, 25, 2.4, 0.6, 0.8, "#6f7478"),
    plain("feeder", 27, 0, 32.5, 1.8, 1.0, 1.8, "#5a4a3a"), plain("feeder_hay", 27, 1.0, 32.5, 1.5, 0.5, 1.5, "#c9b25a"),
    plain("shelter_back", 33, 0, 36.9, 6.0, 2.3, 0.2, PLANK, pad="shelter"),
    plain("shelter_w", 30.1, 0, 35, 0.2, 2.3, 3.6, PLANK, pad="shelter"), plain("shelter_e", 35.9, 0, 35, 0.2, 2.3, 3.6, PLANK, pad="shelter"),
    plain("shelter_roof", 33, 2.3, 35, 6.4, 0.2, 4.4, TIN),
    plain("shelter_bale", 34.6, 0, 35.8, 1.6, 1.3, 1.4, "#c9b25a"),
]
farm["street_things"] = [["base:field_gate", 30, 22, 180]]
farm["entities"] += [{"id": "base:barrel", "pos": [31, 0.45, 35.9]}, {"id": "base:tire", "pos": [25, 0.11, 36.5]}]
save("farm", farm)

# --- Village green: a church with its yard, a pub, cottages, a green with a pond. ---
random.seed(38)
cottage = ["#d9d0bc", "#c9b99a", "#b7a48c", "#d6c7b4", "#a3785e", "#cfc3a8"]
green = {
    "name": "Village Green",
    "rough": 0.6,
    "road_speed": 8,
    "street_mix": {"fill": 0.3, "kinds": {"base:bench": 3, "base:post_box": 2, "base:bin": 1, "base:sign": 1, "base:bus_shelter": 1}},
    "ground_color": "#5f8a4f",
    "verge_color": "#5f8450",
    "lamps": [[-6, 4], [14, 22], [30, -6]],
    "paint": [
        {"pos": [8, 0, 14], "size": [9, 0, 7], "color": "#4f7f9a"},              # the pond
        {"pos": [-8, 0, 16], "size": [3, 0, 44], "color": "#b5a888"},            # the path across the green
        {"pos": [8, 0, -4], "size": [58, 0, 3], "color": "#b5a888"},
        {"pos": [24, 0, -14], "size": [22, 0, 10], "color": "#8d8d88"},          # the pub's yard
    ],
    "paths": {"pavement": [[-9.5, 0, 36], [-9.5, 0, -5.5], [36, 0, -5.5], [36, 0, -2.5], [-6.5, 0, -2.5], [-6.5, 0, 36]]},
    "buildings": [
        {"id": "nave", "pos": [-24, 0, -18], "size": [11, 9, 24], "color": "#aaa392", "facade": "base:stone", "floor_height": 6.0, "window_spacing": 3.4,
         "roof": "pitched", "roof_color": "#4a4f57", "door": "south"},
        {"id": "church_tower", "pos": [-24, 0, -33], "size": [6.5, 18, 6.5], "color": "#b0a998", "facade": "base:stone", "windows": False, "roof": "pitched",
         "roof_color": "#3f4a45", "front": "none"},
        wall("yard_wall_e", -14.5, -18, 36, False, 1.1, "#8f897a"), wall("yard_wall_s", -26, -1, 23, True, 1.1, "#8f897a"),
        {"id": "pub", "pos": [24, 0, -27], "size": [20, 6.8, 11], "color": "#e4decd", "facade": "base:render", "floor_height": 3.0, "roof": "pitched",
         "roof_color": "#5a4636", "front": "none"},
        {"id": "bar", "pos": [22, 0, -18], "size": [12, 3.4, 7], "color": "#d9d2c0", "enterable": True, "floor_color": "#5a4636",
         "openings": [
             {"wall": "south", "center": -3, "width": 1.4, "height": 2.2},
             {"wall": "south", "center": 2.5, "width": 4, "height": 1.4, "sill": 0.9, "glass": "base:glass_pane"},
         ],
         "interior": [
             {"id": "base:counter", "pos": [-2, 0.5, -2.4]}, {"id": "base:counter", "pos": [2.4, 0.5, -2.4]}, {"id": "base:shelf", "pos": [0, 0.9, -3.0]},
             {"id": "base:bench", "pos": [3.6, 0.25, 1.8]}, {"id": "base:bench", "pos": [-4.6, 0.25, 0.6], "yaw": 90},
         ]},
        post("pub_sign_post", 34, -11, 4.5, "#3b2e22", 0.25), plain("pub_sign", 34, 3.3, -11, 1.4, 1.2, 0.15, "#7a2a25"),
        post("memorial", -8, -4, 3.6, "#b9b2a0", 1.0), plain("memorial_step", -8, 0, -4, 2.6, 0.4, 2.6, "#a39c8a"),
    ] + [plain("stone_%d" % i, -35.5 + (i % 2) * 2.8, 0, -7 - (i // 2) * 4.4, 0.7, 0.9 + (i % 3) * 0.15, 0.2, "#8f8f88") for i in range(10)],
    "entities": [
        {"id": "base:bench", "pos": [3, 0.25, 20], "yaw": 90}, {"id": "base:bench", "pos": [8, 0.25, 9]},
        {"id": "base:bench", "pos": [28, 0.25, -11.5]}, {"id": "base:bench", "pos": [16, 0.25, -11.5]},
        car(31.5, -14, 0, "base:pickup"), car(35, -13.5, 0),
        {"id": "base:barrel", "pos": [34.5, 0.45, -20]}, {"id": "base:barrel", "pos": [34.5, 0.45, -21.2]}, {"id": "base:trash_can", "pos": [-5, 0.4, -6]},
    ],
    "scatter": [{"kind": "tree", "count": 7, "area": [-37, -37, 37, 37], "gap": 8, "height": [7, 11], "seed": 38,
                 "clear": [[-31, -37, 37, -1], [-12, -8, -4, 37], [2, 9, 14, 19], [16, 2, 37, 37], [-29, 4, -15, 31]], "models": ["models/tree_oak.glb"]}],
}
for i, (x, z, w, d, door) in enumerate(((25, 9, 9, 8, "west"), (26, 22, 8, 9, "west"), (24, 33, 10, 7, "west"), (-22, 10, 9, 8, "east"), (-23, 24, 8, 10, "east"))):
    green["buildings"].append({"id": "cottage_%d" % i, "pos": [x, 0, z], "size": [w, 4.6 + (i % 2) * 1.2, d], "color": cottage[i % len(cottage)],
                               "facade": "base:render" if i % 3 else "base:stone", "floor_height": 2.7, "window_spacing": 2.4, "roof": "pitched", "door": door})
    green["buildings"].append(plain("cottage_hedge_%d" % i, x + (6.2 if x > 0 else -6.2), 0, z, 0.6, 1.2, d + 3, GREEN))
save("village_green", green)

# --- Filling station: pumps under a canopy, a shop you can walk into, a workshop, and a lot of cars for sale. ---
random.seed(39)
station = {
    "name": "Filling Station",
    "ground_color": "#55555a",
    "street_mix": {"fill": 0.3, "kinds": {"base:sign": 3, "base:bin": 2, "base:hydrant": 1}},
    "lamps": [[-34, 30], [34, 30], [-18, -30], [8, -30]],
    "paint": [
        {"pos": [-10, 0, 14], "size": [44, 0, 26], "color": "#6a6a6e"},          # the forecourt
        {"pos": [-10, 0, 14], "size": [32, 0, 1.4], "color": "#8d8d88"},         # the pump island
        {"pos": [-10, 0, 20], "size": [32, 0, 1.4], "color": "#8d8d88"},
        {"pos": [26, 0, 18], "size": [20, 0, 34], "color": TARMAC},              # cars for sale
        {"pos": [26, 0, 35.5], "size": [20, 0, 0.3], "color": YELLOW},
    ] + bays(17, 35, 12, 9, 6) + bays(17, 35, 27, 9, 6),
    "buildings": [
        {"id": "shop", "pos": [-12, 0, -8], "size": [20, 3.8, 11], "color": "#d6d2c6", "enterable": True, "floor_color": "#9a958a",
         "openings": [
             {"wall": "south", "center": 0, "width": 2.6, "height": 2.4},
             {"wall": "south", "center": -6, "width": 5, "height": 1.7, "sill": 0.8, "glass": "base:glass_pane"},
             {"wall": "south", "center": 6, "width": 5, "height": 1.7, "sill": 0.8, "glass": "base:glass_pane"},
         ],
         "interior": [
             {"id": "base:counter", "pos": [6.5, 0.5, -3.4]}, {"id": "base:shelf", "pos": [-6, 0.9, -1], "yaw": 90}, {"id": "base:shelf", "pos": [-2.5, 0.9, -1], "yaw": 90},
             {"id": "base:shelf", "pos": [1, 0.9, -4.6]}, {"id": "base:crate", "pos": [-8.6, 0.5, -4.4]},
         ]},
        plain("shop_fascia", -12, 3.8, -2.3, 20, 1.0, 0.4, "#c9a23a"),
        {"id": "workshop", "pos": [-30, 0, -24], "size": [14, 5.5, 16], "color": "#8a8f94", "windows": False, "facade": "base:sheet", "roof": "pitched", "front": "none"},
        plain("workshop_door", -30, 0, -15.9, 8, 4, 0.3, "#3a4a5a"),
        {"id": "car_wash", "pos": [10, 0, -22], "size": [7, 4.4, 15], "color": "#b9c2c8", "windows": False, "roof": "flat", "clutter": False, "front": "none"},
        plain("fascia_s", -10, 5.0, 23.4, 36.4, 1.1, 0.3, "#c9a23a"), plain("fascia_n", -10, 5.0, 10.6, 36.4, 1.1, 0.3, "#c9a23a"),
        post("price_post", -36, 36, 8, "#c8c8c8", 0.5), plain("price_sign", -36, 5, 36, 3.2, 4, 0.5, "#c9a23a"),
        post("sale_post_a", 16, 36, 5, "#c8c8c8", 0.2), post("sale_post_b", 36, 36, 5, "#c8c8c8", 0.2),
        plain("sale_banner", 26, 4.2, 36, 20, 0.7, 0.1, "#c94a3a"),
        plain("sales_hut", 30, 0, -4, 6, 2.8, 4.5, "#c9c2b0"),
    ] + canopy("canopy", -10, 17, 36, 13, 5.0, "#e9e4d4")
      + [plain("pump_%d" % i, -22 + (i % 4) * 8, 0, 14 if i < 4 else 20, 1.1, 1.7, 0.7, "#c94a3a" if i % 2 else "#e9e4d4") for i in range(8)],
    "entities": [
        car(-18, 11, 90), car(-6, 23.5, -90, "base:pickup"),
        car(18.5, 12, 0), car(21.5, 12, 0, "base:pickup"), car(27.5, 12, 0), car(33.5, 12, 0, "base:van"),
        car(18.5, 27, 0), car(24.5, 27, 0), car(30.5, 27, 0, "base:pickup"),
        {"id": "base:tire", "pos": [-22, 0.11, -14]}, {"id": "base:tire", "pos": [-22, 0.33, -14]}, {"id": "base:tire", "pos": [-21, 0.11, -14.6]},
        {"id": "base:barrel", "pos": [-37, 0.45, -14]}, {"id": "base:trash_can", "pos": [-24, 0.4, 17]}, {"id": "base:trash_can", "pos": [4, 0.4, 17]},
        {"id": "base:cone", "pos": [10, 0.3, -13]},
    ],
}
save("filling_station", station)

# --- Sports ground: a pitch with a covered stand, floodlights, a clubhouse. One level field. ---
random.seed(40)
ground = {
    "name": "Sports Ground",
    "level": True,
    "ground_color": "#5a8a4a",
    "street_mix": {"fill": 0.3, "kinds": {"base:sign": 3, "base:bin": 2, "base:bench": 1, "base:bus_shelter": 1}},
    "lamps": [[-17, 36], [34, 36]],
    "paint": [{"pos": [-30 + i * 10, 0, 6], "size": [5, 0, 40], "color": "#528044"} for i in range(7)] + [
        {"pos": [0, 0, -14], "size": [64, 0, 0.3], "color": WHITE}, {"pos": [0, 0, 26], "size": [64, 0, 0.3], "color": WHITE},
        {"pos": [-32, 0, 6], "size": [0.3, 0, 40], "color": WHITE}, {"pos": [32, 0, 6], "size": [0.3, 0, 40], "color": WHITE},
        {"pos": [0, 0, 6], "size": [0.3, 0, 40], "color": WHITE},
        {"pos": [-27, 0, 6], "size": [0.3, 0, 18], "color": WHITE}, {"pos": [27, 0, 6], "size": [0.3, 0, 18], "color": WHITE},
        {"pos": [-29.5, 0, -3], "size": [5, 0, 0.3], "color": WHITE}, {"pos": [-29.5, 0, 15], "size": [5, 0, 0.3], "color": WHITE},
        {"pos": [29.5, 0, -3], "size": [5, 0, 0.3], "color": WHITE}, {"pos": [29.5, 0, 15], "size": [5, 0, 0.3], "color": WHITE},
        {"pos": [0, 0, 6], "size": [3, 0, 3], "color": WHITE},
        {"pos": [0, 0, 34], "size": [70, 0, 8], "color": "#8d8d88"},             # the way in along the south side
    ],
    "buildings": [
        plain("stand_1", 0, 0, -18.5, 50, 1.0, 3, "#9a938a"), plain("stand_2", 0, 0, -21.5, 50, 2.0, 3, "#8f887e"),
        plain("stand_3", 0, 0, -24.5, 50, 3.0, 3, "#857e74"), plain("stand_4", 0, 0, -27.5, 50, 4.0, 3, "#7b746a"),
        plain("stand_back", 0, 0, -29.6, 50, 9.5, 1.2, "#3f6a8a"),
        plain("stand_roof", 0, 9.5, -23.5, 52, 0.5, 13, "#3f6a8a"),
        post("roof_post_w", -25, -17.4, 9.5, "#c8c8c8", 0.4), post("roof_post_m", 0, -17.4, 9.5, "#c8c8c8", 0.4), post("roof_post_e", 25, -17.4, 9.5, "#c8c8c8", 0.4),
        {"id": "clubhouse", "pos": [-28, 0, 33], "size": [14, 3.6, 7], "color": "#d9d2c0", "enterable": True, "floor_color": "#7a6a55",
         "openings": [
             {"wall": "north", "center": 0, "width": 2.0, "height": 2.3},
             {"wall": "north", "center": -4.5, "width": 3, "height": 1.4, "sill": 0.9, "glass": "base:glass_pane"},
             {"wall": "north", "center": 4.5, "width": 3, "height": 1.4, "sill": 0.9, "glass": "base:glass_pane"},
         ],
         "interior": [{"id": "base:bench", "pos": [-5, 0.25, 2.4]}, {"id": "base:bench", "pos": [0, 0.25, 2.4]}, {"id": "base:counter", "pos": [5, 0.5, 1.8]},
                      {"id": "base:shelf", "pos": [6.4, 0.9, -1], "yaw": 90}]},
        plain("scoreboard", 34, 3, -22, 0.4, 3, 6, "#26262a"), post("scoreboard_post", 34, -22, 3, "#55555a", 0.4),
        wall("fence_n", 0, -31, 76, True, 2.2, "#4f6f4a"), wall("fence_w", -38, 0, 62, False, 2.2, "#4f6f4a"), wall("fence_e", 38, 0, 62, False, 2.2, "#4f6f4a"),
    ],
    "entities": [
        {"id": "base:ball", "pos": [2, 0.3, 8]}, {"id": "base:bench", "pos": [-12, 0.25, 28.5]}, {"id": "base:bench", "pos": [12, 0.25, 28.5]},
        car(10, 34, 90), car(20, 34, 90, "base:van"), car(30, 34, -90),
        {"id": "base:cone", "pos": [-10, 0.3, 0]}, {"id": "base:cone", "pos": [-10, 0.3, 4]}, {"id": "base:cone", "pos": [-10, 0.3, 8]},
        {"id": "base:trash_can", "pos": [-18, 0.4, 31]},
    ],
}
for g, x in enumerate((-32, 32)):       # goals
    ground["buildings"].append(post("goal%d_post_a" % g, x, 2.4, 2.4, WHITE, 0.14))
    ground["buildings"].append(post("goal%d_post_b" % g, x, 9.6, 2.4, WHITE, 0.14))
    ground["buildings"].append(plain("goal%d_bar" % g, x, 2.4, 6, 0.14, 0.14, 7.4, WHITE))
for m, (x, z) in enumerate(((-36, -16), (36, -16), (-36, 28), (36, 28))):      # floodlights
    ground["buildings"].append(post("mast_%d" % m, x, z, 20, "#8f9296", 0.5))
    ground["buildings"].append(plain("mast_%d_lamps" % m, x, 20, z, 3.2, 1.6, 0.6, "#e9e4d4"))
save("sports_ground", ground)
