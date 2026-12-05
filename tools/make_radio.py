"""Writes the placeholder radio stations into mods/base/radio/.

The music is made by formula (stock chord loops, seeded melodies, additive synthesis),
so the game has something on the radio and nothing in it is anyone else's recording.
It is a stand-in: replace any track with your own, or add a station of your own
(see mods/base/radio/README.md for the format; a station is a folder).

Run:  python tools/make_radio.py            (all stations)
      python tools/make_radio.py grid_99    (one of them)
      python tools/make_radio.py report     (also print each track's level and balance over time)

It runs itself inside Blender, as art/build.py does for models, because Blender's
Python has numpy (fast synthesis) and Blender can save Ogg Vorbis. Blender is found
from the OC_BLENDER environment variable, or the usual install places.

For each track it prints the length, the peak and the RMS level in dBFS. Tracks are
levelled to about -16 dBFS RMS with peaks under -1 dBFS, so the stations sit at one
loudness; aim for something similar with your own (or set "gain_db" on a track).
"""
import glob, json, math, os, shutil, subprocess, sys, tempfile, wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "radio")
RATE = 44100
TARGET_RMS_DB = -16.0
PEAK_DB = -1.0

try:
    import bpy
    import numpy as np
    INSIDE = True
except ImportError:
    INSIDE = False


def launch(script=None):
    """Runs `script` (this file unless another is given) inside Blender, printing its RADIO lines."""
    places = [
        os.environ.get("OC_BLENDER", ""),
        shutil.which("blender") or "",
        r"G:\Steam\steamapps\common\Blender\blender.exe",
        r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe",
    ] + sorted(glob.glob(r"C:\Program Files\Blender Foundation\*\blender.exe"), reverse=True) + [
        "/Applications/Blender.app/Contents/MacOS/Blender",
    ]
    blender = next((p for p in places if p and os.path.exists(p)), None)
    if not blender:
        sys.exit("Blender not found. Set OC_BLENDER to the full path of blender.exe.")
    run = subprocess.run([blender, "--background", "--factory-startup", "--python-exit-code", "1",
                          "--python", os.path.abspath(script or __file__), "--"] + sys.argv[1:],
                         capture_output=True, text=True)
    for line in run.stdout.splitlines():
        if line.startswith("RADIO"):
            print(line)
    if run.returncode != 0:
        print(run.stdout[-3000:])
        print(run.stderr[-3000:])
        sys.exit("make_radio failed")


# ---------------------------------------------------------------------------
# Sound sources. Everything is a mono numpy array at RATE; the mixer places it.
# ---------------------------------------------------------------------------

_cache = {}


def hz(midi):
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def partials(freq, seconds, kind, bright=6000.0):
    """A note built from sine partials, so nothing aliases.
    kind: "pluck" (bright at the start, each partial dying faster than the one below: a
          plucked or struck sound), "saw" (steady, 1/k), "square" (odd partials),
          "soft" (1/k^2: close to a triangle), "sub" (a sine and a little second partial)."""
    key = (round(freq, 3), round(seconds, 4), kind, bright)
    if key in _cache:
        return _cache[key]
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    out = np.zeros(n)
    top = max(1, min(int(bright / freq), 28))
    for k in range(1, top + 1):
        if kind == "square" and k % 2 == 0:
            continue
        if kind == "sub" and k > 2:
            break
        amp = {"pluck": 1.0 / k, "saw": 1.0 / k, "square": 1.0 / k, "soft": 1.0 / (k * k), "sub": 1.0 if k == 1 else 0.25}[kind]
        wave_k = np.sin(2.0 * np.pi * freq * k * t + 0.7 * k)
        if kind == "pluck":
            wave_k *= np.exp(-t * (1.5 + 2.2 * k))
        out += amp * wave_k
    _cache[key] = out
    return out


def env(n, attack, release, hold=1.0, decay=0.0):
    """Attack and release ramps (seconds) over n samples; with decay > 0 the level falls
    from 1 towards `hold` at that rate (per second) after the attack."""
    e = np.ones(n)
    a = max(1, int(attack * RATE))
    r = max(1, int(release * RATE))
    if decay > 0.0:
        t = np.arange(n) / RATE
        e = hold + (1.0 - hold) * np.exp(-t * decay)
    e[:min(a, n)] *= np.linspace(0.0, 1.0, min(a, n))
    e[-min(r, n):] *= np.linspace(1.0, 0.0, min(r, n))
    return e


def kick(rng):
    n = int(0.42 * RATE)
    t = np.arange(n) / RATE
    f = 44.0 + 95.0 * np.exp(-t * 38.0)
    body = np.sin(2.0 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 8.5)
    click = rng.uniform(-1, 1, n) * np.exp(-t * 900.0) * 0.25
    return body + click


def snare(rng):
    n = int(0.3 * RATE)
    t = np.arange(n) / RATE
    noise = rng.uniform(-1, 1, n)
    noise = noise - np.convolve(noise, np.ones(12) / 12.0, "same")      # take the low end out
    return noise * np.exp(-t * 21.0) * 0.9 + np.sin(2.0 * np.pi * 186.0 * t) * np.exp(-t * 32.0) * 0.6


def hat(rng, open_=False):
    n = int((0.28 if open_ else 0.07) * RATE)
    t = np.arange(n) / RATE
    noise = np.diff(rng.uniform(-1, 1, n + 2), 2)                      # twice differenced: only the top
    return noise * np.exp(-t * (16.0 if open_ else 75.0)) * 0.35


class Mix:
    """Stereo buses to place sounds on."""

    def __init__(self, seconds, names):
        self.n = int(seconds * RATE)
        self.bus = {name: np.zeros((2, self.n)) for name in names}

    def add(self, bus, sound, at_seconds, gain=1.0, pan=0.0):
        start = int(at_seconds * RATE)
        if start >= self.n:
            return
        sound = sound[:self.n - start]
        left = gain * math.cos((pan + 1.0) * math.pi / 4.0)            # equal-power pan, -1 left to +1 right
        right = gain * math.sin((pan + 1.0) * math.pi / 4.0)
        self.bus[bus][0, start:start + len(sound)] += sound * left
        self.bus[bus][1, start:start + len(sound)] += sound * right


def echo(x, seconds, feedback, wet):
    """Ping-pong echo: each repeat comes back on the other side."""
    d = int(seconds * RATE)
    y = np.zeros_like(x)
    y[:, d:] = x[::-1, :-d] * 1.0
    for i in range(2 * d, x.shape[1], d):
        j = min(i + d, x.shape[1])
        y[:, i:j] += feedback * y[::-1, i - d:i - d + (j - i)]
    return x + wet * y


def room(x, wet):
    """A cheap room: four comb filters a side, damped. Enough to take the dryness off."""
    out = np.zeros_like(x)
    damp = np.ones(9) / 9.0
    for side in range(2):
        src = np.convolve(x[side], damp, "same")
        for d, g in ((1557, 0.74), (1617, 0.72), (1491, 0.75), (1422, 0.71)):
            d += 23 * side                                              # the two sides differ a little, for width
            y = src.copy()
            for i in range(d, len(y), d):
                j = min(i + d, len(y))
                y[i:j] += g * y[i - d:i - d + (j - i)]
            out[side] += y * 0.25
    return x + wet * out


def master(x, fade_out):
    x = x - x.mean(axis=1, keepdims=True)
    f = int(fade_out * RATE)
    x[:, -f:] *= np.linspace(1.0, 0.0, f) ** 1.5
    x[:, :441] *= np.linspace(0.0, 1.0, 441)
    # No dead air: cut where the fade has gone 50 dB under the loudest moment, and close the last 30 ms.
    loud = np.abs(x).max(axis=0)
    alive = np.nonzero(loud > loud.max() * 0.003)[0]
    x = x[:, :int(alive[-1]) + 1].copy()
    x[:, -1323:] *= np.linspace(1.0, 0.0, 1323)
    rms = math.sqrt(float((x ** 2).mean()))
    x = x * (10.0 ** (TARGET_RMS_DB / 20.0) / rms)
    ceiling = 10.0 ** (PEAK_DB / 20.0)
    knee = ceiling * 0.7                                                # below this nothing is touched
    over = np.abs(x) > knee
    x[over] = np.sign(x[over]) * (knee + (ceiling - knee) * np.tanh((np.abs(x[over]) - knee) / (ceiling - knee)))
    return x


# ---------------------------------------------------------------------------
# Music. Stock chord loops; melodies drawn from a seeded walk over a five-note scale.
# ---------------------------------------------------------------------------

QUALITY = {"maj": [0, 4, 7], "m": [0, 3, 7], "maj7": [0, 4, 7, 11], "m7": [0, 3, 7, 10], "7": [0, 4, 7, 10],
           "m9": [0, 3, 7, 10, 14], "add9": [0, 4, 7, 14], "sus2": [0, 2, 7]}


def voicing(root, quality, low=55):
    """The chord's notes folded into one octave upwards of `low`, so chords lead into each other."""
    return sorted(low + ((root + i - low) % 12) for i in QUALITY[quality])


def bass_note(root):
    return 33 + ((root - 33) % 12)


def melody(rng, scale, chord, bars, last, busy):
    """[(beat, length in beats, midi)] for `bars` bars of four. Lands on a chord note at the
    start of each bar, then walks the scale by steps, resting now and then."""
    cells = ([[0, 1.5], [1.5, 0.5], [2, 1], [3, 1]], [[0, 1], [1, 1], [2.5, 0.5], [3, 1]],
             [[0, 2], [2, 0.5], [2.5, 0.5], [3, 1]], [[0.5, 0.5], [1, 1], [2, 2]],
             [[0, 0.75], [0.75, 0.75], [1.5, 0.5], [2, 2]])
    notes = []
    idx = min(range(len(scale)), key=lambda i: abs(scale[i] - last))
    for bar in range(bars):
        tones = [i for i, m in enumerate(scale) if (m - chord[bar % len(chord)][0]) % 12 in QUALITY[chord[bar % len(chord)][1]]]
        cell = cells[rng.integers(len(cells))]
        for j, (beat, length) in enumerate(cell):
            if j == 0 and tones:
                idx = min(tones, key=lambda i: abs(i - idx))
            else:
                idx = int(np.clip(idx + rng.choice([-2, -1, -1, 1, 1, 2]), 0, len(scale) - 1))
            if j > 0 and rng.random() > busy:
                continue
            notes.append((bar * 4 + beat, length, scale[idx]))
    return notes, scale[idx]


def five_notes(root, minor, low, high):
    steps = [0, 3, 5, 7, 10] if minor else [0, 2, 4, 7, 9]
    return [m for m in range(low, high + 1) if (m - root) % 12 in steps]


def tide(seed, bpm, key, minor, chords, bars=20):
    """Slow evening music: struck-string chords, a round bass, a lazy beat, a melody that comes and goes."""
    rng = np.random.default_rng(seed)
    beat = 60.0 / bpm
    seconds = bars * 4 * beat + 2.5
    mix = Mix(seconds, ["keys", "pad", "bass", "drums", "lead"])
    swing = beat * 0.08
    scale = five_notes(key, minor, 67, 86)
    last = scale[len(scale) // 2]
    k, s, h, ho = kick(rng), snare(rng), hat(rng), hat(rng, True)
    for bar in range(bars):
        t0 = bar * 4 * beat
        root, quality = chords[bar % len(chords)]
        notes = voicing(root, quality)
        section = bar // 4                      # 0 intro, 1 A, 2 B, 3 A, 4 B and out
        drums_on = 1 <= section and bar < bars - 2
        lead_on = section in (2, 4) and bar < bars - 1
        # Chords: on the one, and pushed just ahead of the three.
        for at, level in ((0.0, 1.0), (2.5, 0.6)):
            for i, m in enumerate(notes):
                n = partials(hz(m), beat * 2.4, "pluck", 5000.0)
                mix.add("keys", n * env(len(n), 0.004, 0.25), t0 + at * beat + i * 0.012, 0.26 * level, -0.5 + i / max(1, len(notes) - 1))
        # A quiet held chord behind, the two sides a few cents apart.
        for i, m in enumerate(notes):
            for side, cents in ((-0.8, -5.0), (0.8, 5.0)):
                n = partials(hz(m) * 2.0 ** (cents / 1200.0), beat * 4.0, "soft", 3000.0)
                mix.add("pad", n * env(len(n), 0.6, 0.9), t0, 0.08, side)
        # Bass: the root on the one, again before the three, a fifth as a pickup now and then.
        if section >= 1 or bar == 3:
            b = bass_note(root)
            for at, length, m in ((0.0, 1.4, b), (2.5, 1.0, b)) + (((3.5, 0.5, b + 7),) if rng.random() < 0.45 else ()):
                n = partials(hz(m), beat * length, "sub")
                mix.add("bass", n * env(len(n), 0.008, 0.08, 0.6, 3.0), t0 + at * beat, 0.24)
        if drums_on:
            for at in (0.0, 2.5):
                mix.add("drums", k, t0 + at * beat, 0.42)
            for at in (1.0, 3.0):
                mix.add("drums", s, t0 + at * beat, 0.5)
            for eighth in range(8):
                late = swing if eighth % 2 else 0.0
                mix.add("drums", ho if eighth == 7 and bar % 4 == 3 else h, t0 + eighth * beat / 2.0 + late, 0.9 if eighth % 2 == 0 else 0.55, 0.3)
        if lead_on:
            line, last = melody(rng, scale, chords[bar % len(chords):] + chords[:bar % len(chords)], 1, last, 0.75)
            for at, length, m in line:
                n = partials(hz(m), beat * length * 1.3, "pluck", 7000.0) + 0.5 * partials(hz(m) * 1.003, beat * length * 1.3, "soft", 4000.0)
                mix.add("lead", n * env(len(n), 0.006, 0.12), t0 + at * beat, 0.32, 0.15)
    wet = echo(mix.bus["lead"], beat * 0.75, 0.35, 0.3) + echo(mix.bus["keys"], beat * 1.5, 0.2, 0.12)
    out = room(wet + mix.bus["pad"], 0.25) + mix.bus["bass"] + room(mix.bus["drums"], 0.06)
    return master(out, 3.5)


def grid(seed, bpm, key, minor, chords, bars=28):
    """Driving night music: a kick on every beat, a busy bass, a running pattern of chord
    notes on top, a held chord that ducks under each kick."""
    rng = np.random.default_rng(seed)
    beat = 60.0 / bpm
    step = beat / 4.0
    seconds = bars * 4 * beat + 2.0
    mix = Mix(seconds, ["pad", "arp", "bass", "drums", "lead"])
    scale = five_notes(key, minor, 69, 88)
    last = scale[len(scale) // 2]
    k, s, h, ho = kick(rng), snare(rng), hat(rng), hat(rng, True)
    bass_pattern = [1, 0, 1, 1, 0, 1, 1, 0, 1, 1, 0, 1, 0, 1, 1, 2]       # 0 rest, 1 root, 2 octave up
    for i in rng.choice(16, 3, replace=False):
        bass_pattern[int(i)] = int(rng.choice([0, 1, 2]))
    bass_pattern[0] = 1
    arp_order = [int(v) for v in rng.permutation(4)] * 4
    kicks = []
    for bar in range(bars):
        t0 = bar * 4 * beat
        root, quality = chords[bar % len(chords)]
        notes = voicing(root, quality, 57)
        # 0-3 intro, 4-11 A, 12-15 breakdown, 16-23 B, 24-27 out
        kick_on = not 12 <= bar < 16
        bass_on = bar >= 2 and not 12 <= bar < 14 and bar < bars - 2
        arp_on = 4 <= bar < bars - 2
        pad_on = bar >= 4
        lead_on = 16 <= bar < 24
        if pad_on:
            for m in notes:
                for side, cents in ((-0.9, -7.0), (0.9, 7.0)):
                    n = partials(hz(m) * 2.0 ** (cents / 1200.0), beat * 4.0, "saw", 2600.0)
                    mix.add("pad", n * env(len(n), 0.05, 0.3), t0, 0.11, side)
        if bass_on:
            b = bass_note(root)
            for i, what in enumerate(bass_pattern):
                if what:
                    n = partials(hz(b + 12 * (what - 1)), step * 0.95, "pluck", 2200.0) + 0.35 * partials(hz(b), step * 0.95, "sub")
                    mix.add("bass", n * env(len(n), 0.003, 0.02), t0 + i * step, 0.22)
        if arp_on:
            tones = notes + [notes[0] + 12]
            for i in range(16):
                m = tones[arp_order[i] % len(tones)] + 12
                n = partials(hz(m), step * 2.2, "pluck", 8000.0)
                mix.add("arp", n * env(len(n), 0.002, 0.05), t0 + i * step, 0.24 if i % 4 else 0.3, -0.6 if i % 2 else 0.6)
        for b in range(4):
            if kick_on:
                mix.add("drums", k, t0 + b * beat, 0.45)
                kicks.append(t0 + b * beat)
            if b in (1, 3) and (kick_on or bar >= 14):
                mix.add("drums", s, t0 + b * beat, 0.5)
            if bar >= 1:
                mix.add("drums", ho, t0 + (b + 0.5) * beat, 0.6, -0.2)
            if bar >= 4:
                for sixteenth in (1, 3):
                    mix.add("drums", h, t0 + b * beat + sixteenth * step, 0.4, 0.4)
        if lead_on and bar % 2 == 0:
            line, last = melody(rng, scale, chords[bar % len(chords):] + chords[:bar % len(chords)], 2, last, 0.6)
            for at, length, m in line:
                n = int(beat * length * 1.1 * RATE)
                t = np.arange(n) / RATE
                wobble = 1.0 + 0.004 * np.sin(2.0 * np.pi * 5.5 * t) * np.minimum(1.0, t / 0.25)     # the pitch wavers once a note is held
                note = np.zeros(n)
                for harmonic in (1, 3, 5, 7):
                    note += np.sin(2.0 * np.pi * hz(m) * harmonic * np.cumsum(wobble) / RATE) / harmonic
                mix.add("lead", note * env(n, 0.015, 0.1), t0 + at * beat, 0.24, 0.0)
    # The held chord ducks under each kick, as a compressor keyed from the kick would make it.
    duck = np.ones(mix.n)
    for at in kicks:
        i = int(at * RATE)
        n = min(int(0.3 * RATE), mix.n - i)
        duck[i:i + n] = np.minimum(duck[i:i + n], 1.0 - 0.65 * np.exp(-np.arange(n) / RATE * 9.0))
    pad = mix.bus["pad"] * duck
    wet = echo(mix.bus["arp"], step * 3.0, 0.4, 0.3) + echo(mix.bus["lead"], beat * 0.75, 0.4, 0.35)
    out = room(wet + pad, 0.18) + mix.bus["bass"] + room(mix.bus["drums"], 0.04)
    return master(out, 3.0)


STATIONS = {
    "low_tide": {
        "name": "Low Tide 88", "dial": 88.1,
        "about": "Slow evening music. Made by formula (tools/make_radio.py) as a stand-in: replace the tracks with your own.",
        "tracks": [
            ("harbour_lights", "Harbour Lights", lambda: tide(11, 84, 9, True, [(9, "m7"), (5, "maj7"), (0, "maj7"), (7, "7")])),
            ("slack_water", "Slack Water", lambda: tide(12, 88, 2, True, [(2, "m9"), (10, "maj7"), (5, "maj7"), (0, "7")])),
            ("last_ferry", "Last Ferry", lambda: tide(13, 80, 7, False, [(7, "add9"), (4, "m7"), (0, "maj7"), (2, "sus2")])),
        ],
    },
    "grid_99": {
        "name": "Grid 99", "dial": 99.3,
        "about": "Driving night music. Made by formula (tools/make_radio.py) as a stand-in: replace the tracks with your own.",
        "tracks": [
            ("overpass", "Overpass", lambda: grid(21, 122, 6, True, [(6, "m"), (2, "maj"), (9, "maj"), (4, "maj")])),
            ("green_wave", "Green Wave", lambda: grid(22, 126, 0, True, [(0, "m"), (8, "maj"), (3, "maj"), (10, "maj")])),
            ("night_shift", "Night Shift", lambda: grid(23, 118, 9, True, [(9, "m"), (9, "m"), (5, "maj"), (7, "maj")])),
        ],
    },
}


def save_ogg(x, path, bitrate=128):
    """16-bit with dither to a temporary .wav, then Blender mixes it down to Ogg Vorbis."""
    rng = np.random.default_rng(1)
    dither = (rng.random(x.shape) - rng.random(x.shape)) / 32768.0
    pcm = np.clip(np.round((x + dither) * 32767.0), -32768, 32767).astype("<i2")
    tmp = os.path.join(tempfile.gettempdir(), "oc_radio_tmp.wav")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm.T.tobytes())
    scene = bpy.context.scene
    editor = scene.sequence_editor_create()
    strips = editor.strips if hasattr(editor, "strips") else editor.sequences
    for old in list(strips):
        strips.remove(old)
    scene.render.fps = 100
    scene.frame_start = 1
    scene.frame_end = int(math.ceil(x.shape[1] / RATE * 100))
    strips.new_sound("track", tmp, 1, 1)
    bpy.ops.sound.mixdown(filepath=path, check_existing=False, container="OGG", codec="VORBIS", format="F32", mixrate=RATE, channels="STEREO", bitrate=bitrate)
    os.remove(tmp)


def report(x):
    """For checking a track without ears: every eight seconds, the level and how it is
    shared between the low end (under 150 Hz), the middle and the top (over 2 kHz), and
    how alike the two sides are (1 = mono, 0 = unrelated)."""
    span = 8 * RATE
    for i in range(0, x.shape[1], span):
        part = x[:, i:i + span]
        if part.shape[1] < RATE:
            break
        mono = part.mean(axis=0)
        power = np.abs(np.fft.rfft(mono)) ** 2
        freqs = np.fft.rfftfreq(len(mono), 1.0 / RATE)
        total = power.sum() + 1e-12
        low, top = power[freqs < 150.0].sum() / total, power[freqs > 2000.0].sum() / total
        alike = float(np.corrcoef(part[0], part[1])[0, 1])
        print("RADIO    %3d s: %6.1f dBFS RMS, peak %5.1f; low %2d%% middle %2d%% top %2d%%; sides alike %.2f" % (
            i // RATE, 10.0 * math.log10(float((part ** 2).mean()) + 1e-12), 20.0 * math.log10(float(np.abs(part).max()) + 1e-9),
            round(low * 100), round((1.0 - low - top) * 100), round(top * 100), alike))


def main():
    wanted = [a for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else []
    names = [a for a in wanted if a != "report"]
    for folder, station in STATIONS.items():
        if names and folder not in names:
            continue
        out = os.path.join(OUT, folder)
        os.makedirs(out, exist_ok=True)
        listed = []
        for file, title, make in station["tracks"]:
            x = make()
            peak = 20.0 * math.log10(float(np.abs(x).max()))
            rms = 20.0 * math.log10(math.sqrt(float((x ** 2).mean())))
            path = os.path.join(out, file + ".ogg")
            save_ogg(x, path)
            print("RADIO %s/%s.ogg: %.1f s, peak %.1f dBFS, RMS %.1f dBFS, %d kB" % (folder, file, x.shape[1] / RATE, peak, rms, os.path.getsize(path) // 1024))
            listed.append({"file": file + ".ogg", "title": title, "by": "the house machine"})
            if "report" in wanted:
                report(x)
        with open(os.path.join(out, "station.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump({"name": station["name"], "dial": station["dial"], "about": station["about"], "order": "list", "tracks": listed}, f, indent=2)
            f.write("\n")
    print("RADIO done")


if __name__ == "__main__":      # (not when tools/make_claude_radio.py borrows the parts above)
    if INSIDE:
        main()
    elif "formula" not in sys.argv[1:]:
        # Since 2026-12-04 all the game's own music is on one station, Claude Radio, by the
        # owner's word; the rest of the dial is for other people's. This file is still the
        # workshop that tool borrows from, and it can still make the two old formula
        # stations, but only when asked.
        print("Grid 99 and Low Tide are closed: their songs were written out and are on Claude Radio (tools/make_claude_radio.py).")
        print("To make the old formula loops, as two stations of their own again:  python tools/make_radio.py formula")
    else:
        sys.argv.remove("formula")
        launch()
