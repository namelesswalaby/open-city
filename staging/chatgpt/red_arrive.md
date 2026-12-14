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

Next — red_cartable.md.
