#!/usr/bin/env python3
"""The crew's job board: tickets in a private repository, handed on without waking a model. No Godot.

    python3 tools/board.py status | checkin | add | approve | next | claim | report | verify | land | dispatch    (-h after any)

A ticket is tickets/<id>.json in the board's own clone, .test/board_git, and every change is one commit pushed there;
of two at once the slower is refused and run again. A ticket goes parked, approved, in_progress, ready_for_verify,
verified, landed; two stalls and it is blocked, until a person approves it again.
The fence: owned_paths says what a job may change ("core/x.gd", "core/x_*.gd", "docs/x/**"; capitals count for nothing).
No two active jobs may meet, and a branch that changes anything else is refused by verify and land. SHARED files
belong to the landing step alone. approve (one id, several ids, or --all) asks a person at the keyboard. Or walaby says
yes in Mr. Scott's own chat, and Mr. Scott writes it down: approve <ids> --as scott --word "<walaby's words>" (walaby,
2026-12-27: "my yes in this chat counts as approval for fenced branches (not main or gate files)"). The board's log keeps
the words. No other post may; what another agent says, or silence, is never that yes, and it never covers a landing.
approve keeps a digest of the job's own fields; a ticket changed since then is refused until it is approved again, and
a ticket changed while it was being read is left alone. One approval is the yes for one start; --retry still asks a
person. verify --back sends a handed-in job back to approved with review feedback for its builder.
dispatch starts one job once: claude, codex, gemini or a script. It never loops, and nothing may call it on a clock.
Its check: tools/board_test.py. What is trusted and not proved: who a post says it is with --as, and that the terminal
approve asks at has a person at it (a program that made a false one could answer), and that --word is what walaby said.
"""
import argparse
import datetime
import functools
import hashlib
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOARD = os.path.join(ROOT, ".test", "board_git")
POSTS = ("scott", "sulu", "uhura", "spock")
FLEET = ("scott", "sulu", "uhura", "spock", "codex", "gemini", "agy")
MACHINES = ("sherry", "paul", "mark")
POST_STATES = ("working", "idle", "waiting", "blocked")
DEFAULT_MACHINE = {"scott": "sherry", "sulu": "paul", "uhura": "mark", "spock": "sherry", "codex": "sherry", "gemini": "sherry", "agy": "sherry"}
RUNNERS = ("claude", "gemini", "codex", "agy", "script")
STATUSES = ("parked", "approved", "in_progress", "ready_for_verify", "verified", "landed", "blocked")
ACTIVE = ("in_progress", "ready_for_verify", "verified")
READERS = {}
JOB = ("id", "title", "spec", "done", "post", "runner", "model", "effort", "tools", "branch", "depends_on", "check_cmd", "owned_paths")
SHARED = ("DEVLOG.md", "project.godot", "NOW.md")
GAME_PATHS = ("core", "mods", "art", "project.godot", "launcher", "launcher.json", "export_presets.cfg")
FORBIDDEN_CONTENT = (
    "core", "mods/base/maps", "mods/base/scripts", "art/lib",
    "CLAUDE.md", "NOW.md", "DEVLOG.md", "project.godot",
    "tools/hooks/pre-push", "tools/prepush_checks.py", "tools/verdicts.py",
    "tools/check_makers_clean.py", "tools/check_models_built.py",
    "tools/hooks", ".claude", "tools/board.py", "tools/board_test.py",
)
GATES = ("CLAUDE.md", "tools/hooks", "tools/prepush_checks.py", "tools/verdicts.py", "tools/check_makers_clean.py", "tools/check_models_built.py")
LANES = ("codex", "gemini", "agy")           # (separate quota pools; never silently mix gemini CLI and agy)
CODEX = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex"      # (where the ChatGPT program keeps it on a Mac)


class Refused(Exception):
    pass


def need(ok, why):
    if not ok:
        raise Refused(why)


def shown(text):
    """Text as a terminal may have it: every control, invisible or turning character written out."""
    return "".join(c if c.isprintable() else ascii(c)[1:-1] for c in text)


def say(text):
    print("\n".join(shown(line) for line in text.split("\n")))


def git(where, *a, **k):
    r = subprocess.run(["git", "-C", where] + list(a), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out = r.stdout.decode("utf-8", "backslashreplace").strip("\n")
    if k.get("ask"):
        return out if r.returncode == 0 else None
    need(r.returncode == 0, "git %s failed: %s" % (a[0], r.stderr.decode("utf-8", "replace").strip()[-400:]))
    return out


# --- the fence

def tokens(pattern):
    p = pattern.lower().rstrip("/")
    return tuple(re.findall(r"\*\*|.", p))


UNDER = ("/", "**")


def common(x, y):
    """Is there one name that both rows of tokens can spell?"""
    @functools.lru_cache(maxsize=None)
    def go(i, j):
        if i == len(x) and j == len(y):
            return True
        for p, q, m, n, step in ((x, y, i, j, lambda m, n: go(m, n)), (y, x, j, i, lambda m, n: go(n, m))):
            if m < len(p) and p[m] in ("*", "**"):
                if step(m + 1, n) or (n < len(q) and (p[m] == "**" or q[n] != "/") and step(m, n + 1)):
                    return True
        if i < len(x) and j < len(y) and x[i] not in ("*", "**") and y[j] not in ("*", "**"):
            same = x[i] == y[j] or ("?" in (x[i], y[j]) and "/" not in (x[i], y[j]))
            return same and go(i + 1, j + 1)
        return False
    return go(0, 0)


def meet(a, b):
    """Two patterns: can one file answer to both? A plain name also means everything under it."""
    a, b = tokens(a), tokens(b)
    return common(a, b) or common(a + UNDER, b) or common(a, b + UNDER)


def covers(pattern, path):
    """One changed file: does it answer to the pattern, or lie under it? Never the other way about."""
    name = tuple("\\" + c if c in "*?" else c for c in path.lower())       # (a star in a file's name is only a star)
    return common(tokens(pattern), name) or common(tokens(pattern) + UNDER, name)


def outside(files, owned):
    return [f for f in files if not any(covers(p, f) for p in owned)]


def changed(base, tip):
    return [f for f in git(ROOT, "diff", "--name-only", "--no-renames", "-z", base, tip).split("\0") if f]


def branch_files(t):
    """(where the ticket's branch left main, its tip, the files it changes), or refused by the fence."""
    tip = git(ROOT, "rev-parse", "--verify", "-q", "refs/remotes/origin/" + t["branch"], ask=True)
    need(tip, "%s is not on origin" % t["branch"])
    base = git(ROOT, "merge-base", "origin/main", tip)
    files = changed(base, tip)
    need(files, "%s changes nothing" % t["branch"])
    fence(files, t, t["branch"])
    return base, tip, files


def fence(files, t, what):
    out = outside(files, t["owned_paths"])
    need(not out, "%s changes files outside its own: %s" % (what, ", ".join(out[:8])))


# --- the tickets

def reaches_gd(pattern):
    """Could this owned_paths pattern match a .gd file directly or as a folder?"""
    if common(tokens(pattern), tokens("**.gd")):
        return True
    return not re.search(r"\.[a-z0-9_-]+\Z", pattern.lower())


def runner_fence(t):
    if t["runner"] not in LANES:
        return
    for p in t["owned_paths"]:
        for f in FORBIDDEN_CONTENT:
            need(not meet(p, f), "%s cannot own %s (touches %s)" % (t["runner"], p, f))
        if t["runner"] in ("gemini", "agy") and reaches_gd(p):
            need(re.match(r"tools/check_[^/]+\.gd\Z", p.lower()), "%s cannot own GDScript %s (only tools/check_*.gd)" % (t["runner"], p))


def sound(t):
    need(re.match(r"[a-z0-9][a-z0-9-]*\Z", t["id"]), "an id is small letters, numbers and dashes")
    need(t["post"] in POSTS and t["runner"] in RUNNERS and t["status"] in STATUSES, "%s: no such post, runner or status" % t["id"])
    need(re.match(r"[A-Za-z0-9][\w./-]*\Z", t["branch"]) and t["branch"].lower() not in ("main", "master", "head"), "a branch of its own, not %s" % t["branch"])
    need(t["owned_paths"], "owned_paths says what the job may change; it may not be empty")
    for p in t["owned_paths"]:
        need(not re.search(r"^[/~]|\\|:|[\[\]{}]|//|(^|/)\.\.?(/|$)", p) and p.strip("/ ") == p.rstrip("/"), "not a path from the project's root: %s" % p)
        for s in SHARED:
            need(not meet(p, s), "%s takes in %s, which only the landing step writes" % (p, s))
    runner_fence(t)


def sync():
    """Both repositories fetched; the board's clone made to stand where its origin stands."""
    top = git(BOARD, "rev-parse", "--show-toplevel", ask=True) if os.path.isdir(BOARD) else None
    need(top and os.path.realpath(top) == os.path.realpath(BOARD) and os.path.realpath(BOARD) != os.path.realpath(ROOT)
         and git(BOARD, "remote", "get-url", "origin") != git(ROOT, "remote", "get-url", "origin"),
         "the board's own clone is not at .test/board_git: clone the private board repository there")
    need(not git(BOARD, "status", "--porcelain"), "the board's clone has changes nobody committed; look at them first")
    git(ROOT, "fetch", "-q", "origin")
    git(BOARD, "fetch", "-q", "origin")
    follow()


def rev(where, name):
    return git(where, "rev-parse", "--verify", "-q", name, ask=True)


def follow():
    """The board's clone moves forward to its origin, or is refused. Nothing in it is ever thrown away here."""
    theirs, ours = rev(BOARD, "refs/remotes/origin/main"), rev(BOARD, "HEAD")
    ahead = git(BOARD, "rev-list", "--count", *(["HEAD"] + (["^" + theirs] if theirs else []))) if ours else "0"
    need(ahead == "0", "the board's clone holds %s commits that were not pushed; look at them first (git log origin/main..HEAD there)" % ahead)
    if theirs:
        git(BOARD, "merge", "-q", "--ff-only", theirs)


def tickets():
    folder = os.path.join(BOARD, "tickets")
    out = {}
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if name.endswith(".json"):
            try:
                with open(os.path.join(folder, name), encoding="utf-8") as f:
                    t = json.load(f)
                sound(t)
                need(t["id"] + ".json" == name, "its id is not its name")
            except (ValueError, KeyError, TypeError) as e:
                raise Refused("tickets/%s cannot be read: %r" % (name, e))
            out[t["id"]] = t
    return out


def find(tid):
    all_of = tickets()
    need(tid in all_of, "no ticket %s" % tid)
    return all_of[tid]


def push_board():
    return git(BOARD, "push", "-q", "origin", "HEAD:refs/heads/main", ask=True) is not None


def now_utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def age_text(iso):
    try:
        dt = datetime.datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
        secs = max(0, int((datetime.datetime.now(datetime.timezone.utc) - dt).total_seconds()))
    except (ValueError, TypeError):
        return "?"
    if secs < 60:
        return "now"
    if secs < 3600:
        return "%dm ago" % (secs // 60)
    if secs < 86400:
        return "%dh ago" % (secs // 3600)
    return "%dd ago" % (secs // 86400)


def posts():
    folder = os.path.join(BOARD, "posts")
    out = {}
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        if name.endswith(".json"):
            try:
                with open(os.path.join(folder, name), encoding="utf-8") as f:
                    p = json.load(f)
                need(p["who"] in FLEET and p["who"] + ".json" == name, "posts/%s: bad post name" % name)
            except (ValueError, KeyError, TypeError) as e:
                raise Refused("posts/%s cannot be read: %r" % (name, e))
            out[p["who"]] = p
    return out


def write_post_file(who, state, doing, machine="", branch="", ticket=""):
    need(who in FLEET, "no such post: %s" % who)
    need(state in POST_STATES, "no such state: %s" % state)
    doing = " ".join(doing.split())
    need(doing, "say what the post is doing")
    mach = machine or DEFAULT_MACHINE[who]
    need(mach in MACHINES, "no such machine: %s" % mach)
    rec = {"who": who, "machine": mach, "state": state, "doing": doing,
           "branch": branch, "ticket": ticket, "updated_utc": now_utc()}
    path = os.path.join(BOARD, "posts", who + ".json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(rec, indent=2, sort_keys=True) + "\n")
    return "posts/" + who + ".json", rec


def save_many(items, what, post_note=None):
    before = rev(BOARD, "HEAD")
    paths = []
    for t in items:
        path = os.path.join(BOARD, "tickets", t["id"] + ".json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(json.dumps(t, indent=2, sort_keys=True) + "\n")
        paths.append("tickets/" + t["id"] + ".json")
    if post_note:
        rel, _rec = write_post_file(*post_note)
        paths.append(rel)
    git(BOARD, "add", "--", *paths)
    who = ["-c", "user.name=" + git(ROOT, "config", "user.name"), "-c", "user.email=" + git(ROOT, "config", "user.email")]
    if items:
        label = items[0]["id"] if len(items) == 1 else "%d tickets (%s)" % (len(items), ", ".join(t["id"] for t in items[:4]))
    else:
        label = post_note[0]
    git(BOARD, *(who + ["commit", "-q", "-m", "%s: %s" % (label, what)]))
    if not push_board():                     # (only the commit just made here is taken back)
        if before:
            git(BOARD, "reset", "-q", "--hard", before)
        else:
            git(BOARD, "update-ref", "-d", "HEAD")
            git(BOARD, "rm", "-q", "-f", "--", *paths)
        raise Refused("the board did not take it (somebody wrote first, or no connection): run it again")
    for t in items:
        say("%s: %s" % (t["id"], what))
    if not items and post_note:
        say("%s (%s): %s - %s" % (post_note[0], post_note[3] or DEFAULT_MACHINE[post_note[0]], post_note[1], post_note[2]))


def save(t, what, post_note=None):
    save_many([t], what, post_note=post_note)


def ask(question):
    """What a person types. Nobody at a terminal, nobody asked."""
    need(sys.stdin.isatty() and sys.stdout.isatty(), "this asks a person at the keyboard, and there is none here")
    return input(question + " ").strip()


def may_verify(t, who):
    return who != t["post"]


def digest(t):
    return hashlib.sha256(json.dumps([t[f] for f in JOB], sort_keys=True).encode("utf-8")).hexdigest()


def as_approved(t):
    need(t["approved_digest"] == digest(t), "%s was changed since it was approved: a person approves it again" % t["id"])


def may_start(t):
    as_approved(t)
    all_of = tickets()
    for d in t["depends_on"]:
        sha = all_of.get(d, {}).get("landed_sha")
        need(sha and on_main(sha), "%s waits for %s, which is not on origin/main" % (t["id"], d))
    for o in all_of.values():
        if o["id"] != t["id"] and o["status"] in ACTIVE:
            # (codex and gemini work in lanes of their own, so one post may have both under way)
            apart = o["runner"] != t["runner"] and (o["runner"] in LANES or t["runner"] in LANES)
            need(o["post"] != t["post"] or o["status"] != "in_progress" or apart, "%s already has an active job: %s" % (t["post"], o["id"]))
            if t["runner"] in LANES and o["runner"] == t["runner"] and o["status"] == "in_progress":
                raise Refused("%s runner already has an active job: %s" % (t["runner"], o["id"]))
            both = [(p, q) for p in t["owned_paths"] for q in o["owned_paths"] if meet(p, q)]
            need(not both, "overlap with %s, which is active: %s" % (o["id"], ", ".join("%s and %s" % b for b in both[:4])))


def on_main(sha):
    return git(ROOT, "merge-base", "--is-ancestor", sha, "origin/main", ask=True) is not None


# --- the commands

def do_status(_a):
    version = re.search(r'config/version="([^"]*)"', git(ROOT, "show", "origin/main:project.godot"))
    say("origin/main %s, version %s\n" % (git(ROOT, "rev-parse", "origin/main")[:9], version.group(1) if version else "unknown"))
    crew = posts()
    if crew:
        say("CREW")
        for who in FLEET:
            if who in crew:
                p = crew[who]
                ref = (" [%s]" % (p["branch"] or p["ticket"])) if (p["branch"] or p["ticket"]) else ""
                print(shown("%-6s (%-6s) %-7s %-7s %s%s" % (p["who"], p["machine"], p["state"], age_text(p["updated_utc"]), p["doing"], ref)))
        print("")
    for t in tickets().values():
        print(shown("%-17s %-6s %s: %s%s" % (t["status"], t["post"], t["id"], t["title"], " (%d stalls)" % t["stalls"] if t["stalls"] else "")))


def do_checkin(a):
    doing = " ".join(a.doing.split())
    need(doing, "say what %s is doing" % a.who)
    save_many([], "checkin (%s): %s" % (a.state, doing[:60]),
              post_note=(a.who, a.state, doing, a.machine, a.branch, a.ticket))


def do_add(a):
    need(a.id not in tickets(), "there is already a ticket %s" % a.id)
    split = lambda s: [p.strip() for p in s.split(",") if p.strip()]
    t = {"id": a.id, "title": a.title, "spec": a.spec, "done": a.done, "status": "parked", "post": a.post, "runner": a.runner,
         "model": a.model, "effort": a.effort, "tools": a.tools, "branch": a.branch, "depends_on": split(a.depends_on),
         "check_cmd": a.check_cmd, "owned_paths": split(a.owned_paths), "result": "", "verified_by": "", "verified_base": "",
         "verified_sha": "", "landed_sha": "", "approved_digest": "", "dispatch_run": 0, "stalls": 0}
    sound(t)
    save(t, "parked")


def still_same(t, shown_digest):
    return t is not None and digest(t) == shown_digest


def approvable(t):
    return t["status"] in ("parked", "blocked") or (t["status"] != "landed" and t["approved_digest"] != digest(t))


def before_zip(t):
    """May this ticket land before the Gate 1 zip?"""
    text = (t["spec"] + "\n" + t["done"]).lower()
    if re.search(r"gate\s*2|not land before.*zip|after.*zip", text):
        return "after Gate 1 zip"
    if re.search(r"gate\s*1|land before.*zip", text):
        return "before Gate 1 zip"
    if not any(meet(p, g) for p in t["owned_paths"] for g in GAME_PATHS):
        return "before Gate 1 zip (no game files)"
    return "unspecified (touches game files)"


def changed_since_approved(t):
    """Which job fields changed since t was last approved, from the board's history."""
    if not t["approved_digest"] or t["approved_digest"] == digest(t):
        return ""
    rel = "tickets/" + t["id"] + ".json"
    commits = (git(BOARD, "log", "--format=%H", "--", rel, ask=True) or "").splitlines()
    for h in commits:
        raw = git(BOARD, "show", "%s:%s" % (h, rel), ask=True)
        if not raw:
            continue
        try:
            old = json.loads(raw)
        except ValueError:
            continue
        if all(f in old for f in JOB) and digest(old) == t["approved_digest"]:
            fields = [f for f in JOB if old.get(f) != t.get(f)]
            return "changed since approved: " + ", ".join(fields) if fields else "changed since approved"
    return "changed since approved (prior text not in history)"


def do_approve(a):
    word = " ".join((a.word or "").split())
    need(a.word is None or (word and a.who == "scott" and a.ids), "--word is walaby's own yes in Mr. Scott's chat: name the ids, --as scott, and the words")
    if a.all:
        need(not a.ids, "give either --all or ticket ids, not both")
        chosen = [t for t in tickets().values() if approvable(t)]
        need(chosen, "no tickets waiting for approval")
    else:
        need(a.ids, "give one or more ticket ids, or --all")
        seen, chosen = set(), []
        for tid in a.ids:
            if tid not in seen:
                seen.add(tid)
                t = find(tid)
                need(approvable(t), "%s is %s" % (tid, t["status"]))
                chosen.append(t)
    for t in chosen:
        sound(t)
        for g in GATES if word else ():
            need(not any(meet(p, g) for p in t["owned_paths"]), "%s takes in %s, which a yes in chat does not cover" % (t["id"], g))
    shown_digests = {t["id"]: digest(t) for t in chosen}
    if word:
        for t in chosen:
            say("%s: %s\n  %s on %s, only: %s" % (t["id"], t["title"], t["runner"], t["branch"], ", ".join(t["owned_paths"])))
    elif len(chosen) == 1 and not a.all:
        t = chosen[0]
        say(json.dumps(t, indent=2, sort_keys=True))
        delta = changed_since_approved(t)
        if delta:
            say(delta)
        need(ask("To approve this job, type its id:") == t["id"], "%s is not approved" % t["id"])
    else:
        for t in chosen:
            if a.full:
                say(json.dumps(t, indent=2, sort_keys=True))
            else:
                say("%-24s %-8s %-6s %-26s %s" % (t["id"], t["status"], t["runner"], t["branch"], t["title"]))
                say("  owned: %s | %s" % (", ".join(t["owned_paths"]), before_zip(t)))
            delta = changed_since_approved(t)
            if delta:
                say("  " + delta)
        want = "APPROVE %d" % len(chosen)
        need(ask("To approve these %d job(s), type %s:" % (len(chosen), want)) == want, "not approved")
    # What is approved is what was shown: re-sync and leave any mid-read edit untouched.
    sync()
    all_now = tickets()
    ok_list, changed_mid = [], []
    for t_old in chosen:
        tid = t_old["id"]
        t = all_now.get(tid)
        if not still_same(t, shown_digests[tid]) or not approvable(t):
            changed_mid.append(tid)
            continue
        fresh = t["status"] in ("parked", "blocked")
        t["approved_digest"] = digest(t)
        t.update(verified_by="", verified_base="", verified_sha="")
        if fresh:
            t.update(status="approved", stalls=0)
        elif t["status"] == "verified":
            t["status"] = "ready_for_verify"     # (what was verified was the job as it read before)
        ok_list.append(t)
    if ok_list:
        save_many(ok_list, 'approved on walaby\'s word to Mr. Scott: "%s"' % word if word else "approved")
    need(not changed_mid, "changed while being read, left alone: %s" % ", ".join(changed_mid))


def next_of(post):
    """What the post can work on; only then what of its waits for somebody else."""
    mine = [t for t in tickets().values() if t["post"] == post]
    for t in [t for s in ("in_progress", "approved", "ready_for_verify", "verified") for t in mine if t["status"] == s]:
        try:
            if t["status"] == "approved":
                may_start(t)
            return t
        except Refused as e:
            print(shown("(not yet: %s)" % e))
    raise Refused("nothing for %s" % post)


def do_next(a):
    say(json.dumps(next_of(a.post), indent=2, sort_keys=True))


def do_claim(a):
    t = find(a.id)
    need(t["post"] == a.who, "%s is %s's" % (a.id, t["post"]))
    need(t["status"] == "approved", "%s is %s, not approved" % (a.id, t["status"]))
    may_start(t)
    t["status"] = "in_progress"
    save(t, "claimed by " + a.who, post_note=(a.who, "working", "working on %s: %s" % (t["id"], t["title"]), "", t["branch"], t["id"]))


def do_report(a):
    t = find(a.id)
    need(t["post"] == a.who, "%s is %s's" % (a.id, t["post"]))
    need(t["status"] == "in_progress", "%s is %s" % (a.id, t["status"]))
    t["result"] = a.result
    if a.stall:
        stalled(t, actor=a.who)
        return
    need(git(ROOT, "rev-parse", "--verify", "-q", "refs/remotes/origin/" + t["branch"], ask=True), "%s is not on origin" % t["branch"])
    t["status"] = "ready_for_verify"
    save(t, "ready to be verified", post_note=(a.who, "idle", "handed in %s" % t["id"], "", t["branch"], t["id"]))


def stalled(t, actor=""):
    t["stalls"] += 1
    t["status"] = "blocked" if t["stalls"] >= 2 else "in_progress"
    who = actor or (t["runner"] if t["runner"] in LANES else t["post"])
    state = "blocked" if t["stalls"] >= 2 else "waiting"
    save(t, "stall %d%s" % (t["stalls"], ", blocked" if t["stalls"] >= 2 else ""),
         post_note=(who, state, "stall %d on %s: %s" % (t["stalls"], t["id"], (t["result"] or "stalled")[:80]), "", t["branch"], t["id"]))


def failure(text):
    """The first word of failure in a result, or "". "0 failed", "no failures" and "failures: 0" are not one."""
    what = r"(checks?|squares?|tests?|cases?)"
    text = re.sub(r"(?i)(?<![\w.,])(0|no|zero)\s+(%s\s+)?fail(ed|ures?|s)?\b" % what, "", text)
    text = re.sub(r"(?i)\bfail(ed|ures?)\s*[:=]\s*0\b(?![.,]?\d)", "", text)
    found = re.search(r"(?i)\bfail(s|ed|ing|ures?)?\b", text)
    return found.group(0) if found else ""


def do_verify(a):
    t = find(a.id)
    if a.back is not None:
        need(t["status"] in ("ready_for_verify", "verified"), "%s is %s" % (a.id, t["status"]))
        need(may_verify(t, a.who), "%s built it, so somebody else verifies it" % a.who)
        as_approved(t)
        reason = a.back.strip() or a.result.strip()
        need(reason, "say what needs fixing when sending a job back")
        t.update(verified_by="", verified_base="", verified_sha="", feedback=reason,
                 result="sent back by %s: %s" % (a.who, reason), status="approved")
        save(t, "sent back by %s" % a.who)
        return
    again = t["status"] == "verified" and rev(ROOT, "refs/remotes/origin/" + t["branch"]) not in (None, t["verified_sha"])
    need(t["status"] == "ready_for_verify" or again, "%s is %s" % (a.id, t["status"]))
    need(may_verify(t, a.who), "%s built it, so somebody else verifies it" % a.who)
    as_approved(t)
    need(a.force or a.result.strip(), "the result is empty: say what was run and how it ended (--force to verify all the same)")
    need(a.force or not failure(a.result), "the result says %s (--force if that is a made fault's)" % failure(a.result))
    base, tip, files = branch_files(t)
    t.update(verified_by=a.who, verified_base=base, verified_sha=tip, feedback="",
             result=a.result + (" (forced)" if a.force else ""), status="verified")
    save(t, "verified by %s at %s, %d files" % (a.who, tip[:9], len(files)))


def change(a, b, path):
    """What b does to one file of a, without its line numbers; None for a file that is not text."""
    text = git(ROOT, "diff", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames", "-U3", a, b, "--", ":(literal)" + path)
    if re.search(r"^Binary files ", text, re.M):
        return None
    return [re.sub(r"^@@ .*", "@@", line) for line in text.split("\n") if not line.startswith("index ")]


def same_work(t, sha, path):
    """The file at sha is the verified one, or main had moved elsewhere in it and the change made to it is the same.
    (git patch-id would not do: it takes no account of spaces, which are Python's and GDScript's meaning.)"""
    if rev(ROOT, "%s:%s" % (sha, path)) == rev(ROOT, "%s:%s" % (t["verified_sha"], path)):
        return True
    ours = change(t["verified_base"], t["verified_sha"], path)
    return ours is not None and ours == change(sha + "^", sha, path)


def do_land(a):
    t = find(a.id)
    need(t["status"] == "verified", "%s is %s, not verified" % (a.id, t["status"]))
    as_approved(t)
    sha = git(ROOT, "rev-parse", "--verify", "-q", a.sha + "^{commit}", ask=True)
    need(sha and on_main(sha), "%s is not on origin/main" % a.sha)
    tip = git(ROOT, "rev-parse", "--verify", "-q", "refs/remotes/origin/" + t["branch"], ask=True)
    need(tip in (None, t["verified_sha"]), "%s moved after it was verified: verify it again" % t["branch"])
    work = changed(t["verified_base"], t["verified_sha"])
    fence(work, t, t["branch"])
    # (a fast-forward: the verified commit itself, whose own change is only the last step of the work)
    landed = [f for f in changed(t["verified_base"] if sha == t["verified_sha"] else sha + "^", sha) if f not in SHARED]
    need(set(landed) & set(work), "%s is not this ticket's work" % sha[:9])
    fence(landed, t, sha[:9])
    other = [f for f in work if not same_work(t, sha, f)]          # (a merge is asked too: it can alter what it brings)
    need(not other, "%s is not the work that was verified, in %s" % (sha[:9], ", ".join(other[:8])))
    odd = sorted(set(landed) ^ set(work))
    need(not odd, "%s and the verified work do not change the same files (%s): one commit carries all of it and nothing more, so squash or merge the branch"
         % (sha[:9], ", ".join(odd[:8])))
    t.update(landed_sha=sha, status="landed")
    save(t, "landed as " + sha[:9])


def runner_line(t):
    """(the program and its switches, what it reads on its standard input, order text for display)"""
    need(t["runner"] not in READERS, "%s only reads for now (%s): dispatch starts nothing that writes with it" % (t["runner"], READERS.get(t["runner"])))
    if t["runner"] == "script":
        need(t["tools"], "a script ticket's tools are its command line")
        return shlex.split(t["tools"]), "", ""
    # (runners take structured prompts cleanly: stdin for claude/codex, --print arg for agy)
    for f in ("model", "effort", "tools"):
        need(re.match(r"[\w .,:*()/\[\]-]*\Z", t[f]) and not t[f].startswith("-"), "%s: %s has signs a command line cannot carry" % (t["id"], f))
    fb = ("\n\nREVIEW FEEDBACK TO FIX:\n%s" % t["feedback"]) if t.get("feedback") else ""
    job = ("Ticket %(id)s: %(title)s\n\n%(spec)s" % t + fb
           + "\n\nDone means: %(done)s\nIts check: %(check_cmd)s\nBranch: %(branch)s, from origin/main. " % t
           + "Change only: %s. Read CLAUDE.md first. " % ", ".join(t["owned_paths"]))
    # (a lane's sandbox has no network and no board in it: what it is told to do, it can do)
    lane = (job + "\nYou are in a copy of your own, on that branch, in a sandbox: write only there. Whatever is said above of pushing or reporting, commit "
            "nothing, push nothing and leave tools/board.py alone: the post that started you does that. Start every run of the game with HOME set to a folder "
            "under .test/ in this copy, so that no player's save is touched, and with a time limit. If the sandbox stops a step, do not go round it: go on "
            "with the rest and name that step. End with the files you made, the last line of each check, and what was not checked.")
    order = (job + "Push the branch, never main.\n"
             + "At the end run: python3 tools/board.py report %(id)s --as %(post)s --done --result \"...\" (or --stall, with the reason)." % t)
    if t["runner"] == "codex":
        return (["codex", "exec", "--ignore-user-config", "--no-subagents", "--sandbox", "workspace-write"]
                + (["-m", t["model"]] if t["model"] else []) + (["--effort", t["effort"]] if t["effort"] else []) + ["-"]), lane, lane
    if t["runner"] == "gemini":
        return (["gemini", "-p", "", "--approval-mode", "auto_edit"]
                + (["-m", t["model"]] if t["model"] else [])), lane, lane
    if t["runner"] == "agy":
        return (["agy", "--mode", "accept-edits", "--sandbox", "--disable-slash-commands"]
                + (["--model", t["model"]] if t["model"] else [])
                + (["--effort", t["effort"]] if t["effort"] else [])
                + ["--print", lane]), "", lane
    return (["claude", "-p"] + (["--model", t["model"]] if t["model"] else []) + (["--effort", t["effort"]] if t["effort"] else [])
            + (["--allowedTools", t["tools"]] if t["tools"] else [])), order, order


def find_program(name):
    extra = os.pathsep.join(p for p in (os.environ.get("PATH", ""), os.path.expanduser("~/.local/bin"), "/opt/homebrew/bin") if p)
    return shutil.which(name, path=extra) or (CODEX if name == "codex" and os.access(CODEX, os.X_OK) else None)


def end_all(p):
    """The run we started and what it started in its turn, and nothing else."""
    if os.name == "nt":
        if p.poll() is None:                 # (its number is its own only while it lives)
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        try:
            os.killpg(p.pid, signal.SIGKILL)       # (its group: start_new_session made it, so its number is the run's)
        except (ProcessLookupError, PermissionError):
            pass
    p.wait()


def run_once(line, order, seconds, cwd=None):
    """How it ended: its exit code, or None when the time ran out."""
    p = subprocess.Popen(line, cwd=cwd or ROOT, stdin=subprocess.PIPE, start_new_session=os.name != "nt")
    try:
        p.communicate(order.encode("utf-8"), timeout=seconds)
        return p.returncode
    except subprocess.TimeoutExpired:
        return None
    finally:
        end_all(p)


def prepare_lane(t, where):
    """Ensure an isolated, clean checkout on the ticket's branch (never ROOT itself)."""
    where = os.path.abspath(where)
    need(os.path.realpath(where) != os.path.realpath(ROOT), "dispatch refuses the project's main folder: use --in <folder>")
    created = not os.path.exists(where)
    if created:
        os.makedirs(os.path.dirname(where), exist_ok=True)
        # (not --shared: that leaves the commits in the project's folder, where a sandbox may not read them)
        r = subprocess.run(["git", "clone", "--no-checkout", ROOT, where], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        need(r.returncode == 0, "git clone failed: %s" % r.stderr.decode("utf-8", "replace").strip()[-300:])
        origin_url = git(ROOT, "remote", "get-url", "origin", ask=True)
        if origin_url:
            git(where, "remote", "set-url", "origin", origin_url)
    top = git(where, "rev-parse", "--show-toplevel", ask=True)
    need(top and os.path.realpath(top) == os.path.realpath(where), "%s is not a clean git checkout" % where)
    if not created:
        need(not left_behind(where), "%s has uncommitted changes; clean it first" % where)
        if rev(where, "HEAD"):
            ahead = git(where, "rev-list", "--count", "HEAD", "--not", "--remotes=origin", ask=True)
            need(ahead in (None, "0"), "%s has %s unpushed commits; push or clean it first" % (where, ahead))
    git(where, "fetch", "-q", "origin")
    remote_br = rev(where, "refs/remotes/origin/" + t["branch"])
    start = remote_br if remote_br else "origin/main"
    git(where, "checkout", "-q", "-B", t["branch"], start)
    return where


def litter(path):
    """What Godot, Blender and Python write beside a file by themselves. A branch that carries any outside its fence is refused all the same."""
    return path.lower().endswith((".import", ".uid", ".pyc", ".ds_store"))


def left_behind(where):
    return [f for f in lane_touched(where, committed=False) if not litter(f)]


def lane_touched(where, committed=True):
    """All files touched in the worker checkout (uncommitted, or committed since origin/main)."""
    touched = set()
    r = subprocess.run(["git", "-C", where, "status", "--porcelain", "-uall", "-z"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode == 0:
        parts = r.stdout.decode("utf-8", "backslashreplace").split("\0")
        i = 0
        while i < len(parts):
            entry = parts[i]
            if len(entry) > 3:
                code, path = entry[:2], entry[3:]
                touched.add(path)
                if "R" in code or "C" in code:
                    i += 1
                    if i < len(parts) and parts[i]:
                        touched.add(parts[i])
            i += 1
    base = git(where, "merge-base", "origin/main", "HEAD", ask=True) if committed else None
    if base:
        r2 = subprocess.run(["git", "-C", where, "diff", "--name-only", "--no-renames", "-z", base, "HEAD"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if r2.returncode == 0:
            for f in r2.stdout.decode("utf-8", "backslashreplace").split("\0"):
                if f:
                    touched.add(f)
    return sorted(touched)


def do_dispatch(a):
    t = find(a.ticket) if a.ticket else next_of(a.post)
    need(t["post"] == a.post, "%s is %s's" % (t["id"], t["post"]))
    need(t["status"] in ("approved", "in_progress"), "%s is %s" % (t["id"], t["status"]))
    need(t["status"] == "approved" or a.retry, "%s is in progress already: somebody may be running it. --retry starts it again" % t["id"])
    may_start(t)
    runner_fence(t)
    need_lane = t["runner"] in LANES or bool(a.in_dir)
    lane_target = os.path.abspath(a.in_dir) if a.in_dir else (os.path.join(ROOT, ".test", "lane_" + t["runner"]) if need_lane else ROOT)
    if need_lane:
        need(os.path.realpath(lane_target) != os.path.realpath(ROOT), "dispatch refuses the project's main folder: use --in <folder>")
    line, stdin_text, order = runner_line(t)
    preview = line[:-1] + ["<order>"] if t["runner"] == "agy" else line
    print(shown("%s would run%s: %s" % (t["id"], (" in %s" % lane_target) if need_lane else "", " ".join(shlex.quote(p) for p in preview))))
    for part in order.split("\n"):
        print(shown("    | " + part))
    if a.dry_run:
        return
    program = find_program(line[0])
    need(program, "%s is not found on this machine" % line[0])
    # One approval = one start: only --retry on an in_progress ticket asks at the keyboard again.
    if t["status"] == "in_progress":
        need(ask("To start it again, type its id:") == t["id"], "%s is not started" % t["id"])
    run_cwd = prepare_lane(t, lane_target) if need_lane else ROOT
    lane_who = t["runner"] if t["runner"] in LANES else a.post
    if t["status"] == "approved":
        t["status"] = "in_progress"
        save(t, "claimed by %s, dispatched" % a.post,
             post_note=(lane_who, "working", "running %s: %s" % (t["id"], t["title"]), "", t["branch"], t["id"]))
    else:                                    # (written before the run: of two at once the board takes one)
        t["dispatch_run"] += 1
        save(t, "dispatched again, retry %d" % t["dispatch_run"],
             post_note=(lane_who, "working", "retry %d on %s: %s" % (t["dispatch_run"], t["id"], t["title"]), "", t["branch"], t["id"]))
    before = (t["status"], t["stalls"], t["result"])
    try:
        code = run_once([program] + line[1:], stdin_text, a.minutes * 60, cwd=run_cwd)
        how = "out of time" if code is None else "exit %d" % code
    except OSError as e:
        code, how = 1, type(e).__name__
    sync()
    t = find(t["id"])
    if need_lane:
        away = outside(lane_touched(run_cwd), t["owned_paths"])
        touched = [f for f in lane_touched(run_cwd) if f not in away]
        strays = [f for f in away if not litter(f)]
        if strays:
            t["result"] = "%s changed files outside its own: %s" % (t["runner"], ", ".join(strays[:8]))
            stalled(t)
            return
    if (t["status"], t["stalls"], t["result"]) != before:
        return                               # (it reported for itself)
    if t["runner"] in LANES and code == 0 and need_lane and touched:
        t["result"] = "%s finished cleanly (%d file(s) inside fence in %s; post pushes and reports)" % (
            t["runner"], len(touched), os.path.basename(run_cwd))
        save(t, "finished cleanly in lane, awaiting post push/report",
             post_note=(lane_who, "idle", "finished %s (%d file(s) inside fence)" % (t["id"], len(touched)), "", t["branch"], t["id"]))
        return
    t["result"] = "%s ended without a report: %s" % (t["runner"], how)
    if t["runner"] == "script" and code == 0:
        try:
            branch_files(t)
            t.update(result="the script ended well", status="ready_for_verify")
            save(t, "ready to be verified")
            return
        except Refused as e:
            t["result"] = str(e)
    stalled(t)


def main(argv):
    p = argparse.ArgumentParser(prog="tools/board.py", description="The crew's job board.")
    sub = p.add_subparsers(dest="cmd")
    c = {n: sub.add_parser(n) for n in ("status", "checkin", "add", "approve", "next", "claim", "report", "verify", "land", "dispatch")}
    c["checkin"].add_argument("--as", dest="who", choices=FLEET, required=True)
    c["checkin"].add_argument("--doing", required=True, help="one short line of what this post is doing now")
    c["checkin"].add_argument("--machine", choices=MACHINES, default="", help="sherry, paul, or mark (default by post)")
    c["checkin"].add_argument("--state", choices=POST_STATES, default="working")
    c["checkin"].add_argument("--branch", default="")
    c["checkin"].add_argument("--ticket", default="")
    for n in ("add", "claim", "report", "verify", "land"):
        c[n].add_argument("id")
    c["approve"].add_argument("ids", nargs="*")
    c["approve"].add_argument("--all", action="store_true", help="approve every parked, blocked, or changed ticket in one go")
    c["approve"].add_argument("--as", dest="who", choices=POSTS, default="")
    c["approve"].add_argument("--word", help="walaby's own yes in Mr. Scott's chat, in walaby's words")
    c["approve"].add_argument("--full", action="store_true", help="show full ticket text in batch mode")
    for n in ("title", "spec", "done", "branch", "check-cmd", "owned-paths"):
        c["add"].add_argument("--" + n, required=True)
    for n in ("model", "effort", "tools", "depends-on"):
        c["add"].add_argument("--" + n, default="")
    c["add"].add_argument("--runner", choices=RUNNERS, required=True)
    for n in ("add", "next", "dispatch"):
        c[n].add_argument("--post", choices=POSTS, required=True)
    for n in ("claim", "report", "verify"):
        c[n].add_argument("--as", dest="who", choices=POSTS, required=True)
    c["report"].add_argument("--result", required=True)
    c["verify"].add_argument("--result", default="")
    how = c["report"].add_mutually_exclusive_group(required=True)
    how.add_argument("--done", action="store_true")
    how.add_argument("--stall", action="store_true")
    c["land"].add_argument("--sha", required=True)
    c["dispatch"].add_argument("--ticket", default="")
    c["dispatch"].add_argument("--dry-run", action="store_true")
    c["dispatch"].add_argument("--retry", action="store_true", help="start again a job that is in progress")
    c["dispatch"].add_argument("--in", dest="in_dir", default="", help="isolated clean checkout folder for the run")
    c["verify"].add_argument("--force", action="store_true", help="verify on an empty result, or one that says FAIL")
    c["verify"].add_argument("--back", default=None, metavar="REASON", help="send a handed-in job back to approved with review feedback")
    c["dispatch"].add_argument("--minutes", type=float, default=60.0)
    a = p.parse_args(argv)
    if not a.cmd:
        p.print_help()
        return 2
    try:
        sync()
        globals()["do_" + a.cmd](a)
        return 0
    except Refused as e:
        print(shown("REFUSED: %s" % e))
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
