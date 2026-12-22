"""The names round Oxgate's county building: its shops' signs, and the words on the county's, the police's and the fire house's
own blank boards.

Run with:  python art/build.py oxgate_county_signs
Writes mods/base/models/oxgate_downtown_signs_<square><n or s>.glb for each row of shops in tools/make_oxgate_county.py, and
oxgate_county_boards, oxgate_police_boards, oxgate_fire_boards and oxgate_impound_board, each standing where its building does.
How a sign is painted is art/oxgate_main_signs.py's.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.dont_write_bytecode = True
import oxgate_main_signs as S                               # noqa: E402
import make_oxgate_county as C                              # noqa: E402

for name, row, turned, where in C.rows():
    for s in row:
        p = [c.strip() for c in s["sign"].split("|")] + [""] * 5
        S.BY_NAME[s["name"]] = (p[0].split(":")[0], (p[0].split(":") + [None])[1], p[1], p[2], p[3], p[4])
    S.signs(name, row, turned, where)
oc = S.oc
for name, boards in C.BOARDS.items():
    oc.reset()
    page = S.Page(sum(ord(c) * (i + 3) for i, c in enumerate(name)))
    m = S.Model(page)
    for x, y, z, wide, tall, style, face, tint, text, sub in boards:
        S.sign(m, x, y - tall / 2, z - .02, wide, style, face, text, sub, "", S.TINTS[tint], "", len(text), tall=tall, loose=True)
    page.paint()
    m.build(name, "Oxgate: %s. Zero is its building's own. Painted: art/lib/oc_painter_signs.py." % ", ".join(b[8] for b in boards))
