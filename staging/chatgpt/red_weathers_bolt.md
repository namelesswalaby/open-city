# weathers_bolt | Why did the off window record 0.41?

## Flaky · 48416465

Expected `^WEATHERS: PASS` (sweep pattern). First run and repeat at the same commit below. Recorded duration 111 s.

```text
WEATHERS B3 the rule off: the host's player in the open for 12 s of storm has 100 health of 100, 0 aimed; with flashes off 5 strikes fell and the flash stayed 0.41 FAILED
WEATHERS: PASS (8 verdicts)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/sweep.py run 4841646 --only=weathers_bolt --no-rerun
```

Last earlier green sweep 4329f534, first mixed result 48416465.

Changes to core/lightning.gd in that interval — none.

## Diagnosis

Five strikes, no aimed events and full health. tools/weathers_bolt.gd:180 resets the peak immediately. core/lightning.gd:259–266 changes the static option then reads the previous rendered flash. core/bolt_look.gd:171–206 recomputes it in _process. A previous bright frame can contaminate the sample. Apply the setting synchronously to the look and clear any stale stored flash on transition.

## Builder proposal

```diff
--- a/core/lightning.gd
+++ b/core/lightning.gd
@@
     if BoltLook.flashes != Options.flashes:
         BoltLook.flashes = Options.flashes
+        if Options.flashes == "off" and keeper and keeper.main:
+            var active = keeper.main.get("bolt_look")
+            if active != null:
+                active.flash = 0.0
```

Timing hypothesis. Verify actual sky and ambient output as well as the meter. A meter-only reset is insufficient. Retain zero peak for the entire window.

Next — first unassigned red of the next completed sweep.
