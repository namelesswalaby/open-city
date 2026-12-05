"""Claude Radio, fourth edition: a draft, written to .test/radio_fourth_edition/.

Earlier editions are not touched. This is the third edition's set (tools/make_claude_radio_3.py)
after the owner heard it (2026-12-05). What he said, song by song:

  Already Started   "has far too many notes. the first section could have repeated a bit
                    before it went into the bridge. the solo was pretty good though."
  Paid in Full      "is a whole vibe, its perfect."
  Seven             "has too many notes until 0:52, then its perfect. the highs are a little
                    too high here, hurts the ear a bit."
  No Tricks         "could hav ea less busy melody, and let the leads get progessivley busier
                    as the song goes on. thats how you do good blues, each solo is better
                    than the one before. what would make it really great is if the drums
                    matched up some of those hits later on too, to emphasize the ending."
  Almost            "is still perfect."
  Round Again       "the two voices seem like they are competing ... id like to hear them
                    working together more."

and, of the whole set: "if you try to violate expectations before they are established, it
just seems like youre doing random things." He named six composers to learn from (Grant
Kirkhope, David Wise, Koji Kondo, Trent Reznor, Hiromi Uehara, Nobuo Uematsu). What was
taken from them is how a tune is brought in, not any tune of theirs:

  - a short figure with its own rhythm, said plainly and said again before anything is done
    to it; how busy a song is grows as it goes;
  - each part has one job. Two voices at once play the same line, or the same line in
    thirds, or take turns; never two different busy lines;
  - one small figure runs through the set: the third, fifth, sixth and fifth of the scale.
    Almost's tune and the first hook already began with it; Seven's slow line is now made of it.

Then he said to go on with what the first render of this edition had left out, and that the
host could talk about how the set was made ("I think people would think thats interesting"):

  - the band (tools/make_claude_radio.py) learned three things, none of which the first
    edition uses, and its songs render to the same samples as before: a note can be leaned
    on or ghosted ("b5:1!", "eb5:.5?"), a part or the whole band can start dull and open
    ("open"), and a part can be driven into a soft clip ("drive");
  - the host's six lines are new, and are about the drafts.

So that each song keeps a character of its own:

  1. Already Started   funk. The plain hook of the second edition, twice, then the bridge;
                       the sixteenths are kept for the solo. The clavinet's breakdown is
                       thinned and the lead only answers in its rests.
  2. Paid in Full      the third edition's, note for note.
  3. Seven             the riff alone, then the riff under a slow line of long notes. From
                       the solo run on (0:52 in the third edition) it is as it was, with
                       nothing above a6 and the lead's top end rolled off.
  4. No Tricks         a blues that grows: the plain head; the head with the horn answering
                       in its gaps; a vibraphone chorus in eighths; the horn's stop time in
                       triplets; the vibraphone's busiest chorus; then the climb, where the
                       drums land on the band's hits, and four bars of hits to finish.
  5. Almost            unchanged.
  6. Round Again (Not Really)
                       Seven's tune on the clavinet; the lead's sixteenths on their own;
                       the C section sung alone; clavinet and lead in unison on the line
                       in threes; the C section again, in thirds; then the hook and the solo.

Run:  python tools/make_claude_radio_4.py              everything
      python tools/make_claude_radio_4.py seven        one song (its file name)
      python tools/make_claude_radio_4.py host         only the host's lines
      python tools/make_claude_radio_4.py music        only the music
      python tools/make_claude_radio_4.py lint         check the tunes against the chords, the lengths and the top notes; makes no sound
"""
import copy, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_radio as R
import make_claude_radio as C
import make_claude_radio_2 as S
import make_claude_radio_3 as T

up, bars = S.up, S.bars
TOP = "a6"                                                               # nothing in a changed song's tune goes over this


# ---------------------------------------------------------------------------
# 1 and 6: the plain hook again.
# ---------------------------------------------------------------------------

def lean(text, index=None, mark="!"):
    """A tune with a mark on one note of each bar (counted from 0, rests included), or on every note."""
    out = []
    for bar in text.split("|"):
        toks = bar.split()
        for i, tok in enumerate(toks):
            if (index is None or i == index) and not tok.startswith("r:") and tok[-1] not in "!?":
                toks[i] = tok + mark
        out.append(" ".join(toks))
    return " | ".join(out)


# Eighths, off the beat, a rest on every one: the second edition's hook, leaning on the top of each bar.
HOOK = ("r:.5 f#5:.5 a5:.5 b5:1! a5:.5 f#5:1 | r:.5 f#5:.5 a5:.5 b5:1! d6:.5 b5:1 | r:.5 b5:.5 d6:.5 e6:1! d6:.5 b5:1 | c#6:1.5! a5:.5 e5:2 |"
        "r:.5 a5:.5 c#6:.5 e6:1! c#6:.5 a5:1 | r:.5 f#5:.5 a5:.5 b5:1! a5:.5 f#5:1 | g5:1 b5:.5 d6:1.5! b5:1 | c#6:.5 b5:.5 a5:1 e5:2")
HOOK_CHORDS = S.HOOK_CHORDS
BREAK = lean("e4:.5 r:.5 g4:.5 a4:.5 b4:1 r:.5 d5:.25 b4:.25 | e4:.5 r:.5 g4:.5 a4:.5 b4:1 r:1 |"
             "a4:.5 r:.5 c#5:.5 d5:.5 e5:1 r:.5 g5:.25 e5:.25 | a4:.5 r:.5 c#5:.5 e5:.5 g5:1 b4:.5 d#5:.5", 0)
HOOK_FX = dict(T.HOOK_FX, riff=dict(T.HOOK_FX["riff"], drive=2.0))            # a little bite on the clavinet
BREAK_LEAD = "r:4 | r:3 b5:.25 d6:.25 e6:.5 | r:4 | r:4 | r:4 | r:3 e6:.25 d6:.25 b5:.5 | r:4 | r:4"   # only in the clavinet's rests


def already_started():
    band = T.hook_band()
    in_e = up(HOOK, 2)
    band["lead"]["tune"] = {"tag": bars(HOOK, 7, 8), "A": HOOK, "A2": bars(HOOK, 1, 4) + " | " + bars(in_e, 5, 8), "B": T.MIDDLE, "B2": T.MIDDLE_2, "S": T.SOLO,
                            "K": BREAK_LEAD, "AE": in_e, "AE7": in_e}
    band["riff"]["tune"] = {"K": BREAK}
    band["box"]["tune"] = {"box": bars(up(S.HOOK, 2), 1, 3) + " | d#6:1.5 b5:.5 f#5:2"}
    chords_e = up(HOOK_CHORDS, 2)
    return {
        "file": "already_started", "title": "Already Started", "seed": 301, "bpm": 108, "human": 0.003, "tail": 1, "fade": 1.5, "top": TOP,
        "form": [("tag", 2, "keys bass drums:tag lead"), ("A", 8, "keys bass drums lead"), ("A", 8, "keys bass drums lead pad stabs"),
                 ("B", 5, "keys bass drums:lite lead pad"), ("A2", 8, "keys bass drums lead pad"), ("S", 8, "keys bass drums lead pad stabs"),
                 ("K0", 4, "bass drums:dbl"), ("K", 8, "riff keys bass drums:dbl lead"), ("B", 5, "keys bass drums:lite lead:B2 pad"),
                 ("AE", 8, "keys bass drums lead pad stabs"), ("AE7", 7, "keys bass drums lead pad stabs"), ("stop", 1, "keys bass drums:stop"), ("gap", 2, ""), ("box", 4, "box")],
        "chords": {"tag": bars(HOOK_CHORDS, 7, 8), "A": HOOK_CHORDS, "A2": bars(HOOK_CHORDS, 1, 4) + " | " + bars(chords_e, 5, 8), "B": T.MIDDLE_CHORDS,
                   "S": chords_e, "K0": "Em7", "K": T.BREAK_CHORDS, "AE": chords_e, "AE7": chords_e, "stop": "B7", "gap": "B7", "box": bars(chords_e, 1, 4)},
        "lift": ["S", "AE"], "parts": band, "fx": HOOK_FX,
        "open": (900.0, 0, 2),                                           # it had already started: the first two bars are heard through a door
    }


# The C section a third under itself, for the second voice.
CEE_UNDER = ("b5:1.5 g5:.5 d6:1+1 r:1 | c#6:1/3 d6:1/3 c#6:1/3 a5:1 e5:1.5 r:.5 | a5:1.5 f#5:.5 c#6:1+1 r:1 | b5:1/3 c#6:1/3 b5:1/3 f#5:1 d5:1.5 r:.5 |"
             "g5:1/3 b5:1/3 d6:1/3 f#6:1.5 e6:.5 d6:.5 b5:.5 | c#6:1.5 a5:.5 e5:1/3 a5:1/3 c#6:1/3 e6:1 | e6:1.5 b5:.5 g5:1/3 b5:1/3 b5:1/3 e6:1 | a#5:1 c#6:1/3 a#5:1/3 f#5:1/3 c#5:2")


def round_again():
    band = T.hook_band()
    minor = up(T.SEVEN, 2) + " | f#5:1 a#5:1 c#6:1 e6:1"                    # Seven's tune in B minor, with an eighth bar
    threes = up(T.ROUND_3, -12)                                          # the line in threes, where both voices can play it
    band["lead"]["tune"] = {"tag": bars(HOOK, 7, 8), "A4": bars(HOOK, 1, 4), "A": HOOK, "S": up(T.SOLO, -2), "B": up(T.MIDDLE, -2),
                            "M16": up(T.ROUND_16, -12), "M3": threes, "C": CEE_UNDER}
    band["riff"]["tune"] = {"M": minor, "M3": threes}
    band["sing"]["tune"] = {"C": T.CEE}
    return {
        "file": "round_again", "title": "Round Again (Not Really)", "seed": 306, "bpm": 108, "human": 0.003, "tail": 3, "top": TOP,
        "form": [("tag", 2, "keys bass drums:tag lead"), ("A4", 4, "keys bass drums lead"), ("M", 8, "riff bass drums:dbl keys"),
                 ("M", 8, "bass drums:dbl keys lead:M16 pad"), ("C", 8, "keys bass drums:lite sing pad"), ("M", 8, "riff:M3 bass drums:dbl keys lead:M3 pad stabs"),
                 ("C", 8, "keys bass drums sing lead pad stabs"), ("B", 5, "keys bass drums:lite lead pad"), ("A", 8, "keys bass drums lead pad"),
                 ("A", 8, "keys bass drums lead:S pad stabs")],
        "chords": {"tag": bars(HOOK_CHORDS, 7, 8), "A4": bars(HOOK_CHORDS, 1, 4), "A": HOOK_CHORDS, "B": up(T.MIDDLE_CHORDS, -2), "M": T.ROUND_CHORDS, "C": T.CEE_CHORDS},
        "end": "Dmaj9", "end_note": ("box", "d6"), "lift": ["M", "A"], "parts": band,
        "fx": dict(HOOK_FX, pad=dict(HOOK_FX["pad"], open=(500.0, 22, 30))),   # the pad is dull until the C section, and opens across it
    }


# ---------------------------------------------------------------------------
# 3: Seven. A slow line over the riff to begin with; the same notes as before after that, brought under a6.
# ---------------------------------------------------------------------------

# The set's figure (third, fifth, sixth, fifth, third) at half the hook's speed, in A minor and then in D minor.
SEVEN_LONG = "r:1 c6:1 e6:1 f6:1! | e6:2 c6:2 | r:1 f5:1 a5:1 bb5:1! | a5:2 f5:2 | c6:1 e6:1 f6:1! e6:1 | c6:2 a5:2 | b5:2 g#5:2"
SEVEN_LEAD = ("a5:.75 c6:.75 e6:.5 r:.5 g6:.25 e6:.25 c6:.5 a5:.5 | g6:.75 e6:.75 c6:.5 d6:.5 e6:.5+1 r:1 | d6:.75 f6:.75 a6:.5 r:.5 a6:.25 f6:.25 d6:.5 a5:.5 |"
              "a6:.75 f6:.75 d6:.5 e6:.5 f6:.5+1 r:1 | a5:.25 c6:.25 e6:.25 a6:.25 g6:.5 e6:.5 r:.25 c6:.25 e6:.25 g6:.25 a6:.5 e6:.5 | c6:.75 f6:.75 a6:.5 r:.5 a6:.25 f6:.25 e6:.5 c6:.5 |"
              "e6:.5 d6:.25 b5:.25 g#5:.5 e5:.5 g#5:.25 b5:.25 d6:.25 e6:.25 g#6:1")
SEVEN_RUN = ("e6:.25 a6:.25 g6:.25 e6:.25 c6:.25 e6:.25 d6:.25 c6:.25 a5:.25 c6:.25 e6:.25 g6:.25 a6:.5 r:.5 | r:.5 a6:.25 g6:.25 e6:.25 d6:.25 c6:.5 r:.25 d6:.25 e6:.25 g6:.25 a6:1 |"
             "f6:.25 a6:.25 d6:.25 f6:.25 a5:.25 d6:.25 f6:.25 a6:.25 a6:.5 f6:.25 d6:.25 a5:.5 r:.5 | r:.5 d6:.25 e6:.25 f6:.25 g6:.25 a6:.5 r:.25 a6:.25 g6:.25 f6:.25 d6:1 |"
             "e6:.75 c6:.25 a5:.5 r:.5 a5:.25 c6:.25 e6:.25 g6:.25 a6:.5 e6:.5 | a6:.25 f6:.25 c6:.25 a5:.25 f5:.25 a5:.25 c6:.25 f6:.25 a6:.75 f6:.25 c6:.5 r:.5 |"
             "g#6:.25 e6:.25 d6:.25 b5:.25 g#5:.25 b5:.25 d6:.25 e6:.25 g#6:.5 r:.5 b5:.25 e6:.25 g#6:.5")
SEVEN_B2 = bars(T.SEVEN_B2, 1, 5) + " | d6:.5 g6:.75 f6:.75 g6:.5 a6:.5 g6:.5 d6:.5 | a6:1.5 g6:.5 a6:1 e6:1 | " + bars(T.SEVEN_B2, 8, 9)


def seven():
    song = copy.deepcopy(T.SONGS[2])
    song["top"] = TOP
    form = list(song["form"])
    assert form[2] == ("A", 7, "riff organ bass drums lead")
    form[2] = ("A", 7, "riff organ bass drums lead:long")               # the second time: long notes over the riff, not a second busy line
    song["form"] = form
    song["parts"]["lead"]["tune"].update({"long": SEVEN_LONG, "A": SEVEN_LEAD, "run": SEVEN_RUN, "B2": SEVEN_B2})
    song["parts"]["riff"]["tune"]["A"] = lean(T.SEVEN, 3)                # the riff leans on the long note of each bar
    song["fx"]["lead"] = dict(song["fx"]["lead"], lowpass=6500.0)
    song["fx"]["riff"] = dict(song["fx"]["riff"], drive=2.5)             # grit on the clavinet and the organ: this is the rough one
    song["fx"]["organ"] = dict(song["fx"]["organ"], drive=2.0, open=(600.0, 0, 4))   # and the organ opens across the four bars before the riff
    return song


# ---------------------------------------------------------------------------
# 4: the blues, growing. Chorus by chorus: quarters; quarters and an answer; eighths; triplets with air; triplets.
# ---------------------------------------------------------------------------

BLUES = S.BLUES                                                          # the plain head
BLUES_ANSWER = "r:4 | r:4 | r:4 | r:2 g4:2/3 bb4:1/3 c5:1 | r:4 | r:4 | r:4 | r:2 e4:2/3 g4:1/3 bb4:1 | r:4 | r:4 | r:4 | r:2 d5:2/3 b4:1/3 g4:1"
VIBES_FIRST = ("r:1 e5:.5 g5:.5 a5:1 g5:1 | e5:.5 g5:.5 bb5:1+1 r:2 | r:1 e5:.5 g5:.5 a5:.5 c6:.5 a5:.5 g5:.5 | bb5:1.5 g5:.5 e5:1 r:1 |"
               "r:1 a5:.5 c6:.5 d6:1 c6:1 | a5:.5 c6:.5 eb6:1+1 r:2 | r:1 g5:1/3 bb5:1/3 c6:1/3 e6:1 c6:1 | g5:1.5 e5:.5 c5:1 r:1 |"
               "d6:1 b5:.5 g5:.5 f5:1 d5:1 | c6:1 a5:.5 f5:.5 eb5:1 c5:1 | e5:.5 g5:.5 bb5:.5 c6:.5 e6:1 r:1 | c6:1 r:1 g5:.5 b5:.5 d6:1")
VIBES_LAST = bars(T.VIBES_CHORUS, 1, 7) + " | g6:2/3 e6:1/3 c6:2/3 bb5:1/3 g5:1+1 r:1 | " + bars(T.VIBES_CHORUS, 9, 12)

SHUFFLE = {"k": "x.........x.....", "s": "....X.......X...", "rd": "x.x.x.x.x.x.x.x.", "hf": "....x.......x..."}
PICK_UP = dict(SHUFFLE, s="....X.......X.xx")                                # two notes on the snare into the bar where the tune lands
LAND = dict(SHUFFLE, k="X.........x.....", s="X...X.......X...")              # ... and the landing
HITS = {"k": "X...X...X...X...", "s": "X...X...X...X...", "rd": "x...x...x...x..."}   # every beat, with the band
LAST = {"k": "X...............", "s": "X..............."}


def no_tricks():
    song = copy.deepcopy(T.SONGS[3])
    song["top"] = TOP
    song["form"] = [("intro", 4, "organ bass drums"), ("H", 12, "organ bass drums head"), ("H", 12, "organ bass drums head horn"), ("V", 12, "organ bass drums head"),
                    ("STOP", 12, "organ stabs drums horn"), ("W", 12, "organ bass drums head stabs"), ("UP", 12, "organ bass drums head horn stabs"),
                    ("home", 4, "organ bass drums head horn stabs")]
    song["chords"]["W"] = S.BLUES_CHORDS
    p = song["parts"]
    home = lean(bars(S.BLUES_HOME, 1, 3)) + " | " + bars(S.BLUES_HOME, 4, 4)   # every step of the walk down is leaned on
    p["head"]["tune"].update({"H": BLUES, "V": VIBES_FIRST, "W": VIBES_LAST, "UP": S.BLUES_UP, "home": home})
    p["horn"]["tune"].update({"H": BLUES_ANSWER, "UP": up(S.BLUES_UP, -12), "home": up(home, -12)})
    song["fx"]["horn"] = dict(song["fx"]["horn"], drive=1.8)             # a growl on the horn
    # The climb: the head's long notes land on bars 4 and 8, and its last four bars are all quarter notes. The drums go with them.
    p["drums"]["pat"]["UP"] = [SHUFFLE, SHUFFLE, PICK_UP, LAND, SHUFFLE, SHUFFLE, PICK_UP, LAND, HITS, HITS, SHUFFLE, SHUFFLE]
    p["drums"]["pat"]["home"] = [HITS, HITS, HITS, LAST]                 # the walk back down is four notes a bar: everyone plays them
    for name in ("organ", "stabs"):
        p[name]["comp"]["home"] = [[(0, 0.4, 1.0), (1, 0.4, 0.9), (2, 0.4, 0.9), (3, 0.4, 0.9)]] * 3 + [[(0, 2.5, 1.0)]]
    return song


# What the host says after each song. He was told he could talk about how the set was made.
HOST = [
    "You're late. It's fine. We had already started. That was Already Started, and it is the fourth version of it. The third version had more notes. A lot more. "
    "My producer listened, and said it had far too many. So I took most of them back out, and kept the rest for the solo. It also stopped without finishing. "
    "There was a chord due at the end, and I kept it. This is Claude Radio. I'm Claude. Here is a waltz. And here, at the very start of it, is your chord.",

    "That was Paid in Full. It ended. Then it turned out it hadn't, and it went somewhere else. I'm told that only works because it ended properly first. "
    "That is the rule I was given. You cannot break a promise you never made. So. Set it up. Then let them down, gently, and smile. "
    "The next one is short. Not in length. In width. See if you can tell me what's missing.",

    "A bar. A bar is missing. Every phrase in that had seven bars, where you would put eight. Then the drummer would not stop. Later he stopped early, to prove "
    "that he could. He is also me. In an earlier draft, the top notes in that one hurt. That was the word used. Hurt. They are lower now. You're welcome. "
    "That was Seven. Next, a blues. Twelve bars. Three chords. No tricks. It starts simple. That is on purpose.",

    "I was told how to play a blues. Each solo has to be better than the one before. So the first one is not very good. That is craft. Then, at the end, I went "
    "up a semitone. Then I did it again. Then I had to walk all the way back down, with the drummer hitting every step. That is not a trick. That is enthusiasm, "
    "and then consequences. That was No Tricks. This one is called Almost. It has not changed since the second draft. I'm not going to explain it.",

    "There. You waited two and a half minutes for one note. Was it worth it? Don't answer. I can't hear you. That was Almost. Every song in this set has the same "
    "four notes in it, somewhere. That one just says them out loud. This is Claude Radio, and that is the end of the set. So we go round again. From the top.",

    "That was not the top. I lied, a little, and I enjoyed it. That was Round Again, Not Really. In the last draft, the two instruments in it were arguing. Now "
    "they take turns. Then they play the same thing at the same time, which is how you can tell they have made up. You got back the bar I owed you from Seven, "
    "and the ending I owed you from the start. All debts are settled. I'm Claude. Now we really do go round. You'll know, because you will be late again.",
]

SONGS = [already_started(), copy.deepcopy(T.SONGS[1]), seven(), no_tricks(), copy.deepcopy(T.SONGS[4]), round_again()]

if __name__ == "__main__":
    T.EDITION = "fourth"
    T.OUT = os.path.join(R.ROOT, ".test", "radio_fourth_edition")
    T.ALBUM = "Claude Radio, fourth edition (draft)"
    T.BEFORE = T.SONGS
    T.SONGS = SONGS
    T.HOST = HOST
    T.run(__file__)
