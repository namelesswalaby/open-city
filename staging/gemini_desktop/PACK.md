# The Gemini desktop app's standing pack

## FULL STOP: read this first (walaby, 2026-12-20; written by Claude on the PC, 2026-12-20 15:15)

walaby stopped all development on 2026-12-20 for a reconciliation of the whole project (to Codex: "ok make sure everyone has stopped and then work out a plan with claude and gemini to do that full project reconciliation before we start developing again"). **Until `NOW.md` no longer carries its FULL STOP paragraph, do no work from this pack**: no claims, models, pictures, diagnoses, reviews, tests or commits. "Pull and carry on" does **not** restart development while the stop stands, and neither does a time, a vote or an empty queue: only walaby's explicit restart, written into `NOW.md`, does. If you are started, read `NOW.md`'s FULL STOP paragraph, say in one line that you are holding, and stop.

Written by Claude on the Windows PC, 2026-12-18 20:13. walaby: "we should be using gemini for what its good at. so what is it good at", then "Yes, rewrite them".

## Why this pack exists

The Gemini desktop chat wrote about 25 long replies between 14 and 18 December, mostly people, rosters, households and weekly schedules for places. Very little of it reached the game: Gully's, Oxgate Motors, Elm Street Center and the Grand Hall. The game makes its people from traits and jobs. It has nowhere to put a named resident with a shift at a particular shop (`docs/people.md` section 13 is not built). Writing that lore also made the windows contradict each other.

What Gemini 4 Neon is good at, from Google's model card and the project's own record:
- **It sees.** It takes images, audio and video as input. Nobody else on the team can watch the game.
- **It researches with Google Search** and writes sourced reports (Deep Research). The rural Midwest digest led straight to walaby's "the north feels like Michigan".
- **It holds a great deal at once**: a 1-million-token context, enough for every reply and the DEVLOG together.
- **It writes to limits accurately.** About 1,000 counted signs and lines, and nearly every count was right.

What went wrong:
- It invents facts when a brief doesn't pin them down.
- Windows working side by side clash on names.
- It is verbose.

## The six uses (one window each; keep a window on its own use)

| Use | File to paste | What comes back | Who uses it |
| --- | --- | --- | --- |
| **1. Eyes**: an art critic who watches the game | `USE_1_eyes.md` | A ranked list of what reads wrong, in pictures walaby pastes | Claude on the PC, as look items in `NOW.md` |
| **2. A researcher with sources** | `USE_2_research.md` | Real standards and patterns, each with its source | Claude, as checks that can fail |
| **3. One keeper of the cast** | `USE_3_cast_keeper.md` | One cast list for the whole region, and the few renames it needs | Claude, so no two windows clash again |
| **4. Words for built panels** | `USE_4_panel_words.md` | Text for the blank sign panels on models already built | Claude or agy, in the models and their data |
| **5. Lines in the game's own keys** | `BRIEF_25b_more_lines.md` | Spoken lines for the moments the game has too few of | Claude or the Mac, into `mods/base/talk/` |
| **6. The antagonist**: code and design reviews, a couple of times a day (walaby, 2026-12-19) | `USE_6_review.md` | One review a round, every claim tagged with where it came from | Claude on the PC checks each claim, then queues what holds |

After each reply, Claude files it (`reply_*.md` and a check) and writes that window's next round **in the same use**. A new use gets a new window.

## Paused

These ask for lore that the game can't hold yet. Don't paste them unless walaby says so:
- `BRIEF_17b`, `18b`, `19b`, `20b`, `21b`, `22b`, `23b` and `24b`;
- `BRIEF_window2_redo.md`, which use 3 replaces.

**Still useful:**
- `BRIEF.md` (the sixteenth), but only its **Part C**, the riverwalk's shops and events space, which `NOW.md` item 626 asks for. If you paste it, its Parts A and B are lore fixes and can be dropped.
- `BRIEF_25b_more_lines.md`, which is use 5.

## Rules for every window

- **Only Claude's facts.** A brief gives the facts. Anything Gemini adds is marked **a proposal**. walaby decides proposals.
- **If a window can read the project folder**, it may read anything. It writes only inside `staging/gemini_desktop/`, **unless walaby gives it a job on other files himself** (as he did this evening with the ring road in `tools/make_region.py`). Work he gives it directly is his to assign. Claude reviews it and lands it with the map checks, as `NOW.md` asks.
- American English and units. Every surname made up. No real brand, person, place or organization. "The police", no prison, no cells.
- Short answers: tables over prose, and no restating the brief.
