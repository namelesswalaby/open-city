#!/usr/bin/env python3
"""Post each pushed build's DEVLOG headline to the Discord (item 254).

Reads DEVLOG.md headings ("## Iteration N (date time): title", "## Windows N (...)") that have not been
posted yet, makes one short line each (version, title, link to the commit on GitHub), and posts them,
at most 5 a message, through a Discord webhook. It only sends: it never reads anything from Discord and
never reads NOW.md. The webhook address is read from a file outside the repository and is never printed,
logged or committed:   ~/.config/opencity/discord_changelog_webhook   (or the file named by OC_DISCORD_WEBHOOK_FILE)
Every line goes through tools/privacy.py's scan first; a line that fails is not posted.

  python3 tools/discord_changelog.py            post what is new
  python3 tools/discord_changelog.py --dry-run  print what would be posted, post nothing, keep no state
  python3 tools/discord_changelog.py --selftest ends with DISCORD_CHANGELOG: PASS or FAIL

State (the headings already seen) is kept in .test/discord_changelog.json. On the first run only the
newest 3 headings are posted; the older ones are marked seen, so the channel is not flooded.
"""
import importlib.util, json, os, re, subprocess, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATE = os.path.join(ROOT, ".test", "discord_changelog.json")
WEBHOOK_FILE = os.path.expanduser("~/.config/opencity/discord_changelog_webhook")
PER_POST = 5
FIRST_RUN = 3
HEAD = re.compile(r"^## (Iteration|Windows) (\d+) \(([^)]*)\):?\s*(.*)$")


def load_privacy():
    spec = importlib.util.spec_from_file_location("oc_privacy", os.path.join(ROOT, "tools", "privacy.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_version_check():
    spec = importlib.util.spec_from_file_location("oc_version_check", os.path.join(ROOT, "tools", "version_check.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def headings(text):
    """[(key, kind, n, title, version)] in file order; the DEVLOG's newest entries sit near the end.
    version is the entry's recorded `**Version.** 0.S.B` (item 634), or ''."""
    out = []
    rec = load_version_check().entries(text)
    for line in text.splitlines():
        m = HEAD.match(line)
        if m:
            out.append(("%s %s" % (m.group(1), m.group(2)), m.group(1), int(m.group(2)), m.group(4).strip(),
                        rec.get("%s %s" % (m.group(1), m.group(2)), "")))
    return out


def repo_slug():
    try:
        u = subprocess.run(["git", "-C", ROOT, "remote", "get-url", "origin"], capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""
    m = re.search(r"github\.com[:/]([^/]+/[^/]+?)(?:\.git)?$", u)
    return m.group(1) if m else ""


def commit_of(key):
    r = subprocess.run(["git", "-C", ROOT, "log", "--reverse", "--format=%H", "-S## " + key + " (", "--", "DEVLOG.md"],
                       capture_output=True, text=True).stdout.split()
    return r[0] if r else ""


def label_of(kind, n, version):
    """The recorded build label for a game change on either machine; an entry from before 634 keeps its
    old one (Mac: v0.N, Windows: Windows build N), and one with no label (a report or test-only entry)
    is named by its heading."""
    if version and load_version_check().parse(version):
        return "v" + version
    if kind == "Iteration" and n <= 726:
        return "v0.%d" % n
    if kind == "Windows" and n <= 576:
        return "Windows build %d" % n
    return "%s %d" % (kind, n)


def make_line(h, slug, commit_fn=commit_of):
    key, kind, n, title, version = h
    label = label_of(kind, n, version)
    line = "**%s** — %s" % (label, title or key)
    c = commit_fn(key)
    if c and slug:
        line += " <https://github.com/%s/commit/%s>" % (slug, c[:10])
    return line[:400]


def load_state():
    try:
        return set(json.load(open(STATE))["seen"])
    except (OSError, ValueError, KeyError):
        return None


def save_state(seen):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump({"seen": sorted(seen)}, open(STATE, "w"))


def webhook_url():
    p = os.environ.get("OC_DISCORD_WEBHOOK_FILE", WEBHOOK_FILE)
    try:
        u = open(p).read().strip()
    except OSError:
        return None
    return u or None


def http_post(url, content):
    body = json.dumps({"content": content, "allowed_mentions": {"parse": []}}).encode()
    req = urllib.request.Request(url, body, {"Content-Type": "application/json", "User-Agent": "opencity-changelog"})
    urllib.request.urlopen(req, timeout=20).read()


def run(text, seen, post, words, slug, commit_fn=commit_of, privacy=None):
    """Returns (posted lines, refused keys, new seen set). post(content) is called per message."""
    privacy = privacy or load_privacy()
    hs = headings(text)
    new = [h for h in hs if h[0] not in seen]
    if not seen and new:   # first run: only the newest few
        seen = seen | {h[0] for h in new[:-FIRST_RUN]}
        new = new[-FIRST_RUN:]
    lines, refused = [], []
    for h in new:
        ln = make_line(h, slug, commit_fn)
        if privacy.findings_in_text(ln, "discord", words):
            refused.append(h[0])
        else:
            lines.append((h[0], ln))
    posted = []
    for i in range(0, len(lines), PER_POST):
        chunk = lines[i:i + PER_POST]
        post("\n".join(l for _, l in chunk))
        posted += [l for _, l in chunk]
        seen = seen | {k for k, _ in chunk}
    return posted, refused, seen | set(refused)


def selftest():
    import tempfile
    bad = []
    def ok(name, cond):
        if not cond:
            bad.append(name)
    p = load_privacy()
    brk = "--break" in sys.argv
    fake_words = ["zebedee"]
    d = ("## Iteration 7 (2026-01-01 10:00): the bus stops\n## Windows 3 (2026-01-01 11:00): new lamps\n"
         "## Iteration 8 (2026-01-01 12:00): zebedee's folder fix\n## Iteration 9 (2026-01-01 13:00): rain on glass\n")
    sent = []
    cf = lambda k: "abcdef0123456789"
    posted, refused, seen = run(d, set(), sent.append, [] if brk else fake_words, "o/r", cf, p)
    ok("headings parsed", len(headings(d)) == 4)
    ok("private word refused", refused == ["Iteration 8"] and not any("zebedee" in x for x in posted))
    ok("version and link in a line", any(x.startswith("**v0.9**") and "o/r/commit/abcdef0123" in x for x in posted))
    ok("windows line", any(x.startswith("**Windows build 3**") for x in posted))
    vd = ("## Iteration 727 (x): mac change\n\n**Version.** 0.1.727\n\n## Windows 577 (x): pc change\n\n**Version.** 0.1.728\n\n"
          "## Iteration 728 (x): test only\n\n**What changed.** none\n\n## Iteration 729 (x): bad\n\n**Version.** 0.727\n")
    vl = []
    run(vd, {"Iteration 1"}, vl.append, [], "", cf, p)
    vt = "\n".join(vl)
    ok("mac label is the recorded one", "**v0.1.727** — mac change" in vt)
    ok("pc label is the recorded one", "**v0.1.728** — pc change" in vt)
    ok("test-only entry has no build label", "**Iteration 728** — test only" in vt)
    ok("malformed label is not shown", "0.727" not in vt and "**Iteration 729**" in vt)
    ok("first run posts at most 3", len(posted) <= FIRST_RUN)
    n = len(sent)
    posted2, refused2, seen2 = run(d, seen, sent.append, fake_words, "o/r", cf, p)
    ok("second run posts nothing new", posted2 == [] and len(sent) == n)
    posted3, _, _ = run(d + "## Iteration 10 (2026-01-02 09:00): fog\n", seen2, sent.append, fake_words, "o/r", cf, p)
    ok("a new heading is posted once", len(posted3) == 1 and "fog" in posted3[0])
    many = "".join("## Iteration %d (x): t%d\n" % (i, i) for i in range(20, 31))
    sent2 = []
    run(many, {"Iteration 19"}, sent2.append, [], "", cf, p)
    ok("batched at 5 a message", len(sent2) == 3 and all(len(m.split("\n")) <= PER_POST for m in sent2))
    os.environ["OC_DISCORD_WEBHOOK_FILE"] = os.path.join(tempfile.gettempdir(), "no_such_webhook_file_oc")
    ok("no webhook file means no url", webhook_url() is None)
    print("DISCORD_CHANGELOG: " + ("FAIL " + ", ".join(bad) if bad else "PASS"))
    return 1 if bad else 0


def main(argv):
    if "--selftest" in argv:
        return selftest()
    dry = "--dry-run" in argv
    url = webhook_url()
    if not url and not dry:
        print("no webhook file (~/.config/opencity/discord_changelog_webhook): nothing posted")
        return 0
    text = open(os.path.join(ROOT, "DEVLOG.md"), encoding="utf-8").read()
    p = load_privacy()
    seen = load_state() or set()
    def post(content):
        if dry:
            print("--- would post ---\n" + content)
        else:
            http_post(url, content)
    try:
        posted, refused, seen = run(text, seen, post, p.private_words(), repo_slug(), privacy=p)
    except Exception as e:   # the address is never in the message
        print("post failed: %s" % type(e).__name__)
        return 1
    for k in refused:
        print("refused by the privacy scan: %s" % k)
    if not dry:
        save_state(seen)
    print("%s %d line(s)" % ("would post" if dry else "posted", len(posted)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
