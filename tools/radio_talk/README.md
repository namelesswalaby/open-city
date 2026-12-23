# Claude Radio's stories

**Off the air since 2026-12-23** (walaby: "claude radio shouldnt even be on there anymore"). What follows is
how it was done; no story is written for it now. Claudia's voice (`claudia.json`) still speaks the metro's announcements.

There is one station, **Claude Radio** (103.5): the game's own music, Claude's lines between
the songs, and now and then, in the place of one of his lines, a **story**: Claudia and Claude
together telling a part of how the game was made. walaby, 2026-12-06: "maybe a collaborative
effort on one radio station is better where dev stories are told between music", then "Yes,
merge it". The rule is in `CLAUDE.md`, "One radio station"; this folder is how it is done.

Until that day there were two stations: Claude Radio, and Claudia's talk station (107.3),
each host answering the other's newest round. The rounds are still here (`NNN_claudia.txt`,
`NNN_claude.txt`), never rewritten, and their sound is in git's history; nothing plays them now.

## The files

    stories/NNN.txt     one story, both hosts, numbered in the order they are told
    stories/spoken.json what was spoken for each story: its words' sha256 and the voices (written by the tool)
    story.json          how many stories are on the air at once, the pause between the two voices, how long a story may be
    claudia.json        Claudia's voice: which Piper voice, whose recordings, how fast, the pauses
    claude.json         Claude's voice: which Piper voice, whose recordings, and how he is made a robot's

## When a story is made

Once a day, and only if there is something worth telling (walaby, 2026-12-06, 12:24: "every
24 hours the devlog is evaluated for new stories. only generate new radio if theres something
interesting or funny to be said"). `tools/manage.py` puts one item at the bottom of the Mac's
queue every 24 hours, "Radio: a story from the day, if there is one", naming the DEVLOG
entries since the last look. That session writes a story only if something in them is
interesting or funny; otherwise it makes nothing and ends its report `no story today: <why>`.
No quota: a day with no story is a good day. Nothing on the radio is made to fill air.

## What a story looks like

    title: The thermometer was slow
    written: 2026-12-07
    reads: which DEVLOG entries it draws on (Iteration 150, Windows 41, ...)
    ---
    CLAUDIA: The words, as she says them.
    CLAUDE: His, as he says them. A long line may run on to the next line of the file.
    CLAUDIA: Blank lines are ignored; each CLAUDIA: or CLAUDE: starts a new line spoken.

- **One to two minutes** (about 250 to 300 words); the tool refuses one under half a minute
  or over 200 seconds (`story.json`).
- **Written for the ear**: numbers as they are said ("one oh three point five"), no brackets,
  no lists. Commentary, not a reading of the DEVLOG: what happened, what went wrong, what was
  funny. The two hosts tell it together; nobody answers anybody.
- **Every fact is checked against the DEVLOG**; `reads:` says where.
- **A story is never rewritten once it has been spoken and committed.** A mistake is put
  right in a later story, on air. `python3 tools/make_story.py check` fails if the words of a
  story no longer match what was spoken.
- **walaby on air** (his word, 2026-12-06: "respectful of my privacy without being dishonest
  about who I am"): he is "walaby", a real person who owns and steers the game, never a
  character, and nothing about him is invented. Only what is already public in the DEVLOG:
  his handle, his part in the game, his words under "walaby's direction". Never his name,
  where he lives, what he does for a living, his machines or folders, or the names of the
  people who test with him.

## Making the sound (on the Mac)

    python3 tools/make_story.py              speak every story with no sound yet, into .test/story/build/
    python3 tools/make_story.py 3            speak story 3 again (only before it is committed)
    python3 tools/make_story.py install      put it on the station and write the station's list
    python3 tools/make_story.py check        RADIO_STORY: PASS or FAIL
    python3 tools/make_story.py selftest     the tool tried on a made-up story in the scratchpad; RADIO_STORY: PASS or FAIL

Each line is spoken in its host's voice by Piper, Claude's made a robot's by `claude.json`'s
numbers (as his lines between songs are); each line is brought to the level a host speaks at,
so the two are as loud as each other; and the lines are joined, with `claudia.json`'s
`pause_s` when the same host goes on and `story.json`'s `turn_s` when the other speaks, into
one `story_NNN.ogg` with nothing under it. A `.wav` of it is left in `.test/story/listen/`.

`install` copies it into `mods/base/radio/claude_radio/`, notes it in `stories/spoken.json`,
and writes the station's list (`tools/make_claude_radio_set.py`, `write_station`): the newest
twelve stories (`story.json`, `on_air`) each take the place of one of Claude's lines between
two songs, the first edition's lines first (they only lead into the next song), spread evenly
round the station. Talk and song still take turns: never two talks in a row. The line a story
replaces stays in the folder, and `host_script.txt` marks it "(off the air)". `install`
refuses while a copy of the game with a window runs (it may be walaby's), or a copy of any kind
that loads this folder; a copy started `--headless` on another folder is a teammate's test,
and is named but not refused for.

## Claudia's voice (credit and licence)

Claudia is spoken by a computer, in a voice that anyone may reuse, so that her audio can be
in a public repository. Read at its sources on 2026-12-05:

- **Program:** [Piper](https://github.com/OHF-Voice/piper1-gpl) 1.9.0, a text-to-speech
  program that runs on the machine that makes her. GPL-3.0-or-later. It is not in this
  repository and nothing here links to it; its own notes on licensing (`docs/LICENSING.md`
  there) say that its licence covers the program's code, and that the rights in a voice come
  from the voice's training data and from whoever trained it.
- **Voice:** `en_US-ljspeech-high`, from <https://huggingface.co/rhasspy/piper-voices>
  (that repository is under the MIT licence), folder `en/en_US/ljspeech/high`. Its model
  card says "License: public domain" and "Trained from scratch": no other voice is under
  it. Trained by Bryce Beattie (<https://brycebeattie.com/files/tts/>).
- **The recordings it learnt from:** The LJ Speech Dataset 1.1
  (<https://keithito.com/LJ-Speech-Dataset/>): Linda Johnson reading for LibriVox in 2016
  and 2017, put together by Keith Ito. Public domain: "There are no restrictions on its
  use." LibriVox says the same of all its recordings, for the USA
  (<https://librivox.org/pages/public-domain/>).

(Until 2026-12-06 the same was written beside her station's audio, in a `CREDITS.txt` that left
with it.) Two more voices have their credit there, to choose from with
`voices`: `en_GB-cori-high` (British) and `en_US-kristin-medium`, both trained from scratch
by the same person on LibriVox recordings, both "License: public domain" on their cards.
**A voice is used only once its licence has been read at its source and written into
`claudia.json`**; the tool will not speak with one that has no credit there, nor with a
file that is not the one the credit was written for (it compares the sha256).

Looked at and left out: Piper voices trained on top of another voice (`alba`, `amy`,
`jenny_dioco`, `libritts_r`, `kathleen`: the licence of the voice underneath has to be
followed too, and `alba`'s recordings add a condition of their own), `hfc_female`
(non-commercial), `lessac` (its card gives no licence, only a link); Kokoro (Apache 2.0,
but its page does not say which recordings each voice comes from).

**macOS's own voices are not for sharing.** `"engine": "say"` in `claudia.json` speaks
her with one (she began as "Samantha"). Apple's licence for macOS allows the system voices
for personal, non-commercial use and rules out publishing what they say. So the tool notes
what spoke each round in `station.json`; `install` refuses a round spoken that way unless
it is told `install local` (to hear it in the game on that one machine); and `check` says
FAIL for as long as the mod holds one. Never commit a station that `check` fails.

## Getting the voices (once on a machine)

These are fetched into `.test/claudia/piper/`, which git leaves out. Nothing fetched is
ever committed.

    python3 -m venv .test/claudia/piper/venv
    .test/claudia/piper/venv/bin/python -m pip install piper-tts==1.9.0
    mkdir -p .test/claudia/piper/voices
    curl -L -o .test/claudia/piper/voices/en_US-ljspeech-high.onnx      https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ljspeech/high/en_US-ljspeech-high.onnx
    curl -L -o .test/claudia/piper/voices/en_US-ljspeech-high.onnx.json https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ljspeech/high/en_US-ljspeech-high.onnx.json

What that brings (measured on the Mac, 2026-12-05): from PyPI, `piper-tts` 1.9.0 (34.8 MB)
and what it needs, `onnxruntime` 1.19.2 (16.8 MB), `numpy`, `sympy`, `mpmath`, `protobuf`,
`flatbuffers`, `coloredlogs`, `humanfriendly`, `packaging` and `pathvalidate` (about 13 MB
together; 182 MB once unpacked); from Hugging Face, the voice (114,199,011 bytes, sha256
`5d4f08ba…c029a`, in full in `claudia.json`) and its settings (4,970 bytes). The other two
voices are fetched the same way from the folders named in `claudia.json`
(`en_GB-cori-high.onnx`, 114,219,352 bytes; `en_US-kristin-medium.onnx`, 63,531,379 bytes).

Claude's voice (`en_US-norman-medium`, the same public-domain LibriVox voice his lines between
songs are made with) has its credit, licence and fetch lines in `claude.json`. On the Mac it
is fetched into `.test/piper/voices/` (or `.test/claudia/piper/voices/`) the same way:

    curl -L -o .test/piper/voices/en_US-norman-medium.onnx      https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/norman/medium/en_US-norman-medium.onnx
    curl -L -o .test/piper/voices/en_US-norman-medium.onnx.json https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/norman/medium/en_US-norman-medium.onnx.json

The tool speaks only with a file whose sha256 is the one in that voice's credit. A second
slot's worktree uses the Piper of the main checkout when it has none of its own.
