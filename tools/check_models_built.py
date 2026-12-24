#!/usr/bin/env python3
"""Can every model on this commit be built by its own script on this commit, and does it come out the same?
(2026-12-24: eight models on main could not be built from main, because the art/lib/oc_painter_civic.py there was an
earlier version than their scripts wanted; thirteen that came with Iteration 1101 were newer than their scripts.)

    python3 tools/check_models_built.py                   the cheap part, then the build part for the range
    python3 tools/check_models_built.py --cheap           the cheap part only: no Blender, no copy
    python3 tools/check_models_built.py --range=A..B      the models whose script, record (art/data/<name>.json), .glb or any
                                                          art module their script imports changed between A and B, built
                                                          from B (default: git merge-base origin/main HEAD, ..HEAD)
    python3 tools/check_models_built.py --all             every script in art/ that M1 gives a model to (hours)
    python3 tools/check_models_built.py --only=<model or script>[,...]     those alone (kit_shed or art/kit_shed.py's name)
    python3 tools/check_models_built.py --break=model     the made fault: one committed .glb's first mesh moved 10 mm in the
                                                          copy before it is compared; it must FAIL naming that model
    python3 tools/check_models_built.py --break=solid     the made fault: every solid triangle of one painting whose solid is
                                                          whole taken out in the copy: M4 must FAIL naming it
    python3 tools/check_models_built.py --break=empty     the made fault: every .glb taken out of the copy (as a sparse
                                                          checkout once left it): it must FAIL on M0, never PASS over nothing
    python3 tools/check_models_built.py --selftest        M1 on a small made-up tree, and two scripts writing one after the
                                                          other (MODELS_BUILT selftest: PASS); --break=loose, the old loose
                                                          rule for painted models, and --break=slack, the old second of
                                                          slack on file times, must each FAIL
    python3 tools/check_models_built.py --blender=PATH --limit=S --total=S --keep --list

THE CHEAP PART (no Blender: Python's own parser, reading only). Runs on Python 3.9 (the Macs' python3) and later; a module
that uses words newer than this Python knows (Blender's is 3.11) is listed as not read, not failed.
  M0 the copy is whole (it is made with sparse checkout off, and any file git still leaves out fails it), and it has at
     least one model and one model script: a run over nothing is a FAIL, not a PASS;
  M1 every .glb under mods/*/models/ has a script that names it: art/<name>.py; or the same without _far, or a painted
     model's letter (kit_x_painted_b_far: art/kit_x_painted.py); or, failing those, a script in art/ whose text has the
     name, or the name with its last parts taken off one at a time while two are left, as a string, or a string that
     starts it and is followed by %s, %d or { or ends in _ (a name made in the script: "branches_" + site);
  M2 every module a model script imports, and every module those import, is in art/, art/lib/, art/map/ or tools/, or is Python's
     own or Blender's (bpy, bmesh, mathutils, numpy and the rest of BLENDER below); a missing one is named. A module in
     art/ or art/lib/ is judged on every import it has; one in tools/ or art/map/ (tables an art script borrows, beside
     drawing code that imports Pillow inside its functions) only on those that run when it is imported;
  M3 what a script takes from one of art's own modules is there: `from M import a` and `m.a` name something M defines at
     its top level, and a call of one of M's functions or classes uses no keyword it does not take and no more
     positional arguments than it takes. An earlier version of a library shows here, without building anything. A name
     the script first asks about with hasattr(module, "name") is not judged.
  M3 judges only names a script reads, never one it sets itself on the module (ow.brickband_at = None).
  M4 each painting's solid shape (its "colonly" meshes) keeps every triangle of its plain model's, corner by corner within
     1 mm in each model's own space; the painting and its plain model are paired by tools/oxgate_painted.py's kit_of() rule
     (M4 copies it and fails if that rule changes). A difference named in art/data/painted_solid_known.json is excused
     with its reason: no more missing triangles than it allows, all inside its box. Without that file nothing is excused,
     and it says so. A painting whose script writes its own solid (own_solid) is named, and excused only by that file.
  M1's way of finding a script is said with it (file, made, call, said, joined, stem, borrowed): only "file" and "made"
  (the name handed to export, Build, build, done, make or save) are sure enough that a build which does not write the
  model fails; for the rest that is said, not failed.

THE BUILD PART (Blender, in a copy). A `git worktree add --detach` of B under $TMPDIR (on Windows never on C:), removed
afterwards, pass or fail, as tools/check_makers_clean.py makes its copy. Each script that builds a chosen model runs as
art/build.py runs it (`blender --background --factory-startup --python-exit-code 1 --python art/<script>.py`), from the
copy, one at a time at low priority, within --limit (default 900 s) and the whole within --total (default 14400 s);
one that runs over is stopped by its process id. Every .glb it wrote is compared with the committed one by what it
holds, not by its bytes (Blender's file may differ between machines): the names of its nodes and of its materials, and
for each node with a mesh its vertices, its triangles, its materials, its box in the model's space to 1 mm, and its corners' shading colours (COLOR_0, counted per colour in steps of 2/255). A model
that differs is named with what differs, and, when its committed .glb was committed after its script was last
committed, that is said too (a model built from a script nobody committed). A script that fails, prints no OC_BUILD
line, does not write a chosen model, or writes a model no commit holds, fails the check.

Refuses (exit 2, one line) a folder with changed tracked files, and a build part with no Blender. Ends
MODELS_BUILT: PASS (n models compared, m scripts run) or MODELS_BUILT: FAIL (...); exit 0 on PASS, 1 on FAIL.
"""
import collections
import array
import ast
import glob
import json
import math
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import check_makers_clean as MC  # noqa: E402  (git, low priority, the temporary folder, stopping by process id)

# What Blender's own Python has besides the standard library (Blender 4 and 5 ship numpy).
BLENDER = {"bpy", "bmesh", "mathutils", "bpy_extras", "bpy_types", "gpu", "gpu_extras", "bl_math", "bl_ui", "bl_operators",
           "idprop", "imbuf", "aud", "freestyle", "numpy", "addon_utils", "rna_info", "bgl", "blf", "_bpy"}
# Python's own top-level modules, 3.9 to 3.11 (Blender's Python is 3.11): sys.stdlib_module_names, which says this, is
# new in 3.10, and the Macs' python3 is 3.9. Where it is there it is added to this.
STDLIB = set("""__future__ _thread _collections_abc _weakrefset abc aifc argparse array ast asynchat asyncio asyncore atexit
audioop base64 bdb binascii binhex bisect builtins bz2 calendar cgi cgitb chunk cmath cmd code codecs codeop collections
colorsys compileall concurrent configparser contextlib contextvars copy copyreg cProfile crypt csv ctypes curses dataclasses
datetime dbm decimal difflib dis distutils doctest email encodings ensurepip enum errno faulthandler fcntl filecmp fileinput
fnmatch formatter fractions ftplib functools gc genericpath getopt getpass gettext glob graphlib grp gzip hashlib heapq hmac
html http imaplib imghdr imp importlib inspect io ipaddress itertools json keyword lib2to3 linecache locale logging lzma
mailbox mailcap marshal math mimetypes mmap modulefinder msilib msvcrt multiprocessing netrc nis nntplib ntpath nturl2path
numbers opcode operator optparse os ossaudiodev parser pathlib pdb pickle pickletools pipes pkgutil platform plistlib
poplib posix posixpath pprint profile pstats pty pwd py_compile pyclbr pydoc pydoc_data pyexpat queue quopri random re
readline reprlib resource rlcompleter runpy sched secrets select selectors shelve shlex shutil signal site smtpd smtplib
sndhdr socket socketserver spwd sqlite3 sre_compile sre_constants sre_parse ssl stat statistics string stringprep struct
subprocess sunau symbol symtable sys sysconfig syslog tabnanny tarfile telnetlib tempfile termios test textwrap threading
time timeit tkinter token tokenize tomllib trace traceback tracemalloc tty turtle turtledemo types typing unicodedata
unittest urllib uu uuid venv warnings wave weakref webbrowser winreg winsound wsgiref xdrlib xml xmlrpc zipapp zipfile
zipimport zlib zoneinfo""".split())
NOT_MODELS = {"build.py"}                     # art/build.py runs the others
TOL = 0.001                                   # m: how far a box's side may move between machines


def arg(name, default=None):
    return next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith(name + "=")), default)


# ---------------------------------------------------------------- the cheap part

def art_modules(root):
    """{module name: path} for tools/*.py, art/map/*.py, art/lib/*.py and art/*.py (a script puts its folder, art/lib and some
    tools/ on its sys.path); a later folder wins a name two share, so art/ wins."""
    out = {}
    for sub in (("tools",), ("art", "map"), ("art", "lib"), ("art",)):
        for f in glob.glob(os.path.join(root, *sub, "*.py")):
            out[os.path.basename(f)[:-3]] = f
    return out


def model_scripts(root):
    return sorted(f for f in glob.glob(os.path.join(root, "art", "*.py")) if os.path.basename(f) not in NOT_MODELS)


class Mod:
    """What one module defines at its top level, and for each function or class what it takes."""
    def __init__(self, path):
        self.path = path
        self.tree = ast.parse(open(path, encoding="utf-8", errors="replace").read(), path)
        self.names, self.sigs, self.open = set(), {}, False
        self._walk(self.tree.body)

    def _walk(self, body):
        for n in body:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.names.add(n.name)
                self.sigs[n.name] = n.args
                if n.name == "__getattr__":
                    self.open = True
            elif isinstance(n, ast.ClassDef):
                self.names.add(n.name)
                init = next((b for b in n.body if isinstance(b, ast.FunctionDef) and b.name == "__init__"), None)
                if init is not None:
                    self.sigs[n.name] = ("self", init.args)
            elif isinstance(n, (ast.Assign, ast.AugAssign, ast.AnnAssign)):
                for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                    for x in ast.walk(t):
                        if isinstance(x, ast.Name):
                            self.names.add(x.id)
            elif isinstance(n, (ast.Import, ast.ImportFrom)):
                for a in n.names:
                    if a.name == "*":
                        self.open = True
                    self.names.add(a.asname or a.name.split(".")[0])
            elif isinstance(n, (ast.If, ast.Try, ast.With, ast.For, ast.While)):
                for part in ("body", "orelse", "finalbody"):
                    self._walk(getattr(n, part, []) or [])
                for h in getattr(n, "handlers", []) or []:
                    self._walk(h.body)
                if isinstance(n, ast.For):
                    for x in ast.walk(n.target):
                        if isinstance(x, ast.Name):
                            self.names.add(x.id)
            elif isinstance(n, ast.Global):
                self.names.update(n.names)
        for n in ast.walk(self.tree):                     # a name a function makes global
            if isinstance(n, ast.Global):
                self.names.update(n.names)


def call_fault(sig, call):
    """What is wrong with this call of a function or class that takes `sig`, or None."""
    method = isinstance(sig, tuple)
    a = sig[1] if method else sig
    params = [x.arg for x in a.posonlyargs + a.args][1 if method else 0:]
    if any(isinstance(x, ast.Starred) for x in call.args) or any(k.arg is None for k in call.keywords):
        return None                                       # *list or **dict: not judged
    if a.vararg is None and len(call.args) > len(params):
        return "%d positional arguments, and it takes %d" % (len(call.args), len(params))
    if a.kwarg is None:
        known = set(params) | {x.arg for x in a.kwonlyargs}
        bad = [k.arg for k in call.keywords if k.arg not in known]
        if bad:
            return "the keyword%s %s, which it does not take" % ("s" if len(bad) > 1 else "", ", ".join(bad))
    return None


def imports_of(tree, everywhere):
    """The import statements of a module: all of them, or only those that run when it is imported (not inside a function)."""
    if everywhere:
        return [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]
    out, todo = [], list(tree.body)
    while todo:
        n = todo.pop()
        if isinstance(n, (ast.Import, ast.ImportFrom)):
            out.append(n)
        elif not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            todo += [c for c in ast.iter_child_nodes(n) if isinstance(c, ast.stmt) or isinstance(c, ast.excepthandler)]
    return out


def guarded(tree):
    """{(name, attribute)} that the module asks about with hasattr(name, "attribute") before it uses it."""
    out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "hasattr" and len(n.args) == 2 \
                and isinstance(n.args[0], ast.Name) and isinstance(n.args[1], ast.Constant) and isinstance(n.args[1].value, str):
            out.add((n.args[0].id, n.args[1].value))
    return out


STORE_TOO = False                             # --selftest --break=store: M3 judges names a script sets, as it did before


def cheap(root, rel, only_scripts=None):
    """([fault lines] of M2 and M3, modules read, [modules this Python cannot read]) for every model script and what it imports.
    A module in art/ or art/lib/ is judged on every import it has, since Blender runs its functions; one in tools/ or art/map/
    (tables an art script borrows, and the drawing code beside them) only on the imports that run when it is imported."""
    mods = art_modules(root)
    std = STDLIB | set(getattr(sys, "stdlib_module_names", ())) | set(sys.builtin_module_names)
    parsed, faults, unread, todo = {}, [], [], [f for f in model_scripts(root) if only_scripts is None or f in only_scripts]
    seen = set()
    planning = (os.path.join(root, "tools") + os.sep, os.path.join(root, "art", "map") + os.sep)

    def load(path):
        if path not in parsed:
            try:
                parsed[path] = Mod(path)
            except SyntaxError as e:
                parsed[path] = None
                if sys.version_info < (3, 11):            # Blender's Python is 3.11: newer words than this Python knows are not a fault
                    unread.append(rel(path))
                else:
                    faults.append("M2 %s does not parse: %s" % (rel(path), e))
        return parsed[path]

    while todo:
        path = todo.pop()
        if path in seen:
            continue
        seen.add(path)
        m = load(path)
        if m is None:
            continue
        alias = {}                                        # name in this file -> the art module it stands for
        taken = {}                                        # name imported from an art module -> (module, its name there)
        asked = guarded(m.tree)
        for n in imports_of(m.tree, not path.startswith(planning)):
            if isinstance(n, ast.Import):
                for a in n.names:
                    top = a.name.split(".")[0]
                    if top in mods:
                        todo.append(mods[top])
                        alias[a.asname or top] = top
                    elif top not in std and top not in BLENDER:
                        faults.append("M2 %s imports %s, which is in none of art/, art/lib/, art/map/ and tools/, nor Python's or Blender's own" % (rel(path), a.name))
            elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0:
                top = n.module.split(".")[0]
                if top in mods:
                    todo.append(mods[top])
                    lib = load(mods[top])
                    for a in n.names:
                        if a.name == "*":
                            continue
                        taken[a.asname or a.name] = (top, a.name)
                        if lib is not None and not lib.open and a.name not in lib.names:
                            faults.append("M3 %s: %s has no %s" % (rel(path), rel(mods[top]), a.name))
                elif top not in std and top not in BLENDER:
                    faults.append("M2 %s imports from %s, which is in none of art/, art/lib/, art/map/ and tools/, nor Python's or Blender's own" % (rel(path), n.module))
        reported = set()
        sets = {(n.value.id, n.attr) for n in ast.walk(m.tree) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)
                and not isinstance(n.ctx, ast.Load)} if not STORE_TOO else set()    # ow.brickband_at = None: the script makes the name itself
        for n in ast.walk(m.tree):
            if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in alias \
                    and (isinstance(n.ctx, ast.Load) or STORE_TOO) and (n.value.id, n.attr) not in sets:
                lib = load(mods[alias[n.value.id]])
                key = (alias[n.value.id], n.attr)
                if lib is not None and not lib.open and n.attr not in lib.names and key not in reported and (n.value.id, n.attr) not in asked:
                    reported.add(key)
                    faults.append("M3 %s: %s has no %s (used as %s.%s)" % (rel(path), rel(mods[key[0]]), n.attr, n.value.id, n.attr))
            if isinstance(n, ast.Call):
                f, lib_name, what = n.func, None, None
                if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in alias:
                    lib_name, what = alias[f.value.id], f.attr
                elif isinstance(f, ast.Name) and f.id in taken:
                    lib_name, what = taken[f.id]
                if lib_name and not (isinstance(f, ast.Attribute) and (f.value.id, f.attr) in asked):
                    lib = load(mods[lib_name])
                    sig = lib.sigs.get(what) if lib is not None else None
                    bad = call_fault(sig, n) if sig is not None else None
                    if bad:
                        faults.append("M3 %s line %d: %s(...) of %s with %s" % (rel(path), n.lineno, what, rel(mods[lib_name]), bad))
    return faults, len(seen), unread


# How sure M1 is of a model's script. "file" (the script's own name) and "made" (the name handed to export, Build, build,
# done, make or save) are sure enough that a build which does not write the model fails; the rest ("call": a first
# argument anywhere, such as oc.Part("sign"); "said": a string anywhere; "joined", "stem", "borrowed") only name it, for
# M1, and a build that does not write it is said, not failed.
SURE = ("file", "made", "family")


LOOSE = False                                 # --selftest --break=loose: the painted models judged by the loose rules again


def script_namer(root):
    """name -> (the script that names it, how M1 found it), or (None, None) (rule M1).

    A painted model (a name with _painted in it) is given only to: a script named for it (the file rules); a script that
    hands that exact name to export, Build, build, done, make or save; the painted script of its family, art/<head>_painted.py
    with the head before _painted shortened while two parts are left (kit_shopfront_narrow_20_painted_glass:
    art/kit_shopfront_narrow_painted.py); or the script that makes the plain model of the same head, when that script
    exports painted versions itself (export_painted in its own text or in an art module it imports: oxgate_county_signs.py,
    through oxgate_main_signs.py). Never by a string found elsewhere, nor to a plain kit's script: on main 5abeb5403 the old
    rule gave kit_backyard_wide_a_painted to a script that only borrowed the name kit_backyard_wide_a from a table, while its
    own painted script is on a branch."""
    scripts = {os.path.basename(f)[:-3]: f for f in model_scripts(root)}
    tools = {os.path.basename(f)[:-3]: f for f in glob.glob(os.path.join(root, "tools", "*.py"))}
    libs = art_modules(root)
    made, call, said, borrowed, stems, paints, exporters = {}, {}, {}, {}, set(), set(), set()
    for name, f in scripts.items():
        text = open(f, encoding="utf-8", errors="replace").read()
        if "painted" in text:
            paints.add(name)                             # (the loose rule, kept for --break=loose)
        own = re.findall(r"^\s*(?:import|from)\s+([A-Za-z_0-9]+)", text, re.M)
        if "export_painted" in text or any(m in libs and "export_painted" in open(libs[m], encoding="utf-8", errors="replace").read() for m in own):
            exporters.add(name)
        for s in re.findall(r"\b(?:export|Build|build|done|make|save)\(\s*[\"']([a-z0-9_]+)[\"']", text):     # export("m4", ...), done("table", ...)
            made.setdefault(s, set()).add(name)
        for s in re.findall(r"(?:\(|=)\s*[\"']([a-z0-9_]+)[\"']", text):         # oc.Part("sign"), NAME = "station"
            call.setdefault(s, set()).add(name)
        for s in re.findall(r"[\"']([a-z0-9_]+)[\"']", text):
            said.setdefault(s, set()).add(name)
        for s in re.findall(r"[\"']([a-z0-9_]{5,})(?:%[0-9.]*[sd]|\{)", text):
            stems.add((s, name))
        for s in re.findall(r"[\"']([a-z0-9_]{4,}_)[\"']", text):
            stems.add((s, name))
        for t in re.findall(r"^\s*(?:import|from)\s+([A-Za-z_0-9]+)", text, re.M):    # a table borrowed from tools/ (make_oxgate_campus.BOARDS)
            if t in tools:
                for s in re.findall(r"[\"']([a-z0-9_]+)[\"']", open(tools[t], encoding="utf-8", errors="replace").read()):
                    borrowed.setdefault(s, set()).add(name)
    stems = sorted(stems, key=lambda p: -len(p[0]))

    def best(model, names):
        """Of several scripts, the one whose name shares the most with the model's, then the first."""
        common = lambda n: len(os.path.commonprefix([n, model]))
        return scripts[sorted(names, key=lambda n: (-common(n), n))[0]]

    def of(model):
        base = re.sub(r"_far$", "", model)
        for c in (model, base, re.sub(r"_painted_[a-z]$", "_painted", base)):
            if c in scripts:
                return scripts[c], "file"
        if "_painted" in base and not LOOSE:
            if base in made:
                return best(model, made[base]), "made"
            head = base[:base.index("_painted")]
            h = head
            while h:
                if h + "_painted" in scripts:
                    return scripts[h + "_painted"], "family"
                if h.count("_") < 2:
                    break
                h = h.rsplit("_", 1)[0]
            plain, _ = of(head) if head else (None, None)
            if plain and os.path.basename(plain)[:-3] in exporters:
                return plain, "painter"
            return None, None
        x = base
        while True:                                      # the name, then less of it while two parts are left
            cut = base[len(x):]
            keep = (lambda names: {n for n in names if n in paints}) if "painted" in cut else (lambda names: set(names))
            part = lambda how: how if x == base else "part"      # a name found only shortened is never sure
            if x in scripts and keep([x]):
                return scripts[x], part("file")              # (sedan_painted is not art/sedan.py's: that script paints nothing)
            for how, table in (("made", made), ("call", call), ("said", said), ("borrowed", borrowed)):
                if keep(table.get(x, ())):
                    return best(model, keep(table[x])), part(how)
            if x.count("_") < 2:
                break
            x = x.rsplit("_", 1)[0]
        for k in [i for i, ch in enumerate(base) if ch == "_" and i > 0]:     # NAME + "_hall", both in one script
            head, tail = base[:k], base[k:]
            both = set(said.get(head, ())) & set(said.get(tail, ()))
            if both:
                return best(model, both), "joined"
        hit = [n for s, n in stems if base.startswith(s)]
        if hit:
            return scripts[hit[0]], "stem"
        return None, None
    return of


# ---------------------------------------------------------------- what a .glb holds

def glb(data):
    """(json, bin) of a .glb."""
    magic, _version, _length = struct.unpack_from("<4sII", data, 0)
    if magic != b"glTF":
        raise ValueError("not a .glb")
    off, js, bins = 12, None, b""
    while off + 8 <= len(data):
        n, kind = struct.unpack_from("<I4s", data, off)
        chunk = data[off + 8:off + 8 + n]
        if kind == b"JSON":
            js = json.loads(chunk.decode("utf-8"))
        elif kind == b"BIN\0":
            bins = chunk
        off += 8 + n
    return js, bins


def positions(js, bins, i):
    """The accessor's VEC3 floats as (xs, ys, zs), read from the data, not from its min and max."""
    acc = js["accessors"][i]
    view = js["bufferViews"][acc["bufferView"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = view.get("byteStride") or 12
    n = acc["count"]
    if stride == 12:
        a = array.array("f")
        a.frombytes(bins[start:start + 12 * n])
        if sys.byteorder != "little":
            a.byteswap()
        return a[0::3], a[1::3], a[2::3]
    xs, ys, zs = array.array("f"), array.array("f"), array.array("f")
    for k in range(n):
        x, y, z = struct.unpack_from("<3f", bins, start + k * stride)
        xs.append(x), ys.append(y), zs.append(z)
    return xs, ys, zs


# Models whose rebuild from main's script is known to differ from the stored one, kept by a ruling (Emmett, E, 2026-12-24):
# path: {"diff": [the exact lines differ() prints, committed then rebuilt], "why": ...}. Any other difference still FAILs,
# and so does this one if it changes or goes away.
KNOWN_DIFF = {
    "mods/base/models/sedan_painted.glb": {
        "diff": ["chassis: 1158 vertices, now 1150", "chassis: 992 triangles, now 988", "chassis: 1158 shaded corners, now 1150"],   # (Sherry, Blender 5.3, twice; another Blender may differ: not tried)
        "why": "stored model kept; main's art/sedan_painted.py makes 988 triangles against the stored 992 and 1,150 corners against 1,158; to settle after the core",
    },
}


def colours(js, bins, i):
    """The accessor's corner colours (COLOR_0), each as a tuple of channels in 0..1, in the data's order."""
    acc = js["accessors"][i]
    view = js["bufferViews"][acc["bufferView"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    width = {"VEC3": 3, "VEC4": 4}.get(acc.get("type"), 4)
    fmt, size, scale = {5126: ("f", 4, 1.0), 5123: ("H", 2, 65535.0), 5121: ("B", 1, 255.0)}[acc["componentType"]]
    stride = view.get("byteStride") or size * width
    out = []
    for k in range(acc["count"]):
        v = struct.unpack_from("<%d%s" % (width, fmt), bins, start + k * stride)
        out.append(tuple(c / scale for c in v))
    return out


def matrix(node):
    if "matrix" in node:
        m = node["matrix"]
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    tx, ty, tz = node.get("translation", (0, 0, 0))
    qx, qy, qz, qw = node.get("rotation", (0, 0, 0, 1))
    sx, sy, sz = node.get("scale", (1, 1, 1))
    r = [[1 - 2 * (qy * qy + qz * qz), 2 * (qx * qy - qz * qw), 2 * (qx * qz + qy * qw)],
         [2 * (qx * qy + qz * qw), 1 - 2 * (qx * qx + qz * qz), 2 * (qy * qz - qx * qw)],
         [2 * (qx * qz - qy * qw), 2 * (qy * qz + qx * qw), 1 - 2 * (qx * qx + qy * qy)]]
    return [[r[0][0] * sx, r[0][1] * sy, r[0][2] * sz, tx], [r[1][0] * sx, r[1][1] * sy, r[1][2] * sz, ty],
            [r[2][0] * sx, r[2][1] * sy, r[2][2] * sz, tz], [0, 0, 0, 1]]


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def world_of(js):
    """{node index: its matrix in the model's own space}."""
    nodes = js.get("nodes", [])
    world = {}
    kids = {c for n in nodes for c in n.get("children", [])}
    roots = [i for i in range(len(nodes)) if i not in kids]
    stack = [(i, [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]) for i in roots]
    while stack:
        i, parent = stack.pop()
        w = mul(parent, matrix(nodes[i]))
        world[i] = w
        stack += [(c, w) for c in nodes[i].get("children", [])]
    return world


def summary(data):
    """{"nodes": [...], "materials": [...], "meshes": {node name: (vertices, triangles, materials, (lo, hi))}}."""
    js, bins = glb(data)
    nodes = js.get("nodes", [])
    mats = [m.get("name", "") for m in js.get("materials", [])]
    world = world_of(js)
    meshes = {}
    for i, n in enumerate(nodes):
        if "mesh" not in n:
            continue
        verts = tris = 0
        used, lo, hi = [], [math.inf] * 3, [-math.inf] * 3
        shade = []                                       # every corner's colour, to 1/255, sorted (order-free between machines)
        for p in js["meshes"][n["mesh"]].get("primitives", []):
            pos = p.get("attributes", {}).get("POSITION")
            if pos is None:
                continue
            count = js["accessors"][pos]["count"]
            verts += count
            if p.get("mode", 4) == 4:
                tris += (js["accessors"][p["indices"]]["count"] if "indices" in p else count) // 3
            if "material" in p:
                used.append(mats[p["material"]])
            col = p.get("attributes", {}).get("COLOR_0")
            if col is not None:
                shade += [tuple(round(c * 255) for c in v) for v in colours(js, bins, col)]
            xs, ys, zs = positions(js, bins, pos)
            if not len(xs):
                continue
            box = (min(xs), min(ys), min(zs)), (max(xs), max(ys), max(zs))
            for cx in (0, 1):
                for cy in (0, 1):
                    for cz in (0, 1):
                        v = (box[cx][0], box[cy][1], box[cz][2], 1.0)
                        q = [sum(world[i][r][k] * v[k] for k in range(4)) for r in range(3)]
                        lo = [min(lo[k], q[k]) for k in range(3)]
                        hi = [max(hi[k], q[k]) for k in range(3)]
        meshes[n.get("name", "#%d" % i)] = (verts, tris, sorted(used), (lo, hi), sorted(shade))
    return {"nodes": sorted(n.get("name", "") for n in nodes), "materials": sorted(mats), "meshes": meshes}


def differ(old, new):
    """[what differs] between two summaries: committed, then rebuilt."""
    out = []
    for what in ("nodes", "materials"):
        gone = sorted(set(old[what]) - set(new[what]))
        more = sorted(set(new[what]) - set(old[what]))
        if gone:
            out.append("%s gone: %s" % (what, ", ".join(gone[:8]) + (" ..." if len(gone) > 8 else "")))
        if more:
            out.append("%s new: %s" % (what, ", ".join(more[:8]) + (" ..." if len(more) > 8 else "")))
    for name in sorted(set(old["meshes"]) & set(new["meshes"])):
        a, b = old["meshes"][name], new["meshes"][name]
        if a[0] != b[0]:
            out.append("%s: %d vertices, now %d" % (name, a[0], b[0]))
        if a[1] != b[1]:
            out.append("%s: %d triangles, now %d" % (name, a[1], b[1]))
        if a[2] != b[2]:
            out.append("%s: materials %s, now %s" % (name, ", ".join(a[2]), ", ".join(b[2])))
        if all(math.isfinite(v) for v in a[3][0] + a[3][1] + b[3][0] + b[3][1]):
            moved = max(abs(a[3][s][k] - b[3][s][k]) for s in (0, 1) for k in range(3))
            if moved > TOL:
                out.append("%s: its box moved %.1f mm" % (name, moved * 1000))
        # corner colours (Push Main Street's gap: a model reshaded but the same in shape passed): compared as counts of each
        # colour in steps of 2/255, so the machines' corner order and a last-bit rounding do not matter
        if len(a[4]) != len(b[4]):
            out.append("%s: %d shaded corners, now %d" % (name, len(a[4]), len(b[4])))
        elif a[4]:
            step = lambda cs: collections.Counter(tuple(c // 2 for c in v) for v in cs)
            off = sum((step(a[4]) - step(b[4])).values())
            if off:
                out.append("%s: %d of %d corners shaded differently" % (name, off, len(a[4])))
    for name in sorted(set(old["meshes"]) ^ set(new["meshes"])):
        out.append("%s: a mesh %s" % (name, "only in the committed model" if name in old["meshes"] else "only in the rebuilt one"))
    return out


# ---------------------------------------------------------------- M4: a painting's solid keeps its plain model's

KNOWN_SOLID = "art/data/painted_solid_known.json"   # the named differences, read by tools/oxgate_painted.py's fits() too
PAIRING = r'r"(.+)_painted(_glass)?(_[b-z])?$"'   # kit_of()'s rule in tools/oxgate_painted.py, which M4 copies (it says if that changes)
SOLID_TOL = 0.001                                 # m: how far a corner may be from its twin and still be the same triangle


def parse_known(data):
    """{painting (or plain model when no painting is named): entry} from painted_solid_known.json, one place to change for
    its form. Push Main Street's form (2026-12-24): a list of {"plain", "painted", "box": [lo, hi], "missing": n, "why"} for a
    difference inside a box, and {"plain", "painted", "whole": true, "why"} for a painting with a whole solid of its own (a
    building you walk into, other than its plain one's). Also read: {"entries": [...]}, {plain: entry}, "model"/"kit" for
    "plain", "count"/"triangles" for "missing", "reason" for "why", a box as {"min", "max"}. An entry is a dict with
    "whole" (bool), "box", "missing", "why"."""
    rows = data.get("entries", data) if isinstance(data, dict) else data
    if isinstance(rows, dict):
        rows = [dict(v, plain=k) for k, v in rows.items() if not k.startswith("_") and isinstance(v, dict)]
    out = {}
    for r in rows:
        plain = r.get("plain") or r.get("model") or r.get("kit")
        names = r.get("painted") or plain                  # one painting, or a list of them (c9411d7ed lists the _b too)
        keys = list(names) if isinstance(names, (list, tuple)) else [names]
        why = r.get("why") or r.get("reason") or ""
        if not keys or not all(keys):
            raise ValueError("an entry without its model: %s" % json.dumps(r)[:120])
        if r.get("whole") is True:
            for key in keys:
                out[key] = {"whole": True, "box": None, "missing": None, "why": why}
            continue
        box = r.get("box")
        if isinstance(box, dict):
            box = [box.get("min"), box.get("max")]
        count = r.get("missing", r.get("count", r.get("triangles")))
        if not box or count is None:
            raise ValueError("an entry without its box or count (or \"whole\": true): %s" % json.dumps(r)[:120])
        for key in keys:
            out[key] = {"whole": False, "box": (tuple(float(v) for v in box[0]), tuple(float(v) for v in box[1])), "missing": int(count), "why": why}
    return out


def held(copy):
    """{plain model: reason} of tools/oxgate_painted.py's HOLD (paintings meant to stay off), read from the file itself."""
    f = os.path.join(copy, "tools", "oxgate_painted.py")
    if not os.path.isfile(f):
        return {}
    for node in ast.parse(open(f, encoding="utf-8", errors="replace").read()).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "HOLD" for t in node.targets):
            try:
                return dict(ast.literal_eval(node.value))
            except ValueError:
                return {}
    return {}


def plain_of(name, have):
    """The plain model a painting is of, by tools/oxgate_painted.py's kit_of(): None when it is not a painting of one."""
    m = re.match(r"(.+)_painted(_glass)?(_[b-z])?$", name)
    for kit in (m.group(1), re.sub(r"_[b-z]$", "", m.group(1))) if m else ():
        if kit in have:
            return kit
    return None


def indices(js, bins, i):
    acc = js["accessors"][i]
    view = js["bufferViews"][acc["bufferView"]]
    code = {5121: "B", 5123: "H", 5125: "I"}[acc["componentType"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    return struct.unpack_from("<%d%s" % (acc["count"], code), bins, start)


def solid(data):
    """The triangles of a model's solid shape (its "colonly" meshes, as the game and tools/oxgate_painted.py read them), each
    three corners in the model's own space."""
    js, bins = glb(data)
    world, out = world_of(js), []
    for i, n in enumerate(js.get("nodes", [])):
        if "mesh" not in n or "colonly" not in n.get("name", ""):
            continue
        w = world[i]
        for p in js["meshes"][n["mesh"]].get("primitives", []):
            if "POSITION" not in p.get("attributes", {}):
                continue
            xs, ys, zs = positions(js, bins, p["attributes"]["POSITION"])
            pts = [tuple(sum(w[r][k] * v for k, v in enumerate((xs[j], ys[j], zs[j], 1.0))) for r in range(3)) for j in range(len(xs))]
            k = indices(js, bins, p["indices"]) if "indices" in p else range(len(pts))
            out += [(pts[k[j]], pts[k[j + 1]], pts[k[j + 2]]) for j in range(0, len(k) - 2, 3)]
    return out


def lacking(plain, painted):
    """The plain solid's triangles that the painted solid has no twin of, every corner within SOLID_TOL."""
    cell = lambda q: tuple(int(math.floor(c / SOLID_TOL / 2)) for c in q)
    mid = lambda tri: tuple(sum(c[k] for c in tri) / 3 for k in range(3))
    grid = {}
    for tri in painted:
        grid.setdefault(cell(mid(tri)), []).append(tri)
    near = lambda a, b: all(abs(a[k] - b[k]) <= SOLID_TOL for k in range(3))
    out = []
    for tri in plain:
        c = cell(mid(tri))
        twins = (u for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for u in grid.get((c[0] + dx, c[1] + dy, c[2] + dz), ()))
        if not any(all(any(near(a, b) for b in u) for a in tri) for u in twins):
            out.append(tri)
    return out


def drop_solid(path):
    """--break=solid: every solid triangle of a model taken out, in the copy (its index lists emptied)."""
    data = open(path, "rb").read()
    js, bins = glb(data)
    for n in js.get("nodes", []):
        if "mesh" in n and "colonly" in n.get("name", ""):
            for p in js["meshes"][n["mesh"]].get("primitives", []):
                if "indices" in p:
                    js["accessors"][p["indices"]]["count"] = 0
    text = json.dumps(js, separators=(",", ":")).encode("utf-8")
    text += b" " * (-len(text) % 4)
    body = struct.pack("<I4s", len(text), b"JSON") + text + (struct.pack("<I4s", len(bins), b"BIN\0") + bins if bins else b"")
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 12 + len(body)) + body)


def m4(copy, rel, owner, brk):
    """([faults], [lines]) of M4: each painted model's solid keeps every triangle of its plain model's, but for the
    differences painted_solid_known.json names, each inside its box and no more of them than it allows."""
    faults, lines = [], []
    op = os.path.join(copy, "tools", "oxgate_painted.py")
    if os.path.isfile(op) and PAIRING not in open(op, encoding="utf-8", errors="replace").read():
        faults.append("M4 tools/oxgate_painted.py's kit_of() no longer has the pairing M4 copies (%s): make them one again" % PAIRING)
    known = {}
    f = os.path.join(copy, *KNOWN_SOLID.split("/"))
    if not os.path.isfile(f):
        lines.append("MODELS_BUILT M4: %s is not in this commit: no difference is excused" % KNOWN_SOLID)
    else:
        try:
            known = parse_known(json.load(open(f, encoding="utf-8")))
        except (ValueError, TypeError, KeyError, IndexError) as e:
            faults.append("M4 %s could not be read: %s" % (KNOWN_SOLID, e))
    files = {os.path.basename(g)[:-4]: g for g in glob.glob(os.path.join(copy, "mods", "*", "models", "*.glb"))}
    pairs = sorted((n, plain_of(n, files)) for n in files if plain_of(n, files))
    for n, plain in pairs:                              # read only: a script with its own solid is named, never excused by that
        s = owner.get(n)
        if s and "own_solid" in open(s, encoding="utf-8", errors="replace").read():
            lines.append("MODELS_BUILT M4: %s's script %s writes its own solid (own_solid): excused only if %s names it" % (n, rel(s), KNOWN_SOLID))
    solids, broken = {}, None

    def read(name):
        if name not in solids:
            try:
                solids[name] = solid(open(files[name], "rb").read())
            except (ValueError, KeyError, IndexError, struct.error) as e:
                solids[name] = None
                faults.append("M4 %s could not be read: %s" % (rel(files[name]), e))
        return solids[name]

    if brk == "solid":                                  # the made fault: the first painting whose solid is whole loses it all
        for n, plain in pairs:
            if read(plain) and read(n) and not lacking(read(plain), read(n)):
                drop_solid(files[n])
                solids.pop(n)
                broken = n
                lines.append("MODELS_BUILT: made fault: every solid triangle of %s taken out in the copy" % rel(files[n]))
                break
    judged = 0
    short = {"excused": 0, "held": 0, "fault": 0}     # (counted where judged: the old count matched words in lines and took the own_solid notes too)
    hold = held(copy)
    for n, plain in pairs:
        a, b = read(plain), read(n)
        if not a or b is None:
            continue                                    # (a plain model with no solid has nothing to keep)
        judged += 1
        e = known.get(n) or known.get(plain)
        if e and e["whole"]:                            # a building of its own: excused while it has a solid at all
            if b:
                short["excused"] += 1
                lines.append("MODELS_BUILT M4 excused %s: a whole solid of its own, %d triangles, none of %s's (%s)" % (n, len(b), plain, e["why"]))
            else:
                short["fault"] += 1
                faults.append("M4 %s has no solid at all, and %s names it a whole solid of its own" % (n, KNOWN_SOLID))
            continue
        gone = lacking(a, b)
        if not gone:
            continue
        if plain in hold:                               # on HOLD in tools/oxgate_painted.py: named, never excused, and a fault once placed
            placed = subprocess.run(["git", "-C", copy, "grep", "-l", "-F", n + ".glb", "HEAD", "--", "mods/*/blocks", "mods/*/maps", "mods/*/sets"],
                                    capture_output=True, text=True).stdout.strip()
            if placed:
                short["fault"] += 1
                faults.append("M4 %s lacks %d of %s's solid triangles, is on HOLD (%s), and is placed by %s" % (n, len(gone), plain, hold[plain], placed.splitlines()[0]))
            else:
                short["held"] += 1
                lines.append("MODELS_BUILT M4 held %s: lacks %d of %s's solid triangles; on HOLD in tools/oxgate_painted.py (%s) and placed nowhere" % (n, len(gone), plain, hold[plain]))
            continue
        lo = [min(c[k] for tri in gone for c in tri) for k in range(3)]
        hi = [max(c[k] for tri in gone for c in tri) for k in range(3)]
        where = "x %.2f..%.2f, y %.2f..%.2f, z %.2f..%.2f" % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2])
        if e:
            box, count, why = e["box"], e["missing"], e["why"]
            out = [tri for tri in gone if not all(box[0][k] - SOLID_TOL <= c[k] <= box[1][k] + SOLID_TOL for c in tri for k in range(3))]
            if len(gone) <= count and not out:
                short["excused"] += 1
                lines.append("MODELS_BUILT M4 excused %s: lacks %d of %s's solid triangles, inside the known box (%s)" % (n, len(gone), plain, why))
                continue
            short["fault"] += 1
            faults.append("M4 %s lacks %d of %s's solid triangles (%s); %s allows %d inside its box, and %d are outside it" % (
                n, len(gone), plain, where, KNOWN_SOLID, count, len(out)))
        else:
            short["fault"] += 1
            faults.append("M4 %s lacks %d of %s's solid triangles (%s)" % (n, len(gone), plain, where))
    if brk == "solid" and (broken is None or not any(x.startswith("M4 %s lacks" % broken) for x in faults)):
        faults.append("the made fault did not show: %s" % (broken or "no painting with a whole solid was found to spoil"))
    lines.append("MODELS_BUILT M4: %d paintings with a plain model that has a solid shape, %d lacking some of it (%d excused, %d held, %d faults)" % (
        judged, short["excused"] + short["held"] + short["fault"], short["excused"], short["held"], short["fault"]))
    return faults, lines


def spoil(path):
    """--break=model: the first shown mesh's first primitive moved 10 mm along x, in the data itself."""
    data = bytearray(open(path, "rb").read())
    js, _ = glb(bytes(data))
    n = struct.unpack_from("<I", data, 12)[0]
    bin_at = 12 + 8 + n + 8                              # the BIN chunk's data starts after the JSON chunk and its own header
    first = next(n["mesh"] for n in js["nodes"] if "mesh" in n)       # a mesh some node shows
    prim = next(p for p in js["meshes"][first]["primitives"] if "POSITION" in p.get("attributes", {}))
    acc = js["accessors"][prim["attributes"]["POSITION"]]
    view = js["bufferViews"][acc["bufferView"]]
    start = bin_at + view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = view.get("byteStride") or 12
    for k in range(acc["count"]):
        x = struct.unpack_from("<f", data, start + k * stride)[0]
        struct.pack_into("<f", data, start + k * stride, x + 0.01)
    open(path, "wb").write(bytes(data))


# ---------------------------------------------------------------- the build part

def blender_path():
    given = arg("--blender") or os.environ.get("OC_BLENDER", "")
    places = [given, shutil.which("blender") or "", shutil.which("Blender") or "", "/Applications/Blender.app/Contents/MacOS/Blender"]
    places += sorted(glob.glob(r"C:\Program Files\Blender Foundation\*\blender.exe"), reverse=True)
    return next((p for p in places if p and os.path.isfile(p)), None)


def run_script(copy, blender, script, limit):
    kw = dict(cwd=copy, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if os.name == "nt":
        kw["creationflags"] = getattr(subprocess, "IDLE_PRIORITY_CLASS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        kw["start_new_session"] = True
    p = subprocess.Popen([blender, "--background", "--factory-startup", "--python-exit-code", "1", "--python", script], **kw)
    try:
        out, _ = p.communicate(timeout=max(1.0, limit))
        over = False
    except subprocess.TimeoutExpired:
        MC.stop(p)
        out, _ = p.communicate()
        over = True
    return p.returncode, over, out.decode("utf-8", "replace")


def last(copy, path):
    """(unix time, short hash, date) of the last commit to touch path, or None."""
    t = MC.git("log", "-1", "--format=%ct %h %cs", "--", path, cwd=copy).split()
    return (int(t[0]), t[1], t[2]) if t else None


# --selftest: M1 on a small made-up tree, each model with the script it must be given (None: an orphan).
FIXTURE = {
    "art/kit_yard.py": 'import oc_build as oc\nb = Build("kit_yard")\n# its other version is on a branch\n',
    "art/kit_shop_painted.py": 'import oc_painter as op\nfor w in ("", "_20"):\n    op.export_painted("kit_shop" + w)\n',
    "art/car.py": 'import oc_build as oc\noc.export("car", [])\n',
    "art/street.py": 'import oc_painter as op\nimport plan_table as P\nfor k in P.LOTS:\n    op.export_painted("lot_" + k)\n',
    "art/signs.py": 'import painter_signs as S\nimport table_maker as C\nfor name in C.BOARDS:\n    S.build(name)\n',
    "art/lib/oc_build.py": 'def export(name, parts):\n    pass\n',
    "art/lib/oc_painter.py": 'def export_painted(name):\n    pass\n',
    "art/painter_signs.py": 'import oc_painter as op\ndef build(name):\n    op.export_painted(name)\n',
    "tools/table_maker.py": 'BOARDS = {"town_boards": 1}\n',
    "tools/plan_table.py": 'LOTS = ["a"]\nKITS = ["kit_yard"]\n',
    "art/lib/oc_works.py": 'def wall(x):\n    pass\n',
    "art/works_case.py": 'import oc_works as ow\now.brickband_at = None\nband = ow.brickband_at\now.wall(1)\nlost = ow.missing_name\n',
}
EXPECT = {"kit_yard": "kit_yard", "kit_yard_painted": None, "kit_yard_painted_b_far": None, "car": "car", "car_painted": None,
          "kit_shop_painted": "kit_shop_painted", "kit_shop_20_painted_glass_far": "kit_shop_painted",
          "town_boards": "signs", "town_boards_painted": "signs", "town_boards_painted_far": "signs"}


def model_state(copy):
    """{.glb path: (size, mtime_ns, ctime_ns, inode)} of every model file in the copy, read just before and just after a script."""
    out = {}
    for g in glob.glob(os.path.join(copy, "mods", "*", "models", "*.glb")):
        s = os.stat(g)
        out[g] = (s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_ino)
    return out


def written_by(before, after):
    """The model files a script wrote: new after it, or changed in size, time or inode from the state read just before it
    ran. Each file is compared with itself, never with the clock: the first build runs (e8e596fad) took every file newer
    than a second before the script started, so a model the script before it wrote last was put to the next one
    (kit_backyard_wide_a_painted_b to the b script). A file rewritten with the very same bytes still counts as written.
    (On a disk whose file times are whole seconds, a file the script rewrites with the same size in the same second as the
    last write could be missed; a Mac's APFS keeps nanoseconds.)"""
    return sorted(g for g in after if before.get(g) != after[g])


def attribution_test(slack):
    """Two scripts writing one after the other, as fast as they can: each must be given only its own files."""
    top = tempfile.mkdtemp(prefix="models_built_attr_", dir=MC.scratch())
    bad = 0
    try:
        models = os.path.join(top, "mods", "base", "models")
        os.makedirs(models)
        put = lambda n, data: open(os.path.join(models, n + ".glb"), "wb").write(data)
        put("old", b"same")                              # there before both
        s0 = model_state(top)
        put("first", b"one")                             # script 1
        s1 = model_state(top)
        t0 = time.time()
        put("second", b"two")                            # script 2, at once: a new file, and the old one again with the same bytes
        put("old", b"same")
        s2 = model_state(top)
        one = written_by(s0, s1)
        two = sorted(g for g in s2 if os.path.getmtime(g) >= t0 - 1) if slack else written_by(s1, s2)
        for who, got, want in (("script 1", one, ["first"]), ("script 2", two, ["old", "second"])):
            names = sorted(os.path.basename(g)[:-4] for g in got)
            ok = names == want
            bad += not ok
            print("  %-4s %-30s %s%s" % ("ok" if ok else "FAIL", who, ", ".join(names) or "nothing", "" if ok else ", wanted " + ", ".join(want)))
    finally:
        shutil.rmtree(top, ignore_errors=True)
    return bad


def selftest():
    """MODELS_BUILT selftest: PASS when M1 gives each made-up model the script EXPECT says, and two scripts that write one
    after the other are each given only their own files. --break=loose must FAIL: the old rule gave kit_yard_painted to
    art/street.py, which only borrows the name kit_yard from a table and paints, as it gave kit_backyard_wide_a_painted on
    main 5abeb5403. --break=slack must FAIL: the old one second of slack on file times gives script 2 script 1's file.
    --break=store must FAIL: M3 judging a name the script sets itself (ow.brickband_at = None) as one it reads."""
    global LOOSE, STORE_TOO
    LOOSE = arg("--break", "") == "loose"
    top = tempfile.mkdtemp(prefix="models_built_selftest_", dir=MC.scratch())
    try:
        for path, text in FIXTURE.items():
            f = os.path.join(top, *path.split("/"))
            os.makedirs(os.path.dirname(f), exist_ok=True)
            open(f, "w", encoding="utf-8", newline="\n").write(text)
        of, bad = script_namer(top), 0
        STORE_TOO = arg("--break", "") == "store"
        found, _, _ = cheap(top, lambda q: os.path.relpath(q, top).replace(os.sep, "/"))
        m3 = [x for x in found if x.startswith("M3 art/works_case.py")]
        ok = len(m3) == 1 and "missing_name" in m3[0]
        bad += not ok
        print("  %-4s %-30s %s" % ("ok" if ok else "FAIL", "M3: a name set, then read", "; ".join(m3) or "no M3 line (wanted one, for missing_name)"))
        for model, want in sorted(EXPECT.items()):
            got, how = of(model)
            got = os.path.basename(got)[:-3] if got else None
            ok = got == want
            bad += not ok
            print("  %-4s %-30s %s (%s)%s" % ("ok" if ok else "FAIL", model, got or "no script", how or "-", "" if ok else ", wanted %s" % (want or "no script")))
    finally:
        shutil.rmtree(top, ignore_errors=True)
    bad += attribution_test(arg("--break", "") == "slack")
    print("MODELS_BUILT selftest: %s" % ("FAIL (%d)" % bad if bad else "PASS (%d models, 2 scripts)" % len(EXPECT)))
    return 1 if bad else 0


def main():
    if "--selftest" in sys.argv[1:]:
        return selftest()
    lst, cheap_only, every = "--list" in sys.argv[1:], "--cheap" in sys.argv[1:] or "--list" in sys.argv[1:], "--all" in sys.argv[1:]
    brk, only, keep = arg("--break", ""), arg("--only", ""), "--keep" in sys.argv[1:]
    limit, total = float(arg("--limit", "900")), float(arg("--total", "14400"))
    if brk not in ("", "model", "empty", "solid"):
        print("MODELS_BUILT: REFUSED, --break=%s is not a made fault this check has (it has model, empty and solid)" % brk)
        return 2
    try:
        dirty = [l for l in MC.git("status", "--porcelain", "--untracked-files=no").splitlines() if l.strip()]
        rng = arg("--range")
        if not rng:
            base = MC.git("merge-base", "origin/main", "HEAD").strip()
            rng = base + "..HEAD"
        a, b = rng.split("..", 1)
        a = MC.git("rev-parse", "--verify", (a or "HEAD") + "^{commit}").strip()
        b = MC.git("rev-parse", "--verify", (b or "HEAD") + "^{commit}").strip()
    except (RuntimeError, OSError, ValueError) as e:
        print("MODELS_BUILT: REFUSED, %s" % e)
        return 2
    if dirty and not lst:
        print("MODELS_BUILT: REFUSED, this folder has %d changed tracked file%s: commit or put them aside, then run it again" % (len(dirty), "" if len(dirty) == 1 else "s"))
        return 2
    MC.low_priority()
    faults, compared, ran = [], 0, 0
    top = tempfile.mkdtemp(prefix="models_built_", dir=MC.scratch())
    copy = os.path.join(top, "copy")
    try:
        MC.whole_copy(copy, b)
        rel = lambda p: os.path.relpath(p, copy).replace(os.sep, "/")
        print("MODELS_BUILT: %s, read in a copy at %s" % (b[:9], copy))
        left_out = MC.left_out(copy)
        if left_out:
            faults.append("M0 the copy is not whole: %d committed files are left out of it (a sparse checkout?), %s ..." % (len(left_out), ", ".join(left_out[:3])))
        if brk == "empty":                               # the made fault: a copy with no models in it, as a sparse checkout made one
            for g in glob.glob(os.path.join(copy, "mods", "*", "models", "*.glb")):
                os.remove(g)
            print("MODELS_BUILT: made fault: every .glb taken out of the copy")
        # the cheap part, on B as committed
        of = script_namer(copy)
        glbs = sorted(glob.glob(os.path.join(copy, "mods", "*", "models", "*.glb")))
        if not glbs:
            faults.append("M0 the copy has no models at all (mods/*/models/*.glb): nothing would be judged, and that is not a pass")
        owner, how = {}, {}
        for g in glbs:
            name = os.path.basename(g)[:-4]
            owner[name], how[name] = of(name)
            if owner[name] is None:
                faults.append("M1 %s has no script in art/ that names it" % rel(g))
        found, nscripts, unread = cheap(copy, rel)
        faults += found
        print("MODELS_BUILT cheap: %d models, %d without a script; %d modules read, %d faults in what they import" % (
            len(glbs), sum(1 for s in owner.values() if s is None), nscripts, len(found)))
        if unread:
            print("MODELS_BUILT cheap: %d modules this Python (%d.%d) cannot read and Blender's can, not judged: %s" % (
                len(unread), sys.version_info[0], sys.version_info[1], ", ".join(sorted(unread)[:10]) + (" ..." if len(unread) > 10 else "")))
        four, said = m4(copy, rel, owner, brk)
        for line in said:
            print(line)
        faults += four
        if not nscripts:
            faults.append("M0 no model script was read: nothing would be judged, and that is not a pass")
        # which models to build
        owners = {s for s in owner.values() if s}           # a script no model is given to (a helper such as kit_repaint.py) is not run
        if every:
            scripts = set(owners)
        elif only:
            scripts = set()
            for n in (x.strip() for x in only.split(",") if x.strip()):
                n = os.path.basename(n)[:-3] if n.endswith(".py") else n
                s = os.path.join(copy, "art", n + ".py") if os.path.isfile(os.path.join(copy, "art", n + ".py")) else owner.get(n)
                if not s:
                    print("MODELS_BUILT: REFUSED, %s is neither a model nor a script in art/" % n)
                    return 2
                scripts.add(s)
        elif cheap_only:
            scripts = set()
        else:
            changed = set(MC.git("diff", "--name-only", a, b, cwd=copy).splitlines())
            mods = art_modules(copy)
            direct = {}

            def needs(path):
                """The art and tools modules a script imports, all the way down (read with the parser)."""
                out, todo = set(), [path]
                while todo:
                    p = todo.pop()
                    if p not in direct:
                        direct[p] = set()
                        try:
                            tree = ast.parse(open(p, encoding="utf-8", errors="replace").read())
                        except SyntaxError:
                            tree = None
                        for n in ast.walk(tree) if tree is not None else ():
                            names = [x.name for x in n.names] if isinstance(n, ast.Import) else [n.module] if isinstance(n, ast.ImportFrom) and n.module else []
                            direct[p] |= {mods[m.split(".")[0]] for m in names if m.split(".")[0] in mods}
                    for f in direct[p] - out:
                        out.add(f)
                        todo.append(f)
                return out
            scripts = set()
            for s in sorted(owners):
                if rel(s) in changed or any(rel(f) in changed for f in needs(s)):
                    scripts.add(s)
            for name, s in owner.items():
                if s and (("mods/base/models/%s.glb" % name) in changed or ("art/data/%s.json" % name) in changed):
                    scripts.add(s)
            print("MODELS_BUILT: %d files changed in %s..%s; %d scripts to run" % (len(changed), a[:9], b[:9], len(scripts)))
        wanted = {n: s for n, s in owner.items() if s in scripts and how[n] in SURE}
        maybe = {n: s for n, s in owner.items() if s in scripts and how[n] not in SURE}
        blender = blender_path() if scripts else None
        if scripts and not blender:
            print("MODELS_BUILT: REFUSED, Blender was not found: --blender=PATH or OC_BLENDER")
            return 2
        deadline = time.time() + total
        made = {}
        for s in sorted(scripts):
            left = deadline - time.time()
            if left <= 1:
                faults.append("the whole run's limit (%d s) came before %s and what follows it" % (total, rel(s)))
                break
            t0, was = time.time(), model_state(copy)
            code, over, out = run_script(copy, blender, rel(s), min(limit, left))
            ran += 1
            wrote = written_by(was, model_state(copy))       # this script's own files, not the last one's (see written_by)
            print("MODELS_BUILT %s: %s in %.1f s, exit %s, %d models written" % (rel(s), "STOPPED at its limit" if over else "ran", time.time() - t0, code, len(wrote)))
            if over or code != 0 or not any(l.startswith("OC_BUILD") for l in out.splitlines()):
                faults.append("%s: %s" % (rel(s), "ran past its limit" if over else "exit %s" % code if code else "printed no OC_BUILD line"))
                for line in out.rstrip().splitlines()[-15:]:
                    print("    | " + line[:300])
            for g in wrote:
                made[os.path.basename(g)[:-4]] = (g, s)
            for name in sorted(n for n, o in wanted.items() if o == s):
                if name not in made and not over and code == 0:
                    faults.append("%s did not write %s.glb, which M1 gives it by its %s" % (rel(s), name, how[name]))
            for name in sorted(n for n, o in maybe.items() if o == s):
                if name not in made and not over and code == 0:
                    print("MODELS_BUILT note: %s did not write %s.glb, which M1 found only as a name in its text (%s)" % (rel(s), name, how[name]))
        if brk == "model":                               # the made fault, in the copy only
            pick = sorted(made) or [os.path.basename(g)[:-4] for g in glbs]
            name = pick[0]
            g = made[name][0] if name in made else next(x for x in glbs if os.path.basename(x)[:-4] == name)
            spoil(g)
            made.setdefault(name, (g, None))
            print("MODELS_BUILT: made fault: the first mesh of %s moved 10 mm in the copy" % rel(g))
            broken = rel(g)
        for name in sorted(made):
            g, s = made[name]
            path = rel(g)
            r = subprocess.run(["git", "-C", copy, "cat-file", "blob", "%s:%s" % (b, path)], capture_output=True)
            if r.returncode != 0:                 # (Emmett, E: a model a script writes that main does not hold, and no square places, is a note)
                stem = os.path.basename(path)
                placed = subprocess.run(["git", "-C", copy, "grep", "-l", "-F", stem, b, "--", "mods/*/blocks", "mods/*/maps", "mods/*/sets"],
                                        capture_output=True, text=True).stdout.strip()
                if placed:
                    faults.append("%s: written by %s, placed by %s, and no commit holds it" % (path, rel(s) if s else "?", placed.splitlines()[0]))
                else:
                    print("MODELS_BUILT note: %s: written by %s, and no commit holds it (written but unplaced: not a fault)" % (path, rel(s) if s else "?"))
                continue
            compared += 1
            try:
                what = differ(summary(r.stdout), summary(open(g, "rb").read()))
            except (ValueError, KeyError, IndexError, struct.error) as e:
                what = ["could not be read: %s" % e]
            known = KNOWN_DIFF.get(path)
            if what and known is not None:
                if sorted(what) == sorted(known["diff"]):
                    print("MODELS_BUILT KNOWN DIFF %s: %s (%s)" % (path, "; ".join(what), known["why"]))
                    continue
                faults.append("%s: its known difference changed (take it off KNOWN_DIFF or write the new one): now %s" % (path, "; ".join(what)))
                continue
            if not what and known is not None:
                faults.append("%s rebuilds the same now: take it off KNOWN_DIFF" % path)
                continue
            if what:
                note = ""
                if s:
                    gl, sl = last(copy, path), last(copy, rel(s))
                    if gl and sl and gl[0] > sl[0]:
                        note = "; its committed file (%s, %s) is newer than %s's last commit (%s, %s)" % (gl[1], gl[2], rel(s), sl[1], sl[2])
                faults.append("%s differs from its rebuild by %s: %s%s" % (path, rel(s) if s else "--break=model", "; ".join(what[:6]) + (" ..." if len(what) > 6 else ""), note))
        if brk == "model" and not any(f.startswith(broken + " differs") for f in faults):
            faults.append("the made fault did not show: %s compares the same" % broken)
        if lst:
            for name in sorted(owner):
                print("MODELS_BUILT model %s: %s" % (name, "%s (%s)" % (rel(owner[name]), how[name]) if owner[name] else "NO SCRIPT"))
    except (RuntimeError, OSError) as e:
        faults.append("the copy could not be made or read: %s" % e)
    finally:
        if keep and os.path.isdir(copy):
            print("MODELS_BUILT: the copy is kept at %s (git worktree remove --force %s, when done)" % (copy, copy))
        else:
            MC.git("worktree", "remove", "--force", copy, check=False)
            shutil.rmtree(top, ignore_errors=True)
            MC.git("worktree", "prune", check=False)
    for f in faults:
        print("MODELS_BUILT fault: " + f)
    if faults:
        print("MODELS_BUILT: FAIL (%d fault%s; %d models compared, %d scripts run)" % (len(faults), "" if len(faults) == 1 else "s", compared, ran))
        return 1
    print("MODELS_BUILT: PASS (%d models compared, %d scripts run)" % (compared, ran))
    return 0


if __name__ == "__main__":
    sys.exit(main())
