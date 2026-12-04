"""A traffic light: a post with one head of three lamps, red over amber over green.

Run with:  python art/build.py traffic_light
Writes mods/base/models/traffic_light.glb and art/data/traffic_light.json.

One part. It stands on the pavement beside a stop line; its front (-Y here, +Z in the
game) faces the traffic it is for. Zero is the foot of the post.

Sizes are over life (a head 0.46 m wide and 1.3 m tall, lamps 0.3 m across) so the three
lamps are still three lamps from across a junction when the picture is cut to 240 lines.

Roles: "metal" (the post and bracket), "dark" (the head, its back plate and the hoods),
"lamp_red", "lamp_amber", "lamp_green" (the three lenses: the game lights one at a time).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

oc.reset()

metal = oc.mat("metal", "#3b3d40", rough=0.6)
dark = oc.mat("dark", "#191b1d")
lamps = [oc.mat("lamp_red", "#5a1712", rough=0.3), oc.mat("lamp_amber", "#5a4310", rough=0.3), oc.mat("lamp_green", "#123f20", rough=0.3)]

p = oc.Part("traffic_light")

POST_TOP = 3.05
HEAD_LOW, HEAD_HIGH = 2.55, 3.85                                     # the head hangs in front of the top of the post

p.lathe((0, 0), [(0.0, 0.13), (0.22, 0.13), (0.30, 0.075), (POST_TOP, 0.065)], 6, metal)            # a foot, then the post
p.box((0, -0.11, 3.2), (0.46, 0.20, HEAD_HIGH - HEAD_LOW), dark)                                    # the head
p.box((0, 0.0, 3.2), (0.62, 0.03, HEAD_HIGH - HEAD_LOW + 0.16), dark)                               # a back plate, wider than the head: the lamps read against it
for i, lamp in enumerate(lamps):
    z = HEAD_HIGH - 0.24 - i * 0.41
    p.box((0, -0.215, z), (0.30, 0.03, 0.30), lamp)                                                 # the lens
    p.prism((0, -0.29, z + 0.16, 0.34, 0.16), (0, -0.25, z + 0.20, 0.34, 0.10), dark)               # a hood over it

record = oc.export("traffic_light", [p], notes="Traffic light, 3.9 m. One head of three lamps facing the front (-Y here, +Z in the game). Zero is the foot of the post.")
oc.preview("traffic_light", record["size_m"], shots=(("front", 25, 10), ("back", 205, 12)))
