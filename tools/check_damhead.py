"""Survey with tools/damhead_survey.tscn -- --solo --map=base:region
--no-capture --rule=base:traffic=0 --shore-file=res://.test/damhead.csv
then python tools/check_damhead.py .test/damhead.csv [--before previous.csv].
The comparison reads the drawing, never the region's compiled distance grid.
"""
import argparse
from math import ceil, cos, hypot, pi, sin
from pathlib import Path

from make_town_plan import DAMHEAD_LAKE

LINES = [(x, z, u - x, v - z, arm["w"] / 2)
         for arm in DAMHEAD_LAKE for (x, z), (u, v) in zip(arm["run"], arm["run"][1:])]


def distance(x, z):
    def gap(a, b, dx, dz, r):
        along = ((x - a) * dx + (z - b) * dz) / hypot(dx, dz)
        t = max(0., min(1., along / hypot(dx, dz)))
        return hypot(x - a - t * dx, z - b - t * dz) - r
    return min(gap(*line) for line in LINES)


def excluded(x, z):
    # Surveyed works, their 65 m transition, and the separate 90 m inlet to P1.
    return ((5985 <= x <= 7015 and z >= -5715) or
            (6710 <= x <= 6820 and -6060 <= z <= -5630))


def outline():
    for x, z, dx, dz, r in LINES:
        length = hypot(dx, dz)
        n = ceil(length / 10)
        for i in range(n + 1):
            for sign in (-1, 1):
                yield x + dx*i/n, z + dz*i/n, -sign*dz/length, sign*dx/length, r
        n = ceil(2*pi*r / 10)
        for a, b in [(x, z), (x + dx, z + dz)]:
            for i in range(n):
                yield a, b, cos(2*pi*i/n), sin(2*pi*i/n), r


def check(path, before):
    h = [[float(s) for s in line.split(",")] for line in path.read_text().splitlines()]
    assert len(h) == 591 and all(len(row) == 361 for row in h)
    wet = {(i, j) for i, row in enumerate(h) for j, y in enumerate(row) if y < 0}
    start = (230, 340)   # (6400, -5500) inside the pinned launch basin
    todo = [start]
    wet.remove(start)
    while todo:
        i, j = todo.pop()
        for p in ((i-1, j), (i+1, j), (i, j-1), (i, j+1)):
            if p in wet:
                wet.remove(p)
                todo.append(p)

    def sample(x, z):
        u, v = (x - 5250) / 5, (z + 7200) / 5
        i, j = int(u), int(v)
        return sum(h[i+a][j+b] * (1 - abs(u-i-a)) * (1 - abs(v-j-b))
                   for a in (0, 1) for b in (0, 1))

    # Exposed lines and caps. At an overlap another arm may own the outside.
    misses, checks = [], 0
    for a, b, dx, dz, r in outline():
        x, z = a + dx*r, b + dz*r
        if excluded(x, z) or distance(x, z) < -0.01:
            continue
        for t in (-3, 3):
            u, v = x + t*dx, z + t*dz
            if not excluded(u, v) and abs(distance(u, v)) > 2.99:
                checks += 1
                if (sample(u, v) < 0) != (t < 0):
                    misses.append((round(x), round(z)))
    # Reverse direction catches extra lobes, islands and gaps between cells.
    errors = []
    for i, row in enumerate(h):
        for j, y in enumerate(row):
            for u, v in ((1, 0), (0, 1)):
                if i + u >= len(h) or j + v >= len(row):
                    continue
                other = h[i+u][j+v]
                if (y < 0) == (other < 0):
                    continue
                t = y / (y - other)
                x, z = 5250 + (i + t*u)*5, -7200 + (j + t*v)*5
                if not excluded(x, z):
                    errors.append((abs(distance(x, z)), x, z))
    worst = max(errors)
    pins = Path(str(path) + ".pins").read_bytes()
    same = before is None or pins == Path(str(before) + ".pins").read_bytes()
    print(f"{checks} bank probes, {len(misses)} missed {misses[:3]}. "
          f"{len(errors)} crossings, worst {worst[0]:.2f} m at {worst[1]:.1f}, {worst[2]:.1f}. "
          f"{len(wet)} disconnected samples. Protected samples {len(pins.splitlines())}, "
          f"comparison {same if before else 'skipped'}.")
    return checks > 1000 and not misses and len(errors) > 1000 and worst[0] < 3 and not wet and same


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--before", type=Path)
    args = parser.parse_args()
    passed = check(args.path, args.before)
    print("DAMHEAD:", "PASS" if passed else "FAIL")
    raise SystemExit(0 if passed else 1)
