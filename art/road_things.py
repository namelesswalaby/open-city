"""What stands along the new roads ("ways"): a steel crash barrier, a concrete median
barrier, a concrete parapet for decks, a white marker post for country roads, and a tall
twin-armed lamp for a motorway's median.

Run with:  python art/build.py road_things
Writes mods/base/models/<name>.glb and art/data/<name>.json for each.

Which road wears which, and how far apart, is mods/base/ways/ways_look.json; each piece
is also a street thing (mods/base/street/<name>.json), so it has a body you hit.

Like the street things these are drawn hundreds at a time, so each is one part and a few
dozen triangles. The pieces that run in a line (the barriers, the parapet) are exactly
LENGTH metres long along X, centred on the origin, so that set every LENGTH metres they
meet end to end with no gap. Their front (-Y here, +Z in the game) faces the traffic.

Roles: "steel" (galvanised rails and posts), "concrete", "dark" (a post's shadowed face,
the gap under a rail), "white" (a marker post), "reflector" (its amber or red band; the
game may make it glow at night), "metal" (lamp poles), "lamp" (the lens, as street.py).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

LENGTH = 4.0       # a barrier or parapet piece, end to end (ways_look.json's "every" for them)


def start():
    oc.reset()
    return {
        "steel": oc.mat("steel", "#9ea3a6", rough=0.45),
        "concrete": oc.mat("concrete", "#b1aea4", rough=0.95),
        "dark": oc.mat("dark", "#3a3c3e"),
        "white": oc.mat("white", "#e8e6df", rough=0.7),
        "reflector": oc.mat("reflector", "#e39a2b", rough=0.3),
        "metal": oc.mat("metal", "#5a5e62", rough=0.6),
        "lamp": oc.mat("lamp", "#f2ead2", rough=0.3),
    }


def done(name, part, notes, size=None):
    record = oc.export(name, [part], notes=notes)
    oc.preview(name, size or record["size_m"])


# --- A crash barrier: a steel rail at bumper height on posts every 2 m. ---
# The rail is drawn as a deep box with a darker groove along its middle, which reads as the
# real rail's W-shaped fold at the game's distance. Posts stand behind it (+Y), on a spacer.
m = start()
p = oc.Part("crash_barrier")
h = LENGTH / 2
p.box((0, 0.0, 0.62), (LENGTH, 0.10, 0.12), m["steel"])                                   # the rail's upper fold
p.box((0, 0.0, 0.48), (LENGTH, 0.10, 0.12), m["steel"])                                   # its lower fold
p.box((0, 0.02, 0.55), (LENGTH, 0.08, 0.04), m["dark"])                                   # the groove between them
for x in (-h + 1.0, h - 1.0):
    p.box((x, 0.16, 0.36), (0.14, 0.12, 0.74), m["steel"])                                # the post, sunk 0.02
    p.box((x, 0.08, 0.55), (0.10, 0.08, 0.20), m["dark"])                                 # the spacer block holding the rail off it
done("crash_barrier", p, "Steel crash barrier, 4 m piece, rail 0.42-0.68 m high, posts every 2 m behind it (+Y). Ends meet the next piece with no gap. One part.")

# --- A median barrier: the concrete wall between a motorway's two directions. ---
# The usual safety profile: a steep lower step, then a slope in to a narrow top. Both faces
# the same, as traffic passes on both sides.
m = start()
p = oc.Part("median_barrier")
p.prism((0, 0, -0.05, LENGTH, 0.60), (0, 0, 0.08, LENGTH, 0.60), m["concrete"])          # the foot, sunk a little for slopes
p.prism((0, 0, 0.08, LENGTH, 0.60), (0, 0, 0.26, LENGTH, 0.42), m["concrete"])           # the steep step
p.prism((0, 0, 0.26, LENGTH, 0.42), (0, 0, 0.82, LENGTH, 0.17), m["concrete"])           # the slope in to the top
# (No dark joint line at a piece's end: it stood proud of the sloped faces and read as a
# notch every 4 m, Windows 49. The pieces meet flush, so the run reads as one wall.)
done("median_barrier", p, "Concrete median barrier, 4 m piece, 0.82 m high, 0.6 m wide at the foot. Same both faces. One part.")

# --- A deck parapet: a solid concrete upstand with a steel rail on top, for bridges and
# raised ramps, where a car must not go over the edge. The road side is the front (-Y). ---
m = start()
p = oc.Part("parapet")
p.prism((0, 0.02, -0.05, LENGTH, 0.40), (0, 0.02, 0.18, LENGTH, 0.40), m["concrete"])     # the foot on the deck's edge
p.prism((0, 0.02, 0.18, LENGTH, 0.40), (0, 0.06, 0.80, LENGTH, 0.26), m["concrete"])      # the wall, leaning back from the road
p.box((0, 0.06, 0.82), (LENGTH, 0.30, 0.04), m["concrete"])                               # its coping
for x in (-h + 0.5, -h + 2.5):
    p.box((x, 0.08, 0.98), (0.08, 0.08, 0.30), m["steel"])                                # rail posts
p.box((0, 0.08, 1.14), (LENGTH, 0.10, 0.06), m["steel"])                                  # the top rail, at 1.14 m
# (No dark joint line: it stood out of the leaning wall and read as a notch every 4 m, Windows 49.)
done("parapet", p, "Bridge parapet, 4 m piece: concrete upstand 0.84 m with a steel rail at 1.14 m. Road side is the front (-Y). One part.")

# --- A marker post: the white post that shows where a country road's edge is at night. ---
# A band near the top is the reflector: it faces both ways along the road (front and back),
# so the game turns the post with its front across the road (turn 90 in the look file).
m = start()
p = oc.Part("marker_post")
p.prism((0, 0, -0.15, 0.14, 0.10), (0, 0, 0.82, 0.12, 0.09), m["white"])                  # the post, a little tapered
p.prism((0, 0, 0.82, 0.12, 0.09), (0, 0, 1.00, 0.10, 0.08), m["white"])                   # its sloped top
p.box((0, 0, 0.88), (0.125, 0.095, 0.10), m["dark"])                                      # a black band round it
p.box((0, 0, 0.88), (0.06, 0.098, 0.07), m["reflector"])                                  # the reflector in the band, seen front and back
done("marker_post", p, "Country road marker post, 1.0 m, white with a black band and an amber reflector seen from front and back. One part.", size=[0.6, 0.6, 1.0])

# --- A motorway lamp: a tall pole in the median with an arm over each carriageway. ---
# The arms reach along X (the model's left and right), so the game stands it with X across
# the road. Each head has a 'lamp' bowl; the game hangs a light under each (see notes).
m = start()
p = oc.Part("lamp_twin")
p.prism((0, 0, -0.3, 0.50, 0.50), (0, 0, 0.6, 0.40, 0.40), m["metal"])                    # base, sunk for slopes
p.lathe((0, 0), [(0.6, 0.14), (11.0, 0.09)], 6, m["metal"])                               # the pole
for side in (-1, 1):
    p.prism((side * 0.05, 0, 10.7, 0.16, 0.14), (side * 2.4, 0, 11.4, 0.12, 0.11), m["metal"])     # the arm, rising as it reaches out
    p.prism((side * 2.9, 0, 11.35, 1.10, 0.40), (side * 2.9, 0, 11.50, 0.95, 0.32), m["metal"])    # the head's cover...
    p.prism((side * 2.9, 0, 11.20, 0.85, 0.28), (side * 2.9, 0, 11.35, 1.05, 0.38), m["lamp"])     # ...and its lens bowl
done("lamp_twin", p, "Motorway median lamp, 11.5 m, two arms reaching 2.9 m to either side (along X). Lights hang under each head, at (+-2.9, 11.15, 0) in the game.")
