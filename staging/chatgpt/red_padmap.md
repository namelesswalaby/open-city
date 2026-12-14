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

Next — red_places.md.
