# Design: Damhead Lakeside Tavern (`damhead_tavern`)

## Chosen

- **Town**: Damhead (`staging/gemini/town_damhead.md`, `docs/towns/damhead.md`, plus Round 1's `design_damhead_store.md`).
- **Building**: **`damhead_tavern`** — **The Spillway Tap (or Local Tavern)**, an `11.0 × 9.0 m` one-storey-with-steep-gable timber-and-limestone working-locals lakeside tavern and fish-fry joint on Upper Street / Lake Road (`99 m²`, `6.10 m` ridge). Second smallest of Round 2's four buildings.
- **Access**: Step-free flush entry (`y = 0.04 m` floor) via a `1.40 × 2.30 m` front double-leaf doorway (`+Z`) under a covered timber porch and a `1.10 × 2.20 m` flush rear keg-delivery door (`-Z`), plus an open rear lakeside wooden patio deck (`-Z` / side) with grounded picnic benches.
- **Voice & money**: American Midwest lake-county voice; relative price phrasing only (no currency units).

---

## Why Damhead lacks it (argued from `town_damhead.md` and Round 1)

Round 1's `damhead_store` solved the daytime grocery cliff on Upper Street, yet `staging/gemini/town_damhead.md` explicitly names the town's remaining evening gap:

> *"Without a plain village pub [tavern] of their own, younger locals who want a lively night still drive down to Lakegate or across to Stanehollow's Plug and Feather."* (`town_damhead.md`, "Where they go in the evening")

> *"Old Damhead's working families want to keep their children in the valley without getting priced out by city money... and get a plain loaf and pint without driving forty minutes back down Lake Road."* (`town_damhead.md`, "What its people want")

Down on the Promenade, `The Spillway` grill and `Damhead Lake Inn`'s fireside lounge charge twice what it costs in town for upscale cocktails and lake-view steaks. Damhead's water engineers, boat-club hands, bakery crew, and off-duty spa attendants have nowhere plain to grab a basket of fried perch, shoot a rack of eight-ball, and drink draft beer at regular county prices after shift.

---

## Why it is here (Star Trek V)

Opened in 1947 in a former limestone boat-repair barn tucked uphill off Lake Road, the tavern survived Damhead's condo boom because the retired dam machinist who owned the deed willed the building to his two granddaughters with a deed covenant barring condo conversion for forty years. In 2030 it pays the county taxes with Friday night walleye-and-perch fish fries, darts leagues, and cold pitchers at half what the Promenade inn charges. Even the condo lawyers from Watermark sneak in on rainy Tuesdays because nobody asks their name and the jukebox still plays 1990s Midwest rock.

---

## Plan and sizes (metres)

Origin at ground centre `(0, 0, 0)`. Front faces `+Z` (Upper Street / Lake Road, `-Y` in Blender); rear service yard faces `-Z`; east is `+X`; west is `-X`.

- **Footprint**: `11.00 m` wide (`x = -5.50 .. +5.50`) × `9.00 m` deep (`z = -4.50 .. +4.50`), plus a `1.60 m` deep timber front porch overhang (`z = +4.50 .. +6.10`) with a red-and-amber illuminated tavern sign fascia (`sign_panel`, `5.20 × 0.56 m`).
- **Heights**:
  - Footing skirt: `y = -0.45 .. 0.00 m`.
  - Floor slab: `y = 0.00 .. 0.04 m` (step-free dark oiled timber tavern floor flush with concrete porch).
  - Outer walls: `0.30 m` thick — rough-dressed limestone lower wall (`y = 0.00 .. 1.30 m`) topped by dark weathered board-and-batten cedar siding (`y = 1.30 .. 3.70 m`), clear ceiling height `3.50 m` with exposed dark timber tie-beams.
  - Pitched gable roof: standing-seam dark charcoal metal roof (`#383e45`), gable ends east/west (`±X`), ridge at `y = 6.10 m`, stone fireplace chimney stack on the west gable rising to `y = 6.95 m`.
- **Doors (measured for the `0.70 × 1.80 m` player)**:
  - **Front entry door (`+Z`)**: centred at `x = -1.60, z = +4.50`, open `1.40 × 2.30 m` flush doorway with heavy timber door leaf pinned open inward.
  - **Rear keg & kitchen service door (`-Z`)**: at `x = +2.80, z = -4.50`, open `1.10 × 2.20 m` flush doorway.
- **Walkable interior layout (`10.40 × 8.40 m` clear floor)**:
  - **West barroom & pool bay (`x = -5.20 .. +0.20`)**:
    - Heavy L-shaped varnished **mahogany tavern bar** along the north-west corner (`x = -4.70 .. -0.40, z = -2.20`, returning north to `-4.10`) with brass foot rail, 6 grounded wooden bar stools, triple chrome beer-tap tower, and backlit bottle back-bar against the north wall.
    - **Pool table** (`2.40 × 1.30 × 0.82 m`) centred in the south-west lounge (`x = -2.40, z = +1.40`) under a hanging green-shaded billiard lamp on solid rods, with `>= 1.60 m` cue clearance all round.
  - **East dining booths & jukebox (`x = +0.80 .. +5.20`)**:
    - Three timber **fish-fry dining booths** along the east wall (`x = +3.90`, `z = +2.40, 0.00, -2.40`) facing tall warm-lit multi-pane windows.
    - Classic lighted **floor jukebox** (`0.84 × 1.52 × 0.62 m`) against the north-east partition (`x = +1.20, z = -3.85`) and a cork **dartboard cabinet** mounted on the west stone wall.
  - **Front porch**: two weathered wooden tavern benches flanking the front doorway and a glowing neon-framed window accent.

---

## Three things a player can use

1. **Green-Felt Pool Table** (`props/pool_table`, south-west floor at `-2.40, 0.04, +1.40`)
   - *When used*: `[E] Shoot rack` knocks the racked pool balls across the felt with crisp clacks (`wood`/`plastic` impulse); climbing onto the `0.82 m` table triggers a bark from the bartender (`"Off the felt, friend!"`).
   - *Before You, After You*: Between `17:30` and `22:30`, off-shift dam watchmen, boat-club hands, and bakery staff lean over the rails in pairs (`together` errand) taking turns between rounds.
2. **Tavern Bar Stools & Draft Tap Rail** (`props/bar_stool` × 6, along `z = -1.65`)
   - *When used*: `[E] Sit` puts the player facing the triple chrome tap tower and mirrored back-bar; knocking or throwing a loose `6 kg` wooden bar stool scatters nearby drinkers.
   - *Before You, After You*: Regulars from Upper Street and the West Duplex take the corner stools right after `17:00`, complaining about weekend dam traffic and condo parking until `23:00` closing.
3. **Floor Jukebox** (`props/jukebox`, north-east wall at `+1.20, 0.04, -3.85`)
   - *When used*: `[E] Pick song` cycles a warm jukebox track (including Downtime's `"Idle Process"` on rotation) with pulsing amber/crimson front-arch light trim.
   - *Before You, After You*: On rainy evenings, patrons walk over from the east booths, tap the glass, and head back to their baskets of fried perch.

---

## Sign & colours

- **Sign (`sign_panel`)**: `DAMHEAD TAVERN · FISH FRY & DRAFTS` (dark forest-red fascia `#6d2420`, cream `sign_panel` `#f0ece0`, warm gold bulbs `#ffeb9e`).
- **Palette**: Dressed limestone `#969084`, dark cedar board-and-batten `#4f3a29`, tavern red trim `#6d2420`, charcoal standing-seam roof `#383e45`, varnished mahogany bar `#542c1a`, billiard-felt green `#2c6a43`, brass tap trim `#c9a03d`.

Next: `staging/gemini/damhead_tavern.py`.
