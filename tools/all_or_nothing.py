"""Files put in place all together or not at all: for a script that writes scenes and has checks that may refuse them.

    import all_or_nothing
    why = all_or_nothing.put({path: text, ...}, faults, needs=("numpy", "PIL.Image"), then=None, also=(), read=None)      # [] when every file is in place

Make every scene first, as text. put() then goes in this order, and stops at the first thing wrong with nothing in mods/ changed:
  1. needs: each module a later step wants can be imported by this Python (a script that needs one from the start asks lacking() first);
  2. faults: what the maker's checks have against the scenes, a list, or a function that is given {path: text} and returns one;
  3. nobody else is writing: one put() at a time in a copy of the project (LOCK), and a second one is refused, not kept waiting. `read`, if given,
     is {path: the text the scenes were made from}: a file that has changed since then is another script's work, and refuses these;
  4. every file is written beside its place under a name of this run's own, and so is a copy of each file as it was; then all are moved into place;
  5. then, if given: a last step that reads the files where they are, and returns a list of what is wrong. `also` names the files it writes.
If a move or the last step fails, or the script is stopped there, every file is put back as it was, and one that was not there is taken away.
Putting back is a move of the copy, so a full disk does not stop it; each file is tried by itself, before anything is tidied away; and where one
cannot be put back, its copy stays beside it and is named.

    python3 tools/all_or_nothing.py                                    its own check, in a temporary folder: ALL_OR_NOTHING: PASS or FAIL
    python3 tools/all_or_nothing.py --break=needs | faults | back | tidy | lock | read      spoiled on purpose: it must FAIL
"""
import os
import sys
import tempfile
import uuid

PACKAGES = {"PIL": "Pillow"}                                # what a module's package is called, where the names differ
BREAK = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "") if __name__ == "__main__" else ""


def lacking(*modules):
    """Those of these modules this Python does not have, by their packages' names."""
    out = []
    for m in modules:
        try:
            __import__(m)
        except ImportError:
            out.append(PACKAGES.get(m.split(".")[0], m.split(".")[0]))
    return out


def _bytes(path):
    if not os.path.isfile(path):
        return None
    with open(path, "rb") as f:
        return f.read()


def _lay(path, data):
    with open(path, "wb") as f:
        f.write(data)


LOCK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".test", "all_or_nothing.lock")       # (.test/ is not in the repository)


def _take():
    """The lock, held until the file is closed, by us or by the system when the script dies: no old one is ever left to clear away. None: another has it."""
    os.makedirs(os.path.dirname(LOCK), exist_ok=True)
    f = open(LOCK, "a+b")
    try:
        if os.name == "nt":
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        f.close()
        return None
    return f


def put(files, faults=(), needs=(), then=None, also=(), read=None):
    """See the head of this file. files: {path: text (written as UTF-8, its line ends as they are) or bytes}. Returns what is wrong: [] when all is in place."""
    if lacking(*needs) and BREAK != "needs":
        return ["this Python has no " + " and no ".join(lacking(*needs))]
    bad = list(faults(files) if callable(faults) else faults)
    if bad and BREAK != "faults":
        return bad
    lock = _take()
    if lock is None and BREAK != "lock":
        return ["another script is putting its files in place here: run this one again when it is done"]
    try:
        return _put(files, then, also, read or {})
    finally:
        if lock:
            lock.close()


def _put(files, then, also, read):
    raw = lambda t: t if isinstance(t, bytes) else t.encode("utf-8")
    new = {p: raw(t) for p, t in files.items()}
    was = {p: _bytes(p) for p in list(new) + list(also)}
    moved = [os.path.basename(p) for p, t in read.items() if _bytes(p) != raw(t)]
    if moved and BREAK != "read":
        return ["changed by another script since this one read them: %s: run it again" % ", ".join(moved[:6])]
    new = {p: t for p, t in new.items() if t != was[p]}     # (a file that is already right is not touched)
    mine = ".%d-%s" % (os.getpid(), uuid.uuid4().hex[:8])
    beside, kept = {p: p + mine + ".new~" for p in new}, {p: p + mine + ".was~" for p in was if was[p] is not None and (p in new or p in also)}
    done, bad, lost = False, [], []
    try:
        for p, t in new.items():
            _lay(beside[p], t)
        for p, q in kept.items():
            _lay(q, was[p])
        for p in new:
            os.replace(beside[p], p)
        bad = list(then() or []) if then else []
        done = not bad
    finally:
        if BREAK == "tidy":
            _tidy(beside.values())
        for p, t in was.items() if not done and BREAK != "back" else ():
            try:
                if t is None and os.path.isfile(p):
                    os.remove(p)
                elif t is not None and _bytes(p) != t:
                    os.replace(kept[p], p)
            except OSError as e:
                lost.append(p)
                bad.append("%s could not be put back (%s)%s" % (os.path.basename(p), e.strerror or e, "; as it was: " + os.path.basename(kept[p]) if p in kept else ": it was not there before"))
        if lost:                                            # (said here as well: a script that was stopped has no answer to give)
            print("\n".join(bad), file=sys.stderr)
        left = _tidy(list(beside.values()) + [q for p, q in kept.items() if p not in lost]) if BREAK != "tidy" else []
        if left:
            print("left beside the scenes, and safe to delete: " + ", ".join(left), file=sys.stderr)
    return bad


def _tidy(paths):
    """Takes away what was written beside the files. Returns the names of any that would not go: that changes no scene, so it fails nothing."""
    left = []
    for q in paths:
        try:
            if os.path.isfile(q):
                os.remove(q)
        except OSError:
            if BREAK == "tidy":
                raise
            left.append(os.path.basename(q))
    return left


def check():
    global LOCK
    bad = []

    def ok(what, good):
        print("  %-4s %s" % ("ok" if good else "FAIL", what))
        if not good:
            bad.append(what)
    with tempfile.TemporaryDirectory(prefix="all_or_nothing_") as top:
        LOCK = os.path.join(top, "lock", "lock")            # (its own: a maker at work in this copy must not fail the check)
        os.mkdir(os.path.dirname(LOCK))
        top = os.path.join(top, "files")
        os.mkdir(top)
        a, b, c, lit = (os.path.join(top, n) for n in ("a.tscn", "b.tscn", "c.tscn", "lit.json"))
        old = {"a.tscn": b"old a", "b.tscn": b"old b\r\n", "lit.json": b"{}"}
        for n, t in old.items():
            _lay(os.path.join(top, n), t)
        there = lambda: {n: _bytes(os.path.join(top, n)) for n in os.listdir(top)}
        new = {a: "new a", b: "new b\r\n", c: "new c"}

        def last(wrong, stop=False):
            _lay(lit, b"half")
            if stop:
                raise KeyboardInterrupt
            return wrong
        why = put(new, needs=("no_such_module_here",))
        ok("a module is missing: it is named and nothing changes", there() == old and why == ["this Python has no no_such_module_here"])
        why = put(new, lambda f: ["%d scenes, one of them wrong" % len(f)])
        ok("the checks refuse the scenes: nothing changes", there() == old and why == ["3 scenes, one of them wrong"])
        why = put(new, then=lambda: last(["no lit windows"]), also=[lit])
        ok("the last step fails: every file is as it was, its own too", there() == old and why == ["no lit windows"])
        try:
            put(new, then=lambda: last([], True), also=[lit])
        except KeyboardInterrupt:
            pass
        ok("stopped half way: every file is as it was", there() == old)
        os.mkdir(os.path.join(top, "d.tscn"))               # (a folder where a file should go: the move fails)
        try:
            why = put(dict(new, **{os.path.join(top, "d.tscn"): "d"}))
        except OSError:
            why = ["the move failed"]
        os.rmdir(os.path.join(top, "d.tscn"))
        ok("one file cannot be moved into place: none is", there() == old and bool(why))
        real = (os.replace, os.remove)

        def full(*_):
            raise OSError(28, "No space left on device")

        def spoiled(move=None, remove=None, **how):
            """put() with the system failing it: what it says, and what is there afterwards, before the files are laid out again."""
            os.replace, os.remove = move or real[0], remove or real[1]
            try:
                why = put(new, **how)
            except OSError as e:
                why = [str(e)]
            finally:
                os.replace, os.remove = real
            after = there()
            for n in after:
                os.remove(os.path.join(top, n))
            for n, t in old.items():
                _lay(os.path.join(top, n), t)
            return why, after
        no_second = lambda q, p: full() if p == b and q.endswith(".new~") else real[0](q, p)
        err, sys.stderr = sys.stderr, open(os.devnull, "w")
        why, after = spoiled(no_second, full)
        ok("a move fails and nothing can be tidied away: every file is as it was all the same", bool(why) and {n: t for n, t in after.items() if not n.endswith("~")} == old)
        no_back = lambda q, p: full() if p == a and q.endswith(".was~") else real[0](q, p)
        why, after = spoiled(no_back, then=lambda: last(["no lit windows"]), also=[lit])
        kept = [t for n, t in after.items() if n.startswith("a.tscn.") and n.endswith(".was~")]
        ok("one file cannot be put back: the others are, its copy stays beside it whole, and both are named", kept == [b"old a"] and after["b.tscn"] == b"old b\r\n" and after["lit.json"] == b"{}"
           and "c.tscn" not in after and len(why) == 2 and "a.tscn could not be put back" in why[1] and ".was~" in why[1])
        sys.stderr.close()
        sys.stderr = err
        second = []

        def meanwhile():
            second.append(put({a: "the other's a", b: "the other's b"}))
            return ["the first one fails"]
        why = put(new, then=meanwhile)
        ok("a second writer while the first is at work: refused, and neither undoes the other", why == ["the first one fails"] and len(second[0]) == 1 and "another script" in second[0][0] and there() == old)
        why = put({a: "the other's a"})
        late = put(new, read={a: "old a", b: "old b\r\n"})
        ok("a file changed since the scenes were made from it: refused, and the other's work stays", why == [] and len(late) == 1 and "a.tscn" in late[0] and there() == dict(old, **{"a.tscn": b"the other's a"}))
        _lay(a, old["a.tscn"])
        why = put(new, read={a: "old a", b: "old b\r\n"}, then=lambda: last([]), also=[lit])
        ok("nothing wrong: every file is in place, byte for byte", why == [] and there() == {"a.tscn": b"new a", "b.tscn": b"new b\r\n", "c.tscn": b"new c", "lit.json": b"half"})
    print("ALL_OR_NOTHING: %s" % ("FAIL (%d)" % len(bad) if bad else "PASS"))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
