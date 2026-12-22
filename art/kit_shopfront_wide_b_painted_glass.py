"""`kit_shopfront_wide_b_painted` with shop windows you can see through: kit_shopfront_wide_b_painted_glass.

Painting, shape and solid are kit_shopfront_wide_b_painted.py's, which is not changed. As on the 20 m and 25 m shops
(art/lib/oc_painter_main.py): the shop windows are cut out, `glass` is one surface with an empty at each pane, and behind
it stand a shelf, boxes of goods and the room. The goods and a lit ceiling need more room, so this one has an image of its own (the same brushes, 64 px taller).

Run with:  python3 art/build.py kit_shopfront_wide_b_painted_glass
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "lib"))
sys.dont_write_bytecode = True
import kit_shopfront_wide_b_painted as T
import oc_painter as op
import oc_painter_main as M

NAME = "kit_shopfront_wide_b_painted_glass"
ROOT = os.path.dirname(HERE)
PNG = os.path.join(HERE, "data", NAME + "_sheet.png")


class Front(M.Front):
    """The painted shop's faces, with its two display windows as glass."""

    def face(self, o, du, dv, uv, us=(), vs=(), tint=1.0, role="painted"):
        # what shows the shop window from indoors is left out; open_up() makes the frame and the wall between
        if self.inner is not None:
            f = self.p["display"].uv()
            if f[0] - 0.01 <= min(uv[0], uv[2]) and max(uv[0], uv[2]) <= f[2] + 0.01 and uv[3] >= f[3] - 0.01 and uv[1] <= f[1] + 0.01:
                self.hidden.append((M.np.array(o, float), M.np.array(du, float), dv[1], "inwin"))
                return
        super().face(o, du, dv, uv, us, vs, tint, role)


def goods(s, p):
    """The pieces only the see-through front shows, added to the painted shop's pieces."""
    class Into:
        sheet = s

        def add(self, name, px, metres, brush, label=None, **_):
            r = p[name] = s.place(*px, *metres, name=label or name)
            r.__class__, r.own = M.Brush, (r.X, r.Y)
            brush(r)
    M.window_goods(Into(), "home")
    Into().add("lamps", (52, 52), (2.4, 2.4), lambda r: M.lit_ceiling(r, "#e9ddc0", True), label="ceiling with a light")


def paint():
    s = op.Sheet(512, 960, ss=4, seed=1911)                  # 64 px taller than the painted one's: the goods need the room
    p = T.front(s)
    p.update(shelves=T.shelves(s), rear=T.back_window(s), roof=T.roof(s), floor=T.floor(s), counter=T.counter(s), step=T.step(s), brick=T.party_brick(s))
    p.update(T.swatches(s))
    goods(s, p)
    for n in ("display", "display2"):                        # what of each window is glass, and its bar
        r = p[n]
        r.opening = (0.07, r.mw - 0.07, 0.72, 2.88)
        r.bars, r.rails = [r.mw / 2 + (0.03 if n == "display" else -0.03)], []
    # the windows that light: without the shop's two, which are real glass here
    s.lamps = [q for q in s.lamps if q[0] is not p["display"] and q[0] is not p["display2"]]
    s.save(PNG)                                              # its own image; the painted shop's files are not touched
    with open(os.path.join(HERE, "data", NAME + "_lit.json"), encoding="utf-8") as f:
        windows = next(iter(json.load(f)["models"].values()))["lit"]["windows"]
    return s, p, windows


def build():
    s, p, windows = paint()
    p["room"] = p["shelves"]
    solid = op.borrow_solid(__import__("kit_shopfront_wide_b"), NAME)
    T.Skin = lambda sheet: Front(sheet, p, NAME, 30, 12.0)
    M.NOW_GLASS = True                                       # Front reads it as it is made
    k = T.shape(s, p)
    k.room_box = (-5.70, 5.70, 0.104, 4.16, -14.70, 14.82)
    k.open_up()
    # the painted one's side walls stop 12 cm short of the front; with windows to see through, close that
    sliver = p["shelves"].uv(0.0, 0.0, 0.12, 4.08)
    k.east(14.70, 14.82, 0.104, 4.16, -5.66, sliver)
    k.west(14.70, 14.82, 0.104, 4.16, 5.66, sliver)
    # one tile of ceiling with a light on it, just under the boards
    k.down(-1.2, 1.2, 5.0, 7.4, 4.155, p["lamps"].uv())
    k.thin = set()                                           # (M.Front keeps a flag here, the plain bake a list)
    op.Skin.bake(k, strength=0.58, inside=T.inside, tint_at=T.sun_and_soot)
    k.make(NAME, PNG, tints={"wall": "#b0705a"}, part="outside")
    room = k.make("inside", PNG, part="inside")
    M.more_goods(k, room)
    M.glass_make(k)
    solid.name = "solid-colonly"
    op.export_painted(NAME, ROOT, "kit_shopfront_wide_b_painted with see-through shop windows: `glass` is one surface, `glass_clear`, with an empty "
                      "at each pane (pane_*); show `inside` whenever this model is shown. Window goods: UV %s, UV2 %s, third UV %s. Same solid shape as today's model."
                      % tuple(M.SETS[(M.SETS.index("home") + i) % 3] for i in range(3)))
    M.write_lit(NAME, (s.w, s.h), *M.lit_of(p, type("L", (), {"lit_glass": windows, "lit": windows})(), True))
    print("OC_BUILD   outside %d, inside %d, glass %d" % (2 * k.inner, 2 * (len(k.quads) - k.inner), 2 * len(k.panes)))
    M.clean()                                                # the far copy, made from the painted shop's own image
    painted, parts = T.paint()
    T.Skin = op.Skin
    T.far(NAME + "_far", painted, parts)


if __name__ == "__main__":
    build()
