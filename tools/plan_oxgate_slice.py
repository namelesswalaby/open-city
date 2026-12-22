#!/usr/bin/env python3
"""Oxgate's vertical slice, drawn in full (walaby, 2026-12-21: "lets prepare oxgate as a vertical slice"): Main Street front by front
from the highway to the river, its lamps, trees, parking and lights, and the river at Main with the ground, the road down, the stair
and the park. A plan: nothing in the game reads it.

    python tools/plan_oxgate_slice.py            the numbers and the checks (PLAN_SLICE: PASS or FAIL)
    python tools/plan_oxgate_slice.py --draw     and art/map/oxgate_slice_strip.png, _main_1..4.png, _map.png, _lots.png, _back.png, _court.png and _river.png
    python tools/plan_oxgate_slice.py --list     every front as a table, for docs/towns/oxgate_slice_fronts.md
    --break=fit | twin | door | dark | idle | steep | stair | name | homes | floors | bay | hydrant | pier | pilot | lots | rail | track | access | court | back | street | train | pads | seen | standing | slant | landing | noon | rows | stacked | taken | squat | rollback | overlap | again | twice      made faults, each must FAIL

The fronts' widths are the kit's own models, so a row is built by standing them side by side. x east, z south, metres.
"""
import glob
import json
import math
import os
import runpy
import struct
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.dont_write_bytecode = True
ARGS, sys.argv = sys.argv[1:], sys.argv[:1]
import plan_oxgate_master as P              # noqa: E402  (sets the river's course before the ground is read)
import plan_oxgate_ground as G              # noqa: E402

BREAK = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--break=")), "")
MAIN, KERB, WALL = 7950.0, 7.0, 11.0        # the middle of Main; its kerbs and its fronts, each side of it
HALF_LOT = 39.0                             # a square's lots reach 39 m each side of its middle

# Widths, metres. c: a corner whose street side is on its own east as modelled; k: the same mirrored, which has to be made.
WIDE = {"W": 12.0, "N": 7.5, "C": 15.0, "T": 32.0, "B": 24.0, "H": 42.0, "F": 21.0, "O": 30.0, "S": 9.0}
MODELS = {"W": ["wide", "wide_b", "wide_c*", "wide_d*", "wide_e*"], "N": ["narrow", "narrow_b", "narrow_c", "narrow_d", "narrow_e*", "narrow_f*"],
          "C": ["corner", "corner_b"]}      # * has to be made; each is painted per shop on top of this (trim and door)
TALL = {"wide": 13.2, "wide_b": 14.1, "wide_c*": 9.0, "wide_d*": 9.5, "wide_e*": 12.5, "narrow": 8.8, "narrow_b": 11.0, "narrow_c": 9.2, "narrow_d": 5.4,
        "narrow_e*": 12.0, "narrow_f*": 8.5, "corner": 17.3, "corner_b": 17.4}
SPECIAL = {"T": ("oxgate_movie_palace", 22.9), "B": ("oxgate_bank_tower", 48.2), "H": ("oxgate_beepis_head_office", 24.6), "F": ("kit_flatiron", 14.2), "O": ("oxgate_office_block_1920s", 31.6), "S": ("the office block's corner shop", 8.4)}

# When a trade is open. The first four are in mods/base/hours/shops.json; the others are asked for by this plan.
OPEN = {"shop": (8, 18), "baker": (5, 13), "pub": (11, 23), "allday": (0, 24), "food": (7, 21), "late": (11, 26), "bank": (9, 17), "film": (13, 24), "empty": (0, 0)}

# What a player can do in one, past walking in and being served. "is": in the game now; "extend": in the game somewhere else; "new": has to be made.
DO = {"eat": ("extend", "order, sit, eat, as at Gully's"), "drink": ("new", "a drink at the bar"), "bank": ("is", "the bank: an account, or a hold-up"),
      "wear": ("extend", "try on clothes, as at home"), "hair": ("extend", "change hair, as at home"), "film": ("new", "sit through a short film"),
      "arcade": ("new", "one playable cabinet"), "play": ("new", "pick up a guitar and play a few notes"), "museum": ("new", "the free factory museum")}

# Each square of Main, by its middle, west to east: "kind|name|what it sells|trade|do". "gap" is a passage through to the alley.
NORTH = {
    -8000: ["F|The Flatiron Tap|tavern, at the point of Market Road|pub|drink", "@-8004", "N|Landing Outfitters|rope, waders, life jackets|shop|", "N|Dry Socks|socks, towels, one dry coat to borrow|shop|", "W|Haddad's Lunch Counter|lunch since 1919|food|eat", "C|Kessler Print & Sign|every sign on this street|shop|"],
    -7900: ["W|Lindner Auto Parts|parts, and advice about parts|shop|", "W|Beckman Hitch & Trailer|trailers, plow mounts|shop|", "W||was a robot cafe, nobody tipped|empty|", "W|Whitaker Insurance|cars, crops, robots|shop|",
            "N|Szymanski Keys & Locks|keys cut, no questions|shop|", "N|Nguyen Nails|nails|shop|", "C|Second Street Pharmacy|pills, greeting cards|shop|"],
    -7800: ["N|Late Slice|pizza until two|late|eat", "T|The Oxgate|one screen, two shows a night|film|film", "gap", "N|Strickland Records|records, radios, repairs|shop|", "N|The Understudy|a bar the width of a hallway|late|drink",
            "N|Marquee Candy|candy, cheaper than inside|late|", "C|Third Street Shoes|shoes, boots, resoling|shop|"],
    -7700: ["N|Cunningham Coins & Stamps|coins, stamps|shop|", "N|Kovacs Eyeglasses|glasses in an hour|shop|", "W|Bramwell Hardware|nails by the pound|shop|", "W|Davenport Physical Therapy|knees, mostly|shop|",
            "N|McAllister Title & Tax|deeds, returns|shop|", "N|Aldridge Watches|watches wound and mended|shop|", "B|Oxgate First National|the bank on two floors, eight let above|bank|bank"],
    -7600: ["W|Bail Bonds|open all night, across from the court|allday|", "N|Judged By A Machine?|appeals against the AI court|late|", "N|Notary & Passport Photos|stamps, sworn oaths|shop|", "W|Courthouse Cafe|pie, jurors eat free|food|eat",
            "N|Pennington Used Books|books by the yard|shop|", "gap", "@-7591", "O|The Fifth Street Building|offices to rent, mostly lawyers|shop|", "S|Campaign Office|whoever is running this year|shop|"],
    -7500: ["H|Beepis|head office; the free museum is through the front doors|bank|museum", "W|The Beepis Shop|hats, mugs, cereal|shop|", "W|Halvorsen Plumbing|the night line for burst pipes|allday|", "W||Beepis owns it and is in no hurry|empty|"],
    -7400: ["C|Mill Street Doughnuts|shift-change doughnuts|baker|eat", "W|Caldwell Vacuums & Floor Bots|sold, mended, buried|shop|", "W|Hensley Pawn|guitars, drills, wedding rings|shop|", "W|Ferreira Upholstery|booths, car seats|shop|", "W|The Red Signal|tavern; half-price while a train is stopped|pub|drink"],
    -7300: ["yard"],
    -7200: ["W|Textbooks Bought Back|for a tenth of what you paid|shop|", "W|Old Main Copies|theses bound overnight|allday|", "W|Pizza By The Acre|sheet pizza|late|eat", "W|Suds|a laundromat with a beer license|late|drink",
            "N|Pearl Tea|bubble tea|food|", "N|Bikes, Locks, Bolt Cutters|all three, one counter|shop|", "C|College Avenue Books|books, coffee, chess|food|eat"],
    -7100: ["C|The Dean's List|the students' bar|late|drink", "N|Ten Dollar Haircuts|now twenty-two dollars|shop|hair", "N|Choi Phones & Drones|screens while you wait|shop|", "W|Varsity Jackets|letters sewn on|shop|wear", "W|Costumes & Wigs|rental, deposit required|shop|wear",
            "W|Burrito Science|burritos|late|eat", "W|Dice & Cardboard|board games, tables at the back|late|"],
    -7000: ["N|Ibrahim Family Doctor|walk-ins until six|shop|", "W|Campus Credit Union|student loans, regret|bank|", "N|The Poster Shop|posters, frames|shop|", "W|Second Sun Vintage|clothes older than the students|shop|wear", "N|Falafel Window|falafel, one stool|late|eat",
            "W|Quiet Please|a study hall that sells coffee|allday|", "N||three cafes since spring|empty|", "W|Student Union Tickets|games, shows, buses home|shop|"],
    -6900: ["W|Kowalski Appliance|washers, warranties|shop|", "N|Lucky Noodle|noodles until late|late|eat", "W|Mendez Apartments|the office that has your deposit|shop|", "N|Tattoo|tattoos, and covering them|late|", "W|Galloway Music Lessons|piano upstairs, drums below|shop|",
            "N|Spectacle Repair|screws, mostly|shop|", "W|Karate & Ballet|alternate evenings|food|", "N|Pressed|dry cleaning|shop|"],
    -6800: ["N|Smoothies|smoothies|late|", "W|Okafor Physio & Sports|braces, tape|shop|", "N|Vinyl Siding Samples|a showroom for siding|shop|", "W|The Bowling Shirt|a bar with one lane|late|drink", "N|Tarot & Tax Help|the same person|shop|",
            "W|Patel Pharmacy|pharmacy|food|", "N|Pet Fish|fish|shop|", "W|Brouwer Heating & Air|furnaces, coolers|shop|"],
    -6700: ["W|Mattress Outlet|closing down since 2019|shop|", "N|Vape & Lottery|both|allday|", "W|Reyes Tire & Brake Desk|the bays are on the alley|shop|", "N|Gold Bought|gold|shop|", "W|Driving School|two cars, one dented|shop|", "N|Donut Robot|a machine, a line, no staff|allday|eat",
            "W|Karaoke Rooms|by the hour|late|drink", "N|Wigwam Bail & Cash|the second best bail|shop|"],
    -6600: ["N|Phone Shop|this year's phones|shop|", "W|Carpet Remnants|carpet|shop|", "N|Tacos Reyes|a counter and a grill|late|eat", "W|Urgent Care|stitches, X-rays|allday|", "N|Mail & Parcels|boxes to rent|shop|", "W|Party Supply|balloons, helium|shop|",
            "N|Checks Cashed|for a share of it|late|", "W|University Plaza Annex|the shopping center's overflow|shop|"],
}
SOUTH = {
    -8000: ["C|Water Street Fish Fry|the catch, and what they say is the catch|late|eat", "W|Galloway Boat Supply|props, plugs, fuel cans|shop|", "N|Bait & Ice|worms in the fridge|baker|", "N|Varga Glass|windows, windshields|shop|", "W|Delgado Bakery|bread from five|baker|eat",
            "W|Surplus|army coats, tents, radios|shop|wear", "W|Nieminen Cabinets|kitchens|shop|"],
    -7900: ["N|Dolan Taxi|dispatch and one bench|allday|", "W|Market Laundry|wash, fold|food|", "N|Tobacconist|pipes, papers|shop|", "W|Tanner Roofing|slate, shingle|shop|", "N|Bicycles|bicycles|shop|", "W|Mendez Hall|a wedding most nights; walk in|late|drink", "N||keys at Whitaker's|empty|", "W|Larson Seed Loans|money until harvest|shop|"],
    -7800: ["C|The Vault|an arcade in the old savings bank|late|arcade", "N|Two Chairs|the barber|shop|hair", "N|Tamales|tamales until they run out|food|eat", "W|Haddad Dental|teeth|shop|", "W|Bridal & Prom|gowns, tuxedos to rent|shop|wear", "W|Open Mic|a stage, a bar, no refunds|late|drink", "W||the owner wants too much|empty|"],
    -7700: ["W|Hobby Trains|the town in the window, to scale|shop|", "W|Okafor Pharmacy|pharmacy, with a night bell|allday|", "W|Brennan Electric|lamps, fuses|shop|", "W|Uniforms|Beepis, the hospital, the police|shop|wear", "N|Larson Crop Insurance|hail|shop|", "N|Shoe Shine|shines, phones charged|shop|", "C|Courthouse Drugs|a soda fountain on the green|late|eat"],
    -7600: ["green"],
    -7500: ["C|County Records|deeds, births, marriages|bank|", "N|Gruber Headstones|carved to order|shop|", "N|Flowers For Both|weddings, funerals, apologies|late|", "W|Bootmaker|boots, hats, belts|shop|wear", "W|Day Labor|work by the shift, from six|baker|", "W|Church Thrift|the church is behind|shop|wear", "W|Refrigerators|new, dented, used|shop|"],
    -7400: ["C|Mill Street Grocery|groceries until late|late|", "W|Kovacs Welding Supply|gas, rods, masks|shop|", "N|Plasma Center|they pay you|shop|", "N|Payday Loans|you pay them|shop|", "N|Crossing Coffee|a window for stopped traffic|allday|eat"],
    -7300: ["W|Strickland Guitars|guitars, amps, a wall to try|shop|play", "W|Rehearsal Rooms|by the hour, thin walls|late|", "W|Skates & Boards|boards, wheels|shop|", "N|Ink|tattoos|late|", "N|Ramen|nine stools|late|eat", "N|Old Coats|coats|shop|wear", "C|The Crossing Tap|tavern, the last before the big houses|pub|drink"],
    -6600: ["W|Futons|futons|shop|", "N|Cell Repair|screens, batteries|shop|", "W|Buffet|all you can eat, two hours|food|eat", "N|Bridal Alterations|let out, taken in|shop|", "W|Hearing Aids|free test|shop|", "N|Sub Shop|subs|late|eat", "W|Fabric & Yarn|cloth by the yard|shop|", "N|Tanning|beds|food|"],
}
# The back streets, the same way: Cherry Street's south side and Court Street's north side, from the river to Mill Street. The other squares'
# back halves are the parking lots, the green, or homes. "@x" starts the rest of a row at x.
CHERRY = {
    -8000: ["C|Riverside Rooms|rooms by the week|allday|", "N|Nets & Trampolines|mended, both|shop|"],                 # Market Road takes the rest of this square
    -7800: ["C|Stage Door Grill|opens when the show lets out|late|eat", "N|Piano Tuner|by appointment, but the door is open|shop|", "W|Second Street Lockers|storage by the month|allday|", "N|Shutter & Lens|cameras, film|shop|",
            "W|Beepis Union Hall|coffee, grievances|shop|", "N|Typewriter Hospital|typewriters|shop|", "C|Cherry Street Billiards|six tables, one of them level|late|drink"],
    -7700: ["C|Permit Runners|they stand in line at city hall for you|bank|", "W|Abernathy Blueprints|plans copied while you wait|shop|", "N|Zoning Consultant|he wrote the rules|shop|", "W|City Lunch|the mayor has a stool|food|eat",
            "N|Safes Opened|and sold|shop|", "W|Pinochle Club|cards, opinions on the council|shop|", "W|Dispute-A-Ticket|parking fines, argued by a robot|shop|"],
    -7500: ["C|Second Shift Diner|breakfast at any hour|allday|eat", "W|Dented Box|Beepis cereal nobody else would sell|shop|", "W|Office Chairs|used by one careful department|shop|", "N|Resumes|written, improved, invented|shop|",
            "N|Goggles & Gloves|for the works|shop|", "W|Badge Photos|every Beepis worker, every two years|shop|", "W|Brandt Uniform Laundry|starch, name tags|baker|"]}
COURT_ROW = {
    -8000: ["C|Rope & Chain|by the foot|shop|", "W|Marten Taxidermy|fish, mostly|shop|", "C|River Smokehouse|smoked fish, picnic tables|food|eat", "W|Secondhand Canoes|patched|shop|", "W|Supper At Five|a free kitchen; everyone sits down|food|eat", "W|Quilts|made, mended, judged|shop|"],
    -7800: ["C|Pawlak Butcher|meat, soup bones|shop|", "N|Egg Store|eggs|baker|", "W|Wedding Cakes|and the ones nobody picked up|shop|", "N|Chess Repair|lost pieces matched|shop|", "W|Foam & Batting|cushions cut to fit|shop|",
            "N|Buttons|one of anything|shop|", "C|Third & Court|a tavern for the late shift's morning|allday|drink"],
    -7700: ["C|Reasonable Doubt|a law office; first hour free|shop|", "W|Court Dates|a dating agency that gets the wrong calls|shop|", "W|Process Servers|they will find you|shop|", "N|Paralegals|half the price|shop|"],
    -7500: ["@-7476.0", "C|Boots & Belts|for the police, across the street|shop|"]}
# The corner lots turned to face the green, as he signed: (street, the shops' street wall, their back, top z, north to south).
TURNED = [("Fourth", -7661.0, -7691.0, 8003.0, ["W|Suits By The Hour|for your hearing|shop|wear", "W|The Hung Jury|sandwiches, twelve kinds|food|eat", "W|Character Witnesses|references written to order|shop|"]),
          ("Fifth", -7539.0, -7509.0, 8003.0, ["W|Green Side Ice Cream|scoops on the square|late|eat", "W|Sketch Artist|court drawings, portraits|shop|", "W|Law Books|and erasers|shop|"])]
if BREAK == "back":
    CHERRY[-7500].append("W|One Too Many|more than fits|shop|")
# What stands just off Main and is seen from it: (name, model, x0, z0, x1, z1, the street it is seen up, what is inside).
SEEN = [("Old Main", "oxgate_old_main", -7185, 7770, -7115, 7830, "College Avenue"), ("County building and jail", "oxgate_county_building", -7639, 8061, -7561, 8097, "the green"),
        ("Police station", "blocks/police_station.tscn", -7539, 8061, -7461, 8139, "Fifth and Mill"), ("The arena", "oxgate_arena", -7350, 8062, -7262, 8138, "Sixth, and over the shops")]
if BREAK == "seen":
    SEEN[0] = ("Old Main", "oxgate_old_main_missing") + SEEN[0][2:]
# What the game has today where this stretch goes, by its square on the map, and what becomes of it. Seven houses stand where Main's first two
# blocks go; they move over the river, along the road west, which becomes the town's ragged edge. Nothing else built is in the way.
NOW = {"oxgate_edge_w3": "two bungalows and a cottage", "oxgate_edge_w4": "the house in frame", "oxgate_edge_w5": "a ranch house, a bungalow, a cottage, the town limit sign"}
WEST_BANK = [(-8600, 7900, "oxgate_edge_w3"), (-8700, 7900, "oxgate_edge_w4"), (-8600, 8000, "oxgate_edge_w5")]
BUILT = [runpy.run_path(f) for f in sorted(glob.glob(os.path.join(ROOT, "tools", "oxgate_blocks", "b*.py")))]      # the blocks built, each its own file
MAIN_BLOCKS = {"oxgate_main_%d%s" % ((-6500 - b["MID"]) // 100, s): (b["MID"] // 100, 79 if s == "n" else 80) for b in BUILT for s in "ns"}      # and their squares (tools/make_oxgate_main.py)


def west_bank(cells):
    """Where the map has the seven houses: (moved whole, what it found). `cells` is [(square, block)]. Each group stands
    once on its own new square, alone, and nothing is in Main's way but Main's own blocks, each once at most and alone on
    its own square. The houses back where they stood fail, with or without Main's blocks on top of them (Codex, 536)."""
    at = {}
    for k, b in cells:
        at.setdefault(k, []).append(b)
    goal = {(x // 100, z // 100): b for x, z, b in WEST_BANK}
    shared = {k: bs for k, bs in at.items() if -80 <= k[0] <= -66 and k[1] in (79, 80) and len(bs) > 1}
    again = [b for b in MAIN_BLOCKS if sum(bs.count(b) for bs in at.values()) > 1]
    way = [(k, b) for k, bs in at.items() if -80 <= k[0] <= -66 and k[1] in (79, 80) for b in bs if MAIN_BLOCKS.get(b) != k]
    there = {k: at.get(k, []) for k in goal}
    count = {b: sum(bs.count(b) for bs in at.values()) for b in NOW}
    if len(goal) != len(NOW) or sorted(goal.values()) != sorted(NOW):
        return False, "two groups are given one square"
    if any(n != 1 for n in count.values()):
        return False, "not on the map once each: %s" % {b: n for b, n in count.items() if n != 1}
    if shared or again:
        return False, "two on one of Main's squares, or one there twice: %s %s" % (shared, again)
    if way:
        return False, "still in Main's way: %s" % sorted(way)
    wrong = {k: bs for k, bs in there.items() if bs != [goal[k]]}
    return not wrong, "seven houses on three squares over the river, none left in Main's way" if not wrong else "wrong on %s" % wrong


def built_cells():
    """[(square, block)] of the map: its cells and its grid, with a made fault put in if one is asked for."""
    g = MAP["grid"]
    out = [(tuple(c["at"]), str(c.get("block", "")).split(":")[-1]) for c in MAP["cells"]]
    out += [((g["origin"][0] + i, g["origin"][1] + j), g_ch) for j, row_ in enumerate(g["rows"]) for i, g_ch in enumerate(row_) if g_ch != "."]
    put = lambda b, k: [(k if q[1] == b else q[0], q[1]) for q in out]
    if BREAK == "standing":                                 # one group left where it was
        out = put("oxgate_edge_w4", (-67, 79))
    if BREAK == "stacked":                                  # two groups on one square
        out = put("oxgate_edge_w5", (-86, 79))
    if BREAK == "taken":                                    # something else on a new square as well
        out.append(((-87, 79), "oxgate_clinic_a1"))
    if BREAK == "squat":                                    # something else in Main's way
        out.append(((-67, 80), "oxgate_clinic_a1"))
    old = {"oxgate_edge_w3": (-66, 79), "oxgate_edge_w4": (-67, 79), "oxgate_edge_w5": (-66, 80)}
    if BREAK == "rollback":                                 # the houses back where they stood, Main's blocks gone
        out = [(old.get(b, k), b) for k, b in out if b not in MAIN_BLOCKS]
    if BREAK == "overlap":                                  # the houses back where they stood, under Main's blocks
        out = [(old.get(b, k), b) for k, b in out if b not in MAIN_BLOCKS] + [(k, b) for b, k in MAIN_BLOCKS.items()]
    if BREAK == "again":                                    # one of Main's blocks twice on its square
        out += [((-66, 79), "oxgate_main_1n")] * (2 - out.count(((-66, 79), "oxgate_main_1n")))
    if BREAK == "twice":                                    # one group on the map twice
        out.append(((-88, 79), "oxgate_edge_w3"))
    return out
# The freight train: an engine and ten cars. It comes up from the south, stops at the signal tower's red light with its cars across Main,
# waits for the line ahead to clear, and goes on to the station. (length, how long it stands, the front's place on the line by z)
TRAIN = (18.0 + 10 * 15.0, 75, 7872.0 if BREAK != "train" else 8020.0)
# Ways into each pad on the strip from the street beside it: (pad's x0, z0, z1): [(x, z of the kerb)]. The signed rule keeps driveways on the
# highway 60 m from its lights, so the four lots at Main have none there.
PADS = [(-6539, 7761), (-6430, 7761), (-6539, 7861), (-6430, 7861), (-6539, 7961), (-6430, 7961)]
SIDE_WAYS = [(-6506, 7857), (-6394, 7857), (-6506, 8043), (-6394, 8043), (-6394, 7757), (-6394, 7843)]
if BREAK == "pads":
    SIDE_WAYS = SIDE_WAYS[2:]
# Where the back streets run: they stop either side of the railroad, as he signed (only Main crosses it here; Elm does further north).
RUNS = {7850: [(-8050, -7443), (-7257, -6450)], 8050: [(-8050, -7443), (-7350 if BREAK != "street" else -7443, -6450)]}
# Who is upstairs, floor by floor. The bank and the property company each own a building and rent out what they don't use.
UPSTAIRS = {
    "Oxgate First National": ("the bank", 10, [("1-2", "The bank"), ("3", "Stockbrokers"), ("4", "Larson, Tanner & Beckman, accountants"), ("5-6", "Beepis: payroll, and complaints"), ("7", "A title company"), ("8", "The hospital's billing office"), ("9", "To let"), ("10", "The law firm the bank uses")]),
    "The Fifth Street Building": ("Aldridge Properties, a real estate company", 8, [("1", "The lobby, and the Campaign Office on the corner"), ("2", "Aldridge Properties, the owner"), ("3", "Lawyers"), ("4", "The lawyers on the other side"), ("5", "Court reporters, and a translator"), ("6", "An insurance company's claims desk"), ("7", "To let"), ("8", "An architect, for the light")]),
}
# South of Main from College Avenue to the strip. The first three squares are the signed Victorian quarter, half of it flats and student
# rentals; the other three are on no signed drawing. walaby, 2026-12-22: "no duplexes, four tops, or even apartment buildings".
# kind: (model, width, homes in it, words). * has to be made. The apartment buildings fill a square's front by themselves.
HOMES = {"brick": ("kit_victorian_brick", 12.0, 1, "one family"), "frame": ("kit_victorian_frame", 12.0, 1, "one family"), "foursquare": ("kit_foursquare", 10.7, 1, "one family"),
         "brick flats": ("kit_victorian_brick", 12.0, 4, "4 student flats"), "frame flats": ("kit_victorian_frame", 12.0, 4, "4 student flats"),
         "duplex": ("mill_glebe_duplex", 12.9, 2, "duplex"), "fourplex": ("oxgate_fourplex*", 14.0, 4, "fourplex"),
         "apartments": ("kit_garden_flats", 72.9, 24, "apartment building, 24 homes"), "apartments b": ("kit_garden_flats_b", 72.4, 18, "apartment building, 18 homes")}
HOUSES = {-7200: ["brick", "frame flats", "brick", "frame flats"], -7100: ["brick flats", "frame", "brick flats", "frame"], -7000: ["brick", "fourplex", "frame flats", "duplex"],
          -6900: ["apartments"], -6800: ["fourplex", "duplex", "foursquare", "fourplex"], -6700: ["apartments b"]}
if BREAK == "homes":
    HOUSES = {x: ["brick", "frame", "brick", "frame"] for x in HOUSES}
if BREAK == "floors":
    UPSTAIRS["Oxgate First National"][2].pop()
LOT = 19.5                                                  # a house's lot
SIGNALS = [-8050, -7850, -7650, -7450, -7150, -6450]       # the signed drawings': Water, Second, Fourth, Mill, College Avenue, the highway
STREETS = {-8050: "Water Street", -7950: "First", -7850: "Second", -7750: "Third", -7650: "Fourth", -7550: "Fifth", -7450: "Mill Street", -7250: "Sixth", -7150: "College Avenue", -7050: "Seventh", -6950: "Eighth", -6850: "Ninth", -6750: "Tenth", -6650: "Eleventh", -6550: "Twelfth", -6450: "The highway"}
TRACK = -7358.0
SHEETS = [("From the highway to the big houses", -6850, -6450), ("The campus side and the big old houses", -7250, -6850), ("The railroad to the courthouse", -7650, -7250), ("Downtown to the river", -8050, -7650)]


def fronts(table, side):
    """[{x0, x1, kind, name, sells, trade, do, side, block}], in order from the west, and what is left over in each square."""
    out, left = [], {}
    for mid, row in table.items():
        if row[0] in ("yard", "green"):
            continue
        x, gaps = mid - HALF_LOT, 0
        for cell in row:
            if cell == "gap":
                x, gaps = x + 1.0, gaps + 1
                continue
            if cell[0] == "@":
                x = float(cell[1:])
                continue
            kind, name, sells, trade, do = cell.split("|")
            w = WIDE[kind]
            if kind == "S":                                   # inside the office block, its door on the side street
                out.append(dict(x0=x - w, x1=x, kind=kind, name=name, sells=sells, trade=trade, do=do, side=side, block=mid))
                continue
            if kind == "F":                                   # it stands back in the angle of Market Road, not in the row
                out.append(dict(x0=mid - HALF_LOT, x1=mid - HALF_LOT + 3.6, kind=kind, name=name, sells=sells, trade=trade, do=do, side=side, block=mid))
                continue
            out.append(dict(x0=x, x1=x + w, kind=kind, name=name, sells=sells, trade=trade, do=do, side=side, block=mid))
            x += w
        left[mid] = mid + HALF_LOT - x
    return sorted(out, key=lambda f: f["x0"]), left


def back_rows():
    """The back streets' fronts, dressed: [{..., street, z0, z1, face}], and what is left over in each square."""
    out, over = [], {}
    for street, table, side in (("Cherry Street", CHERRY, "s"), ("Court Street", COURT_ROW, "n")):
        got, left = fronts(table, side)
        dress(got)
        for f in got:
            f.update(street=street, z0=7861.0 if side == "s" else 8009.0, z1=7891.0 if side == "s" else 8039.0)
        over.update({(street, m): v for m, v in left.items()})
        out += got
    for street, wall, rear, z, cells in TURNED:
        got = []
        for j, cell in enumerate(cells):
            kind, name, sells, trade, do = cell.split("|")
            got.append(dict(x0=z + 12.0 * j, x1=z + 12.0 * (j + 1), kind=kind, name=name, sells=sells, trade=trade, do=do, side="n", block=-7700 if street == "Fourth" else -7500))
        dress(got)
        for f in got:
            f.update(street=street + " Street", z0=f["x0"], z1=f["x1"], x0=min(wall, rear), x1=max(wall, rear))
        out += got
    return out, over


def rail_x(z):
    return next(p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1]) for p, q in zip(RAIL, RAIL[1:]) if (p[1] - z) * (q[1] - z) <= 0 and p[1] != q[1] and abs(p[0] - TRACK) < 700)


def train():
    """Where the stopped train's two ends are, by z, and how far its cars run past Main each way."""
    z, left = TRAIN[2], TRAIN[0]
    while left > 0:
        left -= math.hypot(rail_x(z + 1) - rail_x(z), 1.0)
        z += 1
    return TRAIN[2], z


def dress(rows):
    """Give each front a model, so that none is the same as the two before it on its side, or as one across the street."""
    done, short = [], 0
    for f in sorted(rows, key=lambda f: (f["x0"], f["side"])):
        if f["kind"] in SPECIAL:
            f["model"], f["tall"] = SPECIAL[f["kind"]]
            done.append(f)
            continue
        near = [d["model"] for d in done if d["side"] == f["side"]][-2:] + [d["model"] for d in done if d["side"] != f["side"] and d["x1"] > f["x0"] and d["x0"] < f["x1"]]
        pool = MODELS[f["kind"]]
        used = {m: sum(d["model"] == m for d in done) for m in pool}
        free = [m for m in pool if m not in near] or pool
        f["model"] = pool[0] if BREAK == "twin" else min(free, key=lambda m: used[m])
        short += f["model"] in near
        f["tall"] = TALL[f["model"]]
        done.append(f)
    return short


def pilot(rows, mid=-6600):
    """The first square with only the fronts that exist now: {front: model}, none beside or across from its twin, or None."""
    mine = sorted((f for f in rows if f["block"] == mid), key=lambda f: (f["x0"], f["side"]))
    stock = {k: [m for m in v if not m.endswith("*")] for k, v in MODELS.items()}
    if BREAK == "pilot":
        stock["N"] = stock["N"][:1]
        stock["W"] = stock["W"][:1]
    got = []

    def clash(f, m):
        beside = [g for g in got if g[0]["side"] == f["side"]][-2:] + [g for g in got if g[0]["side"] != f["side"] and g[0]["x1"] > f["x0"] and g[0]["x0"] < f["x1"]]
        edge = [r["model"] for r in rows if r["block"] == mid - 100 and r["side"] == f["side"] and not any(g[0]["side"] == f["side"] for g in got)][-1:]
        return m in [g[1] for g in beside] + edge

    def go(i):
        if i == len(mine):
            return True
        for m in stock[mine[i]["kind"]]:
            if not clash(mine[i], m):
                got.append((mine[i], m))
                if go(i + 1):
                    return True
                got.pop()
        return False
    return [(number(f), f["name"], m) for f, m in got] if go(0) else None


def to_line(x, z, line):
    """How far a point is from a line of points."""
    best = 1e9
    for (ax, az), (bx, bz) in zip(line, line[1:]):
        k = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / max(1e-9, (bx - ax) ** 2 + (bz - az) ** 2)))
        best = min(best, math.hypot(x - ax - k * (bx - ax), z - az - k * (bz - az)))
    return best


# ---- parking lots ---------------------------------------------------------------------------------------------------------
# walaby, 2026-12-22: "really bud no parking lots". Each fills the back half of a square, on the back street and off the alley: none on
# Main, none facing the green, as he signed downtown. (square, side, x0, x1, name, whose). Bays as the strip's: 2.7 by 5.4 m, 6.5 m aisles.
STALL, STALL_W, AISLE = 5.4, 2.7, 6.5
LOTS = [(-7900, "n", -7939, -7861, "Second Street lot", "signed", "anyone; the theatre's crowd at night"),
        (-7900, "s", -7939, -7861, "Market lot", "signed", "anyone; wedding guests at Mendez Hall"),
        (-7600, "n", -7639, -7561, "Fifth Street Building lot", "signed", ("tenants only" if BREAK == "noon" else "half its tenants' by day, half anyone's; all anyone's after six")),
        (-7400, "n", -7439, -7359, "Mill Street lot", "signed", "anyone; shift change"),
        (-7400, "s", -7439, -7394, "Grocery lot", "signed", "the grocery's customers"),
        (-7100, "r", -7136, -7064, "College Avenue lot", "new", "anyone; students, mostly"),
        (-6900, "s", -6939, -6861, "Eighth Street lot", "new", "anyone; students, and their visitors"),
        (-6700, "s", -6739, -6661, "Eleventh Street lot", "new", "anyone; the shops at the highway end")]
LOTS.append((-7300, "a", -7385, -7261, "Arena lot", "signed", "anyone; a game or a concert, empty otherwise"))         # "a": two such lots end to end, south of the arena
LOTS.append((-7600, "w", -7639, -7561, "County lot", "signed", "jurors, court staff and jail visitors; the church on Sundays"))     # "w": the back half on Walnut, behind the county building and jail
# Lots a stranger can't use at noon: a check that counted them would send people to a space they may not have (Codex, row 472).
# Who may park is said once, in the lot's own words above: a lot whose words do not say "anyone" is not a stranger's (Codex, row 482).
CLOSED = [q[4] for q in LOTS if "anyone" not in q[6]]
if BREAK == "court":
    LOTS.pop()
if BREAK == "lots":
    LOTS = [q for q in LOTS if q[5] == "signed"]
# A single row off the alley behind each apartment building: (square, side, x0, x1, z of the row's building side, homes).
ROWS = [(-6900, "s", -6936, -6864, 7985.0, 24), (-6700, "s", -6736, -6664, 7985.0, 18), (-6600, "n", -6636, -6564, 7882.0, 20), (-6600, "s", -6636, -6564, 8018.0, 24)]     # the last two are behind the strip, where the signed plan has flats: five houses of four on the north, one building on the south
if BREAK == "rows":
    ROWS = ROWS[:2]


def accessible(n):
    """Accessible spaces a lot of n must have: 2010 ADA Standards, table 208.2 (to 400 spaces)."""
    return 0 if BREAK == "access" else next(a for a, most in enumerate((25, 50, 75, 100, 150, 200, 300, 400), 1) if n <= most)


def needed(n):
    return next(a for a, most in enumerate((25, 50, 75, 100, 150, 200, 300, 400), 1) if n <= most)


def lots():
    """[{x0, x1, z0, z1, n (spaces), access, cars, ...}]; a lot by the rails stops 20 m short of them, as the signed plans have it."""
    out = []
    for mid, side, x0, x1, name, whose, use in LOTS:
        z0, z1 = {"n": (7861.0, 7897.0), "s": (8003.0, 8039.0), "w": (8103.0, 8139.0), "a": (8161.0, 8239.0), "r": (7885.0, 7897.0)}[side]
        full = x1
        while BREAK != "rail" and min(to_line(x1, z, RAIL) for z in range(int(z0), int(z1) + 1, 4)) < 20:
            x1 -= .5
        n = (8 if side == "a" else 4) * int((x1 - x0 - 2 * AISLE) / STALL_W) - (4 if side == "a" else 2)                    # four rows between two end aisles, less an island with a tree in the middle pair
        if side == "r":                                                     # one row off the alley, behind the six signed student houses (Codex, row 473)
            n = int((x1 - x0) / STALL_W)
        n -= math.ceil(needed(n) / 2)                                       # the striped strips beside the accessible spaces
        out.append(dict(mid=mid, side=side, x0=x0, x1=x1, z0=z0, z1=z1, n=n, access=accessible(n), cars=min(16, n // 4), name=name, whose=whose, use=use, cut=full - x1))
    return out


def noon(rows, park, train_across=False):
    """The longest walk at noon from an open front on Main to a space a stranger may take: (metres, name). With a train
    across Main, only to lots on the front's own side of the rails."""
    free = [q for q in park if q["name"] not in CLOSED]
    rail = rail_x(MAIN)
    return max((walk(f, [q for q in free if not train_across or (q["mid"] < rail) == (door(f) < rail)]), f["name"])
               for f in rows if f["kind"] not in "FS" and f["trade"] and f["name"])


def rows_off_alley():
    return [dict(mid=m, side=s, x0=a, x1=b, z=z, homes=h, n=int((b - a) / STALL_W) - 1) for m, s, a, b, z, h in ROWS]


def walk(f, park):
    """Metres on foot from a front's door to the nearest lot: along Main to the lot's side street, then up it."""
    x = min(max(door(f), f["x0"]), f["x1"])
    return min(abs(x - c) + min(abs(q["z0"] - MAIN), abs(q["z1"] - MAIN)) for q in park for c in (q["mid"] - 50, q["mid"] + 50) if c != -7350)


# Head-in parking at 60 degrees along the green's side of Court Street, as courthouse squares have it: a gap in the middle for the crossing
# from the county building to the courthouse's steps, none across the street. 14 m of roadway less 6 m of cars leaves two 4 m lanes.
COURT, SLANT = 8050.0, math.radians(90 if BREAK == "slant" else 60)
PITCH, BITE = STALL_W / math.sin(SLANT), (8.0 if BREAK == "slant" else STALL) * math.sin(SLANT) + STALL_W * math.cos(SLANT)


def slanted():
    """[(x along the kerb, kind)] of Court Street's bays, west to east; the two by the crossing are accessible, with a striped strip each."""
    out = []
    for a, b in ((-7633.0, -7604.0), (-7596.0, -7567.0)):
        n = int((b - a) / PITCH)
        row = [a + (b - a - n * PITCH) / 2 + PITCH * i for i in range(n)]
        inner = n - 1 if a < -7600 else 0
        strip = n - 2 if a < -7600 else 1
        out += [(x, "access" if i == inner else "strip" if i == strip else "sheriff" if i == (0 if a < -7600 else -1) else "car") for i, x in enumerate(row)]
    return out


def green_kerbs():
    """Kerb bays, both sides of the green's two side streets: (street, how many)."""
    return [("Fourth", 2 * int((8033 - 7991) / 6.7)), ("Fifth", 2 * int((8033 - 7967) / 6.7))]


# The park's landing: a row of cars on its north side, trailers on its south, room to turn under the bridge, and an apron to the boat ramp.
LANDING = (-8230.0, 7925.0, -8150.0, 7975.0)
APRON = (-8230.0, 7975.0, -8200.0, 7998.0)
TRAILER, TRAILER_W = 20.0 if BREAK == "landing" else 12.0, 3.7


def landing_bays():
    """[(x0, z0, x1, z1, kind)]"""
    n = int((-8162 + 8214) / STALL_W)
    out = [(-8214 + STALL_W * i, 7925.0, -8214 + STALL_W * (i + 1), 7925.0 + STALL, "access" if i == n - 1 else "strip" if i == n - 2 else "car") for i in range(n)]
    for a, b in ((-8198.0, -8182.0), (-8171.0, -8159.0)):
        out += [(a + TRAILER_W * i, 7975 - TRAILER, a + TRAILER_W * (i + 1), 7975.0, "trailer") for i in range(int((b - a) / TRAILER_W))]
    return out


# Every place on the route that draws a crowd: (name, its door's x and z, the lots it uses). The strip's own lots are in the game.
BUSY = [("The courthouse", -7600, 8022, ["County lot"]), ("The county building and jail", -7600, 8061, ["County lot"]), ("The church on Court Street", -7494, 8039, ["County lot", "Grocery lot"]),
        ("The bank", -7673, 7939, ["Fifth Street Building lot", "Second Street lot"]), ("The theatre", -7815, 7939, ["Second Street lot"]), ("Beepis's offices", -7518, 7939, ["Mill Street lot"]),
        ("The arena", -7306, 8062, ["Arena lot"]), ("The Fifth Street Building", -7576, 7939, ["Fifth Street Building lot"]), ("Mendez Hall", -7880, 7961, ["Market lot"]), ("Main Street by the university", -7150, 7950, ["College Avenue lot"]),
        ("The bars and kitchens by the strip", -6690, 7939, ["Eleventh Street lot"])]


def busy(park):
    """[(place, lot, metres on foot)] by the lots' side streets; None where a place has no lot."""
    out = []
    for name, x, z, use in BUSY:
        got = []
        for q in park:
            if q["name"] in use:
                for c in (q["mid"] - 50, q["mid"] + 50):
                    if c != -7350:
                        got.append((abs(x - c) + min(abs(z - q["z0"]), abs(z - q["z1"])), q["name"]))
        out.append((name, min(got)[1], min(got)[0]) if got else (name, None, 1e9))
    return out


def bay_faults(bays, things):
    """Every bay measured again from its two ends: the bays too near a crossing, a light's line, a hydrant, a bus stop or the rails."""
    out = []
    for x, s in bays:
        a, b, z = x, x + 6.7, MAIN + (KERB if s == "s" else -KERB)
        off = lambda q: max(0.0, a - q, q - b)
        if min(to_line(q, w, RAIL) for q in (a, b) for w in (z, z - math.copysign(2.4, z - MAIN))) < 15 or any(t[1] == s and off(t[0]) < {"hydrant": 4.6, "bus stop": 15.0}.get(t[2], -1) for t in things) or any(off(c) < (41 if c in SIGNALS else 17) - .01 for c in range(-8050, -6449, 100) if c != -7350):
            out.append((x, s))
    return out


def door(f):
    if f["kind"] == "S":
        return 1e6                                          # its door is on the side street
    return (f["x0"] + f["x1"]) / 2 if f["kind"] != "C" else (f["x0"] + 1.5 if f["x0"] < f["block"] else f["x1"] - 1.5)


# Where the trees of a square stand along the kerb, for the squares built so far: not in facing pairs (walaby, 2026-12-22: "the more things dont
# feel symmetrical the more its going to feel like it was made by humans"). The rest of the street still has the drawing's even four.
UNEVEN = {(b["MID"], s): t for b in BUILT for s, t in b["TREES"].items()}


def furniture(rows):
    """What stands on the pavement, 0.6 m in from the kerb: [(x, side, what)]. A thing that would stand before a door moves along."""
    out = []
    doors = {s: [door(f) for f in rows if f["side"] == s] for s in "ns"}
    corners = [c + e for c in range(-8050, -6449, 100) for e in (-11, 11)]

    def put(x, s, what, clear):
        step = 0.0
        while BREAK != "door" and step < 9 and (any(abs(x + step - d) < 1.5 for d in doors[s]) or any(abs(x + step - o[0]) < clear for o in out if o[1] == s) or any(abs(x + step - c) < 3 for c in corners) or abs(x + step - TRACK) < 12):
            step = -step if step > 0 else 0.5 - step
        out.append((x + step, s, what))
    for x, s in ((-7830, "n"), (-7830, "s"), (-7430, "n"), (-7430, "s"), (-7130, "n"), (-7130, "s"), (-6630, "n"), (-6568, "s")):         # (each of the first block's two stops is before its crossing, so they do not face)
        put(x, s, "bus stop", 2.0)
    for b in range(-8000, -6500, 100):
        for s in "ns":
            for x in ((b - 20, b + 20) if s == "n" else (b,)):
                put(x, s, "lamp", 2.0)
        for s in "ns":
            if b == -7300 and s == "n":
                continue
            for dx in UNEVEN.get((b, s), (-30, -8, 10, 30)):
                put(b + dx, s, "tree", 3.0)
        put(b - 34, "n" if (b // 100) % 2 else "s", "hydrant", 2.0)
        if b == -6600:
            put(-6534, "n", "hydrant", 2.0)                   # the strip's end: Codex, 2026-12-22, found 184 m with none
        put(b + 34, "s" if (b // 100) % 2 else "n", "bin", 1.0)
    return sorted(out)


def parking(things):
    """The kerb's bays, 6.7 m each: none within 25 m of a light's line, 6 m of another crossing, 4.6 m of a hydrant, 15 m of a bus stop or the rails."""
    out = []
    for s in "ns":
        x = -8036.0
        while x < -6470:
            mid = x + 3.35
            junction = min(range(-8050, -6449, 100), key=lambda c: abs(c - mid))
            if junction in (-7350,):
                near = min(to_line(q, MAIN + (KERB if s == "s" else -KERB), RAIL) for q in (x, x + 6.7)) < 15.5
            else:
                near = abs(junction - mid) - 3.35 < (11 + 5 + 25 if junction in SIGNALS else 11 + 6)
            if not near and not any(t[1] == s and (t[2] == "hydrant" and abs(t[0] - mid) < 3.35 + 4.6 or t[2] == "bus stop" and abs(t[0] - mid) < 3.35 + 15) for t in things):
                out.append((x, s))
                x += 6.7
            else:
                x += 0.5
    return out


# ---- the river at Main --------------------------------------------------------------------------------------------------
EDGE, FOOT, STREET = -8230.0, -8150.0, -8057.0             # the park's edge on the water, the foot of its bank, Water Street's kerb
QUAY = 1.2                                                  # the park over the water
GRADE = 0.13 if BREAK == "steep" else 0.095                 # the Branches' lake ramp falls 9.1 to 9.6 in 100
RISER, TREAD, FLIGHT = 0.178, 0.279, 3.66                   # 7 in, 11 in, 12 ft between landings
PIERS = [STREET - 40 - 32 * k for k in range(12)]          # the bridge's piers, by their middles; each 1.6 m along the bridge and as wide as its deck
WALK, JOG = EDGE + 5, EDGE + (5 if BREAK == "pier" else 10)  # the river walk; under the bridge it steps 5 m inland, round a pier
LIFT = (-8177.0, MAIN + 9.0)                                # from the bridge's pavement down to the landing, between two piers
land = G.Ground(0.0)
MAP = P.W.load_map()
RAIL = P.railway()[0]


def river():
    top = land.at(STREET, MAIN)
    climb = top - QUAY
    road = 16.0 + (climb - 16.0 * 0.03) / GRADE + 12.0
    n = math.ceil(climb / RISER)
    flights = 3 if BREAK == "stair" else math.ceil(climb / FLIGHT)
    room = FOOT + 4 - (STREET - 5)
    rest = (abs(room) - n * TREAD) / max(1, flights - 1)
    cut = 0.0
    for z in range(int(P.PARK[1]), int(P.PARK[3]), 40):
        for x in range(int(EDGE), int(STREET), 10):
            want = QUAY if x < FOOT else QUAY + climb * (x - FOOT) / (STREET - FOOT)
            cut += max(0.0, land.at(x, z) - want) * 400
    return dict(top=top, climb=climb, road=road, steps=n, flights=flights, rest=rest, cut=cut, west=next(x for x in range(-8380, -8600, -1) if land.at(x, MAIN) > top - 1.5))


def tris(name):
    try:
        f = open(os.path.join(ROOT, "mods", "base", "models", name + ".glb"), "rb").read()
    except OSError:
        return 0, 0
    g = json.loads(f[20:20 + struct.unpack("<I", f[12:16])[0]])
    return sum(g["accessors"][p["indices"]]["count"] // 3 for m in g["meshes"] for p in m["primitives"]), sum(len(m["primitives"]) for m in g["meshes"])


def model_file(f):
    if f["kind"] in SPECIAL:
        return f["model"]
    base = f["model"].rstrip("*")
    return "kit_shopfront_" + (base if not f["model"].endswith("*") else {"W": "wide", "N": "narrow"}[f["kind"]])     # one not made yet is taken to cost what its elder does


def number(f):
    """House numbers: a hundred to a block from the river, odd on the north side."""
    block = (f["block"] + 8100) // 100
    if f.get("street", "").startswith("F"):                  # the two short rows that face the green, numbered down from Main
        return 100 + int((f["z0"] - MAIN) / 2) * 2 + (1 if f["street"] == "Fourth Street" else 0)
    n = int((f["x0"] - (f["block"] - 50)) / 2) * 2
    return block * 100 + n + (1 if f["side"] == "n" else 0)


def main():
    n, left_n = fronts(NORTH, "n")
    s, left_s = fronts(SOUTH, "s")
    if BREAK == "fit":
        left_n[-7900] = -4.0
    rows = n + s
    if BREAK == "name":
        rows[4]["name"] = rows[9]["name"]
    if BREAK == "dark":
        for f in rows:
            if f["block"] in (-6900, -6800) and f["trade"] in ("late", "allday", "pub"):
                f["trade"] = "shop"
    if BREAK == "idle":
        for f in rows:
            if f["block"] == -7500:
                f["do"] = ""
    short = dress(rows)
    things, r = furniture(rows), river()
    bays = parking(things)
    if BREAK == "hydrant":
        things = [t if t[2] != "hydrant" else (-7300.0, t[1], t[2]) for t in things]
    if BREAK == "bay":
        bays.append((-7833.35, "n"))
    bad = []

    def ok(name, good, note):
        print("  %-52s %s  %s" % (name, "pass" if good else "FAIL", note))
        if not good:
            bad.append(name)
    rear, over = back_rows()
    if "--list" in ARGS or "--list-back" in ARGS:
        for f in sorted(rows if "--list" in ARGS else rear, key=lambda f: (f.get("street", ""), -f["block"], f["side"], -f["x0"])):
            o = OPEN[f["trade"]]
            print("| %s%d | %s | %s | %s | %s | %s |" % ("" if "--list" in ARGS else f["street"].replace(" Street", "") + " ", number(f), f["name"] or "(to let)", f["sells"], "shut" if o == (0, 0) else "all hours" if o == (0, 24) else "%d to %d" % (o[0], o[1] % 24), DO[f["do"]][1] if f["do"] else "", f["model"].replace("*", " (new)")))
        return 0
    open_ = [f for f in rows if f["trade"] != "empty"]
    does = [f for f in open_ if f["do"]]
    print("Main Street, the highway to the river: %d fronts, %d open, %d to let, %d with something to do" % (len(rows), len(open_), len(rows) - len(open_), len(does)))
    least = min(list(left_n.values()) + list(left_s.values()))
    loose = {k: v for part in (left_n, left_s) for k, v in part.items() if v > 3 and k not in (-7400, -7300)}      # those two stop short, clear of the rails
    ok("every row fits its square", least >= -0.01 and not loose, "at most %.1f m over in a row, a passage to the alley; the two by the railroad stop short of it" % max(v for part in (left_n, left_s) for k, v in part.items() if k not in (-7400, -7300)))
    ok("no front beside or across from its twin", short == 0, "%d wide fronts, %d narrow and %d corners; %d would repeat" % (len(MODELS["W"]), len(MODELS["N"]), len(MODELS["C"]), short))
    names = [f["name"] for f in rows + rear if f["name"]]
    ok("every name is used once", len(names) == len(set(names)), "%d names" % len(names))
    blocks = sorted({f["block"] for f in rows})
    idle = [b for b in blocks if not any(f["do"] for f in rows if f["block"] == b)]
    ok("something to do in every block", not idle, "least %d in a block" % min(sum(bool(f["do"]) for f in rows if f["block"] == b) for b in blocks) if not idle else str(idle))

    def lit(f, h):
        a, b = OPEN[f["trade"]]
        return a <= h < b or a <= h + 24 < b
    dark = [b for b in blocks if sum(lit(f, 22) for f in rows if f["block"] == b) < 1 + (len([f for f in rows if f["block"] == b]) > 6)]
    ok("lit windows in every block at 10 at night", not dark, "open then: %d of %d" % (sum(lit(f, 22) for f in rows), len(open_)) if not dark else str(dark))
    near = min(abs(t[0] - door(f)) for t in things for f in rows if t[1] == f["side"])
    ok("nothing stands before a door", near >= 1.49, "nearest %.1f m from a door's middle; 2.2 m of pavement left past a tree" % near)
    count = {w: sum(t[2] == w for t in things) for w in ("lamp", "tree", "hydrant", "bin", "bus stop")}
    far = max(min(abs(x - t[0]) for t in things if t[2] == "hydrant") for x in range(-8050, -6449))
    ok("a hydrant within 100 m of anywhere on Main", far <= 100, "at most %d m; " % far + ", ".join("%d %ss" % (v, k) for k, v in count.items()))
    wrong = bay_faults(bays, things)
    ok("parking is clear of lines, hydrants, stops, rails", len(bays) > 60 and not wrong, "%d too near; " % len(wrong) + "%d bays; at most %d cars stood in them" % (len(bays), len(bays) // 3))
    homes = [HOMES[k] for v in HOUSES.values() for k in v]
    kinds = [k for v in HOUSES.values() for k in v]
    mixed = any("flats" in k for k in kinds) and {"duplex", "fourplex", "apartments"} <= set(kinds) and all(a != b for v in HOUSES.values() for a, b in zip(v, v[1:]))
    fit = all(HOMES[k][1] <= (78 if len(v) == 1 else LOT) - 4 for v in HOUSES.values() for k in v)
    ok("every kind of home, each inside its lot", mixed and fit, "%d buildings, %d homes; %d of the buildings hold one family" % (len(homes), sum(h[2] for h in homes), sum(h[2] == 1 for h in homes)))

    def floors(rows_):
        out = []
        for where, _ in rows_:
            a, _, b = where.partition("-")
            out += range(int(a), int(b or a) + 1)
        return out
    ok("someone or a sign on every office floor", all(floors(v[2]) == list(range(1, v[1] + 1)) and v[2] and k in names for k, v in UPSTAIRS.items()), "%d floors in two buildings; %d to let" % (sum(v[1] for v in UPSTAIRS.values()), sum(w == "To let" for v in UPSTAIRS.values() for _, w in v[2])))
    first = pilot(rows)
    ok("the first block can be built from fronts we have", first is not None, "%d fronts" % len(first) if first else "no way to do it without twins")
    under = [p for p in PIERS if p > r["west"]]
    gap = min([abs(JOG - p) - .8 - 1.5 for p in under] + [abs(FOOT - 4 - p) - .8 - 3.5 for p in under] + [abs(LIFT[0] - p) - .8 - 1.5 for p in under])
    ok("the walk, the road and the lift miss the piers", gap >= 1.0, "at least %.1f m of room" % gap)
    park, off = lots(), rows_off_alley()
    worst = max(rows, key=lambda f: walk(f, park))
    ok("a parking lot within 250 m on foot of every door", walk(worst, park) <= 250, "%d lots, %d spaces; furthest %.0f m, %s; at most %d cars stood in them" % (len(park), sum(q["n"] for q in park), walk(worst, park), worst["name"], sum(q["cars"] for q in park)))
    if BREAK == "track":
        next(f for f in rows if f["name"] == "Crossing Coffee")["x1"] += 4.5
    part = [k for k, v in over.items() if v > 3 and k not in (("Cherry Street", -8000), ("Court Street", -7700), ("Court Street", -7500))]
    ok("the back streets' rows fit too", min(over.values()) >= -.01 and not part, "%d shops: %d on Cherry, %d on Court, %d turned to the green; %d of them somewhere to eat, drink or dress" % (len(rear), sum(f["street"][:2] == "Ch" for f in rear), sum(f["street"][:2] == "Co" for f in rear), sum(f["street"][0] == "F" for f in rear), sum(bool(f["do"]) for f in rear)))
    crossed = [z for z, runs in RUNS.items() for a, b in runs if a < rail_x(z) + 4 and b > rail_x(z) - 4]
    ok("only Main crosses the railroad here", not crossed, "Cherry and Court stop at Mill Street, as he signed")
    head, tail = train()
    ok("the stopped train is across Main, clear of the next crossing", head < MAIN - 10 and tail > MAIN + 10 and tail < 9500, "%.0f m long, %d s; it stands from z %.0f to %.0f" % (TRAIN[0], TRAIN[1], head, tail))
    ways_in = [(x, z) for x, z in PADS if not any(x < a < x + 69 and (abs(b - z) < 6 or abs(b - z - 78) < 6) for a, b in SIDE_WAYS + ([(-6470 - 30, 7843)] if x == -6539 and z == 7761 else []))]
    ok("a way in to every lot on the strip", not ways_in, "%d driveways on the side streets, and four on the highway" % len(SIDE_WAYS) if not ways_in else "none into %s" % ways_in)
    missing = [q[0] for q in SEEN if not (tris(q[1])[0] or os.path.isfile(os.path.join(ROOT, "mods", "base", q[1])))]
    ok("what is seen from Main is a model we have", not missing, ", ".join(q[0] for q in SEEN) if not missing else "no model: " + ", ".join(missing))
    moved, said = west_bank(built_cells())
    level = all(abs(land.at(x, z) - land.at(-8550, MAIN)) < 1.5 for x, z, _ in WEST_BANK)
    ok("the houses in Main's way have gone over the river", moved and level, said if level or not moved else "a new square is off the road's level")
    crowd = busy(park)
    slow = max(crowd, key=lambda q: q[2])
    slant = slanted()
    ok("every busy place has a lot within 250 m", slow[2] <= 250, "%d places; furthest %.0f m, %s" % (len(crowd), slow[2], slow[0]) if slow[2] < 1e9 else "none for " + ", ".join(q[0] for q in crowd if not q[1]))
    kinds_ = [k for _, k in slant]
    ok("the green's head-in parking leaves two lanes", 14 - BITE >= 7.0, "%d bays on Court Street (%d accessible, %d the sheriff's), %.1f m left; %s" % (len(kinds_) - kinds_.count("strip"), kinds_.count("access"), kinds_.count("sheriff"), 14 - BITE, ", ".join("%d on %s" % (n, s) for s, n in green_kerbs())))
    bay = landing_bays()
    hit = [q for q in bay if any(q[0] - .8 < p < q[2] + .8 and q[1] < MAIN + 7 and q[3] > MAIN - 7 for p in PIERS) or q[0] < LIFT[0] + 1.5 and q[2] > LIFT[0] - 1.5 and q[3] > LIFT[1] - 1.5 and q[1] < LIFT[1] + 1.5]
    ok("the landing's bays miss the piers and the lift", not hit and len(bay) > 10, "%d cars (1 accessible), %d trailers" % (sum(q[4] in ("car", "access") for q in bay), sum(q[4] == "trailer" for q in bay)))
    shops = min((to_line(x, MAIN + e * (WALL + deep), RAIL), f["name"]) for f in rows if f["kind"] not in "FS" for e in ((1 if f["side"] == "s" else -1),) for x in (f["x0"], f["x1"]) for deep in (0, 30))
    clear = min(min(to_line(q["x1"], z, RAIL) for z in range(int(q["z0"]), int(q["z1"]) + 1, 4)) for q in park)
    ok("shops and lots are 20 m clear of the rails", shops[0] >= 19.5 and clear >= 19.5, "nearest shop %.1f m, %s; " % shops + ", ".join("%s cut back %.0f m" % (q["name"], q["cut"]) for q in park if q["cut"]))
    ok("accessible spaces, as the ADA's table", all(q["access"] >= needed(q["n"]) for q in park), "%d of them" % sum(q["access"] for q in park))
    flats = [(m, "s") for m, k in HOUSES.items() if len(k) == 1] + [(-6600, "n"), (-6600, "s")]
    bare = [q for q in flats if q not in [(r_["mid"], r_["side"]) for r_ in off if r_["homes"]]]
    ok("a space for every apartment", not bare and all(q["n"] >= q["homes"] for q in off), "%d homes in %d apartment buildings, %d spaces in their rows" % (sum(q["homes"] for q in off), len(off), sum(q["n"] for q in off)) if not bare else "no row for %s" % bare)
    far = noon(rows, park)
    ok("at noon, a space a stranger may take within 250 m", far[0] <= 210, "furthest %.0f m, %s; not counted: %s" % (far + (", ".join(CLOSED),)))
    shut = noon(rows, park, True)
    ok("and with a train across Main, within 250 m", shut[0] <= 250, "furthest %.0f m, %s, on its own side of the rails" % shut)
    ok("the road down is no steeper than the Branches'", GRADE <= 0.096, "%.1f in 100, %.0f m long each way, for a climb of %.1f m" % (GRADE * 100, r["road"], r["climb"]))
    ok("both roads down fit beside the park", 30 + r["road"] < min(MAIN - P.PARK[1], P.PARK[3] - MAIN), "they reach Water Street at z %.0f and %.0f" % (MAIN - 30 - r["road"], MAIN + 30 + r["road"]))
    ok("the stair has a landing every 12 ft", r["climb"] / r["flights"] <= FLIGHT + .01 and r["rest"] >= 1.22, "%d steps in %d flights, landings %.1f m" % (r["steps"], r["flights"], r["rest"]))
    ok("the bridge clears the park and the road", r["climb"] - 1.6 > 5.0, "%.0f m of deck, %.1f m over the park; its deck 1.6 m deep" % (STREET - r["west"], r["climb"] - 1.6))
    print("  the park is a cut: with the gorge alone the land stands at %.0f m to its edge at x -8160, so %.1f million cubic metres more come out" % (r["top"], r["cut"] / 1e6))
    cost = []
    for x in range(-8050, -6450, 50):
        c = [tris(model_file(f)) for f in rows if abs((f["x0"] + f["x1"]) / 2 - x) < 200]
        cost.append((sum(q[1] for q in c), sum(q[0] for q in c), x))
    print("  the fronts to draw within 200 m, at worst: %d surfaces and %d triangles, at x %d (no far models, shadows or things on the street counted)" % max(cost))
    need = {}
    for f in rows:
        if f["kind"] == "S":
            continue
        key = f["model"] + (" mirrored" if f["kind"] == "C" and ((f["x0"] < f["block"]) == (f["side"] == "n")) else "")
        need[key] = need.get(key, 0) + 1
    print("  models: " + ", ".join("%s x%d" % q for q in sorted(need.items(), key=lambda q: -q[1])))
    print("  the first block, from what we have: " + ", ".join("%d %s" % (n_, m) for n_, _, m in first or []))
    print("  homes: " + ", ".join("%s x%d" % (k, kinds.count(k)) for k in sorted(set(kinds))))
    if "--draw" in ARGS:
        draw(rows, things, bays, r)
        lots_sheet(rows, bays, park, off, rear)
        court_sheet(rows, bays, park, slant, rear)
        back_sheet(rear, park)
        map_sheet(rows, things, rear, park, r)
    print("PLAN_SLICE: %s" % ("PASS" if not bad else "FAIL (%s)" % "; ".join(bad)))
    return 1 if bad else 0


# ---- the pictures ---------------------------------------------------------------------------------------------------------
def draw(rows, things, bays, r):
    from PIL import Image, ImageDraw, ImageFont
    ink, soft, paper = "#1f2023", "#66645e", "#faf8f3"
    face = lambda size, bold=False: ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)
    tint = {"eat": "#e0803a", "drink": "#8d5aa8", "bank": "#2f7f6b", "wear": "#3f78b8", "hair": "#3f78b8", "film": "#c23b4b", "arcade": "#c23b4b", "play": "#c23b4b", "museum": "#c23b4b"}
    key = [("eat", "Order, sit, eat"), ("drink", "Drink"), ("wear", "Clothes, hair"), ("bank", "Bank"), ("film", "New: a film, an arcade, a guitar, a museum")]
    K = 7.0
    for i, (title, a, b) in enumerate(SHEETS, 1):
        wide, tall = int((b - a) * K) + 120, 1330
        im = Image.new("RGB", (wide, tall), paper)
        d = ImageDraw.Draw(im)
        X = lambda x: 60 + (x - a) * K
        mid = 720
        Y = lambda z: mid + (z - MAIN) * K
        d.text((60, 22), "Main Street, sheet %d of 4: %s" % (i, title), ink, face(40, True))
        x = 60
        for k, words in key:
            d.rectangle((x, 90, x + 24, 114), fill=tint[k])
            d.text((x + 32, 86), words, ink, face(22))
            x += 60 + int(d.textlength(words, face(22)))
        d.rectangle((x, 90, x + 24, 114), fill="#cfc6b4")
        d.text((x + 32, 86), "Walk in, be served", ink, face(22))
        x += 60 + int(d.textlength("Walk in, be served", face(22)))
        d.rectangle((x, 90, x + 24, 114), fill="#ffffff", outline=soft)
        d.text((x + 32, 86), "To let", ink, face(22))
        d.rectangle((60, Y(MAIN - WALL), wide - 60, Y(MAIN + WALL)), fill="#d9d5cb")
        d.rectangle((60, Y(MAIN - KERB), wide - 60, Y(MAIN + KERB)), fill="#55565a")
        for c in range(int(a), int(b) + 1, 100):
            if c == -7350 or c == -7250:
                if c == -7350:
                    continue
            w = 19.5 / 2 if c == -6450 else 7
            d.rectangle((max(60, X(c - 11)), Y(MAIN - 36), min(wide - 60, X(c + 11)), Y(MAIN + 36)), fill="#d9d5cb")
            d.rectangle((max(60, X(c - w)), Y(MAIN - 36), min(wide - 60, X(c + w)), Y(MAIN + 36)), fill="#55565a")
        d.rectangle((60, Y(MAIN - KERB), wide - 60, Y(MAIN + KERB)), fill="#55565a")
        d.line((60, Y(MAIN), wide - 60, Y(MAIN)), fill="#d8b23c", width=3)
        for c in range(int(a), int(b) + 1, 100):
            if c == -7350:
                continue
            for e in (-1, 1):
                x = c + e * 13
                if a < x < b:
                    for z in range(-6, 7, 2):
                        d.rectangle((X(x - 1.3), Y(MAIN + z) - 4, X(x + 1.3), Y(MAIN + z) + 4), fill="#f0efe9")
            if c in SIGNALS:
                x = min(max(X(c), 80), wide - 80)
                d.ellipse((x - 15, Y(MAIN) - 15, x + 15, Y(MAIN) + 15), fill="#2f9e4f", outline="#ffffff", width=3)
            name = "Water" if c == -8050 else STREETS.get(c)
            if name:
                f = face(20, True)
                w = d.textlength(name, f)
                end = c in (int(a), int(b)) and w > 90
                d.text((min(max(X(c) - w / 2, 62), wide - 62 - w), Y(MAIN + 37) if end else Y(MAIN) + 20), name, ink if end else "#ffffff", f)
        if a <= TRACK < b:
            for e in (-1.2, 1.2):
                d.line((X(rail_x(MAIN - 45) + e), Y(MAIN - 45), X(rail_x(MAIN + 45) + e), Y(MAIN + 45)), fill="#1b1613", width=4)
            for e, half in ((-1, 1), (1, -1)):                 # a gate across each side's own half of the road, its lights at the kerb
                x = rail_x(MAIN + half * 4) + e * 8
                d.line((X(x), Y(MAIN + half * 7.6), X(x), Y(MAIN + half * .6)), fill="#ffffff", width=7)
                for q in range(0, 7, 2):
                    d.line((X(x), Y(MAIN + half * (7 - q)), X(x), Y(MAIN + half * (6 - q))), fill="#c8342f", width=7)
                d.ellipse((X(x) - 9, Y(MAIN + half * 8.6) - 9, X(x) + 9, Y(MAIN + half * 8.6) + 9), fill="#c8342f", outline="#ffffff", width=2)
            d.text((X(TRACK) + 74, Y(MAIN) - 32), "Gates, lights, a bell", "#ffffff", face(20, True))
        if a <= -8000 < b:
            d.line([(X(-8050 + (MAIN - z) * .8333), Y(z)) for z in (MAIN - 6, MAIN - 44)], fill="#55565a", width=int(11 * K))
            d.text((X(-8026), Y(MAIN - 49)), "Market Road", ink, face(20, True))
        for z in ((MAIN - 25, MAIN + 22) if b == -6450 else ()):
            d.text((X(-6533), Y(z)), "The corner: see the strip's sheet", soft, face(20))
        for x, s in bays:
            if a <= x < b:
                z = (MAIN - KERB, MAIN - KERB + 2.4) if s == "n" else (MAIN + KERB - 2.4, MAIN + KERB)
                d.rectangle((X(x) + 1, Y(z[0]), X(x + 6.7) - 1, Y(z[1])), outline="#b9b9b6", width=2)
        for x, s, what in things:
            if a <= x < b:
                y = Y(MAIN + (KERB + .9) * (1 if s == "s" else -1))
                q, c = {"tree": (9, "#4f8f4a"), "lamp": (6, "#e8b422"), "hydrant": (5, "#c8342f"), "bin": (4, "#3b3b3b"), "bus stop": (9, "#2867b0")}[what]
                (d.rectangle if what == "bus stop" else d.ellipse)((X(x) - q, y - q, X(x) + q, y + q), fill=c, outline="#ffffff")
        for f in rows:
            if not (a <= f["block"] < b) or f["kind"] == "S":
                continue
            up = f["side"] == "n"
            wall = Y(MAIN - WALL - (21 if f["kind"] == "F" else 0)) if up else Y(MAIN + WALL)      # the point building stands back, across Market Road
            tall_ = min(f["tall"], 24) * 6
            x0, x1 = X(f["x0"]), X(f["x1"])
            top = wall - tall_ if up else wall + tall_
            box = (x0 + 1, min(wall, top), x1 - 1, max(wall, top))
            d.rectangle(box, fill="#5b6b86" if f["kind"] == "O" else tint.get(f["do"], "#ffffff" if f["trade"] == "empty" else "#cfc6b4"), outline="#4a4640", width=2)
            d.rectangle((X(door(f)) - 5, wall - 13 if up else wall, X(door(f)) + 5, wall if up else wall + 13), fill="#2b2420")
            words, sells = f["name"] or "To let", "" if f["sells"] == f["name"].lower() else f["sells"]
            fa, fb = face(22, True), face(17)
            lab = Image.new("RGBA", (420, 52), (0, 0, 0, 0))
            q = ImageDraw.Draw(lab)
            q.text((0, 0), words, ink, fa)
            if d.textlength(sells, fb) > 330:
                sells = sells.split(",")[0].split(";")[0].split(":")[0]
            q.text((0, 27), sells, soft, fb)
            if f["kind"] in "THBO":
                q = "#ffffff"
                size = 20 if d.textlength(words, face(20, True)) < x1 - x0 - 8 else 15
                w = d.textlength(words, face(size, True))
                d.text(((x0 + x1) / 2 - w / 2, top + 10), words, q, face(size, True))
                w = d.textlength("%.0f m tall" % f["tall"], fb)
                d.text(((x0 + x1) / 2 - w / 2, top + 38), "%.0f m tall" % f["tall"], q, fb)
                if f["name"] in UPSTAIRS:
                    who = "8 floors let above" if f["kind"] == "B" else "offices to rent, mostly lawyers"
                    size = 17 if d.textlength(who, fb) < x1 - x0 - 8 else 14
                    d.text(((x0 + x1) / 2 - d.textlength(who, face(size)) / 2, top + 66), who, q, face(size))
                    if f["kind"] == "O":
                        w = d.textlength("Campaign Office", face(12, True))
                        d.rectangle((x1 - w - 14, wall - 40, x1 - 2, wall - 2), fill="#cfc6b4")
                        d.text((x1 - w - 9, wall - 32), "Campaign Office", ink, face(12, True))
                continue
            lab = lab.rotate(90, expand=True)
            lab = lab.crop(lab.getbbox())
            y = top - 8 - lab.height if up else top + 8
            im.paste(lab, (int((x0 + x1) / 2 - lab.width / 2), int(y)), lab)
        for x, kinds in HOUSES.items():
            if a <= x < b:
                step = 78.0 / len(kinds)
                for j, kind in enumerate(kinds):
                    _, w, n, words = HOMES[kind]
                    mid_, half, y = x - 39 + step * (j + .5), w / 2, Y(MAIN + 19)
                    d.rectangle((X(mid_ - step / 2), Y(MAIN + WALL), X(mid_ + step / 2), y + 200), fill="#cfe0b8", outline="#b7cb9d")
                    d.rectangle((X(mid_ - half), y, X(mid_ + half), y + 78), fill="#b98a6a" if n == 1 else "#a9694f" if n < 10 else "#8c5140", outline="#4a4640", width=2)
                    if n == 1 or "flats" in kind or kind == "duplex":
                        d.polygon((X(mid_ - half), y + 78, X(mid_), y + 110, X(mid_ + half), y + 78), fill="#8f654b", outline="#4a4640")
                    doors = {1: [0], 2: [-.25, .25], 4: [0], 24: [-.375, -.125, .125, .375], 18: [-.333, 0, .333]}[n]
                    for q in doors:
                        d.rectangle((X(mid_ + q * w) - 5, y, X(mid_ + q * w) + 5, y + 13), fill="#2b2420")
                    d.text((X(mid_) - d.textlength(words, face(18)) / 2, y + 118), words, ink, face(18))
        if a <= -7600 < b:
            d.rectangle((X(-7639), Y(MAIN + WALL), X(-7561), Y(MAIN + 80)), fill="#a9cc8b")
            d.rectangle((X(-7625), Y(MAIN + 34), X(-7575), Y(MAIN + 70)), fill="#e4dcc6", outline="#4a4640", width=2)
            d.text((X(-7600) - 84, Y(MAIN + 47)), "The courthouse", ink, face(24, True))
            d.text((X(-7600) - 150, Y(MAIN + 18)), "The green: benches, old trees", ink, face(22))
        if a <= -7300 < b:
            d.rectangle((X(-7328), Y(MAIN - 40), X(-7261), Y(MAIN - WALL)), fill="#c9c0a8")
            d.text((X(-7322), Y(MAIN - 34)), "The signal tower, a bench, a fence:", ink, face(20, True))
            d.text((X(-7322), Y(MAIN - 30)), "where the train stops, across Main", soft, face(18))
        d.text((60, tall - 44), "North is up; the highway is at the right-hand end of sheet 1, the river past the left-hand end of sheet 4. Fronts are drawn folded flat, so you see their height. Parking lots are on the sheet from above.   Green tree   Yellow lamp   Red hydrant   Blue bus stop   Green light: signals", soft, face(18))
        path = os.path.join(ROOT, "art", "map", "oxgate_slice_main_%d.png" % i)
        im.save(path, optimize=True)
        print("  drawn: art/map/oxgate_slice_main_%d.png, %d by %d" % (i, wide, tall))
    strip_sheet(Image, ImageDraw, face, ink, soft, paper)
    river_sheet(r, Image, ImageDraw, face, ink, soft, paper)


def strip_sheet(Image, ImageDraw, face, ink, soft, paper):
    import plan_oxgate_crossroads as C
    k, z0, z1 = 6.0, 7738.0, 8052.0
    im = Image.new("RGB", (2250, int((z1 - z0) * k) + 230), paper)
    d = ImageDraw.Draw(im)
    U, V = (lambda x: 60 + (x + 6545) * k), (lambda z: 150 + (z - z0) * k)
    d.text((60, 22), "The highway strip, from Gully's to the corner", ink, face(44, True))
    d.text((60, 84), "From above. North is up. The lots and buildings are in the game now; the road, lights and driveways are the plan.", soft, face(24))
    d.rectangle((U(-6545), V(z0), U(-6355), V(z1)), fill="#e6dfca")
    lay = C.layout()
    inside = lambda b: min(q[0] for q in b["poly"]) > -6546 and max(q[0] for q in b["poly"]) < -6354 and min(q[1] for q in b["poly"]) > z0 and max(q[1] for q in b["poly"]) < z1
    for b in filter(inside, lay["lots"]):
        d.polygon([v for q in b["poly"] for v in (U(q[0]), V(q[1]))], fill="#cfccc4")
    for z in (7750, 7850, MAIN, 8050):
        d.rectangle((U(-6545), max(V(z0), V(z - 11)), U(-6355), min(V(z1), V(z + 11))), fill="#e2ded3")
        d.rectangle((U(-6545), max(V(z0), V(z - 7)), U(-6355), min(V(z1), V(z + 7))), fill="#55565a")
    d.rectangle((U(-6450 - 14.05), V(z0), U(-6450 + 14.05), V(z1)), fill="#e2ded3")
    for e in (-1, 1):
        d.rectangle(sorted((U(-6450 + e * 10.05), U(-6450 + e * 11.55)))[:1] + [V(z0)] + sorted((U(-6450 + e * 10.05), U(-6450 + e * 11.55)))[1:] + [V(z1)], fill="#86ab68")
    for z in (7750, 7850, MAIN, 8050):
        d.rectangle((U(-6465), max(V(z0), V(z - 7)), U(-6435), min(V(z1), V(z + 7))), fill="#55565a")
    ways = sorted((z, x, s) for x, z, s in C.driveways() if 7760 < z < 8040)
    ways = [w for w in ways if not (w[2] == "west" and w[0] < 7845)] + [(7779.5, -6470, "west"), (7820.5, -6470, "west")]
    for z, x, s in ways:
        e = -1 if s == "west" else 1
        a, b = sorted((U(-6450 + e * 9), U(-6450 + e * 22)))
        d.rectangle((a, V(z - 3.6), b, V(z + 3.6)), fill="#55565a")
    for x, z in SIDE_WAYS:
        d.rectangle((U(x - 3.6), V(z - 5), U(x + 3.6), V(z + 5)), fill="#55565a")
    d.rectangle((U(-6459.75), V(z0), U(-6440.25), V(z1)), fill="#55565a")
    for e in (-1, 1):
        x = -6450 + e * 2.15
        d.line((U(x), V(z0), U(x), V(z1)), fill="#d8b23c", width=3)
        for z in range(int(z0), int(z1), 12):
            d.line((U(-6450 + e * 5.65), V(z), U(-6450 + e * 5.65), V(z + 3)), fill="#f0efe9", width=2)
    d.rectangle((U(-6459.75), V(MAIN - 7), U(-6440.25), V(MAIN + 7)), fill="#55565a")
    for e in (-1, 1):
        for j in range(-9, 10, 2):
            d.rectangle((U(-6450 + j) - 3, V(MAIN + e * 18) - 8, U(-6450 + j) + 3, V(MAIN + e * 18) + 8), fill="#f0efe9")
        for j in range(-6, 7, 2):
            d.rectangle((U(-6450 + e * 20.7) - 8, V(MAIN + j) - 3, U(-6450 + e * 20.7) + 8, V(MAIN + j) + 3), fill="#f0efe9")
    for j, z in enumerate(range(int(z0) + 12, int(z1), 20)):
        if min(abs(z - c) for c in (7750, 7850, MAIN, 8050)) > 13 and all(abs(z - w[0]) > 5 for w in ways):
            x = U(-6450 + (10.8 if j % 2 else -10.8))
            d.ellipse((x - 6, V(z) - 6, x + 6, V(z) + 6), fill="#e8b422", outline="#ffffff")
    words = {(-6516, 7783): "Oxgate Motors", (-6426, 7782): "Gully's"}
    say = {"GasStation": "Gas", "FastFood": "Burgers", "MufflerShop": "Mufflers"}
    for b in filter(inside, lay["buildings"]):
        xs, zs = [q[0] for q in b["poly"]], [q[1] for q in b["poly"]]
        star = words.get((round(min(xs)), round(min(zs))))
        name = star or say.get(b.get("name"), b.get("name") or "")
        d.rectangle((U(min(xs)), V(min(zs)), U(max(xs)), V(max(zs))), fill="#e0803a" if star else "#b98a6a", outline="#4a4640", width=2)
        if max(zs) - min(zs) > 40:
            lab = Image.new("RGBA", (int(d.textlength(name, face(22, True))) + 4, 32), (0, 0, 0, 0))
            ImageDraw.Draw(lab).text((0, 0), name, "#ffffff", face(22, True))
            lab = lab.rotate(90, expand=True)
            im.paste(lab, (int((U(min(xs)) + U(max(xs)) - lab.width) / 2), int((V(min(zs)) + V(max(zs)) - lab.height) / 2)), lab)
        else:
            size = 20 if d.textlength(name, face(20, True)) < U(max(xs)) - U(min(xs)) - 6 else 14
            w = d.textlength(name, face(size, True))
            d.text(((U(min(xs)) + U(max(xs)) - w) / 2, (V(min(zs)) + V(max(zs))) / 2 - size * .7), name, "#ffffff", face(size, True))
    for z, n in ((7750, "Elm Street"), (7850, "University Avenue"), (MAIN, "Main Street"), (8050, "Court Street")):
        d.text((U(-6540), V(z) - 14 if z > z0 + 15 else V(z) - 14), n, "#ffffff", face(20, True))
    side = 1290
    for z, x, s in [(7762, -6439.5, "Lamps in the grass, one every 20 m, side about."), (7788, -6406, "Gully's: its sign and front lit after dark (item 788)."), (7779.5, -6470, "Oxgate Motors, in."),
                    (7820.5, -6470, "Oxgate Motors, out. At z 7820.5 it clears the bench."), (7872, -6450, "The turning lane: painted, flush, 4.3 m. Nothing to climb."), (7896, -6441, "Two lanes each way, 3.5 m each."),
                    (7857, -6394, "Driveways off the side streets, one to a lot. None is on the"), (7863.6, 7e9, "highway near its lights, so a turning car never blocks them."),
                    (MAIN - 4, -6436, "The corner: lights hung over the road, 9 m curves,"), (MAIN + 2.6, 7e9, "crossings on all four sides. It has its own drawing."), (8000, -6476, "South of the corner is the same road, built next.")]:
        if x < 1e9:
            d.line((U(x), V(z), side - 14, V(z)), fill=ink, width=2)
            d.ellipse((U(x) - 5, V(z) - 5, U(x) + 5, V(z) + 5), fill=ink)
        d.text((side, V(z) - 17), s, ink, face(25))
    path = os.path.join(ROOT, "art", "map", "oxgate_slice_strip.png")
    im.save(path, optimize=True)
    print("  drawn: art/map/oxgate_slice_strip.png, %d by %d" % im.size)


def lots_sheet(rows, bays, park, off, rear):
    from PIL import Image, ImageDraw, ImageFont
    ink, soft = "#1f2023", "#66645e"
    face = lambda size, bold=False: ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)
    k, z0, z1 = 3.4, 7846.0, 8054.0
    halves = [(-7250, -6450, 176), (-8050, -7250, 176 + (z1 - z0) * k + 90)]
    im = Image.new("RGB", (int(800 * k) + 120, int(halves[1][2] + (z1 - z0) * k) + 120), "#faf8f3")
    d = ImageDraw.Draw(im)
    d.text((60, 22), "From above: the parking lots, and what stands behind the shops", ink, face(40, True))
    x = 60
    for c, words in (("#4a5a78", "Parking lot"), ("#cfc6b4", "Main Street's shops"), ("#e4dcc6", "What is behind them"), ("#b98a6a", "Homes"), ("#a9cc8b", "Green")):
        d.rectangle((x, 90, x + 24, 114), fill=c, outline=soft)
        d.text((x + 32, 86), words, ink, face(22))
        x += 64 + int(d.textlength(words, face(22)))
    signed = [b for _, b in P.W.detail_buildings()]
    deep = {"T": 36, "B": 35, "H": 36, "O": 36, "S": 0, "F": 0}
    gone = lambda q: any(l["whose"] == "new" and l["x0"] - 1 < q[0] < l["x1"] + 1 and l["z0"] - 1 < q[1] < l["z1"] + 1 for l in park)
    for a, b, top in halves:
        X, Y = (lambda x, a=a: 60 + (x - a) * k), (lambda z, top=top: top + (z - z0) * k)
        d.rectangle((X(a), Y(z0), X(b), Y(z1)), fill="#d9d5cb")
        for m in range(int(a) + 50, int(b), 100):
            for u, v in ((7861, 7939), (7961, 8039)):
                d.rectangle((X(m - 39), Y(u), X(m + 39), Y(v)), fill="#ece6d6")
                if m != -7600 or u == 7861:
                    d.rectangle((X(m - 39), Y(u + 36), X(m + 39), Y(u + 42)), fill="#8b8b88")
        for z in (7850, MAIN, 8050):
            for u, v in RUNS.get(z, [(a, b)]):
                if max(a, u) < min(b, v):
                    d.rectangle((X(max(a, u)), max(Y(z0), Y(z - 7)), X(min(b, v)), min(Y(z1), Y(z + 7))), fill="#55565a")
        for c in range(int(a), int(b) + 1, 100):
            if c != -7350:
                d.rectangle((max(X(a), X(c - 7)), Y(z0), min(X(b), X(c + 7)), Y(z1)), fill="#55565a")
        if a <= -6500 < b:
            for u, v in ((7861, 7939), (7961, 8039)):
                d.rectangle((X(-6539), Y(u), X(-6470), Y(v)), fill="#4a5a78")
        for q in signed:
            xs, zs = [v[0] for v in q["poly"]], [v[1] for v in q["poly"]]
            mx, mz = sum(xs) / len(xs), sum(zs) / len(zs)
            back = 7855 < min(zs) and max(zs) < 7899 or 7999 < min(zs) and max(zs) < 8041
            house = q["use"] in ("mansion", "rental", "carriage", "flats")
            if not (a < min(xs) and max(xs) < b and (back or min(xs) > -6541 and 7855 < min(zs) and max(zs) < 8045 and max(xs) < -6461 or q["use"] == "carriage" and 7986 < min(zs) < 8000)) or q["use"] in ("parking", "shops") and max(xs) < -7360 or q["use"] == "parking" or gone((mx, mz)):
                continue
            d.polygon([v for u in q["poly"] for v in (X(u[0]), Y(u[1]))], fill="#b98a6a" if house else "#e4dcc6", outline="#8d877a")
        if a <= -7600 < b:
            d.rectangle((X(-7639), Y(7961), X(-7561), Y(8039)), fill="#a9cc8b")
            d.rectangle((X(-7625), Y(7984), X(-7575), Y(8020)), fill="#e4dcc6", outline="#4a4640")
            d.text((X(-7600) - 74, Y(7996)), "The courthouse", ink, face(20, True))
        for f in rear:
            if a <= f["block"] < b:
                d.rectangle((X(f["x0"]), Y(f["z0"]), X(f["x1"]), Y(f["z1"])), fill="#e4dcc6", outline="#8d877a")
        for f in rows:
            if a <= f["block"] < b and deep.get(f["kind"], 30):
                dz = deep.get(f["kind"], 30)
                u, v = (7939 - dz, 7939) if f["side"] == "n" else (7961, 7961 + dz)
                d.rectangle((X(f["x0"]), Y(u), X(f["x1"]), Y(v)), fill="#5b6b86" if f["kind"] == "O" else "#cfc6b4", outline="#4a4640")
        for m, kinds in HOUSES.items():
            if a <= m < b:
                step = 78.0 / len(kinds)
                for j, kind in enumerate(kinds):
                    c, w = m - 39 + step * (j + .5), HOMES[kind][1]
                    d.rectangle((X(c - w / 2), Y(7969), X(c + w / 2), Y(7983 if w > 50 else 7985)), fill="#b98a6a", outline="#4a4640")
        if a <= -6800 < b:
            for j in range(4):
                c = -6839 + 19.5 * (j + .5)
                d.rectangle((X(c - 6), Y(8015), X(c + 6), Y(8031)), fill="#b98a6a", outline="#4a4640")
                d.rectangle((X(c - 5.4), Y(8003), X(c + 5.4), Y(8008.4)), fill="#4a5a78")
                n = max(2, HOMES[HOUSES[-6800][j]][2]) if len(HOUSES[-6800]) == 4 else 2
                d.rectangle((X(c - n * STALL_W / 2), Y(7991.6), X(c + n * STALL_W / 2), Y(7997)), fill="#4a5a78")
        for x, s in bays:
            if a <= x < b:
                z = (MAIN - KERB, MAIN - KERB + 2.4) if s == "n" else (MAIN + KERB - 2.4, MAIN + KERB)
                d.rectangle((X(x) + 1, Y(z[0]), X(x + 6.7) - 1, Y(z[1])), outline="#b9b9b6")
        for q in park:
            if not a <= q["mid"] < b or q["side"] in "war":
                continue
            d.rectangle((X(q["x0"]), Y(q["z0"]), X(q["x1"]), Y(q["z1"])), fill="#4a5a78")
            z = q["z0"] + .7
            for pair in ((z, z + STALL), (z + STALL + AISLE, z + STALL * 3 + AISLE), (z + STALL * 3 + AISLE * 2, z + STALL * 4 + AISLE * 2)):
                x = q["x0"] + AISLE
                while x <= q["x1"] - AISLE:
                    d.line((X(x), Y(pair[0]), X(x), Y(pair[1])), fill="#aeb7c8", width=1)
                    x += STALL_W
            mz, mx = (q["z0"] + q["z1"]) / 2, (q["x0"] + q["x1"]) / 2
            d.ellipse((X(mx) - 8, Y(mz) - 8, X(mx) + 8, Y(mz) + 8), fill="#4f8f4a", outline="#ffffff")
            way = q["z1"] - .7 - STALL - AISLE / 2 if q["side"] == "n" else q["z0"] + .7 + STALL + AISLE / 2     # in and out by the aisle nearest the alley
            for e, c in ((q["x0"], q["mid"] - 43), (q["x1"], q["mid"] + 43)):
                if not (q["mid"] == -7400 and c > q["mid"]):
                    d.rectangle(sorted((X(e), X(c)))[:1] + [Y(way - 3)] + sorted((X(e), X(c)))[1:] + [Y(way + 3)], fill="#55565a")
            words = ("%s" % q["name"], "%d spaces" % q["n"])
            for j, w in enumerate(words):
                f = face(18 if d.textlength(w, face(18, True)) < X(q["x1"]) - X(q["x0"]) - 12 else 14, True)
                tw = d.textlength(w, f)
                y = Y(q["z0"]) + 16 + j * 60
                d.rectangle((X(mx) - tw / 2 - 5, y - 1, X(mx) + tw / 2 + 5, y + 25), fill="#4a5a78")
                d.text((X(mx) - tw / 2, y), w, "#ffffff", f)
        for q in off + [dict(q, z=7885.0) for q in park if q["side"] == "r"]:
            if a <= q["mid"] < b:
                u = (q["z"], q["z"] + 12) if q["z"] in (7985.0, 7882.0, 7885.0) else (q["z"] - 12, q["z"])
                d.rectangle((X(q["x0"]), Y(u[0]), X(q["x1"]), Y(u[1])), fill="#4a5a78")
                w = "%d spaces for the apartments" % q["n"] if "homes" in q else "%s, %d spaces" % (q["name"], q["n"])
                d.text((X((q["x0"] + q["x1"]) / 2) - d.textlength(w, face(15)) / 2, Y(sum(u) / 2) - 11), w, "#ffffff", face(15))
        for p, q in zip(RAIL, RAIL[1:]):
            if a < p[0] < b and a < q[0] < b and max(p[1], q[1]) > z0 and min(p[1], q[1]) < z1:
                pts = []
                for i in range(0, 41):
                    z = p[1] + (q[1] - p[1]) * i / 40
                    if z0 <= z <= z1:
                        pts.append((X(p[0] + (q[0] - p[0]) * i / 40), Y(z)))
                if len(pts) > 1:
                    d.line(pts, fill="#2b2420", width=6)
        for m, z, words in ((-7300, 7876, "The signal tower's yard"), (-7300, 8014, "The arena's plaza"), (-6494, 7926, "In the game now"), (-6494, 8026, "In the game now")):
            if a <= m < b:
                f = face(15, True)
                d.text((X(m) - d.textlength(words, f) / 2, Y(z)), words, "#ffffff" if m == -6494 else ink, f)
        for z, n in ((7850, "University Avenue"), (MAIN, "Main Street"), (8050, "Court Street")):
            d.text((X(a) + 40, Y(z) - 13 if z != 7850 else Y(z) - 11), n if a > -7300 or z != 7850 else "Cherry Street", "#ffffff", face(18, True))
        for c in range(int(a), int(b) + 1, 100):
            n = STREETS.get(c)
            if n:
                w = d.textlength(n, face(18, True))
                d.text((min(max(X(c) - w / 2, 62), X(b) - w - 2), Y(z1) + 6), n, ink, face(18, True))
        d.text((X(a), Y(z0) - 30), "The railroad to the highway" if a > -7300 else "The river to the railroad", ink, face(21, True))
    d.text((60, im.height - 40), "North is up. Apartment rows open off the alleys. Cherry and Court Streets stop at Mill Street, short of the railroad. The courthouse has its own sheet: its lot is a block south.", soft, face(18))
    im.save(os.path.join(ROOT, "art", "map", "oxgate_slice_lots.png"), optimize=True)
    print("  drawn: art/map/oxgate_slice_lots.png, %d by %d" % im.size)


def court_sheet(rows, bays, park, slant, rear):
    from PIL import Image, ImageDraw, ImageFont
    ink, soft = "#1f2023", "#66645e"
    face = lambda size, bold=False: ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)
    k, x0, x1, z0, z1 = 6.0, -7700.0, -7500.0, 7850.0, 8160.0
    im = Image.new("RGB", (2300, int((z1 - z0) * k) + 190), "#faf8f3")
    d = ImageDraw.Draw(im)
    X, Y = (lambda x: 60 + (x - x0) * k), (lambda z: 120 + (z - z0) * k)
    box = lambda a, b, c, e, f, o=None: d.rectangle((X(a), Y(b), X(c), Y(e)), fill=f, outline=o)
    d.text((60, 22), "The courthouse, and what faces it", ink, face(44, True))
    box(x0, z0, x1, z1, "#d9d5cb")
    for m in (-7700, -7600, -7500):
        for u in (7861, 7961, 8061):
            box(max(x0, m - 39), u, min(x1, m + 39), min(z1, u + 78), "#ece6d6")
            if (m, u) not in ((-7600, 7961), (-7500, 8061)):
                box(max(x0, m - 39), u + 36, min(x1, m + 39), u + 42, "#8b8b88")
    for z in (7850, MAIN, COURT, 8150):
        box(x0, max(z0, z - 7), x1, min(z1, z + 7), "#55565a")
    for c in (-7650, -7550):
        box(c - 7, z0, c + 7, z1, "#55565a")
    for _, q in P.W.detail_buildings():
        xs, zs = [v[0] for v in q["poly"]], [v[1] for v in q["poly"]]
        if max(xs) > x0 and min(xs) < x1 and min(zs) > z0 and max(zs) < z1 and (min(zs) > 7999 or max(zs) < 7899) and q["use"] != "parking" and q.get("label") != "courthouse" and not (q["use"] == "shops" and min(zs) < 8045):
            now = q.get("label") in ("county", "police", "church")
            box(max(x0, min(xs)), min(zs), min(x1, max(xs)), max(zs), "#cfc6b4" if now else "#f3efe4", "#8d877a" if now else "#cfcabb")
    for f in rear:
        if f["x1"] > x0 and f["x0"] < x1:
            box(max(x0, f["x0"]), f["z0"], min(x1, f["x1"]), f["z1"], "#e0803a" if f["do"] == "eat" else "#3f78b8" if f["do"] == "wear" else "#cfc6b4", "#4a4640")
            if f["street"][0] == "F":
                size = next(s for s in (19, 17, 15, 13) if d.textlength(f["name"], face(s, True)) < 172)
                d.text((X((f["x0"] + f["x1"]) / 2) - d.textlength(f["name"], face(size, True)) / 2, Y((f["z0"] + f["z1"]) / 2) - size * .7), f["name"], "#ffffff" if f["do"] else ink, face(size, True))
    for f in rows:
        if f["x1"] > x0 and f["x0"] < x1 and f["kind"] != "S":
            dz = {"T": 36, "B": 35, "H": 36, "O": 36}.get(f["kind"], 30)
            u = (7939 - dz, 7939) if f["side"] == "n" else (7961, 7961 + dz)
            box(max(x0, f["x0"]), u[0], min(x1, f["x1"]), u[1], "#5b6b86" if f["kind"] == "O" else "#cfc6b4", "#4a4640")
    box(-7639, 7961, -7561, 8039, "#a9cc8b")
    for a in ((-7601.5, 7961, -7598.5, 8039), (-7639, 8000.5, -7561, 8003.5)):
        box(*a, "#e2ded3")
    box(-7625, 7982, -7575, 8022, "#e4dcc6", "#4a4640")
    for q in park:
        if q["mid"] != -7600:
            continue
        box(q["x0"], q["z0"], q["x1"], q["z1"], "#4a5a78")
        z = q["z0"] + .7
        for u, v in ((z, z + STALL), (z + STALL + AISLE, z + STALL * 3 + AISLE), (z + STALL * 3 + AISLE * 2, z + STALL * 4 + AISLE * 2)):
            x = q["x0"] + AISLE
            while x <= q["x1"] - AISLE:
                d.line((X(x), Y(u), X(x), Y(v)), fill="#aeb7c8", width=1)
                x += STALL_W
        way = q["z1"] - .7 - STALL - AISLE / 2 if q["side"] == "n" else q["z0"] + .7 + STALL + AISLE / 2
        for a, b in ((-7643, q["x0"]), (q["x1"], -7557)):
            box(a, way - 3, b, way + 3, "#55565a")
        for j, w in enumerate((q["name"], "%d spaces" % q["n"])):
            tw = d.textlength(w, face(22, True))
            d.rectangle((X(-7600) - tw / 2 - 6, Y(q["z0"]) + 40 + j * 96, X(-7600) + tw / 2 + 6, Y(q["z0"]) + 72 + j * 96), fill="#4a5a78")
            d.text((X(-7600) - tw / 2, Y(q["z0"]) + 40 + j * 96), w, "#ffffff", face(22, True))
    for x, kind in slant:                                       # head-in, leaning the way the near lane runs (west)
        run, foot = STALL * math.cos(SLANT), COURT - 7
        pts = [(x, foot), (x + PITCH, foot), (x + PITCH + run, foot + STALL * math.sin(SLANT)), (x + run, foot + STALL * math.sin(SLANT))]
        d.polygon([v for u, w in pts for v in (X(u), Y(w))], fill={"access": "#2867b0", "strip": "#8fa9c9", "sheriff": "#b9893a"}.get(kind, "#4a5a78"), outline="#d9dde6")
    for x, s in bays:
        if x0 <= x and x + 6.7 < x1:
            box(x + .15, MAIN - KERB if s == "n" else MAIN + KERB - 2.4, x + 6.55, MAIN - KERB + 2.4 if s == "n" else MAIN + KERB, None, "#d0d0cd")
    for c, a in ((-7650, 7991), (-7550, 7967)):
        n = int((8033 - a) / 6.7)
        for i in range(n):
            for e in (-1, 1):
                u, v = sorted((c + e * 7, c + e * 4.6))
                box(u, a + i * 6.7 + .15, v, a + i * 6.7 + 6.55, None, "#d0d0cd")
    for j in range(-6, 7, 2):                                   # the crossing from the county building to the steps
        d.rectangle((X(-7601.6), Y(COURT + j) - 4, X(-7598.4), Y(COURT + j) + 4), fill="#f0efe9")
    box(-7590, 8040, -7587, 8042, "#c8342f", "#ffffff")
    for x, z, w, c in ((-7681, 8072, "Later", soft), (-7600, 7999, "The courthouse", ink), (-7600, 8076, "County building and jail", ink), (-7520, 8098, "Police station", ink), (-7600, 8145.5, "Walnut Street", "#ffffff"),
                       (-7680, 8145.5, "", ink), (-7600, 7946.4, "Main Street", "#ffffff"), (-7680, 8046.4, "Court Street", "#ffffff"), (-7576, 7919, "Fifth Street Bldg", "#ffffff"), (-7494, 8022, "", ink)):
        d.text((X(x) - d.textlength(w, face(20, True)) / 2, Y(z)), w, c, face(20, True))
    for c, w in ((-7650, "Fourth"), (-7550, "Fifth")):
        d.text((X(c) - d.textlength(w, face(20, True)) / 2, Y(8100)), w, "#ffffff", face(20, True))
    count = [q for _, q in slant]
    county = next((q for q in park if q["name"] == "County lot"), dict(n=0, access=0))
    kerb = dict(green_kerbs())
    side = 1330
    for z, x, words in ((7880, -7561, ["Fifth Street Building lot. Its tenants by day;", "anyone after six, for the theatre and the cafe."]),
                        (7995, -7546, ["%d bays at the kerbs of Fifth, %d on Fourth." % (kerb["Fifth"], kerb["Fourth"])]),
                        (8045, -7570, ["Head-in parking on the green's side of Court Street:", "%d bays. The crossing meets the steps." % (len(count) - count.count("strip")), "Blue: the %d accessible ones. Gold: the sheriff's." % count.count("access")]),
                        (8028, -7588.5, ["A hot dog cart by the steps, eleven to two."]), (8080, -7561, ["No parking in front of the county building:", "drop-off, and the van from the jail."]),
                        (8112, -7575, ["The alley: the jail's garage door for prisoners", "opens on it, out of sight of the green."]),
                        (8128, -7561, ["The county lot: %d spaces, %d accessible." % (county["n"], county["access"]), "Jurors, court staff, jail visitors.", "%.0f m on foot from its gate to the steps." % next(q[2] for q in busy(park) if q[0] == "The courthouse")])):
        foot = 8041 if "cart" in words[0] else 8100 if "alley" in words[0] else z
        d.line((X(x), Y(foot), X(x) + abs(Y(foot) - Y(z)), Y(z), side - 14, Y(z)), fill=ink, width=2)
        d.ellipse((X(x) - 5, Y(foot) - 5, X(x) + 5, Y(foot) + 5), fill=ink)
        for j, w in enumerate(words):
            d.text((side, Y(z) - 17 + j * 32), w, ink, face(25))
    d.text((60, im.height - 44), "North is up. Orange: order, sit, eat. Blue: try on clothes. The pale lots marked Later are not part of this first stretch.", soft, face(20))
    im.save(os.path.join(ROOT, "art", "map", "oxgate_slice_court.png"), optimize=True)
    print("  drawn: art/map/oxgate_slice_court.png, %d by %d" % im.size)


def back_sheet(rear, park):
    """Cherry Street's south side and Court Street's north side, in halves, the shops folded flat as on Main's sheets."""
    from PIL import Image, ImageDraw, ImageFont
    ink, soft = "#1f2023", "#66645e"
    face = lambda size, bold=False: ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)
    k, tall = 7.0, 545
    im = Image.new("RGB", (int(300 * k) + 120, tall * 4 + 190), "#faf8f3")
    d = ImageDraw.Draw(im)
    d.text((60, 22), "The back streets, a block either side of Main", ink, face(40, True))
    x = 60
    for c, words in (("#e0803a", "Order, sit, eat"), ("#8d5aa8", "Drink"), ("#3f78b8", "Try on clothes"), ("#cfc6b4", "Walk in, be served"), ("#4a5a78", "Parking lot")):
        d.rectangle((x, 90, x + 24, 114), fill=c)
        d.text((x + 32, 86), words, ink, face(22))
        x += 64 + int(d.textlength(words, face(22)))
    tint = {"eat": "#e0803a", "drink": "#8d5aa8", "wear": "#3f78b8"}
    for j, (street, a) in enumerate((("Cherry Street", -8050), ("Cherry Street", -7750), ("Court Street", -8050), ("Court Street", -7750))):
        up = street == "Court Street"
        top = 150 + j * tall
        X = lambda x: 60 + (x - a) * k
        road = top + (440 if up else 40)
        wall = road - 28 if up else road + 60 + 28
        d.rectangle((60, road - 28, X(a + 300), road + 88), fill="#d9d5cb")
        d.rectangle((60, road, X(a + 300), road + 60), fill="#55565a")
        for c in range(a, a + 301, 100):
            d.rectangle((max(60, X(c - 7)), road - 28 - (0 if not up else 60), min(X(a + 300), X(c + 7)), road + 88 + (60 if not up else 0)), fill="#55565a")
            n = STREETS[c].replace(" Street", "")
            w = d.textlength(n, face(18, True))
            d.text((min(max(X(c) - w / 2, 64), X(a + 300) - w - 4), road + 32), n, "#ffffff", face(18, True))
        d.text((X(a + 25), road + 14), street, "#ffffff", face(22, True))
        for f in rear:
            if not (a <= f["block"] < a + 300) or (f["street"][:2] == "Ch") == up:
                continue
            col = tint.get(f["do"], "#cfc6b4")
            if f["street"][0] == "F":                         # faces the green: drawn from above, where it stands
                y0 = wall - (8039 - f["z0"]) * k
                d.rectangle((X(f["x0"]), y0, X(f["x1"]), y0 + 12 * k), fill=col, outline="#4a4640", width=2)
                size = next(s for s in (20, 18, 16, 14) if d.textlength(f["name"], face(s, True)) < 30 * k - 12)
                d.text((X(f["x0"]) + 8, y0 + 12), f["name"], "#ffffff" if f["do"] else ink, face(size, True))
                size = next(s for s in (16, 14, 12, 11) if d.textlength(f["sells"], face(s)) < 30 * k - 12)
                d.text((X(f["x0"]) + 8, y0 + 42), f["sells"], "#ffffff" if f["do"] else soft, face(size))
                continue
            h = min(f["tall"], 18) * 6
            box = (X(f["x0"]) + 1, wall - h, X(f["x1"]) - 1, wall) if up else (X(f["x0"]) + 1, wall, X(f["x1"]) - 1, wall + h)
            d.rectangle(box, fill=col, outline="#4a4640", width=2)
            m = X(door(f))
            d.rectangle((m - 5, wall - 13 if up else wall, m + 5, wall if up else wall + 13), fill="#2b2420")
            lab = Image.new("RGBA", (420, 52), (0, 0, 0, 0))
            q = ImageDraw.Draw(lab)
            q.text((0, 0), f["name"], ink, face(21, True))
            q.text((0, 27), f["sells"], soft, face(16))
            lab = lab.rotate(90, expand=True)
            lab = lab.crop(lab.getbbox())
            im.paste(lab, (int((X(f["x0"]) + X(f["x1"]) - lab.width) / 2), int(wall - h - 8 - lab.height if up else wall + h + 8)), lab)
        for q in park:
            if a <= q["mid"] < a + 300 and q["side"] == ("s" if up else "n"):
                y = (wall - 36 * k * .55, wall) if up else (wall, wall + 36 * k * .55)
                d.rectangle((X(q["x0"]), y[0], X(q["x1"]), y[1]), fill="#4a5a78")
                for n, w in enumerate((q["name"], "%d spaces" % q["n"])):
                    d.text((X((q["x0"] + q["x1"]) / 2) - d.textlength(w, face(20, True)) / 2, y[0] + 34 + n * 30), w, "#ffffff", face(20, True))
        if up and a == -7750:
            d.rectangle((X(-7639), wall - 200, X(-7561), wall), fill="#a9cc8b")
            d.text((X(-7600) - 100, wall - 120), "The courthouse green", ink, face(20, True))
            d.rectangle((X(-7507.5), wall - 150, X(-7478), wall), fill="#e4dcc6", outline="#4a4640", width=2)
            d.text((X(-7492.7) - 32, wall - 90), "Church", ink, face(20, True))
        if not up and a == -8050:
            d.line((X(-7976), wall - 40, X(-8010), wall + 41 * k), fill="#55565a", width=int(11 * k))
            d.text((X(-7988), wall + 40 * k + 14), "Market Road", ink, face(20, True))
    d.text((60, im.height - 34), "North is up. Across Cherry and Court Streets is open ground until the next stretch is built, but for the county building and the police station.", soft, face(18))
    im.save(os.path.join(ROOT, "art", "map", "oxgate_slice_back.png"), optimize=True)
    print("  drawn: art/map/oxgate_slice_back.png, %d by %d" % im.size)


def map_sheet(rows, things, rear, park, r):
    """The whole stretch from above, on one sheet: everything it builds."""
    from PIL import Image, ImageDraw, ImageFont
    ink, soft = "#1f2023", "#66645e"
    face = lambda size, bold=False: ImageFont.truetype("segoeuib.ttf" if bold else "segoeui.ttf", size)
    k, x0, x1, z0, z1 = 1.22, -8780.0, -6330.0, 7540.0, 8340.0
    im = Image.new("RGB", (int((x1 - x0) * k) + 120, int((z1 - z0) * k) + 330), "#faf8f3")
    d = ImageDraw.Draw(im)
    X, Y = (lambda x: 60 + (x - x0) * k), (lambda z: 190 + (z - z0) * k)
    box = lambda a, b, c, e, f, o=None: d.rectangle((X(a), Y(b), X(c), Y(e)), fill=f, outline=o)
    d.text((60, 22), "The whole stretch, from Gully's to the river", ink, face(44, True))
    x = 60
    for c, words in (("#cfc6b4", "Shops, offices"), ("#b98a6a", "Homes"), ("#4a5a78", "Parking lot"), ("#c23b4b", "Seen from Main, built with it"), ("#2867b0", "Bus stop"), ("#8fbf74", "Green"), ("#e6dfca", "Open ground until later")):
        d.rectangle((x, 100, x + 24, 124), fill=c, outline=soft)
        d.text((x + 32, 96), words, ink, face(22))
        x += 64 + int(d.textlength(words, face(22)))
    box(x0, z0, x1, z1, "#e6dfca")
    box(-8425, z0, -8365, z1, "#b59e74")
    box(-8365, z0, EDGE, z1, "#69a3d6")
    box(EDGE, 7560, FOOT, 8320, "#8fbf74")
    box(FOOT, z0, STREET, z1, "#cbb98f")
    road = "#55565a"
    for m in range(-8000, -6500, 100):
        for u in (7861, 7961):
            box(m - 43, u - 4, m + 43, u + 82, "#d9d5cb")
    for z, runs in RUNS.items():
        for a, b in runs:
            box(a - 7, z - 7, b, z + 7, road)
    for c in range(-8050, -6449, 100):
        if c not in (-7350,):
            box(c - 7, 7843 if c < -7250 or c > -7150 or True else 7843, c + 7, 8057, road)
    box(-8057, z0, -8043, z1, road)
    box(-6460, z0, -6440, z1, road)
    for z in range(7650, 8300, 100):                        # the strip's own streets, in the game now
        box(-6557, z - 7, x1, z + 7, road)
    for c in (-6550, -6350):
        box(c - 7, z0, c + 7, z1, road)
    for c, z in ((-7650, 8157), (-7550, 8157), (-7450, 8157), (-7250, 8257)):
        box(c - 7, 8043, c + 7, z, road)
    box(-7657, 8143, -7443, 8157, road)
    box(-7257, 8143, -7243, 8157, road)
    d.line((X(-7391), Y(8150), X(-7250), Y(8150)), fill=road, width=17)
    box(x0, 7943, x1, 7957, road)
    d.line((X(-8050 + (MAIN - z0) * .8333), Y(z0), X(-8050), Y(MAIN)), fill=road, width=15)
    for side in (-1, 1):
        a, b = MAIN + side * 30, MAIN + side * (30 + r["road"])
        d.line((X(FOOT - 4), Y(MAIN), X(FOOT - 4), Y(a), X(STREET - 9), Y(b - side * 14), X(STREET), Y(b)), fill=road, width=10, joint="curve")
    for q in (LANDING, APRON):
        box(*q, "#c9c5ba")
    box(r["west"], 7943, STREET, 7957, "#3a3b40")
    for f in rows + rear:
        if f["kind"] in "SF" and "street" not in f:
            continue
        dz = {"T": 36, "B": 35, "H": 36, "O": 36}.get(f["kind"], 30)
        u = (f["z0"], f["z1"]) if "street" in f else (7939 - dz, 7939) if f["side"] == "n" else (7961, 7961 + dz)
        box(f["x0"], u[0], f["x1"], u[1], "#cfc6b4", "#8d877a")
    for m, kinds in HOUSES.items():
        for j, kind in enumerate(kinds):
            c, w = m - 39 + 78.0 / len(kinds) * (j + .5), HOMES[kind][1]
            box(c - w / 2, 7969, c + w / 2, 7985, "#b98a6a")
    for m in (-7200, -7100, -7000, -6900, -6800, -6700):
        for j in range(6):
            box(m - 36 + 12.4 * j, 7867, m - 26 + 12.4 * j, 7882, "#b98a6a")
    for m in (-7200, -7100, -7000, -6800):
        for j in range(4):
            box(m - 35 + 19.5 * j, 8014, m - 23 + 19.5 * j, 8031, "#b98a6a")
    for a, b, c, e in ((-6636, 7866, -6564, 7880), (-6636, 8020, -6564, 8034)):
        box(a, b, c, e, "#b98a6a")
    for q in park:
        box(q["x0"], q["z0"], q["x1"], q["z1"], "#4a5a78")
    import plan_oxgate_crossroads as C
    lay = C.layout()
    for key, col in (("lots", "#4a5a78"), ("buildings", "#cfc6b4")):
        for b in lay[key]:
            xs, zs = [q[0] for q in b["poly"]], [q[1] for q in b["poly"]]
            if min(xs) > -6546 and max(xs) < -6354 and min(zs) > z0 + 10 and max(zs) < z1 - 10:
                star = (round(min(xs)), round(min(zs))) in ((-6516, 7783), (-6426, 7782))
                box(min(xs), min(zs), max(xs), max(zs), "#e0803a" if star else col)
    import re as _re
    here = dict((q[2], (q[0], q[1])) for q in WEST_BANK)
    for c in MAP["cells"]:                                  # the town's edge as it stands: its houses where they are, or where they move to
        n = c.get("block", "")[5:]
        if not n.startswith("oxgate_edge_w") or not 76 <= c["at"][1] <= 82:
            continue
        cx, cz = here.get(n, (c["at"][0] * 100, c["at"][1] * 100))
        for node, tf in _re.findall(r'\[node name="(\w+)"[^\]]*parent="Buildings"[^\]]*\]\s*transform = Transform3D\(([^)]*)\)', open(os.path.join(ROOT, "mods", "base", "blocks", n + ".tscn"), encoding="utf8").read()):
            v = [float(u) for u in tf.split(",")]
            if "Shed" in node or "TownLimit" in node:
                continue
            box(cx + v[9] - 6, cz + v[11] - 5, cx + v[9] + 6, cz + v[11] + 5, "#b98a6a")
    box(-7639, 7961, -7561, 8039, "#8fbf74")
    box(-7625, 7982, -7575, 8022, "#c23b4b", ink)
    box(-7335, 8000, -7261, 8043, "#d9d5cb")
    for n, _, a, b, c, e, _ in SEEN:
        box(a, b, c, e, "#c23b4b", ink)
    box(-7328, 7910, -7306, 7930, "#c23b4b", ink)
    line = [(p_[0], p_[1]) for p_ in RAIL if 7400 < p_[1] < 8600 and p_[0] < -7000]
    pts = [(X(rail_x(z)), Y(z)) for z in range(int(z0), int(z1) + 1, 10)]
    d.line(pts, fill="#1b1613", width=5)
    head, tail = train()
    d.line([(X(rail_x(z)), Y(z)) for z in range(int(head), int(tail) + 1, 6)], fill="#c8342f", width=9)
    for x, s, what in things:
        if what == "bus stop":
            y = MAIN + (9 if s == "s" else -9)
            d.rectangle((X(x) - 6, Y(y) - 6, X(x) + 6, Y(y) + 6), fill="#2867b0", outline="#ffffff")
    for c in SIGNALS:
        d.ellipse((X(c) - 7, Y(MAIN) - 7, X(c) + 7, Y(MAIN) + 7), fill="#2f9e4f", outline="#ffffff", width=2)
    halo = lambda x, y, w, c=ink, s=20: d.text((X(x) - d.textlength(w, face(s, True)) / 2, Y(y)), w, c, face(s, True), stroke_width=3, stroke_fill="#ffffff" if c == ink else ink)
    for x, y, w in ((-7600, 7993, "Courthouse"), (-7600, 8070, "County and jail"), (-7500, 8092, "Police"), (-7306, 8092, "Arena"), (-7150, 7792, "Old Main"), (-6420, 7760, "Gully's"), (-7816, 7912, "Theatre"), (-7673, 7912, "Bank"),
                    (-7576, 7912, "Offices"), (-7518, 7888, "Beepis"), (-7212, 7908, ""), (-8190, 7700, "Riverside park"), (-8298, 7760, "The river"), (-7318, 7884, "Signal tower"), (-7520, 8232, "The railroad"), (-8620, 7850, "Houses moved here"), (-7323, 8190, "Arena lot"), (-6500, 8180, "")):
        halo(x, y, w)
    for x, y, w in ((-7020, 7939, "Main Street"), (-7820, 7842, "Cherry"), (-7820, 8042, "Court"), (-6930, 7842, "University Avenue"), (-6930, 8042, "Court"), (-8480, 7939, "To the farms")):
        d.text((X(x) - d.textlength(w, face(15, True)) / 2, Y(y)), w, "#ffffff", face(15, True))
    for c in range(-8050, -6449, 100):
        n = {-8050: "Water", -7450: "Mill", -7150: "College", -6450: "Highway"}.get(c, STREETS.get(c, ""))
        d.text((X(c) - d.textlength(n, face(15, True)) / 2, Y(z1) + 6), n, ink, face(15, True))
    d.text((60, im.height - 92), "North is up. Green dots are traffic lights. The red bar is the freight train, stopped at its signal with its cars across Main.", ink, face(22))
    d.text((60, im.height - 58), "Everything in color is built in this stretch. The strip by the highway is in the game now.", ink, face(22))
    im.save(os.path.join(ROOT, "art", "map", "oxgate_slice_map.png"), optimize=True)
    print("  drawn: art/map/oxgate_slice_map.png, %d by %d" % im.size)


def river_sheet(r, Image, ImageDraw, face, ink, soft, paper):
    im = Image.new("RGB", (2400, 1900), paper)
    d = ImageDraw.Draw(im)
    d.text((60, 22), "The river at Main", ink, face(44, True))
    d.text((60, 82), "Cut through along Main Street, looking north. Heights are over the water; up and across are the same scale.", soft, face(24))
    k = 5.0
    X = lambda x: 80 + (x + 8510) * k
    Y = lambda h: 420 - h * k
    d.rectangle((X(-8390), Y(0), X(EDGE), Y(-4)), fill="#69a3d6")
    old = [(X(x), Y(land.at(x, MAIN))) for x in range(-8510, -8029, 5)]
    now = [(X(x), Y(land.at(x, MAIN))) for x in range(-8510, -8235, 5)] + [(X(EDGE), Y(-3.8)), (X(EDGE), Y(QUAY)), (X(FOOT), Y(QUAY)), (X(STREET), Y(r["top"])), (X(-8030), Y(r["top"]))]
    d.polygon(now + [(X(-8030), Y(-12)), (X(-8510), Y(-12))], fill="#b59e74")
    for p, q in list(zip(old, old[1:]))[::2]:
        d.line((p, q), fill="#a0522d", width=3)
    d.rectangle((X(r["west"]), Y(r["top"]), X(STREET), Y(r["top"] - 1.6)), fill="#44454a")
    for x in [p for p in PIERS if p > r["west"] + 10]:
        d.rectangle((X(x) - 4, Y(r["top"] - 1.6), X(x) + 4, Y(QUAY if x > EDGE else -4)), fill="#77787c")
    d.rectangle((X(-8036), Y(r["top"] + 14), X(-8030), Y(r["top"])), fill="#b98a6a")
    lab = lambda x, y, t, c=ink, s=23, bold=True: d.text((x, y), t, c, face(s, bold))
    lab(X(-8330), Y(r["top"]) - 40, "Main Street's bridge, %.0f m long" % (STREET - r["west"]))
    lab(X(-8330), Y(0) + 26, "The river, 28 m below the town", "#1d4f80")
    lab(X(-8224), Y(QUAY) + 8, "Riverside park: 80 m, flat", "#173f1b", 22)
    lab(X(-8118), Y(QUAY) + 8, "The bank, 93 m", ink, 22)
    lab(X(-8142), Y(r["top"]) - 70, "Water Street", ink, 22)
    lab(X(-8505), Y(-12) + 8, "The dashed line is the gorge's side without the park. The park is cut out of it.", "#a0522d", 21, False)
    lab(X(-8505), Y(3), "West bank", ink, 22)
    # from above
    m = 1.62
    U = lambda x: 80 + (x + 8510) * m * 1.62
    V = lambda z: 640 + (z - 7520) * m * .94
    top, end = V(7520), V(8330)
    lab(80, 560, "From above. North is up.", ink, 30)
    d.rectangle((U(-8510), top, U(-8030), end), fill="#e6dfca")
    d.rectangle((U(-8425), top, U(-8365), end), fill="#b59e74")
    d.rectangle((U(-8365), top, U(EDGE), end), fill="#69a3d6")
    d.rectangle((U(EDGE), top, U(FOOT), V(7560)), fill="#b59e74")
    d.rectangle((U(FOOT), top, U(STREET), end), fill="#cbb98f")
    d.rectangle((U(EDGE), V(7560), U(FOOT), V(8320)), fill="#8fbf74")
    d.rectangle((U(STREET), top, U(-8043), end), fill="#55565a")
    for side in (-1, 1):
        z0, z1 = MAIN + side * 30, MAIN + side * (30 + r["road"])
        d.line((U(FOOT - 4), V(MAIN), U(FOOT - 4), V(z0), U(STREET - 9), V(z1 - side * 14), U(STREET), V(z1)), fill="#55565a", width=18, joint="curve")
    for q in (LANDING, APRON):
        d.rectangle((U(q[0]), V(q[1]), U(q[2]), V(q[3])), fill="#c9c5ba")
    for q in landing_bays():
        d.rectangle((U(q[0]), V(q[1]), U(q[2]), V(q[3])), fill="#4a5a78", outline="#c9c5ba")
    d.line((U(WALK), V(7562), U(WALK), V(MAIN - 24), U(JOG), V(MAIN - 16), U(JOG), V(MAIN + 16), U(WALK), V(MAIN + 24), U(WALK), V(8318)), fill="#f3ead0", width=9, joint="curve")
    d.line((U(FOOT), V(7966.5), U(STREET), V(7966.5)), fill="#ffffff", width=9)
    d.rectangle((U(r["west"]), V(7943), U(-8030), V(7957)), fill="#3a3b40")
    for x in [p for p in PIERS if p > r["west"] + 10]:
        d.rectangle((U(x) - 2, V(MAIN - 7), U(x) + 2, V(MAIN + 7)), fill="#d9d9d6")
    d.rectangle((U(LIFT[0]) - 6, V(LIFT[1]) - 5, U(LIFT[0]) + 6, V(LIFT[1]) + 5), fill="#e0803a", outline=ink, width=2)
    d.polygon((U(EDGE), V(7984), U(EDGE - 16), V(7984), U(EDGE - 16), V(7994), U(EDGE), V(7994)), fill="#e9e6dd")
    d.rectangle((U(EDGE - 12), V(7998), U(EDGE), V(8001.5)), fill="#8a6a45", outline=ink)                 # the ramp's own floating dock, two boats at it
    for z in (7996, 8003.5):
        d.ellipse((U(EDGE - 11), V(z - 1.6), U(EDGE - 5.5), V(z + 1.6)), fill="#ffffff", outline=ink)
    for z in range(7575, 8320, 30):
        x = U(JOG if abs(z - MAIN) < 20 else WALK) + 9
        d.ellipse((x - 4, V(z) - 4, x + 4, V(z) + 4), fill="#e8b422", outline="#ffffff")
    d.line((U(STREET) - 5, V(7615), U(STREET) - 5, V(8285)), fill="#e2ded3", width=8)
    d.line((U(STREET) - 9, V(7615), U(STREET) - 9, V(8285)), fill=ink, width=2)
    for z in range(7575, 8320, 30):
        if not 7600 < z < 8300 or True:
            d.ellipse((U(-8043) + 3, V(z) - 4, U(-8043) + 11, V(z) + 4), fill="#e8b422", outline="#ffffff")
    for x in range(int(r["west"]) + 12, int(STREET), 40):
        d.ellipse((U(x) - 4, V(7943) - 4, U(x) + 4, V(7943) + 4), fill="#e8b422", outline="#ffffff")
    for z in range(7590, 8310, 26):
        if not 7905 < z < 8005:
            for x in (-8208, -8176):
                d.ellipse((U(x) - 8, V(z) - 8, U(x) + 8, V(z) + 8), fill="#4f8f4a")
    d.rectangle((U(-8200) - 26, V(8120) - 22, U(-8200) + 26, V(8120) + 22), fill="#e4dcc6", outline=ink, width=2)
    d.rectangle((U(-8200) - 18, V(7760) - 13, U(-8200) + 18, V(7760) + 13), fill="#b98a6a", outline=ink, width=2)
    side = 1420
    notes = [(MAIN, "Main Street's bridge, its piers in white. It passes over the landing.", U(-8100)), (LIFT[1], "The lift, from the bridge's pavement to the landing.", U(LIFT[0])), (7966.5, "The stair: %d steps in %d flights, a landing between each." % (r["steps"], r["flights"]), U(-8090)), (7989, "The boat ramp: two lanes, 14 in 100. %d trailers and %d cars park on the landing." % (sum(q[4] == "trailer" for q in landing_bays()), sum(q[4] in ("car", "access") for q in landing_bays())), U(EDGE - 8)),
             (7760, "The picnic shelter, and the lawn round it.", U(-8194)), (8120, "The bandshell, facing the lawn and the bank people sit on.", U(-8190)), (7700, "The road down, north: %.0f m at 9.5 in 100." % r["road"], U(-8080)), (8215, "The road down, south: the same. Down one, up the other.", U(-8085)),
             (7640, "The river walk: a rail, ladders out of the water, a lamp every 30 m.", U(WALK)), (7870, "Water Street's walk along the top: a rail, benches, the view.", U(STREET) - 6),
             (7999.5, "The dock, with two motorboats tied to it. They are there to take.", U(EDGE - 8))]
    ys = sorted(notes, key=lambda q: q[0] - (8 if "stair" in q[1] else 0))      # the stair before the lift, so their lines do not cross
    last = 0
    for z, t, x in ys:
        y = max(V(z), last + 62)
        last = y
        d.line((x, V(z), side - 60, y, side - 12, y), fill=ink, width=2)
        d.ellipse((x - 5, V(z) - 5, x + 5, V(z) + 5), fill=ink)
        d.text((side, y - 17), t, ink, face(25))
    path = os.path.join(ROOT, "art", "map", "oxgate_slice_river.png")
    im.save(path, optimize=True)
    print("  drawn: art/map/oxgate_slice_river.png, 2400 by 1900")


if __name__ == "__main__":
    sys.exit(main())
