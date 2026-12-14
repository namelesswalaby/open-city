# padmap | Which direct mouse input is undocumented?

## Sweep evidence · 48416465

Expected `^PADMAP: PASS` (sweep pattern). First failure or timeout below. Recorded duration 2 s.

```text
PADMAP: bad core/title_desktop.gd:342 reads MOUSE_BUTTON_LEFT itself, and the controls file's "raw" part does not list it
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/padmap.py
```

Last earlier green sweep 4a3d3b80, first red 9b3e4c35.

Changes to mods/base/controls/default.json in that interval — none.

The desktop reader changed at f7efcc8b.

## Diagnosis

Shown. core/title_desktop.gd:342 handles a left click to focus a shortcut and opens it on double click or configured single click. tools/padmap.py:128–142 requires one route or gap. Document a provisional gap rather than inventing a controller binding.

## Builder proposal

```diff
--- a/mods/base/controls/default.json
+++ b/mods/base/controls/default.json
@@
   "raw": {
+    "desktop_shortcut": {"file":"core/title_desktop.gd","inputs":["MOUSE_BUTTON_LEFT"],"what":"Focus or open a desktop shortcut","pad_gap":"Equivalent shortcut activation has not been verified on controller."},
```

Controller play unmeasured. Replace the gap with a route if proven.

## Proved

Tested at `9772344c` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Positive and negative results observed.** The desktop click declaration closes the raw-input coverage gap. Original data fails. This verifies the inventory only. No controller operation was tested.

**candidate · PASS · 0.24 s**

```text
$ python3 tools/padmap.py
PADMAP: PASS (85 actions: 47 on a pad, 26 by another way, 12 not yet; 19 raw inputs in 8 scripts, 9 uses: 6 by another way on a pad, 3 not yet; 64 action names asked for)
```

**original · FAIL · 0.2 s**

```text
$ python3 tools/padmap.py
PADMAP: bad core/title_desktop.gd:342 reads MOUSE_BUTTON_LEFT itself, and the controls file's "raw" part does not list it
PADMAP: FAIL (1 broken rules; 85 actions: 47 on a pad, 26 by another way, 12 not yet; 19 raw inputs in 8 scripts, 8 uses: 6 by another way on a pad, 2 not yet; 64 action names asked for)
```

Trial diff

```diff
--- a/mods/base/controls/default.json
+++ b/mods/base/controls/default.json
@@ -90,2 +90,3 @@
   "raw": {
+    "desktop_shortcut": { "file": "core/title_desktop.gd", "inputs": ["MOUSE_BUTTON_LEFT"], "what": "Focus or open a desktop shortcut", "pad_gap": "Equivalent shortcut activation has not been verified on controller." },
     "about": "What the code listens for outside the actions above: a key or mouse button it reads itself. Each says how a pad does the same (pad_route) or plainly that it cannot yet (pad_gap). tools/padmap.py fails when the code reads one that is not here.",
```

Next — red_places.md.
