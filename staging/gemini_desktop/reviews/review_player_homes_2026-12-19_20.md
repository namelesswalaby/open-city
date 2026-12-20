# Antagonistic Code Review — Round 20: Player Homes, Beds, Chests, Berths, Wardrobe & Moving Houseboat (`core/home*.gd`, `core/wardrobe.gd`)

*Rule 6 Execution Notice: Godot was **not** run during this audit (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and data at `main` (`c9157b601`), `[MODELED]` from deterministic state transitions, or marked `[UNCHECKED]` where two-peer runtime verification is required.*

**Single Question Audited (`USE_6_review.md` §3 — System Rotation Extended Subsystem):** How do player homes (`core/home.gd`), beds (`core/home_bed.gd`), chests (`core/home_chest.gd`), vehicle berths (`core/home_berth.gd`), wardrobes (`core/wardrobe.gd`), and moving houseboats (`core/home_hull.gd`) break under furniture proximity, hull respawns, multi-home/moved-home berths, seated vehicle intrusion, and undo (`Z`) interactions?

*(Note: `NOW.md` items `680` frozen prop on moving houseboat and `689` deferred houseboat attach wake/berth join order are already queued from Rounds 1 and 3 and are excluded below.)*

## Findings (Ordered Worst First)

### R20-1 (P1, `shown`): `Wardrobe` omits `nearest_mark` priority (`REACH = 2.0 m` vs. `1.3 m`) — hijacking `<use>` at adjacent beds/chests — and caches dead `_marks[pid]` references forever after a houseboat hull respawn
- **Evidence:**
  - In `core/home.gd:328-338`, `nearest_mark(pid, at, [BedMark, ChestMark, WardrobeMark], REACH)` was built specifically *"So a bed and a chest side by side never both answer the use key"* `[READ core/home.gd:328-338]`. Both `HomeBed._bed_prompt` (`core/home_bed.gd:309`, `REACH = 1.3`) and `HomeChest._process` (`core/home_chest.gd:268`, `REACH = 1.3`) guard their prompt and `<use>` key on `nearest_mark(...) == BedMark` / `ChestMark` `[READ core/home_bed.gd:37, 308-310]`, `[READ core/home_chest.gd:27, 267-269]`.
  - In `core/wardrobe.gd:31, 303-317`, `Wardrobe._wardrobe_prompt()` uses a wider `REACH := 2.0` and **never calls `nearest_mark(...)`** `[READ core/wardrobe.gd:31, 303-318]`. Inside any compact cabin, cottage, or houseboat where the wardrobe stands within `2.0 m` of the bed or chest, pressing `<use>` at the bed or chest **simultaneously fires `Wardrobe.open_screen()`** (popping open the modal wardrobe UI and locking `Net.ui_open = true`) alongside lying down or stashing an item `[MODELED]`.
  - Worse, `Wardrobe._mark_of(pid)` (`core/wardrobe.gd:45, 320-330`) caches `_marks[pid]` once (`if not _marks.has(pid):`) and ends with `return m if is_instance_valid(m) else null` `[READ core/wardrobe.gd:45, 320-331]`. Whenever a moving home (`wend_houseboat`) respawns its hull (`Home.stand_hull` / `Home.attach` at `core/home.gd:234-266`, e.g. after being wrecked or sunk), the old `"Home"` child node is freed (`places[pid]["node"].queue_free()`). Because `_marks.has(pid)` remains `true` while `is_instance_valid(_marks[pid])` is `false`, **`_mark_of(pid)` returns `null` permanently for the rest of the session**, making the houseboat's wardrobe unusable!
- **Minimal Fix (`core/wardrobe.gd`):** Use `main.homes.mark_of(pid, WardrobeMark)` (stored on `places[pid]["marks"]`, which resets automatically on `attach`) and check `main.homes.nearest_mark(pid, me.global_position, [BedMark, ChestMark, WardrobeMark], REACH) == WardrobeMark`.

```diff
--- a/core/wardrobe.gd
+++ b/core/wardrobe.gd
@@ -24,6 +24,8 @@
 
 const Controls := preload("res://core/controls.gd")
+const BedMark := preload("res://core/homes/bed.gd") # [NEW]
+const ChestMark := preload("res://core/homes/chest.gd") # [NEW]
 const WardrobeMark := preload("res://core/homes/wardrobe.gd")
@@ -303,8 +305,8 @@
 	if me != null and me.get("vehicle") == null and main.homes != null:
 		var pid: String = main.homes.inside_which(me.global_position)
 		if pid != "":
-			var mark: Node3D = _mark_of(pid)
-			near = mark != null and mark.global_position.distance_to(me.global_position) < REACH
+			near = main.homes.nearest_mark(pid, me.global_position, [BedMark, ChestMark, WardrobeMark], REACH) == WardrobeMark # [NEW]
```

### R20-2 (P1, `shown`): `HomeBerth` keys saved `"berths"` only by bare `berth_name` (colliding across homes), uses `main.ground()` under built pads, and spawns kept boats without draft offset
- **Evidence:**
  - In `core/home_berth.gd:164-166`, `try_keep` writes `list[berth] = {"id": str(v.def_id), "color": ...}` into `rec["berths"]` keyed solely by `berth` (e.g. `"drive"` or `"bay"`), **without `pid` (`place_id`)** `[READ core/home_berth.gd:163-168]`.
  - When `base:homes_each > 1` (`core/home.gd:21-22`), `_on_joined` (`core/home_berth.gd:259-271`) iterates `for pid in main.homes.owned(rec):` and stands the **exact same vehicle in every owned home that shares that berth name**, while parking a second car at Home B overwrites Home A's saved car `[READ core/home_berth.gd:259-271]`, `[MODELED]`.
  - In `_stand` (`core/home_berth.gd:219-222`):
    1. Land vehicles set `at.y = main.ground(Vector3(at.x, 0.0, at.z)).y + 0.6` (`city.height()`, raw terrain) rather than `maxf(mark.global_position.y, main.city.stand_on(mark.global_position + Vector3.UP * 1.5).y) + 0.6`, dropping cars beneath elevated driveways, piers, or block slabs `[READ core/home_berth.gd:219-222]`.
    2. Kept boats (`kind_of(def) == "boat"`) spawn at raw `mark.global_position.y` without subtracting `float(b["draft"]) + float(b["hull"][0].y)` (unlike `HomeHull.berth_xform` at `core/home_hull.gd:62-65`), causing buoyancy pop on spawn `[READ core/home_berth.gd:219-222]`, `[READ core/home_hull.gd:60-66]`.
- **Minimal Fix (`core/home_berth.gd`):** Key `rec["berths"]` by `pid + "/" + berth` (falling back to bare `berth` when loading legacy saves for the player's primary `rec["home"]`), and apply `city.stand_on` / boat draft in `_stand`.

### R20-3 (P1, `shown`): `HomeHull` snaps the houseboat back to its mooring while passengers (`hull.riders`) or cabin visitors (`aboard`) are inside, and `Home._put_out` fails to eject seated vehicle intruders on the host
- **Evidence:**
  - In `core/home_hull.gd:109-110` (`try_return`) and `182-183` (auto-return `0.5 s` after the owner leaves or gives up the home), `HomeHull` checks only `int(hull.driver_id) == 0` — **never checking `hull.riders` (passenger seats) or non-owner players standing inside/on deck (`body.aboard == hull.name`)** `[READ core/home_hull.gd:108-111, 178-184]`. When an owner disconnects mid-voyage with friends aboard, `put_back(pid)` instantaneously teleports the hull and everyone standing in it back across the map to the mooring (and strands any `hull.riders` peer if `stand_hull` replaces the hull).
  - In `core/home.gd:486-502`, `_put_out()` checks `is_inside(pid, body.global_position)` every `0.1 s` for locked homes and moves intruders to `out` via `body.global_position = out` + `body.teleport.rpc_id(peer, out)` **without clearing `body.vehicle` (`clear_driver()` / `drop_rider(peer)`) on the host first** `[READ core/home.gd:486-502]`. If a stranger rides a motorcycle or car into a locked home's `InsideMark`, the host's vehicle physics keeps snapping `body` back to the vehicle seat inside the home during the RPC round-trip (incrementing `put_out_count` repeatedly and making `player.teleport` invoke `_use()` and `request_exit` at `core/player.gd:2088, 3435-3436`) `[READ core/player.gd:2082-2097, 3432-3437]`.
- **Minimal Fix (`core/home.gd`, `core/home_hull.gd`):** In `Home._put_out()`, eject `peer` on the host (`v.clear_driver()` / `v.drop_rider(peer)`) before teleporting; in `HomeHull` auto-return (`line 182`), wait until no living player has `aboard == String(hull.name)` or sits in `hull.riders`.

### R20-4 (P2, `shown`): `HomeChest.try_take` pushes withdrawn chest items onto the `Z`-key `spawned_by` undo stack (permanently deleting saved items on undo), and `try_put` drops custom `color` and welds
- **Evidence:**
  - In `core/home_chest.gd:174-186`, `try_take` decrements the item's count in `rec["chest"]`, spawns the prop in front of the owner, and appends `node` to `main.spawned_by[peer]` `[READ core/home_chest.gd:174-188]`.
  - If the owner then presses `Z` (`main.request_undo`, expecting to undo an earlier Q-menu prop or accidentally tapping undo), `main.request_undo` calls `node.queue_free()` **without restoring `{id, n + 1}` to `rec["chest"]`**, permanently destroying their stored item `[MODELED]`.
  - Conversely, `try_put` (`core/home_chest.gd:132-138`) saves only `{"id": id, "n": ...}` (discarding any custom `color` metadata on the prop) and calls `e.queue_free()` without breaking active `Prop` weld joints first `[READ core/home_chest.gd:132-138]`.
- **Minimal Fix (`core/home_chest.gd`, `core/main.gd`):** Mark chest-withdrawn props `node.set_meta("from_chest", pid)` `[NEW]` (or exclude them from `Z`-undo unless returned to `rec["chest"]`), and call `main._unweld_all(e)` before `e.queue_free()` in `try_put`.

## What Was Not Checked
- `godot --headless -- --host --home`, `--homedoor`, `--bedchest`, `--homeberth`, `--wardrobe`, and `--houseboat` regression runs after applying the fixes above `[UNCHECKED]`.
