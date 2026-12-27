# After January 1: four saved specs

**STATUS: SAVED ONLY (2026-12-27) — DO NOT BUILD UNTIL PHASE 1A CLEARS AND WALABY ORDERS IT**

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
- `approve` is for a person only: a key kept outside the repository, or a question answered at the keyboard. Agents are banned from calling it.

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

**Still open.**
- Every landing writes `DEVLOG.md` and `project.godot`, so two jobs would always overlap there. The fence needs a short list of shared files that only the landing lane writes.
- A key on a machine where an agent runs can be read by that agent. The ban is a rule the crew keeps; a question at the keyboard is the stronger half.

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

## 3. Three cheap looks for "2004 in 4K"

From spock's reading of Vermeij's notes on how the old cities were drawn (2026-12-27). None is measured. Each is one sample first, with its cost on the PC beside it.

- **The sky's tint by district.** Haze and sky colours of a district's own, in `mods/base/districts/*.json`, read by `core/night_look.gd`.
- **One glow for every light.** A single soft additive picture shared by street lamps, headlights and taillights, in `core/fog_glow.gd`.
- **The street in a car's paint.** One reflection probe that moves with the player and is drawn seldom. It is the dearest of the three, because it draws the city again each time it is renewed.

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

**Still open.** The highway keeps its lanes over two bridges on `row_-3_1`. Whether a passing stretch may run over either is not decided.
