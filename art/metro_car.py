"""One car of the metro's train (DEVLOG, Iteration 228, the metro, Part 7, P4).

Run with:  python art/build.py metro_car
Writes mods/base/models/metro_car.glb, art/data/metro_car.json (the numbers) and the pictures
art/data/metro_car_front.png and _back.png.

Its own design, after no real railway: a bone-white box with a mustard belt and mustard doors,
a slate roof with chamfered edges, three pairs of sliding doors a side, long benches between
them, and both ends alike (a gangway door between two end windows, a lamp and a tail light each
side, a coupler and a bellows frame), so a train of them runs either way.

Every measurement that the game also uses is read from the car's own data file,
mods/base/trains/metro_car.json (length, width, height, floor, wall, doors, door width and
height), so the model and the solids core/trains.gd makes from that file agree: change the
file and build again. The floor's top is `floor` (1.0 m) over the rail: the platform's height.

The model's zero is on the rail's level, in the middle of the car. Blender -Y is the game's +Z.

Parts (the record, art/data/metro_car.json, lists them all):
  body                  the shell, floor, roof, ends, benches, poles, rails and lamps.
  bogie_a, bogie_b      the two trucks, origin at their pivot (+Y and -Y: the game's -z and +z).
  leaf_<i>_<l|r>_<a|b>  a door leaf, origin at its middle when shut: i is the doorway, counted
                        along the game's +z as core/trains.gd counts them (0, 1, 2); l is the
                        model's left (+x in the game), r its right; a is the leaf on the game's
                        -z side of its doorway, b the +z one. The game slides a leaf along z.
  leaf_..._glass        the leaf's window, hanging from its leaf.
  glass_side_<l|r>_<k>  the side windows, k counted along the game's +z.
  glass_end_<a|b>_<l|r> the end windows, and glass_gangway_<a|b> the window in each end door
                        (a is the game's -z end), hanging from its door.
  gangway_door_<a|b>    the shut gangway door at each end: shown only at a train's end (item 174).
  gangway_<a|b>         the open gangway to the next car, half the gap's floor, bellows and roof:
                        shown only where two cars are coupled.

Roles: "paint" (the shell: the game may tint it), "stripe" (the belt), "door", "roof", "under"
(skirt, frame and gear), "floor", "lining" (inside walls), "seat", "seat_frame", "pole",
"lamp" (ceiling lamps and head lamps), "ceiling" (the lamps' troughs and the ribs), "tail", "rubber" (door edges and bellows), "metal"
(bogies, coupler), "wheel", "sign", "glass".
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = globals().get("CAR_NAME", "metro_car")     # art/megacorp_car.py sets it (item 332): the same car from another file
with open(os.path.join(ROOT, "mods", "base", "trains", NAME + ".json"), encoding="utf-8") as f:
    CAR = json.load(f)
PALETTE = CAR.get("palette", {})                   # a car file's own colours for the materials named here


def col(name, default):
    """A material's colour: the car file's "palette" (item 332), else the metro car's own."""
    return PALETTE[name] if name in PALETTE else default

L = float(CAR["length"])
W = float(CAR["width"])
H = float(CAR["height"])
FL = float(CAR["floor"])
WALL = float(CAR["wall"])
DOORS = int(CAR["doors"])
DW = float(CAR["door_width"])
DH = float(CAR["door_height"])

HL = L / 2
XW = (W - WALL) / 2               # the side walls' middle (and the leaves', as core/trains.gd puts them)
XI = W / 2 - WALL                  # the side walls' inner face
SKIRT = 0.5                        # the shell's bottom edge over the rail
SILL = FL + float(CAR.get("window_sill", 0.85))    # windows: sill and head (core/trains.gd leaves its solids open there)
HEAD = FL + float(CAR.get("window_head", 1.75))
GAP = float(CAR["gap"])
GW = float(CAR.get("gangway_width", 1.1))          # the gangway at each end, to the next car (item 174)
EAVE = H - 0.2                     # where the roof's chamfer begins
ROOF_IN = H - WALL                 # the ceiling (core's roof is WALL thick at the top)
CHAMFER = 0.25
GLASS = 0.02
POCKET = DW / 2 + 0.1              # wall beside a doorway kept free of windows: the open leaf hides there

# Doorways along the game's z, as core/trains.gd places them; Blender y is minus that.
DOOR_Z = [L * (i + 0.5) / DOORS - HL for i in range(DOORS)]


def y_of(z):
    return -z


def build():
    oc.reset()
    paint = oc.mat("paint", col("paint", "#dcd6c8"), rough=0.55)
    stripe = oc.mat("stripe", col("stripe", "#b8a24a"), rough=0.5)
    door = oc.mat("door", col("door", "#b8a24a"), rough=0.5)
    roof = oc.mat("roof", col("roof", "#5d6268"), rough=0.8)
    under = oc.mat("under", col("under", "#2c2f33"), rough=0.9)
    floor = oc.mat("floor", col("floor", "#4a4f4c"), rough=0.95)
    lining = oc.mat("lining", col("lining", "#c4bfb2"), rough=0.85)      # (item 269: #e8e4da, lit from a metre off, was a flat cream slab over a low view)
    ceiling = oc.mat("ceiling", col("ceiling", "#9da1a3"), rough=0.7)     # the ribs and the lamps' trough down the ceiling
    seat = oc.mat("seat", col("seat", "#2f5f6e"), rough=0.85)
    seat_frame = oc.mat("seat_frame", col("seat_frame", "#8d9296"), rough=0.4)
    pole = oc.mat("pole", col("pole", "#c9a227"), rough=0.3)
    lamp = oc.mat("lamp", col("lamp", "#f4f1e6"), rough=0.2)
    tail = oc.mat("tail", col("tail", "#a1231f"), rough=0.3)
    rubber = oc.mat("rubber", col("rubber", "#1b1c1e"), rough=0.95)
    metal = oc.mat("metal", col("metal", "#5a5e63"), rough=0.5)
    wheel = oc.mat("wheel", col("wheel", "#3b3d40"), rough=0.6)
    sign = oc.mat("sign", col("sign", "#24476b"), rough=0.6)
    glass = oc.mat("glass", col("glass", "#86a9bb"), rough=0.08)

    body = oc.Part("body", (0, 0, 0))
    parts = [body]

    # --- under the floor: the floor slab, the skirt, the frame and its boxes of gear ---
    body.box((0, 0, FL - 0.1), (W - 2 * WALL, L - 2 * WALL, 0.2), under, faces={"top": floor})
    body.box((0, 0, 0.6), (W * 0.8, L - 2.0, 0.5), under)
    for y in (-2.5, 2.5):
        body.box((0.75, y, 0.48), (0.7, 2.6, 0.36), under)
        body.box((-0.75, y, 0.48), (0.7, 2.6, 0.36), under)

    # --- the sides: a skirt the whole length, then wall spans between the doorways ---
    for s in (1, -1):
        inner = {"right": lining} if s > 0 else {"left": lining}
        body.box((s * XW, 0, (SKIRT + FL) / 2), (WALL, L, FL - SKIRT), paint)
        body.box((s * (W / 2 + 0.005), 0, SKIRT + 0.06), (0.01, L, 0.08), under)            # the skirt's dark foot
        edges = [-HL] + [e for z in DOOR_Z for e in (z - DW / 2, z + DW / 2)] + [HL]
        spans = list(zip(edges[0::2], edges[1::2]))                                        # wall, in game z
        k = 0
        for za, zb in spans:
            mid, ln = (za + zb) / 2, zb - za
            # below the windows, and over them to the eave
            body.box((s * XW, y_of(mid), (FL + SILL) / 2), (WALL, ln, SILL - FL), paint, faces=inner)
            body.box((s * XW, y_of(mid), (HEAD + EAVE) / 2), (WALL, ln, EAVE - HEAD), paint, faces=inner)
            body.box((s * (W / 2 + 0.006), y_of(mid), FL + 0.62), (0.012, ln, 0.14), stripe)   # the belt
            # the windows: keep the pockets beside each doorway solid, then one or two panes
            wa = za + (POCKET if za > -HL + 0.01 else 0.45)
            wb = zb - (POCKET if zb < HL - 0.01 else 0.45)
            n = 2 if (wb - wa) > 3.0 else 1
            pillar = 0.14
            pane = (wb - wa - (n - 1) * pillar) / n
            body.box((s * XW, y_of((za + wa) / 2), (SILL + HEAD) / 2), (WALL, wa - za, HEAD - SILL), paint, faces=inner)
            body.box((s * XW, y_of((wb + zb) / 2), (SILL + HEAD) / 2), (WALL, zb - wb, HEAD - SILL), paint, faces=inner)
            for j in range(n):
                p0 = wa + j * (pane + pillar)
                if j:
                    body.box((s * XW, y_of(p0 - pillar / 2), (SILL + HEAD) / 2), (WALL, pillar, HEAD - SILL), paint, faces=inner)
                c = p0 + pane / 2
                g = oc.Part("glass_side_%s_%d" % ("l" if s > 0 else "r", k), (s * XW, y_of(c), (SILL + HEAD) / 2))
                g.box((s * XW, y_of(c), (SILL + HEAD) / 2), (GLASS, pane, HEAD - SILL), glass)
                parts.append(g)
                k += 1
        # over each doorway, and the rubber of its frame
        for z in DOOR_Z:
            body.box((s * XW, y_of(z), (FL + DH + EAVE) / 2), (WALL, DW, EAVE - FL - DH), paint, faces=inner)
            for e in (-1, 1):
                body.box((s * (W / 2 + 0.004), y_of(z + e * (DW / 2 + 0.02)), FL + DH / 2), (0.008, 0.04, DH), rubber)
        # the roof's chamfer along this side
        body.prism((s * (W / 2 - CHAMFER / 2), 0, EAVE, CHAMFER, L), (s * (W / 2 - CHAMFER + 0.03), 0, H, 0.06, L), roof,
                   faces={("right" if s > 0 else "left"): lining, "bottom": lining})

    # --- the roof, the ceiling's lamps and a low housing for the air ---
    body.box((0, 0, H - WALL / 2), (W - 2 * CHAMFER + 0.06, L, WALL), roof, faces={"bottom": lining})
    body.box((0, 0, H - 0.007), (1.2, 4.0, 0.012), under)        # the air unit's grille, flush (nothing over `height`)
    # (Item 269: one strip the car's length each side drew as a long bar and left the ceiling one
    # flat sheet.) A grey trough down each side with short lamps in it, and ribs across between.
    n_lamps = max(2, int((L - 1.2) / 1.5))
    step = (L - 1.2) / n_lamps
    for x in (-0.55, 0.55):
        body.box((x, 0, ROOF_IN - 0.012), (0.24, L - 1.0, 0.024), ceiling)
        for i in range(n_lamps):
            body.box((x, -(L - 1.2) / 2 + step * (i + 0.5), ROOF_IN - 0.03), (0.14, step * 0.6, 0.03), lamp)
    ribs = int(L / 1.5)
    for i in range(1, ribs):
        body.box((0, -L / 2 + i * L / ribs, ROOF_IN - 0.01), (W - 2 * CHAMFER, 0.05, 0.02), ceiling)

    # --- both ends alike: a wall with a gangway door between two windows ---
    gw = GW                        # the gangway: a shut door at a train's end, open between two cars
    for e, tag in ((-1, "a"), (1, "b")):          # e: the game's z sign of this end
        y = y_of(e * (HL - WALL / 2))
        out = {"back": paint} if y > 0 else {"front": paint}
        inn = {"front": lining} if y > 0 else {"back": lining}
        face = dict(out, **inn)
        # beside the door: from the door's edge to the side wall's inner face
        side_w = XI - gw / 2
        for sx in (1, -1):
            cx = sx * (gw / 2 + side_w / 2)
            body.box((cx, y, (FL + SILL) / 2), (side_w, WALL, SILL - FL), paint, faces=face)
            body.box((cx, y, (HEAD + ROOF_IN) / 2), (side_w, WALL, ROOF_IN - HEAD), paint, faces=face)
            body.box((sx * (gw / 2 + 0.06), y, (SILL + HEAD) / 2), (0.12, WALL, HEAD - SILL), paint, faces=face)
            body.box((sx * (XI - 0.06), y, (SILL + HEAD) / 2), (0.12, WALL, HEAD - SILL), paint, faces=face)
            g_w = side_w - 0.24
            g = oc.Part("glass_end_%s_%s" % (tag, "l" if sx > 0 else "r"), (cx, y, (SILL + HEAD) / 2))
            g.box((cx, y, (SILL + HEAD) / 2), (g_w, GLASS, HEAD - SILL), glass)
            parts.append(g)
            yo = y + (0.07 if y > 0 else -0.07)
            body.box((sx * 1.0, yo, FL + 0.35), (0.22, 0.03, 0.14), lamp)                    # head lamp
            body.box((sx * 0.8, yo, FL + 0.35), (0.12, 0.03, 0.14), tail)                    # tail light (clear of the bellows' frame)
            body.box((sx * (gw / 2 + side_w / 2), y + (0.065 if y > 0 else -0.065), FL + 0.62), (side_w, 0.012, 0.14), stripe)
        body.box((0, y, (FL + DH + ROOF_IN) / 2), (gw, WALL, ROOF_IN - FL - DH), paint, faces=face)      # over the door
        # the gangway door, shut, with its window: a part of its own, which the game shows only at a
        # train's end (gangway_door_<a|b>); between two cars it hides it and shows the gangway
        gd = oc.Part("gangway_door_%s" % tag, (0, y, FL + DH / 2))
        gd.box((0, y, FL + 0.55), (gw, 0.06, 1.1), metal)
        gd.box((0, y, FL + DH - 0.15), (gw, 0.06, 0.3), metal)
        for sx in (1, -1):
            gd.box((sx * (gw / 2 - 0.08), y, FL + 1.4), (0.16, 0.06, 0.6), metal)
        g = oc.Part("glass_gangway_%s" % tag, (0, y, FL + 1.4), parent=gd)
        g.box((0, y, FL + 1.4), (gw - 0.32, GLASS, 0.6), glass)
        parts += [gd, g]
        # the gangway (gangway_<a|b>): half the gap's floor plate, the bellows' sides and roof, out to
        # 2.5 cm short of the gap's middle, where the next car's half meets it
        reach = GAP / 2 - 0.025
        yg = y_of(e * (HL + reach / 2))
        gp = oc.Part("gangway_%s" % tag, (0, yg, FL))
        gp.box((0, yg, FL - 0.03), (gw + 0.3, reach, 0.06), under, faces={"top": floor})
        for sx in (1, -1):
            gp.box((sx * (gw / 2 + 0.05), yg, FL + DH / 2 + 0.05), (0.1, reach, DH + 0.1), rubber)
        gp.box((0, yg, FL + DH + 0.1), (gw + 0.2, reach, 0.08), rubber)
        parts.append(gp)
        # the bellows frame round the opening, the anticlimber and the coupler
        yb = y_of(e * (HL + 0.06))
        for sx in (1, -1):
            body.box((sx * (gw / 2 + 0.06), yb, FL + DH / 2 + 0.05), (0.12, 0.12, DH + 0.3), rubber)
        body.box((0, yb, FL + DH + 0.14), (gw + 0.24, 0.12, 0.12), rubber)
        body.box((0, y_of(e * (HL + 0.06)), FL - 0.1), (W - 0.3, 0.12, 0.16), under)
        body.box((0, y_of(e * (HL + 0.22)), 0.72), (0.26, 0.44, 0.24), metal)
        # inside, over the door: the line's map
        yi = y + (-0.065 if y > 0 else 0.065)
        body.box((0, yi, FL + DH + 0.12), (gw + 0.6, 0.01, 0.2), sign)

    # --- inside: long benches between the doorways, poles and grab rails ---
    seat_d = 0.46
    edges = [-HL + WALL] + [e for z in DOOR_Z for e in (z - DW / 2 - 0.3, z + DW / 2 + 0.3)] + [HL - WALL - 0.55]
    for za, zb in zip(edges[0::2], edges[1::2]):
        if za < -HL + 0.5:
            za = -HL + WALL + 0.55             # leave the gangway's corners clear at both ends
        mid, ln = (za + zb) / 2, zb - za
        for s in (1, -1):
            xs = s * (XI - seat_d / 2)
            body.box((xs, y_of(mid), FL + 0.2), (seat_d - 0.08, ln - 0.1, 0.4), seat_frame)
            body.box((xs, y_of(mid), FL + 0.44), (seat_d, ln, 0.08), seat)
            body.box((s * (XI - 0.05), y_of(mid), FL + 0.75), (0.08, ln, 0.5), seat)               # the back
            body.box((s * (XI - 0.5), y_of(mid), FL + 1.85), (0.035, ln, 0.035), pole)             # the grab rail over it
            for zz in (za + 0.05, zb - 0.05):
                body.lathe((s * (XI - seat_d - 0.03), y_of(zz)), [(FL, 0.02), (ROOF_IN, 0.02)], 6, pole)
    for z in DOOR_Z:
        body.lathe((0, y_of(z)), [(FL, 0.022), (ROOF_IN, 0.022)], 6, pole)                      # a pole in each vestibule

    # --- the leaves: two to a doorway each side, origin at the leaf's middle when shut ---
    t = WALL * 0.8
    lw = DW / 2
    for i, z in enumerate(DOOR_Z):
        for s in (1, -1):
            for sg, half in ((-1, "a"), (1, "b")):
                z0 = z + sg * DW / 4
                c = (s * XW, y_of(z0), FL + DH / 2)
                name = "leaf_%d_%s_%s" % (i, "l" if s > 0 else "r", half)
                leaf = oc.Part(name, c)
                bot, top = FL + 0.95, FL + DH - 0.25
                meet = z + sg * 0.04                    # the stile at the meeting edge, then the outer one
                outer = z + sg * (lw - 0.06)
                leaf.box((c[0], c[1], (FL + bot) / 2), (t, lw, bot - FL), door)
                leaf.box((c[0], c[1], (top + FL + DH) / 2), (t, lw, FL + DH - top), door)
                leaf.box((c[0], y_of(meet), (bot + top) / 2), (t, 0.08, top - bot), door)
                leaf.box((c[0], y_of(outer), (bot + top) / 2), (t, 0.12, top - bot), door)
                leaf.box((c[0], y_of(z + sg * 0.005), FL + DH / 2), (t + 0.01, 0.01, DH), rubber)
                gz = ((z + sg * 0.08) + (z + sg * (lw - 0.12))) / 2
                g = oc.Part(name + "_glass", (c[0], y_of(gz), (bot + top) / 2), parent=leaf)
                g.box((c[0], y_of(gz), (bot + top) / 2), (GLASS, lw - 0.2, top - bot), glass)
                parts += [leaf, g]

    # --- the bogies, origin at their pivot under the floor ---
    pivot = L * 0.35
    for e, tag in ((1, "a"), (-1, "b")):          # bogie_a on Blender +y (the game's -z)
        py = e * pivot
        bg = oc.Part("bogie_" + tag, (0, py, FL - 0.25))
        bg.box((0, py, 0.55), (1.2, 2.7, 0.25), metal)                                       # the bolster frame, inside the wheels
        for sx in (1, -1):
            bg.box((sx * 0.9, py, 0.45), (0.1, 2.9, 0.3), metal)                               # the side frames, outside them
        bg.box((0, py, 0.72), (1.2, 0.5, 0.12), under)
        for dy in (-1.1, 1.1):
            for sx in (1, -1):
                bg.wheel((sx * 0.72, py + dy, 0.42), 0.42, 0.12, wheel, metal, sides=10, outer=sx)
            bg.box((0, py + dy, 0.42), (1.3, 0.12, 0.12), metal)                                # the axle
        parts.append(bg)

    record = oc.export(NAME, parts, notes=(
        "Metro car: %.1f x %.1f x %.1f m (mods/base/trains/metro_car.json), floor %.1f m over the rail, "
        "%d doorways a side, two leaves each. Zero on the rail in the middle of the car; both ends alike. "
        "Parts: body, bogie_a/b (origin at the pivot), leaf_<i>_<l|r>_<a|b> (origin at the shut leaf's middle) "
        "with its _glass, glass_side_*, glass_end_*, glass_gangway_*." % (L, W, H, FL, DOORS)))
    oc.preview(NAME, record["size_m"], shots=(("front", 35, 14), ("back", 215, 14)), middle=(0, 0, 1.7))


build()
