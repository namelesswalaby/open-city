"""Things for car parks: a ticket machine, a trolley bay, and a shopping trolley.

Run with:  python art/build.py car_park
Writes mods/base/models/<name>.glb and art/data/<name>.json for each.

The machine and the bay stand still and are drawn in batches (mods/base/street/); the
trolley is a loose thing (mods/base/props/shopping_trolley.json) that can be shoved about.
The front of each is -Y here, +Z in the game: you read the machine's screen from the front,
trolleys go into the bay from the front, and you push the trolley from behind it (+Y).

Roles: "machine" (the ticket machine's body; the game tints it), "dark" (screen, slots),
"label" (pale plates), "sign" (the P plate, the bay's name band; tinted), "metal" (posts,
rails), "glass" (the bay's roof; see-through in the game), "wire" (the trolley's basket),
"handle" (its bar; the prop's colour), "wheel".
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def start():
    oc.reset()
    return {
        "machine": oc.mat("machine", "#d9a521", rough=0.6),
        "dark": oc.mat("dark", "#191b1d"),
        "label": oc.mat("label", "#e4e0d2"),
        "sign": oc.mat("sign", "#27508c", rough=0.6),
        "metal": oc.mat("metal", "#3b3d40", rough=0.6),
        "glass": oc.mat("glass", "#8fb4c8", rough=0.2),
        "wire": oc.mat("wire", "#a9adb0", rough=0.4),
        "handle": oc.mat("handle", "#b3352b", rough=0.6),
        "wheel": oc.mat("wheel", "#232427"),
    }


def done(name, part, notes):
    record = oc.export(name, [part], notes=notes)
    oc.preview(name, record["size_m"])


# --- Ticket machine: a box on a plinth with a screen, a slot and a tray, and a P plate on top. ---
m = start()
p = oc.Part("ticket_machine")
p.prism((0, 0, -0.15, 0.50, 0.40), (0, 0, 0.10, 0.50, 0.40), m["metal"])                      # plinth, sunk a little for slopes
p.box((0, 0, 0.85), (0.46, 0.34, 1.50), m["machine"])
p.box((0, -0.175, 1.28), (0.28, 0.02, 0.20), m["dark"])                                       # screen
p.box((0, -0.175, 0.98), (0.20, 0.02, 0.07), m["label"])                                      # where the coins go
p.box((0, -0.175, 0.62), (0.24, 0.02, 0.14), m["dark"])                                       # where the ticket drops
p.box((0, 0, 1.68), (0.06, 0.06, 0.16), m["metal"])
p.box((0, 0, 1.96), (0.44, 0.05, 0.40), m["sign"])                                            # the plate
p.box((0, -0.03, 1.96), (0.20, 0.01, 0.26), m["label"])
done("ticket_machine", p, "Ticket machine, 2.16 m to the top of its plate. Screen, slot and tray on the front.")

# --- Trolley bay: four posts, a clear roof, a rail down each side and across the back, a name band over the way in. ---
m = start()
p = oc.Part("trolley_bay")
for x in (-1.25, 1.25):
    for y in (-2.40, 2.40):
        p.prism((x, y, -0.2, 0.08, 0.08), (x, y, 2.2, 0.08, 0.08), m["metal"])
    p.box((x, 0, 0.70), (0.05, 4.80, 0.06), m["metal"])                                       # side rail
p.box((0, 2.40, 0.70), (2.50, 0.05, 0.06), m["metal"])                                        # back rail
p.box((0, 0, 2.25), (2.80, 5.20, 0.08), m["glass"])                                           # roof
p.box((0, -2.56, 2.05), (1.60, 0.05, 0.30), m["sign"])
done("trolley_bay", p, "Trolley bay, 2.8 m wide, 5.2 m deep, 2.3 m tall, open at the front. 'glass' is see-through in the game.")

# --- Shopping trolley: a basket on a frame with four wheels and a bar to push. ---
m = start()
p = oc.Part("shopping_trolley")
p.box((0, 0, 0.52), (0.50, 0.86, 0.03), m["wire"])                                            # basket floor
for x in (-0.25, 0.25):
    p.box((x, 0, 0.74), (0.02, 0.86, 0.42), m["wire"])
p.box((0, -0.43, 0.74), (0.50, 0.02, 0.42), m["wire"])
p.box((0, 0.43, 0.74), (0.50, 0.02, 0.42), m["wire"])
p.box((0, 0.02, 0.17), (0.42, 0.78, 0.04), m["metal"])                                        # the frame underneath
for x in (-0.20, 0.20):
    p.box((x, 0.38, 0.35), (0.03, 0.03, 0.34), m["metal"])                                    # up to the basket, at the back
    for y in (-0.36, 0.36):
        p.box((x, y, 0.07), (0.04, 0.12, 0.12), m["wheel"])
p.box((0, 0.50, 1.00), (0.56, 0.04, 0.04), m["handle"])
for x in (-0.25, 0.25):
    p.box((x, 0.47, 0.97), (0.02, 0.08, 0.06), m["metal"])
done("shopping_trolley", p, "Shopping trolley, 0.56 m wide, 1.0 m long, 1.02 m high. You push it from behind (+Y here).")
