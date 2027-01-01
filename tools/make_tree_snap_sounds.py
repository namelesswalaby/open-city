"""Make the three young pine breaks for Open City (NAM-160).

Run python3 tools/make_tree_snap_sounds.py. Each take has its own seed.
Original foley made entirely here from random forces and damped wood.
No samples, recordings, voices or outside assets. MIT, including commercial use.

1. A dry trunk lets go at once. A few fibers pop before the crown brushes down.
2. Two sides split in quick succession. Loose strips tear free in uneven groups.
3. Green wood bends and catches. The last fibers hold through a longer creak.
Each crown lands on its own branches. The needles keep moving after the thump.
"""

import math
from pathlib import Path
import random
import struct
import wave


RATE = 44100
OUT = Path(__file__).resolve().parents[1] / "mods/base/sounds/trees"
FILES = ("pine_snap_1.wav", "pine_snap_2.wav", "pine_snap_3.wav")


def band(rng, length, low, high):
    """Subtract two smoothed copies of the same force to isolate a band."""
    fast = 1 - math.exp(-math.tau * high / RATE)
    slow = 1 - math.exp(-math.tau * low / RATE)
    upper = lower = smooth = 0.0
    for _ in range(length):
        force = rng.uniform(-1, 1)
        upper += fast * (force - upper)
        lower += slow * (force - lower)
        smooth += fast * (upper - lower - smooth)
        yield smooth


def burst(track, rng, time, gain, low, high, rise, decay):
    """One contact. Times are in seconds. Let the force die away locally."""
    start = round(time * RATE)
    length = min(len(track) - start, round(9 * decay * RATE))
    for i, force in enumerate(band(rng, length, low, high)):
        t = i / RATE
        envelope = min(1, t / rise) * math.exp(-t / decay)
        track[start + i] += gain * force * envelope


def wood(track, rng, time, gain, modes, decay):
    """A short, uneven push excites several independently damped bends."""
    start = round(time * RATE)
    force = list(band(rng, round(.002 * RATE), 70, 3500))
    for hz in modes:
        life = decay * rng.uniform(.55, 1.2)
        radius = math.exp(-1 / (life * RATE))
        feedback = 2 * radius * math.cos(math.tau * hz / RATE)
        previous = older = 0.0
        weight = gain * rng.uniform(-1, 1) * hz / RATE
        for i in range(round(9 * life * RATE)):
            push = force[i] if i < len(force) else 0.0
            value = push + feedback * previous - radius * radius * older
            track[start + i] += weight * value
            older, previous = previous, value


def split(track, rng, time, gain, modes):
    # The first break spreads across the grain in a few milliseconds.
    wood(track, rng, time, gain * .25, modes, .009)
    burst(track, rng, time, gain * 2.1, 190, 960, .0006, .018)
    burst(track, rng, time, gain, 480, 4900, .00035, .004)
    for _ in range(34):
        delay = rng.expovariate(420)
        burst(track, rng, time + delay, gain * rng.uniform(.14, .42),
              rng.uniform(800, 2600), 9200, .00014, rng.uniform(.0003, .0018))


def splinter(track, rng, time, gain):
    # A strip tears in several short steps. The thin end snaps last.
    for i in range(rng.randint(6, 13)):
        low = rng.uniform(800, 2800) + i * 140
        burst(track, rng, time, gain * rng.uniform(.4, 1), low, 10400,
              .00022, rng.uniform(.0006, .003))
        time += rng.uniform(.0003, .0021)


def bend(track, rng, start, end, gain):
    # Stick and slip. Each catch releases a different patch of wood.
    time = start
    while time < end:
        phase = (time - start) / (end - start)
        pressure = math.sin(math.pi * phase)
        low = rng.uniform(240, 520) + 380 * pressure
        burst(track, rng, time, gain * pressure * rng.uniform(.5, 1.4),
              low, low * 3, .002, rng.uniform(.005, .016))
        time += rng.uniform(.003, .019)


def fall(track, rng, start, ground, gain):
    # Branches reach the ground at different times. The fine tips drag on.
    for _ in range(14):
        time = rng.uniform(start, ground + .06)
        brush = rng.uniform(.045, .14)
        burst(track, rng, time, gain * rng.uniform(.8, 1.5),
              360, rng.uniform(1550, 3300), brush * .6, brush)
    for _ in range(650):
        time = rng.triangular(start, ground + .22, ground)
        low = rng.uniform(1700, 5800)
        burst(track, rng, time, gain * rng.uniform(.24, .86), low, 8500,
              .001, rng.uniform(.001, .009))
    burst(track, rng, ground, .58, 45, 345, .006, .045)
    wood(track, rng, ground, .19, (91, 154, 236, 419), .018)
    for _ in range(6):
        time = ground + rng.uniform(-.05, .13)
        burst(track, rng, time, .17, 140, 1250, .002, .019)


def make(take):
    rng = random.Random(160 + take)
    ground = (.88, 1.04, 1.23)[take - 1]
    track = [0.0] * round((ground + .46) * RATE)
    if take == 1:
        split(track, rng, .004, 1, (287, 493, 861, 1510, 2184))
        tears = (.034, .081, .146, .24)
        bend(track, rng, .105, .36, .25)
        fall(track, rng, .31, ground, .125)
    elif take == 2:
        split(track, rng, .004, .81, (236, 367, 646, 1234, 1941))
        split(track, rng, .056, .56, (315, 577, 748, 1360))
        tears = (.023, .093, .117, .136, .182, .216, .256, .319, .365, .48)
        bend(track, rng, .18, .51, .21)
        fall(track, rng, .42, ground, .115)
    else:
        split(track, rng, .004, .65, (198, 339, 574, 903, 1587))
        tears = (.046, .129, .29, .33, .51, .627)
        bend(track, rng, .07, .39, .53)
        bend(track, rng, .34, .71, .68)
        fall(track, rng, .53, ground, .11)
    for time in tears:
        splinter(track, rng, time, rng.uniform(.38, .57))
    return track


def pcm(track, knee_ratio):
    # Fade the last movement of the needles and remove the mean under the fades.
    fade = [min(1, i / 88, (len(track) - 1 - i) / 2205) for i in range(len(track))]
    center = sum(x * w for x, w in zip(track, fade)) / sum(fade)
    signal = [(x - center) * w for x, w in zip(track, fade)]
    # Match the takes by softening the strongest spikes before peak scaling.
    knee = math.sqrt(sum(x * x for x in signal) / len(signal)) * knee_ratio
    signal = [knee * math.tanh(x / knee) for x in signal]
    center = sum(signal) / sum(fade)
    signal = [x - center * w for x, w in zip(signal, fade)]
    scale = 25500 / max(map(abs, signal))
    # Carry the rounding remainder forward so the integer samples sum to zero.
    samples = []
    remainder = 0.0
    for x in signal:
        value = x * scale + remainder
        samples.append(round(value))
        remainder = value - samples[-1]
    return struct.pack("<%dh" % len(samples), *samples)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for take, name in enumerate(FILES, 1):
        with wave.open(str(OUT / name), "wb") as wav:
            wav.setparams((1, 2, RATE, 0, "NONE", ""))
            wav.writeframes(pcm(make(take), (10.6, 12.5, 13)[take - 1]))


if __name__ == "__main__":
    main()
