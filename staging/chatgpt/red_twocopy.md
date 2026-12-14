# twocopy | Who owns the remaining officer?

## Sweep evidence · 48416465

Expected `^RESULT: PASS` (sweep pattern). First failure or timeout below. Recorded duration 106 s.

```text
CHECK FAIL: ambient life removed when switched off (still about: ["officer at (-19.0, 5.0, 132.0)"]; 0 of the police's own on foot not counted)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
pwsh -NoProfile -File tools/test.ps1 -Godot godot -Port 24805
```

No prior pass in the retained full sweeps. Earliest observed red d7b3c7bc. The introduction is unbounded.

No bounded change interval for core/main.gd.

## Diagnosis

Shown. core/main.gd:4298–4306 exempts only strays and unit crew. The first failure lists an officer while the registered population is zero. Determine whether a detached NPC survived cleanup before adding any exemption. The same log contains independent aircraft and car audio failures.

## Builder proposal

```diff
--- a/core/main.gd
+++ b/core/main.gd
@@
+    for npc in still_about:
+        print("AMBIENT remaining ", npc.name, " owner ", npc.get_parent().name, " queued ", npc.is_queued_for_deletion(), " groups ", npc.get_groups())
```

Diagnostic insertion before line 4306. Ownership, teardown order and remaining subchecks unresolved. No name-only exemption.

Next — red_ways_region.md.
