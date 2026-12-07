#!/usr/bin/env python3
"""The roadmap's check (item 183): docs/roadmap.md keeps its three parts and names only what is real.

  python3 tools/roadmap.py [--file=PATH]     ends ROADMAP: PASS or ROADMAP: FAIL (exit 1)

What it holds the file to:
  - its draft line, "Draft: not promised, not public until walaby says";
  - its three parts, "## Playable now", "## Next", "## Undecided", in that order, each with a line;
  - every line ("- **Feature**: ...") ends with where it comes from, in brackets:
      Iteration N / Windows N   a DEVLOG entry with that heading
      item N                    a numbered item in NOW.md
      NOW: "words"              words found in NOW.md
      DEVLOG: "words"           words found in DEVLOG.md
    and one word of the feature's bold name (four letters or more) is found in what it cites, so a
    feature the DEVLOG does not have cannot be listed by pointing at an entry about something else;
  - "Playable now" cites only DEVLOG entries (what has landed), and every line there says "by hand"
    (played by hand, or not yet played by hand);
  - "Undecided" cites something asked under "Questions for walaby", or held under NOW.md's "Waiting",
    or said under "walaby's direction";
  - no dates and no years (nothing promised), and nothing private (tools/privacy.py's rules and words).
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import privacy  # noqa: E402

DRAFT = "Draft: not promised, not public until walaby says"
PARTS = ["Playable now", "Next", "Undecided"]
STOP = {"with", "from", "that", "this", "your", "their", "more", "better", "fairer", "rest", "round",
        "what", "when", "into", "take", "takes", "real", "first", "again", "until", "after", "about"}
MONTHS = r"\b(january|february|march|april|june|july|august|september|october|november|december|spring|summer|autumn|winter|christmas)\b"
REF = re.compile(r'(Iteration|Windows) (\d+)|item (\d+)|(NOW|DEVLOG): "([^"]+)"')


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def section(text, heading):
    """The text under a '## heading...' line, up to the next '## '."""
    m = re.search(r"^## " + re.escape(heading) + r".*$", text, re.M)
    if not m:
        return ""
    n = re.search(r"^## ", text[m.end():], re.M)
    return text[m.end(): m.end() + n.start()] if n else text[m.end():]


def paragraph(text, pos):
    a = text.rfind("\n\n", 0, pos)
    b = text.find("\n\n", pos)
    return text[a + 1 if a >= 0 else 0: b if b >= 0 else len(text)]


def stems(name):
    words = [w for w in re.findall(r"[a-z]+", name.lower()) if len(w) >= 4 and w not in STOP]
    return {w[:5] for w in words}


def main(argv):
    path = os.path.join(ROOT, "docs", "roadmap.md")
    for a in argv[1:]:
        if a.startswith("--file="):
            path = a.split("=", 1)[1]
    fails = []
    try:
        doc = read(path)
    except OSError:
        print("ROADMAP FAIL: no file at docs/roadmap.md")
        print("ROADMAP: FAIL")
        return 1
    devlog = read(os.path.join(ROOT, "DEVLOG.md"))
    now = read(os.path.join(ROOT, "NOW.md"))
    questions = section(devlog, "Questions for walaby")
    direction = section(devlog, "walaby's direction")
    waiting = section(now, "Waiting")

    if DRAFT not in doc:
        fails.append("the draft line is missing: \"%s\"" % DRAFT)
    pos = []
    for p in PARTS:
        m = re.search(r"^## " + re.escape(p) + r"\s*$", doc, re.M)
        if not m:
            fails.append("the part \"## %s\" is missing" % p)
        else:
            pos.append(m.start())
    if len(pos) == len(PARTS) and pos != sorted(pos):
        fails.append("the three parts are out of order")
    if re.search(r"\b20\d\d\b", doc) or re.search(MONTHS, doc, re.I):
        fails.append("a date or a year is written (nothing is promised by a date)")
    for f, what in privacy.findings_in_text(doc, "docs/roadmap.md", privacy.private_words()):
        fails.append("something private: %s" % what)

    count = {}
    for part in PARTS:
        body = section(doc, part)
        lines = [l for l in body.splitlines() if l.startswith("- ")]
        count[part] = len(lines)
        if not lines and ("## " + part) in doc:
            fails.append("the part \"%s\" has no lines" % part)
        for l in lines:
            m = re.match(r"- \*\*(.+?)\*\*", l)
            if not m:
                fails.append("%s: a line without a bold feature name: %s" % (part, l[:60]))
                continue
            name = m.group(1)
            tail = re.search(r"\(([^()]*)\)\s*$", l)
            refs = list(REF.finditer(tail.group(1))) if tail else []
            if not refs:
                fails.append("%s: \"%s\" says nowhere where it comes from" % (part, name))
                continue
            cited, asked = [], False
            for r in refs:
                if r.group(1):
                    kind, n = r.group(1), r.group(2)
                    mm = re.search(r"^## %s %s \(" % (kind, n), devlog, re.M)
                    if not mm:
                        fails.append("%s: \"%s\" cites %s %s, which the DEVLOG does not have" % (part, name, kind, n))
                        continue
                    nx = re.search(r"^## ", devlog[mm.end():], re.M)
                    cited.append(devlog[mm.start(): mm.end() + (nx.start() if nx else 0)])
                    if re.search(r"\b%s %s\b" % (kind, n), questions, re.I):
                        asked = True
                elif r.group(3):
                    n = r.group(3)
                    if part == "Playable now":
                        fails.append("%s: \"%s\" cites item %s: a queue item has not landed" % (part, name, n))
                    # queued ("173. [bea] ...") or in hand ("- Mac 4 · item 171: ...")
                    # only "In hand" and the queues: a report line naming a done item does not count
                    live = section(now, "In hand") + section(now, "Queue for the Mac") + section(now, "Queue for the PC")
                    found = re.findall(r"^%s\. .*$|^- .*\bitem %s\b.*$" % (n, n), live, re.M)
                    if not found:
                        fails.append("%s: \"%s\" cites item %s, which NOW.md does not have" % (part, name, n))
                        continue
                    cited.append("\n".join(found))
                else:
                    where, words = r.group(4), r.group(5)
                    src = now if where == "NOW" else devlog
                    if part == "Playable now":
                        fails.append("%s: \"%s\" cites %s words, not a DEVLOG entry" % (part, name, where))
                    i = src.lower().find(words.lower())
                    if i < 0:
                        fails.append("%s: \"%s\" cites %s: \"%s\", which is not there" % (part, name, where, words))
                        continue
                    cited.append(paragraph(src, i))
                    if words.lower() in (waiting + questions + direction).lower():
                        asked = True
            if cited and stems(name) and not any(s in c.lower() for s in stems(name) for c in cited):
                fails.append("%s: \"%s\" is not named in what it cites (a feature the DEVLOG does not have?)" % (part, name))
            if part == "Playable now" and "by hand" not in l:
                fails.append("%s: \"%s\" does not say whether it was played by hand" % (part, name))
            if part == "Undecided" and not asked:
                fails.append("%s: \"%s\" cites nothing asked, held or said by walaby" % (part, name))

    for f in fails:
        print("ROADMAP FAIL: " + f)
    print("ROADMAP: %s (%s)" % ("FAIL" if fails else "PASS",
                                 ", ".join("%s %d lines" % (p, count.get(p, 0)) for p in PARTS)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
