# check_earth | What crosses the southwest fill?

## Sweep evidence · 48416465

Expected `^CHECK_EARTH: PASS` (sweep pattern). First failure or timeout below. Recorded duration 4 s.

```text
EARTH E2 apart FAIL: ditch_line_south_west_fill: the nearest other way south_bridge 0.0 m off; its own ways (none); south_bridge is 0.0 m from a line (60 wanted)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/check_earth.py
```

Last earlier green sweep d0ed0867, first red f79cf0db.

Changes to tools/check_earth.py in that interval — none.

The region and generator history points to c765d624.

## Diagnosis

tools/make_region.py:1173–1174 emits no associated ways. tools/check_earth.py:269–304 measures south_bridge at zero instead of 60 m. Determine whether the crossing is on an elevated span before moving any geometry. Adding it unconditionally as an owned road would bypass the wrong test.

## Builder proposal

```diff
--- a/tools/check_earth.py
+++ b/tools/check_earth.py
@@
+        if e.get("name") == "ditch_line_south_west_fill":
+            print("E2 bridge profile", [w for w in m["ways"] if w.get("name") == "south_bridge"])
         own = list(e.get("ways", []))
```

Diagnostic only. Vertical separation and approach ramp fit unknown.

Next — red_contributing.md.
