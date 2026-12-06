"""Two motorbikes: a road motorcycle and a dirt bike.

Run with:  python art/build.py bikes
Writes mods/base/models/motorcycle.glb and dirtbike.glb, and their records in art/data/.

Original designs, the plainest shapes the two kinds have. The motorcycle is low and
long with a round tank, a wide seat and two silencers; the dirt bike is tall and thin,
with long forks, a high front mudguard, knobbly tyres and a flat seat.

Parts (the same names in both):
  chassis   frame, engine, tank, seat, rear mudguard, silencer, lamps
  fork      the forks, the front mudguard and the handlebars. Zero at the steering head;
            modelled upright and then leaned back, so its own up axis is the line it
            turns about (the game turns it with the steering)
  wheel_f, wheel_r   zero on the axle

Roles: "paint" (tank and mudguards; the game tints it), "metal" (frame, forks, engine),
"chrome" (silencers, handlebars), "seat", "dark" (grips, the engine's fins), "tyre", "hub",
"headlight", "taillight".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

RAKE = -26.0      # degrees the forks lean back


def build(name, d, notes):
    oc.reset()
    paint = oc.mat("paint", d["paint"], rough=0.4)
    metal = oc.mat("metal", "#3a3d42", rough=0.6)
    chrome = oc.mat("chrome", "#c9ccd0", rough=0.25)
    seat = oc.mat("seat", "#1d1d20", rough=0.8)
    dark = oc.mat("dark", "#101113", rough=0.8)
    tyre = oc.mat("tyre", "#141414")
    hub = oc.mat("hub", "#8d9197", rough=0.4)
    headlight = oc.mat("headlight", "#e8e2c8", rough=0.3)
    taillight = oc.mat("taillight", "#8f1410", rough=0.3)

    rf, rr = d["front_radius"], d["rear_radius"]
    yf, yr = d["front_y"], d["rear_y"]          # the axles (the front is towards -Y)
    head = d["head"]                            # the steering head: (y, z)
    st = d["seat_top"]
    parts = []

    chassis = oc.Part("chassis", (0, 0, 0))
    parts.append(chassis)
    # The frame: head to under the seat, down to the engine, back to the rear axle.
    chassis.beam((0, head[0] + 0.04, head[1] - 0.06), (0, 0.10, st - 0.14), 0.07, 0.07, metal)
    chassis.beam((0, head[0] + 0.06, head[1] - 0.12), (0, -0.22, d["engine_z"] - 0.10), 0.06, 0.06, metal)
    chassis.beam((0, 0.10, st - 0.14), (0, yr - 0.30, st - 0.10), 0.07, 0.06, metal)
    for side in (1, -1):
        chassis.beam((side * 0.09, 0.08, d["engine_z"] - 0.06), (side * 0.09, yr, rr), 0.04, 0.06, metal)       # the swinging arm
        chassis.beam((side * 0.10, yr - 0.16, st - 0.14), (side * 0.10, yr - 0.02, rr + 0.04), 0.03, 0.03, chrome)   # a rear spring
        chassis.box((side * 0.17, 0.10, d["peg_z"]), (0.14, 0.05, 0.03), dark)                                  # a foot peg
    # The engine: a block with fins, and the cases under it.
    chassis.box((0, -0.10, d["engine_z"] + 0.06), (0.26, 0.30, 0.24), dark)
    chassis.box((0, -0.02, d["engine_z"] - 0.12), (0.30, 0.44, 0.16), metal)
    # Tank, seat, rear mudguard.
    chassis.loft((head[0] + 0.12, st - 0.10, st + d["tank_rise"], 0.11), (-0.08, st - 0.12, st + d["tank_rise"] + 0.03, d["tank_half"]), paint)
    chassis.loft((-0.08, st - 0.12, st + d["tank_rise"] + 0.03, d["tank_half"]), (0.12, st - 0.12, st + 0.02, 0.12), paint)
    chassis.loft((0.10, st - 0.10, st, d["seat_half"]), (yr - 0.12, st - 0.08, st + d["seat_rise"], d["seat_half"] - 0.02), seat)
    chassis.loft((yr - 0.14, st - 0.10, st - 0.04 + d["seat_rise"], 0.09), (yr + d["tail"], st + d["seat_rise"] - 0.02, st + d["seat_rise"] + 0.02, 0.08), paint)
    chassis.box((0, yr + d["tail"] + 0.01, st + d["seat_rise"]), (0.10, 0.03, 0.05), taillight)
    # Silencers.
    for side in d["silencers"]:
        chassis.beam((side * 0.13, -0.05, d["engine_z"] - 0.14), (side * 0.16, 0.40, d["pipe_z"]), 0.04, 0.04, chrome)
        chassis.beam((side * 0.16, 0.40, d["pipe_z"]), (side * 0.17, yr + 0.18, d["pipe_z"] + d["pipe_rise"]), 0.09, 0.09, chrome, 0.10, 0.10)

    # The forks, as they are before they are leaned back: upright under the steering head.
    drop = (head[1] - rf) / 0.899            # how long an upright fork must be to reach the axle once leaned 26 degrees
    fork = oc.Part("fork", (0, head[0], head[1]), chassis, lean=RAKE)
    parts.append(fork)
    for side in (1, -1):
        fork.beam((side * 0.09, head[0], head[1] + 0.10), (side * 0.09, head[0], head[1] - drop), 0.04, 0.04, metal)
    fork.box((0, head[0], head[1] + 0.02), (0.24, 0.06, 0.04), metal)                                          # the yoke
    fork.beam((-d["bar_half"], head[0] + 0.03, head[1] + d["bar_rise"]), (d["bar_half"], head[0] + 0.03, head[1] + d["bar_rise"]), 0.03, 0.03, chrome)
    for side in (1, -1):
        fork.beam((side * 0.09, head[0], head[1] + 0.08), (side * 0.12, head[0] + 0.03, head[1] + d["bar_rise"]), 0.03, 0.03, chrome)
        fork.box((side * (d["bar_half"] - 0.05), head[0] + 0.03, head[1] + d["bar_rise"]), (0.11, 0.045, 0.045), dark)      # a grip
    fork.box((0, head[0] - 0.09, head[1] - 0.02), (0.15, 0.08, 0.15), headlight if d["lamp"] else paint, faces=None if d["lamp"] else {"front": headlight})
    fork.box((0, head[0] - 0.02, head[1] - drop + d["guard_up"]), (0.13, d["guard_len"], 0.03), paint)                   # the front mudguard

    wheel_f = oc.Part("wheel_f", (0, yf, rf), chassis)
    wheel_f.wheel((0, yf, rf), rf, d["front_width"], tyre, hub, sides=12, hub_radius=rf * 0.72)
    wheel_r = oc.Part("wheel_r", (0, yr, rr), chassis)
    wheel_r.wheel((0, yr, rr), rr, d["rear_width"], tyre, hub, sides=12, hub_radius=rr * 0.68)
    parts += [wheel_f, wheel_r]

    record = oc.export(name, parts, notes=notes)
    oc.preview(name, record["size_m"], shots=(("front", 35, 14), ("back", 215, 14), ("side", 90, 4)), middle=(0, 0, 0.6))


build("motorcycle", {
    "paint": "#7a1f1f", "front_radius": 0.31, "rear_radius": 0.31, "front_width": 0.11, "rear_width": 0.15,
    "front_y": -0.76, "rear_y": 0.70, "head": (-0.44, 0.95), "seat_top": 0.78, "engine_z": 0.42, "peg_z": 0.32,
    "tank_rise": 0.16, "tank_half": 0.16, "seat_half": 0.15, "seat_rise": 0.03, "tail": 0.26,
    "silencers": (1, -1), "pipe_z": 0.30, "pipe_rise": 0.06, "bar_half": 0.36, "bar_rise": 0.14, "lamp": True, "guard_up": 0.36, "guard_len": 0.36,
}, "Road motorcycle. The fork (with the handlebars and front mudguard) is a part that turns about its own up axis; both wheels are parts.")

build("dirtbike", {
    "paint": "#d6a21c", "front_radius": 0.34, "rear_radius": 0.32, "front_width": 0.08, "rear_width": 0.11,
    "front_y": -0.80, "rear_y": 0.68, "head": (-0.44, 1.10), "seat_top": 0.92, "engine_z": 0.50, "peg_z": 0.40,
    "tank_rise": 0.10, "tank_half": 0.13, "seat_half": 0.11, "seat_rise": 0.02, "tail": 0.34,
    "silencers": (-1,), "pipe_z": 0.62, "pipe_rise": 0.14, "bar_half": 0.40, "bar_rise": 0.12, "lamp": False, "guard_up": 0.52, "guard_len": 0.52,
}, "Dirt bike: tall, thin, long forks, a high front mudguard. Same parts as the motorcycle.")
