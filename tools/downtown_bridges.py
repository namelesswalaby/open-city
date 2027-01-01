"""The downtown crossing. Stations run out from the crossing along each arm."""
import bisect
import cmath
import math



def maker():
    """The map's maker, read when it is used: make_region reads this file while it is still loading itself."""
    import make_region
    return make_region

ARMS = ("west", "north", "east", "south")
EXITS = (465, 465, 465, 539)
ENTRIES = (575, 465, 575, 465)
# Distance beside the motorway, including the taper. The three short lanes
# end before the street bridges. The north and west slips share their forks.
OUT = ((175, 84), (133, 91), (335, 91), (335.5, 91))
IN = ((57, 57), (140, 100), (558, 183), (558, 183))
OFFSET = 19.5
EDGE = 12.5
RADIUS = 275
SPIRAL = 60
LEVELS = (15.55, 22.35)
GRADE = 0.049
EASING = 18


def unit(v):
    return v / abs(v)


def ease(t):
    t = max(0, min(1, t))
    return t * t * (3 - 2 * t)


def stations(length, step):
    count = math.ceil(length / step)
    return [length * n / count for n in range(count + 1)]


class Arm:
    def __init__(self, road, base, sign, land):
        self.road, self.base, self.sign, self.land = road, base, sign, land
        self.curve = maker().Curve([p[:2] for p in road["run"]])
        self.direction = self.tangent(0)

    def tangent(self, s):
        return self.sign * complex(*self.curve.tan(self.base + self.sign * s))

    def point(self, s, offset):
        at = self.base + self.sign * s
        c = self.curve
        across = unit(complex(*c.at(at + 18)) - complex(*c.at(at - 18)))
        return complex(*c.at(at)) + 1j * offset * self.sign * across

    def height(self, s):
        k, at = self.curve._seg(self.base + self.sign * s)
        a, b = self.road["run"][k:k + 2]
        if len(a) == len(b) == 3:
            t = (at - self.curve.s[k]) / (self.curve.s[k + 1] - self.curve.s[k])
            return a[2] + (b[2] - a[2]) * t
        return self.land(self.curve.at(at))

    def join(self, s, leaving):
        direction = -self.sign if leaving else self.sign
        place = bisect.bisect_right(self.curve.s, self.base + self.sign * s) - 1
        if self.sign > 0:
            place += 1
        return {"end": "first" if leaving else "last", "way": self.road["name"],
                "place": place, "side": "right" if direction > 0 else "left"}


def sweep(a, b):
    """The approved arc, with curvature changing linearly over the two spirals."""
    u, v = a.direction, b.direction
    angle = -cmath.phase(v / -u)
    length = RADIUS * angle + SPIRAL

    def heading(s):
        if s < SPIRAL:
            return s * s / (2 * RADIUS * SPIRAL)
        if s > length - SPIRAL:
            return angle - (length - s) ** 2 / (2 * RADIUS * SPIRAL)
        return (s - SPIRAL / 2) / RADIUS

    curve = [0j]
    samples = stations(length, 3)
    for start, end in zip(samples, samples[1:]):
        curve.append(curve[-1] - (end - start) * u * cmath.exp(-1j * heading((start + end) / 2)))
    delta = b.point(0, OFFSET) - a.point(0, -OFFSET) - curve[-1]
    start = a.point(0, -OFFSET) + u * (delta / v).imag / (u / v).imag
    return [start + p for p in curve]


def lead(arm, station, side, end):
    start = arm.point(station, side * OFFSET)
    length = abs(end - start)
    a = arm.tangent(station) * length
    b = arm.direction * length
    return [start + (end - start) * ease(t) - a * t * (1 - t) ** 2 + b * t * t * (1 - t)
            for t in stations(1, 3 / length)]


def rise(s, difference):
    """Ease the slope at the foot and the crest, keeping the middle at GRADE."""
    length = difference / GRADE + EASING
    if s < EASING:
        return GRADE * s * s / (2 * EASING)
    if s < length - EASING:
        return GRADE * (s - EASING / 2)
    return difference - GRADE * max(0, length - s) ** 2 / (2 * EASING)


def lane(arm, start, side, sizes):
    length, taper = sizes
    parallel = length - taper
    distances = stations(parallel, 36)[:-1] if parallel else []
    distances += [parallel + d for d in stations(taper, 30)]
    if taper == 57:
        # Keep the last 21 m nearly parallel at the short west merge.
        distances = [0, 36, 57]
    points = []
    for d in distances:
        # Stay within the measured shoulder until the fork.
        offset = 18.95 - (18.95 - EDGE) * ease((d - parallel) / taper)
        if d == distances[-2]:
            offset = EDGE + 0.75
        p = arm.point(start + d, side * offset)
        points.append([round(p.real, 3), round(p.imag, 3)])
    return points


def left(arms, i):
    j = (i + 1) % 4
    a, b = arms[i], arms[j]
    start, end = EXITS[i], ENTRIES[j]
    arc = sweep(a, b)
    approach = lead(a, start, -1, arc[0])
    departure = lead(b, end, 1, arc[-1])
    path = approach[:-1] + arc + departure[-2::-1]
    curve = maker().Curve([(p.real, p.imag) for p in path])
    top = LEVELS[i % 2]
    y0, y1 = a.height(start), b.height(end)
    # The land at the fork is level with the adjoining carriageway.
    if i == 3:
        # The built land at the fork is 6.438 m (sampled on the approach).
        y0 = 6.44
    # Use the fine curve for the survey, then set out the deck at bent spacing.
    run = lane(a, start, -1, OUT[i])[:0:-1]
    marks = stations(curve.length, 30)
    if i == 3:
        # Put the joints away from the highway places and leave clear
        # footing either side of the crossings.
        marks[9:15] = [275, 305, 335, 367, 389, 410]
        marks[19:24] = [570, 600, 630, 660, 690]
    for s in marks:
        x, z = curve.at(s)
        if s == 0:
            # Keep the fork inside the measured parallel lane.
            fork = a.point(start, -18.95)
            x, z = fork.real, fork.imag
        y = y0 + rise(s, top - y0) + rise(curve.length - s, top - y1) - (top - y1)
        run.append([round(x, 3), round(z, 3), round(y, 4)])
    run.extend(lane(b, end, 1, IN[j])[1:])
    return {"name": f"downtown_{ARMS[i]}_to_{ARMS[j]}", "kind": "ramp", "one_way": True,
            "speed": 15.6, "rank": 1, "lanes": 1, "shoulder": 2.515, "run": run,
            "joins": [a.join(start + OUT[i][0], True), b.join(end + IN[j][0], False)]}


def apply(m):
    roads = {w["name"]: w for w in m["ways"]}
    ns, ew = roads["north_south"], roads["east_west"]
    for p in ns["run"]:
        if len(p) == 3 and -36 <= p[1] <= 344.3:
            p[2] = round(p[2] + 0.25 * ease(min(p[1] + 35.6, 344.3 - p[1]) / 160), 3)
    curves = {w["name"]: maker().Curve([p[:2] for p in w["run"]]) for w in (ns, ew)}
    _, x, _, z, _ = min(maker().crossings(curves), key=lambda c: math.dist(c[4], (398, 164)))
    h = m["heights"]
    ox, oz = h["origin"]
    grid = {(ox + i, oz + j): y for j, row in enumerate(h["rows"]) for i, y in enumerate(row)}
    land = lambda p: maker().game_land(grid, p)
    arms = [Arm(ew, x, -1, land), Arm(ns, z, -1, land),
            Arm(ew, x, 1, land), Arm(ns, z, 1, land)]
    m["ways"].append(left(arms, 3))
