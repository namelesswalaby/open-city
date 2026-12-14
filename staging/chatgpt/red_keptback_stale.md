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

## Proved

Tested at `8984a8c3` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Unproved.** The timer ended the candidate at the 299 s cutoff. The wrapper propagated its timeout before saving the phase output. No last phase can be claimed. With the change removed, only one of three loaded squares contributed a live file. That file was detected as stale. The original sample is too small, but moving the entire test does not establish a bounded repair.

The repeated 120 s settle and unload loops at tools/kept_back.gd:212–218 and 245–258 can together exceed the limit. Instrument each phase before choosing another location. Keep the minimum of ten. This additional probe is untested.

```diff
--- a/tools/kept_back.gd
+++ b/tools/kept_back.gd
@@
 func _settle(at: Vector3) -> void:
+    print("KEPTBACK settle begin ", at, " ms ", Time.get_ticks_msec())
     _put(at)
@@
+    print("KEPTBACK settle end ", at, " pending ", _waiting(), " ms ", Time.get_ticks_msec())
     if calm < 60:
```

**candidate · TIMEOUT · 299 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --keptback --keptback-stale --bake-dir=keptback_stale --host --stream-keep_mb=0 --map=base:region
concurrent.futures._base.TimeoutError
```

**original · FAIL · 35.95 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --keptback --keptback-stale --bake-dir=keptback_stale --host --stream-keep_mb=0 --map=base:region
KEPTBACK: step 1: 3 squares up at the spawn, 1 of them built live by this run; 34 kept, 9 read, 0 stale
KEPTBACK: stale pass: 1 files made an earlier version's; on coming back 1 stale, 10 kept anew, 33 read
KEPTBACK: FAIL: only 1 of the spawn's files could be made stale
```

Trial diff

```diff
--- a/tools/kept_back.gd
+++ b/tools/kept_back.gd
@@ -68,2 +68,4 @@
     var home: Vector3 = me.global_position
+    if stale_run:
+        home = Vector3(293.95, city.height(293.95, -587.5) + 1.0, -587.5)
     print("KEPTBACK: map %s, version %s, fault %s, spawn (%.0f, %.0f), %d old files emptied" % [main.map_id, ProjectSettings.get_setting("application/config/version"), city.fault_keptback, home.x, home.z, emptied])
```

Next — red_mod_docs.md.
