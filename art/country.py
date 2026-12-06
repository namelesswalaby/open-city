"""Things that stand along country roads and on the shore: a telegraph pole, a length of
post-and-rail fence, a field gate standing open, three rocks, a clump of reeds, a hedge, a
rowing boat pulled up, and a jetty.

Run with:  python art/build.py country
Writes mods/base/models/<name>.glb and art/data/<name>.json for each.

Like the pavement's things (street_things.py) these are drawn in batches, so each is one
part and about a hundred triangles or fewer. The game stands them from the files in
mods/base/street/ (see "roadside" and the "thing" scatter in core/city.gd).

The front of each is -Y here, +Z in the game. A fence and a gate run along X, and their
front is the road side. The jetty's zero is where it leaves the land, at the height of its
deck; it runs out along the front. The boat's bow is at the front.

Roles: "pole" (the telegraph pole), "metal", "cup" (insulators), "rail" (the fence),
"gate" (the gate's bars), "rock" (the game tints it), "reed" (tinted), "head" (the reeds'
seed heads), "leaf" (the hedge's bushes, tinted), "leaf_dark" (its core), "hull" (the boat's outside, tinted), "wood" (its inside, the jetty's deck),
"pile" (the jetty's legs).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc


def start():
    oc.reset()
    return {
        "pole": oc.mat("pole", "#4f3d2c"),
        "metal": oc.mat("metal", "#3b3d40", rough=0.6),
        "cup": oc.mat("cup", "#cfd3cf", rough=0.4),
        "rail": oc.mat("rail", "#6b5a44"),
        "gate": oc.mat("gate", "#8d9296", rough=0.5),
        "rock": oc.mat("rock", "#8a8a82"),
        "reed": oc.mat("reed", "#6f8a42"),
        "head": oc.mat("head", "#5a4230"),
        "hull": oc.mat("hull", "#27508c", rough=0.7),
        "wood": oc.mat("wood", "#8a6a45"),
        "pile": oc.mat("pile", "#4a3b2c"),
    }


def done(name, part, notes, shots=None):
    record = oc.export(name, [part], notes=notes)
    if shots:
        oc.preview(name, record["size_m"], shots=shots)
    else:
        oc.preview(name, record["size_m"])


# --- A telegraph pole: a tapering post, a cross-arm near the top, an insulator at each end. ---
m = start()
p = oc.Part("telegraph_pole")
p.lathe((0, 0), [(-0.4, 0.14), (7.6, 0.09)], 5, m["pole"], turn=0)
p.box((0, 0, 7.00), (1.60, 0.10, 0.12), m["pole"])                                            # the cross-arm, along X
for x in (-0.70, 0.70):
    p.box((x, 0, 7.13), (0.07, 0.07, 0.14), m["cup"])                                         # insulators: the wires leave from the top of each
p.beam((0.10, 0, 6.55), (0.52, 0, 6.96), 0.04, 0.04, m["metal"])                              # a brace under the arm, each side
p.beam((-0.10, 0, 6.55), (-0.52, 0, 6.96), 0.04, 0.04, m["metal"])
done("telegraph_pole", p, "Telegraph pole, 7.6 m. The cross-arm runs along X; wires leave from (-0.7, 7.2, 0) and (0.7, 7.2, 0).")

# --- Fence: 5 m of post and rail. Two posts, two rails that run the whole length. ---
m = start()
p = oc.Part("fence")
for x in (-1.25, 1.25):
    p.prism((x, 0, -0.35, 0.12, 0.12), (x, 0, 1.10, 0.12, 0.12), m["rail"])
for z in (0.45, 0.90):
    p.box((0, -0.07, z), (5.0, 0.04, 0.11), m["rail"])
done("fence", p, "Post-and-rail fence, 5 m long along X, 1.1 m tall. The rails are on the front of the posts.")

# --- Field gate, open: a 5 m length with a 3.8 m gateway. The gate is folded right back
#     against the fence beyond its hinge post, on the field side. ---
m = start()
p = oc.Part("field_gate")
for x in (-1.90, 1.90):
    p.prism((x, 0, -0.35, 0.18, 0.18), (x, 0, 1.30, 0.18, 0.18), m["rail"])                   # the gateposts
for z in (0.45, 0.90):
    p.box((-2.20, -0.07, z), (0.60, 0.04, 0.11), m["rail"])                                   # the fence's rails, up to each gatepost
    p.box((2.20, -0.07, z), (0.60, 0.04, 0.11), m["rail"])
for z in (0.22, 0.53, 0.84, 1.14):
    p.box((3.85, 0.26, z), (3.70, 0.04, 0.05), m["gate"])                                     # the gate's four bars
p.beam((2.02, 0.26, 0.22), (5.68, 0.26, 1.14), 0.04, 0.05, m["gate"])                         # and its brace
done("field_gate", p, "Field gate standing open. A 3.8 m gateway in the middle of 5 m of fence; the gate lies back along +X on the field side.")

# --- Rocks: lumps with five or six sides, each ring turned and pushed off centre. Sunk in the ground. ---
m = start()
p = oc.Part("rock_a")
p.lathe((0, 0), [(-0.5, 1.15), (0.25, 1.20), (0.85, 0.85), (1.30, 0.30)], 6, m["rock"], turn=14, lean=(0.16, -0.10), squash=(1.0, 0.78))
p.lathe((0.95, 0.35), [(-0.4, 0.55), (0.25, 0.50), (0.55, 0.18)], 5, m["rock"], turn=20, squash=(0.9, 1.0))
done("rock_a", p, "A big rock, 2.4 m across and 1.3 m high, with a smaller one against it.")

m = start()
p = oc.Part("rock_b")
p.lathe((0, 0), [(-0.4, 0.70), (0.20, 0.72), (0.60, 0.48), (0.82, 0.15)], 5, m["rock"], turn=17, lean=(-0.12, 0.08), squash=(1.0, 0.8))
done("rock_b", p, "A rock, 1.4 m across and 0.8 m high.")

m = start()
p = oc.Part("rock_c")
p.lathe((0, 0), [(-0.3, 0.40), (0.14, 0.40), (0.40, 0.14)], 5, m["rock"], turn=22, squash=(1.0, 0.85))
p.lathe((0.60, 0.25), [(-0.3, 0.26), (0.10, 0.25), (0.26, 0.08)], 4, m["rock"], turn=30)
p.lathe((-0.35, -0.50), [(-0.3, 0.20), (0.08, 0.19), (0.19, 0.06)], 4, m["rock"], turn=25)
done("rock_c", p, "Three stones, the largest 0.8 m across.")

# --- Reeds: a clump of blades standing in shallow water, a few with a seed head. ---
m = start()
p = oc.Part("reeds")
blades = [(0.00, 0.00, 0.05, -0.04, 1.90), (0.22, 0.10, 0.36, 0.22, 1.60), (-0.20, 0.14, -0.38, 0.20, 1.70),
          (0.10, -0.24, 0.20, -0.44, 1.50), (-0.14, -0.20, -0.30, -0.36, 1.75), (0.34, -0.10, 0.60, -0.16, 1.30),
          (-0.36, -0.04, -0.62, 0.02, 1.40), (0.04, 0.32, 0.02, 0.58, 1.55)]
for n, (x0, y0, x1, y1, tall) in enumerate(blades):
    p.beam((x0, y0, -0.5), (x1, y1, tall), 0.07, 0.07, m["reed"], end_width=0.02, end_height=0.02)
    if n % 3 == 0:
        p.beam((x0 + (x1 - x0) * 0.80, y0 + (y1 - y0) * 0.80, -0.5 + (tall + 0.5) * 0.80),
               (x0 + (x1 - x0) * 0.93, y0 + (y1 - y0) * 0.93, -0.5 + (tall + 0.5) * 0.93), 0.07, 0.07, m["head"])
done("reeds", p, "A clump of reeds, 1.9 m above its zero and half a metre below it (it stands in shallow water).")

# --- Hedge: 5 m of bushes along X, 1.5 m high and about 1 m through, for the open country's
#     field edges (DEVLOG "Windows 28": "base:hedge"). Laid end to end, 20 to a 100 m line, so
#     the lumps reach the very ends and the next piece carries on. A dark core shows through
#     the gaps between the lumps; the game tints "leaf" per piece. ---
m = start()
m["leaf"] = oc.mat("leaf", "#4f6f38")
m["leaf_dark"] = oc.mat("leaf_dark", "#33482a")
p = oc.Part("hedge")
p.box((0, 0, 0.45), (5.0, 0.56, 0.90), m["leaf_dark"])                                        # the core, end to end
for n, (x, y, tall, wide, turn) in enumerate([(-1.88, 0.04, 1.44, 0.80, 8), (-0.62, -0.05, 1.52, 0.84, 31),
                                               (0.64, 0.05, 1.47, 0.82, 17), (1.88, -0.03, 1.50, 0.80, 44)]):
    p.lathe((x, y), [(-0.10, wide * 0.78), (tall * 0.40, wide), (tall * 0.78, wide * 0.80), (tall, wide * 0.30)], 6, m["leaf"],
            turn=turn, lean=(0.02 * (-1) ** n, 0.0), squash=(1.0, 0.66))
done("hedge", p, "Hedge, 5 m long along X, 1.5 m high, about 1 m through. Pieces go end to end along a field's edge; 'leaf' is tinted per piece by the game.")

# --- Rowing boat: 3.6 m, pulled up on the shore. Flat bottom, two strakes a side meeting at the bow, a transom, two thwarts. ---
m = start()
p = oc.Part("boat")
p.loft((1.75, 0.00, 0.07, 0.52), (-0.30, 0.00, 0.07, 0.60), m["hull"], {"top": m["wood"]})    # the bottom, stern to amidships
p.loft((-0.30, 0.00, 0.07, 0.60), (-1.80, 0.10, 0.17, 0.04), m["hull"], {"top": m["wood"]})   # ...and on up to the bow
for side in (-1, 1):
    p.beam((side * 0.60, 1.75, 0.29), (side * 0.70, -0.30, 0.29), 0.05, 0.50, m["hull"])      # the side, stern to amidships
    p.beam((side * 0.70, -0.30, 0.29), (0.0, -1.86, 0.38), 0.05, 0.50, m["hull"], end_height=0.56)      # ...and round to the stem
p.box((0, 1.76, 0.29), (1.24, 0.05, 0.50), m["hull"], {"front": m["wood"]})                   # the transom
p.box((0, 0.75, 0.38), (1.26, 0.24, 0.04), m["wood"])                                         # thwarts
p.box((0, -0.55, 0.38), (1.28, 0.24, 0.04), m["wood"])
done("boat", p, "Rowing boat, 3.6 m long and 1.4 m wide. The bow is at the front. 'hull' is tinted per boat by the game.",
     shots=(("front", 35, 25), ("back", 215, 25)))

# --- Jetty: a plank deck 1.8 m wide running 12 m out, on pairs of piles; two posts to tie up to at the end. ---
m = start()
p = oc.Part("jetty")
p.box((0, -5.0, -0.09), (1.80, 14.0, 0.18), m["wood"], {"front": m["pile"], "back": m["pile"], "left": m["pile"], "right": m["pile"], "bottom": m["pile"]})
for y in (-0.5, -4.0, -7.5, -11.0):
    for x in (-0.80, 0.80):
        p.prism((x, y, -4.5, 0.20, 0.20), (x, y, -0.18, 0.20, 0.20), m["pile"])
for x in (-0.80, 0.80):
    p.prism((x, -11.7, -0.18, 0.20, 0.20), (x, -11.7, 0.75, 0.20, 0.20), m["pile"])           # the posts at the end
done("jetty", p, "Jetty. Zero is on the deck where it leaves the land; it runs 12 m out along the front, with 2 m more behind to bury in the bank. Piles go 4.5 m down.",
     shots=(("front", 35, 25), ("back", 215, 25)))
