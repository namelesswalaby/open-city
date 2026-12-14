# lockdown | Did all three detections occur inside the cue window?

## Sweep evidence · 48416465

Expected `^LOCKDOWN: PASS` (sweep pattern). First failure or timeout below. Recorded duration 71 s.

```text
LOCKDOWN FAIL: L6 an android spotted the player and the cue was shown (spotted 3, cues 0)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/sweep.py run 4841646 --only=lockdown --no-rerun
```

No prior pass in the retained full sweeps. Earliest observed red 4a3d3b80. The introduction is unbounded.

No bounded change interval for tools/lockdown.gd.

## Diagnosis

tools/lockdown.gd:131–146 compares a lifetime spotted count with a delta for cues. mods/base/scripts/police.gd:1651–1654 increments spotted before Net.share, and 1774 increments cues_seen. A cue before baseline can appear missing. Start both counters before triggering the scenario and require new events.

## Builder proposal

```diff
--- a/tools/lockdown.gd
+++ b/tools/lockdown.gd
@@
+    # Move both baselines above the first scenario trigger.
+    var spotted0 := int(cops.stats.get("spotted", 0))
+    var cues0: int = cops.cues_seen
@@
-    var cues0: int = cops.cues_seen
@@
-    while _now() - t_cue < 40.0 and int(cops.stats.get("spotted", 0)) == 0:
+    while _now() - t_cue < 40.0 and (int(cops.stats.get("spotted", 0)) <= spotted0 or cops.cues_seen <= cues0):
```

Hypothesis. Use spotted0 in L6 as well. Event order and local signal delivery unmeasured.

## Proved

Tested at `e5a931c9` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. Aligning counters alone cannot demonstrate signal delivery. Trace the host key and local callback for the same sequence to separate timing from missing delivery.

**candidate · FAIL · 132.51 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --lockdown ; guest after 3 s: godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --lockdown
LOCKDOWN FAIL: L6 an android spotted the player and the cue was shown (spotted 4, cues 0)
LOCKDOWN: FAIL (1)
LOCKDOWN guest: PASS
```

**negative control · FAIL · 151.51 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --lockdown --lockdown-break=cue ; guest after 3 s: godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --lockdown
LOCKDOWN FAIL: L6 an android spotted the player and the cue was shown (spotted 4, cues 0)
LOCKDOWN: FAIL (1)
LOCKDOWN FAIL: G1 guest: the lock-on cue shown here (0), its line at WANTED 0
LOCKDOWN guest: FAIL (1)
```

Trial diff

```diff
--- a/tools/lockdown.gd
+++ b/tools/lockdown.gd
@@ -103,2 +103,4 @@
     var sent0 := int(cops.stats["units_spawned"])
+    var cues0: int = cops.cues_seen
+    var spotted0 := int(cops.stats.get("spotted", 0))
     var put0 := int(cops.stats.get("squad_put", 0))
@@ -130,3 +132,2 @@

-    var cues0: int = cops.cues_seen
     var t_sq := _now()
@@ -142,6 +143,6 @@
     var t_cue := _now()
-    while _now() - t_cue < 40.0 and int(cops.stats.get("spotted", 0)) == 0:
+    while _now() - t_cue < 40.0 and (int(cops.stats.get("spotted", 0)) <= spotted0 or cops.cues_seen <= cues0):
         await _wait(0.25)
     await _wait(0.5)
-    _say(int(cops.stats.get("spotted", 0)) > 0 and cops.cues_seen > cues0, "L6 an android spotted the player and the cue was shown (spotted %d, cues %d)" % [int(cops.stats.get("spotted", 0)), cops.cues_seen - cues0])
+    _say(int(cops.stats.get("spotted", 0)) > spotted0 and cops.cues_seen > cues0, "L6 an android spotted the player and the cue was shown (spotted %d, cues %d)" % [int(cops.stats.get("spotted", 0)), cops.cues_seen - cues0])
```

Next — red_padmap.md.
