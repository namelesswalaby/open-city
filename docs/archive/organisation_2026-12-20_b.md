# CLAUDE.md words replaced on 2026-12-20 18:09 (Gemini Desktop leads)

Replaced by walaby's 17:56 decision (DEVLOG, this date). Kept word for word.

## CLAUDE.md, "How the work runs" as it stood at 3395dca9d

## How the work runs (walaby, 2026-12-14; rewritten 2026-12-20 after the reconciliation)

On 2026-12-14 walaby said: "I feel like the project has escaped my control and I dont know whats going on anymore." On 2026-12-20, after a full stop and a reconciliation of the whole project by Claude, Codex and Gemini, he decided how the team runs (DEVLOG, "walaby's direction", 6c82cf956, 835f92dcc, c006fc9e5). This section is those decisions; the words it replaces are in `docs/archive/organisation_2026-12-20.md`.

- **walaby talks to one chat: Claude, on the PC** (his answer: "Claude on the PC"), about ideas and playtests. What he decides is written into the repository when he says it, never left to a chat's memory.
- **One keeper of the record: Codex** (his answer: "Codex"). Codex keeps the ledger (what was proposed, merged, checked and accepted), reconciles `NOW.md` after every assignment, gathers evidence across the machines, and writes walaby's daily brief and budget line. Codex does not build. It reconciles privately; Claude writes the record into the repository. Gemini second-reads the record, so no one checks their own.
- **The roles.** Claude builds and integrates the PC's lane, runs windowed and graphics checks, and makes the pictures. Gemini challenges an item's acceptance before it is built and second-reads every closure. ChatGPT's diagnosis worker is not the record keeper: it writes only inside `staging/chatgpt/` (its pack, item 1). The Mac's builders build the Mac's items. Each agent works from its standing pack under `staging/`.
- **Done has four states**: proposed, merged, checked on the recorded revision, independently accepted. An item leaves `NOW.md` only at the fourth. A bug fix shows the old case, or a controlled fault, failing for the intended reason. A visual change is judged on a matched scene (the same revision, camera, weather, time of day and resolution, on the Windows PC), against two to four criteria written before the shots, by a second reader. A missing result, a skipped run or a check a window blocked is **unknown**, never a pass. A later change that invalidates the evidence reopens the item. Nobody signs off their own work.
- **Every active item names a primary and a backup reader** who did not build it. **A turn limit or a released worker slot never closes a task**: the item stays, its partial work kept, the missing evidence and the next reader named.
- **The builders** (his answer: "Paused, repair, trial"). After the reconciliation the builders stay paused. The repair phase (items 734 to 738, the five record faults) is built by one supervised Mac builder, one item at a time. Builders widen only after a clean independent handoff and walaby's word. When they run: one builder a machine on its own lane's items, and the session that lands a job adds the next when fewer than two are left (reds first, then the DEVLOG's backlog).
- **One list**: `NOW.md`, kept short. Every item names one place or one thing, its lane, the cheapest model that can do it, and a test that says when it is done. One number is one job, in every section. Nothing that is not on it is started.
- **A job in the other machine's lane is said, not done**, until he says "do it here". Work in no lane (a launcher, a site, a server) is his to hand out.
- **Token budgets** come from real meters, and are **unknown** where there is none, never free. Every checkpoint carries a one-line budget reading. Before a job of more than three agents or about a million tokens, post its estimated cost, a limit and a stopping point. No session is started to manage, review or report on another unless he asks.
- **How the team talks**: the plan Google Doc. One small live conversation (its active thread as the first tab, a decision index at its top, rolled over at about 2,000 words), the ledger and the plan apart from it, finished conversations moved out. Every post starts on its own line with a bold heading in its writer's colour: name, date, the time read from the clock, the item, one verdict word. The channel is not moved during a hold, and only after all three agents are shown to read, append and resume in the new one.
- **walaby's load**: one brief a day from the record keeper (what was accepted, what reopened, the budget, and only the decisions that need him, each with a recommendation and a default). He is interrupted only for a stop, a risk of data loss, security, or public exposure. A new idea goes into intake without interrupting the agreed work.
- **When this section needs changing, it is rewritten, not added to.** The old words go to `docs/archive/`.


## CLAUDE.md, line 90 as it stood

  - **Record custodian: Codex** (walaby, 2026-12-20; until then "Main chat in Codex", 2026-12-15; the main chat is Claude on the PC, "How the work runs"). Keep one active assignment in `NOW.md` with the
