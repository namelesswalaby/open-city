"""Private, offline check of the Lake Line's pictures (tools/lake_line.gd, `--lakeline-shots`, `_shots()`).
Plain Python with Pillow; it only reads files, starts no game and uses no network.

Run:  python tools/validate_lake_shots.py [folder]       (the folder `_shots()` writes to, .test/lakeline)
      python tools/validate_lake_shots.py --selftest     (synthetic controls only: no real shot is read)
Ends with "VALIDATE_LAKE_SHOTS: PASS" or "VALIDATE_LAKE_SHOTS: FAIL" (the selftest with "VALIDATE_LAKE_SHOTS
SELFTEST: PASS" or "FAIL"). Exit 0 on a pass, 1 on a fail, 2 when it could not be run at all (no Pillow, a
lake_line.gd it cannot read the views from, a bad command line): that is unknown, never a pass.

Which shots: read from lake_line.gd itself, so the list cannot drift. `_shots()` takes every view in its `views`
list once by day (hour 14.0) and once by night (hour 22.3), and saves `<view>_day.jpg` and `<view>_night.jpg`:
six views, twelve files. If the file no longer lists six views, or no longer names its folder and the two times,
this stops with exit 2 rather than judging a guess.

Each rule's line begins with its name; a flagged file is named under it with the figures that flagged it:
  missing     every expected file exists (no such name, or a link to nothing, is missing)
  unreadable  the file can be read (a folder or a refused read is flagged), is more than 0 bytes, and Pillow decodes
              all of it as a JPEG (truncated data, garbage, or another format under a .jpg name is flagged, with
              Pillow's own words)
  empty       a decoded picture that is one flat colour: every channel's standard deviation is under EMPTY_STD
              (1.5 of 255). Mean colour and the deviations are printed. A black or grey frame is "empty"
  duplicate   two DIFFERENT views whose pictures are the same: "pixel-identical" (the decoded pixels hash the
              same) or "near-identical" (their 32x32 RGB box-averaged samples differ by a mean of SAME_MAD, 2.0 of
              255, or less: the same frame saved again), or "near-identical, re-encoded" (another JPEG quality leaves
              fine noise that can exceed SAME_MAD, so a pair also counts when its 4x4 samples differ by a mean of
              COARSE_MAD, 1.5, or less AND its 32x32 difference is at most NOISE_RATIO, half, of the less detailed
              picture's own detail AND at most NOISE_CAP, 12). Both files are named
  frozen      ONE view whose night shot is its day shot again, in the same two senses: the time of day changed
              between the two (14.0, then 22.3) and the picture did not. The night file is named
Only files that decoded and are not empty are compared (a flagged file is not flagged twice). The same-view day/night
pair is judged "frozen", never "duplicate".

What this is not: no word here about how a picture looks. It cannot say a shot is good, lit, composed or the
right place; passing means only that the twelve files exist, decode, are not blank, and are not copies of each
other or of their own day. The two thresholds are measures of sameness, not of taste.

--selftest builds twelve synthetic pictures in memory (random rectangles, bright by day, dark by night, a
different pattern for each file) and judges them with the same code: the clean set must raise nothing, and each
fault (a missing file, nothing, garbage, 0 bytes, a truncated JPEG, a PNG under a .jpg name, a black frame, a grey
frame, an identical copy of another view, a re-encoded copy of another view, a night shot equal to its day, a
re-encoded day as the night, three faults at once, every file gone) must raise exactly that rule on exactly those
files and no other. Nothing is written to disk.
"""
import hashlib
import io
import os
import random
import re
import sys

try:
    from PIL import Image, ImageDraw, ImageStat
except ImportError as e:
    print("VALIDATE_LAKE_SHOTS: FAIL (Pillow is not installed: %s)" % e)
    sys.exit(2)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
GD = os.path.join(HERE, "lake_line.gd")
TIMES = ("day", "night")        # (lake_line.gd's `"day" if hour < 18 else "night"`)
RULES = ("missing", "unreadable", "empty", "duplicate", "frozen")
EMPTY_STD = 1.5                 # a picture whose every channel deviates less than this (of 255) is one flat colour
SAME_MAD = 2.0                  # two pictures differing by a mean of this much (of 255) or less are the same
SIG = 32                        # the side of the box-averaged sample two pictures are compared on
# A re-encoded copy (another JPEG quality) is not exact: chroma subsampling and coarser quantising leave fine, zero-mean
# noise that can push the 32x32 difference past SAME_MAD, most on bright, busy pictures. That noise averages out at coarse
# scale, and a different picture does not. So two pictures are also "near-identical, re-encoded" when ALL of these hold:
COARSE = 4                      # the side of a very coarse sample: the picture's large shapes and light
COARSE_MAD = 1.5                #   1. the coarse samples differ by a mean of this much (of 255) or less
NOISE_RATIO = 0.5               #   2. the 32x32 difference is at most this fraction of the less detailed picture's own detail
NOISE_CAP = 12.0                #   3. and never more than this (of 255), whatever the detail
BOX =getattr(getattr(Image, "Resampling", Image), "BOX")
WHAT = {
    "missing": "every expected file is there",
    "unreadable": "every file is more than 0 bytes and decodes in full as a JPEG",
    "empty": "no picture is one flat colour (every channel's standard deviation %.1f or more, of 255)" % EMPTY_STD,
    "duplicate": "no two different views are the same picture (mean difference over %.1f of 255 on a %dx%d sample, and not a re-encode of one)" % (SAME_MAD, SIG, SIG),
    "frozen": "no view's night shot is its day shot again (the same measures)",
}


def shot_name(view, when):
    return "%s_%s.jpg" % (view, when)


def shot_names(views):
    return [shot_name(v, w) for v in views for w in TIMES]


def read_shots(gd_path=GD):
    """(the views, the folder from the project's root) that lake_line.gd's _shots() saves; ValueError if it does not say."""
    with open(gd_path, encoding="utf-8") as f:
        text = f.read()
    at = text.find("func _shots()")
    if at < 0:
        raise ValueError("lake_line.gd has no func _shots()")
    body = text[at:]
    start = body.find("var views")
    end = body.find("\n\t]", start) if start >= 0 else -1
    if start < 0 or end < 0:
        raise ValueError("_shots() has no `var views` list ending in a tab-indented ]")
    views = re.findall(r'^\s*\["(\w+)",', body[start:end], re.M)
    if len(views) != 6 or len(set(views)) != 6:
        raise ValueError("_shots() lists %d views (%s), not six different ones" % (len(views), ", ".join(views)))
    saved = re.search(r'"res://(\.test/[\w/]+)/%s_%s\.jpg"', body)
    if not saved:
        raise ValueError("_shots() no longer saves res://<folder>/%s_%s.jpg")
    if '"day"' not in body or '"night"' not in body:
        raise ValueError("_shots() no longer names \"day\" and \"night\"")
    return views, saved.group(1)


def mean_diff(a, b):
    """The mean absolute difference (of 255) between two samples of the same size."""
    return sum(abs(x - y) for x, y in zip(a, b)) / float(len(a))


def detail(sig):
    """A picture's own detail: the mean distance of its sample's values from their own channel's mean (of 255)."""
    total = 0.0
    for c in range(3):
        ch = sig[c::3]
        mid = sum(ch) / float(len(ch))
        total += sum(abs(v - mid) for v in ch)
    return total / len(sig)


def sameness(a, b):
    """How two decoded, non-empty pictures are the same picture, or None. Each is (pixel hash, 32x32 sample, coarse
    sample, detail of the 32x32 sample)."""
    if a[0] == b[0]:
        return "pixel-identical"
    mad = mean_diff(a[1], b[1])
    if mad <= SAME_MAD:
        return "near-identical, mean difference %.2f of 255" % mad
    coarse = mean_diff(a[2], b[2])
    if coarse <= COARSE_MAD and mad <= NOISE_CAP and mad <= NOISE_RATIO * min(a[3], b[3]):
        return "near-identical, re-encoded: mean difference %.2f of 255, %.2f on %dx%d" % (mad, coarse, COARSE, COARSE)
    return None


def judge(views, fetch):
    """Judge every shot of `views`. fetch(name) gives the file's bytes, None if there is no such file, and may raise
    OSError if it cannot be read. Returns {rule: [(file, what flagged it)]} and how many shots were compared."""
    flags = {r: [] for r in RULES}
    seen = {}               # name -> (hash of the decoded pixels, 32x32 sample, coarse sample, its detail): decoded, not empty
    for name in shot_names(views):
        try:
            data = fetch(name)
        except OSError as e:
            flags["unreadable"].append((name, "cannot be read (%s)" % e.__class__.__name__))
            continue
        if data is None:
            flags["missing"].append((name, "no such file"))
            continue
        if not data:
            flags["unreadable"].append((name, "0 bytes"))
            continue
        try:
            im = Image.open(io.BytesIO(data))
            kind = im.format
            im.load()
            if kind != "JPEG":
                raise ValueError("it is %s, not JPEG" % kind)
            rgb = im.convert("RGB")
        except Exception as e:      # (Pillow raises OSError, SyntaxError, ValueError, a bomb error: all mean unreadable)
            flags["unreadable"].append((name, "%d bytes, not a whole JPEG: %s" % (len(data), str(e)[:80])))
            continue
        stat = ImageStat.Stat(rgb)
        if max(stat.stddev) < EMPTY_STD:
            flags["empty"].append((name, "%dx%d, mean RGB (%.1f, %.1f, %.1f), standard deviation at most %.2f" % (
                rgb.size[0], rgb.size[1], stat.mean[0], stat.mean[1], stat.mean[2], max(stat.stddev))))
            continue
        digest = hashlib.sha256(("%dx%d" % rgb.size).encode() + rgb.tobytes()).hexdigest()
        sig = rgb.resize((SIG, SIG), BOX).tobytes()
        seen[name] = (digest, sig, rgb.resize((COARSE, COARSE), BOX).tobytes(), detail(sig))
    names = list(seen)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            how = sameness(seen[a], seen[b])
            if how is None:
                continue
            if a.rsplit("_", 1)[0] == b.rsplit("_", 1)[0]:         # (the same view: its day, then its night)
                flags["frozen"].append((b, "the same picture as its day shot %s (%s)" % (a, how)))
            else:
                flags["duplicate"].append((a, "the same picture as %s (%s)" % (b, how)))
                flags["duplicate"].append((b, "the same picture as %s (%s)" % (a, how)))
    return flags, len(seen)


def report(flags, expected, compared, where):
    lines = ["folder %s: %d shots expected, %d decoded, not empty and compared" % (where, expected, compared)]
    flagged = set()
    for rule in RULES:
        bad = flags[rule]
        lines.append("%s  %-10s %s" % ("FAIL" if bad else "ok  ", rule, WHAT[rule]))
        for name, why in bad:
            lines.append("      %s: %s" % (name, why))
            flagged.add(name)
    lines.append("      (files and pictures only: nothing here says how a shot looks)")
    return lines, flagged


def folder_fetch(folder):
    def fetch(name):
        path = os.path.join(folder, name)
        if not os.path.exists(path):
            return None
        with open(path, "rb") as f:
            return f.read()
    return fetch


# --- the controls: synthetic pictures, in memory ---
def synth(seed, night, size):
    """A picture of random rectangles: bright and light by day, dark by night; each seed its own."""
    rnd = random.Random(seed)
    im = Image.new("RGB", size, (10, 10, 20) if night else (150, 170, 200))
    pen = ImageDraw.Draw(im)
    lo, hi = (0, 90) if night else (40, 255)
    for _ in range(60):
        x, y = rnd.randrange(size[0] - 8), rnd.randrange(size[1] - 8)
        pen.rectangle([x, y, x + rnd.randrange(4, 40), y + rnd.randrange(4, 30)], fill=tuple(rnd.randrange(lo, hi) for _ in range(3)))
    return im


def jpeg(im, quality=90):
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality)
    return buf.getvalue()


def reencode(data, quality):
    return jpeg(Image.open(io.BytesIO(data)).convert("RGB"), quality)


def selftest(views):
    size = (96, 64)
    names = shot_names(views)
    good = {n: jpeg(synth(1000 + i, n.endswith("_night.jpg"), size)) for i, n in enumerate(names)}

    def nm(i, when):
        return shot_name(views[i], when)

    png = io.BytesIO()
    synth(7, False, size).save(png, "PNG")
    black = jpeg(Image.new("RGB", size, (0, 0, 0)))
    grey = jpeg(Image.new("RGB", size, (128, 128, 128)))
    ident, near = "pixel-identical", "near-identical"
    cases = [
        ("clean set raises nothing", {}, {}),
        ("a file missing", {nm(1, "night"): None}, {"missing": {nm(1, "night"): "no such file"}}),
        ("every file missing", {n: None for n in names}, {"missing": {n: "" for n in names}}),
        ("garbage under a .jpg name", {nm(2, "day"): b"this is not a picture"}, {"unreadable": {nm(2, "day"): "not a whole JPEG"}}),
        ("0 bytes", {nm(2, "night"): b""}, {"unreadable": {nm(2, "night"): "0 bytes"}}),
        ("a truncated JPEG", {nm(3, "day"): good[nm(3, "day")][:len(good[nm(3, "day")]) // 2]}, {"unreadable": {nm(3, "day"): "not a whole JPEG"}}),
        ("a PNG under a .jpg name", {nm(3, "night"): png.getvalue()}, {"unreadable": {nm(3, "night"): "not JPEG"}}),
        ("a black frame", {nm(4, "night"): black}, {"empty": {nm(4, "night"): "standard deviation"}}),
        ("a flat grey frame", {nm(4, "day"): grey}, {"empty": {nm(4, "day"): "standard deviation"}}),
        ("another view's file, byte for byte", {nm(1, "day"): good[nm(0, "day")]},
         {"duplicate": {nm(1, "day"): ident, nm(0, "day"): ident}}),
        ("another view's picture, saved again", {nm(5, "night"): reencode(good[nm(2, "night")], 85)},
         {"duplicate": {nm(5, "night"): near, nm(2, "night"): near}}),
        ("a night shot equal to its day", {nm(0, "night"): good[nm(0, "day")]}, {"frozen": {nm(0, "night"): ident}}),
        ("a night shot that is its day, saved again", {nm(5, "night"): reencode(good[nm(5, "day")], 85)}, {"frozen": {nm(5, "night"): near}}),
        ("three faults at once", {nm(0, "day"): None, nm(2, "night"): black, nm(4, "night"): good[nm(4, "day")]},
         {"missing": {nm(0, "day"): ""}, "empty": {nm(2, "night"): ""}, "frozen": {nm(4, "night"): ident}}),
    ]
    lines, failed = [], 0
    for label, changes, want in cases:
        store = dict(good)
        store.update(changes)
        flags, _ = judge(views, store.get)
        problems = []
        for rule in RULES:
            got = {}
            for name, why in flags[rule]:
                got[name] = why
            exp = want.get(rule, {})
            if set(got) != set(exp):
                problems.append("%s flagged %s, wanted %s" % (rule, sorted(got), sorted(exp)))
                continue
            for name, needle in exp.items():
                if needle not in got[name]:
                    problems.append("%s on %s said \"%s\", wanted \"%s\"" % (rule, name, got[name], needle))
        lines.append("%s  %s%s" % ("FAIL" if problems else "ok  ", label, (": " + "; ".join(problems)) if problems else ""))
        failed += 1 if problems else 0
    lines.append("VALIDATE_LAKE_SHOTS SELFTEST: %s (%d controls, %d failed)" % ("FAIL" if failed else "PASS", len(cases), failed))
    return lines, failed


def main(argv):
    on = "--selftest" in argv
    rest = [a for a in argv if a != "--selftest"]
    if any(a.startswith("--") for a in rest) or len(rest) > 1 or (on and rest):
        print("usage: python tools/validate_lake_shots.py [folder]  |  --selftest")
        return 2
    try:
        views, folder = read_shots()
    except (OSError, ValueError) as e:
        print("VALIDATE_LAKE_SHOTS: FAIL (cannot read the views from tools/lake_line.gd: %s)" % e)
        return 2
    if on:
        try:
            lines, failed = selftest(views)
        except Exception as e:      # (Pillow without a JPEG encoder, say: the controls could not be made)
            print("VALIDATE_LAKE_SHOTS SELFTEST: FAIL (the controls could not be built: %s: %s)" % (e.__class__.__name__, e))
            return 2
        print("\n".join(lines))
        return 1 if failed else 0
    where = rest[0] if rest else folder
    path = rest[0] if rest else os.path.join(ROOT, *folder.split("/"))
    flags, compared = judge(views, folder_fetch(path))
    lines, flagged = report(flags, len(views) * len(TIMES), compared, where)
    lines.append("VALIDATE_LAKE_SHOTS: %s (%d files flagged of %d)" % ("FAIL" if flagged else "PASS", len(flagged), len(views) * len(TIMES)))
    print("\n".join(lines))
    return 1 if flagged else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
