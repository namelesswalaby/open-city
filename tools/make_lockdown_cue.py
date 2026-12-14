"""Writes mods/base/sounds/lockdown_cue.wav: the Stewardship's lock-on cue (item 479).

A short synthesised stand-in, swappable like every sound in the game: two rising square-ish
chirps and a held high tone, about 0.6 s, mono 22.05 kHz 16-bit. Run: python3 tools/make_lockdown_cue.py
"""
import math
import struct
import wave

RATE = 22050
OUT = "mods/base/sounds/lockdown_cue.wav"


def tone(f0, f1, secs, gain):
    n = int(RATE * secs)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / n
        f = f0 + (f1 - f0) * t
        phase += 2 * math.pi * f / RATE
        # a soft square: the fundamental with its odd partials, enveloped
        s = math.sin(phase) + math.sin(3 * phase) / 3 + math.sin(5 * phase) / 5
        env = min(1.0, i / (RATE * 0.004)) * min(1.0, (n - i) / (RATE * 0.012))
        out.append(s * env * gain)
    return out


def silence(secs):
    return [0.0] * int(RATE * secs)


samples = tone(880, 1320, 0.09, 0.5) + silence(0.04) + tone(880, 1320, 0.09, 0.5) + silence(0.04) + tone(1760, 1760, 0.3, 0.35)
with wave.open(OUT, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s * 0.8)) * 32767)) for s in samples))
print("wrote %s (%.2f s)" % (OUT, len(samples) / RATE))
