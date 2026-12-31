# The organizational development plan

**Retired. History only; no rule here applies.** See `CLAUDE.md` and `NOW.md`.

**Frozen as of 2026-12-10** (walaby, 11:44: one builder, one list). Kept as written; the rule that holds now is `CLAUDE.md`, "One builder, one list", and a part of this plan comes back only on his word.

*Written by Ada, on the Mac, 2026-12-09 15:46 (the clock's time when writing began). For walaby to agree,
change or turn down. Nothing in it is built until he has. From `docs/org/research_brief.md`, the twelve
notes in `docs/org/research/` (cited as "note 06"), and the team's own files and scripts as they stood
today.*

**Agreed by walaby, 2026-12-09, afternoon (just before 15:58 by the clock):** "Agree all four. instead of fixed at once, lets say it goes to a review for urgency." So all four decisions stand as recommended, with one change: a fault he hits while playing is not fixed at once but goes to a review for urgency (sections 1 and 6 say how).

## 1. One screen first

**What went wrong, in one line.** The team already *sees* almost everything (the status report lists the
idle slots, the red tests, the late answers). Nothing *has to be done* about what it sees, so it waited
for you.

**What changes.**

- **Every warning gets a clock and a fallback.** A script writes a short "Rounds" list many times an hour:
  idle slots, switches left on, red tests, late answers, the budget's pace. Each line says who owns it and
  what the script will do by itself if nobody acts in time. Nothing waits on you, and nothing waits on
  Claudia either.
- **One milestone at a time.** A short file says what the team is working toward now, what "finished"
  means, and what waits. An item that serves no line of the milestone is not queued.
- **Your ideas go into an idea list, not the queue.** Every one is written down in your words, the moment
  you say it. Once a week Claudia gives each one an answer: now, next, later, or no, with the reason. A
  fault you hit while playing goes to a review for urgency: Claudia decides within the hour whether it is
  fixed at once or joins the milestone.
- **Red tests come before new work.** Always. A test is mended, retired on purpose, or marked "fails only
  sometimes" and counted. It is never left red in a waiting list.
- **Fewer hands, better fed.** Two worker slots on each machine, four in all, instead of up to twelve. More
  open only for a named batch with an end.
- **Claudia decides development.** A written card says what is hers, what is hers with a day for you to
  say no, and what is yours.

**What you will notice.** One short note a day (what landed, what to play, the budget, anything she
decided that you may want to undo). A "to play" list of five things at most. No questions about pausing
machines, queue order, or how to ship a file.

**What you no longer have to do.** Spot idle machines. Watch the budget switch. Remind the team of lessons
it already wrote down. Say "pull". Sort your own ideas into jobs.

**What you decide (four things).**

| # | The decision | Ada recommends | If you say nothing |
|---|---|---|---|
| 1 | The decision card (section 3): what Claudia decides alone | Agree it as written | It stands from the day the plan is agreed |
| 2 | Two standing slots a machine; more only as a batch with an end. This changes your earlier word ("make as many slots as you need") | Agree | Two a machine |
| 3 | Ideas go to the idea list and get a weekly answer, not a queue item the same night | Agree | The idea list |
| 4 | The first milestone, "Runs well, nothing red", and the place the second one is about (a taste call) | Agree the first; pick the Circle for the second | The first starts; the second is asked again when the first closes |

Agreeing the plan also agrees five small changes to the rules in `CLAUDE.md`. They are listed in section 9.

**Money.** Nothing here needs the extra $100. Most steps are scripts on the Mac. The build is about
fifteen small items, roughly one normal day's spend, spread over a week.

## 2. The diagnosis

Four causes sit under the seven slips.

1. **Seeing without having to act.** The status report on the day of the slips already said "idle 1769
   min" for three slots, listed fourteen messages to Claudia as overdue (the oldest 47 hours), and named
   over forty red tests. It is 279 lines long. Much of it is noise: plain "done" reports counted as
   overdue mail; slots left idle on purpose shown as alarms. Real alarms drowned (notes 01, 08). No line
   had an owner, a deadline or a fallback.
2. **The chief of staff is a chat, and a chat only moves when spoken to.** She wakes on a few events and
   every two hours "for a look". Between those, and for anything with no alarm, nothing happens. Her chat
   also fills up and loses detail (note 05).
3. **Work is pushed by hand, not pulled.** A second slot takes only items Claudia has hand-marked for it.
   When she marks nothing, it sits. Six slots a machine is far more than one person can feed that way.
   The research says three to five workers is the limit for one supervisor (notes 08, 10, 12).
4. **No fence around "now".** With no milestone, every idea became a queue item the night it was said, and
   red tests were just more items in a list of 45. The team also builds faster than anyone can check or
   play: 57 changes landed in one day; the "to play" list is two days old and none of it has been played.

The lessons slip (3) and the guessed times (5) are the same illness in small: a rule that lives only in a
file someone is supposed to remember. Sessions remember nothing. A rule holds only if a script puts it in
front of the session or refuses the push.

## 3. The organization

### How many slots

**Four: two on each machine.** Three reasons.

- **Supervision.** Three to five workers is what one supervisor keeps fed and checked (note 08).
- **The budget says the same.** On 2026-12-09 five busy slots spent 14.2% of the week against a day's share
  of 11.2%. The plan pays for about 40 landed items a day across both machines (an estimate from that
  day's figures). Two busy slots a machine already reach that.
- **Checking.** Each build wants Vera's check and the sweep. The sweep takes over two hours; builds were
  landing every quarter hour.

Slots 3 to 6 stay switched off, and the reports stop calling them idle. A third slot opens only for a
**batch**: a named run of independent items (say, six block scenes), written down with its end. When the
batch's items are done, the slot closes by itself.

**Unspent budget is not a fault.** A slot idle while the milestone has work it could take is a fault. A
slot idle because the milestone has nothing for it is correct.

### Who does what

| Who | Decides alone | Must notice |
|---|---|---|
| **walaby** | Taste. Play verdicts. Publishing, money, privacy. The rules in `CLAUDE.md`. Which milestone comes next. | Nothing. |
| **Claudia**, chief of staff | Queue order. What is in the milestone's list. Pausing or resuming a machine. Budget pacing inside his rule. Which red is fixed first. How a thing is built or shipped. The answer to each idea. | Every Rounds line that needs judgment. Whether the milestone is moving. |
| **Mo**, the script (`tools/manage.py`) | Nothing. It applies written fallbacks when a clock runs out. | Everything a script can read: idle slots, switches, reds, late answers, pace, the queue's size. |
| **Ada** | The shape of a design. | That each milestone starts with a one-page spec (notes 09, 11). |
| **Bea** | How to build her one item. | The known answers printed in her brief. Her own checks. |
| **Vera** | PASS or FAIL. | Whether a new check can really fail (note 08: hollow tests). |
| **Claude**, the PC's lead | The PC's own work inside its lane. | The same Rounds lines, for the PC. |
| **Dot, Sam** | Nothing. | Nothing. |

### The decision card

- **Claudia decides, then tells him in the daily note**: anything about development that can be undone.
- **Claudia decides, and he has one day to say no**: anything hard to undo that is still development
  (dropping a feature, deleting a check, a change to what the player's copy holds). It goes in the daily
  note under "Say no by tomorrow if you disagree".
- **walaby decides**: taste, play verdicts, publishing, money, privacy, the rules. These reach him as a
  short brief: the question in one sentence, two or three choices, her recommendation, the fallback, and
  the date the fallback is taken (note 04). With no recommendation and fallback, it is not sent.

The test for which list a thing is on: *can it be undone, and is it about how the game feels?* (note 04).

### Claudia's own rhythm

- **A fresh chat each morning**, started from a one-page handover that a script fills in. Not a chat
  that runs for days.
- **Woken by the Rounds, not by the clock.** She is woken when a Rounds line needs judgment. The
  two-hourly "routine look" goes. Aim: eight wakes a day or fewer.
- **Once a day**: answer the Rounds, sort new reds into "blocks play" or "rough", write the daily note.
- **Once a week**: the weekly plan (section 4).
- **She does not feed slots by hand.** She keeps the milestone's ranked list good. Slots pull from it.

**Who supervises the supervisor?** The fallbacks. If she does not answer a Rounds line in time, the
script takes the written fallback and logs it. How often that happens is a number walaby can see.

## 4. Rhythms

| When | What | Who | Cost | It produces |
|---|---|---|---|---|
| Every 10 minutes | The Rounds | Mo (script) | Free | The top block of `STATUS.md`: eight lines at most, or "all clear" with the time |
| On each build | The sweep; one check by Vera | Script; Vera | Free; a small session | Reds with their age; a verdict |
| When a clock runs out | The fallback is taken | Mo | Free | One line in the log |
| Morning | A fresh Claudia reads the handover and the Rounds | Claudia | One session | Answers; the day's order |
| Evening | The daily note | Mo drafts the facts; Claudia adds three lines | Free, plus a few lines | What landed, what to play, the budget, decisions he can undo |
| Weekly, after the limit resets | The weekly plan: answer the idea list, refill the ranked list to about three quarters of the week (note 02), check every exception still has an end, read the scorecard, check `README.md` against the DEVLOG (walaby, 2026-12-09 19:18: "make sure the git is getting updated") | Claudia | One session | The week's list; answers to ideas |
| Per milestone, at the start | A one-page spec: what it is about, what "finished" means, what to rough out first (notes 09, 11, 12) | Ada | One session | The milestone file |
| Per milestone, at the end | walaby plays it. Then five things that went right and five that went wrong | walaby; Claudia | His time; one session | A verdict; new lines in the lessons |
| Monthly | An alarm review: a Rounds line that led to no action half the time is tightened or deleted (note 08) | Claudia | Part of a weekly plan | A shorter Rounds |

The mini gets no new load. Everything new runs in the Mac's existing loops.

## 5. What to build, in order

Each step is one queue item. All are the Mac's lane (`tools/`, the documents) unless said. "Break" names
the switch that turns the rule off to show its check can fail, as `OC_MANAGE_BREAK` does today. "Free"
means the thing runs as a script afterwards; building it is one Bea session unless said.

**First: so nothing waits unseen**

| # | What it is | Slips | Files | A check that can fail |
|---|---|---|---|---|
| 1 | **The scorecard.** One line a day in `docs/org/score.csv` with the measures of section 8. Built first, so there is a "before". | all | `tools/manage.py` | Self-test: a made-up day gives the known numbers. Break `score`: it fails. |
| 2 | **The Rounds.** A block at the top of `STATUS.md`, eight lines at most, from facts the manager already has. Each line: what, since when, whose, the fallback, when it is taken. No lines: "ROUNDS: all clear" and the time, so a dead script shows. | 1, 2, 6 | `tools/manage.py` | Self-test: a made-up `NOW.md` with a free slot and an item it may take gives one idle line; with a slot switched off, none. Break `rounds`: it fails. |
| 3 | **Wake from the Rounds.** The wake script reads only the Rounds: a new line that needs judgment wakes Claudia. The two-hour look and the separate greps go. | 1, 2, 6 | `tools/claudia_wake.sh`, a new `tools/check_wake.py` | Made-up status files: a new line wakes; the same line again does not; "all clear" older than 30 minutes wakes. Break: no wake. |
| 4 | **Every exception has an end.** "Budget off" with no end (items or a time) is refused: the gate paces anyway and says so. A pause or hold line in `NOW.md` must say `until:`. A passed end is a Rounds line; the budget switches itself back, as it does now. | 2 | `tools/manage.py`, `tools/queue_lint.py`, `tools/roles.json` | Self-test: "off" with no end still returns "hold" when the share is spent. Lint fails a hold with no `until:`. Break `exception_end`. |
| 5 | **Messages have a clock.** Only a line with `[ask]` waits on Claudia; a plain "done" report never does. After 24 hours (2 for `[ask!]`) the asker's own fallback stands; Mo writes that and clears it. The same for "Questions for walaby": each carries the date its fallback is taken. | 1, 4 | `tools/manage.py` | Self-test: an `[ask]` 25 hours old turns into "the default stands"; a report 25 hours old is not listed. Break `ask_clock`. |
| 6 | **Reds first.** A red's item may not sit below a new-work item in its queue, nor in "Waiting": the lint fails. Each red shows its age. Three ways out, no others: mended; retired, with a DEVLOG line saying why; or marked `flaky` in `tools/sweep.json`, run nightly and counted (note 06). More than five reds in a lane: that lane's first slot takes reds only. | 6 | `tools/queue_lint.py`, `tools/manage.py`, `tools/sweep.json`, `tools/pool.py` | Lint self-test: a red below a feature fails. `pool.py` self-test: with six reds, `look()` skips a feature. Break `reds_first`. |

**Second: so "now" has a fence**

| # | What it is | Slips | Files | A check that can fail |
|---|---|---|---|---|
| 7 | **The milestone file.** `docs/org/milestone.md`: its name, what it is about, a numbered list of what must be true to finish (each line something a script or walaby can answer yes or no), what is out for now, and the ranked list of items not yet queued, each marked `(parallel)` if it touches only files of its own. `tools/milestone.py` prints each finish line's state and "MILESTONE: 3 of 7". Mo shows it. Claudia writes the content; Bea the script. | 7 | new `docs/org/milestone.md`, new `tools/milestone.py`, `tools/manage.py` | A made-up file with one red test gives "no" on the "nothing red" line. A finish line with no way to answer it is refused. |
| 8 | **A small queue.** The lint fails a queue holding more than two unstarted builder items for each open slot, or a builder item that does not say what it serves: `(serves M1.3)`, `(red)` or `(play fix)`. | 7, 1 | `tools/queue_lint.py` | Self-test: five items for two slots fails; an untagged item fails. Break `cap`. |
| 9 | **The idea list.** `docs/org/ideas.md`: each idea in his words, dated, with one answer (now, next, later, no) and a reason. The held items move there from `NOW.md`. An idea unanswered for eight days is a Rounds line. Mostly a Sam job, with Claudia's answers. | 7, 4 | new `docs/org/ideas.md`, `NOW.md`, `tools/manage.py` | Self-test: an idea nine days old with no answer gives a line. After the move, `NOW.md`'s "Waiting" holds no item text. |
| 10 | **Slots pull.** The pool is refilled from the milestone's `(parallel)` lines by the manager's existing seed step, which today reads a hand-written file. A second slot never again waits for a hand-written tag. | 1 | `tools/manage.py` (`seed_moves`), `tools/pool_seed.md` retired | The seed self-test, pointed at a made-up milestone file: an idle slot and a `(parallel)` line give one pool line; a line not marked gives none. |
| 11 | **Two standing slots, and batches.** `tools/roles.json` says how many slots each machine runs and lists any batch with its end. The reports, the lint and the idle check read it. The PC's watcher is asked to do the same through `NOW.md`. | 1 | `tools/roles.json`, `tools/manage.py`, `tools/queue_lint.py`; the PC's watcher (PC lane, small) | Self-test: with two slots, slot 4 is not in the idle list; a batch past its end is a Rounds line. |

**Third: so what is known gets used, and what is written is true**

| # | What it is | Slips | Files | A check that can fail |
|---|---|---|---|---|
| 12 | **Known answers in the brief.** `tools/lessons.py find` matches an item's words against a small index of `docs/lessons/` (symptom, then the row). The watcher prints the hits into the session's brief, so the session need not remember to look. The lint warns on an item that begins "measure", "profile" or "investigate" and names no lesson or "none found, searched for ...". A lesson marked "not needed yet" must say what would make it needed. | 3 | new `tools/lessons.py`, `tools/watch.sh`, `tools/queue_lint.py`, `docs/lessons/` | "Slow on the underground platform" must find the row on drawing what is hidden. Break: it finds nothing and the check fails. |
| 13 | **No time later than the clock.** The push guard already refuses a DEVLOG heading later than its commit. Widen it to every time written with today's date in the added lines of `NOW.md`, `DEVLOG.md` and `docs/`. The rule beside it: no clock read, no time; write "afternoon". | 5 | `tools/heading_time.py`, `tools/hooks/pre-push` | A made-up commit with a line dated ten minutes ahead is refused; one in the past passes. |
| 14 | **The handover, by script.** `python3 tools/manage.py handover` prints one page with fixed headings: what is true now (times from git), open items each with an owner and an end, what could go wrong next, and links. Claudia adds ten lines at most: what she decided and why. The morning chat's first message says the state back; that is her read-back (note 05). Decisions also go, one line each, into `docs/org/decisions.md`. | 5, 4, 2 | `tools/manage.py`, new `docs/org/decisions.md` | Self-test: every "In hand" line and every exception in a made-up `NOW.md` appears on the page. Break `handover`: one is missing and it fails. |
| 15 | **The daily note.** Mo drafts it at a fixed hour at the top of `STATUS.md`: what landed (a count), to play (five at most), the budget's pace, reds, "say no by tomorrow", questions with their dates. Claudia adds her three lines. | 4 | `tools/manage.py` | Self-test: a made-up day gives every heading; a "to play" list of seven is cut to five and says so. |
| 16 | **The pace line.** Share of the week spent against share of the week gone, and where the week will end at today's rate. A Rounds line at a forecast of 100%, and when one day spends twice its share (note 02). | 2 | `tools/manage.py` | Self-test with made-up readings: 60% spent at 40% of the week forecasts over 100% and gives a line. |

Steps 1 to 6 are the ones that would have caught the slips on the day. If only six are built, build
those. Steps 7 to 9 need Claudia's content more than code. No step needs Ada again.

**Not building**: a new board or tracker, a chat bot, a second manager role that is an AI session, or
anything on the mini. A producer AI would cost on every look. A script looks for nothing.

## 6. Milestones and the idea list

### How a milestone is kept

- One file, `docs/org/milestone.md`. One milestone is current. It has a name, a few lines on what it is
  about, a numbered finish list, and an "out for now" list.
- **A milestone is a fence, not a date** (note 07). It ends when its finish list is all "yes" and walaby
  has played it.
- The queues hold only the next few items. The rest wait, ranked, in the milestone file.
- **"Done" has three levels**, written on the item (note 07): 1, it works in a test; 2, it works in the
  game with the sweep green; 3, walaby has played it and said yes. Only he can give level 3.
- **A tenth of each week is kept for the team's own bets** (note 10): small things a session suggests,
  listed openly in the milestone file, never added quietly.

### How walaby's ideas are kept

He says an idea. Claudia writes it into `docs/org/ideas.md` in his words with the time from the clock,
and tells him "it's on the list". It becomes a queue item only when a weekly plan answers "now", which
means it serves the current milestone. He sees the proposed "now" list in that day's note and can
overrule any line.

Two things skip the list. A fault he hits while playing goes to a **review for urgency** (his word, on
agreeing the plan): it is written down in his words, and Claudia decides within the hour. If it spoils play
now (a crash, a stuck player, something he cannot get past or stand), it is queued at once as `(play fix)`;
otherwise it joins the milestone's ranked list, or the idea list if it is new. If she has not decided in two
hours, it is queued as `(play fix)` (step 5's clock). A correction to a job in hand is just made.

### The first milestone: "Runs well, nothing red"

**What it is about.** The floor. He is waiting to play a fast build. Over forty checks are red, so no one
can tell a new break from an old one. Until both are true, new things land on sand (notes 06, 09).

**Finished when:**

1. The sweep is green: every red mended, retired with a reason, or marked flaky and counted.
2. The speed tour passes its ceilings at every one of its moments.
3. walaby has played the speed build and given a verdict.
4. The "to play" list is five lines or fewer, none older than a week.
5. Steps 1 to 6 of section 5 are built and their checks are in the sweep.
6. No exception without an end; no `[ask]` older than a day.

**It takes these held items.**

- *The eight red-test items* (215, 216, 218, 227, 247 `town_day`, 248, 249, 250), and the other reds the
  sweep lists, grouped by cause. Reason: finish line 1.
- *370* (the lag recorder says "on foot" on a train). Reason: his lag reports are how speed is judged.
- *374* (use the other cores), only if line 2 is still "no" once 373, 380 and 381 have landed. It is costly
  and risky; it should answer a measured need.
- *368* (a release build against the debug copy). Reason: possibly the cheapest speed gain there is. Half
  done; the rest is one command on the PC.
- *On the PC, the things he saw wrong while playing*: 349 (billboards), 347 (skewed junctions; Claudia
  answers the PC's open question herself, it is a development call), 348 (the white motorway and the
  empty country), and the PC verifier's failing `trench` check. Reason: they are faults against what is
  already there.
- *304* (mod data read strictly, loading measured) goes on the bets list: it guards the floor, but
  nothing waits on it.

**Out for now** (to the idea list, each with an answer at the first weekly plan): every new place, shop,
brand, station, landmark and system. That is 252, 283, 286, 288, 233, 234, 326, 327, 329, 351, 299, 301,
308 to 311, 359, 363, 379, the two blocks for slots 3 and 4, the ferry, the night soak, vampires, the
study, and the city's story steps. None is thrown away.

### The second milestone, proposed: one place worth staying in

Every note from the documentaries says the same: the game came together when someone made one stretch
whole, with systems, map and look meeting, and played it (notes 09, 11, 12). So after the floor, **one
small place where everything meets**. Ada's suggestion is **the Circle**: its park and fountain, cars
parked in its bays (286), keepers and tills in its shops (234), who owns what (283), footsteps (233),
walkers dressed for the place and hour. Roughed out first, then detailed.

Which place is a taste call, so it is walaby's (decision 4).

## 7. What to stop doing

- Queuing an idea the night it is said.
- Marking items for slots by hand as the only way a second slot gets work.
- Running six slots a machine, and reading idle ones as waste.
- Leaving a red test in a waiting list, or running it again until it passes.
- Measuring before reading the lessons. Writing "not needed yet" without saying what would make it needed.
- Asking walaby a development question, or any question with no recommendation.
- Writing a time that was not read from the clock.
- One chat that runs for days.
- Waking Claudia by the clock "for a look".
- Counting plain reports as mail that waits on someone.
- Adding a line to the status report that has no owner, no next step and no end.
- Items with seven parts. One item, one outcome, about one session. Not smaller either: over-splitting
  costs more in dispatch than it saves (note 08).
- Treating unspent budget as a failure.

## 8. How we will know it is working

A script writes all of these into `docs/org/score.csv` once a day (step 1). "Before" is 2026-12-09.

| Measure | Before | After one week | After one month |
|---|---|---|---|
| Longest time a slot sat idle with an item it could take | 931 min | under 60 | under 30 |
| Exceptions with no end, or past their end and still on | 1, for 3 days | 0 | 0 |
| Red checks in the sweep | 42 of 374 | under 15, none older than 3 days without an owner | 0, with a counted flaky list |
| `[ask]` lines to Claudia older than a day | 14 | 0 | 0 |
| Unstarted builder items in the two queues | about 45 | 8 or fewer | 8 or fewer |
| Rounds lines settled by fallback because nobody acted | not counted | counted | under 1 in 5 |
| Times Claudia is woken in a day | not counted | 12 or fewer | 8 or fewer |
| The week's budget at the reset | 60% by midweek, switch off | 75 to 95%, never off without an end | the same, four weeks running |
| Pushes refused for a time ahead of the clock | not checked | checked | 0 slip through |
| Questions put to walaby that were not taste, play or publishing | 3 in a day | 0 | 0 |
| **Things walaby noticed before the team did** (Claudia logs each in `docs/org/decisions.md`, honestly) | 7 in a day | 2 or fewer in the week | 1 or fewer a week |
| Ideas older than eight days with no answer | no list | 0 | 0 |
| The milestone's finish list | none | milestone 1: 3 of 6 or better | milestone 1 closed and played; milestone 2 has its spec |
| "To play" lines, and the age of the oldest | 15, two days | 5 or fewer | 5 or fewer, none over a week |

The line in bold is the one that matters. The rest are how to get there.

If after one week the first four rows have not moved, the plan is not working and Claudia says so in the
daily note, with what she will change. She does not wait to be asked.

## 9. Changes to the rules in `CLAUDE.md` (proposals, agreed with the plan)

1. **"The team", slots**: two standing slots a machine; slots 3 and up open only for a batch with an end.
   Replaces "make as many slots as you need".
2. **"One dispatcher"**: the queues hold only the next few items of the current milestone; the rest live
   in `docs/org/milestone.md`; ideas in `docs/org/ideas.md`. "An empty queue is said, not filled" stays,
   but a script says it.
3. **A new short section, "Who decides"**: the decision card of section 3.
4. **"Testing"**: reds come before new work; the three ways out of red.
5. **"The DEVLOG" and "Hard rules"**: no time that was not read from the clock, in any file; the push
   guard checks it.

Every other hard rule stands as it is: privacy, the lanes, the push guard, never forcing a push, stopping
only your own copy of Godot.

## 10. What this plan does not settle

- **The 40-items-a-day figure** comes from one day. The scorecard will give a real one in a week.
- **The PC's watcher** was not read for this plan. Steps 6, 10 and 11 need small matching changes there,
  asked for through `NOW.md`.
- **Whether two slots a machine is too few** in a week with a large batch of independent work. The batch
  rule is the answer for now; the scorecard's idle row will say if it is wrong.
- **walaby's play time** is the one thing no script can add. The plan asks for it only at a milestone's
  end, and keeps the list short so that it is worth his hour.
