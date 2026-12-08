"""Writes the Wend ferry (the PC's item 242; walaby, 2026-12-07 21:03: "yards station is so close to the
water it should also be a port, maybe for a ferry?"):

  mods/base/ferries/wend_ferry.json     the route, for the Mac's ferry (item 243) to read: its stops, each
                                        stop's berth (where the ferry lies, which way it points, the deck's
                                        height), and the run between them down the middle of the Wend, kept
                                        clear of the houseboat's mooring. mods/base/ferries/README.md has
                                        every key.
  mods/base/blocks/ferry_<stop>.tscn    a block for each landing: the stage the ferry lies against, the walk
                                        from the bank out to it, a waiting shelter, a timetable board, the
                                        sign at the way in. Its models are art/ferry_landing.py's (python
                                        art/build.py ferry_landing); the numbers below match its capitals.

The landings stand on squares of open water listed in the map's "cells" (tools/make_region.py,
HAND_CELLS: run that after changing a square here). Everything in a landing hangs from one node with
core/blocks/stand_at.gd at the sea's level (0), so the decks are at their own height over the water
whatever the river bed does; the node has "pad" false, so the city levels no ground under it.

Where each landing is was measured from the game's own ground (tools/ferry_probe.gd, 2026-12-08):
  Yards       the Wend's east bank by the station: the water's edge at x -815, the river bed 2.5 m down at
              -900 and 4 m at -950; the bank is level with the rails (2.0) from -783 east. The walk runs
              west along z -266 from x -783, just north of the west platform's north ramp (its foot at z -256).
  the Meet    the west bank opposite the Meet Pumps, where the old ferry crossed (lore: "a ferry and an
              inn"): the edge at x -910, 3 m deep at -875, the bank 2.1 at -950.
  Coldacre    the east bank 60 m below (south of, downstream of) the ring's bridge, which crosses the
              river slantwise from (-2290, -2582) to (-2185, -2666), the landing of Coldacre, "the ferry village
              on the Wend", along z -2560: the edge at x -2190, 3.4 m deep at -2230, the bank 2.4 at -2160.
tools/ferry.gd (`--ferry`, the sweep's `ferry`) checks all of it in the game: depth along the run, the
bridges' undersides over it, the houseboat kept clear, every deck solid at its height, the walk level
with the bank, and a way on foot from Yards' platform to the stage.

Run:  python tools/make_ferry.py
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
OUT = os.path.join(ROOT, "mods", "base", "ferries", "wend_ferry.json")
BLOCKS = os.path.join(ROOT, "mods", "base", "blocks")

STAGE_W, STAGE_L, WALK_L, WALK_W = 8.0, 24.0, 10.0, 3.0       # art/ferry_landing.py
DECK = 2.1                       # the decks' top over the water (0): the banks at the walks' ends are 2.0 to 2.1
BERTH_OUT = 3.0                  # the ferry's middle line lies this far out from the stage's berth edge
HALF_WIDTH = 6.0                 # the run is to be deep this far each side of its middle
LEAST_DEPTH = 1.5                # metres of water everywhere on the run and at every berth (a river launch draws about 1 m; 20 of 3,180 places measured are 1.7 to 2.0)
DECK_THICK = 0.6                 # a way's deck (core/ways.gd DECK_THICK): a bridge's underside is its top less this
HOUSEBOAT_CLEAR = 20.0           # the run keeps this far from the moored houseboat (its berth for a motorboat is 4 m off it)

# Each landing: its square (the map's "cells"), the stage's berth edge's middle (x, z), which way is out to
# the water (-1: west, +1: east), how many lengths of walk, the sign's place beside the walk's land end and
# which way its face looks, and its title. The run's places between the stops are the Wend's own middle
# line (the map's river "main"), with these changes.
LANDINGS = [
    {"name": "coldacre", "title": "Coldacre", "cell": [-22, -26], "edge": [-2232.0, -2560.0], "out": -1, "walks": 6,
     "sign": [-2165.0, -2557.0], "sign_faces": "+z",
     "story": "Below the ring's bridge, on the east bank: the landing of Coldacre, the ferry village, whose green is half a kilometre up the lane."},
    {"name": "yards", "title": "Yards", "cell": [-9, -3], "edge": [-911.0, -266.0], "out": -1, "walks": 12,
     "sign": [-785.5, -262.5], "sign_faces": "+z",
     "story": "On the Wend's low bank beside Yards station: down the platform's north ramp and out along the walk."},
    {"name": "meet", "title": "The Meet", "cell": [-9, 10], "edge": [-875.0, 1000.0], "out": 1, "walks": 7,
     "sign": [-950.0, 997.0], "sign_faces": "-z",
     "story": "On the west bank opposite the Meet Pumps, where the old ferry crossed before there was a city."},
]
# The run: from Coldacre's berth to the Meet's, through Yards'. Between them, the river's middle (its run's
# places with these numbers, inclusive), and a few places of our own to come into each berth square, round
# the houseboat moored at (-1016.5, -238.7) (tools/make_region.py, the homes).
LEGS = [
    # Coldacre -> Yards. Above Yards the Wend runs west of a levee's island (x -1000 to -900, z -380 to -310, up to 5 m:
    # tools/ferry_probe.gd), its east arm the canal's mouth, 1 m deep: so down the west arm and east across the pool to the
    # berth along z -266, 27 m south of the houseboat.
    {"river": [86, 107], "then": [[-1045.0, -300.0], [-1035.0, -266.0]]},
    {"before": [[-945.0, -235.0], [-950.0, -150.0]], "river": [110, 118], "then": [[-840.0, 985.0]]},  # Yards -> the Meet
]


def rot(theta_deg):
    c, s = math.cos(math.radians(theta_deg)), math.sin(math.radians(theta_deg))
    return [c, 0.0, s, 0.0, 1.0, 0.0, -s, 0.0, c]       # Godot's Transform3D rows: R(theta) about y


def xf(theta, x, y, z):
    return "Transform3D(%s, %.3f, %.3f, %.3f)" % (", ".join("%.6g" % v for v in rot(theta)), x, y, z)


FACE = {"-z": 0.0, "+z": 180.0, "-x": 90.0, "+x": -90.0}       # a model whose face looks to -z, turned to look this way
LABEL = {"+z": 0.0, "-z": 180.0, "-x": -90.0, "+x": 90.0}      # a Label3D (readable from its +z) turned to be read from this side


def landing_parts(L):
    """The landing's pieces in world coordinates: (name, model or None, theta, x, y, z)."""
    ex, ez = L["edge"]
    o = L["out"]                       # -1: the berth is to the west of the stage, the deck runs east
    turn = 0.0 if o == -1 else 180.0
    d = -o                             # the way from the berth edge in towards the land
    parts = [("Stage", "ferry_stage", turn, ex, DECK, ez)]
    back = ex + d * STAGE_W
    for k in range(L["walks"]):
        parts.append(("Walk%d" % (k + 1), "ferry_walk", turn, back + d * WALK_L * k, DECK, ez))
    parts.append(("Shelter", "ferry_shelter", turn, ex + d * 4.6, DECK, ez + 7.0))
    parts.append(("Board", "ferry_board", 90.0 if o == -1 else -90.0, ex + d * 5.2, DECK, ez - 7.0))
    sx, sz = L["sign"]
    parts.append(("Sign", "ferry_sign", FACE[L["sign_faces"]], sx, DECK - 0.4, sz))     # its post sunk a little into the bank
    return parts


def land_end(L):
    ex, ez = L["edge"]
    d = -L["out"]
    return [ex + d * (STAGE_W + WALK_L * L["walks"]), ez]


def label_node(name, parent, faces, x, y, z, text, size):
    return ('[node name="%s" type="Label3D" parent="%s"]\ntransform = %s\npixel_size = %.4f\nshaded = true\ndouble_sided = false\n'
            'modulate = Color(0.95, 0.95, 0.9, 1)\noutline_size = 0\nfont_size = 32\ntext = "%s"\n\n'
            % (name, parent, xf(LABEL[faces], x, y, z), size, text.replace('"', '\\"').replace("\n", "\\n")))


def write_block(L, stops):
    cx, cz = L["cell"][0] * 100.0, L["cell"][1] * 100.0
    models = ["ferry_stage", "ferry_walk", "ferry_shelter", "ferry_board", "ferry_sign"]
    out = ['[gd_scene load_steps=%d format=3]\n\n' % (len(models) + 3),
           '[ext_resource type="Script" path="res://core/blocks/block.gd" id="block"]\n',
           '[ext_resource type="Script" path="res://core/blocks/stand_at.gd" id="stand_at"]\n']
    for mname in models:
        out.append('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]\n' % (mname, mname))
    out.append('\n[node name="ferry_%s" type="Node3D"]\nscript = ExtResource("block")\ntitle = "%s Ferry Landing"\n'
               'ground_color = Color(0.372549, 0.431373, 0.282353, 1)\nmore = {"roads": false, "pavement_ring": false, "nav": false}\n'
               'metadata/about = "Written by tools/make_ferry.py (item 242): do not edit by hand. The Wend ferry\'s landing at %s; '
               'the route is mods/base/ferries/wend_ferry.json."\n\n' % (L["name"], L["title"], L["title"]))
    out.append('[node name="Landing" type="Node3D" parent="."]\nscript = ExtResource("stand_at")\nmetadata/pad = false\n'
               'metadata/about = "At the sea\'s level (0): every deck is at its own height over the water, whatever the bed does."\n\n')
    for name, model, theta, x, y, z in landing_parts(L):
        out.append('[node name="%s" parent="Landing" instance=ExtResource("%s")]\ntransform = %s\n\n' % (name, model, xf(theta, x - cx, y, z - cz)))
    # The words: on the sign under its plate, and over the timetable board.
    sx, sz = L["sign"]
    f = L["sign_faces"]
    fv = {"-z": (0, -1), "+z": (0, 1), "-x": (-1, 0), "+x": (1, 0)}[f]
    out.append(label_node("SignWords", "Landing", f, sx - cx + fv[0] * 0.1, DECK + 1.75, sz - cz + fv[1] * 0.1,
                          "WEND FERRY\n%s" % " - ".join(s["title"] for s in stops), 0.006))
    bf = "-x" if L["out"] == -1 else "+x"
    bv = (-1, 0) if L["out"] == -1 else (1, 0)
    ex, ez = L["edge"]
    d = -L["out"]
    bx, bz = ex + d * 5.2, ez - 7.0
    out.append(label_node("BoardWords", "Landing", bf, bx - cx + bv[0] * 0.04, DECK + 2.42, bz - cz + bv[1] * 0.04,
                          "WEND FERRY  -  %s\n%s" % (L["title"].upper(), "  >  ".join(s["title"] for s in stops)), 0.004))
    path = os.path.join(BLOCKS, "ferry_%s.tscn" % L["name"])
    open(path, "w", encoding="utf-8", newline="\n").write("".join(out))
    return path


def main():
    m = json.load(open(MAP, encoding="utf-8"))
    river = next(r for r in m["rivers"] if r["name"] == "main")["run"]
    stops, run = [], []
    for i, L in enumerate(LANDINGS):
        ex, ez = L["edge"]
        o = L["out"]
        berth = [ex + o * BERTH_OUT, ez]
        if i > 0:
            leg = LEGS[i - 1]
            for p in leg.get("before", []):
                run.append([p[0], p[1]])
            a, b = leg["river"]
            for p in river[a:b + 1]:
                run.append([round(p[0], 1), round(p[1], 1)])
            for p in leg.get("then", []):
                run.append([p[0], p[1]])
        stops.append({
            "name": L["name"], "title": L["title"], "block": "base:ferry_%s" % L["name"], "cell": L["cell"],
            "at": len(run), "berth": berth, "heading": 180.0, "along": [0.0, 1.0], "out": [float(o), 0.0],
            "edge": [ex, ez], "deck_y": DECK, "stage": [STAGE_W, STAGE_L], "land": land_end(L),
            "story": L["story"],
        })
        run.append(berth)
    home = next(h for h in m["homes"] if h.get("vehicle") == "base:houseboat")
    route = {
        "_about": "The Wend ferry's route (the PC's item 242, written by tools/make_ferry.py: do not edit by hand). For the Mac's "
                  "ferry (item 243). Metres, the map's own x and z; heights over the water (0). README.md in this folder has every key.",
        "name": "wend_ferry", "title": "The Wend Ferry", "kind": "ferry", "map": "base:region", "water_level": 0.0,
        "least_depth": LEAST_DEPTH, "half_width": HALF_WIDTH, "least_clear": None, "keep_clear": [
            {"what": "the houseboat's mooring", "home": home["id"], "at": home["at"], "reach": HOUSEBOAT_CLEAR}],
        "stops": stops, "run": run, "bridges": [],
    }
    # The bridges over the run: every way with heights crossing it, and its underside there.
    for w in m["ways"]:
        wr = w["run"]
        for i in range(len(wr) - 1):
            for j in range(len(run) - 1):
                hit = cross(run[j], run[j + 1], wr[i], wr[i + 1])
                if hit is None:
                    continue
                t, u = hit
                if len(wr[i]) < 3 or len(wr[i + 1]) < 3:
                    route["bridges"].append({"way": w["name"], "at": None, "under": None, "_fault": "crosses the water on the land"})
                    continue
                y = wr[i][2] + (wr[i + 1][2] - wr[i][2]) * u
                route["bridges"].append({"way": w["name"], "at": [round(wr[i][0] + (wr[i + 1][0] - wr[i][0]) * u, 1),
                                                                   round(wr[i][1] + (wr[i + 1][1] - wr[i][1]) * u, 1)],
                                         "under": round(y - DECK_THICK, 2)})
    unders = [b["under"] for b in route["bridges"] if b["under"] is not None]
    route["least_clear"] = min(unders) if unders else None
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(route, open(OUT, "w", encoding="utf-8", newline="\n"), indent=1)
    print("wend_ferry.json: %d stops, %d places, %.0f m, %d bridges (least underside %s m)" % (
        len(stops), len(run), sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(run, run[1:])),
        len(route["bridges"]), route["least_clear"]))
    for L in LANDINGS:
        print("wrote", os.path.relpath(write_block(L, stops), ROOT).replace("\\", "/"))


def cross(a, b, c, e):
    d1 = (b[0] - a[0], b[1] - a[1])
    d2 = (e[0] - c[0], e[1] - c[1])
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if abs(den) < 1e-9:
        return None
    t = ((c[0] - a[0]) * d2[1] - (c[1] - a[1]) * d2[0]) / den
    u = ((c[0] - a[0]) * d1[1] - (c[1] - a[1]) * d1[0]) / den
    return (t, u) if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0 else None


main()
