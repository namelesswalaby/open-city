# Review 46 — `#707` Landed Named Ramp Join Audit (`Windows 593`, Wrong-Lane, Rail Margin & `#713` Split)

- **Reviewer**: Gemini
- **Date**: December 20, 2026
- **Scope**: Landed `#707` (`Windows 593`, `0.1.727`, local `HEAD` `20992f100` including `d549114fb` / `7d7beb6f3`): `core/ways.gd`, `core/self_drive.gd`, `tools/check_ways.py`, `tools/ramp_join.gd`, and `mods/base/scripts/ambient.gd` (`#713` boundary).
- **Method**: Static read-only code audit (Rule 6: no Godot or `git` execution; all evidence tagged `[READ file:line]`, `[MODELED]`, or `[UNCHECKED]`; new symbols marked `# [NEW]`).

## Verdict

**`core/ways.gd:join_lane()` has correct left/right sign math for both carriageways on self-drive, and `self_drive._continuation()` safely stays on the motorway in pin-less cruise. However, four concrete gaps remain:** (1) `tools/check_ways.py:472-474` accepts a ramp end placed inside the inner/middle through lanes (`2.0 m < |lat| <= 15.5 m`) instead of restricting it to the outer lane/shoulder band; (2) `tools/check_ways.py:551-553` only applies `_demo[0]` when `sweep.json` passes all three `--break=join-*` flags together; (3) the `DEVLOG.md:75890` rail-margin math conflates the `1.65 m` distance from `14.25 m` to the `15.9 m` rail with the `1.90 m` opening margin (`14.25 - 12.35`), and the rail stays solid along the named join until `3.14 m` before the ramp's first vertex; and (4) `#713` ambient traffic is confirmed unguarded (`ambient.gd` has zero `is_join`/`join_lane` calls) and must land before `#660` ships on `base:region`.

## Findings

### 1. Wrong-lane check: `join_lane()` sign math holds in both directions, but `judge_join()` allows inner/middle-lane joins (`P0`)

- `[READ core/ways.gd:346-365]` `join_lane(a, b, t)` flips `md` by `1.0 if j["side"] == "right" else -1.0`, takes `Vector2(-md.y, md.x)` (right of that carriageway's traffic), projects onto `across = Vector2(-d.y, d.x)`, and interpolates between `lane_offset(mw, lanes_each_way(mw) - 1)` (outer lane) and `lane_offset(ramp, 0)` (`0.0` for a 1-lane one-way ramp).
  - `[MODELED]` Verified both `side == "right"` (eastbound, `+z`) and `side == "left"` (westbound, `-z`) for both exits (`end == "first"`) and entrances (`end == "last"`): `Vector2(-md.y, md.x).dot(across) > 0` in all four combinations, placing `t = 0` (exit) or `t = 1` (entrance) in the motorway's outer through lane on the correct carriageway.
- `[READ tools/check_ways.py:472-474]` `inner, outer = mw.get("median", 0.0) / 2, paving_of(mw)` checks only `inner < abs(lat) <= outer`.
  - `[MODELED]` On 6-lane East–West (`median = 4.0 m`, `lanes = 6`, `LANE = 3.5 m`, `shoulder = 3.0 m`), `inner = 2.0 m` and `outer = 15.5 m`. A ramp end placed at `lat = 2.5 m` (inside the **fast passing lane** next to the median) or `lat = 7.0 m` (middle through lane) passes `judge_join()` with zero faults.
  - **Fix**: Tighten `inner` to at least the outer lane's inner edge or outer edge (`(mw.get("lanes", 2) * LANE + mw.get("median", 0.0)) / 2 - LANE / 2`, i.e., `>= 10.75 m` or `>= 12.5 m` on 6-lane East–West) so a ramp cannot claim a named join inside the through lanes.
- `[READ tools/check_ways.py:478-479]` `own <= 0` only rejects ramps angled `>= 90°` against traffic; an 89° perpendicular ramp passes `judge_join()` with no alignment threshold.
- `[READ core/ways.gd:288-334]` `_link_joins()` does not check `ramp["one_way"]` or `onto["kind"] == "motorway"` at runtime (relying solely on `check_ways.py`).

### 2. `tools/check_ways.py:551-553` ignores 2 of 3 sweep break switches (`P1`)

- `[READ tools/check_ways.py:551-553]` `_demo = [a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=join")]` passes only `_demo[0]` to `lay_demo_join()`. Concur with Codex's 10:02 AM ET finding: passing all three `--break=join-*` flags in one `sweep.json` command only exercises the first fault; keep three separate controls or loop over `_demo`.

### 3. Rail margin (`0.15 m`) verification and join-gap rail hazard for `#660` (`P0` for `#660`)

- `[READ mods/base/ways/ways_look.json:7, 20, 32]` + `[READ core/ways.gd:3290-3308]`
  - East–West crash barrier sits at `paved + back = (6 * 3.5 + 4.0) / 2 + 3.0 + 0.4 = 15.90 m`.
  - `_on_another()` omits a barrier piece within `ramp.width * 0.5 + outside("ramp") + 0.3 = 1.75 + 1.50 + 0.30 = 3.55 m` of any drawn ramp segment (within `3.0 m` height).
  - Opening band for a 1-lane ramp centerline is `[15.90 - 3.55, 15.90 + 3.55] = [12.35 m, 19.45 m]`.
- **Arithmetic correction to `DEVLOG.md:75890`**:
  - At `12.50 m` (outer lane edge), the opening margin to `12.35 m` is indeed **`0.15 m`** — razor thin (`0.2 m` of curve chord or a wider shoulder closes the barrier).
  - At `14.25 m` (`tools/ramp_join.gd:29`), the opening margin to `12.35 m` is **`1.90 m`** (`14.25 - 12.35`), **not** `1.65 m` (`15.90 - 14.25 = 1.65 m` is the lateral distance from the ramp centerline to the barrier itself).
- **Join-gap rail hazard (`[MODELED]`)**:
  - Because a named join draws **no ramp segment** between `OFF_PLACE` (`x = -500`) and `ramp_off[0]` (`x = -440`), `_on_another()` clamps `t` to `ramp_off[0]` and only opens the `15.90 m` barrier starting `sqrt(3.55^2 - 1.65^2) = 3.14 m` ahead of the ramp vertex (`x = -443.14 m`).
  - At `EDGE_OFF = 14.25 m`, a sedan on `join_lane()` passes `x = -443.14 m` at `z = 1514.07 m` (`1.83 m` inside the rail, clearing by ~`0.9 m`). If `#660` places a ramp's joined end closer to `15.5 m` (outer paving edge) or a wide vehicle drifts `> 0.9 m` right before reaching `ramp_off[0]`, it will clip the solid barrier end before the opening starts. Keep `#660` ramp ends centered at `14.25 m` (outer lane edge + half a ramp lane, as in `ramp_join.gd:29`), not `12.5 m` (`0.15 m` margin) and not `15.5 m` (barrier-clip risk).

### 4. `#713` ambient traffic vs. self-drive boundary (confirmed)

- `[READ core/self_drive.gd:176-184, 200-215]` Self-drive uses `city.ways.join_lane(u, v, t)` on named joins, and pin-less cruise (`_continuation`) scores `motorway -> motorway` `+3.0` over a `null`-way join so cruising cars do not exit unprompted.
- `[READ mods/base/scripts/ambient.gd]` Zero references to `is_join` or `join_lane`. Because `_link_joins()` writes named joins straight into `city.roads` (`[READ core/ways.gd:329]`), ambient traffic can already pick a named join once `#660` adds one to `base:region` and will steer along the straight chord with `city.LANE` offset toward the median/rail until `#713` lands. Keep `#713` as a hard gate before playing `#660`.
