"""The public road, pad and map pin for A06. Private lanes stay off the through network."""


def approach():
    # Meet the existing ground node westbound on row_-6_1, clear of the raised bridge.
    run = [[950, -9650]]
    for i in range(13):
        t = i / 12
        run.append([round(950 - 164*t*t*(3 - 2*t), 2), -9750 - 25*i])
    run += [[786, -10115], [786, -10150], [786, -10190]]
    return dict(name="north_arrivals", kind="main_street", lanes=2, speed=10, rank=1, run=run)


def court():
    # Leave the Spine alone: it runs past 18 m off, the road the court is built beside, so both are its
    # own ways and neither may cross a face off a ramp (check_earth.py, E2). The approach comes in over
    # the south face, and the second ramp carries it down, 1 in 18 from the land there.
    return dict(name="north_arrivals", ways=["north_arrivals", "north_south"], face=12.0, bare=True, levels=[
        dict(how="set", y=29.5, line=[[738, -10425], [891, -10425], [891, -10091], [738, -10091]]),
        dict(how="set", y=28.0, line=[[738, -10424], [780, -10424], [780, -10348], [738, -10348]])],
        ramps=[dict(width=10, run=[[750, -10379.5, 28.0], [808, -10379.5, 29.5]]),
               dict(width=12, run=[[786, -10085, 30.55], [786, -10104, 29.5]])])


PLACE = dict(name="North Arrivals", at=[843, -10358], kind="station")
