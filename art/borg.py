"""Borg's mark alone (the PC's item 378): a steel gatehouse with two towers on a red field, in a
heavy steel plate, 1 m tall, facing the front (-Y here, the game's +Z, south when stood
unturned). For a modder's sign, a works gate or a prop. Drawn by art/lib/borg_badge.py, which
the Borg 220 (art/borg220.py) uses too, in the colours of mods/base/brands/borg.json.

Run with:  python art/build.py borg
Writes mods/base/models/borg_mark.glb and art/data/borg_mark.json, and its pictures.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
import borg_badge

oc.reset()
m = borg_badge.materials(oc)
mark = oc.Part("borg_mark", (0, 0, 0))
borg_badge.badge(mark, (0, 0, 0.5), 1.0, m, face=-1, depth=0.06)
record = oc.export("borg_mark", [mark], notes="Borg's mark: a gatehouse on a red field in a steel plate, 1 m tall, its back at y 0, facing -Y (the game's +Z).")
oc.preview("borg_mark", record["size_m"], shots=(("front", 0, 0), ("side", 50, 10)))
