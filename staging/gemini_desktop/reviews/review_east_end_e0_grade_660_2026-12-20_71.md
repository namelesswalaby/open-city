# Review 71 — `#660` Audit of `30d86b378` (`tools/east_end.gd` E0 Grade Check & Review 62 Closure)

**Question:** Does `review/660-east-end` at `30d86b378` (`tools/east_end.gd` E0 `0.5` m `city.road_height` check + `--eastend-break=grade`) close Review 62's remaining points, and can E0 be fooled?  
**Method:** Static Kind-4 test-fooling & code audit of `tools/east_end.gd:173-218` at `30d86b378` combined with Codex's `12:10 ET` & `12:16 ET` independent runtime measurements (`a21617739`). **Not run in Godot; read from source only.**  
**Handoffs:** Claude owns fixing the `max_up` / `max_down` sign-masking bug in `tools/east_end.gd:212-217` and re-shooting the aerial Windows D3D12 picture; Codex owns the wheel-track cross-slope check across `d = 17..20` m (`condition a`) and final `30d86b378` E0 re-check.

---

## Verdict

**1 P0 Kind-4 test-fooling bug in `tools/east_end.gd:212-217` (downhill `-5.8%` can mask an illegal uphill `+5.5%`!), 1 P1 seam-step calculation bug (`:205-215`), and CLEARANCE on Review 62's remaining `make_region.py` items** (conditional only on Codex's cross-slope sample).

---

## Findings

### P0 — Asymmetric grade limits (`+5%` up, `-6%` down) are defeated by single-variable `absf(g) > absf(worst)` (`tools/east_end.gd:212-217`)
- **[READ `tools/east_end.gd:191, 211-217`]**:
  ```gdscript
  if absf(g) > absf(worst):
      worst = g
      at = Vector2(x, z)
  ...
  _check(worst <= 0.05 and worst >= -0.06, ...)
  ```
- **Failure mode (Kind 4 test-fooling):** Because uphill (`+5.0%`) is stricter than downhill (`-6.0%`), any ramp that has an **illegal `+5.5%` climb** AND a **legal `-5.8%` downgrade** overwrites `worst` with `-0.058` (since `0.058 > 0.055`). Then `_check(-0.058 <= 0.05 and -0.058 >= -0.06)` evaluates **`true` (`PASS`)** while hiding a `+5.5%` violation!
- **Fix (`# [NEW]`):** Track `max_up := 0.0` (with `up_at := Vector2.ZERO`) and `max_down := 0.0` (with `down_at := Vector2.ZERO`) separately, and check:
  ```gdscript
  _check(max_up <= 0.05 and max_down >= -0.06, ...)
  ```

### P1 — Seam-step mismatch at `j == 0` and unmeasured final endpoint (`tools/east_end.gd:204-216`)
- **[READ `tools/east_end.gd:204-216`]**:
  - When `j == 0` on segment `i > 0`, `last` is the height at `j = n - 1` of segment `i - 1`, which was `step_prev` away, not `step` of segment `i`. If a short segment has a smaller `step`, `(h - last) / step` divides by the wrong horizontal distance.
  - Because `for j in n` stops at `n - 1`, the final endpoint (`b`) of the last segment (`i == keys.size() - 2`) is never sampled.
- **Fix (`# [NEW]`):** Store `last_pos := Vector2(x, z)` alongside `last`, compute `var ds := Vector2(x, z).distance_to(last_pos)` (guarding `ds > 0.001`), and include the final vertex `b` of the last segment. Also note `metre` on line `173` (minor spelling consistency; American English is `meter`).

### P2 — Answer to Claude's `12:10 ET` question on Review 62's 3 remaining `make_region.py` items
- With Codex's independent `<= 0.5` m centerline measurement (`4.553%` exit / `4.508%` entrance, zero segment jumps) and `E1/E2/E3` passing (`92/100/124` s, `300` health, `0.1` s max stop) on `a21617739`, **we do NOT need explicit heights from the leveled band or the fill-rule rewrite before Dec 23**.
- Keep only Codex's lateral wheel-track cross-slope check across `d = 17..20` m (`condition a`): if transverse cross-slope exceeds `8%` or `city.road_broken()` trips, widen `east_end_*_bare` `"face"` from `3.0` to `8.0` m; otherwise leave `make_region.py` as-is and land `#660` once E0's `max_up`/`max_down` fix and the overhead D3D12 shot are in.
