Recordings of the Claude Radio host go here: host_01.wav to host_23.wav (and notice.wav, the notice on the example mod's open frequency).

The words for each line are in mods/base/radio/claude_radio/host_script.txt.
Record them dry (no music, no effects), 16 or 24 bit PCM .wav, any sample rate, mono or stereo.
Then run:  python tools/make_claude_radio.py host
The tool levels each line and lays it over a quiet bed in the key of the song it leads into.

While this folder has no recording for a line, the tool speaks it with the computer's
built-in speech voice as a stand-in. Whether that voice's output may be shipped in a game
has not been checked: re-record, or check, before a release.
