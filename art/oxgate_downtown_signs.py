"""The shops' names on Oxgate's back streets, a row of shops at a time: Main Street's own signs, made by its own tool.

Run with:  python art/build.py oxgate_downtown_signs
Writes one model a row, mods/base/models/oxgate_downtown_signs_<square><n or s>.glb, and its record. What each shop is called
and how its sign is painted are ROWS in tools/make_oxgate_downtown.py; how a sign is made is art/oxgate_main_signs.py.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
sys.dont_write_bytecode = True
import oxgate_main_signs as S
import make_oxgate_downtown as D

for name, row, turned, where in D.rows():
    for s in row:
        if s["trade"] == "empty":                           # the last tenant's board, with a notice on it
            S.BY_NAME[s["name"]] = ("tolet", None, "Ask upstairs", "", "", s["sign"])
        else:
            p = [c.strip() for c in s["sign"].split("|")] + [""] * 5
            S.BY_NAME[s["name"]] = (p[0].split(":")[0], (p[0].split(":") + [None])[1], p[1], p[2], p[3], p[4])
    S.signs(name, row, turned, where)
