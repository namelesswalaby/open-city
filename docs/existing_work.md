# What already exists: look here before you start anything

One index of the design, writing, research, art and decisions this project already has, so nobody makes a thing twice. Made 2026-12-31 by comparing `main`, every GitHub branch, the old folders on the Windows PC, walaby's Drive, and the lists taken from both Macs. Read from files; nothing was run in the game.

**How to read the last column.** *In the game*: a player can meet it. *Approved*: walaby agreed, not built. *Draft*: written, nobody has agreed. *Old*: something newer wins.

## Where each kind of thing lives

| Kind of thing | Its one home |
|---|---|
| The game, its designs, and this list | This repository |
| Mac and Windows release builds with loose mods | `tools/make_builds.py` and `tools/check_builds.py`. Both Windows builders use `tools/pack_radio.py` for the same music checks. |
| Jobs, bugs and briefs | Linear cards |
| What walaby decided | The project's own notes. `docs/decisions.md` is a daily copy for reading |
| What is going on now | `NOW.md` |
| Backups and old files | Storage only: never build from them |

Write a thing where its reader can open it. Point to it by its number or path; don't copy it. Use the same area names everywhere: Oxgate, West Ox, Roads, People, Looks, Play, Landing.

## The short of it

- **Gemini's people and lines are almost all unused.** Of 986 lines it wrote for the townspeople, none is in the game word for word. Claude checked most of them and wrote down what to fix (the `_checked.md` beside each reply).
- **Buildings are made and not placed.** Oxgate has about 55 such models, and more than half have their street already. Another 72 stand ready for Stanehollow, Damhead and Tolvermill.
- **Before a new plan, model, name or line,** search this page, then the folder it points to.

## Towns and places

| What | Where | Made by | State |
|---|---|---|---|
| Oxgate, the agreed brief. It wins over every other Oxgate page | `docs/towns/oxgate_brief.md` | walaby and Claude | Approved, partly in the game |
| Oxgate: finished models placed nowhere, with the plot for each | `docs/towns/oxgate_unplaced.md` | Gemini | Draft list: check each row first |
| Oxgate: what it still lacks, worst first | Linear NAM-97 | Gemini | Draft list |
| Oxgate: seven finished buildings. The clinic and the school's square are now on the map | Linear NAM-94, branch `oxgate/town` | Claude | Partly in the game |
| Oxgate: 25 pieces in one build order, and a place-by-place ledger | branch `study/mechanics`: `docs/towns/oxgate_signed_pieces.md`, `oxgate_ledger.md` | Claude | Counts are from 12-22: recheck |
| Oxgate: older designs | `docs/towns/oxgate_design.md`, `oxgate.md`, `oxgate_master_plan.md` | Claude | Old: do not build from them |
| West Ox and FOB Toadhop, version 4 | `docs/towns/west_ox_spec.md`, `west_ox/`, checklist on NAM-96 | walaby, ChatGPT, Gemini | Approved. Its ground, levee, roads and four-lane bridge are in the game; no building of it is yet |
| West Landing, the earlier village on that same west bank | `staging/gemini_desktop/reply_10.md`, Jobs 4 and 6 | Gemini | Draft from before West Ox. Its people can be reused; its name and layout give way |
| Stanehollow and the Old Pit, third version | `docs/towns/stanehollow_spec.md` | Gemini, reviewed by ChatGPT | The page says approved 12-26. It was on no GitHub branch until this index |
| Tolvermill and the north-west, four layers | `docs/towns/nw_spec.md` and the other `nw_` pages | Gemini | Approved |
| Tolvermill's named people, talk and festival | branch `port/nw-lore-cast-festival` | Claude | Unfinished |
| The outer south-west | `docs/towns/sw_spec.md` and the other `sw_` pages | Gemini | Approved. Two boat launches are in the game |
| Damhead | `docs/towns/damhead.md` | Claude | Draft; its layout is agreed |
| 25 buildings for Western Road, farms, the quarry and the villages | branch `save/1227/sherry-buildings` | Claude | Unfinished |
| Shops under The Branches | `staging/gemini_desktop/riverwalk_concepts_02/PROPOSAL.md` | ChatGPT | Draft |
| County structure and social credit gates | `staging/gemini_desktop/PLAN_post_jan1_county_credit_gating.md` | Gemini | Draft |

## People, lines, names and signs (`staging/gemini_desktop/`)

| What | Where | State |
|---|---|---|
| **One cast list for the whole region: check every new name here** | `reply_30_cast_keeper.md` | Draft, the best list there is |
| How townspeople move: folded arms, talking, a phone at the ear, a walk. Recorded moves, and how to make more from a picture and a generated video | `core/moves.gd`, `mods/base/animations/README.md`, `docs/moves_from_video.md` | In the game since 0.1.1101 |
| Oxgate: 40 passers-by, households, schools, second college, farms | `reply_11.md` | Draft, unused |
| Downtown: 24 residents, churches, 40 shop fronts | `reply_4.md` | Draft |
| University, fairgrounds (6); strip, mall, hospital (7); cemetery, arena (10) | `reply_6.md`, `reply_7.md`, `reply_10.md` | Draft |
| Lines by mood and moment | replies 25 and 28 | Draft, unused |
| 48 lines for people who see a crime, a police helicopter, rain or the end of the road | `reply_25d_lines_round4.md` | Draft, unused |
| People of Tolvermill (22), Stanehollow (23), Damhead (24) | replies 22 to 24 | Draft |
| Brands and made-up companies, and a second round | reply 17, `reply_17b_brands_next.md` | Draft |
| Town bus (21), police helicopter and quarantine gate (15), money (window 4) | those replies | Draft |
| How today's people look against the 40 | `docs/people_looks.md` | Research |
| City history | `mods/base/lore/city.md` | In the files |

## Systems and research

| What | Where | State |
|---|---|---|
| How people behave, objects, money | `docs/people.md`, `objects.md`, `economy.md` | Designs: see the top of each |
| Building codes by era; people in the rain | `docs/building_codes.md`, `people_rain.md` | Draft |
| How to paint cars, and the order for the rest | branch `study/mechanics`: `docs/lessons/cars_*.md` | Draft: the sedan needs walaby's yes |
| Fights, police, crowds and breakable things, measured | branch `study/mechanics`: `docs/lessons/mechanics_measured.md` | Research |
| Extra vehicles and boats as data files | `staging/fleet_and_props/`, `boats_ready/`, `enforcement_2030/` | Draft |
| How to solve a speed cost | `docs/lessons/what_we_missed.md`, `streaming.md` | In use |
| Real towns Oxgate is drawn from | `staging/chatgpt/`: `battle_creek`, `decatur`, `oxgate_research`, `oxgate_street_evidence` | Research |
| How a detective city and a survival map game work | `reply_study_detective_city.md`, `reply_study_survival_map.md` | Research |
| The HUD and person card | `staging/hud_and_npc_inspector_spec.md` | Approved target |
| 126 made sounds: doors, footsteps, impacts, engines, trains, weather | `mods/base/sounds/`, credited in `recordings.json` | In the game since Windows 821. walaby has not judged them by ear. Linear NAM-102 still says parked |
| 18 synthesised sounds for NAM-102 | `tools/make_codex_foley.py`, the `synthesised` list in `mods/base/sounds/recordings.json` | Picked with 9 mixes from `tools/make_foley_mixes.py`. All 27 of each set, playing in turn, are on branch `nam-102/both-foley` |
| A park disc game | branch `save/1227/paul-disc-game` | Unfinished |
| walaby's own ideas | `docs/org/ideas.md` | Ideas |
| Fugitive self-drive profile | `mods/base/traffic/self_drive.json`, `tools/self_drive_check.gd --profiles` | On main since 0.1.1149 |
| Local self-drive incident recording and chat report | `core/drive_recorder.gd`, `tools/self_drive_check.gd --recorder` | On main since 0.1.1148 |
| What walaby decided since 2027-01-01, by number | `docs/decisions.md`; a few are only in `DEVLOG.md`, so search both | A daily copy |
| What walaby decided before that | the decision log in `DEVLOG.md` | The record |

## Out of date: do not build from these

- The planning PDFs of December 13 and 16 in Drive (county drafts, airport, perimeter). The pages above came later.
- The December 20 to 26 week plan, `docs/org/milestone.md` and every January 1 release list.
- `STATUS.md`: written by a tool that is off; last run 2026-12-20.
- Old whole copies of the game on the Windows PC (0.716, 0.1.726, 0.1.744).

## Keeping this true

- **Made or found something?** Add or change its one line here in the same change. One line a thing; detail stays in its own page.
- **Put something in the game?** Change its State in the same change.
- **Found a line that is wrong?** Mend it. A Linear card can lag behind: check `main` and the DEVLOG before you believe one. A file that says it is approved is a claim: the decision log settles it.
- Keep it under 120 lines. Saved branches are listed elsewhere: this page names only the ones worth opening.

**Not read in full:** the long agent conversation logs in Drive, and one Mac Studio folder that belongs to another login.
