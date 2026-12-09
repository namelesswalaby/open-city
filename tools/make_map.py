"""Writes mods/base/maps/city.json: the town, the country round it and the uplands north
of it, 2.9 km across and 4 km from north to south.

Run:  python tools/make_map.py
The picture of the map (GRID), the roads and the hills (HILLS, and UPLAND_HILLS for the
uplands) are the things to edit.

The south-west corner of the picture is the old island (the first map, 1.3 km across): its
blocks, the way each is turned and the height of every junction are kept exactly as they
were (OLD_TURNS, OLD_HEIGHTS), so everything that was built on it stands where it stood.
North and east of it, what used to be sea is now land.
"""
import json, math, os, random

OUT = os.path.join(os.path.dirname(__file__), "..", "mods", "base", "maps", "city.json")

LEGEND = {
    "~": "base:shore", "T": "base:terrace", "D": "base:depot", "P": "base:park", "B": "base:block_one",
    "O": "base:towers", "M": "base:offices", "S": "base:shops", "H": "base:houses", "W": "base:docks",
    "F": "base:field", "X": "base:woods",
    "C": "base:town_hall", "K": "base:police_station", "E": "base:fire_station", "A": "base:hospital", "L": "base:school",
    # the wider town's districts (tools/make_districts.py)
    "U": "base:bungalows", "Y": "base:estate", "R": "base:retail", "I": "base:works", "G": "base:warehouses",
    "V": "base:terminal", "N": "base:farm", "Q": "base:village_green", "J": "base:filling_station", "Z": "base:sports_ground",
    # the airport (tools/make_airport.py): its blocks are drawn as they lie and are never turned
    "a": "base:air_belt", "h": "base:hangars", "p": "base:air_carpark", "t": "base:air_terminal",
    "n": "base:apron", "x": "base:taxiway", "k": "base:taxiway_link",
    "r": "base:runway", "j": "base:runway_link", "w": "base:runway_west", "e": "base:runway_east", "g": "base:airfield",
    # the uplands (tools/make_uplands.py)
    "m": "base:moor", "c": "base:crags", "f": "base:forestry", "s": "base:summit", "v": "base:viewpoint",
    "=": "base:reservoir", "u": "base:reservoir_dam", "d": "base:reservoir_tower", "b": "base:dam_bank", "o": "base:dam_outfall",
}
# The civic blocks (tools/make_civic.py) are drawn facing south; these quarter turns face
# each one onto its street. (x, z) of the cell -> turns: 1 faces west, 2 north, 3 east.
# The town hall and the police station face each other across the high street, a block
# south of the middle of town; the hospital is next down the street, the fire station behind
# it, and the school a block further on, among the terraces. Northgate, the second centre
# up the high street, has its own fire station and police station on the cross road, and
# the suburbs have their schools.
CIVIC = {(-1, 1): 3, (0, 1): 1, (0, 2): 1, (1, 2): 0, (2, 3): 2,
         (-3, -11): 2, (3, -11): 2, (-3, -14): 0, (6, -13): 0, (11, -2): 1,
         (8, -1): 1, (-1, -8): 3, (19, 0): 2,       # filling stations, each facing its main road
         (8, 0): 1, (8, -12): 1, (13, -1): 2}       # retail parks, shop front to the parkway or the airport road
# Every block of these kinds is turned the same way: the container terminal's cranes stand
# on the south side, where the water is; the dam's blocks are drawn with the reservoir to
# the north of the crest; the viewpoint's lay-by is on its north side, where the road is.
FACING = {"=": 0, "u": 0, "d": 0, "b": 0, "o": 0, "s": 0, "v": 0, "V": 0, "a": 0, "h": 0, "p": 0, "t": 0, "n": 0, "x": 0, "k": 0, "r": 0, "j": 0, "w": 0, "e": 0, "g": 0}
FIRST_X, FIRST_Z = -7, -34      # the grid's top-left cell
TOWN_NORTH = -22                # the northernmost row of cells there was before the uplands; nothing from here south was moved by them
# One letter a block, 100 m each; north is up. The first row is z = FIRST_Z; the town's
# north coast road runs along the top of row z = TOWN_NORTH. The columns, left to right: the west coast,
# x = -6 ... 22, the east coast. The high street runs up the picture between the 7th and
# 8th letters, the parkway between the 15th and 16th.
GRID = [
    "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
    "~~~~mmccmmcmmmmmcmmmmcmffff~~~~",      # the uplands: sea cliffs along their north coast
    "~~mmmccmcmmmmmmmcm===mcmfmmcm~~",
    "~mmmmmcccmmmmmmmc=====mmmmcmmm~",      # the reservoir, in its bowl
    "~mmmmmmcmmmmmmmmc=====ffffcmff~",
    "~mmmmmmmcsmmmmmmmcuducffffmmff~",      # the summit and its mast (s); the draw-off tower (d), just behind the dam
    "~ffmmmmmmmmmvmmmmmbobmffffmfff~",      # the moor road runs along the top of this row: the pass and its viewpoint (v), the dam (bob)
    "~fffmmcccmmmmmmmmcmmmcffffffff~",
    "~ffffmmmmmmmmmmmmmXmXmffffffff~",      # the valley below the dam
    "~ffffmmmmmmmmmmmmmXFXmmffffffm~",
    "~~FXNFXFmmmmmmFFFF~~~FFXFNXFX~~",      # the old cove, two blocks longer: shut in by the uplands, it is now a mere at the foot of the valley, still at the sea's level
    "~~~FXFFXFXFFXFXFFF~~~FFFXFFX~~~",      # what was open sea north of the coast road
    "~~~XXFFFFFFFFXXXXF~~~FXXXXXF~~~",      # the north coast
    "~~XXXXFNFFFFFFXXXXFFFXXXXXXXF~~",
    "~XXXXXF~~~NFFFFXXXFNXXXXXXXXXF~",      # the lake, under the north-west hills
    "~XXXXXX~~~FFUNFFXXFFXXXXXXXXFF~",
    "~XXXXXF~~~FUQUFFNXFFFXXXXXXFFF~",      # the village, on the lane along the lake's south shore
    "~XXXXFFFFFNFUFFFFFFNFFXXXXXFNF~",
    "~~XXXFFFFFFFFNFFFFFFFFNXXXFFFX~",
    "~~UHUHYSUHUHUHUPNFFFFFFFFXXFFF~",      # the northern suburbs
    "~XHULUTSHUPUHUHUFFFNFFFFFFFFXF~",
    "~XUHUHSTUHUHULUHFFXFFFNFFFFFF~~",
    "~XTYTMSSMTSYTSHRNFFFFFFFFNFFF~~",
    "~XYSEMOOMSKTSTYHFFFNFFFXFFFFNF~",      # Northgate, on the cross road
    "~XHUPMSSMYHUHUHUFFFFFFNFFFFXXF~",
    "~FUHUHTSUHZHUHUPUFFFFFFFFNXXXF~",
    "~NHUHUJYHUHPHUHYHSFNFFFFFFXXNF~",
    "~XUHUHYSUHUHUHYTSPYFFFNFFFFFFF~",      # (this row and the 15th column were sea round the old island)
    "~XXFHHHHHHXXFFHUTSTUahhptphaaa~",      # the old island's north edge; east of the parkway, the airport: road side...
    "~XFHHPHHHHHXFFUTYPMTknnnnnnkxk~",      # ...apron and taxiway...
    "~FHHSTTHHHHFFXTUSTHUwrrrrrrjre~",      # ...the runway, a kilometre from end to end...
    "~MOSTTSTHHFFXFPTZMSTgggggggggg~",      # ...and grass
    "~OOMSTTPDDSHFFHUSYLUIGDGIDGIFX~",      # sheds and yards between the airport and the avenue
    "~OPOMDTTPDTFFXTJSSMTRIGDISFFFX~",
    "~MOOTDDBTPSFXFSRTSTUGMIGMIJFFF~",      # the avenue runs along the top of this row
    "~OOSTPCKTTDFFFUTTPYHIGSIGDFXXF~",
    "~DMSDTPAETSDFXHTSYIGDIMDIGDXXF~",
    "~DDSSMTSSLDFFFPTIGMIGDIGDIGXXX~",
    "~WDDTPDDTDWF~~~WDIGDIMDIGDFXNX~",      # the bay; east of it, works and the port
    "~WWWDWWDWWWF~~~WGDIMDIGDIGFFX~~",
    "~~WWWWWWW~~~~~~WWVVVVVVVWWFF~~~",
    "~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~",
]
# The old island: how each of its blocks is turned, and the height of each of its junctions
# (-6 is sea bed). Both start at (-7, -7). A junction that was sea bed and now has land
# beside it is given a height like any new one.
OLD_FIRST = -7
OLD_TURNS = [
    "000000000000000",
    "011230032113330",
    "011130010202330",
    "033312001312320",
    "033231202120120",
    "020030000030200",
    "031020000033000",
    "003220000010200",
    "000010310032210",
    "002220010013330",
    "030231232220320",
    "003102322230000",
    "000223221212000",
    "002223001000000",
    "000000000000000",
]
OLD_HEIGHTS = [
    [-6, -6, -6, -6, -6, -6, -6, -6, -6, -6, -6, -6, -6, -6, -6, -6],
    [-6, 30.5, 30.5, 22, 12, 8, 10.5, 17.5, 25, 34.5, 45, 53, 52.5, 41.5, 29.5, -6],
    [-6, 31.5, 32, 23, 13, 8.5, 11, 18.5, 28.5, 40.5, 52.5, 64, 59.5, 47.5, 35.5, -6],
    [-6, 26, 26.5, 20, 12, 8, 9.5, 15.5, 25.5, 37.5, 47, 59, 59.5, 47.5, 35.5, -6],
    [-6, 21.5, 23, 18.5, 12, 7.5, 7.5, 11, 19, 30.5, 35, 47, 49, 42, 30, -6],
    [-6, 22, 24.5, 21, 14, 4, 7.5, 14.5, 23, 28, 23, 35, 37, 32, 22.5, -6],
    [-6, 24, 27.5, 24, 16, 4, 6, 11, 17.5, 23, 19.5, 23, 26.5, 26.5, 20, -6],
    [-6, 25, 28.5, 25, 14.5, 2.5, 4, 6, 9, 12.5, 12.5, 15.5, 23.5, 29, 23.5, -6],
    [-6, 23.5, 27, 23.5, 14.5, 2.5, 4, 6, 6, 7.5, 7.5, 11.5, 21, 28.5, 24, -6],
    [-6, 20, 23, 20, 13.5, 1.5, 2.5, 4, 4, 4, 4, 7.5, 14, 19, 16.5, -6],
    [-6, 14, 14, 15, 10.5, 1.5, 1.5, 2.5, 2.5, 2.5, 2.5, 6, 8, 9, 8, -6],
    [-6, 2, 2, 9.5, 6.5, 4.5, 3.5, 3, 3, 4, 2, 2, 7.5, 5, 4, -6],
    [-6, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 9.5, -6, -6, -6],
    [-6, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 8, -6, -6, -6],
    [-6, -6, 2, 2, 2, 2, 2, 2, 2, 2, -6, -6, -6, -6, -6, -6],
    [-6, -6, -6, -6, -6, -6, -6, -6, -6, -6, -6, -6, -6, -6, -6, -6],
]
# Roads through open country (runs of junctions). Town blocks bring their own streets.
ROADS = [
    [[-6, -6], [7, -6], [7, 4], [5, 4], [5, 6], [-6, 6], [-6, -6]],      # the old coast road, round the old island and the bay
    [[6, -6], [6, 4]],
    [[4, -6], [4, -5]],                                  # the hill road, down to the old north shore
    [[4, -4], [7, -4]],
    [[4, 0], [7, 0]],
    [[4, 3], [7, 3]],
    [[-6, -6], [-6, -14], [-5, -14], [-5, -17], [-6, -17], [-6, -20], [-5, -20], [-5, -21], [-4, -21], [-4, -22], [11, -22], [11, -21], [14, -21], [14, -22], [21, -22], [21, -21], [22, -21], [22, -20], [23, -20], [23, -13], [22, -13], [22, -11], [23, -11], [23, 5], [22, 5], [22, 6], [21, 6], [21, 7], [8, 7], [8, 4], [7, 4]],      # the coast road, on round the new land, in and out of its coves
    [[0, -6], [0, -22]],                                 # the high street, on north past the lake to the coast
    [[7, 0], [23, 0]],                                   # the avenue, on east to the coast
    [[8, -22], [8, 4]],                                  # the parkway, north to south between the old town and the east side
    [[-6, -11], [23, -11]],                              # the cross road, through Northgate
    [[-6, -17], [23, -17]],                              # the lake lane, through the village
    [[5, -22], [5, -17]],
    [[-3, -22], [-3, -15]],                              # over the north-west hills
    [[16, -22], [16, -6]],
    [[12, -17], [12, -11]],
    [[20, -17], [20, -6]],
    [[7, -6], [23, -6]],                                 # the airport road, along the north side of the airport
    [[19, -1], [23, -1]],
    [[21, 0], [21, 7]],
    # the uplands
    [[0, -22], [0, -26], [5, -26], [5, -28], [11, -28]],     # the moor road: north from the top of the high street, up and over...
    [[11, -28], [14, -28]],                              # ...along the crest of the dam...
    [[14, -28], [16, -28], [16, -22]],                   # ...and down the east side of the valley to the coast
    [[5, -28], [3, -28], [3, -29], [2, -29], [2, -28], [3, -28]],      # the spur to the summit, and the loop round the mast
    [[-3, -22], [-3, -26], [0, -26]],                    # the west lane, up from the north-west hills
]
# Main roads: their traffic has the right of way, and they say their own speed (metres a second).
MAIN_ROADS = [
    {"run": [[-6, -6], [7, -6], [7, 4], [5, 4], [5, 6], [-6, 6], [-6, -6]], "speed": 12},      # the old coast road
    {"run": [[-6, 0], [8, 0]], "speed": 11},             # the avenue, west coast to the parkway through the middle of town...
    {"run": [[8, 0], [23, 0]], "speed": 13},             # ...and on to the east coast
    {"run": [[0, -15], [0, 6]], "speed": 11},            # the high street, from the top of the suburbs to the docks...
    {"run": [[0, -22], [0, -15]], "speed": 14},          # ...and the road north from it
    {"run": [[8, -22], [8, 4]], "speed": 16},            # the parkway
    {"run": [[-6, -11], [8, -11]], "speed": 11},         # the cross road
    {"run": [[8, -11], [23, -11]], "speed": 14},
    {"run": [[7, -6], [23, -6]], "speed": 13},           # the airport road
    {"run": [[-6, -6], [-6, -14], [-5, -14], [-5, -17], [-6, -17], [-6, -20], [-5, -20], [-5, -21], [-4, -21], [-4, -22], [11, -22], [11, -21], [14, -21], [14, -22], [21, -22], [21, -21], [22, -21], [22, -20], [23, -20], [23, -13], [22, -13], [22, -11], [23, -11], [23, 5], [22, 5], [22, 6], [21, 6], [21, 7], [8, 7]], "speed": 14},      # the coast road
]
# Hills on the new land: (junction x, junction y, height in metres, width in cells). The
# first seven shaped the old island and still shape the land beside it.
HILLS = [
    (4.5, -4.5, 64, 2.2),       # the mountain in the north-east of the old island
    (-5.0, -1.0, 21, 1.8),      # the bluff the towers stand on
    (-5.0, 2.0, 15, 1.7),
    (-5.5, -5.5, 30, 1.6),      # the wooded hill in the old north-west
    (6.2, 0.8, 24, 1.3),        # the ridge east of the old town
    (4.0, 5.2, 11, 1.1),        # the headland west of the bay
    (0.5, -5.5, 9, 1.4),
    (4.5, -8.5, 16, 1.8),       # the mountain's north shoulder, where the suburbs climb it
    (-4.0, -18.5, 48, 2.6),     # the north-west hills, above the lake
    (-5.0, -11.0, 18, 1.5),     # the bluff west of Northgate
    (2.0, -12.0, 7, 3.0),       # the rise Northgate stands on
    (10.0, -19.5, 30, 2.4),     # the north ridge
    (18.0, -16.0, 56, 3.0),     # the tor, in the north-east
    (21.0, -9.5, 18, 1.8),
    (10.0, -4.0, 8, 2.0),       # the east side's rise
    (21.5, 3.5, 14, 1.5),       # the south-east headland
]
# Land made level, whatever the hills say: (first junction x, y, last junction x, y, height).
FLATS = [
    (13, -6, 23, -1, 5.0),      # for the airport
]
SEABED = -6
STEEPEST = 12.0                 # no street climbs more than this in one block (about 1 in 6)

# The uplands: everything north of TOWN_NORTH. Their land is shaped on its own, after the
# town's, so that nothing south of them moves when they are changed.
UPLAND_HILLS = [                # (junction x, junction y, height in metres, width in cells)
    (2.5, -28.5, 118, 3.4),     # the massif: the summit, and the highest ground on the map
    (-3.5, -27.0, 62, 2.3),     # its west shoulder, above the west lane
    (7.0, -28.3, 42, 1.8),      # the arm the moor road runs along, east of the pass
    (19.5, -28.0, 85, 2.5),     # the east hill
    (-1.0, -31.5, 45, 1.8),
    (7.0, -24.5, 26, 1.6),
    (17.5, -24.5, 24, 1.5),
    (21.0, -31.5, 40, 1.6),
]
# The bowl the reservoir lies in: a horseshoe of high ground (middle x, middle y, how far
# out its crest is in cells, height, width). The valley below the dam cuts through it.
BOWL = (12.5, -30.4, 3.1, 62, 1.0)
# The valley from the dam down to the cove: (junction x of its middle, half its width in
# cells, the dam's junction row, the height of its floor at the cove, rise a block).
VALLEY = (12.5, 1.1, -28, 3.0, 7.0)
WILD_STEEPEST = 50.0            # open ground in the uplands may fall this much in one block (1 in 2); streets keep to STEEPEST
SUMMIT = 130.0                  # the four junctions of a summit block ("s") are level, at this height
# Water that stands above the sea. Its cells are drawn with "letters"; the junctions it
# shares with the "dam" letters are the crest of the dam, level at "crest"; junctions with
# the water all round them are its bed; every other junction beside it is at least "rim".
WATERS = [
    {"name": "The reservoir", "letters": "=ud", "dam": "bo", "level": 60.0, "bed": 44.0, "crest": 64.0, "rim": 65.0},
]

for line in GRID:
    assert len(line) == len(GRID[0]), line
LAST_X, LAST_Z = FIRST_X + len(GRID[0]) - 1, FIRST_Z + len(GRID) - 1


def land(i, j):
    h = 3.0
    for x, y, top, wide in HILLS:
        h += top * math.exp(-((i - x) ** 2 + (j - y) ** 2) / (2 * wide * wide))
    h -= 0.5 * max(0, j - 3) * 0.5              # the south runs down to the harbour
    return max(1.5, round(h * 2) / 2)


def letter(x, z):
    r, c = z - FIRST_Z, x - FIRST_X
    return GRID[r][c] if 0 <= r < len(GRID) and 0 <= c < len(GRID[r]) else "~"


def is_land(x, z):
    return letter(x, z) != "~"


def was_land(x, z):
    """Land before the uplands were added."""
    return z >= TOWN_NORTH and is_land(x, z)


def upland(i, j):
    """The height of an upland junction before roads, water and the summit have their say."""
    h = 5.0
    for x, y, top, wide in UPLAND_HILLS:
        h += top * math.exp(-((i - x) ** 2 + (j - y) ** 2) / (2 * wide * wide))
    bx, by, out, top, wide = BOWL
    h += top * math.exp(-((math.hypot(i - bx, j - by) - out) ** 2) / (2 * wide * wide))
    vx, half, dam, foot, rise = VALLEY
    if j >= dam:
        trough = math.exp(-((i - vx) ** 2) / (2 * half * half))
        floor = foot + max(0, (dam + 4) - j) * rise
        h = h * (1 - 0.92 * trough) + floor * trough
    return max(1.5, round(h * 2) / 2)


def old_height(i, j):
    """The old island's height at a junction, or None if it has none (or was sea bed)."""
    r, c = j - OLD_FIRST, i - OLD_FIRST
    if 0 <= r < len(OLD_HEIGHTS) and 0 <= c < len(OLD_HEIGHTS[r]) and OLD_HEIGHTS[r][c] > SEABED:
        return OLD_HEIGHTS[r][c]
    return None


def flat_height(i, j):
    for i0, j0, i1, j1, h in FLATS:
        if i0 <= i <= i1 and j0 <= j <= j1:
            return h
    return None


# The old picture must still be in the new one, letter for letter (but for the sea that became land).
for r, old_turn in enumerate(OLD_TURNS):
    for c in range(len(old_turn)):
        assert old_turn[c] == "0" or letter(c + OLD_FIRST, r + OLD_FIRST) != "~", (c, r)

rows = []
i_lo, i_hi = FIRST_X, LAST_X + 1
j_lo, j_hi = FIRST_Z, LAST_Z + 1
for j in range(j_lo, j_hi + 1):
    row = []
    for i in range(i_lo, i_hi + 1):
        # A junction is on land if any of the four cells round it is. (The town's land
        # first, exactly as it was before there were uplands north of it.)
        if not any(was_land(i + dx, j + dz) for dx in (-1, 0) for dz in (-1, 0)):
            row.append(SEABED)
        elif old_height(i, j) is not None:
            row.append(old_height(i, j))
        elif flat_height(i, j) is not None:
            row.append(flat_height(i, j))
        elif any(letter(i + dx, j + dz) == "W" for dx in (-1, 0) for dz in (-1, 0)):
            row.append(min(land(i, j), 2.0))        # quays are low and level
        else:
            row.append(land(i, j))
    rows.append(row)

# Ease the new land until no street is steeper than STEEPEST. The old island's junctions,
# and the flats, do not move.
def fixed(i, j):
    return old_height(i, j) is not None or flat_height(i, j) is not None

for sweep in range(400):
    moved = False
    for j in range(j_lo, j_hi + 1):
        for i in range(i_lo, i_hi + 1):
            h = rows[j - j_lo][i - i_lo]
            if h <= SEABED or fixed(i, j):
                continue
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if not (i_lo <= i + di <= i_hi and j_lo <= j + dj <= j_hi):
                    continue
                n = rows[j + dj - j_lo][i + di - i_lo]
                if n <= SEABED:
                    continue
                if h > n + STEEPEST:
                    h = n + STEEPEST
                elif h < n - STEEPEST and fixed(i + di, j + dj):
                    h = n - STEEPEST
            if h != rows[j - j_lo][i - i_lo]:
                rows[j - j_lo][i - i_lo] = h
                moved = True
    if not moved:
        break

# --- The uplands -------------------------------------------------------------------------
# Which junctions are held where they are: the summit's, and each water's bed and dam.
def around(i, j):
    return [(i + dx, j + dz) for dx in (-1, 0) for dz in (-1, 0)]

road_edges = set()
for run in ROADS + [m["run"] for m in MAIN_ROADS]:
    for n in range(len(run) - 1):
        (ai, aj), (bi, bj) = run[n], run[n + 1]
        i, j = ai, aj
        while (i, j) != (bi, bj):
            ni, nj = i + (bi > i) - (bi < i), j + (bj > j) - (bj < j)
            road_edges.add(frozenset(((i, j), (ni, nj))))
            i, j = ni, nj

held = {}
at_least = {}
waters = []
for water in WATERS:
    cells_of = [(x, z) for z in range(FIRST_Z, LAST_Z + 1) for x in range(FIRST_X, LAST_X + 1) if letter(x, z) in water["letters"]]
    assert cells_of, water["name"]
    for j in range(j_lo, j_hi + 1):
        for i in range(i_lo, i_hi + 1):
            wet = sum(letter(x, z) in water["letters"] for x, z in around(i, j))
            if wet == 4:
                held[(i, j)] = water["bed"]
            elif wet and any(letter(x, z) in water["dam"] for x, z in around(i, j)):
                held[(i, j)] = water["crest"]
            elif wet:
                at_least[(i, j)] = water["rim"]
    waters.append({"name": water["name"], "level": water["level"], "cells": [list(c) for c in cells_of]})
for j in range(j_lo, j_hi + 1):
    for i in range(i_lo, i_hi + 1):
        if any(letter(x, z) == "s" for x, z in around(i, j)):
            held[(i, j)] = SUMMIT

def in_uplands(i, j):
    return j < TOWN_NORTH and any(is_land(x, z) for x, z in around(i, j))

for j in range(j_lo, j_hi + 1):
    for i in range(i_lo, i_hi + 1):
        if in_uplands(i, j):
            assert rows[j - j_lo][i - i_lo] <= SEABED, (i, j)
            rows[j - j_lo][i - i_lo] = held.get((i, j), max(upland(i, j), at_least.get((i, j), 0.0)))

# Ease them: a street no steeper than STEEPEST, open ground no steeper than WILD_STEEPEST.
# Only the uplands' own junctions move, and never the ones held above.
def most(a, b):
    return STEEPEST if frozenset((a, b)) in road_edges else WILD_STEEPEST

for sweep in range(1000):
    moved = False
    for j in range(j_lo, j_hi + 1):
        for i in range(i_lo, i_hi + 1):
            if not in_uplands(i, j) or (i, j) in held:
                continue
            h = rows[j - j_lo][i - i_lo]
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if not (i_lo <= i + di <= i_hi and j_lo <= j + dj <= j_hi):
                    continue
                n = rows[j + dj - j_lo][i + di - i_lo]
                if n <= SEABED:
                    continue
                limit = most((i, j), (i + di, j + dj))
                if h > n + limit:
                    h = n + limit
            if h != rows[j - j_lo][i - i_lo]:
                rows[j - j_lo][i - i_lo] = h
                moved = True
    if not moved:
        break
# Whatever is held must sit within reach of what is beside it, and the water must be held in.
wrong = []
for j in range(j_lo, j_hi + 1):
    for i in range(i_lo, i_hi + 1):
        for di, dj in ((1, 0), (0, 1)):
            if not (i + di <= i_hi and j + dj <= j_hi) or not (in_uplands(i, j) or in_uplands(i + di, j + dj)):
                continue
            a, b = rows[j - j_lo][i - i_lo], rows[j + dj - j_lo][i + di - i_lo]
            if a > SEABED and b > SEABED and abs(a - b) > most((i, j), (i + di, j + dj)) + 0.01:
                wrong.append("(%d, %d) %g to (%d, %d) %g" % (i, j, a, i + di, j + dj, b))
assert not wrong, "too steep: " + "; ".join(wrong)
for (i, j), least in at_least.items():
    assert rows[j - j_lo][i - i_lo] >= least - 2.0, "the water would run out at junction (%d, %d): %g" % (i, j, rows[j - j_lo][i - i_lo])

# No road may run along the sea bed.
for run in ROADS + [m["run"] for m in MAIN_ROADS]:
    for n in range(len(run) - 1):
        (ai, aj), (bi, bj) = run[n], run[n + 1]
        assert ai == bi or aj == bj, (run[n], run[n + 1])
        i, j = ai, aj
        while True:
            assert rows[j - j_lo][i - i_lo] > SEABED, "a road crosses the sea bed at junction (%d, %d)" % (i, j)
            if (i, j) == (bi, bj):
                break
            i += (bi > i) - (bi < i)
            j += (bj > j) - (bj < j)

# (The town's rows are dealt their turns first, as they were before the uplands; then the uplands' rows.)
turns = [""] * len(GRID)
town_first = [r for r in range(len(GRID)) if r + FIRST_Z >= TOWN_NORTH] + [r for r in range(len(GRID)) if r + FIRST_Z < TOWN_NORTH]
random.seed(5)
for r in town_first:
    line = GRID[r]
    if r + FIRST_Z == TOWN_NORTH - 1:
        random.seed(76)
    out = ""
    for c, ch in enumerate(line):
        x, z = c + FIRST_X, r + FIRST_Z
        turn = "0" if ch == "~" else str(random.randrange(4))
        ro, co = z - OLD_FIRST, x - OLD_FIRST
        if 0 <= ro < len(OLD_TURNS) and 0 <= co < len(OLD_TURNS[ro]) and ch != "~":
            was_sea = ro in (0, len(OLD_TURNS) - 1) or co in (0, len(OLD_TURNS[ro]) - 1)
            if not was_sea:
                turn = OLD_TURNS[ro][co]
        if ch in FACING:
            turn = str(FACING[ch])
        out += str(CIVIC[(x, z)]) if (x, z) in CIVIC else turn
    turns[r] = out

lines = ["{",
         '  "name": "Open City",',
         '  "spawn": [0, 1, 6],',
         '  "cell_size": 100,',
         '  "water_level": 0,',
         '  "seabed": %d,' % SEABED,
         '  "water_night": 0.12,',
         '  "verge_color": "#5f6e48",',
         '  "street_mix": { "fill": 0.5 },',
         '  "roadside": [ { "id": "base:telegraph_pole", "every": 33.3333, "reach": 50, "back": 0.7, "turn": 90, "sides": ["west", "north"], "wired": true } ],',
         '  "traffic_lights": { "green": 12, "amber": 3, "gap": 1.5 },',
         # item 384: the corner radii's gate with no box, so every corner of the test map stays square while the
         # looks' radii are rolled out on the new map a section at a time (core/junctions.gd, _corners_on; J7 (c)
         # in tools/check_ways_look.py asks for the key to go when the roll-out is over)
         '  "junctions": { "corners": [] },',
         '  "legend": {']
lines += ['    %s: %s%s' % (json.dumps(k), json.dumps(v), "," if n < len(LEGEND) - 1 else "") for n, (k, v) in enumerate(LEGEND.items())]
lines += ['  },', '  "grid": {', '    "origin": [%d, %d],' % (FIRST_X, FIRST_Z), '    "rows": [']
lines += ['      %s%s' % (json.dumps(g), "," if n < len(GRID) - 1 else "") for n, g in enumerate(GRID)]
lines += ['    ],', '    "turns": [']
lines += ['      %s%s' % (json.dumps(t), "," if n < len(turns) - 1 else "") for n, t in enumerate(turns)]
lines += ['    ]', '  },', '  "roads": [']
lines += ['    %s%s' % (json.dumps(r), "," if n < len(ROADS) - 1 else "") for n, r in enumerate(ROADS)]
lines += ['  ],', '  "main_roads": [']
lines += ['    %s%s' % (json.dumps(r), "," if n < len(MAIN_ROADS) - 1 else "") for n, r in enumerate(MAIN_ROADS)]
lines += ['  ],', '  "waters": [']
lines += ['    %s%s' % (json.dumps(w), "," if n < len(waters) - 1 else "") for n, w in enumerate(waters)]
lines += ['  ],', '  "heights": {', '    "origin": [%d, %d],' % (i_lo, j_lo), '    "rows": [']
lines += ['      [%s]%s' % (", ".join("%5s" % ("%g" % v) for v in row), "," if n < len(rows) - 1 else "") for n, row in enumerate(rows)]
lines += ['    ]', '  }', '}']
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(lines) + "\n")
json.load(open(OUT, encoding="utf-8"))
steepest = 0
wildest = 0
for j in range(len(rows)):
    for i in range(len(rows[j])):
        for dj, di in ((0, 1), (1, 0)):
            if j + dj < len(rows) and i + di < len(rows[j]) and rows[j][i] > SEABED and rows[j + dj][i + di] > SEABED:
                fall = abs(rows[j][i] - rows[j + dj][i + di])
                a, b = (i + i_lo, j + j_lo), (i + di + i_lo, j + dj + j_lo)
                if frozenset((a, b)) in road_edges or (a[1] >= TOWN_NORTH and b[1] >= TOWN_NORTH):
                    steepest = max(steepest, fall)
                else:
                    wildest = max(wildest, fall)
print("cells:", sum(len(g) for g in GRID), "land:", sum(ch != "~" for g in GRID for ch in g),
      "steepest street: %g m in 100 m" % steepest, "steepest open ground in the uplands: %g m in 100 m" % wildest,
      "highest: %g m" % max(max(row) for row in rows))
for row in rows:
    print(" ".join("%5s" % ("%g" % v) for v in row))

# The new map (art/map/layout.json: 20 km by 20.8 km) is a second file beside this one,
# mods/base/maps/region.json, written by tools/make_region.py. Nothing above knows of it.
import make_region
make_region.write()
