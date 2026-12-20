"""Generate only the heavy trucks' diesel loop (NOW.md item 642, its second part: walaby, 2026-12-13, the trucks
"deeper and louder outside the cab"). Run python tools/make_truck_diesel.py; writes mods/base/sounds/truck_diesel.wav.

A big inline six turbodiesel, recorded at 1800 rpm: six firings every two turns, 15 cycles a second, 90 firings a
second. Evenly spaced (an inline six is smooth), each with the hard knock of a diesel's combustion (a short click of
high band noise at the start of the stroke, the clatter heard beside a fire engine at idle), a deep exhaust under it,
and the turbo's whine riding on top. Made from nothing but numbers; a recording can replace the file
(mods/base/car_sounds/truck_diesel.json names it).
"""
import math
import random

from make_car_sounds import RATE, TAU, band, low, save

RPM = 1800
TURNS = 45                                       # three seconds


def engine():
    rng = random.Random(6420)
    cycle = RATE // (RPM // 120)
    length = TURNS * cycle
    exhaust = [0.0] * length
    knock = [0.0] * length
    strengths = (1.0, .96, 1.03, .98, 1.01, .95)
    for turn in range(TURNS):
        for slot in range(6):
            start = round((turn + slot / 6) * cycle + rng.uniform(-3, 3))
            level = strengths[slot] * rng.uniform(.9, 1.1)
            for i in range(560):
                t = i / RATE
                puff = (1 - math.exp(-3800*t)) * math.exp(-330*t)
                exhaust[(start+i) % length] += level * puff * (1 - 300*t + .45*rng.uniform(-1, 1))
            for i in range(90):                   # the knock: 2 ms of noise, falling fast
                knock[(start+i) % length] += level * math.exp(-2600*i/RATE) * rng.uniform(-1, 1)

    x = exhaust * 2
    k = knock * 2
    trunk = band(x, 45, 1.6)
    pipe = band(x, 90, 2.0)
    growl = band(x, 180, 1.4)
    clatter = band(k, 2300, 1.3)
    whine = [math.sin(TAU * 1980 * i / RATE) for i in range(len(x))]     # 1980 Hz: a whole number of cycles a loop
    body = [math.tanh(2.6 * (1.9*a + .8*b + .45*c)) + .30*d + .018*w
            for a, b, c, d, w in zip(trunk, pipe, growl, clatter, whine)]
    result = low(body, 5200)[-length:]
    dc = sum(result) / length
    return [v - dc for v in result]


if __name__ == "__main__":
    save("truck_diesel.wav", engine(), .5)
