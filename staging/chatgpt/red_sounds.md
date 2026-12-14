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

## Proved

Tested at `95fdea74` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Confirmed for the decoder gate only.** The three local per-track offsets put the decoded peaks below full scale. Restoring zero offsets reproduced the overshoots. No mixes, player settings or station data were published. Listening approval remains with the owner.

**candidate · PASS · 184.59 s**

```text
$ python3 tools/sounds.py --godot=godot --jobs=2
SOUNDS: PASS (264 files, 296 named, 0 faults)
```

**original · FAIL · 185.14 s**

```text
$ python3 tools/sounds.py --godot=godot --jobs=2
FAULT M1 over: mods/namelesswalaby/radio/breakline/pistachios_jungle.mp3 peaks at +0.24 dBFS as played, through its gain_db of +0.0 (over full scale)
FAULT M1 over: mods/namelesswalaby/radio/low_light/fries_in_the_bag.mp3 peaks at +0.53 dBFS as played, through its gain_db of +0.0 (over full scale)
FAULT M1 over: mods/namelesswalaby/radio/low_light/spy_film_tension.mp3 peaks at +0.49 dBFS as played, through its gain_db of +0.0 (over full scale)
SOUNDS: FAIL (264 files, 296 named, 3 faults)
```

Trial diff

```diff
--- a/mods/namelesswalaby/radio/breakline/station.json
+++ b/mods/namelesswalaby/radio/breakline/station.json
@@ -10,3 +10,3 @@
     { "file": "last_call.mp3", "title": "Last Call", "by": "Claude, with Suno" },
-    { "file": "pistachios_jungle.mp3", "title": "Longing for Pistachios (Breakline Jungle Mix)", "by": "STATIC" }
+    { "file": "pistachios_jungle.mp3", "gain_db": -0.3, "title": "Longing for Pistachios (Breakline Jungle Mix)", "by": "STATIC" }
   ]
--- a/mods/namelesswalaby/radio/low_light/station.json
+++ b/mods/namelesswalaby/radio/low_light/station.json
@@ -9,3 +9,3 @@
     { "file": "longing_for_pistachios.mp3", "title": "Longing for Pistachios", "by": "namelesswalaby, with Suno" },
-    { "file": "spy_film_tension.mp3", "title": "Revelation Blues (Cover)", "by": "namelesswalaby, with Suno" },
+    { "file": "spy_film_tension.mp3", "gain_db": -0.5, "title": "Revelation Blues (Cover)", "by": "namelesswalaby, with Suno" },
     { "file": "spy_film_noir.mp3", "title": "Spy Film Noir", "by": "namelesswalaby, with Suno" },
@@ -13,3 +13,3 @@
     { "file": "idle_process.mp3", "title": "Idle Process", "by": "Downtime" },
-    { "file": "fries_in_the_bag.mp3", "title": "Fries in the Bag (It's Over)", "by": "STATIC" }
+    { "file": "fries_in_the_bag.mp3", "gain_db": -0.6, "title": "Fries in the Bag (It's Over)", "by": "STATIC" }
   ]
```

Next — red_together_guest.md.
