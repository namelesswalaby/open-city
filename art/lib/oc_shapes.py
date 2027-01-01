"""Fit wardrobe pieces to a body and write one painted person per chosen pairing."""
import json
from pathlib import Path

import numpy as np

import oc_body as ob
import oc_wardrobe as wardrobe

ART = Path(__file__).resolve().parents[1]


def fit_limbs(kit, body, top, low):
    """Keep thick thighs under their sockets and taper the forearm to the original palm."""
    offset = kit.HIP[0] - .09
    kit.LEG_PIPE = ob.Pipe([
        (x + offset, y, z, radius * (1 + (body["leg"] - 1) * ob.ease(y, .08, .60))
         + low["hem_room"] * ob.ease(.105 - y, 0, .08))
        for x, y, z, radius in wardrobe.WOMAN_LEG
    ])
    kit.BUTTOCK = ((kit.HIP[0] - .025, .878, -.078), (.103, .093, .082))
    sleeve = top["sleeve"]
    rings = []
    for t, bare, cloth in zip(wardrobe.ARM_AT, wardrobe.WOMAN_BARE, wardrobe.WOMAN_ARM):
        if abs(t - sleeve) < .02:
            continue
        centre = kit.S + kit.UP * t if t <= .31 else kit.E + kit.FO * (t - .31)
        if t == 0:
            centre += ob.V(-.011, -.019, -.002)
        thickness = 1 + (body["arm"] - 1) * ob.ease(.567 - t, 0, .24)
        rings.append((t, *centre, thickness * (cloth if t < sleeve else bare)))
    for t, radius in ((sleeve - .004, .074), (sleeve + .006, .056)):
        rings.append((t, *(kit.S + kit.UP * t), radius))
    kit.ARM = ob.Pipe([ring[1:] for ring in sorted(rings)])
    kit.BOOT = (1.04, .98, 0)
    kit.NECK = ((.172, .073, -.105, 0), (.124, .064, -.098, 0), (.086, .058, -.090, .007))
    kit.DIP = .019


def work_shirt(kit, top):
    """Finish the wardrobe shirt with a stitched yoke, pointed collar and pocket flap."""
    paint = kit.paint_cloth
    dark, thread = top["dark"], top["thread"]

    def finish(c, points, normals, isle, u, v):
        c = paint(c, points, normals, isle, u, v)
        if isle != "top":
            return c
        x, y, z = points.T
        front = z > 0
        ax = np.abs(x)
        seam = y - 1.392 - .15 * ax
        c.lay(wardrobe.band(seam, -.002, .001, .001) * (~front | (ax > .092)), dark, .7)
        c.lay(wardrobe.band(seam, .003, .005, .001) * (~front | (ax > .092)), thread, .6)
        # The points follow the open placket and turn back towards the shoulders.
        a = ax - .48 * (y - 1.386)
        leaf = front * (y > 1.405) * (a > .003) * (ax < .096) * (y > 1.396 + 1.35 * (ax - .054))
        c.lay(leaf, thread, .30)
        c.lay(leaf * wardrobe.band(a, .003, .005, .001), dark, .9)
        c.lay(leaf * wardrobe.band(y - 1.35 * (ax - .054), 1.396, 1.399, .001), dark, .85)
        flap = front * (np.abs(x - .091) < .040) * wardrobe.band(y, 1.276, 1.305, .001)
        c.lay(flap, thread, .25)
        c.lay(flap * wardrobe.band(y, 1.276, 1.279, .001), dark)
        c.lay(front * ob.oval(x, y, .091, 1.288, .005, .005), dark)
        for height in (1.32, 1.24, 1.16, 1.08, 1.0, .92):
            c.lay(front * ob.oval(x, y, 0, height, .003, .003), "#dbd3b6")
        return c

    kit.paint_cloth = finish


def build(name, shape, outfit):
    data = json.loads((ART / "data/people_shapes.json").read_text())
    person = data["bodies"][shape]
    clothes = data["outfits"][outfit]
    hair = dict(person["hair"])
    if clothes["hat"]:
        hair.update(clothes["hat"])
    kit = wardrobe.dress(name, person["who"], person["reads"], lean=person["lean"],
                         skin=person["skin"], face=person["face"], hair=hair, body=person["body"],
                         top=clothes["top"], low=clothes["low"], shoes=clothes["shoes"])
    kit.WHO, kit.READS = person["who"], person["reads"]
    if outfit == "work":
        work_shirt(kit, clothes["top"])
    if shape == "heavy":
        fit_limbs(kit, person["body"], clothes["top"], clothes["low"])
    kit.main()
    # The GLB already contains the sheet. Keep the loose preview with the renders.
    preview = ART.parent / ".test/tmp"
    preview.mkdir(parents=True, exist_ok=True)
    sheet = name + "_sheet.png"
    (ART / "data" / sheet).replace(preview / sheet)
