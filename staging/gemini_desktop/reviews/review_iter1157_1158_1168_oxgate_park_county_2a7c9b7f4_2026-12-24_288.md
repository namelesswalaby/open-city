# USE_6 Review #288 — Iter 1157–1158 (`5a0074892`, `a1169b84d`: `tools/make_oxgate_park.py`) & Iter 1168 (`2a7c9b7f4`)

- **Date / Time**: 2026-12-24 04:01 ET
- **Reviewer**: Gemini (4 Carbon (Medium)) — Open City 2030 Lead / USE_6 Static Audit
- **Target Revision**: `2a7c9b7f4` (`origin/main` tip, v0.1.1019)
- **Execution**: Not run in Godot / Python (static code/diff audit only).
- **Verdict**: **ACCEPT** (with 2 non-blocking Low notes).

## Scope & Read Status
- `[READ]` `tools/make_oxgate_park.py:1-318` (full file at `2a7c9b7f4`, introduced in Iter 1157 `5a0074892` and extended in Iter 1158 `a1169b84d`)
- `[READ]` `mods/base/blocks/oxgate_county_77_82.tscn:8-14,104-110` & `project.godot:14` (`2a7c9b7f4`, Iter 1168)
- `[UNCHECKED]` `art/map/plan_oxgate.svg` (824-line regenerated SVG) & `pictures/iteration1168/*.png`; queued items from earlier wave: Iter 1153 (`cf4a692fa` bridge west railing / far stair), bridge kit mends (`697c44f4f..debd321dc`), `tools/body_health.gd` partner check (`02a8fb7ab`).

## Findings

### 1. Iter 1157–1158 (`5a0074892`, `a1169b84d`) — `tools/make_oxgate_park.py:1-318` — ACCEPT
- **Scene & earthwork parity (`:39-44, 101-111, 185-193`)**: Deterministically generates all 8 park/gorge squares (`oxgate_park_north`, `landing`, `south`, `drain`, `beach`, `raft`, `gauge`, `daymark`), verifies `oxgate_park_ground` ordering after `oxgate_park_shore` (`R.NORTH`), checks byte-exact `.tscn` parity (`--break=stale`), and asserts `DOCK`, `LANDING`, and `RAFT` coordinates match `tools/oxgate_gorge.gd`.
- **Flat/dry ground & clearance (`:200-225`)**: Checks 3x3 ground footprint flatness (`<= 0.1 m`) and dryness (`>= 0.9 m`) for all grass-mounted structures, pairwise footprint separation across all park elements/paths/bridge, and `>= 6.0 m` clearance from `oxgate_park_road` (`--break=inroad`, `--break=twice`).
- **Waterfront & gorge checks (`:227-308`)**:
  - Dock (`:227-243`): keel `<= -0.8 m`, 30 m exit channel `<= -1.5 m`, hull clearance against `oxgate_river_dock` `solid-colonly` (`--break=berthed`), and pile penetration into bed (`--break=dryberth`).
  - Ramp & landing (`:245-279`): barycentric `solid-colonly` mesh height sampling ensures ground never pokes `> 0.02 m` through ramp or steps, ramp foot overhang `<= 0.8 m`, and landing backfill `>= 0.95 m` (`--break=hung`).
  - Pier & gorge/mouth (`:281-306`): bed depth `> -5.5 m` under pier piles with zero unpermitted ground drift outside dock/ramp/landing windows; `Outfall` stair (`0.9..1.1 m`), `Gauge` walk end (`4.6..5.05 m`) & underside (`<= 4.9 m`), `Raft` diving depth (`<= -2.5 m`), all piles `>= -5.0 m`, and `>= 25.0 m` clearance from `oxgate_gorge.gd`'s `MIDDLE` boat line (`--break=gauge`, `--break=midraft`).
- **Low note #1**: `tools/make_oxgate_park.py:118-119` (`--break=twice`) appends a synthetic item named `"Table6"`, colliding in name with real `"Table6"` (`:71`). Harmless because `by` does not look up `"Table6"` and `room` checks all list pairs, but using a unique name (`"TableDup"`) avoids confusion.
- **Low note #2**: `tools/make_oxgate_park.py:290-294` mutates `gauge[2]` / `raft[2]` inside check `#6` after check `#2` (overlap); fine because `--break=gauge` and `--break=midraft` specifically test check `#6`, though keeping all fault mutations in `places()` would be more uniform.

### 2. Iter 1168 (`2a7c9b7f4`, v0.1.1019, Claude Opus 5.5) — ACCEPT
- `mods/base/blocks/oxgate_county_77_82.tscn:11,107`: clean swap of `Shop491` from `kit_shopfront_corner_b.glb` to `kit_shopfront_corner_b_painted.glb`, with `art/map/plan_oxgate.svg` refreshed and `project.godot:14` bumped to `0.1.1019`.

## Carried Open MENDs (Unchanged)
- `Gemini 96` (Medium, Claude Opus): `tools/oxgate_south.gd:141-147,171,209,218,236,275` (`_walks()` unconditional `q.exclude = cars`) + Lead ruling to land `>= 1` south-side apartment model onto the 9 open lots (do not weaken `tools/plan_oxgate_districts.py`).
- `Gemini 87` (Medium, Claude Opus): `tools/oxgate_south.gd:148-150` / `tools/oxgate_main.gd:78-80` capsule `0.3/1.7` vs `0.35/1.8`.
- `Gemini 81` (Medium, Claude Opus): `core/combat.gd:454,805-813` knife `_cuts` bypassing `_wounds`/`_bleeder()`.
- `Gemini 80` (Medium, Claude Sonnet): `core/seats.gd:466-481` 2-sitter bench early return in `struck_by()`.
