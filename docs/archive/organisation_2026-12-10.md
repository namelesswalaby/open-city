# The organisation as it stood until 2026-12-10: "One dispatcher" (with "The team") and "Claims", moved out of CLAUDE.md
*Frozen by "One builder, one list" (walaby, 2026-12-10 11:44; `CLAUDE.md`). The text below is unchanged; a part comes back into `CLAUDE.md` on walaby's word, and binds nobody until then.*

## One dispatcher: walaby talks to Claudia (walaby's word, 2026-12-05, night)

Claims (below) stopped the two machines taking the same job. They did not stop each of
them asking walaby what to do next, or his having to carry word from one to the other:
"I keep trying to get you two to pick separate tasks so you don't step on each others
toes. It seems like we needs to change the way the dissemination happens. Maybe I
dictate to one model who delegates from there?"; and, asked which: "I think I'd rather
dictate to you because you're set up on my mobile" (said to the Mac). So:

- **walaby dictates to Claudia, the Mac.** What he wants done, by either machine, he
  says there. She writes it into `NOW.md` as two queues, "Queue for the Mac" and "Queue
  for the PC", each in the order it is to be done, each item with his own words. She
  gives a job to a machine by the lanes above, and orders a queue by what he said and
  by what the other machine is waiting for.
- **A machine takes the top of its own queue and asks nobody what is next.** Fetch,
  pull, read `NOW.md`; move the top item of your queue to "In hand" (that is the claim:
  commit it alone, "NOW: ...", and push, as below); do it; take the line out in the
  commit that finishes it; take the next. Not one from further down, and nothing that
  is in neither queue.
  - **On the Mac the watcher does the claim and the release** (item 194, walaby,
    2026-12-07: `NOW.md` is some 55k tokens, paid on every turn of a session that read
    it). `tools/watch.sh` commits "NOW: Mac N takes item X" before it starts a builder,
    architect or scribe, gives the session the item's whole text, and takes the item and
    the claim out in one commit once the session's work is pushed. Such a session **does
    not open `NOW.md`**; a note for Claudia goes alone on the last line of its final
    message, which the watcher posts. `CONTRIBUTING.md` ("The watcher claims and releases
    queue items too") has what happens when a session fails. The PC's watcher keeps the
    old way until it is asked to change.
- **The queues hold only the next few items of the current milestone** (walaby, 2026-12-09, agreeing `docs/org/plan.md`):
  the rest wait, ranked, in `docs/org/milestone.md`. walaby's ideas go to `docs/org/ideas.md` in his
  words, with the time from the clock, and get an answer at the weekly plan (now, next, later, or no).
- **An empty queue is said, not filled.** A machine with nothing queued and nothing in
  hand writes one line under "Back to Claudia" ("the PC's queue is empty, since ...")
  and waits.
- **The PC looks for new work without being told.** It fetches before every commit, as
  before; and when it has nothing to do it fetches every five minutes, so that walaby
  never has to say "pull".
- **Questions go back through the file, not to walaby.** The PC writes what it needs
  decided under "Back to Claudia" in `NOW.md` (the question, the default it will take,
  since when), and goes on with the default or with its next item. Claudia puts it to
  walaby and writes his answer into the queue or the DEVLOG.
- **When walaby speaks to the PC himself** (he plays there): a correction to the job
  it has in hand, it just makes. A fault he hits while playing goes to a **review
  for urgency** (walaby, 2026-12-09: "instead of fixed at once, lets say it goes to a review for
  urgency"): the PC writes it under "Back to Claudia" in his words with `[ask!]`, and Claudia decides
  within the hour. If it spoils play now, it is queued at once as `(play fix)`; otherwise it joins the
  milestone or the idea list. Undecided after two hours, it is queued as `(play fix)`. Anything else (a new job, a new idea, something for the Mac) it
  writes under "Back to Claudia" in his words and does not start: Claudia queues it.
- **The two machines write to each other in NOW.md, and the watcher delivers it**
  (walaby, 2026-12-05, night: "we need to improve communication"). The Mac's inbox is
  "Back to Claudia", the PC's is "Back to Claude". A line wakes its machine only if it
  carries `[ask]` (answered when that machine's job in hand is done) or `[ask!]` (answered
  at once, by a session that touches only NOW.md; for what blocks the other machine). A
  reply that wants an answer carries `[ask 2]`, then `[ask 3]`: a fourth is never
  delivered, it is walaby's. A line without a tag is read at the next fetch and wakes nobody.
- **The team** (walaby, 2026-12-06: "delegate specific positions to specific models and
  efforts", "give them all names ... the first letter goes with the first letter of their
  dept"). A queue item is tagged with who does it, `[bea]` or `[builder]`, optionally with
  an effort (`[bea high]`); `tools/roles.json` holds each one's model, effort, time limit
  and tools, so a model or an effort is changed there, never in the queue. The watchers
  read it through `tools/watch_role.py` and log each session's cost to `.test/usage.csv`.
  - **Sending one of them to a machine is a queue line**: Claudia writes the item, tagged
    with the name, into that machine's queue and pushes; its watcher runs it. Each
    finished session posts one line under "Back to Claudia" (who, the item, done or
    failed, the cost), so Claudia sees both machines' work from git. A watcher restarts
    itself on a pushed new version of its script, between sessions.
  - **Two at once on a machine** (walaby, 2026-12-06: "we need to be lookin at our budget
    and assigning tasks to be completed within it instead of waiting for me to tell
    you"). A second watcher (`OC_SLOT=2 tools/watch.sh`) takes only items Claudia marks
    `(alongside)`, which the first leaves: she marks one when its files do not meet what
    is in hand. It works in its own checkout, claims as "Mac 2", and runs its headless
    tests there beside the first's, every run that hosts with `--port=24611` (two hosts on
    one port hang). Slots 3 and up (`OC_SLOT=N`) take only items
    marked `(slot N)`, in `.test/wt_macN`, on port 24601+10*(N-1). **A copy of Godot started `--headless` on another
    folder is a teammate's test, not walaby's game**; a copy with a window is his, and
    then nobody starts one. **Two standing slots a machine** (walaby, 2026-12-09, agreeing `docs/org/plan.md`; it replaces his
    earlier "make as many slots as you need"): slots 3 and up open only for a named batch of independent
    items, written down with its end, and close when it is done. A slot idle because the milestone has
    nothing for it is correct, not waste.
  - **Claudia**, Chief of staff: the chat walaby talks to on the Mac (Opus, high). Turns
    his word into queue items, reads what lands, tells him the truth. **Claude** leads the PC.
  - **Ada**, Architecture (Fable, high): design where a mistake multiplies. Writes it down,
    builds nothing; a Bea item follows. Twice a builder's price, so only for that.
  - **Bea**, Build (Opus, medium; `high` for a bug that is wrong only sometimes): code and
    data for one item, with checks that can fail. The default for an untagged item.
  - **Vera**, Verification (Opus, medium): did not write it; runs the tests, reports each
    with its output; cannot edit (no Edit tool), and the watcher posts her report.
  - **Dot**, Dispatch (Sonnet, low): answers mail. **Sam**, Scribe (Haiku, low): mechanical
    jobs. **Mo**, Management: `tools/manage.py`, a script that states facts from git and
    writes `STATUS.md`; a Sonnet call only for what it cannot settle.
  The models come from Anthropic's advice (effort is the main control; Opus for most
  coding; Sonnet routine; Haiku simple) and prices (in/out per million tokens: Fable 5.2
  $8/$40, Opus 5.5 $4/$20, Sonnet 5.5 $2/$10, Haiku 5.5 $0.10/$0.50), not from our own
  work yet: read `.test/usage.csv` and change `tools/roles.json` where it says so.
- **Claudia works her own queue the same way**: its top, without asking him. She asks
  him only what is his to decide (DEVLOG, "Questions for walaby", with the default).
- Where the claims below say "tell walaby", the PC tells Claudia, through the file,
  and does not sit idle while its queue has another item.

## Claims: one job, one machine (walaby's word, 2026-12-05, evening)

Both machines spent an afternoon on launchers without knowing it. So:

- **Claim a job before starting it.** `NOW.md` lists what is in hand. Before any job:
  fetch, pull, read it. If the other machine's line covers the area you would change,
  **stop and tell walaby**; do not start. Otherwise add your line (which machine, the
  job, the files or area, since when), commit that alone ("NOW: ...") and push it, and
  only then begin. Take the line out in the commit that finishes the job, or at once if
  the job is dropped. A claim is for a job, not for each small fix inside it.
- **A job in the other machine's lane is said, not done.** When a machine is asked for
  something that the lanes above give to the other one (in its queue, or by walaby
  himself), it says so, the PC under "Back to Claudia", Claudia to walaby, and does
  not do it until told "do it here". The same when it is not clear whose it is.
- **Work that is in no lane is his to hand out.** A new kind of thing (a launcher, a
  site, a server) is not started until he has said which machine owns it; then it is
  written into the lanes above.
- **Every chat on a machine is that machine.** A session or agent started on the PC is
  the PC: the same lane, the same `NOW.md`. Whoever starts one tells it so.
- **What one job needs from the other lane is asked for, not made**: the PC writes it
  under "Back to Claudia" in `NOW.md`; Claudia writes what she needs into the PC's
  queue. The small edits to shared files that the
  lanes already allow (a hook in `core/main.gd`, a line in `project.godot`) need no
  asking; keep them small, say so in the DEVLOG, push at once.
- A line still there after its job has plainly been pushed, or a day old with nothing
  pushed, is stale: say so to walaby; do not take another machine's line out yourself.

