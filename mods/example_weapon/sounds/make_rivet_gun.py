#!/usr/bin/env python3
"""Writes rivet_gun.wav beside this file: the Rivet Gun's stand-in shot, made from numbers alone.

    python3 mods/example_weapon/sounds/make_rivet_gun.py

A pneumatic thunk: a short burst of hiss (the air) over a low knock that falls in pitch (the
rivet driven home), 0.2 s, mono 44.1 kHz 16-bit. Replace rivet_gun.wav with a recording of your
own (any .wav, .ogg or .mp3 named in weapons/rivet_gun.json) and the game plays that instead.
"""
import math
import os
import random
import struct
import wave

RATE = 44100
SECONDS = 0.2
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rivet_gun.wav")


def main() -> None:
    rng = random.Random(7)                      # the same file every time it is made
    n = int(RATE * SECONDS)
    frames = []
    phase = 0.0
    low = 0.0
    for i in range(n):
        t = i / RATE
        hiss = rng.uniform(-1.0, 1.0)
        low += 0.35 * (hiss - low)              # a gentle low-pass, taken away: air, not rumble
        air = (hiss - low) * 0.55 * math.exp(-t / 0.035)
        freq = 180.0 * math.exp(-t / 0.05) + 70.0   # the knock falls from 250 Hz towards 70 Hz
        phase += 2.0 * math.pi * freq / RATE
        knock = math.sin(phase) * math.exp(-t / 0.06) * min(1.0, t / 0.002)
        v = max(-1.0, min(1.0, 0.8 * knock + air))
        frames.append(struct.pack("<h", int(v * 0.85 * 32767)))
    with wave.open(OUT, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(frames))
    print("wrote %s (%d samples)" % (os.path.basename(OUT), n))


if __name__ == "__main__":
    main()
