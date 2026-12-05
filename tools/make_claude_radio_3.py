"""Claude Radio, third edition: a draft, written to .test/radio_third_edition/.

The second edition (tools/make_claude_radio_2.py) and the first (the station in the game)
are not touched by this file. This is the second edition's set played again after the
owner heard it (2026-12-05) and said:

  - the melodies "sound too similar. theyre all quarter and eighth note progressions that
    dont challenge anything";
  - "the songs are far too short. id like you to try and make each song no shorter than
    2m30s";
  - "almost is perfect"; the drum break in Seven "was very cool"; No Tricks "was fun";
  - Round Again (Not Really) "could use maybe a c section before it comes back around",
    and a busier melody.

So: Almost is the second edition's, note for note. Every other song is longer, and the
length comes from the tune being developed, not from playing it again. Each song's tune
now moves in its own way, so that no two next to each other feel the same in the hand:

  1. Already Started   sixteenths, pushed ahead of the beat (funk). New: a solo, and a
                       breakdown in E minor where the clavinet takes over.
  2. Paid in Full      two against three (a waltz that keeps leaning into two), four
                       notes across three beats, and triplets. It reaches its last note,
                       and then goes somewhere else a third time.
  3. Seven             three-three-two against the straight four, and runs of sixteenths.
                       New: a section in C major, and a second drum break that stops
                       early, because the first one would not stop.
  4. No Tricks         triplets on a shuffle. New: a vibraphone chorus, and a chorus of
                       stop time for the horn.
  5. Almost            unchanged.
  6. Round Again (Not Really)
                       the tune of Seven in sixteenths, then in threes; a C section in
                       long notes and triplets, twice; and the first song's solo at the end.

Two things a tune can do here that it could not before: a length can be a fraction
("c5:1/3" is one note of a triplet), and a note can ring on past the time it takes up
("a5:.5+1.5" takes half a beat of the bar and sounds for two), which is how a note pushed
ahead of the bar line is held across it.

Run:  python tools/make_claude_radio_3.py              everything
      python tools/make_claude_radio_3.py seven        one song (its file name)
      python tools/make_claude_radio_3.py host         only the host's lines
      python tools/make_claude_radio_3.py music        only the music
      python tools/make_claude_radio_3.py lint         check the tunes against the chords; makes no sound
"""
import copy, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_radio as R
import make_claude_radio as C
import make_claude_radio_2 as S

OUT = os.path.join(R.ROOT, ".test", "radio_third_edition")
ALBUM = "Claude Radio, third edition (draft)"
EDITION = "third"
SHORTEST = 150.0                                                         # seconds: "no shorter than 2m30s"
up, bars = S.up, S.bars


# ---------------------------------------------------------------------------
# Triplets, and notes held over the bar line.
# ---------------------------------------------------------------------------

def _beats(text):
    if "/" in text:
        a, b = text.split("/")
        return float(a) / float(b)
    return float(text)


_tunes = {}


def parse_tune(text, meter):
    """As the first edition's, with "1/3" for a length, "+x" for ringing on x beats more, and a
    mark after the length: "!" leans on the note, "?" ghosts it (a fourth number in the note,
    which the band reads as how hard it is played)."""
    if (text, meter) not in _tunes:
        out = []
        for bar in text.split("|"):
            at, notes = 0.0, []
            for tok in bar.split():
                name, length = tok.split(":")
                hard = {"!": (1.35,), "?": (0.55,)}.get(length[-1], ())
                counted, _, more = length.rstrip("!?").partition("+")
                if name != "r":
                    notes.append((0.0 if at < 1e-6 else at, _beats(counted) + (_beats(more) if more else 0.0), C.pitch(name)) + hard)
                at += _beats(counted)
            if abs(at - meter) > 1e-6:
                raise ValueError("this bar is %g beats, not %g: %s" % (at, meter, bar.strip()))
            out.append(notes)
        _tunes[(text, meter)] = out
    return _tunes[(text, meter)]


C.parse_tune = parse_tune


def rhythm(song):
    """How a song's tunes move: the share of their notes that start on a beat, on a half
    beat, on a sixteenth, and anywhere else (triplets). What the owner heard as sameness."""
    meter = song.get("meter", 4)
    count = {"beat": 0, "half": 0, "16th": 0, "other": 0}
    for bar in C.plan(song):
        for name, variant in bar["active"].items():
            part = song["parts"][name]
            if "tune" not in part:
                continue
            text = C.pick(part["tune"], variant, bar["section"])
            tune = parse_tune(text, meter) if text else [[]]
            for b, *_ in tune[bar["i"] % len(tune)]:
                for kind, grid in (("beat", 1.0), ("half", 0.5), ("16th", 0.25)):
                    if abs(b / grid - round(b / grid)) < 1e-6:
                        count[kind] += 1
                        break
                else:
                    count["other"] += 1
    total = max(1, sum(count.values()))
    return total, {k: 100.0 * v / total for k, v in count.items()}


# ---------------------------------------------------------------------------
# 1 and 6 share a band and a tune: the second edition's hook, now in sixteenths.
# ---------------------------------------------------------------------------

HOOK_CHORDS = S.HOOK_CHORDS                                              # Dmaj7 | Bm7 | Gmaj7 | A7 | F#m7 | Bm7 | Em7 | A7
HOOK = ("r:.5 f#5:.25 a5:.25 b5:.75 a5:.25 r:.25 f#5:.25 a5:.5 f#5:.5 e5:.25 d5:.25 | r:.5 f#5:.25 a5:.25 b5:.75 d6:.25 r:.5 b5:.25 a5:.25 f#5:1 |"
        "r:.5 b5:.25 d6:.25 e6:.75 d6:.25 r:.25 b5:.25 d6:.25 e6:.25 f#6:.5 d6:.5 | c#6:.75 b5:.25 a5:.5 e5:.5 r:.5 e5:.25 g5:.25 a5:.25 c#6:.25 e6:.5 |"
        "r:.5 a5:.25 c#6:.25 e6:.75 c#6:.25 r:.25 a5:.25 c#6:.5 a5:.5 f#5:.5 | r:.5 f#5:.25 a5:.25 b5:.75 a5:.25 f#5:.5 r:.25 d5:.25 f#5:.25 a5:.25 b5:.5 |"
        "g5:.75 b5:.25 d6:.5 e6:.75 d6:.25 b5:.5 g5:.5 b5:.5 | c#6:.5 b5:.25 a5:.75 e5:.5+1.5 r:2")
MIDDLE_CHORDS = S.MIDDLE_CHORDS                                          # five bars, in E
MIDDLE = S.MIDDLE                                                        # nearly empty, on purpose: the hook is busy
MIDDLE_2 = ("r:3 e6:.25 c#6:.25 a5:.25 e5:.25 | r:2.5 d#6:.25 b5:.25 g#5:.5 d#5:.5 | c#6:1 a5:1 f#5:2 |"
            "r:1 f#5:.25 a5:.25 c#6:.5 e5:.5 f#5:.5 a5:1 | b5:3 r:1")

# The solo, in E (over the hook's chords a tone up).
SOLO = ("g#5:.25 b5:.25 e6:.25 g#6:.25 f#6:.5 e6:.25 b5:.75 r:.5 g#5:.25 b5:.25 c#6:.5 | e6:.75 c#6:.25 g#5:.5 e5:.5 r:.25 g#5:.25 b5:.25 c#6:.25 e6:.5 d#6:.5 |"
        "c#6:.25 e6:.25 a6:.5 g#6:.25 e6:.25 c#6:.5 r:.5 a5:.25 c#6:.25 e6:.25 f#6:.25 g#6:.5 | a6:.75 f#6:.25 d#6:.5 b5:.5+1 r:2 |"
        "r:.25 d#5:.25 g#5:.25 b5:.25 d#6:.75 b5:.25 r:.5 g#5:.25 b5:.25 d#6:.5 f#6:.5 | e6:.5 c#6:.25 e6:.25 g#6:.75 e6:.25 c#6:.5 b5:.25 g#5:.25 e5:.5 g#5:.5 |"
        "a5:.25 c#6:.25 e6:.25 f#6:.25 a6:.75 f#6:.25 e6:.5 c#6:.5 a5:.5 f#5:.5 | d#6:.5 f#6:.25 a6:.75 f#6:.5 b5:.5+1.5 r:1.5")

# The breakdown: the clavinet's four bars in E minor, and what the lead says back the second time.
BREAK_CHORDS = "Em7 | Em7 | A7 | A7"
BREAK = ("e4:.25 r:.25 e4:.25 g4:.25 r:.25 a4:.25 b4:.5 r:.25 d5:.25 b4:.25 a4:.25 g4:.5 e4:.5 | e4:.25 r:.25 e4:.25 g4:.25 r:.25 a4:.25 b4:.5 r:.5 e5:.25 d5:.25 b4:.5 d5:.5 |"
         "a4:.25 r:.25 a4:.25 c#5:.25 r:.25 d5:.25 e5:.5 r:.25 g5:.25 e5:.25 d5:.25 c#5:.5 a4:.5 | a4:.25 r:.25 a4:.25 c#5:.25 r:.25 e5:.25 g5:.5 f#5:.25 e5:.25 c#5:.25 a4:.25 b4:.5 d#5:.5")
BREAK_LEAD = ("r:4 | r:4 | r:4 | r:4 | r:2.5 b5:.25 d6:.25 e6:.5+.5 r:.5 | r:2 g6:.25 e6:.25 d6:.25 b5:.25 a5:.5 g5:.5 | r:2.5 c#6:.25 e6:.25 g6:.5+.5 r:.5 |"
              "a6:.25 g6:.25 e6:.25 c#6:.25 a5:.5 b5:.5 c#6:.5 d#6:.5 e6:1")

# Seven's tune as the second edition had it (seven bars in A minor), and what becomes of it in the last song.
SEVEN = S.SEVEN
ROUND_CHORDS = "Bm7 | Bm7 | Em7 | Em7 | Bm7 | G | F#7 | F#7"
ROUND_16 = ("b5:.25 d6:.25 f#6:.25 b6:.25 r:.25 a6:.25 f#6:.5 d6:.25 f#6:.25 a6:.25 f#6:.25 e6:.5 d6:.5 | a6:.75 f#6:.25 d6:.5 e6:.75 f#6:.25 r:.5 b5:.25 d6:.25 f#6:.5 |"
            "e6:.25 g6:.25 b6:.25 e6:.25 r:.25 d6:.25 b5:.5 g5:.25 b5:.25 d6:.25 e6:.25 g6:.5 e6:.5 | d6:.75 b5:.25 g5:.5 a5:.75 b5:.25+.5 r:.75 e5:.25 g5:.25 b5:.25 |"
            "b5:.25 d6:.25 f#6:.25 b6:.25 r:.25 a6:.25 f#6:.5 d6:.25 f#6:.25 a6:.25 f#6:.25 e6:.5 d6:.5 | g6:.25 b6:.25 d6:.25 g6:.25 r:.25 f#6:.25 d6:.5 b5:.25 d6:.25 g6:.25 b6:.25 a6:.5 g6:.5 |"
            "f#6:.5 e6:.25 c#6:.25 a#5:.5 f#5:.5 r:.25 a#5:.25 c#6:.25 e6:.25 f#6:.5 a#6:.5 | c#6:.75 e6:.25 f#6:.5 a#6:.5+1.5 r:2")
ROUND_3 = ("b5:.75 d6:.75 f#6:.75 a6:.75 f#6:.5 d6:.5 | e6:.75 d6:.75 b5:.75 a5:.75 b5:1 | e6:.75 g6:.75 b6:.75 a6:.75 g6:.5 e6:.5 | f#6:.75 e6:.75 d6:.75 b5:.75 e6:1 |"
           "d6:.25 f#6:.25 b6:.5 a6:.25 f#6:.25 d6:.5 r:.5 b5:.25 d6:.25 f#6:.25 a6:.25 b6:.5 | b6:.75 g6:.75 d6:.75 b5:.75 d6:.5 g6:.5 | a#6:.75 f#6:.75 e6:.75 c#6:.75 a#5:.5 c#6:.5 |"
           "e6:.5 f#6:.5 a#6:1+1 r:2")
# The C section: long notes and triplets, where everything round it is sixteenths.
CEE_CHORDS = "Gmaj7 | A | F#m7 | Bm7 | Gmaj7 | A | Em7 | F#7"
CEE = ("d6:1.5 b5:.5 f#6:1+1 r:1 | e6:1/3 f#6:1/3 e6:1/3 c#6:1 a5:1.5 r:.5 | c#6:1.5 a5:.5 e6:1+1 r:1 | d6:1/3 e6:1/3 d6:1/3 b5:1 f#5:1.5 r:.5 |"
       "b5:1/3 d6:1/3 f#6:1/3 a6:1.5 g6:.5 f#6:.5 d6:.5 | e6:1.5 c#6:.5 a5:1/3 c#6:1/3 e6:1/3 a6:1 | g6:1.5 e6:.5 b5:1/3 d6:1/3 e6:1/3 g6:1 | f#6:1 e6:1/3 c#6:1/3 a#5:1/3 f#5:2")
CEE_ANSWER = ("r:3 b5:.25 d6:.25 f#6:.25 a6:.25 | r:3.5 e6:.25 c#6:.25 | r:3 a5:.25 c#6:.25 e6:.25 g#6:.25 | r:3.5 f#6:.25 d6:.25 | r:4 | r:4 | r:4 |"
              "r:2 a#5:.25 c#6:.25 e6:.25 f#6:.25 a#6:1")


def hook_band():
    band = S.hook_band()
    band["sing"] = {"inst": "flute", "pan": -0.15, "tune": {}}
    return band


HOOK_FX = dict(S.HOOK_FX, sing={"echo": (1.0, 0.25, 0.18), "room": 0.25})


def already_started():
    band = hook_band()
    in_e = up(HOOK, 2)
    band["lead"]["tune"] = {"tag": bars(HOOK, 7, 8), "A": HOOK, "A2": bars(HOOK, 1, 4) + " | " + bars(in_e, 5, 8), "B": MIDDLE, "B2": MIDDLE_2, "S": SOLO,
                            "K": BREAK_LEAD, "AE": in_e, "AE7": in_e}
    band["riff"]["tune"] = {"K": BREAK}
    band["box"]["tune"] = {"box": bars(up(S.HOOK, 2), 1, 3) + " | d#6:1.5 b5:.5 f#5:2"}   # the plain tune, as a question
    chords_e = up(HOOK_CHORDS, 2)
    return {
        "file": "already_started", "title": "Already Started", "seed": 301, "bpm": 108, "human": 0.003, "tail": 1, "fade": 1.5,
        "form": [("tag", 2, "keys bass drums:tag lead"), ("A", 8, "keys bass drums lead"), ("A2", 8, "keys bass drums lead pad"),
                 ("B", 5, "keys bass drums:lite lead pad"), ("S", 8, "keys bass drums lead pad stabs"), ("K0", 4, "bass drums:dbl"),
                 ("K", 8, "riff keys bass drums:dbl lead"), ("B", 5, "keys bass drums:lite lead:B2 pad"), ("AE", 8, "keys bass drums lead pad stabs"),
                 ("AE7", 7, "keys bass drums lead pad stabs"), ("stop", 1, "keys bass drums:stop"), ("gap", 2, ""), ("box", 4, "box")],
        "chords": {"tag": bars(HOOK_CHORDS, 7, 8), "A": HOOK_CHORDS, "A2": bars(HOOK_CHORDS, 1, 4) + " | " + bars(chords_e, 5, 8), "B": MIDDLE_CHORDS,
                   "S": chords_e, "K0": "Em7", "K": BREAK_CHORDS, "AE": chords_e, "AE7": chords_e, "stop": "B7", "gap": "B7", "box": bars(chords_e, 1, 4)},
        "lift": ["S", "AE"], "parts": band, "fx": HOOK_FX,
    }


def round_again():
    band = hook_band()
    minor = up(SEVEN, 2) + " | f#5:1 a#5:1 c#6:1 e6:1"                      # Seven's tune in B minor, with an eighth bar
    band["lead"]["tune"] = {"tag": bars(HOOK, 7, 8), "A4": bars(HOOK, 1, 4), "A": HOOK, "S": up(SOLO, -2), "B": up(MIDDLE, -2), "M": ROUND_16, "M3": ROUND_3, "C": CEE_ANSWER}
    band["riff"]["tune"] = {"M": minor}
    band["sing"]["tune"] = {"C": CEE}
    return {
        "file": "round_again", "title": "Round Again (Not Really)", "seed": 306, "bpm": 108, "human": 0.003, "tail": 3,
        "form": [("tag", 2, "keys bass drums:tag lead"), ("A4", 4, "keys bass drums lead"), ("M", 8, "riff bass drums:dbl keys"),
                 ("M", 8, "riff bass drums:dbl keys lead pad"), ("C", 8, "keys bass drums:lite sing pad"), ("M", 8, "riff bass drums:dbl keys lead:M3 pad stabs"),
                 ("C", 8, "keys bass drums sing lead pad stabs"), ("B", 5, "keys bass drums:lite lead pad"), ("A", 8, "keys bass drums lead pad"),
                 ("A", 8, "keys bass drums lead:S pad stabs")],
        "chords": {"tag": bars(HOOK_CHORDS, 7, 8), "A4": bars(HOOK_CHORDS, 1, 4), "A": HOOK_CHORDS, "B": up(MIDDLE_CHORDS, -2), "M": ROUND_CHORDS, "C": CEE_CHORDS},
        "end": "Dmaj9", "end_note": ("box", "d6"), "lift": ["M", "A"], "parts": band, "fx": HOOK_FX,
    }


# ---------------------------------------------------------------------------
# 2: the waltz. Its first tune is still the first song's at half speed; after that it leans into two.
# ---------------------------------------------------------------------------

WALTZ_B = ("b5:.5 d6:.5 g6:.5 f#6:.5 d6:.5 b5:.5 | a5:1.5 b5:1.5 | g5:.5 b5:.5 e6:.5 d6:.5 b5:.5 g5:.5 | f#5:1.5 g5:1.5 | e5:.5 g5:.5 c6:.5 b5:.5 g5:.5 e6:.5 | d6:1.5 e6:1.5 |"
           "f#6:.5 e6:.5 d6:.5 c6:.5 a5:.5 f#5:.5 | a5:1 c6:.5 d6:.5 f#6:.5 a6:.5 | b6:1.5 g6:1.5 | f#6:.5 g6:.5 f#6:.5 d6:.5 b5:.5 d6:.5 | f#6:1.5 d6:1.5 |"
           "e6:.5 f#6:.5 e6:.5 d6:.5 b5:.5 a5:.5 | g5:.5 c6:.5 e6:.5 g6:1 e6:.5 | d6:.5 e6:.5 d6:.5 b5:.5 g5:.5 e5:.5 | e5:1.5 f#5:1.5 | d#5:.5 f#5:.5 a5:.5 b5:.5 d#6:.5 f#6:.5")
WALTZ_C = ("e6:1.5 c#6:.5 a5:.75 b5:.25 | c#6:2 r:.5 a5:.25 b5:.25 | d#6:1.5 b5:.5 g#5:.75 a#5:.25 | b5:2 r:.5 g#5:.25 a5:.25 | c#6:1.5 a5:.5 f#5:.75 g#5:.25 |"
           "a5:.75 c#6:.75 f#6:.75 e6:.75 | g#6:2 r:.5 e6:.25 f#6:.25 | g#6:.75 e6:.75 b5:.75 g#5:.75 | c#6:.5 e6:.5 a6:1.5 g#6:.5 | e6:.75 c#6:.75 a5:.75 c#6:.75 |"
           "f#6:1.5 d#6:.5 b5:.5 d#6:.5 | e6:2 c#6:.5 g#5:.5 | a5:.5 c#6:.5 e6:.5 f#6:.75 e6:.75 | d#6:1.5 b5:.5 f#5:1 | g#5:.75 f#5:.75 e5:.75 g#5:.75 | e5:3")
WALTZ_D_CHORDS = "Abmaj7 | Abmaj7 | Fm7 | Fm7 | Dbmaj7 | Dbmaj7 | Eb7 | Eb7 | Abmaj7 | Abmaj7 | Fm7 | Fm7 | F#m7 | F#m7 | B7sus4 | B7"
WALTZ_D = ("c6:1.5 eb6:1.5 | g6:1 eb6:1/3 c6:1/3 eb6:1/3 g6:1 | ab6:1.5 f6:1.5 | eb6:1 c6:1/3 ab5:1/3 c6:1/3 eb6:1 | f6:1.5 ab6:1.5 | c7:1 ab6:1/3 f6:1/3 ab6:1/3 c7:1 |"
           "bb6:1.5 g6:1.5 | db6:.5 eb6:.5 g6:.5 bb6:.5 db7:1 | c7:.75 ab6:.75 eb6:.75 c6:.75 | bb5:.75 c6:.75 eb6:.75 g6:.75 | ab6:.75 f6:.75 c6:.75 ab5:.75 |"
           "g5:.75 ab5:.75 c6:.75 eb6:.75 | e6:1.5 c#6:1.5 | a5:1 c#6:1/3 e6:1/3 c#6:1/3 a5:1 | e6:1.5 f#6:1.5 | d#6:1 f#6:.5 a6:.5 b6:1")


def paid_in_full():
    song = copy.deepcopy(S.SONGS[1])
    song["form"] = [("intro", 4, "keys"), ("A", 16, "keys bass brush lead"), ("B", 16, "keys bass brush guitar pad"), ("C", 16, "keys bass brush lead pad"),
                    ("D", 16, "keys bass brush:B bells pad"), ("C", 16, "keys bass brush lead arp pad"), ("out", 4, "keys bass")]
    song["chords"]["D"] = WALTZ_D_CHORDS
    song["parts"]["lead"]["tune"]["C"] = WALTZ_C
    song["parts"]["guitar"]["tune"]["B"] = WALTZ_B
    song["parts"]["bells"] = {"inst": "vibes", "ring": 1.6, "pan": 0.1, "tune": {"D": WALTZ_D}}
    song["parts"]["arp"] = {"inst": "nylon", "low": 64, "rate": 0.5, "ring": 1.5, "level": -27.0, "steps": {"default": "0 1 2 1 2 1"}}
    song["fx"]["bells"] = {"echo": (1.0, 0.25, 0.15), "room": 0.25}
    song["fx"]["arp"] = {"room": 0.25}
    song["lift"] = ["D"]
    return song


# ---------------------------------------------------------------------------
# 3: Seven. Seven-bar phrases still; the lead now plays three-three-two across them.
# ---------------------------------------------------------------------------

SEVEN_LEAD = ("a5:.75 c6:.75 e6:.5 r:.5 g6:.25 e6:.25 c6:.5 a5:.5 | g6:.75 e6:.75 c6:.5 d6:.5 e6:.5+1 r:1 | d6:.75 f6:.75 a6:.5 r:.5 c7:.25 a6:.25 f6:.5 d6:.5 |"
              "c7:.75 a6:.75 f6:.5 g6:.5 a6:.5+1 r:1 | a5:.25 c6:.25 e6:.25 a6:.25 g6:.5 e6:.5 r:.25 c6:.25 e6:.25 g6:.25 a6:.5 e6:.5 | f6:.75 a6:.75 c7:.5 r:.5 a6:.25 f6:.25 e6:.5 c6:.5 |"
              "e6:.5 d6:.25 b5:.25 g#5:.5 e5:.5 g#5:.25 b5:.25 d6:.25 e6:.25 g#6:1")
SEVEN_RUN = ("e6:.25 a6:.25 g6:.25 e6:.25 c6:.25 e6:.25 d6:.25 c6:.25 a5:.25 c6:.25 e6:.25 g6:.25 a6:.5 r:.5 | r:.5 c7:.25 b6:.25 a6:.25 g6:.25 e6:.5 r:.25 d6:.25 e6:.25 g6:.25 a6:1 |"
             "f6:.25 a6:.25 d6:.25 f6:.25 a5:.25 d6:.25 f6:.25 a6:.25 c7:.5 a6:.25 f6:.25 d6:.5 r:.5 | r:.5 d6:.25 e6:.25 f6:.25 g6:.25 a6:.5 r:.25 c7:.25 a6:.25 g6:.25 f6:1 |"
             "e6:.75 c6:.25 a5:.5 r:.5 a5:.25 c6:.25 e6:.25 a6:.25 c7:.5 a6:.5 | c7:.25 a6:.25 f6:.25 c6:.25 a5:.25 c6:.25 f6:.25 a6:.25 c7:.75 a6:.25 f6:.5 r:.5 |"
             "b6:.25 g#6:.25 e6:.25 d6:.25 b5:.25 d6:.25 e6:.25 g#6:.25 b6:.5 r:.5 e6:.25 g#6:.25 b6:.5")
SEVEN_B2 = ("c6:.75 a5:.75 f5:.5 a5:.5 c6:.5 f6:1 | d6:.75 b5:.75 g5:.5 b5:.5 d6:.5 g6:1 | e6:.25 g6:.25 a6:.5 g6:.25 e6:.25 d6:.5 c6:.5 d6:.5 e6:1 | g5:.5 a5:.5 c6:.5 e6:.5+1 r:2 |"
            "c6:.5 f6:.75 e6:.75 f6:.5 a6:.5 g6:.5 f6:.5 | d6:.5 g6:.75 f6:.75 g6:.5 b6:.5 a6:.5 g6:.5 | a6:1.5 b6:.5 a6:1 e6:1 | g#6:.75 e6:.75 b5:.5 d6:.5 e6:.5 g#6:1 |"
            "r:1 e5:.5 g#5:.5 b5:.5 d6:.5 e6:1")
SEVEN_D_CHORDS = "C | C | F | F | C | Ab | G7"
SEVEN_D = ("e5:1.5 g5:1.5 c6:1 | a5:.5 g5:.5 e5:.5 d5:.5 e5:.5+1.5 r:1.5 | f5:1.5 a5:1.5 c6:1 | d6:.5 c6:.5 a5:.5 g5:.5 a5:.5+1.5 r:1.5 |"
           "g5:.75 e5:.75 c5:.5 e5:.75 g5:.75 c6:.5 | c6:.75 ab5:.75 eb5:.5 ab5:.75 c6:.75 eb6:.5 | d6:.5 b5:.5 g5:.5 f5:.5 b5:.5 d6:.5 f6:.5 g#6:.5")


def seven():
    song = copy.deepcopy(S.SONGS[2])
    song["form"] = [("intro", 4, "organ drums:lite"), ("A", 7, "riff organ bass drums"), ("A", 7, "riff organ bass drums lead"), ("B", 9, "organ bass drums lead pad"),
                    ("A", 7, "riff organ bass drums lead:run"), ("solo", 5, "drums:solo"), ("A", 7, "riff organ bass drums lead pad"), ("B", 9, "organ bass drums lead:B2 pad"),
                    ("D", 7, "riff organ bass drums:lite"), ("D", 7, "riff organ bass drums lead pad"), ("A", 7, "riff organ bass drums lead:run pad"),
                    ("solo2", 3, "drums:solo2"), ("A", 7, "riff organ bass drums lead pad")]
    song["chords"]["D"] = SEVEN_D_CHORDS
    song["chords"]["solo2"] = "Am7"
    song["lift"] = ["B", "D"]
    song["parts"]["riff"]["tune"]["D"] = SEVEN_D
    song["parts"]["lead"]["tune"].update({"A": SEVEN_LEAD, "run": SEVEN_RUN, "B2": SEVEN_B2, "D": SEVEN_D})
    # The second break: two bars, and then he stops on the one, three beats before anyone expected.
    song["parts"]["drums"]["pat"]["solo2"] = [{"k": "x..x..x..x..x...", "s": "....x.......x.x.", "t1": "..x.....x.......", "h": "x.x.x.x.x.x.x.x."},
                                             {"k": "x.x...x.x...x.x.", "s": "..x.x...x.x...xx", "cg": "x..x..x..x..x..x"},
                                             {"k": "X...............", "s": "X..............."}]
    return song


# ---------------------------------------------------------------------------
# 4: the blues, in triplets.
# ---------------------------------------------------------------------------

BLUES_CHORDS = S.BLUES_CHORDS
BLUES = ("c5:1/3 eb5:1/3 e5:1/3 g5:1 a5:2/3 g5:1/3 bb5:1 | r:1/3 a5:1/3 g5:1/3 e5:2/3 c5:1/3+1 r:2 | c5:1/3 eb5:1/3 e5:1/3 g5:1 a5:2/3 g5:1/3 bb5:2/3 c6:1/3 | c6:1.5 bb5:.5 g5:1 r:1 |"
         "f5:1/3 ab5:1/3 a5:1/3 c6:1 d6:2/3 c6:1/3 eb6:1 | r:1/3 d6:1/3 c6:1/3 a5:2/3 f5:1/3+1 r:2 | g5:2/3 e5:1/3 g5:2/3 bb5:1/3 c6:1 r:1/3 bb5:1/3 g5:1/3 | e5:1 c5:1+.5 r:2 |"
         "d6:1/3 b5:1/3 g5:1/3 f5:2/3 d5:1/3 f5:2/3 g5:1/3 b5:1 | c6:1/3 a5:1/3 f5:1/3 eb5:2/3 c5:1/3 eb5:2/3 f5:1/3 a5:1 | c6:1 bb5:2/3 g5:1/3 e5:1/3 g5:1/3 bb5:1/3 c6:1 |"
         "r:1 c5:1/3 e5:1/3 g5:1/3 b5:1 d6:1")
BLUES_UP = bars(BLUES, 1, 4) + " | " + up(bars(BLUES, 5, 8), 1) + " | " + up(bars(BLUES, 9, 11), 2) + " | d6:1 c6:2/3 a5:1/3 f#5:1 r:1"
VIBES_CHORUS = ("r:1 g5:1/3 bb5:1/3 c6:1/3 eb6:2/3 e6:1/3 g6:1 | e6:1/3 c6:1/3 bb5:1/3 g5:1/3 e5:1/3 g5:1/3 bb5:1+1 r:1 | r:2/3 c6:1/3 eb6:1/3 e6:1/3 g6:1/3 a6:2/3 g6:1/3 e6:2/3 c6:1/3 |"
                "bb5:1/3 c6:1/3 bb5:1/3 g5:2/3 e5:1/3 gb5:1/3 f5:1/3 e5:1/3 c5:1 | a5:2/3 c6:1/3 eb6:2/3 f6:1/3 a6:1+.5 r:1 | a6:1/3 f6:1/3 eb6:1/3 c6:1/3 a5:1/3 f5:1/3 eb5:2/3 f5:1/3 a5:1 |"
                "g5:1/3 bb5:1/3 c6:1/3 e6:1 r:1/3 eb6:1/3 e6:1/3 g6:1 | bb6:2/3 g6:1/3 e6:2/3 c6:1/3 bb5:1+1 r:1 | b5:1/3 d6:1/3 f6:1/3 g6:2/3 f6:1/3 d6:1/3 b5:1/3 g5:1/3 f5:1 |"
                "a5:1/3 c6:1/3 eb6:1/3 f6:2/3 eb6:1/3 c6:1/3 a5:1/3 f5:1/3 eb5:1 | e5:1/3 g5:1/3 bb5:1/3 c6:1/3 eb6:1/3 e6:1/3 g6:1 r:1 | c6:1 r:1 g5:1/3 b5:1/3 d6:1/3 f6:1")
HORN_CHORUS = ("r:1 c4:1/3 e4:1/3 g4:1/3 bb4:2/3 a4:1/3 g4:1 | r:1 eb4:1/3 e4:1/3 g4:1/3 c5:1+1 r:1 | r:2/3 g4:1/3 bb4:1/3 c5:1/3 eb5:1/3 e5:2/3 c5:1/3 bb4:2/3 g4:1/3 |"
               "e4:1/3 g4:1/3 bb4:1/3 c5:2/3 bb4:1/3 g4:1 r:1 | r:1 f4:1/3 a4:1/3 c5:1/3 eb5:2/3 d5:1/3 c5:1 | r:1 ab4:1/3 a4:1/3 c5:1/3 f5:1+1 r:1 |"
               "r:2/3 e5:1/3 g5:1/3 e5:1/3 c5:1/3 bb4:2/3 g4:1/3 e4:2/3 g4:1/3 | c5:1.5 bb4:.5 g4:1 r:1 | r:1 d5:1/3 b4:1/3 g4:1/3 f4:2/3 g4:1/3 b4:1 |"
               "r:1 c5:1/3 a4:1/3 f4:1/3 eb4:2/3 f4:1/3 a4:1 | g4:1/3 bb4:1/3 c5:1/3 e5:2/3 g5:1/3 bb5:1 c6:1 | r:1 g5:1/3 f5:1/3 d5:1/3 b4:1/3 g4:1/3 f4:1/3 d4:1")


def no_tricks():
    song = copy.deepcopy(S.SONGS[3])
    song["form"] = [("intro", 4, "organ bass drums"), ("H", 12, "organ bass drums head"), ("H", 12, "organ bass drums head horn"), ("V", 12, "organ bass drums head"),
                    ("STOP", 12, "organ stabs drums horn"), ("UP", 12, "organ bass drums head horn stabs"), ("home", 4, "organ bass drums head horn stabs")]
    song["chords"].update({"V": BLUES_CHORDS, "STOP": BLUES_CHORDS})
    p = song["parts"]
    p["head"]["tune"].update({"H": BLUES, "UP": BLUES_UP, "V": VIBES_CHORUS})
    p["horn"]["tune"].update({"H": up(BLUES, -12), "UP": up(BLUES_UP, -12), "STOP": HORN_CHORUS})
    p["organ"]["comp"]["STOP"] = [(0, 0.4, 1.0)]                         # stop time: the band says "one" and leaves the bar to the horn
    p["stabs"]["comp"]["STOP"] = [(0, 0.3, 1.0)]
    p["drums"]["pat"]["STOP"] = {"k": "X...............", "s": "X...............", "hf": "....x.......x..."}
    return song


SONGS = [already_started(), paid_in_full(), seven(), no_tricks(), copy.deepcopy(S.SONGS[4]), round_again()]
BEFORE = S.SONGS                                                         # what the lint report compares each song with
HOST = S.HOST                                                            # "the commentary was also fun": every line is still true of its song


def numbered():
    """The running order as (file name without .ogg, title, artist, the song a host line leads into or None)."""
    out = []
    for i, song in enumerate(SONGS):
        out.append(("%02d_%s" % (2 * i + 1, song["file"]), song["title"], "Claude", None))
        out.append(("%02d_host" % (2 * i + 2), "Claude, after %s" % song["title"], "Claude Radio", SONGS[(i + 1) % len(SONGS)]))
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
            R.save_ogg(x, os.path.join(OUT, order[2 * i][0] + ".ogg"))
            print("RADIO " + EDITION + " edition %s.ogg: %.1f s, peak %.1f dBFS, RMS %.1f dBFS" % (order[2 * i][0], x.shape[1] / R.RATE, C.db(float(np.abs(x).max())), C.db(math.sqrt(float((x ** 2).mean())))))
        if "music" not in wanted and (not names or "host_%d" % (i + 1) in names):
            voice, source = C.say(HOST[i], EDITION + "_edition_host_%02d.wav" % (i + 1))
            if voice is None:
                print("RADIO " + EDITION + " edition %s.ogg: NOT MADE (%s)" % (order[2 * i + 1][0], source))
                continue
            x, said = C.host_break(voice, order[2 * i + 1][3])
            R.save_ogg(x, os.path.join(OUT, order[2 * i + 1][0] + ".ogg"), 96)
            print("RADIO " + EDITION + " edition %s.ogg: %.1f s, voice %.1f dBFS RMS while speaking, from %s" % (order[2 * i + 1][0], x.shape[1] / R.RATE, C.db(said), source))
    print("RADIO done")


def write_playlist():
    """Tags in the files, a playlist in order, the script as text, and each song's length against the floor."""
    import radio_tags
    order = [o for o in numbered() if os.path.exists(os.path.join(OUT, o[0] + ".ogg"))]
    lines = ["#EXTM3U", "#PLAYLIST:" + ALBUM]
    total, short = 0.0, []
    for n, (name, title, by, _) in enumerate(order):
        path = os.path.join(OUT, name + ".ogg")
        radio_tags.write(path, [("TITLE", title), ("ARTIST", by), ("ALBUM", ALBUM), ("TRACKNUMBER", str(n + 1)), ("TRACKTOTAL", str(len(order))), ("COMMENT", radio_tags.VENDOR_NOTE)])
        _, pp, packets, _ = radio_tags.read(path)
        length = radio_tags.seconds(pp, packets)
        total += length
        if by == "Claude":
            print(EDITION.upper() + " EDITION %s: %d:%02d" % (title, length // 60, length % 60))
            if length < SHORTEST:
                short.append(title)
        lines += ["#EXTINF:%d,%s - %s" % (round(length), by, title), name + ".ogg"]
    with open(os.path.join(OUT, EDITION + "_edition.m3u8"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(OUT, "host_script.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("Claude Radio, " + EDITION + " edition (a draft). What the host says, in order. Each line comes after the song it names.\n")
        for i, song in enumerate(SONGS):
            f.write("\nafter %s\n%s\n" % (song["title"], HOST[i]))
    print(EDITION.upper() + " EDITION: %d files in order, %.1f minutes, playlist %s_edition.m3u8 in %s" % (len(order), total / 60.0, EDITION, OUT))
    print(EDITION.upper() + " EDITION: %s" % ("FAIL, shorter than %d s: %s" % (SHORTEST, ", ".join(short)) if short else "PASS"))


def too_high(song):
    """Tune notes over TOP in a song that has a ceiling (the owner, of the third edition's Seven: "the highs are a little too high here, hurts the ear a bit")."""
    if "top" not in song:
        return []
    meter, found = song.get("meter", 4), set()
    for bar in C.plan(song):
        for name, variant in bar["active"].items():
            part = song["parts"][name]
            text = C.pick(part["tune"], variant, bar["section"]) if "tune" in part and part.get("inst") != "musicbox" else None
            for _, _, m, *_ in (parse_tune(text, meter)[bar["i"] % len(parse_tune(text, meter))] if text else []):
                if m > C.pitch(song["top"]):
                    found.add("%s, %s: %s%d is over %s" % (name, bar["section"], C.NAMES[m % 12], m // 12 - 1, song["top"]))
    return sorted(found)


def run(script):
    """Lint and report outside Blender, then render inside it. Later editions call this with their own SONGS, OUT and names set on this module."""
    if R.INSIDE:
        return main()
    problems = [(song["title"], p) for song in SONGS for p in C.lint(song) + too_high(song)]
    for title, p in problems:
        print("LINT %s: %s" % (title, p))
    for song, old in zip(SONGS, BEFORE):
        plan = C.plan(song)
        seconds = (len(plan) + song.get("tail", 2)) * song.get("meter", 4) * 60.0 / song["bpm"]
        notes, share = rhythm(song)
        was = rhythm(old)[1]
        print("LINT %s: %d bars, %.0f s%s; %d tune notes: on the beat %.0f%% (was %.0f%%), half beat %.0f%% (%.0f%%), sixteenth %.0f%% (%.0f%%), triplet or other %.0f%% (%.0f%%)" % (
            song["title"], len(plan), seconds, "" if seconds >= SHORTEST else " TOO SHORT", notes,
            share["beat"], was["beat"], share["half"], was["half"], share["16th"], was["16th"], share["other"], was["other"]))
        if seconds < SHORTEST:
            problems.append((song["title"], "short"))
    print("LINT host: %d lines, %d words" % (len(HOST), sum(len(h.split()) for h in HOST)))
    if "lint" in sys.argv[1:]:
        sys.exit(1 if problems else 0)
    R.launch(script)
    write_playlist()


if __name__ == "__main__":
    run(__file__)
