"""Claudia's station: talk and no music. She reads the build log and says what she thinks.

Her words are text files, one for each round: tools/radio_talk/001_claudia.txt and so on
(that folder's README says how the two hosts answer each other, and that a round is never
rewritten once spoken). This tool speaks them and makes the station the game plays,
mods/base/radio/claudia/: one .ogg for each round and a station.json that lists them.
Her station's name and dial, which voice she has and how fast she talks are data:
tools/radio_talk/claudia.json.

Her voice is a computer's that anyone may reuse: Piper (a text-to-speech program) with a
voice trained on public-domain recordings. Which voice, whose recordings and where their
licence was read are in claudia.json, and are written out beside the station as CREDITS.txt.
Piper and its voices are fetched once into .test/claudia/piper/ (tools/radio_talk/README.md
says how) and are never part of the repository: only the sound and the credit are.
A recording wins over the computer's voice: tools/radio_voice/claudia/001.wav for round 1.

"engine": "say" in claudia.json speaks her with one of macOS's own voices instead. **That is
for one machine's ears only.** Apple's licence for macOS allows the system voices for
personal, non-commercial use and rules out publishing what they say, so this tool notes what
spoke each round, `install` refuses such a round unless told `install local`, and `check`
fails on a station that holds one: it cannot be committed by mistake.

Nothing here writes into mods/ until asked: a round is spoken into .test/claudia/, which
git leaves out, and `install` copies the finished station into the mod in one go (and
refuses while a copy of the game is running, so that no game loads half a station).

Run:  python3 tools/make_claudia.py            speak every round that has no audio yet
      python3 tools/make_claudia.py 1          speak round 1 again
      python3 tools/make_claudia.py install    put the station in mods/base/radio/claudia/
      python3 tools/make_claudia.py install local   the same for a station spoken by macOS's voice:
                                               to hear on this machine, never to commit
      python3 tools/make_claudia.py check      is the station in the mod whole, and are the
                                               words of every spoken round still the words
                                               that were spoken?  Ends CLAUDIA: PASS or FAIL.
      python3 tools/make_claudia.py voices     one line in each free voice, to choose from
                                               (.test/claudia/voices/; `voices say` for macOS's)

Like tools/make_radio.py it runs its second half inside Blender, which has numpy and can
save Ogg Vorbis. It borrows from that file and from tools/make_claude_radio.py (the level a
host speaks at, so the two hosts are as loud as each other) and changes neither.
"""
import glob, hashlib, json, math, os, re, shutil, subprocess, sys, wave

sys.dont_write_bytecode = True       # (tools/__pycache__ is in the repository: borrowing from two tools must not rewrite it)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_radio as R

TALK = os.path.join(R.ROOT, "tools", "radio_talk")
with open(os.path.join(TALK, "claudia.json"), encoding="utf-8") as _f:
    WHO = json.load(_f)
HOST = WHO["host"]
FOLDER = WHO["station"]["folder"]
VOICE_DIR = os.path.join(R.ROOT, "tools", "radio_voice", HOST)
BUILD_RADIO = os.path.join(R.ROOT, ".test", "claudia", "station")      # the station is made here ...
BUILD = os.path.join(BUILD_RADIO, FOLDER)
WORK = os.path.join(R.ROOT, ".test", "claudia", "work")
LISTEN = os.path.join(R.ROOT, ".test", "claudia", "listen")             # a .wav of each round as it was spoken, to play on the Mac
MOD = os.path.join(R.OUT, FOLDER)                                       # ... and installed here
SAY_RATE = 22050                                                        # what macOS's voices are made at
ENGINE = WHO.get("engine", "piper")
NOT_FOR_SHARING = ("say",)                                              # engines whose sound must never be published
PIPER = os.path.join(R.ROOT, ".test", "claudia", "piper")               # fetched once, never in the repository
PIPER_PYTHON = os.path.join(PIPER, "venv", "Scripts", "python.exe") if os.name == "nt" else os.path.join(PIPER, "venv", "bin", "python")
PIPER_VOICES = os.path.join(PIPER, "voices")
CREDITS = "CREDITS.txt"
HOW = "tools/radio_talk/README.md, \"Getting her voice\""
SHORTEST, LONGEST = 20.0, 240.0                                         # a round, in seconds (the game's own check wants every track over 10)


# ---------------------------------------------------------------------------
# The rounds: reading the text files. (No numpy here, so this half runs anywhere.)
# ---------------------------------------------------------------------------

def rounds():
    """Every round of hers, in order: {n, path, title, paragraphs, words, sha256}."""
    found = []
    for path in sorted(glob.glob(os.path.join(TALK, "[0-9][0-9][0-9]_%s.txt" % HOST))):
        with open(path, encoding="utf-8") as f:
            text = f.read().replace("\r\n", "\n")
        head, rule, body = text.partition("\n---\n")
        if not rule:
            sys.exit("%s: no line of three dashes between the heading and the words" % path)
        info = {}
        for line in head.splitlines():
            key, colon, value = line.partition(":")
            if colon:
                info[key.strip().lower()] = value.strip()
        n = int(os.path.basename(path)[:3])
        if int(info.get("round", -1)) != n or info.get("host") != HOST:
            sys.exit("%s: its heading should say host: %s and round: %d" % (path, HOST, n))
        paragraphs = [" ".join(p.split()) for p in re.split(r"\n\s*\n", body) if p.strip()]
        if not paragraphs:
            sys.exit("%s: no words" % path)
        # What was spoken is the words alone, so a heading can be tidied later but not a word.
        found.append({"n": n, "path": path, "title": info.get("title", "Round %d" % n), "paragraphs": paragraphs,
                      "words": sum(len(p.split()) for p in paragraphs),
                      "sha256": hashlib.sha256("\n\n".join(paragraphs).encode("utf-8")).hexdigest()})
    return found


def file_of(r):
    return "%s_%03d.ogg" % (HOST, r["n"])


def game_running():
    """Lines of `ps` that are a copy of the game (not the editor). Empty where there is no `ps`."""
    try:
        out = subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    game = re.compile(r"^ *[0-9]+ [^ ]*(/godot|opencity)[^ /]*( |$)", re.I)
    here = os.path.realpath(R.ROOT)

    def elsewhere(line):   # a copy started on another checkout (--path) does not load this folder's station
        m = re.search(r"--path[ =](\S+)", line)
        return bool(m) and os.path.realpath(m.group(1)) != here
    return [line.strip()[:110] for line in out.splitlines() if game.search(line) and "--editor" not in line and not elsewhere(line)]


# ---------------------------------------------------------------------------
# Speaking (outside Blender): each paragraph to a .wav, and a list of them for the second half.
# ---------------------------------------------------------------------------

def speak_say(words, out, voice=None):
    """One paragraph in one of macOS's voices (not for sharing), to a 16-bit mono .wav. Returns why not, or ""."""
    voice = voice or WHO["say"]["voice"]
    if sys.platform != "darwin":
        return "the `say` command is macOS's"
    text = out[:-4] + ".txt"
    with open(text, "w", encoding="utf-8") as f:
        f.write(words + "\n")
    try:
        run = subprocess.run(["say", "-v", voice, "-r", str(WHO["say"]["words_per_minute"]),
                              "--data-format=LEI16@%d" % SAY_RATE, "-o", out, "-f", text], capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.SubprocessError) as e:
        return "the `say` command did not run (%s)" % e
    os.remove(text)
    if run.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) < 2000:
        return "the `say` command failed: " + (run.stderr.strip()[-200:] or "it wrote nothing; is the voice \"%s\" installed?" % voice)
    return ""


_ready = {}

def piper_ready(voice):
    """Why Piper cannot speak in this voice on this machine, or "". A voice is used only if
    claudia.json carries its credit, and only if the file here is the one that credit is for."""
    if voice not in _ready:
        known = WHO["piper"]["voices"].get(voice)
        model = os.path.join(PIPER_VOICES, voice + ".onnx")
        if not known:
            _ready[voice] = "tools/radio_talk/claudia.json has no credit for the voice \"%s\": read its licence at its source and write it down there first" % voice
        elif not os.path.exists(PIPER_PYTHON):
            _ready[voice] = "Piper is not on this machine yet (%s)" % HOW
        elif not os.path.exists(model) or not os.path.exists(model + ".json"):
            _ready[voice] = "the voice %s is not on this machine yet (%s)" % (voice, HOW)
        else:
            digest = hashlib.sha256()
            with open(model, "rb") as f:
                for block in iter(lambda: f.read(1 << 20), b""):
                    digest.update(block)
            _ready[voice] = "" if digest.hexdigest() == known["sha256"] else (
                "%s.onnx is not the file its credit in claudia.json was written for (its sha256 differs): fetch it again" % voice)
    return _ready[voice]


def speak_piper(words, out, voice=None):
    """One paragraph in a free voice, to a 16-bit mono .wav. Returns why not, or ""."""
    voice = voice or WHO["piper"]["voice"]
    problem = piper_ready(voice)
    if problem:
        return problem
    model = os.path.join(PIPER_VOICES, voice + ".onnx")
    text = out[:-4] + ".txt"
    with open(text, "w", encoding="utf-8") as f:
        f.write(words + "\n")                                           # one line: one take
    try:
        # -I: Piper's Python takes nothing from this folder or the environment. It is given the
        # voice's two files by their full names, so it has no reason to fetch anything.
        run = subprocess.run([PIPER_PYTHON, "-I", "-m", "piper", "-m", model, "-c", model + ".json", "-i", text, "-f", out,
                              "--length-scale", str(WHO["piper"]["length_scale"]), "--sentence-silence", str(WHO["piper"]["sentence_silence_s"]),
                              "--data-dir", PIPER_VOICES], cwd=os.path.dirname(out), capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.SubprocessError) as e:
        return "Piper did not run (%s)" % e
    os.remove(text)
    if run.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) < 2000:
        return "Piper failed: " + (run.stderr.strip()[-300:] or "it wrote nothing")
    return ""


def spoken_by(engine, voice):
    """How a round's voice is put in a sentence."""
    if engine == "recording":
        return "a person, recorded (%s)" % voice
    if engine == "piper":
        return "Piper's voice %s (free to reuse: %s)" % (voice, CREDITS)
    if engine == "say":
        return "macOS's voice \"%s\" (THIS MACHINE ONLY: Apple's licence does not allow it to be published)" % voice
    return "nobody knows what"


def prepare(wanted):
    """Speaks the wanted rounds into WORK and returns the job for the second half."""
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(BUILD, exist_ok=True)
    job = []
    for r in rounds():
        name = file_of(r)
        if wanted and r["n"] not in wanted:
            continue
        if not wanted and (os.path.exists(os.path.join(BUILD, name)) or os.path.exists(os.path.join(MOD, name))):
            continue                                                    # already spoken: left as it is
        print("TALK %s: \"%s\", %d paragraphs, %d words" % (os.path.basename(r["path"]), r["title"], len(r["paragraphs"]), r["words"]))
        recording = os.path.join(VOICE_DIR, "%03d.wav" % r["n"])
        item = {"out": os.path.join(BUILD, name), "name": name, "sha256": r["sha256"]}
        if os.path.exists(recording):
            item.update({"takes": [recording], "engine": "recording", "voice": "tools/radio_voice/%s/%03d.wav" % (HOST, r["n"])})
        elif ENGINE in ("piper", "say"):
            speak, voice = (speak_piper, WHO["piper"]["voice"]) if ENGINE == "piper" else (speak_say, WHO["say"]["voice"])
            takes = []
            for i, words in enumerate(r["paragraphs"]):
                out = os.path.join(WORK, "%s_%03d_p%02d.wav" % (HOST, r["n"], i + 1))
                problem = speak(words, out)
                if problem:
                    sys.exit("RADIO %s/%s: NOT MADE (%s)" % (FOLDER, name, problem))
                takes.append(out)
            item.update({"takes": takes, "engine": ENGINE, "voice": voice})
        else:
            sys.exit("tools/radio_talk/claudia.json: \"engine\" is \"%s\"; it can be \"piper\" or \"say\"" % ENGINE)
        item["source"] = spoken_by(item["engine"], item["voice"])
        job.append(item)
    with open(os.path.join(WORK, "job.json"), "w", encoding="utf-8") as f:
        json.dump(job, f, indent=1)
    return job


# ---------------------------------------------------------------------------
# The sound (inside Blender): takes joined with pauses, levelled, saved as Ogg Vorbis.
# ---------------------------------------------------------------------------

def take(path):
    """A .wav as one mono array at the radio's rate, with the silence at its ends cut off."""
    import numpy as np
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
    if rate != R.RATE:
        # Band-limited: the spectrum is kept as it is and the new rate's extra room left empty
        # (a built-in voice is made at 22.05 kHz, so nothing above 11 kHz is invented).
        n = len(x)
        m = int(round(n * R.RATE / float(rate)))
        spec = np.fft.rfft(x)
        x = np.fft.irfft(spec[:m // 2 + 1], m) * (m / float(n))
    loud = np.nonzero(np.abs(x) > max(np.abs(x).max() * 0.01, 1e-4))[0]
    if len(loud) == 0:
        raise ValueError("%s: silent" % path)
    a, b = max(0, int(loud[0]) - 441), min(len(x), int(loud[-1]) + 2205)
    x = x[a:b].copy()
    x[:441] *= np.linspace(0.0, 1.0, 441)
    x[-2205:] *= np.linspace(1.0, 0.0, 2205)
    return x


def broadcast(takes):
    """(the round as a stereo array, the voice's level while she is speaking)."""
    import numpy as np
    import make_claude_radio as C
    gap = np.zeros(int(WHO["pause_s"] * R.RATE))
    parts = [np.zeros(int(WHO["lead_in_s"] * R.RATE))]
    for i, path in enumerate(takes):
        parts += ([gap] if i else []) + [take(path)]
    parts.append(np.zeros(int(WHO["tail_s"] * R.RATE)))
    voice = C.highpass(np.concatenate(parts), 70.0)
    # The same chain as Claude's lines (make_claude_radio.host_break), so the two hosts sit
    # at one loudness: a 3:1 compressor over about -20 dBFS, then the level a host speaks at.
    voice = voice / np.abs(voice).max() * 0.7
    w = 441
    level = np.sqrt(np.maximum(np.convolve(voice ** 2, np.ones(w) / w, "same"), 1e-10))
    gain = np.where(level > 0.1, (level / 0.1) ** (1.0 / 3.0 - 1.0), 1.0)
    voice = voice * np.convolve(gain, np.ones(2205) / 2205.0, "same")
    voice = voice * (10.0 ** (C.HOST_RMS_DB / 20.0) / C.active_rms(voice[None, :]))
    out = C.ceiling(np.stack([voice, voice]))                            # nothing under her: no bed, no sting, no music
    return out, C.active_rms(voice[None, :])


def inside():
    import numpy as np
    with open(os.path.join(WORK, "job.json"), encoding="utf-8") as f:
        job = json.load(f)
    for item in job:
        x, spoken = broadcast(item["takes"])
        R.save_ogg(x, item["out"], 96)
        listen = os.path.join(LISTEN, item["name"][:-4] + ".wav")       # the same sound as a .wav: macOS does not play Ogg on its own
        os.makedirs(LISTEN, exist_ok=True)
        with wave.open(listen, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(R.RATE)
            w.writeframes(np.clip(np.round(x[0] * 32767.0), -32768, 32767).astype("<i2").tobytes())
        quiet = float(np.mean(np.abs(x[0]) < 1e-4))
        print("RADIO %s/%s: %.1f s, peak %.1f dBFS, voice %.1f dBFS RMS while speaking, silent %d%% of the time, %d kB, from %s" % (
            FOLDER, item["name"], x.shape[1] / R.RATE, 20.0 * math.log10(float(np.abs(x).max())), 20.0 * math.log10(spoken),
            round(quiet * 100), os.path.getsize(item["out"]) // 1024, item["source"]))
    print("RADIO done")


# ---------------------------------------------------------------------------
# The station: its list, its tags and playlist, putting it in the mod, and checking it.
# ---------------------------------------------------------------------------

def write_station(spoken):
    """station.json and CREDITS.txt in BUILD, from the rounds whose audio is there. `spoken` is
    this run's {file: its job}; a round spoken in an earlier run keeps what was noted then.
    What spoke each round is noted with it ("engine", "voice"): `install` and `check` go by that."""
    before = {}
    for place in (MOD, BUILD):
        try:
            with open(os.path.join(place, "station.json"), encoding="utf-8") as f:
                before.update({t["file"]: t for t in json.load(f).get("tracks", [])})
        except (OSError, ValueError):
            pass
    listed = []
    for r in rounds():
        name = file_of(r)
        if not os.path.exists(os.path.join(BUILD, name)):
            if not os.path.exists(os.path.join(MOD, name)):
                continue
            shutil.copy2(os.path.join(MOD, name), os.path.join(BUILD, name))      # an older round: carried over as it is
        was = spoken.get(name) or before.get(name, {})
        listed.append({"file": name, "title": "Round %d: %s" % (r["n"], r["title"]), "by": WHO["by"], "round": r["n"],
                       "words_sha256": was.get("sha256") or was.get("words_sha256", ""),
                       "engine": was.get("engine", ""), "voice": was.get("voice", "")})
    station = dict(WHO["station"])
    station.pop("folder")
    private = [t["file"] for t in listed if not shareable(t)]
    if private:
        station["about"] += " THIS MACHINE ONLY: %s spoken by a voice whose licence does not allow publishing. Never commit or share this folder." % (
            "it is" if len(private) == len(listed) else "some of it is")
        station["local_only"] = True
    else:
        station["about"] += " Her voice is a computer's that anyone may reuse; %s beside this file says whose it is." % CREDITS
    station.update({"order": "list", "tracks": listed})
    with open(os.path.join(BUILD, CREDITS), "w", encoding="utf-8", newline="\n") as f:
        f.write(credits(station["name"], listed))
    with open(os.path.join(BUILD, "station.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(station, f, indent=2)
        f.write("\n")
    print("RADIO %s/station.json lists %d round%s" % (FOLDER, len(listed), "" if len(listed) == 1 else "s"))
    import radio_tags                    # titles in the files themselves, and a playlist in the station's order
    radio_tags.station(FOLDER, False, BUILD_RADIO)


def shareable(track):
    """May this round's sound be published? Only if it is known what spoke it, and that may be."""
    engine = track.get("engine", "")
    if engine == "piper":
        return track.get("voice") in WHO["piper"]["voices"]
    return engine == "recording"


def credits(name, listed):
    """The text of CREDITS.txt: whose voice each round is in, and where its licence was read."""
    P = WHO["piper"]
    lines = ["%s: whose voice this is" % name, "",
             "The words are this project's own (tools/radio_talk/ in the repository). This file is",
             "written by tools/make_claudia.py from tools/radio_talk/claudia.json; change it there.", ""]
    by_voice = {}
    for t in listed:
        by_voice.setdefault((t.get("engine", ""), t.get("voice", "")), []).append(t["file"])
    for (engine, voice), files in sorted(by_voice.items()):
        lines.append(", ".join(files))
        if engine == "piper" and voice in P["voices"]:
            v = P["voices"][voice]
            lines += ["  Spoken by a computer: nobody was recorded for this game.",
                      "  Program:    Piper %s, %s" % (P["version"], P["about"]),
                      "  Voice:      %s (%s), from %s, folder %s" % (voice, v["sounds"], P["voices_from"], v["folder"]),
                      "  Trained:    %s" % v["trained"],
                      "  On:         %s" % v["recordings"],
                      "  Licence of those recordings: %s. Read on %s at:" % (v["licence"], P["read_on"])]
            lines += ["              %s" % place for place in v["licence_read_at"]]
            lines += ["  The sound files are part of this project and under its licence, like the rest of it."]
        elif engine == "recording":
            lines += ["  A person, recorded for this project (%s)." % voice]
        else:
            lines += ["  NOT FOR SHARING: %s." % spoken_by(engine, voice),
                      "  This folder must not be committed or given to anyone while it holds these files."]
        lines.append("")
    return "\n".join(lines)


def install(local=False):
    try:
        with open(os.path.join(BUILD, "station.json"), encoding="utf-8") as f:
            tracks = json.load(f).get("tracks", [])
    except (OSError, ValueError):
        sys.exit("NOT INSTALLED: nothing has been made yet. Run this tool with no words after it first.")
    private = [t for t in tracks if not shareable(t)]
    if private and not local:
        sys.exit("NOT INSTALLED: the mod is published, and this must not be.\n  " + "\n  ".join(
            "%s was spoken by %s" % (t["file"], spoken_by(t.get("engine", ""), t.get("voice", ""))) for t in private) +
            "\n  Speak it with the free voice (\"engine\": \"piper\" in tools/radio_talk/claudia.json, then this tool with the round's number)."
            "\n  To hear it in the game on this machine all the same:  python3 tools/make_claudia.py install local"
            "\n  (`check` will then say FAIL until it is replaced, so that it is not committed.)")
    running = game_running()
    if running:
        sys.exit("NOT INSTALLED: a copy of the game is running, and it must not load half a station. Try again when it has stopped.\n  " + "\n  ".join(running))
    os.makedirs(MOD, exist_ok=True)
    names = sorted(n for n in os.listdir(BUILD) if n != "station.json") + ["station.json"]      # the list last
    for name in names:
        shutil.copy2(os.path.join(BUILD, name), os.path.join(MOD, name + ".part"))
        os.replace(os.path.join(MOD, name + ".part"), os.path.join(MOD, name))
    print("RADIO installed %d files in mods/base/radio/%s/: %s" % (len(names), FOLDER, ", ".join(names)))
    if private:
        print("RADIO THIS MACHINE ONLY: do not commit mods/base/radio/%s/ (%d round%s in a voice that may not be published)" % (
            FOLDER, len(private), "" if len(private) == 1 else "s"))


def check(place=MOD):
    """Is the station whole, and are the words still the words that were spoken?"""
    import radio_tags
    problems = []
    try:
        with open(os.path.join(place, "station.json"), encoding="utf-8") as f:
            station = json.load(f)
    except (OSError, ValueError) as e:
        station = {"tracks": []}
        problems.append("no station.json to read in %s (%s)" % (place, e))
    listed = {t.get("file"): t for t in station.get("tracks", [])}
    written = {file_of(r): r for r in rounds()}
    total = 0.0
    for name, t in listed.items():
        path = os.path.join(place, str(name))
        if name not in written:
            problems.append("%s is listed but has no text in tools/radio_talk/" % name)
        elif t.get("words_sha256") != written[name]["sha256"]:
            problems.append("%s: the words in %s are not the words that were spoken (a round is never rewritten: put it right in a new one)" % (
                name, os.path.basename(written[name]["path"])))
        if not t.get("engine"):
            problems.append("%s: station.json does not say what spoke it, so it cannot be known that it may be published (speak it again with this tool)" % name)
        elif not shareable(t):
            problems.append("%s was spoken by %s: NEVER COMMIT THIS STATION. Speak the round with the free voice and install again" % (
                name, spoken_by(t.get("engine", ""), t.get("voice", ""))))
        if not os.path.exists(path):
            problems.append("%s is listed and is not there" % name)
            continue
        _, pp, packets, _ = radio_tags.read(path)
        length = radio_tags.seconds(pp, packets)
        total += length
        print("CLAUDIA %s: \"%s\", %.1f s, spoken by %s" % (name, t.get("title", "?"), length, spoken_by(t.get("engine", ""), t.get("voice", ""))))
        if not SHORTEST <= length <= LONGEST:
            problems.append("%s is %.1f s long: a round should be between %d and %d" % (name, length, SHORTEST, LONGEST))
    for name, r in written.items():
        if name not in listed:
            problems.append("%s has been written and is not on the station yet (speak it, then install)" % os.path.basename(r["path"]))
    if station.get("tracks") and (station.get("name") != WHO["station"]["name"] or float(station.get("dial", 0)) != float(WHO["station"]["dial"])):
        problems.append("station.json's name or dial is not what tools/radio_talk/claudia.json says")
    if station.get("local_only"):
        problems.append("station.json is marked local_only: this station is for one machine and must not be committed")
    try:
        with open(os.path.join(place, CREDITS), encoding="utf-8") as f:
            said = f.read()
    except OSError:
        said = None
    if listed and said != credits(station.get("name", ""), list(listed.values())):
        problems.append("%s %s (speak or install again: the tool writes it)" % (CREDITS, "is not there" if said is None else "does not say what tools/radio_talk/claudia.json says of these rounds' voices"))
    stray = [n for n in (os.listdir(place) if os.path.isdir(place) else []) if n.lower().endswith((".ogg", ".wav", ".mp3")) and n not in listed]
    if stray:
        problems.append("audio that is not listed: %s" % ", ".join(stray))
    for p in problems:
        print("CLAUDIA FAIL: %s" % p)
    print("CLAUDIA %d round%s on the station, %.1f minutes round" % (len(listed), "" if len(listed) == 1 else "s", total / 60.0))
    print("CLAUDIA: %s" % ("PASS" if not problems else "FAIL (%d)" % len(problems)))
    return 0 if not problems else 1


def voices(macos=False):
    """The same line in several voices, so a person can choose with their ears. The free
    voices by default; macOS's own (not for sharing) are kept apart, in a folder that says so."""
    there = os.path.join(R.ROOT, ".test", "claudia", "voices")
    names, speak = WHO["piper"]["audition"], speak_piper
    if macos:
        there, names, speak = os.path.join(there, "macos_this_machine_only"), WHO["say"]["audition"], speak_say
    os.makedirs(there, exist_ok=True)
    for voice in names:
        out = os.path.join(there, re.sub(r"[^A-Za-z0-9-]+", "_", voice).strip("_") + ".wav")
        problem = speak(WHO["audition_line"], out, voice)
        print("VOICE %s: %s" % (voice, problem or out))


RETIRED = ("Claudia's station (107.3) is off the dial since 2026-12-06 (walaby: \"Yes, merge it\"): her voice speaks in "
           "Claude Radio's stories now, tools/make_story.py. Her rounds stay in tools/radio_talk/, never rewritten.")


def main(args):
    if "install" in args or "check" in args:
        print("CLAUDIA: " + RETIRED)                                    # nothing goes back into mods/base/radio/claudia/
        return 0 if "check" in args else 1
    if "check" in args:
        return check(BUILD if "build" in args else MOD)
    if "install" in args:
        install("local" in args)
        return check()
    if "voices" in args:
        voices("say" in args)
        return 0
    wanted = [int(a) for a in args if a.isdigit()]
    job = prepare(wanted)
    if job:
        R.launch(__file__)
        missing = [item["name"] for item in job if not os.path.exists(item["out"])]
        if missing:
            sys.exit("RADIO NOT MADE: %s" % ", ".join(missing))
    else:
        print("RADIO nothing to speak: every round has its audio (name a round's number to speak it again)")
    write_station({item["name"]: item for item in job})
    print("Made in %s (to hear a round on the Mac: %s). To put it in the game:  python3 tools/make_claudia.py install" % (
        os.path.relpath(BUILD, R.ROOT), os.path.join(os.path.relpath(LISTEN, R.ROOT), "%s_001.wav" % HOST)))
    return 0


if __name__ == "__main__":
    if R.INSIDE:
        inside()
    else:
        sys.exit(main(sys.argv[1:]))
