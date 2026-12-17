"""Generate only the Borg 220's cross-plane V8 loop. Run python tools/make_borg_v8.py."""
import math
import random

from make_car_sounds import RATE, TAU, band, low, save


def engine():
    # At 1800 rpm each cylinder fires 15 times a second. Each bank gets two
    # close firings and a long gap. Keep the pipes distinct in the mono mix.
    rng = random.Random(220)
    cycle = RATE // 15
    length = 45 * cycle
    exhaust = [0.0] * length
    banks = "LRLLRLRR"
    strengths = (1.0, .94, .86, 1.06, 1.03, .95, .91, .99)
    for turn in range(45):
        wander = 12 * math.sin(TAU * 3 * turn / 45) + 6 * math.sin(TAU * 7 * turn / 45)
        for slot, bank in enumerate(banks):
            right = bank == "R"
            start = round((turn + slot / 8) * cycle + wander + rng.uniform(-5, 5))
            start += 159 if right else 0
            level = strengths[slot] * (.64 if right else 1) * rng.uniform(.73, 1.27)
            # Initial pressure front, expansion, then a noisy exhaust tail.
            for i in range(480):
                t = i / RATE
                puff = (1 - math.exp(-5500*t)) * math.exp(-540*t)
                exhaust[(start+i) % length] += level * puff * (1 - 450*t + .74*rng.uniform(-1, 1))

    # Warm the resonators for one pass so their state matches across the seam.
    x = exhaust * 2
    trunk = band(x, 73, 1.55)
    pipe = band(x, 153, 2.1)
    growl = band(x, 312, 1.5)
    edge = band(x, 770, 1.0)
    body = [math.tanh(3.0 * (1.75*a + .67*b + .44*c + .27*d))
            for a, b, c, d in zip(trunk, pipe, growl, edge)]
    result = low(low(body, 2700), 3100)[-length:]
    dc = sum(result) / length
    return [v - dc for v in result]


if __name__ == "__main__":
    save("borg_v8.wav", engine(), .5)
