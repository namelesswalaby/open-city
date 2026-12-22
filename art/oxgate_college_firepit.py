"""The fire pit on the hall green of Oxgate's second college: a ring of stones 1.8 m across, ash and three charred logs.

Run with:  python3 art/build.py oxgate_college_firepit
Zero on the ground at its middle. Solid: `solid-colonly`.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
import oc_build as oc
from oc_game import Build, bl

oc.reset()
m = {n: oc.mat(n, c, rough=0.95) for n, c in {"stone": "#8b8578", "ash": "#4a4642", "char": "#2a2624"}.items()}
b = Build("oxgate_college_firepit")
b.first = m["stone"]
N = 9
for i in range(N):
    a0, a1 = math.tau * i / N, math.tau * (i + 0.94) / N
    b.beam((1.8 * math.cos(a0), 0.12, 1.8 * math.sin(a0)), (1.8 * math.cos(a1), 0.12, 1.8 * math.sin(a1)), 0.42, 0.44 + 0.07 * (i % 3), m["stone"], solid=True)
b.box((0, 0.05, 0), (2.4, 0.08, 2.4), m["ash"])
for a in (0.3, 1.5, 2.6):
    b.beam((-0.8 * math.cos(a), 0.12, -0.8 * math.sin(a)), (0.5 * math.cos(a), 0.45, 0.5 * math.sin(a)), 0.16, 0.16, m["char"])
b.done("The fire pit on the hall green: nine stones in a ring, ash, three charred logs.", shots=(("front", 30, 30), ("back", 210, 30)), middle=bl((0.0, 0.2, 0.0)))
