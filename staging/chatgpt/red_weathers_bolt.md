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

## Proved

Tested at `5eb7dc2e` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Positive and negative results observed.** The option-transition trial passed the suite and the control failed. The control targets other weather behavior. It does not prove the off-window visual effect under every frame ordering.

**candidate · PASS · 110.21 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --weathers=bolt --seed=1 ; guest after 3 s: godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --weathers=bolt
WEATHERS B3 the rule off: the host's player in the open for 12 s of storm has 100 health of 100, 0 aimed; with flashes off 5 strikes fell and the flash stayed 0.00 PASS
WEATHERS: PASS (8 verdicts)
```

**negative control · FAIL · 111.06 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --weathers=bolt --seed=1 --weathers-break=clock,roof ; guest after 3 s: godot --headless --path "$PWD" -- --port=26861 --join=127.0.0.1 --weathers=bolt
WEATHERS B1 a minute of storm: 28 of the host's 30 strikes compared (32 on the guest), 0 the same on both within 1 m and 0.1 s (the worst 0.000 m, 1.001 s); 0 on the host only [], 0 on the guest only FAILED
WEATHERS B4 the guest under the slab (open 0.0): never aimed at (6 near it), health 100 of 100 at its least; the strike aimed by hand landed on TestRoof at 4.6 m over its feet and hurt [] FAILED
WEATHERS: FAIL (8 verdicts, 2 failed)
```

Trial diff

```diff
--- a/core/lightning.gd
+++ b/core/lightning.gd
@@ -262,2 +262,6 @@
         BoltLook.flashes = Options.flashes
+        if Options.flashes == "off" and keeper and keeper.main:
+            var active = keeper.main.get("bolt_look")
+            if active != null:
+                active.flash = 0.0
     var main: Node = keeper.main if keeper else null
```

Next — first unassigned red of the next completed sweep.
