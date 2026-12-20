# Review 13 (2026-12-19): Multiplayer and the host-decides rule (`core/net.gd`, `core/net_body.gd`, `"any_peer"` RPCs)

*Gemini, use 6 (the antagonist), Round 13. Godot was **not** run for this review (`GEMINI.md` forbids running Godot from Gemini sessions); every claim below is `[READ]` from live code/data at `origin/main` (`dd727dcab`) or marked `[UNCHECKED]`.*

**Kind:** 3 (`USE_6_review.md` §3: system rotation #7, multiplayer: `core/net.gd`, `core/net_body.gd`, `"any_peer"` RPCs, and the host-decides rule in `CLAUDE.md`, excluding `NOW.md` item `684`'s already-queued vehicle `NetBody` interest measurement).

**Question:** Do all `"any_peer"` RPC endpoints and `Net.share` channels across `core/` and `mods/base/` enforce `CLAUDE.md`'s host-decides / hostile-guest rule (`tools/troll.gd`) and protect active occupants and late joiners?

**Read at `origin/main` (`dd727dcab`):**
- `core/net.gd:1-244`, `core/net_body.gd:1-189`
- `mods/base/scripts/races.gd:143-158`
- `core/debug_menu.gd:199-250`
- `core/main.gd:2383-2449, 2617-2626, 5638-5702`
- `mods/base/scripts/police.gd:867-876, 1447-1507, 1840-1846, 2214-2256`
- `mods/base/scripts/talk.gd:196-215`, `mods/base/scripts/people.gd:569-590`, `core/trains.gd:172-194`

## Findings (worst first)

| # | Finding | Provenance & Evidence | How a Player Meets It | Confidence |
| --- | --- | --- | --- | --- |
| 1 | **`races._tell_best` (`Windows 500`, `item 620`) trusts any guest's self-reported course title and finish time (`1.001 s`) and rebroadcasts unbounded arbitrary dictionary keys to every player via `Net.share("race_best")`** | `CLAUDE.md` and `core/net.gd:93-95` mandate: *"A guest's game may not be ours: every number, name and path in a request is the sender's word, and the host checks it before it acts on it."* In `mods/base/scripts/races.gd:144-152`, `@rpc("any_peer", "call_local", "reliable") func _tell_best(title: String, t: float)` checks only `if not multiplayer.is_server() or not (t > 1.0 and t < 3600.0): return`, then writes `course_best[title] = [t, Modes.number_of(Net.sender())]` and calls `Net.share("race_best", course_best.duplicate())` `[READ mods/base/scripts/races.gd:144-152]`. Three failures sit in 8 lines: (a) `t` is not `Net.finite` guarded first (`is_nan` happens to fail `t > 1.0`, but `1.001 s` beats every real `60+ s` course permanently for the whole session without the sender ever starting a race or crossing a single gate); (b) `title` is **never checked against loaded `courses`** (`title.length()` and `course_best.size()` are completely unbounded); and (c) every fake `title` is stored in `Net.shared["race_best"]` and reliably pushed to **every connected player and every future late joiner** (`core/net.gd:176, 181-182`). | A hostile guest sends `_tell_best.rpc_id(1, "PLAT RUN", 1.01)` from across the map to permanently lock every race leaderboard at `0:01.01`, or spams thousands of megabyte-sized `title` strings to bloat `Net.shared` and stall every client and joiner. | **shown** |
| 2 | **`main.request_undo()` (`Z` key) bypasses `entity_for` / `in_use_by_other` and calls `node.queue_free()` on vehicles, helicopters, benches, and skateboards while other players are driving or sitting on them** | When a player deletes a targeted object via `request_remove(entity_name)` (`core/main.gd:2618-2625`), `main.gd` validates it through `entity_for(Net.sender(), entity_name, "remove")`, which enforces `in_use_by_other` (`lines 2383-2392`, checking `driver_id`, `holder`, `rider`, `riders`, and `seats`) `[READ core/main.gd:2383-2392, 2618-2625]`. By contrast, `@rpc("any_peer", "call_local", "reliable") func request_undo()` (`core/main.gd:5690-5701`) pops the last node from `spawned_by.get(Net.sender(), [])` and immediately executes `node.queue_free()` **with zero check for `in_use_by_other`, `driver_id`, `riders`, `rider`, or `seats.sat_on(node)`** `[READ core/main.gd:5690-5701]`! | Spawn a helicopter, car, or bench in multiplayer (`Q`), let a friend climb in and fly 200 m up (or sit down), and tap `Z` (`Undo`): the vehicle or bench vanishes out from under the other player mid-flight with no `vehicle_exited` / `put_off` cleanup. | **shown** |
| 3 | **`debug_menu.ask()` passes guest `NaN` / `INF` values straight through `clampf` and `fposmod`, poisoning `Engine.time_scale`, `base:time_of_day`, and `base:day_length` across every connected machine** | `core/net.gd:127-129` explicitly warns: `"clampf lets NaN through, and a NaN in a car's throttle is a NaN in its body"`, providing `Net.control(x, lo, hi, rest)`. When `allowed()` is true (`base:cheats` on in a shared sandbox server), `@rpc("any_peer", "call_local", "reliable") func ask(what: String, value)` (`core/debug_menu.gd:206-250`) accepts untyped `Variant` `value` from any peer `[READ core/debug_menu.gd:206-250]`: (a) `"time"` (`line 217`) runs `clampf(float(value), 0.0, 1.0)`—passing `NAN` passes `NAN` straight into `Net.share("debug_time", {"scale": NAN})`, breaking time scaling on host and all guests; (b) `"hour"` (`line 235`) runs `fposmod(float(value), 24.0)`—passing `NAN` or `INF` sets `Rules.set_value("base:time_of_day", NAN)`, poisoning `Daylight`, `Weather.now()`, `Hours.share()`, and `FarCrowd` on every machine; and (c) `"clock"` (`lines 239-244`) divides `own / float(value)` without `is_finite`, setting `base:day_length` to `0.0` (on `INF`) or `NAN`! | In any multiplayer sandbox session with debug helpers enabled, one malformed `ask.rpc_id(1, "hour", NAN)` or `ask.rpc_id(1, "time", NAN)` freezes lighting, weather, crowd shaders, and simulation clocks across the entire server. | **shown** |
| 4 | **`Net.share` permanently caches one-shot event payloads (`"lockon"`, `"busted"`), replaying stale level-7 lock-on audio/lights to every late joiner and broadcasting every player's arrest charge sheet to all peers** | `Net.share(key, value)` writes `shared[key] = value` permanently, and `_send_shared_to(peer)` (`core/net.gd:179-183`) sends `_share.rpc_id(peer, key, shared[key])` for **every** key in `shared` whenever a new guest connects `[READ core/net.gd:174-189]`. That works for state (`"heat"`, `"sluices"`), **not** for one-shot events: in `mods/base/scripts/police.gd:1845`, every level-7 android spot calls `Net.share("lockon", {"n": _cue_n, "at": o.global_position, "path": str(o.get_path()), "peer": peer})` and **never clears `"lockon"`** `[READ mods/base/scripts/police.gd:1845, 2215-2256]`. Every player who joins the server 10 or 30 minutes later receives `"lockon"` on connect and immediately runs `_cue(value)`, spawning a red omni light and playing `sounds/lockon.wav` for a fight that ended long ago! Likewise, `Net.share("busted", told)` (`line 874`) permanently retains the last arrested player's full `told` charge sheet in `Net.shared["busted"]` and sends it to every peer (and `Net.share("charges", _charges_sent)` at `line 1442` broadcasts every wanted player's itemised `ledger` dictionary to every peer instead of `rpc_id(peer, ...)`). | Join a server where someone hit 7 stars twenty minutes earlier: on connection, a phantom level-7 lock-on alarm and red light fire at the old world coordinates. | **shown** |
| 5 | **`talk.talk_to()`, `people.ask_about()`, and `trains._ping()` accept unthrottled `"any_peer"` requests (and arbitrary scene-tree `NodePath`s in `talk_to` / `ask_about`)** | Unlike `seats.request_sit`, `grapple.request_yank`, `sluice.request_flip`, and `home_hull.request_return`—which rate-limit guests via `main.guest_may(...)` or per-peer cooldowns and restrict node lookups via `Net.child_named(main.entities, name)` (`core/net.gd:134-140`)—three `"any_peer"` RPCs have **zero rate limiting**: (a) `mods/base/scripts/talk.gd:197-215` `talk_to(path: NodePath)` resolves arbitrary `get_node_or_null(path)`, mutates `body.watching` / `body._watch_at`, and sends a reliable `said.rpc_id(peer, ...)` dictionary on every call; (b) `mods/base/scripts/people.gd:570-582` `ask_about(path: NodePath)` resolves arbitrary `get_node_or_null(path)`, builds `card_for` (iterating deeds/history), and sends reliable `told.rpc_id(peer, ...)` on every call; and (c) `core/trains.gd:172-177, 193` `_ping(sent: float)` appends a closure to `_due` on every call whenever `Net.lag > 0.0` `[READ mods/base/scripts/talk.gd:197-215, mods/base/scripts/people.gd:570-582, core/trains.gd:172-194]`. | A hostile guest standing beside one pedestrian spams `talk_to.rpc_id(1, path)` and `ask_about.rpc_id(1, path)` thousands of times per second, pinning the NPC in place and flooding the host's outbound reliable ENet queue and CPU. | **shown** |

## Proposals (minimal diffs, no loosened checks)

### 1. `mods/base/scripts/races.gd` (validate known course title, finite realistic time floor, and player proximity to the finish gate on the host)

```diff
--- a/mods/base/scripts/races.gd
+++ b/mods/base/scripts/races.gd
@@ -143,10 +143,23 @@ func _build_ui() -> void:
 @rpc("any_peer", "call_local", "reliable")
 func _tell_best(title: String, t: float) -> void:
-	if not multiplayer.is_server() or not (t > 1.0 and t < 3600.0):
+	if not multiplayer.is_server() or not is_finite(t) or title.length() > 64:
 		return
+	var who := Net.sender()
+	var found: Dictionary = {}
+	var length := 0.0
+	for c: Dictionary in courses:                # [NEW] accept only real defined race courses
+		if str(c.get("title", "")) == title:
+			found = c
+			break
+	if found.is_empty():
+		Net.refuse("race")
+		return
+	var pts: PackedVector2Array = found["path"]
+	for i in pts.size():
+		length += pts[i].distance_to(pts[(i + 1) % pts.size()])
+	var min_t := maxf(5.0, length * float(found.get("laps", 1)) / 95.0)   # [NEW] reject impossible 1.01 s spoofed times
+	var p: Node3D = main.players.get_node_or_null(str(who)) if main != null and main.get("players") != null else null
+	var fin: Vector2 = pts[0]
+	if t < min_t or t >= 3600.0 or p == null or Vector2(p.global_position.x, p.global_position.z).distance_to(fin) > 60.0:
+		Net.refuse("race")
+		return
 	var was = course_best.get(title)
 	if was == null or t < float(was[0]):
-		course_best[title] = [t, Modes.number_of(Net.sender())]
+		course_best[title] = [t, Modes.number_of(who)]
 		Net.share("race_best", course_best.duplicate())
```

### 2 & 3. `core/main.gd` and `core/debug_menu.gd` (check `in_use_by_other` in `request_undo`, and sanitize all `debug_menu.ask` numbers with `Net.control` / `Net.finite`)

```diff
--- a/core/main.gd
+++ b/core/main.gd
@@ -5691,9 +5691,14 @@ func request_unweld(entity_name: String) -> void:
 @rpc("any_peer", "call_local", "reliable")
 func request_undo() -> void:
 	if not multiplayer.is_server():
 		return
-	var mine: Array = spawned_by.get(Net.sender(), [])
-	while not mine.is_empty():
-		var node = mine.pop_back()
-		if is_instance_valid(node) and not node.is_queued_for_deletion():
-			Hooks.emit("entity_removed", {"entity": node, "by": Net.sender(), "undo": true})
+	var who := Net.sender()
+	var mine: Array = spawned_by.get(who, [])
+	for i in range(mine.size() - 1, -1, -1):     # [NEW] skip objects currently driven/ridden/sat on by another player
+		var node = mine[i]
+		if not is_instance_valid(node) or node.is_queued_for_deletion():
+			mine.remove_at(i)
+			continue
+		if not Net.hole("others") and who != multiplayer.get_unique_id() and in_use_by_other(node, who):
+			Net.refuse("undo")
+			return
+		mine.remove_at(i)
+		Hooks.emit("entity_removed", {"entity": node, "by": who, "undo": true})
+		node.queue_free()
+		return
```

```diff
--- a/core/debug_menu.gd
+++ b/core/debug_menu.gd
@@ -214,7 +214,7 @@ func ask(what: String, value) -> void:
 	var t: Dictionary = Net.shared.get("debug_time", {"scale": 1.0, "steps": 0})
 	match what:
 		"time":
-			Net.share("debug_time", {"scale": clampf(float(value), 0.0, 1.0), "steps": int(t.get("steps", 0))})
+			Net.share("debug_time", {"scale": Net.control(float(value), 0.0, 1.0, 1.0), "steps": int(t.get("steps", 0))})
@@ -228,18 +228,21 @@ func ask(what: String, value) -> void:
 		"spawn":
 			if value is Array and value.size() == 2 and value[1] is Transform3D \
+					and Net.finite(value[1]) \
 					and str(Mods.defs.get(str(value[0]), {}).get("kind", "")) == "vehicle":
 				main.request_spawn(str(value[0]), value[1])
 		"hour":
-			Rules.set_value("base:time_of_day", fposmod(float(value), 24.0))
+			if Net.finite(float(value), 1.0e5):
+				Rules.set_value("base:time_of_day", fposmod(float(value), 24.0))
 		"clock":
+			if not Net.finite(float(value), 1.0e4):
+				return
 			if was_day_length == null:
```

### 4 & 5. `mods/base/scripts/police.gd`, `talk.gd`, `people.gd`, and `core/trains.gd`

- Clear one-shot `Net.share("lockon", {})` immediately after `Net.share("lockon", {...})` (exactly as `steward_land` already does at `police.gd:1988-1989`!), and do the same for `Net.share("busted", {})` right after `Net.share("busted", told)` (`line 874`) so `_send_shared_to` never replays old lock-on alarms or old arrests to late joiners.
- Gate `talk.talk_to` and `people.ask_about` with `Net.child_named(main.entities, ...)` (passing entity `name: String` or verifying `body.get_parent() == main.entities`) and `main.guest_may(peer, ..., "talk" / "card", 8)`, and throttle `trains._ping` to at most `4` pings/second per peer.

## Verification Status

- `[READ]` All cited lines verified directly at `origin/main` (`dd727dcab`).
- `[UNCHECKED]` Extending `tools/troll.gd` with negative controls for `_tell_best`, `request_undo` on an occupied car, and `debug_menu.ask("time", NAN)` and running `godot --headless -- --host --troll` (requires Claude on the Windows PC or the Mac check runner).
