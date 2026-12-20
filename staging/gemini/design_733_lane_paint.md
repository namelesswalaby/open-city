# Item `#733` Design Specification — Parallel Lane Paint, Taper & Gore Markings (East End, Windows 596)

- **Scope:** Builder-ready pavement-marking and taper specification for **NOW `#733`** (`core/ways.gd` paint + `tools/make_region.py` East End ramps), measured directly from landed **Windows 596** (`a71a1577b`) geometry in `mods/base/maps/region.json` and cross-checked against Review 87 (`staging/gemini_desktop/reviews/review_east_end_paint_733_2026-12-20_87.md`).
- **Dimensioned Drawing:** [`design_733_lane_paint.svg`](design_733_lane_paint.svg)
- **Standards Cited:**
  - **FHWA MUTCD 11th Edition (December 2023):**
    - **§3A.04** — *Functions, Widths, and Patterns of Longitudinal Pavement Markings* (normal `4–6 in` / `0.10–0.15 m`, wide `≥ 2×` normal `8–12 in` / `0.20–0.30 m`, broken `10 ft / 30 ft`, dotted lane line `3 ft / 9 ft`).
    - **§3B.07** — *White Lane Line Markings for Non-Continuing Lanes* (dotted white line separating a through lane from an adjacent deceleration or acceleration lane; wide dotted line for mandatory lane drops).
    - **§3B.08** — *Channelizing Lines* (wide solid white lines forming gore neutral areas, optional white chevron crosshatching).
    - **§3B.09** — *Edge Line Pavement Markings* (solid yellow left edge line on divided highways and one-way ramps; solid white right edge line).
    - **Figure 3B-9 (Drawing A)** — *Examples of Dotted Line and Channelizing Line Applications for Exit Ramp Markings (Parallel Deceleration Lane)*.
    - **Figure 3B-10 (Drawing A)** — *Examples of Dotted Line and Channelizing Line Applications for Entrance Ramp Markings (Parallel Acceleration Lane)*.
  - **INDOT Indiana Design Manual (IDM) Chapter 48** (see also `docs/ramps.md`):
    - **§48-4.01(02) & (04)** — parallel exit deceleration lane: **`300 ft` (`91.4 m`)** entry taper + **`800 ft` (`243.8 m`)** full-width parallel deceleration lane = **`1,100 ft` (`335.3 m`)** total.
    - **§48-4.02(02)** & **Fig. 48-4H** — parallel entrance acceleration lane: **`1,230 ft` (`374.9 m`)** full-width parallel acceleration lane + **`600 ft` (`182.9 m`)** `50:1` merge taper = **`1,830 ft` (`557.8 m`)** total.

---

## 1. Root Cause in Windows 596 (`a71a1577b`)

Visual verification in `pictures/item660/02_exit_lane.png`, `07_entrance_merge.png`, and `08_overhead.png` confirms four defects:

1. **Double solid white line along the parallel seam:** `east_west` (`lanes=6`, `median=4.0 m`, `LANE=3.5 m`, outer lane edge `d_ew = 12.50 m`) paints its `0.20 m` solid white `outer` edge line at `d_ew = 12.30 m` (`inset: 0.2`). Both East End ramps (`lanes=1`, centerline at `d_ew = 14.21–14.30 m`, inner edge at `12.50 m`) ALSO paint a `0.20 m` solid white `outer` edge line on BOTH sides, placing the ramp's inner edge line at `d_ew = 12.70 m`. Together they form a **double solid white barrier (`0.40 m` center-to-center)** directly across the zone where vehicles must weave into the exit or merge onto the motorway.
2. **No taper at either parallel end:** Because each way carries a single constant `half_w` end to end, the exit lane begins abruptly at full `3.50 m + 1.50 m` width at `v[0]` (`s = 0.0 m`) and the entrance lane ends with a square asphalt corner at `v[17]` (`s = 992.0 m`).
3. **No gore channelizing triangle or chevrons, and white left ramp edge:** Past the divergence/merge point (`v[4]..v[6]` exit, `v[9]..v[11]` entrance), no wide white gore V-lines or chevrons are painted, and the standalone ramp climb uses white paint on its left edge instead of **MUTCD §3B.09 solid yellow**.
4. **Edge-line jog at each roundabout landing:** `ramp_roundabout` (`shoulder = 1.5 m`, outer paint `±3.05 m`) meets `roundabout` (`shoulder = 0.3 m`, outer paint `±2.00 m`) — a **`1.05 m` lateral step** compounded by `BEND_SHORT = 40.0 m` suppressing junction ground (`inner0/inner1` vs `m0/m1`) and `PAINT_UP = 0.012 m` vs way paint `0.020 m` (Review 87 Trap #2).

---

## 2. Governing MUTCD 11th Edition Marking Table

| Marking Element | MUTCD 11th Ed. Clause | Width (Imperial / Metric) | Pattern (Segment / Gap) | Color | Where Applied |
|---|---|---|---|---|---|
| **Normal through lane line** | §3A.04 | `6 in` / **`0.15 m`** *(4–6 in)* | `10 ft` / `30 ft` (**`3.0 m` / `9.0 m`**) | White `#e8e6df` | Between motorway through lanes (unchanged) |
| **Parallel aux / decel / accel dotted lane line** | **§3A.04, §3B.07**, Figs. **3B-9A & 3B-10A** | **Normal:** `6 in` / **`0.15 m`** | **`3 ft` / `9 ft`** (**`0.91 m` / `2.74 m`**; engine **`[0.9, 2.7]`**, `3.6 m` period) | White `#e8e6df` | Separates right through lane from added parallel decel/accel lane (`d_ew = 12.50 m`) |
| **Lane-drop dotted line** *(only if outer through lane becomes `EXIT ONLY` in `#647`)* | **§3A.04, §3B.07**, Fig. **3B-9C** | **Wide (≥2× normal):** `8–12 in` / **`0.25–0.30 m`** | **`3 ft` / `9 ft`** (**`[0.9, 2.7]`**) | White `#e8e6df` | Only where a continuing through lane is dropped into an exit |
| **Gore channelizing V-lines** | **§3A.04, §3B.08**, Figs. **3B-9 & 3B-10** | **Wide (≥2× normal):** `8–12 in` / **`0.25 m`** *(10 in)* | **Solid** | White `#e8e6df` | Both legs of the triangular neutral area between theoretical gore and physical nose |
| **Gore neutral-area chevrons** | **§3B.08**, Figs. **3B-9 & 3B-10** | `12–24 in` / **`0.45 m`** *(18 in)* | **45° chevrons pointing upstream** into traffic, spaced **`6.0 m`** (`20 ft`) O.C. | White `#e8e6df` | Inside neutral area wherever transverse width between V-lines `≥ 1.20 m` |
| **Motorway & ramp left edge line** | **§3B.09** | `6 in` / **`0.15 m`** | **Solid** | **Yellow** `#e0b828` | Left edge of divided motorway AND left edge of standalone one-way ramp past the gore |
| **Motorway & ramp right edge line** | **§3B.09** | `6–8 in` / **`0.15–0.20 m`** | **Solid** | White `#e8e6df` | Outer right edge; follows straight taper across exit entry & entrance merge; **suppressed on motorway across the open parallel zone** |

---

## 3. Exact East End Stationing & Coordinates (Windows 596 `region.json`)

Every Windows 596 vertex on both East End ramps already aligns to the exact INDOT Ch. 48 taper, parallel, and gore stations:

### A. Eastbound Exit — `east_west_to_col_6_2_1` (`768.60 m`, `joins: east_west place 181 right`)

| Zone | Vertices | Chainage `s` (m) | Span (m / ft) | `d_ew` Centerline (m) | Exact Paint & Geometry Action |
|---|---|---|---|---|---|
| **1. Exit Entry Taper** | `v[0] -> v[1]` | `0.0 -> 91.5` | **`91.5 m`** (`300 ft`, **IDM §48-4.01(02)**) | `14.21 -> 14.29` | **Suppress** `east_west` solid right edge & ramp inner edge. Draw single **`0.15 m` dotted white `[0.9, 2.7]`** at `d_ew = 12.50 m` (MUTCD Fig. 3B-9A). **Taper** ramp outer right edge linearly from `d_ew = 12.50 m` at `v[0]` (`0.0 m` lane width) to `d_ew = 16.00 m` at `v[1]` (`3.50 m` full lane width; `~26:1` straight taper) with `0.20 m` solid white right edge line. |
| **2. Full-Width Parallel Decel Lane** | `v[1] -> v[4]` | `91.5 -> 335.2` | **`243.7 m`** (`800 ft`, **IDM §48-4.01(04)**) | `14.29 -> 14.21` | **Suppress** `east_west` solid right edge & ramp inner edge. Continue single **`0.15 m` dotted white `[0.9, 2.7]`** along seam `d_ew = 12.50 m` (`v[0]..v[4]` total = **`335.2 m` / `1,100 ft`**). Solid white `0.20 m` right edge line at `d_ew = 16.00 m` (outer edge of decel lane). |
| **3. Exit Gore Neutral Area** | `v[4] -> v[6]` | `335.2 -> 426.6` | **`91.4 m`** (`300 ft`) | `14.21 -> 20.56` | **Theoretical gore** at `v[4]` (`s = 335.2 m`, neutral width `0.0 m`) to **physical nose** at `v[6]` (`s = 426.6 m`, ramp inner edge `18.81 m` − motorway outer edge `12.50 m` = **`6.31 m` / `20.7 ft`** neutral width, matching INDOT `20–22 ft` nose!). Frame both legs with **`0.25 m` solid white channelizing lines** (MUTCD §3B.08); paint **`0.45 m` white 45° chevrons** pointing upstream (west) every `6.0 m` from `s = 370 m` (width `1.2 m`) to `s = 426.6 m` (~9 chevrons). |
| **4. Standalone Ramp Climb** | `v[6] -> v[14]` | `426.6 -> 738.6` | `312.0 m` | `20.56 -> 61.90` | Standard single-lane one-way ramp markings: **`0.15 m` solid YELLOW left edge** (`#e0b828`, MUTCD §3B.09) and **`0.20 m` solid WHITE right edge** (`#e8e6df`). |
| **5. Roundabout Shelf Landing** | `v[14] -> v[15]` | `738.6 -> 768.6` | **`30.0 m`** (level `y = 16.5 m`) | `61.90 -> 63.75` | Taper ramp shoulder `1.50 m -> 0.30 m` (outer paint `±3.05 m -> ±2.00 m`) so edge lines meet `roundabout_east_end_south` outer edge tangentially with zero jog. |

### B. Westbound Entrance — `col_6_2_to_east_west_1` (`992.02 m`, `joins: east_west place 179 left`)

| Zone | Vertices | Chainage `s` (m) | Span (m / ft) | `d_ew` Centerline (m) | Exact Paint & Geometry Action |
|---|---|---|---|---|---|
| **1. Roundabout Shelf Departure** | `v[0] -> v[1]` | `0.0 -> 30.0` | **`30.0 m`** (level `y = 16.4 m`) | `65.99 -> 67.85` | Reverse of exit landing: flare shoulder `0.30 m -> 1.50 m` from `roundabout_east_end_north` tangent so no edge-line jog occurs at `(9532.5, -436.9)`. |
| **2. Standalone Ramp Descent** | `v[1] -> v[9]` | `30.0 -> 351.1` | `321.1 m` | `67.85 -> 20.23` | **`0.15 m` solid YELLOW left edge** (`#e0b828`, MUTCD §3B.09) + **`0.20 m` solid WHITE right edge** (`#e8e6df`). |
| **3. Entrance Gore Neutral Area** | `v[9] -> v[11]` | `351.1 -> 434.3` | **`83.2 m`** (`273 ft`) | `20.23 -> 14.25` | **Physical nose** at `v[9]` (`s = 351.1 m`, ramp inner edge `18.48 m` − motorway outer edge `12.50 m` = **`5.98 m` / `19.6 ft`**) converging to **theoretical gore** at `v[11]` (`s = 434.3 m`, width `0.0 m`). **`0.25 m` solid white channelizing V-lines** on both legs + **`0.45 m` white 45° chevrons** pointing upstream (east) every `6.0 m` where width `≥ 1.2 m` (`s = 351..402 m`, ~8 chevrons). |
| **4. Full-Width Parallel Accel Lane** | `v[11] -> v[15]` | `434.3 -> 809.2` | **`374.9 m`** (`1,230 ft`, **IDM Fig. 48-4H**) | `14.25 -> 14.30` | **Suppress** `east_west` solid outer edge & ramp inner edge. Draw single **`0.15 m` dotted white `[0.9, 2.7]`** at `d_ew = 12.50 m` from `v[11]` (`s = 434.3 m`) to `v[15]` (`s = 809.2 m`) — `67.2%` of the `557.7 m` total accel+taper length, satisfying MUTCD §3B.07 / Fig. 3B-10A (`≥ 50%` minimum = `278.9 m`). Solid white `0.20 m` right edge at `d_ew = 16.00 m`. |
| **5. Entrance Merge Taper** | `v[15] -> v[17]` | `809.2 -> 992.0` | **`182.8 m`** (`600 ft`, **IDM §48-4.02(02)**) | `14.30 -> 14.29` | **NO dotted or solid line on the seam** (`d_ew = 12.50 m` stays open per MUTCD Fig. 3B-10A so merging drivers weave cleanly). **Taper** outer right edge linearly (`50:1` straight taper) from `d_ew = 16.00 m` at `v[15]` back to `d_ew = 12.50 m` at `v[17]`, where `east_west`'s normal solid white outer edge line resumes. |

---

## 4. Implementation Notes for `#733` (`core/ways.gd` & Review 87 Safeguards)

To satisfy `NOW.md` item `#733` cleanly without breaking `check_ways`, `EASTEND`, or Review 87's three engine invariants:

1. **First slice = Eastbound Exit (`east_west_to_col_6_2_1`), visual-first taper:**
   - Per Review 87 Trap #1 & #3, add optional per-stretch paint range fields (`"s_from"`, `"s_to"`, `"side"`, `"c0"`, `"c1"`) to `paint_lines()` (`core/ways.gd:1565-1591`) so a piece can suppress `"outer"` on its motorway-adjacent side over `[0, 335.2]` and draw a tapered ribbon from `c0` to `c1` over `[0, 91.5]` before altering roadbed mesh width or `check_ways` width continuity.
   - **Keep wear hash stable:** anchor `s` to piece start `d0` so `wear` hashes at `core/ways.gd:1584` never shift across stretch seams.
   - **Keep `_keep_line()` accurate:** record the midpoint or endpoints `(c0, c1)` so `tighten` J5 and drawn-line checks see the exact painted ribbon.
2. **Motorway outer edge suppression (`east_west`):**
   - Suppress `east_west`'s `"outer"` paint ribbon on the right side between `s_ew(v[0])` and `s_ew(v[4])` (exit opening, `335.2 m`), and on the left side between `s_ew(v[11])` and `s_ew(v[17])` (entrance opening, `557.7 m`). The ramp's own dotted line then owns the seam alone at `d_ew = 12.50 m`, eliminating the double solid white line completely.
3. **Ring-landing edge-line jog fix (Review 87 Trap #2):**
   - Unify paint vertical offset (`0.020 m`) between junction/ring paint (`PAINT_UP = 0.012 m` today) and way paint (`0.020 m`).
   - Over the `30.0 m` level shelf approach (`v[14]..v[15]` on exit, `v[0]..v[1]` on entrance), linearly taper the ramp's painted outer edge inset from `±3.05 m` (`ramp_roundabout`) to `±2.00 m` (`roundabout`) and terminate the ribbon at the ring's outer edge (`r_outer = 19.55 m` from ring center).
4. **Verification gates for `#733`:**
   - `python3 tools/check_ways.py` → `WAYS: PASS`
   - `python3 tools/check_ramps.py` → both East End ramps remain `ok` (T1/T2/T3)
   - `EASTEND: PASS` (E0, E1, E2, E3)
   - Retake `pictures/item660/01_exit_ahead.png`, `02_exit_lane.png`, `03_exit_climb.png`, `07_entrance_merge.png`, `08_overhead.png`, `09_north_ring_above.png` and confirm: (a) single dotted white `[0.9, 2.7]` seam line, (b) smooth 91.5 m exit & 182.8 m entrance tapers, (c) solid white gore V-lines + 45° chevrons, (d) yellow left edge on standalone ramp climb, and (e) clean ring-landing edges with no jog.
