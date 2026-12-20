# Review 31: Can an absent car, a seated rider, or a limp rider still cause a false N3 result in `net_interest.gd`? (#684)

**Rule 6 Notice:** Gemini did not run Godot or `git` for this review. Every claim is `[READ]` from the repository at `97e6e644e` or `[MODELED]` from `core/net_body.gd`, `core/npc.gd`, `core/trains.gd`, and `tools/net_interest.gd`.

- **The question** (Kind 4 — check that can fail falsely or pass falsely, item `#684`): Challenge the `tools/net_interest.gd` rider-test proposal in `staging/chatgpt/net_interest_rider_684.md`—can an absent car, a seated rider, or a limp rider still give a false result, and what is the smallest missing control?
- **Read:** `staging/chatgpt/net_interest_rider_684.md:1-169`, `staging/chatgpt/guest_cost_684.md:32-42`, `tools/net_interest.gd:33-45, 105-138, 182-258`, `core/net_body.gd:95-103, 142-189`, `core/npc.gd:371, 588-604, 782-800`, `core/trains.gd:636-670`.

## Findings (Worst First)

| ID | Severity | Certainty | What Is Wrong & Evidence | How the Check Fails / Is Fooled |
| --- | --- | --- | --- | --- |
| `R31-1` | **P0** | **shown** | **An absent car (`car == null` on the guest) causes a guaranteed false `N3` glide failure across the whole map.** On the host, any metro rider near the host (`d < reach = 450 m` or `tunnel_reach = 150 m`, `core/trains.gd:641-655` `[READ]`) has `n.aboard != ""`, so `NetBody._always_sent()` returns `true` (`core/net_body.gd:101-102` `[READ]`) and the host continuously replicates `net_pos` -> `nb.seen_pos` (`:144, 177` `[READ]`). On the **guest**, whenever that train car is not instantiated locally (`Aboard.find(...) == null`, e.g., in a tunnel `150–450 m` from an above-ground guest per `core/trains.gd:649-650` `[READ]`, or during the ticks after `_put_guest` teleports the guest 600 m back before `trains.gd:_physics_process` builds `shown[key]`), `core/net_body.gd:181-182` (`if body.get("aboard") != "": return` `[READ]`) **skips updating `body.position`**, and `core/npc.gd:797-799` (`if car != null: _pose_aboard(car)` `[READ]`) **also skips updating `global_transform`**. Thus `n.position` stays frozen at its spawn coordinate while `nb.seen_pos` travels along the line! In Codex's diff (`staging/chatgpt/net_interest_rider_684.md:68-74` `[READ]`), `if car == null` falls back to `target = nb.seen_pos`, and `_physics_process` (`tools/net_interest.gd:113-120` `[READ]`) checks **every NPC in `_people()` map-wide** (not just within `READ = 60 m`), pushing `_streak[k]` to `60+` frames (`> GLIDE_MOST = 5`) `[MODELED]`. | Any active train rider `150–450 m` from the guest whose tunnel car is unbuilt on the guest makes `N3` fail with `longest glide 60+ frames` even though that rider is invisible/unbuilt by design. |
| `R31-2` | **P1** | **shown** | **`_physics_process` vs. `_process` phase lag + `position` vs. `global_position` mismatch trips `N3` on fast vehicles even when `car != null`.** On the guest, `core/npc.gd:795-799` `[READ]` poses riders (`_pose_aboard(car)`) only in **`_process`**, whereas `core/trains.gd:667` `[READ]` poses train cars in **`_physics_process`** and `tools/net_interest.gd:110-120` `[READ]` measures `_streak[k]` in **`_physics_process`**. When a frame runs multiple physics steps before `_process` (Codex measured `566` steps / `142` frames = `3.99` steps/frame in `staging/chatgpt/guest_cost_684.md:34` `[READ]`, and catch-up frames after `_put_guest` can run up to `Engine.max_physics_steps_per_frame = 8` steps), a `40 m/s` train (`0.667 m/step`) moves `car.global_transform` by `1.33–5.33 m` (`> OFF = 1.0 m`) before `_process` calls `_pose_aboard`, incrementing `_streak[k]` past `GLIDE_MOST = 5` without any bug `[MODELED]`. In addition, line `74` compares `(n as Node3D).position` (parent-local) against `car.global_transform * ...` (world-space) instead of `global_position` `[READ staging/chatgpt/net_interest_rider_684.md:73-74]`. | A rider on a fast train during a 6-step headless catch-up frame fails `N3` (`> 1.0 m` for `> 5` physics ticks) purely because `_pose_aboard` awaits the next `_process` frame. |
| `R31-3` | **P1** | **shown** | **Seated, limp, and `--metroriders-break=spots` / `break_aboard_feet` riders: replicated fields match, except `break_aboard_feet` and non-replicated `_half` drift if body scale differs.** Verified `core/npc.gd:589` `[READ]` replicates `.:limp`, `.:aboard`, `.:aboard_at`, `.:aboard_yaw`, `.:aboard_sit`, and `.:sitting` on both `Sync` and `Move` (`core/net_body.gd:47, 65` `[READ]`). In `core/npc.gd:784-792` `[READ]`, precedence is: `up = _half` -> `if break_aboard_feet: up = FEET` -> `if sitting and aboard_sit > 0.0: up = aboard_sit` -> `if limp: up = 0.25`. Codex's formula (`staging/chatgpt/net_interest_rider_684.md:72-73` `[READ]`) matches `sitting` (`aboard_sit`) and `limp` (`0.25`, overriding `sitting` when a seated rider is killed/knocked limp!), which is `0.70 m` below standing `_half` (`~0.95 m`)—just under `OFF = 1.0 m` on its own, though combined with 1 tick of train motion (`0.37–0.67 m`) an wrong `up` would cross `1.0 m` `[MODELED]`. However, if `n.aboard != ""` and `car == null` occurs inside `READ = 60 m` at `g_tell_near` (`tools/net_interest.gd:127, 248` `[READ]`), `host` has `n.global_position` at the train while `guest` still has `n.global_position` at spawn (`off` > `1.0 m`), failing `N3`'s final distance check too `[MODELED]`. | If the guest's train car has not spawned yet at `AFTER = 1.0 s`, `g_tell_near` reports the rider's stale spawn `global_position` against the host's live train position. |
| `R31-4` | **P2** | **shown** | **Selection guard checks `not nb._sent_to(_guest_id)` only at the end of `WINDOW`, not across `WINDOW`.** As Codex noted (`staging/chatgpt/net_interest_rider_684.md:61` `[READ]`), `tools/net_interest.gd:203-209` `[READ]` picks `subject` after `WINDOW = 4.0 s`. An NPC that walked near the guest or rode a vehicle for part of `WINDOW` and disembarked past `NEAR_OFF = 175 m` (`core/net_body.gd:28, 123` `[READ]`) before `WINDOW` ended satisfies `not nb._always_sent() and not nb._sent_to(_guest_id)` at freeze time while having already streamed partial movement during `WINDOW` `[MODELED]`. Exclude any `x` present in `far["moved"]` (by selecting or verifying `not far["moved"].has(str(subject.name))` after `g_tell_far`) so `subject` is guaranteed to rely 100% on visibility re-entry catch-up. | `N3` could pick a `subject` whose movement was already partially sent during `WINDOW`, weakening the re-entry catch-up proof. |

## Smallest Missing Control & Proposed Diff

1. **Smallest missing control fixture:** Add a **second synthetic rider (`RiderAbsent` `[NEW]`)** in `probe_n3c.gd` with `aboard = "CarAbsent"` (where `"CarAbsent"` exists on the host or is omitted on the guest so `Aboard.find(get_tree(), "CarAbsent") == null` on the guest while `net_pos` moves `30 m` on the host), PLUS a **seated-then-limp rider** (`sitting = true`, `aboard_sit = 0.52`, `limp = true`). On Codex's current diff (`net_interest_rider_684.md:64-81`), `RiderAbsent` immediately reproduces `R31-1` (`N3: FAIL`, streak `60+` frames) `[MODELED]`.
2. **Smallest fix in `tools/net_interest.gd`:**
   - When `n.aboard != ""` and `car == null` on the guest, **skip `_streak[k]`** (an uninstantiated train car's rider is not gliding through walls; `core/net_body.gd:181` intentionally leaves it parked until `car` exists).
   - Compare `(n as Node3D).global_position` (not `.position`), and only advance `_streak[k]` for `n.aboard != ""` on frames after `_process` has had a chance to run (`_aboard_posed_frame` `[NEW]`), or exclude `n.aboard != ""` from the `NetBody` `seen_pos` glide-snap detector altogether because `N3`'s glide detector specifically tests `core/net_body.gd:183` (`SNAP = 3.0 m`, which returns early at `:181` for all `aboard != ""` riders anyway! `[READ core/net_body.gd:181-186]`).

```diff
--- a/tools/net_interest.gd
+++ b/tools/net_interest.gd
@@ -44,0 +45,1 @@
+var _process_tick := 0               # [NEW] increments each _process so _physics_process knows _pose_aboard ran
+var _last_pose_tick := {}            # [NEW] rider name -> _process_tick last sampled
@@ -62,0 +64,4 @@
+func _process(_delta: float) -> void: # [NEW]
+	_process_tick += 1
+
+
@@ -117,2 +123,14 @@
 		var k := str(n.name)
-		_streak[k] = int(_streak.get(k, 0)) + 1 if (n as Node3D).position.distance_to(nb.seen_pos) > OFF else 0
+		var target: Vector3 = nb.seen_pos
+		if n.aboard != "":
+			var car: Node3D = preload("res://core/aboard.gd").find(get_tree(), n.aboard)
+			if car == null:
+				_streak[k] = 0
+				continue
+			if int(_last_pose_tick.get(k, -1)) == _process_tick:
+				continue
+			_last_pose_tick[k] = _process_tick
+			var up: float = n.aboard_sit if n.sitting and n.aboard_sit > 0.0 else n._half
+			target = car.global_transform * (n.aboard_at + Vector3.UP * (0.25 if n.limp else up))
+		_streak[k] = int(_streak.get(k, 0)) + 1 if (n as Node3D).global_position.distance_to(target) > OFF else 0
 		_longest[k] = maxi(int(_longest[k]), int(_streak[k]))
@@ -203,3 +221,5 @@
-		if n != null and n.global_position.distance_to(start[x]) > walked:
+		if n == null or n.global_position.distance_to(start[x]) <= walked:
+			continue
+		var nb: Node = n.get_node_or_null("NetBody")
+		if nb != null and nb.move != null and not nb._always_sent() and not nb._sent_to(_guest_id):
 			walked = n.global_position.distance_to(start[x])
 			subject = n
```

## What Was Not Checked

- Live execution of `probe_n3c.gd` with `RiderAbsent` on `base:region` metro tunnels (`[UNCHECKED]`, no Godot run).
