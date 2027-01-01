#!/usr/bin/env python3
"""Check: every sound the game plays is there, is not silent, is not clipped, and sits at a level
near its kind's neighbours (pool P15; walaby is an audio engineer and wants the stand-ins
swappable, so each one should arrive at a sensible level for its kind).

What it reads:
  * every .wav, .ogg and .mp3 under mods/ (the stand-ins in mods/base/sounds/, the radio's songs
    and talk, a mod's own);
  * every name of one in the data (.json, .tscn, .tres under mods/: "sounds/x.wav" from the mod's
    root, or the base game's when the mod has none of that name, a station's files from its station.json's folder, res:// paths) and the defaults
    written in core/**/*.gd ("sounds/x.wav" from mods/base/).

What it measures, per file (.wav at 16 bits read by Python itself; .ogg, .mp3 and any other .wav
decoded by Godot with tools/sound_decode.gd, at the mix rate):
  peak      the highest sample, dBFS (sample peak, not true peak)
  rms       the whole file's RMS, dBFS, the channels averaged (a mono file and the same sound
            as stereo read the same)
  loud      a gated loudness, dBFS: RMS over 400 ms blocks (100 ms apart), blocks under -70
            left out, then blocks more than 10 dB under that mean left out (the gates of
            ITU-R BS.1770). NOT K-weighted: plain Python cannot filter a three-minute song
            fast enough, so a sound with much low end (an engine, a roar) reads a few dB
            louder here than an LUFS meter would put it. Comparable within a kind, which is
            what it is used for. A file shorter than one block is read as one block.
  clip      runs of 3 or more samples at full scale (|x| >= 0.999) in a row, or any over 0 dBFS
  length    seconds

Verdicts (each fault names the file):
  S1 missing    a file named by the data or a core default is on disk (case matters: the Mac's
                drive is case-sensitive); one named only by a material (PLANNED) is reported
  S2 readable   every file loads
  S3 silent     every file peaks above -50 dBFS and its loudness is above -60 dBFS
  S4 clipped    no stand-in in mods/base/sounds/ clips (the radio's songs and talk are only
                reported: they are not this check's to re-render)
  S5 level      no stand-in is more than 10 dB louder or quieter than the median of its kind
                (KINDS below; the radio's are reported against theirs, not judged)
  S6 join       each loop of a kind in JOINED (the weather's and the places' beds) meets its own start cleanly:
                no step (the jump from the last sample to the first no bigger than the file's
                99.9th percentile of sample-to-sample jumps) and no dip (the first 250 ms, where
                the tail is crossfaded into the head: its middle half no more than 1 dB under
                the 250 ms either side, each read as the median power of its 5 ms frames)
  M1 over      nothing peaks over 0 dBFS: a file on its own, and a station's track as it is played
                (its peak plus its station's and its own gain_db); a track over on its own only is reported
  M2 mix       the mix as a player hears it (MIX_RULES, near mix_cases below): each case's K-weighted
                loudness (LUFS) plus its gain in the data, its distance and its bus as shipped;
                footsteps (the Foley bus's sounds) at least 3 dB under every gun, the car radio (the talk; songs are reported) under
                the engine
A file on disk that nothing names is reported, not judged (a mod may add one for later).

A stand-in swapped for a recording is listed in mods/base/sounds/recordings.json (recordings() below):
it is judged like any other file here, its kind is the one of the stand-in it took the name of (or the
"kind" its entry gives, for a take with a new name), and the table says it is a recording. The list
itself is not a use of the file: a recording nothing plays is still an orphan to tools/sound_files.py.

    python3 tools/sounds.py [--godot=<path>] [--jobs=4] [--write] [--break=missing|silent|loud|join|over|mix]
        --write  writes the table into docs/sounds.md
        --break  makes a fault on purpose, which must turn it red: a name in the data with no
                 file (missing), the first stand-in read as zeros (silent), or as 20 dB too
                 loud (loud; the second stand-in, so both show at once), or the weather beds' first 250 ms given a straight crossfade's
                 dip (join), the first file taken 0.1 dB over full scale (over), or the
                 footsteps heard 20 dB louder (mix)
Ends SOUNDS: PASS or SOUNDS: FAIL.
"""
import array
import json
import math
import operator
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from concurrent.futures import ThreadPoolExecutor


def sumsq(a):
    return math.sumprod(a, a) if hasattr(math, "sumprod") else sum(map(operator.mul, a, a))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXTS = (".wav", ".ogg", ".mp3")
STANDINS = "mods/base/sounds/"
RECORDINGS = STANDINS + "recordings.json"
SILENT_PEAK = -50.0
SILENT_LOUD = -60.0
SPREAD_DB = 10.0
BLOCK_S = 0.4
HOP_S = 0.1

# Each stand-in's kind: sounds that play in the same way and should arrive at about the same level.
# A new stand-in goes here, or it is reported as "kind not known" (a FAIL, so it is not missed).
KINDS = {
    "loop: vehicle": ["engine.wav", "borg_v8.wav", "police_v8.wav", "truck_diesel.wav", "skid.wav", "horn.wav", "jet_engine.wav", "aero_engine.wav",
                      "outboard.ogg", "fire.wav", "siren_wail.wav", "siren_hi_lo.wav", "siren_yelp.wav",
                      "train_roar.wav", "train_squeal.wav", "skateboard_roll.ogg",
                      "skateboard_grind.ogg", "armored_diesel.wav", "inboard_v8.wav", "tiller_skiff.wav",
                      "vtol_ducted.wav", "siren_containment.wav"],
    "loop: place": ["mill_falls.wav", "mill_stones.wav", "mill_wheel.wav", "mill_belt.wav", "mill_grind.wav",
                    "quarry_belt.wav", "quarry_crusher.wav", "quarry_winch.wav", "beam_hum.wav"],
    "one-shot: voice": ["metro_arrive_open.wav", "metro_arrive_under.wav", "metro_closing_open.wav",
                        "metro_closing_under.wav", "metro_doors_open.wav", "metro_doors_under.wav",
                        "older_woman_draws.wav"],
    "place: bed": ["place_mill.wav", "place_quarry.wav", "place_metro.wav", "place_pub.wav",
                   "place_chapel.wav", "place_farm.wav", "place_river_wharf.wav",
                   "branches_canopy.wav", "branches_water.wav", "branches_motor.wav", "branches_air.wav",
                   "branches_lift.wav"],
    "one-shot: place": ["branches_cup.wav", "branches_service.wav", "branches_birds.wav",
                        "branches_neighbours.wav", "branches_slide.wav"],
    "one-shot: arcade": ["coin.wav", "crash.wav", "move.wav", "pass.wav"],
    "one-shot: guitar": ["n1.wav", "n2.wav", "n3.wav", "n4.wav", "n5.wav", "n6.wav", "n7.wav", "n8.wav"],
    "one-shot: hit": ["bat.wav", "knife.wav", "punch.wav", "power_fist.wav", "crash_1.wav",
                      "crash_2.wav", "crash_3.wav", "glass.wav", "land.wav", "splash.wav",
                      "skateboard_land.ogg", "hurt.wav", "metal_break.wav"] +
                     ["impact_%s_%d.wav" % (s, n) for s in ("asphalt", "pavement", "stone", "tiles", "wood", "metal", "gravel",
                      "grass", "water", "glass", "car", "body") for n in (1, 2, 3)] +          # card S01, tools/make_foley_sounds.py
                     ["ricochet_%d.wav" % n for n in (1, 2, 3)] +
                     ["car_door_open.wav", "car_door_close.wav", "engine_start.wav",
                      "door_open.wav", "door_close.wav", "door_locked.wav",
                      "draw.wav", "holster.wav", "swing.wav", "casing_1.wav", "casing_2.wav", "casing_3.wav"] +
                     ["bodyfall_%s_%d.wav" % (k, n) for k in ("hard", "soft", "metal") for n in (1, 2, 3)],
    "one-shot: step": ["step_%s_%d.wav" % (s, n) for s in ("asphalt", "pavement", "grass", "gravel", "wood",
                       "metal", "stone", "water", "tiles") for n in (1, 2, 3)] +
                     ["step_grass_4.wav"] +
                     ["step_%s_%d.wav" % (s, n) for s in ("pavement", "stone", "tiles") for n in (4, 5, 6)] +
                     ["branches_%s_%d.wav" % (s, n) for s in ("stone", "wood") for n in (1, 2, 3)],
    "one-shot: gun": ["pistol.wav", "smg.wav", "m4.wav", "shotgun.wav", "launcher.wav", "explosion.wav"],
    "one-shot: signal": ["train_brake.wav", "train_chime.wav", "heartbeat.wav",
                         "home_hull_return.wav", "shop_bell.wav", "lockon.wav"],
    "weather: bed": ["rain_light.wav", "rain_heavy.wav", "rain_roof.wav", "rain_tin.wav", "wind.wav",
                     "tyres_wet.wav"],
    "weather: thunder": ["thunder_near.wav", "thunder_mid.wav", "thunder_far.wav"],
}
# Loops whose join is measured (S6): the weather's beds (tools/make_weather_sounds.py) and the
# places' (tools/make_place_sounds.py, core/place_sound.gd).
JOINED = ("weather: bed", "place: bed")
JOIN_S = 0.25          # the crossfade's length at the head of the file
JOIN_DIP_DB = 1.0
KIND_OF = {name: kind for kind, names in KINDS.items() for name in names}
# A material's sounds (mods/<mod>/materials/*.json, Iteration 375) are paths to be filled by a
# stand-in or a recording, read by nothing yet: a missing one named only there is reported, not
# judged. When core/ starts playing them, take this out so S1 judges them again. (Since card B02
# core/knock.gd plays "break", for the kinds in mods/base/knocked/: metal's is made; the rest are owed.)
PLANNED = re.compile(r"mods/[^/]+/materials/[^/]+\.json$")


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def generator_of(name):
    # A replacement can share a filename with several older stand-ins.
    if name in synthesised():
        return synthesised()[name]
    for f in sorted(os.listdir(os.path.join(ROOT, "tools"))):
        if f.startswith("make_") and f.endswith(".py"):
            with open(os.path.join(ROOT, "tools", f), errors="ignore") as fh:
                if name in fh.read():
                    return "tools/" + f
    return ""


_recordings = None
_synthesised = {}


def synthesised():
    """Explicit makers by basename, for files that have more than one recipe."""
    recordings()
    return _synthesised


def recordings():
    """{path from the root: its entry} for each sound of the base game that is a recording and not made
    by a script (mods/base/sounds/recordings.json). An entry is the file's own line there ("source",
    "at", "seconds", "gain_db", perhaps "kind") with "from" added: its source's line ("by", "title",
    "site", "id", "licence", perhaps "note"). The makers (tools/make_step_sounds.py and the others)
    leave a file named here alone; tools/sound_files.py writes its credit from it."""
    global _recordings
    if _recordings is None:
        _recordings = {}
        p = os.path.join(ROOT, RECORDINGS)
        if os.path.isfile(p):
            with open(p, encoding="utf-8") as fh:
                d = json.load(fh)
            _synthesised.update(d.get("synthesised", {}))
            for name, entry in d.get("files", {}).items():
                _recordings["mods/base/" + name] = dict(entry, **{"from": d.get("sources", {}).get(str(entry.get("source", "")), {})})
    return _recordings


def kind_of(path):
    name = os.path.basename(path)
    if path.startswith(STANDINS + "announce/"):
        return "voice: announcement"          # the metro's spoken words (tools/make_announcements.py)
    if path.startswith(STANDINS):
        return KIND_OF.get(name) or recordings().get(path, {}).get("kind", "")
    if "/radio/" in path:
        return "radio: talk" if re.match(r"(host|story|notice)", name) else "radio: song"
    return "mod"


def on_disk():
    out = []
    for r, dirs, files in os.walk(os.path.join(ROOT, "mods")):
        dirs.sort()
        for f in sorted(files):
            if f.lower().endswith(EXTS):
                out.append(rel(os.path.join(r, f)))
    return out


def mod_root(path):
    parts = path.split("/")       # mods/<mod>/...
    return "/".join(parts[:2])


def references(broken):
    """{path from the root: [where it is named]}"""
    refs = {}

    def add(target, where):
        refs.setdefault(target.replace("\\", "/"), []).append(where)

    pat = re.compile(r'"([^"\n]*\.(?:wav|ogg|mp3))"', re.I)
    for r, dirs, files in os.walk(os.path.join(ROOT, "mods")):
        for f in files:
            if not f.endswith((".json", ".tscn", ".tres")):
                continue
            p = os.path.join(r, f)
            where = rel(p)
            if where == RECORDINGS:
                continue                  # the list of recordings says where a file came from; it plays nothing
            with open(p, errors="ignore") as fh:
                text = fh.read()
            # a station's track named from outside its folder ("station": "<mod>:<id>", "file": "<name>", as
            # the title's music is in mods/base/ui/desktop_icons.json): the file is the station's, not this folder's
            on_air = {}
            for mod, sid, name in re.findall(r'"station"\s*:\s*"(\w+):(\w+)"\s*,\s*"file"\s*:\s*"([^"\n]+)"', text):
                on_air[name] = "mods/%s/radio/%s/%s" % (mod, sid, name)
            optional = set()
            if f == "desktop_icons.json":
                choices = _json(where).get("title_music", [])
                if isinstance(choices, dict):
                    choices = [choices]
                optional = {song["file"] for song in choices if song.get("optional")}
            for m in pat.findall(text):
                if m in optional and m in on_air and not os.path.isfile(os.path.join(ROOT, on_air[m])):
                    continue
                if m in on_air:
                    add(on_air[m], where)
                elif m.startswith("res://"):
                    add(m[len("res://"):], where)
                elif f == "station.json":
                    add(os.path.normpath(os.path.join(os.path.dirname(where), m)).replace(os.sep, "/"), where)
                elif "/" in m:
                    # a mod's own file first, then the base game's of the same name (as
                    # core/car_sound.gd's _file() does)
                    own = mod_root(where) + "/" + m
                    if not os.path.isfile(os.path.join(ROOT, own)) and os.path.isfile(os.path.join(ROOT, "mods/base", m)):
                        own = "mods/base/" + m
                    add(own, where)
                elif "/films/" in "/" + where:
                    # a film's sound sits in its own folder (the "folder" key), beside its pictures; with no
                    # key the folder is the film's own name, as mods/base/scripts/cinema.gd reads it
                    # (a missing key once made "films//score.wav")
                    fold = re.search(r'"folder"\s*:\s*"([^"]+)"', text)
                    fold = fold.group(1) if fold else os.path.splitext(f)[0]
                    add(os.path.dirname(where) + "/" + fold + "/" + m, where)
                else:
                    add(os.path.dirname(where) + "/" + m, where)
    # every script under core/, its folders too (core/blocks/mill_drive.gd names the mill's own
    # sounds; until pool P88 only core/*.gd was read, and S1 did not see those)
    for r, dirs, files in os.walk(os.path.join(ROOT, "core")):
        dirs.sort()
        for f in sorted(files):
            if not f.endswith(".gd"):
                continue
            where = rel(os.path.join(r, f))
            with open(os.path.join(r, f), errors="ignore") as fh:
                # a comment's example ("sounds/rivet.wav" in core/combat.gd's file_of) is not a use
                code = "\n".join(ln for ln in fh.read().splitlines() if not ln.lstrip().startswith("#"))
                for m in pat.findall(code):
                    if m.startswith("sounds/"):
                        add("mods/base/" + m, where)
                    elif m.startswith("res://"):
                        add(m[len("res://"):], where)
    # the metro's spoken announcements (item 323): core/metro_voice.gd builds each file's name from
    # its line and key, so announce.json, which lists every key, is what names them
    ann = os.path.join(ROOT, STANDINS, "announce", "announce.json")
    if os.path.isfile(ann):
        with open(ann, encoding="utf-8") as fh:
            for ride, keys in json.load(fh).items():
                for key in keys:
                    add(STANDINS + "announce/%s/%s.wav" % (ride, key), STANDINS + "announce/announce.json")
    if broken and "missing" in ({broken} if isinstance(broken, str) else broken):   # (tools/sound_files.py gives one name or None)
        add(STANDINS + "not_there.wav", "--break=missing")
    return refs


def db(x):
    return 20.0 * math.log10(x) if x > 0 else -999.0


def measure(samples, channels, rate, scale):
    """samples: an array of interleaved samples (ints or floats); scale: full scale."""
    n = len(samples) // channels
    out = {"length": n / rate if rate else 0.0, "channels": channels, "rate": rate}
    if n == 0:
        out.update(peak=-999.0, rms=-999.0, loud=-999.0, clips=0, overs=0)
        return out
    peak = max(abs(max(samples)), abs(min(samples))) / scale
    chans = [samples[c::channels] for c in range(channels)]
    power = sum(sumsq(ch) for ch in chans) / (channels * n * scale * scale)
    hop = max(1, int(rate * HOP_S))
    per = max(1, int(round(BLOCK_S / HOP_S)))
    subs = []
    for i in range(0, n, hop):
        s = sum(sumsq(ch[i:i + hop]) for ch in chans)
        subs.append((s, min(hop, n - i)))
    blocks = []
    for i in range(max(1, len(subs) - per + 1)):
        part = subs[i:i + per]
        cnt = sum(c for _, c in part)
        blocks.append(sum(s for s, _ in part) / (channels * cnt * scale * scale))
    gated = [b for b in blocks if db(math.sqrt(b)) > -70.0]
    loud = -999.0
    if gated:
        rel_gate = db(math.sqrt(sum(gated) / len(gated))) - 10.0
        gated = [b for b in gated if db(math.sqrt(b)) > rel_gate]
        loud = db(math.sqrt(sum(gated) / len(gated)))
    clips = overs = 0
    if peak >= 0.999:
        full = 0.999 * scale
        for ch in chans:
            run = 0
            for x in ch:
                if x >= full or x <= -full:
                    run += 1
                    if abs(x) > scale:
                        overs += 1
                else:
                    if run >= 3:
                        clips += 1
                    run = 0
            if run >= 3:
                clips += 1
    out.update(peak=db(peak), rms=db(math.sqrt(power)), loud=loud, clips=clips, overs=overs)
    return out


def read_wav16(path):
    """(samples, channels, rate) for a 16-bit PCM .wav, or None to leave it to Godot."""
    try:
        with wave.open(os.path.join(ROOT, path), "rb") as w:
            if w.getsampwidth() != 2 or w.getcomptype() != "NONE":
                return None
            ch, rate, frames = w.getnchannels(), w.getframerate(), w.getnframes()
            data = w.readframes(frames)
    except (wave.Error, EOFError):
        return None
    a = array.array("h")
    a.frombytes(data[: len(data) - len(data) % 2])
    if sys.byteorder == "big":
        a.byteswap()
    return a, ch, rate


def decode_with_godot(godot, paths, tmp):
    """{path: (array of floats, 2, rate) or None}"""
    args = []
    for i, p in enumerate(paths):
        args += [p, os.path.join(tmp, "%d.f32" % i)]
    res = {p: None for p in paths}
    try:
        proc = subprocess.run([godot, "--headless", "--audio-driver", "Dummy", "--path", ROOT, "-s", "tools/sound_decode.gd", "--"] + args,
                              capture_output=True, text=True, timeout=600)
        text = proc.stdout + proc.stderr
    except subprocess.TimeoutExpired:
        text = ""
    for i, p in enumerate(paths):
        m = re.search(r"^DECODED " + re.escape(p) + r" frames=(\d+) rate=(\d+)", text, re.M)
        f = os.path.join(tmp, "%d.f32" % i)
        if not m or not os.path.exists(f):
            continue
        a = array.array("f")
        with open(f, "rb") as fh:
            a.frombytes(fh.read())
        os.remove(f)
        if sys.byteorder == "big":
            a.byteswap()
        res[p] = (a, 2, int(m.group(2)))
    return res


def join_of(samples, channels, rate, broken=False):
    """(step, p999, dip_db) of a loop: its last sample to its first, the 99.9th percentile of its
    sample-to-sample jumps, and how far the middle of its crossfade sits under its neighbours.
    The level of a stretch is the median power of its 5 ms frames: a median follows the bed and
    not the drops and rings laid over it, which a mean of so short a stretch would not."""
    x = [sum(samples[i:i + channels]) / channels for i in range(0, len(samples) - channels + 1, channels)]
    n = len(x)
    w = int(JOIN_S * rate)
    if n < 4 * w:
        return None
    if broken:
        # a straight crossfade of two unrelated noises: the power falls to half at the middle
        for i in range(w):
            t = (i + 0.5) / w
            x[i] *= math.sqrt((1 - t) ** 2 + t * t)
    jumps = sorted(abs(x[i + 1] - x[i]) for i in range(n - 1))
    p999 = jumps[int(0.999 * (len(jumps) - 1))]
    step = abs(x[0] - x[-1])
    f = max(1, int(0.005 * rate))

    def level(seg):
        return median([sumsq(seg[i:i + f]) / f for i in range(0, len(seg) - f + 1, f)])

    near = (level(x[n - w:]) + level(x[w:2 * w])) / 2      # the 250 ms before the join and after the crossfade
    mid = level(x[w // 4: 3 * w // 4])                     # the crossfade's middle half, where a straight one dips most
    dip = 10 * math.log10(near / mid) if mid > 0 and near > 0 else 999.0
    return step, p999, dip


def find_godot(arg):
    """--godot=, then the order tools/sweep.py's godot() uses (check.py's too): $GODOT, `godot` on PATH, the Mac's app."""
    for c in (arg, os.environ.get("GODOT", ""), shutil.which("godot") or "", "/Applications/Godot.app/Contents/MacOS/Godot"):
        if c and os.path.exists(c):
            return c
    sys.exit("SOUNDS: FAIL (no Godot found to decode the sounds with: give --godot=<path> or set GODOT; tried %s)"
             % ", ".join(repr(c) for c in (arg, os.environ.get("GODOT", "")) if c) if (arg or os.environ.get("GODOT")) else
             "SOUNDS: FAIL (no Godot found to decode the sounds with: give --godot=<path> or set GODOT)")


def median(xs):
    xs = sorted(xs)
    if not xs:
        return None
    m = len(xs) // 2
    return xs[m] if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2.0


# --- the mix: what a player hears, not what is in the file (pool P89) ---
#
# Each case is a sound as a player meets it in play, with the listener where the game puts it:
# on foot the camera sits 3.5 m behind the body (core/player.gd, arm.spring_length), in a car
# "chase_distance" behind it (7 m unless the vehicle says). Its level is
#     the file's K-weighted loudness (LUFS, BS.1770: the shelf and the high-pass, both gates)
#   + its gain in the data (volume_db)
#   + Godot's inverse-distance attenuation, 20 log10(unit_size / distance), capped at max_db
#     (3 dB, Godot's default; the gain is inside the cap, as Godot does it) and faded linearly to
#     max_distance, as AudioStreamPlayer3D does; a flat sound (AudioStreamPlayer) has none
#   + its bus's shipped level and every bus it sends through (core/options.gd SHIPPED, the Cars
#     trim of core/car_sound.gd, RadioOutside's -4 of core/radio.gd)
# The gains, reaches and bus levels are read from the data and the scripts, so mending one there
# moves this table. MIX_RULES then say what must sit under what.
ON_FOOT_M = 3.5
MAX_DB = 3.0
MIX_RULES = [
    # (what, the quieter cases' group, the louder cases' group, by at least dB)
    ("footsteps under the guns", "foley", "gun", 3.0),
    ("the radio under the engine", "radio", "engine", 0.0),
]


def kloud(x, rate):
    """Integrated loudness (LUFS) of mono floats at full scale 1.0: BS.1770's K-weighting (the
    RBJ forms of its 1.5 kHz +4 dB shelf and 38 Hz high-pass, at any rate) and both gates."""
    def biquad(sig, b0, b1, b2, a0, a1, a2):
        b0, b1, b2, a1, a2 = b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0
        out = [0.0] * len(sig)
        x1 = x2 = y1 = y2 = 0.0
        for i, v in enumerate(sig):
            y = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
            x2, x1, y2, y1 = x1, v, y1, y
            out[i] = y
        return out
    w = 2 * math.pi * 1500.0 / rate
    A = 10 ** (4.0 / 40)
    al = math.sin(w) / (2 * (1 / math.sqrt(2)))
    c = math.cos(w)
    x = biquad(x, A * ((A + 1) + (A - 1) * c + 2 * math.sqrt(A) * al), -2 * A * ((A - 1) + (A + 1) * c),
               A * ((A + 1) + (A - 1) * c - 2 * math.sqrt(A) * al), (A + 1) - (A - 1) * c + 2 * math.sqrt(A) * al,
               2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - 2 * math.sqrt(A) * al)
    w = 2 * math.pi * 38.0 / rate
    al, c = math.sin(w) / (2 * 0.5), math.cos(w)
    x = biquad(x, (1 + c) / 2, -(1 + c), (1 + c) / 2, 1 + al, -2 * c, 1 - al)
    n = len(x)
    hop, per = max(1, int(rate * HOP_S)), int(round(BLOCK_S / HOP_S))
    subs = [(sumsq(x[i:i + hop]), min(hop, n - i)) for i in range(0, n, hop)]
    blocks = []
    for i in range(max(1, len(subs) - per + 1)):
        part = subs[i:i + per]
        blocks.append(sum(s for s, _ in part) / max(1, sum(k for _, k in part)))
    lufs = lambda p: -0.691 + 10 * math.log10(p) if p > 0 else -999.0
    gated = [b for b in blocks if lufs(b) > -70.0]
    if not gated:
        return -999.0
    rel_gate = lufs(sum(gated) / len(gated)) - 10.0
    gated = [b for b in gated if lufs(b) > rel_gate]
    return lufs(sum(gated) / len(gated))


def _json(path):
    import json
    with open(os.path.join(ROOT, path)) as fh:
        return json.load(fh)


def bus_levels():
    """{bus: its level in dB as shipped, every bus it sends through added}"""
    with open(os.path.join(ROOT, "core/options.gd")) as fh:
        text = fh.read()
    shipped = {k: float(v) for k, v in re.findall(r'"(\w+)": (-?[\d.]+)', re.search(r"SHIPPED := \{([^}]*)\}", text).group(1))}
    with open(os.path.join(ROOT, "core/car_sound.gd")) as fh:
        cars = float(re.search(r"^var volume_db := (-?[\d.]+)", fh.read(), re.M).group(1))
    with open(os.path.join(ROOT, "core/radio.gd")) as fh:
        outside = float(re.search(r'Options\.bus\("RadioOutside", "radio", (-?[\d.]+)', fh.read()).group(1))
    m = shipped["master"]
    out = {"Master": m}
    for name, group in (("Engines", "engines"), ("Sirens", "sirens"), ("Horns", "horns"), ("Crashes", "crashes")):
        out[name] = m + cars + shipped[group]
    for name, group in (("Gunfire", "gunfire"), ("Explosions", "explosions"), ("Voices", "voices"), ("Foley", "foley")):
        out[name] = m + shipped[group]
    out["RadioMusic"] = m + shipped["radio"] + shipped["music"]
    out["RadioHosts"] = m + shipped["radio"] + shipped["hosts"]
    out["RadioOutsideMusic"] = out["RadioMusic"] + outside
    return out


def mix_cases(radio_song, radio_talk):
    """[(group, what, file, gain_db, bus, unit_size or None for flat, distance, max_distance)]"""
    cases = []
    for f in sorted(os.listdir(os.path.join(ROOT, "mods/base/weapons"))):
        if not f.endswith(".json"):
            continue
        w = _json("mods/base/weapons/" + f)
        if w.get("kind") == "hitscan" and w.get("sound"):
            cases.append(("gun", "a %s fired by you" % w.get("name", f), "mods/base/" + w["sound"], 0.0, "Gunfire",
                          float(w.get("loudness", 14.0)), ON_FOOT_M, 250.0))
    foot = _json("mods/base/movement/on_foot.json")
    cases.append(("foley", "you land hard", "mods/base/" + foot["fall"]["thud"], float(foot["fall"].get("thud_gain_db", -5)),
                  "Foley", 4.0, ON_FOOT_M, 50.0))
    cases.append(("foley", "you splash into water", "mods/base/" + foot["swim"]["splash"],
                  float(foot["swim"].get("splash_gain_db", -6)), "Foley", 5.0, ON_FOOT_M, 70.0))
    foley = _json("mods/base/sounds/foley.json").get("impact", {})      # card S01: your round meeting a wall 10 m off
    for surface in ("metal", "asphalt"):
        s = foley["surfaces"][surface]
        cases.append(("foley", "your round meets %s 10 m off" % surface, "mods/base/" + s["files"][0],
                      float(foley.get("gain_db", -6)) + float(s.get("gain_db", 0)), "Foley", float(foley.get("unit_size", 4.0)),
                      10.0, float(foley.get("reach", 60.0))))
    hurt = _json("mods/base/hud/hurt.json")
    cases.append(("foley", "you are hurt (flat)", "mods/base/" + hurt["sound"], float(hurt.get("sound_gain_db", -6)),
                  "Foley", None, 0.0, 0.0))
    car = _json("mods/base/car_sounds/car.json")
    sedan = _json("mods/base/vehicles/sedan.json")
    chase = float(sedan.get("chase_distance", 7.0))
    # core/car_sound.gd: engine_gain_db + lerp(-6, 0, load) + lerp(-3, 0, how far up the revs): full load, half way up
    cases.append(("engine", "your car's engine, foot down, half way up the revs", "mods/base/" + car["engine"],
                  float(car.get("engine_gain_db", -3)) - 1.5, "Engines", float(car.get("engine_reach", 9.0)), chase, 90.0))
    # Item 240: the helicopter has a radio. Its engine at a hover, lever centred: core/car_sound.gd's load is the
    # set's hover_load, and the revs (no gearbox, standing) 0.86 x the load of the way from idle to redline.
    heli = _json("mods/base/vehicles/helicopter.json")
    if heli.get("radio", True) and str(heli.get("sounds", "")).startswith("base:"):
        hs = _json("mods/base/car_sounds/%s.json" % heli["sounds"].split(":", 1)[1])
        load = float(hs.get("hover_load", 0.0))
        cases.append(("engine", "the helicopter's engine at a hover, lever centred", "mods/base/" + hs["engine"],
                      float(hs.get("engine_gain_db", -3)) + (-6.0 + 6.0 * load) + (-3.0 + 3.0 * 0.86 * load), "Engines",
                      float(hs.get("engine_reach", 9.0)), float(heli.get("chase_distance", 7.0)), 90.0))
    for path, bus, what in ((radio_song, "RadioMusic", "your car radio, its loudest song"),
                            (radio_talk, "RadioHosts", "your car radio, its loudest talk")):
        if not path:
            continue
        station = _json(os.path.dirname(path) + "/station.json")
        track = next((t for t in station["tracks"] if t.get("file") == os.path.basename(path)), {})
        # (a song of the music mod's is its maker's own level: shown and, over the engine, reported by name below, not
        # judged; as with clipping. Claude Radio's songs were judged here until it came off the dial, 2026-12-23.)
        cases.append(("radio" if path.startswith(("mods/base/", "mods/example/")) else "song", what, path, float(station.get("gain_db", 0)) + float(track.get("gain_db", 0)), bus, None, 0.0, 0.0))
    return cases


def heard_db(loud, gain, bus_db, unit, dist, max_dist):
    if unit is None:
        return loud + gain + bus_db
    att = min(MAX_DB, 20 * math.log10(unit / dist) + gain)
    fade = max(1e-6, 1.0 - dist / max_dist)
    return loud + att + 20 * math.log10(fade) + bus_db


def mono_floats(samples, channels, scale, rate, window_s=None):
    n = len(samples) // channels
    lo, hi = 0, n
    if window_s and n > window_s * rate:
        lo = (n - int(window_s * rate)) // 2
        hi = lo + int(window_s * rate)
    s = channels * scale
    return [sum(samples[i * channels:(i + 1) * channels]) / s for i in range(lo, hi)]


def main():
    opts = dict(a.lstrip("-").split("=", 1) if "=" in a else (a.lstrip("-"), "1") for a in sys.argv[1:])
    godot = find_godot(opts.get("godot", ""))
    jobs = int(opts.get("jobs", "4"))
    # every --break given (the sweep gives them all at once: until pool P89 only the last was kept)
    broken = {a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")}
    files = on_disk()
    refs = references(broken)
    faults = []

    planned = []
    for target, where in sorted(refs.items()):
        if not os.path.isfile(os.path.join(ROOT, target)) or target not in files:
            if all(PLANNED.match(w) for w in where):
                planned.append(target)
                continue
            faults.append("S1 missing: %s (named in %s)" % (target, ", ".join(sorted(set(where)))))
    if planned:
        print("NOTE S1 planned: %d sounds named by a material and not made yet (Iteration 375), "
              "e.g. %s" % (len(planned), planned[0]))

    results = {}
    to_godot = []
    for p in files:
        w = read_wav16(p) if p.lower().endswith(".wav") else None
        if w:
            results[p] = measure(w[0], w[1], w[2], 32768.0)
        else:
            to_godot.append(p)
    tmp = tempfile.mkdtemp(prefix="oc_sounds_")
    try:
        batches = [to_godot[i:i + 6] for i in range(0, len(to_godot), 6)]

        def run(batch):
            sub = tempfile.mkdtemp(dir=tmp)
            dec = decode_with_godot(godot, batch, sub)
            return {p: (measure(v[0], v[1], v[2], 1.0) if v else None) for p, v in dec.items()}

        with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
            for part in ex.map(run, batches):
                results.update(part)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    standins = [p for p in files if p.startswith(STANDINS)]
    if "silent" in broken and standins and results.get(standins[0]):
        results[standins[0]].update(peak=-999.0, rms=-999.0, loud=-999.0)
    if "loud" in broken and len(standins) > 1 and results.get(standins[1]):
        r = results[standins[1]]                 # (a second file, so silent and loud each show)
        r.update(peak=r["peak"] + 20, rms=r["rms"] + 20, loud=r["loud"] + 20)

    by_kind = {}
    for p in files:
        r = results.get(p)
        if r is None:
            faults.append("S2 readable: %s does not load" % p)
            continue
        r["kind"] = kind_of(p)
        if r["peak"] <= SILENT_PEAK or r["loud"] <= SILENT_LOUD:
            faults.append("S3 silent: %s (peak %.1f dBFS, loudness %.1f)" % (p, r["peak"], r["loud"]))
        if p.startswith(STANDINS):
            if not r["kind"]:
                faults.append("S5 level: %s has no kind (add it to KINDS in tools/sounds.py)" % p)
            if r["clips"] or r["overs"]:
                faults.append("S4 clipped: %s (%d runs at full scale, %d samples over)" % (p, r["clips"], r["overs"]))
        if r["kind"] and r["loud"] > SILENT_LOUD:
            by_kind.setdefault(r["kind"], []).append(r["loud"])

    for p in files:
        r = results.get(p)
        if not r or r.get("kind") not in JOINED or not p.lower().endswith(".wav"):
            continue
        w = read_wav16(p)
        j = join_of(w[0], w[1], w[2], "join" in broken) if w else None
        if j is None:
            faults.append("S6 join: %s could not be measured (not 16-bit, or under a second)" % p)
            continue
        step, p999, dip = j
        print("JOIN %-55s step %.0f (jumps' 99.9th percentile %.0f)  dip %+.2f dB" % (p, step, p999, dip))
        if step > p999:
            faults.append("S6 join: %s steps at its join (%.0f, over the file's 99.9th percentile of %.0f)" % (p, step, p999))
        if dip > JOIN_DIP_DB:
            faults.append("S6 join: %s dips %.2f dB at its join (at most %.1f)" % (p, dip, JOIN_DIP_DB))

    medians = {k: median(v) for k, v in by_kind.items()}
    notes = []
    for p in files:
        r = results.get(p)
        if not r or not r.get("kind") or r["loud"] <= SILENT_LOUD:
            continue
        r["off"] = r["loud"] - medians[r["kind"]]
        if abs(r["off"]) > SPREAD_DB:
            line = "%s is %+.1f dB from its kind's median (%s, %.1f)" % (p, r["off"], r["kind"], medians[r["kind"]])
            if p.startswith(STANDINS):
                faults.append("S5 level: " + line)
            else:
                notes.append("level (reported): " + line)
        if not p.startswith(STANDINS) and (r["clips"] or r["overs"]):
            notes.append("clipped (reported): %s (%d runs at full scale, %d samples over)" % (p, r["clips"], r["overs"]))
    named = set(refs)
    for p in files:
        if p not in named:
            notes.append("named by nothing: %s" % p)

    # M1: nothing peaks over 0 dBFS. A file on its own (a decoded .ogg can; a 16-bit .wav cannot);
    # a station's track as it is played, through its station's and its own gain_db (core/radio.gd
    # puts them on the player, before any bus), since the Vorbis coder overshoots a song mastered
    # to a ceiling just under full scale (four songs, by up to +0.35 dBFS, pool P89).
    for p in files:
        r = results.get(p)
        if not r:
            continue
        gain, how = 0.0, "on its own"
        st = os.path.join(os.path.dirname(p), "station.json")
        if os.path.isfile(os.path.join(ROOT, st)):
            station = _json(st)
            track = next((t for t in station.get("tracks", []) if t.get("file") == os.path.basename(p)), {})
            gain = float(station.get("gain_db", 0)) + float(track.get("gain_db", 0))
            how = "as played, through its gain_db of %+.1f" % gain
        if "over" in broken and p == files[0]:
            gain = 0.1 - r["peak"]               # (0.1 dB over as played, whatever its station's gain)
        if r["peak"] + gain > 0.0:
            faults.append("M1 over: %s peaks at %+.2f dBFS %s (over full scale)" % (p, r["peak"] + gain, how))
        elif r["peak"] > 0.0:
            notes.append("over on its own (reported): %s peaks at %+.2f dBFS in the file, %+.2f %s" % (
                p, r["peak"], r["peak"] + gain, how))

    # the mix
    def loudest(kind):
        c = []
        for p, r in results.items():
            if not r or r.get("kind") != kind or "/radio/" not in p:
                continue
            station = _json(os.path.dirname(p) + "/station.json")
            if station.get("off_air"):
                continue
            if "tracks" in station and not any(t.get("file") == os.path.basename(p) for t in station["tracks"]):
                continue
            c.append((r["loud"], p))
        return max(c)[1] if c else ""
    cases = mix_cases(loudest("radio: song"), loudest("radio: talk"))
    buses = bus_levels()
    radio = [c[2] for c in cases if c[0] in ("radio", "song")]
    decoded = decode_with_godot(godot, radio, tempfile.mkdtemp(prefix="oc_mix_")) if radio else {}
    mix = []
    for group, what, path, gain, bus, unit, dist, max_dist in cases:
        if path.lower().endswith(".wav") and read_wav16(path):
            a, ch, rate = read_wav16(path)
            x = mono_floats(a, ch, 32768.0, rate)
        elif decoded.get(path):
            a, ch, rate = decoded[path]
            x = mono_floats(a, ch, 1.0, rate, 30.0)
        else:
            faults.append("M2 mix: %s (%s) could not be read" % (path, what))
            continue
        k = kloud(x, rate)
        h = heard_db(k, gain, buses[bus], unit, dist, max_dist)
        if "mix" in broken and group == "foley":
            h += 20.0
        mix.append((group, what, path, k, gain, bus, buses[bus], unit, dist, h))
        print("MIX %-7s %-52s %-40s %6.1f LUFS  gain %+5.1f  %-11s %+5.1f  %s  heard %6.1f" % (
            group, what, path[len("mods/base/"):], k, gain, bus, buses[bus],
            "flat" if unit is None else "reach %4.1f at %.1f m" % (unit, dist), h))
    for bus in sorted(buses):
        print("BUS %-18s %+5.1f dB as shipped (with what it sends through)" % (bus, buses[bus]))
    engine = min([m[9] for m in mix if m[0] == "engine"] or [0.0])
    over = []
    for p, res in results.items():
        if res and res.get("kind") == "radio: song" and "/radio/" in p:
            st = _json(os.path.dirname(p) + "/station.json")
            track = next((t for t in st.get("tracks", []) if t.get("file") == os.path.basename(p)), None)
            if track is None or st.get("off_air"):
                continue
            h = res["loud"] + float(st.get("gain_db", 0)) + float(track.get("gain_db", 0)) + buses["RadioMusic"]
            if h > engine:
                over.append((h - engine, p))
    for more, p in sorted(over, reverse=True):
        notes.append("over the engine (reported): %s is heard %.1f dB louder than the quietest engine" % (p, more))
    mix_rules = []
    for what, low, high, by in MIX_RULES:
        lows = [m for m in mix if m[0] == low]
        highs = [m for m in mix if m[0] == high]
        if not lows or not highs:
            faults.append("M2 mix: %s has nothing to compare" % what)
            continue
        top, bottom = max(lows, key=lambda m: m[9]), min(highs, key=lambda m: m[9])
        gap = bottom[9] - top[9]
        ok = gap >= by
        mix_rules.append((what, top[1], top[9], bottom[1], bottom[9], gap, by, ok))
        print("MIXRULE %s: %s (%.1f) is %.1f dB under %s (%.1f), at least %.1f: %s" % (
            what, top[1], top[9], gap, bottom[1], bottom[9], by, "ok" if ok else "NO"))
        if not ok:
            faults.append("M2 mix: %s: %s is heard at %.1f, %s at %.1f (%.1f dB under, at least %.1f)" % (
                what, top[1], top[9], bottom[1], bottom[9], gap, by))

    rows = []
    for p in files:
        r = results.get(p)
        if not r:
            rows.append((p, None))
            continue
        rows.append((p, r))
        print("SOUND %-55s %-18s peak %6.1f  rms %6.1f  loud %6.1f  off %+5.1f  clip %d  %6.2f s  %dch %d" % (
            p, r.get("kind") or "?", r["peak"], r["rms"], r["loud"], r.get("off", 0.0), r["clips"] + r["overs"],
            r["length"], r["channels"], r["rate"]))
    for k in sorted(medians):
        print("KIND %-18s median loudness %.1f dBFS over %d files" % (k, medians[k], len(by_kind[k])))
    for n in notes:
        print("NOTE " + n)
    for f in faults:
        print("FAULT " + f)

    if "write" in opts:
        write_doc(rows, medians, by_kind, notes, faults, refs, mix, mix_rules, buses)
    print("SOUNDS: %s (%d files, %d named, %d faults)" % ("FAIL" if faults else "PASS", len(files), len(refs), len(faults)))
    return 1 if faults else 0


def write_doc(rows, medians, by_kind, notes, faults, refs, mix=(), mix_rules=(), buses=None):
    out = ["# Every sound the game plays, and its level", "",
           "Written by `python3 tools/sounds.py --write` (pool P15); do not edit by hand, run it again.",
           "The check itself (`SOUNDS: PASS`) is in the sweep. What each column means is at the top of",
           "`tools/sounds.py`. In short: **peak** is the sample peak, **rms** the whole file's RMS, **loud** a",
           "gated loudness (BS.1770's gates, but not K-weighted, so read it against the same kind only: low",
           "rumbles read a few dB high), all in dBFS; **off** is how far loud sits from its kind's median;",
           "**clip** counts runs of full-scale samples. A stand-in more than 10 dB off its kind fails the check.",
           "", "To swap a stand-in for your own recording, keep its name (or point the data at yours) and aim",
           "near its kind's median below; the game's gains in the data then do the rest. The level a player",
           "hears is the file's level plus its gain in the data: the sirens read hot here (about 7.5 dB over",
           "the vehicle loops) and their `siren_gain_db` of -10 to -12 in `vehicles/*.json` brings them down.", ""]
    out += ["## The mix, as a player hears it", "",
            "Each sound as a player meets it, with the listener where the game puts it (3.5 m behind the body on",
            "foot, the vehicle's chase distance in a car): its file's K-weighted loudness (**LUFS**, BS.1770) plus",
            "its **gain** in the data, Godot's distance law at its **reach** (capped at +3 dB) and its **bus** as",
            "shipped, every bus it sends through added. **heard** is the sum, in LUFS before Master. Read from",
            "the data and the scripts, so a gain mended there moves it. A recording swapped in is judged here too.", "",
            "| who | what | file | LUFS | gain | bus | bus dB | where | heard |", "|---|---|---|---:|---:|---|---:|---|---:|"]
    for group, what, path, k, gain, bus, bdb, unit, dist, h in mix:
        out.append("| %s | %s | %s | %.1f | %+.1f | %s | %+.1f | %s | %.1f |" % (
            group, what, path[len("mods/base/"):], k, gain, bus, bdb,
            "flat" if unit is None else "reach %.1f at %.1f m" % (unit, dist), h))
    out += ["", "| rule | the loudest under | heard | the quietest over | heard | gap (dB) | at least | |",
            "|---|---|---:|---|---:|---:|---:|---|"]
    for what, lo, lh, hi, hh, gap, by, ok in mix_rules:
        out.append("| %s | %s | %.1f | %s | %.1f | %.1f | %.1f | %s |" % (what, lo, lh, hi, hh, gap, by, "ok" if ok else "**no**"))
    if buses:
        out += ["", "Each bus as shipped (dB, with the buses it sends through): " +
                ", ".join("%s %+.1f" % (b, buses[b]) for b in sorted(buses)) + ".", ""]
    out += ["## Kinds", "", "| kind | median loud (dBFS) | files |", "|---|---:|---:|"]
    for k in sorted(medians):
        out.append("| %s | %.1f | %d |" % (k, medians[k], len(by_kind[k])))
    for title, test in (("The stand-ins (`mods/base/sounds/`)", lambda p: p.startswith(STANDINS)),
                        ("The radio, and mods", lambda p: not p.startswith(STANDINS))):
        out += ["", "## " + title, "",
                "| file | kind | made by | peak | rms | loud | off | clip | length (s) | ch | Hz |",
                "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for p, r in rows:
            if not test(p):
                continue
            name = p[len(STANDINS):] if p.startswith(STANDINS) else p[len("mods/"):]
            gen = generator_of(os.path.basename(p)) if p.startswith(STANDINS) else ""
            if p in recordings():
                gen = "a recording: credits.md"
            if r is None:
                out.append("| %s | | %s | unreadable | | | | | | | |" % (name, gen))
                continue
            out.append("| %s | %s | %s | %.1f | %.1f | %.1f | %+.1f | %d | %.2f | %d | %d |" % (
                name, r.get("kind", ""), gen and ("`%s`" % gen if gen.startswith("tools/") else gen), r["peak"], r["rms"], r["loud"], r.get("off", 0.0),
                r["clips"] + r["overs"], r["length"], r["channels"], r["rate"]))
    out += ["", "## Faults", ""] + (["- " + f for f in faults] or ["None."])
    out += ["", "## Notes", ""] + (["- " + n for n in notes] or ["None."])
    out += ["", "%d files on disk, %d names in the data and the core's defaults." % (len(rows), len(refs)), ""]
    with open(os.path.join(ROOT, "docs", "sounds.md"), "w") as fh:
        fh.write("\n".join(out))


if __name__ == "__main__":
    sys.exit(main())
