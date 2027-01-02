"""Oxgate country roads, from the January 1 survey. Metres east and south."""
import math

from country_curves import _arc


def tangent(a, b):
    length = math.dist(a, b)
    return tuple((y-x)/length for x, y in zip(a, b))


def line(run, end):
    start = run[-1]
    length = math.dist(start, end)
    if length < 1e-6:
        run[-1] = end
        return
    count = max(1, round(length / 27))
    assert length / count >= 20, (start, end)
    for i in range(1, count):
        run.append(tuple(x+(y-x)*i/count for x,y in zip(start,end)))
    run.append(end)


def curve(points, radius):
    """Use the county's tangent arcs. Keep the two junction leads square."""
    run = [points[0]]
    for a, b, c in zip(points, points[1:], points[2:]):
        _, arc = _arc(b, tangent(b,a), tangent(b,c), radius)
        line(run, arc[0])
        run.extend(arc[1:])
    line(run, points[-1])
    return run


def shape(m, run, rolls):
    """Feather the crests and hollows into the 100 m ground grid."""
    heights = m["heights"]
    ox, oz = heights["origin"]
    rows = heights["rows"]
    at = [0.]
    for a,b in zip(run,run[1:]):
        at.append(at[-1]+math.dist(a,b))
    for station, rise in rolls:
        i = next(i for i,s in enumerate(at) if s > station)
        a,b = run[i-1:i+1]
        dx,dz = tangent(a,b)
        x = a[0]+dx*(station-at[i-1])
        z = a[1]+dz*(station-at[i-1])
        for j in range(math.floor(z/100)-3, math.floor(z/100)+4):
            for k in range(math.floor(x/100)-3, math.floor(x/100)+4):
                u,v = 100*k-50-x,100*j-50-z
                along = abs(u*dx+v*dz)/200
                across = abs(u*dz-v*dx)/220
                if along < 1 and across < 1:
                    weight = (1+math.cos(math.pi*along))*(1+math.cos(math.pi*across))/4
                    rows[j-oz][k-ox] += rise*weight


def apply(m):
    ways = {w["name"]:w for w in m["ways"]}
    west = curve([(-9650,3150),(-9490,3150),(-9250,2880),(-8990,2830),
                  (-8600,3280),(-8240,3450),(-8050,3450)],240)
    east = curve([(-8050,3450),(-7870,3450),(-7600,3700),(-7280,3690),
                  (-7040,3010),(-6760,3010),(-6610,3150),(-6450,3150)],210)
    run = west+east[1:]
    assert [-8050,3450] in ways["col_-5_1"]["run"]
    # Lift the shoulder of the last climb to carry it over the natural
    # dip between the hollow and the crown without a second reversal.
    shape(m, run, [(460, 3.8), (1150, -3.3), (2200, 4.2), (2780, -3.5),
                   (3250, 1.0), (3490, 3.4)])
    ways["row_2_1"].update(run=[[round(x,4),round(z,4)] for x,z in run],
                            speed=13.4,lane_width=3.5,shoulder=.3)

    # Keep the direct line east of the feeder and the turn into the lots.
    shelf = ways["row_1_1"]
    west_end = curve([(-9650, 1550), (-9430, 1550), (-9040, 1710),
                      (-8660, 1710), (-8260, 1550), (-8050, 1550)], 650)
    join = shelf["run"].index([-8050, 1550])
    feeder = shelf["run"].index([-4850, 1550])
    m["ways"].append(dict(shelf, name="row_1_1_lots", run=shelf["run"][feeder:]))
    shelf.update(run=[[round(x, 4), round(z, 4)] for x, z in west_end]
                 + shelf["run"][join+1:feeder+1], lane_width=4.25, shoulder=1.5)

    # The field end moves to the nearest grid corner. The bridge, college
    # frontage and the road down to the launch keep their own places.
    column = ways["col_-2_2"]
    junction = column["run"].index([-3250, 4750])
    fields = curve([(-3450, 3050), (-3450, 3240), (-3110, 3550), (-3050, 3840),
                    (-3310, 4180), (-3250, 4560), (-3250, 4750)], 200)
    shape(m, fields, [(420, 3.6), (750, -1.0), (900, -1.5), (1080, -3.5), (1640, 3.2)])
    m["ways"].append(dict(column, name="east_fields", look=[],
                          run=[[round(x, 4), round(z, 4)] for x, z in fields],
                          speed=13.4, lane_width=3.5, shoulder=.3))
    column["run"] = column["run"][junction:]

    # Turn into the existing approach 100 m east of the bridge's last corner.
    river = curve([(-1650, 4750), (-1650, 4900), (-1880, 5120), (-1870, 5390),
                   (-1525, 5730), (-1525, 6350), (-1650, 6350)], 125)
    shape(m, river, [(430, 3.3), (1210, -2.2), (1410, -0.8)])
    ways["col_-1_2"].update(run=[[round(x, 4), round(z, 4)] for x, z in river],
                            speed=13.4, lane_width=3.5, shoulder=.3)

    # The draw to the lake starts at the end of both roads. Keep that
    # junction, the height of its corner, and the straight western approach.
    launch = curve([(-3250, 8150), (-3250, 8310), (-3590, 8580), (-3620, 8800),
                    (-3330, 9080), (-3250, 9320), (-3250, 9550)], 160)
    # The final 100 m is the launch bank’s original clear approach.
    launch = launch[:-5] + [(-3250, 9450), (-3250, 9550)]
    shape(m, launch, [(400, 3.5), (1030, -3.3), (1240, -0.65)])
    join = column["run"].index([-3250, 8150])
    column["run"] = column["run"][:join] + [[round(x, 4), round(z, 4)] for x, z in launch]
    column.update(speed=13.4, lane_width=3.5, shoulder=.3)


def widen(m):
    """Keep the original centreline and the narrow kit decks, including their banks."""
    ways = {w["name"]: w for w in m["ways"]}

    def split(name, axis, sections):
        road = ways[name]
        run = road["run"]
        start = 0
        pieces = []
        for end, label, wide in sections:
            stop = len(run)-1 if end is None else next(
                i for i, p in enumerate(run) if p[axis] == end)
            assert stop > start
            piece = dict(road, name=label, run=run[start:stop+1])
            if "cut" in road:
                cuts = [[a-start, b-start] for a, b in road["cut"] if start <= a and b <= stop]
                if cuts:
                    piece["cut"] = cuts
                else:
                    del piece["cut"]
            if road.get("look"):
                low, high = run[start][axis], run[stop][axis]
                piece["look"] = [look for look in road["look"]
                                 if low <= look["within"][axis] <= high]
                if not piece["look"]:
                    del piece["look"]
            if wide is True:
                piece.update(lane_width=4.25, shoulder=1.5)
            elif wide:
                lane, shoulder = wide
                piece.update(lane_width=lane, shoulder=shoulder)
            # Give the through routes priority at the field crossings.
            if label in ('west_approach', 'north_row'):
                piece['rank'] = 2
            pieces.append(piece)
            start = stop
        assert start == len(run)-1
        pos = m["ways"].index(road)
        m["ways"][pos:pos+1] = pieces

    for name, (axis, sections) in WIDE_ROADS.items():
        split(name, axis, sections)


# The arm's generator also uses these names for its banks and bridge fills.
WIDE_ROADS = {
    "col_-6_1": (1, [
        (850, "col_-6_1", False), (None, "west_boundary", True)]),
    "col_-5_1": (1, [
        (750, "west_north", False), (4850, "west_approach", True),
        (5050, "west_gate", (4.0, 1.1)), (None, "col_-5_1", False)]),
    "col_-3_1": (1, [
        (750, "col_-3_1", False), (None, "east_feeder", True)]),
    "col_-3_2": (1, [
        (7050, "school_road", True), (7250, "school_gate", (4.0, 1.1)),
        (7450, "school_verge", (3.75, .7)), (None, "col_-3_2", False)]),
    "row_4_1": (0, [
        (-5650, "row_4_1", False), (-5450, "north_verge", (3.75, .7)),
        (-5250, "north_gate", (4.0, 1.1)), (-2150, "north_row", True),
        (None, "county_bridge", False)]),
    "col_-4_2": (1, [
        (750, "state_north", False), (4050, "state_fields", True),
        (4550, "state_bridge", False), (5350, "state_south", True),
        (5550, "state_gate", (4.0, 1.1)), (5750, "state_verge", (3.75, .7)),
        (None, "col_-4_2", False)]),
    "row_3_1": (0, [
        (-7350, "truck_west", True), (-6750, "truck_long", False),
        (-4350, "truck_middle", True), (-3850, "truck_arch", False),
        (-1650, "truck_east", True), (None, "row_3_1", False)]),
}


def arm_ways(name):
    if name not in WIDE_ROADS:
        return [name]
    return [name] + [label for _, label, _ in WIDE_ROADS[name][1] if label != name]
