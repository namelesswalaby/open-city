# Review 35: Item 658 — Camera Return Regression Test Coverage in `tools/control_feel.gd`

**Rule 6 Notice:** Gemini did not run Godot or `git`; every runtime claim below is `[READ]` from live code/data or `[MODELED]` from arithmetic, with runtime confirmation marked `[UNCHECKED]`.

## The question
**Kind 1 / Kind 4 (today's owed verification test for Iteration 725 — Codex continuous handoff, `#658`):** What camera-return paths and headless input traps will `tools/control_feel.gd:_camera()` miss or mis-judge when testing `car_return_after` (`3.0 s`) and `car_return_rate` (`1.5`) across car, skateboard, mouse, right stick, tank exclusion, and held-trigger exclusion?

## Read
- Commit read from `.git/refs/heads/main`: `97e6e644e` (`[READ .git/refs/heads/main:1]`).
- `NOW.md:459-461`, `DEVLOG.md:75409-75415`, and `staging/chatgpt/dec19_backlog.md:7` (`[READ]`).
- `core/player.gd:176, 210, 440-468, 828-837, 1723-1734, 1835-1871, 2423-2438, 2905-2915` (`[READ]`).
- `core/controls.gd:103, 164, 187-189` and `mods/base/controls/default.json:105` (`[READ]`).
- `tools/control_feel.gd:38-115, 222-316` and `tools/sweep.json:232` (`[READ]`).
- `mods/base/weapons/smg.json:1`, `mods/base/weapons/pistol.json:1`, and `mods/base/vehicles/tank.json:54` (`[READ]`).

## Findings (worst first)

| ID | Severity | Finding | Evidence & test/player impact | Certainty |
| --- | --- | --- | --- | --- |
| **R35-1** | **P0** | **Right-stick `weight = 0.06` keeps resetting `_look_idle = 0.0` for `~0.35 s` after stick release, skewing mouse-vs-stick timing assertions** | In `core/player.gd:1851-1867`, `_pad_step()` runs `turn` through the exponential inertia filter (`_look_v = _look_v.lerp(turn / delta, 1.0 - exp(-delta / weight))` with `weight = 0.06`, `[READ mods/base/controls/default.json:105]`), clears `_look_v` only below `0.01 rad/s` (`[READ core/player.gd:1857-1858]`), and resets `_look_idle = 0.0` whenever filtered `turn != Vector2.ZERO` (`[READ core/player.gd:1860-1866]`). From full stick speed `3.2 rad/s` (`[READ mods/base/controls/default.json:105]`), `_look_v` stays `>= 0.01` for `0.06 * ln(3.2 / 0.01) = 0.346 s` after `_axis(JOY_AXIS_RIGHT_X, 0.0)` (`[MODELED]`). Mouse motion has no weight filter and stops resetting `_look_idle` immediately (`[READ core/player.gd:461-463]`). Any check asserting that easing has begun at `3.1–3.3 s` after input release passes on mouse (`_look_idle = 3.15 s > 3.0 s`) and **false-FAILs on stick** (`_look_idle = 2.80 s < 3.0 s`); post-delay easing checks on stick must sample at `>= 3.6 s` after release (or `player.gd:1866` would have to gate `_look_idle = 0.0` on raw stick input, which is outside `#658`'s test-only scope). | **shown** |
| **R35-2** | **P0** | **Held-trigger exclusion on a skateboard (`not _trigger`) silently fails to engage unarmed, with melee, or with any `"auto": false` firearm (`base:pistol`, `base:shotgun`)** | On a skateboard, camera return is suppressed only while `_trigger` is `true` (`if _look_idle > ... and not _trigger`, `[READ core/player.gd:2434]`). `_primary(true)` on a board sets `_trigger = pressed and ... and not item.is_empty() and item.get("kind", "") != "melee"` (`[READ core/player.gd:1727-1728]`), so holding fire unarmed (`weapon == ""`) or with melee leaves `_trigger == false`. Worse, for semi-auto firearms (`mods/base/weapons/pistol.json:1` omits `"auto"`, so `def.get("auto", false)` is `false`), the very first physics frame runs `_fire()` (`[READ core/player.gd:2423-2424]`), which executes `if not def.get("auto", false): _trigger = false # one shot per click` (`[READ core/player.gd:2913-2914]`)! Thus holding `"fire"` with `base:pistol` still lets the board camera swing back after `3.0 s`. Testing the held-trigger exclusion **must** equip an `"auto": true` weapon (`"base:smg"` — the M4, `[READ mods/base/weapons/smg.json:1]`) before holding `"fire"` (and note in DEVLOG that semi-auto held trigger currently clears `_trigger` on shot 1). | **shown** |
| **R35-3** | **P0** | **Headless mouse-look injection in `tools/control_feel.gd` leaves `car_look == 0.0` unless `InputEventMouseMotion.screen_relative` is populated (not `relative`) and `Net.look_from` is respected** | `tools/control_feel.gd` currently has zero mouse helper (`[READ tools/control_feel.gd:89-114]`) and zero board test (`0` matches for `board` in `tools/control_feel.gd`, `[READ]`). `core/player.gd:458-463` ignores `event.relative` and reads `event.screen_relative.x * LOOK`, returning early if `Time.get_ticks_msec() < Net.look_from` (`[READ core/player.gd:458, 462]`). A synthetic `InputEventMouseMotion` passed to `Input.parse_input_event(ev)` in headless mode must assign `ev.screen_relative = Vector2(px, 0.0)` directly (`300.0 px * 0.0025 = 0.75 rad`), or `car_look` never moves (`[MODELED]`). | **shown** |
| **R35-4** | **P1** | **`tools/sweep.json` `controlfeel_camera` lacks a negative control (`--controlfeel-break=return`) for the `1.2 s / 3.0` regression and omits `CONTROLFEEL FAIL\|ERROR\|Parse Error` in `"fail"`** | `tools/sweep.json:232` runs `controlfeel_camera` with `"break": ["--controlfeel-break=curve", "--controlfeel-break=weight", "--controlfeel-break=cine"]` and `"fail": "SCRIPT ERROR"` (`[READ tools/sweep.json:232]`). Without adding `"--controlfeel-break=return"` `[NEW]` (setting `Controls.look["car_return_after"] = 1.2` and `Controls.look["car_return_rate"] = 3.0` in `tools/control_feel.gd:51-58`), `sweep_audit.py` never proves the check catches the pre-725 timing. Also, spawning `base:sedan`, `base:tank`, and `base:skateboard` on the existing elevated `AT + Vector3(0, FLOOR, 0)` slab (`[READ tools/control_feel.gd:223]`) avoids three `4.3 s` airport terrain builds (`_get_in()` at `tools/control_feel.gd:302-312`), keeping all 6 trials (`car×mouse`, `car×stick`, `board×mouse`, `board×stick`, `tank`, `board+smg+held_fire`) under `~35 s` inside the `150 s` sweep budget (`[MODELED]`). | **shown** |

## Coverage matrix required for `#658` (`NOW.md:461`)

| Case | Mount | Input | Sample 1 (`t = 1.8 s`, past old `1.2 s`) | Sample 2 (`t = 4.0 s`, past `3.0 s` + `0.35 s` stick settle) | Expected under old `1.2 s / rate 3.0` (`--controlfeel-break=return` `[NEW]`) |
| --- | --- | --- | --- | --- | --- |
| **C1** | `base:sedan` | Mouse (`screen_relative.x = -320`) | `absf(car_look - a0) < 0.01` (holds) | `absf(car_look) < absf(a0) * 0.55` (eased at rate `1.5`, not instant) | **FAIL** at `1.8 s` (`0.6 s` of `rate 3.0` decays `car_look` by `~83%`, `[MODELED: 1 - exp(-1.8)]`) |
| **C2** | `base:sedan` | Stick (`JOY_AXIS_RIGHT_X = 0.6` for `0.4 s`) | `absf(car_look - a_settled) < 0.01` (sampled after `0.4 s` settle -> `t = 2.2 s`) | `absf(car_look) < absf(a_settled) * 0.55` at `t = 4.2 s` | **FAIL** at `2.2 s` (`_look_idle ~ 1.85 s > 1.2 s`) |
| **C3** | `base:skateboard` | Mouse (`screen_relative.x = -320`) | `absf(car_look - a0) < 0.01` at `1.8 s` | `absf(car_look) < absf(a0) * 0.55` at `4.0 s` | **FAIL** at `1.8 s` |
| **C4** | `base:skateboard` | Stick (`JOY_AXIS_RIGHT_X = 0.6` for `0.4 s`) | `absf(car_look - a_settled) < 0.01` at `2.2 s` | `absf(car_look) < absf(a_settled) * 0.55` at `4.2 s` | **FAIL** at `2.2 s` |
| **C5** | `base:tank` | Mouse (`screen_relative.x = -320`) | Holds at `1.8 s` | **Still holds** at `4.0 s` (`absf(car_look - a0) < 0.01`, `vehicle.tank` non-empty, `[READ core/player.gd:830]`) | Holds (unchanged exclusion) |
| **C6** | `base:skateboard` + `me.weapon = "base:smg"` | Mouse + held `Input.action_press("fire")` | Holds at `1.8 s` | **Still holds** at `4.0 s` (`_trigger == true`, `[READ core/player.gd:2434]`), then eases within `1.0 s` after `action_release("fire")` | Holds while held (unchanged exclusion) |

## Proposal (smallest diff in `tools/control_feel.gd` and `tools/sweep.json`)

```gdscript
# tools/control_feel.gd — add in run() beside broken checks (around line 54):
	if broken.has("return"): # [NEW]
		Controls.look["car_return_after"] = 1.2
		Controls.look["car_return_rate"] = 3.0

# tools/control_feel.gd — helper for headless mouse look:
func _mouse_x(px: float) -> void: # [NEW]
	var ev := InputEventMouseMotion.new()
	ev.relative = Vector2(px, 0.0)
	ev.screen_relative = Vector2(px, 0.0)
	Input.parse_input_event(ev)
	Input.flush_buffered_events()
```

And in `tools/sweep.json:232`, append `"--controlfeel-break=return"` `[NEW]` to `"break"` and expand `"fail"` to `"CONTROLFEEL FAIL|ERROR|Parse Error|SCRIPT ERROR"`.

## What I did not check
- Did not inspect the unpushed local edits currently sitting on Mac slot 2 (`b76698a18` noted in `NOW.md:459`, `[UNCHECKED]`), and did not run `godot --headless` (`load`, `remap`, `controlfeel_camera`) (`[UNCHECKED]`, Rule 6).
