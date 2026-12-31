# What is built and not on main (2026-12-27)

Written by Mr. Scott for walaby's order of 12:03. Everything here was compared with main at `a0ce5b057`, version 0.1.1058. The one commit since then, `58fad38b2`, adds only the West Ox maps. Nothing was merged, deleted or run for it. **Proven work lands as it passes (walaby, 2026-12-31). Deleting still needs walaby's yes. `NOW.md` says what comes first.**

- **All three machines are counted.** Mark's part came in later the same day and has its own section below. What is done first is in `NOW.md`; where a "Say" here differs from it, `NOW.md` wins.
- "Clean" means git can join it to main without a clash. It does not mean the game runs with it.
- "Untested" means no run on record. "Its notes say" means the branch claims a run and nobody here has seen the record.
- Only the outer south-west branch touches a locked gate file.

## A. Oxgate and the south-west

| Where | What it changes | Joins main | Tested | Say |
|---|---|---|---|---|
| Paul, on GitHub: `unpushed/paul/land/812-814` `0c4041c9b` | Oxgate's older blocks and flats get their new paint | Clean | On an older main all passed but the sight lines, which failed before it too. On today's: the makers check fails with 9 faults, load check not run | **Land first**, once those 9 are explained |
| GitHub: `port/oxgate-sightlines-and-drives` `f981edf42` | Gully's and the Motors are lit at night; gravel drives lie straight; the streets check waits for the next square | Clean on main; clashes with the row above in one block, `oxgate_strip_3w` | Untested | **Land first**, right after the paint |
| GitHub: `pc/sedan-painted` `d876686c3`, its last two commits | The saloon car is painted | Clashes only in the log and the version number | Its notes say passed; no record exists | **Inspect**: run its checks again |
| GitHub: `port/sw-boat-launches` `d9cb9c5ac`, which holds the other three `port/sw-*` | The outer south-west: converted prison housing, the unfinished theme park, Old Wyrlstone's farms, two boat launches | Clean, but **touches the locked `tools/check_makers_clean.py`**, so only walaby can let it on | Its notes say it loads. Nobody has driven the park's ramps or looked at it in a window | **Inspect**: pictures and a drive |
| Sherry only: `oxgate/east-rest` `5f3046ad8`, and newer unsaved squares in one checkout | 48 squares of east side streets round the school, where main has nothing | Clashes widely (cut from main on 12-22) | Untested | **Inspect**: make it again on today's main, do not merge |
| Sherry: `port/oxgate-cereal-works-freight-row` `2c6ac03ab` | The freight row, 6 squares where main has nothing | Clashes in about 20 files | Untested | **Inspect**: take the 6 squares only |
| Sherry only: `oxgate/works-mill-street` `6105cc38c` and `oxgate-market-wip2` `5887632ed` | The boiler house, 8 squares, and the market, 6 squares; main has nothing on either | Clashes widely | Unfinished | **Inspect**, after the two rows above |
| GitHub: `oxgate/town` `626b862cf` | Seven finished buildings never put on the map: Pond School, East Clinic, cemetery chapel and shed, boathouse, station walk, rail yard office | Clashes as a branch; the seven are new files | Untested. Their preview pictures look finished | **Inspect**: take the seven only |
| Paul only: `pc/east-level-record` `66f782c6b` | Levels the south ballfield's car park | Clashes in 6 files | Untested | **Inspect**: do the small change again |

**West Ox.** Its design is whole on main: the map, [version 4](../towns/west_ox/west_ox_v4.webp), and the written page, `docs/towns/west_ox_spec.md`. Both came from the Gemini chat of 2026-12-26. The map landed at 12:05 today (`58fad38b2`), and that commit says walaby confirmed version 4. None of the town is built. It needs `port/terrain-map-edge-fix` in group C first.

## B. Start, launcher and multiplayer

| Where | What it changes | Joins main | Tested | Say |
|---|---|---|---|---|
| GitHub: `save/1227/mp-knocked-sign` `7d88a85bd` | Mends the check that calls a knocked-over sign wrong furniture | Clean, also with the next row | Untested. It is aimed at the one failure in all three multiplayer runs below | **Land first** |
| GitHub: `land/mp-1227` `bee938b51` | Guests who drop out come back as themselves; a stall no longer puts a guest's car, carried thing or radio out of step | Clean | **Broken as it stands**: the knock check passed 4 of 4, the two-copy test failed 3 of 3, two of them with another fault as well. A read-through found faults to mend | **Inspect**: mend, then land |
| GitHub: `fix/start-menu` `ce16cd857` | One click on Start opens a real Start menu | Clean | Passes on the Mac. Owes one picture from the Windows PC | **Land first** |
| GitHub: `fix/launcher-says` `884e9ebf2` | The launcher is one window and says how far its download is | Clean | Partly: progress shows, but a big download was slower than the old code. No whole first run | **Inspect** |
| GitHub: `land/native-3d` `cda329ccc` | The game draws at the window's own size, 4K included, unless the player picks less | Clean | Untested | **Inspect**: measure it first |
| Paul only: `codex/audit-02` `a3e6f55c7` | The host's world is saved before leaving to the title | Clashes in one test file | Untested | **Inspect** |

The standalone `OpenCity.exe` export is already on main (Windows 801). `tools/build.ps1` still has the faults listed in `NOW.md`, and no branch mends them.

## C. Single mends to play and the world

| Where | What it changes | Joins main | Tested | Say |
|---|---|---|---|---|
| GitHub: `port/terrain-map-edge-fix` `57250773a` | Past a river mouth the map's edge is water; past dry land it is country | Clean | Untested | **Land first** of these: West Ox needs it |
| GitHub: `port/b02-b03-breakables` `014f830ed` | Cars knock hydrants, post boxes, benches and ticket machines loose, and they stay broken after a reload | Clean | Its notes say passed | **Inspect** |
| GitHub: `port/b01-wreckage` `446b9a195` | Wrecks, loose parts and bodies stay while a player is near | Clean | Its notes say passed; its cost on Windows is not measured | **Inspect** |
| GitHub: `port/h04-busier-streets` `d7a503445` | More cars and people on the streets | Clean | Its notes say 85 on the load check, where the limit is 89 | **Inspect**: measure on Windows |
| GitHub: `port/q10-boatdam` `956711377` | A boat that goes over the weir rights itself | Clean | Untested | **Inspect** |
| GitHub: `save/1227/slot-s2-english` `c8cf0bb61`, `slot-s4-omni` `4392867aa`, `slot-s6-map` `15eecf5cb`, `slot-s7-hints` `a67dfb8a6`, `slot-s8-gameplay` `b96a23522` | American words and units: elevator, tires, gas, feet and miles | Clean | Untested | **Inspect**: land as one |
| GitHub: `save/1227/slot-s12-haze` `d5f0be8e5` | Land seen to the horizon from the air | Clean on main; clashes with the map's edge | Untested | **Inspect** |
| Paul only: `codex/audit-03` `0138a405c`, `-04` `18900b0da`, `-05` `0783a307b` | Money taken at an arrest is kept in a vault; a houseboat owner wakes at home; police must see a theft to react | Each clashes in 2 or 3 files | Unfinished | **Inspect** |
| GitHub: `pc/save-uncommitted-20261227` `de507696a`, its last commit | 39 files left open on Paul: haze, races, buses, driving display, police | Clashes in one game file | Untested | **Inspect**: sort it first |
| Sherry only: `sherry/h-guncap` `56ad04367`, `h-boat-bike` `187bcbe36`, `occluders_1` `0023d2cf6`, `long-steps` `05caffac8` | Fewer officers fire at once; a bike on a boat; hidden buildings not drawn; shorter hitches | First and third clean, others clash | Unfinished | **Park** |

## D. Parked

| Where | What it is | Joins main | Tested | Say |
|---|---|---|---|---|
| GitHub: `port/nw-lore-cast-festival` `2131d7dc7`, which holds Tolvermill and the other `port/nw-*`; and `codex/nw-r2-junctions` `4d5c7db19` | The whole north-west | First clashes in the log only, second clean | Not checked here | **Park** |
| GitHub: `damhead/west1-option-c` `a70ff9e98` and `save/1227/terraces-probe` `11ad68400` | Damhead's Lake Line, its arch and the terraces | First clashes in the log and version, second clean | Unfinished | **Park** |
| Paul only: `pc/river-decks-3` `638910604` | Two more river crossings at Oxgate | Clashes in 5 files | Untested | **Park** |
| Paul only: `parked/grapple-2026-12-19` `ca4a6cf13`, and a loose pickup disc game | A grappling hook, and disc throwing at a sports ground | First clashes in 5 files, second is new files | Untested | **Park** |
| GitHub: `claude/borg-220-remodel-d69457` `7ddc63494` and `save/1227/gemini-art` `3f1412bd1` | A new Borg 220 truck; art pictures | Clean | Unchecked | **Park** |
| Papers and loose models: research notes, reviews, posters and Stanehollow's design on Paul; ten audit notes and two building models on Sherry | Nothing a player sees yet | New files | Nothing to test | **Park** |

`tools/board.py` is not started.

## Mark (counted by Lt. Uhura, 2026-12-27)

"Clean" and "Untested" mean what they mean above. Only the first two are on GitHub; the rest are on Mark alone.

| Where | What it changes | Joins main | Tested | Say |
|---|---|---|---|---|
| `mark/bridge-guest-peds` `f9c72db69` | People on the west bridge stay on its deck, on the host's screen and a guest's | Clean | Passed 3 of 3 on Mark; the fault comes and goes. No Windows run | **Land**, on walaby's word |
| `west-ox/terrain` `b631632a8` | West Ox's first ground, levee and roads | Clean | Its own map checks pass (Mr. Scott's run, on Sherry); it does not match version 4 (measured on Sherry) | **Park** |
| `wallpush` `5a8f3e14f` | A field wall no longer crosses the pavement at Main Street's bridge | Clean | Untested | **Inspect** |
| `land-6` `45dc81fe9` and `mark/falls-codex-2` `1266f10d4` | People who are knocked down get up on real ground, and not inside a car | Each clean; not tried together | Untested | **Park** |
| `oxgate/sump` `6e153185b`, `mark/yardchk2` `319427597`, `oxgate/mends-land` `6a3e133e4`, `oxgate/ring-agrees` `aa84f1500`, `oxgate/water-land2` `5f56b33e0` | Stricter checks of Oxgate's water and yards | First clean, others clash | No run seen here | **Park** |
| `mark/trains-ahead-2` `6fe6fbe75` | Trains check less often what is ahead | Clashes in one note | Unfinished | **Park** |
| `mark/decks-one` `313f14e93`, `oxgate/arm-bridges-4` `9996391d2`, `oxgate/lakeside_withdraw` `9baf1ed90`, `b04-boat` `9a28e82a5` | More bridges, the lakeside launch, the police at the map's edge | All clash | No run seen here | **Park** |
| Six unfinished runs, `keep/774`, `788`, `797`, `809`, `821`, `841` | Traffic, an elevator lobby, night windows, new people | All clash | Unfinished | **Park** |
| Unsaved: a mouse-look speed slider, five small wording and test edits, the lake arch's other files, small edits to the Sump and to the trains | Small mends | Mostly clean | Untested | **Park** |

50 branches there held commits not on GitHub; 31 were older copies, near matches of main or probes. 19 finished copies were removed that day on walaby's word.

## What was left out

- **Sherry:** 44 loose branches and 95 checkouts looked at. The branches not named above are half-steps and older copies of work main has in a later form. Nearly all of the unsaved files are already on GitHub or are made by the build. walaby's private film folder was not opened.
- **Paul:** 51 loose branches and 88 checkouts looked at by Mr. Sulu; 39 branches filtered out. For five of those, main's newer version was judged by reading, not by building.
- **GitHub:** 68 branches from 12-25 on compared file by file. 12 hold nothing main lacks; the rest not named above are earlier copies or leftovers.
- **Not looked through:** 381 older GitHub branches, except for town blocks main does not have. That search is how the empty Oxgate squares were found.
