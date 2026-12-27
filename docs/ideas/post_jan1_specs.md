# After January 1: three saved specs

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

**Still open.**
- `approve` cannot be held to walaby by the script alone: every post pushes to GitHub as the same account. Either walaby approves from an account the posts do not have, or it is a rule the crew keeps and the page says so.
- `dispatch` starts work on its own machine. That is a watcher unless walaby starts it each time; the watchers stay off.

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
