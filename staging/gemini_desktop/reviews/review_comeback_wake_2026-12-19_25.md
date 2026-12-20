# Antagonistic Review — Round 25 (Kind 4: `"core": true` Check `comeback` & `home` vs. `mods/base/scripts/wake_places.gd`)

*Rule 6 Execution Notice: Godot was **not** run during this review (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and map/rule files at `main` (`a86c8db96f40a20146e1e93e5bab609ff630b059`), `[MODELED]` with explicit coordinate arithmetic, or tagged `[UNCHECKED]` where runtime execution on the Windows PC is required.*

## Single Review Question

Does the `"core": true` respawn gate `comeback` (`tools/sweep.json:251`, `tools/come_back.gd`) — together with `home` (`tools/sweep.json:377`, `tools/home.gd`) and live arrest/death respawns (`core/main.gd:2255`, `mods/base/scripts/wake_places.gd`, `mods/base/wake/places.json`) — still hold on `main` after item `607` (`wake_places.gd`) landed?

## Summary Verdict

Four newly verified defects (`1` P0, `2` P1, `1` P2; `4` `shown`, `0` `guess`), none queued in `NOW.md`:

1. **`R25-1` (P0, `shown`) — Item `607` (`mods/base/scripts/wake_places.gd`, landed at `DEVLOG.md:73483`) broke BOTH `"core": true` `comeback` (`C3`, `C6` in `tools/come_back.gd:76-83, 100-110`) and `home` (`K8`, `K9` in `tools/home.gd:125, 133-139`) red on `main` because `wake_places.gd` hooks Step 1 (`"player_comes_back"`, reporting `by == "hook"` and overwriting earlier mod listeners) instead of sitting after `home` as a rule-gated default hospital/station wake tier.**
2. **`R25-2` (P1, `shown`) — `wake_places.gd:spot_for()` queries `city.road_segments_near([middle], 100.0)` (which filters strictly by road segment midpoint `<= 100 m`), falling back to square center `(0, 0)` inside solid building meshes when long ways or superblocks have no midpoint within `100 m`, and ignoring `cell["turn"]` (`0..3`) on `4`-street grid blocks.**
3. **`R25-3` (P1, `shown`) — `mods/base/wake/places.json` lists zero police station blocks outside `"base:police_station"` (`oxgate_police_station.glb` is unwired) and omits `base:oxgate_clinic_a1..a2`, remanding every player arrested in Oxgate (`-8 km, +8 km`) `11.3 km` across the region to downtown.**
4. **`R25-4` (P2, `shown`) — `wake_places.gd:85` computes `main.ground(Vector3(flat.x, 0.0, flat.y)) + Vector3.UP` (`city.height`) on unloaded destination squares up to `20 km` away, ignoring elevated `BlockScene` plazas/steps not in the `"ground"` `banks.gd` group.**

## Detailed Findings

### `R25-1` (P0, `shown`) — `wake_places.gd` Hijacks Step 1 (`"player_comes_back"`), Breaking `"core": true` `comeback` (`C3`, `C6`) and `home` (`K8`, `K9`) Red on `main`

- **Evidence:**
  - `[READ core/hooks.gd:69-70, 84-99]` & `[READ mods/base/scripts/wake_places.gd:17-24]` At startup, `Hooks._start_scripts()` instantiates `mods/base/scripts/wake_places.gd`, which subscribes `Hooks.on("player_comes_back", _answer)` **before** `core/main.gd:1614-1618` (`--comeback`) or `--home` starts. Moreover, because `_start_scripts()` sorts `scripts/*.gd` alphabetically (`:90`) and `"The last listener to set it wins"` (`[READ core/main.gd:2251]`), `wake_places.gd` (`w`) executes **after** almost every other mod script (`a..v`) and overwrites any custom mode's `info["at"]` on `"died"` and `"busted"` without checking `info.get("at") != null`.
  - `[READ mods/base/maps/city.json:3, 27, 29, 65, 102-103]` On the default map (`city.json`, `spawn = [0, 1, 6]`), `"K": "base:police_station"` sits at cell `(0, 1)` (`(0, 100)`) and `"A": "base:hospital"` sits at cell `(0, 2)` (`(0, 200)`).
  - `[READ core/main.gd:2249-2275]` `come_back_at(peer, why)` defines 3-tier precedence: (1) `"player_comes_back"` (`last_come_back["by"] = "hook"`), (2) `_home_wake(peer)` (`by = "home"`), (3) `map["spawn"]` (`by = "map"`).
  - `[READ tools/come_back.gd:76-83, 100-110]` (`"core": true` in `[READ tools/sweep.json:251]`):
    - In `C3` (`:76-83`), `come_back.gd` sets `answer_mode = "none"` (so its listener leaves `info["at"]` untouched), kills the guest, and asserts `d3 < 4.0 and main.last_come_back.get("by", "") == "map"`. Because `wake_places._answer` ran first and set `info["at"]` to the sidewalk outside `(0, 200)` (`base:hospital`, `~151 m` from `[0, 1, 6]`), `last_come_back["by"]` is `"hook"` and `d3` is `~151 m` (`>= 4.0 m`) — **`C3` fails**.
    - In `C6` (`:100-110`), `come_back.gd` sets `answer_mode = "none"` and loops `for why in ["died", "busted", "join"]:`, asserting `last_come_back.get("by", "") == "map"` and `d < 0.01` for `"died"` and `"busted"`. `wake_places._answer` answers both `"died"` (`~151 m`) and `"busted"` (`(0, 100)`, `~51 m`) with `by == "hook"` — **`C6` fails**.
  - `[READ tools/home.gd:125, 133-139]` (`[READ tools/sweep.json:377]`):
    - `K8` (`:125`) releases the guest's home (`_home_wake` becomes `null`), kills the guest, and asserts `by == "map"` — `wake_places._answer` sets `by = "hook"` at the hospital — **`K8` fails**.
    - `K9` (`:133-139`) sets `Rules.set_value("base:home_respawn", 0)` (`_home_wake(1)` returns `null`), calls `main.come_back_at(1, "died")`, and asserts `by_off == "map"` — `wake_places.gd:37` sees `main._home_wake(1)` is not a `Vector3` and answers `"hook"` — **`K9` fails**.
  - `[READ DEVLOG.md:64899, 73483-73495]` `comeback` was last recorded passing at `DEVLOG.md:64899`, before `wake_places.gd` landed at `DEVLOG.md:73483`.
- **Minimal Fix (`core/main.gd`, `mods/base/scripts/wake_places.gd`, `mods/base/rules/wake_places.json` `# [NEW]`, `tools/come_back.gd`, `tools/home.gd` — Zero Check Loosening):**
  1. Add a toggleable rule `base:wake_places` (`mods/base/rules/wake_places.json` `# [NEW]`, `"default": true`), and have `wake_places._answer` return immediately when `not bool(Rules.get_value("base:wake_places", true))` or `info.get("at") != null` (so mode/script overrides on `player_comes_back` are never clobbered by `"w"` alphabetical sort order).
  2. Set `Rules.set_value("base:wake_places", false)` during `tools/come_back.gd:run()` (alongside `Rules.set_value("base:respawn_on_click", false)` at `:55`) and `tools/home.gd:run()` so `comeback` (`C1..C6`), `home` (`K1..K10`), and `wake_places` all verify their full contracts without loosening a single distance or `by == "map"` assertion.

### `R25-2` (P1, `shown`) — `spot_for()` Midpoint-Only `road_segments_near(..., 100.0)` Misses Long Perimeter Ways (Dropping Players Inside Superblock Buildings) and Ignores `cell["turn"]`

- **Evidence:**
  - `[READ mods/base/scripts/wake_places.gd:67-85]` `spot_for()` searches `for seg in city.road_segments_near([middle], city.cell_size):` (`within = 100.0 m`). If `road == null`, `flat` remains `Vector2(middle.x, middle.z)` (exact center `(0, 0)` of the square).
  - `[READ core/city_shape.gd:182-214]` `road_segments_near` indexes segments solely by their **midpoint** `_seg_mid[i] = corner_flat(a).lerp(corner_flat(b), 0.5)` and filters `Vector2(_seg_mid[i].x - p.x, _seg_mid[i].y - p.z).length() <= within`.
  - `[MODELED]` On a `300 x 200 m` roadless superblock (`oxgate_hospital_a1..c2`, `more = {"roads": false}` `[READ mods/base/blocks/oxgate_hospital_b1.tscn:12-13]`) bordered by a `Ways` artery whose segment length exceeds `174 m` (`sqrt(100^2 - 50^2) * 2 = 173.2 m`), the road passes `50.0 m` from `middle` while its midpoint lies `> 100.0 m` away; `road_segments_near([middle], 100.0)` returns `[]`, leaving `road = null` and spawning the waking player at `(0, 0)` inside the square's building footprint.
  - `[MODELED]` On a standard `4`-sided grid block (`base:police_station`, `base:hospital`), all `4` surrounding streets have nearest point `q` at `50.0 m` from `middle`. Because line `78` uses strict `< road_d`, the first tied street in `road_segments()` order always wins regardless of `int(city.cells[best].get("turn", 0))`, placing players behind the station's rear yard/garage wall instead of its front door whenever the square is rotated (`turn` 1, 2, or 3).
- **Minimal Fix (`mods/base/scripts/wake_places.gd:70-85`):**
  Search `city.road_segments_near([middle], city.cell_size * 3.0)` so long superblock perimeter ways are included, break `50.0 m` grid ties toward the block's rotated front direction (`Vector2.DOWN.rotated(-PI * 0.5 * int(city.cells[best].get("turn", 0)))`), and when `road == null`, step `46.0 m` toward that front edge rather than spawning at `(0, 0)` inside a building.

### `R25-3` (P1, `shown`) — `places.json` Has Zero Non-Downtown Police Stations (`11.3 km` Cross-Map Arrest Teleport from Oxgate) and Omits Oxgate Clinics

- **Evidence:**
  - `[READ mods/base/wake/places.json:3-4]` `"busted"` lists only `"blocks": ["base:police_station"]` with `"within": 20000`, while `"died"` lists `"base:hospital"` plus `"base:oxgate_hospital_a1..c2"` (omitting `"base:oxgate_clinic_a1"` and `"base:oxgate_clinic_a2"` `[READ mods/base/blocks/oxgate_clinic_a1.tscn:10-12]`).
  - `[READ art/data/oxgate_police_station.json:2-3]` `mods/base/models/oxgate_police_station.glb` exists in the repository, yet no Oxgate, Stanehollow, Damhead, or Branches precinct block is registered in `places.json`. `[MODELED]` A player busted in Oxgate (`(-8000, +8000)`) is `11,314 m < 20,000 m` from `(0, 0)`, teleporting them `11.3 km` out of Oxgate across the entire region map, whereas a player busted `> 20 km` from the sole station falls back to map spawn.
- **Minimal Fix:**
  Wire Oxgate's municipal police station block into `mods/base/wake/places.json` `"busted.blocks"` as soon as the downtown Oxgate lot block is placed, add `"base:oxgate_clinic_a1"` and `"base:oxgate_clinic_a2"` if outpatient clinics count for death recovery, and support optional `"points": [[x, y, z], ...]` `# [NEW]` in `places.json` so non-grid stations in scene districts can serve local arrests before dedicated `block_id`s exist.

### `R25-4` (P2, `shown`) — Unloaded-Square `main.ground` Respawn Ignores Elevated `BlockScene` Forecourts Not in `"ground"` Group

- **Evidence:**
  - `[READ mods/base/scripts/wake_places.gd:85]` `spot_for()` returns `main.ground(Vector3(flat.x, 0.0, flat.y)) + Vector3.UP`, which evaluates `city.height(flat.x, flat.y) + 1.0` (`[READ core/main.gd:6200-6202]`).
  - `[READ core/player.gd:3457-3470]` When `teleport.rpc_id(peer, to)` lands on an unloaded square `5–11 km` away, `_restand_on_ground()` only lifts the player onto bodies in the `"ground"` group (`core/blocks/banks.gd`), **not** onto `BlockScene` building/plaza `StaticBody3D` slabs or elevated `Ways` bridge decks that stand above `city.height()`.
- **Minimal Fix (`core/player.gd:3466-3490`):**
  Include static world/plaza floor colliders within `3.0 m` above feet (excluding ceilings `> 2.2 m` with floor below) during `_restand_on_ground()` once the target cell finishes `BlockScene.pieces_more`, so distant `wake_places` teleports onto raised hospital/station plazas never trap feet below a concrete apron.

## What Was Not Checked

- `[UNCHECKED]` Live execution output of `godot --headless --path . -- --host --comeback` paired with `--join=127.0.0.1 --comeback`, and `-- --host --home` paired with `--join=127.0.0.1 --home` on the Windows PC (`Godot` was not run per Rule 6; Claude should run both checks immediately to confirm the `R25-1` red failure and verify the fix).
