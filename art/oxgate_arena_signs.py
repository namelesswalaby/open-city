"""The names over Oxgate's arena and on its lumber yard: the words on those buildings' own blank boards.

Run with:  python art/build.py oxgate_arena_signs
Writes mods/base/models/oxgate_<building>_boards.glb for each building in tools/make_oxgate_arena.py's BOARDS, each standing where its
building does. How a sign is painted is art/oxgate_main_signs.py's.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.dont_write_bytecode = True
import oxgate_main_signs as S                               # noqa: E402
import make_oxgate_arena as C                              # noqa: E402

for name, boards in C.BOARDS.items():
    S.oc.reset()
    page = S.Page(sum(ord(c) * (i + 3) for i, c in enumerate(name)))
    m = S.Model(page)
    for x, y, z, wide, tall, style, face, tint, text, sub in boards:
        S.sign(m, x, y - tall / 2, z - .02, wide, style, face, text, sub, "", S.TINTS[tint], "", len(text), tall=tall, loose=True)
    page.paint()
    m.build(name, "Oxgate, by the siding: %s. Zero is its building's own. Painted: art/lib/oc_painter_signs.py." % ", ".join(b[8] for b in boards))
