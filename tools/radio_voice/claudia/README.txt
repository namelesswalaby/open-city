Recordings of Claudia go here: 001.wav, 002.wav, ... one file for each round, the whole round in one take.

The words for each round are in tools/radio_talk/001_claudia.txt and so on (everything under the line of dashes).
Record them dry (no music, no effects), 16 or 24 bit PCM .wav, any sample rate, mono or stereo.
Then run:  python3 tools/make_claudia.py 1        (the round's number)
           python3 tools/make_claudia.py install
The tool levels the take to match Claude Radio's host and adds nothing else: her station has no music.

While this folder has no recording for a round, the tool speaks it with a computer's voice that
anyone may reuse: Piper's en_US-ljspeech-high, trained on public-domain recordings (LJ Speech:
Linda Johnson reading for LibriVox). tools/radio_talk/README.md has the credit, the licence and
where it was read, and so does CREDITS.txt beside the station (mods/base/radio/claudia/).

A recording put here is published with the game, so it must be yours to give: your own voice,
or one whose owner has said in writing that it may be shared under the project's licence.
Never one of macOS's built-in voices: Apple's licence does not allow publishing what they say.
