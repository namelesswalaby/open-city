# lines | Which rail failure is real after the injected faults?

## Sweep evidence · 48416465

Expected `^LINES: PASS` (sweep pattern). First failure or timeout below. Recorded duration 157 s.

```text
LINES walls: FAILED. 11 squares built: 248 wall shapes and 36 deck shapes of the line's; across the cut where the land behind a wall stands a metre or more over the floor, 36 of 42 rays met a wall 7.2 m out; down onto the deck, 10 of 10 met the slab at the floor; (-515, -60) right: Train_tool_line_4_0 at (-515.0, 3.43, -59.36) (floor 2.83, the land 7.89 there, 7.20 and 6.73 at the bank and the wall's back); (-505, -60) right: Train_tool_line_4_0 at (-505.0, 3.29, -59.36) (floor 2.69, the land 7.09 there, 8.06 and 8.08 at the bank and the wall's back); (-495, -60) right: Train_tool_line_4_1 at (-495.0, 3.15, -59.36) (floor 2.55, the land 6.66 there, 7.88 and 8.35 at the bank and the wall's back)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24799 --host --lines
```

No prior pass in the retained full sweeps. Earliest observed red d7b3c7bc. The introduction is unbounded.

No bounded change interval for tools/lines.gd.

## Diagnosis

tools/lines.gd:92 deliberately breaks height and four other rules. The first printed injected failure was

    FAIL  height    every place has its height, the rail's floor: tool_line: place 37

The first actual wall ray instead hit Train_tool_line_4_0 before reaching WayWalls. Lines 390–395 accept only the first collider. Isolate the moving consist during static wall sampling. Keep all permanent obstructions and distance checks.

## Builder proposal

```diff
--- a/tools/lines.gd
+++ b/tools/lines.gd
@@
                 var hit := space.intersect_ray(q)
+                if not hit.is_empty() and str(hit["collider"].name).begins_with("Train_tool_line_"):
+                    q.exclude = [hit["rid"]]
+                    hit = space.intersect_ray(q)
                 var ok := false
```

Fixture proposal only. Separate kept, holes, mouth, unchanged-above and cost failures remain. Cost peaked at 2.16 ms against 1.5 ms.

## Proved

Tested at `c00a31bf` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. Inspect the walls verdict separately from the final aggregate. The intentionally malformed inputs print FAIL while the faults section itself passes. Excluding a single train hit cannot repair the separate mouth, cache or timing failures.

**candidate · FAIL · 156.29 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --lines
    FAIL  height    every place has its height, the rail's floor: tool_line: place 37
    FAIL  water     the floor over the water by the kind's margin everywhere out of a sealed bore: tool_line at (-490, -60): the floor 2.48, the water 2.00; tool_line at (-480, -60): the floor 2.34, the water 2.00; tool_line
    FAIL  bend      no bend tighter than the kind's tightest: tool_line at place 2: 80 m
    FAIL  cover     under: the kind's cover of land over the roof across the box's whole width: least 0.30 m; tool_line at (-190, -57): 0.79 m; tool_line at (-190, -55): 0.78 m; tool_line at (-188, -59): 0.79 m; tool_line at
LINES unchanged above: FAILED. 3 of 4 squares over the box the same with the line and without (the ground's solid triangles, 5000 of them in each; its drawn points; the kept file's heights and look); the portal's square (-4, -1) (M5's exception) differs: triangles, solid, drawn, kept file; the mouth's square (-2, -1) (M5's exception) differs: triangles, solid; 1 with no fresh kept file; DIFFER: (-1, -1): kept file (with the line no file, without 9b2f1c16f00330e101404d34cc89adb0)
LINES cost: FAILED. 6 of 6 squares over the box have it; the slowest box 2.19 ms at (-3, -1) (bar 1.5); 2 draws and up to 24 shapes (one body) a square; the "lines" piece 364 times in all, 11.41 ms, slowest 2.19; the slowest of the 241 frames that built a box, arriving and walking, 12.46 ms of block work (A7: 12) [street 0, street things 0, buildings 0, trees 0, lines 0, ground 0, solid 4, street 0, street things 0, buildings 0, trees 0, lines 0, street 8 (open country)]; the slowest frame of any block work while w
LINES: FAIL: kept; holes; mouth; unchanged above; cost
```

**original · FAIL · 155.27 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --lines
    FAIL  height    every place has its height, the rail's floor: tool_line: place 37
    FAIL  water     the floor over the water by the kind's margin everywhere out of a sealed bore: tool_line at (-490, -60): the floor 2.48, the water 2.00; tool_line at (-480, -60): the floor 2.34, the water 2.00; tool_line
    FAIL  bend      no bend tighter than the kind's tightest: tool_line at place 2: 80 m
    FAIL  cover     under: the kind's cover of land over the roof across the box's whole width: least 0.30 m; tool_line at (-190, -57): 0.79 m; tool_line at (-190, -55): 0.78 m; tool_line at (-188, -59): 0.79 m; tool_line at
LINES unchanged above: FAILED. 3 of 4 squares over the box the same with the line and without (the ground's solid triangles, 5000 of them in each; its drawn points; the kept file's heights and look); the portal's square (-4, -1) (M5's exception) differs: triangles, solid, drawn, kept file; the mouth's square (-2, -1) (M5's exception) differs: triangles, solid; 1 with no fresh kept file; DIFFER: (-1, -1): kept file (with the line no file, without 9b2f1c16f00330e101404d34cc89adb0)
LINES cost: FAILED. 6 of 6 squares over the box have it; the slowest box 2.29 ms at (-3, -1) (bar 1.5); 2 draws and up to 24 shapes (one body) a square; the "lines" piece 323 times in all, 10.63 ms, slowest 2.29; the slowest of the 241 frames that built a box, arriving and walking, 9.16 ms of block work (A7: 12) [street 0, street things 0, buildings 0, trees 0, lines 0, ground 0, solid 4, street 0, street things 0, buildings 0, trees 0, lines 0, heights 2 0, heights 1, ground 0, solid 4]; the slowest frame of any b
LINES: FAIL: walls; kept; holes; mouth; unchanged above; cost
```

Trial diff

```diff
--- a/tools/lines.gd
+++ b/tools/lines.gd
@@ -392,2 +392,5 @@
                 var hit := space.intersect_ray(q)
+                if not hit.is_empty() and str(hit["collider"].name).begins_with("Train_tool_line_"):
+                    q.exclude = [hit["rid"]]
+                    hit = space.intersect_ray(q)
                 var ok := false
```

Next — red_lockdown.md.
