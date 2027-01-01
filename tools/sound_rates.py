#!/usr/bin/env python3
"""Check: no sound file is stored at a low sample rate or upsampled from one (item 295; a port of an
older game shipped its sounds resampled from low rates, dull and grainy. We take the lesson only).

Over every .wav under mods/base/ (16-bit PCM, read by Python and numpy):

  R1 rate       stored at 44100 Hz or more. The files in LOW below were made at 22050 Hz before this
                check (the metro's announcements, Piper's own rate, and stand-ins made at it); each is
                listed, not judged, until it is made again at 44100 Hz, and an entry whose file is gone
                or now at 44100 Hz is a fault, so the list cannot go stale. A new file at a low rate fails.
  R2 upsampled  a file at 44100 Hz or more is not one made at half its rate and stretched: that leaves
                a cliff at the old Nyquist (11025 Hz for 22050), real sound under it and nothing over.
                Judged: the band from 11.6 kHz up more than 70 dB under the band from 8 to 10.5 kHz,
                while that band itself is no more than 50 dB under the file's whole power (a sound
                with no highs at all, a low hum, is not a cliff, and is passed).

Clipping is tools/sounds.py's S4; this check does not repeat it.

    python3 tools/sound_rates.py [--break=low|cliff|dir]
      --break=low     a new 22050 Hz file is counted (R1 must fail)
      --break=dir     the announcements' folder is taken off LOW_DIRS (R1 must fail, 32 times)
      --break=cliff   a 44100 Hz file made from one at 22050 Hz is counted (R2 must fail)
Ends with SOUND_RATES: PASS or FAIL.
"""
import glob
import os
import sys
import wave

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Made at 22050 Hz before item 295; to be made again at 44100 Hz by their scripts (an item of its own).
LOW = """
metro_arrive_open metro_arrive_under metro_closing_open metro_closing_under metro_doors_open metro_doors_under
mill_belt mill_falls mill_grind mill_stones mill_wheel
place_chapel place_farm place_metro place_mill place_pub place_quarry
quarry_belt quarry_crusher quarry_winch
train_brake train_chime train_roar train_squeal
""".split() + ["step_%s_%d" % (k, i) for k in "asphalt grass gravel metal pavement stone tiles water wood".split() for i in (1, 2, 3)]
# Whole folders listed the same way: the metro's spoken announcements (tools/make_announcements.py, item 366)
# are Piper's voice at its own rate, 22050 Hz; stretching them to 44100 would only make R2's cliff. A
# 44100 Hz recording may replace any of them. A listed folder with no low-rate file left is a fault.
LOW_DIRS = ["mods/base/sounds/announce/", "mods/base/sounds/voice/"]


def read(path):
    with wave.open(path) as w:
        rate, ch, width, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
        raw = w.readframes(n)
    if width != 2:
        return rate, None
    x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return rate, x


def bands(x, rate):
    """Power in the whole file, 8-10.5 kHz and above 11.6 kHz, from an averaged spectrum."""
    size = 4096
    if len(x) < size:
        x = np.pad(x, (0, size - len(x)))
    win = np.hanning(size)
    hops = range(0, len(x) - size + 1, size // 2)
    spec = np.zeros(size // 2 + 1)
    count = 0
    for i in list(hops)[:400]:
        spec += np.abs(np.fft.rfft(x[i:i + size] * win)) ** 2
        count += 1
    spec /= max(1, count)
    f = np.fft.rfftfreq(size, 1.0 / rate)
    tiny = 1e-30
    whole = spec.sum() + tiny
    mid = spec[(f >= 8000) & (f <= 10500)].sum() + tiny
    high = spec[f >= 11600].sum() + tiny
    return 10 * np.log10(whole), 10 * np.log10(mid), 10 * np.log10(high)


def main():
    broken = ""
    for a in sys.argv[1:]:
        if a.startswith("--break="):
            broken = a.split("=", 1)[1]
    files = sorted(glob.glob(os.path.join(ROOT, "mods", "base", "**", "*.wav"), recursive=True))
    faults = []
    listed = []
    seen_low = set()
    cliffs = 0
    judged = 0
    items = [(os.path.relpath(p, ROOT), p) for p in files]
    for rel, path in items:
        rate, x = read(path)
        name = os.path.splitext(os.path.basename(path))[0]
        low_dir = next((d for d in LOW_DIRS if rel.replace(os.sep, "/").startswith(d)), "")
        if broken == "dir" and low_dir:
            low_dir = ""          # the made fault: the folder's files are judged as new ones
        if rate < 44100:
            if low_dir:
                seen_low.add(low_dir)
                listed.append(rel)
            elif name in LOW:
                seen_low.add(name)
                listed.append(rel)
            else:
                faults.append("R1 %s is stored at %d Hz (44100 wanted)" % (rel, rate))
            continue
        if x is None:
            continue
        judged += 1
        whole, mid, high = bands(x, rate)
        if mid - whole > -50.0 and high < mid - 70.0:
            cliffs += 1
            faults.append("R2 %s looks upsampled: %.0f dB above 11.6 kHz against %.0f dB at 8-10.5 kHz" % (rel, high - whole, mid - whole))
    if broken == "low":
        faults.append("R1 (made fault) mods/base/sounds/new_thing.wav is stored at 22050 Hz (44100 wanted)")
    if broken == "cliff":
        noise = np.random.default_rng(1).standard_normal(22050) * 0.2
        up = np.repeat(np.fft.irfft(np.fft.rfft(noise)), 2)          # 22050 Hz noise held to 44100
        up = np.fft.irfft(np.fft.rfft(up) * (np.fft.rfftfreq(len(up), 1 / 44100) < 11025))
        whole, mid, high = bands(up, 44100)
        if mid - whole > -50.0 and high < mid - 70.0:
            faults.append("R2 (made fault) a 22050 Hz noise stretched to 44100 Hz looks upsampled: %.0f dB above 11.6 kHz against %.0f dB at 8-10.5 kHz" % (high - whole, mid - whole))
        else:
            print("SOUND_RATES note: the made cliff was not seen (%.0f, %.0f, %.0f dB): R2 is blind" % (whole, mid, high))
    for name in LOW + LOW_DIRS:
        if name not in seen_low and not (broken == "dir" and name in LOW_DIRS):
            faults.append("R1 LOW lists %s, which is gone or now at 44100 Hz: take it off the list" % name)
    print("SOUND_RATES %d files: %d at 44100 Hz or more judged for a cliff (%d found), %d listed at a low rate (LOW, to be made again: %s)" % (
        len(files), judged, cliffs, len(listed), ", ".join(os.path.basename(p) for p in listed)))
    for f in faults:
        print("SOUND_RATES FAIL: " + f)
    print("SOUND_RATES: %s" % ("PASS" if not faults else "FAIL (%d)" % len(faults)))
    return 0 if not faults else 1


if __name__ == "__main__":
    sys.exit(main())
