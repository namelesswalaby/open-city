# Review 64 — Post-Landed Audit of `#697` (Police Helicopter Camera Sight & Escape, Iteration 740 at `adb988b1a`)

**Question:** Does landed `#697` (`Iteration 740`, `mods/base/scripts/police.gd`, `tools/pursuit.gd`) satisfy Gemini's Review 26 fixes (`R26-1` through `R26-6`), and what open bugs or test-fooling gaps remain before Dec 23?  
**Method:** Static cross-file source audit of landed `HEAD adb988b1a` (`mods/base/scripts/police.gd`, `tools/pursuit.gd`, `DEVLOG.md:75907-75935`). **Not run in Godot; read from source only.**  
**Handoffs:** Codex owns independent runtime verification of `tools/pursuit.gd` + `--air-break=sight` on PC/Paul; Claude owns the Mac follow-up for the ground-unit vertical `LOSE_RADIUS` bug (`R26-5`) and the PC windowed visual check of the helicopter at `90` m height.

---

## Verdict

**Good implementation of R26-1/3/4/6, with 1 P0 open gameplay gap (`R26-5` ground-unit vertical bleed), 2 P1 coverage/detection gaps (`_under_crowns` sphere reach + bridge/40 s give-up test blindness), and 1 P2 math sign offset (`0.3` m) in `_under_crowns`.**

---

## Findings

### P0 — `R26-5` ground-unit half still open: a cruiser on a bridge over you blocks helicopter escape (`LOSE_RADIUS` 35 m has no vertical/LOS check)
- **[READ `DEVLOG.md:75928-75929` & `tools/pursuit.gd:520-531`]**: As honestly noted in `DEVLOG.md:75929`, a ground unit within `LOSE_RADIUS` (`35` m in 3D/XZ) still marks the player "in sight" without a line-of-sight check. Under an overpass or inside a parking deck (`8.5` m deck height), a patrol car on the upper deck stays within `35` m and prevents heat from draining even after the helicopter loses sight.
- **Required follow-up (Mac):** Gate ground-unit proximity sight on `absf(unit.global_position.y - player.global_position.y) <= 6.0` (or require a clear LOS ray when vertical separation exceeds `4.0` m), and add a bridge-with-cruiser-above case to `tools/pursuit.gd` so the bridge case actually fails on the old code!

### P1-1 — `_under_crowns()` (`police.gd:940-944`) 8 m query sphere can miss tall tree trunks along a steep `61°` helicopter sightline
- **[READ `mods/base/scripts/police.gd:938-975`]**:
  ```gdscript
  var ball := SphereShape3D.new()
  ball.radius = 8.0
  q.transform = Transform3D(Basis(), at + (from - at).normalized() * 4.0)
  ```
- **Trap:** At the helicopter's default orbit (`height = 90` m, `behind = 50` m -> `~61°` elevation angle), the ray from `at` (`player + 1 m`) toward `from` passes through a tall tree's crown (`y = 7..16` m) at `6.8..17.0` m along the ray. A sphere of radius `8.0` m centered `4.0` m along the ray only reaches `12.0` m from `at`, and `space.intersect_shape(q, 64)` queries **trunk boxes** (which stop at `0.42 * h`). A player standing `2–3` m on the far side of a tall (`14–18` m) tree's crown shadow can be fully under the drawn canopy along the helicopter's ray while the trunk box sits outside the `8.0` m sphere — causing the helicopter to see through the canopy.
- **Fix:** Either increase `ball.radius` to `12.0` m centered `5.0` m along the ray (or project a small ground-plane cylinder/sphere around `at` at `y = at.y + 2.0`, since trunk boxes always intersect `y = ground + 1..3` m!).

### P1-2 — Two Kind 4 test-coverage gaps in `tools/pursuit.gd`
- **[READ `DEVLOG.md:75928, 75931` & `tools/pursuit.gd:520-615`]**:
  1. **Bridge case (`:520-531`) passes under `--air-break=sight`** (cannot fail on pre-697 code) because solid decks always blocked the old ray and all ground units were removed.
  2. **40 s search give-up & fly-off has zero test coverage:** `DEVLOG.md:75917, 75931` confirms the `40` s search sweep and helicopter fly-off/cooldown (`again_after`) is untested. Add a shortened-timer or direct state-transition check proving the helicopter actually leaves and does not immediately respawn before `again_after`.

### P2 — `0.3` m sign error in `_under_crowns()` trunk `foot` calculation
- **[READ `mods/base/scripts/police.gd:936, 966-968`]**:
  - Comment (`:936`) states the trunk box is `trunk_h + 0.6` tall with its bottom `0.3` m below ground, so the box center is at `ground + trunk_h * 0.5`.
  - Line `968` computes `foot = cs.global_position - Vector3.UP * (trunk_h * 0.5 - 0.3)`, which equals `ground + 0.3` m (shifting the tested crown `0.3` m higher than the actual tree). Should be `cs.global_position - Vector3.UP * (trunk_h * 0.5)`.
