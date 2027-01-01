"""The names round Oxgate's library and Market Road: its shops' signs, and the words on the boatyard store's own blank board.

Run with:  python art/build.py oxgate_market_signs
Writes mods/base/models/oxgate_market_signs_<square><n, s, e or w>.glb for each row of shops in tools/make_oxgate_market.py,
and the boards in its BOARDS, each standing where its building does. How a sign is painted is art/oxgate_main_signs.py's.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.dont_write_bytecode = True
import oxgate_main_signs as S                               # noqa: E402
import make_oxgate_market as K                              # noqa: E402

for name, row, turned, where in K.rows():
    for s in row:
        p = [c.strip() for c in s["sign"].split("|")] + [""] * 5
        S.BY_NAME[s["name"]] = (p[0].split(":")[0], (p[0].split(":") + [None])[1], p[1], p[2], p[3], p[4])
    S.signs(name, row, turned, where)
oc = S.oc
for name, (_, boards) in K.BOARDS.items():
    oc.reset()
    page = S.Page(sum(ord(c) * (i + 3) for i, c in enumerate(name)))
    m = S.Model(page)
    for x, y, z, wide, tall, style, face, tint, text, sub in boards:
        S.sign(m, x, y - tall / 2, z - .02, wide, style, face, text, sub, "", S.TINTS[tint], "", len(text), tall=tall, loose=True)
    page.paint()
    m.build(name, "Oxgate: %s. Zero is its building's own. Painted: art/lib/oc_painter_signs.py." % ", ".join(b[8] for b in boards))
