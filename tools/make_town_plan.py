#!/usr/bin/env python3
"""A town's engineering plan, drawn to scale from the map itself (walaby, 2026-12-14: "im not good with
sketches, thats why I started talking to you about an actual like engineering plan").

    python tools/make_town_plan.py damhead      writes art/map/plan_damhead.svg

The drawing has two layers. EXISTING is read from mods/base/maps/region.json every time: the water, the
roads, the blocks standing today, the earthworks, the spawn. PROPOSED is written below, in this file, as
data: the zones and roads the town's plan (docs/towns/<town>.md) asks for, each with a number that the
plan's text refers to. Nothing here changes the game: the map is built from tools/make_region.py, and a
proposal reaches it only after walaby signs the plan off.

x is east, z is south (as in the map: a way's point is [x, z] or, on a bridge or ramp, [x, z, height]; a square
is centred on its coordinates); the drawing has north up, a scale bar and a 100 m grid.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# One entry a town. "box": west, north, east, south in metres (z grows to the south). "proposed": the plan's
# numbered items: {"n", "what", "kind", ...shape}. Shapes: "rect": [x0, z0, x1, z1]; "circle": [x, z, r];
# "line": [[x, z], ...]; "poly": [[x, z], ...] (a closed area); "circles", "polys": several of a kind;
# "decor": "subdivision" draws streets and ponds inside its rect, as an illustration. Kinds colour them: civic, retail, homes, lake, park, road, trail.
# Damhead's lake: a dammed creek valley, long and winding, with fingers up its side valleys (walaby, 2026-12-14:
# Geist, not a round pond). Each arm is a centre line and a width in metres; the dam stays where it is.
DAMHEAD_LAKE = [
    {"w": 320, "run": [[6400, -5500], [6300, -5720], [6420, -5940], [6760, -6060], [7080, -5960], [7380, -6040],
                       [7540, -6240], [7640, -6500], [7820, -6760], [7900, -6900]]},
    {"w": 170, "run": [[6300, -5720], [6050, -5640], [5800, -5700], [5550, -5620]]},       # west finger
    {"w": 150, "run": [[6420, -5940], [6380, -6200], [6460, -6420], [6400, -6650]]},       # north finger
    {"w": 140, "run": [[7080, -5960], [7120, -5760], [7060, -5600]]},                      # south cove, toward the centre
    {"w": 130, "run": [[7540, -6240], [7300, -6380], [7100, -6560]]},                      # north-west finger
    {"w": 110, "run": [[6760, -6060], [6820, -6300], [6760, -6480]]},                      # a small cove
]

# The whole area round Damhead (walaby, 2026-12-14, with his picture of it). Damhead and the Foothills are his
# 2026-12-12 town extents, exactly (tools/map_sections.json, "town_extents", "damhead": its two boxes of squares,
# the eastern one Damhead's own, the western the Foothills); the High estates' oval is read off his picture.
AREA = {
    "title": "The Damhead area, draft 4 (not signed off): three districts round the reservoir",
    "box": [800, -8800, 10300, -2700],
    "scale": 0.15,
    "lake": None,
    "auto_roundabouts": True,
    "districts": [
        {"name": "Damhead", "rect": [7500, -8100, 10000, -3000], "what": "The county seat: the city centre on the rail-trail, "
         "the marina, neighbourhoods in every mile square, shopping and offices on the mile roads"},
        {"name": "Foothills", "rect": [4100, -5400, 8500, -2900], "what": "Between the city and the lake, below the dam: "
         "older subdivisions, the golf course and country club, schools and a sports park"},
        {"name": "High estates", "ellipse": [5000, -6750, 4200, 1900], "what": "The hills round the lake: big lots and "
         "estates on winding lanes, horse farms, a private club; few through roads"},
    ],
    "proposed": [],
}
TOWNS = {
    "damhead_area": AREA,
    "oxgate_move": {
        "title": "Oxgate in the south-west corner (walaby agreed the move, 2026-12-14; the town's own plan is still to redraw)",
        "box": [-10000, -4200, 4200, 10400],
        "scale": 0.062,
        "lake": None,
        "plain": True,
        "proposed": [
            {"n": 1, "kind": "dark", "what": "Oxgate's site in draft 5, given up: its north edge 2.2 km from the capital's ring",
             "rect": [-1060, 5650, 3150, 9950], "hollow": True},
            {"n": 2, "kind": "dark", "what": "The river's present course south of the capital, given up (nothing is built on it)",
             "line": [[-1000, 3900], [-1148, 5215], [-1392, 6869], [-1665, 8519], [-2000, 10400]], "label_at": [-1500, 9300]},
            {"n": 3, "kind": "lake", "what": "The river's new course, 180 m wide: it leaves the capital as now, bends west across the "
                                            "country, round the north of Oxgate, then south along its west side and off the map",
             "line": [[-1000, 3900], [-1700, 4700], [-3000, 5150], [-4800, 5300], [-6600, 5150], [-7700, 5150], [-8130, 5400], [-8230, 5800],
                      [-8230, 9950], [-8300, 10400]], "band": 180, "label_at": [-4800, 5300]},
            {"n": 4, "kind": "homes", "what": "Oxgate, draft 5's town moved 6.4 km west on the same mile roads: houses from the river to "
                                             "the highway, and the east side straight across it; farmland from the town to the map's edge",
             "rects": [[-8030, 5650, -6500, 9950], [-6400, 5650, -3250, 9950]]},
            {"n": 5, "kind": "civic", "what": "Downtown on the river's east bank, where the national road (a mile road already there) "
                                             "crosses it",
             "rect": [-8030, 7650, -7250, 8250]},
            {"n": 6, "kind": "farm", "what": "The two Beepis works, on the river and the rail north and south of downtown",
             "rects": [[-8030, 7050, -7290, 7520], [-8030, 8330, -7500, 8750]]},
            {"n": 7, "kind": "road", "what": "The highway: the mile road already there (col_-4_2), which has its own exit on the east-west "
                                            "interstate, made four lanes. Free-flowing from the exit to the town's edge, then signals "
                                            "and the strip through town, crossing the national road by downtown",
             "line": [[-6450, 465], [-6450, 10400]], "band": 60, "label_at": [-6450, 3000]},
            {"n": 8, "kind": "road", "what": "The national road east to the capital's interstate: the mile road, its 3.2 km gap filled",
             "line": [[-3250, 7950], [342, 7950]], "label_at": [-1500, 7950]},
            {"n": 9, "kind": "rail", "what": "The first railroad: out of the capital, on a diagonal through town, off the map to the south",
             "line": [[-2300, 2600], [-4350, 5000], [-6000, 6300], [-6450, 6700], [-6600, 7050], [-7250, 7450], [-7358, 7950], [-7450, 8300], [-7650, 8800],
                      [-7900, 10400]], "label_at": [-4500, 5000]},
            {"n": 10, "kind": "rail", "what": "The second railroad, east to west, crossing the first at the station",
             "line": [[-10000, 7250], [-8500, 7450], [-7270, 7540], [-6450, 7450], [-3250, 7300], [342, 7200]], "label_at": [-4700, 7350]},
            {"n": 11, "kind": "farm", "what": "The old village already on the map (the grocer, the sale yard): the north side's oldest corner",
             "rect": [-7050, 6550, -6650, 6950]},
            {"n": 12, "kind": "farm", "what": "The west bank: bottomland behind a levee, the village where the bridge lands",
             "rect": [-9150, 7700, -8450, 8250]},
            {"n": 13, "kind": "retail", "what": "Room left where Oxgate stood: a university town on the prairie beside the capital (walaby's "
                                               "idea, not planned)",
             "rect": [-1500, 6400, 150, 8300], "hollow": True},
        ],
        "notes": [[-900, 300, "the capital"], [-350, 4700, "2.2 km of fields today"], [-4300, 4550, "3.1 km to its nearest corner"],
                  [-9900, 9300, "downtown 7.5 km from the ring"], [-9900, 9650, "(4.6 km today)"], [-900, 5450, "today's site"]],
    },
    "oxgate": {
        "title": "Oxgate in the south-west corner, draft 6 (placement agreed by walaby, 2026-12-14): the town in the river's bend, the highway its strip",
        "box": [-10000, 4950, -2400, 10400],
        "scale": 0.19,
        "lake": None,
        "new_river": {"w": 180, "run": [[-2400, 4942], [-3000, 5150], [-4800, 5300], [-6600, 5150], [-7700, 5150], [-8130, 5400], [-8230, 5800], [-8230, 9950], [-8300, 10400]]},
        "proposed": [
            {"n": 1, "kind": "lake", "what": "The river on its new course, 180 m wide: in from the north-east, round the town's north side, "
                                            "then south along its west side and off the map",
             "at": [-8230, 6900]},
            {"n": 2, "kind": "homes", "what": "The body of the town: one unbroken grid of single-family houses from Water Street to the "
                                             "highway, the oldest porch houses nearest downtown, small workers' bungalows to the north, a "
                                             "corner bar and a church every few blocks. Every block not marked otherwise is houses",
             "rect": [-8030, 5650, -6500, 9950], "decor": "grid"},
            {"n": 3, "kind": "homes", "what": "The river flats, south-west: the poorest houses, on the low ground between the first "
                                             "railroad and Water Street",
             "poly": [[-8030, 8760], [-7655, 8760], [-7850, 9950], [-8030, 9950]]},
            {"n": 4, "kind": "homes", "what": "The east side, across the highway, the newer half of town: rows of single-family houses on a "
                                             "plain grid, out to the next mile road",
             "rect": [-6400, 5650, -3250, 9950], "decor": "grid"},
            {"n": 5, "kind": "works", "what": "By the highway bridge at the town's north door: warehouses, a truck stop, self-storage, a "
                                             "lumber yard, a scrapyard",
             "rects": [[-6750, 5300, -6500, 5630], [-6400, 5300, -6150, 5630]]},
            {"n": 6, "kind": "civic", "what": "1816 · Downtown: the first street grid, from Water Street on the bank to the first railroad; "
                                              "the courthouse on its green; brick blocks of shops with flats above, their doors on the "
                                              "green, and one block in four now a parking lot, kept to the back streets",
             "rect": [-8030, 7650, -7250, 8250], "decor": "grid", "greens": [[-7650, 7950]]},
            {"n": 7, "kind": "park", "what": "The riverside park, between the water and Water Street: a levee walk the length of downtown, "
                                            "a bandshell, a boat ramp",
             "rect": [-8115, 7600, -8065, 8300]},
            {"n": 8, "kind": "road", "what": "1830s · The national road (the mile road already there): over the river on the old bridge, "
                                            "through downtown as the main street, straight across the highway, and east to the capital",
             "line": [[-9650, 7950], [-8230, 7950], [-6450, 7950], [-2400, 7950]], "wide": True,
             "label_at": [-9450, 7950]},
            {"n": 9, "kind": "trail", "what": "1849 · The canal, filled in long ago: its line along the bank is a trail from the north side "
                                             "into the riverside park, a dry dock's site marked",
             "line": [[-8100, 7600], [-8100, 5800]]},
            {"n": 10, "kind": "farm", "what": "BEEPIS, the cereal works: the town's giant, from Water Street to the railroad just north of "
                                             "downtown; long brick mills, a water tower with the company's name, a smokestack seen from "
                                             "everywhere. A public street runs through it (36): a church, a car lot, a hydrant, the "
                                             "skyline behind",
             "rect": [-8030, 7050, -7290, 7520]},
            {"n": 11, "kind": "dark", "what": "The old mill wing of the Beepis works, dark since the layoffs: broken panes, a faded sign",
             "rect": [-8030, 7050, -7290, 7230]},
            {"n": 12, "kind": "farm", "what": "BEEPIS, the glass and bottling works south of downtown, between Water Street and the first "
                                             "railroad: furnaces, a bottling hall, a warehouse of empty bottles, sidings, the trucks' "
                                             "gate on the south",
             "poly": [[-8030, 8330], [-7500, 8330], [-7670, 8750], [-8030, 8750]]},
            {"n": 13, "kind": "civic", "what": "Beepis's head offices on the main street by the green, its free museum and factory tour",
             "rect": [-7541, 7903, -7499, 7938]},
            {"n": 14, "kind": "rail", "what": "1850s · The first railroad: from the capital over the river on its own bridge, on a diagonal "
                                             "through the east side and across the highway, round the old village, then through downtown "
                                             "at street level: a train stops traffic at every red tick",
             "line": [[-4350, 5000], [-6000, 6300], [-6450, 6700], [-6600, 7050], [-7250, 7450], [-7270, 7540], [-7300, 7700],
                      [-7358, 7950], [-7450, 8300], [-7650, 8800], [-7900, 10400]], "label_at": [-5500, 5870]},
            {"n": 15, "kind": "rail", "what": "The second railroad, east to west over its own river bridge, between the works and downtown; "
                                             "the two lines cross on the flat at the station",
             "line": [[-10000, 7250], [-8500, 7450], [-8230, 7500], [-7780, 7540], [-7270, 7540], [-6700, 7500], [-6450, 7460],
                      [-4850, 7294], [-3250, 7169], [-2400, 7100]], "label_at": [-9300, 7340]},
            {"n": 16, "kind": "rail", "what": "The union station where the two lines cross, and the rail yards",
             "circles": [[-7270, 7540, 30]], "rect": [-7050, 7150, -6550, 7480]},
            {"n": 17, "kind": "road", "what": "The subway: Mill Street (36) dips under the second railroad here, so no train on it cuts the "
                                             "north side off from downtown",
             "circles": [[-7450, 7540, 22]]},
            {"n": 18, "kind": "farm", "what": "The Beepis grain elevator, on the highway and the railroad at the north of the east side: "
                                             "trucks turn in off the highway, stop at a small sampling booth, then the scale, unload "
                                             "under cover and leave by their own way; the staff walk in from the street behind",
             "rect": [-6390, 6090, -6150, 6320]},
            {"n": 19, "kind": "civic", "what": "1870 · The university, between downtown and the highway: brick halls, short streets, walks "
                                              "under old trees",
             "rect": [-7250, 7560, -6750, 7850]},
            {"n": 20, "kind": "retail", "what": "1900s · The second shopping corner, a ring of small shops beside the old village, where the "
                                               "grid's streets and a diagonal from the station meet, from the streetcar days",
             "circles": [[-7120, 6480, 45]]},
            {"n": 21, "kind": "homes", "what": "The Victorian quarter: the old money's big brick and frame houses with turrets and deep "
                                             "porches on brick streets, half of them flats and student rentals now",
             "rect": [-7241, 7962, -6959, 8341]},
            {"n": 22, "kind": "retail", "what": "Postwar · The strip, on the highway through town: tall signs and uneven forecourts on both "
                                               "sides, apartments behind; and the mall at the crossroads",
             "rects": [[-6530, 6800, -6370, 7800], [-6530, 8100, -6370, 9300], [-6341, 8059, -5959, 8441]]},
            {"n": 23, "kind": "dark", "what": "The old coke works' site by the tracks, cleared and fenced, waiting",
             "rect": [-7440, 8359, -7259, 8641]},
            {"n": 24, "kind": "civic", "what": "The downtown arena, Beepis's name over the door",
             "rect": [-7350, 8062, -7262, 8138]},
            {"n": 25, "kind": "park", "what": "Parks: one in every neighbourhood (a ballfield, a playground, a shelter house), and the big "
                                             "city park on the east side with its pond; none of them across a mile road",
             "rects": [[-7300, 6200, -7160, 6330], [-7100, 8900, -6940, 9050], [-5350, 7000, -5150, 7150], [-4250, 7000, -4050, 7150],
                       [-5350, 8650, -5150, 8800], [-4250, 8650, -4050, 8800], [-4780, 7400, -4380, 7800], [-7400, 5800, -7260, 5930],
                       [-7000, 9300, -6860, 9430], [-3650, 6130, -3450, 6280], [-3650, 9300, -3450, 9450], [-5220, 5850, -5040, 6000]]},
            {"n": 26, "kind": "civic", "what": "Schools, one beside each neighbourhood park, a footpath through to each from the streets "
                                             "behind",
             "rects": [[-7140, 6200, -7070, 6330], [-6920, 8900, -6820, 9050], [-5130, 7000, -5000, 7150], [-4430, 7000, -4270, 7150],
                       [-5130, 8650, -5000, 8800], [-4430, 8650, -4270, 8800], [-7240, 5800, -7140, 5930], [-6840, 9300, -6740, 9430],
                       [-3800, 6130, -3670, 6280], [-3800, 9300, -3670, 9450], [-5020, 5850, -4900, 6000]]},
            {"n": 27, "kind": "civic", "what": "The hospital, at the crossroads on the east side, its emergency entrance off the cross street "
                                             "behind it, clear of the shops' queue; medical offices round it, Beepis's name on one wing",
             "rect": [-6341, 7659, -6059, 7841]},
            {"n": 28, "kind": "retail", "what": "The main drag, the national road east of the highway: the busiest businesses at the "
                                               "crossroads and at each mile road (gas, fast food, a hotel, car dealers), quieter stretches "
                                               "between (a bank, a grocery, a corner shop), the houses a block behind",
             "rect": [-5930, 7880, -3250, 8020]},
            {"n": 29, "kind": "road", "what": "The crossroads: the highway and the national road meet at signals, the busiest corner in town",
             "circles": [[-6450, 7950, 45]]},
            {"n": 30, "kind": "farm", "what": "The west bank: bottomland fields behind a levee, a small village where the bridge lands, "
                                             "farmland beyond it to the map's edge",
             "rect": [-9150, 7700, -8450, 8250]},
            {"n": 31, "kind": "park", "what": "The old cemetery on the road out of town",
             "rect": [-4250, 8040, -3800, 8350]},
            {"n": 32, "kind": "farm", "what": "The county fairgrounds, on the highway at the south edge: a grandstand, a dirt track, "
                                             "livestock barns",
             "rect": [-6400, 9980, -5950, 10380]},
            {"n": 33, "kind": "civic", "what": "The second college, small and technical, out the national road past the last houses",
             "rect": [-3150, 7620, -2600, 7900]},
            {"n": 34, "kind": "farm", "what": "Farmsteads on the county roads beyond the town: a house, a barn and a machine shed every "
                                             "half mile, the fields between",
             "circles": [[-9650, 6900, 18], [-9650, 8700, 18], [-8900, 6350, 18], [-2800, 6350, 18], [-2800, 9550, 18], [-8900, 9550, 18]]},
            {"n": 35, "kind": "road", "what": "Water Street and the viaduct: the mile road already on the bank runs the length of the "
                                             "town, and from its south end a street goes east over the first railroad on a viaduct to "
                                             "the highway. With a train stopped across Main, this is the way from the west bank and "
                                             "downtown to the hospital",
             "line": [[-8050, 5650], [-8050, 8750], [-6480, 8750]], "label_at": [-7000, 8750]},
            {"n": 36, "kind": "road", "what": "Mill Street: the public street through the Beepis works from the north side to downtown, "
                                             "under the second railroad by the subway (17)",
             "line": [[-7450, 7020], [-7450, 8150]], "label_at": [-7450, 7300]},
            {"n": 37, "kind": "civic", "what": "Three fire houses, one in each part of town the railroads divide (downtown, the university "
                                             "side, the east side north of the tracks), so no stopped train stands between an engine "
                                             "and a fire",
             "rects": [[-6741, 7808, -6700, 7841], [-7710, 8120, -7640, 8190], [-5000, 6500, -4920, 6580]]},
            {"n": 38, "kind": "rail", "what": "Bridges: the national road's and the second railroad's over the river; the highway's, "
                                             "Water Street's, the next mile road's and the first railroad's over its northern reach; Bottom "
                                             "Road's over its western; the viaduct's span and the students' footbridge over the first railroad",
             "circles": [[-8230, 7950, 16], [-8230, 7500, 16], [-6450, 5162, 16], [-8050, 5354, 16], [-4850, 5296, 16],
                         [-4721, 5293, 16], [-7630, 8750, 16], [-8230, 9550, 16], [-7290, 7650, 10]]},
            {"n": 39, "kind": "farm", "what": "The old village already on the map (the grocer, the sale yard, the paddocks): the market "
                                             "the north side grew round",
             "rect": [-7050, 6550, -6650, 6950], "hollow": True},
            {"n": 40, "kind": "road", "what": "The highway: the mile road with its own exit on the east-west interstate, made four lanes; "
                                             "free-flowing down to the bridge at the town's north door, then signals through town",
             "line": [[-6450, 4950], [-6450, 10400]], "band": 40, "label_at": [-6450, 5450]},
            {"n": 41, "kind": "civic", "what": "The town's services (each in its district's detail drawing): the police station downtown, "
                                              "a block from the green; the flats' grocery and laundromat on Bottom Road; the town's "
                                              "water tower by the mall; the power substation at the viaduct's foot",
             "rects": [[-7541, 8059, -7459, 8141], [-7941, 9503, -7859, 9541], [-6005, 8395, -5965, 8435], [-7430, 8690, -7370, 8741]]},
            {"n": 42, "kind": "dark", "what": "The town dump, on the bottomland across the river, reached by Bottom Road's bridge: gulls, "
                                             "a bulldozer, a man in a hut who weighs the loads",
             "rect": [-8700, 9250, -8520, 9420]},
        ],
        "marks": [[-7358, 7950], [-7767.2, 9550], [-7311.6, 7750], [-7708.3, 7540], [-6450, 6700], [-6056, 6350], [-6450, 7460], [-4850, 7294], [-3250, 7169], [-8050, 7516], [-4850, 5394]],
    },
    "damhead_centre": {
        "title": "Damhead centre, draft 4 (not signed off): three downtowns on the trail, drawn round the 8:30 walk",
        "box": [7250, -6250, 8750, -4550],
        "scale": 0.6,
        "lake": None,
        "proposed": [
            {"n": 1, "kind": "civic", "what": "City Centre: the performing arts hall, a fountain plaza with an oversized outdoor screen and "
                                              "lawn seating, luxury flats over underground parking, the municipal offices",
             "rect": [7700, -5130, 7940, -4900]},
            {"n": 2, "kind": "retail", "what": "Upper Street: the courthouse on its green, limestone shops, galleries, the bakery, "
                                              "the ice cream shop, the church; front doors on the green, garages from the side",
             "rect": [7700, -5400, 7940, -5150]},
            {"n": 3, "kind": "park", "what": "The courthouse green and its concert lawn", "rect": [7800, -5300, 7880, -5220]},
            {"n": 4, "kind": "retail", "what": "Midtown: converted industrial buildings along the trail, breweries, expensive "
                                              "apartments, public art, outdoor dining",
             "rect": [7640, -5780, 7900, -5420]},
            {"n": 5, "kind": "trail", "what": "The rail-trail from the farmland through all three downtowns to the marina, "
                                             "a waiting place at every road crossing (red ticks)",
             "line": [[7850, -4550], [7850, -5420], [7760, -5700], [7600, -5900], [7560, -5960]]},
            {"n": 6, "kind": "lake", "what": "The marina, the lakeside restaurant, the public beach and the sunset overlook, "
                                            "facing west across the water",
             "rect": [7400, -6150, 7650, -5900]},
            {"n": 7, "kind": "civic", "what": "Civic campus: schools, a library and athletic fields on a landscaped median road, "
                                             "a roundabout at each end and a raised crossing between",
             "rect": [8050, -5700, 8550, -5420]},
            {"n": 8, "kind": "road", "what": "The campus's paired roundabouts, and the mile-road roundabouts",
             "circles": [[8030, -5560, 16], [8570, -5560, 16], [7950, -4850, 22], [7950, -6450, 22]]},
            {"n": 9, "kind": "retail", "what": "Lifestyle shopping centre on the mile road, with a parallel access street in front "
                                              "for its shops and parking; one shared turn-in",
             "rect": [8000, -5040, 8500, -4890]},
            {"n": 10, "kind": "road", "what": "The parallel access street (a design to reuse across the map)",
             "line": [[8000, -4880], [8500, -4880]]},
            {"n": 11, "kind": "farm", "what": "A cornfield straight across the road from the shopping centre",
             "rect": [8000, -4820, 8500, -4600]},
            {"n": 12, "kind": "farm", "what": "The old farmhouse kept among the new houses, its tree line on the old property line",
             "rect": [8150, -6050, 8230, -5970]},
            {"n": 13, "kind": "farm", "what": "A surviving barn beside a medical office complex", "rect": [8580, -5200, 8700, -5100]},
            {"n": 14, "kind": "walk", "what": "The 8:30 walk, about 1.1 km, 14 minutes: from a flat in the City Centre, past the "
                                             "concert on the green, ice cream on Upper Street, up the trail through Midtown, "
                                             "to the overlook at sunset",
             "line": [[7760, -5000], [7840, -5130], [7840, -5220], [7880, -5260], [7860, -5330], [7850, -5420],
                      [7760, -5700], [7600, -5900], [7520, -6000]]},
            {"n": 15, "kind": "rail", "what": "The Lake Line from the city, in a cutting from the edge of the City Centre to past the "
                                             "campus: under every street and the green (covered there), open between; so no road, "
                                             "path or person crosses it at track level, and paths cross it on flat bridges",
             "line": [[7300, -4550], [7600, -4900], [7760, -5100], [7900, -5280], [8010, -5330], [8010, -5545], [8100, -5560], [8750, -5560]],
             "cutting": [[7650, -4960], [7760, -5100], [7900, -5280], [8010, -5330], [8010, -5545], [8100, -5560], [8750, -5560]]},
            {"n": 16, "kind": "rail", "what": "Stations: Upper Street, under the courthouse green (its entrance on the green, lifts "
                                             "and stairs), central to all three downtowns; and Civic Campus in the middle of the campus",
             "circles": [[7900, -5280, 14], [8300, -5560, 14]]},
            {"n": 17, "kind": "trail", "what": "The greenway loop for walkers and bikes: from the courthouse green to the campus (on its own "
                                              "path 40 m north of the track), past the medical offices and the barn, through the shopping "
                                              "centre on its walking street, across the mile road at a marked crossing into the City Centre "
                                              "plaza, and back up the trail to the green",
             "line": [[7880, -5280], [7940, -5420], [8060, -5605], [8560, -5605], [8650, -5500], [8640, -5210], [8600, -5130], [8500, -4980], [8000, -4980], [7940, -4990], [7860, -5020], [7850, -5150], [7860, -5260], [7880, -5280]]},
            {"n": 18, "kind": "homes", "what": "Single-family homes inside the loop, facing the park across a street that circles it; "
                                             "a planted buffer between them and the track on the west",
             "rect": [8060, -5400, 8600, -5060]},
            {"n": 19, "kind": "park", "what": "A park in the middle: a lawn, a playground, a pond; paths from it out to the greenway "
                                             "on every side",
             "rect": [8200, -5320, 8440, -5140], "paths": [[[8320, -5320], [8320, -5605]], [[8440, -5230], [8640, -5230]],
                                                          [[8320, -5140], [8320, -4980]], [[8200, -5230], [8060, -5230]]]},
            {"n": 22, "kind": "road", "what": "The old diagonal road kept as the Avenue, its last stretch bent to end at the green: a "
                                             "boulevard with shop fronts on both sides from the mile road to the courthouse green, as the old Midwest capitals ran diagonals "
                                             "into their centres",
             "line": [[7950, -4850], [7805, -5215]], "wide": True},
            {"n": 23, "kind": "road", "what": "Fire access, the neighbourhood's second way in (International Fire Code, D107.1: two "
                                             "access roads past 30 homes): a 6 m emergency lane, bollarded, from the street round "
                                             "the park to the shopping centre's access street, used day to day as a path",
             "line": [[8320, -5140], [8320, -4880]]},
            {"n": 20, "kind": "road", "what": "The neighbourhood's one car entrance: a fourth arm off the campus's east roundabout, "
                                             "south to the street round the park (no level crossing of the track)",
             "line": [[8570, -5545], [8570, -5420], [8470, -5345]]},
            {"n": 21, "kind": "road", "what": "Park parking: a small lot at the park's east end by the entrance, and parallel parking "
                                             "along the park side of the street round it",
             "rect": [8475, -5320, 8560, -5250]},
        ],
        "marks": [[7850, -5250], [7850, -4850], [7790, -5560], [7950, -5450], [7950, -4985]],
    },
    "damhead": {
        "title": "Damhead: plan, draft 3 (not signed off): a Midwest lake suburb on a winding reservoir",
        "box": [5100, -6800, 9650, -4600],
        "lake": DAMHEAD_LAKE,
        "proposed": [
            {"n": 1, "kind": "lake", "what": "The reservoir redrawn as a long, winding valley lake with fingers up the side valleys; "
                                            "the dam stays (today's square-edged water is the dotted outline)",
             "at": [6900, -6080]},
            {"n": 2, "kind": "homes", "what": "Lake lots all along the shore, every finger and cove: private docks and boat lifts",
             "at": [5700, -5560]},
            {"n": 3, "kind": "road", "what": "A roundabout at every crossing of the mile roads, and where Lake Road arrives",
             "circles": [[7950, -4850, 22], [7950, -6450, 22], [9550, -4850, 22], [9550, -6450, 22]]},
            {"n": 4, "kind": "civic", "what": "City centre: mid-rise shops and flats round a plaza and green, a performing arts hall, "
                                              "parking garages; the old courthouse kept on its green as the county's seat",
             "rect": [7650, -5450, 7930, -5050], "decor": "centre"},
            {"n": 5, "kind": "trail", "what": "Rail-trail through the centre, on the old car line's bed, from the farmland to the marina",
             "line": [[7850, -4600], [7850, -5450], [7700, -5800], [7560, -5950]]},
            {"n": 6, "kind": "lake", "what": "Marina, lakeside restaurant and the one public beach (where players start)",
             "rect": [7400, -6150, 7650, -5900]},
            {"n": 7, "kind": "homes", "what": "Neighbourhoods filling the mile square, each with one entrance off the mile road, "
                                             "a loop street, cul-de-sacs and a retention pond",
             "neighbourhoods": [[8250, -6150], [8750, -6150], [9250, -6150], [8250, -5650], [8750, -5650], [9250, -5650],
                                [8250, -5200], [8750, -5250]], "at": [8050, -6300]},
            {"n": 8, "kind": "retail", "what": "Lifestyle shopping centre and strip malls on the mile road, by the roundabout",
             "rect": [8000, -5040, 8500, -4880]},
            {"n": 9, "kind": "retail", "what": "Office park beside the arterial",
             "rect": [9000, -5050, 9450, -4880]},
            {"n": 10, "kind": "park", "what": "Golf course and country club below the dam",
             "rect": [6500, -5300, 7300, -4900]},
            {"n": 11, "kind": "civic", "what": "A megachurch and its car park on the mile road",
             "rect": [8100, -6430, 8400, -6250]},
        ],
    },
}

USE_COLOUR = {"shops": "#b0553a", "office": "#6b4a8a", "civic": "#8e5a9b", "church": "#5b6fae", "hotel": "#c0703a",
              "theatre": "#d0306a", "works": "#8a7460", "fire": "#c33b3b", "station": "#1f3d7a", "mill": "#9a4a2a",
              "silo": "#b8b0a0", "dark": "#4a4a4a", "house": "#c9a02a", "tavern": "#c0703a",
              "mansion": "#8a3b2a", "rental": "#c98a6a", "carriage": "#6a6258", "flats": "#b89a4a",
              "police": "#2f4f8f", "grocery": "#3f8f6a", "tower": "#5aa0c8"}
COLOUR = {"civic": "#8e5a9b", "retail": "#c0703a", "homes": "#d6b23a", "lake": "#2f8fb5", "park": "#4f9a4f",
          "road": "#c33b3b", "trail": "#7a7a2a", "walk": "#d0306a", "farm": "#9a7b3a", "rail": "#1f3d7a", "dark": "#4a4a4a", "works": "#8a7460"}


def main():
    name = (sys.argv[1:] or ["damhead"])[0]
    here = os.path.dirname(os.path.abspath(__file__))
    if name not in TOWNS and os.path.exists(os.path.join(here, "plan_%s.py" % name)):   # a detail drawing: its layout is its own file
        import importlib
        sys.path.insert(0, here)
        TOWNS[name] = importlib.import_module("plan_%s" % name).town()
    town = TOWNS[name]
    m = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
    cell = float(m["cell_size"])
    w0, n0, e0, s0 = town["box"]
    if name == "damhead_area":
        town["lake"] = DAMHEAD_LAKE
    S = town.get("scale", 0.4)                     # pixels a metre
    placed = []                                    # where labels already stand, so none is drawn on top of another

    def free(px, pz, room=40):
        if any(abs(px - a) < room and abs(pz - b) < 12 for a, b in placed):
            return False
        placed.append((px, pz))
        return True
    shown = {"road": False, "block": False, "water": False, "earth": False, "river": False, "spawn": False}
    W, H = (e0 - w0) * S, (s0 - n0) * S
    PAD = 40
    LEG = 360                                      # the legend's width, to the right

    def xy(x, z):
        return "%.1f,%.1f" % (PAD + (x - w0) * S, PAD + (z - n0) * S)

    def X(x):
        return PAD + (x - w0) * S

    def Z(z):
        return PAD + (z - n0) * S

    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="sans-serif">' % (W + 2 * PAD + LEG, H + 2 * PAD + 30),
           '<rect width="100%" height="100%" fill="#f4f1e8"/>',
           '<clipPath id="frame"><rect x="%d" y="%d" width="%.1f" height="%.1f"/></clipPath><g clip-path="url(#frame)">' % (PAD, PAD, W, H)]
    # The 100 m grid (the map's squares).
    gx = int(w0 // cell) * cell
    while gx <= e0:
        out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%.1f" stroke="#e2ddcd" stroke-width="0.6"/>' % (X(gx), PAD, X(gx), PAD + H))
        gx += cell
    gz = int(n0 // cell) * cell
    while gz <= s0:
        out.append('<line x1="%d" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#e2ddcd" stroke-width="0.6"/>' % (PAD, Z(gz), PAD + W, Z(gz)))
        gz += cell
    # PROPOSED lake first (lake lots as a wider band beneath it), then EXISTING water: filled squares, or with a
    # proposed lake only their dotted outline.
    lake = town.get("lake")
    if lake:
        for arm in lake:
            out.append('<polyline points="%s" fill="none" stroke="%s" stroke-opacity="0.55" stroke-width="%.1f" stroke-linejoin="round" stroke-linecap="round"/>'
                       % (" ".join(xy(*q) for q in arm["run"]), COLOUR["homes"], (arm["w"] + 140) * S))
        for arm in lake:
            out.append('<polyline points="%s" fill="none" stroke="#a9cfe0" stroke-width="%.1f" stroke-linejoin="round" stroke-linecap="round"/>'
                       % (" ".join(xy(*q) for q in arm["run"]), arm["w"] * S))
            for i in range(0, len(arm["run"]) - 1):            # docks: short ticks out from the shore
                (ax, az), (bx, bz) = arm["run"][i], arm["run"][i + 1]
                L = max(((bx - ax) ** 2 + (bz - az) ** 2) ** 0.5, 1.0)
                nx, nz = -(bz - az) / L, (bx - ax) / L
                k = 0
                while k * 70 < L:
                    px, pz = ax + (bx - ax) * k * 70 / L, az + (bz - az) * k * 70 / L
                    for sgn in (1, -1):
                        e = arm["w"] / 2
                        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#6b5a2a" stroke-width="0.8"/>' % (X(px + sgn * nx * (e - 2)), Z(pz + sgn * nz * (e - 2)), X(px + sgn * nx * (e - 22)), Z(pz + sgn * nz * (e - 22))))
                    k += 1
    for wat in m.get("waters", []):
        for c in wat.get("cells", []):
            x, z = c[0] * cell - cell / 2, c[1] * cell - cell / 2      # a square is centred on its coordinates
            if w0 - cell <= x <= e0 and n0 - cell <= z <= s0:
                shown["water"] = True
                if lake:
                    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#5a8fa8" stroke-width="0.6" stroke-dasharray="2 3"/>' % (X(x), Z(z), cell * S, cell * S))
                else:
                    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#a9cfe0"/>' % (X(x), Z(z), cell * S + 0.5, cell * S + 0.5))
    # EXISTING: rivers, at their width.
    for riv in m.get("rivers", []):
        run = riv.get("run") or []
        if any(w0 - 500 <= q[0] <= e0 + 500 and n0 - 500 <= q[1] <= s0 + 500 for q in run):
            shown["river"] = True
            out.append('<polyline points="%s" fill="none" stroke="#a9cfe0" stroke-width="%.1f" stroke-linejoin="round"/>' % (" ".join(xy(q[0], q[1]) for q in run), town.get("river_width", riv.get("width", 40)) * S))
    if town.get("new_river"):
        shown["river"] = True
        out.append('<polyline points="%s" fill="none" stroke="#a9cfe0" stroke-width="%.1f" stroke-linejoin="round"/>' % (" ".join(xy(*q) for q in town["new_river"]["run"]), town["new_river"]["w"] * S))
    # PROPOSED, a detail drawing: the riverside park, streets and alleys at their widths, the green, parking, buildings.
    det = town.get("detail")
    if det:
        out.append('<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
                   '<line x1="0" y1="0" x2="0" y2="6" stroke="#9a9a9a" stroke-width="1.2"/></pattern></defs>')
        if det.get("park"):
            out.append('<polygon points="%s" fill="%s" fill-opacity="0.45"/>' % (" ".join(xy(*q) for q in det["park"]), COLOUR["park"]))
        for pk in det.get("parks", []):
            out.append('<polygon points="%s" fill="%s" fill-opacity="0.6"/>' % (" ".join(xy(*q) for q in pk), COLOUR["park"]))
        for s_ in sorted(det["streets"], key=lambda t: t["kind"] not in ("alley", "works")):
            out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="butt"/>'
                       % (" ".join(xy(*q) for q in s_["line"]), "#e6e1d3" if s_["kind"] in ("alley", "works") else "#cdc7b8", s_["w"] * S))
        for s_ in det["streets"]:                         # the roadway: what is left each side is pavement and verge
            if s_.get("carriage"):
                out.append('<polyline points="%s" fill="none" stroke="#a9a294" stroke-width="%.1f" stroke-linecap="butt"/>'
                           % (" ".join(xy(*q) for q in s_["line"]), s_["carriage"] * S))
        if det.get("green"):
            out.append('<polygon points="%s" fill="%s" fill-opacity="0.75"/>' % (" ".join(xy(*q) for q in det["green"]), COLOUR["park"]))
        for br in det.get("bridges", []):                 # a viaduct's ramps and deck, cased
            pts = " ".join(xy(*q) for q in br["line"])
            out.append('<polyline points="%s" fill="none" stroke="#3a2e26" stroke-width="%.1f"/><polyline points="%s" fill="none" stroke="#b9b2a2" stroke-width="%.1f"/>'
                       % (pts, br["w"] * S + 3, pts, br["w"] * S))
        for l_ in det["lots"]:
            out.append('<polygon points="%s" fill="url(#hatch)" stroke="#9a9a9a" stroke-width="0.6"/>' % " ".join(xy(*q) for q in l_["poly"]))
        for b_ in det["buildings"]:
            op = min(0.35 + 0.13 * b_["storeys"], 1.0)
            out.append('<polygon points="%s" fill="%s" fill-opacity="%.2f" stroke="#3a2e26" stroke-width="0.5"/>'
                       % (" ".join(xy(*q) for q in b_["poly"]), USE_COLOUR[b_["use"]], op))
        for cv in det.get("conveyors", []):              # conveyor bridges and pipes over a road
            out.append('<polyline points="%s" fill="none" stroke="#3a2e26" stroke-width="4"/><polyline points="%s" fill="none" stroke="#e8c070" stroke-width="2"/>'
                       % ((" ".join(xy(*q) for q in cv),) * 2))
        for rail in town.get("rails", []):
            out.append('<polyline points="%s" fill="none" stroke="#1f3d7a" stroke-width="5"/><polyline points="%s" fill="none" stroke="#fff" stroke-width="2.5" stroke-dasharray="3 5"/>'
                       % ((" ".join(xy(*q) for q in rail),) * 2))
        for j_ in det.get("junctions", []):               # marked crossings, then who gives way
            for wk in j_["walks"]:
                out.append('<polyline points="%s" fill="none" stroke="#fff" stroke-width="%.1f" stroke-dasharray="1.6 1.6"/>' % (" ".join(xy(*q) for q in wk), max(3 * S, 2.5)))
        for j_ in det.get("junctions", []):
            jx, jz = X(j_["at"][0]), Z(j_["at"][1])
            if j_["control"] == "signal":
                out.append('<circle cx="%.1f" cy="%.1f" r="5.5" fill="#222" stroke="#fff" stroke-width="1"/><circle cx="%.1f" cy="%.1f" r="2.2" fill="#3fbf4f"/>' % (jx, jz, jx, jz))
            elif j_["control"] == "allway":
                out.append('<rect x="%.1f" y="%.1f" width="8" height="8" fill="#c33b3b" stroke="#fff" stroke-width="1" transform="rotate(45 %.1f %.1f)"/>' % (jx - 4, jz - 4, jx, jz))
            else:
                for lg in j_["legs"]:
                    if lg["street"] in j_["stopped"]:
                        out.append('<circle cx="%.1f" cy="%.1f" r="2.6" fill="#c33b3b" stroke="#fff" stroke-width="0.7"/>'
                                   % (X(lg["frm"][0] + lg["dir"][0] * 11 - lg["dir"][1] * 4), Z(lg["frm"][1] + lg["dir"][1] * 11 + lg["dir"][0] * 4)))
        for xg in det.get("xings", []):                   # a railroad crossing's gates, one across each approach
            for g_ in xg["gates"]:
                out.append('<polyline points="%s" fill="none" stroke="#222" stroke-width="3.5"/><polyline points="%s" fill="none" stroke="#fff" stroke-width="2" stroke-dasharray="3 3"/>'
                           % ((" ".join(xy(*q) for q in g_),) * 2))
        if town.get("subway"):
            sx_, sz_ = town["subway"]
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="%s" stroke-width="2.5" stroke-dasharray="4 2"/>'
                       % (X(sx_ - 12), Z(sz_ - 16), 24 * S, 32 * S, COLOUR["road"]))
        for (nx_, nz_, nm) in town.get("names", []):
            vert = any(abs(s_["line"][0][0] - nx_) < 1 and s_["line"][0][0] == s_["line"][-1][0] for s_ in det["streets"] if s_["name"] == nm)
            out.append('<text x="%.1f" y="%.1f" font-size="10" fill="#3b3b3b" font-style="italic"%s>%s</text>'
                       % (X(nx_) + (3 if vert else 4), Z(nz_) - (0 if vert else -3.5), ' transform="rotate(-90 %.1f %.1f)"' % (X(nx_) + 3, Z(nz_)) if vert else "", nm))
    # EXISTING: blocks standing today.
    for c in m.get("cells", []):
        if isinstance(c, dict) and "at" in c:
            x, z = c["at"][0] * cell - cell / 2, c["at"][1] * cell - cell / 2
            if w0 <= x <= e0 and n0 <= z <= s0:
                out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#333" stroke-width="1.5" stroke-dasharray="4 2"/>' % (X(x), Z(z), cell * S, cell * S))
                shown["block"] = True
                if not town.get("plain") and free(X(x), Z(z), 70):
                    out.append('<text x="%.1f" y="%.1f" font-size="9" fill="#333">%s</text>' % (X(x) + 2, Z(z) - 3, c["block"].split(":")[-1]))
    # EXISTING: earthworks (the dam, the rowing bank).
    for ew in m.get("earthworks", []):
        line = ew["levels"][0]["line"]
        if any(w0 <= p[0] <= e0 and n0 <= p[1] <= s0 for p in line):
            shown["earth"] = True
            out.append('<polygon points="%s" fill="#b9a98a" fill-opacity="0.5" stroke="#7d6c4c"/>' % " ".join(xy(*p) for p in line))
            p = line[0]
            out.append('<text x="%.1f" y="%.1f" font-size="9" fill="#5b4c30">%s</text>' % (X(p[0]), Z(p[1]) - 4, ew["name"]))
    # EXISTING: roads.
    for way in m.get("ways", []):
        run = way.get("run") or []
        if not any(w0 <= p[0] <= e0 and n0 <= p[1] <= s0 for p in run):
            continue
        width = 3.2 if way.get("lanes", 2) > 2 else 2.2
        out.append('<polyline points="%s" fill="none" stroke="#555" stroke-width="%.1f"/>' % (" ".join(xy(p[0], p[1]) for p in run), width))
        mid = run[len(run) // 2]
        if w0 <= mid[0] <= e0 and n0 <= mid[1] <= s0:
            if not town.get("plain") and way.get("kind") not in ("ramp",) and "service" not in way["name"] and "_to_" not in way["name"] and free(X(mid[0]), Z(mid[1])):
                out.append('<text x="%.1f" y="%.1f" font-size="8" fill="#444">%s</text>' % (X(mid[0]) + 3, Z(mid[1]) - 3, way["name"]))
        shown["road"] = True
    # PROPOSED: districts (dashed outlines, named) and a roundabout at every mile-road crossing.
    for d in town.get("districts", []):
        if "rect" in d:
            x0, z0, x1, z1 = d["rect"]
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#b5402a" stroke-width="2.5" stroke-dasharray="10 6"/>' % (X(x0), Z(z0), (x1 - x0) * S, (z1 - z0) * S))
            out.append('<text x="%.1f" y="%.1f" font-size="15" font-weight="bold" fill="#b5402a">%s</text>' % (X(x0) + 6, Z(z1) - 8, d["name"]))
        else:
            cx, cz, rx, rz = d["ellipse"]
            out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="none" stroke="#2e7d4f" stroke-width="2.5" stroke-dasharray="10 6"/>' % (X(cx), Z(cz), rx * S, rz * S))
            out.append('<text x="%.1f" y="%.1f" font-size="15" font-weight="bold" fill="#2e7d4f" text-anchor="middle">%s</text>' % (X(cx), Z(cz - rz) + 22, d["name"]))
    if town.get("auto_roundabouts"):
        cols = [w["run"] for w in m.get("ways", []) if w["name"].startswith("col_") and w.get("run")]
        rows = [w["run"] for w in m.get("ways", []) if w["name"].startswith("row_") and w.get("run")]
        for c in cols:
            cx = c[0][0]
            czs = sorted(p[1] for p in (c[0], c[-1]))
            for r in rows:
                rz = r[0][1]
                rxs = sorted(p[0] for p in (r[0], r[-1]))
                if rxs[0] <= cx <= rxs[1] and czs[0] <= rz <= czs[1] and w0 <= cx <= e0 and n0 <= rz <= s0:
                    out.append('<circle cx="%.1f" cy="%.1f" r="5" fill="none" stroke="%s" stroke-width="2"/>' % (X(cx), Z(rz), COLOUR["road"]))
    # EXISTING: the spawn.
    sx, _, sz = m["spawn"]
    if w0 <= sx <= e0 and n0 <= sz <= s0:
        shown["spawn"] = True
        out.append('<circle cx="%.1f" cy="%.1f" r="5" fill="#000"/><text x="%.1f" y="%.1f" font-size="9">spawn</text>' % (X(sx), Z(sz), X(sx) + 7, Z(sz) + 3))
    # PROPOSED.
    for p in town["proposed"]:
        col = COLOUR[p["kind"]]
        lx = lz = None
        for path in p.get("paths", []):
            out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="2" stroke-dasharray="3 3"/>' % (" ".join(xy(*q) for q in path), COLOUR["trail"]))
        if p["n"] == 19 and "rect" in p:                   # the street round the park (Damhead centre)
            x0, z0, x1, z1 = p["rect"]
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="#666" stroke-width="2" rx="6"/>' % (X(x0 - 25), Z(z0 - 25), (x1 - x0 + 50) * S, (z1 - z0 + 50) * S))
        if p.get("decor") == "grid":
            x0, z0, x1, z1 = p["rect"]
            for gx in range(int(x0) + 100, int(x1), 100):
                out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#7a4a88" stroke-width="0.7"/>' % (X(gx), Z(z0), X(gx), Z(z1)))
            for gz in range(int(z0) + 100, int(z1), 100):
                out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#7a4a88" stroke-width="0.7"/>' % (X(x0), Z(gz), X(x1), Z(gz)))
            for (gx2, gz2) in p.get("greens", []):
                out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#4f9a4f" fill-opacity="0.8"/>' % (X(gx2), Z(gz2), 100 * S, 100 * S))
        if p.get("decor") == "centre":
            x0, z0, x1, z1 = p["rect"]
            for gx in range(int(x0) + 70, int(x1), 70):
                out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#7a4a88" stroke-width="0.8"/>' % (X(gx), Z(z0), X(gx), Z(z1)))
            for gz in range(int(z0) + 80, int(z1), 80):
                out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#7a4a88" stroke-width="0.8"/>' % (X(x0), Z(gz), X(x1), Z(gz)))
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#4f9a4f" fill-opacity="0.7"/>' % (X(7790), Z(-5300), 80 * S, 80 * S))
        if p.get("decor") == "subdivision":
            x0, z0, x1, z1 = p["rect"]
            import math
            for k in range(6):                      # winding streets with a cul-de-sac at the end
                zz = z0 + (k + 0.5) * (z1 - z0) / 6
                pts = [(x0 + i * (x1 - x0) / 20, zz + 35 * math.sin(i * 0.9 + k)) for i in range(17)]
                out.append('<polyline points="%s" fill="none" stroke="#a88a2a" stroke-width="1.2"/>' % " ".join(xy(*q) for q in pts))
                out.append('<circle cx="%.1f" cy="%.1f" r="4" fill="none" stroke="#a88a2a"/>' % (X(pts[-1][0]), Z(pts[-1][1])))
            for (px, pz) in [(8350, -5900), (8900, -5600), (9200, -6150), (8600, -5300)]:   # retention ponds
                out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#a9cfe0" stroke="#2f8fb5"/>' % (X(px), Z(pz), 40 * S, 25 * S))
        if "circles" in p and "rect" in p:
            x0, z0, x1, z1 = p["rect"]
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.3" stroke="%s" stroke-width="2"/>' % (X(x0), Z(z0), (x1 - x0) * S, (z1 - z0) * S, col, col))
        for (x0, z0, x1, z1) in p.get("rects", []):
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.55" stroke="%s" stroke-width="1.5"/>' % (X(x0), Z(z0), (x1 - x0) * S, (z1 - z0) * S, col, col))
        if "rects" in p:
            lx, lz = X(p["rects"][0][0]) + 2, Z(p["rects"][0][1]) - 4
        for area in p.get("areas", []):
            out.append('<polygon points="%s" fill="%s" fill-opacity="0.35" stroke="%s" stroke-width="1.5"/>' % (" ".join(xy(*q) for q in area), col, col))
        if "neighbourhoods" in p:
            for (cx, cz) in p["neighbourhoods"]:
                r = 170
                out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s" fill-opacity="0.3" stroke="#a88a2a" stroke-width="1.4"/>' % (X(cx - r), Z(cz - r * 0.8), 2 * r * S, 1.6 * r * S, 50 * S, col))
                for (dx, dz) in [(-60, 0), (60, 0)]:                       # cul-de-sacs off the loop
                    out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#a88a2a" stroke-width="1.2"/><circle cx="%.1f" cy="%.1f" r="4" fill="none" stroke="#a88a2a"/>' % (X(cx + dx), Z(cz - r * 0.8), X(cx + dx), Z(cz - 30), X(cx + dx), Z(cz - 30)))
                out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#a9cfe0" stroke="#2f8fb5"/>' % (X(cx), Z(cz + 60), 45 * S, 25 * S))
                roads_x, roads_z = town.get("mile_x", [7950, 9550]), town.get("mile_z", [-4850, -6450])
                nx = min(roads_x, key=lambda v: abs(v - cx))
                nz = min(roads_z, key=lambda v: abs(v - cz))
                ex = nx if abs(nx - cx) <= abs(nz - cz) else None             # the entrance, off the nearer mile road
                if ex is None:
                    out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#a88a2a" stroke-width="1.4"/>' % (X(cx), Z(cz + (r * 0.8 if nz > cz else -r * 0.8)), X(cx), Z(nz)))
                else:
                    out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#a88a2a" stroke-width="1.4"/>' % (X(cx - r if ex < cx else cx + r), Z(cz), X(ex), Z(cz)))
            lx, lz = X(p["at"][0]), Z(p["at"][1])
        elif "at" in p and len(p) <= 5 and not any(k in p for k in ("rect", "circles", "line", "poly", "polys")):
            lx, lz = X(p["at"][0]), Z(p["at"][1]) + 4
        elif p.get("shore"):                          # every land square beside the water, but the dam's and the marina's
            Wc = set(tuple(c) for wat in m.get("waters", []) for c in wat.get("cells", []))
            skip = set(tuple(c) for wat in m.get("waters", []) for c in [wat.get("outlet", {}).get("cell")] if c)
            for (cx, cz) in sorted(set((c[0] + dx, c[1] + dz) for c in Wc for dx in (-1, 0, 1) for dz in (-1, 0, 1)) - Wc - skip):
                x, z = cx * cell - cell / 2, cz * cell - cell / 2
                if w0 <= x < e0 and n0 <= z < s0 and not (7400 <= x < 7650 and -6150 <= z < -5900):
                    out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.45" stroke="%s" stroke-width="0.5"/>' % (X(x), Z(z), cell * S, cell * S, col, col))
            lx, lz = X(6000), Z(-5420)
        elif "circles" in p:
            for (x, z, r) in p["circles"]:
                out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="3"/>' % (X(x), Z(z), max(r * S, 6), col))
            x, z, r = p["circles"][0]
            lx, lz = X(x) + 10, Z(z) - 8
        elif "polys" in p:
            for poly in p["polys"]:
                out.append('<polygon points="%s" fill="#a9cfe0" stroke="%s" stroke-width="1.5" stroke-dasharray="4 2"/>' % (" ".join(xy(*q) for q in poly), col))
            lx, lz = X(p["polys"][0][0][0]) - 14, Z(p["polys"][0][0][1]) + 30
        elif "rect" in p:
            x0, z0, x1, z1 = p["rect"]
            fill = "none" if p.get("hollow") else col
            out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" fill-opacity="0.35" stroke="%s" stroke-width="%s"%s/>' % (X(x0), Z(z0), (x1 - x0) * S, (z1 - z0) * S, fill, col, "3" if p.get("hollow") else "2", ' stroke-dasharray="9 5"' if p.get("hollow") else ""))
            lx, lz = X(x0) + 4, Z(z0) + 14
        elif "circle" in p:
            x, z, r = p["circle"]
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="3"/>' % (X(x), Z(z), max(r * S, 6), col))
            lx, lz = X(x) + 10, Z(z) - 8
        elif "poly" in p:
            out.append('<polygon points="%s" fill="%s" fill-opacity="0.35" stroke="%s" stroke-width="2"/>' % (" ".join(xy(*q) for q in p["poly"]), col, col))
            lx, lz = X(p["poly"][0][0]) + 4, Z(p["poly"][0][1]) + 14
        elif "line" in p:
            if p.get("cutting"):
                out.append('<polyline points="%s" fill="none" stroke="#1f3d7a" stroke-opacity="0.18" stroke-width="%.1f" stroke-linejoin="round"/>' % (" ".join(xy(*q) for q in p["cutting"]), 30 * S))
            if p.get("band"):
                out.append('<polyline points="%s" fill="none" stroke="%s" stroke-opacity="0.8" stroke-width="%.1f" stroke-linejoin="round"/>' % (" ".join(xy(*q) for q in p["line"]), col, max(p["band"] * S, 4)))
            if p.get("wide"):
                out.append('<polyline points="%s" fill="none" stroke="%s" stroke-opacity="0.35" stroke-width="%.1f"/>' % (" ".join(xy(*q) for q in p["line"]), col, 36 * S))
            dash = "2 5" if p["kind"] == "walk" else ("none" if p["kind"] == "rail" else "8 4")
            wdt = 4 if p["kind"] == "walk" else 3
            out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%d" stroke-dasharray="%s" stroke-linecap="round"/>' % (" ".join(xy(*q) for q in p["line"]), col, wdt, dash))
            q = p.get("label_at") or p["line"][len(p["line"]) // 2]   # a line's number sits on the line, inside the frame
            lx, lz = X(q[0]) + 8, Z(q[1]) + 4
        if "label" in p:                                  # a detail drawing's number sits on its building
            lx, lz = X(p["label"][0]), Z(p["label"][1]) + 4
        out.append('<circle cx="%.1f" cy="%.1f" r="9" fill="%s"/><text x="%.1f" y="%.1f" font-size="11" fill="#fff" text-anchor="middle" font-weight="bold">%d</text>' % (lx, lz - 4, col, lx, lz, p["n"]))
    for (nx2, nz2, words) in town.get("notes", []):
        out.append('<text x="%.1f" y="%.1f" font-size="12" font-weight="bold" stroke="#f4f1e8" stroke-width="4" paint-order="stroke" fill="#222">%s</text>' % (X(nx2), Z(nz2), words))
    for (mx, mz) in town.get("marks", []):               # level crossings: drawn last, so nothing hides them
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#fff" stroke-width="7"/><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c33b3b" stroke-width="4"/>' % ((X(mx) - 8, Z(mz), X(mx) + 8, Z(mz)) * 2))
    out.append('</g>')
    # Frame, north arrow, scale bar, title, legend.
    out.append('<rect x="%d" y="%d" width="%.1f" height="%.1f" fill="none" stroke="#222"/>' % (PAD, PAD, W, H))
    out.append('<text x="%d" y="24" font-size="16" font-weight="bold">%s</text>' % (PAD, town["title"]))
    out.append('<text x="%.1f" y="%d" font-size="12" text-anchor="middle">N ↑</text>' % (PAD + W - 20, PAD + 18))
    bar = 500
    out.append('<line x1="%d" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222" stroke-width="3"/><text x="%d" y="%.1f" font-size="10">%d m</text>' % (PAD, PAD + H + 18, PAD + bar * S, PAD + H + 18, PAD, PAD + H + 30, bar))
    lx = PAD + W + 20
    out.append('<text x="%.1f" y="%d" font-size="13" font-weight="bold">Proposed (docs/towns/%s.md)</text>' % (lx, PAD + 4, name.split("_")[0]))
    yy = PAD + 26
    for p in sorted(town["proposed"], key=lambda q: q["n"]):      # the legend in number order
        out.append('<circle cx="%.1f" cy="%d" r="8" fill="%s"/><text x="%.1f" y="%d" font-size="10" fill="#fff" text-anchor="middle" font-weight="bold">%d</text>' % (lx + 8, yy - 4, COLOUR[p["kind"]], lx + 8, yy, p["n"]))
        words, row = p["what"].split(), ""
        for wd in words:
            if len(row) + len(wd) > 48:
                out.append('<text x="%.1f" y="%d" font-size="10">%s</text>' % (lx + 22, yy, row))
                yy += 13
                row = ""
            row += wd + " "
        out.append('<text x="%.1f" y="%d" font-size="10">%s</text>' % (lx + 22, yy, row))
        yy += 22
    for d in town.get("districts", []):
        colr = "#2e7d4f" if "ellipse" in d else "#b5402a"
        out.append('<text x="%.1f" y="%d" font-size="11" font-weight="bold" fill="%s">%s</text>' % (lx, yy, colr, d["name"]))
        yy += 14
        words, row = d["what"].split(), ""
        for wd in words:
            if len(row) + len(wd) > 52:
                out.append('<text x="%.1f" y="%d" font-size="10">%s</text>' % (lx + 8, yy, row))
                yy += 13
                row = ""
            row += wd + " "
        out.append('<text x="%.1f" y="%d" font-size="10">%s</text>' % (lx + 8, yy, row))
        yy += 20
    if town.get("uses"):
        for (u, words) in town["uses"]:
            sw = ('<rect x="%.1f" y="%d" width="16" height="10" fill="url(#hatch)" stroke="#9a9a9a"/>' % (lx, yy - 9)) if u == "parking" else \
                 ('<rect x="%.1f" y="%d" width="16" height="10" fill="%s" fill-opacity="0.75" stroke="#3a2e26" stroke-width="0.5"/>' % (lx, yy - 9, USE_COLOUR[u]))
            out.append(sw + '<text x="%.1f" y="%d" font-size="10">%s</text>' % (lx + 22, yy, words))
            yy += 16
        if town.get("subway"):
            out.append('<rect x="%.1f" y="%d" width="16" height="10" fill="none" stroke="%s" stroke-width="2" stroke-dasharray="4 2"/><text x="%.1f" y="%d" font-size="10">The subway: Mill Street under the second railroad</text>' % (lx, yy - 9, COLOUR["road"], lx + 22, yy))
            yy += 16
        yy += 4
    if town.get("detail") and town["detail"].get("junctions"):
        for sym, words in (('<circle cx="8" cy="-4" r="5.5" fill="#222"/><circle cx="8" cy="-4" r="2.2" fill="#3fbf4f"/>', "Signals"),
                           ('<rect x="4" y="-8" width="8" height="8" fill="#c33b3b" transform="rotate(45 8 -4)"/>', "An all-way stop"),
                           ('<circle cx="8" cy="-4" r="2.6" fill="#c33b3b"/>', "A stop sign: this street gives way"),
                           ('<line x1="0" y1="-4" x2="16" y2="-4" stroke="#999" stroke-width="5"/><line x1="0" y1="-4" x2="16" y2="-4" stroke="#fff" stroke-width="3" stroke-dasharray="1.6 1.6"/>', "A marked crossing, kerb ramps at each end"),
                           ('<line x1="0" y1="-4" x2="16" y2="-4" stroke="#222" stroke-width="3.5"/><line x1="0" y1="-4" x2="16" y2="-4" stroke="#fff" stroke-width="2" stroke-dasharray="3 3"/>', "Railroad gates and flashing lights")):
            out.append('<g transform="translate(%.1f,%d)">%s</g><text x="%.1f" y="%d" font-size="10">%s</text>' % (lx, yy, sym, lx + 22, yy, words))
            yy += 16
        yy += 4
    if town.get("detail") and any(s_.get("carriage") for s_ in town["detail"]["streets"]):
        out.append('<rect x="%.1f" y="%d" width="16" height="10" fill="#cdc7b8"/><rect x="%.1f" y="%d" width="16" height="5" fill="#a9a294"/><text x="%.1f" y="%d" font-size="10">A street: the roadway (dark), a pavement each side (light)</text>' % (lx, yy - 9, lx, yy - 6.5, lx + 22, yy))
        yy += 18
    if town.get("marks"):
        out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#c33b3b" stroke-width="4"/><text x="%.1f" y="%d" font-size="10">A level crossing: a train here stops the street</text>' % (lx, yy - 4, lx + 16, yy - 4, lx + 22, yy))
        yy += 20
    if town.get("auto_roundabouts"):
        out.append('<circle cx="%.1f" cy="%d" r="5" fill="none" stroke="%s" stroke-width="2"/><text x="%.1f" y="%d" font-size="10">A roundabout at every crossing of the mile roads</text>' % (lx + 6, yy - 4, COLOUR["road"], lx + 18, yy))
        yy += 20
    yy += 10
    out.append('<text x="%.1f" y="%d" font-size="13" font-weight="bold">Existing (from region.json)</text>' % (lx, yy))
    for key, txt, sw in [("road", "road (grey)", '<line x1="0" y1="0" x2="18" y2="0" stroke="#555" stroke-width="2.5"/>'),
                    ("block", "block standing today (dashed)", '<rect x="0" y="-6" width="18" height="10" fill="none" stroke="#333" stroke-dasharray="4 2"/>'),
                    ("water", "standing water, 100 m squares" if not town.get("lake") else "today's water (dotted squares)", '<rect x="0" y="-6" width="18" height="10" fill="#a9cfe0"/>'),
                    ("river", "the river's proposed course, %d m wide" % town["new_river"]["w"] if town.get("new_river") else ("river, at its width" if not town.get("river_width") else "river, at the proposed %d m" % town["river_width"]), '<line x1="0" y1="0" x2="18" y2="0" stroke="#a9cfe0" stroke-width="5"/>'),
                    ("earth", "earthwork", '<rect x="0" y="-6" width="18" height="10" fill="#b9a98a"/>'),
                    ("spawn", "where players start", '<circle cx="9" cy="-1" r="4" fill="#000"/>')]:
        if not shown[key]:
            continue
        yy += 18
        out.append('<g transform="translate(%.1f,%d)">%s</g><text x="%.1f" y="%d" font-size="10">%s</text>' % (lx, yy, sw, lx + 26, yy + 3, txt))
    out.append("</svg>")
    tall = max(H + 2 * PAD + 30, yy + 40)               # the page grows to fit the legend
    out[0] = '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="sans-serif">' % (W + 2 * PAD + LEG, tall)
    path = os.path.join(ROOT, "art", "map", "plan_%s.svg" % name)
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print("PLAN: wrote %s (%d proposed items)" % (os.path.relpath(path, ROOT), len(town["proposed"])))


if __name__ == "__main__":
    main()
