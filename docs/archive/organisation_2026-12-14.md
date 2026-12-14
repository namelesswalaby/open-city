# The organisation sections of `CLAUDE.md` as they stood until 2026-12-14

Taken out when walaby asked for the rules to be shrunk (2026-12-14: "Yes, do both"). Word for word; what still binds is in `CLAUDE.md`, "How the work runs". The sections before these are in `organisation_2026-12-10.md`.

## From "Two machines"

- **The PC is back** (walaby, 2026-12-14 08:02, asked whether the PC is back so the lead can queue work for it: "Yes, PC is back"): it builds what the lead queues for it, one job at a time. What follows is how it stood from 2026-12-10 until then. **Development was off the PC** (walaby, 2026-12-10 07:41: "move development off the pc for now unless you need the gpu for something"). The Mac takes the PC's queue; a job that needs the PC's graphics card (judging a look in Direct3D 12, the Windows build) waits for it and says so. Its two slots are held in `NOW.md` until he says the PC is back.

## The builder keeps the list full (walaby's word, 2026-12-14)

"I just want there to be a workflow that is independent of me assigning tasks with a manager/project lead that I can speak to about new ideas and playtesting." Codex (ChatGPT) kept the list from 07:56 to 11:09 that day; a chat that is asleep when a job lands left the builder idle for 103 minutes, and walaby ended it ("yeah go ahead", to this section, 11:09). Where this section differs from "One builder, one list" and "Who a session is", this one wins.

- **No lead that has to be woken.** The session that lands a job is awake: before it ends, if fewer than two items are left in the queue, it adds the next one itself. Red checks from the newest sweep first (the core set before the rest), then the DEVLOG's "Backlog (in order)". Every item names one place or one thing, its lane, and a test that says when it is done. No bridge between chats, no timers.
- **walaby talks to Claude, the chat on the PC**, about new ideas and playtests. Claude writes them into `NOW.md` as items and builds the PC's. What he decides is written into the repository when he says it, never left to a chat's memory.
- **Other models (ChatGPT, Gemini) review when walaby asks.** They do not write to `NOW.md` or to these rules.
- **Nobody signs off their own work.** A job is done when its check passes, its DEVLOG entry is written and it is pushed. The sweep judges each pushed build.
- **One builder a machine**, each on its own lane's items. More come back on walaby's word.
- **Tokens go on the game** (walaby, 2026-12-14: "we need to manage our token limits better, thats what the problem is"). An item carries the cheapest model that can do it. No session is started to manage, review or report on another unless walaby asks for it.
- "Who decides" is unchanged. Taste, play verdicts, publishing, money, privacy and these rules stay his.

## One builder, one list (walaby's word, 2026-12-10 11:44)

"im starting to wonder if ive made this too complicated. initially I was just talking to one fable model about all of this. I feel like all these scripts and heads are complicating things and making us re do work a lot." Asked whether to go back to one builder working one plain list: "yes". So, until he says otherwise, and
**subject to “The builder keeps the list full” above**, these rules govern the older sections below.

- **One list**: `NOW.md`, "Queue for the Mac", in order, kept short. The session that lands a job adds the next one.
- **One builder**: the Mac's first watcher slot (Bea) takes the top of that list, as before (it claims and releases the
  item itself). No second slot, no batches.
- **Frozen, not removed** (each comes back on his word, one at a time): slots 2 and up; items for Ada, Vera, Dot and
  Sam; the manager's queuing (`tools/roles.json`, `"manager_queues": false`: it still writes `STATUS.md`, which the
  budget gate reads, and queues nothing: no check of a landed build, no red, no milestone line, no radio look); the
  ranked list in `docs/org/milestone.md` as a feed; the plan's remaining steps (`docs/org/plan.md`, 12 and 14). No new
  management script is written while this holds.
- **Kept**: the sweep on the mini (its red checks are queued first), the privacy guard, the commit
  rules, the lanes, the budget gate.

## Who a session is, and whose a job is (the rest is in the archive)

Until 2026-12-10 two sections stood here, "One dispatcher: walaby talks to Claudia" (with "The team") and "Claims: one
job, one machine": two queues, the two machines' mail, the roles and the slots. That organisation is frozen ("One
builder, one list" above). Their full text, unchanged, is in `docs/archive/organisation_2026-12-10.md`; a part comes
back here on walaby's word. What still binds a session today:

- **walaby talks to Claude, the chat on the PC.** Builders take the next listed job.
- **A job in the other machine's lane is said, not done**: say so to Claudia (she says it to walaby), and do not do it
  until told "do it here". The same when it is not clear whose it is.
- **Work that is in no lane is his to hand out.** A new kind of thing (a launcher, a site, a server) is not started
  until he has said which machine owns it; then it is written into the lanes above.
- **Every chat on a machine is that machine**: the same lane, the same `NOW.md`. Whoever starts one tells it so.

