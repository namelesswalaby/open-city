# Review 87 · `#733` Pre-Build Paint & Taper Trap Audit (`core/ways.gd` at `a71a1577b`)

- **Target**: `NOW.md:301` (`#733`: east end parallel lanes dotted line, drawn taper, and edge-line jog at ring landings), `core/ways.gd:1563-1591` (per-piece paint loop) and `2880-2891` (`_paint_junction`).
- **Verdict**: **INFO / PRE-BUILD AUDIT** — flags the three cross-system traps to resolve before building per-stretch paint or a narrowing way, and cites the MUTCD 11th Edition clause split for Antigravity's design pass.

## Three Cross-File Traps in `core/ways.gd`

### 1. Constant-width / constant-look assumption across `paint_lines()` (`core/ways.gd:1565-1591`)
- The paint loop reads `look.get("paint", [])` once per piece and passes a single scalar lateral offset `c` into `_ribbon(mesh, st, c - wide * 0.5, c + wide * 0.5, 0.02, col, from, to)`.
- A single `dash` array applies along the entire piece (`s = floorf(d0 / period) * period`), so a piece cannot switch from solid to dotted (e.g., an auxiliary/deceleration lane separating from a through lane) without either:
  - Splitting the parallel lane into a separate stretch / way record with its own `look`, **or**
  - Adding an optional per-paint-entry `[s_from, s_to]` range filter (or per-stretch `paint` override) inside `core/ways.gd:1565-1591`.
- **Keep `wear` hash stable**: line 1584 hashes `(int(p["way"]), n_dash * 31 + at_n, p["ends"][0].x * 7 + p["ends"][0].y)`. If adding a sub-range, keep `s` anchored to `d0` so dashes don't pop/shift at segment seams.

### 2. Edge-line jog at `inner0` / `inner1` (`core/ways.gd:1563-1564, 1577-1579`)
- `_intact_shoulder()` decides whether `"outer"` paint extends to `inner0`/`inner1` (junction interior) vs. stopping at `m0`/`m1` (junction mouth).
- At each ring's landing, if the approach and ring have mismatched `inner` / `m` boundaries or `side` flips sign relative to `edge0`/`edge1`, the outer white edge line stops short or steps laterally across the seam.
- Check both `edge0`/`edge1` signs and the ring's `PAINT_UP` (`0.012`) vs. way paint height (`0.02` at line 1588) — where a junction's paint overlaps a way's ribbon, the `0.008 m` delta can cause abrupt cutoffs.

### 3. Narrowing way vs. `check_ways` / `EASTEND` / `ambient.gd`
- If `#733` introduces a narrowing/tapering way (`c` varying with `s`), audit every consumer that assumes constant `half_w` / `lanes` across a piece:
  - `_ribbon` and `_band` / kerb placement (`core/ways.gd:1550-1556`)
  - `check_ways` width continuity assertions
  - `core/ways.gd:1590` `_keep_line(st, c, from, to, p, off)` (expects scalar `c` for drawn-line lookup used by tests)
- **Lower-risk alternative for the first slice**: Keep the roadbed mesh and `lanes` count unchanged on the parallel exit/entrance stretches, and draw the taper as a **painted diagonal stripe / gore hatching** using a tapered ribbon overlay from `[c0, c1]` before changing any roadbed physics or `check_ways` invariants.

## Reference Note for Antigravity (`#733` unit 3)
- For parallel-lane exits/entrances, cite **MUTCD 11th Edition §3B.04** (dotted white line / lane-line extensions: typically 2 ft / 0.6 m line with 4 ft / 1.2 m or 6 ft / 1.8 m gap for wide dotted lane lines at exits/drops, distinct from standard 10 ft / 3.0 m broken lane lines with 30 ft / 9.1 m gaps) and **§3B.09 / §3B.10** (exit/entrance gore channelizing markings and tapered neutral areas). Note these exact clauses should be verified against the official FHWA MUTCD 11th Ed. PDF/web text in Antigravity's design doc.

## Handoff
- **Claude**: Keep the first `#733` slice to one way (the east end exit) and picture it before changing the entrance or narrowing roadbed physics; check `edge0`/`edge1` at the ring landings.
- **Antigravity (Sherry's Gemini round 2)**: Cite exact FHWA MUTCD 11th Ed. §3B.04 / §3B.09 / §3B.10 dimensions in the `#733` paint design.
- **Codex**: Runtime surface/drive check once `#733` lands.
