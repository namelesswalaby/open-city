# sound_files | Is the siren orphan the only audio inventory issue?

## Sweep evidence · 48416465

Expected `^SOUND_FILES: PASS` (sweep pattern). First failure or timeout below. Recorded duration 2 s.

```text
  FAULT F2 orphan: mods/base/sounds/siren_containment.wav is named by no data file or script (give it a use, delete it, or put it in KEPT with why)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
python3 tools/sound_files.py
```

Last earlier green sweep d0ed0867, first red f79cf0db.

Changes to tools/sound_files.py in that interval — none.

Base sounds changed at 332c7896 and f835c298.

## Diagnosis

No. tools/sound_files.py:47,61,202 separates unused files, maker attribution and credits. tools/sounds.py:90–97 lists categories, which cannot prove provenance. Eight faults in total. Missing attributions include vtol_ducted, armored_diesel, inboard_v8, place_river_wharf, siren_containment and tiller_skiff. The beam_hum credit also fails. Keep unresolved provenance visible.

## Builder proposal

```diff
--- a/tools/sound_files.py
+++ b/tools/sound_files.py
@@
+    # Emit a distinct inventory for resolving maker records before --write.
+    for issue in faults:
+        if "no maker" in str(issue):
+            print("Maker needed", issue)
```

Diagnostic only. No invented attribution or deletion. Resolve sources from original imports, then regenerate credits and verify every reference.

## Proved

Tested at `969cbad0` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Refuted as a sufficient fix.** The candidate failed. Reporting missing makers cannot supply absent credits. Keep the inventory failing until each source has verifiable attribution. Do not invent a maker or silently remove the orphan.

**candidate · FAIL · 0.42 s**

```text
$ python3 tools/sound_files.py
  FAULT F2 orphan: mods/base/sounds/siren_containment.wav is named by no data file or script (give it a use, delete it, or put it in KEPT with why)
  FAULT F3 no maker: mods/base/sounds/armored_diesel.wav; no tools/make_*.py names it (add it to MAKERS, or credit its maker)
  FAULT F3 no maker: mods/base/sounds/inboard_v8.wav; no tools/make_*.py names it (add it to MAKERS, or credit its maker)
  FAULT F3 no maker: mods/base/sounds/place_river_wharf.wav; no tools/make_*.py names it (add it to MAKERS, or credit its maker)
Maker needed F3 no maker: mods/base/sounds/tiller_skiff.wav; no tools/make_*.py names it (add it to MAKERS, or credit its maker)
Maker needed F3 no maker: mods/base/sounds/vtol_ducted.wav; no tools/make_*.py names it (add it to MAKERS, or credit its maker)
SOUND_FILES: FAIL
```

**original · FAIL · 0.39 s**

```text
$ python3 tools/sound_files.py
  FAULT F2 orphan: mods/base/sounds/siren_containment.wav is named by no data file or script (give it a use, delete it, or put it in KEPT with why)
  FAULT F3 no maker: mods/base/sounds/armored_diesel.wav; no tools/make_*.py names it (add it to MAKERS, or credit its maker)
  FAULT F3 no maker: mods/base/sounds/inboard_v8.wav; no tools/make_*.py names it (add it to MAKERS, or credit its maker)
  FAULT F3 no maker: mods/base/sounds/place_river_wharf.wav; no tools/make_*.py names it (add it to MAKERS, or credit its maker)
  FAULT F3 no maker: mods/base/sounds/vtol_ducted.wav; no tools/make_*.py names it (add it to MAKERS, or credit its maker)
  FAULT F3 no credit: mods/base/sounds/beam_hum.wav has no line in docs/credits.md (run python3 tools/sound_files.py --write)
SOUND_FILES: FAIL
```

Trial diff

```diff
--- a/tools/sound_files.py
+++ b/tools/sound_files.py
@@ -206,2 +206,5 @@
           % (len(disk), named, len(have_by), len(KEPT), len(notes), len(faults)))
+    for issue in faults:
+        if "no maker" in str(issue):
+            print("Maker needed", issue)
     print("SOUND_FILES: %s" % ("FAIL" if faults else "PASS"))
```

Next — red_squarejoins.md.
