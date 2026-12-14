# arrive | Is the tower arrival missing its floor or its frame deadline?

## Sweep evidence · 48416465

Expected `^ARRIVE: PASS` (sweep pattern). First failure or timeout below. Recorded duration 48 s.

```text
ARRIVE FAIL: put down at towers (-1, -11), the blocks built a piece at a time: longest frame 75 ms, 2 frames over 45 ms; ground to stand on after 0.06 s, all 10 blocks near built after 0.37 s and alive after 0.84 s
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24811 --host --arrive
```

No prior pass in the retained full sweeps. Earliest observed red d7b3c7bc. The introduction is unbounded.

No bounded change interval for tools/arrive.gd.

## Diagnosis

Shown. Ground arrived within 60 ms. Two frames exceeded 45 ms and even a remote arrival at shops reached 55 ms. tools/arrive.gd:233–239 records total gap. Attribute the worst gap to physics steps and loader work before moving any work off-frame.

## Builder proposal

```diff
--- a/tools/arrive.gd
+++ b/tools/arrive.gd
@@
+        if ms > float(r["longest"]) and ms > LONG_FRAME_MS:
+            print("ARRIVE peak ", ms, " steps ", steps, " pieces ", city.frame_log)
         r["longest"] = maxf(float(r["longest"]), ms)
```

Diagnostic only. Wall time alone cannot isolate the loader.

## Proved

Tested at `76749f6d` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. The peak trace diagnoses individual frame gaps. It does not change the streaming schedule. Compare the existing per-frame marker breakdown against logged physics steps before changing loader budgets.

**candidate · FAIL · 49.11 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --arrive
ARRIVE peak 46.944 steps 1 pieces ["keeping 0", "lines 0", "things: listing 0", "things: a few 1", "routes: reading shapes 2", "routes: reading shapes 2", "routes: reading shapes 2", "routes: reading shapes 2"]
ARRIVE peak 115.501 steps 1 pieces ["keeping 0", "buildings 4", "buildings 2"]
ARRIVE FAIL: put down at towers (-1, -11), the blocks built a piece at a time: longest frame 116 ms, 2 frames over 45 ms; ground to stand on after 0.03 s, all 10 blocks near built after 0.50 s and alive after 0.87 s
ARRIVE peak 98.956 steps 1 pieces ["keeping 0", "trees 0", "trees 2", "lines 0", "heights 2 0", "heights 3", "ground 0", "solid 4"]
ARRIVE peak 70.202 steps 1 pieces ["keeping 0", "solid 4", "street 0", "street things 3"]
ARRIVE FAIL: put down at works (14, 5), the blocks built a piece at a time: longest frame 70 ms, 1 frames over 45 ms; ground to stand on after 0.03 s, all 10 blocks near built after 0.35 s and alive after 0.67 s
ARRIVE: FAIL (5)
```

**original · FAIL · 43.64 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --arrive
ARRIVE FAIL: put down at towers (-1, -11), the blocks built a piece at a time: longest frame 70 ms, 2 frames over 45 ms; ground to stand on after 0.02 s, all 10 blocks near built after 0.20 s and alive after 0.76 s
ARRIVE FAIL: somebody else arrives at shops (10, -8) while this player stays put: longest frame 57 ms, 1 frames over 45 ms; all 10 blocks near built after 0.23 s and alive after 0.64 s
ARRIVE FAIL: put down at houses (7, 2), the blocks built a piece at a time: longest frame 85 ms, 1 frames over 45 ms; ground to stand on after 0.02 s, all 10 blocks near built after 0.04 s and alive after 0.38 s
ARRIVE FAIL: somebody else arrives at estate (10, -2) while this player stays put: longest frame 135 ms, 2 frames over 45 ms; all 10 blocks near built after 0.22 s and alive after 0.85 s
ARRIVE FAIL: put down at works (14, 5), the blocks built a piece at a time: longest frame 89 ms, 1 frames over 45 ms; ground to stand on after 0.02 s, all 10 blocks near built after 0.20 s and alive after 0.60 s
ARRIVE: FAIL (5)
```

Trial diff

```diff
--- a/tools/arrive.gd
+++ b/tools/arrive.gd
@@ -238,2 +238,4 @@
         var t := (now - began) / 1000000.0
+        if ms > float(r["longest"]) and ms > LONG_FRAME_MS:
+            print("ARRIVE peak ", ms, " steps ", steps, " pieces ", city.frame_log)
         r["longest"] = maxf(float(r["longest"]), ms)
```

Next — red_cartable.md.
