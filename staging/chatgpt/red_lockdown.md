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

Next — red_padmap.md.
