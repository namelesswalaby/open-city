# keptback_stale | Why was only one cache file aged?

## Sweep evidence · 48416465

Expected `^KEPTBACK: PASS` (sweep pattern). First failure or timeout below. Recorded duration 50 s.

```text
KEPTBACK: FAIL: only 1 of the spawn's files could be made stale
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24711 --keptback --keptback-stale --bake-dir=keptback_stale --host --stream-keep_mb=0 --map=base:region
```

Last earlier green sweep 4329f534, first red 48416465.

7f5d1f08 moved the start to Damhead. 247f6670 and 507d89c7 changed the forecourt. No change to the check.

## Diagnosis

Shown. Three spawn squares were up and one built live. That one was detected stale and replaced. tools/kept_back.gd:70–81 samples around the player and line 111 needs ten. Use the former dense start for the stale trial only. Keep the threshold.

## Builder proposal

```diff
--- a/tools/kept_back.gd
+++ b/tools/kept_back.gd
@@
     var home: Vector3 = me.global_position
+    if stale_run:
+        home = Vector3(293.95, city.height(293.95, -587.5) + 1.0, -587.5)
```

Proposed hunk only. No edited build or negative control was run.

Next — red_mod_docs.md.
