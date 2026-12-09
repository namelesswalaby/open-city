"""The metro's announcements, spoken in Claudia's voice (item 323; walaby, 2026-12-08: "maybe use the
Claudia voice for station alerts?").

core/metro_voice.gd says, after its chimes, one file per line and station: on the platform
arriving_<station>_<leg> ("The train to {to} is now arriving.") and stand_clear; inside the car
next_<station>, this_<station> and terminates. This tool works out every key of every ride from
the maps' lines (mods/base/maps/*.json, joined into rides as core/lines.gd's _join joins them)
and the words from the line kind's voice.spoken (mods/base/lines/<kind>.json), and speaks each
with Piper in Claudia's voice (tools/radio_talk/claudia.json; tools/make_story.py's speak, the
radio's own; never a voice built into macOS or Windows) into

    mods/base/sounds/announce/<ride>/<key>.wav     each a swappable file: a recording may replace it
    mods/base/sounds/announce/announce.json        every key's words, and whether it was spoken

A file whose words have not changed is not spoken again. A modder's recording put in place of a
file is left alone (its words in announce.json still say what it should say).

Run:  python3 tools/make_announcements.py            speak what is missing or stale (needs Piper:
                                                     tools/radio_talk/README.md, "Getting the voices")
      python3 tools/make_announcements.py words      write announce.json's words only (no Piper)
      python3 tools/make_announcements.py check      every key of every ride has its file and its
                                                     words are today's; ends ANNOUNCE: PASS or FAIL
      ... check --break=missing                      the made fault: one file counted as missing
"""
import array, hashlib, json, os, sys, wave

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "mods", "base")
JOIN_GAP = 0.5                      # core/lines.gd, JOIN_GAP
DEFAULT_SPOKEN = {"folder": "sounds/announce",      # core/metro_voice.gd, DEFAULT["spoken"]
                  "arriving": "The train to {to} is now arriving.", "stand_clear": "Please stand clear of the doors.",
                  "next": "The next station is {name}.", "this": "This is {name}.", "terminates": "This train terminates here."}


def _json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def kinds():
    out = {}
    folder = os.path.join(BASE, "lines")
    for name in sorted(os.listdir(folder)):
        if name.endswith(".json"):
            d = _json(os.path.join(folder, name))
            out[d.get("id", name[:-5])] = d
    return out


def spoken_of(form):
    sp = dict(DEFAULT_SPOKEN)
    v = form.get("voice", {}) if isinstance(form, dict) else {}
    if isinstance(v.get("spoken"), dict):
        sp.update(v["spoken"])
    return sp


def rides(maps=None):
    """{ride: {"kind", "stations": [{name, title}] in order along it}} for every map, as core/lines.gd joins them."""
    out = {}
    for path in maps or sorted(os.path.join(BASE, "maps", f) for f in os.listdir(os.path.join(BASE, "maps")) if f.endswith(".json")):
        recs = [r for r in _json(path).get("lines", []) if isinstance(r, dict) and r.get("name")]
        lst = {r["name"]: r for r in recs}
        # the run's places are [x, z, y]
        ends = {n: (r["run"][0], r["run"][-1]) for n, r in lst.items()}
        nxt, aft = {}, {}
        for a in lst:
            e = ends[a][1]
            for b in lst:
                if b == a or b in aft or a in nxt or lst[b].get("kind") != lst[a].get("kind"):
                    continue
                p = ends[b][0]
                if ((p[0] - e[0]) ** 2 + (p[1] - e[1]) ** 2) ** 0.5 <= JOIN_GAP and abs(p[2] - e[2]) <= JOIN_GAP:
                    nxt[a] = b
                    aft[b] = a
        for a in lst:
            if a in aft:
                continue
            parts = [a]
            while parts[-1] in nxt and nxt[parts[-1]] not in parts:
                parts.append(nxt[parts[-1]])
            stations = []
            for part in parts:
                for s in sorted(lst[part].get("stations", []), key=lambda s: int(s.get("at", 0))):
                    stations.append({"name": str(s["name"]), "title": str(s.get("title", s["name"]))})
            out[a] = {"kind": str(lst[a].get("kind", "")), "stations": stations}
    return out


def keys_of(ride, sp):
    """[(key, words)] for a ride, as core/metro_voice.gd's keys_of and key_words make them."""
    st = ride["stations"]
    if not st:
        return []
    hi, lo = st[-1], st[0]
    out = [("stand_clear", sp["stand_clear"]), ("terminates", sp["terminates"])]
    for s in st:
        out.append(("next_" + s["name"], sp["next"].replace("{name}", s["title"])))
        out.append(("this_" + s["name"], sp["this"].replace("{name}", s["title"])))
        for leg in ("out", "back"):
            end = hi if leg == "out" else lo
            if end["name"] == s["name"]:
                end = lo if leg == "out" else hi
            out.append(("arriving_%s_%s" % (s["name"], leg), sp["arriving"].replace("{to}", end["title"])))
    return out


def plan():
    """[(ride, key, words, path)] for everything that should be spoken."""
    ks = kinds()
    out = []
    for name, ride in rides().items():
        form = ks.get(ride["kind"]) or ks.get(ride["kind"].split(":")[-1], {})
        sp = spoken_of(form)
        folder = os.path.join(BASE, *sp["folder"].split("/"))
        for key, words in keys_of(ride, sp):
            out.append((name, key, words, os.path.join(folder, name, key + ".wav")))
    return out


def manifest_path():
    return os.path.join(BASE, *DEFAULT_SPOKEN["folder"].split("/"), "announce.json")


def read_manifest():
    p = manifest_path()
    return _json(p) if os.path.exists(p) else {}


def write_manifest(m):
    os.makedirs(os.path.dirname(manifest_path()), exist_ok=True)
    with open(manifest_path(), "w", encoding="utf-8", newline="\n") as f:
        json.dump(m, f, indent=1, sort_keys=True)
        f.write("\n")


def sha(words, voice):
    return hashlib.sha256(("%s|%s" % (voice, words)).encode("utf-8")).hexdigest()[:16]


def finish(src, dst):
    """Piper's .wav, its silence trimmed, faded and brought to a peak of -3 dBFS, as 16-bit mono."""
    with wave.open(src, "rb") as w:
        rate, width, ch = w.getframerate(), w.getsampwidth(), w.getnchannels()
        raw = w.readframes(w.getnframes())
    if width != 2 or ch != 1:
        raise RuntimeError("Piper wrote %d-byte, %d-channel sound; 16-bit mono was expected" % (width, ch))
    x = array.array("h", raw)
    peak = max(1, max(abs(v) for v in x))
    loud = [i for i, v in enumerate(x) if abs(v) > peak * 0.01]
    a, b = max(0, loud[0] - rate // 100), min(len(x), loud[-1] + rate // 5)
    x = x[a:b]
    gain = 0.708 * 32767 / peak
    fade = rate // 100
    n = len(x)
    y = array.array("h", (int(max(-32768, min(32767, round(v * gain * min(1.0, i / fade, (n - 1 - i) / fade))))) for i, v in enumerate(x)))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with wave.open(dst, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(y.tobytes())


def make(words_only=False):
    import make_story as S
    voice = "Piper's %s" % S.voice_of("CLAUDIA")[0]
    m = read_manifest()
    work = os.path.join(ROOT, ".test", "announce")
    os.makedirs(work, exist_ok=True)
    made = kept = owed = 0
    why = ""
    for ride, key, words, path in plan():
        entry = m.setdefault(ride, {}).get(key, {})
        fresh = entry.get("words") == words and entry.get("spoken") == sha(words, voice) and os.path.exists(path)
        if fresh:
            kept += 1
            continue
        if words_only or why:
            m[ride][key] = {"words": words, "spoken": entry.get("spoken", "") if entry.get("words") == words else ""}
            owed += 0 if os.path.exists(path) and entry.get("words") == words else 1
            continue
        tmp = os.path.join(work, "%s__%s.wav" % (ride, key))
        problem = S.speak("CLAUDIA", words, tmp)
        if problem:
            why = problem
            m[ride][key] = {"words": words, "spoken": ""}
            owed += 1
            continue
        finish(tmp, path)
        os.remove(tmp)
        m[ride][key] = {"words": words, "spoken": sha(words, voice)}
        made += 1
        print("ANNOUNCE %s/%s: \"%s\"" % (ride, key, words))
    for ride in list(m):       # keys and rides no longer in the data
        want = {k for r, k, _, _ in plan() if r == ride}
        for k in list(m[ride]):
            if k not in want:
                del m[ride][k]
        if not m[ride]:
            del m[ride]
    write_manifest(m)
    print("ANNOUNCE: %d spoken, %d kept, %d owed%s" % (made, kept, owed, (" (%s)" % why) if why else ""))
    return 0 if owed == 0 or words_only else 1


def check(broken=False):
    m = read_manifest()
    bad = []
    rows = plan()
    rides_seen = sorted({r for r, _, _, _ in rows})
    for i, (ride, key, words, path) in enumerate(rows):
        entry = m.get(ride, {}).get(key)
        if entry is None:
            bad.append("%s/%s is not in announce.json (run the tool)" % (ride, key))
        elif entry.get("words") != words:
            bad.append("%s/%s: announce.json says \"%s\", the data \"%s\" (stale: run the tool)" % (ride, key, entry.get("words"), words))
        if not os.path.exists(path) or (broken and i == 0):
            bad.append("%s/%s.wav missing" % (ride, key))
    missing = sum(1 for b in bad if b.endswith("missing"))
    print("ANNOUNCE check: %d rides (%s), %d keys, %d files missing" % (len(rides_seen), ", ".join(rides_seen), len(rows), missing))
    for b in bad[:8]:
        print("  " + b)
    print("ANNOUNCE: %s" % ("PASS" if not bad and rows else "FAIL (%d)" % len(bad)))
    return 0 if not bad and rows else 1


def main(args):
    if args[:1] == ["check"]:
        return check("--break=missing" in args)
    if args[:1] == ["words"]:
        return make(words_only=True)
    return make()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
