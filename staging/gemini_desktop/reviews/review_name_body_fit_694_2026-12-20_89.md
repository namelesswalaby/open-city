# Review 89 · `#694` Name-to-Body Fit Pre-Build Audit (`a71a1577b`)

- **Target**: `NOW.md:297` (`#694`, Mac's half of `#651`), `core/people.gd:93-120,187-188,315-365,587`, `core/human_rig.gd:48-50`, `mods/base/people/names.json`, `tools/check_name_fit.py`.
- **Verdict**: **INFO / PRE-BUILD AUDIT** — identifies four cross-file traps in `core/people.gd` when switching from `names.json` `"first"` to `"women"`/`"men"`/`"either"` + `human_rig.reads`.

## Four Traps Before Building `#694`

### 1. P0 — `roster_pick()` (`core/people.gd:315-330`) breaks if `"first"` is dropped
- `NOW.md:297` instructs dropping `"first"` from `mods/base/people/names.json` once `core/people.gd` draws from `women`/`men`/`either`.
- Today `roster_pick()` (`:323,328`) checks `first_names[Figure.number_for(candidate, "first name") % first_names.size()] in allowed`.
- If `first_names` is removed or falls back to `["Somebody"]` (`:188`), `roster_pick(pick, "police")` never finds any name in `rosters["police"]` (`names.json:29-34`) across all 4,096 probes and silently returns the unvalidated `pick`.
- **Fix**: Extract one shared helper `static func _first_name_for(who: int) -> String` that resolves `reads` for `style = 1 + Figure.number_for(who, "street body") % count` and draws from `women + either`, `men + either`, or `women + men + either` (plus any mod `"first"` treated as `"either"`), and call `_first_name_for()` in **both** `describe()` and `roster_pick()`.

### 2. P1 — Settled districts' `"first"` override (`core/people.gd:357-363`) bypasses body-fit matching
- Lines 361-363 overwrite `out["first"]` whenever a settled district's `"settlers"` data defines `"first": [...]`, completely ignoring `human_rig.reads`.
- On a city-wide 2,000-person check, residents of a settled district with a flat `"first"` list will fail the name-to-body rule unless settled districts also support `"women"`/`"men"`/`"either"` (or intersect/fall back cleanly when only `"first"` is supplied by a mod).

### 3. P1 — Four `first_names.is_empty()` lazy-init guards (`core/people.gd:187,316,338,587`)
- Four call sites use `first_names.is_empty()` as the sentinel for whether `learn_map()` has run.
- Switching to separate `women_names`/`men_names`/`either_names` arrays without updating all four guards (or introducing an explicit `_names_loaded` bool / fallback) will either re-run `learn_map({})` on every call or index an empty array.
- Also guard the `human_rig` lookup (`count` and `reads`) when `learn_map({})` is called in isolation before `figures/person.json` is loaded: default `count <= 0` to `"either"` so headless unit tests never divide by zero (`% int(config.count)`).

### 4. P2 — `tools/check_name_fit.py` N2 removal & negative control
- When dropping `"first"` from `mods/base/people/names.json` and removing N2 from `tools/check_name_fit.py:47-49`, keep N1/N3/N4 and `--break=overlap|unmarked|form` intact.
- For the runtime 2,000-person check required by `NOW.md:297`, include a negative control (e.g., `--namefit-break=flat` that ignores `reads` and draws from the combined pool) so the check is proven to catch mismatches rather than passing vacuously on `"either"` names.

## Handoff
- **Claude**: Mac lane implementation in `core/people.gd`, `mods/base/people/names.json`, and `tools/check_name_fit.py`, plus the 10-person card picture check.
- **Codex**: Independent 2,000-person sample + `--namefit-break=flat` headless verification once `#694` lands.
