"""Furniture for rooms: a chair, a table, a desk, a bed, a cell bunk, a hospital trolley, a
sofa, a row of lockers, shop shelving, a shop counter, a row of waiting-room seats, a crate,
a fridge, a stove, a filing cabinet and a toilet.

Run with:  python art/build.py furniture
Writes mods/base/models/<name>.glb and art/data/<name>.json for each.

Each is one part of 50 to 200 triangles: a room holds a dozen, a big shop forty. In the game
each is a loose thing (mods/base/props/<name>.json): it can be shoved, carried, welded and
thrown like any other, and its solid shape is one box round the whole model.

The front of each (-Y here, +Z in the game) is the side you use it from: you sit on the
chair, sofa and seats facing front; the desk's knee hole, the drawers of the cabinet, the
doors of the lockers and the fridge, and the oven door are at the front; the counter's front
is the customer's side; the bed's and bunk's head is at the back (+Y).

Roles: "wood", "dark_wood", "metal" (dark frames and legs), "steel" (pale metal), "paint"
(the body of the lockers, cabinet, seats and trolley frame: the game may tint it), "cloth"
and "cushion" (the sofa), "sheet", "pillow", "blanket", "dark" (slots, hobs, gaps), "white"
(the fridge, stove and toilet), "top" (the counter's top), "screen" (the till's face),
"goods_a", "goods_b", "goods_c" (what stands on the shelves).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def start():
    oc.reset()
    return {
        "wood": oc.mat("wood", "#8a6a45"),
        "dark_wood": oc.mat("dark_wood", "#5b4129"),
        "metal": oc.mat("metal", "#3f4246", rough=0.6),
        "steel": oc.mat("steel", "#b4b9bd", rough=0.5),
        "paint": oc.mat("paint", "#6d7f8e", rough=0.7),
        "cloth": oc.mat("cloth", "#74483a"),
        "cushion": oc.mat("cushion", "#8d5b49"),
        "sheet": oc.mat("sheet", "#e4e1d6"),
        "pillow": oc.mat("pillow", "#f1efe8"),
        "blanket": oc.mat("blanket", "#49617a"),
        "dark": oc.mat("dark", "#1b1d1f"),
        "white": oc.mat("white", "#e6e6e1", rough=0.5),
        "top": oc.mat("top", "#cfc9b8", rough=0.6),
        "screen": oc.mat("screen", "#2c4654", rough=0.3),
        "goods_a": oc.mat("goods_a", "#b5483a"),
        "goods_b": oc.mat("goods_b", "#d1b24a"),
        "goods_c": oc.mat("goods_c", "#3f6f96"),
    }


def done(name, part, notes, size=None):
    record = oc.export(name, [part], notes=notes)
    oc.preview(name, size or record["size_m"])


# --- A chair: four legs, the back two running up to carry two slats. ---
m = start()
p = oc.Part("chair")
for x in (-0.19, 0.19):
    p.box((x, -0.19, 0.215), (0.04, 0.04, 0.43), m["wood"])                                  # front legs
    p.prism((x, 0.19, 0.0, 0.04, 0.04), (x, 0.23, 0.90, 0.04, 0.04), m["wood"])               # back legs, leaning back as they rise
p.box((0, 0, 0.45), (0.44, 0.44, 0.04), m["dark_wood"])                                       # the seat
p.box((0, 0.218, 0.66), (0.36, 0.025, 0.09), m["dark_wood"])                                  # back slats
p.box((0, 0.228, 0.83), (0.36, 0.025, 0.11), m["dark_wood"])
done("chair", p, "Kitchen chair, 0.9 m. You sit facing the front. One part.")

# --- A table: a top on four legs with a rail under each edge. ---
m = start()
p = oc.Part("table")
for x in (-0.62, 0.62):
    for y in (-0.33, 0.33):
        p.box((x, y, 0.355), (0.06, 0.06, 0.71), m["dark_wood"])
    p.box((x, 0, 0.66), (0.03, 0.60, 0.10), m["dark_wood"])                                   # end rails
for y in (-0.33, 0.33):
    p.box((0, y, 0.66), (1.18, 0.03, 0.10), m["dark_wood"])                                   # long rails
p.box((0, 0, 0.735), (1.40, 0.80, 0.05), m["wood"])
done("table", p, "Table for four, 1.4 by 0.8 m, 0.76 m high. One part.")

# --- A desk: a top, a pedestal of three drawers on one side, a panel on the other, a board behind the knees. ---
m = start()
p = oc.Part("desk")
p.box((0, 0, 0.735), (1.50, 0.70, 0.04), m["wood"])
p.box((0.50, 0, 0.36), (0.42, 0.62, 0.71), m["dark_wood"])                                    # the pedestal (on the sitter's right: +X is the model's left, seen from the front)
for i, z in enumerate((0.13, 0.36, 0.59)):
    p.box((0.50, -0.315, z), (0.38, 0.02, 0.20), m["wood"])                                   # drawer fronts
    p.box((0.50, -0.332, z + 0.03), (0.12, 0.015, 0.025), m["metal"])                         # handles
p.box((-0.72, 0, 0.36), (0.04, 0.62, 0.71), m["dark_wood"])                                   # the other end
p.box((-0.21, 0.29, 0.45), (1.00, 0.03, 0.50), m["dark_wood"])                                # the board behind the knees
done("desk", p, "Office desk, 1.5 by 0.7 m. Drawers at the front, where you sit. One part.")

# --- A bed: a frame on short legs, a mattress, a pillow, a blanket over the foot, a headboard. ---
m = start()
p = oc.Part("bed")
for x in (-0.43, 0.43):
    for y in (-0.94, 0.94):
        p.box((x, y, 0.09), (0.06, 0.06, 0.18), m["dark_wood"])
p.box((0, 0, 0.23), (0.95, 2.00, 0.10), m["dark_wood"])                                       # the frame
p.prism((0, 0, 0.28, 0.91, 1.94), (0, 0, 0.44, 0.87, 1.90), m["sheet"])                       # the mattress
p.prism((0, 0.70, 0.44, 0.60, 0.36), (0, 0.70, 0.53, 0.52, 0.28), m["pillow"])
p.prism((0, -0.32, 0.435, 0.93, 1.30), (0, -0.32, 0.475, 0.89, 1.26), m["blanket"])           # the blanket, over the lower two thirds
p.box((0, 0.985, 0.50), (0.95, 0.04, 0.64), m["wood"])                                        # the headboard
done("bed", p, "Single bed, 0.95 by 2.0 m. Head at the back. One part.")

# --- A cell bunk: a steel slab on two frames, a thin mattress, a thin pillow. ---
m = start()
p = oc.Part("bunk")
for y in (-0.75, 0.75):
    p.box((0, y, 0.20), (0.66, 0.05, 0.40), m["metal"])                                       # a leg frame at each end
p.box((0, 0, 0.42), (0.72, 1.92, 0.04), m["steel"])                                           # the slab
p.prism((0, 0, 0.44, 0.68, 1.86), (0, 0, 0.52, 0.66, 1.84), m["sheet"])                       # the mattress
p.box((0, 0.74, 0.545), (0.44, 0.26, 0.05), m["blanket"])                                     # a folded blanket for a pillow
done("bunk", p, "Cell bunk, 0.72 by 1.92 m, 0.57 m high. Head at the back. One part.")

# --- A hospital trolley: a mattress on a painted frame with four wheels and a rail at the head. ---
m = start()
p = oc.Part("trolley")
for x in (-0.30, 0.30):
    for y in (-0.82, 0.82):
        p.box((x, y, 0.37), (0.04, 0.04, 0.58), m["steel"])                                   # legs
        p.box((x, y, 0.05), (0.05, 0.10, 0.10), m["dark"])                                    # wheels
    p.box((x, 0, 0.30), (0.03, 1.64, 0.03), m["steel"])                                       # a rail low down each side
p.box((0, 0, 0.68), (0.70, 1.95, 0.05), m["paint"])                                           # the deck
p.prism((0, 0, 0.705, 0.66, 1.88), (0, 0, 0.80, 0.63, 1.85), m["sheet"])
p.prism((0, 0.70, 0.80, 0.46, 0.30), (0, 0.70, 0.87, 0.40, 0.24), m["pillow"])
p.box((0, 0.985, 0.86), (0.70, 0.03, 0.30), m["steel"])                                       # the rail at the head
done("trolley", p, "Hospital trolley, 0.7 by 2.0 m, deck at 0.7 m. Head at the back. One part.")

# --- A sofa: a base, two arms, a back, two seat cushions and two back cushions. ---
m = start()
p = oc.Part("sofa")
for x in (-0.84, 0.84):
    for y in (-0.33, 0.33):
        p.box((x, y, 0.04), (0.07, 0.07, 0.08), m["dark_wood"])                               # feet
    p.prism((x, 0, 0.08, 0.20, 0.84), (x, 0, 0.62, 0.18, 0.80), m["cloth"])                   # arms
p.box((0, 0, 0.20), (1.50, 0.84, 0.24), m["cloth"])                                           # the base
p.prism((0, 0.33, 0.32, 1.50, 0.18), (0, 0.37, 0.84, 1.50, 0.14), m["cloth"])                 # the back
for x in (-0.37, 0.37):
    p.prism((x, -0.06, 0.32, 0.73, 0.62), (x, -0.06, 0.44, 0.70, 0.59), m["cushion"])         # seat cushions
    p.prism((x, 0.21, 0.44, 0.72, 0.12), (x, 0.26, 0.78, 0.68, 0.10), m["cushion"])           # back cushions, leaning
done("sofa", p, "Two-seat sofa, 1.9 m wide. You sit facing the front. One part.")

# --- Lockers: three tall doors in one body, each with a vent and a handle. ---
m = start()
p = oc.Part("locker")
p.box((0, 0, 0.04), (0.86, 0.46, 0.08), m["dark"])                                            # the plinth
p.box((0, 0.01, 0.99), (0.90, 0.48, 1.82), m["paint"])
for x in (-0.30, 0.0, 0.30):
    p.box((x, -0.238, 0.99), (0.275, 0.016, 1.74), m["paint"])                                # a door, proud of the body so the gaps show
    p.box((x, -0.248, 1.62), (0.16, 0.008, 0.07), m["dark"])                                  # its vent
    p.box((x + 0.09, -0.252, 1.02), (0.025, 0.016, 0.11), m["steel"])                         # its handle
done("locker", p, "Three lockers, 0.9 m wide, 1.9 m high. Doors at the front. The 'paint' role can be tinted. One part.")

# --- Shop shelving: two ends, a plinth, four shelves, and goods on every shelf. Open both sides. ---
m = start()
p = oc.Part("shelf")
for x in (-1.48, 1.48):
    p.box((x, 0, 0.90), (0.04, 0.50, 1.80), m["steel"])
p.box((0, 0, 0.07), (2.92, 0.46, 0.14), m["metal"])
goods = [m["goods_a"], m["goods_b"], m["goods_c"]]
for row, z in enumerate((0.50, 0.92, 1.34)):
    p.box((0, 0, z), (2.92, 0.48, 0.03), m["steel"])
for row, z in enumerate((0.14, 0.515, 0.935, 1.355)):                                         # what stands on the plinth and on each shelf
    spans = [(-1.40, -0.55), (-0.45, 0.40), (0.52, 1.40)] if row % 2 == 0 else [(-1.40, -0.20), (-0.08, 0.72), (0.84, 1.36)]
    for i, (a, b) in enumerate(spans):
        tall = (0.24, 0.30, 0.19)[(row + i) % 3]
        p.box(((a + b) / 2, 0, z + tall / 2), (b - a, 0.40, tall), goods[(row * 2 + i) % 3])
p.box((0, 0, 1.785), (2.92, 0.48, 0.03), m["steel"])                                          # the top
done("shelf", p, "Shop shelving, 3 m wide, 1.8 m high, stocked on four levels and open on both sides. One part.")

# --- A shop counter: a body on a plinth, a top that overhangs, and a till. ---
m = start()
p = oc.Part("counter")
p.box((0, 0.02, 0.05), (2.30, 0.58, 0.10), m["dark"])
p.box((0, 0, 0.50), (2.36, 0.64, 0.80), m["wood"])
p.box((0, -0.325, 0.50), (2.20, 0.015, 0.56), m["dark_wood"])                                 # a darker panel on the customer's side
p.box((0, 0, 0.925), (2.40, 0.70, 0.05), m["top"])
p.box((0.70, 0.05, 1.01), (0.34, 0.36, 0.12), m["metal"])                                     # the till
p.prism((0.70, 0.14, 1.07, 0.30, 0.10), (0.70, 0.19, 1.25, 0.30, 0.03), m["metal"], faces={"back": m["screen"]})      # its screen, facing whoever serves
done("counter", p, "Shop counter, 2.4 m wide, top at 0.95 m, with a till. The front is the customer's side. One part.")

# --- Waiting-room seats: three shells on a beam, a foot at each end. ---
m = start()
p = oc.Part("seats")
for x in (-0.72, 0.72):
    p.box((x, 0.02, 0.19), (0.05, 0.05, 0.36), m["metal"])
    p.box((x, 0.02, 0.015), (0.06, 0.52, 0.03), m["metal"])                                   # feet
p.box((0, 0.02, 0.37), (1.70, 0.07, 0.05), m["metal"])                                        # the beam
for x in (-0.58, 0.0, 0.58):
    p.prism((x, -0.02, 0.40, 0.50, 0.44), (x, -0.02, 0.45, 0.52, 0.46), m["paint"])           # a seat
    p.prism((x, 0.20, 0.45, 0.50, 0.05), (x, 0.27, 0.84, 0.46, 0.04), m["paint"])             # its back, leaning
done("seats", p, "Row of three waiting-room seats, 1.7 m wide. You sit facing the front. The 'paint' role can be tinted. One part.")

# --- A crate: a box of boards with a post at each corner and a band round the top and bottom. ---
m = start()
p = oc.Part("crate")
p.box((0, 0, 0.50), (0.94, 0.94, 0.94), m["wood"])
for x in (-0.47, 0.47):
    for y in (-0.47, 0.47):
        p.box((x, y, 0.50), (0.06, 0.06, 1.00), m["dark_wood"])
for z in (0.045, 0.955):
    p.box((0, 0, z), (0.97, 0.97, 0.09), m["dark_wood"])
done("crate", p, "Wooden crate, a 1 m cube. One part.", size=(1.9, 1.9, 1.9))

# --- A fridge: a tall white box, a small door over a big one, a handle on each. ---
m = start()
p = oc.Part("fridge")
p.box((0, 0.01, 0.04), (0.64, 0.60, 0.08), m["dark"])
p.box((0, 0.01, 0.93), (0.70, 0.66, 1.70), m["white"])
p.box((0, -0.33, 0.62), (0.67, 0.03, 1.04), m["white"])                                       # the big door
p.box((0, -0.33, 1.48), (0.67, 0.03, 0.56), m["white"])                                       # the small door above it
p.box((-0.27, -0.355, 0.95), (0.03, 0.03, 0.30), m["steel"])
p.box((-0.27, -0.355, 1.36), (0.03, 0.03, 0.22), m["steel"])
done("fridge", p, "Fridge, 0.7 m wide, 1.78 m high. Doors at the front. One part.")

# --- A stove: a white box, a dark oven door with a handle, four hobs, a back panel with knobs. ---
m = start()
p = oc.Part("stove")
p.box((0, 0, 0.44), (0.60, 0.60, 0.88), m["white"])
p.box((0, -0.305, 0.40), (0.50, 0.015, 0.46), m["dark"])                                      # the oven door's glass
p.box((0, -0.325, 0.68), (0.46, 0.025, 0.03), m["steel"])                                     # its handle
p.box((0, 0, 0.885), (0.60, 0.60, 0.012), m["steel"])                                         # the top
for x in (-0.14, 0.14):
    for y in (-0.15, 0.13):
        p.box((x, y, 0.897), (0.17, 0.17, 0.014), m["dark"])                                  # hobs
p.box((0, 0.28, 0.97), (0.60, 0.04, 0.16), m["white"])                                        # the back panel
for x in (-0.20, -0.07, 0.07, 0.20):
    p.box((x, 0.255, 0.98), (0.04, 0.015, 0.04), m["dark"])                                   # knobs
done("stove", p, "Stove, 0.6 m wide, hob at 0.9 m. Oven door at the front. One part.")

# --- A filing cabinet: a painted body, four drawer fronts, a handle on each. ---
m = start()
p = oc.Part("cabinet")
p.box((0, 0.01, 0.66), (0.47, 0.60, 1.32), m["paint"])
for z in (0.18, 0.50, 0.82, 1.14):
    p.box((0, -0.297, z), (0.43, 0.016, 0.28), m["paint"])
    p.box((0, -0.31, z + 0.05), (0.14, 0.014, 0.025), m["steel"])
    p.box((0, -0.306, z - 0.04), (0.10, 0.006, 0.05), m["top"])                               # a label
done("cabinet", p, "Filing cabinet, four drawers, 1.32 m high. Drawers at the front. The 'paint' role can be tinted. One part.")

# --- A toilet: a bowl that narrows to the floor, a seat ring, a cistern behind. ---
m = start()
p = oc.Part("toilet")
p.prism((0, -0.04, 0.0, 0.24, 0.34), (0, -0.06, 0.38, 0.38, 0.50), m["white"])                # the bowl
p.box((0, -0.06, 0.395), (0.40, 0.52, 0.03), m["white"])                                      # the seat
p.box((0, -0.09, 0.412), (0.24, 0.34, 0.006), m["dark"])                                      # the hole in it
p.box((0, 0.27, 0.56), (0.44, 0.17, 0.42), m["white"])                                        # the cistern
p.box((0, 0.27, 0.78), (0.46, 0.19, 0.03), m["white"])                                        # its lid
p.box((0.15, 0.175, 0.70), (0.06, 0.02, 0.02), m["steel"])                                    # the handle
done("toilet", p, "Toilet, 0.46 m wide, 0.8 m high. You sit facing the front. One part.")
