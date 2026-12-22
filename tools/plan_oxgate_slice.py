#!/usr/bin/env python3
"""Oxgate's vertical slice, drawn in full (walaby, 2026-12-21: "lets prepare oxgate as a vertical slice"): Main Street front by front
from the highway to the river, its lamps, trees, parking and lights, and the river at Main with the ground, the road down, the stair
and the park. A plan: nothing in the game reads it.

    python tools/plan_oxgate_slice.py            the numbers and the checks (PLAN_SLICE: PASS or FAIL)
    python tools/plan_oxgate_slice.py --draw     and art/map/oxgate_slice_strip.png, _main_1..4.png, _lots.png and _river.png
    python tools/plan_oxgate_slice.py --list     every front as a table, for docs/towns/oxgate_slice_fronts.md
    --break=fit | twin | door | dark | idle | steep | stair | name | homes | floors | bay | hydrant | pier | pilot | lots | rail | track | access      made faults, each must FAIL

The fronts' widths are the kit's own models, so a row is built by standing them side by side. x east, z south, metres.
"""
import json
import math
import os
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
    -8000: ["F|The Flatiron Tap|tavern, at the point of Market Road|pub|drink", "@-8004", "C|Landing Outfitters|rope, waders, life jackets|shop|", "W|Haddad's Lunch Counter|lunch since 1919|food|eat", "C|Kessler Print & Sign|every sign on this street|shop|"],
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
STREETS = {-8050: "Water Street", -7950: "First", -7850: "Second", -7750: "Third", -7650: "Fourth", -7550: "Fifth", -7450: "Mill Street", -7150: "College Avenue", -6450: "The highway"}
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
LOTS = [(-7900, "n", -7939, -7861, "Second Street lot", "signed", "public, paid; the theatre's crowd at night"),
        (-7900, "s", -7939, -7861, "Market lot", "signed", "public, paid; wedding guests at Mendez Hall"),
        (-7600, "n", -7639, -7561, "Fifth Street Building lot", "signed", "its tenants by day, anyone after six"),
        (-7400, "n", -7439, -7359, "Mill Street lot", "signed", "public; shift change"),
        (-7400, "s", -7439, -7394, "Grocery lot", "signed", "the grocery's customers"),
        (-7100, "n", -7139, -7061, "College Avenue lot", "new", "public, paid; tows at midnight"),
        (-6900, "s", -6939, -6861, "Permit lot", "new", "students with a permit, and their visitors"),
        (-6700, "s", -6739, -6661, "Strip lot", "new", "free; the shops at the highway end")]
if BREAK == "lots":
    LOTS = [q for q in LOTS if q[5] == "signed"]
# A single row off the alley behind each apartment building: (square, side, x0, x1, z of the row's building side, homes).
ROWS = [(-6900, "s", -6936, -6864, 7985.0, 24), (-6700, "s", -6736, -6664, 7985.0, 18), (-6600, "n", -6636, -6564, 7882.0, 0), (-6600, "s", -6636, -6564, 8018.0, 0)]


def accessible(n):
    """Accessible spaces a lot of n must have: 2010 ADA Standards, table 208.2 (to 150 spaces)."""
    return 0 if BREAK == "access" else next(a for a, most in enumerate((25, 50, 75, 100, 150), 1) if n <= most)


def needed(n):
    return next(a for a, most in enumerate((25, 50, 75, 100, 150), 1) if n <= most)


def lots():
    """[{x0, x1, z0, z1, n (spaces), access, cars, ...}]; a lot by the rails stops 20 m short of them, as the signed plans have it."""
    out = []
    for mid, side, x0, x1, name, whose, use in LOTS:
        z0, z1 = (7861.0, 7897.0) if side == "n" else (8003.0, 8039.0)
        full = x1
        while BREAK != "rail" and min(to_line(x1, z, RAIL) for z in range(int(z0), int(z1) + 1, 4)) < 20:
            x1 -= .5
        n = 4 * int((x1 - x0 - 2 * AISLE) / STALL_W) - 2                    # four rows between two end aisles, less an island with a tree in the middle pair
        n -= math.ceil(needed(n) / 2)                                       # the striped strips beside the accessible spaces
        out.append(dict(mid=mid, side=side, x0=x0, x1=x1, z0=z0, z1=z1, n=n, access=accessible(n), cars=min(16, n // 4), name=name, whose=whose, use=use, cut=full - x1))
    return out


def rows_off_alley():
    return [dict(mid=m, side=s, x0=a, x1=b, z=z, homes=h, n=int((b - a) / STALL_W) - 1) for m, s, a, b, z, h in ROWS]


def walk(f, park):
    """Metres on foot from a front's door to the nearest lot: along Main to the lot's side street, then up it."""
    x = min(max(door(f), f["x0"]), f["x1"])
    return min(abs(x - c) + 53 for q in park for c in (q["mid"] - 50, q["mid"] + 50) if c != -7350)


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
    for x, s in ((-7830, "n"), (-7830, "s"), (-7430, "n"), (-7430, "s"), (-7130, "n"), (-7130, "s"), (-6630, "n"), (-6630, "s")):
        put(x, s, "bus stop", 2.0)
    for b in range(-8000, -6500, 100):
        for s in "ns":
            for x in ((b - 20, b + 20) if s == "n" else (b,)):
                put(x, s, "lamp", 2.0)
        for s in "ns":
            if b == -7300 and s == "n":
                continue
            for dx in (-30, -8, 10, 30):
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
    if "--list" in ARGS:
        for f in sorted(rows, key=lambda f: (-f["block"], f["side"], -f["x0"])):
            o = OPEN[f["trade"]]
            print("| %d | %s | %s | %s | %s | %s |" % (number(f), f["name"] or "(to let)", f["sells"], "shut" if o == (0, 0) else "all hours" if o == (0, 24) else "%d to %d" % (o[0], o[1] % 24), DO[f["do"]][1] if f["do"] else "", f["model"].replace("*", " (new)")))
        return 0
    open_ = [f for f in rows if f["trade"] != "empty"]
    does = [f for f in open_ if f["do"]]
    print("Main Street, the highway to the river: %d fronts, %d open, %d to let, %d with something to do" % (len(rows), len(open_), len(rows) - len(open_), len(does)))
    least = min(list(left_n.values()) + list(left_s.values()))
    loose = {k: v for part in (left_n, left_s) for k, v in part.items() if v > 3 and k not in (-7400, -7300)}      # those two stop short, clear of the rails
    ok("every row fits its square", least >= -0.01 and not loose, "at most %.1f m over in a row, a passage to the alley; the two by the railroad stop short of it" % max(v for part in (left_n, left_s) for k, v in part.items() if k not in (-7400, -7300)))
    ok("no front beside or across from its twin", short == 0, "%d wide fronts, %d narrow and %d corners; %d would repeat" % (len(MODELS["W"]), len(MODELS["N"]), len(MODELS["C"]), short))
    names = [f["name"] for f in rows if f["name"]]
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
    shops = min((to_line(x, MAIN + e * (WALL + deep), RAIL), f["name"]) for f in rows if f["kind"] not in "FS" for e in ((1 if f["side"] == "s" else -1),) for x in (f["x0"], f["x1"]) for deep in (0, 30))
    clear = min(min(to_line(q["x1"], z, RAIL) for z in range(int(q["z0"]), int(q["z1"]) + 1, 4)) for q in park)
    ok("shops and lots are 20 m clear of the rails", shops[0] >= 19.5 and clear >= 19.5, "nearest shop %.1f m, %s; " % shops + ", ".join("%s cut back %.0f m" % (q["name"], q["cut"]) for q in park if q["cut"]))
    ok("accessible spaces, as the ADA's table", all(q["access"] >= needed(q["n"]) for q in park), "%d of them" % sum(q["access"] for q in park))
    ok("a space for every apartment", all(q["n"] >= q["homes"] for q in off), "%d spaces in %d rows off the alleys" % (sum(q["n"] for q in off), len(off)))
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
        lots_sheet(rows, bays, park, off)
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
                    rail = lambda z: next(p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1]) for p, q in zip(RAIL, RAIL[1:]) if (p[1] - z) * (q[1] - z) <= 0 and abs(p[0] - TRACK) < 400)
                    d.line((X(rail(MAIN - 45)), Y(MAIN - 45), X(rail(MAIN + 45)), Y(MAIN + 45)), fill="#2b2420", width=8)
                    d.text((X(TRACK) + 34, Y(MAIN) - 14), "railroad, gates", "#ffffff", face(20, True))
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
            name = STREETS.get(c)
            if name:
                f = face(20, True)
                w = d.textlength(name, f)
                end = c in (int(a), int(b)) and w > 90
                d.text((min(max(X(c) - w / 2, 62), wide - 62 - w), Y(MAIN + 37) if end else Y(MAIN) + 20), name, ink if end else "#ffffff", f)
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
            d.text((X(-7600) - 150, Y(MAIN + 18)), "The green: bandstand, benches", ink, face(22))
        if a <= -7300 < b:
            d.rectangle((X(-7328), Y(MAIN - 40), X(-7261), Y(MAIN - WALL)), fill="#c9c0a8")
            d.text((X(-7322), Y(MAIN - 34)), "The signal tower, a bench, a fence:", ink, face(20, True))
            d.text((X(-7322), Y(MAIN - 30)), "where people wait to watch the train", soft, face(18))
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
                    (MAIN - 4, -6436, "The corner: lights hung over the road, 9 m curves,"), (MAIN + 22, -6440, "crossings on all four sides. It has its own drawing."), (8000, -6476, "South of the corner is the same road, built next.")]:
        d.line((U(x), V(z), side - 14, V(z)), fill=ink, width=2)
        d.ellipse((U(x) - 5, V(z) - 5, U(x) + 5, V(z) + 5), fill=ink)
        d.text((side, V(z) - 17), s, ink, face(25))
    path = os.path.join(ROOT, "art", "map", "oxgate_slice_strip.png")
    im.save(path, optimize=True)
    print("  drawn: art/map/oxgate_slice_strip.png, %d by %d" % im.size)


def lots_sheet(rows, bays, park, off):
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
            d.rectangle((X(a), max(Y(z0), Y(z - 7)), X(b), min(Y(z1), Y(z + 7))), fill="#55565a")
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
            if not (a < min(xs) and max(xs) < b and (back or min(xs) > -6541 and 7855 < min(zs) and max(zs) < 8045 and max(xs) < -6461 or q["use"] == "carriage" and 7986 < min(zs) < 8000)) or q["use"] == "parking" or gone((mx, mz)):
                continue
            d.polygon([v for u in q["poly"] for v in (X(u[0]), Y(u[1]))], fill="#b98a6a" if house else "#e4dcc6", outline="#8d877a")
        if a <= -7600 < b:
            d.rectangle((X(-7639), Y(7961), X(-7561), Y(8039)), fill="#a9cc8b")
            d.rectangle((X(-7625), Y(7984), X(-7575), Y(8020)), fill="#e4dcc6", outline="#4a4640")
            d.text((X(-7600) - 74, Y(7996)), "The courthouse", ink, face(20, True))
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
        for x, s in bays:
            if a <= x < b:
                z = (MAIN - KERB, MAIN - KERB + 2.4) if s == "n" else (MAIN + KERB - 2.4, MAIN + KERB)
                d.rectangle((X(x) + 1, Y(z[0]), X(x + 6.7) - 1, Y(z[1])), outline="#b9b9b6")
        for q in park:
            if not a <= q["mid"] < b:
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
        for q in off:
            if a <= q["mid"] < b:
                u = (q["z"], q["z"] + 12) if q["z"] in (7985.0, 7882.0) else (q["z"] - 12, q["z"])
                d.rectangle((X(q["x0"]), Y(u[0]), X(q["x1"]), Y(u[1])), fill="#4a5a78")
                w = "%d spaces for the apartments" % q["n"]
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
    d.text((60, im.height - 40), "North is up. The back halves are what the signed drawings have, but for the three new lots. Apartment rows open off the alleys.", soft, face(18))
    im.save(os.path.join(ROOT, "art", "map", "oxgate_slice_lots.png"), optimize=True)
    print("  drawn: art/map/oxgate_slice_lots.png, %d by %d" % im.size)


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
    d.rectangle((U(EDGE), V(7925), U(FOOT), V(7975)), fill="#c9c5ba")
    d.line((U(WALK), V(7562), U(WALK), V(MAIN - 24), U(JOG), V(MAIN - 16), U(JOG), V(MAIN + 16), U(WALK), V(MAIN + 24), U(WALK), V(8318)), fill="#f3ead0", width=9, joint="curve")
    d.line((U(FOOT), V(7966.5), U(STREET), V(7966.5)), fill="#ffffff", width=9)
    d.rectangle((U(r["west"]), V(7943), U(-8030), V(7957)), fill="#3a3b40")
    for x in [p for p in PIERS if p > r["west"] + 10]:
        d.rectangle((U(x) - 2, V(MAIN - 7), U(x) + 2, V(MAIN + 7)), fill="#d9d9d6")
    d.rectangle((U(LIFT[0]) - 6, V(LIFT[1]) - 5, U(LIFT[0]) + 6, V(LIFT[1]) + 5), fill="#e0803a", outline=ink, width=2)
    d.polygon((U(EDGE), V(7984), U(EDGE - 16), V(7984), U(EDGE - 16), V(7994), U(EDGE), V(7994)), fill="#e9e6dd")
    for z in range(7590, 8310, 26):
        if not 7905 < z < 8005:
            for x in (-8208, -8176):
                d.ellipse((U(x) - 8, V(z) - 8, U(x) + 8, V(z) + 8), fill="#4f8f4a")
    d.rectangle((U(-8200) - 26, V(8120) - 22, U(-8200) + 26, V(8120) + 22), fill="#e4dcc6", outline=ink, width=2)
    d.rectangle((U(-8200) - 18, V(7760) - 13, U(-8200) + 18, V(7760) + 13), fill="#b98a6a", outline=ink, width=2)
    side = 1420
    notes = [(MAIN, "Main Street's bridge, its piers in white. It passes over the landing.", U(-8100)), (LIFT[1], "The lift, from the bridge's pavement to the landing.", U(LIFT[0])), (7966.5, "The stair: %d steps in %d flights, a landing between each." % (r["steps"], r["flights"]), U(-8090)), (7989, "The boat ramp: two lanes, 14 in 100. Trailers park on the landing.", U(EDGE - 8)),
             (7760, "The picnic shelter, and the lawn round it.", U(-8194)), (8120, "The bandshell, facing the lawn and the bank people sit on.", U(-8190)), (7680, "The road down, north: %.0f m at 9.5 in 100." % r["road"], U(-8080)), (8215, "The road down, south: the same. Down one, up the other.", U(-8085)),
             (7600, "The river walk, with a rail and ladders. It steps round a pier under the bridge.", U(WALK))]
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
