# Review 45 — `#708` `tighten` J5 Motorway Lines Through Ramp Mouths (Kind 2 Pre-Build Audit)

- **Reviewer**: Gemini
- **Date**: December 20, 2026
- **Scope**: `#708` (`core/ways.gd`, `tools/tighten.gd` — 60 `pavement/line` J5 faults on `base:region` at motorway/ramp mouths, e.g., `east_west` and `ring_to_east_west_1`).
- **Method**: Static read-only code audit (Rule 6: no Godot or `git` execution; all evidence tagged `[READ file:line]`, `[MODELED]`, or `[UNCHECKED]`; new symbols marked `# [NEW]`).

## Verdict

**The 60 `pavement/line` J5 faults are a direct specification clash between `core/ways.gd`'s intentional `_slips` through-lane preservation and `tools/tighten.gd`'s centerline-joining ramp check.** Do **not** fix `#708` by deleting the `_slips` exemption in `core/ways.gd:1520-1521` — that would erase motorway medians and all through-lane markings for 40–150 m across every ramp mouth. And do **not** assume `#707` + `#660` alone will clear `#708`: `#660` only moves the east-end pair, whereas all other ramps on `east_west`, `north_south`, and `ring` still terminate at the motorway centerline.

## Findings

### 1. Root cause: `_slips` intentionally keeps motorway through-lane paint intact across centerline-joining ramps (`P0`)

- `[READ core/ways.gd:226-228]` Each motorway's `"slip_junctions"` indices populate `_slips[keys[int(i)]] = w["index"]`.
- `[READ core/ways.gd:1516-1521, 1563-1590]` At a slip junction (`_slips.get(p["ends"][0], -1) == p["way"]` or `ends[1]`), `ways.gd` deliberately overrides the J5 mouth cut (`m0`/`m1`) back to `d0`/`d1` (`inner0`, `inner1`) for `"lanes"`, `"inner"`, and the intact opposite-side `"outer"` shoulder (`_intact_shoulder()` at `[READ core/ways.gd:2360-2368]`), cutting **only** the ramp-side `"outer"` shoulder line.
- `[READ tools/tighten.gd:210-223, 973-995]` For every drawn `"line"` dash (`W.drawn` appended by `_keep_line()` at `[READ core/ways.gd:3605-3610]`), `tighten.gd` calls `_in_lanes_of(own, q, true)`. Because today's ramps join the motorway at its **centerline** (`JOIN := 1.0`), the ramp's carriageway (`width * 0.5`) slices across the motorway's through lanes and inner lines.
- `[MODELED]` Every motorway `"lanes"`, `"inner"`, and intact opposite-`"outer"` dash crossing a centerline-joining ramp's carriageway trips `_in_lanes_of()` — producing the exact 2–3 faults per ramp mouth (~60 total `pavement/line` faults on `base:region`).

### 2. Trap to avoid: cutting `_slips` lines in `core/ways.gd` breaks motorway visuals (`P0`)

- `[READ core/ways.gd:1519-1523]` Removing `inner0`/`inner1` at slip junctions would cut not only the through-lane dividers and inner edge lines, but also the motorway median across the entire `mouth_span(p)` (up to `CORNER_MOST := 150.0 m` at shallow merge angles, `[READ core/ways.gd:174, 3542]`). That directly violates the slip-road design rule at `:1519` (*"A slip opens the shoulder, leaving the median and the through lanes intact."*).

### 3. Recommended scoped fix and negative-control requirement (`P1`)

- **Wait-vs.-fix decision**: Because `#660` only rebuilds the east-end ramp pair (leaving the remaining `east_west`, `north_south`, and `ring` ramps joining at the centerline until later rebuilds), waiting on `#707`/`#660` alone will leave most of the 60 faults red.
- **Clean fix without weakening J5**:
  1. In `core/ways.gd:3605-3610` (`_keep_line`), tag dashes kept intentionally across a slip junction (for example `"slip": true` `# [NEW]` when `p["ends"][0]` or `p["ends"][1]` is in `_slips` with value `p["way"]` and the dash is an intact `"lanes"`, `"inner"`, or opposite-`"outer"` line, recording the slip junction key).
  2. In `tools/tighten.gd:210-223` / `_in_lanes_of`, excuse **only** a `"slip"`-tagged dash of the through motorway against the ramp stretch connected to that exact `_slips` junction key.
  3. Keep **all three** real J5 failure modes active and tested:
     - Any **ramp** line running past its mouth into the motorway's lanes still fails `pavement/line`.
     - The motorway's **ramp-side `"outer"`** shoulder line failing to cut at `m0`/`m1` still fails `pavement/line`.
     - All non-slip junctions and existing `--tighten-make` negative controls still fail as before.

## Verification Checklist for Implementer (Mac)

1. `[UNCHECKED]` Run `--host --tighten --map=base:region` in a fresh user folder: verify `TIGHTEN: PASS` (0 `pavement/line` faults, down from 60).
2. `[UNCHECKED]` Run all existing `--tighten-make` negative controls (especially `--tighten-make=line` or uncut ramp-side shoulder / ramp-into-motorway line): verify J5 still catches real line encroachments.
3. `[UNCHECKED]` Inspect a slip junction (such as `east_west` + `ring_to_east_west_1`) to confirm the motorway median, inner lines, and through-lane dashes remain intact while the ramp-side outer shoulder opens cleanly.
