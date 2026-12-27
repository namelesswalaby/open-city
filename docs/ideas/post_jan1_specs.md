# After January 1: five saved specs

**STATUS: SAVED ONLY (2026-12-27) — DO NOT BUILD UNTIL PHASE 1A CLEARS AND WALABY ORDERS IT**

**Two exceptions, on walaby's order of the same afternoon:** a post with nothing else to do may build `tools/board.py` (section 1, branch `feat/board-v1`) and the water shader (section 3, branch `feat/water-2004`). On those branches only: neither goes to main until Phase 1A is done, and neither touches `mods/base/maps/region.json`.

## The order after Phase 1A (walaby, 2026-12-27)

1. `tools/board.py`.
2. West Ox, layer 1 only: `docs/towns/west_ox_spec.md`.
3. `core/water.gdshader`, the preset character, and the world toys. Stone skipping is the first toy, to prove `core/toss.gd`; then cornhole and horseshoes, basketball, bowling, fishing.

**Greybox first (walaby, 2026-12-27).** Every new region of the map starts with layer 1 alone: ground, roads and bridges, no buildings. walaby drives it and says yes to the grades and curves before a building is placed or any art is made.

Written by spock from walaby's ideas, saved here by scott on walaby's order. Line numbers are from main at `156f5a650`; scott read each one on the day. What did not hold is under "Still open" in each part.

## 1. Phase 2: `tools/board.py` v1, handoffs that wake no model

**Where it lives.** A private repository, `namelesswalaby/open-city-board`, cloned into `.test/board_git` (git ignores it). The crew's talk stays off the public page, and the locked `tools/prepush_checks.py` needs no change. The repository exists as an empty shell; no post is wired to it.

**What it is.** One script, Python 3.9 and its standard library only, about 180 lines, named in `CONTRIBUTING.md` (`tools/check_contributing.py` asks for that).

**A ticket** is `tickets/<id>.json`:

| Field | Holds |
|---|---|
| `id`, `title`, `spec`, `done` | What the job is, and what finished means |
| `status` | `parked`, `approved`, `in_progress`, `ready_for_verify`, `verified`, `landed` or `blocked` |
| `post` | `scott`, `sulu`, `uhura` or `spock` |
| `runner`, `model`, `effort`, `tools` | `claude`, `gemini`, `codex` or `script`, and how it is run |
| `branch`, `depends_on`, `check_cmd` | Where the work is, what must land first, how it is checked |
| `owned_paths` | The fence: every file or pattern of files this job may change |
| `result`, `verified_by`, `landed_sha`, `stalls` | What came of it |

**Commands.**

| Command | Does |
|---|---|
| `status` | Prints `origin/main`'s commit and version, apart from the tickets |
| `add` | Makes a ticket, always `parked` |
| `approve` | walaby only |
| `next --post` | The post's next job: one active job a post, and `depends_on` must be an ancestor of `origin/main` |
| `claim` | Takes it |
| `report` | Says how it went; `blocked` by itself at two stalls |
| `verify` | Refuses the one who built it |
| `land` | Refuses unless the commit is on `origin/main` and the ticket is `verified` |
| `dispatch --post [--dry-run]` | Starts one job once. It never loops |

**Its check**, written first and seen to fail: `tools/board_test.py`, against a bare repository of its own under `.test/`. `BOARD: PASS`, and `BOARD: FAIL` with `--board-break=selfverify`.

**The fence (walaby, 2026-12-27).** `dispatch` refuses to start a ticket whose `owned_paths` overlap those of one already active. `verify` and `land` refuse a branch that changes any file outside its own.

**Settled (walaby, 2026-12-27).**
- `dispatch` is started by a person, each time. It runs one ticket, or stops at two stalls, and ends. It is never a scheduled job or a watcher.
- `approve` is for a person only, answered at the keyboard and in no other way. No key is kept, and agents are banned from calling it.
- **Shared landing files are outside every fence.** `DEVLOG.md`, `project.godot` and `NOW.md` may not be listed in a ticket's `owned_paths`. Only the one landing step on main writes them, and a feature branch that touches them is refused.
- **Codex may read before it may write.** Until `board.py` and its fences are live and walaby opens the content lane, Codex only reviews: scott may ask it to read a pushed branch's changes for bugs, edge cases and traps in hooks or security. It runs with writing switched off, makes no file, commit or push, and answers scott alone. scott checks each finding before anybody acts on it.

**Who does what.**

| Lane | Allowance | Work |
|---|---|---|
| Gemini (`spock`) | Rolling, 5 hours | Design before a build, finding the file and line, drafting tickets, auditing branches, status |
| Claude (`scott`, `sulu`, `uhura`) | Weekly. Sonnet by default, Opus only on walaby's explicit order | The engine (`core/*.gd`), multiplayer, Direct3D 12 checks on Windows, and the one lane that lands on main |
| Codex | A weekly pool of its own | Fenced content only: town blocks in `mods/base/` that touch no other job's, Blender bakes, data files, checks of their own in `tools/*.gd`. Never `core/`, never managing agents, never pushing to main |

**The three-day proof**, before any Codex upgrade is paid for:
1. `board.py` and `owned_paths` are built.
2. One job goes through all three, start to end, on a branch that January 1 does not need.
3. walaby plays it, and looks at what it cost each allowance. Then the upgrade is decided.

## 2. Preset character v0.1: "Scheduled Life / Off the Grid" (an Oxgate regular)

**The idea (walaby, 2026-12-27).** A player may start as somebody, with a week that is already theirs: shifts on weekdays, a hangout on Tuesday evening, a gathering on Sunday. Keep the routine, or take Roy off the grid. The people who expected him remember, and say so. The sandbox stays the default, untouched.

**Data.** `mods/base/lives/oxgate_regular.json`: a starting home in Oxgate (`oxgate_cottage`, a new entry in "homes" in `mods/base/maps/region.json`), a parked car, 3 to 5 people he knows, each a real resident from `People.everyone()` (`core/people.gd:307`), and 3 things he does each week.

**What it stands on.**

| Where | What is there | What it needs |
|---|---|---|
| `core/calendar.gd:33-55` | The date from the shared day count, `Net.shared["day"]` | `weekday(days)`, a new pure function. 1 June 2030, day 0, is a Saturday |
| `core/world_save.gd:51-54` | `FIELDS`, what a world and a player's record keep | "life" in the record and "people" at the top |
| `mods/base/scripts/people.gd:787-817` | `to_data()` and `from_data()` | To be called by the world file. `tools/save_compat.gd` stays green |
| `mods/base/scripts/people.gd:64`, `:449` | The cast, and `_thought()` | Three kept thoughts: `kept_date`, `no_show`, and `off_grid` after 3 misses in a row |
| `core/notice.gd:19`, `:99` and `mods/base/talk/barks.json` | The thoughts somebody acts on when they see you | Those three, with lines to say |
| `core/barks.gd:66` | `person_noticed` becomes a line heard by host and guest | Nothing: no new networking |
| `core/title_desktop.gd:477`, `core/main.gd:2381` | "Single player" and what it starts | A start as the preset character, and a small schedule card that can be put away |

**New:** `core/life.gd`, about 140 lines, decided by the host. It sets up the home, the car and the people in a new world, and once a game minute looks whether he is where he said he would be.

**Its check**, written first and seen to fail: `tools/life.gd`. Turn up: `kept_date` and a line. Stay away: `no_show` and a line. Save, open again, still remembered. Made fault: `--life-break=nolog`.

**Still open.**
- The people's memories are kept by the player's network number (`by`), and a guest has a new one each time they join. Saved as they are, a guest's kept and broken dates would belong to nobody the next evening. They need the player's own record key (`core/world_save.gd` `key_for`) before "people" goes into the world file.
- Whether the home is a house that stands in Oxgate already, or a new one.

## 3. Four cheap looks for "2004 in 4K"

From spock's reading of Vermeij's notes on how the old cities were drawn (2026-12-27). None is measured. Each is one sample first, with its cost on the PC beside it.

- **The sky's tint by district.** Haze and sky colours of a district's own, in `mods/base/districts/*.json`, read by `core/night_look.gd`.
- **One glow for every light.** A single soft additive picture shared by street lamps, headlights and taillights, in `core/fog_glow.gd`.
- **The street in a car's paint.** One reflection probe that moves with the player and is drawn seldom. It is the dearest of these, because it draws the city again each time it is renewed.
- **Water that looks like water (walaby, 2026-12-27).** One shader of about 70 lines, `core/water.gdshader`, in place of the flat colour the water has now (`core/city.gd:3569`). Sampled and measured with Direct3D 12 on Windows before it lands, like the other three.
  1. Two sets of ripples sliding over each other, and a glint of sky, sun or moon that grows toward the far water.
  2. A tint from shallow to deep, read from the depth picture, and foam by itself wherever water meets a shore, a dock, a pier or a hull.
  3. Rain roughens it, by how hard it rains. A small buffer of 8 rings answers boats, swimmers, skipping stones, bobbers and bullets.
  4. Under water, a slight waver over the whole screen (`core/water_view.gd:47-53`, while `under` is true).
  - **Left out on purpose:** a true mirror, because the city's water stands at several heights (0 m, +2.62 m, +30 m), and reflections taken from the screen, because they break at its edges.
  - **To keep:** the water goes dark with the day (`water_night`, item 365), each lake has a colour of its own (`core/city.gd:3615`), and the surface is seen from below as well as above. All three are done by today's material and would be lost by simply swapping it.
  - **For whoever builds it:** in Godot 4 the depth picture is asked for with `hint_depth_texture`, as `core/heat_shimmer.gd:21` does. There is no `DEPTH_TEXTURE`.

## 4. The state highway from Oxgate, the festival spur and its parking structure

walaby's design (2026-12-27). A map job across several sections: designed first and seen by walaby, then built a section at a time. scott read the roads named here in `mods/base/maps/region.json` at `d02d1bfbd`; the places in Tolvermill are the design's, since Tolvermill is not on main.

**The state highway.** An American two-lane state road, undivided, one lane each way, widened in places for passing.
- It is `col_-4_2`, north out of Oxgate along x = -6450: past the abandoned theme park (z from +1550 to +4750), past MRMC and the `east_west` diamond interchange (z from +150 to +705), to the T-junction with `row_-3_1` at (-6450, -4850).
- There the highway turns right, east along `row_-3_1`: past Wend Bait & Marine, over the Wend River bridge and the `north_south` motorway, toward The Branches and Damhead.

**The festival spur.** Straight on north from the same junction, a new road of about 1.5 km to (-6450, -6350), four lanes wide. Nothing stands on that line on main today.
- It ends at an oversized festival parking structure of several levels, squares -65 to -64 by -64 to -63, just south of Tolvermill's Sub-Zone D, the festival fairground and wharf (squares -66 to -64 by -66 to -65).
- The Mill Grounds (square -64, -67) stay for walking only.
- **Who built it, and why:** the town, for the one festival a year that pays for the town. The other 51 weeks it stands nearly empty: concrete ramps, a roof, and room to drift.

**The engine.** `lanes: 4` works today, two lanes each way (`core/ways.gd:834`); the four city avenues use it. An extra lane on one side only, and pavement that widens smoothly, need a small extension there.

**Bridges (walaby, 2026-12-27).** On the eastern stretch, `row_-3_1`, a passing lane always merges back to two lanes before a bridge.

## 5. World toys, and fishing (item 696)

walaby's design (2026-12-27). Things to play with that are simply there in the city: no menus, for one player or several, made of the physics, water and props the game has.

**One throw for all of them.** `core/toss.gd`, about 100 lines, decided by the host: hold to charge, let go to throw, with spin. Each toy, its set and its places are data and props in `mods/base/`.

1. **Skipping stones.** Any rough stone from any shore skips 1 to 3 times, or goes at a sign or a window. Flat shale that skips 10 to 15 times or more lies only at a few gravel bars and quarries (Stanehollow Quarry, below Tolvermill Falls, the bend in the Oxgate gorge), so a good stone is worth pocketing and carrying to any pond. It uses `city.water_over(p)` (`core/city.gd:451`) and the splash (`core/player.gd:1672`), and each bounce leaves a ring in the water of section 3.
2. **Cornhole and horseshoes.** Real boards and stakes outside Gully's, at Tolvermill's fairground, in Oxgate's back yards and on Damhead's docks, with a score beside the board that is flipped by hand.
3. **Pickup basketball, and H-O-R-S-E.** Real balls and hoops in Oxgate, Port Accord and Site 1's community yard.
4. **Bowling, one lane.** In Oxgate, where section 2's regular spends Tuesday evening: the people he knows have something to say about a strike or a gutter ball. A walk-in bowling alley already stands on the highway (`mods/base/blocks/oxgate_highway_64_72.tscn`), so the lane belongs in it.

**Fishing.** These are walaby's answers to the three questions left open in `DEVLOG.md` on 2026-12-19.

- **Where: anywhere.** A player can cast onto dry road, into a puddle, off a private dock or into a river. That does not mean there are fish, or that the people nearby or a warden will stand for it. Oxgate's courthouse already has a "Fishing Licenses" desk (`mods/base/blocks/oxgate_court_80_81.tscn:123`), and its park a fishing pier (`mods/base/blocks/oxgate_park_south.tscn`). Real water has fish, and the known piers and spots have more.
- **With what: a rod**, carried like a weapon or a tool, cast and reeled with the fire button.
- **The catch is a real thing**, a prop (`core/prop.gd`) that flops for a moment where it lands. Throw it back, stack it in a truck bed, drop it on Gully's counter, throw it at a friend. Sell it at a fish fry or a smokehouse once there is an economy (item 633).

**Order.** One toy first, start to finish and with a guest, before the other three: the stones need only the shore, the water and the throw. The places in Tolvermill wait for the town, which is not on main.

**Still open.**
- A cast onto dry road needs an answer from the world (the sixth question in `CLAUDE.md`): what does the hook do, and who says something?
- How long a catch, a stone or a ball stays where it was dropped, so that a busy evening does not fill the river bank with fish.
