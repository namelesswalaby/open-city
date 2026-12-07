"""Writes the mill drive's two placeholder loops into mods/base/sounds/ (item 154).

Synthetic stand-ins, made for the game. Replace either with a recording of the same name (mono,
22.05 to 48 kHz, 16-bit .wav; keep its .import file's `edit/loop_mode=2` so it loops) and the
game uses it. Both are played by the mill's drive (core/blocks/mill_drive.gd, the node MillDrive
in mods/base/blocks/mill.tscn) on the "Foley" bus, faded with the drive's speed and stopped once
it stands still, so nothing sounds with the sluice shut.

  mill_grind.wav  4.000 s: the stones grinding grain at full speed: a dry, gritty band of noise
                  (600 Hz to 4 kHz, the meal between the faces) over a low scrape (brown noise
                  under 300 Hz), the grit crackling in short random bursts, swelling twice a
                  second with the runner's 120 rpm (8 swells a loop).
  mill_belt.wav   4.000 s: the belt round the shaft: its laced joint slaps the pulley twice a
                  second (8 slaps a loop): a short leather crack (a 1.2 kHz-centred burst, 8 ms)
                  and the pulley's dull thump (a damped 95 Hz), over the belt's steady flutter
                  (noise under 500 Hz, beating at 16 Hz).

Run:  python tools/make_mill_drive_sounds.py

Uses the helpers in tools/make_mill_sounds.py (the loop's 60 ms crossfade, the -6 dBFS peak).
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_mill_sounds as base  # noqa: E402

RATE = base.RATE
OnePole = base.OnePole


def grind(rng):
    n = 4 * RATE
    hi, lo, scrape_lp = OnePole(4000), OnePole(600), OnePole(300)
    brown = 0.0
    crackle = 0.0
    out = []
    for i in range(n + base.FADE):
        k = i % n
        w = rng.uniform(-1, 1)
        band = hi(w) - lo(w)
        brown = 0.995 * brown + 0.05 * rng.uniform(-1, 1)
        if rng.random() < 0.004:
            crackle = rng.uniform(0.6, 1.0)
        crackle *= 0.985
        swell = 0.75 + 0.25 * (0.5 + 0.5 * math.cos(2 * math.pi * 2.0 * k / RATE))
        out.append(swell * (1.6 * band * (0.6 + crackle) + 2.0 * scrape_lp(brown)))
    return base.loop(out, n)


def belt(rng):
    n = 4 * RATE
    slap_every = n // 8
    crack_hi, crack_lo, flutter_lp = OnePole(2400), OnePole(600), OnePole(500)
    out = []
    for i in range(n + base.FADE):
        k = i % n
        t = (k % slap_every) / RATE
        w = rng.uniform(-1, 1)
        crack = (crack_hi(w) - crack_lo(w)) * math.exp(-t / 0.008) * 3.0
        thump = math.exp(-t * 22) * math.sin(2 * math.pi * 95 * t) * 0.8
        flutter = flutter_lp(w) * (0.6 + 0.4 * math.sin(2 * math.pi * 16 * k / RATE)) * 0.9
        out.append(crack + thump + flutter)
    return base.loop(out, n)


def main():
    rng = random.Random(154)
    base.write("mill_grind.wav", grind(rng))
    base.write("mill_belt.wav", belt(rng))


if __name__ == "__main__":
    main()
