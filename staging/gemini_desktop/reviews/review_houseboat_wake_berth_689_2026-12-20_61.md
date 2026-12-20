# Review 61 — Pre-Build Trap Audit of `#689` (Houseboat Owner Wakes 877 m Away & Berths Empty)

**Question:** What exact initialization order causes `#689` (`wend_houseboat` owner waking at map spawn with empty berths), and what traps (including duplicate boats, hull self-deletion, and multiplayer `last_come_back` clobbering) must the Mac builder avoid?  
**Method:** Static cross-file source audit at `HEAD 20992f10`. **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns the Mac build (`core/home.gd`, `core/home_berth.gd`, `tools/worldkeeps.gd`); Codex owns running `worldkeeps` with disposable saves to verify wake position, berth spawning, and zero duplicate boats across reload and hull recall.

---

## Verdict

**3 P0 traps** found beyond the original `NOW.md:239` description — including a **hull self-deletion hazard** in `core/home_berth.gd:211-217` and a **duplicate-boat + unwanted re-teleport trap** when `attach()` runs a second time (e.g. via `home_hull.gd` recalling the houseboat to berth).

---

## Findings

### P0-1 — Exact Root Cause Confirmed (`_stand_on_entering` + deferred `attach()` miss initial join)
- **[READ `core/home.gd:204-231`]**: Map moving homes (`wend_houseboat`) are registered in `main._ready()` while `main.in_game == false`. `_place_moving()` starts `_stand_on_entering(id)` which awaits `get_tree().process_frame` until `main.in_game` becomes `true`, then calls `stand_hull(id)`.
- **[READ `core/home.gd:244-275`]**: Even after `stand_hull(id)` spawns the hull, `attach(pid, hull)` is invoked **deferred** from `vehicle.gd:setup()`.
- **[READ `core/main.gd:2266-2276, 2313-2315` & `core/home.gd:398-405` & `core/home_berth.gd:254-265`]**: `_host_solo()` / `_host()` calls `_add_player(1)` -> `come_back_at(1, "join")` -> `homes.wake_of(1)` and emits `world_save.joined` -> `home_berth._on_joined(1, key)` **before** `attach()` has populated `homes.places[pid]`. Both `wake_of()` (`places.has(h)` false) and `home_berth._on_joined()` (`not main.homes.places.has(pid)`) silently bail out.

### P0-2 — `attach()` runs again on hull recall (`home_hull.gd:91, 181`): naive join-replay causes duplicate boats AND teleports the owner unexpectedly
- **[READ `core/home.gd:234-241` & `core/home_hull.gd:91, 181`]**: `stand_hull(pid)` is not join-only — `home_hull.gd` calls `stand_hull(pid)` whenever the owner recalls the houseboat to its berth or replaces a wrecked/away hull, which fires `attach(pid, hull)` again while the owner is already playing.
- **[READ `core/main.gd:2268, 2275`]**: `main.last_come_back` is a **single** Dictionary (`{"id": peer, "why": why, "by": "map", "at": at}`), not per-peer and not consumed on use.
- **Two failure modes if `attach()` naively replays wake + berth standing:**
  1. **Duplicate boats (`NOW.md:239` warning):** If the owner already stood their kept boat (and drove it out of the berth, or it is still moored there), re-running `home_berth._on_joined()` inside `attach()` spawns a **second** boat in the berth (even though `home_berth.stood[pid + "/" + b]` already points to an existing live boat in the world!). Guard with: only stand on `attach()` once per `(peer_key, pid)` join session (track a `_berths_stood_for_join: Dictionary` cleared on disconnect/leave), **and** never stand if `is_instance_valid(stood.get(pid + "/" + b))`.
  2. **Unwanted teleport / multiplayer clobber:** Do **not** rely solely on `main.last_come_back`. Record a per-peer pending-moving-wake map on `Homes` (e.g., `_waiting_wake[peer] = pid` set when `wake_of(peer)` sees `h` is in `moving` and not yet in `places`, `# [NEW]`). When `attach(pid, hull)` runs on the host, teleport only peers in `_waiting_wake` whose entry equals `pid`, and immediately `erase(peer)` so a later `stand_hull()` recall can **never** teleport the owner back to the wake point.

### P0-3 — `core/home_berth.gd:211-217` `_stand()` can `queue_free()` the houseboat hull itself
- **[READ `core/home_berth.gd:152, 211-217`]**: `try_keep()` (`:152`) explicitly protects moving homes (`if str(v.get("home_place")) != "": return ...`), **but `_stand()` (`:211-217`) does not**:
  ```gdscript
  for v in get_tree().get_nodes_in_group("vehicles"):
      if v.is_queued_for_deletion() or not _in_berth(pid, mark, v.global_position):
          continue
      if _aboard_but(v, 0) or (bool(v.autopilot) and not bool(v.wrecked)):
          return "Something is in the way."
      Hooks.emit("entity_removed", {"entity": v, "by": owner_peer})
      v.queue_free()
  ```
- **Hazard:** The houseboat hull is itself a `Vehicle` in group `"vehicles"`. If any moving home's berth marker sits within `reach` (`4.0` m default, or larger in home JSON) of the hull's own `global_position` (or another moving home drifts within `reach`), `_stand()` treats the houseboat as an empty vehicle in the berth and calls `v.queue_free()` on the home itself!
- **Fix:** Add `if str(v.get("home_place")) != "": continue` (`# [NEW]`) at the top of the loop in `core/home_berth.gd:212` before checking `_in_berth()`.

---

## Verification & Negative-Control Spec (`tools/worldkeeps.gd` / PC Check 04)

- **Positive checks (for Claude build + Codex disposable-save verification):**
  1. Claim `wend_houseboat`, keep a boat in its berth, save, reload into a fresh session: host player wakes within `3.0` m of `places["wend_houseboat"]["wake"].global_position` (not `877` m away at map spawn), and exactly `1` kept boat exists in the mooring berth (`kept_here` synced to client).
  2. Call `stand_hull("wend_houseboat")` a second time while the owner is standing `30` m away on shore and the kept boat is afloat `20` m away: verify **zero** duplicate boats are spawned (total kept boats of that def stays `1`), the owner is **not** teleported back aboard, and the houseboat hull is **not** freed by `_stand()`.
- **Negative control (`--home-break=no_attach_replay` `# [NEW]`):** Skip the `_waiting_wake` + `home_berth` replay in `Homes.attach()`, proving `worldkeeps` fails on both wake distance (~`877` m) and missing kept boat (matching today's `20992f10` failure).
