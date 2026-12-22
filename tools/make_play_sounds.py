"""Writes the sounds of the arcade cabinet and the shop's guitar (item 795): mods/base/sounds/arcade/*.wav
and mods/base/sounds/guitar/*.wav.

Synthetic, made for the game (mods/base/scripts/arcade.gd, guitar.gd). Each is a file of its own, named in
the cabinet's or the guitar's data file, so any one can be replaced by a recording of the same name (mono
.wav, 44.1 kHz), or by a later mod's file of the same path: it is read from the file (Mods.sound), not imported.

  arcade/coin.wav    0.35 s: a coin dropped into the slot, two bright square-wave chirps
  arcade/move.wav    0.06 s: a short blip, the car changing lane
  arcade/pass.wav    0.08 s: a higher blip, a cone passed
  arcade/crash.wav   0.7 s: a falling buzz into noise, the game over
  guitar/n1..n8.wav  1.6 s each: one plucked string (Karplus-Strong), a major scale from E3 up

Run:  python3 tools/make_play_sounds.py   (standard library only; the same files every run)
"""
import math, os, random, struct, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOUNDS = os.path.join(ROOT, "mods", "base", "sounds")
RATE = 44100


def write(rel, out, peak_to=0.5):
    peak = max(abs(x) for x in out) or 1.0
    gain = peak_to / peak
    path = os.path.join(SOUNDS, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, x * gain)) * 32767)) for x in out))
    print("wrote", os.path.relpath(path, ROOT))


def square(f, t):
    return 1.0 if math.sin(2 * math.pi * f * t) >= 0 else -1.0


def env(t, length, attack=0.003):
    return min(1.0, t / attack) * max(0.0, 1.0 - t / length)


def chirps(parts):
    """parts: [(start s, length s, from Hz, to Hz)]"""
    n = int(RATE * max(s + l for s, l, _, _ in parts)) + 1
    out = [0.0] * n
    for s, l, f0, f1 in parts:
        ph = 0.0
        for i in range(int(s * RATE), min(n, int((s + l) * RATE))):
            t = i / RATE - s
            f = f0 + (f1 - f0) * t / l
            ph += f / RATE
            out[i] += (1.0 if (ph % 1.0) < 0.5 else -1.0) * env(t, l)
    return out


def crash():
    rng = random.Random(795)
    n = int(RATE * 0.7)
    out = []
    ph = 0.0
    for i in range(n):
        t = i / RATE
        f = 420.0 * math.exp(-t * 3.0)
        ph += f / RATE
        tone = (1.0 if (ph % 1.0) < 0.5 else -1.0) * max(0.0, 1.0 - t / 0.45)
        noise = rng.uniform(-1, 1) * max(0.0, min(1.0, (t - 0.1) * 8.0)) * max(0.0, 1.0 - t / 0.7)
        out.append(0.6 * tone + 0.5 * noise)
    return out


def pluck(freq, seed):
    """Karplus-Strong: a burst of noise in a delay line one period long, averaged as it goes round."""
    rng = random.Random(seed)
    period = int(round(RATE / freq))
    line = [rng.uniform(-1, 1) for _ in range(period)]
    # soften the burst a little (a thumb, not a pick)
    for _ in range(2):
        line = [(line[i] + line[i - 1]) * 0.5 for i in range(period)]
    n = int(RATE * 1.6)
    out = []
    for i in range(n):
        j = i % period
        v = line[j]
        line[j] = 0.996 * 0.5 * (v + line[(j + 1) % period])
        out.append(v * min(1.0, (n - i) / (RATE * 0.05)))      # the last 50 ms fade, no click
    # a little body: the sound box's low resonance
    lp = 0.0
    body = []
    for v in out:
        lp += 0.08 * (v - lp)
        body.append(v + 0.6 * lp)
    return body


def main():
    write("arcade/coin.wav", chirps([(0.0, 0.12, 1800, 2400), (0.14, 0.2, 2400, 3200)]), 0.4)
    write("arcade/move.wav", chirps([(0.0, 0.06, 660, 700)]), 0.3)
    write("arcade/pass.wav", chirps([(0.0, 0.08, 1320, 1500)]), 0.3)
    write("arcade/crash.wav", crash(), 0.5)
    e3 = 164.81
    for k, semis in enumerate([0, 2, 4, 5, 7, 9, 11, 12]):     # E major, E3 to E4
        write("guitar/n%d.wav" % (k + 1), pluck(e3 * 2 ** (semis / 12.0), 795 + k), 0.5)


if __name__ == "__main__":
    main()
