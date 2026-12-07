"""Writes the metro platform's stand-in chimes into mods/base/sounds/ (pool P56, "a rider's
metro: the voice, the sounds, the doors").

Synthetic stand-ins, made for the game: no voice of any kind, built-in or recorded. The
announcements themselves are words on the station's board and on the rider's screen
(core/metro_voice.gd); these are the tones that go with them. Replace any of them with a
recording of the same name (mono, 22.05 to 48 kHz, 16-bit .wav), or point the line kind's file
at another: mods/base/lines/metro.json, "voice". All one-shots (`edit/loop_mode=0`).

Two sets, because a platform under the land and one in the open are not the same room:

  under: lower, rounder notes (sine partials, a slow decay), played on the "Effects" bus, so
         while the listener is under the land the Tunnel bus's reverb rings them down too.
  open:  brighter, drier notes (more upper partials, a quick decay), a little higher.

  metro_arrive_under.wav / _open.wav   a three-note rising chime (G4 B4 D5; open a fourth up):
                                       "a train is coming in, stand back".
  metro_doors_under.wav / _open.wav    two short soft notes, a third apart: the doors open.
  metro_closing_under.wav / _open.wav  the closing warning: six quick beeps at 1.6 kHz (open
                                       2.0 kHz), 90 ms on, 70 ms off, square-ish, then silence.

Run:  python3 tools/make_metro_voice_sounds.py

Plain Python (no numpy). Peaks at -3 dBFS.
"""
import math
import os
import struct
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds")
RATE = 22050


def note(buf, start, hz, length, decay, partials):
    """Add a struck tone at `start` seconds: partials [(multiple, level)], exponential decay."""
    i0 = int(start * RATE)
    n = int(length * RATE)
    for i in range(n):
        if i0 + i >= len(buf):
            break
        t = i / RATE
        env = min(1.0, t / 0.004) * math.exp(-t / decay)
        s = 0.0
        for mult, lvl in partials:
            s += lvl * math.sin(2 * math.pi * hz * mult * t)
        buf[i0 + i] += env * s


def beeps(buf, hz, count, on, off, bright):
    for k in range(count):
        i0 = int(k * (on + off) * RATE)
        n = int(on * RATE)
        for i in range(n):
            t = i / RATE
            env = min(1.0, t / 0.005, (on - t) / 0.005)
            s = math.sin(2 * math.pi * hz * t) + bright * math.sin(2 * math.pi * hz * 3 * t) / 3
            buf[i0 + i] += env * s


def write(name, buf):
    peak = max(abs(x) for x in buf) or 1.0
    gain = 10 ** (-3 / 20) / peak
    path = os.path.join(OUT, name)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, x * gain)) * 32767)) for x in buf))
    print("wrote", os.path.relpath(path, ROOT), "%.2f s" % (len(buf) / RATE))


def main():
    G4, B4, D5 = 392.0, 493.88, 587.33
    under = [(1, 1.0), (2, 0.25), (3, 0.05)]
    open_ = [(1, 1.0), (2, 0.45), (3, 0.25), (4.2, 0.12)]
    for kind, parts, up, decay, tail in (("under", under, 1.0, 0.55, 2.4), ("open", open_, 4 / 3, 0.28, 1.6)):
        buf = [0.0] * int(tail * RATE)
        for k, hz in enumerate((G4, B4, D5)):
            note(buf, k * 0.32, hz * up, tail - k * 0.32, decay, parts)
        write("metro_arrive_%s.wav" % kind, buf)
        buf = [0.0] * int(tail * 0.6 * RATE)
        note(buf, 0.0, D5 * up, tail * 0.6, decay * 0.6, parts)
        note(buf, 0.18, B4 * up, tail * 0.6 - 0.18, decay * 0.6, parts)
        write("metro_doors_%s.wav" % kind, buf)
    for kind, hz, bright in (("under", 1600.0, 0.3), ("open", 2000.0, 0.7)):
        buf = [0.0] * int(1.1 * RATE)
        beeps(buf, hz, 6, 0.09, 0.07, bright)
        write("metro_closing_%s.wav" % kind, buf)


if __name__ == "__main__":
    main()
