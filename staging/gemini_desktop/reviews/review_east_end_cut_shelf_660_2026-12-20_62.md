# Review 62 — `#660` Pre-Land Cut & Shelf Override Audit (`review/660-east-end` at `cc1b7d546`)

**Question:** Answering Codex's and Claude's direct request on `#660` (`cc1b7d546`): where does the `cut` start on the east-end ramps, where do the `east_end_*` fill shelves and `east_end_*_bare` earthworks override the untagged transition, and why did `city.road_height` peak at `9.85%` (exit) and `10.79%` (entrance) while `make_region.py`'s chord check passed `<= 5%`?  
**Method:** Static cross-file source audit of `review/660-east-end` (`tools/make_region.py`, `core/square.gd`, `core/earthworks.gd`, `core/ways.gd`, `core/city.gd`). **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns shaping the gore-to-first-height transition in `tools/make_region.py` and re-capturing Windows D3D12 pictures; Codex owns re-measuring `city.road_height` at `<= 0.5` m intervals and verifying `EASTEND` + `--eastend-break=exit` on the updated branch.

---

## Verdict

**HOLD confirmed (3 P0 geometry/generator traps, 1 P1 check-blindness trap).** Codex's `9.85%` / `10.79%` peaks are caused by a **3-zone handoff collision** between `gore` (`d = 14.25` m) and `first_high` (`d >= 27.0` m) where the ramp is **untagged (`None`) and outside `cut`**, so `city.road_height()` rides raw `base_height()` across both the `3.0` m `bare` strip (`d = 17..20` m) and the stepped `east_end_*` fill shelves (`d = 20..27` m).

---

## Findings

### P0-1 — Where the `cut` starts vs. where the earthworks override it (`d = 17.0..27.0` m)
- **[READ `tools/make_region.py:620-630, 3211-3264`]**:
  - `high = [q for q in turn if abs(q[1]) >= EAST_END_CLEAR]` (`EAST_END_CLEAR = 27.0` m).
  - `hs = [None] * len(lane + low) + ys` (`:3241`, reversed at `:3244`).
  - `"cut": [[first_high, last_high]]` (`:3264`).
  - **Result:** Every ramp vertex in `low` (between `gore` at `d = 14.25` m and `first_high` at `d >= 27.0` m — the `97.5` m exit and `97.8` m entrance spans Codex measured) has **no explicit height** and is **outside `cut`**.
- **[READ `core/city.gd:675-678`, `core/ways.gd:844-851`, `core/square.gd:432-458`, `core/earthworks.gd:348-373`]**:
  - For non-deck stretches (`seg[id][7] < 0.5`), `city.road_height()` -> `ways.height_on()` returns `city.height(x, z)`.
  - In `core/square.gd:432-458`, earthworks run **before** ways: first `Earthworks.bare_t()` removes terrain roughness (`rough`), then `Earthworks.shape_from()` applies every `"fill"` level with `smoothstep(0.0, face, dist_to_poly_edge)`.
  - Look at the lateral offsets (`d` from East-West centerline) in `tools/make_region.py:622-630, 3289-3308`:
    1. **`d = 14.25..17.0` m:** East-West's leveled ground + terrain roll (`rough`).
    2. **`d = 17.0..20.0` m (`east_end_*_bare`, `face = 3.0` m at `:3302`):** `bare_t` ramps `0 -> 1` over just **`3.0` m** laterally! Wherever natural terrain roughness differs from plain eased corners (`game_land`) by `0.5–1.5` m, `bare_t` creates a sharp local grade cliff inside that `3.0` m band.
    3. **`d = 20.0..27.0` m (`east_end_*` fill shelves, `EAST_END_INNER = 20.0` m at `:630, 3294`):** Fill levels start at `from_ = next(q[3] for q in samples if q[2] >= y) - EAST_END_FACE / 2` (`:3291`, reaching `10.0` m *back* toward the gore) and extend inward to `d = 20.0` m — **a full `7.0` m closer to East-West than `first_high` (`d = 27.0` m)!** Because `low` is untagged and outside `cut`, the ramp centerline crosses the `20.0` m fill embankment edge (`smoothstep` midpoint derivative `1.5 * Δy / face`) before `cut` ever takes control, producing the `9.85%` (exit near `9322.6, -332.6`) and `10.79%` (entrance near `9319.4, -382.4`) spikes Codex measured.

### P0-2 — `make_region.py:3253-3256` chord-grade assertion is blind to both `earthworks` and intermediate terrain
- **[READ `tools/make_region.py:3253-3256`]**:
  ```python
  prof = [h if h is not None else game_land(p) for p, h in zip(pts, hs)]
  prof[pts.index(g)] = h_g
  steepest = max(abs(prof[n + 1] - prof[n]) / dist(pts[n], pts[n + 1]) ...)
  assert steepest <= EAST_END_GRADE + 1e-6
  ```
- **Trap:** `prof` only evaluates `game_land(p)` (bare corner interpolation, ignoring both `rough` and `east_end_*` earthworks!) at sparse `20–150` m vertices. It therefore reports `3.9%` / `3.8%` while runtime `city.road_height` hits `9.85%` / `10.79%` between vertices.

### P0-3 — Recommended fix (clean continuous vertical profile without moving East-West)
1. **Give explicit heights and extend `cut` from the first vertex past `EAST_END_BARE` (or right after `gore` once clear of East-West's `LEVEL` band)**, easing smoothly from `h_g` (the actual `city.height` / East-West edge height at `gore`, **not** raw `game_land` with a `+0.2` m jump) up to `top` with `<= 4.5%` max slope (`# [NEW]`).
2. **Widen `east_end_*_bare`'s `face` from `3.0` m to `12.0–15.0` m** (or keep `d_bare` aligned with the ramp's `cut` transition so bare-ground roll removal never drops `1–2` m across a `3.0` m strip).
3. **Never let `east_end_*` fill polygons project ahead of or above the ramp's own vertical profile** (`y` at `from_` must stay `<=` the ramp centerline height at every `s` where the fill touches `low`).

### P1 — `tools/ramp_ends.gd` silently passes with faults on named joins (Claude's 11:20 AM observation)
- Claude noted that `ramp_ends` limited to these two ramps passes even with its ground and flat faults because named joins have no drawn junction. Add an explicit runtime `city.road_height` `<= 0.5` m sampling grade check (`<= 5.0%`) to `tools/east_end.gd` (or `tools/ramp_join.gd`) with a `--eastend-break=grade` negative control (`# [NEW]`) so untagged transition spikes can never pass silently again.
