# portlessons_sound | Can an ordinary track boundary look like a 30-second seek?

## Flaky · 48416465

Expected `^PORTLESSONS SOUND: PASS` (sweep pattern). First run and repeat at the same commit below. Recorded duration 47 s.

```text
PORTLESSONS FAIL: R1 the radio (example:open_frequency) played 20 s straight on: 0 moves back onto the broadcast, its place in the track off the clock by at most 30.38 s, 2 new tracks
PORTLESSONS SOUND: PASS
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=25007 --host --portlessons=sound
```

Last earlier green sweep 4329f534, first mixed result 48416465.

Changes to tools/port_lessons.gd in that interval — none.

## Diagnosis

Zero seeks and two changes. tools/port_lessons.gd:486–501 treats a broadcast index change and a player stream swap as independent boundaries. A still-playing outgoing stream above 1.5 s contributes its whole position to worst. Likely one boundary crossed two samples. Compare stream identity and clock before changing the 0.3 s gate.

## Builder proposal

```diff
--- a/tools/port_lessons.gd
+++ b/tools/port_lessons.gd
@@
         if new_track or pos < last_pos - 5.0:
+            print("R1 indices ", last_on.get("index"), " -> ", on.get("index"), " stream swapped ", p.stream != last_stream, " positions ", last_pos, " -> ", pos)
             changes += 1
```

Diagnostic only. No proof of audible discontinuity. Preserve the injected five-second jump failure.

## Proved

Tested at `05b8ae20` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Probe only.** Passing the instrumented run does not establish a repair. The trace compares stream swaps with the broadcast index and player position. A deliberately displaced clock checks jump sensitivity. No playback or mix edits are proposed.

**candidate · PASS · 46.47 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --portlessons=sound
PORTLESSONS ok: R1 the radio (example:open_frequency) played 20 s straight on: 0 moves back onto the broadcast, its place in the track off the clock by at most 0.08 s, 0 new tracks
PORTLESSONS SOUND: PASS
```

**negative control · FAIL · 46.48 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --portlessons=sound --portlessons-break=radio
PORTLESSONS FAIL: R1 the radio (example:open_frequency) played 20 s straight on: 1 moves back onto the broadcast, its place in the track off the clock by at most 30.55 s, 2 new tracks
PORTLESSONS SOUND: FAIL (1)
```

Trial diff

```diff
--- a/tools/port_lessons.gd
+++ b/tools/port_lessons.gd
@@ -488,2 +488,3 @@
         if new_track or pos < last_pos - 5.0:
+            print("R1 indices ", last_on.get("index"), " -> ", on.get("index"), " stream swapped ", p.stream != last_stream, " positions ", last_pos, " -> ", pos)
             changes += 1
```

## Sweep update at c7717c3c

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^PORTLESSONS SOUND: PASS`. First run 48 s, repeat 50 s. Neither run isolates a particular commit.

```text
PORTLESSONS FAIL: R1 the radio (example:open_frequency) played 20 s straight on: 0 moves back onto the broadcast, its place in the track off the clock by at most 30.35 s, 2 new tracks
PORTLESSONS SOUND: PASS
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --portlessons=sound
```

## Diagnosis

R1 recorded zero seeks and two transitions. tools/port_lessons.gd:486–501 feeds two different measures into worst. During a change it uses absolute playback position above 1.5 s. Otherwise it measures deviation from elapsed time. The 30.35 s maximum therefore cannot identify drift by itself. Capture the index, playback and broadcast positions on each transition. Keep the original 0.3 s criterion. The paired output did not capture which branch set the maximum.

Proposed diagnostic only. Source anchor verified at 94ef9943. The diagnostic has not been run. The paired outputs are from the archived sweep logs and their again directory.

## Builder proposal

```diff
--- a/tools/port_lessons.gd
+++ b/tools/port_lessons.gd
@@ 488 @@
         if new_track or pos < last_pos - 5.0:
+            print("R1 change ", last_on.get("index"), " to ", on.get("index"), " playback ", pos, " expected ", on.get("at"))
```

Next item is `quarry_station`.
