"""Megacorp's own train car (the PC's item 332): art/metro_car.py run on
mods/base/trains/megacorp_car.json, which keeps the metro car's shape and numbers (so the seats,
standing spots, doors and leaves core/trains.gd reads still fit) and gives the materials its own
colours ("palette": navy body, gold stripe, cream lining, tan leather seats, brass poles).

Writes mods/base/models/megacorp_car.glb, art/data/megacorp_car.json and its pictures.
Run: python art/build.py megacorp_car
"""
import os

CAR_NAME = "megacorp_car"
_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.join(_HERE, "metro_car.py")
with open(_SRC, encoding="utf-8") as _f:
    exec(compile(_f.read(), _SRC, "exec"))
