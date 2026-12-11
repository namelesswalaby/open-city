"""Writes the stand-in for the Planetary Directorate's lock-on cue: mods/base/sounds/lockon.wav.

A synthetic stand-in, made for the game (item 485, mods/base/scripts/police.gd `_cue`): an android of
rung seven's squad that first has a clear line to its quarry gives this cue at itself, on every
machine, with a red light on its head (mods/base/police/response.json, the row's "squad" "cue").
Replace it with a recording of the same name (mono .wav, 44.1 kHz) and the game uses it: it is read
from the file (Mods.sound), not imported.

  lockon.wav  0.62 s: three short square-ish pips climbing a fifth and an octave (880, 1320, 1760 Hz,
              70 ms each with 40 ms between), then a held 1760 Hz tone with a 28 Hz tremolo, dying
              away over 0.25 s. A dry, synthetic sound: a machine telling you it has you.

Run:  python3 tools/make_lockon_sound.py   (standard library only; the same file every run)
Peak -6 dBFS, the car sounds' level.
"""
import math, os, struct, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds", "lockon.wav")
RATE = 44100


def tone(freq, secs, out, start, amp=1.0, trem=0.0, decay=0.0):
    w = 2 * math.pi * freq / RATE
    n = int(secs * RATE)
    for j in range(n):
        t = j / RATE
        x = math.sin(w * j) + 0.33 * math.sin(3 * w * j) + 0.2 * math.sin(5 * w * j)    # (odd partials: square-ish)
        env = min(1.0, t * 800.0) * min(1.0, (secs - t) * 800.0)                          # (no clicks)
        if trem:
            env *= 0.65 + 0.35 * math.sin(2 * math.pi * trem * t)
        if decay:
            env *= math.exp(-t / decay)
        out[start + j] += amp * env * x


def main():
    n = int(RATE * 0.62)
    out = [0.0] * n
    at = 0
    for f in (880.0, 1320.0, 1760.0):
        tone(f, 0.07, out, at)
        at += int(0.11 * RATE)
    tone(1760.0, 0.62 - at / RATE - 0.001, out, at, 0.9, trem=28.0, decay=0.12)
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
