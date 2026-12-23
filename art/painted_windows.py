"""Where each painted building's windows are in its picture, worked out by its own painter, for lighting them at night.

The painter's scripts (art/*_painted.py) are run as they are, but nothing is written: each sheet of glass they paint is
noted, panes of one window are given one number, and the picture they made is compared with the one inside the built
.glb. A model whose picture is not the same is refused, because its lights would land on the bricks.
A far version's windows are found by drawing it once more for each window with only that window white, so a window
lit near by is the same one lit from the end of the street.

    blender --background --factory-startup --python art/painted_windows.py -- SCRIPT OUT.json [ART_FOLDER]

Then `python tools/make_painted_json.py` puts the results in mods/base/painted.json, which the game reads.
"""
import json
import os
import runpy
import struct
import sys
import unittest.mock

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(os.path.dirname(HERE), "mods", "base", "models")
ROOM = 255                                                  # the shop's own walls and ceiling: always on at night, and softer
ROOMS = ("room", "tin", "floor", "counter", "shelf", "shelves")
NEAR = 0.32                                                 # panes closer than this (m) are one window

script, out = sys.argv[sys.argv.index("--") + 1:][:2]
out = os.path.abspath(out)
art = os.path.abspath((sys.argv[sys.argv.index("--") + 1:] + [HERE])[2])
for p in (art, os.path.join(art, "lib")):
    sys.path.insert(0, p)
sys.dont_write_bytecode = True
import numpy as np
import oc_painter as op
try:
    import oc_painter_main as M
except ImportError:
    M = None

# glass painted by a script's own strokes, not by pane() or display(): the piece's size in metres, then the glass on it
OWN_GLASS = {"kit_shopfront_wide_b_painted": {(3.64, 3.54): (0.07, 0.72, 3.57, 2.88)}}
OWN_ROOMS = {"kit_shopfront_wide_b_painted": [(5.88, 4.08), (2.1, 1.0)]}
glass, sheets, found, rooms = [], {}, {}, []               # glass: (region, x0, y0, x1, y1) in metres


def noting(f, box):
    def g(r, *a, **k):
        glass.append((r, *box(r, a, k)))
        return f(r, *a, **k)
    return g


op.pane = noting(op.pane, lambda r, a, k: a[:4])
if M:
    M.pane = noting(M.pane, lambda r, a, k: a[:4])
    M.scene = noting(M.scene, lambda r, a, k: a[1:5])       # behind a shop window's glass: display() calls it with the glass's own edges
    M.pictures = lambda *a, **k: None


def rect_of(r):
    if getattr(r, "home", None):
        big, x, y = r.home
        b = rect_of(big)
        return (b[0] + x, b[1] + y, r.w, r.h)
    if hasattr(r.sheet, "pack") and not getattr(r.sheet, "packed", True):
        r.sheet.pack()
    return r.rect


def windows(sheet):
    """[(x0, y0, x1, y1, number)] in the sheet's pixels: panes of one piece that nearly touch share a number."""
    mine = [g for g in glass if g[0].sheet is sheet]
    n = list(range(len(mine)))

    def top(i):
        while n[i] != i:
            i = n[i]
        return i
    for i, a in enumerate(mine):
        for j, b in enumerate(mine[:i]):
            if rect_of(a[0]) == rect_of(b[0]) and max(a[1], b[1]) - min(a[3], b[3]) < NEAR and max(a[2], b[2]) - min(a[4], b[4]) < NEAR:
                n[top(i)] = top(j)
    names = {t: k + 1 for k, t in enumerate(sorted({top(i) for i in range(len(mine))}))}
    res = []
    for i, (r, x0, y0, x1, y1) in enumerate(mine):
        x, y, w, h = rect_of(r)
        px = [x + max(0, x0) / r.mw * w, y + h - min(r.mh, y1) / r.mh * h, x + min(r.mw, x1) / r.mw * w, y + h - max(0, y0) / r.mh * h]
        res.append([int(round(v)) for v in px] + [names[top(i)]])
    return res


def white(sheet, rects):
    """The sheet as it would look finished, all black with `rects` white."""
    full = np.zeros((sheet.h, sheet.w, 3), np.float32)
    for x0, y0, x1, y1, _ in rects:
        full[y0:y1, x0:x1] = 1.0
    return full


def boxes(on):
    """The separate patches of a mask, each as the box round it."""
    left, res = on.copy(), []
    for y, x in np.argwhere(on):
        if not left[y, x]:
            continue
        todo, seen = [(y, x)], []
        left[y, x] = False
        while todo:
            b, a = todo.pop()
            seen.append((b, a))
            for q, p in ((b + 1, a), (b - 1, a), (b, a + 1), (b, a - 1)):
                if 0 <= q < on.shape[0] and 0 <= p < on.shape[1] and left[q, p]:
                    left[q, p] = False
                    todo.append((q, p))
        ys, xs = [s[0] for s in seen], [s[1] for s in seen]
        if len(seen) >= 3:
            res.append([int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1])
    return res


def pictures_in(name):
    """The pictures inside the built model (one with see-through glass has a second, for the panes)."""
    f = os.path.join(MODELS, name + ".glb")
    if not os.path.isfile(f):
        return []
    b = open(f, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j = json.loads(b[20:20 + n])
    res = []
    for i in j.get("images", []):
        v = j["bufferViews"][i["bufferView"]]
        o = 28 + n + v.get("byteOffset", 0)
        res.append(b[o:o + v["byteLength"]])
    return res


own_place = getattr(op.Sheet, "place", None)
own_pieces = []


def place(self, w, h, mw, mh, *a, **k):
    r = own_place(self, w, h, mw, mh, *a, **k)
    g = OWN_GLASS.get(script, {}).get((mw, mh))
    if g:
        glass.append((r, *g))
    if (mw, mh) in OWN_ROOMS.get(script, []):
        own_pieces.append(r)
    return r


if own_place:
    op.Sheet.place = place
masks, masking = [], [None]                                # masking: (the near sheet, what it looks like with one window white)
own_save, own_small = op.Sheet.save, op.Sheet.small


def small(self, *a, **k):
    return masking[0][1] if masking[0] and masking[0][0] is self else own_small(self, *a, **k)


op.Sheet.small = small


def pixels(data):
    """A picture's pixels, whoever wrote the file: the export may pack the same picture another way."""
    import bpy
    f = out + ".look.png"
    with open(f, "wb") as h:
        h.write(data)
    i = bpy.data.images.load(f, check_existing=False)
    a = np.array(i.pixels[:], np.float32)
    bpy.data.images.remove(i)
    os.remove(f)
    return a


def differ(a, b, size, rects):
    """How far apart two pictures are, 0 to 1: the worst of the whole of them and of each window by itself. (The palette
    settles a little differently from one run to the next, so a few pixels a shade apart are no difference.)"""
    a, b = pixels(a), pixels(b)
    if a.shape != b.shape:
        return 1.0
    d = np.abs(a - b).reshape(-1, 4).max(axis=1)
    if d.size != size[0] * size[1]:                               # saved smaller than the sheet its windows are measured on
        f = int(round((size[0] * size[1] / d.size) ** 0.5))
        size, rects = [v // f for v in size], [[v // f for v in q[:4]] for q in rects]
    d = d.reshape(size[1], size[0])[::-1]
    return float(max([d.mean()] + [d[q[1]:max(q[3], q[1] + 1), q[0]:max(q[2], q[0] + 1)].mean() for q in rects]))


def save(self, path, *a, **k):
    if masking[0]:                                          # a far picture, drawn with one window white
        masks.append((self.small() if hasattr(self, "small") else self.px)[..., 0].copy())
        return
    here = out + "." + os.path.basename(path)
    own_save(self, here, *a, **k)
    sheets[path] = (self, here, k.get("shrink", 1))


op.Sheet.save = save
near_of = {}                                                # a sheet -> its windows


def far_like(own):
    def g(k, name, *a, **kw):
        r = own(k, name, *a, **kw)
        ks = k.sheet
        rects = near_of.setdefault(id(ks), windows(ks))
        was, k.colours = k.colours, [[np.ones(3)] * 4 for _ in k.quads]
        args = list(a)
        if own.__name__ == "far_shop":
            args[2] = np.ones(3)                            # (high, para, wall, notes): the wall's colour out of the way
        lit, size = [], None
        for n in sorted({q[4] for q in rects}):
            masking[0] = (ks, white(ks, [q for q in rects if q[4] == n]))
            del masks[:]
            own(k, name, *args, **kw)
            m = masks[0]
            size = [m.shape[1], m.shape[0]]
            lit += [b + [n] for b in boxes(m > 0.5) if 2 * (b[2] - b[0]) * (b[3] - b[1]) < m.size]      # (half the picture or more is the bare paper round the faces, not a window: the bank tower's whole far wall lit as one)
        masking[0] = None
        k.colours = was
        far_name = name if name.endswith("_far") else name + "_far"
        found[far_name] = {"image": size, "windows": lit, "same": None}
        return r
    return g


if M:
    M.far_shop = far_like(M.far_shop)
op.far_model = far_like(op.far_model)
made = []


def exported(name, *a, **k):
    if not masking[0]:
        made.append((name, worn[name]))
    return {"roles": {}, "triangles_drawn": 0, "surfaces_drawn": 0, "bytes": 0}


op.export_painted = exported
worn = {}                                                   # a model's name -> the picture it wears
def make(self, name, png, *a, **k):                         # no shapes wanted, only the pictures
    worn[name] = png
    return unittest.mock.MagicMock()                        # (whatever a script does to the shape after)


op.Skin.make = make
if M and hasattr(M, "Atlas"):
    own_paint = M.Atlas.paint

    def paint(self):
        p = own_paint(self)
        rooms.extend((p[n].sheet, rect_of(p[n])) for n in ROOMS if n in p)
        return p
    M.Atlas.paint = paint
os.environ.setdefault("OC_ONLY", ",_b,_c")
runpy.run_path(os.path.join(art, script + ".py"), run_name="__main__")

bad = 0
for name, path in made:
    sheet, here, shrink = sheets[path]
    if name not in found:
        base = near_of.setdefault(id(sheet), windows(sheet))
        rects = [list(q) for q in base]
        rects += [[q[0], q[1], q[0] + q[2], q[1] + q[3], ROOM] for q in (rect_of(r) for r in own_pieces if r.sheet is sheet)]
        rects += [[x, y, x + w, y + h, ROOM] for s, (x, y, w, h) in rooms if s is sheet]
        found[name] = {"image": [sheet.w, sheet.h], "windows": rects}      # (a sheet saved smaller: the same places)
    mine, at = open(here, "rb").read(), found[name]
    off = min([1.0] + [0.0 if mine == built else differ(mine, built, at["image"], at["windows"]) for built in pictures_in(name)])
    same = off < 0.05
    found[name]["same"] = same
    bad += not same
    print("OC_BUILD %s: %d panes in %d windows, its picture %s" % (name, len(found[name]["windows"]), len({q[4] for q in found[name]["windows"]}), "the same as the built one (%.3f)" % off if same else "NOT THE SAME (%.3f): refused" % off))
json.dump(found, open(out, "w"))
