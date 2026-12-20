# Review 38: Item 689 — Deferred `attach()` Catch-Up, Duplicate-Boat Trap, and Client-Teleport Race on the Houseboat

**Rule 6 Notice:** Gemini did not run Godot or `git`; every runtime claim below is `[READ]` from live code/data or `[MODELED]` from scene-tree execution order, with runtime confirmation marked `[UNCHECKED]`.

## The question
**Kind 2 (pre-build design review of `#689`, agreed `[opus medium]` cross-system fix):** When `core/home.gd:attach()` catches up owners who joined before the houseboat's deferred hull attachment (`NOW.md:244`), what causes duplicate kept boats, mid-session teleports on hull respawn, or ignored guest teleports?

## Read
- Commit read from `.git/refs/heads/main`: `619e056dc` (`[READ .git/refs/heads/main:1]`; file contents read at `97e6e644e`).
- `NOW.md:244` (`#689` specification, `[READ]`).
- `core/home.gd:86-130, 201-290, 397-406, 478-538` (`[READ]`).
- `core/home_berth.gd:130-172, 209-287` (`[READ]`).
- `core/home_hull.gd:59-100, 171-184` (`[READ]`).
- `core/main.gd:2095-2120, 2139-2154, 2239-2277, 2309-2313` (`[READ]`).

## Findings (worst first)

| ID | Severity | Finding | Evidence & player impact | Certainty |
| --- | --- | --- | --- | --- |
| **R38-1** | **P0** | **Running join catch-up unconditionally inside `attach()` spawns duplicate kept boats and yanks the owner back aboard whenever a destroyed/sunk houseboat hull respawns** | `HomeHull._process` checks every `0.5 s` whether `moving[pid]["hull"]` was freed and calls `main.homes.stand_hull(pid)` (`[READ core/home_hull.gd:178-181]`), which spawns a new hull and runs `attach(pid, hull)` deferred (`[READ core/home.gd:234-246]`). If `attach()` runs `home_berth._on_joined` on every attachment: (1) whenever the owner already sailed their kept motorboat `> 4.0 m` (`REACH`, `[READ core/home_berth.gd:27, 107-110]`) away from the houseboat's mooring before the houseboat hull was destroyed/replaced, `_in_berth(pid, mark, old.global_position)` in `home_berth._on_joined` returns `false` (`[READ core/home_berth.gd:267-270]`), so `_stand()` spawns a **second duplicate motorboat** while the first is still alive (`[MODELED]`); and (2) checking the single global `main.last_come_back` (`[READ core/main.gd:2240, 2271]`) either misses player 1 if a second peer joined before `attach()`, or teleports the owner across the map on a mid-game `stand_hull()` if their last respawn happened to use `"by": "map"` (`[MODELED]`). Catch-up must consume a one-shot per-peer pending dictionary (`_pending_moving_join` `[NEW]`) recorded only when a player joins while `moving.has(pid) and not places.has(pid)`. | **shown** |
| **R38-2** | **P0** | **Setting `body.global_position` on the host alone fails for an early-joining guest, leaves `combat._fall_of` armed, and spikes `play_info` speed (`#661`)** | Player movement is client-predicted; in `_put_out()`, `core/home.gd:491-502` explicitly clears `main.combat._fall_of.erase(peer)`, calls `body.teleport(out)` for the local host player (`peer == multiplayer.get_unique_id()`), and calls `body.teleport.rpc_id(peer, out)` (or `_out_aboard.rpc_id`) for a remote peer (`[READ core/home.gd:491-502]`). If `attach()` only writes `body.global_position = wake` on the host without `body.teleport(wake)` / `body.teleport.rpc_id(peer, wake)`, an early guest whose `_add_player` ran before `attach()` overwrites the host's position from the Circle (`877 m` away), and fall tracking from the Circle's elevation to river height (`y = 0`) remains armed (`[MODELED]`). | **shown** |
| **R38-3** | **P1** | **`stand_hull()` spawns the houseboat at `m["berth"]` (`y = 0.0`) rather than `home_hull.berth_xform()`'s floated draft height, and locked-door exceptions lag one `_process` frame** | `stand_hull()` spawns the vehicle at `m["berth"]` (`y = float(entry.get("height", 0.0))`, `[READ core/home.gd:212, 240]`), whereas its resting afloat transform is `home_hull.berth_xform(pid, hull)` (`t.origin.y -= draft + hull[0].y`, `[READ core/home_hull.gd:60-65]`). When `attach()` runs deferred before buoyancy settles, both `wake.global_position` and `berth.global_position` are evaluated from `y = 0.0` unless `hull.global_transform = main.home_hull.berth_xform(pid, hull)` is applied first (`[MODELED]`). Likewise, `p["excepted"]` starts `null` (`[READ core/home.gd:289]`) until `_set_doors()` runs (`[READ core/home.gd:520-538]`); calling `_set_doors()` and `_publish()` inside `attach()` before `teleport()` ensures the owner's locked-door exception and `Net.shared["homes"]` are live on the arrival frame (`[MODELED]`). | **shown** |
| **R38-4** | **P1** | **`home_berth._on_joined` also spawns a duplicate boat if a player disconnects and reconnects (or `world_save.restart()` runs) while their previous kept boat was parked `> 4.0 m` outside the berth** | `home_berth._on_joined` (`[READ core/home_berth.gd:267-270]`) skips `_stand()` only if `stood.get(pid + "/" + b)` is valid, unwrecked, **and** `_in_berth(pid, mark, old.global_position)` is `true`. If `old` is still valid, unwrecked, and empty (`not _aboard_but(old, 0)`), but drifted `4.5 m` from the water berth marker, `_stand()` (`[READ core/home_berth.gd:211-218]`) only frees vehicles inside `_in_berth` (`<= 4.0 m`) and leaves `old` floating `4.5 m` away while spawning a second boat (`[READ core/home_berth.gd:211-230]`). Checking `old` in `stood` and freeing an empty unwrecked `old` outside `_in_berth` (or skipping when `old` is nearby/occupied by `peer`) prevents slow boat accumulation across reconnects. | **shown** |

## Proposal (smallest one-shot catch-up across `core/home.gd` and `core/home_berth.gd`)

1. **Record one-shot pending join state per `(peer, pid)` when a moving place is not attached yet:**
```gdscript
# core/home.gd — new field:
var _pending_join: Dictionary = {} # [NEW] pid -> {peer_id: bool_needs_wake}

# In core/home.gd:wake_of(peer: int) (around line 403):
	if h is String and places.has(h):
		return (places[h]["wake"] as Node3D).global_position
	if h is String and moving.has(h) and multiplayer.is_server(): # [NEW]
		var wait_peers: Dictionary = _pending_join.get(h, {})
		wait_peers[peer] = true
		_pending_join[h] = wait_peers
	return null
```

2. **In `core/home_berth.gd:_on_joined(peer, key)` (around line 260), mark moving places not yet in `places` for berth catch-up (without touching `wake` if `home` was another place in `more`):**
```gdscript
# core/home_berth.gd (around line 260):
	for pid in main.homes.owned(rec):
		if not main.homes.places.has(pid):
			if multiplayer.is_server() and main.homes.moving.has(pid): # [NEW]
				var wait_peers: Dictionary = main.homes._pending_join.get(pid, {})
				if not wait_peers.has(peer):
					wait_peers[peer] = false
				main.homes._pending_join[pid] = wait_peers
			continue
```

3. **Consume `_pending_join.erase(pid)` once inside `core/home.gd:attach(pid, hull)` on the host:**
```gdscript
# core/home.gd — at end of attach(pid, hull) (after line 275):
	if multiplayer.is_server(): # [NEW]
		if main.home_hull != null and moving.has(pid):
			var rest := main.home_hull.berth_xform(pid, hull)
			hull.global_transform = rest
			PhysicsServer3D.body_set_state(hull.get_rid(), PhysicsServer3D.BODY_STATE_TRANSFORM, rest)
		_set_doors()
		_publish()
		var wait_peers: Dictionary = _pending_join.get(pid, {})
		_pending_join.erase(pid) # one-shot: mid-game stand_hull() replacements never re-run join catch-up
		for peer_key in wait_peers:
			var peer := int(peer_key)
			var key: String = main.world_save.keys.get(peer, "")
			if key == "":
				continue
			if bool(wait_peers[peer_key]):
				var body: Node3D = main.players.get_node_or_null(str(peer))
				var wake_pos = wake_of(peer)
				if body != null and not main.combat.is_dead(peer) and body.get("vehicle") == null and wake_pos is Vector3:
					main.combat._fall_of.erase(peer)
					if peer == multiplayer.get_unique_id():
						body.teleport(wake_pos)
					else:
						body.global_position = wake_pos
						body.teleport.rpc_id(peer, wake_pos)
			if main.home_berth != null:
				main.home_berth.stand_for_place(peer, key, pid) # [NEW] single-place slice of _on_joined
```

## What I did not check
- Did not inspect the Windows PC's local candidate `PC check 04` referenced in `NOW.md:244` (`[UNCHECKED]`; compare against `_pending_join` one-shot guard before editing).
- Did not run `python tools/world_keeps.py` or `godot --headless --path . -- --host --houseboat` (`[UNCHECKED]`, Rule 6).
