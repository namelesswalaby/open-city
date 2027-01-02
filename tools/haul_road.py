"""NAM-193, the mill frontage and fields south of the truck road."""
import math

# Tangents and radii from the approved survey. Keep the field mouths as
# places, even when a draft sample is just beside one.
SLOPE = 23 / 85
MOUTHS = (2750, 3150, 4750, 5150, 6350)


def arc(run, survey, centre, radius, start, stop):
    """Short chords for paving and traffic, longer intervals for junctions."""
    spans = math.ceil(radius * abs(stop - start) / 42)
    chords = math.ceil(math.degrees(abs(stop - start)) / (2.4 * spans))
    for n in range(1, spans * chords + 1):
        angle = start + (stop - start) * n / (spans * chords)
        run.append([round(centre[0] + radius * math.cos(angle), 5),
                    round(centre[1] + radius * math.sin(angle), 5)])
        if n % chords == 0:
            survey.append(len(run) - 1)


def straight(run, survey, end):
    start = run[-1]
    count = math.ceil(math.dist(start, end) / 80)
    for n in range(1, count + 1):
        run.append([round(a + (b - a) * n / count, 5) for a, b in zip(start, end)])
        survey.append(len(run) - 1)


def mouth(x):
    return [x, round(7720 - (x - 2750) * SLOPE, 5)]


def apply(m):
    # At a T the land under the side arm also pulls on the through road.
    # Ease the three short lips where that pull ends, within the same domes.
    heights = m["heights"]
    ox, oz = heights["origin"]
    for i, j, y in ((64, 64, 50.0), (65, 64, 51.0),
                    (64, 68, 48.0), (65, 68, 48.9),
                    (95, 64, 57.1), (96, 64, 56.1)):
        heights["rows"][j-oz][i-ox] = y
    ways = m["ways"]
    by_name = {w["name"]: w for w in ways}
    row = by_name["row_5_2"]
    template = {k: v for k, v in row.items() if k not in ("name", "run")}
    wide = dict(template, lane_width=4.25, shoulder=1.5)
    farm = dict(template, speed=14, lane_width=3.5)

    def road(name, start, style=farm):
        w = dict(style, name=name, run=[start], survey=[0])
        ways.append(w)
        return w["run"], w["survey"]

    # Keep the west approaches and the eastern grid until the hill road.
    east = [p for p in row["run"] if 4750 <= p[0] <= 9350]
    row["run"] = [p for p in row["run"] if p[0] <= 1850]
    row.update(wide)
    # Closing the old southern loop leaves an ordinary bend, not a junction.
    survey = list(range(len(east)))
    arc(east, survey, (9350, 7750), 200, math.pi / 2, 0)
    ways.append(dict(wide, name="row_5_2_east", run=east, survey=survey))
    row = by_name["row_4_2"]
    east = [p for p in row["run"] if p[0] >= 6350]
    row["run"] = [p for p in row["run"] if p[0] <= 1550]
    row.update(wide)
    ways.append(dict(wide, name="row_4_2_east", run=east))

    # The southern return replaces the old eastward run and its corner.
    by_name["row_6_2"]["run"] = [p for p in by_name["row_6_2"]["run"] if p[0] <= 4750]
    for name, end in (("col_5_2", 7950), ("col_6_2_south", 7750)):
        by_name[name]["run"] = [p for p in by_name[name]["run"] if p[1] <= end]
    # Carry the shoulder through the bend to the first junction.
    column = by_name["col_6_2_south"]
    approach = [p for p in column["run"] if p[1] >= 6350]
    column["run"] = [p for p in column["run"] if p[1] <= 6350]
    ways.append(dict(wide, name="east_field_approach", run=approach))

    run, survey = road("haul_road", [1850, 7950], wide)
    angle = math.atan(SLOPE)
    straight(run, survey, [1874.748175, 7950])
    arc(run, survey, (1874.748175, 7760), 190, math.pi / 2, math.pi / 2 - angle)
    for x in MOUTHS:
        straight(run, survey, mouth(x))
    straight(run, survey, [6932.20736, 6588.343891])
    arc(run, survey, (6882.580301, 6404.939543), 190, math.pi / 2 - angle, math.atan(15 / 22))
    straight(run, survey, [7150, 6350])

    for name, x, z in (("col_2_2", 3150, 7550), ("col_3_2", 4750, 7150),
                       ("col_4_3", 6350, 6650)):
        w = by_name[name]
        # The truck road is the first junction south of the protected rail crossings.
        field = [p for p in w["run"] if 4750 <= p[1] <= z]
        w["run"] = [p for p in w["run"] if p[1] <= 4750]
        run, survey = road("north_field_%d" % x, field[0])
        run.extend(field[1:])
        survey.extend(range(1, len(run)))
        straight(run, survey, mouth(x))

    run, survey = road("south_field_2750", mouth(2750))
    straight(run, survey, [2750, 9550])
    row = by_name["row_6_2"]["run"]
    assert [2750, 9550] in row
    run, survey = road("south_field_5150", [4750, 9550])
    straight(run, survey, [4940, 9550])
    arc(run, survey, (4940, 9340), 210, math.pi / 2, 0)
    straight(run, survey, [5150, 9300])
    straight(run, survey, [5150, 7950])
    straight(run, survey, mouth(5150))

    run, survey = road("south_mill_road", [7150, 5650])
    straight(run, survey, [7150, 6350])

    # Let the game's country rules fill the old road beds and clear the new
    # shoulders. The town's reserved squares still take precedence.
    m["country"]["lands_within"]["in"].extend([
        [15, 63, 72, 96], [31, 48, 64, 62], [70, 57, 72, 62],
        [47, 95, 96, 96], [79, 80, 80, 94], [95, 80, 96, 94],
    ])
