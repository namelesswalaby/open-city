"""Mark one section of a map item done on its queue line in NOW.md (item 358).

A map item is done one section at a time (CLAUDE.md, the map's lane; tools/map_sections.json). The
session that finishes a section, and leaves the item for the next one, runs this in the commit that
finishes the section:

  python tools/sections_done.py 352 start "Windows 196"

It appends to the item's line in the queue  **Sections done:** start (Windows 196)  or, when the line
has that list already, adds  , centre (Windows 198)  to it. That changes the item's text, and so its
hash, so tools/watch.ps1 starts it again for the next section: the watcher never starts an item twice
with the same text ("started once and is still there"). When the last section the item applies to is
done, the session takes the item out as usual instead.

  --now <file>   the NOW.md to change (default NOW.md in the current folder)

Ends with one line, SECTIONS: added ... (exit 0) or SECTIONS: refused ... (exit 1): the item is not in
a queue, or that section is already in its list. OC_SECTIONS_DONE_BREAK=1 leaves the line as it was and
says it added it (tools/check_watch_sections.py --break: the check must then fail).
"""
import io
import os
import re
import sys

LIST = "**Sections done:**"


def mark(text, item, section, build):
    """The new NOW.md text, and a word on what was done; None for the text when refused."""
    lines = text.split("\n")
    queue = False
    for k, l in enumerate(lines):
        if l.startswith("## "):
            queue = l.startswith("## Queue for")
            continue
        if not queue or not re.match(r"^%s\. " % re.escape(str(item)), l):
            continue
        body = l.rstrip("\r")
        end = l[len(body):]
        entry = "%s (%s)" % (section, build)
        if LIST in body:
            done = body.split(LIST, 1)[1]
            names = [re.sub(r"\s*\(.*$", "", n).strip() for n in done.split(",")]
            if section in names:
                return None, "section %s is already in item %s's list:%s" % (section, item, done)
            body = body.rstrip() + ", " + entry
        else:
            body = body.rstrip() + " " + LIST + " " + entry
        if os.environ.get("OC_SECTIONS_DONE_BREAK") != "1":
            lines[k] = body + end
        return "\n".join(lines), "item %s, %s" % (item, entry)
    return None, "item %s is not on a queue in NOW.md" % item


def main(argv):
    path = "NOW.md"
    if "--now" in argv:
        i = argv.index("--now")
        path = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    if len(argv) != 3 or not re.match(r"^\d+$", argv[0]) or not re.match(r"^Windows \d+$", argv[2]):
        print('SECTIONS: refused: usage: python tools/sections_done.py <item> <section> "Windows N" [--now NOW.md]')
        return 1
    item, section, build = argv
    with io.open(path, encoding="utf-8", newline="") as f:
        text = f.read()
    new, said = mark(text, item, section, build)
    if new is None:
        print("SECTIONS: refused: " + said)
        return 1
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(new)
    print("SECTIONS: added " + said)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
