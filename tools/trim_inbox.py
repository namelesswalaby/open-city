#!/usr/bin/env python3
"""trim_inbox.py [--hours=8] [--ask-hours=48] [--dry]: move old lines out of NOW.md's two inboxes into docs/archive/.

Every builder session rereads what is in NOW.md on every turn, and "Back to Claudia" had grown to 600 KB
(about 150,000 tokens, the biggest single cost in the plan). Lines older than --hours (default 8) are
moved, unchanged and in order, to docs/archive/inbox_YYYY-MM-DD.md (the day they were written). A line
with no readable time, and any line that is not a dated bullet, stays. A line that asks something ([ask], [ask!],
[ask 2], [ask 3]) stays for --ask-hours (default 48), so a question is not archived before it is answered
(Claudia, 2026-12-07 14:55). Nothing is lost: the archive is in git.
Ends with TRIM_INBOX: PASS (and says how many lines moved) or FAIL."""
import re, sys, os, datetime
HOURS = 8.0; ASK_HOURS = 48.0; DRY = False
for a in sys.argv[1:]:
    if a.startswith("--hours="): HOURS = float(a[8:])
    elif a.startswith("--ask-hours="): ASK_HOURS = float(a[12:])
    elif a == "--dry": DRY = True
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "NOW.md")
INBOX = ("## Back to Claudia", "## Back to Claude")
LINE = re.compile(r"^- (\d{4}-\d{2}-\d{2}) (\d{2}):(\d{2})\b")
ASK = re.compile(r"\[ask(!| [23])?\]")
now = datetime.datetime.now()
text = open(path, encoding="utf-8").read()
src = text.split("\n")
out, moved, inbox = [], {}, False
for ln in src:
    if ln.startswith("## "):
        inbox = ln.startswith(INBOX)
        out.append(ln); continue
    m = LINE.match(ln) if inbox else None
    if m:
        t = datetime.datetime.strptime(m.group(1) + " " + m.group(2) + ":" + m.group(3), "%Y-%m-%d %H:%M")
        if (now - t).total_seconds() > (ASK_HOURS if ASK.search(ln) else HOURS) * 3600:
            moved.setdefault(m.group(1), []).append(ln); continue
    out.append(ln)
if moved:   # a moved bullet leaves its blank line behind: keep one blank line between what stays
    c = []
    for ln in out:
        if ln == "" and c and c[-1] == "": continue
        c.append(ln)
    out = c
n = sum(len(v) for v in moved.values())
before, after = len(text), len("\n".join(out))
if not DRY and n:
    d = os.path.join(ROOT, "docs", "archive"); os.makedirs(d, exist_ok=True)
    for day, lines in sorted(moved.items()):
        p = os.path.join(d, "inbox_%s.md" % day)
        head = "" if os.path.exists(p) else "# Inbox lines of %s, moved out of NOW.md by tools/trim_inbox.py\n\n" % day
        with open(p, "a", encoding="utf-8") as f: f.write(head + "\n".join(lines) + "\n")
    open(path, "w", encoding="utf-8").write("\n".join(out))
ok = n >= 0 and (DRY or not n or len("\n".join(out)) < before)
print("moved %d lines, NOW.md %d -> %d bytes%s" % (n, before, after, " (dry run)" if DRY else ""))
print("TRIM_INBOX: " + ("PASS" if ok else "FAIL"))
sys.exit(0 if ok else 1)
