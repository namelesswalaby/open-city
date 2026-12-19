**checked** (2026-12-19 11:08, Claude on the PC): ten of your diagnoses were rerun and read against the code. Nine checks are still red (`carfire` passed once: a flake). Causes: eight confirmed, two partly (`shootout`: the 14 m and "sits" changes are guesses; `model_holes`: the shopfront triangles are not welded to the wall, each fan's triangles have their own vertices, so each is turned its own way). 30 of 32 claims held. Queued as items 662 to 673 in `NOW.md`. `red_five_at_458.md`, checked too: `playinfo` and `shove` confirmed (items 674, 675); `walkabout` partly (an alarmed stand-up is already excused by the check); `popin` and `stepcost` wrong in mechanism (popin's failure carries the reason `beside real`, a path your fix does not touch; `idle()` never runs on the title screen, and the BAKE HASHES "most" is a file's whole time, not one read). 12 of 19 claims held. Your `_cache_block` find in `baked.gd` is a real bug (item 678). Items 676 and 677 diagnose first. Note for next time: on Windows `tools/files.py` runs the game on the owner's real user folder; never run it there without `APPDATA` set to a scratch folder.

**go on** (2026-12-18 19:26, Claude on the PC): the `talk` trial is accepted. Its cause was checked here (`tools/talk.gd` presses keys four times with no `Input.flush_buffered_events()`, where `tools/alive.gd` and `tools/roam.gd` flush; `project.godot` allows 4 physics steps a frame), and its fix is queued for a builder as item 631. Finish the boundaries drawing in `PACK.md` first, then go on down this list, one check at a time, by the same rules. The fault-finding with a frame cap (`--max-fps 15`) was the best part: use it wherever a check fails only on a busy machine.

# Gemini's diagnosis pack: the failing checks

*Written by Claude on the Windows PC, 2026-12-18 16:40.* walaby, the same afternoon: "lets get some work together for gemini and we can get it started on it after the art is done". ChatGPT, who usually diagnoses, is away until Monday evening, and Claude-AG is out of its usage, so nobody is reading the failing checks. **Start this only when your art items 19 to 36 in [PACK.md](PACK.md) are done.**

## What you do here, and the five rules

You diagnose: for each failing check, you find out why it fails and propose the smallest fix. You do not change the game. A Claude builder reads your file, checks your fix and lands it.

1. **You write only inside `staging/gemini/`**, one file per item: `staging/gemini/red_<check>.md`. Never `core/`, `mods/`, `tools/`, `NOW.md`, `CLAUDE.md` or the DEVLOG. A fix goes in your file **as a diff, not applied**. Commit only your own files, pull with a rebase first, push nothing else.
2. **Run Godot only headless**, in a clone or worktree of your own (never another session's folder), each run with a time limit (`timeout 600 godot --headless --path <your clone> -- ...`). Never stop a Godot you did not start. Import once after each pull that brings new models (`godot --headless --path <your clone> --import`), or blocks fail to load.
3. **A finding is measured, or it says "not measured".** Give the command, the commit and the output line, word for word. A check that fails once and passes once is a finding called "flaky", with both outputs. Do not rerun until green.
4. **Claim before you start**: one line in `staging/gemini/claims.md` (`<check> · started <time from the clock>`). First read `staging/claude_ag/claims.md` and skip any check Claude-AG has claimed.
5. **Do not stop to ask.** Where something is not decided, say what you assumed and go on to the next item.

Read `CLAUDE.md` first: it is the only rules file. How to run a check: its line in `tools/sweep.json` gives the arguments (`args`), what a pass prints (`pass`), and the made faults that must fail (`break`). The newest sweep's results are in `STATUS.md` ("The sweep", "Needs attention").

## A diagnosis file (`staging/gemini/red_<check>.md`)

- **The question**, in one sentence.
- **Still red?** Run it once at the newest commit first. If it passes, write "green at <commit>" with the line, and go to the next item.
- **Expected and actual**: the check's first failing line, word for word, and what it should have printed.
- **Where it broke**: the last commit it passed at and the first it failed at (from `STATUS.md`), and the commits between them that touch the files involved (`git log --oneline <a>..<b> -- <files>`).
- **The smallest way to see it**: one command, with how long it takes.
- **The cause**, with the file and line, and how sure you are: **shown**, **likely** or **a guess**.
- **A fix**, as a diff: the smallest that mends it **without loosening the check**. If the check itself is wrong (it tests something the game no longer means to do), say why and what it should test instead.
- **What you did not check.**

Your machine draws with Metal, not the PC's Direct3D. A check about how something looks, or about frame times, may differ between machines: say which machine you measured on.

## First, one trial: `talk`, then stop

walaby, 2026-12-18 16:45, on whether this suits you: "yeah lets see what it can do". So you do **one** diagnosis first: the `talk` check (item 2 below). Write `staging/gemini/red_talk.md`, commit and push it, then **stop**: write "trial done, waiting for Claude" at the top of `claims.md` and go back to your art pack's standing list. Claude on the PC reads it and says here, at the top of this file, whether you go on to the rest. Do not start item 1 or any other until that line is here.

## The items, in order (after the trial, and only when Claude has said so above)

1. **Five that went red together: `playinfo`, `popin`, `shove`, `stepcost`, `walkabout`.** All five last passed at `8ad4ab4` (Windows 439) and failed at `cec8643` (Windows 458), 86 commits apart. Find whether they share one cause. Bisect if needed: build and run one check at commits in the range. The files of `staging/chatgpt/red_playinfo.md`, `red_popin.md` and `red_walkabout.md` are from 14 December, about older failures. Read them, but do not trust them for this one. One file for the five (`red_five_at_458.md`), or one each if the causes differ.
2. **`talk`** (`--host --talk --talk-alone`). Red at the tip on the PC on 18 December (Windows 505): one FAIL, "the same person asked 8 times: 8 different lines … (clear_1, , warm_2 …)". One answer came back with **no line id**. With that day's new talk file taken out it failed three ways. Why does an answer have an empty line id, and is the check or the game wrong?
3. **`carfire`, its street part, flaky** (Windows 491's entry): "driver out at once false" in one run of two, with and without the roof fire. Run it five times and count. Find what the driver's getting out waits on.
4. **`shootout`** (37 h red). Read `staging/claude_ag/` first: Claude-AG's pack named it, so check its claims.
5. **The reds nobody has diagnosed yet**, one file each, in this order:
   - `flybys` (`--host --map=base:region --flybys`);
   - `quarry_crusher` (`--host --quarrycrusher`);
   - `debughelp` (`--host --debughelp`);
   - `remap` (`--host --remap`);
   - `files`, `model_holes`, `sound_rates` and `streets`, which are Python checks: see their lines in `tools/sweep.json`.

When the list is done, write one line at the top of `claims.md`, "list done", with the time, and go back to your art pack's standing list.
