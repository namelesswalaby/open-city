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
    # Leave the Spine alone. Ease into the existing terrain beyond the southern T.
    # A pad beside the station, not a pit (tools/check_earth.py, "works"), and its own road, approach(),
    # drives on to it: the game reads neither key (core/earthworks.gd).
    return dict(name="north_arrivals", kind="works", ways=["north_arrivals"], face=12.0, bare=True, levels=[
        dict(how="set", y=29.5, line=[[738, -10425], [891, -10425], [891, -10091], [738, -10091]]),
        dict(how="set", y=28.0, line=[[738, -10424], [780, -10424], [780, -10348], [738, -10348]])],
        ramps=[dict(width=10, run=[[750, -10379.5, 28.0], [808, -10379.5, 29.5]])])


PLACE = dict(name="North Arrivals", at=[843, -10358], kind="station")
