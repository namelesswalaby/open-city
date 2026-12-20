# Antagonistic Code Review — Round 18: Harm Recorder & Harm Ladder (`Windows 496`, Item `621`) vs. `DEVLOG.md` & `tools/harm_ladder.gd`

*Rule 6 Execution Notice: Godot was **not** run during this audit (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and data at `main` (`c9157b601`), `[MODELED]` with explicit arithmetic, or marked `[UNCHECKED]` where headless execution is required.*

**Single Question Audited (`USE_6_review.md` §1 — Recent Push vs. `DEVLOG.md`):** Does `Windows 496` (the god-mode harm recorder and harm ladder, item `621`: `core/harm_recorder.gd`, `core/combat.gd:416-470`, and `tools/harm_ladder.gd`, which directly drives item `622`'s wanted-level tuning targets) accurately measure time from full health to death, damage per second while hit, hit damage modifiers, and shooter attribution as claimed in `DEVLOG.md:73588-73626`?

## Findings (Ordered Worst First)

### R18-1 (P0, `shown`): `shadow` and `since_full` never reset when wanted `level` changes — inflating `DEVLOG.md:73607`'s Level 3 `"Full to dead"` by `3x` (`8.6 s` instead of `~2.7 s`) and poisoning item `622`'s `TARGETS` gate
- **Evidence:**
  - `core/harm_recorder.gd:83-85` initializes `shadow[peer] = full` and `since_full[peer] = _now()` **only once** (`if not shadow.has(peer):`), and resets them **only when `died` is `true`** (`lines 100-102`) `[READ core/harm_recorder.gd:83-103]`.
  - When a player's wanted level changes, `_physics_process` (`lines 57-61`) and `record` (`lines 77-79`) update `_level[peer] = [level, _now()]` **without resetting `shadow[peer]` or `since_full[peer]`** `[READ core/harm_recorder.gd:57-62, 76-86]`.
  - Trace what happened in `Windows 496`'s own 7-minute `--harmladder` run (`tools/harm_ladder.gd:46-59`, `DEVLOG.md:73605-73614`):
    1. `DEVLOG.md:73613` notes: *"Levels one and two do not shoot; their only rows were falls from the check putting the player back at the spawn."* `[READ DEVLOG.md:73613]`
    2. That spawn fall at Level `1` (`t ≈ 2 s`) set `since_full[1] = 2.0` and chipped `shadow[1]` below `100` without killing the player (`died == false`), leaving `since_full[1]` frozen at `2.0 s` across `40 s` of Level `1` and `40 s` of Level `2` (`~82 s` of idle elapsed time!) `[READ tools/harm_ladder.gd:46-55]`, `[MODELED]`.
    3. When Level `3` opened fire at `t ≈ 86 s`, the **first shadow death at Level `3`** started from already-depleted `shadow[1]` and recorded `from_full_s = 89.0 - 2.0 = 87.0 s`! Averaging one polluted `87.0 s` death with `13` normal `~2.6 s` deaths gives **`(87.0 + 13 * 2.6) / 14 = 8.63 s`** — reproducing the anomalous **`8.6 s`** printed in `DEVLOG.md:73607` despite Level `3` dealing `37.7 damage/s` (`100 / 37.7 = 2.65 s` per `100 HP`) and causing `14` deaths in `40 s` (`40 / 14 = 2.86 s` max possible mean!) `[READ DEVLOG.md:73607]`, `[MODELED]`.
    4. Because `tools/harm_ladder.gd:19, 80-83` now enforces `TARGETS := {3: 12.0, 4: 8.0, 5: 5.0, 6: 3.0, 7: 1.5}` against `levels[lv]["to_dead"]`, leaving `since_full` and `shadow` unreset across level transitions corrupts the very metric item `622` tunes against `[READ tools/harm_ladder.gd:19, 78-85]`.
- **Minimal Fix (`core/harm_recorder.gd`):** Reset `shadow[peer] = full` and `since_full[peer] = _now()` whenever `int(lv[0]) != level` (both in `_physics_process` and `record`).

```diff
--- a/core/harm_recorder.gd
+++ b/core/harm_recorder.gd
@@ -58,7 +58,10 @@
 		var level := int(cops.level_of(int(peer)))
 		var lv: Array = _level.get(int(peer), [-1, 0.0])
 		if int(lv[0]) != level:
-			_level[int(peer)] = [level, _now()]
+			_reset_level(int(peer), level) # [NEW]
+
+func _reset_level(peer: int, level: int) -> void: # [NEW]
+	_level[peer] = [level, _now()]
+	var full := float(main.combat.max_health()) if main != null and main.get("combat") != null and main.combat.has_method("max_health") else float(conf["full"])
+	shadow[peer] = full
+	since_full[peer] = _now()
@@ -75,8 +78,7 @@
 			agency = str(cops.row_of(level).get("name", ""))
 	var lv: Array = _level.get(peer, [-1, _now()])
 	if int(lv[0]) != level:
-		lv = [level, _now()]
-		_level[peer] = lv
+		_reset_level(peer, level)
+		lv = _level[peer]
```

### R18-2 (P1, `shown`): `summary()` divides total damage by session-wide `t1 - t0`, collapsing `"damage a second while hit"` across separate chases or open-plus-cover phases
- **Evidence:**
  - `core/harm_recorder.gd:176-177, 186, 200` computes `per_second` (`"damage a second while hit"`) as `float(s["damage"]) / maxf(float(s["t1"]) - float(s["t0"]), 0.5)`, where `t0` is the first hit ever recorded at level `lv` in `rows` and `t1` is the last hit ever recorded at level `lv` `[READ core/harm_recorder.gd:168-202]`.
  - If a tester plays a 20-minute session where they reach Level `3` at `t = 40 s` (`100` damage over `3 s`), drop or raise stars for `10 minutes`, and pass through Level `3` again at `t = 643 s` (`100` damage over `3 s`) — or if `--harmladder` runs `NOW.md:63`'s two-stage spec (*"stands a god-mode player a minute at each level in the open, then behind a wall"*) in one session — `span` becomes `603 s`, reporting **`0.3 damage a second while hit`** instead of `33.3 damage a second` `[READ NOW.md:63]`, `[MODELED]`.
- **Minimal Fix (`core/harm_recorder.gd`):** Accumulate active combat span per level by capping inter-hit gaps in `summary()` (for example `minf(dt, 5.0)` between consecutive hits at the same level, floored at `0.5 s` per encounter) instead of `t1 - t0` across unrelated encounters.

```diff
--- a/core/harm_recorder.gd
+++ b/core/harm_recorder.gd
@@ -169,13 +169,15 @@
 static func summary(list: Array) -> Array:
 	var by_level: Dictionary = {}
 	for r in list:
 		var lv := int(r["level"])
-		var s: Dictionary = by_level.get_or_add(lv, {"rows": 0, "first": INF, "damage": 0.0, "t0": INF, "t1": -INF, "deaths": [], "sources": {}})
+		var s: Dictionary = by_level.get_or_add(lv, {"rows": 0, "first": INF, "damage": 0.0, "span": 0.0, "last_t": -INF, "deaths": [], "sources": {}}) # [NEW]
 		s["rows"] += 1
 		s["first"] = minf(float(s["first"]), float(r["at_level_s"]))
 		s["damage"] += float(r["damage"])
-		s["t0"] = minf(float(s["t0"]), float(r["time"]))
-		s["t1"] = maxf(float(s["t1"]), float(r["time"]))
+		var rt := float(r["time"]) # [NEW]
+		if is_finite(float(s["last_t"])) and rt >= float(s["last_t"]):
+			s["span"] = float(s["span"]) + minf(rt - float(s["last_t"]), 5.0)
+		s["last_t"] = rt
@@ -183,7 +185,7 @@
 	levels.sort()
 	for lv in levels:
 		var s: Dictionary = by_level[lv]
-		var span := maxf(float(s["t1"]) - float(s["t0"]), 0.5)
+		var span := maxf(float(s["span"]), 0.5)
```

### R18-3 (P1, `shown`): `combat._hurt_player` returns for god mode BEFORE melee guard (`lines 433-446`), contradicting `core/harm_recorder.gd:9`, and drops all bleed/afterburn (`_cuts`, `_bleed`)
- **Evidence:**
  - `core/harm_recorder.gd:8-10` explicitly documents: *"With this recorder every hit that god mode turns away is still worked out (the guard's share of a blow from in front, as core/combat.gd takes it; not the body part's extra, which would cut and mark the body) and taken off a shadow health"* `[READ core/harm_recorder.gd:8-11]`.
  - In `core/combat.gd:419-447`, the god-mode branch (`lines 419-424`) calls `main.harm_recorder.record(peer, amount, by, info)` and **returns at line `424`**, **nine lines before** the melee block reduction (`lines 433-446`: `amount *= float(guard.get("takes", 0.25))`) ever executes `[READ core/combat.gd:419-447]`.
  - Returning at line `424` also skips `_cuts[peer]` (`lines 448-450`, weapon `"bleeds"` afterburn such as `Windows 497`'s flamethrower), meaning `harm_recorder.gd:107`'s `if info.has("bleeding"): return ["bleeding", -1.0]` branch is dead code for any wound inflicted while god mode is on `[READ core/combat.gd:448-450, 465-467]`, `[READ core/harm_recorder.gd:107-108]`.
- **Minimal Fix (`core/combat.gd`):** Move the god-mode `harm_recorder.record` + `return` block down to line `447` (immediately after the melee guard check and before `p.shove` / `hit_body` / `_cuts`).

### R18-4 (P2, `shown`): `_source()` misattributes police cruiser gunfire (`police.gd:1399`) to seated NPCs, and `tools/harm_ladder.gd:86-87` passes its CSV check on stale same-day log files
- **Evidence:**
  - `mods/base/scripts/police.gd:1399, 1407` fires cruiser rounds from `from = car.global_position + Vector3.UP * 1.5` `[READ mods/base/scripts/police.gd:1399-1408]`.
  - `core/harm_recorder.gd:122-129` searches `["npcs", "vehicles"]` for the node closest to `from` within `near_source` (`4.0 m`) `[READ core/harm_recorder.gd:120-135]`. Because crew NPCs riding inside `car` sit near `car.global_position + Vector3.UP * 0.6..1.0` (closer to `car.global_position + Vector3.UP * 1.5` than `car.global_position` itself!), cruiser shots are attributed to an officer's `def_id` instead of `"base:police_car (police)"`.
  - In `tools/harm_ladder.gd:85-87`, the CSV verdict checks `lines > 1` on `user://logs/harm_%s.csv` without comparing against the line count before `run()` began — which `DEVLOG.md:73618` itself observed failing to bite during `--harm-break=off` when a file from an earlier run that day was already on disk `[READ tools/harm_ladder.gd:85-87]`, `[READ DEVLOG.md:73618]`.
- **Minimal Fix (`tools/harm_ladder.gd`):** Record `lines_before` at line `43` and assert `lines > maxi(1, lines_before)` at line `87`.

## What Was Not Checked
- Live `TARGETS` pass/fail numbers across Levels `3–7` in `godot --headless -- --host --harmladder` once `R18-1` resets `since_full` and `shadow` per level `[UNCHECKED]`.
