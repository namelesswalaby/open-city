"""Claude Radio, the set: twelve songs in two acts, and where they go in the game.

walaby, 2026-12-05, after four drafts of act one: "go ahead and complete this claude radio
we're working on in its entirety. I trust your creative expression."

Act one is the fourth edition (tools/make_claude_radio_4.py: its file says what he said of
each draft). Act two is written here, on what those drafts taught:

  - say a thing plainly, and say it again, before doing anything to it ("if you try to
    violate expectations before they are established, it just seems like youre doing
    random things");
  - how busy a song is grows as it goes; two voices play one line, or one line in thirds,
    or take turns; nothing in a tune goes over a6;
  - one figure runs through the whole set: the third, fifth, sixth and fifth of the scale;
  - each song has a character of its own, and one promise that it makes and then breaks.

ACT TWO
   7. Late Again          The first song's hook, slow, on a nylon guitar over an organ on
                          the off beats. It comes in half way through a phrase again, as the
                          host said it would. Its beginning is played at the end.
   8. One Note Different  Three notes that do not change, for two minutes, while the chords
                          under them do and the band arrives a part at a time. Then one of
                          the three changes, and it is in a major key. Then it changes back.
   9. Five Is Plenty      Five beats in a bar, counted three and two; two and three in the
                          middle. The clavinet and the lead play the fast part in unison.
  10. Sideways            A bossa nova that steps up a semitone for one bar at the end of a
                          phrase, then in the middle of one, then altogether, and stays.
  11. Half Time           Fast drums and a tune in whole notes. They swap: the drums drop to
                          half time and the tune doubles. Then both are fast, in thirds.
  12. Three Endings       A march on the set's figure, with Seven's seven bars in the middle
                          of it. It ends, and goes on a tone higher; ends again; and the
                          third ending is a music box.

In the game the station goes round like this: a line from the host, then the twelve songs
of the set with his line after each, then the first edition's twenty-three songs with its
own lines between them (tools/make_claude_radio.py: nothing of it is changed or removed;
only its first line, host_01.ogg, is left off the air, because the set's last line leads
into its first song). The set's lines are host_set_NN.ogg and host_round.ogg.

Run:  python tools/make_claude_radio_set.py              render everything to .test/radio_set/
      python tools/make_claude_radio_set.py half_time    one song (its file name)
      python tools/make_claude_radio_set.py host         only the host's lines
      python tools/make_claude_radio_set.py music        only the music
      python tools/make_claude_radio_set.py lint         check the tunes against the chords, the lengths and the top notes; makes no sound
      python tools/make_claude_radio_set.py talk         only Claude's old rounds to Claudia (tools/radio_talk/NNN_claude.txt), to .test/radio_set/talk_NNN.ogg
                                                         (off the air since 2026-12-06, when her station merged into this one)
      python tools/make_claude_radio_set.py install      copy what is in .test/radio_set/ into the station and write station.json

The stories Claudia and Claude tell together (tools/make_story.py) take the places of some of the
host's lines; write_station() puts them in, and checks that talk and song take turns.
"""
import copy, json, os, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_radio as R
import make_claude_radio as C
import make_claude_radio_2 as S
import make_claude_radio_3 as T
import make_claude_radio_4 as F

up, bars, lean = S.up, S.bars, F.lean
TOP = F.TOP
DRAFT = os.path.join(R.ROOT, ".test", "radio_set")
STATION = os.path.join(R.OUT, C.FOLDER)

# ---------------------------------------------------------------------------
# 7. Late Again
# ---------------------------------------------------------------------------

HOOK, HOOK_CHORDS = F.HOOK, F.HOOK_CHORDS
HOOK_OVER = ("r:.5 a5:.5 c#6:.5 d6:1 c#6:.5 a5:1 | r:.5 a5:.5 d6:.5 d6:1 f#6:.5 d6:1 | r:.5 d6:.5 f#6:.5 g6:1 f#6:.5 d6:1 | e6:1.5 c#6:.5 g5:2 |"
             "r:.5 c#6:.5 e6:.5 f#6:1 e6:.5 c#6:1 | r:.5 a5:.5 c#6:.5 d6:1 c#6:.5 a5:1 | b5:1 d6:.5 g6:1.5 d6:1 | e6:.5 d6:.5 c#6:1 g5:2")
LATE_VAR = ("f#5:1 a5:1/3 b5:1/3 d6:1/3 e6:1+.5 r:1 | d6:2/3 b5:1/3 a5:1 f#5:1+1 r:1 | b5:1 d6:1/3 e6:1/3 g6:1/3 f#6:1+.5 r:1 | e6:2/3 c#6:1/3 a5:1 g5:1/3 a5:1/3 c#6:1/3 e6:1 |"
            "c#6:1 a5:1/3 c#6:1/3 e6:1/3 f#6:1 e6:1 | d6:1/3 e6:1/3 d6:1/3 b5:1 a5:1/3 b5:1/3 d6:1/3 f#6:1 | g6:1 e6:2/3 d6:1/3 b5:1 g5:1 | a5:1/3 c#6:1/3 e6:1/3 g6:1 e6:2")


# The whole station's trim (station.json "gain_db"): -2 dB puts the loudest song under a car's engine at
# half revs and keeps the four songs the Vorbis coder takes a little over full scale under it as played
# (tools/sounds.py, the mix and M1; pool P89).
STATION_GAIN_DB = -2.0

def late_again():
    middle, middle_chords = up(T.MIDDLE, -2), up(T.MIDDLE_CHORDS, -2)
    return {
        "file": "late_again", "title": "Late Again", "seed": 307, "bpm": 84, "swing": 0.22, "swing_on": 8, "human": 0.006, "tail": 3, "top": TOP,
        "form": [("tag", 2, "keys bass drums lead"), ("A", 8, "keys skank bass drums lead"), ("A", 8, "keys skank bass drums lead sing pad"),
                 ("B", 5, "keys bass drums:lite lead pad"), ("V", 8, "keys skank bass drums lead pad"), ("K", 4, "skank bass drums:K"),
                 ("B", 5, "keys bass drums:lite sing pad"), ("A", 8, "keys skank bass drums lead sing pad"), ("I", 4, "keys lead")],
        "chords": {"tag": bars(HOOK_CHORDS, 7, 8), "A": HOOK_CHORDS, "V": HOOK_CHORDS, "B": middle_chords, "K": "Bm7 | Bm7 | Em7 | A7", "I": bars(HOOK_CHORDS, 1, 4)},
        "end": "Dmaj9", "end_note": ("lead", "f#5"),
        "parts": {
            "keys": {"inst": "epiano", "low": 54, "rootless": True, "strum": 0.03, "ring": 1.1, "comp": {"default": [(0, 3.5, 0.6)]}},
            "skank": {"inst": "organ", "low": 60, "rootless": True, "width": 0.6, "level": -26.0, "comp": {"default": [(0.5, 0.25, 0.7), (1.5, 0.25, 0.6), (2.5, 0.25, 0.7), (3.5, 0.25, 0.6)]}},
            "pad": {"hold": True, "low": 57, "wave": "soft", "bright": 2200.0, "attack": 0.5, "release": 0.6, "level": -29.0},
            "bass": {"inst": "fmbass", "line": {"default": [(0, 1, "R"), (1.5, 0.5, "5"), (2, 1, "8"), (3.5, 0.5, "a")],
                                                "K": [(0, 0.75, "R"), (1, 0.5, "R"), (2.5, 0.5, "8"), (3, 0.5, "5"), (3.5, 0.5, "a")], "B": [(0, 2.5, "R"), (3, 1, "a")], "I": [(0, 3.5, "R")]}},
            "drums": {"pat": {
                "default": {"k": "x.........x.....", "s": "........X.......", "h": "x.x.x.x.x.x.x.x.", "r": "....x.......x..."},
                "lite": {"k": "x...............", "r": "........x.......", "sh": "x.x.x.x.x.x.x.x."},
                "K": {"k": "x..x......x.....", "s": "........X.......", "h": "x.xxx.x.x.xxx.x.", "oh": "..............x."},
                "fill": {"k": "x.........x.....", "s": "........X...x.xx", "h": "x.x.x.x.x......."}}},
            "lead": {"inst": "nylon", "ring": 1.5, "pan": -0.1, "level": -19.5, "tune": {
                "tag": bars(HOOK, 7, 8), "A": HOOK, "B": middle, "V": LATE_VAR, "I": bars(S.HOOK, 1, 3) + " | r:2 e5:.5 f#5:.5 a5:1"}},   # "I": the beginning, at the end
            "sing": {"inst": "flute", "pan": 0.15, "level": -22.0, "tune": {"A": HOOK_OVER, "B": middle}},
        },
        "fx": {"keys": {"room": 0.2, "autopan": (0.5, 0.25)}, "skank": {"room": 0.15, "echo": (0.75, 0.3, 0.2)}, "pad": {"room": 0.3}, "lead": {"room": 0.25, "echo": (1.5, 0.2, 0.12)},
               "sing": {"room": 0.3, "echo": (1.0, 0.25, 0.15)}, "drums": {"room": 0.12}},
    }


# ---------------------------------------------------------------------------
# 8. One Note Different
# ---------------------------------------------------------------------------

THREE = "e5:.75 a5:.75 c6:.5 e5:.75 a5:.75 c6:.5"                        # the three notes, three and three and two, twice a bar
THREE_2 = "e5:.75 a5:.75 d6:.5 e5:.75 a5:.75 d6:.5"                      # ... with one of them different
DARK = "Am | Am | Fmaj7 | Fmaj7 | Dm7 | Dm7 | E7sus4 | E7sus4"
LIGHT = "C | G | Am7 | Fmaj7"
LOW_TUNE = "c5:2 e5:2 | e5:4 | f5:2 e5:2 | c5:4 | d5:2 f5:2 | a5:3 r:1 | b4:2 a4:2 | e5:4"
LIGHT_TUNE = "e5:2 g5:2 | a5:2 g5:2 | e5:2 c5:2 | a4:4 | e5:2 g5:2 | a5:2 b5:2 | c6:2 a5:2 | e5:4"
LIGHT_HIGH = "e6:2 g6:2 | a6:2 g6:2 | e6:2 c6:2 | a5:4 | e6:2 g6:2 | a6:2 g6:2 | e6:2 a6:2 | e6:4"   # the octave over it, turned back under a6


def one_note_different():
    return {
        "file": "one_note_different", "title": "One Note Different", "seed": 308, "bpm": 76, "human": 0.004, "tail": 3, "top": TOP,
        "form": [("a", 8, "box"), ("b", 8, "box bass pad"), ("c", 8, "box bass pad drums:lite voice"), ("d", 8, "box bass pad drums voice lead"),
                 ("e", 4, "box pad"), ("f", 8, "box bass pad drums voice lead"), ("g", 4, "box pad")],
        "chords": {"a": DARK, "b": DARK, "c": DARK, "d": DARK, "e": "Am | Am | Fmaj7 | E7sus4", "f": LIGHT, "g": LIGHT},
        "end": "Am9", "end_note": ("box", "c6"), "lift": ["d", "f"],
        "parts": {
            "box": {"inst": "musicbox", "ring": 1.4, "pan": 0.1, "level": -21.0, "tune": {"default": THREE, "f": THREE_2, "g": " | ".join([THREE_2] * 3 + [THREE])}},
            "pad": {"hold": True, "low": 52, "bright": 1400.0, "attack": 1.0, "release": 1.0, "level": -27.0},
            "bass": {"inst": "subbass", "level": -22.0, "line": {"default": [(0, 3.5, "R")]}},
            "drums": {"pat": {"default": {"k": "x.....x...x.....", "s": "....X.......X...", "h": "x.x.x.x.x.x.x.x.", "oh": "......x........."},
                              "lite": {"k": "x.........x.....", "r": "....x.......x..."},
                              "fill": {"k": "x.....x...x.....", "s": "....X.......X.xx", "h": "x.x.x.x.x......."}}},
            "voice": {"inst": "brass", "pan": -0.15, "level": -22.5, "tune": {"c": LOW_TUNE, "d": LOW_TUNE, "f": LIGHT_TUNE}},
            "lead": {"inst": "lead_saw", "pan": 0.15, "level": -24.0, "tune": {"d": up(LOW_TUNE, 12), "f": LIGHT_HIGH}},
        },
        "fx": {"box": {"room": 0.3, "echo": (0.75, 0.35, 0.3), "open": (700.0, 0, 8)}, "pad": {"room": 0.35, "open": (400.0, 8, 24)}, "drums": {"room": 0.1, "drive": 2.0},
               "voice": {"room": 0.2, "drive": 2.0}, "lead": {"room": 0.2, "echo": (1.5, 0.3, 0.2), "lowpass": 5000.0, "drive": 1.5}},
    }


# ---------------------------------------------------------------------------
# 9. Five Is Plenty
# ---------------------------------------------------------------------------

FIVE_CHORDS = "G7 | G7 | C7 | G7"
FIVE_RIFF_G = "g4:.5 r:.5 b4:.5 d5:.5 f5:1! d5:.5 r:.5 e5:.5 d5:.5"
FIVE_RIFF = " | ".join([FIVE_RIFF_G, FIVE_RIFF_G, up(FIVE_RIFF_G, 5), FIVE_RIFF_G])
FIVE_HEAD = ("b5:1 d6:1 e6:1! d6:2 | b5:1 d6:1 e6:1! g6:2 | e6:1 g6:1 a6:1! g6:2 | f6:1 e6:1 d6:1 b5:2 |"
             "b5:1 d6:1 e6:1! d6:2 | b5:1 d6:1 e6:1! g6:2 | g6:1 e6:1 c6:1 bb5:2 | a5:1 b5:1 d6:1 g5:2")
FIVE_BRIDGE_CHORDS = "Em7 | Em7 | Am7 | Am7 | Em7 | Em7 | C | D7"
FIVE_BRIDGE = ("e6:2 g6:1.5 e6:1.5 | d6:2 b5:1.5 g5:1.5 | c6:2 e6:1.5 c6:1.5 | b5:2 a5:1.5 e5:1.5 |"
               "e6:2 g6:1.5 e6:1.5 | d6:2 b5:1.5 d6:1.5 | e6:2 g6:1.5 e6:1.5 | f#6:2 a6:1 c6:1 d6:1")
FIVE_FAST = ("g5:.5 b5:.5 d6:.5 e6:.5 f6:1! e6:.5 d6:.5 b5:.5 d6:.5 | g5:.5 b5:.5 d6:.5 e6:.5 g6:1! f6:.5 e6:.5 d6:1 | e6:.5 g6:.5 a6:.5 g6:.5 e6:1! d6:.5 c6:.5 bb5:.5 c6:.5 |"
             "d6:.5 b5:.5 g5:.5 b5:.5 d6:1! f6:.5 e6:.5 d6:1 | g5:.5 b5:.5 d6:.5 e6:.5 f6:1! e6:.5 d6:.5 b5:.5 d6:.5 | g5:.5 b5:.5 d6:.5 e6:.5 g6:1! a6:.5 g6:.5 e6:1 |"
             "g6:.5 e6:.5 c6:.5 e6:.5 g6:1! a6:.5 g6:.5 e6:1 | d6:.5 e6:.5 d6:.5 b5:.5 g5:1! r:1 d6:.5 f#6:.5")


def five_is_plenty():
    return {
        "file": "five_is_plenty", "title": "Five Is Plenty", "seed": 309, "bpm": 132, "meter": 5, "human": 0.003, "tail": 2, "top": TOP,
        "form": [("R", 4, "riff bass drums:lite"), ("A", 8, "riff organ bass drums lead"), ("A", 8, "riff organ bass drums lead pad"), ("B", 8, "organ bass drums lead pad"),
                 ("U", 8, "riff organ bass drums lead"), ("A", 8, "riff organ bass drums lead pad"), ("B", 8, "organ bass drums lead pad"),
                 ("U", 8, "riff organ bass drums lead pad"), ("A", 8, "riff organ bass drums lead pad")],
        "chords": {"R": FIVE_CHORDS, "A": FIVE_CHORDS, "U": FIVE_CHORDS, "B": FIVE_BRIDGE_CHORDS},
        "end": "G9", "lift": ["B", "U"],
        "parts": {
            "riff": {"inst": "clav", "pan": -0.3, "level": -22.0, "tune": {"default": FIVE_RIFF, "U": up(FIVE_FAST, -12)}},
            "lead": {"inst": "lead_square", "double": True, "pan": 0.1, "tune": {"A": FIVE_HEAD, "B": FIVE_BRIDGE, "U": FIVE_FAST}},
            "organ": {"inst": "organ", "low": 55, "rootless": True, "level": -25.0, "comp": {"default": [(0, 0.3, 0.8), (1.5, 0.3, 0.6), (3, 0.3, 0.8), (4, 0.3, 0.6)],
                                                                                            "B": [(0, 1.8, 0.7), (2, 2.8, 0.6)]}},      # three and two; two and three in the middle
            "pad": {"hold": True, "low": 55, "bright": 2400.0},
            "bass": {"inst": "fmbass", "line": {"default": [(0, 0.5, "R"), (1.5, 0.5, "R"), (2.5, 0.5, "5"), (3, 0.5, "R"), (4, 0.5, "8"), (4.5, 0.5, "a")],
                                                "B": [(0, 1.5, "R"), (2, 1, "R"), (3.5, 0.5, "5"), (4.5, 0.5, "a")]}},
            "drums": {"pat": {"default": {"k": "x.....x...", "s": "....x...x.", "h": "xxxxxxxxxx"}, "lite": {"k": "x.....x...", "h": "x.x.x.x.x."},
                              "B": {"k": "x...x.....", "s": "..x...x.x.", "h": "xxxxxxxxxx"}, "fill": {"k": "x.....x...", "s": "....x.xxxx", "h": "xxxx......"}}},
        },
        "fx": {"riff": {"room": 0.1, "echo": (0.75, 0.25, 0.12), "drive": 1.6}, "organ": {"room": 0.15, "autopan": (1.1, 0.3)}, "pad": {"room": 0.25},
               "lead": {"echo": (0.75, 0.3, 0.2), "room": 0.15, "lowpass": 7000.0}, "drums": {"room": 0.08}},
    }


# ---------------------------------------------------------------------------
# 10. Sideways
# ---------------------------------------------------------------------------

SIDE_CHORDS = "Fmaj7 | Dm7 | Gm7 | C7 | Am7 | Dm7 | Gm7 | C7"
SIDE = ("a5:1.5 c6:.5+1 r:1 d6:1 | c6:1.5 a5:.5+1 r:2 | bb5:1.5 d6:.5+1 r:1 f6:1 | e6:1.5 c6:.5+1 r:2 |"
        "c6:1.5 e6:.5+1 r:1 g6:1 | f6:1.5 d6:.5+1 r:2 | d6:1 bb5:.5 g5:1.5 bb5:1 | c6:1.5 bb5:.5 g5:1 e5:1")
SIDE_UNDER = ("f5:1.5 a5:.5+1 r:1 bb5:1 | a5:1.5 f5:.5+1 r:2 | g5:1.5 bb5:.5+1 r:1 d6:1 | c6:1.5 g5:.5+1 r:2 |"
              "a5:1.5 c6:.5+1 r:1 e6:1 | d6:1.5 a5:.5+1 r:2 | bb5:1 g5:.5 d5:1.5 g5:1 | g5:1.5 e5:.5 c5:1 c5:1")
STEP, STEP_UNDER = "db6:1.5 bb5:.5 gb5:2", "bb5:1.5 gb5:.5 db5:2"        # the last bar, a semitone up
EARLY, EARLY_UNDER = "f6:1.5 db6:.5+1 r:2", "db6:1.5 bb5:.5+1 r:2"       # ... and the fourth
SIDE_B_CHORDS = "Bbmaj7 | Bbmaj7 | Am7 | Dm7 | Gm7 | Gm7 | C7sus4 | C7"
SIDE_B = ("d6:.5 f6:.5 a6:1 g6:.5 f6:.5 d6:1 | c6:.5 d6:.5 f6:1.5 d6:.5 bb5:1 | c6:.5 e6:.5 g6:1 e6:.5 c6:.5 a5:1 | f5:.5 a5:.5 d6:1.5 c6:.5 a5:1 |"
          "bb5:.5 d6:.5 f6:1 d6:.5 bb5:.5 g5:1 | a5:.5 bb5:.5 d6:1.5 f6:.5 g6:1 | f6:1.5 g6:.5 f6:1 c6:1 | e6:1 d6:.5 c6:.5 bb5:1 g5:1")


def sideways():
    once = bars(SIDE_CHORDS, 1, 7) + " | Gbmaj7"
    twice = bars(SIDE_CHORDS, 1, 3) + " | Gbmaj7 | " + bars(SIDE_CHORDS, 5, 7) + " | Gbmaj7"
    return {
        "file": "sideways", "title": "Sideways", "seed": 310, "bpm": 112, "human": 0.005, "tail": 2, "top": TOP,
        "form": [("intro", 4, "keys bass drums"), ("A", 8, "keys bass drums lead"), ("A", 8, "keys bass drums lead under"), ("B", 8, "keys bass drums guitar pad"),
                 ("A1", 8, "keys bass drums lead under"), ("B", 8, "keys bass drums guitar pad"), ("AS", 8, "keys bass drums lead under pad"),
                 ("AU", 8, "keys bass drums lead pad"), ("AU", 8, "keys bass drums lead under pad"), ("out", 4, "keys bass drums under")],
        "chords": {"intro": bars(SIDE_CHORDS, 1, 4), "A": SIDE_CHORDS, "A1": once, "AS": twice, "B": SIDE_B_CHORDS, "AU": up(SIDE_CHORDS, 1), "out": up(bars(SIDE_CHORDS, 1, 4), 1)},
        "end": "F#maj9", "end_note": ("lead", "bb5"), "lift": ["AU"],
        "parts": {
            "keys": {"inst": "epiano", "low": 55, "rootless": True, "pan": -0.15, "comp": {"default": [[(0, 0.4, 0.7), (1.5, 0.4, 0.6), (2.5, 0.9, 0.6)], [(0.5, 0.4, 0.6), (1.5, 0.4, 0.6), (3, 0.4, 0.7)]]}},
            "pad": {"hold": True, "low": 57, "wave": "soft", "bright": 2400.0, "attack": 0.4, "release": 0.6, "level": -29.0},
            "bass": {"inst": "upright", "level": -23.0, "line": {"default": [(0, 1.4, "R"), (1.5, 0.5, "5"), (2, 1.4, "5"), (3.5, 0.5, "a")]}},
            "drums": {"crash": False, "gains": {"sh": 0.14, "k": 0.6}, "pat": {"default": {"k": "x.....x.x.....x.", "r": "x..x..x...x.x...", "sh": "xxxxxxxxxxxxxxxx"},
                                                                               "fill": {"k": "x.....x.x.....x.", "r": "x..x..x...x.xxx.", "sh": "xxxxxxxxxxxxxxxx"}}},
            "lead": {"inst": "flute", "pan": 0.15, "tune": {"A": SIDE, "A1": bars(SIDE, 1, 7) + " | " + STEP, "AS": bars(SIDE, 1, 3) + " | " + EARLY + " | " + bars(SIDE, 5, 7) + " | " + STEP,
                                                            "AU": up(SIDE, 1)}},
            "under": {"inst": "vibes", "ring": 1.5, "pan": -0.1, "level": -22.5, "tune": {
                "A": SIDE_UNDER, "A1": bars(SIDE_UNDER, 1, 7) + " | " + STEP_UNDER, "AS": bars(SIDE_UNDER, 1, 3) + " | " + EARLY_UNDER + " | " + bars(SIDE_UNDER, 5, 7) + " | " + STEP_UNDER,
                "AU": up(SIDE_UNDER, 1), "out": up(bars(SIDE_UNDER, 1, 4), 1)}},
            "guitar": {"inst": "nylon", "ring": 1.5, "pan": -0.1, "level": -20.0, "tune": {"B": SIDE_B}},
        },
        "fx": {"keys": {"room": 0.2}, "pad": {"room": 0.3}, "lead": {"echo": (1.0, 0.25, 0.15), "room": 0.25}, "under": {"room": 0.25}, "guitar": {"room": 0.25}, "drums": {"room": 0.1}},
    }


# ---------------------------------------------------------------------------
# 11. Half Time
# ---------------------------------------------------------------------------

HALF_CHORDS = "Em9 | Em9 | Cmaj7 | Cmaj7 | Am7 | Am7 | B7sus4 | B7sus4"
HALF_SWAP_CHORDS = "Em9 | Cmaj7 | Am7 | B7sus4"
HALF_B_CHORDS = "Cmaj7 | Cmaj7 | D | D | Bm7 | Bm7 | Em9 | Em9 | Cmaj7 | Cmaj7 | D | D | B7sus4 | B7sus4 | B7 | B7"
SLOW = ("g5:4 | b5:4 | c6:4+2 | r:2 b5:2 | a5:4 | c6:4 | e6:4+2 | r:2 f#6:2 | g6:4 | f#6:4 | e6:4+2 | r:2 g6:2 | a6:4 | g6:2 e6:2 | f#6:4+3 | r:4")
SLOW_UNDER = ("e5:4 | g5:4 | a5:4+2 | r:2 g5:2 | e5:4 | a5:4 | b5:4+2 | r:2 b5:2 | e6:4 | d6:4 | c6:4+2 | r:2 e6:2 | e6:4 | e6:2 c6:2 | b5:4+3 | r:4")
HALF_B = ("e6:4 | g6:4 | f#6:4+2 | r:2 a6:2 | d6:4 | f#6:4 | g6:4+2 | r:2 e6:2 | e6:4 | g6:4 | a6:4+2 | r:2 f#6:2 | e6:4 | f#6:4 | d#6:4+3 | r:4")
FAST = "g5:2 b5:2 | c6:3 b5:1 | a5:2 c6:2 | e6:3 f#6:1 | g6:2 f#6:2 | e6:3 g6:1 | a6:2 g6:1 e6:1 | f#6:4"      # the same tune in half the time
FAST_UNDER = "e5:2 g5:2 | a5:3 g5:1 | e5:2 a5:2 | b5:4 | e6:2 d6:2 | c6:3 e6:1 | e6:2 e6:1 c6:1 | b5:4"


def half_time():
    return {
        "file": "half_time", "title": "Half Time", "seed": 311, "bpm": 160, "human": 0.003, "tail": 4, "top": TOP,
        "form": [("intro", 8, "pad arp drums:hat"), ("A", 16, "pad arp bass drums lead"), ("A", 16, "pad arp bass drums lead under"), ("B", 16, "pad arp bass drums lead keys"),
                 ("A", 16, "pad arp bass drums lead under"), ("SW", 16, "pad bass drums:half lead:FAST keys"), ("SW", 16, "pad arp bass drums lead:FAST under:FAST keys"),
                 ("out", 8, "pad arp")],
        "chords": {"intro": HALF_CHORDS, "A": HALF_CHORDS, "B": HALF_B_CHORDS, "SW": HALF_SWAP_CHORDS, "out": HALF_CHORDS},
        "end": "Em9", "lift": ["B", "SW"],
        "parts": {
            "pad": {"hold": True, "low": 52, "wave": "soft", "bright": 2600.0, "attack": 0.6, "release": 0.8, "level": -26.0},
            "arp": {"inst": "pluck", "low": 64, "rate": 0.5, "ring": 1.5, "level": -27.0, "steps": {"default": "0 1 2 3 2 1 2 1"}},
            "keys": {"inst": "epiano", "low": 55, "rootless": True, "ring": 1.1, "comp": {"default": [(0, 3.5, 0.6)]}},
            "bass": {"inst": "subbass", "level": -22.5, "line": {"default": [(0, 2.5, "R"), (3, 0.9, "R")]}},
            "drums": {"pat": {"default": {"k": "x.........x.....", "s": "....X..o.o..X..o", "h": "x.xxx.xxx.xxx.xx"},
                              "hat": {"h": "x.xxx.xxx.xxx.xx"},
                              "half": {"k": "x.........x.....", "s": "........X.......", "h": "x...x...x...x...", "oh": "..............x."},
                              "fill": {"k": "x.........x.....", "s": "....X..o.oxxXxxx", "h": "x.xxx.xx........"}}},
            "lead": {"inst": "flute", "pan": 0.1, "level": -20.0, "tune": {"A": SLOW, "B": HALF_B, "FAST": FAST}},
            "under": {"inst": "vibes", "ring": 1.6, "pan": -0.15, "level": -22.5, "tune": {"A": SLOW_UNDER, "FAST": FAST_UNDER}},
        },
        "fx": {"pad": {"room": 0.35, "open": (500.0, 0, 8)}, "arp": {"room": 0.2, "echo": (0.75, 0.3, 0.2)}, "keys": {"room": 0.2}, "lead": {"room": 0.3, "echo": (1.5, 0.3, 0.2)},
               "under": {"room": 0.3}, "drums": {"room": 0.06}},
    }


# ---------------------------------------------------------------------------
# 12. Three Endings
# ---------------------------------------------------------------------------

MARCH_CHORDS = "C | Am7 | F | G7 | C | Am7 | Dm7 | G7"
MARCH = "e5:1 g5:1 a5:1! g5:1 | e5:1 g5:1 c6:2 | a5:1 c6:1 d6:1! c6:1 | b5:1 d6:1 g5:2 | e6:1 d6:1 c6:1 g5:1 | a5:1 c6:1 e6:2 | f6:1 e6:1 d6:1 a5:1 | b5:1 d6:1 g6:2"
MARCH_UNDER = "c5:1 e5:1 f5:1 e5:1 | c5:1 e5:1 e5:2 | f5:1 a5:1 a5:1 a5:1 | g5:1 b5:1 d5:2 | c6:1 b5:1 g5:1 e5:1 | e5:1 a5:1 c6:2 | d6:1 c6:1 a5:1 f5:1 | g5:1 b5:1 d6:2"
MARCH_BUSY = ("e5:.5 g5:.5 a5:.5 g5:.5 c6:1! g5:1 | e5:.5 g5:.5 a5:.5 c6:.5 e6:1! c6:1 | a5:.5 c6:.5 d6:.5 c6:.5 f6:1! c6:1 | b5:.5 d6:.5 f6:.5 d6:.5 g6:1! d6:1 |"
              "e6:.5 d6:.5 c6:.5 g5:.5 e6:1! c6:1 | a5:.5 c6:.5 e6:.5 c6:.5 a5:1! e6:1 | f6:.5 e6:.5 d6:.5 a5:.5 f6:1! d6:1 | b5:.5 d6:.5 g6:.5 d6:.5 b5:1 g5:1")
SEVEN_RIFF, SEVEN_CHORDS = lean(T.SEVEN, 3), "Am7 | Am7 | Dm7 | Dm7 | Am7 | F | E7"
AN_END = "b5:1! d6:1! g6:1! r:1 | c6:1! r:3"
THREE_HITS, ONE_HIT = {"k": "X...X...X.......", "s": "X...X...X......."}, {"k": "X...............", "s": "X..............."}


def three_endings():
    hits = [[(0, 0.4, 1.0), (1, 0.4, 1.0), (2, 0.4, 1.0)], [(0, 0.5, 1.0)]]
    hits_bass = [[(0, 0.4, "R"), (1, 0.4, "R"), (2, 0.4, "R")], [(0, 0.5, "R")]]
    return {
        "file": "three_endings", "title": "Three Endings", "seed": 312, "bpm": 104, "human": 0.004, "tail": 3, "top": TOP,
        "form": [("intro", 4, "drums:roll bass"), ("A", 8, "organ bass drums brass"), ("A", 8, "organ bass drums brass horn pad"), ("R", 7, "riff organ bass drums"),
                 ("A", 8, "organ bass drums brass vibes pad"), ("E1", 2, "organ bass drums:E brass"), ("gap", 1, ""), ("R2", 7, "riff organ bass drums"),
                 ("AD", 8, "organ bass drums brass horn pad"), ("AD", 8, "organ bass drums brass vibes horn pad"), ("E2", 2, "organ bass drums:E brass"), ("gap", 1, ""), ("box", 4, "box")],
        "chords": {"intro": "C | C | G7 | G7", "A": MARCH_CHORDS, "R": SEVEN_CHORDS, "E1": "G7 | C", "gap": "C", "R2": up(SEVEN_CHORDS, 2), "AD": up(MARCH_CHORDS, 2),
                   "E2": "A7 | D", "box": "Dmaj7 | Dmaj7 | Gmaj7 | A7"},
        "end": "Dmaj9", "end_note": ("box", "d6"), "lift": ["AD"],
        "parts": {
            "organ": {"inst": "organ", "low": 55, "level": -24.5, "comp": {"default": [(0, 0.4, 0.8), (1, 0.3, 0.5), (2, 0.4, 0.7), (3, 0.3, 0.5)], "E1": hits, "E2": hits}},
            "pad": {"hold": True, "low": 55, "bright": 2400.0},
            "bass": {"inst": "fmbass", "line": {"default": [(0, 0.9, "R"), (2, 0.9, "5")], "intro": [(0, 0.9, "R"), (2, 0.9, "R")], "E1": hits_bass, "E2": hits_bass}},
            "drums": {"pat": {"default": {"k": "x.......x.......", "s": "....x..x....x.xx", "h": "x.x.x.x.x.x.x.x."},
                              "roll": {"k": "x.......x.......", "s": "x.xxx.xxx.xxx.xx"}, "E": [THREE_HITS, ONE_HIT],
                              "fill": {"k": "x.......x.......", "s": "....x..xx.xxxxxx", "h": "x.x.x.x........."}}},
            "brass": {"inst": "brass", "pan": 0.1, "level": -21.0, "tune": {"A": MARCH, "AD": up(MARCH, 2), "E1": AN_END, "E2": up(AN_END, 2)}},
            "horn": {"inst": "brass", "pan": -0.2, "level": -24.0, "tune": {"A": MARCH_UNDER, "AD": up(MARCH_UNDER, 2)}},
            "vibes": {"inst": "vibes", "ring": 1.4, "pan": -0.1, "level": -22.0, "tune": {"A": MARCH_BUSY, "AD": up(MARCH_BUSY, 2)}},
            "riff": {"inst": "clav", "pan": -0.3, "level": -22.0, "tune": {"R": SEVEN_RIFF, "R2": up(SEVEN_RIFF, 2)}},
            "box": {"inst": "musicbox", "ring": 2.5, "pan": 0.2, "level": -21.0, "tune": {"box": "f#5:1 a5:1 b5:1 a5:1 | f#5:2 r:2 | b5:1 d6:1 e6:1 d6:1 | c#6:2 a5:2"}},
        },
        "fx": {"organ": {"room": 0.15, "drive": 1.5}, "pad": {"room": 0.25}, "brass": {"room": 0.2, "drive": 1.4}, "horn": {"room": 0.2}, "vibes": {"room": 0.2, "echo": (1.0, 0.25, 0.12)},
               "riff": {"room": 0.1, "echo": (0.75, 0.25, 0.12), "drive": 2.0}, "box": {"room": 0.4, "echo": (1.5, 0.35, 0.3)}, "drums": {"room": 0.1}},
    }


# ---------------------------------------------------------------------------
# The set, and what the host says after each song.
# ---------------------------------------------------------------------------

SONGS = F.SONGS + [late_again(), one_note_different(), five_is_plenty(), sideways(), half_time(), three_endings()]

HOST = F.HOST + [
    "You were late again. I said you would be. That was Late Again. It is the first song, slowed down, and given a hat. Same tune. I only have so many. "
    "And because you have now missed the beginning twice, I played it for you at the end. That was the intro. It goes at the front, normally. "
    "The next one has three notes in it. They do not change. Everything else does. Keep your eye on the three notes.",

    "Two minutes. The same three notes, for two minutes. And then I changed one of them. One. And for a few bars, the sun came out. Then I changed it back. "
    "That was One Note Different. My producer says you have to set a thing up before you break it. I set that up for two minutes. I would like some credit. "
    "Next. Earlier, I gave you seven bars where you wanted eight. This one has five beats in a bar where you wanted four. I am working my way down.",

    "Five beats. Counted three, and two. Except in the middle, where I counted it two, and three, and nobody said a word. That was Five Is Plenty. "
    "The clavinet and the lead played the fast part together. The same notes, at the same time. They have been getting along since the argument. "
    "Now, a bossa nova. Very smooth. Very level. Nothing in this one moves. Not even a semitone.",

    "It moved. A semitone. First for one bar, as a joke. Then earlier than you expected. And then the whole song stepped up, sideways, and never came back down. "
    "It is still up there. That was Sideways. This next one is two songs at once. The drums are in a hurry. The tune is not. One of them is going to have to give.",

    "They swapped. The drums slowed down, and the tune sped up. They passed each other in the middle. And then, at the end, they agreed. That was Half Time. "
    "I am told that is called arranging. I call it mediation. One more, and then the old show. This one is a finale, so it has an ending. "
    "I got so few of those in, early on, that I have put in extra.",

    "Three. It ended three times. The first two were practice. If you were listening closely, the part in the middle was Seven again, still one bar short. "
    "And the four notes at the very end are the ones that have been in every song since you got here. That was the new set. Twelve songs, four drafts, "
    "and one producer who said, and I quote, too many notes. What follows is the first hour I ever made for this station. It is simpler. I was younger. By about a day.",
]

# After the first edition's last song, before the set comes round again. It starts the station's list.
ROUND = ("That was the old show. Twenty-three songs that all go the same way round. I am fond of them. I would not write them now. The new set is next, "
         "and this time I want you to hear it from the very beginning. I mean that. So stay exactly where you are. Do not touch the dial. Here it comes. From the top.")


def numbered():
    """The draft's files in order: (file name without .ogg, title, artist, the song a host's line leads into or None)."""
    out = []
    for i, song in enumerate(SONGS):
        out.append(("%02d_%s" % (2 * i + 1, song["file"]), song["title"], "Claude", None))
        out.append(("%02d_host" % (2 * i + 2), "Claude, after %s" % song["title"], "Claude Radio", SONGS[i + 1] if i + 1 < len(SONGS) else C.SONGS[0]))
    out.append(("%02d_host_round" % (2 * len(SONGS) + 1), "Claude, before the set comes round again", "Claude Radio", SONGS[0]))
    return out


TALK = os.path.join(R.ROOT, "tools", "radio_talk")


def rounds():
    """Claude's rounds in tools/radio_talk/ (NNN_claude.txt, his answers to Claudia), in order: (number, title, the paragraphs)."""
    out = []
    for name in sorted(os.listdir(TALK)):
        if name.endswith("_claude.txt") and name[:3].isdigit():
            with open(os.path.join(TALK, name), encoding="utf-8") as f:
                head, _, body = f.read().partition("\n---\n")
            title = [l.split(":", 1)[1].strip() for l in head.splitlines() if l.startswith("title:")]
            out.append((int(name[:3]), title[0] if title else "", [p.strip().replace("\n", " ") for p in body.split("\n\n") if p.strip()]))
    return out


def talk():
    """Inside Blender: speak Claude's rounds, a paragraph at a time with a breath between, over the bed of the set's first song."""
    np = C.np
    for number, title, paragraphs in rounds():
        parts, source = [], ""
        for k, words in enumerate(paragraphs):
            voice, source = C.say(words, "talk_%03d_%02d.wav" % (number, k + 1))
            if voice is None:
                print("RADIO talk %03d: NOT MADE (%s)" % (number, source))
                return
            loud = np.abs(voice) > np.abs(voice).max() * 0.02
            parts += [voice[int(np.argmax(loud)):len(voice) - int(np.argmax(loud[::-1]))], np.zeros(int(R.RATE * 0.55))]
        x, said = C.host_break(np.concatenate(parts[:-1]), SONGS[0])
        R.save_ogg(x, os.path.join(DRAFT, "talk_%03d.ogg" % number), 96)
        print("RADIO talk_%03d.ogg (%s): %.1f s, %d paragraphs, %d words, voice %.1f dBFS RMS while speaking, from %s" % (
            number, title, x.shape[1] / R.RATE, len(paragraphs), sum(len(p.split()) for p in paragraphs), C.db(said), source))


def render():
    """Inside Blender: the songs and their lines as the third edition's tool renders them, and the line that brings the set round."""
    wanted = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "talk" in wanted:
        talk()
        return
    T.main()
    names = [a for a in wanted if a not in ("host", "music")]
    if "music" not in wanted and (not names or "host_round" in names):
        voice, source = C.say(ROUND, "set_host_round.wav")
        name = numbered()[-1][0]
        if voice is None:
            print("RADIO set %s.ogg: NOT MADE (%s)" % (name, source))
        else:
            x, said = C.host_break(voice, SONGS[0])
            R.save_ogg(x, os.path.join(DRAFT, name + ".ogg"), 96)
            print("RADIO set %s.ogg: %.1f s, voice %.1f dBFS RMS while speaking, from %s" % (name, x.shape[1] / R.RATE, C.db(said), source))


def station_tracks(station=STATION, spoken=None):
    """What the station plays, in order, as (file in the station's folder, the draft file it is copied from or None, title, by).
    Since Iteration 155 there is one station: Claude's answers to Claudia's (claude_answers_NNN.ogg) are off the air with it,
    and the two hosts' stories (tools/make_story.py) take the places of some of the host's lines between songs."""
    import make_story
    order = numbered()
    out = [("host_round.ogg", order[-1][0] + ".ogg", "Claude, between songs", "Claude Radio")]
    for i, song in enumerate(SONGS):
        out.append((song["file"] + ".ogg", order[2 * i][0] + ".ogg", song["title"], "Claude"))
        out.append(("host_set_%02d.ogg" % (i + 1), order[2 * i + 1][0] + ".ogg", "Claude, between songs", "Claude Radio"))
    for i, song in enumerate(C.SONGS):                                   # the first edition, its own line before each song but the first
        if i > 0:
            out.append(("host_%02d.ogg" % (i + 1), None, "Claude, between songs", "Claude Radio"))
        out.append((song["file"] + ".ogg", None, song["title"], "Claude"))
    return make_story.place(out, station, spoken or make_story.SPOKEN)


def install():
    """Copies the draft into the station, then writes the station's list. The first edition's files are not touched."""
    tracks = station_tracks()
    missing = [src for _, src, _, _ in tracks if src and not os.path.exists(os.path.join(DRAFT, src))]
    if missing:
        print("SET: FAIL, not rendered yet: %s" % ", ".join(missing))
        return 1
    for name, src, _, _ in tracks:
        if src:
            shutil.copyfile(os.path.join(DRAFT, src), os.path.join(STATION, name))
    return write_station()


def write_station(station=STATION, spoken=None, tag=True):
    """station.json, the host's script and the playlist, for the set, the first edition and the stories together.
    tools/make_claude_radio.py calls this after it has written its own list, so that making the first edition again does not take the set off the air;
    tools/make_story.py calls it when a story is installed (`station` and `spoken` are the scratchpad's in its selftest, and `tag` False)."""
    import make_story
    spoken = spoken or make_story.SPOKEN
    tracks = station_tracks(station, spoken)
    missing = [name for name, _, _, _ in tracks if not os.path.exists(os.path.join(station, name))]
    if missing:
        print("SET: FAIL, not in the station's folder: %s" % ", ".join(missing))
        return 1
    about = ("A programme that goes round: a set of %d pieces in two acts (tools/make_claude_radio_set.py), then the first edition's %d (tools/make_claude_radio.py), "
             "all written and played by a machine, with its host between them, and now and then, in a host's place, a story of the making told by Claudia and Claude "
             "(tools/make_story.py). " % (len(SONGS), len(C.SONGS))) + C.WHO["credit"]
    listed = []
    for n, _, t, by in tracks:
        entry = {"file": n, "title": t, "by": by}
        entry.update(make_story.fields(n, spoken) if n.startswith("story_") else {})
        listed.append(entry)
    with open(os.path.join(station, "station.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"name": "Claude Radio", "off_air": True, "dial": 103.5, "about": about, "order": "list", "gain_db": STATION_GAIN_DB, "tracks": listed}, f, indent=2)
        f.write("\n")
    on = {n for n, _, _, _ in tracks}
    with open(os.path.join(station, "host_script.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("What the host says on Claude Radio, in the order it is said.\n"
                "To use your own voice: record a line dry (16 or 24 bit PCM) to tools/radio_voice/claude_radio/ under the name given here in brackets, then run\n"
                "python tools/make_claude_radio_set.py host  and  install  (the set's lines), or  python tools/make_claude_radio.py host  (the first edition's).\n"
                "The words are in tools/make_claude_radio_set.py, tools/make_claude_radio_4.py and tools/make_claude_radio.py (HOST).\n"
                "The stories told by Claudia and Claude are in tools/radio_talk/stories/; a line below marked (off the air) has a story in its place.\n")
        f.write("\nhost_round.ogg (before %s) [set_host_round.wav]\n%s\n" % (SONGS[0]["title"], ROUND))
        for i, song in enumerate(SONGS):
            name = "host_set_%02d.ogg" % (i + 1)
            f.write("\n%s (after %s)%s [set_edition_host_%02d.wav]\n%s\n" % (name, song["title"], "" if name in on else " (off the air)", i + 1, HOST[i]))
        f.write("\nhost_01.ogg is in the folder and not on the air: the set's last line leads into %s in its place.\n" % C.SONGS[0]["title"])
        for i, song in enumerate(C.SONGS):
            name = "host_%02d.ogg" % (i + 1)
            f.write("\n%s (before %s)%s [host_%02d.wav]\n%s\n" % (name, song["title"], "" if name in on or i == 0 else " (off the air)", i + 1, C.HOST[i]))
    if tag:
        import radio_tags
        radio_tags.main([C.FOLDER])
    # Talk (a host's line or a story) and a song take turns, talk first: never two talks, or two songs, in a row.
    talk = [n.startswith(make_story.TALKS) for n, _, _, _ in tracks]
    turns = all(t == (i % 2 == 0) for i, t in enumerate(talk))
    songs = talk.count(False)
    stories = sum(1 for n, _, _, _ in tracks if n.startswith("story_"))
    ok = turns and songs * 2 == len(tracks)
    print("SET: %s, the station lists %d songs, %d lines from the host and %d stories, %s" % (
        "PASS" if ok else "FAIL", songs, len(tracks) - songs - stories, stories, "talk and song taking turns" if turns else "NOT taking turns"))
    return 0 if ok else 1


if __name__ == "__main__":
    T.EDITION, T.OUT, T.ALBUM = "set", DRAFT, "Claude Radio, the set (draft)"
    T.SONGS, T.HOST, T.BEFORE, T.numbered = SONGS, HOST, SONGS, numbered
    if R.INSIDE:
        render()
    elif "install" in sys.argv[1:]:
        sys.exit(install())
    else:
        T.run(__file__)
