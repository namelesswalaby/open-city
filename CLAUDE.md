# Open City: notes for Claude

An open-source, open-world city sandbox in Godot 4.7: "a living low-poly city to drive, fly,
fight and mod" (walaby, 2026-12-09), a PS2-era crime city crossed with a physics toybox. Read these first, in this order:

1. `DEVLOG.md`: the build log. Its **last sections are the source of truth**: "walaby's
   direction", "Questions for walaby", "The bar, and what is missing against it", "Towards
   a release", and "Backlog (in order)". The newest iteration entry sits just above
   "walaby's direction".
2. `CONTRIBUTING.md`: where things are, the rules the code keeps, every test command.
3. `NOW.md`: the one list and what is in hand right now ("How the work runs" below). Read it before
   starting anything. A session the watcher started for one item
   does not open it: the watcher hands it the item whole.
4. `CLAUDE.local.md`, if it exists: this machine's paths (Godot, Blender, the design doc)
   and the owner's working preferences. It is not in the repository.

## What the game is (settled by the owner)

- **Art direction for every asset** (walaby, 2026-12-16). Start with [Gully’s in daylight and rain](art/ART_DIRECTION.md). Improve the existing work first. Show one example in play at up to 1080p and measure what it costs where it repeats.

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

- **The Star Trek V rule: "What does God need with a starship?"** (walaby, 2026-12-11 18:36). Before adding any asset, sign, vehicle, UI element or mechanic, ask what the in-world actor or the player actually needs it for:
  - **Cut unmotivated filler**: if no person, company, agency or player in the city has a real motive to build, buy or use it (a highway billboard advertising a state prison, or a secret orbital force), do not ship it.
  - **Keep motivated absurdity**: never be afraid to ask the question of a weird idea. If asking shows a funny, greedy or bureaucratic 2030 reason why it would exist (a city council buying PR posters for an AI court, a sleazy lawyer advertising next to it, an 80-pump travel centre spamming turnaround boards for kangaroo tacos), lean into it.
  - **No dead vehicle or prop shells**: a new specialty vehicle or prop must justify its polygons with a distinct role, silhouette or systemic interaction.

- **The What If Rule** (walaby, 2026-12-13). **Let players break the world without breaking the software.**
  Ask what someone normally does, what ridiculous thing a player will try, which other systems get involved,
  how the world visibly responds and how it recovers without a restart. Keep surprising interactions.
  Fix failures that take away the player's next choice. See the [development plan](CONTRIBUTING.md#how-we-decide-what-to-build).

- **The One Note Different Rule** (walaby, 2026-12-13). **How have people adapted to the extraordinary?**
  Life goes on. Let the player discover what is strange about the city through the ordinary things people
  have learned to live with. Leave room for a love song to be a love song.

- **The Before You, After You Rule** (walaby, 2026-12-13). **What would this person be doing if the player
  weren't here?** Give them a reason to be here, something already under way and somewhere to go next.
  The player can interrupt their day. They still have a life of their own when the player leaves.

- **The Conversation Rule** (walaby, 2026-12-19). **A game is a conversation: the game always talks back.** "the player inputs are them talking, and how the game accepts and reacts to those inputs is the game talking back ... This game needs to talk back to the player no matter what." A player's action is never met with silence: a shot wall keeps a mark, a person notices you, a refusal is shown as an attempt that fails, not as nothing. Ask of every input: what does the world say back, and can the player see or hear it?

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
  split before it is queued; a session that finds its item is a sweeping pass does the first piece and
  says what is left.
  - **Lead and main chat: Gemini Desktop** (walaby, 2026-12-20 17:56; the record keeper and verifier is Codex, the builder Claude on the PC: "How the work runs"). Keep one active assignment in `NOW.md` with the
    objective, deliverable, exclusions and what counts as done. On resuming or after compaction, read
    that assignment and walaby's latest direction first. Check the recorded status before acting.
  - **Unresolved design decisions belong to walaby.** The main chat may choose how to implement an
    approved design. If a creative choice is missing, ask walaby and wait for his answer. Recommendations
    remain proposals until he approves them. A correction rules out the mistaken assumption and gives
    no approval for a replacement.
  - **A stop stays in force across compaction and new chats.** When walaby stops work to discuss it,
    record the pause in `NOW.md` and wait for him to explicitly resume it. Discussion, agreement on a
    rule and a handoff do not resume the work.
  - Record ideas for later. Only a clear change of assignment from walaby changes the scope. Before
    acting, identify which part of the deliverable the action advances. Skip work that advances none.
  - Report what walaby can see or use and what is still missing. For a plan, show the drawing and the
    connections it must preserve. For a playable change, follow the player's route in the actual game
    through the other systems it touches. An isolated check can diagnose a fault. It cannot establish
    that the pieces work together.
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
  `--path` that is not your folder is a teammate's test (a second slot, frozen for now),
  not his game: run your own beside it.
- Do not edit `core/` or `mods/` of a folder while a test run is in flight in it.
- Run the load check on its own after every script change, before anything long:
  `godot --headless --path . -- --host --dump=8` must print the line `LOAD fixed=311 roaming=N` with N from 66 to 89 (item 482: the gate counts what does not roam, the map's own things, the same every run; the traffic and walkers roam and are only held to a range; it still prints a `DUMP` line for everything, 389 on a steady run; before item 482 the gate was all 389 `DUMP` lines, 390 until item 373 brought the traffic nearer: the roads within 90 m of the spawn have room for 15 cars, not the rule's 16; 389 until item 303 stood a guard at the police station's yard; 352 until Iteration 242 doubled the people on foot; 382 until the bus came, item 175; 383 until item 246 raised the Traffic rule to 16) and no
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

- **Three machines, three names** (walaby, 2026-12-14: "we need to simplify this.  you can use the studio throughout the day and ill let you know if I need it.  we will call the PC Paul, the Studio Sherry and the M2 Mark."). **Paul** is the Windows PC, **Sherry** the Mac Studio, **Mark** the M2 Mac mini. These are the project's names for them, not the machines' own, which stay private. **Mark is the team's**: unattended work runs there (walaby, the same day: "that m2 mini is for y'all to take over"). **Sherry** may be used through the day; he says when he needs her, and work there stops. **Paul** is his too: work there is what he asks its chat for, or what needs its graphics card. Where the sections below say "the Mac", they mean whichever of Sherry and Mark the job runs on; "the PC" is Paul.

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
- **All three machines build** (walaby, 2026-12-14 08:02: "Yes, PC is back"). From 2026-12-10 until then development was off the PC.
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

## Testing

The commands are in `docs/testing_catalog.md` ("Checking a change"). What to hold to:

- **Reds come before new work** (walaby, 2026-12-09, agreeing `docs/org/plan.md`). A red check's item never sits below a
  new-work item, nor in "Waiting". It has three ways out: mended; retired, with a DEVLOG line saying why;
  or marked flaky, run nightly and counted. Never rerun until green.
- **The core set is the gate** (walaby's project review, 2026-12-10). The checks marked `"core": true` in
  `tools/sweep.json` guard what a player does (`python3 tools/sweep.py show --core`). A red in it is a job, and the
  rule above holds for it; a red outside it is reported and waits.
- **The stage lock** (walaby, 2026-12-10 15:36: "Hold all new feature epics until the 35 red checks in the sweep are green or
  explicitly retired in `DEVLOG.md`"). Until the sweep is green, a red outside the core set is a job too: it is mended,
  or retired with its DEVLOG line, before any new feature is started. The core set still says which red comes first. A
  play fault walaby reports is not a feature and does not wait. After the reds: `docs/people.md` Jobs 1 to 3 and 13,
  in the outlying towns.
  **Lifted for the queue's Wave 2** (walaby, 2026-12-11 04:39: "explicitly lift the `CLAUDE.md` stage lock for the Wave 2 playable
  queue", so the week's limit goes on playable systems): items 449 to 457 in `NOW.md` (the bus's side, the city's
  districts, `docs/people.md` Jobs 4 to 7 and section 13's traits and kept thoughts, the HUD's bars) are built though
  the sweep is not green; and for item 465, the title screen as a desktop, whose art had landed (walaby, 2026-12-11 08:00).
  And for items 603 to 625, the fun audit's changes (walaby, 2026-12-18 14:12, asked whether to lift it for them: "Yeah", then "why don't you get it all ready for me to test when I get back").
  And for item 687, a one-person active ragdoll prototype (walaby, 2026-12-19 12:19, asked whether to lift the lock for it: "Yes, prototype it").
  And for items 479 to 481, the ladder of seven, the trial by machine and the perimeter, not the prison (walaby, 2026-12-11 12:44: "under a Stage-Lock exception so I can demo it to friends tonight").
  The lock holds for every other new feature.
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
    that goes red is put on the list by Claudia. So a session runs the load check and the checks for what it changed, shows
    its new check can fail, and leaves the whole list to the sweep; it does not spend its time rerunning
    every tool. (The `[vera]` check of each landed build is frozen: "How the work runs".)
- Report faithfully. A DEVLOG entry lists what changed, what was verified (with numbers),
  what was **not** verified, and the updated backlog.

## The DEVLOG

- New entries go just above the line `## walaby's direction (2026-12-02, before bed, and while watching)`.
- The heading carries the date **and the time, read from the clock** when the entry is
  written (`## Iteration N (YYYY-MM-DD HH:MM): title`). Never a made-up time, in any file
  (`NOW.md`, the DEVLOG, `docs/`, notes) (walaby, 2026-12-09, agreeing `docs/org/plan.md`): no clock read, no time; write "afternoon".
  The push guard refuses a heading later than its commit (`tools/heading_time.py`).
- **Game version (walaby, 2026-12-19, 634).** Use `0.stage.build` in
  `project.godot` (`config/version`). Switch the game and its UI check together in 634.
  Carry the existing number into M1 once (`0.726` becomes `0.1.726`).
  After the switch, each game-changing build on main, Mac or PC, advances the same
  last number once. Record the full version with that build's DEVLOG entry.
  Queue, status, notes, tests alone and repacking the same game leave it alone.
  Fetch before landing. If another build landed, take the next free build, update
  the entry and recheck. Keep the two DEVLOG heading sequences independent. This
  supersedes any older instruction to copy the iteration into the version.
  Only walaby advances a stage (start at build 0) or declares 1.0.0. No automatic
  rollover at 1,000 or 10,000. See CONTRIBUTING.md for examples.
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
  one look at the DEVLOG since the last look (frozen since 2026-12-10, "How the work runs": Claudia looks herself). That session writes a story only if something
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
