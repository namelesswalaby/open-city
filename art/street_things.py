"""Things that stand on pavements: a bench, a litter bin, a hydrant, a post box, a road sign
and a bus shelter.

Run with:  python art/build.py street_things
Writes mods/base/models/<name>.glb and art/data/<name>.json for each.

Like the trees and lamp posts (street.py) these are drawn in batches, hundreds at a time,
so each is one part and about a hundred triangles or fewer. The front of each (-Y here,
+Z in the game) is the side you use it from: you sit on the bench facing front, the post
box's slot is on its front, the shelter is open at the front, the sign reads from the front.
The game decides which way that faces on the street (see mods/base/street/*.json).

Roles: "wood", "metal" (dark frames, posts), "bin" (the bin's body; the game may tint it),
"band" (a lighter band), "dark" (openings, slots), "hydrant", "box" (the post box's body),
"label" (pale plates), "sign" (the sign's face and the shelter's name band; the game tints
it per sign), "glass" (the shelter's panes; the game makes it see-through).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def start():
    oc.reset()
    return {
        "wood": oc.mat("wood", "#8a6a45"),
        "metal": oc.mat("metal", "#3b3d40", rough=0.6),
        "bin": oc.mat("bin", "#2f5a41", rough=0.7),
        "band": oc.mat("band", "#c9c4b0", rough=0.7),
        "dark": oc.mat("dark", "#191b1d"),
        "hydrant": oc.mat("hydrant", "#b3352b", rough=0.6),
        "box": oc.mat("box", "#27508c", rough=0.6),
        "label": oc.mat("label", "#e4e0d2"),
        "sign": oc.mat("sign", "#b3352b", rough=0.6),
        "glass": oc.mat("glass", "#8fb4c8", rough=0.2),
    }


def done(name, part, notes, size=None):
    record = oc.export(name, [part], notes=notes)
    oc.preview(name, size or record["size_m"])


# --- A bench: two planks to sit on, two behind your back, a dark frame at each end. ---
m = start()
p = oc.Part("bench")
for x in (-0.74, 0.74):
    p.box((x, 0.02, 0.21), (0.07, 0.50, 0.42), m["metal"])                                  # the end frame under the seat
    p.prism((x, 0.24, 0.42, 0.07, 0.09), (x, 0.33, 0.88, 0.07, 0.06), m["metal"])            # and up behind the back, leaning
p.box((0, -0.10, 0.445), (1.7, 0.21, 0.05), m["wood"])                                       # seat, front plank
p.box((0, 0.13, 0.445), (1.7, 0.21, 0.05), m["wood"])                                        # seat, back plank
p.prism((0, 0.235, 0.54, 1.7, 0.04), (0, 0.262, 0.67, 1.7, 0.04), m["wood"])                 # back, lower plank
p.prism((0, 0.276, 0.73, 1.7, 0.04), (0, 0.303, 0.86, 0.04 + 1.66, 0.04), m["wood"])         # back, upper plank
done("bench", p, "Street bench, 1.7 m wide. You sit facing the front. One part.")

# --- A litter bin: a six-sided drum, a pale band, a dark hole in the top. ---
m = start()
p = oc.Part("bin")
p.lathe((0, 0), [(-0.15, 0.21), (0.06, 0.21), (0.70, 0.26), (0.82, 0.26), (0.82, 0.29), (0.88, 0.29), (0.88, 0.20), (0.80, 0.0)], 6,
        [m["bin"], m["bin"], m["band"], m["metal"], m["metal"], m["metal"], m["dark"]])   # no turn: a turn folded the flat rings (item 299)
done("bin", p, "Litter bin, 0.9 m. Six sides, a pale band under a dark rim, open top. The 'bin' role can be tinted.")

# --- A hydrant: a short fat post with a domed cap and three outlets. ---
m = start()
p = oc.Part("hydrant")
p.lathe((0, 0), [(-0.15, 0.17), (0.07, 0.17), (0.07, 0.115), (0.50, 0.115), (0.50, 0.15), (0.57, 0.15), (0.68, 0.08), (0.74, 0.0)], 5,
        m["hydrant"], turn=18)
p.box((0.15, 0, 0.36), (0.10, 0.10, 0.10), m["hydrant"])                                     # an outlet either side
p.box((-0.15, 0, 0.36), (0.10, 0.10, 0.10), m["hydrant"])
p.box((0, -0.15, 0.33), (0.14, 0.10, 0.14), m["band"])                                        # the big one at the front, capped pale
done("hydrant", p, "Hydrant, 0.74 m. Five sides, two small outlets and a capped one at the front.")

# --- A post box: a box on a plinth with a sloped top, a slot and a notice plate. ---
m = start()
p = oc.Part("post_box")
p.prism((0, 0, -0.15, 0.44, 0.40), (0, 0, 0.12, 0.44, 0.40), m["metal"])                     # plinth, sunk a little for slopes
p.prism((0, 0, 0.12, 0.52, 0.46), (0, 0, 1.08, 0.52, 0.46), m["box"])
p.prism((0, 0, 1.08, 0.56, 0.50), (0, 0.06, 1.24, 0.56, 0.24), m["box"])                     # the top, sloping back from the front
p.box((0, -0.235, 0.93), (0.32, 0.02, 0.05), m["dark"])                                       # the slot
p.box((0, -0.235, 0.62), (0.26, 0.02, 0.20), m["label"])                                      # the notice of collection times
done("post_box", p, "Post box, 1.24 m. The slot and notice are on the front.")

# --- A road sign: no parking. A pole and a round plate: a blue disc in a red ring, one red
# slash from top left to bottom right. (Item 237: until then it was an eight-sided plate with a
# pale bar, tinted at random; tinted red it read as no entry, which is not what it meant.) The
# face is never tinted: a sign's colours are its meaning. Never the red disc with a white bar. ---
def ring_face(part, cz, y, r_in, r_out, material, sides=16, back=False):
    """A flat ring (r_in > 0) or disc (r_in = 0) in the X-Z plane at depth y, facing -Y
    (a disc faces +Y instead with back=True)."""
    import math
    out = [part._v(math.cos(math.tau * i / sides) * r_out, y, cz + math.sin(math.tau * i / sides) * r_out) for i in range(sides)]
    slot = part._slot(material)
    if r_in <= 0:
        f = part.bm.faces.new(out[::-1] if back else out)   # counter-clockwise seen from -Y: faces the front
        f.material_index = slot
        return out
    inn = [part._v(math.cos(math.tau * i / sides) * r_in, y, cz + math.sin(math.tau * i / sides) * r_in) for i in range(sides)]
    for i in range(sides):
        j = (i + 1) % sides
        f = part.bm.faces.new((out[i], out[j], inn[j], inn[i]))
        f.material_index = slot
    return out


m = start()
red = oc.mat("sign_red", "#b3262a", rough=0.6)
blue = oc.mat("sign_blue", "#1f4f9c", rough=0.6)
p = oc.Part("sign")
p.lathe((0, 0), [(-0.2, 0.045), (2.2, 0.045)], 4, m["metal"], turn=45)
CZ, R, RING, PY = 2.32, 0.30, 0.055, -0.05                                                   # the plate's centre, radius, the ring's width, its front
front = ring_face(p, CZ, PY, R - RING, R, red)                                                # the red ring
ring_face(p, CZ, PY, 0.0, R - RING + 0.002, blue)                                             # the blue disc inside it
back_ring = ring_face(p, CZ, PY + 0.02, 0.0, R, m["metal"], back=True)                        # the plate's back, grey
for i in range(16):                                                                           # the plate's rim
    j = (i + 1) % 16
    f = p.bm.faces.new((front[j], front[i], back_ring[i], back_ring[j]))
    f.material_index = p._slot(m["metal"])
s = 2 ** -0.5                                                                                 # the slash, across the disc at 45 degrees, just proud of it:
L, W = (R - RING) * 2 + 0.01, 0.06                                                            # from the viewer's top left (-X, up) to bottom right
dx, dz = s * L / 2, -s * L / 2
nx, nz = s * W / 2, s * W / 2
sy = PY - 0.006
quad = [p._v(dx - nx, sy, CZ + dz - nz), p._v(dx + nx, sy, CZ + dz + nz),
        p._v(-dx + nx, sy, CZ - dz + nz), p._v(-dx - nx, sy, CZ - dz - nz)]                   # wound to face the front
f = p.bm.faces.new(quad)
f.material_index = p._slot(red)
done("sign", p, "Road sign, 2.6 m: no parking (a blue disc in a red ring, one red slash). The plate reads from the front; its colours are its meaning and are never tinted.")

# --- A bus shelter: four posts, a roof, glass behind and at one end, a plank to sit on. ---
m = start()
p = oc.Part("bus_shelter")
for x in (-1.55, 1.55):
    for y in (-0.48, 0.48):
        p.prism((x, y, -0.2, 0.08, 0.08), (x, y, 2.3, 0.08, 0.08), m["metal"])
p.prism((0, 0.05, 2.30, 3.5, 1.5), (0, 0.05, 2.42, 3.4, 1.4), m["metal"])                    # roof
p.box((0, -0.68, 2.22), (1.3, 0.05, 0.22), m["sign"])                                         # the stop's name band, hung from the front edge
p.box((0, 0.48, 1.22), (3.02, 0.03, 1.90), m["glass"])                                        # back pane
p.box((-1.55, 0, 1.22), (0.03, 0.88, 1.90), m["glass"])                                       # end pane (the end buses come from is left open)
p.box((0.2, 0.26, 0.50), (2.3, 0.30, 0.05), m["wood"])                                        # the plank to sit on
p.box((-0.75, 0.26, 0.24), (0.06, 0.24, 0.48), m["metal"])
p.box((1.15, 0.26, 0.24), (0.06, 0.24, 0.48), m["metal"])
done("bus_shelter", p, "Bus shelter, 3.5 m wide, 2.4 m tall, open at the front. 'glass' is see-through in the game; 'sign' is the name band.")
