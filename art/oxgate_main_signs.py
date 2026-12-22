"""The shops' names on Oxgate's Main Street, a block at a time (docs/towns/oxgate_slice.md).

Run with:  python art/build.py oxgate_main_signs            every block
           python art/build.py oxgate_main_signs -- 3 4     those blocks only
Writes one model a side of the street that has shops, mods/base/models/oxgate_main_signs_<block><n or s>.glb, and its record.

Every name is PAINTED (walaby, 2026-12-22: "what do we gain by doing this the expensive way?"): a sign is a simple panel
with a picture of its name on it, from one image a side of the block, painted by art/lib/oc_painter_signs.py in letters of
our own. Until then each letter was modelled as strokes and these models were 29% of Main Street.

The panels are of five shapes: flat, with a curved, a stepped or a clipped top, with a cornice, and a deep plastic box. Some
shops hang a small board over the walk as well. SIGNS says how each shop's is painted; the frame keeps its shop's colour.
The end walls, on the side streets, have windows upstairs, and some have the shop's name in old paint on the brick (END in
the block's file, or drawn from the shop's number); a corner shop has a front of its own there.

BY HAND. Each sign is one whole piece of its side's sheet, upright and named ("Patel Pharmacy sign"): art/hand/README.md
says how to repaint one. art/data/<name>_layout.json keeps each where it is from build to build.

AT NIGHT. One surface, "painted", with two pictures: the sheet, and a small one of the light on it at full night (night_sheet
in oc_painter_signs.py), which goes into the .glb as its emissive image. Two kinds of sign: a box lit from inside, its
letters dark or coloured on it; and a board under gooseneck lamps, a warm pool below each. Black glass has real neon. To let,
and now and then a shop shut for the night, is dark. The game shows sheet x light x oc_night: art/data/paint_signs_night.patch
is what core/look.gd needs for it. No surface is called "face" any more, so the block's night glass for it finds nothing.

What each says and where it hangs come from tools/make_oxgate_main.py, which reads the plan. Zero on the ground at the
middle of the row's front wall, the boards looking to +Z. Measured the game's way: x east, y up, z south.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.dont_write_bytecode = True
import bpy
import numpy as np
import oc_build as oc
import oc_painter as op
import oc_painter_signs as sg
import strokes
import make_oxgate_main as M

FACE = "#ede6d1"
TINTS = {"red": "#8c1d18", "navy": "#1d2a44", "green": "#22523a", "plum": "#4f2447", "brown": "#5a3a1e"}
# Each front's own blank panel: how far it stands from the wall line, its foot, its width.
PANEL = {"narrow": (0.0, 3.66, 7.2), "narrow_b": (0.01, 3.8, 7.1), "narrow_c": (1.49, 3.5, 7.2), "narrow_d": (0.08, 3.72, 6.8), "wide": (0.01, 3.82, 11.4), "wide_b": (0.08, 3.85, 11.4), "vacant": (0.0, 3.66, 7.2),
         "wide_c": (0.09, 3.82, 9.7, -0.58), "wide_d": (0.11, 3.84, 9.7, 0.6), "wide_e": (0.1, 3.8, 9.6, -0.68), "narrow_e": (0.1, 3.62, 5.5, 0.56), "narrow_f": (0.12, 3.4, 5.6, -0.25),      # (these five stand off the middle: by how much)
         "corner": (0.09, 3.72, 14.0), "corner_b": (0.09, 3.72, 14.0), "corner_k": (0.09, 3.72, 14.0), "corner_b_k": (0.09, 3.72, 14.0)}
TALL = 0.86
END = {no: e for block in M.BLOCKS.values() for no, e in block.get("END", {}).items()}
FLOORS = {"narrow": (5.9,), "narrow_b": (6.4,), "narrow_c": (6.1,), "narrow_d": (), "vacant": (5.9,), "wide": (6.2, 9.6), "wide_b": (6.2, 9.6), "wide_c": (6.1,), "wide_d": (6.2,), "wide_e": (6.1, 9.6), "narrow_e": (5.8, 9.4), "narrow_f": (5.7,)}      # the middle of the windows upstairs
BRICK = {"narrow": "#6d3428", "narrow_b": "#6b3226", "narrow_c": "#6b3226", "narrow_d": "#8a7558", "vacant": "#68342a", "wide": "#80583c", "wide_b": "#7c5848", "wide_c": "#7c4230", "wide_d": "#6d3634", "wide_e": "#ba925e", "narrow_e": "#b6b2a3", "narrow_f": "#8f714a"}      # the kit's own side walls
# name | style[:letters] | line of trade | picture | the word on a board hung over the walk (- for the picture alone) | the name before it, showing through
SIGNS = """
Phone Shop | box | Unlocked while you wait | phone
Carpet Remnants | painted:poster || | | FURNITURE
Tacos Reyes | hand:casual | Until the meat runs out | star | Tacos | DRY CLEANING
Urgent Care | box | Walk in. Limp in. | cross
Mail & Parcels | plain | Drones round the back
Party Supply | box | | star
Checks Cashed | box:gothic
University Plaza Annex | plain
Futons | painted:poster | Bed by day, regret by night
Cell Repair | hand | Screens $40 | phone || KEYS MADE
Buffet | box | All you can stand
Bridal Alterations | script | In at the waist, out at the budget | bow
Hearing Aids | plain | You heard | note
Sub Shop | painted:casual
Fabric & Yarn | script || button | -
Tanning | box || star
Mattress Outlet | box:gothic | Last day. Every day.
Vape & Lottery | hand | Two ways to lose | | | LAUNDROMAT
Reyes Tire & Brake Desk | painted:gothic | The desk. The tires are on Ninth. | wrench
Gold Bought | painted:slab || scales | Gold
Driving School | plain | Yes, people still | car
Donut Robot | box | It never sleeps | robot
Karaoke Rooms | deco || note | Sing
Wigwam Bail & Cash | hand:casual || key || FROZEN CUSTARD
Smoothies | script
Okafor Physio & Sports | plain
Vinyl Siding Samples | painted:gothic | See the house next door | house
The Bowling Shirt | script | Other people's names, stitched | button | Shirts
Tarot & Tax Help | gilt:slab | Both see it coming | star
Patel Pharmacy | raised | Prescriptions. Est. 1948 | mortar | -
Pet Fish | hand | They are fine | fish || SHOE REPAIR
Brouwer Heating & Air | painted:poster | | drop
Kowalski Appliance | raised:slab | We fix it or we haul it | wrench
Lucky Noodle | box | Open late | cup
Mendez Apartments | gilt:roman | Inquire within
Tattoo | hand:slab || anchor | Ink
Galloway Music Lessons | script | Bring your own neighbors | note
Spectacle Repair | gilt || glasses | -
Karate & Ballet | painted:casual | Same teacher | | | BANQUET HALL
Pressed | plain
Ibrahim Family Doctor | gilt | Third generation | cross
Campus Credit Union | plain
The Poster Shop | painted:poster || star || PRINTING
Second Sun Vintage | script | Worn by professionals | hat | -
Falafel Window | hand:casual | It is a window | | | TOBACCO
Quiet Please | plain:light | A place to study
Student Union Tickets | painted:gothic
The Dean's List | gilt:slab | Ales & Cocktails | mug | Bar
Ten Dollar Haircuts | hand | $14 | scissors || DRUGS
Choi Phones & Drones | box | We find lost ones too | phone
Varsity Jackets | painted:slab | Letters sewn on, earned or not | star
Costumes & Wigs | deco || hat | -
Burrito Science | box | Peer reviewed
Dice & Cardboard | painted:casual || dice | Games
Textbooks Bought Back | painted:slab | At a tenth of the price | book
Old Main Copies | raised:slab | Since the mimeograph
Pizza By The Acre | hand:casual || slice | Pizza | AUCTIONS
Suds | box || drop
Pearl Tea | plain:light || cup | Tea
Bikes, Locks, Bolt Cutters | hand | Full circle
College Avenue Books | gilt | New, used, underlined | book | Books
Strickland Guitars | raised | Est. 1926 | guitar | -
Rehearsal Rooms | plain | Loud ones at the back | note
Skates & Boards | hand:casual | Helmets are free | | | HATTERS
Ink | deco
Ramen | plain
Old Coats | painted:casual | Check the pockets
The Crossing Tap | gilt:slab | Beers. Trains go by | mug | Tap
Mill Street Doughnuts | script | From four in the morning | ring | -
Caldwell Vacuums & Floor Bots | raised:slab | Bagged since 1938, bagless since 1996
Hensley Pawn | painted:poster || guitar | Pawn
Ferreira Upholstery | gilt | Horsehair to foam | chair
The Red Signal | deco || mug | Bar
Mill Street Grocery | painted:slab | Cold beer. Hot coffee. Other way round Mondays | | | HAY & FEED
Kovacs Welding Supply | painted:gothic | | bolt
Plasma Center | box | You make it, we take it | drop
Payday Loans | box:gothic
Crossing Coffee | script || cup | -
County Records | gilt:roman | Births, deaths, driveways
Gruber Headstones | raised | Est. 1889. No rush
Flowers For Both | script | Weddings and the other thing | flower | -
Bootmaker | raised:slab || boot | -
Day Labor | hand:slab | Six o'clock sharp | | | UNION HALL
Church Thrift | hand:casual | Donations round the back, not on the step | | | BICYCLES
Refrigerators | painted:poster | Slightly dented, very cold
The Beepis Shop | plain | Hats, mugs, belonging
Halvorsen Plumbing | painted:slab | Day and night | drop
Second Shift Diner | deco | Breakfast at any hour | cup | Eat
Dented Box | hand | Fell off nothing | | | HARDWARE
Office Chairs | painted:gothic || chair
Resumes | box | Written by a person
Goggles & Gloves | painted:poster || glasses
Badge Photos | box || camera
Brandt Uniform Laundry | raised:slab | Name patches while you wait | button
Boots & Belts | painted:slab || boot | -
Green Side Ice Cream | script || cone | -
Sketch Artist | hand:casual | Likeness or your money back
Law Books | gilt || book
Bail Bonds | box:gothic | You ring, we spring | key
Judged By A Machine? | box | You may have a claim | robot
Notary & Passport Photos | painted:gothic | Nobody looks good | camera
Courthouse Cafe | script | Jurors ten percent off | cup | -
Pennington Used Books | gilt:roman || book | Books
Cunningham Coins & Stamps | gilt:roman | Est. 1931
Kovacs Eyeglasses | gilt || glasses | -
Bramwell Hardware | raised:slab | Since 1911 | key | Keys
Davenport Physical Therapy | plain:light
McAllister Title & Tax | gilt:roman | Est. 1954
Aldridge Watches | gilt || clock | -
Hobby Trains | painted:slab | Please do touch | | -
Okafor Pharmacy | raised | Prescriptions | mortar | -
Brennan Electric | painted:poster | Est. 1922 | bolt
Uniforms | painted:gothic | Whoever you are today
Larson Crop Insurance | raised:slab | Hail. Wind. Drones.
Shoe Shine | gilt:slab || shoe
Courthouse Drugs | deco | Soda fountain | mortar | Sodas
Permit Runners | plain | We stand in line
Abernathy Blueprints | gilt:roman | Est. 1919 | house
Zoning Consultant | plain:light | Maybe
City Lunch | deco || cup | Lunch
Safes Opened | raised:slab | Yours only | key
Pinochle Club | painted:casual | Members | cards
Dispute-A-Ticket | box | No win, no wheels | car
Reasonable Doubt | gilt:slab | A bar | scales | Bar
Court Dates | box | Not that kind | clock
Process Servers | painted:gothic | It's for you
Paralegals | plain
Suits By The Hour | painted:slab | Look innocent | bow | Suits
The Hung Jury | gilt:slab | Ales. Still out | mug | Ales
Character Witnesses | plain:light | You seem nice
Late Slice | hand:casual | Till three | slice | Slice | FUR STORAGE
Strickland Records | painted:poster || disc | -
The Understudy | deco | Stage door drinks | star | Bar
Marquee Candy | deco || star
Third Street Shoes | script || shoe | -
The Vault | deco | It was a bank | key | Bar
Two Chairs | gilt:slab | One barber | scissors
Tamales | hand | Friday, Saturday | | | WATCH REPAIR
Haddad Dental | plain || tooth
Bridal & Prom | script || bow
Open Mic | hand:casual | We cannot stop you | note || RADIO & TV
Stage Door Grill | deco | Kitchen open after the show || Grill
Piano Tuner | gilt || piano | -
Second Street Lockers | painted:gothic || key
Shutter & Lens | deco || camera
Beepis Union Hall | raised:slab | Local 1 | star
Typewriter Hospital | raised | Visiting hours nine to five
Cherry Street Billiards | gilt:slab | Upstairs since 1908 | disc | Pool
Pawlak Butcher | raised:slab | Est. 1924 || -
Egg Store | hand | Eggs
Wedding Cakes | script || flower
Chess Repair | painted:slab | Kings, mostly
Foam & Batting | painted:poster
Buttons | script || button | -
Third & Court | gilt:slab | Rooms and suppers
Lindner Auto Parts | painted:poster | | wrench
Beckman Hitch & Trailer | painted:gothic | | car
Whitaker Insurance | raised | Est. 1946 | house
Szymanski Keys & Locks | raised:slab || key | Keys
Nguyen Nails | script || flower
Second Street Pharmacy | deco | Prescriptions | mortar | -
Dolan Taxi | painted:casual | A person drives it | car
Market Laundry | painted:casual | | drop
Tobacconist | gilt | Est. 1902 | | -
Tanner Roofing | painted:poster || house
Bicycles | painted:casual
Mendez Hall | deco | Dances | note
Larson Seed Loans | raised | Paid back at harvest | wheat
Water Street Fish Fry | script | Fridays, and the rest | fish | Fish
Galloway Boat Supply | raised:slab || anchor | -
Bait & Ice | hand | Don't mix them up | fish || BARBER
Varga Glass | gilt:roman | Cut while you wait
Delgado Bakery | script | Bread at six | wheat | Bread
Surplus | painted:poster | Army, navy, whatever | star
Nieminen Cabinets | raised:roman | Est. 1937
Landing Outfitters | painted:slab || anchor | -
Dry Socks | hand | For whoever fell in | drop | -
Haddad's Lunch Counter | script | Pie | cup | Eat
Kessler Print & Sign | gilt:roman | We did this one | bird | Signs
Riverside Rooms | gilt | By the night or the month | key | Rooms
Nets & Trampolines | hand | Catch, or be caught | fish || COAL & ICE
Rope & Chain | painted:slab | By the foot | anchor
Marten Taxidermy | raised | Old friends kept | bird | -
River Smokehouse | hand:slab | Out when it is out | fish | Smoke | ICE HOUSE
Secondhand Canoes | painted:casual | Most float | anchor
Supper At Five | deco | Not five fifteen | cup
Quilts | script || house
"""
BY_NAME = {}
for line in SIGNS.strip().splitlines():
    _p = [c.strip() for c in line.split("|")] + [""] * 6
    BY_NAME[_p[0]] = (_p[1].split(":")[0], (_p[1].split(":") + [None])[1], _p[2], _p[3], _p[4], _p[5])
LET = ("SHOES", "DRY GOODS", "RADIOS", "LUNCHEONETTE", "FEED & GRAIN", "CAMERAS")          # who was in the shops now to let
BOARDS = {"BEEPIS": ("box", "round", "navy"), "HEAD OFFICE": ("plain", "light", "navy"), "ALDRIDGE PROPERTIES": ("gilt", "roman", "green"), "CAMPAIGN OFFICE": ("hand", "casual", "red"), "OFFICES": ("gilt", "roman", "brown"),
          "OXGATE FIRST NATIONAL": ("gilt", "roman", "brown"), "THE OXGATE": ("deco", "deco", "red"), "TAP": ("painted", "slab", "green")}       # the big buildings' own
# A panel's top line, across its width: (share of the width, how far over the board).
TOP = {"arch": [(k / 6, .22 * (1 - (k / 3 - 1) ** 2)) for k in range(7)], "ears": [(0, 0), (.035, .12), (.965, .12), (1, 0)], "step": [(.40, .12), (.60, .12)]}
IRON, ZINC, CORD = "#2b2a2c", "#b9b6ac", "#e9dfc4"


def end_wall(s):
    """A shop's end wall, the same each time from its number: ([windows], the painted name or None), as END has them."""
    if s["no"] in END:
        return END[s["no"]]
    pick, deep = random.Random(s["no"]), s["deep"]
    floors = FLOORS[s["model"][len(M.KIT):]]
    words = None
    if s["name"] and pick.random() < .6:
        text = s["name"].upper() if len(s["name"]) < 14 else s["name"].upper().split(" ")[-1 if len(s["name"].split(" ")[0]) < 4 else 0]
        w = min(deep * .42, len(text) * 1.05)
        words = (text, round(pick.uniform(w / 2 + 2.0, deep - w / 2 - 3.0), 1), round((floors[0] + floors[1]) / 2 if len(floors) > 1 and pick.random() < .5 else 3.1 if floors else 2.6, 1), round(w, 1))
    panes = []
    for y in floors:
        back = pick.uniform(2.6, 5.0)
        while back < deep - 2.0:
            if pick.random() < .75 and not (words and abs(y - words[2]) < 2.4 and abs(back - words[1]) < words[3] / 2 + 1.0):
                panes.append((round(back, 1), y, 1.1, 1.8))
            back += pick.choice((3.6, 4.2, 6.4))
    if not floors and not words:
        panes = [(round(deep * .72, 1), 2.7, 1.6, .8)]
    return panes, words


class Page:
    """The image of one side: asked for its pieces first, then sized all at once, as small as keeps them sharp."""
    WIDE, MOST = 1024, 1024

    def __init__(self, seed):
        self.want, self.seed = [], seed

    def ask(self, name, mw, mh, per, paint, scale=1.0, night=None):
        """A piece mw x mh metres at `per` pixels a metre, painted by paint(region). name: what an artist reads on the guide
        (art/hand/README.md). scale: painted as if it were so many times the size. night: the light on it, a function
        of (X, Y) in metres; none, dark."""
        self.want.append([mw, mh, min(per, (self.WIDE - 2 * op.GUTTER) / mw), paint, scale, name, night])
        return self.want[-1]

    def place(self, sheet, k):
        """Every piece on the sheet, whole, upright and unsquashed."""
        out = []
        for mw, mh, per, _, scale, name, _ in self.want:
            per = min(per * k, per)
            out.append(sheet.place(max(8, round(mw * per)), max(8, round(mh * per)), mw * scale, mh * scale, name=name))
        return out

    def fits(self, k, high):
        if sum((q[0] * q[2] * k + 16) * (q[1] * q[2] * k + 16) for q in self.want) > self.WIDE * high:
            return False
        try:
            s = op.Sheet(self.WIDE, high, ss=1)
            self.place(s, k)
            s.pack()
            return True
        except ValueError:
            return False

    def paint(self):
        k = 1.0
        while not self.fits(k, self.MOST):
            k *= .96
        high = next(h for h in range(128, self.MOST + 1, 64) if self.fits(k, h))
        self.sheet = op.Sheet(self.WIDE, high, ss=3, seed=self.seed)
        for q, r in zip(self.want, self.place(self.sheet, k)):
            q[3](r)
            q.append(r)                                              # (q[7])
        self.k = k


class Model:
    """The faces. An image's place is known only once the page is laid, so each face keeps the piece it wants and the part of it."""

    def __init__(self, page):
        self.page, self.faces, self.dye = page, [], {}

    def bulb(self, colour, light, name):
        """A lit thing with no picture: its colour by day, its light at night."""
        if name not in self.dye:
            self.dye[name] = self.page.ask(name, .08, .08, 100, lambda r, c=colour: r.fill(c), night=lambda X, Y, c=light: np.ones((Y.size, X.size, 1)) * op.rgb(c))
        return self.dye[name]

    def flat(self, colour):
        if colour not in self.dye:
            self.dye[colour] = self.page.ask("%s paint" % dict({v: k for k, v in TINTS.items()}, **{IRON: "iron", ZINC: "zinc", "#c99a48": "gold", "#6a6258": "back board"}).get(colour, colour), .08, .08, 100, lambda r, c=colour: r.fill(c))
        return self.dye[colour]

    def quad(self, pts, piece, part=((0, 0), (1, 0), (1, 1), (0, 1)), light=1.0):
        self.faces.append((pts, piece, part, light))

    def box(self, x0, x1, y0, y1, z0, z1, piece, sides="EWUDS", side=None):
        c = lambda *p: [(x1 if a else x0, y1 if b else y0, z1 if d else z0) for a, b, d in p]
        at = {"S": (c((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), 1.0), "N": (c((1, 0, 0), (0, 0, 0), (0, 1, 0), (1, 1, 0)), .8), "E": (c((1, 0, 1), (1, 0, 0), (1, 1, 0), (1, 1, 1)), .86),
              "W": (c((0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)), .86), "U": (c((0, 1, 1), (1, 1, 1), (1, 1, 0), (0, 1, 0)), 1.0), "D": (c((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), .55)}
        for s in sides:
            self.quad(at[s][0], (side or {}).get(s, piece), light=at[s][1])

    def lamp(self, x, y, z, iron, on):
        """A lamp on a bent arm over a sign: its shade looks back at the board, its glass is lit at night if it is on."""
        glass = self.bulb(FACE, "#fff0d0", "lamp glass, lit") if on else self.bulb("#8f8a7c", "#000000", "lamp glass, out")
        up, out = y + .25, z + .34
        for (ya, za), (yb, zb) in (((y - .02, z - .06), (up, z + .10)), ((up, z + .10), (up - .02, out))):       # the arm, two flat sides seen from under and along
            self.quad([(x - .018, ya, za), (x + .018, ya, za), (x + .018, yb, zb), (x - .018, yb, zb)], iron, light=.8)
            self.quad([(x + .018, ya, za), (x - .018, ya, za), (x - .018, yb, zb), (x + .018, yb, zb)], iron, light=.6)
        axis, across = np.array((0, -.80, -.60)), np.array((0, .60, -.80))
        top = np.array((x, up, out + .02))
        ring = lambda r, d: [tuple(top + axis * d + np.array((1, 0, 0)) * a * r + across * b * r) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        a, b = ring(.04, 0), ring(.13, .15)
        for i in range(4):
            j = (i + 1) % 4
            self.quad([b[j], b[i], a[i], a[j]], iron, light=(.95, .75, .7, .85)[i])
        g = ring(.12, .145)
        self.quad([g[0], g[3], g[2], g[1]], glass)
        c = top + axis * .15                                         # the bulb below the rim, seen from the road
        self.quad([(c[0] - .05, c[1] - .075, c[2] + .06), (c[0] + .05, c[1] - .075, c[2] + .06), (c[0] + .05, c[1] + .02, c[2] + .06), (c[0] - .05, c[1] + .02, c[2] + .06)], glass)

    def build(self, name, notes):
        sheet = self.page.sheet
        png = os.path.join(ROOT, "art", "data", name + "_sheet.png")
        sheet.save(png)
        k = op.Skin(sheet)
        k.colours = []
        for pts, piece, part, light in self.faces:
            r = piece[7]
            k.quad_uv(pts, [r.uv(u * r.mw, v * r.mh, u * r.mw, v * r.mh)[:2] for u, v in part])
            k.colours.append([np.ones(3) * light] * 4)
        k.make(name, png)
        light = os.path.join(ROOT, ".test", "signs", name + "_light.png")     # (it goes inside the .glb)
        os.makedirs(os.path.dirname(light), exist_ok=True)
        sg.night_sheet(sheet, {q[7]: q[6] for q in self.page.want}, light)
        sg.light_up(bpy.data.materials["painted"], light)
        return op.export_painted(name, ROOT, notes)


def sign(m, x, foot, out, wide, style, face, text, sub, mark, tint, ghost, seed, corner=False, tall=TALL, loose=False):
    """One panel, its middle at x, its back on the wall at `out`. tall: other than a shop's, the same panel made larger. Returns how far out its front is."""
    page, big = m.page, tall / TALL
    shape, lit = sg.STYLES[style][0], sg.lighting(style, seed)
    top = [(u, h * big) for u, h in TOP.get(shape, [])]
    if big > 1.3 or loose:
        top = []                                                     # (a big building's board has its own frame round it)
    crest = max([h for _, h in top] or [0])
    if shape == "step" and top:
        top = [(0, 0), (.40, 0), (.40, crest), (.60, crest), (.60, 0), (1, 0)]
    deep = (.27 if shape == "box" else .16) + (.04 if corner else 0)
    z1, x0, x1, y0, y1 = out + deep, x - wide / 2, x + wide / 2, foot, foot + tall
    edge = m.flat(ZINC if shape == "box" else tint)
    line = top or [(0, 0), (1, 0)]
    n = 0 if lit not in ("lamps", "lamp") else 1 if wide < (5 if lit == "lamp" else 3.2) else 2 if wide < 6.4 else 4 if loose and wide > 10 else 3
    over = [((k + .5) / n, 0 if n > 1 and seed % 7 == 4 and k == seed % n else 1) for k in range(n)]        # each lamp: where, and whether its bulb is good
    dye = next(k for k, c in TINTS.items() if c == tint)
    hue = sg.NEON[dye]

    def night(X, Y):
        w, h = wide / big, TALL
        if lit == "box":
            return sg.through(X, Y, w, h, seed)
        if lit == "neon":
            return sg.neon(X, Y, w, h, hue, (.06, TALL - .06))
        return sg.pool(X, Y, [(u * w, on) for u, on in over], h, max(.8, w / n * .40))
    piece = page.ask(text + " sign", wide, tall + crest, 104 / max(1, big ** .8), lambda r: sg.panel(r, style, text, tint, sub, mark, face, ghost, body=TALL, seed=seed, top=[(u, h / big) for u, h in top] if shape == "ears" and top else None), 1 / big, None if lit == "dark" else night)
    high = tall + crest
    if shape == "box":                                               # its plastic face, and the metal round it
        e, f = .03 * big / wide, .03 * big / tall
        at = lambda u, v: (x0 + u * wide, y0 + v * tall, z1)
        q = ((e, f), (1 - e, f), (1 - e, 1 - f), (e, 1 - f))
        m.quad([at(*p) for p in q], piece, q)
        for q in (((0, 0), (1, 0), (1 - e, f), (e, f)), ((1, 0), (1, 1), (1 - e, 1 - f), (1 - e, f)), ((1, 1), (0, 1), (e, 1 - f), (1 - e, 1 - f)), ((0, 1), (0, 0), (e, f), (e, 1 - f))):
            m.quad([at(*p) for p in q], edge)
        m.box(x0, x1, y0, y1, out, z1, edge, "EWUD")
    else:
        for (ua, ha), (ub, hb) in zip(line, line[1:]):
            if ub > ua:
                xa, xb = x0 + ua * wide, x0 + ub * wide
                m.quad([(xa, y0, z1), (xb, y0, z1), (xb, y1 + hb, z1), (xa, y1 + ha, z1)], piece, ((ua, 0), (ub, 0), (ub, (tall + hb) / high), (ua, (tall + ha) / high)))
                m.quad([(xa, y1 + ha, z1), (xb, y1 + hb, z1), (xb, y1 + hb, out), (xa, y1 + ha, out)], edge)
            else:
                xa, (lo, hi) = x0 + ua * wide, sorted((ha, hb))
                za, zb = (out, z1) if hb > ha else (z1, out)
                m.quad([(xa, y1 + lo, za), (xa, y1 + lo, zb), (xa, y1 + hi, zb), (xa, y1 + hi, za)], edge, light=.86)
        m.box(x0, x1, y0, y1, out, z1, edge, "EWD")
    if loose is False and out > 1:                                   # on the edge of a canopy: its back shows
        m.box(x0, x1, y0, y1, out, z1, m.flat("#6a6258"), "N")
    if shape == "cap" and big < 1.3:                                 # a run of cornice on top
        m.box(x0 - .05, x1 + .05, y1 - .015, y1 + .085, out, z1 + .07, edge, "EWUDS")
        m.box(x0 - .02, x1 + .02, y1 - .06, y1 - .015, z1, z1 + .035, m.flat("#c99a48"), "DS")
    iron = m.flat(IRON if seed % 3 else tint)
    for u, on in over:
        m.lamp(x0 + u * wide, y1 + np.interp(u, [p[0] for p in line], [p[1] for p in line]) + (.085 if shape == "cap" else 0), z1 - .08, iron, on)
    if shape == "step":                                              # two neon tubes, off if the place is shut
        tube = m.bulb(op.mix(hue, "#f4efe4", .72), op.mix(hue, "#ffffff", .12), "neon tube, " + dye) if lit == "neon" else m.flat("#d8d2c4")
        for v in (.045, TALL - .075):
            y = y0 + v * big
            m.quad([(x0 + .06, y, z1 + .012), (x1 - .06, y, z1 + .012), (x1 - .06, y + .03 * big, z1 + .012), (x0 + .06, y + .03 * big, z1 + .012)], tube)
    return z1


def signs(name, row, turned, where="", boards=(), ends=None):
    """`turned`: the row looks north (or up its own street), so its west end is on the reader's right. `boards`: words for a
    big building's own blank boards, [(x, y, z, how wide, text)]. `ends`: which of the row's two ends has nothing against it."""
    oc.reset()
    op_seed = sum(ord(c) * (i + 3) for i, c in enumerate(name))
    page = Page(op_seed)
    hung_light = lambda lit: None if lit == "dark" else (lambda X, Y: sg.through(X, Y, .86, .80)) if lit == "box" else (lambda X, Y: ((.20 + .45 * Y / .8) * np.ones_like(X))[..., None] * op.rgb(sg.WARM))      # (a board on an iron catches what the shop's lamps spill)
    m = Model(page)
    for k, s in enumerate(row):
        kit = s["model"][len(M.KIT):]
        out, foot, width, *over = PANEL[kit]
        x = (s["x0"] + s["x1"]) / 2 * (-1 if turned else 1)
        tint = TINTS[list(TINTS)[(k * 2 + turned) % len(TINTS)]]
        text = s["name"] or "To Let"
        wide = min(width, strokes.wide(text.upper(), 0.085) + 1.4)   # a short name has a short board
        style, face, sub, mark, hung, ghost = BY_NAME[text] if s["name"] else ("tolet", None, "Ask upstairs", "", "", LET[s["no"] % len(LET)])
        if not s["name"]:
            wide = min(width, 5.6)                                   # the last tenant's board, with a notice on it
        sign(m, x + sum(over), foot, out, wide, style, face, text, sub, mark, tint, ghost, s["no"], "corner" in kit)
        if hung and out < 1:                                         # the small board over the walk
            hx = x + ((s["x1"] - s["x0"]) / 2 - .55) * (1 if s["no"] % 2 else -1)
            w, h, y = .86, .80, 2.66
            word = "" if hung == "-" else hung
            p = page.ask(text + " hanging board", w, h, 104, lambda r, a=style, b=word, c=tint, d=mark or "star": sg.hanging(r, a, b, c, d), night=hung_light(sg.lighting(style, s["no"])))
            m.box(hx - .03, hx + .03, y, y + h, .30, .30 + w, m.flat(tint), "EWUDS", {"E": p, "W": p})
            m.box(hx - .02, hx + .02, y + h + .06, y + h + .11, 0, 1.24, m.flat(IRON), "EWDS")
            for z in (.42, 1.04):
                m.quad([(hx, y + h, z + .012), (hx, y + h, z - .012), (hx, y + h + .06, z - .012), (hx, y + h + .06, z + .012)], m.flat(IRON))
                m.quad([(hx, y + h, z - .012), (hx, y + h, z + .012), (hx, y + h + .06, z + .012), (hx, y + h + .06, z - .012)], m.flat(IRON))
    for x, y, z, w, text in boards:
        style, face, tint = BOARDS[text]
        high = strokes.fit(text, w, 0.4) * 6
        tall = max(.62, high * (1.55 if high > .5 else 1.9))
        sign(m, x, y - tall / 2, z - .02, max(w + tall * .5, 5.44 if w == 5 else 0), style, face, text.title() if style in ("box", "plain") else text, "", "", TINTS[tint], "", len(text), tall=tall, loose=True)      # (5.44: over the whole of the office block's own board)
    panes_ = {}

    def pane(kind):
        """Four windows for a whole side; somebody is in behind the blinds that are down."""
        if kind not in panes_:
            w, h = (1.6, .8) if kind == "low" else (1.1, 1.8)
            blind = {"half": .45, "down": .86}.get(kind, 0)

            def paint(r):
                op.window(r, .13, .15, .13 + w, .15 + h, blinds=(blind,) if kind != "low" else (0, 0), frame=["#35564a", "#5a4634", "#4a5058"][op_seed % 3], trim="#cfc8b8", sash=kind != "low", runs=False, seed_x=len(kind), lights=False)
                r.shade(ramp_foot(r), "#5b4a40", .3)
            panes_[kind] = (page.ask({"open": "side window", "half": "side window, blind half down", "down": "side window, blind down", "low": "side window, low"}[kind], w + .26, h + .33, 62, paint, night=(lambda X, Y: ((X > .16) * (X < .10 + w) * (Y < .10 + h) * (Y > .18) * np.where(Y > .15 + h * (1 - blind), .85, .5))[..., None] * op.rgb("#ffd08a")) if blind else None), w, h)
        return panes_[kind]
    ramp_foot = lambda r: 1 - op.ramp(r.Y, 0, .2)
    for k, s in enumerate((row[0], row[-1])):
        if "corner" in s["model"] or not (ends or (True, True))[k]:
            continue
        panes, words = end_wall(s)
        e = (1 if s is row[-1] else -1) * (-1 if turned else 1)         # which way the wall looks, along x
        x = (s["x1"] if s is row[-1] else s["x0"]) * (-1 if turned else 1)

        def on_wall(back, y, w, h, off, piece, part=((0, 0), (1, 0), (1, 1), (0, 1))):
            a, b = -back + e * w / 2, -back - e * w / 2                 # the reader's left and right, along z
            m.quad([(x + e * off, y - h / 2, a), (x + e * off, y - h / 2, b), (x + e * off, y + h / 2, b), (x + e * off, y + h / 2, a)], piece, part, .97)
        for i, (back, y, w, h) in enumerate(panes):
            kind = "low" if h < 1 else ("open", "half", "down", "open")[(s["no"] + i * 3 + int(back)) % 4]
            piece, pw, ph = pane(kind)
            on_wall(back, y + .015, w * (pw + .26) / pw, h * (ph + .33) / ph, .04, piece)
        if words:
            text, back, y, w = words
            high = strokes.fit(text, w, 0.6) * 6
            H = min(high / .60 + .1, 2 * (y - .35))
            brick = BRICK[s["model"][len(M.KIT):]]
            old = random.Random(s["no"] + 5)
            sub = old.choice(("", "", "", "Park in rear", "Since your grandfather", "Around the corner", "Cash or trade", "Ring for service", "No loafing")) if w > 5 else ""
            was, letters = old.choice(("", "FEED & GRAIN", "HOTEL", "5 CENT CIGARS", "HARNESS")), old.choice(("slab", "gothic", "poster", "roman"))
            p = page.ask(text.capitalize() + " painted on the brick", w + .9, H, 50, lambda r, a=(text, brick, letters, was, s["no"], sub): sg.wall_paint(r, *a))
            on_wall(back, y, w + .9, H, .02, p)
    page.paint()
    m.build(name, "Oxgate, %s, %s: the names over its shops, west to east: %s. Painted: art/lib/oc_painter_signs.py." % (where or "Main Street", name.split("_")[-1] + (", the %s side" % ("south" if turned else "north") if not where else ""), ", ".join(s["name"] or "to let" for s in row)))


def main():
    only = [int(a) for a in sys.argv[sys.argv.index("--") + 1:] if a.isdigit()] if "--" in sys.argv else []
    for n, block in sorted(M.BLOCKS.items()):
        if only and n not in only:
            continue
        for side, row in M.shops(block["MID"]).items():
            big = M.bigs(block["MID"], side)
            walls = [b[6] for b in big] + [b[6] + 2 * M.BIG[k][2] for b in big for k in M.BIG if M.BIG[k][0] == b[1]]       # where a big building stands against the row
            boards = [(b[2] + x, y, z - b[3] - b[7], w, text) for b in big for x, y, z, w, text in b[5]]
            signs("oxgate_main_signs_%d%s" % (n, side), row, side == "s", "", boards, [all(abs(w - e) > 0.6 for w in walls) for e in (row[0]["x0"], row[-1]["x1"])])
        for row in M.rear(block["MID"]):
            signs("oxgate_main_signs_%d%s%s" % (n, row["side"], row["key"]), row["shops"], row["face"] in "ne", {"n": "Cherry Street", "s": "Court Street", "e": "Fourth Street, on the green", "w": "Fifth Street, on the green"}[row["face"]])


if __name__ == "__main__":                                  # (art/oxgate_downtown_signs.py uses signs() too)
    main()
