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

Next — red_lockdown.md.
