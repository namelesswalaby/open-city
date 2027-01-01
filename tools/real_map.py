#!/usr/bin/env python3
"""The whole of the map the player plays loads (NAM-123), and the check can tell when it does not.

    python3 tools/real_map.py [--godot PATH] [--parts 3] [--port 24701] [--logs FOLDER]      the check
    python3 tools/real_map.py --faults [...]      the same on a copy of the project with faults made in its files:
                                                  REALMAP_FAULTS: PASS when every one of them was found and named
    python3 tools/real_map.py --write             writes what the map holds now into tools/real_map.json

The ordinary load check builds the old test town, and --models builds the real map only along two lines. This
  - reads every data file in mods/ (a spoiled one is not always opened at the start of the game);
  - starts --parts copies of the game side by side, which share every square of base:region between them and build each by
    the loader's own steps (tools/real_map.gd: M1 to M6); any ERROR or WARNING line in a log is a fault;
  - holds what the map has against tools/real_map.json: a block gone, or standing on fewer squares, or with less than half of
    its pieces or its things left; a road, a line, a river gone. So a town that loads without a word, and is empty, is a fault.
    More than is written there is never one. When something is taken away on purpose, run --write and land the two together.

Ends REALMAP: PASS or REALMAP: FAIL. Paint a block has too much of, and the ground leaves off, is said and not judged. It judges no look, no sound, and nothing that only happens as you play.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECORD = "tools/real_map.json"
WHAT = ("squares", "pieces", "buildings", "things")
ERROR = re.compile(r"ERROR|Parse Error|IMPORT NEEDED|WARNING:|Mods: refused|REALMAP BAD")
LOOK = re.compile(r"WARNING: City: block '[^']+' has more than \d+ paint slabs")     # paint left off the ground: a look, said and not judged
PART = re.compile(r"^REALMAP PART (\d+)/(\d+): (\d+) of (\d+) squares built \((\d+) in all\), (\d+) pieces stand, (\d+) bad", re.M)


def data_files(root):
    """Every data file under mods/ that cannot be read."""
    out = []
    n = 0
    for path in sorted((root / "mods").rglob("*.json")):
        n += 1
        try:
            json.loads(path.read_text(encoding="utf-8-sig"))
        except ValueError as e:
            out.append("the data file %s cannot be read: %s" % (path.relative_to(root).as_posix(), e))
    return n, out


def lost(was, now):
    """What the record has that the map has no more."""
    out = []
    for block, a in was["blocks"].items():
        b = now["blocks"].get(block)
        if b is None:
            out.append("%s is gone from the map (it stood on %d squares)" % (block, a[0]))
            continue
        if b[0] < a[0]:
            out.append("%s stands on %d squares, and stood on %d" % (block, b[0], a[0]))
        for i in range(1, len(WHAT)):
            if b[i] * 2 < a[i]:
                out.append("%s has %d %s left of %d" % (block, b[i], WHAT[i], a[i]))
    for key, a in was.items():
        # (metres of road: one drawn again a little shorter is no loss)
        if key != "blocks" and now.get(key, 0) < a * (0.98 if key == "ways_km" else 1):
            out.append("the map has %s %s, and had %s" % (now.get(key, 0), key, a))
    return out


def play(root, a, tag, parts, only=()):
    """The shares side by side. What each log says is wrong, what the map holds, and the squares built."""
    jobs = []
    for i in range(1, parts + 1):
        log = a.logs / ("%s_%d.log" % (tag, i))
        cmd = [a.godot, "--headless", "--path", str(root), "tools/real_map.tscn", "--", "--solo", "--map=base:region", "--bake=off",
               "--port=%d" % (a.port + i - 1), "--real-part=%d/%d" % (i, parts)]
        if only:
            cmd.append("--real-only=" + ",".join(only))
        with log.open("w") as f:
            jobs.append((i, log, subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT)))
    wrong, looks, holds, built, every = [], [], None, 0, None
    ends = time.time() + a.secs
    for i, log, job in jobs:
        try:
            code = job.wait(max(1, ends - time.time()))
        except subprocess.TimeoutExpired:
            job.kill()
            job.wait()
            code = "none: stopped after %d s" % a.secs
        text = log.read_text(errors="replace")
        lines = text.splitlines()
        if code != 0:
            wrong.append("share %d ended with exit code %s" % (i, code))
        if "MAP base:region" not in lines:
            wrong.append("share %d did not open the real map" % i)
        for n, line in enumerate(lines):
            if LOOK.search(line):
                looks.append(line)
            elif ERROR.search(line):
                # (the line under one of Godot's own says where it came from)
                at = lines[n + 1].strip() if n + 1 < len(lines) and lines[n + 1].lstrip().startswith("at:") else ""
                wrong.append((line.replace("REALMAP BAD ", "") + " " + at).strip().replace(str(root), ""))
        for line in lines:
            if line.startswith("REALMAP HOLDS "):
                holds = json.loads(line[14:])
        m = PART.search(text)
        if not m:
            wrong.append("share %d never finished its squares" % i)
            continue
        if m[3] != m[4]:
            wrong.append("share %d built %s of its %s squares" % (i, m[3], m[4]))
        every = int(m[5]) if every in (None, int(m[5])) else -1
        built += int(m[3])
    if every is not None and built != every:
        wrong.append("the shares built %d squares between them, of %d" % (built, every))
    for line in dict.fromkeys(looks):
        print("REALMAP seen, and not judged here: %s" % line)
    return wrong, holds, built


def judge(root, a, tag, parts, only=()):
    n, wrong = data_files(root)
    more, holds, built = play(root, a, tag, parts, only)
    wrong += more
    if holds is None:
        wrong.append("nothing said what the map holds")
    else:
        wrong += lost(json.loads((root / RECORD).read_text()), holds)
    return list(dict.fromkeys(wrong)), holds, built, n


# --- the faults ---

def make_faults(root):
    """Spoils files in `root`, a copy. [(what was done, what must be said of it)], and the blocks it touched."""
    blocks = root / "mods/base/blocks"
    out = []

    def put(path, text):
        path.unlink()                    # (the copy's files are links to the project's own: never written through)
        path.write_text(text, encoding="utf-8")

    def scene(name):
        return blocks / (name + ".tscn")

    (scene("oxgate_big_70_82")).unlink()
    out.append(("a block of Oxgate's downtown deleted", r"base:oxgate_big_70_82 at \(-70, 82\) is on the map and not in the city"))

    path = scene("oxgate_big_70_83")
    text = path.read_text(encoding="utf-8")
    put(path, text[:len(text) // 2].rsplit("\n", 1)[0] + "\n[node name=")
    out.append(("a block's file cut off half way", r"oxgate_big_70_83"))

    path = scene("oxgate_big_71_81")
    text = path.read_text(encoding="utf-8")
    put(path, text[:text.index('\n[node name="', text.index('\n[node name="') + 1)] + "\n")
    out.append(("a block that loads and is empty", r"base:oxgate_big_71_81 has 0 pieces left of"))

    path = scene("oxgate_big_70_81")
    text = path.read_text(encoding="utf-8")
    assert 'thing = "base:' in text
    put(path, re.sub(r'thing = "base:\w+"', 'thing = "base:no_such_thing"', text, count=1))
    out.append(("a parked car nobody has made", r"base:oxgate_big_70_81 puts out a base:no_such_thing"))

    path = scene("oxgate_big_70_81")
    text = path.read_text(encoding="utf-8")
    assert "models/tree_poplar.glb" in text
    put(path, re.sub(r"models/tree_(oak|poplar)\.glb", "models/tree_nobody_made.glb", text))
    out.append(("a tree whose model is not there", r"tree_nobody_made\.glb"))

    path = scene("oxgate_big_72_81")
    model = re.search(r'path="res://(mods/base/models/[^"]+\.glb)"', path.read_text(encoding="utf-8"))[1]
    put(path, path.read_text(encoding="utf-8").replace(model, model.replace(".glb", "_gone.glb")))
    out.append(("a building whose model is not there", re.escape(Path(model).stem + "_gone")))

    path = root / "mods/base/maps/region.json"
    region = json.loads(path.read_text(encoding="utf-8"))
    region["cells"] = [c for c in region["cells"] if c["block"] != "base:oxgate_big_72_83"]
    gone = region["ways"].pop()
    put(path, json.dumps(region))
    out.append(("a square taken off the map", r"base:oxgate_big_72_83 is gone from the map"))
    out.append(("a road (%s) taken off the map" % gone["name"], r"the map has \d+ ways, and had"))

    path = root / "tools/way_out.gd"
    put(path, path.read_text(encoding="utf-8") + "\nfunc broken(:\n")
    out.append(("a script with a slip in it", r"the script tools/way_out\.gd does not load"))

    path = root / "mods/base/lore/city.json"
    put(path, path.read_text(encoding="utf-8").rstrip()[:-1])
    out.append(("a data file cut off", r"the data file mods/base/lore/city\.json cannot be read"))
    return out, ["oxgate_big_%s" % b for b in ("70_81", "70_83", "71_81", "71_82", "72_81")]


def copy_of(root, to):
    """The project again, its files linked and not copied (the import is large). Git's own folder is left out."""
    def link(src, dst):
        try:
            os.link(src, dst)
        except OSError:
            shutil.copy2(src, dst)       # (another disk)
    # (.godot holds lists Godot writes again: those are real copies, so that the project's own are not touched)
    shutil.copytree(root, to, copy_function=link, symlinks=True, ignore=shutil.ignore_patterns(".git", ".test", "__pycache__", ".godot"))
    shutil.copytree(root / ".godot/imported", to / ".godot/imported", copy_function=link)
    for f in (root / ".godot").iterdir():
        if f.is_file():
            shutil.copy2(f, to / ".godot" / f.name)


def faults(a):
    with tempfile.TemporaryDirectory(dir=a.copy_in, prefix="real_map_") as tmp:
        root = Path(tmp) / "broken"
        copy_of(ROOT, root)
        made, only = make_faults(root)
        wrong, _, _, _ = judge(root, a, "real_map_faults", 1, only)
    # (what was said of each goes in a file, not on the screen: it quotes Godot's own errors, and a reader of this
    # script's output would take a made one for a real one)
    (a.logs / "real_map_faults_said.txt").write_text("\n".join(wrong) + "\n", encoding="utf-8")
    missed = 0
    for what, says in made:
        hit = next((w for w in wrong if re.search(says, w)), None)
        print("REALMAP_FAULTS %s: %s" % ("named" if hit else "MISSED", what))
        missed += hit is None
    # The unspoilt square beside them stays unnamed, or "found" would mean nothing.
    blamed = [w for w in wrong if "oxgate_big_71_82" in w]
    for w in blamed:
        print("REALMAP_FAULTS a good square was blamed: %s" % w)
    ok = not missed and not blamed
    print("REALMAP_FAULTS: %s (%d of %d made faults found)" % ("PASS" if ok else "FAIL", len(made) - missed, len(made)))
    return ok


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--godot", default=os.environ.get("GODOT") or shutil.which("godot") or "godot")
    p.add_argument("--parts", type=int, default=3)
    p.add_argument("--port", type=int, default=24701)
    p.add_argument("--secs", type=int, default=900)
    p.add_argument("--logs", type=Path, default=ROOT / ".test/real_map")
    p.add_argument("--copy-in", default=None, help="where --faults puts its copy of the project (the same disk is quickest)")
    p.add_argument("--faults", action="store_true")
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    a.logs.mkdir(parents=True, exist_ok=True)
    if a.faults:
        return 0 if faults(a) else 1
    began = time.time()
    if a.write:
        wrong, holds, _ = play(ROOT, a, "real_map_write", 1, ["none"])
        if holds is None:
            print("REALMAP: nothing written: %s" % "; ".join(wrong[:5]))
            return 1
        blocks = holds.pop("blocks")
        body = ",\n".join("  %s: %s" % (json.dumps(b), json.dumps(blocks[b])) for b in sorted(blocks))
        rest = "".join(' "%s": %s,\n' % (k, json.dumps(holds[k])) for k in sorted(holds))
        (ROOT / RECORD).write_text('{\n%s "blocks": {\n%s\n }\n}\n' % (rest, body), encoding="utf-8", newline="\n")
        print("REALMAP written: %d blocks" % len(blocks))
        return 0
    wrong, holds, built, files = judge(ROOT, a, "real_map", a.parts)
    for w in wrong[:60]:
        print("REALMAP FAIL: %s" % w)
    if len(wrong) > 60:
        print("REALMAP ... and %d more" % (len(wrong) - 60))
    print("REALMAP: %s (%d squares built, %d blocks, %d data files, %d faults, %.0f s)" % (
        "FAIL" if wrong else "PASS", built, len((holds or {}).get("blocks", {})), files, len(wrong), time.time() - began))
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
