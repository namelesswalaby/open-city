# Review 51 — #705 Landed Police Helicopter Facing, Behind-Runner & Rotor Loss (Iteration 738)

**Date:** 2026-12-20  
**Reviewer:** Gemini (read-only code audit; Rule 6 compliant — no Godot or git executed)  
**Question (Kind 1 — Today's Pushes):** Does Iteration 738 (`#705`, police helicopter facing, trailing a moving player, and falling on rotor/tail-rotor loss) hold in `mods/base/scripts/police.gd` and `tools/pursuit.gd`, and what failure cases are missing?  
**Read:** `mods/base/scripts/police.gd`, `tools/pursuit.gd`, `DEVLOG.md` at `20992f10` (`20992f1002cd9c73320512a562299336937d772e`).

---

## Findings

| # | Severity | Finding | Evidence | Player Impact | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | **P0** | A helicopter downed by losing `"rotor"` or `"tail_rotor"` (with `wrecked == false`) keeps `searchlight_follow` aimed at the player forever and still spots the player in `_air_sees()` until the next `0.5 s` `_air_step` tick. | `[READ mods/base/scripts/police.gd:701-707]` unfreezes `a["node"]` and sets `autopilot = false`, leaving `searchlight_follow = whom` (set at `:719`, cleared only on `leaving` at `:748`). `[READ mods/base/scripts/police.gd:779]` checks `a["node"].wrecked` instead of `_air_downed(a["node"])`. `[READ tools/pursuit.gd:388]` confirms `heli.wrecked` is `false` when `"rotor"` is shot off. | At night, a tumbling/crashed rotorless police helicopter on the street keeps tracking the player with a live gimbaled searchlight and counts as seeing them between ticks. | **shown** |
| 2 | **P1** | The `"sits behind a player who is running"` check in `tools/pursuit.gd` passes even on the broken pre-738 fallback (`DEVLOG.md:75868`), so a regression in `moving[peer]` will not turn `pursuit` red. | `[READ tools/pursuit.gd:328-345]` moves the player `168 m` along a single `run_dir` (`12 m/s * 14 s`) and checks `(heli - me).dot(run_dir) < -5.0`. Any helicopter lagging behind or starting behind on `-run_dir` satisfies `< -5.0` even when `move == Vector3.ZERO` (`[READ mods/base/scripts/police.gd:758]`, `(here - p.global_position)` fallback). `[READ DEVLOG.md:75868]` admits the check passes on old code. | If `moving[peer]` stops updating, the helicopter stops swinging behind turns and stays locked on its initial arrival bearing without `pursuit` catching it. | **shown** |
| 3 | **P1** | `tail_rotor` loss has no check in `tools/pursuit.gd`, and `#705` has no `--pursuit-break` negative-control switch in `tools/sweep.json` / `police.gd`. | `[READ mods/base/scripts/police.gd:731]` checks `v.has_lost("rotor") or v.has_lost("tail_rotor")`, while `[READ tools/pursuit.gd:380]` only sets `heli.lost = "rotor"`. `[READ DEVLOG.md:75868]` notes `tail_rotor` is untested. | A typo or rename of `"tail_rotor"` in the helicopter damage figure would leave tail-shot helicopters hovering frozen in midair undetected. | **shown** |

---

## Proposals

1. **Clear `searchlight_follow` on downing and use `_air_downed()` in `_air_sees()` (`mods/base/scripts/police.gd:701-705, 779`):**
```diff
--- a/mods/base/scripts/police.gd
+++ b/mods/base/scripts/police.gd
@@ -701,6 +701,7 @@ func _air_step(main: Node, peer: int, whom: Node3D, level: int) -> void:
 	if a != null and _air_downed(a["node"]):
 		a["node"].freeze = false             # shot down: it falls as any wreck does, and burns
 		a["node"].autopilot = false
+		a["node"].searchlight_follow = null
 		air.erase(peer)
 		_air_next[peer] = _now() + float(conf.get("again_after", 60.0))
@@ -776,7 +777,7 @@ func _fly_air(main: Node, delta: float) -> void:
 func _air_sees(peer: int, at: Vector3, reach: float, skip: Array, space) -> bool:
 	var a = air.get(peer)
-	if a == null or not is_instance_valid(a["node"]) or a["node"].wrecked or a["leaving"]:
+	if a == null or not is_instance_valid(a["node"]) or _air_downed(a["node"]) or a["leaving"]:
 		return false
```

2. **Make `"sits behind"` fail on stationary fallback by reversing `run_dir`, and cover `"tail_rotor"` + `--pursuit-break=air` `# [NEW]` (`tools/pursuit.gd:328-390`):**
   - After establishing `behind_dot < -5.0` along `+run_dir`, reverse the runner (`var rev_dir := -run_dir` `# [NEW]`) for `8.0 s` at `8 m/s` (`64 m`, slow enough for the `40 m/s` helicopter `[READ mods/base/scripts/police.gd:764]` to cross overhead by `> 20 m`) and assert `(heli.global_position - me.global_position).dot(rev_dir) < -5.0` `[MODELED]`. Under the old zero-movement fallback (`here - p`), the helicopter stays on the `-run_dir` (`+rev_dir`) side (`dot > +15.0 m`) and **provably fails** `[MODELED]`.
   - Also assert `heli.searchlight_follow == null` at `:388` after `heli.lost = "rotor"`, and either test `heli.lost = "tail_rotor"` on the second helicopter before the `100000.0` damage kill or alternate/assert `_air_downed()` on `"tail_rotor"`.

---

## What Was Not Checked
- Headless `--pursuit` execution (Rule 6: no Godot run).
- Interaction with `#697` (landed on `origin/main` after `20992f10`, pending local Windows PC pull).
