#!/usr/bin/env python3
"""Check: no prompt says "Use" or "Interact" without naming its key (item 193).

A guest playing for the first time read the cottage's "Hold Use to take it" and asked what
Use is. Every prompt the game shows now writes its key as <action> (core/controls.gd,
say_keys: "Hold <use> to take it" reads "Hold [E] to take it", or "[Y]" on a pad). This reads
every string in core/ and mods/base/ (scripts, data files, block scenes) and fails one that
speaks of Use or Interact as a key ("Press Use", "Hold Interact", "Use to ...", "[Use]") with
no <action> and no [Key] in the same string. Comments and the files' "about" notes are not
read: nobody sees them in the game.

    python3 tools/prompt_keys.py                # the project
    python3 tools/prompt_keys.py --root DIR     # another copy of it (to show the check failing on old code)

Ends PROMPT_KEYS: PASS (n strings read, k with a key) or FAIL (n), each fault on a line above.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if "--root" in sys.argv:
    ROOT = sys.argv[sys.argv.index("--root") + 1]

WORD = r"(?:Use|Interact|USE|INTERACT)"
SPEAKS = re.compile(
    r"(?:\b(?:[Pp]ress|[Hh]old|[Tt]ap|[Cc]lick)\s+(?:the\s+)?" + WORD + r"\b)"      # Press Use, Hold the Interact
    r"|(?:\b" + WORD + r"\s+(?:to|key|button)\b)"                                     # Use to take it, Interact key
    r"|(?:\[\s*" + WORD + r"\s*\])"                                                    # [Use]
    r"|(?:\b(?:[Pp]ress|[Hh]old|[Tt]ap)\s+(?:the\s+)?(?:use|interact)\s+(?:key|button)\b)"   # press the use key
)
NAMES_KEY = re.compile(r"<[a-z_][a-z0-9_]*>|\[[^\]\s][^\]]{0,14}\]|\{[a-z0-9_]+\}")      # (not %s: the cottage's line had one, for its name)
GD_STRING = re.compile(r'"((?:[^"\\\n]|\\.)*)"')


def gd_strings(text):
    """Strings in a GDScript file, leaving out comments (a # outside a string)."""
    for line in text.splitlines():
        code = ""
        in_str = False
        i = 0
        while i < len(line):
            c = line[i]
            if c == "\\" and in_str:
                code += line[i:i + 2]
                i += 2
                continue
            if c == '"':
                in_str = not in_str
            elif c == "#" and not in_str:
                break
            code += c
            i += 1
        for m in GD_STRING.finditer(code):
            yield m.group(1)


def json_strings(node, key=""):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ("about", "_about", "note_for_modders", "comment"):
                continue
            yield from json_strings(v, k)
    elif isinstance(node, list):
        for v in node:
            yield from json_strings(v, key)
    elif isinstance(node, str):
        yield node


def tscn_strings(text):
    for line in text.splitlines():
        if line.startswith("editor_description") or line.startswith("metadata/"):
            continue
        for m in GD_STRING.finditer(line):
            yield m.group(1)


def main():
    read = 0
    keyed = 0
    faults = []
    for top in ("core", os.path.join("mods", "base")):
        for dirpath, dirnames, files in os.walk(os.path.join(ROOT, top)):
            dirnames.sort()
            for f in sorted(files):
                path = os.path.join(dirpath, f)
                rel = os.path.relpath(path, ROOT)
                try:
                    text = open(path, encoding="utf-8").read()
                except (UnicodeDecodeError, OSError):
                    continue
                if f.endswith(".gd"):
                    strings = list(gd_strings(text))
                elif f.endswith(".json"):
                    try:
                        strings = list(json_strings(json.loads(text)))
                    except ValueError:
                        continue
                elif f.endswith(".tscn"):
                    strings = list(tscn_strings(text))
                else:
                    continue
                if "--break" in sys.argv and rel == os.path.join("core", "main.gd"):   # P100: a planted prompt with no key
                    strings = strings + ["Hold Use to take it"]
                for s in strings:
                    read += 1
                    if "<use>" in s or "<interact>" in s:
                        keyed += 1
                    if SPEAKS.search(s) and not NAMES_KEY.search(s):
                        faults.append((rel, s))
    for rel, s in faults:
        print("PROMPT: %s says %r and names no key (write the key as <use>: core/controls.gd, say_keys)" % (rel, s[:90]))
    if faults:
        print("PROMPT_KEYS: FAIL (%d)" % len(faults))
        return 1
    if keyed == 0:
        print("PROMPT_KEYS: FAIL (no string names <use>: the prompts were not found, so nothing was checked)")
        return 1
    print("PROMPT_KEYS: PASS (%d strings read, %d name <use> or <interact>)" % (read, keyed))
    return 0


if __name__ == "__main__":
    sys.exit(main())
