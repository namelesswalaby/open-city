"""Wend County (NW), Layer 1: Tolvermill's squares (docs/towns/nw_tolvermill_blocks.md).

Writes mods/base/blocks/nw_<-i>_<j>.tscn, one for each square but [-64, -67], which is the mill's own block
(base:mill_falls): there it only adds one node of bits (core/blocks/bits.gd) under the set and leaves the rest
of the file as it was. tools/make_region.py lists the squares (cells()).

    python3 tools/make_nw_tolvermill.py              writes the scenes, then the checks (NW_TOLVERMILL: PASS or FAIL)
    python3 tools/make_nw_tolvermill.py --check      the checks only, nothing written
    python3 tools/make_nw_tolvermill.py --break=road | cars | near | mats | words | overlap | gap        made faults,
                                                     each must FAIL (nothing is written)

The check in the game itself is tools/nw_tolvermill_blocks.tscn.

TODO stand-ins (each a line of STANDIN below): put the baked model in there and run this again.
"""
import json
import math
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import all_or_nothing  # noqa: E402

ROOT = os.path.dirname(HERE)
BLOCKS = os.path.join(ROOT, "mods", "base", "blocks")
MODELS = os.path.join(ROOT, "mods", "base", "models")
MAP = os.path.join(ROOT, "mods", "base", "maps", "region.json")
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
CHECK_ONLY = "--check" in sys.argv or bool(BREAK)
CELL = 100.0

# TODO: each of these is a painted kit house or shed standing where a landmark still being baked (or still in
# more than one material) will go. Put the landmark's name on the right when its painted model lands.
STANDIN = {
    "toll_house": "kit_shed_painted",            # TODO mill_toll_house_painted
    "miller_house": "kit_cape_cod_painted",      # TODO mill_miller_house_painted
    "township_hall": "kit_foursquare_painted",   # TODO mill_township_hall_painted
    "hardware": "kit_gable_cottage_painted",     # TODO a painted hardware store front
    "barber": "kit_bungalow_painted",            # TODO a painted barber shop front
    "clinic": "kit_ranch_house_painted",         # TODO mill_clinic_painted (teal trim)
    "cooperage": "kit_shed_painted",             # TODO mill_cooperage_painted
    "cider_house": "kit_farmhouse_painted",      # TODO mill_cider_house_painted
    "boatyard": "kit_gable_cottage_painted",     # TODO a painted oxgate_boatyard_store (the plain one is 17 materials)
    "carport": "kit_park_shelter_painted",       # TODO a painted commuter carport
}

GRASS = "Color(0.36, 0.45, 0.26, 1)"
WORN = "Color(0.43, 0.43, 0.3, 1)"
GRAVEL = "Color(0.62, 0.59, 0.53, 1)"
DIRT = "Color(0.47, 0.42, 0.3, 1)"
WATERISH = "Color(0.24, 0.34, 0.38, 1)"
TIMBER, TIMBER_DARK, CONCRETE, SACK, STONE = "#8a6a48", "#5a4330", "#9a9891", "#d8c9a0", "#7b746a"

OAKS = {"models": ["models/tree_oak.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"]}
MIXED = {"models": ["models/tree_oak.glb", "models/tree_oak.glb", "models/tree_poplar.glb"], "leaves": ["#5a8a4c", "#66944f", "#4f7e45"]}
PINES = {"models": ["models/tree_pine.glb"], "leaves": ["#1e3c32", "#294835", "#31563e"]}

CAR_TYPES = ["base:sedan", "base:pickup", "base:sedan", "base:switchback", "base:van"]
COLOURS = ["Color(0.55, 0.17, 0.13, 1)", "Color(0.24, 0.33, 0.42, 1)", "Color(0.68, 0.66, 0.6, 1)", "Color(0.2, 0.28, 0.2, 1)", "Color(0.5, 0.42, 0.28, 1)", "Color(0.16, 0.16, 0.17, 1)"]
# The boat basin: the fairground's squares have no water of their own (the Wend passes north of them, under the
# mill's banks), so one is dug off the lower Wend to their east: a slip for Launch 2 at its west end, a channel out.
BASIN = [(-6525, -6590), (-6470, -6590), (-6470, -6535), (-6360, -6535), (-6360, -6505), (-6525, -6505)]
BASIN_BED = -5.0
BANK_TOP = 4.0                                    # the mill's banks' top on the map (base:mill_falls), which covers most of the wharf's square
BOARDED = "MEGACORP PROPERTIES •\nPRIVATE PROPERTY •\nNO TRESPASSING"
WORKS_STOPS = [[-6260.5, -6871.0], [-1100.0, -8058.0]]    # the works bus (tools/make_region.py, "bus_lines"): the shelter on the green, Wendwater's gate
FESTIVAL = "base:tolvermill_festival"            # mods/base/events/
TEAL = "#c4e0dc"                                  # Wendwater teal, as a tint over the clinic's white walls

# The roads walaby named: nothing solid stands within ROAD_CLEAR of their middle lines.
ROAD_NAMES = ["mill_town_street_ew", "mill_town_street_ns", "mill_town_link", "mill_town_bridge"]
ROAD_CLEAR = 6.0
CARS_SQUARE, CARS_ALL, CARS_NEAR, NEAR = 6, 58, 18, 110.0
BAD_WORDS = ["car park", "lorry", "lorries", "kilometre", "kilometer", "metres", "colour", "centre", "harbour", "petrol", "storey", "neighbour",
             "creamery", "dairy", "cattle", "cow", "milk", "cheese", "prison", "jail", "penitentiary"]
# Models that are not buildings, and so need no far version and may have a few materials (never 13 or more).
PROPS = {"kit_porch_rocker", "kit_fencerow_grown_a", "kit_mailbox_rural_4", "kit_mailbox_cluster_painted", "kit_boardwalk", "ferry_shelter",
         "ferry_board", "kit_pond_weir", "kit_lot_bollard", "kit_bay_rows_6_painted", "kit_bike_rack_painted", "kit_water_fishing_pier",
         "aluminum_skiff", "bench"}
FLAT = {"kit_bay_rows_6_painted", "kit_bike_rack_painted", "kit_backyard_a_painted", "kit_backyard_b_painted", "kit_porch_rocker",
        "kit_fencerow_grown_a", "kit_mailbox_rural_4", "kit_mailbox_cluster_painted", "kit_boardwalk", "ferry_shelter", "ferry_board",
        "kit_pond_weir", "kit_water_fishing_pier"}
# Buildings a person walks into (checked in the game): name in the scene.
ENTER = {"Church", "School", "Store", "PostOffice", "Cafe", "TownshipHall", "Clinic", "Wharf_Bait", "Wharf_Tap", "Enter"}


def _key(i, j):
    return (i, j)


def square():
    return {"title": "Tolvermill", "ground": GRASS, "level": False, "models": [], "paint": [], "cars": [], "boats": [], "trees": [],
            "bits": [], "signs": [], "clock": [], "posters": [], "events": []}


def M(s, name, model, x, z, deg=0.0, **more):
    """A model at (x, z) in the map's metres, its front (+Z) turned to `deg` (0 south, 90 east, 180 north, -90 west)."""
    s["models"].append(dict({"name": name, "model": model, "x": x, "z": z, "deg": deg}, **more))


def P(s, name, x0, z0, x1, z1, colour):
    s["paint"].append((name, (min(x0, x1), min(z0, z1), max(x0, x1), max(z0, z1)), colour))


def C(s, x, z, deg, kind=0, colour=0):
    s["cars"].append((x, z, deg, kind, colour))


def T(s, kind, count, x0, z0, x1, z1, seed, gap=6.0, height=(7, 12)):
    s["trees"].append((kind, count, (x0, z0, x1, z1), gap, seed, height))


def B(s, name, x, z, boxes=(), models=(), offer=None, deg=0.0, y=0.0, stand=None):
    """stand: held at that height over the sea (over water or under the mill's banks, where the land is not the floor)."""
    s["bits"].append({"name": name, "x": x, "z": z, "deg": deg, "y": y, "stand": stand, "boxes": list(boxes), "models": list(models), "offer": offer or {}})


def box(size, at, colour, **more):
    return dict({"size": list(size), "at": list(at), "color": colour}, **more)


def sign(s, name, x, z, deg, text, y=1.55, wide=2.4, board=True, stand=None):
    """A board on two posts with words on its face (its face towards `deg`), or words alone hung at y."""
    if board:
        high = max(0.7, 0.1 + 0.27 * len(text.split("\n")))
        boxes = [box((0.1, y, 0.1), (-wide / 2 + 0.15, y / 2, -0.06), TIMBER_DARK), box((0.1, y, 0.1), (wide / 2 - 0.15, y / 2, -0.06), TIMBER_DARK),
                 box((wide, high, 0.06), (0, y, -0.06), "#e9e4d2")]
        B(s, name, x, z, boxes, deg=deg, stand=stand)
    s["signs"].append({"name": name + "Words", "x": x, "z": z, "deg": deg, "y": y, "text": text, "wide": wide, "of": name if board else None, "stand": stand})


def event(s, name, x, z, parts, deg=0.0, when=True):
    """What is there only while the festival is on (when=False: only while it is not): core/blocks/event.gd over its parts,
    each (kind, name, (x, y, z, deg) in the piece's own frame, {its script's settings})."""
    s["events"].append((name, x, z, deg, when, parts))


def poster(s, name, x, z, deg, ad, high):
    """A poster of mods/base/ads on a board of its own (core/blocks/poster.gd)."""
    s["posters"].append((name, x, z, deg, ad, high))


def build():
    S = {}

    def at(i, j, title):
        S[(i, j)] = square()
        S[(i, j)]["title"] = title
        return S[(i, j)]

    # ---- A: the mill grounds' west approach (the mill's own square is MILL, below) --------------------------------
    s = at(-65, -67, "Tolvermill: the mill overlook")
    M(s, "TollKiosk", STANDIN["toll_house"], -6478.0, -6728.0, 0.0)
    M(s, "PullOff", "kit_bay_rows_6_painted", -6510.0, -6728.0, 0.0)
    P(s, "PullOffGravel", -6521, -6737, -6497, -6719, GRAVEL)
    P(s, "PathNorth", -6466, -6718, -6462, -6690, DIRT)
    B(s, "OverlookRail", -6458.0, -6700.0, [box((0.12, 1.0, 0.12), (0, 0.5, z), TIMBER_DARK) for z in (-6, -3, 0, 3, 6)] +
      [box((0.08, 0.1, 12.1), (0, 1.0, 0), TIMBER)])
    sign(s, "OverlookSign", -6478.0, -6720.0, 0.0, "MILL OVERLOOK\nWalk to the mill. No trucks or cars.")
    poster(s, "PosterTall", -6473.6, -6724.0, 0.0, "base:tolvermill_fest_tall", 1.8)
    poster(s, "PosterWide", -6483.2, -6724.0, 0.0, "base:tolvermill_festival_wide", 1.0)
    C(s, -6514.0, -6727.0, 0, 0, 2)
    C(s, -6506.0, -6729.0, 180, 1, 4)
    T(s, MIXED, 7, -6548, -6748, -6530, -6660, 6501)
    T(s, OAKS, 4, -6500, -6668, -6466, -6652, 6502, 7.0)

    # ---- B: the village green and the core -------------------------------------------------------------------------
    s = at(-63, -69, "Tolvermill: the village green")
    M(s, "WorksShelter", "mill_works_shelter_painted", -6262.0, -6862.0, 90.0)
    M(s, "Bandstand", "kit_bandstand_painted", -6300.0, -6900.0, 0.0)
    sign(s, "Timetable", -6262.0, -6870.0, 90.0, "WENDWATER WORKS SHUTTLE •\nDEPARTS 5:40 AM / 1:40 PM / 9:40 PM", wide=3.0)
    poster(s, "PosterDrawn", -6262.4, -6875.4, 90.0, "base:wendwater_drawn_wide", 1.0)
    poster(s, "PosterWendwater", -6262.4, -6879.4, 90.0, "base:wendwater_wide", 1.0)
    event(s, "GreenLights", -6300.0, -6900.0, [("bits", "Poles", (0, 0, 0, 0), {"boxes": [box((0.14, 4.6, 0.14), (px, 2.0, pz), TIMBER_DARK) for px in (-9, 9) for pz in (-9, 9)]}),
                                               ("string_lights", "Strings", (0, 0, 0, 0), {"runs": [[[-9, 4.2, -9], [9, 4.2, -9]], [[9, 4.2, -9], [9, 4.2, 9]], [[9, 4.2, 9], [-9, 4.2, 9]], [[-9, 4.2, 9], [-9, 4.2, -9]]]})])
    P(s, "GreenPath", -6301.5, -6895, -6298.5, -6851, GRAVEL)
    P(s, "Layby", -6260.5, -6888, -6253.5, -6872, GRAVEL)
    C(s, -6257.0, -6880.0, 0, 4, 2)
    T(s, OAKS, 5, -6346, -6946, -6320, -6860, 6311, 10.0, (9, 13))
    T(s, OAKS, 3, -6290, -6946, -6258, -6920, 6312, 10.0, (8, 12))

    s = at(-62, -69, "Tolvermill: the church and schoolroom")
    M(s, "Church", "kit_country_church_painted", -6225.0, -6885.0, -90.0)
    s["clock"].append(("Church", (0.0, 9.2, 10.86)))
    M(s, "School", "kit_school_small_painted", -6184.0, -6919.0, 0.0)
    M(s, "Parsonage", "kit_house_frame_painted", -6178.0, -6872.0, 0.0)
    M(s, "BikeRack", "kit_bike_rack_painted", -6208.0, -6894.0, 0.0)
    P(s, "SchoolYard", -6212, -6900, -6190, -6862, GRAVEL)
    P(s, "ChurchWalk", -6248, -6887, -6236.5, -6883, GRAVEL)
    sign(s, "ChurchSign", -6241.0, -6874.0, -90.0, "TOLVERMILL CHURCH\nRaised 1834 — School 1852")
    C(s, -6207.0, -6866.0, 0, 0, 0)
    C(s, -6201.0, -6866.0, 180, 2, 1)
    T(s, OAKS, 3, -6247, -6947, -6216, -6928, 6221, 9.0)

    s = at(-61, -69, "Tolvermill: the east edge")
    M(s, "Home", "kit_house_frame_painted", -6125.0, -6895.0, 0.0)
    M(s, "Rocker", "kit_porch_rocker", -6121.0, -6885.0, 0.0)
    M(s, "Shed", "kit_shed_painted", -6141.0, -6917.0, 0.0)
    M(s, "Boarded", "mill_boarded_house_painted", -6078.0, -6890.0, 0.0)
    M(s, "Fencerow", "kit_fencerow_grown_a", -6098.0, -6938.0, 0.0)
    sign(s, "Megacorp", -6076.0, -6872.0, 0.0, BOARDED, y=0.95, wide=2.0)
    P(s, "Drive", -6138, -6892, -6133, -6852, GRAVEL)
    C(s, -6135.5, -6872.0, 0, 1, 3)
    T(s, MIXED, 6, -6064, -6946, -6052, -6852, 6131, 8.0)

    s = at(-63, -68, "Tolvermill: Main Street west")
    P(s, "ShopLane", -6348, -6808, -6255, -6800, GRAVEL)
    M(s, "Store", "mill_store_painted", -6312.0, -6826.0, 0.0)
    M(s, "PostOffice", "mill_post_office_painted", -6283.0, -6824.0, 0.0)
    M(s, "Mailbox", "kit_mailbox_rural_4", -6270.0, -6812.0, 0.0)
    M(s, "MillerHouse", STANDIN["miller_house"], -6305.0, -6780.0, 180.0)
    P(s, "Footpath", -6349, -6781, -6310, -6779, DIRT)
    sign(s, "StoreSign", -6300.0, -6815.0, 0.0, "TOLVERMILL GENERAL STORE\n& U.S. POST OFFICE", wide=2.8)
    poster(s, "PosterFlour", -6323.0, -6815.0, 0.0, "base:tolvermill_flour_wide", 1.0)
    C(s, -6336.0, -6812.0, 90, 1, 2)
    C(s, -6262.0, -6826.0, 0, 0, 5)
    T(s, MIXED, 4, -6346, -6772, -6328, -6754, 6331, 7.0)

    s = at(-62, -68, "Tolvermill: the main cross")
    M(s, "Cafe", "mill_cafe_painted", -6172.0, -6828.0, -90.0, glow=True)
    M(s, "TownshipHall", STANDIN["township_hall"], -6199.0, -6779.0, -90.0)
    M(s, "FireHouse", "kit_fire_house_painted", -6170.0, -6777.0, -90.0)
    M(s, "Boarded", "mill_boarded_house_painted", -6229.0, -6775.0, 90.0)
    P(s, "CafeForecourt", -6192, -6836, -6178, -6820, GRAVEL)
    sign(s, "CafeSign", -6182.0, -6817.0, -90.0, "EARLY SHIFT CAFE •\nCOFFEE & HOT BREAKFAST •\nOPEN 4:30 AM – 10:30 PM", wide=2.8)
    sign(s, "HallSign", -6207.0, -6769.0, -90.0, "WEND COUNTY —\nTOLVERMILL TOWNSHIP HALL", wide=2.8)
    sign(s, "FireSign", -6183.0, -6759.0, -90.0, "VOLUNTEER FIRE CO.\nBay closed Sun–Wed")
    C(s, -6188.0, -6832.0, 0, 0, 1)
    C(s, -6187.0, -6822.0, 180, 3, 3)

    s = at(-61, -68, "Tolvermill: East Main")
    P(s, "Lane", -6150, -6810, -6060, -6802, GRAVEL)
    M(s, "Hardware", STANDIN["hardware"], -6128.0, -6826.0, 0.0)
    M(s, "Barber", STANDIN["barber"], -6105.0, -6828.0, 0.0)
    sign(s, "HardwareSign", -6134.0, -6814.0, 0.0, "HARDWARE\nClosed — For Lease")
    sign(s, "BarberSign", -6102.0, -6814.0, 0.0, "BARBER\nClosed Sun–Wed")
    M(s, "Clinic", STANDIN["clinic"], -6090.0, -6779.0, 180.0, tint=TEAL)
    P(s, "Lot", -6132, -6796, -6110, -6784, GRAVEL)
    for n in range(5):
        P(s, "Stall%d" % n, -6130 + n * 4.5, -6795, -6129.85 + n * 4.5, -6785, "Color(0.85, 0.85, 0.8, 1)")
    sign(s, "ClinicSign", -6102.0, -6793.0, 180.0, "WENDWATER COMMUNITY CLINIC —\nWALK-INS 8 AM – 5 PM", wide=3.0)
    C(s, -6127.75, -6790.0, 180, 0, 2)
    T(s, MIXED, 5, -6064, -6846, -6052, -6756, 6141, 8.0)

    s = at(-63, -67, "Tolvermill: the riverbank terrace")
    M(s, "FlourShed", STANDIN["cooperage"], -6270.0, -6728.0, -90.0)
    M(s, "Overlook", "kit_park_shelter_painted", -6270.0, -6690.0, -90.0)
    P(s, "PathToGreen", -6290, -6750, -6287, -6686, DIRT)
    P(s, "PathToShelter", -6287, -6692, -6278, -6689, DIRT)
    sign(s, "ShedSign", -6262.0, -6728.0, 90.0, "FLOUR LOADING")
    C(s, -6258.0, -6740.0, 0, 1, 4)
    T(s, OAKS, 4, -6260, -6714, -6252, -6656, 6321, 9.0)

    s = at(-62, -67, "Tolvermill: the south green houses")
    M(s, "Home1", "kit_house_frame_painted", -6222.0, -6722.0, -90.0)
    M(s, "Home2", "kit_house_frame_painted", -6184.0, -6722.0, -90.0)
    M(s, "Boarded", "mill_boarded_house_painted", -6222.0, -6680.0, -90.0)
    M(s, "Yard", "kit_backyard_a_painted", -6186.0, -6690.0, 0.0)
    sign(s, "Megacorp", -6231.0, -6671.0, -90.0, BOARDED, y=0.95, wide=2.0)
    P(s, "Drive1", -6240, -6716, -6230, -6712, GRAVEL)
    P(s, "Lane", -6244, -6750, -6240, -6676, GRAVEL)
    C(s, -6234.0, -6714.0, 90, 0, 3)
    C(s, -6202.0, -6714.0, 0, 2, 0)
    T(s, OAKS, 5, -6172, -6746, -6154, -6656, 6221, 8.0)

    s = at(-61, -67, "Tolvermill: the creek woods")
    M(s, "Home", "kit_gable_cottage_painted", -6132.0, -6728.0, 180.0)
    C(s, -6122.0, -6730.0, 0, 1, 1)
    T(s, PINES, 14, -6148, -6700, -6052, -6652, 6111, 6.0, (8, 14))
    T(s, PINES, 8, -6090, -6746, -6052, -6702, 6112, 6.0, (8, 14))

    # ---- C: the Glebe ---------------------------------------------------------------------------------------------
    s = at(-63, -70, "The Glebe, Tolvermill")
    s["ground"] = WORN
    M(s, "HomeA", "mill_glebe_duplex_painted", -6292.0, -7025.0, 90.0)
    M(s, "HomeB", "mill_glebe_duplex_painted_b", -6292.0, -6975.0, 90.0)
    M(s, "Mailboxes", "kit_mailbox_cluster_painted", -6273.0, -7000.0, 90.0)
    P(s, "DriveA", -6285, -7020, -6263, -7016, GRAVEL)
    P(s, "DriveB", -6285, -6970, -6260, -6966, GRAVEL)
    C(s, -6277.0, -7018.0, 90, 0, 0)
    C(s, -6276.0, -6968.0, 90, 1, 1)
    T(s, MIXED, 5, -6346, -7046, -6320, -6954, 6370, 9.0)

    s = at(-62, -70, "The Glebe, Tolvermill")
    s["ground"] = WORN
    M(s, "HomeB", "mill_glebe_duplex_painted_b", -6226.0, -7027.0, -90.0)
    M(s, "HomeC", "mill_glebe_duplex_painted_c", -6226.0, -6973.0, -90.0)
    M(s, "Ranch", "kit_ranch_house_painted", -6174.0, -7000.0, -90.0)
    P(s, "Stub", -6246, -7004, -6200, -6996, GRAVEL)
    P(s, "Bulb", -6208, -7012, -6192, -6988, GRAVEL)
    C(s, -6217.0, -7014.0, 90, 2, 2)
    C(s, -6217.0, -6986.0, 90, 0, 4)
    C(s, -6196.0, -6992.0, 0, 3, 5)
    T(s, OAKS, 5, -6164, -7046, -6152, -6954, 6270, 8.0)

    s = at(-61, -70, "The Glebe, Tolvermill")
    s["ground"] = WORN
    M(s, "RanchA", "kit_ranch_house_painted", -6128.0, -7030.0, 0.0)
    M(s, "RanchB", "kit_ranch_house_painted_b", -6080.0, -7030.0, 0.0)
    M(s, "CapeCod", "kit_cape_cod_painted", -6112.0, -6972.0, 180.0)
    M(s, "Yard", "kit_backyard_b_painted", -6086.0, -6970.0, 0.0)
    M(s, "Shed", "kit_shed_painted", -6066.0, -6974.0, 180.0)
    P(s, "Lane", -6150, -7010, -6062, -7004, GRAVEL)
    C(s, -6116.0, -7014.0, 90, 0, 5)
    C(s, -6068.0, -7014.0, 90, 1, 0)

    s = at(-60, -70, "The Glebe, Tolvermill")
    M(s, "Bungalow", "kit_bungalow_painted", -6022.0, -7000.0, -90.0)
    P(s, "Lane", -6050, -7010, -6030, -7004, GRAVEL)
    C(s, -6036.0, -7007.0, 90, 2, 3)
    T(s, PINES, 24, -5992, -7048, -5954, -6952, 6070, 5.0, (9, 14))

    s = at(-63, -71, "The Glebe, Tolvermill")
    s["ground"] = WORN
    M(s, "RanchB", "kit_ranch_house_painted_b", -6316.0, -7126.0, 90.0)
    M(s, "RanchC", "kit_ranch_house_painted_c", -6316.0, -7076.0, 90.0)
    M(s, "Carport", STANDIN["carport"], -6314.0, -7101.0, 90.0)
    P(s, "CarportPad", -6320, -7109, -6300, -7093, GRAVEL)
    P(s, "DriveNorth", -6305, -7128, -6295, -7123, GRAVEL)
    C(s, -6304.0, -7101.0, 90, 0, 1)
    C(s, -6300.0, -7125.5, 90, 4, 2)
    T(s, MIXED, 5, -6348, -7146, -6334, -7054, 6371, 9.0)

    s = at(-62, -71, "The Glebe, Tolvermill")
    s["ground"] = WORN
    M(s, "HomeA", "mill_glebe_duplex_painted", -6222.0, -7077.0, -90.0)
    M(s, "HomeC", "mill_glebe_duplex_painted_c", -6222.0, -7116.0, -90.0)
    P(s, "Pond", -6190, -7146, -6168, -7130, WATERISH)
    M(s, "Weir", "kit_pond_weir", -6179.0, -7130.0, 0.0)
    C(s, -6212.0, -7077.0, 90, 1, 3)
    C(s, -6212.0, -7116.0, 90, 0, 4)
    T(s, MIXED, 8, -6164, -7146, -6152, -7054, 6271, 7.0)

    # ---- D: the fairground, the wharf and the boat slips ----------------------------------------------------------
    s = at(-66, -66, "Wend County Fairground: the gate")
    M(s, "Pavilion", "mill_festival_pavilion_painted", -6600.0, -6602.0, 0.0)
    M(s, "StandWest", "kit_fair_stand_painted", -6625.0, -6578.0, 0.0)
    M(s, "StandEast", "kit_fair_stand_painted", -6575.0, -6578.0, 0.0)
    for name, rect in (("LaneN", (-6645, -6640, -6555, -6634)), ("LaneS", (-6645, -6566, -6555, -6560)), ("LaneW", (-6645, -6634, -6639, -6566)),
                       ("LaneE", (-6561, -6634, -6555, -6566)), ("GateRoad", (-6603, -6560, -6597, -6550))):
        P(s, name, *rect, GRAVEL)
    B(s, "Arch", -6600.0, -6555.0, [box((0.4, 4.6, 0.4), (-4.4, 2.3, 0), TIMBER), box((0.4, 4.6, 0.4), (4.4, 2.3, 0), TIMBER),
                                    box((9.4, 0.9, 0.25), (0, 4.6, 0), TIMBER_DARK)])
    s["signs"].append({"name": "ArchWords", "x": -6600.0, "z": -6554.8, "deg": 0.0, "y": 4.6, "text": "TOLVERMILL RIVER & BOAT FESTIVAL •\nEVERY THURSDAY–SATURDAY", "wide": 9.0, "size": 0.0105, "of": None})
    sign(s, "Opens", -6590.0, -6553.0, 0.0, "FESTIVAL THU–SAT\nBooths shuttered Sun–Wed")
    poster(s, "PosterTall", -6608.5, -6554.0, 0.0, "base:tolvermill_fest_tall", 1.8)
    poster(s, "PosterWide", -6584.0, -6554.0, 0.0, "base:tolvermill_festival_wide", 1.0)
    for side, ad in ((-1, "base:wendwater_wide"), (1, "base:wendwater_drawn_wide")):      # the sponsor's banners, either side of the pavilion's front
        event(s, "Banner%s" % ("West" if side < 0 else "East"), -6600.0 + side * 10.4, -6596.5, [("poster", "Banner", (0, 0, 0, 0), {"ad": ad, "high": 1.1, "middle": 2.4})])
    event(s, "InfoStall", -6589.5, -6572.0, [("bits", "Stall", (0, 0, 0, 0), {"boxes": [
        box((2.4, 0.95, 0.7), (0, 0.475, 0), "#2f6f73", name="Desk"), box((0.08, 2.4, 0.08), (-1.15, 1.2, -0.3), TIMBER_DARK, solid=False), box((0.08, 2.4, 0.08), (1.15, 1.2, -0.3), TIMBER_DARK, solid=False),
        box((2.4, 0.5, 0.06), (0, 2.2, -0.3), "#f2ead8", solid=False)]}),
        ("words", "InfoWords", (0, 2.2, -0.26, 0), {"text": "FESTIVAL INFORMATION", "pixel_size": 0.0055})])
    event(s, "CiderStall", -6597.0, -6599.5, [("bits", "Stall", (0, 0, 0, 0), {"boxes": [
        box((2.6, 0.9, 0.8), (0, 0.45, 0), TIMBER, name="Table"), box((2.7, 0.05, 0.95), (0, 0.93, 0), "#e6d9b8", solid=False),
        box((0.5, 0.3, 0.4), (-0.9, 1.1, 0), "#8a6a48", solid=False), box((0.4, 0.12, 0.3), (-0.9, 1.27, 0), "#b3261e", solid=False),
        box((0.5, 0.3, 0.4), (-0.3, 1.1, 0), "#8a6a48", solid=False), box((0.4, 0.12, 0.3), (-0.3, 1.27, 0), "#6f9a3a", solid=False),
        box((0.3, 0.42, 0.3), (0.75, 1.17, 0), "#b06a2c", solid=False)]})])
    C(s, -6632.0, -6610.0, 0, 1, 0)
    C(s, -6632.0, -6598.0, 0, 0, 2)

    s = at(-66, -65, "Wend County Fairground: the midway")
    s["ground"] = WORN
    s["level"] = True
    P(s, "Midway", -6630, -6532, -6566, -6468, GRAVEL)           # (the square's edges slope down to its neighbours)
    for n, (x, z, deg) in enumerate(((-6620, -6528, 90), (-6620, -6505, 90), (-6620, -6482, 90), (-6578, -6528, -90), (-6578, -6505, -90), (-6578, -6482, -90))):
        M(s, "Booth%d" % (n + 1), "kit_fair_stand_painted", x, z, deg)
        event(s, "Shutter%d" % (n + 1), x + (2.85 if deg == 90 else -2.85), z, [("bits", "Board", (0, 0, 0, 0), {"boxes": [box((0.12, 1.3, 4.2), (0, 1.55, 0), "#6f6a5f", name="Shutter")]})], when=False)
    event(s, "BigWheel", -6599.0, -6479.0, [("ride", "Ride", (0, 0, 0, 0), {"part": "wheel", "axis": (0, 0, 1), "rpm": 1.2, "upright": "gondola_", "model": "kit_carnival_wheel"})])
    event(s, "Spinner", -6599.0, -6504.0, [("ride", "Ride", (0, 0, 0, 0), {"part": "ring", "axis": (0, 1, 0), "rpm": 5.0, "upright": "", "model": "kit_carnival_spinner"})])
    # the strings go from pole to pole and down to the booths' roofs, round the big wheel and over the spinner
    event(s, "MidwayLights", -6599.0, -6504.0, [("string_lights", "Strings", (0, 0, 0, 0), {"runs": [
        [[-7, 5.75, -36], [7, 5.75, -12]], [[7, 5.75, -12], [-7, 5.75, 12]], [[-7, 5.75, -36], [-18, 3.75, -24]], [[7, 5.75, -12], [18, 3.75, -1]],
        [[-7, 5.75, 12], [-18, 3.75, 22]], [[7, 5.75, 36], [18, 3.75, 22]]]})])
    M(s, "Shelter", "kit_park_shelter_painted", -6641.0, -6505.0, 90.0)
    for n, (x, z) in enumerate(((-6606, -6540), (-6592, -6516), (-6606, -6492), (-6592, -6468))):
        B(s, "Pole%d" % (n + 1), x, z, [box((0.2, 6.0, 0.2), (0, 3.0, 0), TIMBER_DARK), box((0.9, 0.08, 0.08), (0, 5.7, 0), TIMBER_DARK),
                                        box((0.14, 0.2, 0.14), (-0.4, 5.55, 0), "#ffe2a0", solid=False), box((0.14, 0.2, 0.14), (0.4, 5.55, 0), "#ffe2a0", solid=False)])
    C(s, -6568.0, -6470.0, 90, 4, 5)
    T(s, OAKS, 8, -6649, -6548, -6645, -6452, 6615, 8.0, (9, 13))

    s = at(-65, -65, "Wend County Fairground: the lawn")
    for n, x in enumerate((-6512.0, -6486.0)):                # two tie-up piers out from the basin's south bank
        B(s, "Pier%d" % (n + 1), x, -6505.0, [box((2.4, 0.2, 12.0), (0, 0.8, -13.0), TIMBER, name="Deck")] +
          [box((0.25, 5.8, 0.25), (side, -2.2, z), TIMBER_DARK, name="Pile") for side in (-1.05, 1.05) for z in (-18.0, -12.0, -8.0)], stand=0.0)
        top = (4.15, 3.62)[n]                               # the bank's lip over each
        run, drop = 6.5, top - 0.9                            # a flat landing over the lip (the ground dips there), then a gangway down
        B(s, "Gangway%d" % (n + 1), x, -6505.0, [box((2.0, 0.2, 4.0), (0, top - 0.1, 1.0), TIMBER, name="Landing"),
                                                box((2.0, 0.2, math.hypot(run, drop)), (0, (top + 0.9) / 2 - 0.1, -1.0 - run / 2), TIMBER,
                                                    pitch=-math.degrees(math.atan2(drop, run)), name="Gang")], stand=0.0)
    for n, (x, z, deg) in enumerate(((-6527.0, -6485.0, 55.0), (-6498.0, -6483.0, -50.0))):     # the boat show: two classic runabouts on cradles
        event(s, "Cradle%d" % (n + 1), x, z, [("bits", "Boat", (0, 0, 0, 0), {"boxes": [
            box((2.0, 0.9, 0.2), (0, 0.05, bz), TIMBER) for bz in (-1.6, 0.9)] + [box((0.16, 0.5, 0.2), (side * 0.98, 0.7, bz), TIMBER_DARK) for side in (-1, 1) for bz in (-1.6, 0.9)],
            "models": [{"model": "res://mods/base/models/wooden_runabout.glb", "at": [0, 0.5, 0], "yaw": 0, "solid": [2.1, 0.9, 5.8], "name": "Runabout"}]})], deg=deg)
    C(s, -6540.0, -6480.0, 0, 1, 2)
    T(s, OAKS, 4, -6548, -6462, -6470, -6452, 6516, 12.0)

    s = at(-64, -65, "Tolvermill: the boat yard")
    M(s, "BoatShed", "oxgate_river_boat_shed", -6410.0, -6482.0, 0.0)
    P(s, "TurnAround", -6440, -6488, -6420, -6468, GRAVEL)
    C(s, -6430.0, -6478.0, 90, 1, 5)
    T(s, MIXED, 16, -6390, -6548, -6354, -6452, 6415, 6.0, (8, 13))

    s = at(-65, -66, "Tolvermill: Launch 2")
    # The ramp: the plain kit_boat_ramp is 18 materials, so it is poured here, down the basin's west end. TODO a painted ramp.
    # (each with a flat landing over the basin's lip, where the ground dips before it falls away)
    B(s, "Ramp", -6516.0, -6575.0, [box((3.5, 0.4, 7.0), (-9.75, 2.82, 0), CONCRETE, name="RampHead"),
                                    box((7.0, 0.4, math.hypot(17.0, 4.02)), (0.5, 0.81, 0), CONCRETE, yaw=90, pitch=math.degrees(math.atan2(4.02, 17.0)), name="RampSlab")], stand=0.0)
    B(s, "Gangway", -6511.6, -6549.0, [box((3.5, 0.2, 2.2), (-14.15, 3.26, 0), TIMBER, name="Landing"),
                                       box((2.2, 0.2, math.hypot(26.0, 2.36)), (0.6, 2.08, 0), TIMBER, yaw=90, pitch=math.degrees(math.atan2(2.36, 26.0)), name="Gang")], stand=0.0)
    B(s, "Boardwalk", -6497.0, -6560.0, [box((2.6, 0.2, 26.0), (0, 0.9, 0), TIMBER, name="Walk")] +
      [box((0.25, 6.0, 0.25), (0, -2.1, z), TIMBER_DARK, name="Pile") for z in (-12.0, -6.0, 0.0, 6.0, 12.0)], stand=0.0)
    M(s, "Boathouse", "mill_boathouse_painted", -6531.0, -6558.0, 90.0)
    M(s, "Slips", "nw_covered_boat_slips_painted", -6482.0, -6578.0, 0.0, keep=0.0)
    # the festival's three boats, here all week: the ferry along the boardwalk, the skiff and the runabout in the slips
    s["boats"] += [(-6493.6, -6553.0, 0.0, "base:river_ferry"), (-6486.0, -6566.0, 180.0, "base:aluminum_skiff"), (-6478.0, -6566.0, 180.0, "base:wooden_runabout")]
    P(s, "LaunchApron", -6540, -6586, -6526, -6564, GRAVEL)
    sign(s, "LaunchSign", -6532.0, -6592.0, 90.0, "PUBLIC BOAT LAUNCH 2\nTrucks and trailers only past here")
    C(s, -6540.0, -6600.0, 90, 1, 3)
    C(s, -6540.0, -6608.0, 90, 0, 1)

    s = at(-64, -66, "Tolvermill: the wharf")
    # The wharf stands on the mill's banks (BANK_TOP), which cover the ground here: each thing is stood at that height,
    # and between the banks' own trees (the mill's check, tools/mill_place.gd, wants each tree on open ground).
    M(s, "Wharf_Bait", STANDIN["boatyard"], -6423.0, -6600.0, 0.0, stand=BANK_TOP)
    M(s, "Wharf_Tap", STANDIN["cider_house"], -6404.0, -6575.0, -90.0, stand=BANK_TOP)
    M(s, "FerryShelter", "ferry_shelter", -6415.0, -6563.0, 0.0, stand=BANK_TOP)
    M(s, "FerryBoard", "ferry_board", -6408.0, -6563.0, 0.0, stand=BANK_TOP)
    M(s, "Pier", "kit_water_fishing_pier", -6376.0, -6592.0, -90.0, keep=0.0)
    sign(s, "BaitSign", -6440.0, -6590.0, 0.0, "WENDWATER MARINE & BAIT —\nSLIPS, TACKLE & SKIFF RENTALS", wide=3.0, stand=BANK_TOP)
    sign(s, "TapSign", -6417.0, -6572.0, -90.0, "MILL BANK TAP & CIDER —\nLOCAL ORCHARD PRESS", stand=BANK_TOP)
    C(s, -6446.0, -6556.0, 0, 1, 4)
    return S


# ---- the mill's own square: only what walaby asked to add, in the mill set's own frame ------------------------------
# (the set stands turned to the river: x across it, +x the north-east bank, z along the flow; y up from the creek's bed)
def mill_bits():
    boxes, models = [], []
    for apron, x in (("East", 50.0), ("West", -41.8)):
        for n, z in enumerate((-11.3, -9.5, -7.7)):          # 1.8 m apart: a person and a bike pass, a sedan (1.8 m wide) does not
            models.append({"model": "res://mods/base/models/kit_lot_bollard.glb", "at": [x, 6.5 if apron == "East" else 6.5, z], "yaw": 0,
                           "hide": ["Gate"], "solid": [0.16, 1.0, 0.16], "name": "%sBollard%d" % (apron, n + 1)})
    # the flour counter on the mill's porch (the porch's deck 0.3 over the street's 4.3; mill frame (x, z) = set (56 + z, 4.5 - x))
    cx, cz = 56.0 + 6.0, 4.5 - 1.4
    boxes += [{"size": [0.7, 1.0, 2.2], "at": [cx, 5.1, cz], "color": TIMBER, "name": "FlourCounter"},
              {"size": [0.8, 0.08, 2.35], "at": [cx, 5.64, cz], "color": TIMBER_DARK, "solid": False}]
    for n, (dz, h) in enumerate(((-1.5, 0.55), (-1.95, 0.7), (-1.7, 0.4))):
        boxes.append({"size": [0.45, h, 0.34], "at": [cx + (0.25 if n == 2 else 0.0), 4.6 + h / 2, cz + dz], "color": SACK, "name": "FlourSack%d" % (n + 1)})
    for n, z in enumerate((27.0, 32.0)):                     # two benches on the east bank over the falls, clear of the porch walk
        models.append({"model": "res://mods/base/models/bench.glb", "at": [62.0, 4.3, z], "yaw": -90, "solid": [0.6, 0.5, 1.8], "name": "OverlookBench%d" % (n + 1)})
    offer = {"label": "Ask about the flour", "at": [cx + 0.9, 5.2, cz], "answer": "Stone-ground here since 1808. Sacks go out Thursdays."}
    words = [{"name": "NwFlourWords", "text": "TOLVERMILL FLOUR —\nFAMILY GROUND SINCE 1808 —\nINDEPENDENT", "at": [cx + 0.42, 5.3, cz], "yaw": 90, "ink": "Color(0.95, 0.93, 0.85, 1)", "size": 0.0032}]
    for apron, x, out in (("East", 50.0, 1), ("West", -41.8, -1)):     # beside the bollards, read by whoever comes up to them
        z = -13.4
        boxes += [{"size": [0.1, 3.0, 0.1], "at": [x, 6.5, z + side], "color": TIMBER_DARK} for side in (-1.0, 1.0)]
        boxes.append({"size": [0.06, 0.92, 2.4], "at": [x, 7.9, z], "color": "#e9e4d2", "name": "%sBollardBoard" % apron})
        words.append({"name": "NwBollardWords" + apron, "text": "MILL GROUNDS —\nFOOT & BIKE TRAFFIC ONLY —\nNO MOTOR VEHICLES", "at": [x + 0.05 * out, 7.9, z], "yaw": 90 * out,
                      "ink": "Color(0.12, 0.11, 0.1, 1)", "size": 0.005})
    return boxes, models, offer, words


def num(v):
    return "%g" % (round(v, 3) + 0.0)


def xf(x, y, z, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return "transform = Transform3D(%s, 0, %s, 0, 1, 0, %s, 0, %s, %s, %s, %s)" % (num(c), num(s), num(-s), num(c), num(x), num(y), num(z))


def num4(v):
    return "%g" % round(v, 5)


def gd(v):
    """A value as a .tscn writes it."""
    return json.dumps(v, ensure_ascii=False)


def name_of(k):
    return "nw_%d_%d" % (-k[0], -k[1])


_glb = {}


def glb(model):
    """{"box": (lo, hi), "mats": [names of the materials its meshes use], "far": bool, "path": ...}"""
    if model not in _glb:
        path = os.path.join(MODELS, model + ".glb")
        data = open(path, "rb").read()
        j = json.loads(data[20:20 + struct.unpack("<I", data[12:16])[0]])
        used, lo, hi = set(), [1e9] * 3, [-1e9] * 3

        def walk(i, parent):
            node = j["nodes"][i]
            t, scale, q = node.get("translation", [0, 0, 0]), node.get("scale", [1, 1, 1]), node.get("rotation", [0, 0, 0, 1])

            def move(p):
                x, y, z = (p[n] * scale[n] for n in range(3))
                qx, qy, qz, qw = q
                tx, ty, tz = 2 * (qy * z - qz * y), 2 * (qz * x - qx * z), 2 * (qx * y - qy * x)
                return parent((x + qw * tx + qy * tz - qz * ty + t[0], y + qw * ty + qz * tx - qx * tz + t[1], z + qw * tz + qx * ty - qy * tx + t[2]))

            if "mesh" in node and "colonly" not in node.get("name", ""):
                for prim in j["meshes"][node["mesh"]]["primitives"]:
                    used.add(prim.get("material"))
                    a = j["accessors"][prim["attributes"]["POSITION"]]
                    for c in range(8):
                        p = move([a["max" if c >> n & 1 else "min"][n] for n in range(3)])
                        for n in range(3):
                            lo[n], hi[n] = min(lo[n], p[n]), max(hi[n], p[n])
            for child in node.get("children", []):
                walk(child, move)

        for i in j["scenes"][j.get("scene", 0)]["nodes"]:
            walk(i, lambda p: p)
        _glb[model] = {"box": (lo, hi), "mats": [j["materials"][m].get("name", "") for m in used if m is not None],
                       "far": os.path.exists(os.path.join(MODELS, model + "_far.glb"))}
    return _glb[model]


def footprint(m):
    """The four corners on the ground of a placed model."""
    (x0, _, z0), (x1, _, z1) = glb(m["model"])["box"]
    c, s = math.cos(math.radians(m["deg"])), math.sin(math.radians(m["deg"]))
    return [(m["x"] + c * a + s * b, m["z"] - s * a + c * b) for a, b in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]


def meet(p, q, by=0.05):
    """Two convex shapes overlap by more than `by` m."""
    for shape in (p, q):
        for a, b in zip(shape, shape[1:] + shape[:1]):
            nx, nz = b[1] - a[1], a[0] - b[0]
            length = math.hypot(nx, nz) or 1.0
            u, v = [(x * nx + z * nz) / length for x, z in p], [(x * nx + z * nz) / length for x, z in q]
            if max(u) < min(v) + by or max(v) < min(u) + by:
                return False
    return True


def to_segment(p, a, b):
    length = math.dist(a, b) or 1.0
    t = max(0.0, min(1.0, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / length ** 2))
    return math.dist(p, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))


def shape_to_road(shape, a, b):
    """How near a footprint comes to a road's middle line, metres (0 where the line runs into it)."""
    n = max(1, int(math.dist(a, b)))
    for i in range(n + 1):
        p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
        if abs(p[0] - shape[0][0]) < 80 and abs(p[1] - shape[0][1]) < 80 and meet(shape, [(p[0] - .1, p[1] - .1), (p[0] + .1, p[1] - .1), (p[0] + .1, p[1] + .1), (p[0] - .1, p[1] + .1)], 0.0):
            return 0.0
    return min(min(to_segment(p, a, b) for p in shape), min(min(to_segment(a if k == 0 else b, shape[i], shape[(i + 1) % 4]) for i in range(4)) for k in range(2)))


def roads():
    ways = json.load(open(MAP, encoding="utf-8"))["ways"]
    return [(w["name"], (a[0], a[1]), (b[0], b[1])) for w in ways if w["name"] in ROAD_NAMES for a, b in zip(w["run"], w["run"][1:])]


def old_village():
    """The footprints of the village that already stands in the mill's block (mods/base/blocks/mill_falls.tscn)."""
    text = open(os.path.join(BLOCKS, "mill_falls.tscn"), encoding="utf-8").read()
    turn = [float(v) for v in re.search(r'\[node name="MillFalls"[^\n]*\n[^\n]*Transform3D\(([^)]*)\)', text).group(1).split(",")]
    out = []

    def world(x, z):
        return (-6400 + turn[9] + turn[0] * x + turn[2] * z, -6700 + turn[11] + turn[6] * x + turn[8] * z)

    for b in json.loads(re.search(r"^buildings = (\[.*\])$", text, re.M).group(1)):
        x, _, z = b["pos"]
        w, _, d = b["size"]
        out.append((b["id"], [world(x + sx * w / 2, z + sz * d / 2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
    out.append(("mill", [world(56 + z, 4.5 - x) for x, z in ((-7, -5.5), (11, -5.5), (11, 9), (-7, 9))]))
    return out


def poster_node(name, parent, place, script, ad, high, middle=1.6, legs=True):
    """A poster's lines in a scene (make_nw_outcroppings.py and make_nw_river_and_rural.py write theirs with this too)."""
    return ['[node name="%s" type="Node3D" parent="%s"]' % (name, parent), place, 'script = ExtResource("%s")' % script, 'ad = "%s"' % ad,
            'high = %s' % num(high), 'middle = %s' % num(middle), 'legs = %s' % ("true" if legs else "false"), 'metadata/pad = false', '']


# ---- writing -------------------------------------------------------------------------------------------------------
def scene(k, s):
    name, cx, cz = name_of(k), k[0] * CELL, k[1] * CELL
    parts = [p for e in s["events"] for p in e[5]]
    used = sorted({m["model"] for m in s["models"]} | {p[3]["model"] for p in parts if p[0] == "ride"})
    scripts = ["block", "paint", "spawn", "bits", "clock", "stand_at"] + sorted(({"poster"} if s["posters"] else set()) | ({"event"} if parts else set()) | {p[0] for p in parts if p[0] not in ("bits", "words")})
    scatter = [dict(kind, kind="tree", count=c, area=[round(a[0] - cx, 1), round(a[1] - cz, 1), round(a[2] - cx, 1), round(a[3] - cz, 1)], gap=g, seed=sd, height=list(h), clear=[])
               for kind, c, a, g, sd, h in s["trees"]]
    o = ['[gd_scene format=3]', '']
    o += ['[ext_resource type="Script" path="res://core/blocks/%s.gd" id="%s"]' % (f, f) for f in scripts]
    o += ['[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (g, g) for g in used]
    o += ['', '[node name="%s" type="Node3D"]' % name, 'script = ExtResource("block")', 'title = "%s"' % s["title"], 'ground_color = %s' % s["ground"],
          'level = %s' % ("true" if s["level"] else "false"),
          'more = ' + json.dumps({"roads": False, "pavement_ring": False, "land_ground": True, "paint_reach": 50, "scatter": scatter}),
          'metadata/_about = "A square of Tolvermill, Wend County (docs/towns/nw_tolvermill_blocks.md). Written by tools/make_nw_tolvermill.py: do not edit by hand."',
          '', '[node name="Paint" type="Node3D" parent="."]', '']
    for n, (x0, z0, x1, z1), colour in s["paint"]:
        x0, x1 = max(-50.0, x0 - cx), min(50.0, x1 - cx)
        z0, z1 = max(-50.0, z0 - cz), min(50.0, z1 - cz)
        o += ['[node name="%s" type="Node3D" parent="Paint"]' % n, xf((x0 + x1) / 2, 0, (z0 + z1) / 2, 0),
              'script = ExtResource("paint")', 'size = Vector2(%s, %s)' % (num(x1 - x0), num(z1 - z0)), 'color = %s' % colour, '']
    o += ['[node name="Buildings" type="Node3D" parent="."]', '']
    for m in s["models"]:
        model = m["model"]
        height = m.get("stand", m.get("keep"))
        parent, place = "Buildings", xf(m["x"] - cx, 0, m["z"] - cz, m["deg"])
        if height is not None:                            # held at a height over the sea, whatever the land under it does
            o += ['[node name="At%s" type="Node3D" parent="Buildings"]' % m["name"], place, 'script = ExtResource("stand_at")', 'height = %s' % num(height), 'metadata/pad = false', '']
            parent, place = "Buildings/At" + m["name"], xf(0, 0, 0, 0)
        o += ['[node name="%s" parent="%s" instance=ExtResource("%s")]' % (m["name"], parent, model), place]
        if model in FLAT or height is not None:
            o += ['metadata/pad = false']
        else:
            o += ['metadata/pad = "%s"' % m["name"].lower(), 'metadata/height = %s' % num(glb(model)["box"][1][1]), 'metadata/walk_in = true']
        if m.get("tint"):
            o += ['metadata/wall_tint = "%s"' % m["tint"]]
        o += ['']
        if m.get("glow"):
            o += ['[node name="Glow" type="OmniLight3D" parent="Buildings/%s"]' % m["name"], xf(0, 2.6, 5.4, 0),
                  'light_color = Color(1, 0.78, 0.5, 1)', 'light_energy = 1.4', 'omni_range = 9.0', '']
    for of, (x, y, z) in s["clock"]:
        o += ['[node name="Clock" type="Node3D" parent="Buildings/%s"]' % of, xf(x, y, z, 0), 'script = ExtResource("clock")', 'radius = 0.55', 'ahead = 4.0', '']
    o += ['[node name="Bits" type="Node3D" parent="."]', '']
    for b in s["bits"]:
        parent, place = "Bits", xf(b["x"] - cx, b["y"], b["z"] - cz, b["deg"])
        if b["stand"] is not None:
            o += ['[node name="At%s" type="Node3D" parent="Bits"]' % b["name"], place, 'script = ExtResource("stand_at")', 'height = %s' % num(b["stand"]), 'metadata/pad = false', '']
            parent, place = "Bits/At" + b["name"], xf(0, b["y"], 0, 0)
        o += ['[node name="%s" type="Node3D" parent="%s"]' % (b["name"], parent), place,
              'script = ExtResource("bits")', 'boxes = %s' % gd(b["boxes"]), 'models = %s' % gd(b["models"]), 'offer = %s' % gd(b["offer"]), 'metadata/pad = false', '']
    for w in s["signs"]:
        c, sn = math.cos(math.radians(w["deg"])), math.sin(math.radians(w["deg"]))
        if w["of"]:                                       # on its own board, so that they stand at one height on any ground
            where, place = "Bits/" + ("At%s/%s" % (w["of"], w["of"]) if w["stand"] is not None else w["of"]), xf(0, w["y"], -0.02, 0)
        else:
            where, place = ".", xf(w["x"] - cx + sn * 0.16, w["y"], w["z"] - cz + c * 0.16, w["deg"])
        longest = max(len(line) for line in w["text"].split("\n"))
        o += ['[node name="%s" type="Label3D" parent="%s"]' % (w["name"], where), place,
              'pixel_size = %s' % num(min(w.get("size", 0.006), (w["wide"] - 0.15) / (longest * 18.0))), 'shaded = true', 'double_sided = false',
              'modulate = Color(0.12, 0.11, 0.1, 1)' if w["of"] else 'modulate = Color(0.95, 0.93, 0.85, 1)', 'outline_size = 0', 'font_size = 32',
              'text = %s' % gd(w["text"]), 'metadata/pad = false', '']
    for n, x, z, deg, ad, high in s["posters"]:
        o += poster_node(n, "Bits", xf(x - cx, 0, z - cz, deg), "poster", ad, high)
    for n, x, z, deg, when, inside in s["events"]:
        o += ['[node name="%s" type="Node3D" parent="Bits"]' % n, xf(x - cx, 0, z - cz, deg), 'script = ExtResource("event")', 'event = "%s"' % FESTIVAL,
              'shown_when = %s' % ("true" if when else "false"), 'metadata/pad = false', '']
        for kind, called, at, given in inside:
            if kind == "words":
                o += ['[node name="%s" type="Label3D" parent="Bits/%s"]' % (called, n), xf(*at), 'pixel_size = %s' % given["pixel_size"], 'double_sided = false',
                      'modulate = Color(0.17, 0.15, 0.14, 1)', 'outline_size = 0', 'font_size = 32', 'text = %s' % gd(given["text"]), '']
                continue
            o += ['[node name="%s" type="Node3D" parent="Bits/%s"]' % (called, n), xf(*at), 'script = ExtResource("%s")' % kind]
            o += ['%s = %s' % (k, "Vector3(%s, %s, %s)" % v if isinstance(v, tuple) else gd(v)) for k, v in given.items() if k != "model"] + ['']
            if kind == "ride":
                o += ['[node name="Model" parent="Bits/%s/%s" instance=ExtResource("%s")]' % (n, called, given["model"]), '']
    o += ['[node name="Vehicles" type="Node3D" parent="."]', '']
    for n, (x, z, deg, kind, colour) in enumerate(s["cars"]):
        o += ['[node name="Car%d" type="Node3D" parent="Vehicles"]' % (n + 1), xf(x - cx, 0.3, z - cz, deg), 'script = ExtResource("spawn")',
              'thing = "%s"' % CAR_TYPES[kind], 'use_color = true', 'color = %s' % COLOURS[colour], '']
    o += ['[node name="Boats" type="Node3D" parent="."]', '']
    for n, (x, z, deg, thing) in enumerate(s["boats"]):
        o += ['[node name="Berth%d" type="Node3D" parent="Boats"]' % (n + 1), xf(x - cx, 0.4, z - cz, deg), 'script = ExtResource("spawn")', 'thing = "%s"' % thing, '']
    return "\n".join(o)


def mill_scene(text):
    """mill_falls.tscn with our one node under its set, and nothing else changed (ours is taken out first)."""
    text = re.sub(r'\n\[ext_resource type="Script" path="res://core/blocks/bits\.gd" id="nw_bits"\]', "", text)
    text = re.sub(r'\n*\[node name="Nw(?:Additions|FlourWords|BollardWords\w*|FlourPoster)"[^\n]*\n(?:(?!\[)[^\n]*\n?)*', "\n", text).rstrip("\n") + "\n"
    boxes, models, offer, words = mill_bits()
    lines = text.split("\n")
    last = max(n for n, line in enumerate(lines) if line.startswith("[ext_resource"))
    lines.insert(last + 1, '[ext_resource type="Script" path="res://core/blocks/bits.gd" id="nw_bits"]')
    if 'id="nw_poster"' not in text:
        lines.insert(last + 2, '[ext_resource type="Script" path="res://core/blocks/poster.gd" id="nw_poster"]')
    ours = ['', '[node name="NwAdditions" type="Node3D" parent="MillFalls"]', 'script = ExtResource("nw_bits")', 'boxes = %s' % gd(boxes), 'models = %s' % gd(models),
            'offer = %s' % gd(offer), '']
    for w in words:
        ours += ['[node name="%s" type="Label3D" parent="MillFalls"]' % w["name"], xf(*w["at"], w["yaw"]), 'pixel_size = %s' % num4(w["size"]), 'shaded = true',
                 'double_sided = false', 'modulate = %s' % w["ink"], 'outline_size = 0', 'font_size = 32', 'text = %s' % gd(w["text"]), '']
    ours += poster_node("NwFlourPoster", "MillFalls", xf(61.75, 5.68, 3.1, 90), "nw_poster", "base:tolvermill_flour_wide", 0.6, 0.55)      # standing on the counter's top
    return "\n".join(lines).rstrip("\n") + "\n" + "\n".join(ours)


SQUARES = sorted(build().keys()) + [(-64, -67)]


def cells():
    """The map's cells for Tolvermill's own squares (tools/make_region.py)."""
    return [{"at": list(k), "block": "base:" + name_of(k)} for k in sorted(build()) if os.path.exists(os.path.join(BLOCKS, name_of(k) + ".tscn"))]


# ---- the checks ----------------------------------------------------------------------------------------------------
def check(S):
    bad = []
    if BREAK == "road":
        M(S[(-62, -69)], "Stray", "kit_shed_painted", -6247.0, -6880.0)
    if BREAK == "cars":
        for n in range(8):
            C(S[(-63, -69)], -6340 + n * 7, -6930, 0)
    if BREAK == "near":
        for i in (-63, -62):
            for j in (-69, -68):
                for n in range(3):
                    C(S[(i, j)], -6250 + (6 + n * 4) * (1 if i == -62 else -1), -6850 + (12 if j == -68 else -12), 0)
    if BREAK == "mats":
        M(S[(-61, -67)], "Stray", "mill_church", -6080.0, -6725.0)
    if BREAK == "words":
        sign(S[(-61, -67)], "Stray", -6100.0, -6720.0, 0.0, "DAIRY CAR PARK")
    if BREAK == "overlap":
        M(S[(-62, -67)], "Stray", "kit_shed_painted", -6222.0, -6722.0)
    if BREAK == "gap":
        S.pop((-60, -70))
    if len(S) != 22:
        bad.append("%d squares beside the mill's, not 22" % len(S))
    ways = roads()
    if not all(any(n == name for n, _, _ in ways) for name in ROAD_NAMES):
        bad.append("a road of the four is not in the map")
    village = old_village()
    cars, shapes, placed = [], [], {}
    for k, s in sorted(S.items()):
        name, cx, cz = name_of(k), k[0] * CELL, k[1] * CELL
        if len(s["paint"]) > 40:
            bad.append("%s has %d paint rectangles (40 at most)" % (name, len(s["paint"])))
        if len(s["cars"]) > CARS_SQUARE:
            bad.append("%s has %d parked cars" % (name, len(s["cars"])))
        cars += [(x, z) for x, z, *_ in s["cars"]]
        for m in s["models"]:
            model, who = m["model"], "%s %s (%s)" % (name, m["name"], m["model"])
            g, shape = glb(model), footprint(m)
            placed[model] = g
            if len(g["mats"]) >= 13:
                bad.append("%s is %d materials" % (who, len(g["mats"])))
            if model not in PROPS:
                if len(g["mats"]) > 2 or (len(g["mats"]) == 2 and not any(w in " ".join(g["mats"]) for w in ("glass", "door", "wall"))):
                    bad.append("%s is not one painted sheet: %s" % (who, ", ".join(g["mats"])))
                if not g["far"]:
                    bad.append("%s has no far version" % who)
            if any(abs(p[0] - cx) > 50.5 or abs(p[1] - cz) > 50.5 for p in shape):
                bad.append("%s reaches past its square" % who)
            for road, a, b in ways:
                if shape_to_road(shape, a, b) < ROAD_CLEAR:
                    bad.append("%s is within %g m of %s" % (who, ROAD_CLEAR, road))
                    break
            bad += ["%s stands on the old village's %s" % (who, v) for v, q in village if meet(shape, q, 0.1)]
            bad += ["%s overlaps %s" % (who, other) for other, q, om in shapes if model not in FLAT and om not in FLAT and meet(shape, q, 0.1)]
            shapes.append((who, shape, model))
        for x, z, deg, *_ in s["cars"]:
            car = footprint_box(x, z, deg, 0.9, 2.1)
            for who, q, om in shapes:
                if om not in FLAT and meet(car, q, 0.1):
                    bad.append("%s's car at (%g, %g) is in %s" % (name, x, z, who))
        for w in s["signs"]:
            bad += ['%s: a sign says "%s"' % (name, word) for word in BAD_WORDS if re.search(r"\b%s\b" % re.escape(word), w["text"].lower())]
        for b in s["bits"]:
            if b["offer"]:
                bad += ['%s: an answer says "%s"' % (name, word) for word in BAD_WORDS if re.search(r"\b%s\b" % re.escape(word), json.dumps(b["offer"]).lower())]
        for b in s["bits"] + [{"x": e[1], "z": e[2], "name": e[0]} for e in s["events"]] + [{"x": q[1], "z": q[2], "name": q[0]} for q in s["posters"]]:
            p = (b["x"], b["z"])
            for road, a, c in ways:
                if to_segment(p, a, c) < ROAD_CLEAR:
                    bad.append("%s %s is within %g m of %s" % (name, b["name"], ROAD_CLEAR, road))
    _, _, offer, words = mill_bits()
    bad += ['the flour counter says "%s"' % w for w in BAD_WORDS if re.search(r"\b%s\b" % re.escape(w), (offer["answer"] + " ".join(w["text"] for w in words) + offer["label"]).lower())]
    if len(cars) > CARS_ALL:
        bad.append("%d parked cars in all (%d at most)" % (len(cars), CARS_ALL))
    most = max((sum(math.dist(a, b) <= NEAR for b in cars) for a in cars), default=0)
    if most > CARS_NEAR:
        bad.append("%d parked cars within %g m of one another (%d at most)" % (most, NEAR, CARS_NEAR))
    for line in bad:
        print("  " + line)
    tally = "%d squares and the mill's, %d models, %d kinds, %d parked cars, %d within %g m at most" % (
        len(S), sum(len(s["models"]) for s in S.values()), len(placed), len(cars), most, NEAR)
    print("NW_TOLVERMILL: %s (%s%s)" % ("FAIL" if bad else "PASS", tally, ", %d faults" % len(bad) if bad else ""))
    return not bad


def earthworks():
    """The boat basin (tools/make_region.py)."""
    return [{"name": "nw_boat_basin", "kind": "works", "ways": [], "face": 10.0, "bare": True,     # (the land stands 9.3 m over the bed at its south-west corner: inward of the rim, so nothing on the rim moves)
             "levels": [{"how": "set", "y": BASIN_BED, "line": [[x, z] for x, z in BASIN]}], "ramps": []}]


def footprint_box(x, z, deg, hw, hl):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(x + c * a + s * b, z - s * a + c * b) for a, b in ((-hw, -hl), (hw, -hl), (hw, hl), (-hw, hl))]


def main():
    S = build()
    if CHECK_ONLY:
        sys.exit(0 if check(S) else 1)
    files = {os.path.join(BLOCKS, name_of(k) + ".tscn"): scene(k, s) for k, s in S.items()}
    mill = os.path.join(BLOCKS, "mill_falls.tscn")
    was = open(mill, encoding="utf-8").read()
    files[mill] = mill_scene(was)
    why = all_or_nothing.put(files, lambda _: [] if check(S) else ["the checks failed: nothing is written"], read={mill: was})
    if why:
        print("\n".join(why))
    sys.exit(1 if why else 0)


if __name__ == "__main__":
    main()
