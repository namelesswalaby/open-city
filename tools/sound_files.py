#!/usr/bin/env python3
"""Check: every sound file in the base game has a use, every use has a file, and every file has
a line in the credits (pool P88; walaby wants the sounds swappable and modded, so a modder must
be able to trust that a file in mods/base/ is played by something, and that the credits say who
made each one).

Over mods/base/ (a mod of its own is not judged here; tools/sounds.py reports its files):

  F1 missing   each sound a data file (.json, .tscn, .tres under mods/, a station's station.json)
               or a script (core/**/*.gd) names under mods/base/ is on disk, with the same capitals
               (the Mac's drive is case-sensitive). The names are read by tools/sounds.py's
               references(), the same reader its S1 uses. A name only a material makes
               (mods/<mod>/materials/*.json, read by nothing yet: sounds.py's PLANNED) is listed,
               not judged.
  F2 orphan    each .wav, .ogg and .mp3 under mods/base/ is named by one of those. The radio's
               playlist (.m3u8) and host_script.txt do not count: the game reads neither. A file
               kept on purpose with no use is in KEPT below, with why; a kept file that gains a use
               or is gone is a fault too, so the list cannot go stale.
  F3 credit    each file has a line in docs/credits.md, between the two markers of "Every sound
               file", saying which script made it and, for a voice, whose voice; each line there
               names a file that exists; and each line is what --write would write now. A file
               whose maker cannot be found (MAKERS, then a tools/make_*.py that names it) fails:
               nothing ships that the credits cannot account for. A recording (a file named in
               mods/base/sounds/recordings.json, read by tools/sounds.py's recordings()) is credited
               to its source there: who published it, its title, where, its number and its licence.
               A recording named there that is not on disk, or whose source is not in the list's
               "sources" with a maker, a title and a licence, fails. The credits' own list of
               the recordings (under "Sound", between its two markers: one line a source, with the
               files cut from it) is written from the same list, and fails when it is not what
               --write would write now.

    python3 tools/sound_files.py [--write] [--break=missing|orphan|credit|maker|recording]
        --write  writes the credits' table (docs/credits.md, between the markers) and checks
        --break  makes a fault on purpose, which must turn it red: a name in the data with no
                 file (missing), a file on disk nothing names (orphan), the credits' first line
                 dropped (credit), a file no script made (maker), a recording with no source
                 to credit (recording)
Ends SOUND_FILES: PASS or SOUND_FILES: FAIL.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sounds as S  # noqa: E402

ROOT = S.ROOT
BASE = "mods/base/"
CREDITS = "docs/credits.md"
START = "<!-- sound files: written by python3 tools/sound_files.py --write; do not edit by hand -->"
END = "<!-- end of sound files -->"
RSTART = "<!-- recordings: written by python3 tools/sound_files.py --write; do not edit by hand -->"
REND = "<!-- end of recordings -->"

# Files kept with no use, and why. Each one is a question for walaby to settle (delete it, or
# give it a use); until then it is listed here so that a new orphan still fails.
KEPT = {
    "mods/base/sounds/siren_containment.wav":
        "no data file or script names it yet; kept for a use that has not landed (item 825)",
    "mods/base/sounds/smg.wav":
        "no data file or script names it yet; kept for a use that has not landed (item 825)",
    "mods/base/sounds/branches/branches_air.wav":
        "no data file or script names it yet; kept for a use that has not landed (item 825)",
    "mods/base/sounds/branches/branches_birds.wav":
        "no data file or script names it yet; kept for a use that has not landed (item 825)",
    "mods/base/sounds/branches/branches_canopy.wav":
        "no data file or script names it yet; kept for a use that has not landed (item 825)",
    "mods/base/sounds/branches/branches_cup.wav":
        "no data file or script names it yet; kept for a use that has not landed (item 825)",
    "mods/base/sounds/branches/branches_lift.wav":
        "no data file or script names it yet; kept for a use that has not landed (item 825)",
    "mods/base/sounds/branches/branches_motor.wav":
        "no data file or script names it yet; kept for a use that has not landed (item 825)",
    "mods/base/sounds/branches/branches_neighbours.wav":
        "no data file or script names it yet; kept for a use that has not landed (item 825)",
    "mods/base/sounds/branches/branches_service.wav":
        "no data file or script names it yet; kept for a use that has not landed (item 825)",
    "mods/base/sounds/branches/branches_slide.wav":
        "no data file or script names it yet; kept for a use that has not landed (item 825)",
    "mods/base/sounds/branches/branches_water.wav":
        "no data file or script names it yet; kept for a use that has not landed (item 825)",
    "mods/base/radio/claude_radio/host_01.ogg":
        "the first edition's first host line, off the air since the set's last line leads into First Light "
        "(host_script.txt); tools/make_claude_radio.py writes it again whenever the first edition is made",
    "mods/base/radio/claude_radio/host_02.ogg":
        "a host line off the air, a story in its place (host_script.txt); written again by tools/make_claude_radio.py",
    "mods/base/radio/claude_radio/host_13.ogg":
        "a host line off the air, a story in its place (host_script.txt); written again by tools/make_claude_radio.py",
}

HOST_VOICE = "the host's voice is Piper's en_US-norman-medium made a robot's (tools/radio_talk/claude.json)"
STORY_VOICE = ("Claudia's voice is Piper's en_US-ljspeech-high, Claude's en_US-norman-medium "
               "(tools/radio_talk/README.md)")
# (pattern on the path from the root, the script that made it, what else the credit says)
MAKERS = [
    (r"mods/base/radio/[^/]+/host_set_\d\d\.ogg$", "tools/make_claude_radio_set.py", HOST_VOICE),
    (r"mods/base/radio/[^/]+/host_(\d\d|round)\.ogg$", "tools/make_claude_radio.py", HOST_VOICE),
    (r"mods/base/radio/[^/]+/story_\d{3}\.ogg$", "tools/make_story.py", STORY_VOICE),
    (r"mods/base/sounds/announce/[^/]+/[^/]+\.wav$", "tools/make_announcements.py",
     "Claudia's voice, Piper's en_US-ljspeech-high (tools/radio_talk/claudia.json)"),
    (r"mods/base/sounds/voice/[a-z_]+\.wav$", "tools/make_person_lines.py",
     "Piper's en_US-ljspeech-high, made an older woman's (public domain: tools/radio_talk/claudia.json)"),
    (r"mods/base/sounds/branches/branches_[a-z_0-9]+\.wav$", "tools/make_branches_sounds.py", "synthesised"),
    (r"mods/base/sounds/guitar/n\d\.wav$", "tools/make_play_sounds.py", "synthesised (Karplus-Strong)"),
    (r"mods/base/sounds/(armored_diesel|inboard_v8|tiller_skiff|vtol_ducted|siren_containment|m4|place_river_wharf)\.wav$",
     "tools/sounds.py", "a stand-in; the script that wrote it is not in tools/ yet (listed in its KINDS)"),
    (r"mods/base/sounds/metro_(arrive|doors|closing)_(open|under)\.wav$", "tools/make_metro_voice_sounds.py", "synthesised"),
    (r"mods/base/sounds/(impacts/(impact_[a-z]+|ricochet)|bodyfall/bodyfall_(hard|soft|metal)|weapons/casing)_\d\.wav$",
     "tools/make_foley_sounds.py", "synthesised stand-ins (card S01)"),
    (r"mods/base/sounds/materials/metal_break\.wav$", "tools/make_knock_sounds.py", "synthesised stand-in (card B02)"),
]


def maker_of(path):
    for pat, script, more in MAKERS:
        if re.match(pat, path):
            return script, more
    name = os.path.basename(path)
    if "/radio/" in path:
        # a song: its script lists it as "file": "<stem>"
        stem = os.path.splitext(name)[0]
        for f in sorted(os.listdir(os.path.join(ROOT, "tools"))):
            if f.startswith("make_") and f.endswith(".py"):
                with open(os.path.join(ROOT, "tools", f), errors="ignore") as fh:
                    if re.search(r'"file":\s*"%s"' % re.escape(stem), fh.read()):
                        return "tools/" + f, "music synthesised from the notes written in it"
        return "", ""
    g = S.generator_of(name)
    return (g, "synthesised") if g else ("", "")


def exists_exact(path):
    """On disk with these very capitals, whatever the drive."""
    d, name = os.path.split(os.path.join(ROOT, path))
    try:
        return name in os.listdir(d)
    except OSError:
        return False


def credit_line(path, script, more):
    return "- `%s`: `%s`%s" % (path, script, ("; " + more) if more else "")


def recording_line(path, entry):
    """The credit of a recording, or '' when its source does not say who, what and under which licence."""
    src = entry.get("from", {})
    if not (src.get("by") and src.get("title") and src.get("licence")):
        return ""
    where = " (%s %s)" % (src.get("site", ""), src.get("id", "")) if src.get("site") else ""
    return "- `%s`: a recording, not made by a script: cut from \"%s\" by %s%s, %s%s" % (
        path, src["title"], src["by"], where, src["licence"], ("; " + src["note"]) if src.get("note") else "")


def source_lines(rec):
    """The credits' list of recordings: one line a source, with the files cut from it."""
    by = {}
    for path in sorted(rec):
        src = rec[path].get("from", {})
        if src.get("by") and src.get("title") and src.get("licence"):
            by.setdefault(str(rec[path].get("source", "")), []).append(path)
    out = []
    for sid, paths in sorted(by.items(), key=lambda kv: kv[1][0]):
        src = rec[paths[0]]["from"]
        where = " (%s %s)" % (src.get("site", ""), src.get("id", "")) if src.get("site") else ""
        out.append("  - %s, \"%s\"%s, %s%s: %s" % (src["by"], src["title"], where, src["licence"],
                                                 ("; " + src["note"]) if src.get("note") else "",
                                                 ", ".join("`%s`" % p for p in paths)))
    return out


def read_recordings(text):
    """The lines between the recordings' markers, or None when the markers are not there."""
    if RSTART not in text or REND not in text:
        return None
    a = text.index(RSTART) + len(RSTART)
    return [ln for ln in text[a:text.index(REND)].splitlines() if ln.strip()]


def read_section():
    with open(os.path.join(ROOT, CREDITS), encoding="utf-8") as fh:
        text = fh.read()
    if START not in text or END not in text:
        return text, None
    a = text.index(START) + len(START)
    b = text.index(END)
    return text, [ln for ln in text[a:b].splitlines() if ln.startswith("- ")]


def main():
    args = sys.argv[1:]
    write = "--write" in args
    broken = next((a.split("=", 1)[1] for a in args if a.startswith("--break=")), "")
    faults, notes = [], []

    disk = [p for p in S.on_disk() if p.startswith(BASE)]
    refs = S.references("missing" if broken == "missing" else None)
    if broken == "orphan":
        disk.append(BASE + "sounds/nothing_names_me.wav")
    if broken == "maker":
        disk.append(BASE + "sounds/nobody_made_me.wav")
        refs.setdefault(BASE + "sounds/nobody_made_me.wav", []).append("--break=maker")

    # F1: every use has a file
    named = 0
    for path, where in sorted(refs.items()):
        if not path.startswith(BASE):
            continue
        named += 1
        if path in disk and exists_exact(path):
            continue
        if broken != "maker" or not path.endswith("nobody_made_me.wav"):
            if all(S.PLANNED.search(w) for w in where):
                notes.append("planned, not on disk yet: %s (named by %s)" % (path, where[0]))
                continue
            faults.append("F1 missing: %s, named by %s" % (path, ", ".join(sorted(set(where)))))

    # F2: every file has a use
    for path in disk:
        used = path in refs
        if path in KEPT:
            if used:
                faults.append("F2 kept but used now: %s; take it out of KEPT in tools/sound_files.py" % path)
            continue
        if not used:
            faults.append("F2 orphan: %s is named by no data file or script (give it a use, delete it, "
                          "or put it in KEPT with why)" % path)
    for path in KEPT:
        if path not in disk:
            faults.append("F2 kept but gone: %s; take it out of KEPT in tools/sound_files.py" % path)

    # F3: every file has a line in the credits
    want = []
    rec = dict(S.recordings())
    if broken == "recording":
        rec[next(p for p in sorted(disk) if p not in rec)] = {"source": "nobody", "from": {}}
    for path in sorted(rec):
        if path not in disk or not exists_exact(path):
            faults.append("F3 recording gone: %s names %s, which is not on disk" % (S.RECORDINGS, path))
    for path in sorted(disk):
        if path in rec:
            line = recording_line(path, rec[path])
            if line:
                want.append(line)
            else:
                faults.append("F3 recording with no source: %s is in %s, but its source there does not say who "
                              "made it, its title and its licence" % (path, S.RECORDINGS))
            continue
        script, more = maker_of(path)
        if not script:
            faults.append("F3 no maker: %s; no tools/make_*.py names it (add it to MAKERS, or credit "
                          "its maker)" % path)
            continue
        want.append(credit_line(path, script, more))
    want_rec = source_lines(rec)
    if write:
        text, have = read_section()
        if RSTART in text and REND in text:
            a = text.index(RSTART)
            b = text.index(REND) + len(REND)
            text = text[:a] + RSTART + "\n" + "".join(ln + "\n" for ln in want_rec) + REND + text[b:]
            with open(os.path.join(ROOT, CREDITS), "w", encoding="utf-8") as fh:
                fh.write(text)
        text, have = read_section()
        body = START + "\n" + "\n".join(want) + "\n" + END
        if have is None:
            text = text.rstrip("\n") + "\n\n## Every sound file\n\nWhich script made each sound file in " \
                "`mods/base/`, and whose voice speaks it. `tools/sound_files.py` fails when a file has " \
                "no line here, or a line names a file that is gone.\n\n" + body + "\n"
        else:
            a = text.index(START)
            b = text.index(END) + len(END)
            text = text[:a] + body + text[b:]
        with open(os.path.join(ROOT, CREDITS), "w", encoding="utf-8") as fh:
            fh.write(text)
        print("wrote %d lines into %s" % (len(want), CREDITS))
    text, have = read_section()
    have_rec = read_recordings(text)
    if have_rec is None:
        if want_rec:
            faults.append("F3 %s has no list of recordings between its markers (under Sound), and %s names %d" % (
                CREDITS, S.RECORDINGS, len(want_rec)))
    elif have_rec != want_rec:
        faults.append("F3 the credits' list of recordings is out of date (run python3 tools/sound_files.py --write)")
    if have is None:
        faults.append("F3 %s has no section between the markers; run python3 tools/sound_files.py --write" % CREDITS)
        have = []
    if broken == "credit" and have:
        have = have[1:]
    have_by = {}
    for ln in have:
        m = re.match(r"- `([^`]+)`", ln)
        if m:
            have_by[m.group(1)] = ln
    want_by = {re.match(r"- `([^`]+)`", ln).group(1): ln for ln in want}
    for path, ln in sorted(want_by.items()):
        if path not in have_by:
            faults.append("F3 no credit: %s has no line in %s (run python3 tools/sound_files.py --write)" % (path, CREDITS))
        elif have_by[path] != ln:
            faults.append("F3 credit out of date: %s (run python3 tools/sound_files.py --write)" % path)
    for path in sorted(have_by):
        if path not in disk:
            faults.append("F3 credit for a file that is gone: %s" % path)

    if notes:
        print("  planned, not on disk yet (named only by a material, read by nothing yet): %d, the first %s"
              % (len(notes), notes[0].split(": ", 1)[1]))
    for p in sorted(KEPT):
        print("  kept with no use: %s (%s)" % (p, KEPT[p]))
    for f in faults:
        print("  FAULT " + f)
    print("files %d, names under mods/base %d, credited %d, kept %d, planned %d, faults %d"
          % (len(disk), named, len(have_by), len(KEPT), len(notes), len(faults)))
    print("SOUND_FILES: %s" % ("FAIL" if faults else "PASS"))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
