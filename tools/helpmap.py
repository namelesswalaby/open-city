#!/usr/bin/env python3
"""The list of every control ([F1]) and the how-to-play card against the input map (pool P83).

Reads the controls files (mods/*/controls/*.json, base first; a later mod's action, help section
or how-to section replacing the earlier one whole, as core/controls.gd does) and holds the
"help" rows (core/help_view.gd) and the "howto" rows (core/howto.gd) to these rules:

  listed    every action in the input map is named by a row of the [F1] list or the card
  exists    every action a row names is in the input map (Godot's ui_ actions only if a file binds them)
  key       every [Key] a row shows is a key bound now to one of the row's actions; or, for what
            the code reads itself (the mouse's buttons and wheel), an input the "raw" part lists
  key_told  every action bound to a key has one of its keys shown on a row that names it
  pad       every {button} a row shows is bound now to one of the row's actions (a stick's axis
            as {ls} or {rs}, a trigger as {lt} or {rt}, any d-pad button as {dpad}), and is a
            button some pad has
  pad_told  every action bound to a pad button or axis has one of them shown on a row that names
            it ([F1] rows without a pad line show their keys on a pad, so they tell no button)

The card's keys and buttons are read from the bindings when it is drawn (core/howto.gd row_line),
so only its actions are held to "exists". The list's are written by hand, so all of it is; when the
player moves a control in the Keys tab, the list draws that row from the bindings instead
(core/help_view.gd line_of; `-- --host --howto` checks that half).

Prints one `HELPMAP: bad ...` line for each rule broken, and ends `HELPMAP: PASS (...)` or
`HELPMAP: FAIL (...)`.

  python3 tools/helpmap.py [--root DIR] [--break WHAT]
    --break unlisted   drops every [F1] row that names "jump": must go red (listed)
    --break moved      binds "jump" to J in the file, the list still saying Space: must go red (key, key_told)
    --break stray      adds {lb} to the run row: must go red (pad)
    --break ghost      adds a row for an action no file makes: must go red (exists)
"""
import argparse, glob, json, os, re, sys

CAP = {"Escape": "Esc", "Period": ".", "Comma": ",", "Slash": "/", "Semicolon": ";", "Apostrophe": "'",
       "Minus": "-", "Equal": "=", "BracketLeft": "[", "BracketRight": "]"}                       # core/howto.gd CAP: how a key is written on its cap
AXIS_TOKEN = {"left_x": "ls", "left_y": "ls", "right_x": "rs", "right_y": "rs", "lt": "lt", "rt": "rt"}
DPAD = {"up", "down", "left", "right"}
TOKENS = {"a", "b", "x", "y", "back", "start", "guide", "l3", "r3", "lb", "rb", "lt", "rt", "up", "down",
          "left", "right", "ls", "rs", "dpad"}            # core/controls.gd TOKENS
MOUSE = {"Left mouse": ["MOUSE_BUTTON_LEFT"], "Right mouse": ["MOUSE_BUTTON_RIGHT"],
         "Middle mouse": ["MOUSE_BUTTON_MIDDLE"], "Wheel": ["MOUSE_BUTTON_WHEEL_UP", "MOUSE_BUTTON_WHEEL_DOWN"]}
KEY = re.compile(r"\[([^\]]+)\]")
PAD = re.compile(r"\{([^}]+)\}")
RANGE = re.compile(r"\[([0-9A-Z])\] to \[([0-9A-Z])\]")


def mod_dirs(root):
    base = os.path.join(root, "mods", "base")
    others = sorted(d for d in glob.glob(os.path.join(root, "mods", "*")) if os.path.isdir(d) and d != base)
    return [base] + others


def read_controls(root):
    actions, raw, help_, howto = {}, {}, {}, {}
    for d in mod_dirs(root):
        for path in sorted(glob.glob(os.path.join(d, "controls", "*.json"))):
            with open(path) as f:
                data = json.load(f)
            for name, spec in (data.get("actions") or {}).items():
                actions[name] = spec
            for name, spec in (data.get("raw") or {}).items():
                if name != "about":
                    raw[name] = spec
            for name, spec in (data.get("help") or {}).items():
                help_[name] = spec
            for name, spec in (data.get("howto") or {}).items():
                howto[name] = spec
    return actions, raw, help_, howto


def keys_shown(markup):
    """Every key a line shows, "[2] to [9]" counted as 2, 3, ... 9."""
    out = {"]"} if "[]]" in markup else set()        # the ] key's cap (core/controls.gd pieces)
    out |= set(KEY.findall(markup.replace("[]]", "")))
    for lo, hi in RANGE.findall(markup):
        if ord(lo) <= ord(hi):
            out |= {chr(c) for c in range(ord(lo), ord(hi) + 1)}
    return out


def caps(spec):
    return {CAP.get(k, k) for k in spec.get("keys", [])}


def pads(spec):
    out = set(spec.get("buttons", []))
    for ax in spec.get("axes", []):
        t = AXIS_TOKEN.get(ax.rstrip("+-"))
        if t:
            out.add(t)
    if out & DPAD:
        out.add("dpad")
    return out


def check(actions, raw, help_, howto):
    bad = []
    raw_inputs = {i for spec in raw.values() for i in spec.get("inputs", [])}
    named = set()
    key_told, pad_told = set(), set()
    rows = 0
    for sid, section in sorted(help_.items()):
        for row in section.get("rows", []):
            rows += 1
            what = "[F1] %s / %s" % (sid, str(row.get("what", "?"))[:48])
            acts = [a for a in row.get("actions", [])]
            known = [a for a in acts if a in actions]
            for a in acts:
                named.add(a)
                if a not in actions:
                    bad.append("%s: names %s, which is not in the input map" % (what, a))
            bound_keys = set().union(*[caps(actions[a]) for a in known]) if known else set()
            bound_pads = set().union(*[pads(actions[a]) for a in known]) if known else set()
            shown = keys_shown(str(row.get("keys", "")))
            for k in sorted(shown):
                if k in bound_keys:
                    continue
                if k in MOUSE and set(MOUSE[k]) & raw_inputs:
                    continue
                bad.append("%s: shows [%s], which none of %s is bound to" % (what, k, acts or "its actions (it names none)"))
            for a in known:
                if caps(actions[a]) & shown:
                    key_told.add(a)
            pad_line = row.get("pad")
            shown_pads = set(PAD.findall(str(pad_line))) if pad_line else set()
            for t in sorted(shown_pads):
                if t not in TOKENS:
                    bad.append("%s: shows {%s}, a button no pad has" % (what, t))
                elif t not in bound_pads:
                    bad.append("%s: shows {%s}, which none of %s is bound to" % (what, t, acts or "its actions (it names none)"))
            for a in known:
                if pads(actions[a]) & shown_pads:
                    pad_told.add(a)
    card_rows = 0
    for sid, section in sorted(howto.items()):
        group = section.get("rows", []) if isinstance(section, dict) else []
        if sid == "close" and isinstance(section, dict):
            group = [section]
        for row in group:
            card_rows += 1
            for a in row.get("actions", []):
                named.add(a)
                if a not in actions:
                    bad.append("card %s / %s: names %s, which is not in the input map" % (sid, row.get("what", "?"), a))
    for a in sorted(actions):
        if a not in named:
            bad.append("%s is in the input map and on no row of the [F1] list or the card" % a)
            continue
        if actions[a].get("keys") and a not in key_told:
            bad.append("%s is bound to %s and no row naming it shows that key" % (a, sorted(caps(actions[a]))))
        if pads(actions[a]) and a not in pad_told:
            bad.append("%s is bound to %s on a pad and no row naming it shows that" % (a, sorted(pads(actions[a]) - {"dpad"})))
    summary = "%d actions; [F1]: %d rows in %d sections; the card: %d rows; %d keys and %d pad bindings told" % (
        len(actions), rows, len(help_), card_rows, len(key_told), len(pad_told))
    return bad, summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--break", dest="brk", default=os.environ.get("OC_HELPMAP_BREAK", ""))
    a = ap.parse_args()
    actions, raw, help_, howto = read_controls(a.root)
    if a.brk == "unlisted":
        for section in help_.values():
            section["rows"] = [r for r in section.get("rows", []) if "jump" not in r.get("actions", [])]
        for section in howto.values():
            if isinstance(section, dict) and "rows" in section:
                section["rows"] = [r for r in section["rows"] if "jump" not in r.get("actions", [])]
    elif a.brk == "moved":
        actions["jump"] = dict(actions["jump"], keys=["J"])
    elif a.brk == "stray":
        for section in help_.values():
            for r in section.get("rows", []):
                if r.get("actions") == ["sprint"]:
                    r["pad"] = str(r.get("pad", "")) + " {lb}"
    elif a.brk == "ghost":
        next(iter(help_.values()))["rows"].append({"what": "a ghost", "keys": "[F12]", "actions": ["no_such_action"]})
    elif a.brk:
        print("HELPMAP: FAIL (no such --break: %s)" % a.brk)
        return 2
    bad, summary = check(actions, raw, help_, howto)
    for b in bad:
        print("HELPMAP: bad " + b)
    if bad:
        print("HELPMAP: FAIL (%d broken rules; %s)" % (len(bad), summary))
        return 1
    print("HELPMAP: PASS (%s)" % summary)
    return 0


if __name__ == "__main__":
    sys.exit(main())
