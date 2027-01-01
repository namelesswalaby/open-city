"""Painted buildings: one small image a building, simple shapes, shade baked into the corners.

walaby, 2026-12-22, on the painted shop beside today's: "those shops look closer, we can reference more detail in
those images than we can a bunch of expensive triangles. 3d objects like that should be reserved for physics objects".
This is the one library for it. Worked examples: art/kit_shopfront_wide_b_painted.py, art/oxgate_bank_tower_painted.py.
Everything is painted from numbers and a seed (numpy comes with Blender): no photo, no download, nothing traced.

HOW TO, in a model script:

    import oc_build as oc
    import oc_painter as op
    oc.reset()
    s = op.Sheet(512, 512, seed=7)                      # 512 a house or shop, up to 1024 a big building

    # 1. Paint pieces. A piece is w x h pixels and stands for mw x mh METRES; you paint in metres, y up.
    front = s.place(176, 176, 3.6, 3.6)                 # the sheet finds it room and a gutter when it is saved
    op.brick(front)                                     # brick, stone, siding, shingles, tar, plaster
    op.window(front, 0.8, 0.9, 2.8, 2.9, blinds=(0.3, 0.6))
    op.weather(front)                                   # soot above, dirt below, runs
    wall = s.place(512, 100, 12.8, 2.5, wrap=True)      # full width: repeats sideways for ever (whole bricks across)
    op.brick(wall, "wall")                              # "wall": painted near neutral, for the game to tint
    s.save(PNG)                                         # shrinks, settles on 256 colours, writes a small PNG

    # 2. Build only the faces that can be seen (game axes: x east, y up, z south), each showing a piece.
    k = op.Skin(s)
    k.south(-1.8, 1.8, 0, 3.6, 5.0, front.uv())
    k.tiled("west", -5, 5, 0, 7.0, -1.8, wall, slide=op.BRICK * 13, role="wall")
    k.box(-2, 2, 3.6, 3.9, 5.0, 5.4, trim.uv(), "SDEW")     # what sticks out or is touched is a real shape
    k.plate("south", -1, 1, 1, 2.5, 5.0, win.uv())          # a window, trim and all, hung on an uncut wall
    k.strip(corners, wall)                              # a gable, a roof slope, a turret's side

    # 3. Bake shade, make, export with the image inside.
    k.bake()                                            # rays: dark under ledges, in corners, near the ground
    k.make(NAME, PNG, tints={"wall": "#a4694e"})
    op.export_painted(NAME, ROOT, notes)                # .glb and art/data/<name>.json (triangles, surfaces, image)

CHANGED 2026-12-22, against flicker far away: pieces are no longer packed edge to edge. place() (and region(), whose x and y
are now ignored) gives each its own 8 pixels of gutter on every side, 16 between two, filled with its own edge colour, so
shrunk copies do not bleed into each other; the far sheet at a quarter keeps 2 a side. Sheets therefore need more height: 512 x 896
a shop, 1024 x 1280 the tower. siding, shingles and fascia fade instead of cutting hard. The 256 colours are dithered, so
grime does not band. Paint every piece before the first save() or uv(). Repeats up and down: 15 cm or more (brick alone is
10 cm, kept faint). plate() and strip() are new.

PAINTED BY HAND (art/hand/README.md is for the artist). If art/hand/<name>_sheet.png exists, the build puts that image in the
.glb, and makes the far copy from it, instead of the script's own; nothing here ever writes to art/hand/. It may be 1, 2 or 4 times
the sheet's size. So, in a model script: give every piece a name in plain words (it is on <name>_guide.png); paint walls the
right way up and unsquashed, pixels a metre alike both ways; paint a shop's or a house's front as ONE piece at its true
proportions and cut() the windows, door and sign band out of it; leave corner shade to bake(). A piece keeps its place
from build to build by its name and size (art/data/<name>_layout.json, commit it): do not rename or resize for nothing.
A front too big for that (a tower), or one the game tints, stays in repeating pieces.

RULES OF THE LOOK. Shapes carry the outline and what sticks out: recesses, sills, awnings, cornices, steps. Flat things
are paint. Light tones go warm, shade goes brown, never grey. Paint soft shade, never sunlight: the game's sun is real.
One flaw and one sign of life a building (an air conditioner, a plant, a blind half down). Low contrast in brick and
stone, or it turns to noise far off. Letters never on a piece that is turned over (flip): they read backwards.

NIGHT. Every pane() (so every window() and door()) is listed in art/data/<name>_lit.json at each build, in the form
mods/base/painted.json reads. Take the "image" and "windows" from there; never type them. glows() adds glass
painted without pane(), a shop's display for one. lights=False keeps one dark.

TINTED WALLS. The game recolours by ROLE, the material's name (core/look.gd, Look.convert(model, {"wall": colour})): it
has no mask image, so walls to be tinted are a role of their own. Paint them with "wall" (near neutral), give their faces
role="wall", and pass make() the colour they wear by default. Both roles share the one image, so it costs one more
surface (2 in all) and no memory. Windows in a tinted wall must be faces of their own: Skin.holed() cuts the wall round them.
SIGNS. A kit shop's band stays blank, since each shop's own name goes on it: op.fascia(r) with no text.
INSIDES. k.start_inside() before the first face of a room: make(part="outside") and make(part="inside") then give two
objects, so the game can hide the inside by distance. bake() once, for both.
FAR MODEL. Same script: far_model(k, NAME, PNG_FAR, tiers) looks at the finished near model square on from four sides, keeps
those four pictures in one small image, and puts them on plain boxes: 10 triangles a box, 1 surface, and it cannot
fail to match. Call it after make() and export; it empties the scene.

NOT YET IN THE GAME. A block scene's models pass through Look.convert (core/block_scene.gd, pieces), which today keeps a
material's plain colour only: the image and the corner shade are dropped, and a painted building comes out flat. core/look.gd
needs a kind of its surface shader that multiplies albedo by the image and by COLOR. Until then this shows in Blender only.
"""
import json
import math
import os
import struct
import sys
import zlib

import numpy as np


# ---------------------------------------------------------------- colour
def rgb(c):
    if isinstance(c, str):
        h = c.lstrip("#")
        return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)
    return np.asarray(c, np.float32)


def mix(a, b, t):
    return rgb(a) * (1 - t) + rgb(b) * t


def ramp(t, a, b):
    """0 at a, 1 at b, eased."""
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- the sheet
GUTTER = 8                              # pixels of its own edge colour round every piece: measured: nothing lent by a neighbour down to a quarter of the size


class Sheet:
    def __init__(self, width, height, ss=4, seed=1, base="#8a7f70"):
        self.w, self.h, self.ss = width, height, ss
        self.base = rgb(base)
        self.rng = np.random.default_rng(seed)
        self.pieces, self.packed = [], False
        self.path = self.hand = None
        self.lamps = []                                                         # every pane painted: (piece, x0, y0, x1, y1) in metres

    def place(self, w, h, mw, mh, wrap=False, name=""):
        """A piece w x h pixels that stands for mw x mh metres. Where it goes is settled when the sheet is first saved, so
        paint every piece first. wrap: a strip that repeats sideways; give it the sheet's whole width. name: what it is, in
        plain words ("front", "left wall", "door"): it is written on the guide an artist paints from, and it is how the
        piece keeps its place from one build to the next. Without one, the painting function's own name is used."""
        if self.packed:
            raise ValueError("Sheet: paint every piece before the first save() or uv()")
        if wrap and w != self.w:
            raise ValueError("Sheet: a wrapped strip must be as wide as the sheet")
        r = Region(self, w, h, mw, mh, wrap)
        name = (name or sys._getframe(1).f_code.co_name.strip("<>")).replace("_", " ")
        taken = {p.name for p in self.pieces}
        r.name = next(n for n in [name] + ["%s %d" % (name, i) for i in range(2, 999)] if n not in taken)
        self.pieces.append(r)
        return r

    def region(self, x, y, w, h, mw, mh, wrap=False):
        """The old way, by hand. x and y are no longer used: hand-packed pieces had no gutter."""
        return self.place(w, h, mw, mh, wrap, sys._getframe(1).f_code.co_name)

    def pack(self):
        """Find room for every piece, tallest first, each with GUTTER pixels round it and on a multiple of 8, so two
        halvings keep it wholly apart from the next and a third nearly so. A piece that was on the last build's sheet stays
        exactly where it was (art/data/<name>_layout.json), or a painting made by hand would no longer fit."""
        if self.packed:
            return
        old = None
        if self.path and os.path.exists(layout_of(self.path)):
            with open(layout_of(self.path), encoding="utf-8") as f:
                old = json.load(f)
        if old and self._stay(old):
            self.packed = True
            return
        cells = []
        for r in self.pieces:
            g = 0 if r.wrap else GUTTER
            cw, ch = -(-(r.w + 2 * g) // 8), -(-(r.h + 2 * GUTTER) // 8)
            if cw * 8 > self.w:
                raise ValueError("Sheet: a piece %d wide leaves no gutter on a sheet %d wide" % (r.w, self.w))
            cells.append((r, g, cw, ch))
        shuffle, best = np.random.default_rng(1), None
        for t in range(400):                                                    # tallest first, then the same a little shuffled
            jog = shuffle.uniform(0.6, 1.4, len(cells)) if t else np.ones(len(cells))
            order = sorted(range(len(cells)), key=lambda i: (not cells[i][0].wrap, -cells[i][3] * jog[i], -cells[i][2]))
            used, spots = [0] * (self.w // 8), {}
            for i in order:
                cw, ch = cells[i][2:]
                tops = [max(used[x:x + cw]) for x in range(len(used) - cw + 1)]
                y = min(tops)
                x = tops.index(y)
                used[x:x + cw] = [y + ch] * cw
                spots[i] = (x * 8, y * 8)
            if best is None or max(used) < best[0]:
                best = (max(used), spots)
            if best[0] * 8 <= self.h:
                break
        if best[0] * 8 > self.h:
            raise ValueError("Sheet: the pieces and their gutters need %d pixels of height, not %d" % (best[0] * 8, self.h))
        for i, (x, y) in best[1].items():
            r, g = cells[i][:2]
            r.rect = (x + g, y + GUTTER, r.w, r.h)
        self.packed = True
        if old:
            was = {q["name"]: q for q in old["pieces"]}
            shout(self.path, "THE LAYOUT MOVED: the pieces would not fit where they were, so the sheet was laid out afresh",
                  [r.name for r in self.pieces if r.name not in was or list(r.rect) != was[r.name]["rect"]])

    def _stay(self, old):
        """Every piece back where the last build had it, and room found round them for any that are new or have changed
        size. False if that cannot be done."""
        if old["size"][0] != self.w:
            return False
        was = {q["name"]: q for q in old["pieces"]}
        full = np.zeros((self.h // 8, self.w // 8), bool)
        new = []

        def cell(r, x, y):
            g = 0 if r.wrap else GUTTER
            return (slice((y - GUTTER) // 8, (y - GUTTER) // 8 - (-(r.h + 2 * GUTTER) // 8)), slice((x - g) // 8, (x - g) // 8 - (-(r.w + 2 * g) // 8)))
        spots = {}
        for r in self.pieces:
            q = was.get(r.name)
            if q and q["rect"][2:] == [r.w, r.h] and q["wrap"] == r.wrap and q["rect"][1] + r.h + GUTTER <= self.h:
                spots[r.name] = tuple(q["rect"][:2])
                full[cell(r, *spots[r.name])] = True
            else:
                new.append(r)
        for r in sorted(new, key=lambda r: (-r.h, -r.w)):
            g = 0 if r.wrap else GUTTER
            ch, cw = -(-(r.h + 2 * GUTTER) // 8), -(-(r.w + 2 * g) // 8)
            at = next(((x, y) for y in range(full.shape[0] - ch + 1) for x in range(full.shape[1] - cw + 1) if not full[y:y + ch, x:x + cw].any()), None)
            if at is None:
                return False
            spots[r.name] = (at[0] * 8 + g, at[1] * 8 + GUTTER)
            full[cell(r, *spots[r.name])] = True
        for r in self.pieces:
            r.rect = (*spots[r.name], r.w, r.h)
        gone = [n for n in was if n not in spots]
        if new or gone or old["size"][1] != self.h:
            shout(self.path, "THE LAYOUT CHANGED: the sheet is %d x %d (it was %d x %d); every piece not named here is where it was" %
                  (self.w, self.h, *old["size"]), ["new or resized: " + r.name for r in new] + ["gone: " + n for n in gone])
        return True

    def small(self, shrink=1, script=False):
        """The finished sheet, 0 to 1. Every piece's edge is carried 8 pixels out before any shrinking, so a shrunk sheet
        holds the piece's own colour round it too. If the sheet has been painted by hand, it is that painting (far copies
        are made from it); script=True: the script's own all the same."""
        self.pack()
        if self.hand and not script:
            a = read_png(self.hand)
            k = a.shape[1] // self.w * shrink
            return a.reshape(a.shape[0] // k, k, a.shape[1] // k, k, 3).mean(axis=(1, 3))
        out = np.empty((self.h, self.w, 3), np.float32)
        out[:] = self.base
        s, g = self.ss, GUTTER
        for r in self.pieces:
            x, y, w, h = r.rect
            a = r.px.reshape(h, s, w, s, 3).mean(axis=(1, 3))
            side = 0 if r.wrap else g
            a = np.pad(a, ((g, g), (side, side), (0, 0)), mode="edge")
            out[y - g:y + h + g, x - side:x + w + side] = a
        if shrink > 1:
            out = out.reshape(self.h // shrink, shrink, self.w // shrink, shrink, 3).mean(axis=(1, 3))
        return np.clip(out, 0, 1)

    def lit_windows(self, path, shrink=1):
        """Every pane painted, as mods/base/painted.json lists them: [left, top, right, bottom] in the image's pixels. Panes with a
        glazing bar between them (under 0.25 m) are one window. Written beside the sheet as <name>_lit.json at each save, so
        nobody measures them by hand. A far copy that is this sheet shrunk lists them in the same order, so the same ones light.
        The game's window mask is a quarter of "image" across; a small sheet (a far copy) is listed at four times its size, so
        that its windows, a dozen pixels wide, do not run together. Only the mask's size comes from "image", so that is safe."""
        fine = 1 if self.ss > 1 and shrink == 1 else 4
        done = []                                                               # [piece, x0, y0, x1, y1, area of glass]
        for r, *b in self.lamps:
            new = [r, *b, (b[2] - b[0]) * (b[3] - b[1])]
            again = True
            while again:
                again = False
                for o in done:
                    if o[0] is not r or max(new[1] - o[3], o[1] - new[3], new[2] - o[4], o[2] - new[4]) > 0.25:
                        continue
                    j = [min(new[1], o[1]), min(new[2], o[2]), max(new[3], o[3]), max(new[4], o[4])]
                    if (j[2] - j[0]) * (j[3] - j[1]) <= 1.5 * (new[5] + o[5]):     # side by side or one over another, not corner to corner
                        done.remove(o)
                        new = [r, *j, new[5] + o[5]]
                        again = True
                        break
            done.append(new)
        rects = []
        for r, x0, y0, x1, y1, _ in done:
            u0, v0, u1, v1 = r.uv(x0, y0, x1, y1)
            q = fine / shrink
            rects.append([int(u0 * q), int(v1 * q), math.ceil(u1 * q), math.ceil(v0 * q)])
        name = os.path.basename(path).replace("_sheet.png", "")
        out = os.path.join(os.path.dirname(path), name + "_lit.json")
        with open(out, "w", encoding="utf-8") as f:
            f.write('{\n  "models": {\n    "%s": {\n      "lit": {\n        "image": [%d, %d],\n        "share": 0.6,\n        "lamp": "#ffd08a",\n'
                    '        "power": 1.4,\n        "windows": [\n%s\n        ]\n      }\n    }\n  }\n}\n'
                    % (name, self.w * fine // shrink, self.h * fine // shrink, ",\n".join("          " + json.dumps(q) for q in rects)))
        print("OC_BUILD   %d lit windows listed for %s" % (len(rects), name))

    def save(self, path, colours=256, shrink=1, dither=0.35):
        """Shrink, settle on a palette, dither, write a PNG. The palette is only for a small file: the game unpacks and
        compresses the image itself. The dither (a fixed 8 x 8 pattern, `dither` of a palette step) keeps slow grime from
        banding. shrink=4: the same sheet a quarter the size, for a far model. colours=0: every colour, a big file.
        The first full-size save also writes the layout and the guide for an artist, and looks for a painting by hand."""
        first = shrink == 1 and self.path is None and self.ss > 1
        if first:
            self.path = path
        self.pack()
        if first:
            self.hand = by_hand(path, (self.w, self.h))
            self._remember()
        if self.lamps:
            self.lit_windows(path, shrink)
        a = (self.small(shrink, script=shrink == 1) * 255.0).astype(np.float32)
        if not colours:
            write_png(path, np.round(a).astype(np.uint8))
            return
        flat = a.reshape(-1, 3)
        rng = np.random.default_rng(7)
        some = flat[rng.choice(len(flat), min(24000, len(flat)), replace=False)]
        # start the palette spread evenly along brightness, then settle it (k-means)
        pal = some[np.argsort(some.sum(axis=1))][np.linspace(0, len(some) - 1, colours).astype(int)].copy()
        pal += rng.normal(0, 1.5, pal.shape)

        def nearest(p):
            out = np.empty(len(p), np.int64)
            pp = (pal ** 2).sum(axis=1)
            for i in range(0, len(p), 32768):
                q = p[i:i + 32768]
                out[i:i + 32768] = (pp - 2 * q @ pal.T).argmin(axis=1)
            return out
        for _ in range(14):
            n = nearest(some)
            for k in range(colours):
                m = n == k
                if m.any():
                    pal[k] = some[m].mean(axis=0)
                else:
                    pal[k] = some[rng.integers(len(some))]
        if dither:
            b = np.array([[0]])
            for _ in range(3):
                b = np.block([[4 * b, 4 * b + 2], [4 * b + 3, 4 * b + 1]])
            h, w = a.shape[:2]
            b = np.tile((b + 0.5) / 64 - 0.5, (h // 8 + 1, w // 8 + 1))[:h, :w].reshape(-1, 1)
            step = np.sqrt(((flat - pal[nearest(flat)]) ** 2).sum(axis=1).mean() / 3) * 3.5     # about one palette step
            flat = flat + (b * step * 2 * dither).astype(np.float32)
        idx = nearest(flat).astype(np.uint8).reshape(a.shape[:2])
        write_png(path, idx, np.clip(np.round(pal), 0, 255).astype(np.uint8))


    def _remember(self):
        """The layout, for the next build to keep to, and the guide."""
        rec = {"size": [self.w, self.h], "pieces": [{"name": r.name, "rect": list(r.rect), "wrap": r.wrap, "metres": [round(r.mw, 3), round(r.mh, 3)]}
                                                    for r in self.pieces]}
        with open(layout_of(self.path), "w", encoding="utf-8") as f:
            f.write("{\"size\": %s, \"pieces\": [\n%s\n]}\n" % (json.dumps(rec["size"]), ",\n".join(json.dumps(q) for q in rec["pieces"])))
        for r in self.pieces:                                                   # a brush stroke would come out stretched
            q = (r.w / r.mw) / (r.h / r.mh)
            if not 1 / 1.25 < q < 1.25 and min(r.w, r.h) > 40:
                print("OC_BUILD   squashed: %s, %d by %d pixels a metre" % (r.name, r.w / r.mw, r.h / r.mh))
        guide(self, self.path.replace("_sheet", "_guide"))


# ---------------------------------------------------------------- painted by hand
def layout_of(png):
    return png.replace("_sheet.png", "_layout.json")


def hand_path(png):
    """art/data/x_sheet.png -> art/hand/x_sheet.png"""
    return os.path.join(os.path.dirname(os.path.dirname(png)), "hand", os.path.basename(png))


def shout(png, what, names):
    """A layout that moves is said loudly; with a painting by hand waiting on it, the build stops."""
    bar = "OC_BUILD " + "!" * 100
    print("\n".join([bar, "OC_BUILD %s: %s" % (os.path.basename(png), what)] + ["OC_BUILD   " + n for n in names] + [bar]))
    sys.stdout.flush()
    if os.path.exists(hand_path(png)):
        raise SystemExit("STOPPED: art/hand/%s was painted for the old layout and may no longer fit. Take it out of art/hand/, build, move its parts to "
                         "where the new guide shows them, and put it back." % os.path.basename(png))


def by_hand(png, size):
    """The painting an artist made of this sheet, if there is one, once it is known to fit. Never written to."""
    path = hand_path(png)
    if not os.path.exists(path):
        return None
    name, (w, h) = "art/hand/" + os.path.basename(path), size
    with open(path, "rb") as f:
        head = f.read(26)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("STOPPED: %s is not a PNG. Save it again as PNG." % name)
    a, b, bits = struct.unpack(">IIB", head[16:25])
    if (a, b) not in [(w * k, h * k) for k in (1, 2, 4)]:
        raise SystemExit("STOPPED: %s is %d x %d pixels. This sheet is %d x %d, so the painting must be that, %d x %d or %d x %d: the whole sheet, "
                         "not cropped." % (name, a, b, w, h, 2 * w, 2 * h, 4 * w, 4 * h))
    if bits > 8:
        raise SystemExit("STOPPED: %s has %d bits a colour. Save it with 8." % (name, bits))
    read_png(path)
    print("OC_BUILD   painted by hand: %s, %d x %d" % (name, a, b))
    return path


def read_png(path):
    """Any 8-bit PNG as rows of colour from the top, 0 to 1."""
    import bpy
    im = bpy.data.images.load(path)
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)[::-1]
    bpy.data.images.remove(im)
    if a[..., 3].min() < 0.99:
        raise SystemExit("STOPPED: art/hand/%s has see-through parts. Flatten it onto the script's own sheet and save it again." % os.path.basename(path))
    return a[..., :3].copy()


def guide(sheet, path):
    """The sheet twice its size, washed out, every piece outlined and named. What is too small for its name has a number,
    and a key down the right side."""
    K, dark, red, blue = 2, 0, 254, 253
    pal = np.zeros((256, 3), np.uint8)
    pal[:32] = np.linspace(0, 255, 32).astype(int)[:, None]
    pal[red], pal[blue] = (200, 30, 30), (40, 80, 190)
    a = sheet.small(script=True).mean(axis=2)
    a = (19 + np.round(a * 11)).astype(np.uint8)                                  # pale greys
    a = np.repeat(np.repeat(a, K, 0), K, 1)

    def frame(x, y, w, h, c, t):
        x, y, w, h = (int(v * K) for v in (x, y, w, h))
        for s in ((slice(y, y + t), slice(x, x + w)), (slice(y + h - t, y + h), slice(x, x + w)), (slice(y, y + h), slice(x, x + t)), (slice(y, y + h), slice(x + w - t, x + w))):
            a[s] = c

    def width(t, size):
        return int(sum(GLYPH_W.get(c, 0.62) + 0.26 for c in t) * size) + 1

    def write(b, t, x, y, size, c):
        for ch in t:
            w = GLYPH_W.get(ch, 0.62) * size
            for st in GLYPHS_.get(ch, []):
                for (ax, ay), (bx, by) in zip(st, st[1:]):
                    for q in np.linspace(0, 1, 2 + int(3 * math.hypot((bx - ax) * w, (by - ay) * size))):
                        px, py = int(x + (ax + (bx - ax) * q) * w), int(y + (1 - ay - (by - ay) * q) * size)
                        b[max(0, py):py + 2, max(0, px):px + 2] = c
            x += w + 0.26 * size

    def label(r, c):
        """The name in the piece's top left corner, over as many lines as it takes. False if there is no room."""
        x, y, w, h = (int(v * K) for v in r.rect)
        for size in (20, 15, 11):
            lines, words = [], r.name.upper().split()
            for word in words:
                if lines and width(lines[-1] + " " + word, size) <= w - 14:
                    lines[-1] += " " + word
                else:
                    lines.append(word)
            wide, high = max(width(t, size) for t in lines) + 8, int(len(lines) * size * 1.5) + 6
            if wide <= w - 6 and high <= h - 6:
                a[y + 3:y + 3 + high, x + 3:x + 3 + wide] = 31
                for i, t in enumerate(lines):
                    write(a, t, x + 7, y + 7 + int(i * size * 1.5), size, c)
                return True
        return False
    key = []
    for r in sheet.pieces:
        for p in getattr(r, "parts", []):
            p.uv()
            frame(*p.rect, blue, 2)
            label(p, blue)
        if getattr(r, "parts", None):                                           # the whole: its name goes in the key, clear of its parts' names
            frame(*r.rect, red, 4)
            key.append(("", r))
            continue
        frame(*r.rect, red, 3)
        if not label(r, dark):
            key.append((str(len([1 for n, _ in key if n]) + 1), r))
    for n, r in key:
        if n:
            x, y, w, h = (int(v * K) for v in r.rect)
            size = 11
            x0, y0 = x + max(0, (w - width(n, size)) // 2), y + max(0, (h - size) // 2)
            a[max(0, y0 - 2):y0 + size + 4, max(0, x0 - 2):x0 + width(n, size) + 1] = 31
            write(a, n, x0, y0, size, dark)
    if key:
        texts = [("%s %s" % (n, r.name) if n else "BLUE PARTS TOGETHER - %s" % r.name).upper() for n, r in key]
        side = np.full((a.shape[0], max(width(t, 15) for t in texts) + 40), 31, np.uint8)
        for i, t in enumerate(texts):
            write(side, t, 20, 20 + i * 28, 15, dark)
        a = np.concatenate([a, side], 1)
    write_png(path, a, pal)


def write_png(path, idx, pal=None):
    """8-bit PNG: palette if `pal`, else RGB."""
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    h, w = idx.shape[:2]
    raw = b"".join(b"\0" + idx[y].tobytes() for y in range(h))
    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 3 if pal is not None else 2, 0, 0, 0))
    if pal is not None:
        out += chunk(b"PLTE", pal.tobytes())
    out += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(out)


# ---------------------------------------------------------------- a piece of the sheet
class Region:
    """Paint in metres: x to the right from the left edge, y UP from the bottom edge."""

    def __init__(self, sheet, w, h, mw, mh, wrap):
        self.sheet, self.w, self.h, self.mw, self.mh, self.wrap = sheet, w, h, mw, mh, wrap
        self.rect = None                                                        # x, y, w, h on the sheet, once it is packed
        self.name, self.parts = "", []
        s = sheet.ss
        self.px = np.empty((h * s, w * s, 3), np.float32)
        self.px[:] = sheet.base
        self.home = None
        self.rng = sheet.rng
        self._measure()

    def _measure(self):
        self.nx, self.ny = self.px.shape[1], self.px.shape[0]
        self.X = ((np.arange(self.nx) + 0.5) / self.nx * self.mw).astype(np.float32)[None, :]
        self.Y = ((self.ny - np.arange(self.ny) - 0.5) / self.ny * self.mh).astype(np.float32)[:, None]

    def cut(self, x0, y0, x1, y1, name="", mw=None, mh=None):
        """A piece within this one, given in metres from its bottom left: paint a shop's or a house's whole front as ONE piece and
        cut its windows, door and sign band from it, so whoever repaints it sees a building and not a jigsaw. mw, mh:
        the metres its painter thinks in, if a hair different."""
        a, b = round(x0 / self.mw * self.w), round(x1 / self.mw * self.w)
        t, u = self.h - round(y1 / self.mh * self.h), self.h - round(y0 / self.mh * self.h)
        return self.part(a, t, b - a, u - t, mw or x1 - x0, mh or y1 - y0, name or sys._getframe(1).f_code.co_name)

    def part(self, x, y, w, h, mw, mh, name=""):
        """A piece within this one, w x h pixels, x and y from its top left: for pictures that must touch, such as storeys
        a single tall face runs across."""
        r = Region.__new__(Region)
        r.__dict__.update(self.__dict__, w=w, h=h, mw=mw, mh=mh, wrap=False, home=(self, x, y), parts=[],
                          name=(name or sys._getframe(1).f_code.co_name).replace("_", " "))
        self.parts.append(r)
        s = self.sheet.ss
        r.px = self.px[y * s:(y + h) * s, x * s:(x + w) * s]
        r._measure()
        return r

    # --- where it lands on the model
    def uv(self, x0=None, y0=None, x1=None, y1=None):
        """Metres inside the piece to sheet pixels (u0, v_bottom, u1, v_top), kept half a pixel in
        (a wrapped strip too, up and down; sideways it runs on)."""
        self.sheet.pack()
        if self.home:
            big, x, y = self.home
            self.rect = (big.rect[0] + x, big.rect[1] + y, self.w, self.h)
        x, y, w, h = self.rect
        x0, y0 = 0 if x0 is None else x0, 0 if y0 is None else y0
        x1, y1 = self.mw if x1 is None else x1, self.mh if y1 is None else y1

        def fx(m):
            p = x + m / self.mw * w
            return p if self.wrap else min(max(p, x + 0.5), x + w - 0.5)

        def fy(m):
            return min(max(y + h - m / self.mh * h, y + 0.5), y + h - 0.5)
        return (fx(x0), fy(y0), fx(x1), fy(y1))

    # --- masks
    def box(self, x0, y0, x1, y1, soft=0.0):
        e = max(soft, 1e-4)
        if soft:
            return (ramp(self.X, x0 - e, x0 + e) * (1 - ramp(self.X, x1 - e, x1 + e)) *
                    ramp(self.Y, y0 - e, y0 + e) * (1 - ramp(self.Y, y1 - e, y1 + e)))
        return ((self.X >= x0) & (self.X < x1) & (self.Y >= y0) & (self.Y < y1)).astype(np.float32)

    def oval(self, cx, cy, rx, ry, soft=0.0):
        d = np.sqrt(((self.X - cx) / rx) ** 2 + ((self.Y - cy) / ry) ** 2)
        return 1 - ramp(d, 1 - soft, 1 + soft) if soft else (d <= 1).astype(np.float32)

    def line(self, x0, y0, x1, y1, width, soft=0.0):
        dx, dy = x1 - x0, y1 - y0
        L = dx * dx + dy * dy + 1e-9
        t = np.clip(((self.X - x0) * dx + (self.Y - y0) * dy) / L, 0, 1)
        d = np.sqrt((self.X - x0 - t * dx) ** 2 + (self.Y - y0 - t * dy) ** 2)
        return 1 - ramp(d, width / 2 - soft, width / 2 + soft) if soft else (d <= width / 2).astype(np.float32)

    def poly(self, pts):
        """A filled outline."""
        inside = np.zeros((self.ny, self.nx), bool)
        n = len(pts)
        for i in range(n):
            (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
            if ya == yb:
                continue
            c = ((ya > self.Y) != (yb > self.Y)) & (self.X < (xb - xa) * (self.Y - ya) / (yb - ya) + xa)
            inside ^= np.broadcast_to(c, inside.shape)
        return inside.astype(np.float32)

    # --- noise, 0 to 1, in lumps of sx by sy metres; it meets itself at the sides of a wrapped piece
    def noise(self, sx, sy, octaves=3):
        out = np.zeros((self.ny, self.nx), np.float32)
        amp, total = 1.0, 0.0
        for o in range(octaves):
            gx = max(1, int(round(self.mw / sx * 2 ** o)))
            gy = max(1, int(round(self.mh / sy * 2 ** o)))
            if gx > self.nx or gy > self.ny:
                break
            g = self.rng.random((gy + 2, gx + 2)).astype(np.float32)
            if self.wrap:
                g[:, gx] = g[:, 0]
                g[:, gx + 1] = g[:, 1]
            u = self.X[0] / self.mw * gx
            v = self.Y[:, 0] / self.mh * gy
            iu, iv = np.minimum(u.astype(int), gx - 1 if self.wrap else gx), np.minimum(v.astype(int), gy)
            fu, fv = u - iu, v - iv
            fu, fv = fu * fu * (3 - 2 * fu), (fv * fv * (3 - 2 * fv))[:, None]
            a = g[iv][:, iu] * (1 - fu) + g[iv][:, iu + 1] * fu
            b = g[iv + 1][:, iu] * (1 - fu) + g[iv + 1][:, iu + 1] * fu
            out += amp * (a * (1 - fv) + b * fv)
            total += amp
            amp *= 0.5
        return out / total

    # --- laying paint on
    def fill(self, colour, mask=1.0, alpha=1.0):
        m = np.asarray(mask, np.float32) * alpha
        if m.ndim < 2:
            m = np.full((1, 1), m, np.float32)
        self.px[:] = self.px * (1 - m[..., None]) + rgb(colour) * m[..., None]

    def shade(self, mask, colour="#5a4636", alpha=1.0):
        """Darken as a glaze: the paint under it shows through."""
        m = (np.asarray(mask, np.float32) * alpha)
        self.px[:] = self.px * (1 - m[..., None] * (1 - rgb(colour)))

    def light(self, mask, colour="#ffe9b8", alpha=1.0):
        m = (np.asarray(mask, np.float32) * alpha)[..., None]
        self.px[:] = self.px + (1 - self.px) * rgb(colour) * m

    def mottle(self, sx, sy, amount, warm=True, octaves=3):
        """Uneven, brushed colour: warm where light, cool where dark."""
        n = (self.noise(sx, sy, octaves) - 0.5) * 2 * amount
        k = np.array([1.0, 0.92, 0.72] if warm else [1, 1, 1], np.float32)
        self.px[:] = np.clip(self.px * (1 + n[..., None] * k), 0, 1)

    def drip(self, x, y, length, width, colour="#5a4636", alpha=0.5):
        """A stain running down from (x, y): dark at the top, thinning, a little crooked."""
        t = (y - self.Y) / length
        on = ((t >= 0) & (t <= 1)).astype(np.float32)
        p = self.rng.random() * 6
        wob = np.sin(self.Y * 5 + p) * width * 0.25
        w = width * (0.55 + 0.45 * np.clip(1 - t, 0, 1))
        across = np.clip(1 - np.abs(self.X - x - wob) / w, 0, 1)
        self.shade(on * across ** 0.8 * np.clip(1 - t, 0, 1) ** 1.3, colour, alpha)

    def wash(self, colour):
        """Colour a piece painted near neutral ("wall"), the way the game's tint would: for a wall that keeps its own colour."""
        line = lambda v: np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
        v = line(self.px) * line(np.array(rgb(colour), np.float32))
        self.px[:] = np.where(v <= 0.0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - 0.055)

    def raised(self, x0, y0, x1, y1, edge, lit="#fff4d8", dark="#4a3a30", a=0.55, sunk=False):
        """The painted bevel of a panel: light on its top and left, dark at the bottom and right."""
        if sunk:
            lit, dark = dark, lit
        self.fill(lit, self.box(x0, y1 - edge, x1, y1), a)
        self.fill(lit, self.box(x0, y0, x0 + edge, y1), a * 0.6)
        self.fill(dark, self.box(x0, y0, x1, y0 + edge), a * 0.8)
        self.fill(dark, self.box(x1 - edge, y0, x1, y1), a * 0.55)

    def blocks(self, colour, w, h, joint, joint_colour, vary=0.05, offset=0.5, tints=(), chance=0.0,
               lip=0.0, x0=0.0, y0=0.0):
        """Courses of brick or stone over the whole piece, each one its own tone."""
        row = np.floor((self.Y - y0) / h).astype(int)
        shift = (row % 2) * offset * w
        col = np.floor((self.X - x0 + shift) / w).astype(int)
        fx = (self.X - x0 + shift) / w - col
        fy = (self.Y - y0) / h - row
        cols, rows = int(math.ceil(self.mw / w)) + 3, int(math.ceil(self.mh / h)) + 3
        if self.wrap:
            col = col % int(round(self.mw / w))
        tone = 1 + self.rng.normal(0, vary, (rows, cols)).astype(np.float32)
        r, c = np.broadcast_arrays((row + 1) % rows, (col + 1) % cols)
        base = np.empty((rows, cols, 3), np.float32)
        base[:] = rgb(colour)
        for t in tints:
            pick = self.rng.random((rows, cols)) < chance / max(1, len(tints))
            base[pick] = rgb(t)
        self.px[:] = np.clip(base[r, c] * tone[r, c][..., None], 0, 1)
        jx, jy = joint / w / 2, joint / h / 2
        if lip:
            self.light(((fy > 1 - jy - lip) & (fy <= 1 - jy)).astype(np.float32) * np.ones_like(fx), alpha=0.16)
            self.shade(((fy < jy + lip) & (fy >= jy)).astype(np.float32) * np.ones_like(fx), alpha=0.22)
        gap = (fx < jx) | (fx > 1 - jx) | (fy < jy) | (fy > 1 - jy)
        self.fill(joint_colour, gap.astype(np.float32), 0.85)

    # --- letters
    def letters(self, text, cx, base, height, colour, thick=0.2, thin=0.09, gap=0.22, squeeze=1.0, wobble=0.0,
                serif=True, shade=None, shade_off=(0.06, -0.06), alpha=1.0):
        """Sign-writer's capitals: a flat brush held level, so uprights are fat and bars thin."""
        def width_of(ch):
            return GLYPH_W.get(ch, 0.62) * squeeze
        total = sum(width_of(c) + gap for c in text) - gap
        x = cx - total * height / 2
        mask = np.zeros((self.ny, self.nx), np.float32)
        sx, sy = self.nx / self.mw, self.ny / self.mh
        for ch in text:
            w = width_of(ch)
            dy = self.rng.normal(0, wobble) if wobble else 0.0
            tilt = self.rng.normal(0, wobble) if wobble else 0.0
            strokes = list(GLYPHS_.get(ch, []))
            if serif:
                strokes += SERIFS.get(ch, [])
            for st in strokes:
                pts = np.array(st, np.float32)
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    n = max(2, int(math.hypot((bx - ax) * w * height * sx, (by - ay) * height * sy) * 0.8))
                    for t in np.linspace(0, 1, n):
                        px, py = ax + (bx - ax) * t, ay + (by - ay) * t
                        qx = x + (px * (w - thick) + thick / 2 + tilt * (py - 0.5)) * height
                        qy = base + (py * (1 - thin) + thin / 2 + dy) * height
                        c0, c1 = (qx - thick * height / 2) * sx, (qx + thick * height / 2) * sx
                        r0, r1 = self.ny - (qy + thin * height / 2) * sy, self.ny - (qy - thin * height / 2) * sy
                        mask[max(0, int(round(r0))):max(0, int(round(r1))), max(0, int(round(c0))):max(0, int(round(c1)))] = 1
            x += (w + gap) * height
        if shade is not None:
            ox, oy = int(round(shade_off[0] * height * sx)), int(round(-shade_off[1] * height * sy))
            for k in range(1, 5):
                self.fill(shade, np.roll(np.roll(mask, ox * k // 4, 1), oy * k // 4, 0), alpha)
        self.fill(colour, mask, alpha)
        return mask


def _arc(cx, cy, rx, ry, a0, a1, n=14):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


# Strokes on a square one wide and one high; the brush gives them their weight.
GLYPHS_ = {
    "A": [[(0, 0), (0.5, 1), (1, 0)], [(0.2, 0.34), (0.8, 0.34)]],
    "B": [[(0.1, 0), (0.1, 1)], [(0.1, 1), (0.55, 1)] + _arc(0.55, 0.76, 0.35, 0.24, 90, -90) + [(0.1, 0.52)],
          [(0.55, 0.52)] + _arc(0.55, 0.26, 0.45, 0.26, 90, -90) + [(0.1, 0)]],
    "C": [_arc(0.5, 0.5, 0.5, 0.5, 48, 312, 24)],
    "D": [[(0.1, 0), (0.1, 1), (0.45, 1)] + _arc(0.45, 0.5, 0.55, 0.5, 90, -90, 20) + [(0.1, 0)]],
    "E": [[(0.1, 0), (0.1, 1)], [(0.1, 1), (0.95, 1), (0.95, 0.86)], [(0.1, 0.52), (0.7, 0.52)], [(0.1, 0), (0.98, 0), (0.98, 0.15)]],
    "F": [[(0.1, 0), (0.1, 1)], [(0.1, 1), (0.95, 1), (0.95, 0.86)], [(0.1, 0.52), (0.7, 0.52)]],
    "G": [_arc(0.5, 0.5, 0.5, 0.5, 48, 330, 24) + [(0.95, 0.42)], [(0.6, 0.42), (1, 0.42)]],
    "H": [[(0.08, 0), (0.08, 1)], [(0.92, 0), (0.92, 1)], [(0.08, 0.5), (0.92, 0.5)]],
    "I": [[(0.5, 0), (0.5, 1)]],
    "K": [[(0.08, 0), (0.08, 1)], [(0.95, 1), (0.1, 0.42)], [(0.35, 0.6), (0.98, 0)]],
    "L": [[(0.1, 1), (0.1, 0)], [(0.1, 0), (0.98, 0), (0.98, 0.16)]],
    "M": [[(0.05, 0), (0.05, 1), (0.5, 0.2), (0.95, 1), (0.95, 0)]],
    "N": [[(0.08, 0), (0.08, 1), (0.92, 0), (0.92, 1)]],
    "O": [_arc(0.5, 0.5, 0.5, 0.5, 0, 360, 30)],
    "P": [[(0.1, 0), (0.1, 1)], [(0.1, 1), (0.55, 1)] + _arc(0.55, 0.73, 0.42, 0.27, 90, -90) + [(0.1, 0.46)]],
    "R": [[(0.1, 0), (0.1, 1)], [(0.1, 1), (0.5, 1)] + _arc(0.5, 0.75, 0.4, 0.25, 90, -90) + [(0.1, 0.5)], [(0.5, 0.5), (0.98, 0)]],
    "S": [_arc(0.5, 0.75, 0.42, 0.25, 30, 250, 16) + _arc(0.5, 0.26, 0.46, 0.26, 80, -150, 18)],
    "T": [[(0.5, 0), (0.5, 1)], [(0, 0.86), (0, 1), (1, 1), (1, 0.86)]],
    "U": [[(0.08, 1), (0.08, 0.35)] + _arc(0.5, 0.35, 0.42, 0.35, 180, 360, 16) + [(0.92, 1)]],
    "V": [[(0, 1), (0.5, 0), (1, 1)]],
    "W": [[(0, 1), (0.25, 0), (0.5, 0.8), (0.75, 0), (1, 1)]],
    "X": [[(0.02, 1), (0.98, 0)], [(0.98, 1), (0.02, 0)]],
    "J": [[(0.75, 1), (0.75, 0.3)] + _arc(0.42, 0.28, 0.33, 0.28, 0, -170, 12)],
    "Q": [_arc(0.5, 0.5, 0.5, 0.5, 0, 360, 30), [(0.55, 0.3), (1, -0.05)]],
    "Z": [[(0.05, 0.86), (0.05, 1), (0.95, 1), (0.05, 0), (0.95, 0), (0.95, 0.14)]],
    "0": [_arc(0.5, 0.5, 0.42, 0.5, 0, 360, 26)],
    "7": [[(0.02, 0.86), (0.02, 1), (0.95, 1), (0.35, 0)]],
    "'": [[(0.5, 1), (0.5, 0.75)]],
    "Y": [[(0, 1), (0.5, 0.45), (1, 1)], [(0.5, 0.45), (0.5, 0)]],
    "1": [[(0.5, 0), (0.5, 1), (0.25, 0.85)]],
    "2": [_arc(0.5, 0.72, 0.45, 0.28, 170, -30, 14) + [(0.05, 0), (1, 0)]],
    "3": [_arc(0.45, 0.75, 0.42, 0.25, 150, -90, 14), _arc(0.45, 0.26, 0.5, 0.26, 90, -150, 16)],
    "4": [[(0.7, 0), (0.7, 1), (0, 0.3), (1, 0.3)]],
    "5": [[(0.95, 1), (0.15, 1), (0.1, 0.55)] + _arc(0.48, 0.32, 0.48, 0.32, 120, -150, 16)],
    "6": [_arc(0.5, 0.3, 0.46, 0.3, 0, 360, 20), [(0.04, 0.3), (0.2, 0.75), (0.8, 1)]],
    "8": [_arc(0.5, 0.76, 0.38, 0.24, 0, 360, 18), _arc(0.5, 0.26, 0.46, 0.26, 0, 360, 20)],
    "9": [_arc(0.5, 0.7, 0.46, 0.3, 0, 360, 20), [(0.96, 0.7), (0.8, 0.25), (0.2, 0)]],
    "&": [[(1, 0), (0.2, 0.75)] + _arc(0.45, 0.82, 0.25, 0.18, 180, 0, 8) + [(0.1, 0.4)] + _arc(0.42, 0.24, 0.4, 0.24, 160, 320, 10) + [(1, 0.5)]],
    "-": [[(0.1, 0.5), (0.9, 0.5)]],
    ".": [[(0.5, 0), (0.5, 0.05)]],
}
GLYPH_W = {" ": 0.32, "I": 0.36, "M": 0.92, "W": 1.0, "O": 0.76, "C": 0.72, "D": 0.74, "G": 0.78, "H": 0.74, "N": 0.76,
           "A": 0.78, "V": 0.74, "Y": 0.72, "K": 0.74, "R": 0.7, "U": 0.74, "1": 0.36, "-": 0.4, ".": 0.24, "'": 0.24, "&": 0.8}


def _feet(*at):
    return [[(max(0.0, x - s), y), (min(1.0, x + s), y)] for x, y, s in at]


SERIFS = {
    "A": _feet((0.02, 0, 0.16), (0.98, 0, 0.16)), "B": _feet((0.05, 0, 0.1), (0.05, 1, 0.1)),
    "D": _feet((0.05, 0, 0.1), (0.05, 1, 0.1)), "E": _feet((0.05, 0, 0.1), (0.05, 1, 0.1)),
    "F": _feet((0.12, 0, 0.2), (0.05, 1, 0.1)), "H": _feet((0.08, 0, 0.17), (0.08, 1, 0.17), (0.92, 0, 0.17), (0.92, 1, 0.17)),
    "I": _feet((0.5, 0, 0.5), (0.5, 1, 0.5)), "K": _feet((0.08, 0, 0.17), (0.08, 1, 0.17), (0.95, 0, 0.15), (0.92, 1, 0.15)),
    "L": _feet((0.12, 1, 0.2), (0.05, 0, 0.1)), "M": _feet((0.05, 0, 0.14), (0.95, 0, 0.14)),
    "N": _feet((0.08, 0, 0.17), (0.92, 1, 0.17)), "P": _feet((0.12, 0, 0.2), (0.05, 1, 0.1)),
    "R": _feet((0.12, 0, 0.18), (0.05, 1, 0.1)), "T": _feet((0.5, 0, 0.2)), "U": _feet((0.08, 1, 0.17), (0.92, 1, 0.17)),
    "V": _feet((0.05, 1, 0.15), (0.95, 1, 0.15)), "W": _feet((0.02, 1, 0.12), (0.98, 1, 0.12)),
    "X": _feet((0.05, 0, 0.14), (0.95, 0, 0.14), (0.05, 1, 0.14), (0.95, 1, 0.14)),
    "Y": _feet((0.02, 1, 0.15), (0.98, 1, 0.15), (0.5, 0, 0.2)), "1": _feet((0.5, 0, 0.5)),
}


# ---------------------------------------------------------------- the palette and the paints
BRICK = 12.8 / 40                       # a brick's length: slide rows by whole bricks
SHOP_GREEN, OXBLOOD, MUSTARD, CREAM = "#35564a", "#8c3524", "#c9973f", "#efe2bd"
BRASS, BRASS_LIT, BRASS_DARK = "#c4963f", "#f6d98a", "#6b4a1c"
STAIN, SOOT, NIGHT, RUST = "#7a5a3c", "#5b4a40", "#17181e", "#8a4a26"
GLASS_DARK, GLASS_SKY = "#1d2a30", "#5f8088"
NEUTRAL = "#d8d3ca"                    # what a tinted wall is painted in: the tint does the rest


def _wall(colour, default):
    """The base colour and how far its odd bricks stray in hue: "wall" is neutral, for the game to tint."""
    return (rgb(NEUTRAL), 0.35) if colour == "wall" else (rgb(colour or default), 1.0)


def _odd(base, stray, *changes):
    """Odd bricks: the base times a few (r, g, b) changes, closer to it when the wall is neutral."""
    return [np.clip(base * (1 + (np.array(c, np.float32) - 1) * (0.45 + 0.55 * stray)), 0, 1) for c in changes]


def brick(r, colour=None, course=0.10, length=BRICK, mortar=None, lively=0.42):
    """Running brick. Give the piece a whole number of bricks across if it wraps. Kept low in contrast on purpose."""
    base, stray = _wall(colour, "#a4694e")
    r.blocks(base, length, course, 0.018, mortar if mortar is not None else mix(base, "#cbb79a" if stray == 1 else "#f2ede2", 0.45), vary=0.035,
             tints=_odd(base, stray, (0.90, 0.86, 0.88), (1.07, 1.12, 1.13), (1.03, 1.06, 1.05), (0.80, 0.76, 0.80)), chance=lively, lip=0.1)
    r.mottle(1.8, 1.1, 0.10, warm=stray == 1)
    r.shade(r.noise(1.2, 2.2, 3) ** 2, STAIN if stray == 1 else "#8c857c", 0.28)


def stone(r, colour=None, h=0.65, w=1.30, x0=0.0, y0=0.0, vary=0.018, chance=0.32):
    """Cut stone or glazed terracotta in courses."""
    base, stray = _wall(colour, "#f1e6ce")
    r.blocks(base, w, h, 0.030, base * np.array([0.78, 0.72, 0.66], np.float32), vary=vary,
             tints=_odd(base, stray, (0.965, 0.95, 0.93), (1.025, 1.035, 1.05), (0.955, 0.95, 0.95)), chance=chance, lip=0.035, x0=x0, y0=y0)
    r.mottle(2.0, 1.4, 0.05)
    r.mottle(0.25, 0.9, 0.03)


def siding(r, colour=None, board=0.15, worn=0.3):
    """Painted clapboard: each board's lit edge and the shadow under its lap, butt joints, paint gone in places."""
    base, stray = _wall(colour, "#dfe0d2")
    r.blocks(base, 3.2, board, 0.004, base * 0.6, vary=0.022, offset=0.37)
    f = (r.Y / board) % 1.0
    r.shade(np.broadcast_to(1 - ramp(f, 0.06, 0.48), (r.ny, r.nx)), SOOT if stray == 1 else "#77726b", 0.62)     # the lap above throws this
    r.light(np.broadcast_to(ramp(f, 0.62, 0.98), (r.ny, r.nx)), "#ffffff", 0.28)
    r.mottle(1.4, 0.5, 0.06)
    if worn:                                                                    # bare grey wood, along the boards
        r.fill("#a3937c" if stray == 1 else "#aaa49a", ramp(r.noise(0.45, 0.15, 2), 0.72 - 0.10 * worn, 0.92 - 0.10 * worn) * ramp(f, 0.1, 0.4), 0.55)
    r.shade(r.noise(0.9, 2.4, 3) ** 2, STAIN if stray == 1 else "#8c857c", 0.22)


def shingles(r, colour=None, row=0.20, tab=0.30):
    """Asphalt shingles, seen square on: rows, tabs, each its own grey, the lap's shadow, moss where it stays damp."""
    base, stray = _wall(colour, "#6d6258")
    r.blocks(base, tab, row, 0.016, base * 0.55, vary=0.06, tints=_odd(base, stray, (0.84, 0.84, 0.86), (1.12, 1.10, 1.06)), chance=0.4)
    f = (r.Y / row) % 1.0
    r.shade(np.broadcast_to(1 - ramp(f, 0.04, 0.38), (r.ny, r.nx)), NIGHT, 0.55)
    r.light(np.broadcast_to(ramp(f, 0.2, 0.4) * (1 - ramp(f, 0.4, 0.8)), (r.ny, r.nx)), "#fff0d0", 0.10)
    r.mottle(1.5, 1.8, 0.12)
    if stray == 1:
        r.fill("#66703f", ramp(r.noise(0.5, 0.35, 3), 0.58, 0.80), 0.32)


def tar(r, seams=2.0):
    """A flat roof: tar and gravel, black seams, brushed patches, an old puddle gone pale."""
    r.fill("#6b665c")
    r.mottle(1.8, 1.8, 0.16)
    r.mottle(0.22, 0.22, 0.07)
    r.fill("#9e9584", r.oval(r.mw * 0.68, r.mh * 0.31, r.mw * 0.21, r.mh * 0.14, 0.5) * (0.4 + 0.6 * r.noise(0.7, 0.7)), 0.55)
    for x in np.arange(0, r.mw + 0.01, r.mw / max(1, round(r.mw / seams))):
        r.fill("#2d2a29", r.line(x, 0, x + 0.03, r.mh, 0.18, 0.05), 0.78)
    for _ in range(int(r.mw * r.mh / 5)):
        a, y = r.rng.uniform(0, r.mw * 0.8), r.rng.uniform(0.05, 0.95) * r.mh
        r.fill("#302d2b", r.line(a, y, a + r.rng.uniform(0.6, 2.2), y + r.rng.uniform(-0.3, 0.3), r.rng.uniform(0.08, 0.24), 0.05), 0.55)


def plaster(r, colour=None):
    base, stray = _wall(colour, "#e6d9bb")
    r.fill(base)
    r.mottle(1.2, 0.9, 0.06, warm=stray == 1)
    r.shade(r.noise(0.5, 1.4, 3) ** 2, STAIN if stray == 1 else "#8c857c", 0.18)


def glows(r, x0, y0, x1, y1):
    """This part of a piece may light at night. pane() says so itself; call it for glass you painted some other way."""
    r.sheet.lamps.append((r, x0, y0, x1, y1))


def pane(r, x0, y0, x1, y1, blind=0.0, seed_x=0.0, warm=0.0, lights=True):
    """One sheet of old glass: a dark room, sky in the top, the roofs over the road thrown back, two slanting gleams.
    blind: how far a roller blind is down (0 to 1). warm: lamplight inside. seed_x: moves the skyline.
    lights: may light at night (Sheet.lit_windows); False for a door that stands open, or a room nobody rents."""
    if lights:
        glows(r, x0, y0, x1, y1)
    m = r.box(x0, y0, x1, y1)
    h, w = y1 - y0, x1 - x0
    t = np.clip((r.Y - y0) / h, 0, 1)
    r.fill(GLASS_DARK, m)
    r.fill(GLASS_SKY, m * ramp(t, 0.15, 1.05), 0.85)
    sky = y0 + h * (0.40 + 0.10 * np.sign(np.sin((r.X + seed_x) * 3.1)) + 0.05 * np.sign(np.sin((r.X + seed_x) * 7.7)))
    r.fill("#2a3334", m * (r.Y < sky), 0.75)
    if warm:
        r.fill("#c98d45", m * r.oval((x0 + x1) / 2, y0 + h * 0.35, w * 0.6, h * 0.35, 0.8), warm)
    s = (r.X - x0) + (r.Y - y0) * 0.55
    r.light(m * np.clip(1 - np.abs(s - w * 0.75) / (0.16 * w + 0.05), 0, 1) * ramp(t, 0.1, 0.8), "#cfe6e6", 0.42)
    r.light(m * np.clip(1 - np.abs(s - w * 1.05) / (0.05 * w + 0.02), 0, 1) * ramp(t, 0.1, 0.8), "#cfe6e6", 0.35)
    if blind > 0:
        yb = y1 - h * blind
        b = r.box(x0, yb, x1, y1)
        r.fill("#d8c08a", b)
        r.shade(b * (0.5 + 0.5 * np.sin(r.X * 34)) * 0.12, SOOT)
        r.shade(b * ramp(t, 0.75, 1.0), SOOT, 0.55)
        r.fill("#a88b56", r.box(x0, yb, x1, yb + 0.045))
        r.shade(r.box(x0, yb - 0.09, x1, yb), "#101418", 0.6)
    edge = np.minimum(np.minimum(r.X - x0, x1 - r.X), np.minimum(r.Y - y0, y1 - r.Y))
    r.shade(m * (1 - ramp(edge, 0.0, 0.16)), "#3a3024", 0.55)


def window(r, x0, y0, x1, y1, blinds=(0.3, 0.0), frame=SHOP_GREEN, trim="#f1e4c4", sash=True, glow=0.0, sill=True, runs=True, seed_x=0.0, lights=True):
    """A whole window: trim, frame, a light for each number in `blinds`, the reveal's shadow, the sill with its shadow
    and the stains under it. x0..y1 is the opening. Leave about 0.45 m of wall under it for the runs."""
    lit, dark = mix(frame, "#ffffff", 0.35), mix(frame, "#000000", 0.45)
    if trim is not None:
        r.fill(trim, r.box(x0 - 0.12, y0 - 0.02, x1 + 0.12, y1 + 0.18))
        r.raised(x0 - 0.12, y0 - 0.02, x1 + 0.12, y1 + 0.18, 0.04)
    r.fill(dark, r.box(x0, y0, x1, y1))
    r.fill(frame, r.box(x0 + 0.03, y0, x1 - 0.03, y1 - 0.03))
    n = len(blinds)
    w = (x1 - x0 - 0.07 * (n + 1)) / n
    for i, b in enumerate(blinds):
        a = x0 + 0.07 + i * (w + 0.07)
        pane(r, a, y0 + 0.08, a + w, y1 - 0.07, b, seed_x=seed_x + i * 1.7, warm=glow, lights=lights)
        if sash:
            meet = y0 + (y1 - y0) * 0.52
            r.fill(frame, r.box(a, meet - 0.03, a + w, meet + 0.03))
            r.fill(lit, r.box(a, meet + 0.008, a + w, meet + 0.03), 0.7)
        r.fill(lit, r.box(a - 0.045, y0, a - 0.02, y1 - 0.03), 0.5)
    m = r.box(x0, y0, x1, y1)
    r.shade(m * (1 - ramp(y1 - r.Y, 0.03, 0.42)), NIGHT, 0.70)
    r.shade(m * (1 - ramp(np.minimum(r.X - x0, x1 - r.X), 0.0, 0.13)), NIGHT, 0.5)
    if sill:
        r.fill(mix(trim if trim is not None else "#f1e4c4", "#ffffff", 0.2), r.box(x0 - 0.13, y0 - 0.15, x1 + 0.13, y0))
        r.shade(r.box(x0 - 0.13, y0 - 0.15, x1 + 0.13, y0 - 0.11), STAIN, 0.6)
        r.shade(r.box(x0 - 0.10, y0 - 0.37, x1 + 0.10, y0 - 0.15) * ramp(r.Y, y0 - 0.37, y0 - 0.15), SOOT, 0.6)
    if runs:
        for x in (x0 - 0.08, x1 + 0.07, x0 + (x1 - x0) * r.rng.uniform(0.2, 0.8)):
            r.drip(x, y0 - 0.14, r.rng.uniform(0.4, 1.0), r.rng.uniform(0.05, 0.10), STAIN, 0.5)


def cooler(r, x, y, w=0.45, h=0.27):
    """An air conditioner sat on a sill, and the rust it has cried down the wall."""
    r.fill("#cbc3b1", r.box(x, y, x + w, y + h))
    for k in range(5):
        r.fill("#6d675c", r.box(x + 0.03, y + h * (0.13 + 0.17 * k), x + w - 0.03, y + h * (0.20 + 0.17 * k)))
    r.drip(x + w * 0.6, y - 0.24, 0.6, 0.12, RUST, 0.6)


def door(r, x0, y0, x1, y1, colour="#7a3f2a", glass=True, number="", lights=True):
    """A panelled door: glass above, panels below, a brass kick plate and pull."""
    w, h = x1 - x0, y1 - y0
    lit, dark = mix(colour, "#ffd9a8", 0.45), mix(colour, "#000000", 0.65)
    r.fill(dark, r.box(x0 - 0.05, y0, x1 + 0.05, y1 + 0.05))
    r.fill(colour, r.box(x0, y0, x1, y1))
    mid = y0 + h * (0.42 if glass else 0.5)
    for a, b in ((x0 + 0.10, x0 + w / 2 - 0.04), (x0 + w / 2 + 0.04, x1 - 0.10)):
        r.raised(a, y0 + 0.20, b, mid - 0.06, 0.035, sunk=True, lit=lit, dark=dark)
        if not glass:
            r.raised(a, mid + 0.06, b, y1 - 0.12, 0.035, sunk=True, lit=lit, dark=dark)
    if glass:
        pane(r, x0 + 0.13, mid + 0.04, x1 - 0.13, y1 - 0.14, lights=lights)
        r.raised(x0 + 0.10, mid + 0.01, x1 - 0.10, y1 - 0.11, 0.03, sunk=True, lit=lit, dark=dark)
    if number:
        r.letters(number, (x0 + x1) / 2, mid + (y1 - mid) * 0.55, 0.18, "#e8bf5e", thick=0.2, thin=0.13, serif=False)
    r.fill(BRASS, r.box(x0 + 0.08, y0, x1 - 0.08, y0 + 0.13))
    r.fill(BRASS_LIT, r.box(x1 - 0.09, mid - 0.02, x1 - 0.045, mid + 0.16))
    r.shade(r.box(x0, y0, x1, y1) * ramp(r.Y, y1 - 0.35, y1), NIGHT, 0.5)


def fascia(r, colour=OXBLOOD, line="#dfb565", text="", ink="#f5e4b4"):
    """A sign band the size of the whole piece. No text: a blank board, faded and flaked, for the shop's own name."""
    r.fill(colour)
    r.mottle(1.6, 0.4, 0.12)
    r.fill(mix(colour, "#e0b890", 0.5), (1 - ramp(r.X, 0.0, r.mw * 0.5)) * (0.55 + 0.5 * r.noise(0.9, 0.3)), 0.35)
    e = r.mh * 0.06
    r.fill(line, np.maximum(r.box(e, e, r.mw - e, r.mh - e) - r.box(2 * e, 2 * e, r.mw - 2 * e, r.mh - 2 * e), 0), 0.9)
    if text:
        size = min(r.mh * 0.55, (r.mw - 0.8) / (len(text) * 1.12))
        r.letters(text, r.mw / 2, (r.mh - size) / 2, size, ink, thick=0.25, thin=0.12, gap=0.30, squeeze=1.1, wobble=0.008,
                  shade=mix(colour, "#000000", 0.6), shade_off=(0.10, -0.09))
    r.fill(mix(colour, "#e8d0b0", 0.45), ramp(r.noise(0.16, 0.15, 2), 0.70, 0.92), 0.45)
    for _ in range(int(r.mw * 1.4)):
        r.drip(r.rng.uniform(0.1, r.mw - 0.1), r.mh, r.rng.uniform(0.3, 0.9) * r.mh, r.rng.uniform(0.03, 0.07), "#4a2a20", r.rng.uniform(0.2, 0.45))
    r.shade(ramp(r.Y, r.mh * 0.78, r.mh), "#2a1410", 0.5)


def weather(r, top=0.4, foot=0.4, runs=3, neutral=False):
    """The last coat: soot under whatever is above, dirt splashed up from the ground, a few runs."""
    stain, soot = ("#8c857c", "#6f6a64") if neutral else (STAIN, SOOT)
    r.shade(ramp(r.Y, r.mh * 0.78, r.mh), soot, top)
    r.shade((1 - ramp(r.Y, 0.0, min(1.1, r.mh * 0.4))) * (0.45 + 0.65 * r.noise(0.5, 0.35)), soot, foot)
    for _ in range(runs):
        r.drip(r.rng.uniform(0.05, 0.95) * r.mw, r.mh, r.rng.uniform(0.2, 0.6) * r.mh, r.rng.uniform(0.06, 0.13), stain, r.rng.uniform(0.2, 0.4))


def flip(uv):
    """The same piece turned over, left for right (never one with letters on it)."""
    return (uv[2], uv[1], uv[0], uv[3])


# ---------------------------------------------------------------- the model
class Skin:
    """The seen faces of a building, in the game's axes (x east, y up, z south). Every face has a role: "painted", or
    another such as "wall" that the game may tint. A role is a material, and all of them share the one image."""

    def __init__(self, sheet):
        self.sheet = sheet
        self.inner = None       # the number of the first face indoors
        self.thin = set()       # faces lying on another (a window on its wall): they throw no baked shade on it
        self.quads = []         # (four corners from the bottom left as seen, four uv pixels, tint, role)

    def quad(self, pts, uv, tint=1.0, role="painted"):
        """pts: bottom left, bottom right, top right, top left as seen from outside. uv: from Region.uv."""
        u0, v0, u1, v1 = uv
        self.quads.append(([tuple(float(c) for c in p) for p in pts], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], tint, role))

    def start_inside(self):
        self.inner = len(self.quads)

    def quad_uv(self, pts, corners, tint=1.0, role="painted"):
        """Four corners, each with its own place on the sheet (pixels)."""
        self.quads.append(([tuple(float(c) for c in p) for p in pts], list(corners), tint, role))

    def face(self, o, du, dv, uv, us=(), vs=(), tint=1.0, role="painted"):
        """A flat rectangle from corner o along du and dv, cut at the fractions us, vs so the baked shade has corners."""
        cu, cv = [0.0] + sorted(us) + [1.0], [0.0] + sorted(vs) + [1.0]
        u0, v0, u1, v1 = uv

        def p(a, b):
            return tuple(o[i] + du[i] * a + dv[i] * b for i in range(3))
        for a0, a1 in zip(cu, cu[1:]):
            for b0, b1 in zip(cv, cv[1:]):
                self.quad((p(a0, b0), p(a1, b0), p(a1, b1), p(a0, b1)),
                          (u0 + (u1 - u0) * a0, v0 + (v1 - v0) * b0, u0 + (u1 - u0) * a1, v0 + (v1 - v0) * b1), tint, role)

    # the six ways a flat face can look, by the way it faces
    def south(self, x0, x1, y0, y1, z, uv, **k):
        self.face((x0, y0, z), (x1 - x0, 0, 0), (0, y1 - y0, 0), uv, **k)

    def north(self, x0, x1, y0, y1, z, uv, **k):
        self.face((x1, y0, z), (x0 - x1, 0, 0), (0, y1 - y0, 0), uv, **k)

    def east(self, z0, z1, y0, y1, x, uv, **k):
        self.face((x, y0, z1), (0, 0, z0 - z1), (0, y1 - y0, 0), uv, **k)

    def west(self, z0, z1, y0, y1, x, uv, **k):
        self.face((x, y0, z0), (0, 0, z1 - z0), (0, y1 - y0, 0), uv, **k)

    def up(self, x0, x1, z0, z1, y, uv, **k):
        self.face((x0, y, z1), (x1 - x0, 0, 0), (0, 0, z0 - z1), uv, **k)

    def down(self, x0, x1, z0, z1, y, uv, **k):
        self.face((x0, y, z0), (x1 - x0, 0, 0), (0, 0, z1 - z0), uv, **k)

    def box(self, x0, x1, y0, y1, z0, z1, uv, sides="NSEWUD", uvs=None, **k):
        """A box, only the named sides; uvs = {side: uv} where one differs."""
        uvs = uvs or {}
        at = {"S": (self.south, (x0, x1, y0, y1, z1)), "N": (self.north, (x0, x1, y0, y1, z0)),
              "E": (self.east, (z0, z1, y0, y1, x1)), "W": (self.west, (z0, z1, y0, y1, x0)),
              "U": (self.up, (x0, x1, z0, z1, y1)), "D": (self.down, (x0, x1, z0, z1, y0))}
        for s in sides:
            f, a = at[s]
            f(*a, uvs.get(s, uv), **k)

    def rail_bar(self, a, b, across, width, uv):
        """A square-section rail. Keep the long faces visible from above and below."""
        a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
        along = b - a
        up = np.cross(along, across)
        up *= width / (2 * np.linalg.norm(up))
        side = np.cross(up, along)
        side *= width / (2 * np.linalg.norm(side))
        rim = (side + up, -side + up, -side - up, side - up)
        for i, u in enumerate(rim):
            v = rim[(i + 1) % 4]
            self.quad([a + u, a + v, b + v, b + u], uv)
        self.quad([a + p for p in reversed(rim)], uv)
        self.quad([b + p for p in rim], uv)

    def tiled(self, way, a0, a1, y0, y1, at, region, tint=1.0, slide=0.0, y_from=0.0, role="painted"):
        """A wall of a wrapped strip: long quads, cut only where the strip ends going up. `slide` moves each
        higher row along (whole bricks) so the eye finds no repeat."""
        y, row = y0, 0
        lo = y_from
        while y < y1 - 1e-6:
            hi = min(region.mh, lo + (y1 - y))
            f = getattr(self, way)
            f(a0, a1, y, y + hi - lo, at, region.uv(slide * row, lo, slide * row + (a1 - a0), hi), tint=tint, role=role)
            y += hi - lo
            lo = 0.0
            row += 1

    def holed(self, way, a0, a1, y0, y1, at, region, holes, role="wall", slide=0.0):
        """A wall of a repeating strip cut round its holes [(middle, width, sill, head), ...]; put the windows' own
        faces in them. The courses run through, whatever the cuts."""
        from oc_game import wall_pieces
        f = getattr(self, way)
        turned = way in ("north", "east")
        for p0, p1, q0, q1 in wall_pieces(a0, a1, y0, y1, holes):
            y = q0
            while y < q1 - 1e-6:
                row = int((y - y0 + 1e-6) // region.mh)
                top = min(q1, y0 + (row + 1) * region.mh)
                u = (a1 - p1 if turned else p0 - a0) + slide * row
                f(p0, p1, y, top, at, region.uv(u, y - y0 - row * region.mh, u + p1 - p0, top - y0 - row * region.mh), role=role)
                y = top

    def plate(self, way, a0, a1, y0, y1, at, uv, proud=0.03, **k):
        """A picture hung on a wall: a window with its trim, a strip of cornice. The wall behind needs no hole, and the
        trim keeps its own colour when the wall is tinted. Fill the piece to its edges."""
        n = len(self.quads)
        getattr(self, way)(a0, a1, y0, y1, at + (proud if way in ("south", "east") else -proud), uv, **k)
        self.thin.update(range(n, len(self.quads)))

    def strip(self, pts, region, role="wall", slide=0.0, start=0.0, v0=0.0, tint=1.0, stretch=False):
        """A repeating strip on any flat four-sided face whose bottom and top edges are level: a gable, a roof slope, a
        turret's side. pts as in quad(). start: metres along the strip to begin. stretch: one row whatever the height."""
        a, b, c, d = (np.array(p, float) for p in pts)
        along = (b - a) / np.linalg.norm(b - a)
        rise = (d - a) - along * np.dot(d - a, along)
        high = np.linalg.norm(rise)
        y, row = 0.0, 0
        while y < high - 1e-6:
            lo = v0 if row == 0 else 0.0
            top = high if stretch else min(high, y + region.mh - lo)
            ps = [a + (d - a) * y / high, b + (c - b) * y / high, b + (c - b) * top / high, a + (d - a) * top / high]
            us = [start + slide * row + float(np.dot(p - a, along)) for p in ps]
            hi = region.mh if stretch else lo + top - y
            u0, vb, _, vt = region.uv(0, lo, 0, hi)
            one = region.rect[2] / region.mw
            self.quad_uv(ps, [(region.rect[0] + us[0] * one, vb), (region.rect[0] + us[1] * one, vb), (region.rect[0] + us[2] * one, vt),
                              (region.rect[0] + us[3] * one, vt)], tint, role)
            y = top
            row += 1

    # --- baked shade
    def bake(self, reach=3.0, rays=96, strength=0.75, ground=(0.70, 2.6), inside=None, floor=0.30, tint_at=None, inset=0.12):
        """One colour a corner: how much open air it sees within `reach` metres, times the grime near the ground.
        inside(point) -> a base brightness for corners under a roof. tint_at(point, normal) -> extra colour. inset: how far in from a corner
        its light is measured (metres); 1 or more for big uncut faces, or a ledge darkens a whole pier."""
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        verts, tris = [], []
        for n, (pts, _, _, _) in enumerate(self.quads):
            if n in self.thin:
                continue
            i = len(verts)
            verts += pts
            tris += [(i, i + 1, i + 2), (i, i + 2, i + 3)]
        g = len(verts)
        verts += [(-200, -0.02, -200), (200, -0.02, -200), (200, -0.02, 200), (-200, -0.02, 200)]
        tris += [(g, g + 1, g + 2), (g, g + 2, g + 3)]
        tree = BVHTree.FromPolygons(verts, tris)
        rng = np.random.default_rng(3)
        ball = rng.normal(size=(rays * 2, 3))
        ball /= np.linalg.norm(ball, axis=1)[:, None]
        self.colours = []
        seen = {}
        for pts, _, tint, _ in self.quads:
            p = np.array(pts)
            n = np.cross(p[1] - p[0], p[3] - p[0])
            n /= np.linalg.norm(n) or 1
            mid = p.mean(axis=0)
            out = []
            for q in p:
                key = (tuple(np.round(q, 2)), tuple(np.round(n, 2)), tuple(np.sign(np.round(mid - q, 3))))
                if key not in seen:
                    to = mid - q
                    at = q + to / (np.linalg.norm(to) or 1) * min(inset, np.linalg.norm(to) * 0.4) + n * 0.02
                    hit = 0.0
                    dirs = ball + n * 1.001
                    dirs /= np.linalg.norm(dirs, axis=1)[:, None]
                    for d in dirs[:rays]:
                        h = tree.ray_cast(Vector(at), Vector(d), reach)
                        if h[0] is not None:
                            hit += 1 - (h[3] / reach) ** 1.5
                    a = 1 - strength * hit / rays
                    if inside is None or inside(at) is None:
                        a *= ground[0] + (1 - ground[0]) * float(ramp(np.float32(q[1]), 0.0, ground[1]))
                    else:
                        a *= inside(at)
                    a = max(a, floor)
                    # shade goes warm brown, not grey
                    c = np.array([a ** 0.90, a ** 1.0, a ** 1.06])
                    if tint_at:
                        c = c * np.array(tint_at(q, n))
                    seen[key] = c
                c = seen[key] * rgb([tint] * 3 if isinstance(tint, (int, float)) else tint)
                out.append(np.clip(c, 0, 1))
            self.colours.append(out)

    def make(self, name, png, tints=None, part=None):
        """The Blender object: a material a role, all on one image. tints: {role: the colour it wears by default}.
        part: "outside" or "inside" for only those faces (start_inside)."""
        cut = len(self.quads) if self.inner is None else self.inner
        first, last = {None: (0, len(self.quads)), "outside": (0, cut), "inside": (cut, len(self.quads))}[part]
        import bpy
        mesh = bpy.data.meshes.new(name)
        verts, faces, uvs, cols, slots, roles = [], [], [], [], [], []
        W, H = self.sheet.w, self.sheet.h
        for (pts, uv, _, role), cc in zip(self.quads[first:last], self.colours[first:last]):
            i = len(verts)
            if role not in roles:
                roles.append(role)
            slots += [roles.index(role)] * 2
            verts += [(p[0], -p[2], p[1]) for p in pts]
            # cut the way the shade runs, so it does not crease
            lum = [float(c.sum()) for c in cc]
            order = (0, 1, 2, 0, 2, 3) if abs(lum[0] - lum[2]) <= abs(lum[1] - lum[3]) else (0, 1, 3, 1, 2, 3)
            for t in (order[:3], order[3:]):
                faces.append([i + k for k in t])
                uvs += [(uv[k][0] / W, 1 - uv[k][1] / H) for k in t]
                cols += [cc[k] for k in t]
        mesh.from_pydata(verts, [], faces)
        layer = mesh.uv_layers.new(name="UVMap")
        colour = mesh.color_attributes.new("shade", "BYTE_COLOR", "CORNER")
        for i, (u, c) in enumerate(zip(uvs, cols)):
            layer.data[i].uv = u
            colour.data[i].color_srgb = (*[float(x) for x in c], 1.0)
        mesh.color_attributes.active_color = colour
        mesh.polygons.foreach_set("material_index", slots)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        with open(png, "rb") as f:
            size = struct.unpack(">II", f.read(24)[16:])
        image = bpy.data.images.load(by_hand(png, size) or png, check_existing=True)
        for role in roles:
            obj.data.materials.append(painted_material(role, image, (tints or {}).get(role)))
        return obj


def painted_material(role, image, tint=None):
    import bpy
    import oc_build as oc
    m = bpy.data.materials.get(role)
    if m:                                                 # a second part shares it: "painted.001" would be no role at all
        return m
    m = bpy.data.materials.new(role)
    m.use_nodes = True
    m.use_backface_culling = True
    t = m.node_tree
    b = t.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Metallic"].default_value = 0.0
    i = t.nodes.new("ShaderNodeTexImage")
    i.image = image
    out = i.outputs["Color"]
    if tint:                                              # becomes the material's own colour (albedo) in the game
        x = t.nodes.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", "MULTIPLY"
        x.inputs["Factor"].default_value = 1.0
        x.inputs["B"].default_value = (*[oc._linear(float(v)) for v in rgb(tint)], 1.0)
        t.links.new(out, x.inputs["A"])
        out = x.outputs["Result"]
    t.links.new(out, b.inputs["Base Color"])
    return m


def elevation(k, small, side, half, height, ppm, w, h):
    """The model seen square on from one side ("S", "N", "E", "W"), w x h pixels, its own paint and baked shade and no
    sunlight. small: the near sheet (Sheet.small()). Four samples a pixel each way."""
    q = 4
    out = np.zeros((h * q, w * q, 3), np.float32)
    has = np.zeros((h * q, w * q), bool)
    across = {"S": (0, 1), "N": (0, -1), "E": (2, -1), "W": (2, 1)}[side]           # which axis runs to the right, and its sign
    depth = {"S": (2, 1), "N": (2, -1), "E": (0, 1), "W": (0, -1)}[side]
    faces = []
    last = len(k.quads) if k.inner is None else k.inner
    for (pts, uv, _, _), cc in zip(k.quads[:last], k.colours[:last]):
        p = np.array(pts)
        n = np.cross(p[1] - p[0], p[3] - p[0])
        n = n / (np.linalg.norm(n) or 1)
        if n[depth[0]] * depth[1] > 0.5:
            faces.append((p[:, depth[0]].mean() * depth[1], p, uv, cc))
    H, W = small.shape[:2]
    for _, p, uv, cc in sorted(faces, key=lambda f: f[0]):
        u = p[:, across[0]] * across[1] + half
        if max(abs(u[0] - u[3]), abs(u[1] - u[2]), abs(p[0, 1] - p[1, 1]), abs(p[3, 1] - p[2, 1])) > 0.01:      # a gable, a dome: two triangles
            sx, sy = u * ppm * q, h * q - p[:, 1] * ppm * q
            for t in ((0, 1, 2), (0, 2, 3)):
                (xa, xb, xc), (ya, yb, yc) = sx[list(t)], sy[list(t)]
                area = (xb - xa) * (yc - ya) - (xc - xa) * (yb - ya)
                c0, c1 = max(0, int(min(xa, xb, xc))), min(w * q, int(max(xa, xb, xc)) + 1)
                r0, r1 = max(0, int(min(ya, yb, yc))), min(h * q, int(max(ya, yb, yc)) + 1)
                if abs(area) < 1e-6 or c1 <= c0 or r1 <= r0:
                    continue
                gx, gy = np.arange(c0, c1)[None, :] + 0.5, np.arange(r0, r1)[:, None] + 0.5
                kb = ((gx - xa) * (yc - ya) - (xc - xa) * (gy - ya)) / area
                kc = ((xb - xa) * (gy - ya) - (gx - xa) * (yb - ya)) / area
                ks = (1 - kb - kc, kb, kc)
                on = (ks[0] >= -1e-3) & (kb >= -1e-3) & (kc >= -1e-3)
                px = sum(m * uv[i][0] for m, i in zip(ks, t)).astype(int) % W
                py = np.clip(sum(m * uv[i][1] for m, i in zip(ks, t)).astype(int), 0, H - 1)
                shade = sum(m[..., None] * np.asarray(cc[i], np.float32) for m, i in zip(ks, t))
                out[r0:r1, c0:c1][on] = (small[py, px] * shade)[on]
                has[r0:r1, c0:c1] |= on
            continue
        x0, x1, y0, y1 = u[0], u[1], p[0, 1], p[3, 1]
        c0, c1 = max(0, int(round(x0 * ppm * q))), min(w * q, int(round(x1 * ppm * q)))
        r0, r1 = max(0, int(round(h * q - y1 * ppm * q))), min(h * q, int(round(h * q - y0 * ppm * q)))
        if c1 <= c0 or r1 <= r0:
            continue
        a = np.clip(((np.arange(c0, c1) + 0.5) / (ppm * q) - x0) / (x1 - x0), 0, 1)[None, :]
        b = np.clip(((h * q - np.arange(r0, r1) - 0.5) / (ppm * q) - y0) / (y1 - y0), 0, 1)[:, None]
        px = ((uv[0][0] + (uv[1][0] - uv[0][0]) * a).astype(int)) % W
        py = np.clip((uv[0][1] + (uv[3][1] - uv[0][1]) * b).astype(int), 0, H - 1)
        c = [np.asarray(x, np.float32) for x in cc]
        shade = (c[0] * (1 - a)[..., None] + c[1] * a[..., None]) * (1 - b)[..., None] + (c[3] * (1 - a)[..., None] + c[2] * a[..., None]) * b[..., None]
        out[r0:r1, c0:c1] = small[np.broadcast_to(py, (r1 - r0, c1 - c0)), np.broadcast_to(px, (r1 - r0, c1 - c0))] * shade
        has[r0:r1, c0:c1] = True
    for y in range(1, h * q):                                                   # nothing there: carry the edge along, so no gap shows
        gap = ~has[y] & has[y - 1]
        out[y][gap], has[y][gap] = out[y - 1][gap], True
    for y in range(h * q - 2, -1, -1):
        gap = ~has[y] & has[y + 1]
        out[y][gap], has[y][gap] = out[y + 1][gap], True
    return out.reshape(h, q, w, q, 3).mean(axis=(1, 3))


def lamps_of(sheet):
    """The finished sheet as a picture of its windows alone: white where a pane may light, black elsewhere."""
    a = np.zeros((sheet.h, sheet.w, 3), np.float32)
    for r, *b in sheet.lamps:
        u0, v0, u1, v1 = r.uv(*b)
        a[int(v1):math.ceil(v0), int(u0):math.ceil(u1)] = 1
    return a


def far_lamps(r, k, side, half, height, ppm, w, h, crop=None):
    """List the windows of a far picture r: the near model looked at the same way as elevation(), seeing only its panes.
    crop: (x, y) in pixels of r's top left corner in that picture, where r is only part of it."""
    a = elevation(k, lamps_of(k.sheet), side, half, height, ppm, w, h)
    x, y = crop or (0, 0)
    on = a[y:y + r.h, x:x + r.w].min(axis=2) > 0.15
    sx, sy = r.mw / r.w, r.mh / r.h
    for y0 in range(on.shape[0]):
        for x0 in range(on.shape[1]):
            if not on[y0, x0]:
                continue
            x1 = x0
            while x1 < on.shape[1] and on[y0, x1]:
                x1 += 1
            y1 = y0
            while y1 < on.shape[0] and on[y1, x0:x1].mean() > 0.5:
                y1 += 1
            on[y0:y1, x0:x1] = False
            if x1 - x0 > 1 and y1 - y0 > 1:
                r.sheet.lamps.append((r, x0 * sx, r.mh - y1 * sy, x1 * sx, r.mh - y0 * sy))


def far_model(k, name, png, tiers, size=(512, 256), roof=None):
    """The far copy, ready to export. tiers: [(half width, half depth, y0, y1), ...] from the ground up; the last may
    have a fifth number, the half width of its top, for a point. roof: a near piece's Region for the flat tops. East and
    west share a picture. Returns nothing; export_painted(name, ...) next."""
    import oc_build as oc
    small = k.sheet.small()
    W, H = size
    hw, hd, high = max(t[0] for t in tiers), max(t[1] for t in tiers), max(t[3] for t in tiers)
    ppm = min((W - 128) / (4 * hw + 2 * hd), (H - 2 * GUTTER) / high)
    far = Sheet(W, H, ss=1)
    at, h, room = {}, int(high * ppm), W
    for side, half in (("S", hw), ("N", hw), ("W", hd)):
        w = int(2 * half * ppm)
        at[side] = far.place(w, h, w / ppm, h / ppm)
        at[side].px[:] = elevation(k, small, side, w / ppm / 2, h / ppm, ppm, w, h)
        far_lamps(at[side], k, side, w / ppm / 2, h / ppm, ppm, w, h)
        room -= -(-(w + 2 * GUTTER) // 8) * 8
    at["E"] = at["W"]
    top = far.place(room - 2 * GUTTER, h, 1, 1)                                  # what is left over holds the roof
    top.px[:] = rgb("#6b665c")
    if roof:
        a = roof.rect
        cut = small[a[1]:a[1] + a[3], a[0]:a[0] + a[2]]
        top.px[:] = cut[np.linspace(0, a[3] - 1, h).astype(int)][:, np.linspace(0, a[2] - 1, top.w).astype(int)]
    far.save(png)                                                               # (made from the near sheet, or from the painting made of it by hand)
    m = Skin(far)

    def uv(side, a, b, y0, y1):
        r = at[side]
        return r.uv(a + r.mw / 2, y0, b + r.mw / 2, y1)
    for t in tiers:
        a, d, y0, y1 = t[:4]
        b = t[4] if len(t) > 4 else a
        e = b if len(t) > 4 else d
        for side, pts, half in (("S", [(-a, y0, d), (a, y0, d), (b, y1, e), (-b, y1, e)], a), ("N", [(a, y0, -d), (-a, y0, -d), (-b, y1, -e), (b, y1, -e)], a),
                                ("E", [(a, y0, d), (a, y0, -d), (b, y1, -e), (b, y1, e)], d), ("W", [(-a, y0, -d), (-a, y0, d), (-b, y1, e), (-b, y1, -e)], d)):
            m.quad(pts, uv(side, -half, half, y0, y1))
        if len(t) == 4:
            m.up(-a, a, -d, d, y1, top.uv())
    m.colours = [[np.ones(3)] * 4 for _ in m.quads]                              # the shade is in the picture already
    oc.reset()
    m.make(name, png)


def borrow_solid(module, name):
    """Run today's model script as far as its export and keep only its solid shape, so the painted building is walked
    in, bumped into and stood on exactly like the one beside it. Its file and pictures are not written."""
    import bpy
    import oc_build as oc

    class Done(Exception):
        pass
    kept = {}

    def catch(_name, parts, **_):
        kept["parts"] = parts
        raise Done
    was, oc.export = oc.export, catch
    try:
        module.build()
    except Done:
        pass
    finally:
        oc.export = was
    seen, solid, *named = kept["parts"]
    for part in [seen] + named:                           # moving parts are the painted script's own to draw again
        part.bm.free()
        bpy.data.objects.remove(part.obj)
    solid.finish()
    solid.obj.data.materials.clear()
    return solid.obj


def export_painted(name, root, notes):
    """Write the .glb with its image inside and its record. oc_build.export leaves out UVs and corner colours (no
    model had an image before), so this test writes its own."""
    import bpy
    out = os.path.join(root, "mods", "base", "models", name + ".glb")
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_yup=True, export_apply=True,
                              export_materials="EXPORT", export_normals=True, export_texcoords=True,
                              export_vertex_color="ACTIVE", export_image_format="AUTO",
                              export_animations=False, export_cameras=False, export_lights=False)
    rec = measure(out)
    rec.update(model=name, file="mods/base/models/%s.glb" % name, blender=bpy.app.version_string, notes=notes)
    with open(os.path.join(root, "art", "data", name + ".json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2)
    print("OC_BUILD %s: %d triangles drawn in %d surfaces, %d bytes" % (name, rec["triangles_drawn"], rec["surfaces_drawn"], rec["bytes"]))
    sys.stdout.flush()
    return rec


def measure(path):
    """What a .glb holds, read from the file itself."""
    with open(path, "rb") as f:
        data = f.read()
    n = struct.unpack("<I", data[12:16])[0]
    g = json.loads(data[20:20 + n])
    body = data[20 + n + 8:]
    out = {"bytes": len(data), "triangles_drawn": 0, "surfaces_drawn": 0, "triangles_solid": 0, "vertices_drawn": 0, "images": []}
    for node in g["nodes"]:
        if "mesh" not in node:
            continue
        for p in g["meshes"][node["mesh"]]["primitives"]:
            tris = g["accessors"][p["indices"]]["count"] // 3
            if "colonly" in node["name"]:
                out["triangles_solid"] += tris
            else:
                out["triangles_drawn"] += tris
                out["surfaces_drawn"] += 1
                out["vertices_drawn"] += g["accessors"][p["attributes"]["POSITION"]]["count"]
                out.setdefault("attributes", sorted(p["attributes"]))
    out["roles"] = {m["name"]: [round(c, 3) for c in m.get("pbrMetallicRoughness", {}).get("baseColorFactor", [1, 1, 1])[:3]] for m in g.get("materials", [])}
    for im in g.get("images", []):
        v = g["bufferViews"][im["bufferView"]]
        png = body[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
        w, h = struct.unpack(">II", png[16:24])
        out["images"].append({"size": [w, h], "png_bytes": len(png),
                              "video_memory_rgba8_kb": round(sum(max(1, w >> i) * max(1, h >> i) * 4 for i in range(12)) / 1024),
                              "video_memory_bc1_kb": round(sum(max(1, ((w >> i) + 3) // 4) * max(1, ((h >> i) + 3) // 4) * 8 for i in range(11)) / 1024)})
    return out
