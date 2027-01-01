#!/usr/bin/env python3
"""Original mono foley. Run with no arguments for all takes, or name individual WAVs.

    python3 tools/make_codex_foley.py hurt.wav steps/step_stone_1.wav

Each take has its own seed. Frame counts come from the original releases, levels
from the sound table. All excitation, resonances and reflections are synthesised.
"""
import argparse
import math
import random
import struct
import wave
from pathlib import Path

import sounds

RATE = 44100
ROOT = Path(sounds.ROOT) / sounds.STANDINS
# Frames, gated dBFS, seed
TAKES = {
    "hurt.wav": (24061, -17.2, 102),
}


def frames(seconds):
    return round(seconds * RATE)


def envelope(t, rise, decay):
    return min(1, t / rise) * math.exp(-t / decay)


def hurt(track, rng):
    # A short catch of air, a hard closure, then a loose, breathy release.
    # Differentiate the glottal flow for radiation at the lips.
    phase = previous = 0.0
    pitch, strength, opening = 165, 1.0, 0.56
    for i in range(frames(0.39)):
        t = i / RATE
        age = max(0, t - 0.019)
        release = min(1, max(0, (age - 0.145) / 0.095))
        if phase >= 1:
            phase -= 1
            pitch = (98 + 88 * math.exp(-age / 0.082)) * rng.gauss(1, 0.023 + 0.047 * release)
            strength = rng.gauss(1, 0.065 + 0.16 * release)
            opening = rng.uniform(0.49, 0.58) + 0.11 * release
        if phase < opening:
            flow = 0.5 - 0.5 * math.cos(math.pi * phase / opening)
        else:
            flow = math.cos(math.pi * min(1, (phase - opening) / 0.19) / 2)
        phase += pitch / RATE
        voice = (flow - previous) * 34 * strength
        previous = flow
        pressure = envelope(age, 0.017, 0.12) * (1 - release)
        air = 0.12 * envelope(t, 0.009, 0.021) + 0.19 * envelope(age, 0.024, 0.15)
        air += 0.13 * envelope(max(0, age - 0.15), 0.028, 0.068)
        source = voice * pressure + rng.gauss(0, 1) * air
        track[i] = source

    # The jaw opens under pressure, then the tongue and lips relax.
    # Move the poles every millisecond without resetting their histories.
    # Pre-emphasis keeps the low harmonics from masking the vowel.
    source = [x - 0.88 * y for x, y in zip(track, [0] + track)]
    for index, (start, middle, end, width, gain) in enumerate((
            (470, 695, 465, 105, 1.0), (1310, 1120, 970, 135, 0.72),
            (2530, 2390, 2250, 230, 0.33), (3380, 3270, 3170, 360, 0.095))):
        radius = math.exp(-math.pi * width / RATE)
        first = second = 0.0
        for i, sample in enumerate(source):
            if i % 44 == 0:
                t = i / RATE
                jaw = min(1, max(0, (t - 0.014) / 0.068))
                relax = min(1, max(0, (t - 0.082) / 0.175))
                hz = start + jaw * (middle - start) + relax * (end - middle)
                angle = math.tau * hz / RATE
                feedback = 2 * radius * math.cos(angle)
                drive = gain * (1 - radius) * 2 * math.sin(angle)
            first, second = drive * sample + feedback * first - radius ** 2 * second, first
            if index == 0:
                track[i] = first
            else:
                track[i] += first
    for i in range(frames(0.17)):
        t = i / RATE
        track[i] += 0.012 * envelope(t, 0.006, 0.034) * math.sin(math.tau * (85 * t + 0.9 * (1 - math.exp(-t / 0.017))))


def master(track, target):
    """Remove DC through the fade window, then set the house level with soft peaks."""
    n = len(track)
    fade = [min(1, i / frames(0.002), (n - i - 1) / frames(0.025)) for i in range(n)]
    mean = sum(x * f for x, f in zip(track, fade)) / sum(fade)
    signal = [(x - mean) * f for x, f in zip(track, fade)]
    gain = 10 ** ((target - sounds.measure(signal, 1, RATE, 1)["loud"]) / 20)
    for _ in range(8):
        limited = [0.89 * math.tanh(x * gain / 0.89) for x in signal]
        # Soft saturation can reintroduce a little DC.
        offset = sum(limited) / sum(fade)
        pcm = [round((x - offset * f) * 32768) for x, f in zip(limited, fade)]
        meter = sounds.measure(pcm, 1, RATE, 32768)
        if abs(meter["loud"] - target) < 0.02 and meter["peak"] < -0.9:
            return pcm, meter
        gain *= 10 ** ((target - meter["loud"]) / 20)
    raise ValueError("Cannot reach target level without clipping")


def render(name):
    count, level, seed = TAKES[name]
    track = [0.0] * count
    rng = random.Random(seed)
    hurt(track, rng)
    pcm, meter = master(track, level)
    with wave.open(str(ROOT / name), "wb") as out:
        out.setparams((1, 2, RATE, count, "NONE", ""))
        out.writeframes(struct.pack("<%dh" % count, *pcm))
    print("%s: %d frames, loud %.1f, peak %.1f dBFS" % (name, count, meter["loud"], meter["peak"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", metavar="WAV")
    names = parser.parse_args().names or list(TAKES)
    for name in names:
        if name not in TAKES:
            parser.error("unknown take: " + name)
    for name in names:
        render(name)


if __name__ == "__main__":
    main()
