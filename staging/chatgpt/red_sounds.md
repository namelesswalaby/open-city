# sounds | Which playback peaks exceed full scale?

## Sweep evidence · 48416465

Expected `^SOUNDS: PASS` (sweep pattern). First failure or timeout below. Recorded duration 185 s.

```text
FAULT M1 over: mods/namelesswalaby/radio/breakline/pistachios_jungle.mp3 peaks at +0.24 dBFS as played, through its gain_db of +0.0 (over full scale)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/sounds.py --godot=godot --jobs=2
```

Last earlier green sweep 4329f534, first red 48416465.

31c09194 changed these three tracks.

## Diagnosis

Shown. tools/sounds.py:621–639 adds track and station gain, totaling zero for these tracks. Overshoots are +0.24, +0.53 and +0.49 dBFS respectively. Smallest tenth-dB reductions below are a field-level proposal only, subject to owner approval. No audio or rotation changes.

## Builder proposal

```diff
--- a/mods/namelesswalaby/radio/breakline/station.json
+++ b/mods/namelesswalaby/radio/breakline/station.json
@@
+ "gain_db": -0.3  // pistachios_jungle.mp3
--- a/mods/namelesswalaby/radio/low_light/station.json
+++ b/mods/namelesswalaby/radio/low_light/station.json
@@
+ "gain_db": -0.6  // fries_in_the_bag.mp3
+ "gain_db": -0.5  // spy_film_tension.mp3 (Revelation Blues)
```

Annotated sketch. Actual mix and decoder differences unmeasured.

Next — red_together_guest.md.
