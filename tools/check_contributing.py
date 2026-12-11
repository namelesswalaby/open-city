#!/usr/bin/env python3
"""Is CONTRIBUTING.md still true to tools/? (pool item P5, Iteration 270). Reads files only: no Godot.

    python3 tools/check_contributing.py [--break=R1|R2|R3|R4|R5|R6|R7|R8|R9]

  R1 every file and folder in tools/ (not a .uid, not __pycache__) is named in CONTRIBUTING.md;
  R2 every check in tools/sweep.json is named there: its own switch (the first `--` one that is not
     --host, --solo, --map= or --lag=), or the script its `cmd` runs;
  R3 every `--switch` written in CONTRIBUTING.md is read somewhere: in core/, tools/ or a mod's scripts;
  R4 every `tools/...` path written in CONTRIBUTING.md exists;
  R5 every `core/...`, `mods/...`, `art/...` and `preview/...` path written there exists (one with a
     `<placeholder>` or a `*` is not judged) (P77, Iteration 357, as R6 to R9);
  R6 every verdict word it promises (`NAME: PASS`) is in the code somewhere: a tool that now says
     another word fails here;
  R7 no command is written `python tools/...` or `python art/...`: a Mac has only `python3` (the
     document says once, under "Checking a change", what to type on Windows);
  R8 every `--switch` and sub-command written after `python3 tools/<x>.py` is in that script itself;
  R9 every `-Parameter` written after `pwsh -File tools/<x>.ps1` (or `powershell -File`) is a
     `$Parameter` of that script.

Ends CONTRIBUTING: PASS or CONTRIBUTING: FAIL (n), each fault on a line of its own, exit 1 on a fail.
`--break=R1` (a made tool file), `R2` (a made sweep check), `R3` (a made switch in the text) and `R4` (a
made path in the text), `R5` (a made core/ path), `R6` (a made verdict word), `R7` (a `python` command),
`R8` (a made switch after a real tool) and `R9` (a made parameter after a real .ps1) each spoil what is
read, in memory, and must turn that rule red.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAIN = ("--host", "--solo")


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8", errors="ignore") as f:
        return f.read()


def named(doc, word):
    """`word` in the text, not as the start of a longer name (tools/lag.gd is not tools/lag.gd.uid's)."""
    return re.search(r"(?<![\w-])" + re.escape(word) + r"(?![\w-])", doc) is not None


def own_switch(check):
    if "cmd" in check:
        return next((a for a in check["cmd"] if a.startswith("tools/")), check["cmd"][0])
    for a in check.get("args", []):
        if a.startswith("--") and a not in PLAIN and not a.startswith(("--map=", "--lag=")):
            return a.split("=")[0]
    return None


def main(argv):
    broken = next((a.split("=", 1)[1] for a in argv[1:] if a.startswith("--break=")), "")
    doc = "\n".join(read(p) for p in ("CONTRIBUTING.md", "docs/testing_catalog.md", "docs/watcher_ops.md"))
    tools = sorted(f for f in os.listdir(os.path.join(ROOT, "tools"))
                   if not f.endswith(".uid") and f != "__pycache__" and not f.startswith("."))
    checks = json.loads(read("tools/sweep.json"))["checks"]
    if broken == "R1":
        tools.append("made_up_tool.py")
    if broken == "R2":
        checks.append({"name": "made_up", "args": ["--host", "--made-up-check"]})
    if broken == "R3":
        doc += "\n`--made-up-switch`\n"
    if broken == "R4":
        doc += "\n`tools/made_up_path.py`\n"
    if broken == "R5":
        doc += "\n`core/made_up_script.gd`\n"
    if broken == "R6":
        doc += "\n`MADEUPWORD: PASS`\n"
    if broken == "R7":
        doc += "\n`python tools/mod_docs.py`\n"
    if broken == "R8":
        doc += "\n`python3 tools/mod_docs.py --made-up-flag`\n"
    if broken == "R9":
        doc += "\n`pwsh -File tools/test.ps1 -MadeUpParameter 3`\n"
    code = ""
    for f in glob.glob(os.path.join(ROOT, "core", "**", "*.gd"), recursive=True) + \
            glob.glob(os.path.join(ROOT, "mods", "**", "*.gd"), recursive=True) + \
            glob.glob(os.path.join(ROOT, "tools", "**", "*"), recursive=True):
        if os.path.isfile(f) and not f.endswith((".uid", ".pyc", ".png", ".wav", ".ogg")) and \
                os.path.basename(f) != "check_contributing.py":   # its own made-up switch is not a reading
            with open(f, encoding="utf-8", errors="ignore") as h:
                code += h.read()
    # A tool core/main.gd starts by a switch counts as named when its switch is: the switches in the
    # three lines above each load("res://tools/x.gd").
    switches = {}
    lines = read("core/main.gd").split("\n")
    for i, line in enumerate(lines):
        for m in re.finditer(r"res://tools/([a-z_0-9]+\.gd)", line):
            near = "\n".join(lines[max(0, i - 3):i + 1])
            switches.setdefault(m.group(1), set()).update(re.findall(r'"(--[a-z0-9_-]+)', near))
    faults = []
    for t in tools:
        if not named(doc, "tools/" + t) and not named(doc, t) and \
                not any(named(doc, s) for s in switches.get(t, ())):
            faults.append("R1 tools/%s is not named in CONTRIBUTING.md" % t)
    for c in checks:
        sw = own_switch(c)
        if sw and not named(doc, sw):
            faults.append("R2 the sweep's check %s (%s) is not named in CONTRIBUTING.md" % (c["name"], sw))
    for sw in sorted(set(re.findall(r"(?<![\w-])(--[a-z][a-z0-9_-]*)", doc))):
        if sw not in code:
            faults.append("R3 %s is written in CONTRIBUTING.md and read nowhere" % sw)
    for p in sorted(set(re.findall(r"tools/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*", doc))):
        p = p.rstrip(".")
        if not os.path.exists(os.path.join(ROOT, p)):
            faults.append("R4 %s is written in CONTRIBUTING.md and does not exist" % p)
    for p in sorted(set(re.findall(r"(?<![\w/.:-])((?:core|mods|art|preview)/[A-Za-z0-9_.<>*/-]*[A-Za-z0-9_>*])", doc))):
        if "<" not in p and "*" not in p and not os.path.exists(os.path.join(ROOT, p)):
            faults.append("R5 %s is written in CONTRIBUTING.md and does not exist" % p)
    for w in sorted(set(re.findall(r"\b([A-Z][A-Z0-9_]{2,}): PASS", doc))):
        if w not in code:
            faults.append("R6 %s: PASS is promised in CONTRIBUTING.md and no code says %s" % (w, w))
    spans = re.findall(r"`([^`\n]+)`", doc) + re.findall(r"^    (\S.*)$", doc, re.M)
    for sp in sorted(set(spans)):
        if re.match(r"python (tools|art)/", sp):
            faults.append("R7 `%s`: a Mac has no `python`, write `python3`" % sp)
        m = re.match(r"python3 (tools/[\w.]+\.py)(.*)$", sp)
        if m and os.path.isfile(os.path.join(ROOT, m.group(1))):
            src = read(m.group(1))
            for fl in re.findall(r"(?<![\w-])(--[a-z][a-z0-9_-]*)", m.group(2)):
                if fl not in src:
                    faults.append("R8 `%s`: %s is not in %s" % (sp, fl, m.group(1)))
            sub = re.match(r"\s+([a-z]\w*)\b", m.group(2))
            if sub and '"%s"' % sub.group(1) not in src and "'%s'" % sub.group(1) not in src:
                faults.append("R8 `%s`: the sub-command %s is not in %s" % (sp, sub.group(1), m.group(1)))
        m = re.match(r"(?:pwsh|powershell) -File (tools/[\w.]+\.ps1)(.*)$", sp)
        if m and os.path.isfile(os.path.join(ROOT, m.group(1))):
            src = read(m.group(1))
            for par in re.findall(r"\s-([A-Z]\w+)", m.group(2)):
                if not re.search(r"\$" + par + r"\b", src, re.I):
                    faults.append("R9 `%s`: -%s is not a parameter of %s" % (sp, par, m.group(1)))
    for f in faults:
        print(f)
    print("CONTRIBUTING: counted %d tools, %d sweep checks" % (len(tools), len(checks)))
    print("CONTRIBUTING: PASS" if not faults else "CONTRIBUTING: FAIL (%d)" % len(faults))
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
