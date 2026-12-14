# ways_region | Is a missing deck responsible for the road failure?

## Sweep evidence · 48416465

Expected `^WAYS: PASS` (sweep pattern). First failure or timeout below. Recorded duration 125 s.

```text
WAYS built: FAILED. 371 decks, 13461 rays down along and across them, 0 decks missed somewhere, 3 rays came down on the edge two slabs share and met the deck 2 cm before and after (said, not failed), 0 with squares not built in 60 s, at most 0.035 m from their height (ring at (-1695.7, 932.1), 12.5 m across: 17.788 against 17.754); 107 stretches on the land built, 2059 rays down onto them, 0 slipped through an edge of the ground's triangles and met it 2 cm aside, 0 missed the ground, which is at most 0.010 m from the road's slope (damhead_terrace at (7634.0, 106.0, -5855.0): 105.52 against 105.53; the strip lies 0.08 m above)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24799 --host --ways --map=base:region
```

Last earlier green sweep da98f942, first red c60e32b8.

Changes to tools/ways.gd in that interval — none.

## Diagnosis

Zero missing decks. tools/ways.gd:882 requires an error below 0.020 m. The ring at (−1695.7,932.1) returned 17.788 against 17.754. Record the actual collider before changing triangulation. Independent tree control at 1086 counted zero unguarded intrusions because the loose copy still passes land filters at core/square.gd:990–992. A deterministic positive control needs eligible points.

## Builder proposal

```diff
--- a/tools/ways.gd
+++ b/tools/ways.gd
@@
                         deck_off = absf(hit["position"].y - c.y)
+                        print("DECK worst collider ", hit["collider"].get_path(), " point ", hit["position"], " expected ", c)
@@
             loose["anywhere"] = true
+            loose.erase("lands")
+            loose.erase("where")
```

Trial only. Tree filters are a hypothesis. Keep pass zero unchanged. Verify positive-control sensitivity, normal counts and deck offset independently.

Next — red_weathers_grip.md.
