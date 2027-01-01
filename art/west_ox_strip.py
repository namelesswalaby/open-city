"""NAM-104. West Ox main drag and the supper hall. Front is +Z.
Build with python3 art/build.py west_ox_strip.
"""
import math
import os
import sys
import tempfile
from types import SimpleNamespace

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_painter as op
import oc_painter_main as retail
import oc_shape as sh
import oc_trade as ot

CREAM = "#efdfb8"
IRON = "#493e36"
RUST = "#994d31"


def build(part, seed, paint, model, boxes, notes, extra=None, parts=None, **style):
    name = "west_ox_strip_" + part
    sys.modules[name] = sh.own_solid(name, boxes, extra)
    ot.build(__file__, name, {"_" + part: dict(seed=seed, **style)}, paint, model, notes, parts=parts)


ENTRY = [(0, 1.3, 0, 2.46)]
COUNTER = (-1.4, 1.4, .025, 1, -.42, .42)
REGISTER = [(-1.09, -.61, 1, 1.18, -.21, .21), (-1.045, -.655, 1.18, 1.36, -.18, -.05)]
SHELVES = [(-5.32, -4.15, .025, 1.9, z-1.3, z+1.3) for z in (-2.4, 1.2)]
RACK = (-4.32, -4.05, .35, 2.85, -2, 2)
FRIDGE = (2.55, 3.85, .025, 2.15, -5.82, -4.92)


def shop_solids(kind, w, h):
    x = w / 2
    boxes = [(-x, x, -.12, .025, -6, 6), (-x, x, h-.08, h+.08, -6, 6),
             (-x, x, 0, h, -6, -5.82), (-x, -.65, 0, h, 5.76, 6),
             (.65, x, 0, h, 5.76, 6), (-.65, .65, 2.46, h, 5.76, 6),
             (-x, -x+.18, 0, h, -5.82, 5.76), (x-.18, x, 0, h, -5.82, 5.76),
             (-.67, -.62, .04, 2.4, 4.56, 5.76), COUNTER, FRIDGE, *REGISTER]
    if kind == "market":
        boxes.extend(SHELVES)
    else:
        boxes.append(RACK)
        boxes.append((3.85, 4.32, .025, 2.15, -5.82, -4.92))
    return boxes


def windows(w):
    # Inside the painted frame, from the sill to the head.
    return [(-w/2+.62, -.92), (.92, w/2-.62)]


def shop_parts(name, png, sheet, pieces):
    # Keep the painted shop windows for the far save. Only the strip light
    # belongs in the near window mask. The room has its own night mask.
    room = []
    for key, piece in pieces.items():
        if key.startswith("room_"):
            x, y, w, h = piece.rect
            room.append([x, y, x+w, y+h])
    lamp = pieces["room_lamp"]
    a, b, c, d = lamp.uv(.02, .02, 1.58, .2)
    retail.write_lit(name, (sheet.w, sheet.h), [[int(a), int(d), math.ceil(c), math.ceil(b)]], [room])
    panes = []
    for i, (a, b) in enumerate(windows(pieces["front"].mw), 1):
        panes.append(("pane_front_%d" % i, [(a, .66, 5.88), (b, .66, 5.88),
                                           (b, 2.59, 5.88), (a, 2.59, 5.88)]))
    # The Main Street maker writes its shared picture before loading it.
    # Keep that write local to this export, including on a desk build.
    shared = retail.PANE
    with tempfile.TemporaryDirectory(dir=os.path.dirname(png)) as folder:
        try:
            retail.PANE = os.path.join(folder, os.path.basename(shared))
            glass = retail.glass_make(SimpleNamespace(panes=panes))
            for node in glass.active_material.node_tree.nodes:
                if node.type == "TEX_IMAGE":
                    node.image.pack()
        finally:
            retail.PANE = shared


def paint_fridge(r, market):
    r.fill("#bdc7b9" if market else "#b8b29a")
    r.raised(.05, .25, 1.25, 1.86, .04, sunk=True)
    r.fill("#243938", r.box(.1, .32, 1.2, 1.8))
    for row in range(4):
        y = .34 + row*.36
        for i in range(8):
            x = .18 + i*.13
            ink = ("#c94729", "#d1a537", "#46918c", "#e9d9af")[(row+i//3) % 4]
            if market:
                r.fill(ink, r.box(x-.05, y, x+.05, y+.19))
                r.fill(ink, r.box(x-.024, y+.19, x+.024, y+.27))
                r.fill(CREAM, r.box(x-.05, y+.07, x+.05, y+.14))
            else:
                r.fill("#eee3bf", r.box(x-.055, y, x+.055, y+.13))
                r.fill(ink, r.box(x-.06, y+.13, x+.06, y+.17))
        r.fill("#ada991", r.box(.1, y-.03, 1.2, y))
    r.fill("#eee8d2", r.line(.18, .4, .62, 1.76, .12), .17)
    r.fill(IRON, r.box(.62, .27, .68, 1.83))
    for y in (.08, .13, .18):
        r.fill(IRON, r.box(.12, y, 1.18, y+.02))
    r.fill(RUST, r.box(.05, 1.91, 1.25, 2.1))
    r.letters("COLD POP" if market else "LIVE BAIT", .65, 1.95, .105, CREAM, serif=False)
    r.mottle(.22, .16, .09)


def paint_fish(r):
    op.siding(r, "#785034")
    r.fill("#312820", r.oval(1.1, .36, .91, .24), .65)
    r.fill("#6a794d", r.poly([(1.46, .42), (1.96, .65), (1.84, .4), (1.99, .18), (1.46, .34)]))
    r.fill("#434e35", r.poly([(.72, .55), (.98, .77), (1.4, .55)]))
    r.fill("#879361", r.oval(.95, .42, .68, .25))
    r.fill("#dfc589", r.oval(.94, .33, .62, .14))
    for i in range(6):
        r.fill("#45563b", r.oval(.73+i*.14, .46, .045, .095))
    r.fill("#c99c54", r.oval(.52, .51, .055, .055))
    r.fill(IRON, r.oval(.52, .51, .031, .031))
    r.fill(IRON, r.line(.27, .39, .53, .36, .025))
    r.fill("#e4c693", r.box(.87, .035, 1.33, .14))
    r.letters("8 LB", 1.1, .055, .06, IRON, serif=False)


def paint_room(s, p, st):
    market = st["kind"] == "market"
    wood = "#745139" if market else "#554536"
    r = p["room_wall"] = ot.block(s, "wainscot", 12, st["h"], 24)
    retail.room_wall(r, "#d5c9a2" if market else "#c0c6aa", wood, shelf=False, pictures=False)
    r = p["room_floor"] = ot.block(s, "scuffed floor", st["w"], 12, 30)
    if market:
        r.blocks("#c6b994", .42, .42, .014, "#827769", offset=0, vary=.12)
    else:
        r.blocks("#a06b42", 2.4, .2, .015, "#624631", vary=.1)
    r.mottle(.65, .25, .14)
    r.shade(r.oval(st["w"]/2, 6, 1.85, .85, .25), IRON, .42)
    r = p["room_counter"] = ot.block(s, "till front", 2.8, .9, 64)
    retail.counter(r, wood)
    p["room_top"] = ot.flat(s, "worn laminate", "#bb9460", .16)
    r = p["room_fridge"] = ot.block(s, "cold cabinet", 1.3, 2.125, 90)
    paint_fridge(r, market)
    if market:
        r = p["room_stock"] = ot.block(s, "dry goods", 2.6, 1.875, 75)
        retail.shelf_unit(r, wood)
        r = p["room_card"] = ot.block(s, "pencil prices", .88, .54, 150)
        r.fill("#f4dc94")
        for y, line in [(.31, "POP  65"), (.1, "ICE  90")]:
            r.letters(line, .44, y, .13, "#963824", wobble=.08, serif=False)
            r.fill("#953722", r.line(.69, y+.07, .74, y+.16, .016))
        r.fill("#cabd98", r.box(.32, .47, .56, .54))
    else:
        p["room_fish"] = ot.block(s, "prize perch", 2.2, .8, 110)
        paint_fish(p["room_fish"])
    r = p["room_ceiling"] = ot.block(s, "ceiling tiles", st["w"], 12, 16)
    r.blocks("#d8ceaf", 1.2, .6, .025, "#a89b82", offset=0)
    r.mottle(.5, .45, .08)
    r = p["room_lamp"] = ot.block(s, "strip light", 1.6, .22, 48)
    r.fill("#fff1c5")
    op.glows(r, .02, .02, 1.58, .2)


def shop_paint(s, st):
    w, h, kind, trim = (st[key] for key in ("w", "h", "kind", "trim"))
    shut = kind == "boarded"
    p = {"trim": ot.flat(s, "enamel", trim), "iron": ot.flat(s, "tin", IRON)}
    for key, length in [("front", w), ("back", w), ("side", 12)]:
        r = p[key] = ot.block(s, key, length, h, 52 if key == "front" else 28)
        if kind == "tackle":
            op.siding(r, "#bd965e", worn=.65)
        elif shut:
            op.plaster(r, "#b9b49b")
        else:
            op.brick(r, "#a75639")
        r.fill(trim, r.box(0, .09, length, .52))
        if key == "back":
            op.door(r, 1, 0, 2.1, 2.2, trim, glass=False, lights=False)
            op.cooler(r, 2.6, 2.1, .9, .58)
            r.drip(2.7, 2.1, 1.8, .15)
        if key == "front":
            for x in (.55, w / 2 + .85):
                end = x + w / 2 - 1.4
                if shut:
                    r.fill("#221c19", r.box(x, .5, end, 2.75))
                    for i in range(4):
                        u = x + i * (end - x) / 4
                        r.fill(("#996842", "#bd9161", "#a8835b")[i % 3],
                               r.box(u + .04, .55, u + (end-x)/4, 2.71))
                        for y in (.68, 2.58):
                            r.fill(IRON, r.oval(u + .12, y, .033, .033))
                    r.mottle(.055, .72, .13)
                else:
                    op.window(r, x, .58, end, 2.66, frame=trim, sash=False, seed_x=x)
                    label = ("CASH ONLY" if x < 1 else "ICE") if kind == "market" else ("WORMS" if x < 1 else "REELS")
                    mid = (x + end) / 2
                    r.fill(CREAM, r.box(mid-1, .82, mid+1, 1.36))
                    r.letters(label, mid, .96, .23, "#953722", serif=False)
            op.door(r, w/2-.65, 0, w/2+.65, 2.46, trim, glass=not shut, lights=False)
            r.shade(r.box(.25, 2.65, w-.25, 3.2), IRON, .5)
        op.weather(r, runs=9)
    r = p["sign"] = ot.block(s, "old fascia", w-.6, 1.15, 70)
    op.fascia(r, trim, "#edbc66", st["title"], CREAM)
    if shut:
        r.fill("#978e7c", alpha=.44)
        r.fill("#716252", r.box(3.6, .18, 4.35, .94))
        r = p["wood"] = ot.block(s, "salvage", 4, .2)
        r.fill("#754931")
        r.mottle(.65, .035, .28)
        for x in (.2, 3.8):
            r.fill("#242022", r.oval(x, .1, .045, .045))
    elif kind == "market":
        r = p["cloth"] = ot.block(s, "canvas", w-.6, 1.2)
        r.fill(CREAM)
        for i in range(0, 21, 2):
            r.fill(trim, r.box(i*r.mw/21, 0, (i+1)*r.mw/21, 1.2))
        op.weather(r)
    else:
        r = p["blade"] = ot.block(s, "bobber", 1.4, 1.55, 90)
        op.fascia(r, "#253f41")
        r.fill(CREAM, r.oval(.7, 1.02, .37, .37))
        r.fill("#de542e", r.oval(.7, 1.02, .37, .37)*r.box(0, 0, 1.4, 1.02))
        r.fill(CREAM, r.box(.65, 1.3, .75, 1.45))
        r.letters("BAIT", .7, .26, .3, CREAM)
    p["roof"] = ot.block(s, "patched felt", w, 12, 20)
    op.tar(p["roof"])
    if not shut:
        paint_room(s, p, st)
    return p


def openings(w):
    return ENTRY + [((a+b)/2, b-a, .66, 2.59) for a, b in windows(w)]


def window_signs(t, p, w):
    # Keep the little painted signs on the center posts, below eye level.
    for a, b in windows(w):
        mid = (a+b)/2
        t.box((mid, 1.625, 5.93), (.07, 1.93, .08), p["trim"], "SNEW")
        t.box((mid, 1.09, 5.99), (2, .54, .04), p["room_top"], "NEWUD")
        t.face("south", mid-1, mid+1, .82, 1.36, 6.01, p["front"], -w/2, w/2, 0)


def furnish(t, p, st):
    x, h = st["w"]/2, st["h"]
    wall, top = p["room_wall"], p["room_top"]
    t.flat_up(-x, x, -6, 6, .025, p["room_floor"])
    t.flat_up(-x, x, -6, 6, h-.08, p["room_ceiling"], down=True)
    t.wall("north", 5.76, -x, x, 0, h, wall, openings(2*x))
    for a, b in windows(2*x):
        t.flat_up(a, b, 5.76, 6, .66, top)
        t.flat_up(a, b, 5.76, 6, 2.59, p["trim"], down=True)
        t.face("east", 5.76, 6, .66, 2.59, a, p["trim"], whole=True)
        t.face("west", 5.76, 6, .66, 2.59, b, p["trim"], whole=True)
    t.wall("south", -5.82, -x, x, 0, h, wall)
    for d in (-1, 1):
        t.wall("west" if d > 0 else "east", d*(x-.18), -5.82, 5.76, 0, h, wall)
        t.face("west" if d > 0 else "east", 5.76, 6, 0, 2.46, d*.65, p["trim"], whole=True)
    t.flat_up(-.65, .65, 5.76, 6, 2.46, p["trim"], down=True)
    # Turn the original painted leaf inward on its left hinge.
    door = p["front"].uv(x-.6, .04, x+.6, 2.4)
    t.quad([(-.62, .04, 5.76), (-.62, .04, 4.56),
            (-.62, 2.4, 4.56), (-.62, 2.4, 5.76)], door, .95)
    t.box((-.645, 1.22, 5.16), (.05, 2.36, 1.2), p["trim"], "WNU")
    t.box((0, .475, 0), (2.8, .9, .84), p["room_counter"], "SNEW")
    t.box((0, .9625, 0), (2.8, .075, .84), top)
    t.box((-.85, 1.09, 0), (.48, .18, .42), p["iron"])
    t.box((-.85, 1.27, -.12), (.39, .18, .12), p["trim"], per={"S": p["iron"]})
    t.box((-.85, 1.27, -.055), (.29, .07, .01), p["room_lamp"], "S")
    t.box((3.2, 1.0875, -5.37), (1.3, 2.125, .9), p["trim"], per={"S": p["room_fridge"]})
    t.box((3.78, 1.08, -4.89), (.035, .65, .06), p["iron"])
    for z in (-3, 2):
        t.box((0, h-.15, z), (1.6, .14, .35), p["iron"], "SNEWD", {"D": p["room_lamp"]})
    if st["kind"] == "market":
        for a, b, low, high, near, far in SHELVES:
            t.box(((a+b)/2, (low+high)/2, (near+far)/2), (b-a, high-low, far-near),
                  top, per={"E": p["room_stock"], "W": p["room_stock"]})
            for y in (.145, .723, 1.30):
                t.box((b, y-.025, (near+far)/2), (.06, .05, far-near), top, "SEWUD")
        t.box((0, 1.82, -5.79), (.88, .54, .04), top, "SEWUD", {"S": p["room_card"]})
    else:
        t.box((4.085, 1.0875, -5.37), (.47, 2.125, .9), p["trim"], "SU")
        t.box((0, 2.05, -5.75), (2.2, .8, .14), top, "SEWUD", {"S": p["room_fish"]})
        for y in (.38, 1.48):
            t.box((-4.21, y, 0), (.22, .06, 4), top, "SNEWUD")
        for i in range(8):
            z = -1.75 + .5*i
            t.box((-4.14, .72, z), (.055, .66, .055), top)
            t.box((-4.1, .91, z), (.1, .12, .13), p["iron"], "SNEWUD")
            sh.beam(t, p["iron"], (-4.14, 1.05, z), (-4.14, 2.62+.09*(i%3), z+.12), .026, .026, ends=True)


def shop(t, p, st, far):
    w, h = st["w"], st["h"]
    opened = not far and st["kind"] != "boarded"
    t.box((0, h/2, 0), (w, h, 12), p["side"], "NEW" if opened else "SNEW",
          per={"S": p["front"], "N": p["back"]})
    if opened:
        t.wall("south", 6, -w/2, w/2, 0, h, p["front"], openings(w))
        window_signs(t, p, w)
    t.box((0, h, 0), (w+.14, .16, 12.16), p["iron"], "SNEWU", {"U": p["roof"]})
    t.box((0, 3.575, 6.1), (w-.6, 1.15, .2), p["trim"], "SEWUD", {"S": p["sign"]})
    if "cloth" in p:
        x = w/2-.3
        canvas = [(-x, 2.6, 7.2), (x, 2.6, 7.2), (x, 3, 6), (-x, 3, 6)]
        t.quad(canvas, p["cloth"].uv(), 1)
        t.quad(canvas[::-1], p["cloth"].uv(), .62)
        t.box((0, 2.51, 7.2), (2*x, .18, .05), p["cloth"], "SN")
        if not far:
            for end in (-x, x):
                sh.beam(t, p["iron"], (end, 2.32, 6), (end, 2.6, 7.2), .05, .06)
    if "blade" in p:
        t.box((-3.6, 3.35, 6.94), (.14, 1.55, 1.4), p["trim"], "SNEWUD",
              {"E": p["blade"], "W": p["blade"]})
        for y in (2.9, 3.86):
            t.box((-3.6, y, 6.13), (.08, .09, .32), p["iron"], "EWUD")
    if "wood" in p:
        for x in (-w/4, w/4):
            sh.beam(t, p["wood"], (x-1.8, .57, 6.06), (x+1.8, 2.72, 6.06), .1, .21, True)
        if not far:
            for y in (.72, 1.8):
                t.box((0, y, 6.06), (1.74, .21, .12), p["wood"], "SEWUD")
    if not far:
        for x in (-w/2+.18, w/2-.18):
            t.box((x, h/2, 6.06), (.32, h, .12), p["trim"], "SEW")
        t.box((0, 2.52, 6.13), (1.6, .13, .26), p["iron"], "SEWUD")
    if opened:
        t.inside()
        furnish(t, p, st)


def canopy(b):
    b.beam((0, 2.96, 6), (0, 2.56, 7.2), 10.4, .08, b.first, solid=True, seen=False)


for kind, w, h, trim, title in [
    ("market", 11, 4.65, "#316451", "LOW BANK MARKET"),
    ("tackle", 9, 4.32, "#2e505a", "SLOUGH TACKLE"),
    ("boarded", 10, 5.1, "#803828", "RINSE ROW WASH"),
]:
    hits = [(-w/2, w/2, 0, h+.08, -6, 6)] if kind == "boarded" else shop_solids(kind, w, h)
    if kind == "tackle":
        hits.append((-3.67, -3.53, 2.575, 4.125, 6.24, 7.64))
    build(kind, w+46, shop_paint, shop, hits, "West Ox storefront, " + title,
          parts=shop_parts if kind != "boarded" else None,
          extra=canopy if kind == "market" else None, kind=kind, w=w, h=h, trim=trim, title=title)


def hall_paint(s, st):
    p = {key: ot.flat(s, key, color) for key, color in
         [("oak", "#985931"), ("chalk", CREAM), ("iron", IRON), ("green", "#33514b")]}
    for key, length in [("front", 16), ("side", 22), ("rear", 16), ("gable", 16)]:
        r = p[key] = ot.block(s, key, length, 4 if key == "gable" else 5.6, 29)
        if key == "gable":
            op.siding(r, "#d8c4a0")
            r.fill("#493f37", r.oval(8, 1.55, .78, .78))
            for i in range(-3, 4):
                y = 1.55 + i*.16
                r.fill("#a69171", r.line(7.52, y, 8.48, y, .06))
        else:
            op.brick(r, "#8e4836", course=.13)
            r.fill("#9b8c77", r.box(0, 0, length, .48))
            if key == "side":
                for x in (3, 7, 11, 15, 19):
                    op.window(r, x-.91, 1.42, x+.91, 4.62, blinds=(0, 0), glow=.4, seed_x=x)
            elif key == "front":
                for x in (3, 13):
                    op.window(r, x-1, 1.1, x+1, 4.48, glow=.55, seed_x=x)
                r.fill(CREAM, r.box(6.52, 0, 9.48, 2.92))
                r.fill(IRON, r.box(6.7, 0, 9.3, 2.7))
                r.shade(r.box(5, 2.45, 11, 3.2), IRON, .55)
            else:
                op.cooler(r, 2, 3, 1, .6)
                op.cooler(r, 3.2, 3, 1, .6)
        op.weather(r, runs=10)
    r = p["roof"] = ot.block(s, "slate shingles", 23, 9.5, 22)
    op.shingles(r, "#323135")
    r = p["sign"] = ot.block(s, "hall board", 7, 1, 81)
    op.fascia(r, "#384d46", "#d8b461", "BEND CHURCH HALL")
    r = p["notice"] = ot.block(s, "supper notice", 1.4, 1.1, 110)
    op.fascia(r, "#843c29")
    for y, line in [(.7, "FISH FRY"), (.43, "FRIDAY"), (.18, "5 PM")]:
        r.letters(line, .7, y, .16, CREAM, serif=False)
    r = p["floor"] = ot.block(s, "worn maple", 16, 22, 22)
    r.blocks("#bc8650", 2.4, .16, .012, "#714531", vary=.09)
    r.mottle(1.3, .08, .1)
    for x in (6.55, 9.45):
        r.fill("#763527", r.box(x, 1, x+.065, 21))
    for key, length in [("end", 16), ("inner", 21.4)]:
        r = p[key] = ot.block(s, key, length, 5.4, 22)
        op.plaster(r, "#dfcfa7")
        r.fill("#617768", r.box(0, 0, length, 1.25))
        r.fill(IRON, r.box(0, 1.22, length, 1.32))
        if key == "inner":
            for x in (2.7, 6.7, 10.7, 14.7, 18.7):
                op.window(r, x-.91, 1.42, x+.91, 4.62, glow=.9, lights=False)
        op.weather(r, runs=0)
    return p


PEWS = [(x, z) for x in (-3.8, 3.8) for z in (-4, -2, 0, 2, 4)]
DOOR = [(0, 2.6, 0, 2.7)]


def hall(t, p, st, far):
    t.wall("south", 11, -8, 8, 0, 5.6, p["front"], [] if far else DOOR)
    t.wall("north", -11, -8, 8, 0, 5.6, p["rear"])
    for d in (-1, 1):
        t.wall("east" if d > 0 else "west", d*8, -11, 11, 0, 5.6, p["side"])
        sh.shape(t, p["gable"], [(-8*d, 5.6, 11*d), (8*d, 5.6, 11*d), (0, 9.6, 11*d)],
                 [(0, 0), (16, 0), (8, 4)])
        # Keep the shingle courses parallel to the ridge on both pitches.
        x, z = 8.5*d, 11.5*d
        top = [(x, 5.54, z), (x, 5.54, -z), (0, 9.79, -z), (0, 9.79, z)]
        under = [(u, y-.22, v) for u, y, v in top]
        t.quad(top, p["roof"].uv(), 1)
        t.quad(under[::-1], p["chalk"].uv(), .56)
        for i in range(3):
            t.quad([under[i], under[i+1], top[i+1], top[i]], p["chalk"].uv(), .82)
    t.box((0, 3.06, 11.93), (6.4, .24, 1.86), p["green"], "SEWUD")
    t.box((0, 4.1, 11.09), (7, 1, .18), p["iron"], "SEWUD", {"S": p["sign"]})
    t.box((0, 10.4, 10), (.19, 2.2, .19), p["chalk"])
    t.box((0, 10.87, 10), (1.35, .16, .16), p["chalk"], "SNEWUD")
    if far:
        return
    for d in (-1, 1):
        t.box((d*2.92, 1.47, 12.6), (.22, 2.94, .22), p["chalk"], "SNEW")
        t.face("west" if d > 0 else "east", 10.7, 11, 0, 2.7, d*1.3, p["oak"], whole=True)
        t.box((d*1.99, 1.32, 11.06), (1.3, 2.64, .12), p["oak"], "SEWU")
        t.box((d*1.5, 1.06, 11.17), (.065, .43, .1), p["iron"], "SEWUD")
    t.flat_up(-1.3, 1.3, 10.7, 11, 2.7, p["oak"], down=True)
    t.box((-3.63, 1.5, 11.1), (1.4, 1.1, .2), p["iron"], "SEWUD", {"S": p["notice"]})
    t.inside()
    t.flat_up(-8, 8, -11, 11, .035, p["floor"])
    t.flat_up(-8, 8, -11, 11, 5.35, p["chalk"], down=True)
    t.wall("north", 10.7, -8, 8, 0, 5.35, p["end"], DOOR)
    t.wall("south", -10.7, -8, 8, 0, 5.35, p["end"])
    for d in (-1, 1):
        t.wall("west" if d > 0 else "east", 7.7*d, -10.7, 10.7, 0, 5.35, p["inner"])
    for x, z in PEWS:
        t.box((x, .46, z), (4.3, .11, .51), p["oak"], "SNEWUD")
        t.box((x, .74, z+.24), (4.3, .64, .09), p["oak"], "SNEWU")
        for dx in (-2, 2):
            t.box((x+dx, .23, z), (.13, .4, .5), p["oak"], "SNEW")
    t.box((0, .16, -9), (10, .28, 3.4), p["oak"])
    t.box((0, .88, -8.15), (1.12, 1.16, .67), p["green"])
    t.box((0, 1.5, -8.15), (1.29, .1, .82), p["oak"], "SNEWUD")
    t.box((0, 3.27, -10.56), (.21, 2.82, .24), p["oak"], "SEWUD")
    t.box((0, 3.88, -10.56), (1.86, .18, .19), p["oak"], "SNEWUD")
    # Fish fry ticket table, beside the open doors.
    t.box((4.7, .45, 7.8), (3, .83, .85), p["green"], "SNEW", {"S": p["notice"]})
    t.box((4.7, .92, 7.8), (3.2, .11, 1), p["oak"], "SNEWUD")
    for i in range(3):
        t.box((4+i*.42, 1.01, 7.9), (.3, .07, .21), p["chalk"])
    for z in (-8, -4, 0, 4, 8):
        t.box((0, 5.19, z), (15.4, .32, .22), p["oak"], "SND")
        for x in (-3.8, 3.8):
            t.box((x, 4.93, z), (1.7, .2, .37), p["iron"], "SNEWD", {"D": p["chalk"]})


def hall_roof(b):
    b.hit_gable(16, 22, 5.35, 5.6, 9.6, 8.5, 9.68, 5.43, .2, 11.5)


walls = [(-8, 8, -.12, .035, -11, 11), (-8, 8, 0, 5.6, -11, -10.7),
         (-8, -1.3, 0, 5.6, 10.7, 11), (1.3, 8, 0, 5.6, 10.7, 11),
         (-1.3, 1.3, 2.7, 5.6, 10.7, 11), (-3.2, 3.2, 2.94, 3.18, 11, 12.86),
         (-5, 5, .035, .3, -10.7, -7.3), (-.64, .64, .3, 1.55, -8.56, -7.74),
         (3.1, 6.3, .035, .975, 7.3, 8.3)]
for x in (-7.85, 7.85):
    walls.append((x-.15, x+.15, 0, 5.6, -10.7, 10.7))
for x in (-2.92, 2.92):
    walls.append((x-.11, x+.11, 0, 2.94, 12.49, 12.71))
for x, z in PEWS:
    walls.extend([(x-2.15, x+2.15, .035, .515, z-.255, z+.255),
                  (x-2.15, x+2.15, .515, 1.06, z+.195, z+.285)])
build("hall", 83, hall_paint, hall, walls, "Bend Church Hall. Open 2.6 m porch entrance, pews and fish fry tickets.", hall_roof)


def tower_paint(s, st):
    p = {"legs": ot.flat(s, "red lead", "#83442e", .23),
         "base": ot.flat(s, "footings", "#978b77"),
         "cap": ot.flat(s, "verdigris", "#416467", .19)}
    r = p["drum"] = ot.block(s, "riveted tank", 22, 4.5, 44)
    r.blocks("#d8d0ad", 2.75, 1.5, .02, "#837566", offset=0)
    for y in (.22, .5, 3.94, 4.22):
        r.fill("#366064", r.box(0, y, 22, y+.14))
    for i in range(8):
        x = .06 + 2.75*i
        for j in range(16):
            r.fill(IRON, r.oval(x, .2+j*.27, .036, .036), .58)
        r.drip(x, 4.2, .65+i%4*.54, .1, RUST, .65)
    for x in (5.5, 16.5):
        r.letters("WEST OX", x, 1.45, 1.65, "#24494c", squeeze=.87, gap=.16, serif=False)
    r.mottle(.34, 1.3, .09)
    op.weather(r, runs=12)
    return p


LEGS = [(-2, -2), (2, -2), (2, 2), (-2, 2)]
BRACES = []
for i, (x, z) in enumerate(LEGS):
    u, v = LEGS[(i+1) % 4]
    BRACES.extend([((x, 1, z), (u, 11.9, v)), ((u, 1, v), (x, 11.9, z))])


def tower(t, p, st, far):
    n = 8 if far else 16
    for x, z in LEGS:
        t.box((x, 6.5, z), (.32, 13, .32), p["legs"], "SNEW")
        if not far:
            t.box((x, .32, z), (.84, .64, .84), p["base"])
    if not far:
        for a, b in BRACES:
            sh.beam(t, p["legs"], a, b, .115, .115)
        t.box((0, 5.5, 0), (.66, 11, .66), p["cap"], "SNEW")
    # Start the lettering on the west seam so it faces both approaches.
    sh.round_wall(t, p["cap"], 0, 0, .45, 11, 13, n, top=3.5)
    sh.round_wall(t, p["drum"], 0, 0, 3.5, 13, 17.5, n, turn=-math.pi/2)
    sh.cap(t, p["cap"], 0, 0, 3.5, 17.5, n, peak=1.12)
    sh.cap(t, p["legs"], 0, 0, .45, 11, n, down=True)


def tower_solid(b):
    b.solid.lathe((0, 0), [(11, .45), (13, 3.5), (17.5, 3.5), (18.62, 0)], 16, b.first)
    for a, end in BRACES:
        b.beam(a, end, .115, .115, b.first, solid=True, seen=False)


steel = [(-.33, .33, 0, 11, -.33, .33)]
for x, z in LEGS:
    steel.extend([(x-.16, x+.16, 0, 13, z-.16, z+.16),
                  (x-.42, x+.42, 0, .64, z-.42, z+.42)])
build("tower", 29, tower_paint, tower, steel, "West Ox riveted water tank on four braced legs.", tower_solid)
