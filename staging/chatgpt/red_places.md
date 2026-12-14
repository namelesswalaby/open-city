# places | Are Dry Ground and Coffee Shop missing map places?

## Sweep evidence · 48416465

Expected `^PLACES: PASS` (sweep pattern). First failure or timeout below. Recorded duration 2 s.

```text
PLACES: 'Dry Ground' is named at mods/namelesswalaby/radio/riff_machine/station.json and the map has no such place
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/check_places.py
```

Last earlier green sweep 4a3d3b80, first red 9b3e4c35.

Changes to tools/check_places.py in that interval — none.

Station data changed at 9b3e4c35 and a7783a31.

## Diagnosis

Shown. Both are fragments of song titles at line 11 of riff_machine and steel_and_dust station.json. tools/check_places.py:165–181 compares extracted phrases against entire titles. Skip only the title field of audio track records while collecting speech. Preserve checks on adverts and announcements.

## Builder proposal

```diff
--- a/tools/check_places.py
+++ b/tools/check_places.py
@@
         for k, v in node.items():
+            if k == "title" and "file" in node and "by" in node and str(node["file"]).lower().endswith((".mp3", ".ogg", ".wav")):
+                continue
             if k.startswith("_") or k in ("id", "file", "voice", "model"):
```

Constrain this branch to radio station data when plumbing the source path. Injected advert not run.

Next — red_robots.md.
