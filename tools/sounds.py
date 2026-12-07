#!/usr/bin/env python3
"""Check: every sound the game plays is there, is not silent, is not clipped, and sits at a level
near its kind's neighbours (pool P15; walaby is an audio engineer and wants the stand-ins
swappable, so each one should arrive at a sensible level for its kind).

What it reads:
  * every .wav, .ogg and .mp3 under mods/ (the stand-ins in mods/base/sounds/, the radio's songs
    and talk, a mod's own);
  * every name of one in the data (.json, .tscn, .tres under mods/: "sounds/x.wav" from the mod's
    root, or the base game's when the mod has none of that name, a station's files from its station.json's folder, res:// paths) and the defaults
    written in core/*.gd ("sounds/x.wav" from mods/base/).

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
                drive is case-sensitive)
  S2 readable   every file loads
  S3 silent     every file peaks above -50 dBFS and its loudness is above -60 dBFS
  S4 clipped    no stand-in in mods/base/sounds/ clips (the radio's songs and talk are only
                reported: they are not this check's to re-render)
  S5 level      no stand-in is more than 10 dB louder or quieter than the median of its kind
                (KINDS below; the radio's are reported against theirs, not judged)
A file on disk that nothing names is reported, not judged (a mod may add one for later).

    python3 tools/sounds.py [--godot=<path>] [--jobs=4] [--write] [--break=missing|silent|loud]
        --write  writes the table into docs/sounds.md
        --break  makes a fault on purpose, which must turn it red: a name in the data with no
                 file (missing), the first stand-in read as zeros (silent), or as 20 dB too
                 loud (loud)
Ends SOUNDS: PASS or SOUNDS: FAIL.
"""
import array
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
SILENT_PEAK = -50.0
SILENT_LOUD = -60.0
SPREAD_DB = 10.0
BLOCK_S = 0.4
HOP_S = 0.1

# Each stand-in's kind: sounds that play in the same way and should arrive at about the same level.
# A new stand-in goes here, or it is reported as "kind not known" (a FAIL, so it is not missed).
KINDS = {
    "loop: vehicle": ["engine.wav", "skid.wav", "horn.wav", "jet_engine.wav", "aero_engine.wav",
                      "outboard.ogg", "fire.wav", "siren_wail.wav", "siren_hi_lo.wav",
                      "train_roar.wav", "train_squeal.wav", "skateboard_roll.ogg",
                      "skateboard_grind.ogg"],
    "loop: place": ["mill_falls.wav", "mill_stones.wav", "mill_wheel.wav"],
    "one-shot: hit": ["bat.wav", "knife.wav", "punch.wav", "power_fist.wav", "crash_1.wav",
                      "crash_2.wav", "crash_3.wav", "glass.wav", "land.wav", "splash.wav",
                      "skateboard_land.ogg", "hurt.wav"],
    "one-shot: gun": ["pistol.wav", "smg.wav", "shotgun.wav", "launcher.wav", "explosion.wav"],
    "one-shot: signal": ["train_brake.wav", "train_chime.wav", "heartbeat.wav",
                         "home_hull_return.wav"],
}
KIND_OF = {name: kind for kind, names in KINDS.items() for name in names}


def rel(p):
    return os.path.relpath(p, ROOT).replace(os.sep, "/")


def generator_of(name):
    for f in sorted(os.listdir(os.path.join(ROOT, "tools"))):
        if f.startswith("make_") and f.endswith(".py"):
            with open(os.path.join(ROOT, "tools", f), errors="ignore") as fh:
                if name in fh.read():
                    return "tools/" + f
    return ""


def kind_of(path):
    name = os.path.basename(path)
    if path.startswith(STANDINS):
        return KIND_OF.get(name, "")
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
            with open(p, errors="ignore") as fh:
                text = fh.read()
            for m in pat.findall(text):
                if m.startswith("res://"):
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
                else:
                    add(os.path.dirname(where) + "/" + m, where)
    for f in sorted(os.listdir(os.path.join(ROOT, "core"))):
        if not f.endswith(".gd"):
            continue
        with open(os.path.join(ROOT, "core", f), errors="ignore") as fh:
            for m in pat.findall(fh.read()):
                if m.startswith("sounds/"):
                    add("mods/base/" + m, "core/" + f)
                elif m.startswith("res://"):
                    add(m[len("res://"):], "core/" + f)
    if broken == "missing":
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
        proc = subprocess.run([godot, "--headless", "--path", ROOT, "-s", "tools/sound_decode.gd", "--"] + args,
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


def find_godot(arg):
    if arg:
        return arg
    for c in ("/Applications/Godot.app/Contents/MacOS/Godot", shutil.which("godot") or ""):
        if c and os.path.exists(c):
            return c
    return "godot"


def median(xs):
    xs = sorted(xs)
    if not xs:
        return None
    m = len(xs) // 2
    return xs[m] if len(xs) % 2 else (xs[m - 1] + xs[m]) / 2.0


def main():
    opts = dict(a.lstrip("-").split("=", 1) if "=" in a else (a.lstrip("-"), "1") for a in sys.argv[1:])
    godot = find_godot(opts.get("godot", ""))
    jobs = int(opts.get("jobs", "4"))
    broken = opts.get("break", "")
    files = on_disk()
    refs = references(broken)
    faults = []

    for target, where in sorted(refs.items()):
        if not os.path.isfile(os.path.join(ROOT, target)) or target not in files:
            faults.append("S1 missing: %s (named in %s)" % (target, ", ".join(sorted(set(where)))))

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
    if broken in ("silent", "loud") and standins:
        r = results.get(standins[0])
        if r:
            if broken == "silent":
                r.update(peak=-999.0, rms=-999.0, loud=-999.0)
            else:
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
        write_doc(rows, medians, by_kind, notes, faults, refs)
    print("SOUNDS: %s (%d files, %d named, %d faults)" % ("FAIL" if faults else "PASS", len(files), len(refs), len(faults)))
    return 1 if faults else 0


def write_doc(rows, medians, by_kind, notes, faults, refs):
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
            if r is None:
                out.append("| %s | | %s | unreadable | | | | | | | |" % (name, gen))
                continue
            out.append("| %s | %s | %s | %.1f | %.1f | %.1f | %+.1f | %d | %.2f | %d | %d |" % (
                name, r.get("kind", ""), gen and "`%s`" % gen, r["peak"], r["rms"], r["loud"], r.get("off", 0.0),
                r["clips"] + r["overs"], r["length"], r["channels"], r["rate"]))
    out += ["", "## Faults", ""] + (["- " + f for f in faults] or ["None."])
    out += ["", "## Notes", ""] + (["- " + n for n in notes] or ["None."])
    out += ["", "%d files on disk, %d names in the data and the core's defaults." % (len(rows), len(refs)), ""]
    with open(os.path.join(ROOT, "docs", "sounds.md"), "w") as fh:
        fh.write("\n".join(out))


if __name__ == "__main__":
    sys.exit(main())
