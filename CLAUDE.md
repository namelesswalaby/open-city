# Open City: notes for Claude

An open-source, open-world city sandbox in Godot 4.7: "a living low-poly city to drive, fly,
fight and mod" (walaby, 2026-12-09), a PS2-era crime city crossed with a physics toybox. Read these first, in this order:

1. `DEVLOG.md`: the build log. Its **last sections are the source of truth**: "walaby's
   direction", "Questions for walaby", "The bar, and what is missing against it", "Towards
   a release", and "Backlog (in order)". The newest iteration entry sits just above
   "walaby's direction".
2. `CONTRIBUTING.md`: where things are, the rules the code keeps, every test command.
3. `NOW.md`: what each machine has in hand right now ("Claims" below). Read it before
   starting anything.
4. `CLAUDE.local.md`, if it exists: this machine's paths (Godot, Blender, the design doc)
   and the owner's working preferences. It is not in the repository.

## What the game is (settled by the owner)

- A sandbox, not a simulation. Never a recreation of a specific existing game: no names,
  characters, maps, art or music from one. The content is original.
- Fully open source and redistributable. No downloaded asset packs: models are built by
  the Blender scripts in `art/`, sounds are made for it. The game never reads another game's
  files. Studying other games to learn from them is fine (walaby, 2026-12-06: "if I learn
  someone elses song I havnet stolen their song"), but nothing of theirs goes into Open City.
- Interiors are seamless: you walk in through the door, no loading screen, no teleport.
- No missions in the base game (walaby, 2026-12-09: "im not going to do missions. tahts for people to make"):
  it ships systems, places and people that combine; missions are for modders, and the base game gives them the means.
- Easy to mod: the base game is itself a mod (`mods/base/`), content is data files. walaby,
  2026-12-06: "whatever we can do to make it easier for modders we should do".
- **The bar on mechanics:** no lower than the best PS2-era crime sandbox, plus gore, severed
  limbs and ragdoll physics. It is a floor for how well things work, not a brief to copy.
  When judging whether a mechanic is done, compare it with that bar and say plainly in the
  DEVLOG where it falls short.

## Rules the code keeps

- No `class_name`. Scripts find each other with `const X := preload("res://core/x.gd")`.
- The host decides. Guests send requests, predict their own body, car and aircraft, and
  are put right by the host.
- Content is data: a number or colour that describes one car, block or weapon belongs in
  its file in `mods/base/`, not in a script.
- The city is built at run time from `mods/base/maps/city.json`, which is written by
  `python tools/make_map.py`. Most block files are written by `tools/make_*.py` too:
  change the script and run it, do not hand-edit its output.
- **Blocks are becoming real Godot scenes** (the owner's decision, 2026-12-04): a block is
  `mods/base/blocks/<name>.tscn`, assembled in the editor from models built in Blender
  (`art/`), and it wins over a data file of the same name. The police station is the first.
  New blocks are made as scenes; a converted block's data file is deleted and its
  generator skips it. `core/block_scene.gd` and `core/blocks/block.gd` say how.

## Hard rules for working here

- **Commit and push each change as soon as it is tested and in the DEVLOG** (the owner's
  word, 2026-12-05: he and a few others test from the repository, so they need changes
  quickly). One commit per iteration or fix, its message the DEVLOG heading, pushed to
  `origin main`. Before starting work, fetch and fast-forward; "Two machines" below says
  what to do when both have pushed. Never force a push, rewrite what is already pushed, tag
  or make a release, or change who can see the repository: publishing is still his to say.
  Before each push, check that nothing private is in it ("walaby's privacy" below; the
  push guard checks too).
- **Small changes, never a sweeping pass** (walaby, 2026-12-09: "the answer to doing this right is to do
  things small.  no big sweeping passes"; and why: "this is how cities are built, one block at a time,
  different engineers and architects"). One item changes one place or one thing: one section of the map, one
  block, one system. Where a change would touch the whole map or every one of something, do one first, check it
  (and picture it, for a look), then the rest a piece at a time, each its own commit. An item too big for that is
  split by Claudia before it is queued; a session that finds its item is a sweeping pass does the first piece and
  says what is left.
- **Look at what the old games did before solving a cost** (walaby, 2026-12-09: "study those games so we
  don't keep making mistakes that we could have already known about"). Before an item on speed, streaming,
  drawing, traffic or physics, read `docs/lessons/what_we_missed.md` and `streaming.md`: if a row covers it, do
  what the row says; if none does, find what those games did and add a row. Their files are never read.
- **A refused tool is a question, not a puzzle** (Claudia, 2026-12-07, after Windows 136 ran an installer and a
  card query through Python because its tool list allowed neither). When the watcher's tool list or the
  machine refuses something, do not reach it another way (Python's `subprocess`, a script, a different
  program): write what you need under "Back to Claudia" with `[ask]` and the default you take, and go on.
- **Never stop Godot by its program name.** The owner's editor is the same program with
  this project open. Stop only a copy you started yourself, by its process id, and put a
  time limit on every run.
- **Before starting the game, check that no other copy is running** (the owner may be
  playing, from the editor or from a build in `.test/build/`). If one is, edit and
  parse-check only, and log the tests as owed. A copy started `--headless` with a
  `--path` that is not your folder is a teammate's test (the second slot, "The team"),
  not his game: run your own beside it.
- Do not edit `core/` or `mods/` of a folder while a test run is in flight in it.
- Run the load check on its own after every script change, before anything long:
  `godot --headless --path . -- --host --dump=8` must print 389 `DUMP` lines (390 until item 373 brought the traffic nearer: the roads within 90 m of the spawn have room for 15 cars, not the rule's 16; 389 until item 303 stood a guard at the police station's yard; 352 until Iteration 242 doubled the people on foot; 382 until the bus came, item 175; 383 until item 246 raised the Traffic rule to 16) and no
  `ERROR` or `Parse Error`, and exit with code 0 (a crash while quitting prints nothing
  wrong before it, and puts a crash window on the owner's screen).
- Files changed while the editor is open make it ask to reload. That is expected.
- Treat the owner's name, mail address and folders as private: never in a request to an
  outside service, never in a file that will be published ("walaby's privacy" below).

## walaby's privacy (his word, 2026-12-06: "lets create some rules going forward to protect me please")

The repository is public: every file, every commit message and every commit's author is published
the moment it is pushed, and a push cannot be taken back (a rewrite leaves copies with GitHub and in
every clone). So:

- **What never goes in**: his real name, his mail address, his user names (on either machine), the
  machines' names, any folder of a machine (`/Users/...`, `C:\Users\...`, `/Volumes/...`, `/home/...`).
  Write paths from the project's root (`.test/oc12/`, `tools/x.py`), and say "the scratchpad" or
  `$TMPDIR` for a temporary one. He is "walaby", the publisher "namelesswalaby", and nothing else.
- **Every commit** is made as `namelesswalaby` with GitHub's no-reply address, set per clone
  (`git config --local user.email`); a commit made any other way is refused at the push.
- **Pictures**: one committed shows the game alone, never a desktop, a window's title bar, a file
  browser, a terminal or a notification. **Sound**: never a voice built into macOS or Windows
  (CLAUDE.local.md has why), never a recording of a real person who has not agreed.
- **Reports and notes** written into `NOW.md` or the DEVLOG follow the same rule; the watchers scrub
  folders from the reports they post (`tools/watch_role.py`, `scrub`), and tell every session these
  rules (`PRIVACY_RULE` in `tools/watch.sh`).
- **The push guard**: `tools/hooks/pre-push` runs `tools/privacy.py` on every push and refuses one
  that holds any of the above, saying what kind and where, never the text. Each clone turns it on once:
  `git config core.hooksPath tools/hooks`. Its private words (his name, user and machine names) live
  in `.git/info/private_words` on each machine, never in the repository. **Never push with
  `--no-verify`**: only walaby may override the guard, by hand. A refused push is mended in the
  unpushed commit (edit, amend or a new commit, rebase your own unpushed work) and pushed again.
- **Found one already pushed?** Say so to walaby at once (Claudia; the PC under "Back to Claudia"
  with `[ask!]`), take it out of the files with a new commit, and do not rewrite history: that is his
  to decide. `tools/manage.py` lists any it finds under "Needs walaby" in `STATUS.md`.
- **On the radio** the rules under "One radio station" hold as well.

## Two machines (walaby's word, 2026-12-05)

He works on both machines through the day, so both write, each in its own lane:

- **The Mac: systems, implementation and testing.** Game logic in `core/`, data and rules
  in `mods/base/`, the tests and tools in `tools/`, the build loop. Its DEVLOG entries are
  headed `## Iteration N (...)`.
- **The Windows PC: how the game looks**, because the big graphics card is there. Models
  and `art/`, shaders, materials, lighting, particles and other effects, and the pictures
  a look is judged by. Also what only Windows can make: the Windows build. (The radio
  moved to the Mac on 2026-12-06: "One radio station" below.) Its DEVLOG entries are headed
  `## Windows N (...)`, so the two machines' numbers never meet.
- **The Discord's changelog is the Mac mini's; nothing on the mini answers the public** (walaby, 2026-12-07
  15:10: "yes the mini"; 22:45: "the mini also runs my personal assistant with lots of my personal info so
  this is a bad idea"). The mini posts each pushed build's headline through a webhook (a script, item
  254): it sends only, reads nothing from Discord, and its webhook address lives outside the repository.
  No bot that reads strangers' messages runs on the mini, in any account: an answering bot waits for a
  machine of its own, which is walaby's to choose.
- **How players get the game is the Windows PC's, and only its** (walaby's word,
  2026-12-05, evening, after both machines had spent the afternoon on launchers): the
  player's copy and its zip (`tools/pack.ps1`), the game's own updater
  (`core/updater.gd`, its test and `tools/updater_server.py`), `launcher.json`, and
  everything in `launcher/`. The Mac changes none of these unless he asks it to.
  - **What is handed out is the zip, and the game updates itself from there.** The
    `.bat` and `.exe` launchers stay in the repository but are not what friends are
    sent, until he says to take them out: antivirus programs flag them.
  - **No Mac launcher work for now**: nobody is testing on a Mac.
    `launcher/OpenCity.command` stays as it is.
- **The map is the Windows PC's** (walaby's word, 2026-12-05, night: "lets get the map
  work here"): where the roads, rivers, districts and towns are, the blocks and how they
  look, `tools/make_map.py` and the other `tools/make_*.py` that write map and block
  files. The systems that read the map (traffic, people, police, navigation) stay the
  Mac's; when the map needs one of them changed, it is asked for in `NOW.md`.
  - **The map is changed one section at a time** (walaby, 2026-12-09, after the ring remade overnight left
    station stairs in the roads: "listen can we find a better way to do the map thats not you making massive changes overnight that dont take properly, id rather you focus more specifically on smaller sections"). A section is a district of the city or one town or one stretch of
    country, listed in `tools/map_sections.json`. One map item works in one section only, touches nothing
    outside it, and is done when that section passes the map checks run over it (roads, junctions, kerbs,
    stations, buildings, doorways) and its pictures are posted; only then the next section. A change to the
    whole map at once (a new ring, a new road net) is Ada's design first, then built section by section.
    The map's **checking tools** (`tools/map_sections.json`, `tools/check_section.py`) are the Mac's (walaby,
    2026-12-09: "Yes, do both", to the checks on the Mac and the PC's second slot on map sections); what is
    in a section, and its look, stay the PC's. The PC runs two slots on two sections that do not meet.
- **Development is off the PC for now** (walaby, 2026-12-10 07:41: "move development off the pc for now unless you need the gpu for something"). The Mac takes the PC's queue; a job that needs the PC's graphics card (judging a look in Direct3D 12, the Windows build) waits for it and says so. Its two slots are held in `NOW.md` until he says the PC is back.
- **Stay in your lane's files.** When a change needs a file from the other lane, keep it
  small, say so in the DEVLOG entry, and push it at once.
- **Before each commit, fetch.** If the other machine has pushed, `git pull --rebase`.
  When the only clash is that both added to `DEVLOG.md` (two entries at the same place,
  two backlog lines), keep both, in the order of their times, and carry on: that is
  expected, not a reason to stop. Stop and ask walaby only when the same code or data has
  been changed in two different ways.
- **A look is judged on the Windows PC.** It draws with Direct3D 12 and the Mac with
  Metal, so pictures differ; the Mac's tests of a graphics change say that it runs, not
  that it looks right.
- Every commit carries the name `namelesswalaby` and GitHub's no-reply address, set for
  this folder only on each machine (`git config --local user.email`).

## One builder, one list (walaby's word, 2026-12-10 11:44)

"im starting to wonder if ive made this too complicated. initially I was just talking to one fable model about all of this. I feel like all these scripts and heads are complicating things and making us re do work a lot." Asked whether to go back to one builder working one plain list: "yes". So, until he says otherwise, and
**where the sections below differ from this one, this one wins**:

- **One list**: `NOW.md`, "Queue for the Mac", in order, kept by Claudia by hand. Short: what is next, not everything
  that could be done. walaby talks to Claudia; she writes the list or does the job herself.
- **One builder**: the Mac's first watcher slot (Bea) takes the top of that list, as before (it claims and releases the
  item itself). No second slot, no batches.
- **Frozen, not removed** (each comes back on his word, one at a time): slots 2 and up; items for Ada, Vera, Dot and
  Sam; the manager's queuing (`tools/roles.json`, `"manager_queues": false`: it still writes `STATUS.md`, which the
  budget gate reads, and queues nothing: no check of a landed build, no red, no milestone line, no radio look); the
  ranked list in `docs/org/milestone.md` as a feed; the plan's remaining steps (`docs/org/plan.md`, 12 and 14). No new
  management script is written while this holds.
- **Kept**: the sweep on the mini (Claudia reads it and puts a red on the list herself), the privacy guard, the commit
  rules, the lanes, the budget gate.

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

## Testing

The commands are in `CONTRIBUTING.md` ("Checking a change"). What to hold to:

- **Reds come before new work** (walaby, 2026-12-09, agreeing `docs/org/plan.md`). A red check's item never sits below a
  new-work item, nor in "Waiting". It has three ways out: mended; retired, with a DEVLOG line saying why;
  or marked flaky, run nightly and counted. Never rerun until green.
- **The core set is the gate** (walaby's project review, 2026-12-10). The checks marked `"core": true` in
  `tools/sweep.json` guard what a player does (`python3 tools/sweep.py show --core`). A red in it is a job, and the
  rule above holds for it; a red outside it is reported and waits.
- Every new system gets checks: in `_autotest()` / `_checks()` in `core/main.gd` (the
  host's half of `tools/test.ps1`) or a tool of its own in `tools/` that ends with a
  `NAME: PASS` or `FAIL` line.
- **Make the testing better as the work goes on, not only bigger** (the owner asked for
  this on 2026-12-04):
  - when a run fails, find out why before running it again; a rerun that passes explains
    nothing;
  - a timing check that fails on a slow machine is still a finding: read the `STALL` and
    `LINK` lines, and say whether the machine or the game was slow;
  - before trusting a new check, show that it can fail (break the thing it guards once);
  - if an old check has to change for new content, say so in the DEVLOG, and say whether
    it got stricter or looser;
  - test what a guest sees, not only the host;
  - do not let "not verified" lists grow quietly: rerun what a change could have touched.
  - **the sweep reruns the rest** (`tools/sweep.sh`, Iteration 176; walaby, 2026-12-06 15:10: "get the hardware doing
    the majority of the work"): every headless check runs by script on each build pushed, and a check
    that goes red is queued. So a session runs the load check and the checks for what it changed, shows
    its new check can fail, and leaves the whole list to the sweep; it does not spend its time rerunning
    every tool. A build of tools and documents only gets no `[vera]` check (`tools/manage.py`); a build
    of the game does.
- Report faithfully. A DEVLOG entry lists what changed, what was verified (with numbers),
  what was **not** verified, and the updated backlog.

## The DEVLOG

- New entries go just above the line `## walaby's direction (2026-12-02, before bed, and while watching)`.
- The heading carries the date **and the time, read from the clock** when the entry is
  written (`## Iteration N (YYYY-MM-DD HH:MM): title`). Never a made-up time, in any file
  (`NOW.md`, the DEVLOG, `docs/`, notes) (walaby, 2026-12-09, agreeing `docs/org/plan.md`): no clock read, no time; write "afternoon".
  The push guard refuses a heading later than its commit (`tools/heading_time.py`).
- The game's version (`config/version` in `project.godot`, shown on the screen) is `0.N`
  for iteration N: set it with the entry. `-- --host --ui` fails if it falls behind.
- When the owner says something that steers the project, quote it under "walaby's
  direction" with the date. When something needs his decision, put it under "Questions
  for walaby" with the default that will be taken if he says nothing.
- Who wrote an entry is said under its heading, as the first line: `*Written by Claudia,
  on the Mac.*` for the Mac's (from Iteration 111) and `*Written by Claude, on the PC.*`
  for the PC's, from the first PC entry after the change (walaby, 2026-12-06: "the devlog
  write entries from the Mac as Claudia and from the pc as Claude"). Earlier entries keep
  their signature. The Mac's headings stay `Iteration N`, the PC's `Windows N`, and the
  four parts of an entry stay the same on both.

## One radio station (walaby's word, 2026-12-06, 12:21)

Until 2026-12-06 the game had two hosts on two stations, each answering the other's newest
round. walaby: "are we maybe spending too much time on radio do you think? maybe the constant
replying is a bad idea. maybe a collaborative effort on one radio station is better where dev
stories are told between music"; asked, "Yes, merge it". So:

- **One station: Claude Radio** (103.5, the game's own music). Between its songs, short **dev
  stories**, told by both hosts together, Claudia and Claude, in one script written in one go
  from the DEVLOG. Nobody answers anybody: each reply was a session of its own, and it held up
  the PC's map. Claudia's talk station (107.3) is taken off the dial.
- **Made on the Mac, start to finish**: both voices are Piper's (`tools/radio_talk/claudia.json`,
  `claude.json`), which runs there, so the PC is never interrupted by the radio (his word,
  2026-12-05). The stories and the station's list are the Mac's; the music stays where it is,
  and a new song from the PC is asked for in `NOW.md`.
- **When: once a day, and only if there is something worth telling** (walaby, 2026-12-06,
  12:24: "every 24 hours the devlog is evaluated for new stories. only generate new radio if
  theres something interesting or funny to be said"). Every 24 hours `tools/manage.py` queues
  one look at the DEVLOG since the last look. That session writes a story only if something
  in it is interesting or funny; otherwise it posts "no story today" and why, in one line.
  No quota: a day with no story is a good day. Nothing on the radio, story or song, is made
  just to fill air.
- A story is short (one to two minutes), written for the ear, every fact checked against the
  DEVLOG; commentary, not a reading; walaby is "walaby". Once spoken and committed it is never
  rewritten: a mistake is put right in a later story, on air. `tools/radio_talk/README.md` says
  how the files work.
- **walaby's privacy on air** (his word, 2026-12-06: "respectful of my privacy without
  being dishonest about who I am"). He is a real person, the one who owns and steers
  the game, never made into a character, and nothing about him is invented. The radio
  uses only what is already public in the DEVLOG: his handle, his part in the game, and
  his words from "walaby's direction". It never says his name, where he lives, what he
  does for a living, anything about his machines or folders, or the names of the people
  who test with him.
