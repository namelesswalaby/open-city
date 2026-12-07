"""Writes the stand-in for a houseboat brought back to its mooring: mods/base/sounds/home_hull_return.wav.

A synthetic stand-in, made for the game (player homes H10, core/home_hull.gd). Replace it with a
recording of the same name (mono .wav, 44.1 kHz) and the game uses it: it is read from the file
(Mods.sound), not imported.

  home_hull_return.wav  1.6 s: a ship's bell struck twice (a 620 Hz strike with its inharmonic
                        partials, 2.76 and 5.40 times, each dying away on its own time) over the
                        slap of water against a hull (low-passed noise in three swells).

Run:  python3 tools/make_home_hull_sound.py   (standard library only; the same file every run)
Peak -6 dBFS, the car sounds' level.
"""
import math, os, random, struct, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds", "home_hull_return.wav")
RATE = 44100
SECONDS = 1.6


def main():
    rng = random.Random(10)
    n = int(RATE * SECONDS)
    out = [0.0] * n
    for strike in (0.0, 0.42):
        s0 = int(strike * RATE)
        for ratio, amp, decay in ((1.0, 1.0, 1.1), (2.76, 0.45, 0.5), (5.40, 0.22, 0.25)):
            f = 620.0 * ratio
            for i in range(s0, n):
                t = (i - s0) / RATE
                out[i] += amp * math.exp(-t / decay) * math.sin(2 * math.pi * f * t) * min(1.0, t * 800.0)
    lp = 0.0
    for i in range(n):
        t = i / RATE
        lp += 0.03 * (rng.uniform(-1, 1) - lp)
        swell = sum(math.exp(-((t - c) / 0.12) ** 2) for c in (0.15, 0.7, 1.25))
        out[i] += 2.2 * lp * swell
    peak = max(abs(x) for x in out) or 1.0
    gain = 0.5 / peak
    with wave.open(OUT, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, x * gain)) * 32767)) for x in out))
    print("wrote", os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    main()
