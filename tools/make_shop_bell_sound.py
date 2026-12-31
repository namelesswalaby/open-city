"""Writes the stand-in for a shop's alarm bell: mods/base/sounds/shop_bell.wav.

A synthetic stand-in, made for the game (the people's day T8b, core/hours_keeper.gd: a shut shop's
lock broken rings its bell for the "bell" seconds of mods/base/hours/shops.json's "lock", on every
machine). Replace it with a recording of the same name (mono .wav, 44.1 kHz) and the game uses it:
it is read from the file (Mods.sound), not imported, and played over and over while the bell rings.

  shop_bell.wav  1.0 s, a seamless loop: an electric bell, its hammer striking a gong 18 times a
                 second (a 1180 Hz strike with inharmonic partials at 2.76 and 5.40 times, each
                 dying away on its own time, the tails carried round the loop's end so it joins),
                 with the buzz of the hammer's coil (a little 90 Hz square, low-passed).

Run:  python3 tools/make_shop_bell_sound.py   (standard library only; the same file every run)
Peak -6 dBFS, the car sounds' level.
"""
import math, os, random, struct, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds", "shop_bell.wav")
RATE = 44100
SECONDS = 1.0
STRIKES = 18          # a second: a whole number, so the loop joins
F0 = 1180.0


def main():
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sounds as S      # (a recording is left alone: mods/base/sounds/recordings.json)
    rel = "mods/base/sounds/shop_bell.wav"
    if rel in S.recordings():
        print("kept %s: a recording (mods/base/sounds/recordings.json)" % rel)
        return
    rng = random.Random(274)
    n = int(RATE * SECONDS)
    out = [0.0] * n
    tail = int(RATE * 0.6)                     # how long a strike is followed (it is wrapped round the end)
    for k in range(STRIKES):
        s0 = int(k * n / STRIKES)
        hit = 0.85 + 0.3 * rng.random()        # (a real hammer never strikes twice the same)
        for ratio, amp, decay in ((1.0, 1.0, 0.16), (2.76, 0.5, 0.06), (5.40, 0.25, 0.03)):
            w = 2 * math.pi * F0 * ratio / RATE
            for j in range(tail):
                t = j / RATE
                out[(s0 + j) % n] += hit * amp * math.exp(-t / decay) * math.sin(w * j) * min(1.0, t * 1500.0)
    lp = 0.0
    for i in range(n):
        sq = 1.0 if (i * 90 // RATE) % 2 == 0 else -1.0     # (90 Hz: 90 whole cycles a second, so it joins too)
        lp += 0.02 * (sq - lp)
        out[i] += 0.25 * lp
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
