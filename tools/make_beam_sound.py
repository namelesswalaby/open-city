"""Writes the stand-in for the Planetary Directorate's tractor beam hum: mods/base/sounds/beam_hum.wav.

A synthetic stand-in, made for the game (item 487, mods/base/scripts/perimeter.gd `_show_beam`): while a
boat or an aircraft that crossed the map's edge is held by the beam and drawn back inside, this plays at
it on every machine, again and again, until it is let go (mods/base/rules/perimeter.json, "beam" "hum").
Replace it with a recording of the same name (mono .wav, 44.1 kHz) and the game uses it: it is read from
the file (Mods.sound), not imported.

  beam_hum.wav  2.0 s, a seamless loop: a 55 Hz fundamental with its 2nd, 3rd and 5th partials, a slow
                beat from a second voice 0.5 Hz sharp, and a 4 Hz throb on the upper partials. Every
                frequency is a whole number of cycles in 2 s, so the file loops without a click.

Run:  python3 tools/make_beam_sound.py   (standard library only; the same file every run)
Peak -6 dBFS, the car sounds' level.
"""
import math, os, struct, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds", "beam_hum.wav")
RATE = 44100
SECS = 2.0


def main():
    n = int(RATE * SECS)
    out = []
    for j in range(n):
        t = j / RATE
        throb = 0.6 + 0.4 * math.sin(2 * math.pi * 4.0 * t)
        x = math.sin(2 * math.pi * 55.0 * t) + 0.7 * math.sin(2 * math.pi * 55.5 * t)
        x += throb * (0.5 * math.sin(2 * math.pi * 110.0 * t) + 0.3 * math.sin(2 * math.pi * 165.0 * t)
                      + 0.15 * math.sin(2 * math.pi * 275.0 * t))
        out.append(x)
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
