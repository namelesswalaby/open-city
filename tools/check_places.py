#!/usr/bin/env python3
"""Every place named exists (item 303, part 3; walaby, 2026-12-08, from a video on what an older game
cut from its city: its radio advertised a shop the city no longer had).

Reads what the game says aloud or on screen about places, and fails on a street, road, shop, square,
district or other place named there that the map does not have:

  said:   the radio (mods/*/radio/**/*.json and *.txt, the stories' scripts tools/radio_talk/*.txt),
          the police's words (mods/*/police/*.json, mods/*/crimes/*.json), people's talk
          (mods/*/talk/*.json), the gates' words (mods/*/gates/*.json), hints and ads
          (mods/*/hints, mods/*/ads), and the lore's page (mods/base/lore/city.md) with the
          stories in its files.
  known:  every "name" (and line "title") in the map's files (mods/*/maps/*.json, map_view's
          places), every "name" anywhere in the lore's files (mods/*/lore/*.json: the districts,
          villages, towns, roads, bars, ditches, waters, landmarks, lines, ferries, neighbourhoods
          and their civic places; the lore is the map's naming layer, item 234), the districts' and
          brands' names and their sites, and the lines' kind files' names.

A place named is a run of capitalised words ending in a place word (Street, Road, Lane, Square,
Market, Bridge, Station, Bar, Mart, Diner ...), with "the" before it or not. It is known when
the same words (without "the", any case) are a known name, or a known name ends with them.
Names the lore gives as gone ("tore_down", or a story saying "demolished") are kept by their own
lines and are not read as named places.

  python3 tools/check_places.py            ends with PLACES: PASS or PLACES: FAIL (n)
  python3 tools/check_places.py --break    reads a made-up line naming a shop the map lacks (must FAIL)
  python3 tools/check_places.py --list     prints every place found and where
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLACE_WORDS = ("Street", "St", "Road", "Rd", "Avenue", "Lane", "Square", "Market", "Bridge", "Station",
               "Bar", "Mart", "Diner", "Cafe", "Café", "Garage", "Pawn", "Plaza", "Mall", "Boulevard",
               "Drive", "Crescent", "Close", "Quay", "Wharf", "Docks", "Park", "Yard", "Yards",
               "Hall", "Rooms", "Exchange", "Depot", "Pumps", "Infirmary", "Gaol", "General",
               "Hospital", "Stadium", "Oval", "Hotel", "Inn", "Tavern", "Pub", "Club", "Bank",
               "Works", "Laboratories", "Tower", "Quarter", "District", "Walk", "Line", "Branch",
               "Ferry", "Hill", "Field", "Ground", "Store", "Shop", "Bakery", "Prison", "Center", "Centre", "Pit")
# A run of capitalised words (an apostrophe allowed, "Drovers'"), ending in a place word.
CAP = r"(?:[A-Z][A-Za-z]*'?s?'?|[A-Z]\.)"
PLACE = re.compile(r"\b((?:%s )*?%s )(%s)\b" % (CAP, CAP, "|".join(sorted(set(PLACE_WORDS), key=len, reverse=True))))
# Words that start a sentence or name no place, never the start of a place's name.
NOT_A_NAME = {"The", "A", "An", "And", "But", "Or", "So", "On", "In", "At", "By", "To", "From", "Of", "Its",
              "This", "That", "Every", "Each", "No", "Our", "Your", "My", "His", "Her", "Their", "It",
              "Then", "When", "Where", "If", "As", "For", "With", "Up", "Down", "Out", "Over", "Under",
              "One", "Two", "Three", "Four", "Some", "Any", "All", "Old", "New", "Back", "Not", "I",
              "You", "We", "They", "He", "She", "Yes", "Well", "Now", "Here", "There", "What", "Who",
              "Claude", "Claudia", "Radio", "Open", "City", "Mod", "Mods", "Godot", "Blender", "Iteration",
              "Windows", "Mac", "PC", "Police", "Megacorp", "Security"}


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def names_in(node, out, keys=("name", "title")):
    if isinstance(node, dict):
        for k, v in node.items():
            if k in keys and isinstance(v, str):
                out.add(v)
            names_in(v, out, keys)
    elif isinstance(node, list):
        for v in node:
            names_in(v, out, keys)


def norm(s):
    s = s.strip().lower().replace("’", "'")
    s = re.sub(r"^the ", "", s)
    s = re.sub(r"[^a-z0-9' ]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def known_names():
    known = set()
    for pat in ("mods/*/maps/*.json", "mods/*/lore/*.json", "mods/*/districts/*.json", "mods/*/brands/*.json",
                "mods/*/lines/*.json", "mods/*/ferries/*.json"):
        for p in glob.glob(os.path.join(ROOT, pat)):
            try:
                names_in(load(p), known, ("name", "title", "place", "site"))
            except (ValueError, OSError):
                pass
    return {norm(n) for n in known if n}


def strings_in(node, out):
    if isinstance(node, str):
        out.append(node)
    elif isinstance(node, dict):
        for k, v in node.items():
            if k.startswith("_") or k in ("id", "file", "voice", "model"):
                continue     # notes for modders and ids, not what is said
            if k == "what" and node.get("as") == "name_only":
                continue     # a survival that is only a name: the lore says the place is gone
            strings_in(v, out)
    elif isinstance(node, list):
        for v in node:
            strings_in(v, out)


def said_texts():
    """[(where, text)] for every piece of what is said."""
    out = []
    pats = ["mods/*/radio/**/*.json", "mods/*/radio/**/*.txt", "tools/radio_talk/*.txt",
            "tools/radio_talk/stories/**/*.txt", "mods/*/police/*.json", "mods/*/crimes/*.json",
            "mods/*/talk/*.json", "mods/*/gates/*.json", "mods/*/hints/*.json", "mods/*/ads/*.json",
            "mods/*/lore/*.json", "mods/*/lore/*.md"]
    for pat in pats:
        for p in sorted(glob.glob(os.path.join(ROOT, pat), recursive=True)):
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            if os.path.basename(p).lower() == "readme.md":
                continue
            if p.endswith(".json"):
                try:
                    data = load(p)
                except (ValueError, OSError):
                    continue
                if "/radio/" in rel and rel.endswith("/station.json") and isinstance(data, dict):
                    # A track's title is a song's name ("Dry Ground", "Coffee Shop"), not something said about
                    # a place in the world: only the title of a record that names an audio file is left out.
                    for track in data.get("tracks", []):
                        if isinstance(track, dict) and "file" in track:
                            track.pop("title", None)
                if "/radio/" in rel:     # the station's own notes: "about" is for modders
                    data = {k: v for k, v in data.items() if k not in ("about",)} if isinstance(data, dict) else data
                texts = []
                strings_in(data, texts)
                for t in texts:
                    out.append((rel, t))
            else:
                with open(p, encoding="utf-8") as f:
                    for n, line in enumerate(f, 1):
                        out.append(("%s:%d" % (rel, n), line))
    return out


def places_in(text):
    found = []
    for m in PLACE.finditer(text):
        words = (m.group(1) + m.group(2)).split()
        while words and words[0] in NOT_A_NAME:
            words = words[1:]
        if len(words) < 2:       # a place word alone ("the Bar", "Station") names nothing in particular
            continue
        found.append(" ".join(words))
    return found


def _same(k, n):
    """A known name k covers the place n: the same, or n is the end of k ("Corn Exchange" of "the
    Corn Exchange"), or k begins with n ("Pellam Street" of "Pellam Street Chapel"), or one is the
    other with an s ("the Car Lines")."""
    for a in (k, k.rstrip("s")):
        for b in (n, n.rstrip("s")):
            if a == b or a.endswith(" " + b) or a.startswith(b + " ") or (b.endswith(" " + a) and len(a.split()) >= 2):
                return True
    return False


GONE = re.compile(r"\(a name\)|demolish|torn down|tore down|pulled down|closed in|burned|burnt|cleared|gone|no longer|was knocked", re.I)


def main():
    known = known_names()
    said = said_texts()
    songs = set()      # the radio's song titles name songs, not places ("Ring Road", "Last Ferry")
    for p in glob.glob(os.path.join(ROOT, "mods/*/radio/**/*.json"), recursive=True):
        try:
            names_in(load(p), songs, ("title",))
        except (ValueError, OSError):
            pass
    songs = {norm(t) for t in songs}
    if "--break" in sys.argv:
        said.append(("(--break) radio advert", "Come down to Halloway's Pawn on Gristle Street, open all night!"))
    bad, seen = [], {}
    for where, text in said:
        if GONE.search(text):
            continue             # a place the lore says is gone may be named as gone
        for place in places_in(text):
            n = norm(place)
            if n in songs:
                continue
            ok = n in known or any(_same(k, n) for k in known)
            seen.setdefault(place, []).append(where)
            if not ok:
                bad.append((where, place))
    if "--list" in sys.argv:
        for place in sorted(seen):
            print("PLACES: %-40s %d  %s" % (place, len(seen[place]), seen[place][0]))
    for where, place in bad[:60]:
        print("PLACES: '%s' is named at %s and the map has no such place" % (place, where))
    print("PLACES: %d places named in %d pieces of what is said, %d known names" % (len(seen), len(said), len(known)))
    print("PLACES: %s" % ("FAIL (%d)" % len(bad) if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
