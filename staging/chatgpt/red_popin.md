# popin | Why can one jet pass lose a visible stand-in?

## Flaky · 48416465

Expected `^POPIN: PASS` (sweep pattern). First run and repeat at the same commit below. Recorded duration 97 s.

```text
POPIN FAIL: jet: of 1 far stand-in cars that went in sight at the inner edge, 1 were drawn half or more at their last look (popped out), in 224 looks
POPIN: PASS
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24829 --host --popin --map=base:region --seed=13
```

Last earlier green sweep 4329f534, first mixed result 48416465.

Changes to tools/popin.gd in that interval — none.

## Diagnosis

One unmatched disappearance in 224 looks crossed the half-drawn boundary. tools/popin.gd:149–166 matches a replacement only in the current sample. A one-frame handoff gap or dropped far cell could explain it. The failure summary omits stored drop reason and ID. Preserve the failing sample and expose those fields.

## Builder proposal

```diff
--- a/tools/popin.gd
+++ b/tools/popin.gd
@@
         var whole := far_gone.filter(func(g): return g[1] >= 0.5)
+        for g in whole:
+            print("POPIN distance opacity drop id population ", g)
```

Diagnostic only. No measured replacement timing. Do not forgive a visible missing frame.

Next — red_portlessons_sound.md.
