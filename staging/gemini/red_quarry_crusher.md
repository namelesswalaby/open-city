# `quarry_crusher`

*Measured on Apple Silicon Mac, headless Godot 4.7.2, at commit `ce195ea52`.*

## The question

Why does `quarry_crusher` (`--host --quarrycrusher`) fail P1 (`the buildings ... are Crusher: Crusher, LoadingBank`)?

## Still red?

**Yes — red at `ce195ea52`** (`47s` on Apple Silicon Mac, headless Godot 4.7.2):
```text
QUARRY CRUSHER ok: P1 the block scene res://mods/base/blocks/quarry_crusher.tscn is read, its name The Crusher
QUARRY CRUSHER FAIL: P1 the buildings (level ground and a far box each) are Crusher: Crusher, LoadingBank
... (all other 16 P1/P2/P3 verdicts PASS)
QUARRY: FAIL (1)
```

## Expected and actual

- **Expected**: `QUARRY: PASS` (the block scene's padded buildings match `wanted` in `tools/quarry_works.gd:92`).
- **Actual** (at `ce195ea52`):
  ```text
  QUARRY CRUSHER FAIL: P1 the buildings (level ground and a far box each) are Crusher: Crusher, LoadingBank
  QUARRY: FAIL (1)
  ```

## Where it broke

Exact commit: **`7392b5fdc`** (Windows 344, 2026-12-15 07:39 — *"The quarry siding gets level ground under it; `landsolid` is down to one place"*, matching `STATUS.md`'s 3-day age).

`git log -n 2 --oneline -- mods/base/blocks/quarry_crusher.tscn tools/make_quarry_works.py`:
- `7392b5fdc` Windows 344 (2026-12-15 07:39): removed `metadata/pad = false` from `LoadingBank` in `mods/base/blocks/quarry_crusher.tscn` and changed `tools/make_quarry_works.py:294` from `False` to `True` (`# a pad under it: the land falls 0.54 m at the track's north end (landsolid, Windows 344)`).
- `tools/quarry_works.gd` was not updated in that commit.

## The smallest way to see it

```sh
timeout 600 godot --headless --path . -- --host --quarrycrusher
```
Takes ~47 s on Apple Silicon Mac.

## The cause (**shown**)

This is an **outdated expectation in `tools/quarry_works.gd:92`** after an intentional game fix (`7392b5fdc`):
- `core/block_scene.gd` puts every piece without `metadata/pad = false` into `block["buildings"]` so the ground builder cuts a level pad under it.
- Windows 344 (`7392b5fdc`) intentionally gave `LoadingBank` a level pad because the ground falls `0.54 m` under the north end of the siding (fixing `landsolid`).
- `tools/quarry_works.gd:92` still asserts `wanted = ["Crusher"]` (and line 11's comment still says `not ... the bank`), so it fails solely because `LoadingBank` now rightly has a pad.

## A fix (diff, not applied)

Update `tools/quarry_works.gd:11` and `:92` so `quarry_crusher` expects `["Crusher", "LoadingBank"]` (matching Windows 344's intentional pad while still catching any unexpected padded piece and keeping `--quarry-fat` failing on P3).

```diff
--- a/tools/quarry_works.gd
+++ b/tools/quarry_works.gd
@@ -8,7 +8,7 @@ extends Node
 ## Reads the block scene the city's way (core/block_scene.gd), stands its pieces high over the
 ## city on a patch of ground of its own, and checks:
 ##   P1 (all) the scene is read under its name; its buildings are the ones listed (and not the road,
-##      the deck, the gateway, the bank, the wagons, the lorries or a fence piece); no streets and no
+##      the deck, the gateway, the wagons, the lorries or a fence piece); no streets and no
 ##      pavement ring; its things installed; the base map's square holds it;
 ##   P2 the gate: every fence piece solid; the gateway open between its posts; the hut's front
 ##      solid, its door shut; the weighbridge's deck at 0.3 m; a car driven along the haul road from
@@ -89,7 +89,7 @@ func run(m: Node) -> void:
 	var bname: String = {"gate": "quarry_gate", "crusher": "quarry_crusher", "yard": "quarry_yard"}[kind]
 	var title: String = {"gate": "The Quarry Gate", "crusher": "The Crusher", "yard": "The Lorry Yard"}[kind]
 	var square: Array = {"gate": [74, 54], "crusher": [74, 53], "yard": [74, 55]}[kind]
-	var wanted: Array = {"gate": ["Hut"], "crusher": ["Crusher"], "yard": ["Shed", "Workshop"]}[kind]
+	var wanted: Array = {"gate": ["Hut"], "crusher": ["Crusher", "LoadingBank"], "yard": ["Shed", "Workshop"]}[kind]
 	var scene := "res://mods/base/blocks/%s.tscn" % bname
 	var block: Dictionary = BlockScene.read(scene)
 	_say(not block.is_empty() and str(block.get("name", "")) == title, "P1 the block scene %s is read, its name %s" % [scene, block.get("name", "?")])
```

## What you did not check

- Did not apply the diff or run `--quarrycrusher --quarry-fat` (or `--quarrygate` / `--quarryyard`).
