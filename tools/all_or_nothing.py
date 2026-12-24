"""Files put in place all together or not at all: for a script that writes scenes and has checks that may refuse them.

    import all_or_nothing
    why = all_or_nothing.put({path: text, ...}, faults, needs=("numpy", "PIL.Image"), then=None, also=())      # [] when every file is in place

Make every scene first, as text. put() then goes in this order, and stops at the first thing wrong with nothing in mods/ changed:
  1. needs: each module a later step wants can be imported by this Python (a script that needs one from the start asks lacking() first);
  2. faults: what the maker's checks have against the scenes, a list, or a function that is given {path: text} and returns one;
  3. every file is written beside its place under another name, then all are moved into place;
  4. then, if given: a last step that reads the files where they are, and returns a list of what is wrong. `also` names the files it writes.
If a move or the last step fails, or the script is stopped there, every file is put back as it was, and one that was not there is taken away.

    python3 tools/all_or_nothing.py                                    its own check, in a temporary folder: ALL_OR_NOTHING: PASS or FAIL
    python3 tools/all_or_nothing.py --break=needs | faults | back      spoiled on purpose: it must FAIL
"""
import os
import sys
import tempfile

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


def put(files, faults=(), needs=(), then=None, also=()):
    """See the head of this file. files: {path: text (written as UTF-8, its line ends as they are) or bytes}. Returns what is wrong: [] when all is in place."""
    if lacking(*needs) and BREAK != "needs":
        return ["this Python has no " + " and no ".join(lacking(*needs))]
    bad = list(faults(files) if callable(faults) else faults)
    if bad and BREAK != "faults":
        return bad
    new = {p: t if isinstance(t, bytes) else t.encode("utf-8") for p, t in files.items()}
    was = {p: _bytes(p) for p in list(new) + list(also)}
    new = {p: t for p, t in new.items() if t != was[p]}     # (a file that is already right is not touched)
    beside, done = {p: p + ".new~" for p in new}, False
    try:
        for p, t in new.items():
            _lay(beside[p], t)
        for p in new:
            os.replace(beside[p], p)
        bad = list(then() or []) if then else []
        done = not bad
    finally:
        for q in beside.values():
            if os.path.isfile(q):
                os.remove(q)
        if not done and BREAK != "back":
            for p, t in was.items():
                if t is None and os.path.isfile(p):
                    os.remove(p)
                elif t is not None and _bytes(p) != t:
                    _lay(p, t)
    return bad


def check():
    bad = []

    def ok(what, good):
        print("  %-4s %s" % ("ok" if good else "FAIL", what))
        if not good:
            bad.append(what)
    with tempfile.TemporaryDirectory(prefix="all_or_nothing_") as top:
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
        why = put(new, then=lambda: last([]), also=[lit])
        ok("nothing wrong: every file is in place, byte for byte", why == [] and there() == {"a.tscn": b"new a", "b.tscn": b"new b\r\n", "c.tscn": b"new c", "lit.json": b"half"})
    print("ALL_OR_NOTHING: %s" % ("FAIL (%d)" % len(bad) if bad else "PASS"))
    return not bad


if __name__ == "__main__":
    raise SystemExit(0 if check() else 1)
