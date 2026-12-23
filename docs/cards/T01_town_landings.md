# T01: landing Oxgate's town onto main, piece by piece

Two landers work this card: the Windows PC from the front of the list, Sherry from the back. Before starting a piece, fetch and read main's DEVLOG: whoever reaches a piece first has it.

## Landed so far

| Piece | Source commit | On main |
|---|---|---|
| The strip (older blocks' paint, group 1) | 95df6a73e | Windows 727, 0.1.864 |
| The mall, hospital, medical offices, clinic (group 2) | 29ffcd566 | Windows 731, 0.1.866 |
| The edges (group 3) | 10392a7de | Windows 732, 0.1.868 |
| Main's north and south rows, the rows, the sale yard, Steve's (group 4) | 191fda373 | in hand on the PC |

## Still to land

All source commits are on origin/oxgate/town-assembly.

| Piece | Source | Its own checks | Front or back |
|---|---|---|---|
| The university quad, with Station Street and a stretch of Sixth Street | 48fc07565 | `python tools/make_oxgate_quad.py` (PASS, 6 squares; 11 made faults FAIL), `make_oxgate_campus.py`, `make_oxgate_downtown.py`, `make_oxgate_county.py`, `make_oxgate_edge.py` | front (PC) |
| The porch houses to row 86 (row 87 left empty for the south side) | 741a1176c | `python tools/make_oxgate_downtown.py` (PASS, 30 squares; `--break=mouth`, `--break=garage`, `--break=mail` FAIL) | front (PC) |
| The second college, with Main Street East and Workshop Road | 8d95714c1 **together with** 9a62e2da8 | `python tools/make_oxgate_college.py` (PASS, 28 squares; `--break=road air mouth dark zebra` FAIL), `plan_oxgate_districts.py`, `plan_oxgate_edges.py` | back (Sherry) |
| The east side, with its 15 streets, 3 lanes and a light | 1e584e919 | `python tools/make_oxgate_east.py` (PASS; 9 made faults FAIL), `make_oxgate_streets.py` (PASS, 179 squares; 12 made faults FAIL) | back (Sherry) |
| The highway's 13 places (no wait for the ring bridge on col_-4_2) | 7f61b0360 | `python tools/make_oxgate_highway.py` (PASS; its made faults FAIL) | back (Sherry) |
| The plan following what is built: six drawn sites moved or read as built, the planned freight line's corner 11 m north | 699f1b338, d36a24e46, 771577574 | `python tools/plan_oxgate_districts.py` (PASS; `--break=built`, `--break=overlap` FAIL), `plan_oxgate_edges.py`, `plan_oxgate_town.py` | with the later of the east side and the highway |

**Pairs that go together.** The college must land with 9a62e2da8: without it PLAN_DISTRICTS and PLAN_EDGES go red. The three plan commits read the east side's and the highway's squares as built, so they land with whichever of those two lands second. The east side holds (-64,69) and (-64,72) for the highway's motor court and bowling alley: either can land first.

## Each landing

1. `git fetch origin`, start from a clean detached checkout of origin/main. Untracked `.import` and `.uid` files can block the checkout: move them aside, never delete.
2. `git cherry-pick -n <source commit>`. For DEVLOG.md and project.godot keep main's side.
3. Generated files are remade by their tools, never merged by hand:
   - `python tools/make_region.py` first (for `mods/base/maps/region.json`; `make_oxgate_east.py` crashes on a region.json made before the east side);
   - then the piece's own makers (they rewrite their blocks);
   - then `python tools/make_painted_json.py` (for `mods/base/painted.json`; it keeps entries already there, so a piece whose window lists were added with `--add` must bring them across from its source diff);
   - for painted older blocks, `python tools/oxgate_painted.py <the piece's block names>`, never bare: bare also repaints 22 oxgate_flats blocks that belong to the river flats.
   - `make_oxgate_hospital.py` also writes Main's north and south rows; `make_oxgate.py` writes the rows, the sale yard and Steve's.
4. Each block the piece changes must come out byte-identical to its source commit (`git diff --quiet <source> -- <file>`), or say why not.
5. Python checks, then compare with main: `plan_oxgate_town.py`, `check_section.py oxgate --quick`, `check_section.py country_south_west --quick`, `check_ways.py` (main has 1 failing line: corners [4,-6] and [4,-5] near the motorway), `check_earth.py` (main has 5 failing lines: branches_e1, branches_lake_ramp, north_arrivals, and two that came with the open water, oxgate_water_flat and oxgate_water_roll beside row_6_1). Anything else red is the piece's.
6. The game: `godot --headless --path . --import`, then `godot --headless --path . -- --host --dump=8`: `LOAD fixed=311 roaming=66..89`, no ERROR or Parse Error, exit 0. On the PC, take the game slot through the room check first; one copy at a time.
7. DEVLOG entry just above "walaby's direction" (with a `**Version.**` line giving the full version, as CLAUDE.md asks): `## Windows N (YYYY-MM-DD HH:MM): <what a player now sees> (version 0.1.V)` on the PC, `## Iteration N (...)` on a Mac; time from the clock. What a player sees, the source commit, the roads it brings, the checks with numbers including the load line, and what is not verified (walks, pictures, a guest, frame time: they come after, they do not hold a landing). project.godot `config/version` to 0.1.V.
8. Numbering: after a fresh fetch, the next free number and the next version on main. Windows 729 is held by the gorge branch. If main moves while you work, rebase, take the next free version again, and say in the entry which load check ran on which main.
9. Push to main through the guard. If the guard fails on an unknown commit, main moved: fetch and rebase. Never force, never skip the guard.

## Open items that ride with pieces

- **The painted back-yard pool.** Once df5174320 (the pool's solid rim on kit_backyard_b) is on main, rebuild the painted pool from that model, with a check that a body cannot pass the rim. It rides with the next landing after that. 42 blocks carry the painted pool today.
- **The strip's two dark fronts.** origin/claude/map-checks changes oxgate_strip_3e and 3w (fronts dark at night). The strip is painted on main now: check at night whether the paint cures them, and take what those two files fix in the next landing that touches the strip if not.
- **The arena's and the lumber yard's boards.** origin/pc/wip-arena-lumber-boards (also saved/oxgate-main1-boards). Port the boards with the highway's places (the lumber yard) and the arena's district.
- **Main's brick church at night.** Do not take origin/pc/port-church-night; look at Main's church at night when Main Street lands and mend it there if it reads wrong.
- **Main Street's maker.** `tools/make_oxgate_main.py` on main rewrites 15 Main Street scenes that are not committed that way. Do not run it blind; at Main Street's landing find which side is right and bring them together.

## Traps met

- Main moves under a landing: two versions were taken by others in an hour. Fetch before numbering, rebase before pushing.
- A cherry-pick on a stale base: always check the base is the newest main before picking.
- `git stash` is shared by every checkout on the PC: never use it bare.
- check_ways and check_earth take a couple of minutes each.
