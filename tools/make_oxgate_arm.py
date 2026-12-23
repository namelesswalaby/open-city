"""Oxgate's smaller arm of water, S1 to S8 (the ring's final drawing), dug a piece at a time.

Its own generator, beside tools/make_oxgate_water.py, so that the arm and the lake can be dug at the same time on two
branches without both rewriting one file: each keeps its own corners, its own earthwork names and its own check.
tools/make_region.py lowers the arm's corners after the lake's and appends its earthworks after the lake's. The map it
writes (mods/base/maps/region.json) is generated: when two branches both change it, merge them and run
`python3 tools/make_region.py` again, never merge the file by hand.

It calls cut_roads() after every road is laid, for the roads the water cuts, and puts cells() in the map's list of
blocks, for what closes them at the bank.

Nothing is dug yet: IN_THE_MAP is False and the four functions change nothing.
"""

IN_THE_MAP = False      # The arm's water, put in the map by tools/make_region.py once its first piece passes its checks.
NAME = "oxgate_arm"     # Earthworks of the arm are named oxgate_arm_* (the lake's are oxgate_water_*).


def lower(H, rivers):
    """Set the arm's corners down to its bed in H, the map's heights by corner, after the lake's. Nothing yet."""
    return None


def earthworks(H, rivers):
    """The arm's earthworks (cuts and their levels), for the map's "earthworks" list. None yet."""
    return []


def cut_roads(ways):
    """The roads the arm cuts, ended at the bank in the map's "ways" (changed in place). None yet."""
    return ways


def cells():
    """The blocks that close those roads' ends, for the map's "cells" list. None yet."""
    return []
