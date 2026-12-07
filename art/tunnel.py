"""The metro's tunnel look (DEVLOG, Iteration 228, the metro, Part 7, P3): a bay of the box's
dress and the portal's headwall. Our own design: plain cast concrete, no railway's livery or
signs.

Run with:  python art/build.py tunnel
Writes mods/base/models/tunnel_bay.glb, tunnel_portal.glb and art/data/<name>.json for each.

Both are named by the kind's look in mods/base/lines/metro.json and drawn by core/lines.gd.
Neither is solid: the box and the portal's solids are core/lines.gd's own boxes.

tunnel_bay: BAY metres of the box's inside, centred on the origin on the rail's floor between
the two tracks, the line along Y (+Z in the game). It holds what the plain box lacks:
sleepers under both tracks, a low cess path along each wall, a rib of the lining at each end,
a grime band at the foot of the walls and soot over the roof, three cables on brackets along
the right wall (+X) with a drain pipe high on the left, and one lamp each side whose lens
glows (role "lamp"; metro.json lights it, so no lamp is a light of its own).

tunnel_portal: the headwall where the box comes out into the cut. The origin is the portal
on the rail's floor; the box runs into -Y (+Z in the game) and the face looks at the cut
(+Y). It covers core/lines.gd's stand-in solids (the slab over the roof and a block each
side, REACH + PAST metres in): a face with a frame round the opening, a coping, a plain
panel over the lintel, buttresses at the ends, two lamps beside the opening, and soot
inside the mouth.

The numbers below are metro.json's box (inside 8.4 wide, 4.5 clear, walls and roof 0.5) and
portal (reach 12, past 1.5): change them together.

Roles: "concrete" (the lining's face), "rib" (the cast ribs, a shade lighter), "grime" (the
dirty foot of a wall), "soot" (the roof's underside), "sleeper", "cess" (the path's top),
"steel" (brackets, lamp housings), "cable", "pipe", "lamp" (the lens, glows), "stone" (the
headwall's face), "coping" (its capping and frame), "dark" (shadowed recesses).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

BAY = 6.0            # metro.json's look.bay.every
HALF = 4.2           # half the inside width
CLEAR = 4.5          # floor to the roof's underside
WALL = 0.5
ROOF = 0.5
TRACK = 1.8          # each track's middle from the box's middle (track_apart / 2)
REACH, PAST = 12.0, 1.5
EPS = 0.01           # how far a face stands off the lining, so the two never fight


def roles():
    return {
        "concrete": oc.mat("concrete", "#6a665e", rough=0.95),
        "rib": oc.mat("rib", "#57534b", rough=0.95),
        "grime": oc.mat("grime", "#24221f", rough=1.0),
        "soot": oc.mat("soot", "#24221f", rough=1.0),
        "sleeper": oc.mat("sleeper", "#47433d", rough=0.95),
        "cess": oc.mat("cess", "#3a3833", rough=0.95),
        "steel": oc.mat("steel", "#4c4f52", rough=0.5),
        "cable": oc.mat("cable", "#161617", rough=0.6),
        "pipe": oc.mat("pipe", "#3e4a44", rough=0.6),
        "lamp": oc.mat("lamp", "#ffe6b8", rough=0.3),
        "stone": oc.mat("stone", "#8a857a", rough=0.95),
        "coping": oc.mat("coping", "#a29d92", rough=0.9),
        "dark": oc.mat("dark", "#1e1d1b", rough=1.0),
    }


# --- The bay ---
oc.reset()
m = roles()
p = oc.Part("tunnel_bay")
h = BAY / 2
# Sleepers: ten under each track, 0.6 m apart, low enough that the game's rails (0.15 m) stand over them.
for t in (-TRACK, TRACK):
    for i in range(10):
        y = -h + 0.3 + i * 0.6
        p.box((t, y, 0.035), (2.5, 0.24, 0.07), m["sleeper"])
# The cess: a low path along each wall, its kerb towards the track.
for s in (-1, 1):
    p.box((s * (HALF - 0.45), 0, 0.05), (0.9 - EPS, BAY, 0.1), m["cess"])
    p.box((s * (HALF - 0.92), 0, 0.06), (0.06, BAY, 0.12), m["rib"])
# The grime at a wall's foot, and the soot over the roof (the box reads dark with the sky's fill).
for s in (-1, 1):
    p.box((s * (HALF - EPS), 0, 0.1 + 0.55), (0.004, BAY, 1.1), m["grime"])
p.box((0, 0, CLEAR - EPS), (HALF * 2 - 0.02, BAY, 0.004), m["soot"])
# A rib of the lining at the bay's joint: up both walls and across the roof.
for s in (-1, 1):
    p.box((s * (HALF - 0.06), -h + 0.15, CLEAR / 2 + 0.05), (0.12, 0.3, CLEAR - 0.1), m["rib"])
p.box((0, -h + 0.15, CLEAR - 0.07), (HALF * 2 - 0.02, 0.3, 0.12), m["rib"])
# Cables on the right wall (+X): three runs on a bracket every 1.5 m.
for i in range(4):
    y = -h + 0.75 + i * 1.5
    p.box((HALF - 0.12, y, 1.5), (0.22, 0.05, 0.5), m["steel"])
for k, z in enumerate((1.32, 1.5, 1.68)):
    p.box((HALF - 0.16 - 0.02 * k, 0, z), (0.06, BAY, 0.06), m["cable"])
# A drain pipe high on the left wall, clipped on at the rib.
p.box((-HALF + 0.14, 0, CLEAR - 0.35), (0.16, BAY, 0.16), m["pipe"])
# A lamp each side at the bay's middle: a steel housing with a lens that glows.
for s in (-1, 1):
    z = 3.4 if s < 0 else 2.6
    p.box((s * (HALF - 0.1), 0, z), (0.18, 0.7, 0.2), m["steel"])
    p.box((s * (HALF - 0.2), 0, z - 0.02), (0.03, 0.6, 0.12), m["lamp"])
rec = oc.export("tunnel_bay", [p], notes="The metro box's dress, one %.1f m bay, centred on the rail's floor between the tracks: sleepers, cess paths, a lining rib, grime and soot, cables on the right wall, a drain pipe, two glowing lamps (role lamp). Not solid." % BAY)
oc.preview("tunnel_bay", rec["size_m"], shots=(("front", 25, 25), ("back", 205, 25)), middle=(0, 0, CLEAR / 2))

# --- The portal's headwall ---
oc.reset()
m = roles()
p = oc.Part("tunnel_portal")
inner = HALF + WALL                 # 4.7: the box's outer face
top = CLEAR + ROOF                  # 5.0: the roof's top
out = inner + PAST * 2              # 7.7: the stand-in's side blocks reach this far
z1 = REACH + PAST                   # 13.5 m into the land
face_w = out + 1.2                  # the face is wider than the side blocks
# The face: two piers and the wall over the opening, 1.0 m thick, standing 0.4 m proud into the cut.
for s in (-1, 1):
    x0, x1 = inner, face_w
    p.box((s * (x0 + x1) / 2, -0.1, (top + 1.4 - 0.6) / 2), (x1 - x0, 1.0, top + 1.4 + 0.6), m["stone"])
p.box((0, -0.1, (CLEAR + top + 1.4) / 2), (inner * 2, 1.0, top + 1.4 - CLEAR), m["stone"])
# The frame round the opening, proud of the face, and its lintel.
for s in (-1, 1):
    p.box((s * (HALF + 0.3), 0.5, CLEAR / 2), (0.6, 0.25, CLEAR), m["coping"])
p.box((0, 0.5, CLEAR + 0.4), (HALF * 2 + 1.2, 0.25, 0.8), m["coping"])
# A plain panel over the lintel (no words: the station's names are the boards' job), sunk a little.
p.box((0, 0.42, CLEAR + 1.45), (4.0, 0.1, 0.9), m["dark"])
# The coping along the face's top, overhanging both sides.
p.box((0, -0.1, top + 1.4 + 0.12), (face_w * 2 + 0.3, 1.3, 0.24), m["coping"])
# Buttresses at the ends, battered back into the bank.
for s in (-1, 1):
    p.prism((s * (face_w - 0.4), 0.55, -0.6, 0.8, 0.6), (s * (face_w - 0.4), 0.3, top + 1.3, 0.8, 0.1), m["stone"])
# Two lamps beside the opening, on the piers.
for s in (-1, 1):
    p.box((s * (HALF + 1.2), 0.5, 3.4), (0.3, 0.2, 0.4), m["steel"])
    p.box((s * (HALF + 1.2), 0.61, 3.38), (0.2, 0.03, 0.26), m["lamp"])
# What lies behind the face, over the stand-in's solids: the slab over the roof and a block each side.
p.box((0, -(z1 + 0.6) / 2 - 0.0, top + 0.25), (out * 2, z1 - 0.6, 0.5), m["concrete"], faces={"top": m["grime"]})
for s in (-1, 1):
    p.box((s * (inner + out) / 2, -(z1 + 0.6) / 2, (top - 0.5) / 2), (out - inner, z1 - 0.6, top + 0.5), m["concrete"])
# Soot inside the mouth: the roof's underside and the walls' tops for the first 6 m.
p.box((0, -3.0, CLEAR - EPS), (HALF * 2 - 0.02, 6.0, 0.004), m["soot"])
for s in (-1, 1):
    p.box((s * (HALF - EPS), -3.0, CLEAR - 0.6), (0.004, 6.0, 1.2), m["soot"])
rec = oc.export("tunnel_portal", [p], notes="The metro portal's headwall: origin at the portal on the rail's floor, box into -Y; a stone face with a frame, coping, a blank panel, buttresses, two glowing lamps (role lamp), and the slab and side blocks over core/lines.gd's stand-in solids. Not solid.")
oc.preview("tunnel_portal", rec["size_m"], shots=(("front", 160, 15), ("back", 340, 25)), middle=(0, -4, 3))
