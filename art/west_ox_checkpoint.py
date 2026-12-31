"""NAM-113. python3 art/build.py west_ox_checkpoint

Godot metres. Look down -Z from the bridge (yaw +90 degrees on the westbound
approach). Canopy centered on the road, gates at X = -7, -3.5, 0, 3.5.
Each arm opens about local +Z. Booth entrance faces +Z. Set it beyond the
sidewalk. Rotate the long axis of the blocks into traffic for a slalom.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art/lib"))
import oc_build as oc
import oc_painter as op
import oc_shape as sh
import oc_trade as ot
from oc_game import bl

DARK, STEEL, OLIVE = "#202d33", "#485a5e", "#697157"
GOLD, WHITE, RED = "#efb735", "#eeeccd", "#bd3c29"


def label(r, text, x, y, h, color=WHITE):
    r.letters(text, x, y, h, color, serif=False, thin=.145, thick=.17, gap=.25)


def panels(r, color, pitch):
    r.fill(color)
    for i in range(1, round(r.mw / pitch)):
        x = i * pitch
        r.fill(DARK, r.box(x-.014, 0, x+.014, r.mh))
        r.shade(r.box(x+.014, 0, x+.038, r.mh), WHITE, .38)
        for y in (.08, r.mh-.08):
            r.fill(DARK, r.oval(x+.07, y, .021, .021))
    r.mottle(.45, .35, .09)
    ot.foot(r, .14)


def paint_booth(s, p):
    r = p["wall"] = ot.block(s, "pressed siding", 3, 1, 104)
    panels(r, OLIVE, .5)
    r.fill(DARK, r.box(0, .71, 3, .94))
    r.fill(GOLD, r.box(0, .72, 3, .78))
    label(r, "WO  01", 1.5, .24, .31)
    r.drip(.52, .72, .57, .12, "#673b28", .6)
    r = p["jamb"] = ot.block(s, "booth door panel", .62, 1.28, 160)
    panels(r, OLIVE, .31)
    r.fill(DARK, r.box(.055, .49, .57, 1.17))
    r.fill(GOLD, r.box(.055, 1.1, .57, 1.17))
    label(r, "01", .31, .65, .25)
    for i in range(4):
        r.fill(DARK, r.box(.1, .12+.055*i, .52, .15+.055*i))
    r = p["board"] = ot.block(s, "watch changes", 1, .66, 220)
    r.fill("#d2ceaf")
    r.fill(DARK, r.box(0, .46, 1, .66))
    label(r, "RELIEF", .5, .51, .105)
    for i, hour in enumerate(("0600", "1400", "2200")):
        y = .335 - .132*i
        label(r, hour, .24, y, .084, DARK)
        r.fill(RED if i == 1 else STEEL, r.box(.51, y+.02, .92, y+.055))
    r = p["screen"] = ot.block(s, "lane status", .58, .34, 220)
    r.fill(DARK)
    for i in range(4):
        x = .04 + .135*i
        r.fill("#82cec1" if i != 2 else GOLD, r.box(x, .08, x+.095, .15+.04*i))
    r = p["roof"] = ot.block(s, "seamed roof", 3.5, 3.5, 42)
    panels(r, STEEL, .5)
    r = p["light"] = ot.block(s, "desk strip", 1, .12, 120)
    r.fill("#edfaff")
    op.glows(r, 0, 0, 1, .12)


def booth(t, p, hit):
    # Three open observation bays. The service counter faces the lanes.
    for side in (-1, 1):
        hit((1.43*side, .5, 0), (.14, 1, 3), "wall", "SNEWU", {"S": p["dark"], "N": p["dark"]})
        hit((.98*side, .5, 1.43), (.76, 1, .14), "olive", "SN" if t.far else "SNEW")
        hit((.91*side, 1.64, 1.43), (.62, 1.28, .14), "olive", "SN" if t.far else "SNEW",
            {"S": p["jamb"]})
        for z in (-1.43, 1.43):
            hit((side*1.36, 1.64, z), (.28, 1.28, .14), "dark", "SNEW")
    hit((0, .5, -1.43), (2.72, 1, .14), "wall", "SNU")
    hit((0, 2.43, 0), (3, .3, 3), "steel", "SNEWD")
    hit((0, 2.68, 0), (3.5, .2, 3.5), "dark", "SNEWUD", {"U": p["roof"]})
    if t.far:
        t.box((0, 2.29, 1.54), (1.1, .14, .12), p["dark"], "SD", {"D": p["light"]})
        return
    for side in (-1, 1):
        t.box((.61*side, 1.14, 1.52), (.075, 2.28, .05), p["gold"], "SNEW")
        t.box((1.43*side, 1.64, 0), (.09, 1.28, .08), p["steel"], "SNEW")
        t.box((1.49*side, 1.025, 0), (.34, .05, 2.72), p["gold"], "SNEWUD")
    t.box((0, 2.29, 1.54), (1.1, .14, .12), p["dark"], "SNEWUD", {"D": p["light"]})
    hit((0, .03, 0), (2.72, .06, 2.72), "steel", "SU")
    t.inside()
    hit((0, .51, -1.07), (2.66, .9, .55), "olive")
    t.box((0, .995, -1.06), (2.7, .07, .6), p["dark"])
    t.box((-.62, 1.12, -1.15), (.1, .2, .1), p["steel"])
    t.box((-.62, 1.39, -1.15), (.64, .38, .09), p["dark"], "SNEWUD", {"S": p["screen"]})
    t.box((-.6, 1.05, -.88), (.48, .04, .18), p["steel"])
    t.box((.72, 1.36, -1.32), (1, .66, .08), p["steel"], per={"S": p["board"]})
    for x, color in ((.22, "white"), (.55, "gold")):
        t.box((x, 1.045, -1.05), (.25, .03, .35), p[color])
    t.box((1.08, 1.13, -.93), (.13, .2, .13), p["steel"], per={"U": p["dark"]})
    t.box((0, 2.23, -.56), (1.2, .1, .16), p["dark"], "SNEWD", {"D": p["light"]})


def paint_canopy(s, p):
    r = p["header"] = ot.block(s, "bridge fascia", 16, .94, 62)
    panels(r, STEEL, 2)
    r.fill(DARK, r.box(.3, .1, 15.7, .85))
    for x in (1.86, 14.14):
        label(r, "01", x, .24, .46, GOLD)
        for dx in (-1.2, -.94, .94, 1.2):
            r.fill(GOLD, r.line(x+dx-.1, .21, x+dx+.1, .71, .13))
    label(r, "WEST OX   CHECKPOINT", 8, .235, .47)
    r.fill(GOLD, r.box(0, .02, 16, .085))
    r = p["deck"] = ot.block(s, "standing seams", 16, 6, 28)
    panels(r, "#636f70", .8)
    for i in (1, 4, 5):
        r.drip(i*2.4, 6, 2, .45, "#683726", .44)
    r = p["column"] = ot.block(s, "impact sleeve", .44, 4.8, 56)
    panels(r, STEEL, .22)
    for y in (.3, .65, 1):
        r.fill(GOLD, r.box(0, y, .44, y+.19))
    r = p["led"] = ot.block(s, "inspection LED", 1.44, .24, 116)
    r.fill("#daf2ff")
    for i in range(1, 12):
        r.fill("#9bb5c4", r.box(.12*i, 0, .12*i+.015, .24))
    op.glows(r, 0, 0, 1.44, .24)


def canopy(t, p, hit):
    hit((0, 5.37, 0), (16, .94, 6), "steel", "SNEWUD",
        {"S": p["header"], "N": p["header"], "U": p["deck"], "D": p["dark"]})
    for side in (-1, 1):
        for z in (-2.38, 2.38):
            x = 7.4 * side
            hit((x, 2.45, z), (.44, 4.9, .44), "column", "SNEW")
            if not t.far:
                hit((x, .22, z), (.72, .44, .72), "stone")
                sh.beam(t, p["dark"], (x, 4.61, z), (side*6.72, 4.9, z), .24, .19)
        z = 2.38 * side
        if not t.far:
            t.box((0, 4.8, z), (14.36, .2, .25), p["steel"], "SND")
        for x in (-5.25, -1.75, 1.75, 5.25):
            t.box((x, 4.62, z), (1.54, .16, .36), p["dark"], "SND" if t.far else "SNEWD",
                  {"D": p["led"], "S" if side > 0 else "N": p["led"]})


def paint_gate(s, p):
    r = p["arm"] = ot.block(s, "reflector tape", 3.36, .16, 142)
    r.fill(WHITE)
    r.fill(RED, ((r.X - .45*r.Y) % .56 < .28))
    r.mottle(.1, .08, .06)
    r = p["motor"] = ot.block(s, "manual override", .32, 1.28, 136)
    r.fill(GOLD)
    r.fill(DARK, r.box(.025, .22, .295, .92))
    r.fill(STEEL, r.box(.04, .24, .28, .905))
    for y in range(5):
        r.fill(DARK, r.box(.075, .31+y*.045, .245, .33+y*.045))
    r.fill(WHITE, r.oval(.21, .78, .025, .025))
    ot.foot(r, .24)


def gate(t, p, hit):
    hit((0, .64, -.14), (.32, 1.28, .28), "gold", per={"S": p["motor"], "N": p["motor"]})
    if not t.far:
        hit((0, .07, -.14), (.46, .14, .42), "dark")
        t.box((0, 1.32, -.14), (.36, .08, .32), p["dark"], "SNEWU")
        t.box((0, 1.12, .05), (.16, .16, .1), p["steel"], "SNEWUD")
    else:
        arm(t, p, 1.12)


def arm(t, p, y):
    t.box((1.56, y, 0), (3.36, .16, .1), p["white"], "SNEWUD", {"S": p["arm"], "N": p["arm"]})
    t.box((0, y, .06), (.25, .24, .06), p["dark"], "SNEWUD")
    t.box((0, y, .102), (.14, .14, .024), p["gold"], "SEWUD")


def paint_block(s, p):
    r = p["cast"] = ot.block(s, "worn chevrons", 2.6, .58, 136)
    r.fill("#aaa89a")
    r.fill(DARK, r.box(.08, .09, 2.52, .52))
    r.fill(GOLD, r.box(.08, .09, 2.52, .52) * ((r.X-.58*r.Y) % .48 < .24))
    for x in (.12, 1.04, 1.56, 2.48):
        r.fill(STEEL, r.oval(x, .55, .023, .023))
        r.drip(x, .54, .38, .09, "#7b4327", .65)
    for x, y in r.rng.uniform([0, 0], [2.6, .58], (48, 2)):
        r.fill("#bcb8aa", r.oval(x, y, .024, .011))
    r.mottle(.18, .16, .17)
    ot.foot(r, .18)


def block(t, p, hit):
    sh.frustum(t, p["stone"], 0, 0, 2.6, .72, 0, 2.6, .72, .13, top=False)
    sh.frustum(t, p["stone"], 0, 0, 2.6, .72, .13, 2.6, .34, .36, top=False)
    sh.frustum(t, p["cast"], 0, 0, 2.6, .34, .36, 2.6, .22, .94, top=p["stone"])
    if not t.far:
        for x in (-1.11, 1.11):
            t.box((x, .967, 0), (.16, .054, .13), p["gold"])
        hit((0, .125, 0), (2.6, .25, .72))
        hit((0, .595, 0), (2.6, .69, .32))


def paint_bags(s, p):
    for i, color in enumerate(("#978967", "#837c59", "#ada17f")):
        r = p[i] = ot.block(s, "canvas", .85, .24, 160)
        r.fill(color)
        r.mottle(.16, .06, .19)
        r.shade(r.box(.03, 0, .045, .24) + r.box(.805, 0, .82, .24), DARK, .42)
        for j in range(17):
            r.fill("#cbc3a4", r.box(.05*j, .185, .05*j+.03, .195))
        for x in (.07, .75):
            r.shade(r.line(x, 0, x+.05, .14, .018, .008), DARK, .38)
        ot.foot(r, .11)


def sandbags(t, p, hit):
    if t.far:
        for i in range(4):
            sh.frustum(t, p[i % 3], 0, 0, 2.55, .63, i*.24, 2.45, .54, (i+1)*.24)
        return
    for row in range(4):
        widths = (.85, .85, .85) if row % 2 == 0 else (.43, .85, .85, .42)
        left = -1.275
        for i, w in enumerate(widths):
            x, y, z = left+w/2, .24*row, .024*((i+row)%3-1)
            r = p[(row+2*i)%3]
            sh.frustum(t, r, x, z, w-.07, .52, y, w, .65, y+.1, top=False)
            sh.frustum(t, r, x, z, w, .65, y+.1, w-.08, .53, y+.24, dx=.017*(-1)**i)
            left += w
    hit((0, .48, 0), (2.55, .96, .6))


def paint_sign(s, p):
    r = p["notice"] = ot.block(s, "approach notice", 1.56, 1.16, 196)
    r.fill(DARK)
    r.fill(WHITE, r.box(.025, .025, 1.535, 1.135))
    r.fill(RED, r.box(.056, .65, 1.504, 1.104))
    label(r, "STOP", .78, .735, .28)
    label(r, "HAVE ID", .78, .405, .16, DARK)
    label(r, "READY", .78, .125, .18, DARK)
    for x in (.09, 1.47):
        for y in (.09, 1.07):
            r.fill(STEEL, r.oval(x, y, .022, .022))
    r.mottle(.18, .32, .04)


def sign(t, p, hit):
    for x in (-.52, .52):
        hit((x, 1.12, -.09), (.095, 2.24, .1), "steel")
    hit((0, 1.85, 0), (1.56, 1.16, .08), "dark", "SN" if t.far else "SNEWUD", {"S": p["notice"]})


def collider(name, boxes, parent=None):
    part = oc.Part(name + "-colonly")
    for center, (w, h, d) in boxes:
        part.box(bl(center), (w, d, h), oc.mat("own_solid", "#808080"))
    part.finish()
    part.obj.data.materials.clear()
    part.obj.parent = parent


def build(name, width, paint, model, notes):
    s = op.Sheet(width, 4096, ss=2, seed=113)
    p = {key: ot.flat(s, key, color, .12 if key == "stone" else .055)
         for key, color in zip(("dark", "steel", "olive", "gold", "white", "stone"),
                               (DARK, STEEL, OLIVE, GOLD, WHITE, "#a3a296"))}
    paint(s, p)
    ot.pack(s)
    for far in (False, True):
        oc.reset()
        asset = name + ("_far" if far else "")
        png = str(ROOT / "art/data" / (asset + "_sheet.png"))
        s.save(png, shrink=4 if far else 1)
        if s.lamps:
            path = ROOT / "art/data" / (asset + "_lit.json")
            data = json.loads(path.read_text())
            data["models"][asset]["lit"].update(lamp="#e5f4ff", share=1.0)
            path.write_text(json.dumps(data, indent=2) + "\n")
        t = ot.T(s, far)
        boxes = []

        def hit(center, size, surface=None, sides="SNEWU", per=None):
            boxes.append((center, size))
            if surface:
                t.box(center, size, p[surface], sides, per)

        model(t, p, hit)
        if t.k.inner is None:
            t.k.make(asset, png)
        else:
            t.k.make(asset, png, part="outside")
            t.k.make("inside", png, part="inside")
        if not far:
            collider("solid", boxes)
            if model is gate:
                moving = ot.T(s, False)
                arm(moving, p, 0)
                obj = moving.k.make("boom", png)
                obj.location = bl((0, 1.12, .13))
                collider("boom", [((1.56, 0, 0), (3.36, .16, .1))], obj)
        rec = op.export_painted(asset, str(ROOT), notes)
        assert rec["triangles_drawn"] <= (100 if far else 600 if model in (booth, canopy) else 300)
        assert len(rec["roles"]) == 1


build("west_ox_checkpoint_booth", 512, paint_booth, booth, "Walk in from +Z through a 1.2 m opening. Watch desk and relief roster inside.")
build("west_ox_checkpoint_canopy", 1024, paint_canopy, canopy, "Four 3.5 m lanes along Z. LED strips above each inspection lane.")
build("west_ox_checkpoint_gate", 512, paint_gate, gate, "Left post of a 3.5 m lane. Rotate boom about +Z to lift its arm and solid.")
build("west_ox_checkpoint_block", 512, paint_block, block, "2.6 m precast chicane section, long axis X.")
build("west_ox_checkpoint_sandbags", 256, paint_bags, sandbags, "Four courses of staggered canvas bags.")
build("west_ox_checkpoint_sign", 512, paint_sign, sign, "Stop and have ID ready. Face toward +Z.")
