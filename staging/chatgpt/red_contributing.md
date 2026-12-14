# contributing | Why are 29 catalog references missing?

## Sweep evidence · 48416465

Expected `^CONTRIBUTING: PASS` (sweep pattern). First failure or timeout below. Recorded duration 10 s.

```text
R1 tools/aboard_leave.gd is not named in CONTRIBUTING.md
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/check_contributing.py
```

Last earlier green sweep f79cf0db, first red 7e6dd5e1.

Changes to docs/testing_catalog.md in that interval — 08ff8a8c, 7eca27bf.

Sweep registry changes in range include 7e6dd5e1, 2bc0f567, 08ff8a8c, 7eca27bf, 33185995, 17ad51a5, 6d0ad22a and 17e7869b.

## Diagnosis

Shown. tools/check_contributing.py:58–61 reads three documents together. Fifteen filenames and fourteen check references are absent. Barks and traits share their switches with guest runs. Restore the entries in the test catalog.

## Builder proposal

```diff
--- a/docs/testing_catalog.md
+++ b/docs/testing_catalog.md
@@
+Session checks
+* tools/aboard_leave.gd --aboardleave, tools/barks.gd --barks (also guest), tools/traits.gd --traits (also guest)
+* tools/court.gd --court, tools/hudbars.gd --hudbars, tools/kept.gd --kept
+* tools/lockdown.gd --lockdown, tools/perimeter.gd --perimeter, tools/rungseven.gd --rungseven
+* tools/shootout.gd --shootout, tools/spike.gd --spike, tools/step_cost.gd --stepcost
+* Supporting tools include tools/step_systems.gd, tools/make_beam_sound.py and tools/make_lockon_sound.py.
```

Proposed hunk only. No edited build or negative control was run.

## Proved

Tested at `0ca06139` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Positive and negative results observed.** The added catalog entries satisfy the reference scan. The unchanged catalog reproduces the missing entries.

**candidate · PASS · 6.36 s**

```text
$ python3 tools/check_contributing.py
CONTRIBUTING: PASS
```

**original · FAIL · 6.49 s**

```text
$ python3 tools/check_contributing.py
R1 tools/aboard_leave.gd is not named in CONTRIBUTING.md
R1 tools/barks.gd is not named in CONTRIBUTING.md
R1 tools/court.gd is not named in CONTRIBUTING.md
R1 tools/hudbars.gd is not named in CONTRIBUTING.md
R2 the sweep's check stepcost (--stepcost) is not named in CONTRIBUTING.md
R2 the sweep's check shootout (--shootout) is not named in CONTRIBUTING.md
CONTRIBUTING: FAIL (29)
```

Trial diff

```diff
--- a/docs/testing_catalog.md
+++ b/docs/testing_catalog.md
@@ -1,2 +1,9 @@
 # Testing catalog
+
+Session checks
+* tools/aboard_leave.gd --aboardleave, tools/barks.gd --barks (also guest), tools/traits.gd --traits (also guest)
+* tools/court.gd --court, tools/hudbars.gd --hudbars, tools/kept.gd --kept
+* tools/lockdown.gd --lockdown, tools/perimeter.gd --perimeter, tools/rungseven.gd --rungseven
+* tools/shootout.gd --shootout, tools/spike.gd --spike, tools/step_cost.gd --stepcost
+* Supporting tools include tools/step_systems.gd, tools/make_beam_sound.py and tools/make_lockon_sound.py.
```

Next — red_crowd_cap.md.
