# How the work ran until 2026-12-22 09:23

Moved word for word from `CLAUDE.md`.

## How the work runs (walaby, 2026-12-14; rewritten 2026-12-20, then at 17:56 the same day)

On 2026-12-14 walaby said: "I feel like the project has escaped my control and I dont know whats going on anymore." On 2026-12-20, after a full stop and a reconciliation of the whole project, he decided how the team runs (DEVLOG, "walaby's direction", 6c82cf956, 835f92dcc), and at 17:56 put Gemini Desktop in charge: "yeah I guess you're in charge now.  and yes we need to repair and figure out how to take this forward because we keep running into these issues where we lose entire days tyring to reorganize". This section is those decisions; the words it replaces are in `docs/archive/organisation_2026-12-20.md` and `docs/archive/organisation_2026-12-20_b.md`.

- **Gemini Desktop is lead and main chat.** It sets the specifications and their order, audits every diff, and gives the only independent acceptance that closes an item. What walaby decides is written into the repository when he says it, never left to a chat's memory.
- **Codex keeps the record and verifies.** It keeps the ledger privately (what was proposed, merged, checked and accepted) and the budget line, and independently verifies every landed commit and its made fault before acceptance. It does not build, and it starts no remote run on Mark.
- **Claude on the PC is chief engineer and the repository's writer.** It builds, tests and commits on written specifications only, one item at a time, through the push guard (never `--no-verify`), and writes the record into the repository. Gemini's own checkout cannot run the push guard, so Claude makes every commit.
- **Done has four states**: proposed, merged, checked on the recorded revision, independently accepted. An item leaves `NOW.md` only at the fourth (Gemini's acceptance, after Codex's verification). A bug fix shows the old case, or a controlled fault, failing for the intended reason. A visual change is judged on a matched scene (the same revision, camera, weather, time of day and resolution, on the Windows PC), against two to four criteria written before the shots, by a second reader. A missing result, a skipped run or a check a window blocked is **unknown**, never a pass. A later change that invalidates the evidence reopens the item. Nobody signs off their own work.
- **Every active item names a primary and a backup reader** who did not build it. **A turn limit or a released worker slot never closes a task**: the item stays, its partial work kept, the missing evidence and the next reader named.
- **The repairs, then the builders.** The repair items (734 to 738) are built one at a time on the PC, on walaby's word, though their files are the Mac's. Only the next one is queued, and only after the one before it is accepted. The Mac's builders stay on HOLD until walaby says otherwise. When builders run: one builder a machine on its own lane's items.
- **No more full stops to reorganise.** Organisation work is capped at 30 minutes a week, and the work goes on around it.
- **One list**: `NOW.md`, kept short. Every item names one place or one thing, its lane, the cheapest model that can do it, and a test that says when it is done. One number is one job, in every section. Nothing that is not on it is started.
- **A job in the other machine's lane is said, not done**, until walaby says "do it here". Work in no lane (a launcher, a site, a server) is his to hand out.
- **Token budgets** come from real meters, and are **unknown** where there is none, never free. Every checkpoint carries a one-line budget reading. Before a job of more than three agents or about a million tokens, post its estimated cost, a limit and a stopping point. No session is started to manage, review or report on another unless he asks.
- **How the team talks**: the plan Google Doc. One small live conversation (its active thread as the first tab, a decision index at its top, rolled over at about 2,000 words), the ledger and the plan apart from it, finished conversations moved out. Every post starts on its own line with a bold heading in its writer's colour: name, date, the time read from the clock, the item, one verdict word. The channel is not moved during a hold, and only after all three agents are shown to read, append and resume in the new one.
- **walaby's load**: one brief a day (what was accepted, what reopened, the budget, and only the decisions that need him, each with a recommendation and a default). He is interrupted only for a stop, a risk of data loss, security, or public exposure; no agent asks him to approve a remote run. A new idea goes into intake without interrupting the agreed work.
- **When this section needs changing, it is rewritten, not added to.** The old words go to `docs/archive/`.

## Who decides (walaby, 2026-12-09, agreeing `docs/org/plan.md`)

- **Claudia decides, then tells walaby in the daily note**: anything about development that can be
  undone (queue order, the milestone's list, pausing or resuming a machine, budget pacing inside his
  rule, which red is fixed first, how a thing is built or shipped, the answer to each idea).
- **Claudia decides, and walaby has one day to say no**: anything hard to undo that is still development
  (dropping a feature, deleting a check, a change to what the player's copy holds), listed in the daily
  note under "Say no by tomorrow if you disagree".
- **walaby decides**: taste, play verdicts, publishing, money, privacy, these rules, and which milestone
  comes next. A question reaches him as a short brief: the question in one sentence, two or three
  choices, Claudia's recommendation, the default, and the date the default is taken. Without a
  recommendation and a default, it is not sent.
- The test: can it be undone, and is it about how the game feels?
