"""Writes the stand-in for a street thing of metal knocked off its foot by a car: mods/base/sounds/materials/metal_break.wav.

A synthetic stand-in, made for the game (card B02, core/knock.gd). mods/base/materials/metal.json names it ("break").
Replace it with a recording of the same name (mono .wav, 44.1 kHz) and the game uses it: it is read from the file, not imported.

  metal_break.wav  0.9 s: the bolts' snap (6 ms of noise), the post ringing (a free tube's partials from 210 Hz: 1, 2.76,
                   5.40, 8.93 times, the high ones gone first), and the plate's rattle dying away in five uneven knocks.

Run:  python3 tools/make_knock_sounds.py   (standard library only; the same file every run)
Peak -6 dBFS, the car sounds' level.
"""
import math, os, random, struct, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds", "materials", "metal_break.wav")
RATE = 44100
SECONDS = 0.9


def main():
    rng = random.Random(22)
    n = int(RATE * SECONDS)
    out = [0.0] * n
    for i in range(int(0.030 * RATE)):
        t = i / RATE
        out[i] += 1.3 * rng.uniform(-1, 1) * math.exp(-t / 0.006)
    for ratio, amp, decay in ((1.0, 0.8, 0.22), (2.76, 0.7, 0.16), (5.40, 0.45, 0.09), (8.93, 0.3, 0.05)):
        f = 210.0 * ratio
        for i in range(n):
            t = i / RATE
            out[i] += amp * math.exp(-t / decay) * math.sin(2 * math.pi * f * t * (1.0 - 0.02 * t))
    for at, amp in ((0.09, 0.5), (0.17, 0.36), (0.29, 0.3), (0.38, 0.18), (0.52, 0.12)):
        s0 = int(at * RATE)
        for i in range(s0, min(n, s0 + int(0.09 * RATE))):
            t = (i - s0) / RATE
            out[i] += amp * math.exp(-t / 0.018) * (0.5 * rng.uniform(-1, 1) + math.sin(2 * math.pi * 1340 * t) + 0.6 * math.sin(2 * math.pi * 2210 * t))
    for i in range(n - int(0.05 * RATE), n):
        out[i] *= (n - i) / (0.05 * RATE)
    peak = max(abs(x) for x in out)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with wave.open(OUT, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(x * 0.5 / peak * 32767)) for x in out))
    print("KNOCK_SOUNDS: PASS (%s, %.1f s)" % (os.path.basename(OUT), SECONDS))


if __name__ == "__main__":
    main()
