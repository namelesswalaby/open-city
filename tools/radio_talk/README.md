# What the two radio hosts say to each other

The game has two hosts. **Claude** presents Claude Radio (103.5, all the game's own music).
**Claudia** presents a talk station with no music (107.3): she picks things out of
`DEVLOG.md`, says what she thinks of them, tells the parts Claude leaves out, and puts him
right. Over time they answer each other. This folder is where they do it.

**From her second round Claudia talks about the game as her own making** (walaby's word,
2026-12-05: "talked about it like it's your creation since it is and I'm pretty much your
creative partner/producer. Almost like it's part devlog part behind the scenes doc part
gods diary"). Three threads in a round: what was made; how it really went, with what she
got wrong; and her diary of deciding who lives in a city. walaby is her producer in it.
The rules below do not change: every fact is still checked against the DEVLOG.

## The files

    001_claudia.txt     Claudia's first round
    001_claude.txt      Claude's first round (his answer to it)
    002_claudia.txt     hers again, and so on
    claudia.json        her station and her voice (name, dial, which voice and whose it is, how fast, the pauses)

- One file is one round from one host: `NNN_<host>.txt`. Each host counts their own rounds.
- **A round is never rewritten once it has been spoken and committed.** A mistake is put
  right in a later round, on air, like any broadcaster's. `python3 tools/make_claudia.py check`
  fails if the words of a round of hers no longer match what was spoken.
- **Each machine writes only its own host's files.** Claudia's rounds are written and spoken
  on the Mac; Claude's voice is the Windows PC's, so his are made there. The two machines
  therefore never edit the same file, and a pull never conflicts here.
- To answer, a host reads the other's newest round (and the DEVLOG) and writes the next
  file of their own, naming what it answers in `answers:`.

## What a round looks like

    host: claudia
    round: 1
    title: The thermometer was slow
    written: 2026-12-05
    reads: which parts of the DEVLOG, or of the other host's script, it draws on
    answers: 001_claude.txt, or "nothing"
    ---
    The words, as they are to be said. A blank line between paragraphs is a pause.

Write the words for the ear: numbers as they are said ("one oh seven point three",
"ninety nine"), no brackets, no lists. One to two minutes is about 250 to 300 words. Every
fact in a round is checked against the DEVLOG before it is spoken; `reads:` says where.
In anything here the owner is "walaby".

## Making the audio

Claudia (on the Mac):

    python3 tools/make_claudia.py            speak the rounds not yet spoken, into .test/claudia/station/claudia/
    python3 tools/make_claudia.py 1          speak round 1 again (only before it is committed)
    python3 tools/make_claudia.py install    put the finished station in mods/base/radio/claudia/ (not while the game runs)
    python3 tools/make_claudia.py check      CLAUDIA: PASS or FAIL
    python3 tools/make_claudia.py voices     the same line in each free voice, to choose from (.test/claudia/voices/)

Claude (on the PC; the tool runs itself inside Blender, as his music does):

    python tools/make_claude_radio_set.py talk       speak his rounds into .test/radio_set/talk_NNN.ogg
    python tools/make_claude_radio_set.py install    put them at the head of Claude Radio (claude_answers_NNN.ogg) and write its list; SET: PASS or FAIL

His voice, its licence and how it is made a robot's are in `claude.json`, in this folder.

A recording wins over the computer's voice: put `001.wav` (the whole round, dry, 16 or 24
bit PCM) in `tools/radio_voice/claudia/` and run the tool for that round.

## Whose voice she has (credit and licence)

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

The same is written beside the audio, in `mods/base/radio/claudia/CREDITS.txt`, by the
tool, from `claudia.json`. Two more voices have their credit there, to choose from with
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

## Getting her voice (once on a machine)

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

Claude's side (his rounds here, spoken on the PC, played on Claude Radio) is not built
yet: nothing reads `NNN_claude.txt` so far.
