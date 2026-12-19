# `streets`

*Measured on Apple Silicon Mac (plain Python 3), at commit `a603b9ec5`.*

## The question

Why does `streets` (`python3 tools/check_streets.py`, 43 h red in `STATUS.md`) fail with 19 errors (`0 neighbourhoods in 0 places`)?

## Still red?

**Yes — red at `a603b9ec5`** (`< 1 s` on Apple Silicon Mac):
```text
  FAIL place capitol has no neighbourhood
  FAIL place coldacre has no neighbourhood
  FAIL place college has no neighbourhood
  FAIL place downtown has no neighbourhood
  FAIL place east_side has no neighbourhood
  FAIL place farm_town has no neighbourhood
  FAIL place industry has no neighbourhood
  FAIL place lake_town has no neighbourhood
  FAIL place mill_town has no neighbourhood
  FAIL place north_east has no neighbourhood
  FAIL place north_side has no neighbourhood
  FAIL place north_west has no neighbourhood
  FAIL place out_roads has no neighbourhood
  FAIL place oxgate_edge has no neighbourhood
  FAIL place pennow has no neighbourhood
  FAIL place quarry_town has no neighbourhood
  FAIL place race_oval has no neighbourhood
  FAIL place sallet has no neighbourhood
  FAIL place south_side has no neighbourhood
STREETS: 0 neighbourhoods in 0 places, 4 brands with a founding
STREETS: FAIL (19)
```

## Expected and actual

- **Expected**: `STREETS: PASS` (every district, village, and town in `mods/base/lore/city.json` has at least one valid neighbourhood entry in `mods/base/lore/streets.json`, and all brand foundings match `city.md`).
- **Actual** (at `a603b9ec5`): `STREETS: 0 neighbourhoods in 0 places, 4 brands with a founding` -> `STREETS: FAIL (19)`.

## Where it broke

Two commits, layered on top of each other:
1. **`01357bd38`** (Windows 411, 2026-12-16 20:13 — *"kinds, gates_words and lore green: the farm fence, the prison's gate, and a lore entry for the Crossroads"*, matching `STATUS.md`'s 43 h red age): added district `oxgate_edge` to `mods/base/lore/city.json:70` without adding a neighbourhood with `"in": "oxgate_edge"` to `mods/base/lore/streets.json`.
2. **`d2d9e075e`** (Windows 473, 2026-12-18 11:33 — *"The city's and the streets' lore in American English"*): renamed the top-level JSON key `"neighbourhoods"` in `mods/base/lore/streets.json:58` to `"neighborhoods"`, while `tools/check_streets.py:49` still reads `d.get("neighbourhoods", [])`.

## The smallest way to see it

```sh
python3 tools/check_streets.py
```
Takes < 1 s.

## The cause (**shown**)

1. **Key spelling mismatch (`mods/base/lore/streets.json:58` vs `tools/check_streets.py:49`)**:
   - `streets.json:58` now uses `"neighborhoods": [...]` (American English, commit `d2d9e075e`).
   - `tools/check_streets.py:49` reads `for n in d.get("neighbourhoods", []):` (British spelling), so `hoods` is always `[]` and every single place fails.
2. **Missing neighbourhood for `oxgate_edge` (`mods/base/lore/streets.json`)**:
   - Measured in Python with `"neighborhoods"` mapped to `"neighbourhoods"`, all 47 existing neighbourhoods and all 4 brands pass, leaving exactly **1** remaining failure:
     ```text
       FAIL place oxgate_edge has no neighbourhood
     STREETS: 47 neighbourhoods in 18 places, 4 brands with a founding
     STREETS: FAIL (1)
     ```
   - `mods/base/lore/city.json:70` defines `oxgate_edge` ("the Crossroads"), added in `01357bd38`, with no matching `"in": "oxgate_edge"` entry in `mods/base/lore/streets.json`.

## A fix (diff, not applied)

1. In `tools/check_streets.py:49`, read `"neighborhoods"` (falling back to `"neighbourhoods"` so any mod using either spelling still works).
2. In `mods/base/lore/streets.json`, add a neighbourhood entry for `oxgate_edge` (the Crossroads, matching `city.json:70` and `docs/towns/oxgate.md`; wording is walaby's to revise as `city.json:70` notes).

```diff
--- a/tools/check_streets.py
+++ b/tools/check_streets.py
@@ -46,7 +46,7 @@ def main(argv):
             plans[k["id"]] = k
         for k in d.get("survivals", []):
             survivals[k["id"]] = k
-        for n in d.get("neighbourhoods", []):
+        for n in d.get("neighborhoods") or d.get("neighbourhoods", []):
             old = next((h for h in hoods if h["id"] == n["id"]), None)
             if old:
                 old.update(n)
--- a/mods/base/lore/streets.json
+++ b/mods/base/lore/streets.json
@@ -538,6 +538,16 @@
       "civic": [ { "kind": "market", "name": "the Sale Yard", "built": 1921 } ],
       "shops": "The co-op shed: feed, fencing, boots.",
       "oddities": [ { "what": "The silo is the tallest thing for twelve miles.", "why": "The co-operative built it in 1924 to stop selling grain at the dealers' price." } ],
-      "story": "The market moved off the Street into a yard of its own in 1921. The farmers' co-operative built the silo beside it, and everything since has been put up by the same committee." }
+      "story": "The market moved off the Street into a yard of its own in 1921. The farmers' co-operative built the silo beside it, and everything since has been put up by the same committee." },
+
+    { "id": "crossroads_strip", "name": "the Crossroads", "in": "oxgate_edge", "side": "middle", "by": ["farm_road"],
+      "built": [1968, 1994], "era": "interstate", "builder": { "kind": "developer", "name": "the county, and the highway's merchants" }, "plan": "strip",
+      "homes": "a strip of shopping centers, the county hospital, Main Street out to the highway, and an enclosed mall with half its parking empty",
+      "tore_down": "two farmsteads and an orchard along the four-lane widening",
+      "survives": [ { "what": "the old Main Street stone bridge approach", "from": "towns", "as": "as_built", "why": "Main Street still meets the four-lane highway on its old line." } ],
+      "civic": [ { "kind": "hospital", "name": "Oxgate County Hospital", "built": 1974 } ],
+      "shops": "Strip plazas along the highway and the half-empty Crossroads mall.",
+      "oddities": [ { "what": "A mall built for a boom sits with half its parking lot fenced off.", "why": "The highway bypassed downtown Oxgate, then online trade hollowed out the mall too." } ],
+      "story": "When the four-lane highway cut past Oxgate's edge in the late sixties, the county put its hospital at the crossroads and developers lined the strip with plazas and a mall." }
   ]
 }
```

## What you did not check

- Did not apply the diff or run `python3 tools/check_streets.py --break=streets` after applying (also check `core/lore.gd` and `mods/base/lore/README.md` if anything else reads `"neighbourhoods"` vs `"neighborhoods"`).
