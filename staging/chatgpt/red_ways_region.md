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

## Proved

Tested at `a2b01fe3` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. The loose pass removes two filters from the control only. Read the tree and deck verdicts independently. A positive tree control cannot cure a deck-height mismatch.

**candidate · FAIL · 115.16 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --ways --map=base:region
DECK worst collider /root/Main/World/Cell_19_11/WayDecks point (1922.595, 9.120544, 1136.078) expected (1933.143, 9.099999, 1142.786)
DECK worst collider /root/Main/World/Cell_19_11/WayDecks point (1920.873, 9.271452, 1138.785) expected (1931.421, 9.25, 1145.493)
DECK worst collider /root/Main/World/Cell_19_12/WayDecks point (1910.756, 11.66317, 1194.727) expected (1901.173, 11.64, 1186.7)
DECK worst collider /root/Main/World/Cell_19_12/WayDecks point (1891.54, 12.36447, 1198.2) expected (1891.54, 12.34, 1198.2)
WAYS built: FAILED. 371 decks, 13461 rays down along and across them, 0 decks missed somewhere, 3 rays came down on the edge two slabs share and met the deck 2 cm before and after (said, not failed), 0 with squares not built in 60 s, at most 0.035 m from their height (ring at (-1695.7, 932.1), 12.5 m across: 17.788 against 17.754); 107 stretches on the land built, 2059 rays down onto them, 0 slipped through an edge of the ground's triangles and met it 2 cm aside, 0 missed the ground, which is at most 0.010 m from t
WAYS trees off the ways: ok. the map's own scatter; 15645 squares on or by a way with a tree scatter, 95841 trees in them, 0 within half a way's width plus 2 m of its middle; with nothing kept clear 83534 would be (the count can find them); 160 trees in 60 squares of open country away from any way; 67.3 s
WAYS: FAIL: built
```

**original · FAIL · 107.56 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --ways --map=base:region
WAYS built: FAILED. 371 decks, 13461 rays down along and across them, 0 decks missed somewhere, 0 rays came down on the edge two slabs share and met the deck 2 cm before and after (said, not failed), 0 with squares not built in 60 s, at most 0.035 m from their height (ring at (-1695.7, 932.1), 12.5 m across: 17.788 against 17.754); 106 stretches on the land built, 2041 rays down onto them, 0 slipped through an edge of the ground's triangles and met it 2 cm aside, 0 missed the ground, which is at most 0.010 m from t
WAYS trees off the ways: FAILED. the map's own scatter; 15645 squares on or by a way with a tree scatter, 95841 trees in them, 0 within half a way's width plus 2 m of its middle; with nothing kept clear 0 would be (the count can find them); 160 trees in 60 squares of open country away from any way; 75.2 s
WAYS: FAIL: built; trees off the ways
```

Trial diff

```diff
--- a/tools/ways.gd
+++ b/tools/ways.gd
@@ -829,2 +829,4 @@
                         deck_off = absf(hit["position"].y - c.y)
+                        if deck_off > 0.02:
+                            print("DECK worst collider ", hit["collider"].get_path(), " point ", hit["position"], " expected ", c)
                         deck_off_where = "%s at (%.1f, %.1f), %.1f m across: %.3f against %.3f" % [w["name"], p.x, p.z, off, hit["position"].y, c.y]
@@ -1049,2 +1051,4 @@
             loose["anywhere"] = true
+            loose.erase("lands")
+            loose.erase("where")
             for pass_ in 2:
```

Next — red_weathers_grip.md.
