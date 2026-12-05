"""Writes the civic block files: town hall, police station, fire station, hospital.

Run:  python tools/make_civic.py
Each block is drawn with its front to the south (+Z); the map turns it to face its street
(see CIVIC in tools/make_map.py). The files it writes are ordinary data and can be edited
by hand afterwards; this script keeps the arithmetic on record, like make_blocks.py.

These are what a town of some size has, as plain shapes: nothing here copies a real
building or one from another game.
"""
import json, os, re
import furnish

OUT = os.path.join(os.path.dirname(__file__), "..", "mods", "base", "blocks")
WHITE = "#d8d8d0"
YELLOW = "#d9b23a"


def save(name, block):
    if os.path.exists(os.path.join(OUT, name + ".tscn")):
        # Made as a scene in the Godot editor now (core/block_scene.gd): the scene is the block, and nothing is written here.
        print(name, "is a scene (blocks/%s.tscn): edit it in Godot. Not written." % name)
        return
    furnish.fit(name, block)      # the furniture of its rooms, and everything stood on the floor (tools/furnish.py)
    with open(os.path.join(OUT, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
        text = json.dumps(block, indent=1).replace("\n   ", " ").replace("\n  ]", " ]").replace("\n  }", " }")
        f.write(re.sub(r"(?<=\S) +", " ", text) + "\n")
    print(name, len(block.get("buildings", [])), "buildings,", len(block.get("entities", [])), "things")


def bays(x0, x1, z, depth, count, color=WHITE):
    """Parking lines between x0 and x1, each `depth` long, centred on z."""
    step = (x1 - x0) / count
    return [{"pos": [round(x0 + i * step, 2), 0, z], "size": [0.2, 0, depth], "color": color} for i in range(count + 1)]


def post(name, x, z, height, color, thick=0.3):
    """A thin upright: a flagpole, a column, a lamp of a particular colour."""
    return {"id": name, "pos": [x, 0, z], "size": [thick, height, thick], "color": color, "windows": False, "detail": False, "pad": False}


def wall(name, x, z, length, along_x, height=2.2, color="#8a8478"):
    """A yard wall."""
    return {"id": name, "pos": [x, 0, z], "size": [length, height, 0.35] if along_x else [0.35, height, length],
            "color": color, "windows": False, "detail": False, "pad": False}


# --- Town hall: a stone hall with a clock tower over a square, columns at the door, flags. ---
STONE = "#b9b2a0"
town_hall = {
    "name": "Town Hall",
    "level": True,
    "ground_color": "#a7a294",
    "street_mix": {"fill": 0.4, "kinds": {"base:bench": 3, "base:bin": 2, "base:post_box": 1, "base:sign": 1}},
    "lamps": [[-22, 14], [22, 14], [-22, 32], [22, 32], [-30, -30], [30, -30]],
    "paint": [
        {"pos": [0, 0, 23], "size": [56, 0, 26], "color": "#c4bead"},           # the square
        {"pos": [0, 0, 23], "size": [5, 0, 26], "color": "#a89f8c"},            # the walk up to the door
        {"pos": [0, 0, 9.2], "size": [20, 0, 1.2], "color": "#8f8878"},         # steps
        {"pos": [0, 0, 10.6], "size": [22, 0, 1.2], "color": "#9b9484"},
        {"pos": [0, 0, 24], "size": [9, 0, 9], "color": "#8f8878"},             # round the fountain
        {"pos": [0, 0, -31], "size": [70, 0, 12], "color": "#55555a"},          # car park behind
    ] + bays(-30, 30, -31, 10, 12),
    "paths": {"pavement": [[-26, 0, 12], [26, 0, 12], [26, 0, 35], [-26, 0, 35]]},
    "scatter": [
        {"kind": "tree", "count": 8, "area": [-37, 10, 37, 37], "gap": 8, "height": [6, 9], "seed": 21,
         "clear": [[-27, 9, 27, 37]], "models": ["models/tree_oak.glb", "models/tree_poplar.glb"],
         "leaves": ["#3f6b3a", "#4a7a40"]},
    ],
    "buildings": [
        {"id": "hall", "pos": [0, 0, -12], "size": [46, 14, 22], "color": STONE, "facade": "base:stone", "floor_height": 4.4,
         "roof": "pitched", "roof_color": "#4a4f57", "front": "none", "pad": "hall"},
        {"id": "tower", "pos": [0, 0, -8], "size": [7, 25, 7], "color": STONE, "facade": "base:stone", "floor_height": 4.4,
         "roof": "pitched", "roof_color": "#3f4a45", "front": "none", "pad": "hall"},
        {"id": "wing_w", "pos": [-28, 0, -4], "size": [10, 9, 14], "color": "#aaa392", "facade": "base:stone", "floor_height": 4.4, "front": "none", "pad": "hall"},
        {"id": "wing_e", "pos": [28, 0, -4], "size": [10, 9, 14], "color": "#aaa392", "facade": "base:stone", "floor_height": 4.4, "front": "none", "pad": "hall"},
        {"id": "lobby", "pos": [0, 0, 3.5], "size": [18, 5.2, 9], "color": "#c2bba8", "pad": "hall",
         "enterable": True, "floor_color": "#7a6a55",
         "openings": [
             {"wall": "south", "center": 0, "width": 3.2, "height": 3.0},
             {"wall": "south", "center": -6, "width": 2.6, "height": 2.0, "sill": 1.0, "glass": "base:glass_pane"},
             {"wall": "south", "center": 6, "width": 2.6, "height": 2.0, "sill": 1.0, "glass": "base:glass_pane"},
         ],
         "interior": [
             {"id": "base:counter", "pos": [-5, 0.5, -3.2]},
             {"id": "base:counter", "pos": [5, 0.5, -3.2]},
             {"id": "base:bench", "pos": [-7.6, 0.25, 1.5], "yaw": 90},
             {"id": "base:bench", "pos": [7.6, 0.25, 1.5], "yaw": 90},
             {"id": "base:shelf", "pos": [0, 0.9, -3.9]},
         ]},
        post("column_1", -7.2, 8.6, 5.2, "#d2ccba", 0.9), post("column_2", -2.6, 8.6, 5.2, "#d2ccba", 0.9),
        post("column_3", 2.6, 8.6, 5.2, "#d2ccba", 0.9), post("column_4", 7.2, 8.6, 5.2, "#d2ccba", 0.9),
        post("flagpole_w", -13, 13, 10, "#d8d8d8", 0.22), post("flagpole_e", 13, 13, 10, "#d8d8d8", 0.22),
        {"id": "flag_w", "pos": [-12.1, 8.4, 13], "size": [1.8, 1.2, 0.08], "color": "#b5452f", "windows": False, "detail": False, "pad": False},
        {"id": "flag_e", "pos": [13.9, 8.4, 13], "size": [1.8, 1.2, 0.08], "color": "#2f6f8f", "windows": False, "detail": False, "pad": False},
        {"id": "fountain", "pos": [0, 0, 24], "size": [6, 0.7, 6], "color": "#8f9aa0", "windows": False, "detail": False, "pad": False},
        {"id": "fountain_water", "pos": [0, 0.7, 24], "size": [5, 0.1, 5], "color": "#4f7f9a", "windows": False, "detail": False, "pad": False},
        {"id": "statue", "pos": [0, 0, 24], "size": [1.1, 4.2, 1.1], "color": "#6f7a70", "windows": False, "detail": False, "pad": False},
    ],
    "entities": [
        {"id": "base:bench", "pos": [-8, 0.25, 30]}, {"id": "base:bench", "pos": [8, 0.25, 30]},
        {"id": "base:bench", "pos": [-8, 0.25, 18]}, {"id": "base:bench", "pos": [8, 0.25, 18]},
        {"id": "base:trash_can", "pos": [-11, 0.4, 30]}, {"id": "base:trash_can", "pos": [11, 0.4, 18]},
        {"id": "base:sedan", "pos": [-27.5, 0.3, -31], "asleep": False, "color": "#2b2f3a"},
        {"id": "base:sedan", "pos": [-12.5, 0.3, -31], "asleep": False, "color": "#7a2a25"},
        {"id": "base:sedan", "pos": [7.5, 0.3, -31], "asleep": False, "color": "#c9c2b0"},
        {"id": "base:van", "pos": [22.5, 0.3, -31], "asleep": False, "color": "#d8d4c8"},
    ],
}
town_hall["street_things"] = [["base:ticket_machine", 33, -24.3, 180]]      # at the edge of the car park behind
save("town_hall", town_hall)

# --- Police station: a brick station with a public counter, blue lamps at the door, a yard of patrol cars, a mast. ---
BRICK = "#8a5a48"
BLUE = "#2a4fb0"
police = {
    "name": "Police Station",
    "ground_color": "#4d4d52",
    "street_mix": {"fill": 0.35, "kinds": {"base:sign": 3, "base:bin": 1, "base:hydrant": 1}},
    "lamps": [[-24, 22], [10, 22], [32, 4], [-30, -28], [20, -28]],
    "paint": [
        {"pos": [-7, 0, 19], "size": [26, 0, 12], "color": "#8d8d88"},         # the forecourt
        {"pos": [20, 0, 22], "size": [24, 0, 12], "color": "#3f3f44"},         # patrol cars out front
        {"pos": [4, 0, -28], "size": [62, 0, 14], "color": "#3f3f44"},         # the yard behind
    ] + bays(10, 30, 22, 9, 5) + bays(-24, 30, -28, 10, 12, YELLOW),
    "paths": {"pavement": [[-22, 0, 16], [8, 0, 16], [8, 0, 24], [-22, 0, 24]]},
    "buildings": [
        {"id": "station", "pos": [-4, 0, -6], "size": [38, 10, 20], "color": BRICK, "facade": "base:brick", "floor_height": 3.3,
         "roof": "flat", "front": "none", "pad": "station"},
        {"id": "front_office", "pos": [-9, 0, 8.5], "size": [16, 4.2, 9], "color": "#a8a090", "pad": "station",
         "enterable": True, "floor_color": "#6f6a60",
         "openings": [
             {"wall": "south", "center": -3, "width": 1.8, "height": 2.3},
             {"wall": "south", "center": 3.5, "width": 5, "height": 1.6, "sill": 0.9, "glass": "base:glass_pane"},
         ],
         "interior": [
             {"id": "base:counter", "pos": [2, 0.5, -1.2]},
             {"id": "base:counter", "pos": [5.2, 0.5, -1.2]},
             {"id": "base:bench", "pos": [-6.6, 0.25, 1.6], "yaw": 90},
             {"id": "base:bench", "pos": [-6.1, 0.25, -3.8]}, {"id": "base:bench", "pos": [-2.7, 0.25, -3.8]},      # a bunk in each cell
             {"id": "base:shelf", "pos": [4, 0.9, -3.9]},
         ],
         "lights": {"rooms": [[-6.1, -2.9], [-2.7, -2.9]], "room_reach": 4.5},      # a lamp in each cell
         "walls": [      # two cells at the back
             {"from": [-7.75, -1.5], "to": [-1, -1.5], "doors": [{"at": 1.2, "width": 1.2}, {"at": 4.6, "width": 1.2}], "color": "#8f959a"},
             {"from": [-4.4, -4.25], "to": [-4.4, -1.5], "color": "#8f959a"},
             {"from": [-1, -4.25], "to": [-1, -1.5], "color": "#8f959a"},
         ]},
        {"id": "garage", "pos": [22, 0, 4], "size": [14, 4.6, 12], "color": "#7a6f66", "pad": "station",
         "enterable": True, "floor_color": "#55524c",
         "openings": [
             {"wall": "south", "center": -3.2, "width": 4.4, "height": 3.4},
             {"wall": "south", "center": 3.2, "width": 4.4, "height": 3.4},
         ],
         "interior": [
             {"id": "base:tire", "pos": [-6, 0.11, -5]}, {"id": "base:tire", "pos": [-6, 0.33, -5]},
             {"id": "base:barrel", "pos": [6, 0.45, -5]}, {"id": "base:shelf", "pos": [0, 0.9, -5.4]},
             {"id": "base:crate", "pos": [5.6, 0.5, -3.6]},
         ]},
        post("blue_lamp_w", -14.6, 13.4, 3.0, "#3a3a40", 0.25), post("blue_lamp_e", -9.4, 13.4, 3.0, "#3a3a40", 0.25),
        {"id": "blue_glass_w", "pos": [-14.6, 3.0, 13.4], "size": [0.5, 0.6, 0.5], "color": BLUE, "windows": False, "detail": False, "pad": False},
        {"id": "blue_glass_e", "pos": [-9.4, 3.0, 13.4], "size": [0.5, 0.6, 0.5], "color": BLUE, "windows": False, "detail": False, "pad": False},
        {"id": "sign_board", "pos": [-9, 4.2, 13.1], "size": [9, 0.9, 0.25], "color": BLUE, "windows": False, "detail": False, "pad": False},
        post("mast", 10, -12, 22, "#9a9a9a", 0.5),
        {"id": "mast_arm", "pos": [10, 20, -12], "size": [3.2, 0.25, 0.25], "color": "#9a9a9a", "windows": False, "detail": False, "pad": False},
        wall("yard_wall_w", -30, -27, 18, False), wall("yard_wall_e", 36.5, -20, 32, False), wall("yard_wall_n", 3, -36, 66, True),
    ],
    "entities": [
        {"id": "base:police_car", "pos": [12, 0.3, 22], "asleep": False},
        {"id": "base:police_car", "pos": [20, 0.3, 22], "asleep": False},
        {"id": "base:police_car", "pos": [-21.75, 0.3, -28], "asleep": False},
        {"id": "base:police_car", "pos": [-12.75, 0.3, -28], "asleep": False},
        {"id": "base:van", "pos": [5.25, 0.3, -28], "asleep": False, "color": "#1f2a44"},
        {"id": "base:barrier", "pos": [33, 0.45, 15]}, {"id": "base:barrier", "pos": [33, 0.45, 28]},
        {"id": "base:cone", "pos": [9, 0.3, 28]}, {"id": "base:cone", "pos": [9, 0.3, 17]},
        {"id": "base:bench", "pos": [-19, 0.25, 14]},
        {"id": "base:trash_can", "pos": [-1, 0.4, 14]},
        {"id": "base:dumpster", "pos": [28, 0.7, -17]},
    ],
}
save("police_station", police)

# --- Fire station: an engine house with three open bays, a drill tower, an apron marked to be kept clear. ---
FIRE_BRICK = "#9a4a3a"
fire = {
    "name": "Fire Station",
    "ground_color": "#55555a",
    "street_mix": {"fill": 0.3, "kinds": {"base:hydrant": 4, "base:sign": 2}},
    "lamps": [[-26, 30], [14, 30], [32, 10], [-30, -30], [26, -30]],
    "paint": [
        {"pos": [-6, 0, 21], "size": [34, 0, 30], "color": "#77777a"},          # the apron
        {"pos": [-6, 0, 35.2], "size": [34, 0, 0.5], "color": YELLOW},
    ] + [{"pos": [x, 0, 21], "size": [0.3, 0, 28], "color": YELLOW} for x in (-23, -11.5, -0.5, 11)]
      + [{"pos": [-6, 0, z], "size": [34, 0, 0.3], "color": YELLOW} for z in (14, 21, 28)]
      + [{"pos": [26, 0, -24], "size": [20, 0, 22], "color": "#6a655c"}],       # the drill yard
    "paths": {"pavement": [[14, 0, 14], [34, 0, 14], [34, 0, 34], [14, 0, 34]]},
    "buildings": [
        {"id": "engine_house", "pos": [-6, 0, -7], "size": [34, 7.5, 24], "color": FIRE_BRICK, "pad": "house",
         "enterable": True, "floor_color": "#8a8780",
         "openings": [
             {"wall": "south", "center": -11, "width": 7, "height": 4.8},
             {"wall": "south", "center": 0, "width": 7, "height": 4.8},
             {"wall": "south", "center": 11, "width": 7, "height": 4.8},
             {"wall": "east", "center": 4, "width": 1.6, "height": 2.3},
         ],
         "interior": [
             {"id": "base:shelf", "pos": [-15.6, 0.9, -3], "yaw": 90}, {"id": "base:shelf", "pos": [-15.6, 0.9, 1], "yaw": 90},
             {"id": "base:bench", "pos": [-8, 0.25, -11]}, {"id": "base:bench", "pos": [4, 0.25, -11]},
             {"id": "base:counter", "pos": [-12, 0.5, -10.8]}, {"id": "base:shelf", "pos": [10, 0.9, -11.3]},
             {"id": "base:barrel", "pos": [14.5, 0.45, -10.5]}, {"id": "base:barrel", "pos": [13.4, 0.45, -10.5]},
             {"id": "base:tire", "pos": [-14, 0.11, 8]}, {"id": "base:crate", "pos": [15, 0.5, -6]},
         ],
         "lights": {"rooms": [[-9.4, -9.4], [7.4, -9.4]], "room_reach": 9},
         "walls": [      # along the back: the mess room, and the kit room
             {"from": [-16.75, -7], "to": [16.75, -7], "doors": [{"at": 6.75, "width": 1.4}, {"at": 22.75, "width": 1.4}]},
             {"from": [-2, -11.75], "to": [-2, -7]},
         ]},
        {"id": "watch_room", "pos": [19, 0, 4], "size": [12, 5, 12], "color": "#a8604e", "facade": "base:brick", "front": "door", "door": "south", "roof": "flat", "pad": "house"},
        {"id": "drill_tower", "pos": [20, 0, -12], "size": [6, 19, 6], "color": FIRE_BRICK, "facade": "base:brick", "floor_height": 3.6,
         "window_spacing": 3.0, "roof": "flat", "front": "none"},
        post("siren_pole", 13.5, 13, 9, "#8a8a8a", 0.3),
        {"id": "siren", "pos": [13.5, 9, 13], "size": [0.9, 0.7, 0.9], "color": "#c9a23a", "windows": False, "detail": False, "pad": False},
        {"id": "sign_board", "pos": [-6, 5.9, 5.15], "size": [14, 1.0, 0.25], "color": "#d9b23a", "windows": False, "detail": False, "pad": False},
        # The bays have to read as bays from across the street: a white frame round each, and a pale wall at the back of the house.
        {"id": "bay_lintel", "pos": [-6, 4.8, 5.15], "size": [33, 0.6, 0.3], "color": "#e4e0d4", "windows": False, "detail": False, "pad": False},
    ] + [{"id": "bay_post_%d" % n, "pos": [-6 + x, 0, 5.15], "size": [0.6, 4.8, 0.3], "color": "#e4e0d4", "windows": False, "detail": False, "pad": False}
         for n, x in enumerate((-14.8, -7.2, -3.8, 3.8, 7.2, 14.8))] + [
        {"id": "back_lining", "pos": [-6, 0, -18.45], "size": [33, 6.5, 0.2], "color": "#d6d0c2", "windows": False, "detail": False, "pad": False},
    ],
    "entities": [
        {"id": "base:fire_engine", "pos": [-17, 0.3, 14], "asleep": False},
        {"id": "base:fire_engine", "pos": [-6, 0.3, 14], "asleep": False},
        {"id": "base:pickup", "pos": [5, 0.3, 14], "asleep": False, "color": "#b3261e"},
        {"id": "base:cone", "pos": [-24, 0.3, 34]}, {"id": "base:cone", "pos": [12, 0.3, 34]},
        {"id": "base:barrel", "pos": [30, 0.45, -18]}, {"id": "base:barrel", "pos": [31.2, 0.45, -18]},
        {"id": "base:crate", "pos": [28, 0.5, -30]}, {"id": "base:crate", "pos": [29.2, 0.5, -30]}, {"id": "base:crate", "pos": [28.6, 1.5, -30]},
        {"id": "base:plank", "pos": [24, 0.05, -28]}, {"id": "base:tire", "pos": [32, 0.11, -26]},
        {"id": "base:bench", "pos": [22, 0.25, 12]},
        {"id": "base:dumpster", "pos": [-28, 0.7, -8]},
    ],
}
save("fire_station", fire)

# --- Hospital: a tall ward block, a lower wing, an emergency entrance under a canopy, ambulances, a landing pad. ---
WARD = "#d9d6cc"
RED = "#b3261e"
hospital = {
    "name": "Hospital",
    "ground_color": "#5a5a5e",
    "street_mix": {"fill": 0.4, "kinds": {"base:bench": 2, "base:bin": 2, "base:sign": 2, "base:bus_shelter": 1}},
    "lamps": [[-30, 14], [-10, 30], [12, 30], [34, 12], [-32, -32], [30, -32]],
    "paint": [
        {"pos": [-22, 0, 26], "size": [30, 0, 20], "color": "#444448"},        # car park
        {"pos": [6, 0, 18], "size": [22, 0, 8], "color": "#8d8d88"},           # set-down in front of the door
        {"pos": [6, 0, 18], "size": [5, 0, 1.4], "color": RED},                # a red cross on the ground
        {"pos": [6, 0, 18], "size": [1.4, 0, 5], "color": RED},
        {"pos": [27, 0, 27], "size": [16, 0, 16], "color": "#3a3a3e"},         # the landing pad
        {"pos": [27, 0, 27], "size": [14.6, 0, 0.4], "color": WHITE}, {"pos": [27, 0, 19.9], "size": [14.6, 0, 0.4], "color": WHITE},
        {"pos": [27, 0, 34.1], "size": [14.6, 0, 0.4], "color": WHITE},
        {"pos": [19.9, 0, 27], "size": [0.4, 0, 14.6], "color": WHITE}, {"pos": [34.1, 0, 27], "size": [0.4, 0, 14.6], "color": WHITE},
        {"pos": [24.5, 0, 27], "size": [0.9, 0, 7], "color": WHITE}, {"pos": [29.5, 0, 27], "size": [0.9, 0, 7], "color": WHITE},
    ] + bays(-36, -8, 21.5, 9, 8) + bays(-36, -8, 31, 9, 8),
    "paths": {"pavement": [[-6, 0, 15], [17, 0, 15], [17, 0, 21], [-6, 0, 21]]},
    "scatter": [
        {"kind": "tree", "count": 6, "area": [-38, -38, 38, -30], "gap": 9, "height": [6, 9], "seed": 33,
         "models": ["models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#3f6b3a", "#4a7a40"]},
    ],
    "buildings": [
        {"id": "wards", "pos": [2, 0, -16], "size": [60, 22, 20], "color": WARD, "facade": "base:ribbon", "floor_height": 3.6,
         "roof": "flat", "front": "none", "pad": "hospital"},
        {"id": "wing", "pos": [-22, 0, 3], "size": [20, 11, 18], "color": "#cfcbbf", "facade": "base:ribbon", "floor_height": 3.6,
         "roof": "flat", "front": "door", "door": "south", "pad": "hospital"},
        {"id": "emergency", "pos": [8, 0, 3], "size": [22, 4.6, 18], "color": "#e2dfd6", "pad": "hospital",
         "enterable": True, "floor_color": "#9aa39c",
         "openings": [
             {"wall": "south", "center": -2, "width": 4, "height": 2.8},
             {"wall": "south", "center": 6.5, "width": 5, "height": 1.8, "sill": 0.9, "glass": "base:glass_pane"},
             {"wall": "east", "center": 3, "width": 3.2, "height": 2.8},
         ],
         "interior": [
             {"id": "base:counter", "pos": [-6.5, 0.5, -2]}, {"id": "base:counter", "pos": [-3.3, 0.5, -2]},
             {"id": "base:bench", "pos": [5, 0.25, 4]}, {"id": "base:bench", "pos": [5, 0.25, 1.5]}, {"id": "base:bench", "pos": [5, 0.25, -1]},
             {"id": "base:shelf", "pos": [-9.6, 0.9, -6], "yaw": 90}, {"id": "base:shelf", "pos": [0, 0.9, -8.4]},
             {"id": "base:crate", "pos": [9, 0.5, -7.5]},
             {"id": "base:bench", "pos": [-6.6, 0.25, -7.9]}, {"id": "base:bench", "pos": [6.6, 0.25, -7.9]},      # a couch in a treatment room
         ],
         "lights": {"rooms": [[-7.2, -6.1], [0, -6.1], [7.2, -6.1]], "room_reach": 5.5},
         "walls": [      # three treatment rooms off the waiting room
             {"from": [-10.75, -3.5], "to": [10.75, -3.5], "doors": [{"at": 3.55, "width": 1.4}, {"at": 10.75, "width": 1.4}, {"at": 17.95, "width": 1.4}], "color": "#eef0ea"},
             {"from": [-3.6, -8.75], "to": [-3.6, -3.5], "color": "#eef0ea"},
             {"from": [3.6, -8.75], "to": [3.6, -3.5], "color": "#eef0ea"},
         ]},
        post("canopy_post_w", 1, 15.5, 3.4, "#9a9a9a", 0.3), post("canopy_post_e", 11, 15.5, 3.4, "#9a9a9a", 0.3),
        {"id": "canopy", "pos": [6, 3.4, 14], "size": [12, 0.35, 4.5], "color": RED, "windows": False, "detail": False, "pad": False},
        {"id": "cross_bar", "pos": [2, 17, -5.85], "size": [5, 1.4, 0.3], "color": RED, "windows": False, "detail": False, "pad": False},
        {"id": "cross_post", "pos": [2, 15.2, -5.85], "size": [1.4, 5, 0.3], "color": RED, "windows": False, "detail": False, "pad": False},
    ],
    "entities": [
        {"id": "base:ambulance", "pos": [22.5, 0.3, 7], "asleep": False},
        {"id": "base:ambulance", "pos": [22.5, 0.3, 14], "asleep": False},
        {"id": "base:sedan", "pos": [-34.25, 0.3, 21.5], "asleep": False, "color": "#3d6b4a"},
        {"id": "base:sedan", "pos": [-23.75, 0.3, 21.5], "asleep": False, "color": "#7f8a94"},
        {"id": "base:sedan", "pos": [-13.25, 0.3, 31], "asleep": False, "color": "#c9a23a"},
        {"id": "base:pickup", "pos": [-30.75, 0.3, 31], "asleep": False, "color": "#8a8a86"},
        {"id": "base:bench", "pos": [-4, 0.25, 13.2]}, {"id": "base:bench", "pos": [15, 0.25, 21]},
        {"id": "base:trash_can", "pos": [-6.5, 0.4, 13.2]},
        {"id": "base:cone", "pos": [19.2, 0.3, 19.2]}, {"id": "base:cone", "pos": [34.8, 0.3, 19.2]},
        {"id": "base:cone", "pos": [19.2, 0.3, 34.8]}, {"id": "base:cone", "pos": [34.8, 0.3, 34.8]},
    ],
}
save("hospital", hospital)

# --- School: a long brick schoolhouse, a hall, a marked yard with hoops, a patch of grass, a bus at the gate. ---
GREEN = "#3f5f45"
school = {
    "name": "School",
    "road_speed": 8,
    "ground_color": "#6a6a66",
    "street_mix": {"fill": 0.4, "kinds": {"base:sign": 3, "base:bin": 2, "base:bench": 1, "base:bus_shelter": 1}},
    "lamps": [[-30, 34], [0, 34], [30, 34], [-32, -32], [32, -32]],
    "paint": [
        {"pos": [12, 0, 18], "size": [40, 0, 28], "color": "#4a4a4e"},          # the yard
        {"pos": [12, 0, 18], "size": [30, 0, 0.25], "color": WHITE},            # a court marked on it: half-way line...
        {"pos": [12, 0, 7], "size": [30, 0, 0.25], "color": WHITE}, {"pos": [12, 0, 29], "size": [30, 0, 0.25], "color": WHITE},
        {"pos": [-3, 0, 18], "size": [0.25, 0, 22], "color": WHITE}, {"pos": [27, 0, 18], "size": [0.25, 0, 22], "color": WHITE},
        {"pos": [-0.5, 0, 18], "size": [5, 0, 6], "color": "#5a5a60"}, {"pos": [24.5, 0, 18], "size": [5, 0, 6], "color": "#5a5a60"},
        {"pos": [-24, 0, 24], "size": [24, 0, 24], "color": "#4f7a45"},         # grass
        {"pos": [6, 0, -4], "size": [6, 0, 16], "color": "#9a938a"},            # the path to the door
    ],
    "paths": {"pavement": [[-6, 0, 4], [30, 0, 4], [30, 0, 32], [-6, 0, 32]]},
    "scatter": [
        {"kind": "tree", "count": 7, "area": [-38, -38, 38, -29], "gap": 8, "height": [6, 9], "seed": 44,
         "models": ["models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#3f6b3a", "#4a7a40"]},
        {"kind": "tree", "count": 3, "area": [-36, 13, -13, 36], "gap": 9, "height": [5, 8], "seed": 45,
         "models": ["models/tree_oak.glb"], "leaves": ["#4a7a40"]},
    ],
    "buildings": [
        {"id": "schoolhouse", "pos": [4, 0, -19], "size": [52, 8.4, 14], "color": "#b08b6a", "facade": "base:brick", "floor_height": 3.8,
         "window_spacing": 3.2, "roof": "pitched", "roof_color": "#5a4636", "front": "none", "pad": "school"},
        {"id": "hall", "pos": [-26, 0, -4], "size": [16, 9.5, 20], "color": "#a8805f", "facade": "base:brick", "floor_height": 4.5,
         "roof": "pitched", "roof_color": "#5a4636", "front": "door", "door": "east", "pad": "school"},
        {"id": "entrance", "pos": [6, 0, -8.5], "size": [12, 4.2, 7], "color": "#c9b99a", "pad": "school",
         "enterable": True, "floor_color": "#7a6a55",
         "openings": [
             {"wall": "south", "center": 0, "width": 2.6, "height": 2.4},
             {"wall": "south", "center": -4, "width": 2.2, "height": 1.5, "sill": 0.9, "glass": "base:glass_pane"},
             {"wall": "south", "center": 4, "width": 2.2, "height": 1.5, "sill": 0.9, "glass": "base:glass_pane"},
         ],
         "interior": [
             {"id": "base:bench", "pos": [-4.4, 0.25, -2.4]}, {"id": "base:bench", "pos": [4.4, 0.25, -2.4]},
             {"id": "base:shelf", "pos": [0, 0.9, -2.9]}, {"id": "base:counter", "pos": [-4.2, 0.5, 0.8]},
         ]},
        {"id": "bell_tower", "pos": [22, 0, -19], "size": [4, 13, 4], "color": "#b08b6a", "facade": "base:brick", "roof": "pitched",
         "roof_color": "#5a4636", "front": "none", "windows": False, "pad": "school"},
        post("hoop_w", -2.6, 18, 3.2, "#9a9a9a", 0.2), post("hoop_e", 26.6, 18, 3.2, "#9a9a9a", 0.2),
        {"id": "board_w", "pos": [-2.3, 2.6, 18], "size": [0.1, 1.0, 1.6], "color": "#e4e0d4", "windows": False, "detail": False, "pad": False},
        {"id": "board_e", "pos": [26.3, 2.6, 18], "size": [0.1, 1.0, 1.6], "color": "#e4e0d4", "windows": False, "detail": False, "pad": False},
        post("flagpole", 12, 2, 9, "#d8d8d8", 0.22),
        {"id": "flag", "pos": [12.9, 7.6, 2], "size": [1.8, 1.1, 0.08], "color": "#c9a23a", "windows": False, "detail": False, "pad": False},
        wall("fence_s", 12, 36, 44, True, 1.3, GREEN), wall("fence_e", 34, 20, 32, False, 1.3, GREEN),
    ],
    "entities": [
        {"id": "base:van", "pos": [-2, 0.3, 39.5], "yaw": 90, "asleep": False, "color": "#d9a521"},
        {"id": "base:ball", "pos": [10, 0.35, 16]}, {"id": "base:ball", "pos": [18, 0.35, 22]}, {"id": "base:ball", "pos": [-22, 0.35, 22]},
        {"id": "base:bench", "pos": [12, 0.25, 31.5]}, {"id": "base:bench", "pos": [2, 0.25, 31.5]}, {"id": "base:bench", "pos": [22, 0.25, 31.5]},
        {"id": "base:trash_can", "pos": [-5, 0.4, 5]}, {"id": "base:trash_can", "pos": [29, 0.4, 5]},
        {"id": "base:barrier", "pos": [-9, 0.45, 8]}, {"id": "base:barrier", "pos": [-9, 0.45, 12]},
        {"id": "base:cone", "pos": [4, 0.3, 12]}, {"id": "base:cone", "pos": [20, 0.3, 12]},
    ],
}
save("school", school)
