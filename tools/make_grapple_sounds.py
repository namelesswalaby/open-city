#!/usr/bin/env python3
"""Writes the synthetic stand-ins for the grappling hook and winching tether:
  mods/base/sounds/grapple_fire.wav     0.24 s pneumatic gas-piston launch thump + high wire hiss
  mods/base/sounds/grapple_hit.wav      0.20 s three-prong steel hook latch clink + taut cable twang
  mods/base/sounds/grapple_winch.wav    0.50 s seamless loopable electric winch motor + ratchet drum
  mods/base/sounds/grapple_release.wav  0.16 s spring latch release snap + short slack whip
  mods/base/sounds/grapple_miss.wav     0.22 s dry cable whip-out and snap-back when nothing is in reach

Every file is mono 16-bit PCM at 44100 Hz, peak-normalized near -6 dBFS so it sits cleanly on the
Foley bus and may be swapped for any recording of the same name (Mods.sound).

Run:  python tools/make_grapple_sounds.py
"""
import math
import os
import random
import struct
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOUNDS = os.path.join(ROOT, "mods", "base", "sounds")
RATE = 44100


def write_wav(filename, samples, target_peak=0.48):
    path = os.path.join(SOUNDS, filename)
    peak = max((abs(x) for x in samples), default=0.0) or 1.0
    gain = target_peak / peak
    raw = bytearray()
    for x in samples:
        v = int(max(-1.0, min(1.0, x * gain)) * 32767.0)
        raw += struct.pack("<h", v)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(bytes(raw))
    print("wrote", os.path.relpath(path, ROOT))


def make_fire():
    rng = random.Random(203001)
    secs = 0.24
    n = int(RATE * secs)
    out = [0.0] * n
    prev = 0.0
    phase = 0.0
    for i in range(n):
        t = i / RATE
        # Pneumatic piston thump pitching down 260 -> 78 Hz
        f_thump = 78.0 + 182.0 * math.exp(-t / 0.035)
        phase += 2.0 * math.pi * f_thump / RATE
        thump = math.sin(phase) * math.exp(-t / 0.055)
        # Broadband wire spool hiss (first-difference high-emphasis noise so spectrum reaches 20 kHz)
        wn = rng.uniform(-1.0, 1.0)
        hp = wn - 0.72 * prev
        prev = wn
        hiss_env = min(1.0, t / 0.008) * math.exp(-t / 0.13)
        # Rising metallic spool whine
        f_spool = 1400.0 + 2600.0 * (t / secs)
        whine = 0.18 * math.sin(2.0 * math.pi * f_spool * t) * hiss_env
        out[i] = (0.75 * thump + 0.34 * hp * hiss_env + whine) * min(1.0, (secs - t) * 250.0)
    write_wav("grapple_fire.wav", out, 0.50)


def make_hit():
    rng = random.Random(203002)
    secs = 0.20
    n = int(RATE * secs)
    out = [0.0] * n
    modes = [(1180.0, 1.0, 0.055), (2490.0, 0.75, 0.042), (3910.0, 0.55, 0.032),
             (6280.0, 0.38, 0.024), (9840.0, 0.24, 0.018), (14100.0, 0.16, 0.014)]
    twang_phase = 0.0
    for i in range(n):
        t = i / RATE
        attack = min(1.0, t * 1800.0)
        clink = sum(a * math.sin(2.0 * math.pi * f * t) * math.exp(-t / d) for f, a, d in modes)
        # Taut steel cable pitch-up twang 190 -> 340 Hz
        f_twang = 190.0 + 150.0 * (1.0 - math.exp(-t / 0.04))
        twang_phase += 2.0 * math.pi * f_twang / RATE
        twang = 0.45 * math.sin(twang_phase) * math.exp(-t / 0.09)
        transient = 0.55 * rng.uniform(-1.0, 1.0) * math.exp(-t / 0.006)
        out[i] = attack * (0.45 * clink + twang + transient) * min(1.0, (secs - t) * 250.0)
    write_wav("grapple_hit.wav", out, 0.52)


def make_winch():
    # Exact 0.50 s periodic loop: every harmonic and ratchet tooth has an integer cycle count over 0.50 s.
    rng = random.Random(203003)
    secs = 0.50
    n = int(RATE * secs)
    noise = [rng.uniform(-1.0, 1.0) for _ in range(n)]
    out = [0.0] * n
    teeth = 16  # 32 Hz ratchet click (16 clicks in 0.5 s)
    for i in range(n):
        t = i / RATE
        # DC electric winch motor fundamental 184 Hz (92 cycles in 0.5 s) + harmonics
        motor = (0.50 * math.sin(2.0 * math.pi * 184.0 * t)
                 + 0.30 * math.sin(2.0 * math.pi * 368.0 * t)
                 + 0.20 * math.sin(2.0 * math.pi * 736.0 * t)
                 + 0.10 * math.sin(2.0 * math.pi * 1472.0 * t))
        # Periodic ratchet pawl click + high cable friction
        tooth_pos = (t * (teeth / secs)) % 1.0
        click_env = math.exp(-tooth_pos * 11.0)
        hp_noise = noise[i] - 0.65 * noise[(i - 1) % n]
        pawl = click_env * (0.35 * math.sin(2.0 * math.pi * 2944.0 * t) + 0.28 * hp_noise)
        wire = 0.10 * hp_noise
        out[i] = 0.55 * motor + pawl + wire
    write_wav("grapple_winch.wav", out, 0.42)


def make_release():
    rng = random.Random(203004)
    secs = 0.16
    n = int(RATE * secs)
    out = [0.0] * n
    phase = 0.0
    prev = 0.0
    for i in range(n):
        t = i / RATE
        attack = min(1.0, t * 1800.0)
        # Spring pawl snap + downward slack drop 520 -> 140 Hz
        f_drop = 140.0 + 380.0 * math.exp(-t / 0.045)
        phase += 2.0 * math.pi * f_drop / RATE
        snap = 0.5 * math.sin(2.0 * math.pi * 3120.0 * t) * math.exp(-t / 0.02)
        wn = rng.uniform(-1.0, 1.0)
        hp = wn - 0.68 * prev
        prev = wn
        whip = 0.35 * hp * math.exp(-t / 0.05)
        out[i] = attack * (0.55 * math.sin(phase) * math.exp(-t / 0.07) + snap + whip) * min(1.0, (secs - t) * 250.0)
    write_wav("grapple_release.wav", out, 0.46)


def make_miss():
    rng = random.Random(203005)
    secs = 0.22
    n = int(RATE * secs)
    out = [0.0] * n
    prev = 0.0
    for i in range(n):
        t = i / RATE
        attack = min(1.0, t * 1500.0)
        wn = rng.uniform(-1.0, 1.0)
        hp = wn - 0.7 * prev
        prev = wn
        # Outward whip (0..0.11 s) then snap-back recoil click at 0.11 s
        out_env = math.exp(-t / 0.065)
        recoil_t = max(0.0, t - 0.105)
        recoil_env = (min(1.0, recoil_t * 1600.0) * math.exp(-recoil_t / 0.035)) if t >= 0.105 else 0.0
        recoil_clack = recoil_env * (0.55 * math.sin(2.0 * math.pi * 1680.0 * recoil_t) + 0.45 * hp)
        whip = 0.42 * hp * out_env + 0.3 * math.sin(2.0 * math.pi * (950.0 - 2200.0 * t) * t) * out_env
        out[i] = attack * (whip + recoil_clack) * min(1.0, (secs - t) * 250.0)
    write_wav("grapple_miss.wav", out, 0.45)


def main():
    make_fire()
    make_hit()
    make_winch()
    make_release()
    make_miss()


if __name__ == "__main__":
    main()
