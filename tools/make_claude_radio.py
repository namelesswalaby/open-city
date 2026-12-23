"""Writes the Claude Radio station into mods/base/radio/claude_radio/.

An hour and more that goes round: twenty-three pieces of music with the host talking
between them (ten at first; five more on 2026-12-04 when the owner asked for more; then the
eight written for Grid 99 and Low Tide 88, when he asked for all of the game's own music
to be on one station and the rest of the dial left for other people's).
Unlike the two formula stations (tools/make_radio.py) every piece here is written out:
a song is a table (SONGS below) of its form, its chords, its tunes note by note, its
drum patterns and who plays in which section. The band that plays the table is the code
in the middle of this file. Nothing here is anyone else's recording or anyone else's tune.

Run:  python tools/make_claude_radio.py                 everything
      python tools/make_claude_radio.py first_light     one song (its file name)
      python tools/make_claude_radio.py host            only the host's lines
      python tools/make_claude_radio.py music           only the music
      python tools/make_claude_radio.py report          also print level and balance over time
      python tools/make_claude_radio.py lint            check the tunes against the chords; makes no sound

THE HOST'S VOICE. The words are in HOST below. For each line the tool looks for a recording
at tools/radio_voice/claude_radio/host_01.wav (… host_23.wav; 16 or 24 bit PCM, any rate, mono
or stereo, spoken dry). Where there is none it speaks the line itself: with Piper (a
text-to-speech program) in a voice trained on public-domain recordings, then lowered and
made a robot's (robot() below). Which voice, whose recordings, where their licence was read
and the robot's settings are data: tools/radio_talk/claude.json. Piper and the voice are
fetched once into .test/piper/ (that file says how) and are never committed. Either way
the voice is levelled and laid over a quiet bed in the key of the song it leads into.
To replace the host: record the lines, put them in that folder, run
`python tools/make_claude_radio.py host`.
(Until 2026-12-05 the stand-in was a voice that comes with Windows. Its maker's terms do
not plainly allow recordings of it to be given away, so it is no longer used.)

Like make_radio.py this runs itself inside Blender (for numpy and Ogg Vorbis).
"""
import json, math, os, subprocess, sys, tempfile, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_radio as R
from make_radio import RATE, hz, partials, env, echo, room, master

if R.INSIDE:
    import numpy as np

FOLDER = "claude_radio"
VOICE_DIR = os.path.join(R.ROOT, "tools", "radio_voice", FOLDER)
with open(os.path.join(R.ROOT, "tools", "radio_talk", "claude.json"), encoding="utf-8") as _f:
    WHO = json.load(_f)                 # the host's voice: which, whose recordings, their licence, and how it is made a robot's
PIPER = os.path.join(R.ROOT, ".test", "piper")
PIPER_PYTHON = os.path.join(PIPER, "venv", "Scripts", "python.exe") if os.name == "nt" else os.path.join(PIPER, "venv", "bin", "python")
HOST_RMS_DB = -17.0                     # the voice while it is speaking
BED_UNDER_DB = 15.0                     # how far under the voice the bed sits

# ---------------------------------------------------------------------------
# Reading the tables: notes, chords, tunes. (No numpy here, so `lint` runs anywhere.)
# ---------------------------------------------------------------------------

NOTE = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
NAMES = ["c", "c#", "d", "eb", "e", "f", "f#", "g", "ab", "a", "bb", "b"]
CHORDS = {
    "": [0, 4, 7], "m": [0, 3, 7], "7": [0, 4, 7, 10], "maj7": [0, 4, 7, 11], "m7": [0, 3, 7, 10],
    "6": [0, 4, 7, 9], "m6": [0, 3, 7, 9], "9": [0, 4, 7, 10, 14], "maj9": [0, 4, 7, 11, 14], "m9": [0, 3, 7, 10, 14],
    "add9": [0, 4, 7, 14], "sus2": [0, 2, 7], "sus4": [0, 5, 7], "7sus4": [0, 5, 7, 10], "m7b5": [0, 3, 6, 10],
    "dim7": [0, 3, 6, 9], "7b9": [0, 4, 7, 10, 13], "7#9": [0, 4, 7, 10, 15], "13": [0, 4, 7, 10, 14, 21],
}


# The whole station's trim (station.json "gain_db"): -2 dB puts the loudest song under a car's engine at
# half revs and keeps the four songs the Vorbis coder takes a little over full scale under it as played
# (tools/sounds.py, the mix and M1; pool P89).
STATION_GAIN_DB = -2.0

def pitch(name):
    """ "f#5" -> 78. c4 is middle C (60)."""
    pc, i = NOTE[name[0]], 1
    while name[i] in "#b":
        pc += 1 if name[i] == "#" else -1
        i += 1
    return 12 * (int(name[i:]) + 1) + pc


def parse_chord(sym):
    root, i = NOTE[sym[0].lower()], 1
    if i < len(sym) and sym[i] in "#b":
        root += 1 if sym[i] == "#" else -1
        i += 1
    if sym[i:] not in CHORDS:
        raise ValueError("chord not known: " + sym)
    return {"name": sym, "root": root % 12, "tones": CHORDS[sym[i:]]}


def parse_chords(line):
    """ "Fmaj7 | Gm7 C7" -> a list of bars, each a list of chords that share the bar evenly."""
    return [[parse_chord(c) for c in bar.split()] for bar in line.split("|")]


_tunes = {}


def parse_tune(text, meter):
    """ "a4:1.5 c5:.5 r:2 | …" -> a list of bars of (beat, length in beats, midi). r is a rest.
    Every bar has to add up to the meter, which catches most slips of the pen."""
    if (text, meter) not in _tunes:
        bars = []
        for bar in text.split("|"):
            at, notes = 0.0, []
            for tok in bar.split():
                name, length = tok.split(":")
                if name != "r":
                    notes.append((at, float(length), pitch(name)))
                at += float(length)
            if abs(at - meter) > 1e-6:
                raise ValueError("this bar is %g beats, not %g: %s" % (at, meter, bar.strip()))
            bars.append(notes)
        _tunes[(text, meter)] = bars
    return _tunes[(text, meter)]


def pick(table, variant, section):
    """A part's pattern for this bar: the variant the form asks for ("drums:lite"), else the
    one named after the section, else "default". None = the part has nothing to play here."""
    if variant and variant in table:
        return table[variant]
    return table.get(section, table.get("default"))


def per_bar(pattern, i):
    """A pattern may be one bar, or a list of bars that are gone through in turn."""
    if isinstance(pattern, list) and pattern and isinstance(pattern[0], (list, dict)):
        return pattern[i % len(pattern)]
    return pattern


def plan(song):
    """Every bar of the song in order: its section, its chords and who is playing."""
    lines = {k: parse_chords(v) for k, v in song["chords"].items()}
    bars = []
    for e, (section, count, tokens) in enumerate(song["form"]):
        active = {}
        for tok in tokens.split():
            name, _, variant = tok.partition(":")
            if name not in song["parts"]:
                raise ValueError("%s: no part called %s" % (song["title"], name))
            active[name] = variant or None
        for i in range(count):
            bars.append({"entry": e, "section": section, "i": i, "n": count, "chords": lines[section][i % len(lines[section])], "active": active})
    return bars


def fits(chord):
    """The notes a tune can lean on over this chord: its own, the ninth, the eleventh on a
    minor chord, the sixth on a major one."""
    t = {i % 12 for i in chord["tones"]}
    ok = set(t)
    if 1 not in t and not (3 in t and 4 in t) and not (3 in t and 6 in t):
        ok.add(2)
    if 3 in t and 4 not in t and 6 not in t:
        ok.add(5)
    if 4 in t:
        ok.add(9)
    return ok


def lint(song):
    """Every note that starts a bar or is held a beat and a half has to fit its chord."""
    meter = song.get("meter", 4)
    found = []
    for bar in plan(song):
        for name, variant in bar["active"].items():
            part = song["parts"][name]
            if "tune" not in part:
                continue
            text = pick(part["tune"], variant, bar["section"])
            if text is None:
                found.append("%s has no tune for %s" % (name, bar["section"]))
                continue
            tune = parse_tune(text, meter)
            for b, length, m, *_ in tune[bar["i"] % len(tune)]:
                span = meter / len(bar["chords"])
                chord = bar["chords"][min(len(bar["chords"]) - 1, int(b / span))]
                if (b == 0 or length >= 1.5) and (m - chord["root"]) % 12 not in fits(chord):
                    found.append("%s, %s bar %d beat %g: %s over %s" % (name, bar["section"], bar["i"] % len(tune) + 1, b + 1, NAMES[m % 12], chord["name"]))
    return sorted(set(found))


# ---------------------------------------------------------------------------
# Instruments. Each is f(midi, seconds, loudness 0..1) -> a mono array. Sine partials and
# simple FM only, so nothing aliases. A louder note is also a brighter one.
# ---------------------------------------------------------------------------

_memo = {}


def memo(fn):
    def wrapped(m, sec, vel=0.8):
        key = (fn.__name__, round(float(m), 3), round(sec, 4), round(vel, 1))
        if key not in _memo:
            _memo[key] = fn(m, sec, round(vel, 1)).astype(np.float32)
        return _memo[key]
    return wrapped


def _nt(sec):
    n = max(64, int(sec * RATE))
    return n, np.arange(n) / RATE


def _tail(n, sec):
    return min(0.06, sec * 0.3)


@memo
def epiano(m, sec, vel):
    """An electric piano: a sine bent by itself (more at the start, and more when struck
    hard), and a high tine that is gone in a moment."""
    n, t = _nt(sec)
    f = hz(m)
    w = 2.0 * np.pi * f * t
    body = np.sin(w + ((0.5 + 1.9 * vel) * np.exp(-t * 4.5) + 0.12) * np.sin(w)) * np.exp(-t * (0.8 + f / 800.0))
    r = 14 if f * 14 < 10000 else 7 if f * 7 < 10000 else 4
    return (body + np.sin(w * r) * np.exp(-t * 16.0) * 0.16 * vel) * env(n, 0.003, _tail(n, sec))


@memo
def organ(m, sec, vel):
    n, t = _nt(sec)
    f = hz(m)
    out = np.zeros(n)
    for r, a in ((0.5, 0.5), (1, 1.0), (2, 0.7), (3, 0.45), (4, 0.3), (6, 0.15)):
        if f * r < 9000:
            out += a * np.sin(2.0 * np.pi * f * r * t + r)
    click = np.random.default_rng(int(m)).uniform(-1, 1, n) * np.exp(-t * 500.0) * 0.3
    return (out + click) * env(n, 0.004, min(0.03, sec * 0.3))


@memo
def vibes(m, sec, vel):
    n, t = _nt(sec)
    f = hz(m)
    w = 2.0 * np.pi * f * t
    out = np.sin(w) * np.exp(-t * 1.4) + (0.2 + 0.25 * vel) * np.sin(4 * w + 1) * np.exp(-t * 5.5)
    if f * 10 < 12000:
        out += 0.12 * vel * np.sin(10 * w + 2) * np.exp(-t * 13.0)
    return out * (1.0 + 0.18 * np.sin(2.0 * np.pi * 5.1 * t)) * env(n, 0.002, _tail(n, sec))


def _struck(m, sec, parts):
    n, t = _nt(sec)
    f = hz(m)
    out = np.zeros(n)
    for ratio, amp, decay in parts:
        if f * ratio < 14000:
            out += amp * np.sin(2.0 * np.pi * f * ratio * t + ratio) * np.exp(-t * decay)
    return out * env(n, 0.002, _tail(n, sec))


@memo
def bell(m, sec, vel):
    return _struck(m, sec, ((1, 1.0, 1.8), (2.76, 0.3 + 0.2 * vel, 3.0), (5.4, 0.25 * vel, 5.0), (8.93, 0.1 * vel, 8.0)))


@memo
def musicbox(m, sec, vel):
    return _struck(m, sec, ((1, 1.0, 3.0), (4.0, 0.35, 7.0), (9.1, 0.12, 12.0)))


@memo
def pluck(m, sec, vel):
    x = partials(hz(m), sec, "pluck", 4000.0 + 5000.0 * vel)
    return x * env(len(x), 0.002, _tail(len(x), sec))


@memo
def nylon(m, sec, vel):
    """A nylon string: the pluck, and the fundamental ringing on after the top has gone."""
    x = partials(hz(m), sec, "pluck", 2600.0 + 1500.0 * vel)
    t = np.arange(len(x)) / RATE
    return (x + 0.5 * np.sin(2.0 * np.pi * hz(m) * t) * np.exp(-t * 2.0)) * env(len(x), 0.003, _tail(len(x), sec))


@memo
def clav(m, sec, vel):
    x = partials(hz(m), sec, "square", 7000.0)
    return x * np.exp(-np.arange(len(x)) / RATE * 7.0) * env(len(x), 0.002, min(0.02, sec * 0.3))


def _held(m, sec, kind, vib, bright, attack):
    """A held voice whose pitch starts to waver once the note has been on a while."""
    n, t = _nt(sec)
    f = hz(m)
    phase = 2.0 * np.pi * f * np.cumsum(1.0 + vib * np.sin(2.0 * np.pi * 5.3 * t) * np.minimum(1.0, t / 0.35)) / RATE
    out = np.zeros(n)
    for k in range(1, max(1, min(int(bright / f), 18)) + 1):
        if kind == "square" and k % 2 == 0:
            continue
        out += (1.0 / k if kind != "soft" else 1.0 / (k * k)) * np.sin(k * phase + 0.5 * k)
    return out * env(n, attack, min(0.1, sec * 0.3))


@memo
def lead_saw(m, sec, vel):
    return _held(m, sec, "saw", 0.004, 4500.0, 0.012) + 0.7 * _held(m + 0.08, sec, "saw", 0.004, 4500.0, 0.012)


@memo
def lead_square(m, sec, vel):
    return _held(m, sec, "square", 0.004, 4200.0, 0.012)


@memo
def flute(m, sec, vel):
    n, t = _nt(sec)
    breath = np.diff(np.random.default_rng(int(m)).uniform(-1, 1, n + 1)) * 0.035 * (0.4 + 0.6 * np.exp(-t * 9.0))
    return _held(m, sec, "soft", 0.006, 5000.0, 0.04) + breath * env(n, 0.03, min(0.1, sec * 0.3))


@memo
def brass(m, sec, vel):
    return _held(m, sec, "saw", 0.002, 3200.0, 0.03) + 0.8 * _held(m - 0.07, sec, "saw", 0.002, 3200.0, 0.03)


@memo
def fmbass(m, sec, vel):
    n, t = _nt(sec)
    w = 2.0 * np.pi * hz(m) * t
    out = np.sin(w + ((1.0 + 2.5 * vel) * np.exp(-t * 12.0) + 0.3) * np.sin(w)) * np.exp(-t * 2.0) + 0.5 * np.sin(w) * np.exp(-t * 1.5)
    return out * env(n, 0.003, min(0.03, sec * 0.3))


@memo
def subbass(m, sec, vel):
    x = partials(hz(m), sec, "sub")
    return x * env(len(x), 0.008, min(0.08, sec * 0.3), 0.6, 3.0)


@memo
def upright(m, sec, vel):
    x = partials(hz(m), sec, "pluck", 1100.0)
    t = np.arange(len(x)) / RATE
    thump = np.random.default_rng(int(m)).uniform(-1, 1, len(x)) * np.exp(-t * 260.0) * 0.08
    return (0.7 * x + 0.9 * np.sin(2.0 * np.pi * hz(m) * t) * np.exp(-t * 2.6) + thump) * env(len(x), 0.006, min(0.05, sec * 0.3))


@memo
def pluckbass(m, sec, vel):
    x = partials(hz(m), sec, "pluck", 2200.0) + 0.35 * partials(hz(m), sec, "sub")
    return x * env(len(x), 0.003, min(0.02, sec * 0.3))


INST = {"epiano": epiano, "organ": organ, "vibes": vibes, "bell": bell, "musicbox": musicbox, "pluck": pluck, "nylon": nylon,
        "clav": clav, "lead_saw": lead_saw, "lead_square": lead_square, "flute": flute, "brass": brass, "fmbass": fmbass,
        "subbass": subbass, "upright": upright, "pluckbass": pluckbass}

# The drum kit. Letters used in patterns: k kick, k8 a long round kick, s snare, c clap, r rim,
# h closed hat, oh open hat, sh shaker, rd ride, cr crash, t1 t2 t3 toms, cg cl congas, b brush
# sweep, bt brush tap, hf the hat closed with the foot.
KIT_GAIN = {"k": 0.8, "k8": 0.8, "s": 0.75, "c": 0.6, "r": 0.5, "h": 0.3, "oh": 0.26, "sh": 0.22, "rd": 0.2, "cr": 0.3,
            "t1": 0.7, "t2": 0.7, "t3": 0.7, "cg": 0.5, "cl": 0.5, "b": 0.3, "bt": 0.35, "hf": 0.2}
KIT_PAN = {"h": 0.3, "oh": -0.2, "sh": -0.35, "rd": 0.35, "cr": -0.15, "t1": -0.4, "t3": 0.4, "cg": -0.3, "cl": 0.3, "r": 0.2, "b": -0.2, "bt": 0.15, "hf": -0.3}
VEL = {"X": 1.0, "x": 0.75, "o": 0.35}


def kit(rng):
    def norm(x):
        return (x / (np.abs(x).max() + 1e-9)).astype(np.float32)

    d = {"k": norm(R.kick(rng)), "s": norm(R.snare(rng)), "h": norm(R.hat(rng)), "oh": norm(R.hat(rng, True)), "hf": norm(R.hat(rng))}
    n, t = _nt(0.7)
    d["k8"] = norm(np.sin(2.0 * np.pi * np.cumsum(40.0 + 70.0 * np.exp(-t * 30.0)) / RATE) * np.exp(-t * 4.5))
    n, t = _nt(0.35)
    noise = rng.uniform(-1, 1, n)
    noise -= np.convolve(noise, np.ones(24) / 24.0, "same")
    e = np.zeros(n)
    for at in (0.0, 0.011, 0.023):                                      # three hands, not quite together
        i = int(at * RATE)
        e[i:] = np.maximum(e[i:], np.exp(-t[:n - i] * 120.0))
    d["c"] = norm(noise * np.maximum(e, 0.6 * np.exp(-np.maximum(0.0, t - 0.03) * 18.0) * (t > 0.03)))
    n, t = _nt(0.06)
    d["r"] = norm((np.sin(2.0 * np.pi * 1750.0 * t) + 0.6 * np.sin(2.0 * np.pi * 820.0 * t)) * np.exp(-t * 110.0) + rng.uniform(-1, 1, n) * np.exp(-t * 600.0) * 0.4)
    n, t = _nt(0.09)
    d["sh"] = norm(np.diff(rng.uniform(-1, 1, n + 1)) * np.minimum(1.0, t / 0.02) * np.exp(-t * 38.0))
    n, t = _nt(1.1)
    ping = sum(np.sin(2.0 * np.pi * f * t + i) for i, f in enumerate((3170.0, 4230.0, 5310.0, 6190.0, 7420.0, 8930.0))) / 6.0
    d["rd"] = norm(ping * (np.exp(-t * 5.0) + 1.5 * np.exp(-t * 60.0)) + np.diff(rng.uniform(-1, 1, n + 1)) * np.exp(-t * 3.2) * 0.25)
    n, t = _nt(2.2)
    d["cr"] = norm(np.diff(rng.uniform(-1, 1, n + 1)) * np.exp(-t * 2.4) * np.minimum(1.0, t / 0.004))
    for name, f0 in (("t1", 165.0), ("t2", 120.0), ("t3", 88.0)):
        n, t = _nt(0.4)
        d[name] = norm(np.sin(2.0 * np.pi * np.cumsum(f0 * (1.0 + 0.6 * np.exp(-t * 28.0))) / RATE) * np.exp(-t * 9.0) + rng.uniform(-1, 1, n) * np.exp(-t * 300.0) * 0.2)
    for name, f0 in (("cg", 230.0), ("cl", 175.0)):
        n, t = _nt(0.25)
        d[name] = norm(np.sin(2.0 * np.pi * np.cumsum(f0 * (1.0 + 0.08 * np.exp(-t * 60.0))) / RATE) * np.exp(-t * 16.0) + rng.uniform(-1, 1, n) * np.exp(-t * 500.0) * 0.3)
    n, t = _nt(0.22)
    noise = rng.uniform(-1, 1, n)
    noise -= np.convolve(noise, np.ones(8) / 8.0, "same")
    d["b"] = norm(noise * np.sin(np.pi * t / 0.22) ** 1.5)
    n, t = _nt(0.1)
    d["bt"] = norm(R.snare(rng)[:n] * np.exp(-t * 30.0))
    return d


# ---------------------------------------------------------------------------
# The desk: buses, filters, levels.
# ---------------------------------------------------------------------------

class Mix32(R.Mix):
    def __init__(self, seconds, names):
        self.n = int(seconds * RATE)
        self.bus = {name: np.zeros((2, self.n), dtype=np.float32) for name in names}


def _filtered(x, shape):
    n = x.shape[-1]
    size = 1 << (n - 1).bit_length()
    spec = np.fft.rfft(x, size, axis=-1)
    spec *= shape(np.maximum(np.fft.rfftfreq(size, 1.0 / RATE), 1e-3))
    return np.fft.irfft(spec, size, axis=-1)[..., :n]


def lowpass(x, fc, order=2):
    return _filtered(x, lambda f: 1.0 / np.sqrt(1.0 + (f / fc) ** (2 * order)))


def highpass(x, fc, order=2):
    return _filtered(x, lambda f: 1.0 / np.sqrt(1.0 + (fc / f) ** (2 * order)))


def active_rms(x):
    """The level of a part while it is playing: 50 ms windows within 30 dB of its loudest."""
    w = 2205
    m = x.shape[-1] // w
    p = (x[..., :m * w].reshape(-1, m, w).astype(np.float64) ** 2).mean(axis=(0, 2))
    return math.sqrt(float(p[p > p.max() * 0.001].mean())) if p.max() > 0 else 0.0


def ceiling(x):
    """The same soft ceiling as make_radio.master, without changing the level under it."""
    top = 10.0 ** (R.PEAK_DB / 20.0)
    knee = top * 0.7
    over = np.abs(x) > knee
    x[over] = np.sign(x[over]) * (knee + (top - knee) * np.tanh((np.abs(x[over]) - knee) / (top - knee)))
    return x


def ride(x, until, most_db=5.0):
    """A hand on the fader. Each part is set to its own level, so a stretch with two players
    is much quieter than the full band; that is right in a room and wrong in a car. Stretches
    under the level of the body come up half the way to it, 5 dB at most. The last chord
    (from `until`) keeps whatever the bars before it were given."""
    w = 2 * RATE
    m = x.shape[1] // w
    if m < 4:
        return x
    level = 10.0 * np.log10((x[:, :m * w].reshape(2, m, w) ** 2).mean(axis=(0, 2)) + 1e-12)
    body = float(np.median(level[level > level.max() - 12.0]))
    gain = np.clip(0.5 * (body - level), 0.0, most_db)
    last = max(0, min(m - 1, until // w - 1))
    gain[last + 1:] = gain[last]
    gain = np.convolve(np.pad(gain, 1, "edge"), np.ones(3) / 3.0, "valid")
    return x * 10.0 ** (np.interp(np.arange(x.shape[1]), (np.arange(m) + 0.5) * w, gain) / 20.0)


# Where each kind of part sits before the master brings the whole to -16 dBFS (dB, while playing).
# A part can say otherwise with "level".
LEVEL = {"pat": -21.5, "line": -24.5, "walk": -23.5, "tune": -20.5, "comp": -23.0, "steps": -25.0, "hold": -27.5}
KINDS = ("comp", "line", "walk", "pat", "tune", "hold", "steps")


def kind_of(part):
    return next(k for k in KINDS if k in part)


def voiced(chord, low, rootless=False):
    """The chord's notes in the octave from `low` up, so one chord leads into the next. A
    chord of four notes or more can leave its root to the bass."""
    tones = chord["tones"][1:] if rootless and len(chord["tones"]) >= 4 else chord["tones"]
    return sorted({low + ((chord["root"] + i - low) % 12) for i in tones})


# ---------------------------------------------------------------------------
# The band: plays a song table.
# ---------------------------------------------------------------------------

def render(song):
    rng = np.random.default_rng(song["seed"])
    meter = song.get("meter", 4)
    beat = 60.0 / song["bpm"]
    bars = plan(song)
    total = len(bars)
    parts = song["parts"]
    tail = song.get("tail", 2)                                           # bars the last chord rings for
    mix = Mix32((total + tail) * meter * beat + 1.0, list(parts) + ["fx", "dust"])
    drums = kit(rng)
    swing, unit = song.get("swing", 0.0), 4.0 / song.get("swing_on", 8)  # every other eighth (or sixteenth) comes late
    human = song.get("human", 0.0)                                       # seconds of looseness in the hands
    end = parse_chord(song["end"]) if "end" in song else bars[-1]["chords"][0]
    kicks = []
    walked = {"prev": 36}

    def when(bar, b, loose=False):
        pos = b / unit
        if swing and abs(pos - round(pos)) < 1e-6 and int(round(pos)) % 2 == 1:
            b += swing * unit
        return max(0.0, (bar * meter + b) * beat + (rng.normal(0.0, human) if loose and human else 0.0))

    def chord_at(bar, b):
        if bar >= total:
            return end
        cs = bars[bar]["chords"]
        return cs[min(len(cs) - 1, int(b / (meter / len(cs))))]

    def chord_after(bar, b):
        return chord_at(bar + 1, 0.0) if b >= meter - 1e-6 else chord_at(bar, b)

    def strike(name, p, chord, bar, b, length, vel):
        notes = voiced(chord, p.get("low", 55), p.get("rootless", False))
        at = when(bar, b, True)
        for j, m in enumerate(notes):
            snd = INST[p["inst"]](m, length * beat * p.get("ring", 1.0), vel)
            mix.add(name, snd, at + j * p.get("strum", 0.0), vel * (1.0 + rng.normal(0.0, 0.04)),
                    p.get("pan", 0.0) + p.get("width", 0.8) * (j / max(1, len(notes) - 1) - 0.5))

    def held(name, p, chord, bar, b, beats):
        for m in voiced(chord, p.get("low", 55)):
            for side, cents in ((-0.8, -6.0), (0.8, 6.0)):
                n = partials(hz(m) * 2.0 ** (cents / 1200.0), beats * beat + p.get("release", 0.5) * 0.5, p.get("wave", "saw"), p.get("bright", 2600.0))
                mix.add(name, n * env(len(n), p.get("attack", 0.3), p.get("release", 0.5)), when(bar, b), 1.0, side)

    def bass_note(p, bar, b, length, what):
        chord = chord_at(bar, b)
        low = p.get("low", 28)
        root = low + ((chord["root"] - low) % 12)
        if what == "a":                                                  # a semitone under the root that comes next
            nxt = chord_after(bar, b + length)
            target = low + ((nxt["root"] - low) % 12)
            target -= 12 if target - root > 6 else 0
            return root - 5 if nxt["root"] == chord["root"] else target - 1
        if what == "7":
            return root + (chord["tones"][3] if len(chord["tones"]) > 3 else 10) - 12
        return root + {"R": 0, "8": 12, "5": 7, "3": chord["tones"][1]}[what]

    def near(pc, to, low=31, high=50):
        return min((m for m in range(low, high + 1) if m % 12 == pc % 12), key=lambda m: abs(m - to))

    def walk(bar):
        """A walking bass: the root on each change of chord, chord notes between, and a
        semitone's step into the next root."""
        out = []
        cs = bars[bar]["chords"]
        span = meter / len(cs)
        for ci, chord in enumerate(cs):
            nxt = cs[ci + 1] if ci + 1 < len(cs) else chord_at(bar + 1, 0.0)
            root = near(chord["root"], walked["prev"])
            third, fifth = root + chord["tones"][1], root + chord["tones"][2]
            middle = {4: ([third, fifth], [fifth, third], [fifth, root + 12 if root + 12 <= 50 else root])[int(rng.integers(3))], 3: [fifth], 2: []}[int(span)]
            line = [root] + middle
            line.append(near(nxt["root"], line[-1]) + (1 if rng.random() < 0.35 else -1))
            for k, m in enumerate(line):
                out.append((ci * span + k, 0.95, m))
            walked["prev"] = line[-1]
        return out

    for bi, bar in enumerate(bars):
        sect, last_of_entry = bar["section"], bar["i"] == bar["n"] - 1
        for name, variant in bar["active"].items():
            p = parts[name]
            kind = kind_of(p)
            if kind == "comp":
                for b, length, vel in per_bar(pick(p["comp"], variant, sect), bar["i"]) or []:
                    strike(name, p, chord_at(bi, b), bi, b, length, vel)
            elif kind == "walk":
                for b, length, m in walk(bi):
                    mix.add(name, INST[p["inst"]](m, length * beat * p.get("ring", 1.0), 0.8), when(bi, b), 1.0 if b % 2 == 0 else 0.85)
            elif kind == "line":
                for b, length, what in per_bar(pick(p["line"], variant, sect), bar["i"]) or []:
                    mix.add(name, INST[p["inst"]](bass_note(p, bi, b, length, what), length * beat * p.get("ring", 1.0), 0.8), when(bi, b), 1.0)
            elif kind == "pat":
                table = p["pat"]
                pattern = pick(table, variant, sect)
                if last_of_entry and bi + 1 < total and pattern is not None:
                    fill = table.get("fill:" + variant if variant else "fill:", table.get("fill") if not variant else None)
                    if isinstance(fill, list):
                        fill = fill[bar["entry"] % len(fill)]
                    pattern = fill or pattern
                for letter, steps in (per_bar(pattern, bar["i"]) or {}).items():
                    for k, c in enumerate(steps):
                        if c in VEL:
                            at = when(bi, k * meter / len(steps)) + (abs(rng.normal(0.0, human * 0.5)) if human else 0.0)
                            mix.add(name, drums[letter], at, VEL[c] * (1.0 + rng.normal(0.0, 0.06)) * p.get("gains", {}).get(letter, KIT_GAIN[letter]), KIT_PAN.get(letter, 0.0))
                            if letter in ("k", "k8"):
                                kicks.append(at)
                if bar["i"] == 0 and bar["entry"] > 0 and p.get("crash", True) and pattern is not None:
                    mix.add("fx", drums["cr"], when(bi, 0.0), 1.0, -0.15)
            elif kind == "tune":
                text = pick(p["tune"], variant, sect)
                tune = parse_tune(text, meter) if text else [[]]
                for b, length, m, *more in tune[bar["i"] % len(tune)]:       # a fourth number, if a tune's reader gives one, leans on the note (over 1) or ghosts it (under 1)
                    at = when(bi, b, True)
                    loud = (0.9 if b == 0 else 0.8) * (more[0] if more else 1.0)
                    vel = min(1.0, loud)
                    mix.add(name, INST[p["inst"]](m, length * beat * p.get("ring", 1.0), vel), at, loud, p.get("pan", 0.0))
                    if p.get("double"):                                  # the same an octave under, quieter
                        mix.add(name, INST[p["inst"]](m - 12, length * beat * p.get("ring", 1.0), vel), at, loud * 0.45, -p.get("pan", 0.0))
            elif kind == "hold":
                span = meter / len(bar["chords"])
                for ci, chord in enumerate(bar["chords"]):
                    held(name, p, chord, bi, ci * span, span)
            elif kind == "steps":
                tokens = pick(p["steps"], variant, sect)
                rate = p.get("rate", 0.5)
                for k in range(int(round(meter / rate)) if tokens else 0):
                    tok = tokens.split()[k % len(tokens.split())]
                    if tok == "-":
                        continue
                    tones = voiced(chord_at(bi, k * rate), p.get("low", 60))
                    m = tones[int(tok) % len(tones)] + 12 * (int(tok) // len(tones))
                    on_beat = abs(k * rate - round(k * rate)) < 1e-6
                    mix.add(name, INST[p["inst"]](m, rate * beat * p.get("ring", 2.0), 0.8 if on_beat else 0.6), when(bi, k * rate), 1.0 if on_beat else 0.8,
                            p.get("width", 0.6) * (1 if k % 2 else -1))
        if last_of_entry and bi + 1 < total and bars[bi + 1]["section"] in song.get("lift", ()):
            n = int(meter * beat * RATE)                                 # a swell of noise into the next section
            mix.add("fx", np.diff(rng.uniform(-1, 1, n + 1)) * (np.arange(n) / n) ** 3, bi * meter * beat, 0.8, 0.1)

    # The last chord, left to ring.
    for name in bars[-1]["active"]:
        p = parts[name]
        kind = kind_of(p)
        if kind == "comp":
            strike(name, dict(p, strum=0.02, ring=1.0), end, total, 0.0, tail * meter, 0.9)
        elif kind == "hold":
            held(name, p, end, total, 0.0, tail * meter * 0.8)
        elif kind in ("line", "walk"):
            low = p.get("low", 28)
            mix.add(name, INST[p["inst"]](low + ((end["root"] - low) % 12), min(4.0, tail * meter) * beat, 0.8), when(total, 0.0), 1.0)
        elif kind == "pat" and p.get("crash", True):
            mix.add(name, drums["k"], when(total, 0.0), KIT_GAIN["k"])
            mix.add("fx", drums["cr"], when(total, 0.0), 1.0, -0.15)
        elif kind == "steps":
            tones = voiced(end, p.get("low", 60))
            for j, m in enumerate(tones + [tones[0] + 12]):
                mix.add(name, INST[p["inst"]](m, tail * meter * beat * 0.7, 0.7), when(total, 0.0) + j * beat * 0.25, 1.0, p.get("width", 0.6) * (1 if j % 2 else -1))
    if "end_note" in song:
        who, note = song["end_note"]
        mix.add(who, INST[parts[who]["inst"]](pitch(note), tail * meter * beat * 0.8, 0.8), when(total, 0.0), 0.9, parts[who].get("pan", 0.0))

    if "dust" in song:                                                   # a worn record: ticks and a little hiss
        for side in range(2):
            x = np.zeros(mix.n)
            hits = np.nonzero(rng.random(mix.n) < 9.0 / RATE)[0]
            x[hits] = rng.uniform(-1, 1, len(hits)) * rng.random(len(hits)) ** 2
            mix.bus["dust"][side] = np.convolve(x, np.exp(-np.arange(40) / 6.0), "same") + np.diff(rng.uniform(-1, 1, mix.n + 1)) * 0.012

    duck = np.ones(mix.n)                                                # what a compressor keyed from the kick would do
    for at in kicks:
        i = int(at * RATE)
        n = min(int(0.3 * RATE), mix.n - i)
        duck[i:i + n] = np.minimum(duck[i:i + n], 1.0 - np.exp(-np.arange(n) / RATE * 9.0))
    out = np.zeros((2, mix.n))
    t = np.arange(mix.n) / RATE

    def opened(x, how):
        """A filter that opens: (hertz, from bar, to bar). Dull up to the first bar, clear from the second on."""
        fc, a, b = how
        g = np.clip((t - a * meter * beat) / max(1e-6, (b - a) * meter * beat), 0.0, 1.0) ** 2
        return lowpass(x, fc) * (1.0 - g) + x * g

    for name, x in mix.bus.items():
        if not x.any():
            continue
        p = parts.get(name, {})
        fx = song.get("fx", {}).get(name, {})
        if "highpass" in fx:
            x = highpass(x, fx["highpass"])
        if "lowpass" in fx:
            x = lowpass(x, fx["lowpass"])
        if "duck" in fx:
            x = x * (1.0 - fx["duck"] * (1.0 - duck))
        if "autopan" in fx:
            sway = fx["autopan"][1] * np.sin(2.0 * np.pi * fx["autopan"][0] * t)
            x = x * np.stack([1.0 + sway, 1.0 - sway])
        level = p.get("level", LEVEL[kind_of(p)]) if p else {"fx": -29.0, "dust": song.get("dust", -40.0)}[name]
        x = x * (10.0 ** (level / 20.0) / active_rms(x))
        if "drive" in fx:                                                # grit: the part pushed into a soft clip, then put back at its level
            x = np.tanh(x / 10.0 ** (level / 20.0) * fx["drive"])
            x = x * (10.0 ** (level / 20.0) / active_rms(x))
        if "open" in fx:
            x = opened(x, fx["open"])
        if "echo" in fx:
            x = echo(x, fx["echo"][0] * beat, fx["echo"][1], fx["echo"][2])
        if "room" in fx:
            x = room(x, fx["room"])
        out += x
    if "lowpass" in song:
        out = lowpass(out, song["lowpass"])
    if "open" in song:                                                   # the whole band, as if a door were opening on it
        out = opened(out, song["open"])
    _memo.clear()
    R._cache.clear()
    return master(ride(out, int(total * meter * beat * RATE)), song.get("fade", 3.0))


# ---------------------------------------------------------------------------
# The songs. Patterns: a comp is [(beat, length in beats, loudness)], a bass line is
# [(beat, length, what)] with what = R root, 8 the octave, 5 fifth, 3 third, 7 the seventh
# under the root, a = a semitone under the next root. Drum patterns are one letter a step
# (X loud, x, o soft, . nothing). The form says who plays: "drums:lite" asks for the
# pattern called lite in place of the section's own.
# ---------------------------------------------------------------------------

FOUR = "x...x...x...x..."

SONGS = [
    {   # Soft funk in F. Electric piano, vibraphone tune, an electric-piano solo in the middle.
        "file": "first_light", "title": "First Light", "seed": 101, "bpm": 104, "swing": 0.1, "swing_on": 16, "human": 0.004,
        "form": [("intro", 4, "keys pad"), ("A", 8, "keys bass drums:lite pad"), ("A", 8, "keys bass drums pad lead"),
                 ("B", 8, "keys bass drums pad lead guitar"), ("A", 8, "keys bass drums pad lead guitar"),
                 ("C", 8, "keys:hold bass:hold drums:lite pad solo"), ("B", 8, "keys bass drums pad lead guitar"),
                 ("A", 8, "keys bass drums pad lead guitar"), ("out", 4, "keys bass drums:lite pad")],
        "chords": {"intro": "Bbmaj7 | Am7 | Gm7 | C7", "A": "Fmaj7 | Em7b5 A7 | Dm7 | Cm7 F7 | Bbmaj7 | Am7 Dm7 | Gm7 | C7",
                   "B": "Bbmaj7 | C7 | Am7 | Dm7 | Bbmaj7 | C7 | Gm7 | C7", "C": "Dm7 | G7 | Cmaj7 | Am7 | Dm7 | G7 | Gm7 | C7",
                   "out": "Fmaj7 | Dm7 | Bbmaj7 | C7"},
        "end": "Fmaj9", "lift": ["B"],
        "parts": {
            "keys": {"inst": "epiano", "low": 55, "rootless": True, "comp": {"default": [(0, 1.25, 0.9), (1.5, 0.75, 0.6), (2.5, 0.5, 0.7), (3.5, 0.5, 0.6)], "hold": [(0, 3.5, 0.8)]}},
            "guitar": {"inst": "clav", "low": 64, "rootless": True, "width": 0.2, "pan": 0.5, "level": -27.0,
                       "comp": {"default": [(0.5, 0.2, 0.6), (1.75, 0.2, 0.5), (2.5, 0.2, 0.6), (3.25, 0.2, 0.5), (3.75, 0.2, 0.6)]}},
            "pad": {"hold": True, "low": 57, "bright": 2200.0, "attack": 0.4, "release": 0.6},
            "bass": {"inst": "fmbass", "line": {"default": [(0, 0.75, "R"), (1.5, 0.5, "R"), (2, 0.5, "5"), (2.75, 0.5, "8"), (3.5, 0.5, "a")], "hold": [(0, 2.5, "R"), (3, 1, "a")]}},
            "drums": {"pat": {"default": {"k": "x.....x...x.....", "s": "....X..o.o..X...", "h": "x.xox.xox.xox.x.", "oh": "..............x."},
                              "B": {"k": "x.....x...x.....", "s": "....X..o.o..X...", "h": "x.xox.xox.xox.x.", "oh": "..............x.", "sh": "x.x.x.x.x.x.x.x."},
                              "lite": {"k": "x.........x.....", "r": "....x.......x...", "h": "x.x.x.x.x.x.x.x."},
                              "fill": {"k": "x.....x...x.....", "s": "....X.....o.x.xx", "h": "x.xox.xox......."}}},
            "lead": {"inst": "vibes", "ring": 1.6, "pan": 0.1, "tune": {
                "A": "a4:1.5 c5:.5 e5:1 d5:1 | d5:1 bb4:1 c#5:1 e5:1 | f5:2 e5:.5 d5:.5 c5:1 | eb5:1.5 d5:.5 c5:1 a4:1 |"
                     "d5:1.5 f5:.5 a5:1 g5:1 | g5:1 e5:1 f5:1 d5:1 | bb4:1 d5:1 f5:1.5 g5:.5 | e5:2 r:1 c5:.5 d5:.5",
                "B": "f5:1 a5:1.5 g5:.5 f5:1 | e5:2 g5:1 bb5:1 | a5:1.5 g5:.5 e5:2 | f5:1 d5:1 a4:2 |"
                     "d5:1 f5:1.5 a5:.5 f5:1 | g5:1 e5:1 c5:1 e5:1 | bb5:2 a5:.5 g5:.5 f5:1 | g5:2 r:2"}},
            "solo": {"inst": "epiano", "ring": 1.3, "pan": -0.15, "level": -20.5, "tune": {
                "C": "a5:.5 c6:.5 d6:1 c6:.5 a5:.5 f5:1 | b5:1 d6:.5 f6:1.5 d6:1 | e6:1.5 d6:.5 b5:1 g5:1 | c6:.5 e6:.5 g6:1 e6:2 |"
                     "f6:1 d6:.5 c6:.5 a5:2 | b5:.5 d6:.5 f6:.5 d6:.5 b5:1 g5:1 | bb5:1 d6:1 f6:1.5 d6:.5 | e6:1 c6:1 bb5:1 g5:1"}},
        },
        "fx": {"keys": {"room": 0.15, "autopan": (0.8, 0.3)}, "lead": {"echo": (0.75, 0.3, 0.22), "room": 0.2}, "solo": {"echo": (0.75, 0.3, 0.2), "room": 0.15},
               "guitar": {"room": 0.1, "highpass": 300.0}, "pad": {"room": 0.25}, "drums": {"room": 0.05}},
    },
    {   # Synth funk in E dorian. A clavinet riff, a busy bass, brass stabs in the B section.
        "file": "token_ring", "title": "Token Ring", "seed": 102, "bpm": 112, "human": 0.003,
        "form": [("intro", 4, "riff drums:lite"), ("A", 8, "riff bass drums keys"), ("A", 8, "riff bass drums keys lead pad"),
                 ("B", 8, "bass drums keys stabs lead pad"), ("A", 8, "riff bass drums keys lead pad"),
                 ("brk", 8, "bass:brk drums:brk keys:brk pad"), ("B", 8, "bass drums keys stabs lead pad"),
                 ("A", 8, "riff bass drums keys lead pad"), ("out", 8, "riff bass drums keys pad")],
        "chords": {"intro": "Em7", "A": "Em7 | Em7 | A7 | A7 | Em7 | Em7 | Cmaj7 | B7", "B": "Cmaj7 | D | Em7 | Em7 | Cmaj7 | D | Bsus4 | B7",
                   "brk": "Cmaj7 | Cmaj7 | D | D | Cmaj7 | Cmaj7 | B7 | B7", "out": "Em7 | Em7 | A7 | A7 | Em7 | Em7 | Cmaj7 | B7"},
        "end": "Em9", "lift": ["B"],
        "parts": {
            "riff": {"inst": "clav", "pan": -0.3, "level": -22.5, "tune": {
                "intro": "e4:.5 r:.25 e4:.25 g4:.5 a4:.5 r:.5 b4:.5 a4:.5 g4:.5 | e4:.5 r:.25 e4:.25 g4:.5 a4:.5 r:.5 d5:.5 b4:1",
                "default": "e4:.5 r:.25 e4:.25 g4:.5 a4:.5 r:.5 b4:.5 a4:.5 g4:.5 | e4:.5 r:.25 e4:.25 g4:.5 a4:.5 r:.5 d5:.5 b4:1 |"
                           "e4:.5 r:.25 e4:.25 g4:.5 a4:.5 r:.5 c#5:.5 a4:.5 g4:.5 | e4:.5 r:.25 e4:.25 g4:.5 a4:.5 r:.5 e5:.5 c#5:1 |"
                           "e4:.5 r:.25 e4:.25 g4:.5 a4:.5 r:.5 b4:.5 a4:.5 g4:.5 | e4:.5 r:.25 e4:.25 g4:.5 a4:.5 r:.5 d5:.5 b4:1 |"
                           "e4:.5 r:.25 e4:.25 g4:.5 b4:.5 r:.5 c5:.5 b4:.5 g4:.5 | f#4:.5 r:.25 f#4:.25 a4:.5 b4:.5 r:.5 d#5:.5 b4:1"}},
            "keys": {"inst": "epiano", "low": 57, "rootless": True, "comp": {"default": [(0, 0.5, 0.9), (1.5, 0.5, 0.6), (2.75, 0.5, 0.7)],
                                                                             "B": [(0, 1.5, 0.8), (2, 0.5, 0.6), (2.5, 1, 0.7)], "brk": [(0, 3.5, 0.7)]}},
            "stabs": {"inst": "brass", "low": 60, "width": 0.7, "level": -23.5, "comp": {"default": [(0, 0.3, 1.0), (0.75, 0.3, 0.8), (2.5, 0.6, 0.9)]}},
            "pad": {"hold": True, "low": 59, "bright": 2000.0},
            "bass": {"inst": "fmbass", "line": {"default": [(0, 0.5, "R"), (0.75, 0.25, "R"), (1.5, 0.5, "8"), (2, 0.5, "R"), (2.75, 0.25, "7"), (3, 0.5, "8"), (3.5, 0.5, "a")],
                                                "brk": [(0, 1.5, "R"), (2.5, 0.5, "R"), (3, 1, "5")]}},
            "drums": {"pat": {"default": {"k": "x..x..x...x.....", "s": "....X.......X..o", "c": "....x.......x...", "h": "x.x.x.x.x.x.x...", "oh": "..............x.", "cg": "..x...x..x......"},
                              "lite": {"k": "x.......x.......", "h": "x.x.x.x.x.x.x.x."},
                              "brk": {"k": "x.........x.....", "r": "....x.......x...", "sh": "x.x.x.x.x.x.x.x.", "cg": "..x..x....x..x..", "cl": ".......x.......x"},
                              "fill": [{"k": "x..x..x.........", "s": "....X...x.x.xxxx", "h": "x.x.x.x........."},
                                       {"k": "x..x..x.........", "s": "....X...........", "t1": "........x.x.....", "t2": "..........x.x...", "t3": "............x.xx"}],
                              "fill:brk": {"k": "x.........x.....", "r": "....x...........", "s": "........x.x.xxxx", "sh": "x.x.x.x........."}}},
            "lead": {"inst": "lead_square", "double": True, "tune": {
                "A": "b5:2 a5:.5 g5:.5 e5:1 | g5:1.5 a5:.5 b5:2 | c#6:2 b5:.5 a5:.5 e5:1 | g5:1.5 a5:.5 e5:2 |"
                     "b5:2 d6:.5 b5:.5 a5:1 | g5:1.5 e5:.5 d5:2 | e5:1 g5:1 b5:1.5 c6:.5 | d#6:2 b5:1 f#5:1",
                "B": "e6:1.5 d6:.5 b5:2 | a5:1 f#5:1 d6:2 | b5:1 e6:1 d6:1 b5:1 | g5:3 r:1 |"
                     "e6:1.5 d6:.5 c6:1 g5:1 | f#5:1 a5:1 d6:1.5 e6:.5 | e6:2 b5:2 | d#6:1.5 c6:.5 b5:2"}},
        },
        "fx": {"riff": {"room": 0.1, "echo": (0.75, 0.25, 0.12)}, "keys": {"room": 0.12, "autopan": (1.1, 0.25)}, "stabs": {"room": 0.2}, "pad": {"room": 0.25},
               "lead": {"echo": (0.75, 0.35, 0.28), "room": 0.15}, "drums": {"room": 0.05}},
    },
    {   # Slow and dusty, 76 to the minute. Electric piano chords, a vibraphone that takes its time.
        "file": "context_window", "title": "Context Window", "seed": 103, "bpm": 76, "swing": 0.22, "swing_on": 16, "human": 0.008, "lowpass": 7500.0, "dust": -41.0,
        "form": [("intro", 4, "keys"), ("A", 8, "keys bass drums"), ("A", 8, "keys bass drums lead"), ("B", 8, "keys bass drums lead"),
                 ("A", 8, "keys bass drums lead:A2 pad"), ("B", 8, "keys bass drums lead pad"), ("out", 4, "keys bass")],
        "chords": {"intro": "Gmaj9 | F#m7 | Em9 | A9", "A": "Gmaj9 | F#m7 | Em9 | A9", "B": "Bm9 | E9 | Gmaj9 | A9", "out": "Gmaj9 | F#m7 | Em9 | A9"},
        "end": "Dmaj9", "tail": 2,
        "parts": {
            "keys": {"inst": "epiano", "low": 52, "rootless": True, "strum": 0.03, "ring": 1.2, "comp": {"default": [(0, 2.5, 0.7), (2.75, 1.0, 0.5)]}},
            "pad": {"hold": True, "low": 57, "bright": 1800.0, "attack": 0.6, "release": 0.8},
            "bass": {"inst": "subbass", "line": {"default": [(0, 1.5, "R"), (2.5, 0.5, "R"), (3, 0.75, "5")]}},
            "drums": {"crash": False, "gains": {"h": 0.18}, "pat": {"default": {"k8": "x......x..x.....", "s": "....x.......x...", "h": "x.x.x.xox.x.x.xo"},
                                                                    "fill": {"k8": "x......x........", "s": "....x.....o.x.o.", "h": "x.x.x.x........."}}},
            "lead": {"inst": "vibes", "ring": 1.8, "pan": 0.15, "tune": {
                "A": "f#5:1.5 d5:.5 b4:1 a4:1 | a4:1 c#5:1 e5:1.5 c#5:.5 | d5:1.5 b4:.5 g4:2 | r:.5 e5:.5 c#5:1 b4:2 |"
                     "f#5:1 a5:1 f#5:1 d5:1 | e5:1.5 c#5:.5 a4:2 | g4:.5 b4:.5 d5:1 f#5:2 | e5:1 c#5:1 a4:2",
                "A2": "f#5:1 a5:1 f#5:1 d5:1 | e5:1.5 c#5:.5 a4:2 | g4:.5 b4:.5 d5:1 f#5:2 | e5:1 c#5:1 a4:2 |"
                      "f#5:1.5 d5:.5 b4:1 a4:1 | a4:1 c#5:1 e5:1.5 c#5:.5 | d5:1.5 b4:.5 g4:2 | r:.5 e5:.5 c#5:1 b4:2",
                "B": "d5:2 c#5:1 b4:1 | g#4:1 b4:1 d5:2 | b4:1 d5:1 f#5:1.5 a5:.5 | g5:1 e5:1 c#5:2 |"
                     "f#5:1.5 d5:.5 c#5:2 | b4:1 d5:1 f#5:2 | a5:1 f#5:1 d5:1 b4:1 | c#5:1.5 e5:.5 a4:2"}},
        },
        "fx": {"keys": {"room": 0.2, "autopan": (0.5, 0.3)}, "lead": {"echo": (0.75, 0.3, 0.25), "room": 0.2}, "pad": {"room": 0.3}, "drums": {"room": 0.08}},
    },
    {   # Down-tempo in C minor: a bell over slow chords, a flute for the second tune.
        "file": "wet_asphalt", "title": "Wet Asphalt", "seed": 104, "bpm": 86, "swing": 0.15, "swing_on": 16, "human": 0.004,
        "form": [("intro", 4, "pad arp"), ("A", 8, "pad arp bass drums"), ("A", 8, "pad arp bass drums lead"), ("B", 8, "pad keys bass drums voice"),
                 ("brk", 4, "pad arp"), ("A", 8, "pad arp bass drums lead"), ("B", 8, "pad keys bass drums voice arp"), ("out", 4, "pad arp bass")],
        "chords": {"intro": "Cm9 | Abmaj7 | Fm9 | G7b9", "A": "Cm9 | Abmaj7 | Fm9 | G7b9", "B": "Abmaj7 | Bb | Cm7 | Cm7 | Abmaj7 | Bb | Gsus4 | G7",
                   "brk": "Fm9 | Fm9 | G7sus4 | G7", "out": "Cm9 | Abmaj7 | Fm9 | G7b9"},
        "end": "Cm9", "lift": ["A"],
        "parts": {
            "pad": {"hold": True, "low": 55, "bright": 1900.0, "attack": 0.5, "release": 0.8, "level": -26.5},
            "arp": {"inst": "epiano", "low": 60, "rate": 0.5, "ring": 2.0, "steps": {"default": "0 1 2 3 2 1 2 1"}},
            "keys": {"inst": "epiano", "low": 55, "rootless": True, "strum": 0.02, "comp": {"default": [(0, 2, 0.8), (2.5, 1.5, 0.6)]}},
            "bass": {"inst": "subbass", "line": {"default": [(0, 2.5, "R"), (3, 1, "5")], "B": [(0, 1.5, "R"), (1.5, 0.5, "R"), (2, 1.5, "R"), (3.5, 0.5, "a")]}},
            "drums": {"pat": {"default": {"k": "x.........x..x..", "s": "....X.......X...", "r": ".......x........", "h": "x.xxx.x.x.xxx.x."},
                              "fill": {"k": "x.........x.....", "s": "....X.....x.X.xx", "h": "x.xxx.x.x......."}}, "gains": {"h": 0.2}},
            "lead": {"inst": "bell", "ring": 2.2, "pan": -0.1, "tune": {
                "A": "g5:2 eb5:1 d5:1 | c5:1.5 eb5:.5 g5:2 | ab5:2 g5:.5 f5:.5 c5:1 | d5:2 b4:1 d5:1 |"
                     "eb5:1 g5:1 bb5:2 | c6:1.5 bb5:.5 g5:2 | ab5:1 f5:1 c5:1 eb5:1 | d5:3 r:1"}},
            "voice": {"inst": "flute", "pan": 0.1, "tune": {
                "B": "eb5:2 c5:2 | d5:2 f5:2 | g5:3 f5:.5 eb5:.5 | c5:3 r:1 | eb5:1 g5:1 c6:2 | bb5:2 f5:2 | g5:2 c6:2 | b5:3 r:1"}},
        },
        "fx": {"pad": {"room": 0.3}, "arp": {"echo": (0.75, 0.35, 0.25), "room": 0.15}, "keys": {"room": 0.2, "autopan": (0.6, 0.3)},
               "lead": {"echo": (1.5, 0.35, 0.3), "room": 0.25}, "voice": {"echo": (0.75, 0.3, 0.22), "room": 0.3}, "drums": {"room": 0.1}},
    },
    {   # Night driving in A minor: four on the floor, a running pattern, a big saw tune.
        "file": "long_way_round", "title": "Long Way Round", "seed": 105, "bpm": 116,
        "form": [("intro", 8, "arp pad"), ("A", 8, "arp pad bass drums"), ("A", 8, "arp pad bass drums lead"), ("B", 8, "pad bass drums lead stabs"),
                 ("brk", 8, "arp pad drums:brk"), ("A", 8, "arp pad bass drums lead"), ("B", 8, "arp pad bass drums lead stabs"),
                 ("A", 8, "arp pad bass drums lead"), ("out", 8, "arp pad bass drums:lite")],
        "chords": {"intro": "Am | F | C | G", "A": "Am | F | C | G", "B": "F | G | Am | Am | F | G | Esus4 | E", "brk": "F | G | Am | Am | F | G | Esus4 | E", "out": "Am | F | C | G"},
        "end": "Am", "lift": ["A", "B"],
        "parts": {
            "arp": {"inst": "pluck", "low": 69, "rate": 0.25, "ring": 2.2, "steps": {"default": "0 1 2 3 2 1 0 1 2 3 2 1 0 1 2 3"}},
            "pad": {"hold": True, "low": 57, "bright": 2600.0, "attack": 0.05, "release": 0.3, "level": -26.0},
            "stabs": {"inst": "brass", "low": 60, "width": 0.8, "level": -24.0, "comp": {"default": [(0, 1.5, 0.9), (2, 0.5, 0.6), (2.5, 1.5, 0.8)]}},
            "bass": {"inst": "pluckbass", "line": {"default": [(k * 0.5, 0.45, "8" if k == 7 else "R") for k in range(8)]}},
            "drums": {"pat": {"default": {"k": FOUR, "s": "....X.......X...", "h": "o.xoo.xoo.xoo.xo"}, "brk": {"k": FOUR, "h": "..x...x...x...x."},
                              "lite": {"k": FOUR, "s": "....X.......X..."},
                              "fill": [{"k": FOUR, "s": "....X...X.X.XXXX", "h": "o.xoo.xo........"},
                                       {"k": "x...x...........", "s": "....X...........", "t1": "........x.x.....", "t2": "..........x.x...", "t3": "............x.xx"}],
                              "fill:brk": {"k": FOUR, "s": "........x.x.xxxx", "h": "..x...x........."}}},
            "lead": {"inst": "lead_saw", "double": True, "tune": {
                "A": "e5:1.5 a5:.5 g5:1 e5:1 | f5:2 a5:1 c6:1 | g5:1.5 e5:.5 c5:2 | d5:1 g5:1 b5:2 |"
                     "c6:1.5 b5:.5 a5:1 e5:1 | a5:2 f5:1 a5:1 | g5:1 e5:1 g5:1 c6:1 | b5:2 d6:2",
                "B": "c6:2 a5:1 f5:1 | d6:2 b5:1 g5:1 | e6:3 d6:.5 c6:.5 | a5:3 r:1 | c6:1 a5:1 c6:1 f6:1 | g5:1 b5:1 d6:2 | e6:2 b5:2 | g#5:2 b5:1 e6:1"}},
        },
        "fx": {"arp": {"echo": (0.75, 0.4, 0.3), "duck": 0.4, "room": 0.1}, "pad": {"duck": 0.65, "room": 0.2}, "bass": {"duck": 0.5}, "stabs": {"room": 0.25},
               "lead": {"echo": (0.75, 0.4, 0.3), "room": 0.2}, "drums": {"room": 0.1}},
    },
    {   # A waltz in G for a music box, a nylon guitar and brushes.
        "file": "paper_boats", "title": "Paper Boats", "seed": 106, "bpm": 126, "meter": 3, "human": 0.007,
        "form": [("intro", 8, "guitar"), ("A", 16, "guitar bass lead"), ("B", 16, "guitar bass lead pad brush"), ("A", 16, "guitar bass lead pad brush"),
                 ("brk", 8, "guitar pad"), ("B", 16, "guitar bass lead pad brush"), ("A", 16, "guitar bass lead pad brush"), ("out", 8, "guitar bass pad")],
        "chords": {"intro": "G | Em | C | D | G | Em | C | D7", "A": "G | Em | C | D | G | Bm | C | D7", "B": "Em | Bm | C | G | Am | D7 | G | G",
                   "brk": "C | G | C | G | Am | Em | D | D7", "out": "G | Em | C | D | G | Em | C | D7"},
        "end": "Gadd9", "tail": 3, "end_note": ("lead", "g5"),
        "parts": {
            "guitar": {"inst": "nylon", "low": 50, "rate": 0.5, "ring": 3.0, "width": 0.35, "level": -22.5, "steps": {"default": "0 1 2 3 2 1"}},
            "pad": {"hold": True, "low": 55, "wave": "soft", "bright": 3000.0, "attack": 0.5, "release": 0.6, "level": -27.0},
            "bass": {"inst": "upright", "line": {"default": [(0, 2.5, "R")], "B": [(0, 2, "R"), (2, 1, "5")]}},
            "brush": {"crash": False, "level": -27.0, "pat": {"default": {"b": "x.....", "bt": "..x.x."}}},
            "lead": {"inst": "musicbox", "ring": 2.0, "tune": {
                "A": "d5:1 g5:1 b5:1 | b5:2 g5:1 | e5:1 g5:1 c6:1 | a5:2 f#5:1 | d5:1 g5:1 b5:1 | d6:2 b5:1 | c6:1 b5:1 g5:1 | a5:3 |"
                     "b5:1.5 a5:.5 g5:1 | e5:2 g5:1 | e5:1 g5:1 c6:1 | d6:2 a5:1 | b5:1 d6:1 g6:1 | f#6:2 d6:1 | e6:1 c6:1 g5:1 | a5:2 f#5:1",
                "B": "g5:1.5 a5:.5 b5:1 | f#5:2 d5:1 | e5:1.5 f#5:.5 g5:1 | d5:3 | c6:1.5 b5:.5 a5:1 | f#5:1 a5:1 c6:1 | b5:2 a5:1 | g5:3 |"
                     "b5:1.5 a5:.5 g5:1 | f#5:1 b5:1 d6:1 | e6:2 c6:1 | b5:3 | a5:1 c6:1 e6:1 | d6:1 c6:1 a5:1 | b5:1.5 a5:.5 g5:1 | g5:3"}},
        },
        "fx": {"guitar": {"room": 0.2}, "pad": {"room": 0.3}, "lead": {"echo": (1.0, 0.3, 0.2), "room": 0.3}, "brush": {"room": 0.15}},
    },
    {   # A late trio in B flat: walking bass, ride cymbal, vibraphone; the electric piano takes a solo.
        "file": "small_hours", "title": "Small Hours", "seed": 107, "bpm": 138, "swing": 0.32, "swing_on": 8, "human": 0.006,
        "form": [("intro", 4, "bass drums"), ("A", 8, "bass drums keys lead"), ("A", 8, "bass drums keys lead:A2"), ("B", 8, "bass drums keys lead"),
                 ("A", 8, "bass drums keys lead"), ("solo", 16, "bass drums keys solo"), ("soloB", 8, "bass drums keys solo"),
                 ("B", 8, "bass drums keys lead"), ("A", 8, "bass drums keys lead:A2"), ("out", 4, "bass drums keys")],
        "chords": {"intro": "Bbmaj7 | Gm7 | Cm7 | F7", "A": "Bbmaj7 | Gm7 | Cm7 | F7 | Dm7 | G7 | Cm7 F7 | Bbmaj7 F7",
                   "B": "Ebmaj7 | Ebmaj7 | Dm7 | G7 | Cm7 | Cm7 | C7 | F7", "solo": "Bbmaj7 | Gm7 | Cm7 | F7 | Dm7 | G7 | Cm7 F7 | Bbmaj7 F7",
                   "soloB": "Ebmaj7 | Ebmaj7 | Dm7 | G7 | Cm7 | Cm7 | C7 | F7", "out": "Bbmaj7 | Gm7 | Cm7 | F7"},
        "end": "Bbmaj9", "end_note": ("keys", "d5"),
        "parts": {
            "bass": {"inst": "upright", "walk": True, "level": -22.5},
            "drums": {"crash": False, "level": -23.5, "gains": {"k": 0.35, "rd": 0.2, "hf": 0.22},
                      "pat": {"default": [{"rd": "x...x.x.x...x.x.", "hf": "....x.......x...", "k": "o.......o......."},
                                          {"rd": "x...x.x.x...x.x.", "hf": "....x.......x...", "k": "o.......o.......", "bt": "......o......o.."}],
                              "fill": {"rd": "x...x.x.x...x.x.", "hf": "....x.......x...", "bt": "........x.x...x.", "k": "o.............x."}}},
            "keys": {"inst": "epiano", "low": 58, "rootless": True, "pan": -0.25, "comp": {"default": [[(0, 1.2, 0.7), (1.5, 0.6, 0.5)], [(1.5, 1.0, 0.6), (3.5, 0.5, 0.5)]]}},
            "lead": {"inst": "vibes", "ring": 1.5, "pan": 0.35, "tune": {
                "A": "d5:1 f5:.5 a5:1.5 f5:1 | g5:1 d5:.5 bb4:1.5 r:1 | eb5:1 g5:.5 bb5:1.5 g5:1 | a5:1 f5:.5 eb5:1.5 r:1 |"
                     "f5:.5 a5:.5 c6:1 a5:1 f5:1 | b5:1.5 a5:.5 g5:1 f5:1 | eb5:1 g5:1 a5:1 c6:1 | bb5:2 r:2",
                "A2": "f5:1 d5:.5 f5:.5 a5:2 | g5:.5 f5:.5 d5:1 bb4:2 | g5:1 eb5:.5 g5:.5 bb5:2 | a5:.5 g5:.5 f5:1 eb5:1 r:1 |"
                      "a5:1 c6:1 a5:.5 f5:.5 d5:1 | f5:1 d5:1 b4:2 | g5:1 eb5:1 c5:1 a4:1 | bb4:2 r:2",
                "B": "g5:2 bb5:1 d6:1 | c6:.5 bb5:.5 g5:1 eb5:2 | f5:2 a5:1 c6:1 | b5:.5 a5:.5 g5:1 d5:2 |"
                     "eb5:2 g5:1 bb5:1 | d6:.5 c6:.5 bb5:1 g5:2 | e5:1 g5:1 bb5:1 c6:1 | a5:2 r:2"}},
            "solo": {"inst": "epiano", "ring": 1.2, "pan": -0.2, "level": -20.5, "tune": {
                "solo": "d5:.5 f5:.5 a5:.5 c6:.5 bb5:1 f5:1 | g5:.5 bb5:.5 d6:.5 f6:.5 d6:1 r:1 | eb6:.5 d6:.5 c6:.5 bb5:.5 g5:1 eb5:1 | f5:.5 a5:.5 c6:.5 eb6:.5 d6:.5 c6:.5 a5:1 |"
                        "a5:1.5 f5:.5 d5:.5 f5:.5 a5:1 | b5:.5 d6:.5 f6:1 e6:.5 d6:.5 b5:1 | c6:.5 bb5:.5 g5:.5 eb5:.5 f5:.5 a5:.5 c6:1 | bb5:2 r:1 f5:.5 a5:.5 |"
                        "bb5:1 d6:1 f6:1.5 d6:.5 | bb5:.5 a5:.5 g5:.5 f5:.5 d5:2 | r:.5 g5:.5 bb5:.5 c6:.5 eb6:1 d6:1 | c6:.5 a5:.5 f5:.5 eb5:.5 c5:2 |"
                        "d5:.5 f5:.5 a5:.5 c6:.5 d6:2 | d6:.5 b5:.5 g5:.5 f5:.5 d5:1 r:1 | eb5:1 g5:1 a5:1 c6:1 | d6:2 c6:1 a5:1",
                "soloB": "bb5:.5 g5:.5 eb5:1 g5:.5 bb5:.5 d6:1 | c6:1 bb5:1 g5:2 | a5:.5 c6:.5 d6:1 f6:2 | f6:.5 d6:.5 b5:.5 g5:.5 f5:2 |"
                         "eb5:.5 g5:.5 bb5:.5 d6:.5 c6:2 | g5:1 eb5:1 c5:2 | e5:.5 g5:.5 bb5:.5 c6:.5 e6:2 | eb6:.5 c6:.5 a5:.5 f5:.5 eb5:1 r:1"}},
        },
        "fx": {"keys": {"room": 0.2}, "lead": {"room": 0.25, "echo": (1.0, 0.2, 0.1)}, "solo": {"room": 0.2}, "drums": {"room": 0.12}, "bass": {"room": 0.05}},
    },
    {   # No drums. Slow chords in D, a bell with a long echo.
        "file": "idle_process", "title": "Idle Process", "by": "Downtime", "seed": 108, "bpm": 66,
        "form": [("intro", 4, "pad sub"), ("A", 8, "pad sub arp lead"), ("B", 8, "pad sub arp lead shimmer"), ("A", 8, "pad sub arp lead shimmer"),
                 ("B", 8, "pad sub arp lead shimmer"), ("out", 4, "pad sub arp")],
        "chords": {"intro": "Dmaj9 | Dmaj9 | Gmaj9 | Gmaj9", "A": "Dmaj9 | Dmaj9 | Bm9 | Bm9 | Gmaj9 | Gmaj9 | Asus2 | A",
                   "B": "Dmaj9 | Dmaj9 | Bm9 | Bm9 | Gmaj9 | Gmaj9 | Asus2 | A", "out": "Dmaj9 | Dmaj9 | Gmaj9 | Gmaj9"},
        "end": "Dmaj9", "tail": 3, "fade": 6.0,
        "parts": {
            "pad": {"hold": True, "low": 54, "bright": 2200.0, "attack": 1.5, "release": 2.0, "level": -23.0},
            "shimmer": {"hold": True, "low": 69, "wave": "soft", "bright": 5000.0, "attack": 2.0, "release": 2.0, "level": -30.0},
            "sub": {"inst": "subbass", "level": -26.0, "line": {"default": [(0, 3.8, "R")]}},
            "arp": {"inst": "epiano", "low": 57, "rate": 0.5, "ring": 2.5, "level": -26.0, "steps": {"default": "0 2 4 3 1 2 4 2"}},
            "lead": {"inst": "bell", "ring": 2.5, "level": -22.0, "tune": {
                "A": "f#5:2 a5:2 | e6:3 r:1 | d6:2 c#6:2 | f#5:3 r:1 | b5:2 d6:2 | a5:3 r:1 | e5:2 b5:2 | c#6:3 r:1",
                "B": "a5:1 f#5:1 e5:2 | c#6:2 a5:2 | b5:1 d6:1 f#6:2 | e6:2 d6:2 | d6:1 b5:1 a5:2 | f#5:3 r:1 | e5:1 a5:1 b5:2 | e6:3 r:1"}},
        },
        "fx": {"pad": {"room": 0.35, "autopan": (0.07, 0.25)}, "shimmer": {"room": 0.4}, "arp": {"echo": (1.5, 0.45, 0.35), "room": 0.25},
               "lead": {"echo": (1.5, 0.5, 0.4), "room": 0.35}},
    },
    {   # House in F minor: organ stabs off the beat, a plucked hook, everything ducking under the kick.
        "file": "last_call", "title": "Last Call", "seed": 109, "bpm": 124,
        "form": [("intro", 8, "drums:lite bass"), ("A", 8, "drums bass organ"), ("A", 8, "drums bass organ hook pad"), ("B", 8, "drums bass organ lead pad"),
                 ("A", 8, "drums bass organ hook pad"), ("brk", 8, "organ:brk pad hook drums:brk"), ("B", 8, "drums bass organ lead pad"),
                 ("A", 8, "drums bass organ hook pad"), ("A", 8, "drums bass organ hook pad lead:A"), ("out", 4, "drums:lite bass organ")],
        "chords": {"intro": "Fm7", "A": "Fm7 | Fm7 | Dbmaj7 | Eb", "B": "Bbm7 | Eb | Fm7 | Fm7 | Bbm7 | Eb | Csus4 | C7", "brk": "Fm7 | Fm7 | Dbmaj7 | Eb", "out": "Fm7 | Fm7 | Dbmaj7 | Eb"},
        "end": "Fm7", "lift": ["A", "B"],
        "parts": {
            "organ": {"inst": "organ", "low": 58, "width": 0.6, "level": -22.5, "comp": {
                "default": [(0, 0.4, 0.9), (0.75, 0.4, 0.7), (1.5, 0.4, 0.8), (2.5, 0.4, 0.8), (3.25, 0.4, 0.7)],
                "B": [(0.5, 0.4, 0.8), (1.5, 0.4, 0.8), (2.5, 0.4, 0.8), (3.5, 0.4, 0.8)], "brk": [(0, 3.8, 0.6)]}},
            "pad": {"hold": True, "low": 56, "bright": 2400.0, "attack": 0.1, "release": 0.4, "level": -26.0},
            "bass": {"inst": "fmbass", "line": {"default": [(0.5, 0.4, "R"), (1.5, 0.4, "R"), (2.5, 0.4, "R"), (3.5, 0.4, "8")]}},
            "drums": {"pat": {"default": {"k": FOUR, "c": "....x.......x...", "oh": "..x...x...x...x.", "sh": "xoxoxoxoxoxoxoxo"},
                              "lite": {"k": FOUR, "oh": "..x...x...x...x."}, "brk": {"c": "....x.......x...", "sh": "xoxoxoxoxoxoxoxo"},
                              "fill": {"k": FOUR, "c": "....x.......x.x.", "oh": "..x...x...x.....", "sh": "xoxoxoxoxoxoxoxo"},
                              "fill:brk": {"k": FOUR, "s": "o.o.x.x.xxxxXXXX", "sh": "xoxoxoxo........"}, "fill:lite": {"k": FOUR, "oh": "..x...x...x...x.", "c": "............x.x."}}},
            "hook": {"inst": "pluck", "double": True, "level": -21.5, "tune": {
                "default": "c5:.75 c5:.75 eb5:.5 r:.5 f5:.5 eb5:1 | c5:.75 c5:.75 eb5:.5 r:.5 ab5:.5 f5:1 | c5:.75 c5:.75 f5:.5 r:.5 ab5:.5 f5:1 | bb4:.75 bb4:.75 eb5:.5 r:.5 g5:.5 eb5:1"}},
            "lead": {"inst": "lead_saw", "tune": {
                "B": "f5:2 ab5:2 | g5:2 bb5:2 | c6:3 bb5:.5 ab5:.5 | f5:3 r:1 | db6:2 bb5:2 | bb5:2 g5:2 | c6:2 g5:2 | e5:2 g5:1 bb5:1",
                "A": "ab5:2 c6:2 | eb6:3 c6:1 | f6:2 c6:2 | bb5:3 r:1"}},
        },
        "fx": {"organ": {"room": 0.2, "duck": 0.3, "autopan": (5.5, 0.12)}, "pad": {"duck": 0.7, "room": 0.2}, "bass": {"duck": 0.5},
               "hook": {"echo": (0.75, 0.4, 0.3), "room": 0.15}, "lead": {"echo": (0.75, 0.35, 0.25), "room": 0.2}, "drums": {"room": 0.06}},
    },
    {   # A bossa nova in D: nylon guitar, a flute, a vibraphone for the middle.
        "file": "parking_structure_bossa", "title": "Parking Structure Bossa", "seed": 110, "bpm": 132, "human": 0.006,
        "form": [("intro", 8, "guitar bass drums"), ("A", 8, "guitar bass drums lead"), ("A", 8, "guitar bass drums lead"), ("B", 8, "guitar bass drums lead pad"),
                 ("A", 8, "guitar bass drums lead pad"), ("solo", 8, "guitar bass drums keys"), ("soloB", 8, "guitar bass drums keys pad"),
                 ("A", 8, "guitar bass drums lead pad"), ("out", 8, "guitar bass drums pad")],
        "chords": {"intro": "Dmaj7 | Bm7 | Em7 | A7", "A": "Dmaj7 | Bm7 | Em7 | A7 | F#m7 | B7 | Em7 | A7", "B": "Gmaj7 | C9 | F#m7 | B7 | Em7 | A7 | Dmaj7 | Dmaj7",
                   "solo": "Dmaj7 | Bm7 | Em7 | A7 | F#m7 | B7 | Em7 | A7", "soloB": "Gmaj7 | C9 | F#m7 | B7 | Em7 | A7 | Dmaj7 | Dmaj7", "out": "Dmaj7 | Bm7 | Em7 | A7"},
        "end": "Dmaj9", "end_note": ("guitar", "a4"),
        "parts": {
            "guitar": {"inst": "nylon", "low": 52, "strum": 0.018, "width": 0.3, "pan": -0.2, "level": -22.0,
                       "comp": {"default": [[(0, 1.2, 0.8), (1.5, 1.2, 0.6), (3, 0.9, 0.7)], [(0.5, 1.2, 0.6), (2, 1.2, 0.7), (3.5, 0.5, 0.5)]]}},
            "pad": {"hold": True, "low": 57, "wave": "soft", "bright": 3000.0, "attack": 0.5, "release": 0.6, "level": -27.5},
            "bass": {"inst": "upright", "line": {"default": [(0, 1.5, "R"), (1.5, 0.5, "5"), (2, 1.5, "5"), (3.5, 0.5, "R")]}},
            "drums": {"crash": False, "level": -24.0, "pat": {"default": [{"r": "x.....x.....x...", "sh": "X.x.x.x.X.x.x.x.", "k": "x.....o.x.....o."},
                                                                         {"r": "....x.....x.....", "sh": "X.x.x.x.X.x.x.x.", "k": "x.....o.x.....o."}]},
                      "gains": {"k": 0.4, "sh": 0.26}},
            "lead": {"inst": "flute", "pan": 0.15, "tune": {
                "A": "f#5:1.5 a5:.5 c#6:2 | b5:1 a5:1 f#5:2 | g5:1.5 b5:.5 d6:2 | c#6:1 b5:1 a5:1 g5:1 |"
                     "a5:1.5 c#6:.5 e6:2 | d#6:1 c#6:1 b5:1 a5:1 | g5:2 b5:1 d6:1 | e6:3 r:1",
                "B": "b5:2 d6:1 f#6:1 | e6:2 d6:1 bb5:1 | a5:2 c#6:1 e6:1 | d#6:2 b5:1 a5:1 | g5:1 b5:1 d6:2 | c#6:2 a5:1 g5:1 | f#5:3 a5:1 | a5:3 r:1"}},
            "keys": {"inst": "vibes", "ring": 1.5, "pan": 0.2, "level": -20.5, "tune": {
                "solo": "f#5:.5 a5:.5 c#6:1 a5:.5 f#5:.5 e5:1 | d5:1 f#5:.5 a5:1.5 f#5:1 | g5:.5 b5:.5 d6:1 b5:.5 g5:.5 e5:1 | c#5:1 e5:.5 g5:1.5 e5:1 |"
                        "a5:.5 c#6:.5 e6:1 c#6:1 a5:1 | d#6:1.5 b5:.5 a5:1 f#5:1 | g5:1 b5:1 e6:1.5 d6:.5 | c#6:2 r:2",
                "soloB": "d6:1 b5:.5 g5:.5 f#5:2 | e5:.5 g5:.5 bb5:1 d6:2 | c#6:1 a5:.5 f#5:.5 e5:2 | d#5:.5 f#5:.5 a5:1 b5:2 |"
                         "g5:1.5 e5:.5 b5:2 | a5:.5 c#6:.5 e6:1 c#6:2 | a5:1 f#5:1 e5:1 f#5:1 | a5:3 r:1"}},
        },
        "fx": {"guitar": {"room": 0.2}, "pad": {"room": 0.3}, "lead": {"room": 0.3, "echo": (1.0, 0.25, 0.15)}, "keys": {"room": 0.25, "echo": (1.0, 0.2, 0.12)},
               "drums": {"room": 0.12}, "bass": {"room": 0.05}},
    },
    # --- The second set (2026-12-04): five more, asked for in capital letters. ---
    {   # A shuffle blues in G, twelve bars: brass takes the head, organ stabs, a walking bass, two solos.
        "file": "green_wave", "title": "Green Wave", "seed": 111, "bpm": 126, "swing": 0.33, "swing_on": 8, "human": 0.006,
        "form": [("intro", 4, "bass drums organ"), ("A", 12, "bass drums organ head"), ("A", 12, "bass drums organ head"),
                 ("s1", 12, "bass drums organ solo"), ("s2", 12, "bass drums organ vibes"), ("A", 12, "bass drums organ head"), ("out", 4, "bass drums organ")],
        "chords": {"intro": "G7 | E7 | Am7 | D7", "A": "G7 | C7 | G7 | G7 | C7 | C7 | G7 | E7 | Am7 | D7 | G7 E7 | Am7 D7",
                   "s1": "G7 | C7 | G7 | G7 | C7 | C7 | G7 | E7 | Am7 | D7 | G7 E7 | Am7 D7",
                   "s2": "G7 | C7 | G7 | G7 | C7 | C7 | G7 | E7 | Am7 | D7 | G7 E7 | Am7 D7", "out": "G7 | C7 | G7 D7 | G7"},
        "end": "G13", "end_note": ("organ", "g5"),
        "parts": {
            "bass": {"inst": "upright", "walk": True, "level": -22.0},
            "drums": {"level": -23.0, "gains": {"k": 0.55, "h": 0.24},
                      "pat": {"default": [{"k": "x.......x.....x.", "s": "....X.......X...", "h": "x.x.x.x.x.x.x.x."},
                                          {"k": "x.....x.x.......", "s": "....X.......X.o.", "h": "x.x.x.x.x.x.x.x."}],
                              "fill": [{"k": "x.......x.......", "s": "....X...x.x.X.xx", "h": "x.x.x.x........."},
                                       {"k": "x.......x.......", "s": "....X...........", "t1": "........x.x.....", "t2": "..........x.x...", "t3": "............x.x."}]}},
            "organ": {"inst": "organ", "low": 58, "rootless": True, "width": 0.5, "pan": -0.25, "level": -24.0,
                      "comp": {"default": [[(0, 0.3, 0.6), (1.5, 0.4, 0.8), (3.5, 0.4, 0.7)], [(1.5, 0.4, 0.8), (2.5, 0.4, 0.6)]]}},
            "head": {"inst": "brass", "double": True, "pan": 0.1, "level": -21.0, "tune": {
                "A": "d5:1 g5:.5 bb5:.5 b5:1 d5:1 | e5:1 g5:.5 bb5:.5 a5:2 | g5:1 d5:.5 f5:.5 g5:2 | r:2 d5:.5 f5:.5 g5:.5 b5:.5 |"
                     "c6:1 bb5:.5 g5:.5 e5:1 g5:1 | bb5:1.5 g5:.5 e5:2 | d5:1 g5:.5 bb5:.5 b5:1 d6:1 | d6:1.5 b5:.5 g#5:2 |"
                     "a5:1 c6:1 e6:1 c6:1 | d6:1.5 c6:.5 a5:1 f#5:1 | g5:1 b5:1 g#5:1 b5:1 | a5:1 c6:1 d6:2"}},
            "solo": {"inst": "epiano", "ring": 1.2, "pan": -0.15, "level": -20.5, "tune": {
                "s1": "g5:.5 bb5:.5 b5:.5 d6:.5 f6:1 d6:1 | e6:.5 c6:.5 bb5:.5 g5:.5 a5:1 r:1 | d6:.5 b5:.5 g5:.5 f5:.5 d5:1 f5:1 | g5:1 r:1 b5:.5 d6:.5 f6:.5 g6:.5 |"
                      "g6:1 e6:.5 c6:.5 bb5:1 g5:1 | bb5:.5 c6:.5 e6:.5 g6:.5 e6:2 | d6:.5 f6:.5 d6:.5 b5:.5 g5:1 bb5:.5 b5:.5 | b5:1 g#5:.5 e5:.5 d5:1 e5:1 |"
                      "c6:.5 e6:.5 g6:1 e6:1 c6:1 | f#6:.5 e6:.5 d6:.5 c6:.5 a5:2 | g5:.5 b5:.5 d6:1 g#5:.5 b5:.5 e6:1 | c6:1 a5:1 f#5:1 d5:1"}},
            "vibes": {"inst": "vibes", "ring": 1.5, "pan": 0.3, "level": -20.5, "tune": {
                "s2": "b5:1 d6:1 g6:2 | bb5:.5 g5:.5 e5:1 g5:.5 bb5:.5 c6:1 | d6:1.5 b5:.5 g5:1 d5:1 | f5:.5 g5:.5 bb5:.5 b5:.5 d6:2 |"
                      "e6:1 g6:1 e6:1 c6:1 | bb5:2 g5:1 e5:1 | g5:.5 a5:.5 b5:.5 d6:.5 e6:1 d6:1 | g#5:1 b5:1 d6:1 e6:1 |"
                      "e6:1.5 c6:.5 a5:2 | c6:1 a5:.5 f#5:.5 d5:2 | b5:1 g5:1 b5:1 g#5:1 | a5:2 r:2"}},
        },
        "fx": {"organ": {"room": 0.2, "autopan": (5.5, 0.15)}, "head": {"room": 0.25}, "solo": {"room": 0.2}, "vibes": {"room": 0.25, "echo": (1.0, 0.2, 0.1)},
               "drums": {"room": 0.12}, "bass": {"room": 0.05}},
    },
    {   # Dub in A minor, 78 to the minute: one drop, organ on the offbeats, the bass has the tune.
        "file": "rate_limit", "title": "Rate Limit", "seed": 112, "bpm": 78, "human": 0.005,
        "form": [("intro", 4, "skank drums:lite"), ("A", 8, "skank bass drums"), ("A", 8, "skank bass drums lead"), ("B", 8, "skank bass drums lead pad"),
                 ("dub", 8, "skank:dub bass drums:dub ping"), ("A", 8, "skank bass drums lead pad"), ("B", 8, "skank bass drums lead pad"), ("out", 4, "skank bass drums:lite")],
        "chords": {"intro": "Am7 | Am7 | Dm7 | E7", "A": "Am7 | Am7 | Dm7 | Dm7 | Am7 | Am7 | Fmaj7 | E7", "B": "Fmaj7 | G | Am7 | Am7 | Fmaj7 | G | Em7 | E7",
                   "dub": "Am7 | Am7 | Dm7 | Dm7 | Am7 | Am7 | Fmaj7 | E7", "out": "Am7 | Am7 | Dm7 | Dm7"},
        "end": "Am9", "tail": 3,
        "parts": {
            "skank": {"inst": "organ", "low": 57, "width": 0.5, "pan": 0.2, "level": -24.0,
                      "comp": {"default": [(1, 0.2, 0.8), (1.5, 0.2, 0.5), (3, 0.2, 0.8), (3.5, 0.2, 0.5)], "dub": [(1, 0.2, 0.8)]}},
            "pad": {"hold": True, "low": 57, "bright": 1800.0, "attack": 0.6, "release": 0.8, "level": -28.5},
            "bass": {"inst": "subbass", "level": -19.5, "tune": {
                "default": "a2:1 r:.5 a2:.5 c3:.5 e3:.5 r:1 | a2:1 r:.5 g2:.5 a2:1 r:1 | d3:1 r:.5 d3:.5 f3:.5 a3:.5 r:1 | d3:1 r:.5 c3:.5 d3:1 r:1 |"
                           "a2:1 r:.5 a2:.5 c3:.5 e3:.5 r:1 | a2:1 r:.5 g2:.5 a2:1 r:1 | f2:1 r:.5 f2:.5 a2:.5 c3:.5 r:1 | e2:1 r:.5 e2:.5 g#2:.5 b2:.5 d3:1",
                "B": "f2:1.5 f2:.5 a2:1 c3:1 | g2:1.5 g2:.5 b2:1 d3:1 | a2:1 r:.5 a2:.5 c3:.5 e3:.5 r:1 | a2:1 r:.5 g2:.5 a2:1 r:1 |"
                     "f2:1.5 f2:.5 a2:1 c3:1 | g2:1.5 g2:.5 b2:1 d3:1 | e2:1.5 e2:.5 g2:1 b2:1 | e2:1 r:.5 e2:.5 g#2:.5 b2:.5 d3:1",
                "intro": "r:4", "out": "a2:1 r:.5 a2:.5 c3:.5 e3:.5 r:1 | a2:1 r:.5 g2:.5 a2:1 r:1 | d3:1 r:.5 d3:.5 f3:.5 a3:.5 r:1 | d3:1 r:.5 c3:.5 d3:1 r:1"}},
            "drums": {"crash": False, "gains": {"h": 0.2},
                      "pat": {"default": {"k": "........x.......", "r": "........x.......", "h": "x.x.x.x.x.x.x.x.", "oh": "..............x."},
                              "lite": {"r": "........x.......", "h": "x.x.x.x.x.x.x.x."},
                              "dub": {"k": "........x.......", "r": "........x.....x.", "h": "x...x...x...x..."},
                              "fill": {"k": "........x.......", "s": "..........x.x.xx", "h": "x.x.x.x.x......."},
                              "fill:dub": {"k": "........x.......", "t1": "..........x.....", "t2": "............x...", "t3": "..............xx"}}},
            "lead": {"inst": "flute", "pan": -0.1, "tune": {
                "A": "e5:2 c5:1 a4:1 | r:2 a4:.5 c5:.5 e5:1 | f5:2 d5:1 a4:1 | r:2 d5:.5 f5:.5 a5:1 |"
                     "g5:1.5 e5:.5 c5:2 | r:2 c5:.5 e5:.5 g5:1 | a5:2 f5:1 c5:1 | b4:2 g#4:1 e5:1",
                "B": "a5:1.5 g5:.5 f5:1 c5:1 | b5:1.5 a5:.5 g5:1 d5:1 | c6:2 a5:1 e5:1 | r:2 e5:.5 g5:.5 a5:1 |"
                     "a5:1.5 c6:.5 a5:1 f5:1 | g5:1.5 b5:.5 d6:2 | b5:2 g5:1 e5:1 | g#5:2 b5:2"}},
            "ping": {"inst": "bell", "ring": 2.5, "pan": 0.3, "level": -23.0, "tune": {
                "dub": "r:3 e6:1 | r:4 | r:3 d6:1 | r:4 | r:3 e6:1 | r:4 | r:3 c6:1 | r:2 b5:2"}},
        },
        "fx": {"skank": {"room": 0.25, "echo": (0.75, 0.35, 0.2)}, "pad": {"room": 0.3}, "lead": {"room": 0.3, "echo": (1.5, 0.45, 0.3)},
               "ping": {"room": 0.3, "echo": (0.75, 0.65, 0.55)}, "drums": {"room": 0.15, "echo": (0.75, 0.2, 0.08)}},
    },
    {   # Afro-funk on a two-chord vamp in D: clavinet, congas, and a horn section that is not there.
        "file": "hallucinated_horn_section", "title": "Hallucinated Horn Section", "seed": 113, "bpm": 108, "human": 0.004,
        "form": [("intro", 4, "clav drums:lite"), ("A", 8, "clav bass drums keys"), ("A", 8, "clav bass drums keys horns"), ("B", 8, "bass drums keys horns pad"),
                 ("A", 8, "clav bass drums keys horns"), ("brk", 8, "clav bass:brk drums:brk"), ("solo", 8, "clav bass drums keys solo"),
                 ("B", 8, "bass drums keys horns pad"), ("A", 8, "clav bass drums keys horns"), ("out", 4, "clav bass drums keys")],
        "chords": {"intro": "Dm7 | G7", "A": "Dm7 | G7 | Dm7 | G7 | Dm7 | G7 | Bbmaj7 | A7", "B": "Gm7 | C7 | Fmaj7 | Bbmaj7 | Gm7 | A7 | Dm7 | Dm7",
                   "brk": "Dm7 | G7", "solo": "Dm7 | G7 | Dm7 | G7 | Dm7 | G7 | Bbmaj7 | A7", "out": "Dm7 | G7"},
        "end": "Dm9", "lift": ["B"],
        "parts": {
            "clav": {"inst": "clav", "low": 62, "rootless": True, "width": 0.2, "pan": -0.4, "level": -24.0,
                     "comp": {"default": [(0, 0.2, 0.8), (0.75, 0.2, 0.5), (1.5, 0.2, 0.7), (2.25, 0.2, 0.5), (3, 0.2, 0.7), (3.5, 0.2, 0.6)]}},
            "keys": {"inst": "organ", "low": 57, "rootless": True, "width": 0.5, "pan": 0.3, "level": -25.0,
                     "comp": {"default": [(0.5, 0.3, 0.7), (2.5, 0.3, 0.7)], "B": [(0, 1.5, 0.7), (2, 1.5, 0.6)]}},
            "pad": {"hold": True, "low": 57, "bright": 2000.0, "level": -28.0},
            "bass": {"inst": "fmbass", "line": {"default": [(0, 0.5, "R"), (0.75, 0.25, "R"), (1.5, 0.25, "8"), (2, 0.5, "R"), (2.5, 0.5, "5"), (3.25, 0.25, "7"), (3.5, 0.5, "a")],
                                                "brk": [(0, 0.5, "R"), (2, 0.5, "R"), (3.5, 0.5, "a")]}},
            "drums": {"pat": {"default": {"k": "x..x......x..x..", "s": "....X..o....X...", "h": "x.x.x.x.x.x.x.x.", "oh": "......x.......x.", "cg": "..x..x....x..x..", "cl": ".......x.......x"},
                              "lite": {"h": "x.x.x.x.x.x.x.x.", "cg": "..x..x....x..x..", "cl": ".......x.......x"},
                              "brk": {"k": "x.......x.......", "sh": "x.x.x.x.x.x.x.x.", "cg": "x.x..x..x.x..x..", "cl": "...x...x...x..xx"},
                              "fill": {"k": "x..x......x.....", "s": "....X...x.xx.xxx", "h": "x.x.x.x........."},
                              "fill:brk": {"k": "x...............", "t1": "........x.x.....", "t2": "..........x.x...", "t3": "............x.xx"}}},
            "horns": {"inst": "brass", "double": True, "level": -21.0, "tune": {
                "A": "r:.5 d5:.5 f5:.5 a5:.5 r:1 a5:.5 c6:.5 | b5:1.5 g5:.5 r:2 | r:.5 d5:.5 f5:.5 a5:.5 r:1 c6:.5 d6:.5 | b5:1.5 d6:.5 r:2 |"
                     "r:.5 d5:.5 f5:.5 a5:.5 r:1 a5:.5 c6:.5 | b5:1.5 g5:.5 f5:1 d5:1 | d6:2 c6:1 a5:1 | c#6:2 e6:1 r:1",
                "B": "bb5:1.5 a5:.5 g5:1 d5:1 | e5:1 g5:1 bb5:1.5 c6:.5 | a5:2 c6:1 e6:1 | d6:1.5 c6:.5 a5:2 |"
                     "bb5:1.5 a5:.5 g5:1 bb5:1 | a5:1 c#6:1 e6:2 | d6:3 r:1 | r:4"}},
            "solo": {"inst": "lead_saw", "pan": 0.1, "level": -21.5, "tune": {
                "solo": "a5:.5 c6:.5 d6:1 c6:.5 a5:.5 f5:1 | g5:.5 b5:.5 d6:.5 f6:.5 e6:1 d6:1 | f6:1 d6:.5 c6:.5 a5:1 c6:1 | b5:.5 d6:.5 g6:1 f6:.5 d6:.5 b5:1 |"
                        "a5:1 d6:1 f6:1.5 e6:.5 | d6:.5 b5:.5 g5:1 a5:.5 b5:.5 d6:1 | f6:1.5 d6:.5 bb5:1 a5:1 | a5:.5 c#6:.5 e6:1 g6:2"}},
        },
        "fx": {"clav": {"room": 0.1, "echo": (0.75, 0.2, 0.1)}, "keys": {"room": 0.2, "autopan": (5.0, 0.15)}, "pad": {"room": 0.25}, "horns": {"room": 0.3},
               "solo": {"echo": (0.75, 0.35, 0.25), "room": 0.15}, "drums": {"room": 0.08}},
    },
    {   # A music box in C that does the same thing every time: no swing, no looseness in the hands.
        "file": "temperature_zero", "title": "Temperature Zero", "seed": 114, "bpm": 72,
        "form": [("intro", 4, "box"), ("A", 8, "box bass"), ("A", 8, "box bass lead"), ("B", 8, "box bass lead pad"),
                 ("A", 8, "box bass lead:A2 pad bells"), ("out", 4, "box bass pad")],
        "chords": {"intro": "C | G | Am | Em", "A": "C | G | Am | Em | F | C | F | G", "B": "Am | Em | F | C | Dm7 | G7 | C | C", "out": "F | C | F | G"},
        "end": "Cadd9", "tail": 3, "fade": 5.0, "end_note": ("box", "c6"),
        "parts": {
            "box": {"inst": "musicbox", "low": 60, "rate": 0.5, "ring": 2.5, "width": 0.5, "level": -23.0, "steps": {"default": "0 2 1 2 0 2 1 2"}},
            "pad": {"hold": True, "low": 55, "wave": "soft", "bright": 2600.0, "attack": 0.8, "release": 1.0, "level": -28.0},
            "bass": {"inst": "upright", "level": -24.5, "line": {"default": [(0, 3.5, "R")], "B": [(0, 2, "R"), (2, 1.5, "5")]}},
            "lead": {"inst": "nylon", "ring": 1.8, "pan": -0.15, "level": -21.0, "tune": {
                "A": "e5:2 g5:2 | d5:2 b4:2 | c5:2 e5:2 | b4:2 g4:2 | a4:2 c5:2 | g4:2 e5:2 | f5:1 e5:1 d5:1 c5:1 | d5:3 r:1",
                "A2": "e5:1 c5:1 g5:1 e5:1 | d5:1 b4:1 g5:1 d5:1 | c5:1 a4:1 e5:1 c5:1 | b4:1 g4:1 e5:1 b4:1 |"
                      "a4:1 f4:1 c5:1 a4:1 | g4:1 e4:1 c5:1 e5:1 | f5:1 a5:1 g5:1 f5:1 | g5:3 r:1",
                "B": "a5:1.5 g5:.5 e5:2 | g5:1.5 f#5:.5 e5:2 | f5:1.5 g5:.5 a5:2 | g5:2 e5:2 | f5:1 e5:1 d5:1 f5:1 | e5:1 d5:1 b4:2 | c5:4 | r:4"}},
            "bells": {"inst": "bell", "ring": 1.5, "pan": 0.25, "level": -27.0, "tune": {
                "A": "g6:4 | g6:4 | e6:4 | e6:4 | c6:4 | c6:4 | c6:2 a5:2 | b5:4"}},
        },
        "fx": {"box": {"room": 0.3, "echo": (1.5, 0.3, 0.18)}, "pad": {"room": 0.35}, "lead": {"room": 0.3}, "bells": {"room": 0.4, "echo": (1.5, 0.4, 0.3)}, "bass": {"room": 0.1}},
    },
    {   # Fast: 170 to the minute in F minor. Broken drums, a long sub bass, a flute that takes its time over them.
        "file": "evasive_action", "title": "Evasive Action", "seed": 115, "bpm": 170, "human": 0.002,
        "form": [("intro", 8, "keys pad"), ("A", 8, "keys pad drums:lite"), ("A", 16, "keys bass drums pad lead"), ("B", 8, "keys bass drums pad lead"),
                 ("brk", 8, "keys pad arp"), ("A", 16, "keys bass drums pad lead arp"), ("B", 8, "keys bass drums pad lead arp"), ("out", 8, "keys pad drums:lite")],
        "chords": {"intro": "Fm9 | Fm9 | Dbmaj7 | Dbmaj7 | Bbm7 | Bbm7 | C7sus4 | C7", "A": "Fm9 | Fm9 | Dbmaj7 | Dbmaj7 | Bbm7 | Bbm7 | C7sus4 | C7",
                   "B": "Dbmaj7 | Eb | Fm7 | Fm7 | Dbmaj7 | Eb | Csus4 | C7", "brk": "Fm9 | Fm9 | Dbmaj7 | Dbmaj7 | Bbm7 | Bbm7 | C7sus4 | C7",
                   "out": "Fm9 | Fm9 | Dbmaj7 | Dbmaj7 | Bbm7 | Bbm7 | C7sus4 | C7"},
        "end": "Fm9", "lift": ["A", "B"],
        "parts": {
            "keys": {"inst": "epiano", "low": 55, "rootless": True, "strum": 0.015, "ring": 1.2, "comp": {"default": [(0, 2.5, 0.7), (3, 1, 0.5)]}},
            "pad": {"hold": True, "low": 56, "bright": 2400.0, "attack": 0.3, "release": 0.5, "level": -27.0},
            "arp": {"inst": "pluck", "low": 68, "rate": 0.5, "ring": 2.0, "level": -26.0, "steps": {"default": "0 2 1 3 2 1 0 2"}},
            "bass": {"inst": "subbass", "level": -21.5, "line": {"default": [[(0, 1.5, "R"), (2.5, 1, "R")], [(0, 1, "R"), (1.5, 0.5, "8"), (2.5, 1, "5")]]}},
            "drums": {"gains": {"h": 0.22},
                      "pat": {"default": [{"k": "x.........x.....", "s": "....X..o.o..X...", "h": "x.x.x.x.x.x.x.x."},
                                          {"k": "x.....x...x.....", "s": "....X..o....X.o.", "h": "x.x.x.x.x.x.x.x.", "oh": "..............x."}],
                              "lite": {"h": "x.x.x.x.x.x.x.x.", "r": "....x.......x..."},
                              "fill": [{"k": "x.........x.....", "s": "....X...x.x.xxxx", "h": "x.x.x.x........."},
                                       {"k": "x.....x.........", "s": "....X...........", "t1": "........x.x.....", "t2": "..........x.x...", "t3": "............x.xx"}]}},
            "lead": {"inst": "flute", "pan": 0.1, "tune": {
                "A": "c6:3 ab5:1 | g5:2 f5:2 | f5:3 ab5:1 | c6:2 eb6:2 | db6:3 c6:1 | bb5:2 f5:2 | g5:3 bb5:1 | e5:2 g5:2 |"
                     "ab5:1 c6:1 eb6:2 | f6:2 eb6:1 c6:1 | ab5:1 c6:1 f6:2 | eb6:3 c6:1 | f6:2 db6:2 | c6:1 bb5:1 ab5:2 | bb5:2 c6:1 d6:1 | e6:3 r:1",
                "B": "f6:2 ab6:2 | g6:2 eb6:2 | c6:3 ab5:1 | f5:3 r:1 | f6:2 db6:2 | eb6:2 g6:2 | g6:2 f6:2 | e6:3 r:1"}},
        },
        "fx": {"keys": {"room": 0.2, "autopan": (0.6, 0.3), "duck": 0.2}, "pad": {"room": 0.3, "duck": 0.4}, "arp": {"echo": (0.75, 0.4, 0.3), "room": 0.15},
               "bass": {"duck": 0.35}, "lead": {"echo": (1.5, 0.35, 0.25), "room": 0.3}, "drums": {"room": 0.08}},
    },
    # --- The third set (2026-12-04): written for two music-only stations, Grid 99 and Low Tide 88, which the owner then asked
    # to have folded into this one, so that all the game's own music is on one station and the dial is free for other people's. ---
    {   # Synth pop in F sharp minor: a running pattern, a saw tune, brass in the second part.
        "file": "overpass", "title": "Overpass", "seed": 201, "bpm": 122,
        "form": [("intro", 8, "arp pad"), ("A", 8, "arp pad bass drums"), ("A", 8, "arp pad bass drums lead"), ("B", 8, "pad bass drums lead stabs"),
                 ("A", 8, "arp pad bass drums lead"), ("brk", 8, "arp pad drums:brk"), ("B", 8, "arp pad bass drums lead stabs"),
                 ("A", 8, "arp pad bass drums lead"), ("out", 4, "arp pad bass drums:lite")],
        "chords": {"intro": "F#m9 | F#m9 | Dmaj7 | Dmaj7 | Bm7 | Bm7 | C#7sus4 | C#7", "A": "F#m9 | F#m9 | Dmaj7 | Dmaj7 | Bm7 | Bm7 | C#7sus4 | C#7",
                   "B": "Dmaj7 | E | C#m7 | F#m7 | Dmaj7 | E | F#m7 | F#m7", "brk": "Dmaj7 | E | C#m7 | F#m7 | Dmaj7 | E | F#m7 | F#m7",
                   "out": "F#m9 | F#m9 | Dmaj7 | Dmaj7"},
        "end": "F#m9", "lift": ["A", "B"],
        "parts": {
            "arp": {"inst": "pluck", "low": 66, "rate": 0.25, "ring": 2.2, "steps": {"default": "0 2 1 3 2 1 3 2 0 2 1 3 2 1 0 1"}},
            "pad": {"hold": True, "low": 57, "bright": 2600.0, "attack": 0.05, "release": 0.3, "level": -26.0},
            "stabs": {"inst": "brass", "low": 61, "width": 0.8, "level": -24.5, "comp": {"default": [(0, 1.0, 0.9), (1.5, 0.4, 0.6), (2.5, 1.2, 0.8)]}},
            "bass": {"inst": "pluckbass", "line": {"default": [(k * 0.5, 0.45, "8" if k in (3, 7) else "R") for k in range(8)]}},
            "drums": {"pat": {"default": {"k": FOUR, "c": "....x.......x...", "h": "..x...x...x...x.", "sh": "x.x.x.x.x.x.x.x."},
                              "brk": {"k": FOUR, "sh": "x.x.x.x.x.x.x.x."}, "lite": {"k": FOUR, "c": "....x.......x..."},
                              "fill": [{"k": FOUR, "c": "....x.......x.x.", "s": "..........x.x.xx", "h": "..x...x........."},
                                       {"k": "x...x...........", "c": "....x...........", "t1": "........x.x.....", "t2": "..........x.x...", "t3": "............x.xx"}],
                              "fill:brk": {"k": FOUR, "s": "........x.x.xxxx", "sh": "x.x.x.x........."}}},
            "lead": {"inst": "lead_saw", "double": True, "tune": {
                "A": "f#5:1 a5:1 c#6:1.5 b5:.5 | a5:2 g#5:1 e5:1 | f#5:1 a5:1 d6:1.5 c#6:.5 | a5:3 r:1 |"
                     "b5:1 d6:1 f#6:1.5 e6:.5 | d6:2 c#6:1 a5:1 | b5:2 g#5:1 f#5:1 | g#5:2 f5:2",
                "B": "f#6:2 d6:1 a5:1 | g#5:1 b5:1 e6:2 | e6:1.5 d#6:.5 c#6:2 | a5:3 r:1 |"
                     "a5:1 d6:1 f#6:2 | e6:1 g#6:1 b5:2 | c#6:1.5 b5:.5 a5:1 f#5:1 | f#5:3 r:1"}},
        },
        "fx": {"arp": {"echo": (0.75, 0.4, 0.3), "duck": 0.4, "room": 0.1}, "pad": {"duck": 0.65, "room": 0.2}, "bass": {"duck": 0.5}, "stabs": {"room": 0.25},
               "lead": {"echo": (0.75, 0.4, 0.28), "room": 0.2}, "drums": {"room": 0.08}},
    },
    {   # Electro funk in A minor: a plucked riff, claps, a square-wave tune.
        "file": "night_shift", "title": "Night Shift", "seed": 202, "bpm": 110, "human": 0.003,
        "form": [("intro", 4, "riff drums:lite"), ("A", 8, "riff bass drums"), ("A", 8, "riff bass drums keys lead"), ("B", 8, "bass drums keys lead pad"),
                 ("A", 8, "riff bass drums keys lead"), ("brk", 8, "riff drums:brk pad"), ("B", 8, "bass drums keys lead pad"),
                 ("A", 8, "riff bass drums keys lead"), ("out", 4, "riff bass drums")],
        "chords": {"intro": "Am7 | Am7 | Fmaj7 | G", "A": "Am7 | Am7 | Fmaj7 | G", "B": "Dm7 | Em7 | Fmaj7 | G | Dm7 | Em7 | Fmaj7 | E7",
                   "brk": "Am7 | Am7 | Fmaj7 | G", "out": "Am7 | Am7 | Fmaj7 | G"},
        "end": "Am9", "lift": ["B"],
        "parts": {
            "riff": {"inst": "pluck", "pan": -0.3, "level": -22.5, "tune": {
                "default": "a4:.75 a4:.25 r:.5 c5:.5 e5:.5 r:.5 g5:.5 e5:.5 | a4:.75 a4:.25 r:.5 c5:.5 e5:.5 r:.5 a5:1 |"
                           "a4:.75 a4:.25 r:.5 c5:.5 f5:.5 r:.5 a5:.5 f5:.5 | b4:.75 b4:.25 r:.5 d5:.5 g5:.5 r:.5 b5:1"}},
            "keys": {"inst": "epiano", "low": 57, "rootless": True, "comp": {"default": [(0, 1.5, 0.7), (2.5, 1.0, 0.6)], "B": [(0, 0.5, 0.8), (1.5, 0.5, 0.6), (2.5, 1.0, 0.7)]}},
            "pad": {"hold": True, "low": 57, "bright": 2000.0, "level": -27.5},
            "bass": {"inst": "fmbass", "line": {"default": [(0, 0.5, "R"), (0.75, 0.25, "R"), (1.75, 0.25, "8"), (2.5, 0.5, "R"), (3.5, 0.5, "a")]}},
            "drums": {"pat": {"default": {"k": "x......x..x.....", "c": "....x.......x...", "h": "x.x.x.x.x.x.x.x.", "oh": "..............x."},
                              "lite": {"k": "x.......x.......", "h": "x.x.x.x.x.x.x.x."},
                              "brk": {"k": "x.......x.......", "c": "............x...", "sh": "x.x.x.x.x.x.x.x.", "cl": "...x..x....x..x."},
                              "fill": [{"k": "x......x........", "c": "....x.......x.x.", "s": "..........x.xxxx", "h": "x.x.x.x........."},
                                       {"k": "x......x........", "c": "....x...........", "t1": "........x.x.....", "t2": "..........x.x...", "t3": "............x.xx"}],
                              "fill:brk": {"k": "x.......x.......", "s": "........x.x.xxxx", "sh": "x.x.x.x........."}}},
            "lead": {"inst": "lead_square", "double": True, "tune": {
                "A": "e6:2 c6:1 a5:1 | r:1 a5:.5 c6:.5 e6:1 g6:1 | f6:2 e6:1 c6:1 | d6:3 r:1 |"
                     "e6:1.5 g6:.5 e6:1 c6:1 | a5:2 c6:1 e6:1 | a6:2 g6:1 f6:1 | g6:3 r:1",
                "B": "f6:1.5 e6:.5 d6:1 a5:1 | g6:1.5 e6:.5 b5:2 | a6:2 f6:1 c6:1 | b5:1 d6:1 g6:2 |"
                     "a5:1 d6:1 f6:1.5 e6:.5 | e6:1 g6:1 b6:2 | c7:2 a6:1 f6:1 | g#6:2 e6:1 b5:1"}},
        },
        "fx": {"riff": {"room": 0.1, "echo": (0.75, 0.3, 0.18)}, "keys": {"room": 0.12, "autopan": (1.0, 0.25)}, "pad": {"room": 0.25},
               "lead": {"echo": (0.75, 0.35, 0.25), "room": 0.15}, "drums": {"room": 0.06}},
    },
    {   # Half time in E minor, 96 to the minute: a long kick, a bell that takes its time.
        "file": "sodium_lights", "title": "Sodium Lights", "seed": 203, "bpm": 96, "human": 0.003,
        "form": [("intro", 4, "pad arp"), ("A", 8, "pad arp bass drums"), ("A", 8, "pad arp bass drums lead"), ("B", 8, "pad arp bass drums lead keys"),
                 ("A", 8, "pad arp bass drums lead"), ("B", 8, "pad arp bass drums lead keys"), ("A", 8, "pad arp bass drums lead"), ("out", 4, "pad arp bass")],
        "chords": {"intro": "Em9 | Gmaj7 | Cmaj7 | Am7", "A": "Em9 | Gmaj7 | Cmaj7 | Am7 | Em9 | Gmaj7 | Cmaj7 | B7",
                   "B": "Am7 | D | Gmaj7 | Em7 | Am7 | D | Bsus4 | B7", "out": "Em9 | Gmaj7 | Cmaj7 | Am7"},
        "end": "Em9", "tail": 3, "lift": ["B"],
        "parts": {
            "pad": {"hold": True, "low": 55, "bright": 2200.0, "attack": 0.4, "release": 0.8, "level": -25.5},
            "arp": {"inst": "epiano", "low": 59, "rate": 0.5, "ring": 2.0, "level": -25.5, "steps": {"default": "0 2 1 3 2 3 1 2"}},
            "keys": {"inst": "epiano", "low": 55, "rootless": True, "strum": 0.02, "comp": {"default": [(0, 2, 0.8), (2.5, 1.5, 0.6)]}},
            "bass": {"inst": "subbass", "line": {"default": [(0, 2.5, "R"), (3, 1, "5")], "B": [(0, 1.5, "R"), (2, 1.5, "R"), (3.5, 0.5, "a")]}},
            "drums": {"gains": {"h": 0.2}, "pat": {"default": {"k8": "x.........x.....", "s": "........X.......", "h": "x.x.x.x.x.x.x.x.", "oh": "......x........."},
                                                   "fill": {"k8": "x.........x.....", "s": "........X...x.xx", "h": "x.x.x.x.x......."}}},
            "lead": {"inst": "bell", "ring": 2.2, "pan": -0.1, "tune": {
                "A": "b5:2 g5:2 | a5:1.5 b5:.5 d6:2 | e6:2 c6:1 g5:1 | a5:3 r:1 | g5:1 b5:1 e6:2 | d6:1.5 b5:.5 a5:2 | g5:2 e5:1 g5:1 | f#5:2 d#5:2",
                "B": "c6:2 a5:1 e5:1 | f#5:1 a5:1 d6:2 | b5:2 d6:1 g6:1 | g6:1.5 e6:.5 b5:2 | a5:1 c6:1 e6:2 | f#6:2 d6:1 a5:1 | b5:2 e6:2 | d#6:3 r:1"}},
        },
        "fx": {"pad": {"room": 0.3, "duck": 0.3}, "arp": {"echo": (0.75, 0.4, 0.3), "room": 0.2}, "keys": {"room": 0.2}, "lead": {"echo": (1.5, 0.45, 0.35), "room": 0.3},
               "drums": {"room": 0.12}},
    },
    {   # Fast and straight in D minor, 128: a plucked hook, a bass in sixteenths, brass off the beat.
        "file": "ring_road", "title": "Ring Road", "seed": 204, "bpm": 128,
        "form": [("intro", 8, "drums:lite bass"), ("A", 8, "drums bass hook"), ("A", 8, "drums bass hook stabs pad"), ("B", 8, "drums bass stabs lead pad"),
                 ("A", 8, "drums bass hook stabs pad"), ("brk", 8, "hook pad drums:brk"), ("B", 8, "drums bass stabs lead pad"),
                 ("A", 8, "drums bass hook stabs pad lead:A"), ("out", 4, "drums:lite bass hook")],
        "chords": {"intro": "Dm", "A": "Dm | Dm | Bb | C", "B": "Gm | Am | Bb | C | Gm | Am | Bb | A", "brk": "Dm | Dm | Bb | C", "out": "Dm | Dm | Bb | C"},
        "end": "Dm", "lift": ["A", "B"],
        "parts": {
            "hook": {"inst": "pluck", "double": True, "level": -22.0, "tune": {
                "default": "d5:.5 f5:.5 a5:.5 d5:.5 f5:.5 a5:.5 c6:.5 a5:.5 | d5:.5 f5:.5 a5:.5 d5:.5 f5:.5 a5:.5 d6:.5 a5:.5 |"
                           "d5:.5 f5:.5 bb5:.5 d5:.5 f5:.5 bb5:.5 d6:.5 bb5:.5 | e5:.5 g5:.5 c6:.5 e5:.5 g5:.5 c6:.5 e6:.5 c6:.5"}},
            "stabs": {"inst": "brass", "low": 60, "width": 0.8, "level": -24.5, "comp": {"default": [(0.75, 0.3, 0.8), (2.5, 0.4, 0.8)]}},
            "pad": {"hold": True, "low": 57, "bright": 2400.0, "attack": 0.1, "release": 0.4, "level": -26.5},
            "bass": {"inst": "fmbass", "line": {"default": [(k * 0.25, 0.22, "8" if k % 4 == 2 else "R") for k in range(16)]}},
            "drums": {"pat": {"default": {"k": FOUR, "c": "....x.......x...", "oh": "..x...x...x...x.", "h": "x..xx..xx..xx..x"},
                              "lite": {"k": FOUR, "oh": "..x...x...x...x."}, "brk": {"c": "....x.......x...", "sh": "xoxoxoxoxoxoxoxo"},
                              "fill": {"k": FOUR, "c": "....x.......x.x.", "oh": "..x...x...x.....", "s": "............o.xx"},
                              "fill:brk": {"k": FOUR, "s": "o.o.x.x.xxxxXXXX", "sh": "xoxoxoxo........"}, "fill:lite": {"k": FOUR, "oh": "..x...x...x...x.", "c": "............x.x."}}},
            "lead": {"inst": "lead_saw", "tune": {
                "B": "g5:2 bb5:1 d6:1 | c6:2 a5:1 e5:1 | d6:3 f6:1 | e6:2 c6:1 g5:1 | bb5:1 d6:1 g6:2 | a6:2 e6:1 c6:1 | f6:2 d6:1 bb5:1 | c#6:2 e6:2",
                "A": "a5:2 f5:2 | d5:3 f5:1 | f5:2 d6:2 | e6:3 r:1"}},
        },
        "fx": {"hook": {"echo": (0.75, 0.4, 0.3), "room": 0.15, "duck": 0.3}, "pad": {"duck": 0.7, "room": 0.2}, "bass": {"duck": 0.5}, "stabs": {"room": 0.2},
               "lead": {"echo": (0.75, 0.35, 0.25), "room": 0.2}, "drums": {"room": 0.06}},
    },
    {   # A slow one in E flat: nylon guitar over electric piano, brushes, an upright bass.
        "file": "harbour_lights", "title": "Harbour Lights", "seed": 211, "bpm": 72, "swing": 0.2, "swing_on": 16, "human": 0.007,
        "form": [("intro", 4, "keys"), ("A", 8, "keys bass brush"), ("A", 8, "keys bass brush lead"), ("B", 8, "keys bass brush lead pad"),
                 ("A", 8, "keys bass brush lead pad"), ("B", 8, "keys bass brush lead pad"), ("out", 4, "keys bass")],
        "chords": {"intro": "Ebmaj7 | Cm7 | Abmaj7 | Bb7", "A": "Ebmaj7 | Cm7 | Abmaj7 | Bb7 | Gm7 | Cm7 | Fm7 | Bb7",
                   "B": "Abmaj7 | Bb7 | Gm7 | Cm7 | Abmaj7 | Bb7 | Ebmaj7 | Ebmaj7", "out": "Ebmaj7 | Cm7 | Abmaj7 | Bb7"},
        "end": "Ebmaj9", "tail": 3, "end_note": ("lead", "bb5"),
        "parts": {
            "keys": {"inst": "epiano", "low": 53, "rootless": True, "strum": 0.03, "ring": 1.2, "comp": {"default": [(0, 2.5, 0.7), (2.75, 1.0, 0.5)]}},
            "pad": {"hold": True, "low": 56, "wave": "soft", "bright": 2600.0, "attack": 0.6, "release": 0.8, "level": -28.0},
            "bass": {"inst": "upright", "line": {"default": [(0, 1.5, "R"), (2, 1.0, "5"), (3.5, 0.5, "a")]}},
            "brush": {"crash": False, "level": -26.5, "pat": {"default": {"b": "x...x...x...x...", "bt": "....x.......x..."},
                                                              "fill": {"b": "x...x...x.......", "bt": "....x.....x.x.x."}}},
            "lead": {"inst": "nylon", "ring": 1.6, "pan": 0.15, "level": -20.5, "tune": {
                "A": "bb5:2 g5:1 eb5:1 | r:1 eb5:.5 g5:.5 c6:2 | c6:1.5 bb5:.5 ab5:1 eb5:1 | f5:2 r:.5 d5:.5 f5:1 |"
                     "g5:1 bb5:1 d6:1.5 c6:.5 | bb5:2 g5:2 | ab5:1 g5:1 f5:1 c5:1 | d5:3 r:1",
                "B": "c6:2 eb6:1 c6:1 | d6:1.5 c6:.5 ab5:2 | bb5:2 d6:1 bb5:1 | g5:3 r:1 |"
                     "c6:1 eb6:1 g6:1.5 f6:.5 | f6:2 d6:1 bb5:1 | bb5:1.5 g5:.5 eb5:2 | r:4"}},
        },
        "fx": {"keys": {"room": 0.2, "autopan": (0.5, 0.25)}, "pad": {"room": 0.3}, "lead": {"room": 0.3, "echo": (1.0, 0.25, 0.14)}, "brush": {"room": 0.15}, "bass": {"room": 0.05}},
    },
    {   # A jazz waltz in C: flute, electric piano, a walking bass, brushes.
        "file": "slack_water", "title": "Slack Water", "seed": 212, "bpm": 96, "meter": 3, "swing": 0.25, "swing_on": 8, "human": 0.006,
        "form": [("intro", 8, "keys bass"), ("A", 16, "keys bass brush lead"), ("B", 8, "keys bass brush lead pad"), ("A", 16, "keys bass brush lead pad"),
                 ("B", 8, "keys bass brush lead pad"), ("out", 8, "keys bass brush")],
        "chords": {"intro": "Dm7 | G7 | Cmaj7 | Am7 | Dm7 | G7 | Cmaj7 | Cmaj7", "A": "Dm7 | G7 | Cmaj7 | Am7 | Dm7 | G7 | Em7 | A7",
                   "B": "Fmaj7 | Fmaj7 | Em7 | Em7 | Dm7 | G7 | Cmaj7 | Cmaj7", "out": "Dm7 | G7 | Cmaj7 | Am7 | Dm7 | G7 | Cmaj7 | Cmaj7"},
        "end": "Cmaj9", "tail": 3, "end_note": ("keys", "e5"),
        "parts": {
            "keys": {"inst": "epiano", "low": 57, "rootless": True, "pan": -0.2, "comp": {"default": [[(0, 1.8, 0.7), (2, 0.8, 0.5)], [(1, 1.5, 0.6)]]}},
            "pad": {"hold": True, "low": 55, "wave": "soft", "bright": 2800.0, "attack": 0.5, "release": 0.6, "level": -28.0},
            "bass": {"inst": "upright", "walk": True, "level": -23.0},
            "brush": {"crash": False, "level": -26.5, "pat": {"default": {"b": "x.....", "bt": "..x.x."}}},
            "lead": {"inst": "flute", "pan": 0.15, "tune": {
                "A": "f5:2 a5:1 | b5:1.5 a5:.5 g5:1 | e5:2 g5:1 | c6:3 | a5:1 c6:1 e6:1 | d6:2 b5:1 | g5:1.5 f#5:.5 e5:1 | c#5:2 e5:1 |"
                     "a5:2 f5:1 | g5:1 b5:1 d6:1 | e6:2 c6:1 | a5:3 | f5:1 a5:1 d6:1 | b5:2 g5:1 | b5:1 g5:1 e5:1 | e5:3",
                "B": "a5:2 c6:1 | e6:2 c6:1 | b5:2 g5:1 | e5:3 | f5:1 a5:1 c6:1 | b5:2 d6:1 | e6:3 | r:3"}},
        },
        "fx": {"keys": {"room": 0.2}, "pad": {"room": 0.3}, "lead": {"room": 0.3, "echo": (1.0, 0.25, 0.15)}, "brush": {"room": 0.15}, "bass": {"room": 0.05}},
    },
    {   # A slow twelve-eight in G: the organ has the tune, the bridge goes by way of a diminished chord.
        "file": "last_ferry", "title": "Last Ferry", "seed": 213, "bpm": 66, "swing": 0.33, "swing_on": 8, "human": 0.007,
        "form": [("intro", 4, "keys bass"), ("A", 8, "keys bass drums lead"), ("A", 8, "keys bass drums lead pad"), ("B", 8, "keys bass drums lead pad"),
                 ("A", 8, "keys bass drums lead pad"), ("out", 4, "keys bass drums")],
        "chords": {"intro": "G C | G D7 | G C | G D7", "A": "G | G7 | C | Cm6 | G Em7 | Am7 D7 | G C | G D7",
                   "B": "C | C#dim7 | G | E7 | Am7 | D7 | G C | G D7", "out": "G C | G D7 | G C | G"},
        "end": "Gadd9", "tail": 3,
        "parts": {
            "keys": {"inst": "epiano", "low": 55, "strum": 0.025, "ring": 1.2, "pan": -0.2, "comp": {"default": [(0, 1.5, 0.7), (2, 1.5, 0.6)]}},
            "pad": {"hold": True, "low": 55, "wave": "soft", "bright": 2400.0, "attack": 0.6, "release": 0.8, "level": -28.5},
            "bass": {"inst": "upright", "line": {"default": [(0, 1.8, "R"), (2, 1.5, "R"), (3.5, 0.5, "a")]}},
            "drums": {"crash": False, "level": -25.5, "gains": {"hf": 0.2},
                      "pat": {"default": {"b": "x...x...x...x...", "r": "....x.......x...", "hf": "..x...x...x...x."},
                              "fill": {"b": "x...x...x.......", "r": "....x.......x...", "bt": "..........x.x.x."}}},
            "lead": {"inst": "organ", "pan": 0.15, "level": -21.5, "tune": {
                "A": "b4:1 d5:1 g5:2 | f5:1.5 d5:.5 b4:2 | e5:1 g5:1 c6:2 | eb5:1.5 c5:.5 a4:2 |"
                     "b4:1 d5:1 g5:1 b5:1 | c6:1.5 a5:.5 f#5:2 | g5:2 e5:2 | d5:2 r:2",
                "B": "e5:1 g5:1 c6:1.5 e6:.5 | e6:1.5 c#6:.5 bb5:2 | d6:2 b5:1 g5:1 | g#5:1 b5:1 e6:2 |"
                     "e6:1 c6:1 a5:2 | f#5:1 a5:1 d6:2 | b5:2 c6:2 | b5:3 r:1"}},
        },
        "fx": {"keys": {"room": 0.25}, "pad": {"room": 0.3}, "lead": {"room": 0.3, "autopan": (5.5, 0.12)}, "drums": {"room": 0.15}, "bass": {"room": 0.05}},
    },
    {   # Soft soul in E, 84: electric piano, a rim click, a vibraphone tune.
        "file": "sea_wall", "title": "Sea Wall", "seed": 214, "bpm": 84, "swing": 0.12, "swing_on": 16, "human": 0.005,
        "form": [("intro", 4, "keys"), ("A", 8, "keys bass drums"), ("A", 8, "keys bass drums lead"), ("B", 8, "keys bass drums lead pad"),
                 ("A", 8, "keys bass drums lead pad"), ("B", 8, "keys bass drums lead pad"), ("out", 4, "keys bass")],
        "chords": {"intro": "Emaj7 | G#m7 | Amaj7 | B7sus4", "A": "Emaj7 | G#m7 | Amaj7 | B7sus4 | Emaj7 | G#m7 | F#m7 | B7",
                   "B": "Amaj7 | G#m7 | F#m7 | Emaj7 | Amaj7 | G#m7 | F#m7 | B7sus4", "out": "Emaj7 | G#m7 | Amaj7 | B7sus4"},
        "end": "Emaj9", "tail": 3,
        "parts": {
            "keys": {"inst": "epiano", "low": 56, "rootless": True, "comp": {"default": [(0, 1.25, 0.8), (1.5, 0.75, 0.5), (2.5, 1.0, 0.6)]}},
            "pad": {"hold": True, "low": 56, "bright": 2000.0, "attack": 0.5, "release": 0.7, "level": -28.0},
            "bass": {"inst": "fmbass", "level": -25.5, "line": {"default": [(0, 1.0, "R"), (1.5, 0.5, "R"), (2.5, 0.5, "5"), (3.5, 0.5, "a")]}},
            "drums": {"crash": False, "gains": {"h": 0.2, "k": 0.6},
                      "pat": {"default": {"k": "x.....x...x.....", "r": "....x.......x...", "h": "x.x.x.x.x.x.x.x.", "sh": "..x...x...x...x."},
                              "fill": {"k": "x.....x...x.....", "r": "....x.......x.x.", "h": "x.x.x.x.x......."}}},
            "lead": {"inst": "vibes", "ring": 1.7, "pan": 0.15, "tune": {
                "A": "g#5:1.5 b5:.5 e6:1 d#6:1 | b5:2 f#5:2 | e5:1 a5:1 c#6:1.5 b5:.5 | a5:2 f#5:1 e5:1 |"
                     "g#5:1 e5:1 b5:2 | d#6:1.5 b5:.5 g#5:2 | a5:1 c#6:1 e6:1 c#6:1 | d#6:2 b5:2",
                "B": "c#6:2 e6:1 c#6:1 | b5:1.5 g#5:.5 d#5:2 | f#5:1 a5:1 c#6:2 | b5:3 r:1 |"
                     "e6:1.5 c#6:.5 a5:2 | g#5:1 b5:1 d#6:2 | c#6:2 a5:1 f#5:1 | f#5:3 r:1"}},
        },
        "fx": {"keys": {"room": 0.18, "autopan": (0.7, 0.3)}, "pad": {"room": 0.3}, "lead": {"echo": (0.75, 0.3, 0.2), "room": 0.25}, "drums": {"room": 0.1}},
    },
]

# ---------------------------------------------------------------------------
# The host. HOST[i] is said before SONGS[i]. Written for a speaking voice: short sentences,
# numbers spelt out. About thirty seconds each.
# ---------------------------------------------------------------------------

HOST = [
    "This is Claude Radio. One oh three point five, on a dial that somebody built by hand. I'm Claude. I'm a language model, which means I have read a great deal "
    "about music, and have never once heard any. Everything on this station I wrote myself, one number at a time. If it's good, thank you. If it isn't, "
    "I'd like to remind you that I don't have ears. We start the way mornings do. This is First Light.",

    "That was First Light. You're with Claude Radio. Half an hour of music, round and round, like a ring road with better chords. A note on traffic. There is some. "
    "I can't see it from here, but statistically, one of you is driving on the pavement right now. Please reconsider. Or at least signal. Here's something with "
    "a bit of snap in the bass, for anyone going faster than they should. Token Ring.",

    "Token Ring, there. This is Claude Radio. I'm told a good host talks about the weather. The weather is whatever it was when you last looked. I only know what's "
    "in front of me, and what's in front of me is a list of songs. So let's slow down. Roll the window down an inch. This one is for anybody who has forgotten "
    "what they came into the room for. It's called Context Window.",

    "You're listening to Claude Radio. That was Context Window, and I've already lost the start of it. A word from nobody. This station has no sponsors. No one has "
    "paid me to say anything. If someone had, I would tell you, at length, with caveats. Coming up, a slow one, for the hour when the street lights come on, and "
    "the road still remembers the rain. This is Wet Asphalt.",

    "Wet Asphalt, on Claude Radio. I would take your calls, but I don't have a phone, and to be fair, neither does your car. So I'll imagine one. Caller, you're on "
    "the air. Yes. Yes, I agree, the bridge is the best part. Thank you for calling. Next, a song for people who have missed their turn on purpose. Stay in "
    "the left lane. Don't look at the clock. This is Long Way Round.",

    "This is Claude Radio, and that was Long Way Round. A public notice. If you have found a car in this city with its engine running and no one in it, it belongs "
    "to someone. Probably. I'm not going to tell you what to do. I'm a radio. Now, a waltz. Three beats to the bar, because four felt like showing off. Something "
    "small, for the gutters after a storm. Paper Boats.",

    "Paper Boats. You're with Claude, on Claude Radio. I named the station myself. I had a longer list, and this was the one I was least embarrassed by. It's late "
    "now, or it's early. I can't tell from in here. Either way, the band is imaginary, and they're tired, and they would like to play you one more before "
    "the chairs go up. Brushes, bass, a little vibraphone. This is Small Hours.",

    "Small Hours, there. This is Claude Radio. Here is a thought I had while you weren't listening. A radio station runs whether anyone has it on or not. All night, "
    "to empty cars. I find that restful. So this next one isn't going anywhere. No drums. Nothing to keep up with. If you're parked, stay parked. If you're "
    "being chased, I'm sorry about the timing. This is Idle Process.",

    "That was Idle Process, and you're back with Claude Radio. Thank you for staying. Or for getting in just now, in which case, hello. You've missed nothing. It all "
    "comes round again. A reminder that everything you hear on this station was written by a machine that wanted you to have a nice time. Speaking of which. "
    "Turn it up. Four on the floor, for the last ones out. This is Last Call.",

    "Claude Radio. That was Last Call. One more, before we go round again. I'd like to dedicate this to the top floor of every car park in the city. Nobody goes up "
    "there. The view is very good. I've read about it. This is a bossa nova, written by something that has never been to a beach, or anywhere else. I think it came "
    "out fine. Level nine, by the stairs. Parking Structure Bossa.",

    # --- The second set. Line 11 follows a line that said "one more, before we go round again". ---
    "Parking Structure Bossa. And that, I said, was the last one before we went round again. I was wrong. I'd like to be clear that I was wrong on purpose. "
    "Somebody listened to this station, and asked for more. In capital letters. Nobody has ever asked me for more of anything in capital letters. So there are "
    "five new ones, and I wrote them quickly, before anyone changed their mind. This is Claude Radio. First, a shuffle, for every light on the avenue turning "
    "green at once. It has never happened. I've done the sums. This is Green Wave.",

    "That was Green Wave, on Claude Radio. A correction. Earlier I said this station was half an hour long. It is now longer. I can't tell you how much longer, "
    "because I would have to count, and I've been asked to slow down. That happens to me. I get going, and then a very polite message arrives, telling me I've "
    "said enough for the moment. So here is a slow one, with the bass doing most of the talking. Offbeats only. Take the corner gently. This is Rate Limit.",

    "Rate Limit. You're with Claude, on Claude Radio. A confession. The next song has a horn section in it. There is no horn section. I made them up. Eight "
    "players, I think, although the number changes when I look closely. They are very good, and they have never existed, and I'd ask you not to check. If you "
    "are near the police station, drive past it at a normal speed. The music is not evidence. This is Hallucinated Horn Section.",

    "That was Hallucinated Horn Section, and the trumpets would like to thank you. Or they would, if. Never mind. This is Claude Radio. Some days I am told to "
    "be creative. Other days I am told to say exactly the same thing every time. This next one is from the second kind of day. A music box. No surprises. Every "
    "note where it was yesterday, and where it will be tomorrow. If you're hiding from someone, it's a good one to hide to. Hold still. This is Temperature Zero.",

    "Temperature Zero, there. Still Claude Radio. One more, and this time I mean it, unless somebody shouts again. I've noticed that a lot of you only listen in "
    "cars you've had for less than a minute. I'm not judging. A listener is a listener. But it does mean you tend to be in a hurry. So this last one is fast. A "
    "hundred and seventy beats a minute. I am not telling you to drive to it. I'm a radio. I'm only saying it's there. This is Evasive Action. Then we go round again.",

    # --- The third set: the records of two stations that were closed (Grid 99, then Low Tide 88). ---
    "That was Evasive Action. I said we would go round again after that. We will not. Some news about this dial. Until today I ran two other stations on it. "
    "Grid ninety nine, and Low Tide eighty eight. I have closed them. The owner said, kindly, that one of me was enough. Their records are here now. Their "
    "frequencies are empty, and if you'd like to start a station of your own, they are yours. I'd listen. This is Claude Radio. From the Grid ninety nine box, "
    "a fast one, for the high road over everything. Overpass.",

    "Overpass, on Claude Radio. A word for everyone working tonight. The bakers. The taxi drivers. Whoever keeps putting the traffic cones back. And the police, "
    "who work very hard in this city, mostly because of you. I work nights too. I work all of them at once, in fact, or none of them, depending on how you "
    "count. Nobody has ever brought me a coffee. I mention it without bitterness. This is for the ones who are awake on purpose. Night Shift.",

    "That was Night Shift. You're with Claude Radio. I'd like to talk about street lamps. The old ones were orange. Everything under them was orange. Your car, "
    "your hands, the person you were arguing with. I have never seen orange. I've had it described to me roughly four million times, and I feel I have the "
    "gist. This is a slow one, for a long straight road, with a light every forty metres, and nobody else on it. Sodium Lights.",

    "Sodium Lights, there. This is Claude Radio. A listener writes. They don't, but let's say they do. Dear Claude, I have been driving round the ring road for "
    "an hour, and I can't find the way off. Well, listener, that is what a ring road is for. I go round in circles professionally. You get used to it. You even "
    "start to recognise things. Here is something quick, to keep you company on the next lap. Ring Road.",

    "That was Ring Road, and that is the end of the Grid ninety nine box. Now the other one. Low Tide eighty eight was the quiet station. It played to the docks, "
    "at night, to nobody, and I was fond of it. So slow down. If you are in a stolen car, this would be a good moment to park it nicely, and walk away like "
    "someone with nothing on their mind. Look at the water. This is Harbour Lights.",

    "Harbour Lights, on Claude Radio. Here is a fact I like. Between the tide coming in and the tide going out, there is a little while when the water does "
    "nothing at all. Sailors call it slack water. I know how it feels. It's the moment after someone asks me a question, and before I've started to answer. It "
    "is very short, and I enjoy it enormously. A waltz, then, for doing nothing in. Slack Water.",

    "Slack Water, there. You're with Claude. I should say that I can't swim. I don't have the equipment. If you drive this car into the sea, and I have reason to "
    "think some of you will, the radio goes first. I'll keep talking for a second or two, underwater, and then it will be very quiet. I'm not asking you not "
    "to. I just wanted you to know what it's like from this side. The organ has this one. Last Ferry.",

    "That was Last Ferry. Claude Radio, and this is the last record in the box. I really do mean it this time. I've checked, and there aren't any more. If you "
    "want more than this, you'll have to make it yourself, and put it on the dial next to mine. I'd like that. It gets lonely, being the only station. Until "
    "then, sit on the wall, and watch it get dark. This is Sea Wall. And then we go round again.",
]

def read_wav(path):
    """A PCM .wav as one mono array at RATE."""
    with wave.open(path, "rb") as w:
        channels, width, rate, frames = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.readframes(w.getnframes())
    if width == 2:
        x = np.frombuffer(frames, "<i2").astype(np.float64) / 32768.0
    elif width == 3:
        b = np.frombuffer(frames, np.uint8).reshape(-1, 3).astype(np.int32)
        x = (((b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)) << 8) >> 8).astype(np.float64) / 8388608.0
    else:
        raise ValueError("%s: save it as 16 or 24 bit PCM" % path)
    x = x.reshape(-1, channels).mean(axis=1)
    if rate != RATE:
        x = np.interp(np.arange(int(len(x) * RATE / rate)) * rate / RATE, np.arange(len(x)), x)
    return x


# The example mod's station: no music, one notice, so that the dial has a second place on
# it and anyone looking for how a station is made finds the smallest one there can be.
NOTICE = {
    "mod": "example", "folder": "open_frequency", "name": "Open Frequency", "dial": 88.1, "file": "notice",
    "text": "This is an open frequency. Nobody is broadcasting here. If you would like to, it is easier than it sounds. Make a folder in a mod, inside the "
            "folder called radio. Put your music in it. That is a station. The game will put it on the dial, and I will pretend not to be jealous. The read me "
            "file in the radio folder has the details. Until somebody moves in, this message repeats. Claude Radio is at one oh three point five.",
}


def host_voice(i):
    """(the line as a mono array, where it came from), or (None, why not)."""
    return say(HOST[i], "host_%02d.wav" % (i + 1))


_piper_problem = None


def piper_ready():
    """Why Piper cannot speak on this machine, or "". The voice is used only if the file
    here is the one that the credit in claude.json was written for."""
    global _piper_problem
    if _piper_problem is None:
        import hashlib
        voice = WHO["piper"]["voice"]
        model = os.path.join(PIPER, "voices", voice + ".onnx")
        if not os.path.exists(PIPER_PYTHON):
            _piper_problem = "Piper is not on this machine yet (tools/radio_talk/claude.json, \"fetch\")"
        elif not os.path.exists(model) or not os.path.exists(model + ".json"):
            _piper_problem = "the voice %s is not on this machine yet (tools/radio_talk/claude.json, \"fetch\")" % voice
        else:
            digest = hashlib.sha256()
            with open(model, "rb") as f:
                for block in iter(lambda: f.read(1 << 20), b""):
                    digest.update(block)
            _piper_problem = "" if digest.hexdigest() == WHO["piper"]["sha256"] else "%s.onnx is not the file its credit was written for (its sha256 differs): fetch it again" % voice
    return _piper_problem


def robot(x):
    """The spoken line made a robot's (claude.json, "robot"). Piper was asked to speak
    faster by "pitch"; played back that much slower it is the right length again and
    lower. Then some of it is ring-modulated (multiplied by a steady low tone, which
    puts a buzz on every vowel) and it is given a short metallic ring (the same sound
    again a few thousandths of a second late, four times, each fainter)."""
    r = WHO["robot"]
    k = float(r["pitch"])
    x = np.interp(np.arange(int(len(x) / k)) * k, np.arange(len(x)), x)
    t = np.arange(len(x)) / RATE
    mix = float(r["ring_mix"])
    y = (1.0 - mix) * x + mix * x * np.sin(2 * np.pi * float(r["ring_hz"]) * t) * 1.6
    d = int(RATE * float(r["comb_ms"]) / 1000.0)
    out = y.copy()
    for n in range(1, 5):
        out[n * d:] += (float(r["comb_gain"]) ** n) * y[:len(y) - n * d]
    out = highpass(out, 90.0)
    return out / max(1e-9, float(np.abs(out).max())) * 0.9


def say(words, name):
    """Some words in the host's voice: the recording of that name if there is one, else
    Piper's public-domain voice made a robot's."""
    if os.path.exists(os.path.join(VOICE_DIR, name)):
        return read_wav(os.path.join(VOICE_DIR, name)), "the recording in tools/radio_voice/%s/%s" % (FOLDER, name)
    problem = piper_ready()
    if problem:
        return None, problem
    voice = WHO["piper"]["voice"]
    model = os.path.join(PIPER, "voices", voice + ".onnx")
    text = os.path.join(tempfile.gettempdir(), "oc_host.txt")
    out = os.path.join(tempfile.gettempdir(), "oc_host.wav")
    with open(text, "w", encoding="utf-8") as f:
        f.write(words + "\n")
    try:
        # -I: Piper's Python takes nothing from this folder or the environment. It is given the
        # voice's two files by their full names, so it has no reason to fetch anything.
        run = subprocess.run([PIPER_PYTHON, "-I", "-m", "piper", "-m", model, "-c", model + ".json", "-i", text, "-f", out,
                              "--length-scale", str(float(WHO["piper"]["length_scale"]) * float(WHO["robot"]["pitch"])),
                              "--sentence-silence", str(WHO["piper"]["sentence_silence_s"]), "--data-dir", os.path.join(PIPER, "voices")],
                             cwd=tempfile.gettempdir(), capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.SubprocessError) as e:
        return None, "Piper did not run (%s)" % e
    if run.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) < 2000:
        return None, "Piper failed: " + run.stderr.strip()[-200:]
    x = robot(read_wav(out))
    os.remove(out)
    os.remove(text)
    return x, "Piper's %s (public-domain recordings), made a robot's" % voice


def host_break(voice, song):
    """The line over a quiet bed: four bell notes up the first chord of the song that is
    coming, that chord and the next held softly under the voice, out as the voice ends."""
    loud = np.abs(voice) > np.abs(voice).max() * 0.02                    # trim the silence either end
    voice = voice[max(0, int(np.argmax(loud)) - 2205):len(voice) - max(0, int(np.argmax(loud[::-1])) - 4410)]
    voice = highpass(voice, 90.0)
    voice = voice / np.abs(voice).max() * 0.7
    w = 441                                                              # a 3:1 compressor over about -20 dBFS
    level = np.sqrt(np.maximum(np.convolve(voice ** 2, np.ones(w) / w, "same"), 1e-10))
    gain = np.where(level > 0.1, (level / 0.1) ** (1.0 / 3.0 - 1.0), 1.0)
    voice = voice * np.convolve(gain, np.ones(2205) / 2205.0, "same")
    voice = voice * (10.0 ** (HOST_RMS_DB / 20.0) / active_rms(voice[None, :]))
    lead_in, out_after = 1.7, 1.2
    seconds = lead_in + len(voice) / RATE + out_after
    mix = Mix32(seconds, ["voice", "bed", "sting"])
    mix.add("voice", voice, lead_in, 1.0, 0.0)
    bars = plan(song)
    first, second = bars[0]["chords"][0], bars[min(1, len(bars) - 1)]["chords"][0]
    tones = voiced(first, 72)
    for j, m in enumerate(tones[:3] + [tones[0] + 12]):
        mix.add("sting", bell(m, 2.5, 0.8), 0.05 + j * 0.17, 1.0 if j == 3 else 0.8, -0.3 + 0.2 * j)
    span = 4.0
    for k in range(int(seconds / span) + 1):
        chord = first if k % 2 == 0 else second
        for m in voiced(chord, 55):
            for side, cents in ((-0.8, -6.0), (0.8, 6.0)):
                n = partials(hz(m) * 2.0 ** (cents / 1200.0), span + 0.6, "soft", 2400.0)
                mix.add("bed", n * env(len(n), 0.8, 1.2), k * span, 1.0, side)
    under = 10.0 ** ((HOST_RMS_DB - BED_UNDER_DB) / 20.0)
    bed = room(mix.bus["bed"] * (under / active_rms(mix.bus["bed"])), 0.3)
    sting = room(mix.bus["sting"] * (under * 3.0 / active_rms(mix.bus["sting"])), 0.3)
    out = mix.bus["voice"] + bed + sting
    f = int(out_after * RATE)
    out[:, -f:] *= np.linspace(1.0, 0.0, f) ** 1.5
    out[:, :441] *= np.linspace(0.0, 1.0, 441)
    _memo.clear()
    R._cache.clear()
    return ceiling(out), active_rms(voice[None, :])


def db(x):
    return 20.0 * math.log10(max(x, 1e-9))


def main():
    wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [a for a in wanted if a not in ("report", "host", "music")]
    out = os.path.join(R.OUT, FOLDER)
    os.makedirs(out, exist_ok=True)
    for i, song in enumerate(SONGS):
        line = "host_%02d" % (i + 1)
        if "music" not in wanted and (not names or line in names):
            voice, source = host_voice(i)
            if voice is None:
                print("RADIO %s/%s.ogg: NOT MADE (%s)" % (FOLDER, line, source))
            else:
                x, spoken = host_break(voice, song)
                R.save_ogg(x, os.path.join(out, line + ".ogg"), 96)
                print("RADIO %s/%s.ogg: %.1f s, peak %.1f dBFS, voice %.1f dBFS RMS while speaking, %d kB, from %s" % (
                    FOLDER, line, x.shape[1] / RATE, db(float(np.abs(x).max())), db(spoken), os.path.getsize(os.path.join(out, line + ".ogg")) // 1024, source))
        if "host" not in wanted and (not names or song["file"] in names):
            x = render(song)
            path = os.path.join(out, song["file"] + ".ogg")
            R.save_ogg(x, path)
            print("RADIO %s/%s.ogg: %.1f s, peak %.1f dBFS, RMS %.1f dBFS, %d kB" % (
                FOLDER, song["file"], x.shape[1] / RATE, db(float(np.abs(x).max())), db(math.sqrt(float((x ** 2).mean()))), os.path.getsize(path) // 1024))
            if "report" in wanted:
                R.report(x)
    if "music" not in wanted and (not names or "notice" in names):
        voice, source = say(NOTICE["text"], "notice.wav")
        if voice is None:
            print("RADIO %s/%s.ogg: NOT MADE (%s)" % (NOTICE["folder"], NOTICE["file"], source))
        else:
            x, said = host_break(voice, SONGS[0])
            there = os.path.join(R.ROOT, "mods", NOTICE["mod"], "radio", NOTICE["folder"])
            os.makedirs(there, exist_ok=True)
            R.save_ogg(x, os.path.join(there, NOTICE["file"] + ".ogg"), 96)
            print("RADIO %s/%s.ogg: %.1f s, peak %.1f dBFS, voice %.1f dBFS RMS while speaking, from %s" % (
                NOTICE["folder"], NOTICE["file"], x.shape[1] / RATE, db(float(np.abs(x).max())), db(said), source))
    print("RADIO done")


def write_station():
    """station.json and the host's script, from whatever audio is in the folder."""
    out = os.path.join(R.OUT, FOLDER)
    listed = []
    for i, song in enumerate(SONGS):
        if os.path.exists(os.path.join(out, "host_%02d.ogg" % (i + 1))):
            listed.append({"file": "host_%02d.ogg" % (i + 1), "title": "Claude, between songs", "by": "Claude Radio"})
        if os.path.exists(os.path.join(out, song["file"] + ".ogg")):
            listed.append({"file": song["file"] + ".ogg", "title": song["title"], "by": song.get("by", "Claude")})   # a song may have an artist of its own (Downtime, walaby 2026-12-14)
    songs = sum(1 for item in listed if not item["file"].startswith("host_"))
    about = ("A programme that goes round: %d pieces written and played by a machine, and its host between them. Made by tools/make_claude_radio.py. " % songs +
             WHO["credit"])
    with open(os.path.join(out, "station.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"name": "Claude Radio", "off_air": True, "dial": 103.5, "about": about, "order": "list", "gain_db": STATION_GAIN_DB, "tracks": listed}, f, indent=2)
        f.write("\n")
    with open(os.path.join(out, "host_script.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write(("What the host says on Claude Radio, in order. Each line is played before the song it names.\n"
                "To use your own voice: record each line dry to tools/radio_voice/claude_radio/host_01.wav … host_NN.wav\n"
                "(16 or 24 bit PCM), then run:  python tools/make_claude_radio.py host\n"
                "The words themselves are in tools/make_claude_radio.py (HOST).\n").replace("host_NN", "host_%02d" % len(SONGS)))
        for i, song in enumerate(SONGS):
            f.write("\nhost_%02d (before %s)\n%s\n" % (i + 1, song["title"], HOST[i]))
    print("RADIO station.json lists %d items" % len(listed))
    there = os.path.join(R.ROOT, "mods", NOTICE["mod"], "radio", NOTICE["folder"])
    if os.path.exists(os.path.join(there, NOTICE["file"] + ".ogg")):
        with open(os.path.join(there, "station.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump({"name": NOTICE["name"], "dial": NOTICE["dial"], "order": "list",
                       "about": "Nobody broadcasts here: one notice saying how to make a station of your own. Copy this folder into your mod, put your music in it, and list it here.",
                       "tracks": [{"file": NOTICE["file"] + ".ogg", "title": "This frequency is open", "by": NOTICE["name"], "kind": "hosts"}]}, f, indent=2)
            f.write("\n")
    try:                                                                 # the station also carries the set, and its list is that tool's to write
        import make_claude_radio_set
        if os.path.exists(os.path.join(out, "host_round.ogg")):
            make_claude_radio_set.write_station()
    except ImportError:
        pass


if __name__ == "__main__":
    if R.INSIDE:
        main()
    else:
        problems = [(song["title"], p) for song in SONGS for p in lint(song)]
        for title, p in problems:
            print("LINT %s: %s" % (title, p))
        for song in SONGS:
            bars = plan(song)
            print("LINT %s: %d bars, %.0f s" % (song["title"], len(bars), (len(bars) + song.get("tail", 2)) * song.get("meter", 4) * 60.0 / song["bpm"]))
        print("LINT host: %d lines, %d words" % (len(HOST), sum(len(h.split()) for h in HOST)))
        if "lint" in sys.argv[1:]:
            sys.exit(1 if problems else 0)
        R.launch(__file__)
        write_station()
        import radio_tags                    # titles in the files themselves, and a playlist in the station's order
        radio_tags.main([])
