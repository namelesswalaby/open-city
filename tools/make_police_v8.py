"""Generate only the police cars' V8 loop (NOW.md item 642: walaby, 2026-12-18, "the cop car still sounds like a lawn
mower"). Run python tools/make_police_v8.py; writes mods/base/sounds/police_v8.wav.

A pursuit sedan's V8, recorded at 2400 rpm: each cylinder fires 20 times a second. Not the Borg 220's lumpy old
cross-plane (tools/make_borg_v8.py): a newer engine on a tune for the long idle at a traffic stop and the pull from
it, so the firings are evener, the two banks nearly as loud (true dual exhaust) and the wander small; a deeper trunk
note and more rasp at the top, which is what a crowd hears go by at speed. Made from nothing but numbers, like every
stand-in here; a recording of one's own can replace the file (mods/base/car_sounds/police_v8.json names it).
"""
import math
import random

from make_car_sounds import RATE, TAU, band, low, save

RPM = 2400
TURNS = 60                                       # three seconds: 60 crank cycles of two turns at 20 a second


def engine():
    rng = random.Random(642)
    cycle = RATE // (RPM // 120)                  # samples in one cycle of the crank (two turns, all eight firings)
    length = TURNS * cycle
    exhaust = [0.0] * length
    banks = "LRLLRLRR"                            # the cross-plane order, as the Borg's: its burble, kept but tamer
    strengths = (1.0, .97, .93, 1.03, 1.01, .97, .95, 1.0)
    for turn in range(TURNS):
        wander = 4 * math.sin(TAU * 2 * turn / TURNS) + 2 * math.sin(TAU * 5 * turn / TURNS)
        for slot, bank in enumerate(banks):
            right = bank == "R"
            start = round((turn + slot / 8) * cycle + wander + rng.uniform(-2, 2))
            start += 97 if right else 0           # the right bank's pipe a little longer
            level = strengths[slot] * (.88 if right else 1) * rng.uniform(.86, 1.14)
            for i in range(420):
                t = i / RATE
                puff = (1 - math.exp(-7000*t)) * math.exp(-600*t)
                exhaust[(start+i) % length] += level * puff * (1 - 520*t + .55*rng.uniform(-1, 1))

    # Warm the resonators for one pass so their state matches across the seam.
    x = exhaust * 2
    trunk = band(x, 62, 1.7)
    pipe = band(x, 128, 2.3)
    growl = band(x, 260, 1.6)
    rasp = band(x, 1050, 1.2)
    body = [math.tanh(3.4 * (1.9*a + .78*b + .52*c + .36*d))
            for a, b, c, d in zip(trunk, pipe, growl, rasp)]
    result = low(low(body, 3200), 3600)[-length:]
    dc = sum(result) / length
    return [v - dc for v in result]


if __name__ == "__main__":
    save("police_v8.wav", engine(), .5)
