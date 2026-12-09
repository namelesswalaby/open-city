#!/usr/bin/env python3
"""Can every action be done on a gamepad? (pool P16; Claudia, 2026-12-07 00:20.)

Reads the controls files (mods/*/controls/*.json, base first, a later mod's action replacing the
earlier one whole, as core/controls.gd does) and the game's scripts (core/, mods/*/scripts/), and
holds them to these rules:

  pad      every action has a pad button or axis, or says how a pad does it another way
           ("pad_route") or plainly that it cannot yet ("pad_gap")
  key      every action has a key, or says how a keyboard does it ("key_route": the mouse)
  named    every action a script asks for by name (is_action_pressed("x"), Controls.axis(...),
           InputMap.has_action ...) is in the file, or is one of Godot's own ui_ actions
  raw      every key or mouse button a script reads itself (KEY_*, MOUSE_BUTTON_*) is listed
           in the file's "raw" part for that script, with its pad_route or pad_gap
  mark     a route or a gap is words, not empty; nothing is marked both

Prints one `PADMAP: gap ...` line for each thing a pad cannot do yet (they pass: a gap said
plainly is the point), one `PADMAP: bad ...` line for each rule broken, and ends
`PADMAP: PASS (...)` or `PADMAP: FAIL (...)`.

  python3 tools/padmap.py [--root DIR] [--break RULE]
    --break unmarked   reads the file as if no action said pad_route or pad_gap: must go red
    --break raw        reads the file as if its "raw" part were empty: must go red
"""
import argparse, glob, json, os, re, sys

STICK_PARTS = {"move", "steer", "pitch", "trigger"}     # Controls.axis()'s last argument, not an action
GODOT_UI = {"ui_accept", "ui_cancel", "ui_select", "ui_focus_next", "ui_focus_prev", "ui_left", "ui_right",
            "ui_up", "ui_down", "ui_page_up", "ui_page_down", "ui_home", "ui_end", "ui_text_submit", "ui_text_backspace"}
CALL = re.compile(r"\b(is_action_just_pressed|is_action_just_released|is_action_pressed|is_action_released|"
                  r"is_action|get_action_strength|get_action_raw_strength|get_axis|get_vector|has_action|"
                  r"action_press|action_release|axis|strength|pressed|held)\(([^()]*)\)")
NAME = re.compile(r"\"([a-z][a-z0-9_]*)\"")
RAW = re.compile(r"\b(KEY_[A-Z0-9_]+|MOUSE_BUTTON_[A-Z_]+)\b")
SKIP_SCRIPTS = {"core/controls.gd", "core/pad_glyph.gd"}   # the reader of the file itself


def mod_dirs(root):
    base = os.path.join(root, "mods", "base")
    others = sorted(d for d in glob.glob(os.path.join(root, "mods", "*")) if os.path.isdir(d) and d != base)
    return [base] + others


def read_controls(root):
    actions, raw = {}, {}
    for d in mod_dirs(root):
        for path in sorted(glob.glob(os.path.join(d, "controls", "*.json"))):
            with open(path) as f:
                data = json.load(f)
            for name, spec in (data.get("actions") or {}).items():
                actions[name] = spec
            for name, spec in (data.get("raw") or {}).items():
                if name != "about":
                    raw[name] = spec
    return actions, raw


def scripts(root):
    out = []
    for pattern in ("core/**/*.gd", "mods/*/scripts/**/*.gd"):
        out += glob.glob(os.path.join(root, pattern), recursive=True)
    return sorted(out)


def words(v):
    return isinstance(v, str) and v.strip() != ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--break", dest="brk", default=os.environ.get("OC_PADMAP_BREAK", ""))
    a = ap.parse_args()
    actions, raw = read_controls(a.root)
    if a.brk == "unmarked":
        for spec in actions.values():
            spec.pop("pad_route", None)
            spec.pop("pad_gap", None)
    if a.brk == "raw":
        raw = {}
    bad, gaps = [], []
    on_pad = routed = 0

    for name, spec in sorted(actions.items()):
        pad = bool(spec.get("buttons")) or bool(spec.get("axes"))
        key = bool(spec.get("keys"))
        route, gap = spec.get("pad_route"), spec.get("pad_gap")
        if route is not None and gap is not None:
            bad.append("%s: marked both pad_route and pad_gap" % name)
        for field in ("pad_route", "pad_gap", "key_route"):
            if field in spec and not words(spec[field]):
                bad.append("%s: %s is empty" % (name, field))
        if pad:
            on_pad += 1
            if route is not None or gap is not None:
                bad.append("%s: has a pad binding and a %s too" % (name, "pad_route" if route is not None else "pad_gap"))
        elif words(route):
            routed += 1
        elif words(gap):
            gaps.append("%s: %s" % (name, gap))
        else:
            bad.append("%s: no pad button or axis, and no pad_route or pad_gap" % name)
        if not key and not words(spec.get("key_route")):
            bad.append("%s: no key, and no key_route" % name)

    # what the scripts ask for by name, and what they read themselves
    named, read = {}, {}
    for path in scripts(a.root):
        rel = os.path.relpath(path, a.root).replace(os.sep, "/")
        if rel in SKIP_SCRIPTS:
            continue
        with open(path, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                code = line.split("#", 1)[0] if "\"#" not in line else line
                for m in CALL.finditer(code):
                    for nm in NAME.findall(m.group(2)):
                        if nm not in STICK_PARTS:
                            named.setdefault(nm, "%s:%d" % (rel, n))
                for m in RAW.finditer(code):
                    read.setdefault(rel, {}).setdefault(m.group(1), n)
    for nm, where in sorted(named.items()):
        if nm not in actions and nm not in GODOT_UI:
            bad.append("%s (asked for at %s) is not in the controls file" % (nm, where))

    listed = {}
    raw_routes = 0
    for name, spec in sorted(raw.items()):
        route, gap = spec.get("pad_route"), spec.get("pad_gap")
        if words(route) == words(gap):
            bad.append("raw %s: needs exactly one of pad_route or pad_gap, in words" % name)
        elif words(gap):
            gaps.append("raw %s (%s): %s" % (name, spec.get("what", ""), gap))
        else:
            raw_routes += 1
        for inp in spec.get("inputs", []):
            listed.setdefault(spec.get("file", ""), set()).add(inp)
    raw_count = 0
    for rel, consts in sorted(read.items()):
        for const, n in sorted(consts.items()):
            raw_count += 1
            if const not in listed.get(rel, set()):
                bad.append("%s:%d reads %s itself, and the controls file's \"raw\" part does not list it" % (rel, n, const))
    for rel, consts in sorted(listed.items()):
        for const in sorted(consts - set(read.get(rel, {}))):
            bad.append("raw lists %s in %s, which no longer reads it" % (const, rel))

    for g in gaps:
        print("PADMAP: gap " + g)
    for b in bad:
        print("PADMAP: bad " + b)
    raw_gaps = sum(1 for g in gaps if g.startswith("raw "))
    summary = "%d actions: %d on a pad, %d by another way, %d not yet; %d raw inputs in %d scripts, %d uses: %d by another way on a pad, %d not yet; %d action names asked for" % (
        len(actions), on_pad, routed, len(gaps) - raw_gaps, raw_count, len(read), len(raw), raw_routes, raw_gaps, len(named))
    if bad:
        print("PADMAP: FAIL (%d broken rules; %s)" % (len(bad), summary))
        return 1
    print("PADMAP: PASS (%s)" % summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
