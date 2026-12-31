# How games are made, and what it means for us: the research brief

**Retired. History only; no rule here applies.** See `CLAUDE.md` and `NOW.md`.

*Written by Claudia, on the Mac, 2026-12-09 15:33. For walaby to read before any research runs.*

## Why

walaby, 2026-12-09, afternoon: "time and time again Ive told you to take over management of this
project, and you keep proving to me you arent ready." Then: "I think we need an organizational
development plan. I think we need to spend the rest of the week researching how video games are made
and then come up with ideas into how that can translate into tools for you to use. I think Fable should
be the one to come up with the plan after the research is complete." Until the plan is agreed, no new
development starts ("finish the jobs on your plate but then we wait for the plan").

Game studios have already solved most of what went wrong here. A producer notices idle people and
slipping dates; a build engineer keeps the build healthy; QA leads triage bugs; milestone reviews say
what is done; postmortems turn mistakes into rules. We have Claudia, Bea, Vera, Ada and the scripts,
but nobody whose job is to notice. The research is to learn how studios divide that work, so Ada can
turn it into roles, rhythms and scripts for us. It is the same move as `docs/lessons/` (learn from the
old games' engines), applied to the team instead of the engine.

## What went wrong on 2026-12-09 (each question below answers one of these)

1. PC slot 2 sat idle 7 hours, Mac slots 3 to 6 a day: nothing makes Claudia look.
2. The budget switch was left off for 3 days after the job it was off for ended.
3. A known answer (zone culling, in our own lessons file) was not used; lag was measured instead.
4. Claudia handed walaby decisions that were hers (whether to pause a machine, how to ship the city).
5. Times were written from guesses; a long chat was summarised and lost detail.
6. Tests that went red weeks ago (`walkabout_rain`, `bus`, `skate`, ...) still sat in the queue unfixed.
7. 45 items were queued at once, many of them walaby's ideas from one evening, with no milestone saying
   which matter now.

## How we work now (so the research is aimed at us)

One person, walaby, owns the game and its taste; he plays it and gives verdicts. Everything else is AI
sessions on his machines within a fixed monthly plan (a weekly limit, no money beyond it):
Claudia (chief of staff, the chat he talks to), Ada (design, the costly model), Bea (builds one item),
Vera (verifies, cannot edit), Dot (answers messages), Sam (small jobs), Mo (a script that writes
`STATUS.md`). Two machines in lanes (the Mac: systems and tests; the PC: looks, map, the player's copy),
up to six worker slots on each. Work is a queue of items in `NOW.md`; watchers (`tools/watch.sh`) take
the top item, run a session, and post a one-line report. A sweep reruns every headless check on each
build. A budget gate holds builders when the day's share is spent. Sessions start with no memory; what
carries over is files. Nothing notices on its own except what a script checks.

## The questions

Each answer is a notes file (below). Look for what real studios do, why, and how it fails; prefer
teams of under 30 people and studios that lean on automation, but take the big studios' lessons too.

1. **Noticing.** Whose job is it in a studio to notice idle people, blocked work and slipping dates,
   and on what rhythm (daily stand-ups, a producer's rounds, burndown charts, task boards)? What does a
   good producer check every day without being asked? *(slip 1)*
2. **Pacing a fixed budget.** How do producers pace a fixed budget or team against a deadline (burn
   rate, contingency, weekly reviews)? How is an exception ("spend freely on this until it's done")
   given an end, and who checks it ended? *(slip 2)*
3. **Using what is already known.** How do studios carry lessons into new work: postmortems,
   technical design reviews, checklists, a lessons library, "prior art" steps before a design? How do
   they make sure a known answer is used before time goes into measuring? *(slip 3)*
4. **Who decides what.** What does a producer or lead decide alone, and what goes up to the director
   or owner? How is a decision brought up well (a recommendation and a default, not an open
   question)? How do studios keep the creative director's time for taste and play? *(slip 4)*
5. **Handovers and memory.** How do studios keep work going across shifts, absences and people
   leaving: handover notes, a project "bible", status documents, wikis? Look at other fields with
   hard handovers too (hospital shift handover, on-call operations). Our sessions forget everything,
   so this matters more for us than for any studio. *(slip 5)*
6. **Build health.** How do studios keep the build always playable: who owns a broken build, how fast
   it must be fixed, nightly builds, smoke tests, bug triage meetings, severity levels, "fix before new
   work" rules? *(slip 6)*
7. **Milestones and scope.** How do milestones (prototype, vertical slice, alpha, beta) and their
   gates decide what matters now and what waits? How is a director's stream of ideas captured without
   derailing the plan (an idea list, a parking lot, a backlog grooming rhythm)? *(slip 7)*
8. **Small teams and automation.** How do small and automation-heavy teams cover the producer's work:
   dashboards, bots, CI, scheduled reports, alerts? What did they automate, what did they keep human,
   and what went wrong? This is the question that turns the rest into tools. *(all of them)*

## How the research runs

- **Who**: one Sonnet session per question, run from Claudia's chat (no watcher role may use the
  web). Eight sessions; about a day. If a file comes back thin, one follow-up round on Thursday or
  Friday, on those questions only.
- **Sources**: published game-industry postmortems, production talks, books and articles on game
  production, and writing from other fields where it answers better. Learn from them; copy nothing:
  notes are in our own words, at most one short quote per file with its source.
- **Each file**: `docs/org/research/NN_<topic>.md`, under 900 words, in four parts:
  1. *What studios do*: the practice, in plain words, with who does it and how often.
  2. *Where it goes wrong*: the known failures.
  3. *For us*: two to five concrete ideas for our team, each one a role, a rhythm, a rule or a
     script, and which slip it would have caught.
  4. *Sources*: title, author or publisher, link.
- **No names that do not belong**: no real game's, studio's or brand's name in our files (say "a
  2000s open-world studio's postmortem"); nothing private about walaby.

## After the research

1. Claudia reads the eight files and writes walaby a short summary, with anything he needs to decide.
2. Ada writes the organizational development plan (`docs/org/plan.md`) from the files, the slips above
   and the handover: what changes in the team, its rhythms and its tools, in small steps, each with a
   check that can fail. A queue item tagged `[ada]` on the Mac, Saturday 2026-12-12.
3. walaby reads it and agrees it, changes it or turns it down. Nothing from it is built before that.
   The weekly limit resets that night (Sunday 04:00 UTC), so the build starts on a fresh week.

**Cost**: eight Sonnet sessions and one Ada session, a few percent of the week. No money beyond the plan.
