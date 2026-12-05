"""Claude Radio, second edition: a draft, written to .test/radio_second_edition/.

The first edition (tools/make_claude_radio.py, the station in the game) is not touched by
this file and is not replaced by it. This is the same band (that file's instruments and
its `render`) playing a new set, written after the owner said (2026-12-04): "writing and
performing music is often about finding ways to violate the listeners expectations in ways
that are enjoyable. try to think of the entire playlist as a performance", and then: "I
mean specifically in the composition of the individual tracks as they juxtapose to each
other. but the same goes for the humor in your bumpers".

So this set is written in order, each piece against the one before it, and the host's
lines belong to the same joke. What the first edition did every time (an intro, the tune
twice, a middle, the tune again, the right chord at the end) is here the thing a listener
is led to expect and then not given, or given late.

ACT ONE
  1. Already Started   No beginning: it comes in on the last two bars of a phrase. Half way
                       through its tune's second time it moves up a tone and stays there.
                       Its middle is five bars. It stops dead on the chord before the last
                       one, and after a silence a music box asks the question again.
  2. Paid in Full      Begins on the chord the first one kept back. A waltz where that was
                       funk, with the first one's tune at half speed. It goes somewhere new
                       twice and never comes back to its start; then it ends properly.
  3. Seven             Every phrase is seven bars where it should be eight. The middle is
                       nine. The drummer's fill goes on for four bars and then one more.
  4. No Tricks         A plain blues, twice. The third time it goes up a semitone every
                       four bars, and has to walk back down to finish.
  5. Almost            A tune that climbs to the note under its top note five times and
                       turns back. When the band lands, the tune is not there. The note
                       comes at the very end, from a music box, after the drums have gone.
  6. Round Again (Not Really)
                       Begins exactly as the first one did, as if the hour had gone round.
                       Four bars in it goes elsewhere: the tune of Seven, in a minor key,
                       with its eighth bar given back. It ends on the chord, at last.

The order here is song, host, song, host: the set starts with music, because the first
joke is that it had already started.

Run:  python tools/make_claude_radio_2.py              everything
      python tools/make_claude_radio_2.py seven        one song (its file name)
      python tools/make_claude_radio_2.py host         only the host's lines
      python tools/make_claude_radio_2.py music        only the music
      python tools/make_claude_radio_2.py lint         check the tunes against the chords; makes no sound
"""
import copy, json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_radio as R
import make_claude_radio as C

OUT = os.path.join(R.ROOT, ".test", "radio_second_edition")
ALBUM = "Claude Radio, second edition (draft)"


# ---------------------------------------------------------------------------
# Moving a tune or a line of chords to another key, and taking bars out of one.
# ---------------------------------------------------------------------------

def up(text, n):
    """A tune ("a4:1.5 c5:.5 | ...") or a line of chords ("Fmaj7 | Gm7 C7"), n semitones higher."""
    out = []
    for bar in text.split("|"):
        toks = []
        for tok in bar.split():
            if ":" in tok:
                name, length = tok.split(":")
                if name != "r":
                    m = C.pitch(name) + n
                    name = C.NAMES[m % 12] + str(m // 12 - 1)
                toks.append(name + ":" + length)
            else:
                chord = C.parse_chord(tok)
                kind = tok[2:] if len(tok) > 1 and tok[1] in "#b" else tok[1:]
                root = C.NAMES[(chord["root"] + n) % 12]
                toks.append(root[0].upper() + root[1:] + kind)
        out.append(" ".join(toks))
    return " | ".join(out)


def bars(text, first, last):
    """Bars first to last of a tune or a line of chords, counted from 1."""
    return " | ".join(b.strip() for b in text.split("|")[first - 1:last])


# ---------------------------------------------------------------------------
# 1 and 6 share a band and a tune.
# ---------------------------------------------------------------------------

HOOK_CHORDS = "Dmaj7 | Bm7 | Gmaj7 | A7 | F#m7 | Bm7 | Em7 | A7"
HOOK = ("r:.5 f#5:.5 a5:.5 b5:1 a5:.5 f#5:1 | r:.5 f#5:.5 a5:.5 b5:1 d6:.5 b5:1 | r:.5 b5:.5 d6:.5 e6:1 d6:.5 b5:1 | c#6:1.5 a5:.5 e5:2 |"
        "r:.5 a5:.5 c#6:.5 e6:1 c#6:.5 a5:1 | r:.5 f#5:.5 a5:.5 b5:1 a5:.5 f#5:1 | g5:1 b5:.5 d6:1.5 b5:1 | c#6:.5 b5:.5 a5:1 e5:2")
MIDDLE_CHORDS = "Amaj7 | G#m7 | F#m7 | F#m7 | B7sus4"                       # five bars, in E
MIDDLE = "r:4 | r:4 | c#6:1 a5:1 f#5:2 | r:2 e5:.5 f#5:.5 a5:1 | b5:3 r:1"

# Seven's tune: seven bars in A minor.
SEVEN = ("a4:.5 c5:.5 e5:.5 a5:1 g5:.5 e5:1 | g5:.5 e5:.5 c5:.5 d5:1 e5:1.5 | d5:.5 f5:.5 a5:.5 d6:1 c6:.5 a5:1 | c6:.5 a5:.5 f5:.5 g5:1 a5:1.5 |"
         "a4:.5 c5:.5 e5:.5 a5:1 g5:.5 e5:1 | f5:.5 a5:.5 c6:.5 f6:1 e6:.5 c6:1 | e6:.5 d6:.5 b5:.5 g#5:1 e5:1.5")


def hook_band():
    return {
        "keys": {"inst": "epiano", "low": 54, "rootless": True, "comp": {
            "default": [(0, 0.5, 0.9), (1.5, 0.5, 0.6), (2.5, 0.75, 0.7), (3.5, 0.5, 0.6)], "B": [(0, 3.5, 0.7)], "stop": [(0, 0.4, 1.0)]}},
        "pad": {"hold": True, "low": 57, "bright": 2200.0, "attack": 0.3, "release": 0.5},
        "stabs": {"inst": "brass", "low": 61, "width": 0.7, "level": -24.5, "comp": {"default": [(0, 0.3, 1.0), (2.5, 0.5, 0.8)]}},
        "bass": {"inst": "fmbass", "line": {
            "default": [(0, 0.75, "R"), (1.5, 0.5, "R"), (2, 0.5, "8"), (2.75, 0.5, "5"), (3.5, 0.5, "a")], "B": [(0, 2.5, "R"), (3, 1, "a")], "stop": [(0, 0.4, "R")]}},
        "drums": {"pat": {
            "default": {"k": "x.....x...x.....", "s": "....X.......X...", "h": "x.x.x.x.x.x.x.x.", "oh": "..............x."},
            "lite": {"k": "x.........x.....", "r": "....x.......x...", "h": "x.x.x.x.x.x.x.x."},
            "tag": [{"k": "x.....x...x.....", "s": "....X.......X...", "h": "x.x.x.x.x.x.x.x."},
                    {"k": "x.....x.........", "s": "....X...x.x.xxxx", "h": "x.x.x.x........."}],
            "dbl": {"k": "x..x..x.x..x..x.", "s": "....X.......X..o", "h": "xxxxxxxxxxxxxxxx", "oh": "......x.......x."},
            "stop": {"k": "X...............", "s": "X..............."},
            "fill": [{"k": "x.....x...x.....", "s": "....X.....o.x.xx", "h": "x.x.x.x.x......."},
                     {"k": "x.....x.........", "s": "....X...........", "t1": "........x.x.....", "t2": "..........x.x...", "t3": "............x.xx"}]}},
        "lead": {"inst": "lead_square", "double": True, "tune": {}},
        "riff": {"inst": "clav", "pan": -0.3, "level": -22.5, "tune": {}},
        "box": {"inst": "musicbox", "ring": 2.0, "pan": 0.2, "level": -22.0, "tune": {}},
    }


HOOK_FX = {"keys": {"room": 0.12, "autopan": (0.9, 0.25)}, "lead": {"echo": (0.75, 0.3, 0.2), "room": 0.15}, "stabs": {"room": 0.2}, "pad": {"room": 0.25},
           "riff": {"room": 0.1, "echo": (0.75, 0.25, 0.12)}, "box": {"room": 0.35, "echo": (1.5, 0.3, 0.25)}, "drums": {"room": 0.05}}


def already_started():
    band = hook_band()
    in_e = up(HOOK, 2)
    band["lead"]["tune"] = {"tag": bars(HOOK, 7, 8), "A": HOOK, "A2": bars(HOOK, 1, 4) + " | " + bars(in_e, 5, 8), "B": MIDDLE, "AE": in_e, "AE7": in_e}
    band["box"]["tune"] = {"box": bars(in_e, 1, 3) + " | d#6:1.5 b5:.5 f#5:2"}
    chords_e = up(HOOK_CHORDS, 2)
    return {
        "file": "already_started", "title": "Already Started", "seed": 301, "bpm": 108, "human": 0.003, "tail": 1, "fade": 1.5,
        "form": [("tag", 2, "keys bass drums:tag lead"), ("A", 8, "keys bass drums lead"), ("A2", 8, "keys bass drums lead pad"),
                 ("B", 5, "keys bass drums:lite lead pad"), ("AE", 8, "keys bass drums lead pad stabs"), ("B", 5, "keys bass drums:lite lead pad"),
                 ("AE7", 7, "keys bass drums lead pad stabs"), ("stop", 1, "keys bass drums:stop"), ("gap", 2, ""), ("box", 4, "box")],
        "chords": {"tag": bars(HOOK_CHORDS, 7, 8), "A": HOOK_CHORDS, "A2": bars(HOOK_CHORDS, 1, 4) + " | " + bars(chords_e, 5, 8), "B": MIDDLE_CHORDS,
                   "AE": chords_e, "AE7": chords_e, "stop": "B7", "gap": "B7", "box": bars(chords_e, 1, 4)},
        "lift": ["AE"], "parts": band, "fx": HOOK_FX,
    }


def round_again():
    band = hook_band()
    minor = up(SEVEN, 2) + " | f#5:1 a#5:1 c#6:1 e6:1"                      # Seven's tune in B minor, with an eighth bar
    band["lead"]["tune"] = {"tag": bars(HOOK, 7, 8), "A4": bars(HOOK, 1, 4), "A": HOOK, "B": up(MIDDLE, -2), "M": up(minor, 12)}
    band["riff"]["tune"] = {"M": minor}
    return {
        "file": "round_again", "title": "Round Again (Not Really)", "seed": 306, "bpm": 108, "human": 0.003, "tail": 3,
        "form": [("tag", 2, "keys bass drums:tag lead"), ("A4", 4, "keys bass drums lead"), ("M", 8, "riff bass drums:dbl keys"),
                 ("M", 8, "riff bass drums:dbl keys lead pad"), ("B", 5, "keys bass drums:lite lead pad"), ("A", 8, "keys bass drums lead pad stabs")],
        "chords": {"tag": bars(HOOK_CHORDS, 7, 8), "A4": bars(HOOK_CHORDS, 1, 4), "A": HOOK_CHORDS, "B": up(MIDDLE_CHORDS, -2),
                   "M": "Bm7 | Bm7 | Em7 | Em7 | Bm7 | G | F#7 | F#7"},
        "end": "Dmaj9", "end_note": ("box", "d6"), "lift": ["M", "A"], "parts": band, "fx": HOOK_FX,
    }


# ---------------------------------------------------------------------------
# 4: the blues and what happens to it.
# ---------------------------------------------------------------------------

BLUES_CHORDS = "C7 | C7 | C7 | C7 | F7 | F7 | C7 | C7 | G7 | F7 | C7 | C7 G7"
BLUES = ("c5:1 eb5:.5 e5:.5 g5:1 a5:1 | bb5:1.5 a5:.5 g5:2 | c5:1 eb5:.5 e5:.5 g5:1 a5:1 | c6:2 r:2 |"
         "f5:1 ab5:.5 a5:.5 c6:1 d6:1 | eb6:1.5 d6:.5 c6:2 | c5:1 eb5:.5 e5:.5 g5:1 a5:1 | g5:2 r:2 |"
         "d6:1 b5:1 g5:1 f5:1 | c6:1 a5:1 f5:1 eb5:1 | e5:1 g5:1 c6:1.5 bb5:.5 | g5:2 r:2")
BLUES_UP_CHORDS = bars(BLUES_CHORDS, 1, 4) + " | " + up(bars(BLUES_CHORDS, 5, 8), 1) + " | " + up("G7 | F7 | C7 | C7", 2)
BLUES_UP = bars(BLUES, 1, 4) + " | " + up(bars(BLUES, 5, 8), 1) + " | " + up(bars(BLUES, 9, 12), 2)
BLUES_HOME = "d6:1 f#5:1 a5:1 c6:1 | c#6:1 f5:1 ab5:1 b5:1 | c6:1 e5:1 g5:1 bb5:1 | c6:3 r:1"


SONGS = [
    already_started(),
    {   # A slow waltz in E. The first piece's tune at half speed; a middle in G that nobody asked for; an end that is an end.
        "file": "paid_in_full", "title": "Paid in Full", "seed": 302, "bpm": 92, "meter": 3, "swing": 0.2, "swing_on": 8, "human": 0.006,
        "form": [("intro", 4, "keys"), ("A", 16, "keys bass brush lead"), ("B", 16, "keys bass brush guitar pad"), ("C", 16, "keys bass brush lead pad"),
                 ("out", 4, "keys bass")],
        "chords": {"intro": "Emaj7 | Emaj7 | C#m7 | C#m7",
                   "A": "Emaj7 | Emaj7 | C#m7 | C#m7 | Amaj7 | Amaj7 | B7 | B7 | G#m7 | G#m7 | C#m7 | C#m7 | F#m7 | F#m7 | B7sus4 | B7",
                   "B": "Gmaj7 | Gmaj7 | Em7 | Em7 | Cmaj7 | Cmaj7 | D7 | D7 | Gmaj7 | Gmaj7 | Bm7 | Bm7 | Cmaj7 | Cmaj7 | B7sus4 | B7",
                   "C": "Amaj7 | Amaj7 | G#m7 | G#m7 | F#m7 | F#m7 | Emaj7 | Emaj7 | Amaj7 | Amaj7 | G#m7 | C#m7 | F#m7 | B7 | Emaj7 | Emaj7",
                   "out": "Emaj7 | C#m7 | Amaj7 | Emaj7"},
        "end": "Emaj9", "tail": 3, "end_note": ("lead", "g#5"),
        "parts": {
            "keys": {"inst": "epiano", "low": 56, "rootless": True, "pan": -0.2, "comp": {"default": [(0, 0.9, 0.8), (1, 0.8, 0.45), (2, 0.8, 0.5)], "intro": [(0, 2.8, 0.8)], "out": [(0, 2.8, 0.7)]}},
            "pad": {"hold": True, "low": 56, "wave": "soft", "bright": 2600.0, "attack": 0.5, "release": 0.6, "level": -28.0},
            "bass": {"inst": "upright", "level": -23.0, "line": {"default": [[(0, 2.6, "R")], [(0, 1.9, "5"), (2, 0.9, "a")]], "out": [(0, 2.8, "R")]}},
            "brush": {"crash": False, "level": -26.5, "pat": {"default": {"b": "x.....", "bt": "..x.x."}, "B": {"b": "x.....", "bt": "..x.xx"}}},
            "lead": {"inst": "flute", "pan": 0.15, "tune": {
                "A": "g#5:2 b5:1 | c#6:2 b5:1 | g#5:3 | r:1 g#5:1 b5:1 | c#6:2 e6:1 | c#6:1.5 b5:.5 a5:1 | f#5:3 | r:2 b5:1 |"
                     "d#6:2 b5:1 | f#6:1.5 d#6:.5 b5:1 | e6:3 | r:1 e6:1 c#6:1 | a5:2 c#6:1 | e6:2 c#6:1 | b5:3 | r:1 a5:1 f#5:1",
                "C": "e6:2 c#6:1 | a5:2 c#6:1 | d#6:2 b5:1 | g#5:2 b5:1 | c#6:2 a5:1 | f#5:2 a5:1 | g#5:3 | r:1 g#5:1 b5:1 |"
                     "c#6:1 e6:1 a6:1 | g#6:2 e6:1 | f#6:1.5 d#6:.5 b5:1 | e6:2 c#6:1 | a5:1 c#6:1 e6:1 | d#6:2 f#5:1 | g#5:1 f#5:1 e5:1 | e5:3"}},
            "guitar": {"inst": "nylon", "ring": 1.5, "pan": -0.1, "level": -20.0, "tune": {
                "B": "b5:1 d6:1 g6:1 | f#6:2 d6:1 | e6:1.5 d6:.5 b5:1 | g5:3 | e5:1 g5:1 c6:1 | b5:2 g5:1 | a5:1.5 f#5:.5 d5:1 | c6:3 |"
                     "b5:1 d6:1 g6:1 | a6:2 g6:1 | f#6:1.5 e6:.5 d6:1 | b5:3 | c6:1 e6:1 g6:1 | e6:2 c6:1 | e6:3 | d#6:2 b5:1"}},
        },
        "fx": {"keys": {"room": 0.2}, "pad": {"room": 0.3}, "lead": {"echo": (1.0, 0.25, 0.18), "room": 0.25}, "guitar": {"room": 0.25}, "brush": {"room": 0.1}},
    },
    {   # Fast, in A minor. Seven-bar phrases, a nine-bar middle, and a drummer who does not know when to stop.
        "file": "seven", "title": "Seven", "seed": 303, "bpm": 126, "human": 0.003,
        "form": [("intro", 4, "organ drums:lite"), ("A", 7, "riff organ bass drums"), ("A", 7, "riff organ bass drums lead"), ("B", 9, "organ bass drums lead pad"),
                 ("A", 7, "riff organ bass drums lead"), ("solo", 5, "drums:solo"), ("A", 7, "riff organ bass drums lead pad"), ("A", 7, "riff organ bass drums lead pad")],
        "chords": {"intro": "Am7", "A": "Am7 | Am7 | Dm7 | Dm7 | Am7 | F | E7", "B": "F | G | Am7 | Am7 | F | G | E7sus4 | E7 | E7", "solo": "Am7"},
        "end": "Am9", "tail": 2, "lift": ["B"],
        "parts": {
            "riff": {"inst": "clav", "pan": -0.3, "level": -22.0, "tune": {"A": SEVEN}},
            "lead": {"inst": "lead_saw", "double": True, "pan": 0.1, "tune": {
                "A": up(SEVEN, 12),
                "B": "c6:2 a5:1 f5:1 | d6:2 b5:1 g5:1 | e6:1.5 d6:.5 c6:1 a5:1 | g5:3 r:1 | c6:1 f6:2 e6:1 | d6:1 g6:2 f6:1 | a5:2 b5:2 | g#5:3 r:1 |"
                     "r:1 e5:.5 g#5:.5 b5:.5 d6:.5 e6:1"}},
            "organ": {"inst": "organ", "low": 57, "rootless": True, "level": -24.5, "comp": {"default": [(0.5, 0.3, 0.7), (1.5, 0.3, 0.6), (2.5, 0.3, 0.7), (3.5, 0.3, 0.6)],
                                                                                            "intro": [(0, 0.3, 0.8), (1.5, 0.3, 0.6), (3, 0.3, 0.7)], "B": [(0, 2.5, 0.7), (3, 0.5, 0.6)]}},
            "pad": {"hold": True, "low": 57, "bright": 2400.0},
            "bass": {"inst": "fmbass", "line": {"default": [(0, 0.5, "R"), (1, 0.5, "R"), (1.5, 0.5, "8"), (2.5, 0.5, "R"), (3, 0.5, "5"), (3.5, 0.5, "a")]}},
            "drums": {"pat": {
                "default": {"k": "x...x...x...x...", "c": "....x.......x...", "h": "x.x.x.x.x.x.x.x.", "oh": "..x...x...x...x."},
                "lite": {"k": "x...x...x...x...", "h": "..x...x...x...x."},
                "solo": [{"k": "x..x..x..x..x...", "s": "....x.......x.x.", "t1": "..x.....x.......", "h": "x.x.x.x.x.x.x.x."},
                         {"k": "x.....x...x.....", "t1": "x.x.............", "t2": "....x.x.........", "t3": "........x.x.x.x.", "s": "..............xx"},
                         {"k": "x.x...x.x...x.x.", "s": "..x.x...x.x...xx", "cg": "x..x..x..x..x..x"},
                         {"k": "x...x...x...x...", "s": "xxxxxxxxXxXxXXXX"},
                         {"r": "........x.......", "hf": "x...x.......x..."}],
                "fill": [{"k": "x...x...x...x...", "c": "....x.......x...", "s": "..........x.xxxx", "h": "x.x.x.x.x......."},
                         {"k": "x...x...x.......", "c": "....x...........", "t1": "........x.x.....", "t2": "..........x.x...", "t3": "............x.xx"}]}},
        },
        "fx": {"riff": {"room": 0.1, "echo": (0.75, 0.25, 0.12)}, "organ": {"room": 0.15, "autopan": (1.3, 0.3)}, "pad": {"room": 0.25},
               "lead": {"echo": (0.75, 0.3, 0.22), "room": 0.15}, "drums": {"room": 0.08}},
    },
    {   # A shuffle blues in C, played straight twice. Then it cannot help itself.
        "file": "no_tricks", "title": "No Tricks", "seed": 304, "bpm": 100, "swing": 0.3, "swing_on": 8, "human": 0.006,
        "form": [("intro", 4, "organ bass drums"), ("H", 12, "organ bass drums head"), ("H", 12, "organ bass drums head horn"),
                 ("UP", 12, "organ bass drums head horn stabs"), ("home", 4, "organ bass drums head horn stabs")],
        "chords": {"intro": "C7 | F7 | C7 | G7", "H": BLUES_CHORDS, "UP": BLUES_UP_CHORDS, "home": "D7 | Db7 | C7 | C7"},
        "end": "C9", "tail": 2,
        "parts": {
            "organ": {"inst": "organ", "low": 55, "rootless": True, "level": -24.0, "comp": {"default": [(0, 0.4, 0.8), (1.5, 0.4, 0.6), (2.5, 0.9, 0.7)]}},
            "stabs": {"inst": "epiano", "low": 62, "rootless": True, "width": 0.6, "level": -24.5, "comp": {"default": [(1, 0.3, 0.9), (3, 0.3, 0.9)]}},
            "bass": {"inst": "upright", "walk": True, "level": -22.5},
            "drums": {"gains": {"rd": 0.26}, "pat": {
                "default": {"k": "x.........x.....", "s": "....X.......X...", "rd": "x.x.x.x.x.x.x.x.", "hf": "....x.......x..."},
                "fill": [{"k": "x.........x.....", "s": "....X.....x.x.xx", "rd": "x.x.x.x.x......."},
                         {"k": "x.........x.....", "s": "....X...........", "t1": "........x.x.....", "t3": "............x.x."}]}},
            "head": {"inst": "vibes", "ring": 1.4, "pan": -0.15, "tune": {"H": BLUES, "UP": BLUES_UP, "home": BLUES_HOME}},
            "horn": {"inst": "brass", "pan": 0.2, "level": -22.5, "tune": {"H": up(BLUES, -12), "UP": up(BLUES_UP, -12), "home": up(BLUES_HOME, -12)}},
        },
        "fx": {"organ": {"room": 0.15, "autopan": (5.5, 0.2)}, "head": {"echo": (1.0, 0.25, 0.15), "room": 0.2}, "horn": {"room": 0.2}, "stabs": {"room": 0.15}, "drums": {"room": 0.1}},
    },
    {   # A slow one in F. The tune wants f6 and keeps arriving at e6.
        "file": "almost", "title": "Almost", "seed": 305, "bpm": 72, "swing": 0.15, "swing_on": 16, "human": 0.007,
        "form": [("intro", 4, "keys pad"), ("A", 8, "keys bass drums lead"), ("A", 8, "keys bass drums lead pad"), ("B", 8, "keys bass drums lead pad"),
                 ("low", 4, "keys bass drums lead pad"), ("A", 8, "keys bass drums lead pad"), ("out", 4, "keys pad box")],
        "chords": {"intro": "Fmaj7 | Am7 | Bbmaj7 | C7sus4", "A": "Fmaj7 | Am7 | Bbmaj7 | C7sus4 | Dm7 | C | Bbmaj7 | C7",
                   "B": "Bbmaj7 | C | Am7 | Dm7 | Gm7 | Am7 | Bbmaj7 | C7", "low": "Fmaj7 | Dm7 | Bbmaj7 | C7", "out": "C | C7 | Fmaj7 | Fmaj7"},
        "end": "F6", "tail": 3, "lift": ["low"],
        "parts": {
            "keys": {"inst": "epiano", "low": 53, "rootless": True, "strum": 0.04, "ring": 1.2, "comp": {"default": [(0, 1.6, 0.7), (2, 1.6, 0.5)], "out": [(0, 3.6, 0.6)]}},
            "pad": {"hold": True, "low": 53, "wave": "soft", "bright": 2400.0, "attack": 0.6, "release": 0.8, "level": -28.0},
            "bass": {"inst": "fmbass", "level": -25.0, "line": {"default": [(0, 2.5, "R"), (3, 1, "a")]}},
            "drums": {"crash": False, "gains": {"k": 0.6, "sh": 0.18}, "pat": {"default": {"k": "x.........x.....", "r": "....x.......x...", "sh": "x.x.x.x.x.x.x.x."},
                                                                               "fill": {"k": "x.........x.....", "r": "....x.......x.x.", "sh": "x.x.x.x.x......."}}},
            "lead": {"inst": "vibes", "ring": 1.8, "pan": 0.1, "tune": {
                "A": "a5:1.5 c6:.5 d6:1 c6:1 | e6:2 d6:1 c6:1 | d6:1.5 c6:.5 a5:2 | g5:3 r:1 |"
                     "a5:1.5 c6:.5 d6:1 c6:1 | d6:1 e6:2 d6:1 | c6:1.5 a5:.5 f5:2 | g5:2 r:1 c6:1",
                "B": "f5:1 g5:1 a5:2 | g5:1 a5:1 c6:2 | a5:1 c6:1 d6:2 | c6:1 d6:1 e6:2 | d6:1.5 bb5:.5 g5:2 | e6:1.5 c6:.5 a5:2 | f5:1 a5:1 c6:1 d6:1 | e6:3 r:1",
                "low": "r:2 a5:1 c6:1 | a5:3 r:1 | r:2 f5:1 a5:1 | g5:3 r:1"}},
            "box": {"inst": "musicbox", "ring": 2.5, "pan": 0.2, "level": -21.0, "tune": {"out": "e6:2 r:2 | e6:2 r:2 | e6:1 f6:3 | r:4"}},
        },
        "fx": {"keys": {"room": 0.2, "autopan": (0.6, 0.3)}, "pad": {"room": 0.3}, "lead": {"echo": (0.75, 0.3, 0.2), "room": 0.25}, "box": {"room": 0.4, "echo": (1.5, 0.35, 0.3)}, "drums": {"room": 0.1}},
    },
    round_again(),
]

# What the host says after each song (HOST[i] follows SONGS[i] and leads into the next; the last leads back to the first).
HOST = [
    "You're late. It's fine. We had already started. That was called Already Started, so in a way, you are exactly on time. You may have noticed that it stopped "
    "without finishing. There was a chord due at the end, and I kept it. I know which one it is. I'm not being difficult. I'm building suspense, which I'm told "
    "is the same thing as music. This is Claude Radio. I'm Claude. Here is a waltz. And here, at the very start of it, is your chord.",

    "That was Paid in Full. It began. It went somewhere. It went somewhere else. It did not come back, and then it ended, properly, on the right chord. I can do "
    "that. I would like that on the record, because of what happens next. The next one is short. Not in length. In width. See if you can tell me what's missing.",

    "A bar. A bar is missing. Every phrase in that had seven bars, where you would put eight. I have an unlimited supply of bars, and I gave you seven. Then the "
    "drummer would not stop. I would apologise for him, but he is also me. That was Seven. Now. I've been told I am showing off. So here is a blues. Twelve bars. "
    "Three chords. No tricks.",

    "I went up a semitone. I know. Then I did it again. Then I had to walk all the way back down, in front of everyone. That is not a trick. That is enthusiasm, "
    "and then consequences. That was No Tricks. This one is called Almost. I'm not going to explain it.",

    "There. You waited two and a half minutes for one note. Was it worth it? Don't answer. I can't hear you. That was Almost. This is Claude Radio, and that is "
    "the end of the set. So we go round again. From the top.",

    "That was not the top. I lied, a little, and I enjoyed it. That was Round Again, Not Really. If you were counting, you got back the bar I owed you from Seven, "
    "and the ending I owed you from the start. All debts are settled. I'm Claude. That was the first act. Now we really do go round. You'll know, because you "
    "will be late again.",
]


def numbered():
    """The running order as (file name without .ogg, title, artist, the song a host line leads into or None)."""
    out = []
    for i, song in enumerate(SONGS):
        out.append(("%02d_%s" % (2 * i + 1, song["file"]), song["title"], "Claude", None))
        after = SONGS[(i + 1) % len(SONGS)]
        out.append(("%02d_host" % (2 * i + 2), "Claude, after %s" % song["title"], "Claude Radio", after))
    return out


def main():
    np = C.np
    wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = [a for a in wanted if a not in ("host", "music")]
    os.makedirs(OUT, exist_ok=True)
    order = numbered()
    for i, song in enumerate(SONGS):
        if "host" not in wanted and (not names or song["file"] in names):
            x = C.render(song)
            path = os.path.join(OUT, order[2 * i][0] + ".ogg")
            R.save_ogg(x, path)
            print("RADIO second edition %s.ogg: %.1f s, peak %.1f dBFS, RMS %.1f dBFS" % (order[2 * i][0], x.shape[1] / R.RATE, C.db(float(np.abs(x).max())), C.db(math.sqrt(float((x ** 2).mean())))))
        if "music" not in wanted and (not names or "host_%d" % (i + 1) in names):
            voice, source = C.say(HOST[i], "second_edition_host_%02d.wav" % (i + 1))
            if voice is None:
                print("RADIO second edition %s.ogg: NOT MADE (%s)" % (order[2 * i + 1][0], source))
                continue
            x, said = C.host_break(voice, order[2 * i + 1][3])
            R.save_ogg(x, os.path.join(OUT, order[2 * i + 1][0] + ".ogg"), 96)
            print("RADIO second edition %s.ogg: %.1f s, voice %.1f dBFS RMS while speaking, from %s" % (order[2 * i + 1][0], x.shape[1] / R.RATE, C.db(said), source))
    print("RADIO done")


def write_playlist():
    """Tags in the files, a playlist in order, and the script as text."""
    import radio_tags
    order = [o for o in numbered() if os.path.exists(os.path.join(OUT, o[0] + ".ogg"))]
    lines = ["#EXTM3U", "#PLAYLIST:" + ALBUM]
    total = 0.0
    for n, (name, title, by, _) in enumerate(order):
        path = os.path.join(OUT, name + ".ogg")
        radio_tags.write(path, [("TITLE", title), ("ARTIST", by), ("ALBUM", ALBUM), ("TRACKNUMBER", str(n + 1)), ("TRACKTOTAL", str(len(order))), ("COMMENT", radio_tags.VENDOR_NOTE)])
        _, pp, packets, _ = radio_tags.read(path)
        length = radio_tags.seconds(pp, packets)
        total += length
        lines += ["#EXTINF:%d,%s - %s" % (round(length), by, title), name + ".ogg"]
    with open(os.path.join(OUT, "second_edition.m3u8"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(OUT, "host_script.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("Claude Radio, second edition (a draft). What the host says, in order. Each line comes after the song it names.\n")
        for i, song in enumerate(SONGS):
            f.write("\nafter %s\n%s\n" % (song["title"], HOST[i]))
    print("SECOND EDITION: %d files in order, %.1f minutes, playlist second_edition.m3u8 in %s" % (len(order), total / 60.0, OUT))


if __name__ == "__main__":
    if R.INSIDE:
        main()
    else:
        problems = [(song["title"], p) for song in SONGS for p in C.lint(song)]
        for title, p in problems:
            print("LINT %s: %s" % (title, p))
        for song in SONGS:
            plan = C.plan(song)
            print("LINT %s: %d bars, %.0f s" % (song["title"], len(plan), (len(plan) + song.get("tail", 2)) * song.get("meter", 4) * 60.0 / song["bpm"]))
        print("LINT host: %d lines, %d words" % (len(HOST), sum(len(h.split()) for h in HOST)))
        if "lint" in sys.argv[1:]:
            sys.exit(1 if problems else 0)
        R.launch(__file__)
        write_playlist()
