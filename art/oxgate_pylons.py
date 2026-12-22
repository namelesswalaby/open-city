"""The tall signs of Oxgate's highway strip (docs/towns/oxgate.md, detail drawing 6, item 3: "outparcels facing the
highway behind a planted strip and their tall signs"; walaby, 2026-12-15, agreeing the strip lacked "a pylon sign and a
name for each business": "you pretty much nailed it").

Run with:  python art/build.py oxgate_pylons                every pad
           OC_PADS=5e,3w python art/build.py oxgate_pylons  those only
Writes one model a pad to mods/base/models/oxgate_pylon_<pad>.glb (1w, 1e, ... 9e, as tools/make_oxgate_crossroads.py
names the pads), its record, its sheet and the sheet's guide to art/data/.

A pylon stands on the planted strip by the highway, square across it, so a driver reads it coming either way: two steel
posts 8 m tall on a concrete plinth, a lit cabinet at the top with the center's name, and under it a panel in its
anchor's own colours; a center whose landlord still has bays to let says so on a third, "SPACE AVAILABLE" (a landlord
renting the rest of the building, as walaby described it, advertises the empty ones). The car lots' signs carry their
own names. The names are the town's own, no real brand.

Every word, frame, seam, bolt and rust streak is PAINTED, as Main Street's signs are (art/oxgate_main_signs.py): the
shapes carry the outline and no more, one surface a model. Until then the letters were modelled as strokes and one sign
was up to 11,904 triangles. At night the cabinet and the anchor's panel are lit from inside, by a second small picture
(night_sheet in art/lib/oc_painter_signs.py). No surface is called "lamp_sign" any more, so the block's night glass for it
finds nothing.
Zero on the ground under the sign's middle; its faces to +Z and -Z. Measured the game's way (art/lib/oc_game.py).
"""
import os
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
from oc_game import bl
from oc_painter import mix, ramp
import make_oxgate_crossroads as M                           # the pads, their centers' titles and anchors

# The anchors' names in Oxgate, one chain each, and the car lots'.
ANCHORS = {"drugstore": "HOLLIS DRUG", "pharmacy": "BELL PHARMACY", "medical supply": "PRAIRIE MEDICAL",
           "shoe outlet": "SHOE BARN", "furniture store": "OXGATE FURNITURE", "tire centre": "TRI-COUNTY TIRE", "motel": "VACANCY"}
SINGLES = {"car dealer": ("OXGATE MOTORS", "NEW AND USED"), "used cars": ("OAK STREET AUTO", "WE FINANCE")}
LETTING = 3                 # every third center still has bays to let
POST_X, POST_H = 2.4, 8.0
CAB_W, CAB_H, CAB_D, CAB_Y = 6.0, 1.6, 0.5, 7.2
PANEL_W, PANEL_H, PANEL_D = 5.4, 0.8, 0.36
PLINTH_W, PLINTH_H, PLINTH_D = 2 * POST_X + 1.0, 0.6, 0.9

FRAME, CREAM, STEEL, CONCRETE, RUST = "#20303a", "#fff4dc", "#5d6266", "#a8a59c", "#8a4a26"
INKS = ["#8c1d18", "#1d2a44", "#22523a", "#4f2447", "#6e3a14"]
# Each chain's own panel: ground, letters, face, picture, the picture's colour.
CHAINS = {
    "HOLLIS DRUG": ("#a3241c", "#fbeed2", "slab", "mortar", "#fbeed2"),
    "BELL PHARMACY": ("#1f6146", "#f6efd8", "roman", "mortar", "#f0cf7a"),
    "PRAIRIE MEDICAL": ("#f4f1e8", "#1d2a44", "gothic", "cross", "#b4261e"),
    "SHOE BARN": ("#f2dfa8", "#8c1d18", "poster", "shoe", "#8c1d18"),
    "OXGATE FURNITURE": ("#46281a", "#f0c873", "roman", "chair", "#f0c873"),
    "TRI-COUNTY TIRE": ("#e8b530", "#17181a", "poster", "tire", "#17181a"),
    "VACANCY": ("#161419", "#ff5a46", "deco", "", ""),
    "NEW AND USED": ("#1d2a44", "#f6efd8", "gothic", "car", "#f0c873"),
    "WE FINANCE": ("#f4ecd6", "#a3241c", "poster", "key", "#1d2a44"),
}


def words(row, side, n):
    """What the pad's sign says: (the cabinet's words, [the panels' words, top first])."""
    key = (row, side)
    if key in M.CENTERS:
        anchor = M.TABLE[key][1]
        panels = [ANCHORS[anchor]]
        if anchor != "motel" and n % LETTING == 0:
            panels.append("SPACE AVAILABLE")
        return M.TABLE[key][0].upper(), panels
    name = M.C.STRIP[row][0 if side == "west" else 1][0]
    top, under = SINGLES[name]
    return top, [under]


# ---------------------------------------------------------------- paint
def big(r, text, face, cx, base, h, room, ink, shade=None, track=.04):
    """A line as large as it goes: `h` high unless it would pass `room` wide; a short line is let out a little."""
    h = min(h, room / (sg.width(text, face) + track * max(0, len(text) - 1)))
    stretch = min(1.22, room / h / (sg.width(text, face) + track * max(0, len(text) - 1)))
    m = sg.write(r, text, face, cx, base, h, track=track, stretch=max(1.0, stretch))
    if shade is not None:
        sg.block_shade(r, m, h * .06, -h * .07, shade)
    r.fill(ink, m)
    r.light(m * (1 - sg.moved(r, m, h * .025, -h * .025)), "#ffffff", .22)
    return m


def grime(r, amount, seed):
    """Years by the highway: blotches, road dirt along the foot, runs from the top."""
    r.mottle(1.3, .5, .045)
    r.shade(ramp(r.noise(.8, .22, 3), .60, .88), "#8a7a5c", .20 * amount)
    r.shade(1 - ramp(r.Y, 0, .20), "#4a3a2c", .30 * amount)
    pick = np.random.default_rng(seed)
    for _ in range(int(r.mw * 1.3 * amount)):
        r.drip(pick.uniform(.1, r.mw - .1), r.mh - pick.uniform(.02, .12), pick.uniform(.15, .55) * r.mh, pick.uniform(.015, .04), "#6a5236", pick.uniform(.18, .38))


def rusty_bolt(r, x, y, long, seed):
    r.shade(r.oval(x + .010, y - .014, .034, .034), "#14100c", .7)
    r.fill("#8d877c", r.oval(x, y, .026, .026))
    r.fill("#e4ded0", r.oval(x - .007, y + .008, .010, .010))
    if long:
        r.drip(x, y - .02, long, .028, RUST, .62)


def cabinet(r, title, n):
    """The center's name on the cabinet's plastic face, the steel frame round it."""
    W, H, F = r.mw, r.mh, .11
    ink, kind = INKS[n % len(INKS)], n % 3
    ground = [CREAM, CREAM, mix(ink, "#000000", .12)][kind]
    letters = [ink, ink, CREAM][kind]
    r.fill(ground)
    bits = title.split(" ")
    if len(bits) > 1:
        first, last = " ".join(bits[:-1]), bits[-1]
        face = ["slab", "roman", "gothic"][(n // 3) % 3]
        lead = first == "THE"
        h1, h2 = (.30, .72) if lead else (.64, .38)
        y1 = H - F - .11 - h1
        y2 = F + .12
        if kind == 1:                                             # the lower line let out of a band of the colour
            r.fill(ink, r.box(F, F, W - F, y2 + h2 + .08))
        low = CREAM if kind == 1 else letters
        big(r, first, face, W / 2, y1, h1, W - .9, letters, mix(ground, "#5a4632", .45) if kind == 0 else None)
        m = big(r, last, face, W / 2, y2, h2, 2.2 if lead is False else W - .9, low, track=.10 if not lead else .04)
        cols = np.where(m.any(axis=0))[0]
        x0, x1 = float(r.X[0, cols[0]]), float(r.X[0, cols[-1]])
        if not lead or x0 > .9:                                   # a rule and a star each side of the small line
            y = y2 + h2 / 2
            for a, b, s in ((F + .50, x0 - .22, F + .30), (x1 + .22, W - F - .50, W - F - .30)):
                if b - a > .15:
                    sg.rule(r, y + .035, a, b, .030, low)
                    sg.rule(r, y - .035, a, b, .014, low)
                    sg.emblem(r, "star", s, y, .11, low, ground)
    else:
        big(r, title, "slab", W / 2, H / 2 - .34, .68, W - 1.0, letters, mix(ground, "#5a4632", .45))
    for x in (2.02, W - 2.02):                                    # the plastic's joins
        r.shade(r.box(x - .006, F, x + .006, H - F), "#5a5448", .40)
        r.light(r.box(x + .006, F, x + .016, H - F), "#ffffff", .25)
    grime(r, .8, n + 11)
    sg.frame_of(r, FRAME, F)
    for x in np.linspace(.055, W - .055, 9):
        for y, long in ((H - .055, .20), (.055, 0)):
            rusty_bolt(r, x, y, long if int(x * 7 + n) % 3 == 0 else 0, n)
    r.fill(RUST, ramp(r.noise(.16, .06, 3), .66, .84) * ((r.X < .14) | (r.X > W - .14)) * (r.Y < .7), .6)


def panel(r, text, n):
    """The anchor's panel in its chain's colours, or the landlord's banner over an empty one."""
    W, H = r.mw, r.mh
    if text == "SPACE AVAILABLE":
        r.fill("#c9c6bc")                                         # the empty panel, the old tenant's glue still on it
        r.mottle(.5, .2, .08)
        x0, x1, y0, y1 = .16, W - .13, .07, H - .06
        r.shade(r.box(x0 + .03, y0 - .03, x1 + .03, y1 - .03), "#2a1c12", .45)
        r.fill("#f1efe6", r.box(x0, y0, x1, y1))
        for x in np.linspace(x0 + .5, x1 - .4, 6):                # creases
            r.shade(r.line(x, y0, x + .10, y1, .025, .02), "#8a877c", .22)
            r.light(r.line(x + .035, y0, x + .135, y1, .02, .01), "#ffffff", .4)
        big(r, text, "gothic", W / 2, H / 2 - .20, .40, x1 - x0 - .75, "#2e6b3a", track=.07)
        for x in (x0 + .09, x1 - .09):                            # eyelets and cord
            for y in (y0 + .08, y1 - .08):
                r.fill("#5a5448", r.line(x, y, 0 if x < W / 2 else W, y + (.07 if y > H / 2 else -.07), .016))
                r.fill("#b9b2a4", r.oval(x, y, .032, .032))
                r.fill("#3a342c", r.oval(x, y, .014, .014))
        grime(r, 1.0, n + 23)
        sg.frame_of(r, "#7d8084", .045, sunk=False)
        return
    ground, ink, face, mark, tint = CHAINS[text]
    r.fill(ground)
    edge = .075
    if text == "VACANCY":                                         # glass tube letters on black
        m = big(r, text, face, W / 2, H / 2 - .26, .52, 3.6, "#ff5a46", track=.22)
        r.fill("#ff5a46", sg.soft(r, m, .05) * (1 - m), .45)
        r.fill("#ffd2c4", m * sg.moved(r, m, .014, -.014) * sg.moved(r, m, -.014, .014), .85)
        for x in (.55, W - .55):
            sg.emblem(r, "star", x, H / 2, .19, "#f0c873", ground)
    else:
        es = .27
        room = W - 2 * (edge + 2 * es + .25)
        base = H / 2 - .21
        m = big(r, text, face, W / 2, base, .42, room, ink, mix(ground, "#000000", .42))
        for x in (edge + es + .14, W - edge - es - .14):
            if mark == "tire":
                r.fill(tint, r.oval(x, H / 2, es, es))
                r.fill("#8d9094", r.oval(x, H / 2, es * .52, es * .52))
                r.fill(tint, r.oval(x, H / 2, es * .17, es * .17))
                for k in range(5):
                    a = k * 2 * np.pi / 5
                    r.fill(tint, r.oval(x + np.cos(a) * es * .35, H / 2 + np.sin(a) * es * .35, es * .09, es * .09))
            else:
                sg.emblem(r, mark, x, H / 2, es, tint, ground)
    e = edge
    r.fill(ink, r.box(e, e, W - e, H - e) - r.box(e + .018, e + .018, W - e - .018, H - e - .018), .8)
    r.shade(r.box(W / 2 - .006, 0, W / 2 + .006, H) * (1 - ramp(r.noise(.3, .3, 2), .2, .3)), "#4a4438", .18)
    grime(r, .85, n + 31)
    sg.frame_of(r, "#5d6266", .048, sunk=False)
    for x in (.026, W / 2, W - .026):
        rusty_bolt(r, x, H - .028, .30 if x != W / 2 else 0, n)
        rusty_bolt(r, x, .028, 0, n)


def steel(r, seed):
    """A post: round-edged paint, a weld now and then, a bolted flange at the foot, rust where the water sits."""
    W, H = r.mw, r.mh
    r.fill(STEEL)
    r.light(1 - ramp(r.X, .02, .12), "#e8ecee", .24)
    r.shade(ramp(r.X, .17, .29), "#1c2024", .35)
    r.mottle(.2, .9, .07)
    for y in (1.9, 3.9):
        r.shade(r.box(0, y - .02, W, y + .02), "#1c1a18", .5)
        r.light(r.box(0, y + .02, W, y + .045), "#ffffff", .25)
        r.drip(W * .7, y, .7, .05, RUST, .5)
    for y in (.25, H - .25):
        for x in (.07, W - .07):
            rusty_bolt(r, x, y, .2, seed)
    r.fill(RUST, ramp(r.noise(.07, .12, 3), .40, .75) * (1 - ramp(r.Y, .05, .9)), .85)
    r.shade(ramp(r.Y, H - .5, H), "#10100e", .45)                  # under the cabinet


def concrete(r, seed):
    W, H = r.mw, r.mh
    r.fill(CONCRETE)
    r.mottle(.35, .25, .09)
    r.shade(r.noise(.04, .03, 2) > .80, "#5a5448", .25)
    r.light(r.box(0, H - .06, W, H), "#fff8e8", .35)
    r.shade(r.box(0, H - .08, W, H - .06), "#3a3428", .45)
    for x in np.arange(W / 4, W - .2, W / 4):
        r.shade(r.box(x - .006, 0, x + .006, H - .07), "#3a3428", .35)
    pick = np.random.default_rng(seed)
    for x in (.5, W - .5):                                         # rust washed down from the posts
        r.drip(x + pick.uniform(-.1, .1), H - .06, .45, .09, RUST, .45)
    r.shade(1 - ramp(r.Y + (r.noise(.4, .2, 2) - .5) * .12, .02, .22), "#4a3c28", .55)


# ---------------------------------------------------------------- the model
def pylon(name, n, top, panels):
    oc.reset()
    sheet = op.Sheet(512, 576, ss=3, seed=n + 1)
    lights = {}

    def piece(label, w, h, mw, mh, light=None):
        r = sheet.place(w, h, mw, mh, name=label)
        lights[r] = light
        return r
    cab = piece("cabinet face", 496, 132, CAB_W, CAB_H, lambda X, Y: sg.through(X, Y, CAB_W, CAB_H))
    cabinet(cab, top, n)
    faces = []
    for k, text in enumerate(panels):
        lit = None if text == "SPACE AVAILABLE" else (lambda X, Y: sg.through(X, Y, PANEL_W, PANEL_H) * .9)
        faces.append(piece("banner" if lit is None else "panel %s" % text.lower(), 448, 68, PANEL_W, PANEL_H, lit))
        panel(faces[-1], text, n)
    post = piece("post", 24, 256, 0.3, CAB_Y - CAB_H / 2 - PLINTH_H)
    steel(post, n)
    plinth = piece("plinth", 384, 40, PLINTH_W, PLINTH_H)
    concrete(plinth, n + 5)
    plinth_top = piece("plinth top", 384, 56, PLINTH_W, PLINTH_D)
    plinth_top.fill(mix(CONCRETE, "#fff4dc", .18))
    plinth_top.mottle(.35, .25, .08)
    for x in (.5, PLINTH_W - .5):
        plinth_top.shade(plinth_top.oval(x, PLINTH_D / 2, .45, .36, .15), RUST, .35)
    metal = piece("cabinet side", 64, 32, 1.0, .5)
    metal.fill(FRAME)
    metal.mottle(.2, .2, .12)
    metal.light(metal.box(0, .42, 1.0, .5), "#cfd8dc", .25)
    for x in (.12, .5, .88):
        rusty_bolt(metal, x, .25, .18, n)
    cap = piece("drip cap and flanges", 64, 16, 1.0, .12)
    cap.fill(mix(STEEL, "#ffffff", .12))
    cap.mottle(.15, .1, .12)
    cap.shade(cap.box(0, 0, 1.0, .03), "#14181a", .4)

    k = op.Skin(sheet)
    k.colours = []

    def box(x0, x1, y0, y1, z0, z1, uvs, sides):
        """uvs: {side: uv} or one uv for all."""
        shade = {"S": 1.0, "N": 1.0, "E": .80, "W": .80, "U": 1.0, "D": .55}
        for s in sides:
            k.box(x0, x1, y0, y1, z0, z1, uvs[s] if isinstance(uvs, dict) else uvs, s)
            k.colours.append([np.ones(3) * shade[s]] * 4)

    end = plinth.uv(0, 0, PLINTH_D, PLINTH_H)
    box(-PLINTH_W / 2, PLINTH_W / 2, 0, PLINTH_H, -PLINTH_D / 2, PLINTH_D / 2,
        {"S": plinth.uv(), "N": plinth.uv(), "E": end, "W": end, "U": plinth_top.uv()}, "SNEWU")
    for x in (-POST_X, POST_X):
        box(x - .15, x + .15, PLINTH_H, CAB_Y - CAB_H / 2, -.15, .15, post.uv(), "SNEW")
        box(x - .27, x + .27, PLINTH_H, PLINTH_H + .06, -.27, .27, cap.uv(), "SNEWU")
    y0, y1 = CAB_Y - CAB_H / 2, CAB_Y + CAB_H / 2
    box(-CAB_W / 2, CAB_W / 2, y0, y1, -CAB_D / 2, CAB_D / 2,
        {"S": cab.uv(), "N": cab.uv(), "E": metal.uv(), "W": metal.uv(), "U": metal.uv(), "D": metal.uv()}, "SNEWUD")
    box(-CAB_W / 2, CAB_W / 2, y1 - .07, y1, -CAB_D / 2 - .05, CAB_D / 2 + .05, cap.uv(), "SNEWUD")      # the drip cap
    y = CAB_Y - CAB_H / 2 - 0.15 - PANEL_H / 2
    boxes = []
    for r in faces:
        side = metal.uv(0, 0, .3, .5)
        box(-PANEL_W / 2, PANEL_W / 2, y - PANEL_H / 2, y + PANEL_H / 2, -PANEL_D / 2, PANEL_D / 2,        # its faces in front of the posts
            {"S": r.uv(), "N": r.uv(), "E": side, "W": side, "U": metal.uv(), "D": metal.uv()}, "SNEWUD")
        boxes.append(y)
        y -= PANEL_H + 0.15

    png = os.path.join(ROOT, "art", "data", name + "_sheet.png")
    sheet.save(png)
    k.make(name, png)
    light = os.path.join(ROOT, ".test", "signs", name + "_light.png")     # (it goes inside the .glb)
    os.makedirs(os.path.dirname(light), exist_ok=True)
    sg.night_sheet(sheet, lights, light)
    sg.light_up(bpy.data.materials["painted"], light)

    solid = oc.Part("solid-colonly")
    grey = oc.mat("concrete", CONCRETE)
    for c, s in ([((0, PLINTH_H / 2, 0), (PLINTH_W, PLINTH_H, PLINTH_D)), ((-POST_X, POST_H / 2, 0), (.3, POST_H, .3)),
                  ((POST_X, POST_H / 2, 0), (.3, POST_H, .3)), ((0, CAB_Y, 0), (CAB_W, CAB_H, CAB_D))]
                 + [((0, y, 0), (PANEL_W, PANEL_H, PANEL_D)) for y in boxes]):
        solid.box(bl(c), (s[0], s[2], s[1]), grey)
    solid.finish()
    op.export_painted(name, ROOT, "Oxgate's highway strip: the tall sign of %s, %s on its lit cabinet and %s under it; two posts %.0f m "
                      "tall on a plinth, painted on both faces (+Z and -Z). Zero on the ground under its middle." % (name, top, ", ".join(panels), POST_H))


def main():
    only = [p for p in os.environ.get("OC_PADS", "").split(",") if p]
    for n, (row, side) in enumerate(M.ORDER):
        pad = M.block_name(row, side)[len("oxgate_strip_"):]
        if only and pad not in only:
            continue
        top, panels = words(row, side, n)
        print("OC_BUILD words %s: %s | %s" % (pad, top, " | ".join(panels)))
        pylon("oxgate_pylon_" + pad, n, top, panels)


main()
