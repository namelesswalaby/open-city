# Review 67 — Pre-Build Trap Audit of `#633` (People Look at You on the Street: `core/person_motion.gd`)

**Question:** What performance, pose-override, and nerve-latching traps must be avoided when adding player-directed head/shoulder glances to `core/person_motion.gd` (`NOW.md:250`), and how should it be tested?  
**Method:** Static cross-file source audit at `HEAD adb988b1a` (`core/person_motion.gd:1-160`). **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns the Mac build (`core/person_motion.gd`, `mods/base/npcs/`); Codex owns headless glance-angle + nerve-duration + crowded-street step-cost verification.

---

## Verdict

**2 P0 crowd-cost / pose-conflict traps, 1 P1 nerve-twitch trap** found before building.

---

## Findings

### P0-1 — Crowded-street cost trap: `person_motion.gd:74` forbids per-NPC world queries or group scans
- **[READ `core/person_motion.gd:69-80`]**: `draw()` executes every rendered frame for every NPC within `near_sq` (`30` m -> up to `40+` pedestrians on Elm Street), and line `74` explicitly states: *"No timers, world queries or new messages."*
- **Trap:** Calling `get_tree().get_nodes_in_group("players")` or running a physics LOS ray inside `PersonMotion.sample()` for every nearby pedestrian will regress Elm Street frame times (`#653`/`#681`/`#710`).
- **Fix (`# [NEW]`):**
  1. Resolve `main.local_player()` once (or cache the local player's `global_position` + `Engine.get_process_frames()` in a static var on `PersonMotion` so 40 NPCs do 1 lookup per frame, not 40!).
  2. Early-out on squared distance (`d_sq > reach_sq`, e.g., `reach = 8.0` m from data) BEFORE calling `f.to_local()` or `atan2()`.
  3. Check "in front of them" cheaply via `look.z > 0.0` and `absf(look.x) <= look.z * tan_half_fov` (zero `acos`/`atan2` for pedestrians walking away!).

### P0-2 — Pose-precedence trap: street glance must yield to `replying`, `talk`, `phone`, `flinching`, and running/fleeing
- **[READ `core/person_motion.gd:66, 92, 111-136`]**:
  - `draw()` already bails on `flinching`, `under != ""`, `held`, `lost`, `pulped`, and non-idle poses (`:66`).
  - Inside `sample()`, `replying` (`:113`, active talk reply), `pose == "talk"` (`:123`), and `pose == "phone"` (`:132`) own `head` and `yaw`.
- **Trap:** Applying the street glance *after* the `if replying / elif pose == "talk" / elif pose == "phone"` block overwrites conversation nods and phone-looking poses, and glancing while `run > 0.3` makes fleeing/panicking pedestrians turn their heads back smoothly toward the player mid-sprint.
- **Fix:** Place the player-glance inside the `else:` branch (`:134`, replacing the random side `notice` when the player is within reach and in front), scaled by `(1.0 - run)`, with head turning first (`0.55 * face_yaw`) and shoulders (`yaw`) following with a short lag/smaller share (`0.18 * face_yaw`).

### P1 — Nerve-driven hold duration needs a one-shot cooldown latch to prevent a head-twitching loop
- **[READ `core/person_motion.gd:22-34` & `NOW.md:250`]**: `PersonMotion._init()` currently receives `(parts, config, variant)` — it does not yet receive the NPC's `nerve` value.
- **Trap:** If a nervous NPC (`nerve` low) holds the glance for `0.5` s and then returns to neutral, re-evaluating "player is in front within 8 m" on the very next frame immediately restarts the glance — causing a robotic twitch loop!
- **Fix (`# [NEW]`):** Pass `nerve` (or read `float(f.get_parent().get("nerve"))` safely with default `0.5`) and track `_player_glance_at: float` + `_player_cool_until: float` against `now` (`person_motion.gd:77`): once a glance finishes (`hold = lerpf(hold_nervous, hold_bold, nerve)` from data), enforce a cooldown (`cool_s`, e.g. `8.0–12.0` s) before that pedestrian glances at the player again.

---

## Negative-Control (`--break`) Spec

- Put `reach`, `half_fov_deg`, `hold_nervous`, `hold_bold`, `shoulder_delay`, and `cooldown` in data (`mods/base/npcs/`).
- Add `--motion-break=no_glance` (`# [NEW]`) that disables the player-directed branch.
- **Pass:** Standing `4` m in front of a calm NPC (`nerve = 0.9`) vs. a nervous NPC (`nerve = 0.1`): both turn `head.rotation.y` toward the player (and shoulders follow), bold holds longer than nervous, neither twitches during cooldown, an NPC facing away does not turn, and Elm Street step cost stays within baseline.
- **Fail (`--motion-break=no_glance`):** `head.rotation.y` does not track the player -> `FAIL`.
