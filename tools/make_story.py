"""Claude Radio's stories: the two hosts, Claudia and Claude, telling a part of the making between two songs.

walaby, 2026-12-06: "maybe a collaborative effort on one radio station is better where dev
stories are told between music", then "Yes, merge it". CLAUDE.md, "One radio station", is the
rule; tools/radio_talk/README.md says how the files work.

A story is one script, tools/radio_talk/stories/NNN.txt: a heading (title, written, reads), a
line of three dashes, then the lines, each starting CLAUDIA: or CLAUDE:. This tool speaks each
line in its host's voice (Piper, both: Claudia's from tools/radio_talk/claudia.json, Claude's
from claude.json and made a robot's by its "robot" numbers, as tools/make_claude_radio.py makes
his lines), levels each line to the level a host speaks at, joins them with the voices' pauses
(the same speaker again: claudia.json's pause_s; the other speaker: story.json's turn_s) and
saves one story_NNN.ogg. `install` puts it in mods/base/radio/claude_radio/, notes what was
spoken in tools/radio_talk/stories/spoken.json, and writes the station's list
(tools/make_claude_radio_set.py, write_station) so that a story takes the place of the host's
line between two songs: talk and song still take turns, never two talks in a row.

Nothing is written into mods/ until `install`, and `install` refuses while a copy of the game
with a window runs, or any copy that loads this folder (a copy started --headless on another
folder is a teammate's test: it is said, and not refused for).

Run:  python3 tools/make_story.py              speak every story that has no sound yet, into .test/story/
      python3 tools/make_story.py 3            speak story 3 again (only before it is committed)
      python3 tools/make_story.py install      put what was spoken on the station, and write its list
      python3 tools/make_story.py check        are the station's stories whole, are their words still
                                               the words that were spoken, and do talk and songs take
                                               turns?  Ends RADIO_STORY: PASS or FAIL.
      python3 tools/make_story.py selftest     a made-up story spoken, joined, installed and checked in
                                               the scratchpad, then the check shown to fail on a changed
                                               word and on two talks in a row.  Ends RADIO_STORY: PASS or FAIL.

Like tools/make_claudia.py it runs its second half inside Blender (numpy, Ogg Vorbis), borrows
from that file and tools/make_claude_radio.py, and changes neither.
"""
import glob, hashlib, json, math, os, re, shutil, subprocess, sys, tempfile, wave

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_radio as R

TALK = os.path.join(R.ROOT, "tools", "radio_talk")
STORIES = os.path.join(TALK, "stories")
SPOKEN = os.path.join(STORIES, "spoken.json")
FOLDER = "claude_radio"
STATION = os.path.join(R.OUT, FOLDER)
BUILD = os.path.join(R.ROOT, ".test", "story", "build")
WORK = os.path.join(R.ROOT, ".test", "story", "work")
LISTEN = os.path.join(R.ROOT, ".test", "story", "listen")      # each story as a .wav, to hear on the Mac


def _json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


SET = _json(os.path.join(TALK, "story.json"))
HOSTS = {"CLAUDIA": _json(os.path.join(TALK, "claudia.json")), "CLAUDE": _json(os.path.join(TALK, "claude.json"))}
TALKS = ("host_", "story_")                                    # a track whose file starts so is talk; anything else on the station is a song


# ---------------------------------------------------------------------------
# The scripts. (No numpy here: this half runs anywhere.)
# ---------------------------------------------------------------------------

def file_of(n):
    return "story_%03d.ogg" % n


def read_story(path):
    """{n, path, title, written, reads, lines: [[who, words]], words, sha256}. Raises ValueError on a bad script."""
    with open(path, encoding="utf-8") as f:
        text = f.read().replace("\r\n", "\n")
    head, rule, body = text.partition("\n---\n")
    if not rule:
        raise ValueError("%s: no line of three dashes between the heading and the lines" % path)
    info = {}
    for line in head.splitlines():
        key, colon, value = line.partition(":")
        if colon:
            info[key.strip().lower()] = value.strip()
    for key in ("title", "written", "reads"):
        if not info.get(key):
            raise ValueError("%s: its heading has no %s:" % (path, key))
    lines = []
    for raw in body.splitlines():
        s = raw.strip()
        if not s:
            continue
        m = re.match(r"^(CLAUDIA|CLAUDE):\s*(.*)$", s)
        if m:
            lines.append([m.group(1), m.group(2)])
        elif lines:
            lines[-1][1] += " " + s                                 # a long line may run on to the next
        else:
            raise ValueError("%s: the first line after the dashes should start CLAUDIA: or CLAUDE:" % path)
    lines = [[who, " ".join(words.split())] for who, words in lines]
    if not lines or any(not words for _, words in lines):
        raise ValueError("%s: a line with no words" % path)
    n = int(os.path.basename(path)[:3])
    # What was spoken is who said what, so a heading can be tidied later but not a word.
    spoken = "\n".join("%s: %s" % (who, words) for who, words in lines)
    return {"n": n, "path": path, "title": info["title"], "written": info["written"], "reads": info["reads"], "lines": lines,
            "words": sum(len(w.split()) for _, w in lines), "sha256": hashlib.sha256(spoken.encode("utf-8")).hexdigest()}


def stories(folder=STORIES):
    return [read_story(p) for p in sorted(glob.glob(os.path.join(folder, "[0-9][0-9][0-9].txt")))]


def read_spoken(path=SPOKEN):
    try:
        return _json(path)
    except (OSError, ValueError):
        return {}


# ---------------------------------------------------------------------------
# Where a story goes on the station (tools/make_claude_radio_set.py asks).
# ---------------------------------------------------------------------------

def on_air(station=STATION, spoken_path=SPOKEN):
    """The stories to put on the air, oldest first: spoken, noted in spoken.json and with their sound in
    the station's folder; the newest story.json "on_air" of them."""
    spoken = read_spoken(spoken_path)
    ready = sorted((int(rec["n"]), name, rec) for name, rec in spoken.items() if os.path.exists(os.path.join(station, name)))
    return [(name, rec) for _, name, rec in ready[-int(SET["on_air"]):]] if int(SET["on_air"]) > 0 else []


def place(tracks, station=STATION, spoken_path=SPOKEN):
    """The station's list with the stories in it. `tracks` is (file, draft, title, by) with talk and song taking
    turns, talk first. A story takes the place of a host's line: the first edition's lines (host_NN, which only
    lead into the next song) first, spread evenly; the set's too once there are more stories than those. The
    first track, the line that brings the set round, stays."""
    stories_here = on_air(station, spoken_path)
    if not stories_here:
        return list(tracks)
    talk = [i for i, t in enumerate(tracks) if t[0].startswith(TALKS) and i > 0]
    first = [i for i in talk if re.match(r"^host_\d\d\.ogg$", tracks[i][0])]
    slots = first if len(stories_here) <= len(first) else talk
    if len(stories_here) > len(slots):
        raise ValueError("%d stories and only %d places between songs: lower \"on_air\" in tools/radio_talk/story.json" % (len(stories_here), len(slots)))
    out = list(tracks)
    for k, (name, rec) in enumerate(stories_here):
        i = slots[(k * len(slots)) // len(stories_here)]
        out[i] = (name, None, "Story %d: %s" % (int(rec["n"]), rec["title"]), SET["by"])
    return out


def fields(name, spoken_path=SPOKEN):
    """What station.json says of a story besides its file, title and by."""
    rec = read_spoken(spoken_path).get(name)
    if not rec:
        return {}
    return {"kind": "hosts", "story": int(rec["n"]), "words_sha256": rec["words_sha256"], "voices": rec["voices"]}


# ---------------------------------------------------------------------------
# Speaking (outside Blender): every line to a .wav, in its host's voice.
# ---------------------------------------------------------------------------

def _roots():
    """This checkout, and the main one when this is a second slot's worktree (Piper is fetched once a machine)."""
    roots = [R.ROOT]
    try:
        common = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=R.ROOT,
                                capture_output=True, text=True, timeout=20).stdout.strip()
        if common and os.path.realpath(os.path.dirname(common)) != os.path.realpath(R.ROOT):
            roots.append(os.path.dirname(common))
    except (OSError, subprocess.SubprocessError):
        pass
    return roots


def _piper_dirs():
    return [os.path.join(root, ".test", sub) for root in _roots() for sub in (os.path.join("claudia", "piper"), "piper")]


def piper_python():
    for d in _piper_dirs():
        p = os.path.join(d, "venv", "Scripts", "python.exe") if os.name == "nt" else os.path.join(d, "venv", "bin", "python")
        if os.path.exists(p):
            return p
    return None


def voice_of(who):
    """(voice name, its sha256 in the host's credit, length scale, sentence silence) for CLAUDIA or CLAUDE."""
    P = HOSTS[who]["piper"]
    if who == "CLAUDIA":
        v = P["voice"]
        return v, P["voices"].get(v, {}).get("sha256", ""), float(P["length_scale"]), float(P["sentence_silence_s"])
    return P["voice"], P["sha256"], float(P["length_scale"]) * float(HOSTS["CLAUDE"]["robot"]["pitch"]), float(P["sentence_silence_s"])


_models = {}


def model_of(who):
    """(the .onnx to speak with, or None, why not)."""
    voice, sha, _, _ = voice_of(who)
    if voice in _models:
        return _models[voice]
    found = (None, "the voice %s is not on this machine (tools/radio_talk/README.md, \"Getting the voices\")" % voice)
    if not sha:
        found = (None, "tools/radio_talk/%s.json has no credit for the voice %s" % (who.lower(), voice))
    else:
        for d in _piper_dirs():
            model = os.path.join(d, "voices", voice + ".onnx")
            if os.path.exists(model) and os.path.exists(model + ".json"):
                digest = hashlib.sha256()
                with open(model, "rb") as f:
                    for block in iter(lambda: f.read(1 << 20), b""):
                        digest.update(block)
                found = (model, "") if digest.hexdigest() == sha else (None, "%s is not the file its credit was written for (its sha256 differs)" % model)
                if found[0]:
                    break
    _models[voice] = found
    return found


def speak(who, words, out):
    """One line in its host's voice, to a 16-bit mono .wav. Returns why not, or ""."""
    python = piper_python()
    if not python:
        return "Piper is not on this machine (tools/radio_talk/README.md, \"Getting the voices\")"
    model, problem = model_of(who)
    if problem:
        return problem
    _, _, length, silence = voice_of(who)
    text = out[:-4] + ".txt"
    with open(text, "w", encoding="utf-8") as f:
        f.write(words + "\n")
    try:
        # -I: Piper's Python takes nothing from this folder or the environment; it is given the voice's files by name.
        run = subprocess.run([python, "-I", "-m", "piper", "-m", model, "-c", model + ".json", "-i", text, "-f", out,
                              "--length-scale", str(length), "--sentence-silence", str(silence), "--data-dir", os.path.dirname(model)],
                             cwd=os.path.dirname(out), capture_output=True, text=True, timeout=600)
    except (OSError, subprocess.SubprocessError) as e:
        return "Piper did not run (%s)" % e
    os.remove(text)
    if run.returncode != 0 or not os.path.exists(out) or os.path.getsize(out) < 2000:
        return "Piper failed: " + (run.stderr.strip()[-300:] or "it wrote nothing")
    return ""


def prepare(chosen, build=BUILD, work=WORK):
    """Speaks each chosen story's lines into `work`; returns the job for the second half."""
    os.makedirs(work, exist_ok=True)
    os.makedirs(build, exist_ok=True)
    job = []
    for s in chosen:
        print("STORY %03d.txt: \"%s\", %d lines, %d words" % (s["n"], s["title"], len(s["lines"]), s["words"]))
        lines = []
        for i, (who, words) in enumerate(s["lines"]):
            out = os.path.join(work, "story_%03d_%02d_%s.wav" % (s["n"], i + 1, who.lower()))
            problem = speak(who, words, out)
            if problem:
                raise RuntimeError("story %03d, line %d (%s): NOT MADE (%s)" % (s["n"], i + 1, who, problem))
            lines.append({"who": who, "wav": out})
        job.append({"n": s["n"], "title": s["title"], "name": file_of(s["n"]), "out": os.path.join(build, file_of(s["n"])), "lines": lines,
                    "words_sha256": s["sha256"], "voices": {"CLAUDIA": "Piper's %s" % voice_of("CLAUDIA")[0],
                                                           "CLAUDE": "Piper's %s, made a robot's" % voice_of("CLAUDE")[0]}})
    path = os.path.join(work, "job.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(job, f, indent=1)
    return path


def make(chosen, build=BUILD, work=WORK):
    """Speaks and joins the chosen stories into `build`, and notes each in build/spoken.json. Returns the job."""
    path = prepare(chosen, build, work)
    os.environ["OC_STORY_JOB"] = path
    R.launch(os.path.abspath(__file__))
    job = _json(path)
    missing = [item["name"] for item in job if not os.path.exists(item["out"])]
    if missing:
        raise RuntimeError("RADIO NOT MADE: %s" % ", ".join(missing))
    record = read_spoken(os.path.join(build, "spoken.json"))
    for item in job:
        record[item["name"]] = {"n": item["n"], "title": item["title"], "words_sha256": item["words_sha256"], "voices": item["voices"]}
    with open(os.path.join(build, "spoken.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(record, f, indent=2, sort_keys=True)
        f.write("\n")
    return job


# ---------------------------------------------------------------------------
# The sound (inside Blender): each line levelled, the lines joined with the pauses, saved as Ogg Vorbis.
# ---------------------------------------------------------------------------

def _trim(x):
    import numpy as np
    loud = np.nonzero(np.abs(x) > max(np.abs(x).max() * 0.01, 1e-4))[0]
    if len(loud) == 0:
        raise ValueError("a silent line")
    x = x[max(0, int(loud[0]) - 441):min(len(x), int(loud[-1]) + 2205)].copy()
    x[:441] *= np.linspace(0.0, 1.0, 441)
    x[-2205:] *= np.linspace(1.0, 0.0, 2205)
    return x


def _level(x):
    """The chain every host's voice goes through (make_claude_radio.host_break, make_claudia.broadcast): a 3:1
    compressor over about -20 dBFS, then the level a host speaks at, so the two hosts are as loud as each other."""
    import numpy as np
    import make_claude_radio as C
    x = C.highpass(x, 70.0)
    x = x / np.abs(x).max() * 0.7
    w = 441
    level = np.sqrt(np.maximum(np.convolve(x ** 2, np.ones(w) / w, "same"), 1e-10))
    gain = np.where(level > 0.1, (level / 0.1) ** (1.0 / 3.0 - 1.0), 1.0)
    x = x * np.convolve(gain, np.ones(2205) / 2205.0, "same")
    return x * (10.0 ** (C.HOST_RMS_DB / 20.0) / C.active_rms(x[None, :]))


def inside():
    import numpy as np
    import make_claude_radio as C
    import make_claudia as A
    job = _json(os.environ["OC_STORY_JOB"])
    pause, lead, tail = (float(HOSTS["CLAUDIA"][k]) for k in ("pause_s", "lead_in_s", "tail_s"))
    for item in job:
        parts, before = [np.zeros(int(lead * R.RATE))], None
        for line in item["lines"]:
            x = A.take(line["wav"]) if line["who"] == "CLAUDIA" else _trim(C.robot(C.read_wav(line["wav"])))
            if before is not None:
                parts.append(np.zeros(int((pause if line["who"] == before else float(SET["turn_s"])) * R.RATE)))
            parts.append(_level(x))
            before = line["who"]
        parts.append(np.zeros(int(tail * R.RATE)))
        voice = np.concatenate(parts)
        out = C.ceiling(np.stack([voice, voice]))                      # nothing under them: no bed, no music
        R.save_ogg(out, item["out"], 96)
        os.makedirs(LISTEN, exist_ok=True)
        with wave.open(os.path.join(LISTEN, item["name"][:-4] + ".wav"), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(R.RATE)
            w.writeframes(np.clip(np.round(out[0] * 32767.0), -32768, 32767).astype("<i2").tobytes())
        print("RADIO %s/%s: %.1f s, %d lines, peak %.1f dBFS, voices %.1f dBFS RMS while speaking, %d kB" % (
            FOLDER, item["name"], out.shape[1] / R.RATE, len(item["lines"]), 20.0 * math.log10(float(np.abs(out).max())),
            20.0 * math.log10(C.active_rms(voice[None, :])), os.path.getsize(item["out"]) // 1024))
    print("RADIO done")


# ---------------------------------------------------------------------------
# Putting it on the station, and checking the station.
# ---------------------------------------------------------------------------

def cwd_of(pid):
    """The folder a process was started in (lsof), or "" if it cannot be told."""
    try:
        out = subprocess.run(["lsof", "-a", "-p", str(pid), "-d", "cwd", "-Fn"], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return ""
    return next((l[1:] for l in out.splitlines() if l.startswith("n")), "")


def copies(ps_text, here=R.ROOT, folder_of=cwd_of):
    """(copies of the game that stop an install, teammates' headless tests on other folders that do not).
    A copy with a window stops it wherever it runs (it may be walaby's); a headless one only if it loads this
    folder. A relative --path (the team's tests start with `--path .`) is read from the folder the copy was
    started in; one that cannot be told is taken to be elsewhere."""
    game = re.compile(r"^ *[0-9]+ [^ ]*(/godot|opencity)[^ /]*( |$)", re.I)
    refuse, beside = [], []
    for line in ps_text.splitlines():
        if not game.search(line) or "--editor" in line:
            continue
        m = re.search(r"--path[ =](\S+)", line)
        path = m.group(1) if m else ""
        if path and not os.path.isabs(path):
            start = folder_of(line.split()[0])
            path = os.path.join(start, path) if start else ""
        elsewhere = bool(m) and (not path or os.path.realpath(path) != os.path.realpath(here))
        (beside if elsewhere and "--headless" in line else refuse).append(line.strip()[:110])
    return refuse, beside


def install(build=BUILD, station=STATION, spoken_path=SPOKEN, guard=True, tag=False):
    """Copies the spoken stories into the station, notes them, and writes the station's list. Returns why not, or "".
    The music's tags are left as they are (`tag`): tools/radio_tags.py rewrites every file whose track number moved,
    and seventy re-saved songs in a public repository for a list the game does not read is not worth it."""
    import make_claude_radio_set as S
    made = read_spoken(os.path.join(build, "spoken.json"))
    if not made:
        return "nothing has been spoken yet: run this tool with no words after it first"
    if guard:
        try:
            ps = subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True, timeout=20).stdout
        except (OSError, subprocess.SubprocessError):
            ps = ""
        refuse, beside = copies(ps)
        for line in beside:
            print("RADIO a teammate's headless test on another folder, not refused for: %s" % line)
        if refuse:
            return "a copy of the game is running (with a window, or on this folder), and it must not load half a station:\n  " + "\n  ".join(refuse)
    record = read_spoken(spoken_path)
    for name, rec in sorted(made.items()):
        shutil.copy2(os.path.join(build, name), os.path.join(station, name + ".part"))
        os.replace(os.path.join(station, name + ".part"), os.path.join(station, name))
        record[name] = rec
    os.makedirs(os.path.dirname(spoken_path), exist_ok=True)
    with open(spoken_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(record, f, indent=2, sort_keys=True)
        f.write("\n")
    print("RADIO installed %s in %s" % (", ".join(sorted(made)), os.path.relpath(station, R.ROOT) if station.startswith(R.ROOT) else "the scratchpad"))
    if S.write_station(station, spoken_path, tag) != 0:
        return "the station's list could not be written (SET: FAIL above)"
    return ""


def check(station=STATION, spoken_path=SPOKEN, folder=STORIES, shortest=None, longest=None):
    """Problems with the station's stories and its turns, as a list (empty: all well)."""
    import radio_tags
    shortest = float(SET["shortest_s"] if shortest is None else shortest)
    longest = float(SET["longest_s"] if longest is None else longest)
    problems = []
    spoken = read_spoken(spoken_path)
    try:
        written = {file_of(s["n"]): s for s in stories(folder)}
    except ValueError as e:
        written = {}
        problems.append(str(e))
    for name, s in written.items():
        if name not in spoken:
            problems.append("%03d.txt has been written and is not on the station yet (speak it, then install)" % s["n"])
        elif spoken[name]["words_sha256"] != s["sha256"]:
            problems.append("%03d.txt: its words are not the words that were spoken (a story is never rewritten: put it right in a new one)" % s["n"])
    for name, rec in spoken.items():
        if name not in written:
            problems.append("%s is noted as spoken and has no script in tools/radio_talk/stories/" % name)
        path = os.path.join(station, name)
        if not os.path.exists(path):
            problems.append("%s is noted as spoken and is not in the station's folder" % name)
            continue
        _, pp, packets, _ = radio_tags.read(path)
        length = radio_tags.seconds(pp, packets)
        print("RADIO_STORY %s: \"%s\", %.1f s, %s" % (name, rec.get("title", "?"), length, "; ".join("%s %s" % kv for kv in sorted(rec.get("voices", {}).items()))))
        if not shortest <= length <= longest:
            problems.append("%s is %.1f s long: a story is between %.0f and %.0f" % (name, length, shortest, longest))
    try:
        listed = _json(os.path.join(station, "station.json")).get("tracks", [])
    except (OSError, ValueError) as e:
        listed = []
        problems.append("no station.json to read (%s)" % e)
    if os.environ.get("OC_RADIO_STORY_BREAK") == "1" and len(listed) > 2:   # P100: the first two tracks swapped, so two of a kind meet
        listed = [listed[1], listed[0]] + listed[2:]
    names = [str(t.get("file", "")) for t in listed]
    expected = {name for name, _ in on_air(station, spoken_path)}
    for name in sorted(expected.difference(names)):
        problems.append("%s should be on the air and the station's list does not have it" % name)
    for name in names:
        if name.startswith("story_") and name not in expected:
            problems.append("%s is off the air but on the station's list" % name)
    for t in listed:
        name = str(t.get("file", ""))
        if name.startswith("story_"):
            rec = spoken.get(name)
            if t.get("kind") != "hosts":
                problems.append("%s is not marked as talk (\"kind\": \"hosts\") in station.json" % name)
            if not rec or t.get("words_sha256") != rec["words_sha256"]:
                problems.append("%s: station.json does not carry the words that were spoken" % name)
        if name.startswith("claude_answers_"):
            problems.append("%s is on the list: the answers to Claudia's station left with it" % name)
    talk = [n.startswith(TALKS) for n in names]
    for i in range(1, len(talk)):
        if talk[i] and talk[i - 1]:
            problems.append("two talks in a row at %d and %d: %s, %s" % (i, i + 1, names[i - 1], names[i]))
        elif not talk[i] and not talk[i - 1]:
            problems.append("two songs in a row at %d and %d: %s, %s" % (i, i + 1, names[i - 1], names[i]))
    print("RADIO_STORY %d stor%s on the air among %d tracks, %d written" % (sum(1 for n in names if n.startswith("story_")), "y" if sum(1 for n in names if n.startswith("story_")) == 1 else "ies", len(names), len(written)))
    return problems


def verdict(problems):
    for p in problems:
        print("RADIO_STORY FAIL: %s" % p)
    print("RADIO_STORY: %s" % ("PASS" if not problems else "FAIL (%d)" % len(problems)))
    return 0 if not problems else 1


# ---------------------------------------------------------------------------
# The selftest: everything above, in the scratchpad, and shown to fail.
# ---------------------------------------------------------------------------

TEST_STORY = """title: The selftest's story
written: never: tools/make_story.py writes it into the scratchpad and it is never committed
reads: nothing
---
CLAUDIA: This is a test of the story tool. Nothing in it is true, and nobody will hear it.

CLAUDE: Then I will say it in my best voice anyway.
CLAUDIA: Two lines from me in a row,
  and this one runs on to the next line of the script.
"""


def selftest():
    # Only the scratch station needs a story on the air.
    SET["on_air"] = 1
    results = []

    def case(ok, what):
        results.append(ok)
        print("RADIO_STORY %s: %s" % ("ok  " if ok else "FAIL", what))

    scratch = tempfile.mkdtemp(prefix="oc_story_")
    folder, station, build, work = (os.path.join(scratch, d) for d in ("stories", FOLDER, "build", "work"))
    for d in (folder, station):
        os.makedirs(d)
    with open(os.path.join(folder, "001.txt"), "w", encoding="utf-8") as f:
        f.write(TEST_STORY)
    for name in os.listdir(STATION):                                   # the station as it is, without copying its music
        if name.lower().endswith(".ogg"):
            os.symlink(os.path.join(STATION, name), os.path.join(station, name))
    shutil.copy2(os.path.join(STATION, "station.json"), os.path.join(station, "station.json"))
    spoken_path = os.path.join(folder, "spoken.json")

    s = read_story(os.path.join(folder, "001.txt"))
    case([w for w, _ in s["lines"]] == ["CLAUDIA", "CLAUDE", "CLAUDIA"] and s["lines"][2][1].endswith("next line of the script."),
         "the script read as three lines, the third run on: %s" % [w for w, _ in s["lines"]])
    try:
        job = make([s], build, work)
        made = os.path.exists(os.path.join(build, "story_001.ogg"))
    except (RuntimeError, SystemExit) as e:
        made, job = False, []
        print("RADIO_STORY %s" % e)
    case(made, "spoken in both voices and joined into story_001.ogg")
    if made:
        why = install(build, station, spoken_path, guard=False, tag=False)
        case(why == "", "installed into the scratchpad's copy of the station %s" % (why or ""))
        listed = [t["file"] for t in _json(os.path.join(station, "station.json"))["tracks"]]
        at = listed.index("story_001.ogg") if "story_001.ogg" in listed else -1
        case(at > 0 and not listed[at - 1].startswith(TALKS) and at + 1 < len(listed) and not listed[at + 1].startswith(TALKS),
             "the story is on the list between two songs (%s)" % (" | ".join(listed[at - 1:at + 2]) if at > 0 else "not listed"))
        good = check(station, spoken_path, folder, shortest=3.0)
        case(good == [], "the check passes on it%s" % ("" if not good else ": " + "; ".join(good)))
        # A changed word in the script after it was spoken.
        with open(os.path.join(folder, "001.txt"), "w", encoding="utf-8") as f:
            f.write(TEST_STORY.replace("best voice", "worst voice"))
        bad = check(station, spoken_path, folder, shortest=3.0)
        case(any("not the words that were spoken" in p for p in bad), "the check fails on a changed word: %s" % "; ".join(bad))
        with open(os.path.join(folder, "001.txt"), "w", encoding="utf-8") as f:
            f.write(TEST_STORY)
        # Two talks in a row: the story swapped with the song after it.
        st = _json(os.path.join(station, "station.json"))
        st["tracks"][at], st["tracks"][at + 1] = st["tracks"][at + 1], st["tracks"][at]
        with open(os.path.join(station, "station.json"), "w", encoding="utf-8") as f:
            json.dump(st, f, indent=2)
        bad = check(station, spoken_path, folder, shortest=3.0)
        case(any("two talks in a row" in p for p in bad), "the check fails on two talks in a row: %s" % "; ".join(p for p in bad if "talks" in p))
    else:
        case(False, "installed, listed and checked (not tried: nothing was made)")
    # Which running copies stop an install.
    here = R.ROOT
    window = " 101 /Applications/Godot.app/Contents/MacOS/Godot --path %s" % os.path.join(os.path.dirname(here), "elsewhere")
    mate = " 102 /Applications/Godot.app/Contents/MacOS/Godot --headless --path %s -- --host --port=24601" % os.path.join(os.path.dirname(here), "elsewhere")
    mine = " 103 /Applications/Godot.app/Contents/MacOS/Godot --headless --path %s -- --host" % here
    editor = " 104 /Applications/Godot.app/Contents/MacOS/Godot --editor --path %s" % here
    mine_dot = " 105 /Applications/Godot.app/Contents/MacOS/Godot --headless --path . -- --host"
    mate_dot = " 106 /Applications/Godot.app/Contents/MacOS/Godot --headless --path . -- --host --port=24631"
    started = {"105": here, "106": os.path.join(os.path.dirname(here), "wt_mac4")}
    refuse, beside = copies("\n".join([window, mate, mine, editor, mine_dot, mate_dot]), here, lambda pid: started.get(pid, ""))
    case([l.split()[0] for l in refuse] == ["101", "103", "105"] and [l.split()[0] for l in beside] == ["102", "106"],
         "install refuses for a copy with a window (anywhere) and a headless copy on this folder (by --path, or `--path .` started here), "
         "and only says so for a teammate's headless test elsewhere (refused %s, beside %s)" % ([l.split()[0] for l in refuse], [l.split()[0] for l in beside]))
    shutil.rmtree(scratch, ignore_errors=True)
    print("RADIO_STORY: %s (%d of %d)" % ("PASS" if all(results) else "FAIL", sum(results), len(results)))
    return 0 if all(results) else 1


def main(args):
    if "selftest" in args:
        return selftest()
    if "check" in args:
        return verdict(check())
    if "install" in args:
        why = install()
        if why:
            print("RADIO_STORY NOT INSTALLED: %s" % why)
            return 1
        return verdict(check())
    wanted = [int(a) for a in args if a.isdigit()]
    record = read_spoken(SPOKEN)
    if wanted:
        chosen = [s for s in stories() if s["n"] in wanted]
    else:
        chosen = [s for s in stories() if file_of(s["n"]) not in record and not os.path.exists(os.path.join(BUILD, file_of(s["n"])))]
    if not chosen:
        print("RADIO nothing to speak: every story has its sound (name a story's number to speak it again)")
        return 0
    make(chosen)
    print("Made in .test/story/build/ (to hear one on the Mac: .test/story/listen/). To put it on the station:  python3 tools/make_story.py install")
    return 0


if __name__ == "__main__":
    if R.INSIDE:
        inside()
    else:
        sys.exit(main(sys.argv[1:]))
