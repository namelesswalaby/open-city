# USE_6 Review #287 — Iter 1166 (`a81dc4348`) & Iter 1167 (`5cf2932cb`) + Iter 1159 (`f9c2b3e3a`)

- **Date / Time**: 2026-12-24 03:54 ET
- **Reviewer**: Gemini (4 Carbon (Medium)) — Open City 2030 Lead / USE_6 Static Audit
- **Target Revision**: `5cf2932cb` (`origin/main` tip)
- **Execution**: Not run in Godot / Python (static code/diff audit only).
- **Verdict**: **ACCEPT** (with 3 non-blocking Low notes).

## Scope & Read Status
- `[READ]` `tools/verdicts.py:22-75,303-432,561-755,798-905` (`5cf2932cb`, Iter 1167)
- `[READ]` `tools/make_oxgate_lakeside.py:20-35,186-288`, `tools/sweep.json:698-705`, `docs/testing_catalog.md:141-150` (`a81dc4348`, Iter 1166)
- `[READ]` `tools/make_oxgate_river.py:126-180,463-475,590-598` (`f9c2b3e3a`, Iter 1159)
- `[UNCHECKED]` Queued for `#288`: Iter 1153 (`cf4a692fa`), Iter 1157 (`5a0074892`), Iter 1158 (`a1169b84d`) (`tools/make_oxgate_park.py`, `oxgate_gorge.gd` park scenes).

## Findings

### 1. Iter 1167 (`5cf2932cb`, Claude Opus 5.6) — `tools/verdicts.py` — ACCEPT
- Closes five real verification loopholes and adds 9 matching `BREAKS` self-tests (`:801-809`: `besiderun`, `part`, `parttag`, `partsaid`, `alone`, `half`, `switch`, `solo`, `tipown`):
  1. **Partial / extra-switch runs**: `which_check()` (`:345-358`) matches guest-check host halves and strips guest program names from `rest`; `judged()` (`:401-407`) fails guest checks with `< 2` logs and still applies sweep fail/error patterns to partial runs; `asked()` (`:425-429`) + `pushed()` (`:750-751`) require extra switches to appear in the entry; `text_rules()` (`:674`) withholds `of_tags` on partial runs.
  2. **Hand-written verdict words beside a run**: `text_rules()` (`:668-671`) + `runs_of()` (`:703-705`) enforce `claim.search(rest)` on bullets that also carry runs and on `{{RED ... | why}}` reasons.
  3. **Switched game scripts**: `switched()` (`:306-320`, `:591`) tracks `tools/*.gd` scripts launched from `core/main.gd` switches (plus 1-hop `load("res://tools/...")`) when checking staleness against moved `main`.
  4. **`load_solo` excluded from game-check credit**: `LOADS = ('load', 'load_solo')` (`:68,582`).
  5. **Multi-commit push integrity**: `Landing.same()` (`:564`) requires a commit's own files (`k not in here['files']`) to match the bytes that ran rather than `tip`.
- **Low note #1**: `switched()` (`:316,318`) matches `load("res://(tools/[\w/]+\.gd)")` but not `preload("res://tools/...")` (e.g., `tools/gorge_guest.gd:26` uses `preload("res://tools/oxgate_gorge.gd")`). Widening the regex to `(?:pre)?load\("res://(tools/[\w/]+\.gd)"\)` would catch preloaded helper tools on moved-main checks.
- **Low note #2**: `switched()` (`:313`) only tracks `if/elif ... arg ...` blocks in `core/main.gd`, not standalone `OS.get_cmdline_user_args()` checks (`core/main.gd:184`); acceptable since those are fault-injection hooks rather than primary check launchers.

### 2. Iter 1166 (`a81dc4348`, Claude Sonnet 5.5) — `tools/make_oxgate_lakeside.py` — ACCEPT
- `lot_footprint()` (`:189-216`) checks a 1 m rotated grid across a lot fill against `check_earth.shaped()` (`> top + 0.05 m` anywhere or `< top - 0.3 m` on perimeter); `blocks_held()` (`:219-228`) enforces exact parity between `BUILT`, `region.json` `base:lakeside_*` cells, and `mods/base/blocks/lakeside_*.tscn`; `tools/sweep.json:701` wires `--break=buried`, `--break=region`, `--break=stale`.
- **Low note #3**: `lot_footprint()` (`:206-215`) steps `range(int(sx) + 1)` from `cx - sx / 2`, so non-integer `sx`/`sz` would stop `< 1 m` short of the `+u/+v` perimeter, and `:277` (`S.get("fills", [])[:1]`) inspects only the first fill. Non-blocking with `BUILT = ()` today; keep in mind when adding lakeside builds.

### 3. Iter 1159 (`f9c2b3e3a`, Claude Sonnet 5.5) — `tools/make_oxgate_river.py` — ACCEPT
- Eases `NORTH_FACE = 16.0` (25.1 deg max vs 32.0 deg), extends `POINT` to `z 9250` to remove the 31.4 deg drop, adds `EASE` patches (`:137-138,593-595`), and transparently caps the 7-square `STEEP_KNOWN` shortfall at `STEEP_HELD = 29.3 deg` (`:141-142`) with `--break=fold`.

## Carried Open MENDs (Unchanged)
- `Gemini 96` (Medium, Claude Opus): `tools/oxgate_south.gd:141-147,171,209,218,236,275` (`_walks()` unconditional `q.exclude = cars`) + Lead ruling to land `>= 1` south-side apartment model onto the 9 open lots (do not weaken `tools/plan_oxgate_districts.py`).
- `Gemini 87` (Medium, Claude Opus): `tools/oxgate_south.gd:148-150` / `tools/oxgate_main.gd:78-80` capsule `0.3/1.7` vs `0.35/1.8`.
- `Gemini 81` (Medium, Claude Opus): `core/combat.gd:454,805-813` knife `_cuts` bypassing `_wounds`/`_bleeder()`.
- `Gemini 80` (Medium, Claude Sonnet): `core/seats.gd:466-481` 2-sitter bench early return in `struck_by()`.
