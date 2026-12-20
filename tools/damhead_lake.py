"""Compile draft 3 into the region's 100 m cells. All distances are world metres."""
from functools import lru_cache
from math import hypot, pi, cos

from make_town_plan import DAMHEAD_LAKE

# One whole row of the old bed, both banks of the rowing cut and the apron.
# The channel joins the surveyed inlet to the valley, upstream of the protected row.
KEEP = (6050, -5650, 6950, -5450)
INLET = {"w": 90, "run": [[6768, -5630], [6760, -6060]]}
STEP = 5
SEGMENTS = [(x, z, u - x, v - z, 1 / ((u - x)**2 + (v - z)**2), a["w"] / 2)
            for a in DAMHEAD_LAKE + [INLET]
            for (x, z), (u, v) in zip(a["run"], a["run"][1:])]


@lru_cache(maxsize=200000)
def distance(x, z):
    """Signed distance to the union along exposed banks and round ends."""
    best = 1e6
    for a, b, dx, dz, inv, radius in SEGMENTS:
        u, v = x - a, z - b
        t = min(1., max(0., (u * dx + v * dz) * inv))
        best = min(best, hypot(u - dx * t, v - dz * t) - radius)
    return best


def shoulder(ways):
    """The north through road rounds the head. Move its T with it."""
    road = next(r for r in ways if r["name"] == "col_5_1")
    for p in road["run"]:
        z = p[1]
        if -7750 < z < -6050:
            assert len(p) == 2 and p[0] == 7950
            t = min(1, (z + 7750) / 800, (-6050 - z) / 800)
            p[0] = round(7950 + 200 * (1 - cos(pi * t)), 1)
    side = next(r for r in ways if r["name"] == "row_-4_3")
    assert side["run"][2] == [8150, -6450]
    del side["run"][:2]
    for a, b in zip(road["run"], road["run"][1:]):
        if -7750 <= a[1] <= -6050:
            for n in range(21):
                assert distance(a[0] + n * (b[0] - a[0]) / 20,
                                a[1] + n * (b[1] - a[1]) / 20) > 200


def basin(heights, old, spec):
    """Leave the south works exactly as built. Restore the abandoned bowl to
    natural ground. Grade the large slopes first, then index the local banks.
    Each shared sample is the same integer on both sides of a cell boundary.
    """
    west, north, east, south = KEEP
    level = spec["level"]
    for i in range(52, 84):
        for j in range(-73, -52):
            x, z = i * 100 - 50, j * 100 - 50
            if west <= x <= east and north <= z <= south:
                around = sum((i + u, j + v) in old for u in (-1, 0) for v in (-1, 0))
                if around == 4:
                    heights[i, j] = spec["bed"]
                elif around:
                    heights[i, j] = max(heights[i, j], spec["rim"])
                continue
            if z >= -5450:
                continue
            d = distance(x, z)
            if d < 200:
                t = min(1., max(0., (d - 30) / 170))
                t = t * t * (3 - 2 * t)
                y = max(spec["bed"], level + .19 * d)
                heights[i, j] = y + t * (max(level + 5, heights[i, j]) - y)

    cells, banks = [], []
    for j in range(-72, -54):
        for i in range(52, 83):
            x, z = i * 100, j * 100
            if west < x < east and north < z < south:
                if (i, j) in old:
                    cells.append([i, j])
                continue
            if distance(x, z) > 175:
                continue
            # Signed decimetres. 21 by 21 incl. the shared last column and row.
            grid = [round(distance(x + u, z + v) * 10)
                    for v in range(-50, 51, STEP) for u in range(-50, 51, STEP)]
            if min(grid) < 1000:
                banks.append([i, j, grid])
            if min(grid) <= 0 or (j == -57 and 61 <= i <= 69) or (j == -56 and i in (60, 70)):
                cells.append([i, j])
    return {"name": "The reservoir", "level": level, "cells": cells,
            "arms": DAMHEAD_LAKE, "inlets": [INLET], "keep": KEEP, "banks": banks,
            "outlet": {"cell": [64, -55], "set": "damhead_outlet"}}
