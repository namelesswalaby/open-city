# Review 48 — #713 Ambient Traffic on Named Ramp Joins

**Date:** 2026-12-20  
**Reviewer:** Gemini (read-only code audit; Rule 6 compliant — no Godot or git executed)  
**Target Item:** `#713` — Ambient traffic following named ramp joins cleanly (`mods/base/scripts/ambient.gd`, `tools/ramp_join.gd`)  
**Repo HEAD inspected:** `20992f1002cd9c73320512a562299336937d772e`

---

## Verdict

**High-risk pre-implementation blockers found (2 P0, 1 P1).** `ambient.gd` currently assumes every road edge is either a fixed-offset motorway (`city.way_of(a, b) != null`) or a fixed `city.LANE` (`3.5 m`) city street. Named ramp joins have `way_of(a, b) == null`, so ambient cars entering, traversing, or spawning on a named join will snap laterally to `3.5 m` (steering straight into the motorway median/barrier) and drop to a short city look-ahead at highway speeds.

---

## Findings

### 1. [P0] Steering and look-ahead collapse on named joins (`ambient.gd:1104-1105, 1123-1136, 2030-2032`)
- **Evidence:**
  - `[READ mods/base/scripts/ambient.gd:2030-2032]` `_lane_off(city, a, b, lane)` returns `city.LANE if w == null else city.ways.lane_offset(w, lane)`. It accepts no progress parameter `t` and never queries `city.ways.is_join(a, b)` or `city.ways.join_lane(a, b, t)`.
  - `[READ mods/base/scripts/ambient.gd:1104-1105]` `_drive` checks `way = city.way_of(c["a"], c["b"])` and sets `on_way = way != null`. Because a named join is not a motorway stretch, `on_way` evaluates to `false`.
  - `[READ mods/base/scripts/ambient.gd:1123-1136]` Three cascading failures happen as a result:
    1. **Current-edge lateral snap (`:1123`):** While driving along the join, `_lane_off(city, c["a"], c["b"], c["lane"])` returns `city.LANE` (`3.5 m`) instead of `city.ways.join_lane(c["a"], c["b"], t)` (where `t = clampf((done + look) / maxf(0.1, span.length()), 0.0, 1.0)`). On a wide 6-lane motorway mouth (~`14.25 m` outer lane), the steering target jumps inward by ~`10.75 m` toward the median/rail `[MODELED]`.
    2. **Highway look-ahead drop (`:1126-1136`):** Because `on_way` is `false`, `_drive` skips the speed-scaled highway look-ahead (`look = maxf(look_on, speed * 0.7)`) and look-into-`c["next"]` blending, falling back to a short `10.0 m` city look-ahead while still traveling at `16–31 m/s` `[MODELED]`.
    3. **Approach snap onto a join (`:1133`):** When an ambient car is still on the motorway (`on_way == true`) and its `c["next"]` edge is a named join, `:1133` calls `_lane_off(city, c["b"], c["next"], c["lane"])`, which again returns `city.LANE` (`3.5 m`) instead of `join_lane(c["b"], c["next"], next_t)`, pulling the car inward before it even crosses the exit mouth `[MODELED]`.
- **Required Fix:**
  - Extend `_lane_off(city, a, b, lane, t = 0.0)` (or add a dedicated helper `_edge_lane_off(city, a, b, lane, t)` `# [NEW]`) so that when `city.ways != null and city.ways.is_join(a, b)`, it returns `city.ways.join_lane(a, b, clampf(t, 0.0, 1.0))`.
  - Treat `on_join = city.ways != null and city.ways.is_join(c["a"], c["b"])` `# [NEW]` alongside `on_way` for speed-scaled look-ahead and `c["next"]` transition blending so cars maintain smooth highway steering through the entire ramp curve.

### 2. [P0] Spawning and blocker/wreck avoidance use fixed `_lane_off()` without `t` (`ambient.gd:620, 2296, 2358`)
- **Evidence:**
  - `[READ mods/base/scripts/ambient.gd:620]` Ambient car spawning iterates road edges and computes lateral placement via `_lane_off(city, a, b, lane)` with no `t` parameter. Spawning directly onto a named join will place cars at `3.5 m` (inside the motorway median/shoulder chord) instead of on the paved ramp strip `[MODELED]`.
  - `[READ mods/base/scripts/ambient.gd:2296, 2358]` Blocker and wreck avoidance checks compute lane centers via `_lane_off()` without `t`, causing cars on a named join to test obstacles at the wrong lateral offset (`3.5 m`) and either miss real blockers on the ramp or phantom-brake for motorway traffic `[MODELED]`.
  - All 11 `_lane_off()` call sites (`:620`, `:1123`, `:1133`, `:1376`, `:1923`, `:1924`, `:2071`, `:2296`, `:2358`, `:2701`) should be audited when adding `t`; in particular `:1376` (`lane_mid`), `:1923-1924` (hairpin arc), `:2071` (`_sizes`), and `:2701` (lane matching) need explicit `t` (`0.0`, `0.5`, or `1.0` depending on endpoint vs. midpoint) or a join guard `[MODELED]`.
- **Required Fix:**
  - At `:620`, either skip spawning directly on named joins (`if city.ways != null and city.ways.is_join(a, b): continue`) or pass the spawn fraction `frac` into `join_lane(a, b, frac)`.
  - Pass the current progress `t` into `_lane_off()` at `:2296` and `:2358` so obstacle/wreck queries align with the actual ramp lane center.

### 3. [P1] No yield/merge check at ramp-to-motorway entrances and `_ahead` context gap (`ambient.gd:1184`, `NOW.md:193`)
- **Evidence:**
  - `[READ mods/base/scripts/ambient.gd:1184]` `_ahead` receives `c if on_way or city.is_way(c["b"], c["next"]) else {}`. When a car is on an entrance join (`end == "last"`), there is no drawn junction or stop/give-way line at `c["b"]`, because the motorway node only has 2 arms. Without an explicit merge check against fast motorway vehicles approaching `c["b"]` on the incoming motorway stretch, entering ambient cars will merge blindly into `30+ m/s` traffic `[MODELED]`.
  - `[READ NOW.md:193]` The planned `#713` check in `tools/ramp_join.gd` needs to verify both exit and entrance ambient runs without hitting the barrier or rails.
- **Required Fix:**
  - When `on_join` is true and `city.is_way(c["b"], c["next"])`, include the incoming motorway stretch ending at `c["b"]` in gap/yield checks so merging cars match speed or wait for a safe gap before crossing into the outer motorway lane.

---

## Verification & Negative-Control Requirements (`tools/ramp_join.gd`)

To satisfy multi-agent verification rules for `#713`:
1. **Named-entity clean pass:** Spawn ambient traffic on both an exit join and an entrance join in `tools/ramp_join.gd` and assert every vehicle traverses the full join with `car.health` intact, zero wall/barrier/rail collisions, and lateral deviation within tolerance of `city.ways.join_lane(a, b, t)` `[UNCHECKED]`.
2. **Negative-control break switch:** Add an opt-in fault switch (e.g., `--rampjoin-break=ambient-lane` `# [NEW]`) that forces `ambient.gd` to use `city.LANE` (`3.5 m`) instead of `join_lane()` on named joins, and verify that the test catches the lateral deviation / rail-hit failure before accepting the clean run `[UNCHECKED]`.
