#!/usr/bin/env python3
"""Are the committed files what their makers write today? (On main 34c704715, tools/make_oxgate_streets.py and
tools/make_oxgate_edge.py each said PASS and yet rewrote 82 committed scenes: the scenes lagged their own makers and
nothing said so.)

    python3 tools/check_makers_clean.py                    every maker in RUN, in that order, in a copy of HEAD
    python3 tools/check_makers_clean.py --rev=<commit>     the same on that commit, with these lists
    python3 tools/check_makers_clean.py --only=<maker>     only that maker (make_film.py or make_film; several with commas;
                                                           one town's plan as make_town_plan.py:oxgate)
    python3 tools/check_makers_clean.py --skip-missing     a maker needing a module this Python lacks (numpy, Pillow) is not run
                                                           and named, and the last line says PASS, PARTIAL, never a plain PASS
    python3 tools/check_makers_clean.py --break=scene      the made fault: after the makers, one committed scene in the copy
                                                           is changed by one character; it must FAIL and name that file
    python3 tools/check_makers_clean.py --limit=S --total=S  one maker's time limit and the whole run's, in seconds
                                                           (default 600 and 5400; neither is measured yet)
    python3 tools/check_makers_clean.py --keep             leaves the copy in place and says where (removed otherwise, pass or fail)
    python3 tools/check_makers_clean.py --list             prints RUN and SKIP and runs nothing
    python3 tools/check_makers_clean.py --selftest         KNOWN_LAG and DO_NOT_COMMIT judged on made-up lag, seven cases
                                                           (MAKERS_CLEAN selftest: PASS); --break=known and --break=dnc, each
                                                           table not read, must each FAIL

Known lag (Emmett's rulings, 2026-12-24): a file in KNOWN_LAG, under its maker, is printed as KNOWN LAG and not failed; a
file of that maker not listed fails, and so does a listed one that no longer lags. The Branches' three makers are run and
shown under DO NOT COMMIT: their lag on branches_e1, e4, w1 and w4 is known, any other file they would change fails.

Refuses (exit 2, one line) when this folder has changes to tracked files. The makers run in a copy: `git worktree add
--detach` of HEAD (or --rev) into a folder under $TMPDIR (on Windows never on C:: this repository's .test/tmp instead,
as tools/prepush_checks.py does), removed afterwards, pass or fail, with `git worktree prune`. A worktree, not `git
archive`, because the copy is then a checkout git can compare at once (`git status`, `git diff --numstat`), made with
this repository's own line-ending rules (.gitattributes); and no maker needs a file git ignores: none reads .godot/ or
the pictures Godot unpacks in mods/base/models/, and what they write under .test/ is made in the copy's own .test/.
The caller's tree is never written; git's own list of worktrees gets a line while it runs.

Each maker runs as its own process, at low priority (nice 10; idle priority on Windows), with this Python, from the
copy's root, within --limit and the whole run within --total; one that runs over is stopped by its process id (its
process group on a Mac or Linux, `taskkill /PID <id> /T` on Windows), never by a program's name. After each maker the
copy's changed files (tracked, untracked and deleted) are read again, so each change is put to the maker that made it.

FAIL when a maker exits non-zero, prints a FAIL line or a Traceback, runs over its limit, or needs a module this
Python lacks (named: a maker that cannot run is not a pass); when any committed file in the copy differs from the
commit at the end (each named under its maker, with `git diff --numstat`'s lines added and taken out; a file no
commit holds is named as new); or when a tools/make_*.py is in neither list below (a new maker must be put in one).
Ends MAKERS_CLEAN: PASS (n makers run, m skipped) or MAKERS_CLEAN: FAIL (...); exit 0 on PASS, 1 on FAIL.
"""
import hashlib
import importlib.util
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NP = ("numpy", "PIL.Image")

# (name, its switches, the modules it needs beyond the standard library). In this order: the layout, then the map
# (make_map.py writes city.json and then region.json through make_region.write()), then what reads them, then the
# painting of Oxgate's blocks and its window list, then sounds and pictures, and the map once more at the end, because
# tools/make_oxgate_streets.py writes tools/map_sections.json, which tools/make_region.py reads.
RUN = [
    ("make_layout.py", [], ()),
    ("make_map.py", [], ()),
    ("make_town_plan.py:oxgate", ["oxgate"], ()),
    ("make_town_plan.py:damhead", ["damhead"], ()),
    ("make_bank.py", [], ()),
    ("make_car_dealer.py", [], ()),
    ("make_mall.py", [], ()),
    ("make_motel.py", [], ()),
    ("make_megacorp.py", [], ()),
    ("make_pharma_works.py", [], ()),
    ("make_mrmc.py", [], ()),
    ("make_prison.py", [], ()),
    ("make_old_city.py", [], ()),
    ("make_old_pit.py", [], ()),
    ("make_omni_mart.py", [], ()),
    ("make_green_blocks.py", [], ()),
    ("make_house.py", [], ()),
    ("make_ferry.py", [], ()),
    ("make_dry_wall.py", [], ()),
    ("make_quarry_works.py", [], ()),
    ("make_quarry_pit.py", [], ()),
    ("make_stanehollow_chapel.py", [], ()),
    ("make_stanehollow_pub.py", [], ()),
    ("make_stanehollow_station.py", [], ()),
    ("make_stanehollow_quarry_station.py", [], ()),
    ("make_stanehollow_works_shops.py", [], ()),
    ("make_stone_farm.py", [], ()),
    ("make_stone_row.py", [], ()),
    ("make_branches.py", [], ()),
    ("make_branches_spans.py", [], ()),
    ("make_branches_faces.py", [], ()),
    ("make_oxgate.py", [], ()),
    ("make_oxgate_flats.py", [], ()),
    ("make_oxgate_crossroads.py", [], ()),
    ("make_oxgate_hospital.py", [], ()),
    ("make_oxgate_main.py", [], ()),
    ("make_oxgate_college.py", [], ()),
    ("make_oxgate_edge.py", [], ()),
    ("make_oxgate_highway.py", [], ()),
    ("make_oxgate_downtown.py", [], ()),
    ("make_oxgate_county.py", [], ()),
    ("make_oxgate_campus.py", [], ()),
    ("make_oxgate_quad.py", [], ()),
    ("make_oxgate_east.py", [], ()),
    ("make_oxgate_streets.py", [], ()),
    ("make_oxgate_lakeside.py", [], ()),
    ("make_oxgate_south.py", [], ()),
    ("make_oxgate_works_west.py", [], ()),
    ("make_oxgate_river.py", ["--write"], ()),
    ("make_oxgate_arm.py", ["--write"], ()),
    ("make_oxgate_arm_bridges.py", ["--write"], ()),
    ("oxgate_painted.py", [], NP),
    ("make_painted_json.py", [], NP),
    ("oxgate_town_doors.py", [], ()),
    ("make_announcements.py:words", ["words"], ()),
    ("make_sounds.py", [], ()),
    ("make_car_sounds.py", [], ()),
    ("make_borg_v8.py", [], ()),
    ("make_police_v8.py", [], ()),
    ("make_truck_diesel.py", [], ()),
    ("make_beam_sound.py", [], ()),
    ("make_lockon_sound.py", [], ()),
    ("make_home_hull_sound.py", [], ()),
    ("make_knock_sounds.py", [], ()),
    ("make_shop_bell_sound.py", [], ()),
    ("make_foley_sounds.py", [], ()),
    ("make_step_sounds.py", [], ()),
    ("make_place_sounds.py", [], ()),
    ("make_branches_sounds.py", [], ()),
    ("make_play_sounds.py", [], ()),
    ("make_metro_voice_sounds.py", [], ()),
    ("make_train_sounds.py", [], ()),
    ("make_weather_sounds.py", [], ()),
    ("make_mill_sounds.py", [], ()),
    ("make_mill_drive_sounds.py", [], ()),
    ("make_quarry_drive_sounds.py", [], ()),
    ("make_film.py", [], ()),
    ("make_posters.py", [], ("PIL.Image",)),
    ("make_region.py:again", [], ()),
]

# Never run here, each for its reason: printed every run.
SKIP = {
    "make_airport.py": "an old JSON block maker: what it writes may be edited by hand afterwards (its own words), so a difference is no fault of the maker",
    "make_blocks.py": "an old JSON block maker: what it writes may be edited by hand afterwards (its own words)",
    "make_civic.py": "an old JSON block maker: what it writes may be edited by hand afterwards (its own words)",
    "make_districts.py": "an old JSON block maker: what it writes may be edited by hand afterwards (its own words)",
    "make_uplands.py": "an old JSON block maker: what it writes may be edited by hand afterwards (its own words)",
    "make_boat_sound.py": "needs Blender: it runs itself inside Blender for numpy and Ogg Vorbis",
    "make_skateboard_sounds.py": "needs Blender: it runs itself inside Blender for numpy and Ogg Vorbis",
    "make_radio.py": "needs Blender: it runs itself inside Blender for numpy and Ogg Vorbis",
    "make_claude_radio.py": "needs a speech engine (Piper) for the host's lines; Claude Radio is off the dial (Iteration 945)",
    "make_claude_radio_2.py": "needs a speech engine for the host's lines; Claude Radio is off the dial (Iteration 945)",
    "make_claude_radio_3.py": "needs a speech engine for the host's lines; Claude Radio is off the dial (Iteration 945)",
    "make_claude_radio_set.py": "needs a speech engine for the host's lines; Claude Radio is off the dial (Iteration 945)",
    "make_claude_radio_4.py": "writes a draft into .test/ only: no committed file",
    "make_claudia.py": "needs Piper and Godot; speaks into .test/ until asked to put a round in place",
    "make_story.py": "needs Piper and Godot; speaks into .test/ until `install`",
    "make_compare.py": "pictures side by side from .test/ folders named on its command line: no committed file",
    "make_oxgate_water.py": "writes no file: tools/make_region.py reads its tables (its own check is the sweep's oxgate_water)",
    "make_oxgate_bigriver.py": "writes no file: tools/make_region.py reads its tables (its own check is the sweep's oxgate_bigriver)",
    "make_lockdown_cue.py": "its file, mods/base/sounds/lockdown_cue.wav, has never been committed (the cue the game plays is "
                            "lockon.wav, tools/make_lockon_sound.py): run, it would only add a file; whether to retire it is not this check's call",
}

# Run, but not every part of it: printed every run, so nobody takes it for the whole.
PART = {
    "make_announcements.py": "only `words` (announce.json); speaking the .wav files needs Piper",
    "make_oxgate_arm_bridges.py": "only --write (the bridges' scenes); --write-look puts a look into ways_look.json once, when a piece of water lands",
    "make_oxgate_streets.py": "not --lots: tools/oxgate_streets/lots.json is kept once on purpose (its own words)",
}

# Committed files known to lag their maker, by Emmett's rulings of 2026-12-24 (E): shown as KNOWN LAG and not failed, but
# only those very files. A file of the same maker not listed still fails, and so does a listed file that no longer lags
# ("take it off KNOWN_LAG"). "files" are the paths; where they were not yet written down, "count" alone holds them until a
# run prints the paths to copy in (MAKERS_CLEAN prints them, ready): a count is matched exactly, more or fewer fails.
AFTER_CORE = "after the core"
MAINS_82 = "Mark's scenes remake, after its 82"
KNOWN_LAG = {
    "make_prison.py": {"count": 20, "files": ["mods/base/blocks/prison_a1.tscn", "mods/base/blocks/prison_a2.tscn", "mods/base/blocks/prison_b1.tscn", "mods/base/blocks/prison_b2.tscn", "mods/base/blocks/prison_b3.tscn", "mods/base/blocks/prison_b4.tscn", "mods/base/blocks/prison_c1.tscn", "mods/base/blocks/prison_c2.tscn", "mods/base/blocks/prison_c3.tscn", "mods/base/blocks/prison_c4.tscn", "mods/base/blocks/prison_d1.tscn", "mods/base/blocks/prison_d2.tscn", "mods/base/blocks/prison_d3.tscn", "mods/base/blocks/prison_d4.tscn", "mods/base/blocks/prison_e1.tscn", "mods/base/blocks/prison_e2.tscn", "mods/base/blocks/prison_e3.tscn", "mods/base/blocks/prison_e4.tscn", "mods/base/blocks/prison_f3.tscn", "mods/base/blocks/prison_f4.tscn"], "reason": "stale prison squares; remade " + AFTER_CORE},
    "make_town_plan.py:damhead": {"count": 1, "files": ["art/map/plan_damhead.svg"], "reason": "Damhead's plan drawing; remade " + AFTER_CORE},
    "make_omni_mart.py": {"count": 1, "files": ["mods/base/blocks/omni_mart_quarry_road.tscn"], "reason": "the quarry road's filling station; remade " + AFTER_CORE},
    "make_stanehollow_station.py": {"count": 1, "files": ["mods/base/blocks/stanehollow_station.tscn"], "reason": "Stanehollow's station; remade " + AFTER_CORE},
    "make_oxgate_main.py": {"count": 16, "files": ["mods/base/blocks/oxgate_main_10s.tscn", "mods/base/blocks/oxgate_main_15n.tscn", "mods/base/blocks/oxgate_main_1n.tscn", "mods/base/blocks/oxgate_main_1s.tscn", "mods/base/blocks/oxgate_main_2n.tscn", "mods/base/blocks/oxgate_main_2s.tscn", "mods/base/blocks/oxgate_main_3n.tscn", "mods/base/blocks/oxgate_main_3s.tscn", "mods/base/blocks/oxgate_main_4n.tscn", "mods/base/blocks/oxgate_main_4s.tscn", "mods/base/blocks/oxgate_main_5n.tscn", "mods/base/blocks/oxgate_main_5s.tscn", "mods/base/blocks/oxgate_main_6n.tscn", "mods/base/blocks/oxgate_main_6s.tscn", "mods/base/blocks/oxgate_main_7n.tscn", "mods/base/blocks/oxgate_main_7s.tscn"], "reason": "Push Main Street's own landing: painted garages and back yards, walked and pictured; the four near wide yards first"},
    "make_oxgate_county.py": {"count": 2, "files": ["mods/base/blocks/oxgate_county_75_81.tscn", "mods/base/blocks/oxgate_county_77_82.tscn"], "reason": MAINS_82},
    "make_town_plan.py:oxgate": {"count": 1, "files": ["art/map/plan_oxgate.svg"], "reason": MAINS_82},
}

# Makers that are run and shown, whose output must not be committed (Emmett, 2026-12-24 (E)): what they would change in
# DO_NOT_COMMIT_FILES counts as known lag; any other file they would change fails.
DO_NOT_COMMIT_WHY = "would strip the trail access and paving Windows 542 added by hand to branches_e1, e4, w1 and w4; until the makers write them"
DO_NOT_COMMIT = ("make_branches.py", "make_branches_spans.py", "make_branches_faces.py")
DO_NOT_COMMIT_FILES = ["mods/base/blocks/branches_%s.tscn" % s for s in ("e1", "e4", "w1", "w4")]


def judge(by, ran, known=None, dnc=None):
    """by: {maker: [paths it would change]}; ran: the makers that ran. ([faults], [lines to print]) of the lag against
    KNOWN_LAG and DO_NOT_COMMIT (or the tables given, for --selftest)."""
    known = KNOWN_LAG if known is None else known
    dnc = DO_NOT_COMMIT if dnc is None else dnc
    faults, lines = [], []
    for maker, paths in sorted(by.items()):
        if maker in dnc:
            lines.append("MAKERS_CLEAN DO NOT COMMIT %s: its output must not be committed: %s" % (maker, DO_NOT_COMMIT_WHY))
            ok = [p for p in paths if p in DO_NOT_COMMIT_FILES]
            for p in ok:
                lines.append("    KNOWN LAG %s" % p)
            for p in paths:
                if p not in ok:
                    faults.append("%s (do not commit) would change %s too, which is not one of its four known files" % (maker, p))
        elif maker in known:
            e = known[maker]
            if e["files"]:
                for p in paths:
                    if p in e["files"]:
                        lines.append("MAKERS_CLEAN KNOWN LAG %s: %s (%s)" % (maker, p, e["reason"]))
                    else:
                        faults.append("%s would change %s, which KNOWN_LAG does not hold" % (maker, p))
                for p in e["files"]:
                    if p not in paths:
                        faults.append("%s no longer lags %s: take it off KNOWN_LAG" % (maker, p))
            elif len(paths) == e["count"]:
                lines.append("MAKERS_CLEAN KNOWN LAG %s: %d files, held by count until their paths are written in (%s); paste into its \"files\":" % (maker, len(paths), e["reason"]))
                lines.append("        " + ", ".join('"%s"' % p for p in sorted(paths)))
            else:
                faults.append("%s would change %d files, and KNOWN_LAG holds %d of it by count: %s" % (maker, len(paths), e["count"], ", ".join(sorted(paths)[:5])))
        else:
            faults.append("%s would change %d committed file%s" % (maker, len(paths), "" if len(paths) == 1 else "s"))
    for maker, e in sorted(known.items()):
        if maker in ran and maker not in by:
            faults.append("%s changes none of its %d known files now: take it off KNOWN_LAG" % (maker, len(e["files"]) or e["count"]))
    if dnc and "make_branches.py" in ran:                 # (the one of the three that writes the four blocks)
        seen = {p for m in dnc for p in by.get(m, [])}
        for p in DO_NOT_COMMIT_FILES:
            if p not in seen:
                faults.append("%s no longer lags the Branches' makers: take it off DO_NOT_COMMIT_FILES" % p)
    return faults, lines


def selftest():
    """MAKERS_CLEAN selftest: PASS when judge() keeps the known lag known and fails the rest. --break=known (KNOWN_LAG not
    read) and --break=dnc (DO_NOT_COMMIT not read) must each FAIL."""
    brk = arg("--break", "")
    known = {} if brk == "known" else KNOWN_LAG
    dnc = () if brk == "dnc" else DO_NOT_COMMIT
    prison = ["mods/base/blocks/prison_x%d.tscn" % i for i in range(20)]
    base = {"make_omni_mart.py": ["mods/base/blocks/omni_mart_quarry_road.tscn"], "make_prison.py": prison,
            "make_branches.py": list(DO_NOT_COMMIT_FILES)}
    cases = [
        ("the known lag alone passes", dict(base), set(base), 0),
        ("a new file of a known maker fails", dict(base, **{"make_omni_mart.py": base["make_omni_mart.py"] + ["mods/base/blocks/omni_mart_2.tscn"]}), set(base), 1),
        ("a known file that no longer lags fails", {k: v for k, v in base.items() if k != "make_omni_mart.py"}, set(base), 1),
        ("one more than a count fails", dict(base, **{"make_prison.py": prison + ["mods/base/blocks/prison_y.tscn"]}), set(base), 1),
        ("a do-not-commit maker's four files are known", dict(base), set(base), 0),
        ("a do-not-commit maker's other file fails", dict(base, **{"make_branches.py": ["mods/base/blocks/branches_e2.tscn"]}), set(base), 1),
        ("an unlisted maker fails", dict(base, **{"make_mall.py": ["mods/base/blocks/mall.tscn"]}), set(base) | {"make_mall.py"}, 1),
    ]
    bad = 0
    for what, by, ran, want in cases:
        faults, _ = judge(by, ran, known, dnc)
        ok = (len(faults) >= 1) == (want >= 1)
        bad += not ok
        print("  %-4s %-48s %d fault%s%s" % ("ok" if ok else "FAIL", what, len(faults), "" if len(faults) == 1 else "s", "" if ok else ": " + "; ".join(faults[:2])))
    print("MAKERS_CLEAN selftest: %s" % ("FAIL (%d)" % bad if bad else "PASS (%d cases)" % len(cases)))
    return 1 if bad else 0


FAILED_LINE = re.compile(r"^[A-Z][A-Z0-9_]*(?: [^:\n]*)?: FAIL\b|^Traceback \(most recent call last\)", re.M)


def arg(name, default=None):
    return next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith(name + "=")), default)


def git(*a, cwd=ROOT, check=True):
    r = subprocess.run(["git", "-C", cwd, *a], capture_output=True)
    if check and r.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(a[:3]), r.stderr.decode("utf-8", "replace").strip()[:300]))
    return r.stdout.decode("utf-8", "replace")


def low_priority():
    """This process, and so the makers a Mac or Linux starts from it, at low priority (tools/prepush_checks.py's way)."""
    try:
        if os.name == "nt":
            import ctypes
            k = ctypes.windll.kernel32
            k.SetPriorityClass(k.GetCurrentProcess(), 0x00100000)   # PROCESS_MODE_BACKGROUND_BEGIN
        else:
            os.nice(10)
    except Exception:
        pass


def scratch():
    """Where the copy goes: $TMPDIR; on Windows never C: (walaby's rule for the PC), so this repository's .test/tmp then."""
    t = os.environ.get("TMPDIR", "")
    if os.name != "nt":
        return t or tempfile.gettempdir()
    if t and not (os.path.splitdrive(os.path.abspath(t))[0].upper() == "C:" and os.path.splitdrive(ROOT)[0].upper() != "C:"):
        os.makedirs(t, exist_ok=True)
        return t
    mine = os.path.join(ROOT, ".test", "tmp")
    os.makedirs(mine, exist_ok=True)
    return mine


def lacking(modules):
    out = []
    for m in modules:
        try:
            if importlib.util.find_spec(m) is None:
                out.append(m)
        except (ImportError, ValueError):
            out.append(m)
    return out


def snapshot(copy):
    """{path: a digest of what is there now, or None when it is gone} for every file git sees as changed or new."""
    raw = git("status", "--porcelain=v1", "-z", "--untracked-files=all", cwd=copy)
    out = {}
    for e in raw.split("\0"):
        if len(e) < 4:
            continue
        p = e[3:]
        f = os.path.join(copy, p)
        if os.path.isfile(f):
            with open(f, "rb") as h:
                out[p] = hashlib.sha1(h.read()).hexdigest()
        else:
            out[p] = None
    return out


def whole_copy(copy, rev):
    """The worktree, every committed file in it: a clone with a sparse checkout would leave most of them out of a new
    worktree (a run on Push Main Street's Mac read 0 models and passed), so sparse checkout is off for this one command."""
    git("-c", "core.sparseCheckout=false", "worktree", "add", "--detach", "--quiet", copy, rev)


def left_out(copy):
    """The committed files git has left out of the copy (marked skip-worktree): none, in a whole copy."""
    return [l[2:] for l in git("ls-files", "-v", cwd=copy).splitlines() if l.startswith("S ")]


def stop(p):
    """Stops a maker and whatever it started, by its process id."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True)
        else:
            os.killpg(p.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        pass


def run_one(copy, name, args, limit, env):
    script = name.split(":")[0]
    kw = dict(cwd=copy, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if os.name == "nt":
        kw["creationflags"] = getattr(subprocess, "IDLE_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        kw["start_new_session"] = True          # its own process group, so that stop() reaches its children too
    t0 = time.time()
    p = subprocess.Popen([sys.executable, os.path.join("tools", script)] + args, **kw)
    try:
        out, _ = p.communicate(timeout=max(1.0, limit))
        over = False
    except subprocess.TimeoutExpired:
        stop(p)
        out, _ = p.communicate()
        over = True
    return p.returncode, over, out.decode("utf-8", "replace"), time.time() - t0


def chosen(only):
    names = [n.strip() for n in only.split(",") if n.strip()]
    out = []
    for n in names:
        file = n if n.endswith(".py") or ":" in n else n + ".py"
        hit = [r for r in RUN if r[0] == file or r[0].split(":")[0] == file]
        if not hit:
            return None, n
        out += [r for r in hit if r not in out]
    return [r for r in RUN if r in out], None


def main():
    if "--selftest" in sys.argv[1:]:
        return selftest()
    lst = "--list" in sys.argv[1:]
    brk = arg("--break", "")
    only = arg("--only", "")
    rev = arg("--rev", "HEAD")
    limit = float(arg("--limit", "600"))
    total = float(arg("--total", "5400"))
    keep = "--keep" in sys.argv[1:]
    partial = []                                # makers not run for a missing module, with --skip-missing
    if brk not in ("", "scene"):
        print("MAKERS_CLEAN: REFUSED, --break=%s is not a made fault this check has (it has scene)" % brk)
        return 2
    makers = RUN
    if only:
        makers, unknown = chosen(only)
        if makers is None:
            print("MAKERS_CLEAN: REFUSED, %s is not in RUN (--list names them)" % unknown)
            return 2
    for name in sorted(SKIP):
        print("MAKERS_CLEAN skip %s: %s" % (name, SKIP[name]))
    for name in sorted(PART):
        print("MAKERS_CLEAN part %s: %s" % (name, PART[name]))
    if lst:
        for name, args, needs in RUN:
            print("MAKERS_CLEAN run %s%s%s" % (name, " " + " ".join(args) if args else "", " (needs %s)" % ", ".join(needs) if needs else ""))
        return 0
    try:
        dirty = [l for l in git("status", "--porcelain", "--untracked-files=no").splitlines() if l.strip()]
        sha = git("rev-parse", "--verify", rev + "^{commit}").strip()
    except (RuntimeError, OSError) as e:
        print("MAKERS_CLEAN: REFUSED, %s" % e)
        return 2
    if dirty:
        print("MAKERS_CLEAN: REFUSED, this folder has %d changed tracked file%s: commit or put them aside, then run it again" % (len(dirty), "" if len(dirty) == 1 else "s"))
        return 2
    low_priority()
    top = tempfile.mkdtemp(prefix="makers_clean_", dir=scratch())
    copy = os.path.join(top, "copy")
    faults, ran, ran_names = [], 0, set()
    try:
        whole_copy(copy, sha)
        gone = left_out(copy)
        if gone:
            faults.append("the copy is not whole: %d committed files are left out of it (a sparse checkout?), %s ..." % (len(gone), ", ".join(gone[:3])))
        print("MAKERS_CLEAN: the makers of %s run in a copy at %s" % (sha[:9], copy))
        have = sorted(f for f in os.listdir(os.path.join(copy, "tools")) if re.match(r"make_.*\.py$", f))
        if not only:                            # every maker is in one list or the other, and every name listed is there
            listed = {r[0].split(":")[0] for r in RUN} | set(SKIP)
            for f in have:
                if f not in listed:
                    faults.append("tools/%s is in neither RUN nor SKIP of tools/check_makers_clean.py: put it in one" % f)
            for f in sorted(listed):
                if not os.path.isfile(os.path.join(copy, "tools", f)):
                    faults.append("tools/%s is listed here and is not in %s" % (f, sha[:9]))
        else:
            print("MAKERS_CLEAN: --only: the makers before it in the order were not run, so it reads the committed files they write")
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8", TMPDIR=top)
        before = snapshot(copy)
        if before:
            faults.append("the copy differs from %s before any maker ran: %s" % (sha[:9], ", ".join(sorted(before)[:5])))
        who = {}
        deadline = time.time() + total
        for i, (name, args, needs) in enumerate(makers):
            script = name.split(":")[0]
            if not os.path.isfile(os.path.join(copy, "tools", script)):
                continue                        # (said above, under the lists)
            miss = lacking(needs)
            if miss:
                print("MAKERS_CLEAN %s: NOT RUN, no %s in this Python" % (name, ", ".join(miss)))
                if "--skip-missing" in sys.argv[1:]:     # a machine without numpy or Pillow runs the rest: the result says it is partial
                    partial.append("%s (no %s)" % (name, ", ".join(miss)))
                else:
                    faults.append("%s cannot be run here: this Python has no %s" % (name, ", ".join(miss)))
                continue
            left = deadline - time.time()
            if left <= 1:
                rest = [n for n, _, _ in makers[i:]]
                faults.append("the whole run's limit (%d s) came before %d makers: %s" % (total, len(rest), ", ".join(rest)))
                break
            code, over, out, secs = run_one(copy, name, args, min(limit, left), env)
            ran += 1
            ran_names.add(name)
            now = snapshot(copy)
            touched = sorted(p for p in set(before) | set(now) if before.get(p) != now.get(p))
            for p in touched:
                who.setdefault(p, []).append(name)
            before = now
            said = FAILED_LINE.findall(out)
            print("MAKERS_CLEAN %s: %s in %.1f s, exit %s, %d file%s changed" % (
                name, "STOPPED at its limit" if over else "ran", secs, code, len(touched), "" if len(touched) == 1 else "s"))
            if over or code != 0 or said:
                why = "ran past its limit of %d s" % min(limit, left) if over else ("exit %s" % code if code != 0 else "printed %s" % said[0].strip())
                faults.append("%s: %s" % (name, why))
                for line in out.rstrip().splitlines()[-15:]:
                    print("    | " + line[:300])
        if brk == "scene":                      # the made fault: one committed scene, one character more, in the copy only
            scenes = sorted(p for p in git("ls-files", "mods/base/blocks", cwd=copy).splitlines() if p.endswith(".tscn") and p not in before)
            target = scenes[0]
            with open(os.path.join(copy, target), "ab") as h:
                h.write(b"#")
            who.setdefault(target, []).append("--break=scene")
            print("MAKERS_CLEAN: made fault: one character added to %s in the copy" % target)
        final = snapshot(copy)
        nums = {}
        for e in git("diff", "--numstat", "-z", "HEAD", cwd=copy).split("\0"):
            m = re.match(r"(\d+|-)\t(\d+|-)\t(.+)$", e)
            if m:
                nums[m.group(3)] = (m.group(1), m.group(2))
        tracked = set(git("ls-files", "-z", cwd=copy).split("\0"))
        by = {}
        for p in sorted(final):
            makers_of = who.get(p, ["(none of the makers: it was so before they ran)"])
            by.setdefault(makers_of[-1], []).append((p, makers_of[:-1]))
        if brk == "scene" and target not in final:
            faults.append("the made fault did not show: %s is the same as the commit" % target)
        for name, files in by.items():
            print("MAKERS_CLEAN %s%s: %d committed file%s would change" % (
                "DO NOT COMMIT " if name in DO_NOT_COMMIT else "", name, len(files), "" if len(files) == 1 else "s"))
            for p, also in files:
                if p not in tracked:
                    how = "new: no commit holds it"
                elif final[p] is None:
                    how = "taken away"
                else:
                    a, d = nums.get(p, ("?", "?"))
                    how = "+%s -%s lines" % (a, d) if a != "-" else "binary, changed"
                print("    %s  %s%s" % (p, how, "  (also changed by %s)" % ", ".join(also) if also else ""))
        lagging, lines = judge({n: [p for p, _ in fs] for n, fs in by.items()}, ran_names)
        for line in lines:
            print(line)
        faults += lagging
    except (RuntimeError, OSError) as e:
        faults.append("the copy could not be made or read: %s" % e)
    finally:
        if keep and os.path.isdir(copy):
            print("MAKERS_CLEAN: the copy is kept at %s (git worktree remove --force %s, when done)" % (copy, copy))
        else:
            git("worktree", "remove", "--force", copy, check=False)
            shutil.rmtree(top, ignore_errors=True)
            git("worktree", "prune", check=False)
    for f in faults:
        print("MAKERS_CLEAN fault: " + f)
    if faults:
        print("MAKERS_CLEAN: FAIL (%d fault%s; %d makers run, %d skipped%s)" % (len(faults), "" if len(faults) == 1 else "s", ran, len(SKIP),
              ", %d not run for want of a module: %s" % (len(partial), "; ".join(partial)) if partial else ""))
        return 1
    if partial:                                  # never a plain PASS: what was not run is named
        print("MAKERS_CLEAN: PASS, PARTIAL (%d makers run, %d skipped, %d not run for want of a module: %s)" % (ran, len(SKIP), len(partial), "; ".join(partial)))
        return 0
    print("MAKERS_CLEAN: PASS (%d makers run, %d skipped%s)" % (ran, len(SKIP), "; known lag shown above" if any(m in KNOWN_LAG or m in DO_NOT_COMMIT for m in ran_names) else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
