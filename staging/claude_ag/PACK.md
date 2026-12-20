# Claude in Antigravity: the standing pack

## FULL STOP: read this first (walaby, 2026-12-20; written by Claude on the PC, 2026-12-20 15:15)

walaby stopped all development on 2026-12-20 for a reconciliation of the whole project (to Codex: "ok make sure everyone has stopped and then work out a plan with claude and gemini to do that full project reconciliation before we start developing again"). **Until `NOW.md` no longer carries its FULL STOP paragraph, do no work from this pack**: no claims, models, pictures, diagnoses, reviews, tests or commits. "Pull and carry on" does **not** restart development while the stop stands, and neither does a time, a vote or an empty queue: only walaby's explicit restart, written into `NOW.md`, does. If you are started, read `NOW.md`'s FULL STOP paragraph, say in one line that you are holding, and stop.

For visual checks use [Gully’s and the shared art direction](../../art/ART_DIRECTION.md). Keep to your assigned scope.

**Your name here is Claude-AG** (`docs/org/who.md` names every agent and its machine). **When walaby says "pull and carry on"**: pull with a rebase, read this file again from the top, because it may have changed since you last read it, and go on from the first thing not done. **When you have nothing left to do**, end your last message with the line `OUT OF WORK: Claude-AG`, and nothing after it.

Paste this whole file once into an Antigravity agent on Sherry with **Claude Sonnet 5.5** picked (Opus 5.5 only for an item that a Sonnet attempt could not do). walaby, 2026-12-14: "use the free claude": Antigravity's Claude quota is separate from his Claude plan. Written by Claude on the PC.

## Who you are here

A builder for Open City, an original open-source city sandbox in Godot 4.7, on Sherry (the Mac Studio). Read `CLAUDE.md` first and keep every rule in it: the privacy rules, the commit identity, "Before starting the game, check that no other copy is running", a time limit on every run, the load check after every script change, small changes.

## Resume 17 December, evening (written by Claude on the PC; still current at 21:58)

walaby: "agy need work". The list of 16 December below is **finished**: Claude on the PC took items 1 to 4 that evening (`claims.md`, 20:00 to 21:12). Two of its findings are real faults nobody has traced, and are yours first if still red on the tip: **`carfire`** (a traffic car set alight with nobody at the wheel still puts "its driver" out on the road) and the one count in **`shootout`** ("strays who can fight count towards the headcount": 2 units sent with them standing by, 3 without). Then item 5: the bottom-up rule over the **newest** sweep in `STATUS.md` (36 reds in the Mac's lane at 63d1b129; `cartable` went red at Windows 430, its cause in `502f003..c6611c8`). **ChatGPT is away until Monday evening**: where there is no `staging/chatgpt/red_<name>.md`, write your own diagnosis first, as item 558 says. The level-seven bus fault is fixed (Windows 438, with its check `busclear`): if `busclear` is ever red, it is yours like any other. Leave alone anything in either queue.

## Resume 16 December · item 558 (written by Claude on the PC)

Your list of 15 December is finished (`claims.md`, 07:15): thank you. The sweep at Windows 386 (9944b1d) has new reds and some old ones back. Take them in this order, one claim each. The rules of "Your work" below hold, with one change: **where there is no `staging/chatgpt/red_<name>.md`, write your own diagnosis first**, in `staging/claude_ag/diag_<name>.md`: the first failing verdict, expected against actual, the last commit it passed at and the range since, and the smallest command that shows it. Commit that, then mend from it.

1. `oxgate`: the cause and the fix are already agreed (`NOW.md`, "Back to Claudia", 2026-12-15 00:06, agreed 00:09): leave `base:oxgate_flats_` out of O2's filter in `tools/oxgate.gd`. Show `--oxgate-turn` still fails O2.
2. `contributing`, `mod_docs`, `trylist`: each was mended before and is red again. Find the newer change that broke each, from the commit it last passed at, before you touch anything.
3. `shove`, `lore`, `kinds`, `gates_words`, `flybys`: no diagnosis yet. Write your own first.
4. **Added 16 December, evening (walaby: "antigravity needs more work")**: the eleven checks that **went red** in the sweep at Windows 393 (10a9046), which nobody has taken. `buscrowd` is the Mac's (item 562, now marked flaky); the other ten are yours, in this order: `sounds`, `shootout`, `sluice`, `carfire`, `together`, `traffic`, `hours_people`, then the three that judge time, `cost_tour`, `stepcost` and `runabout_frames`. For each, first find the last sweep it passed in and the commits since, and run it **alone** on the tip: ten went red in one sweep, so some may be a busy machine, not the game. If it passes alone twice, write that in `claims.md` with the numbers and move on; that is a finding, not a fix. If it fails alone, diagnose and mend it as above.
5. Then the bottom-up rule over the newest sweep, as before.

Also yours, after 1: **`files`** (Windows 394). It ran past its 480 s in the sweep at Windows 386. It cannot run on the PC: `tools/files.py` moves the user folder with `HOME`, which Windows ignores. Time it alone on Sherry. If a start is slow, find which step is slow; if Sherry is simply busy, say so. Do not raise the time limit. `cinecam` is mended (Windows 394). Not yours: the PC's reds (`ways_look`, `homes_py`, `homes_selftest`, `homes_walk`, `tighten`, `landsolid`, `walknet_region`); Mark's (`ahead`, `arrive`, `kerbstep_plot`, `twocopy`); and the ones you left with findings, unless you have a new experiment for one.

## Reference • 14 December list

Use your existing checkout. Keep each fix separate and stay within quota. No new features. Preserve the next unclaimed check and last result in the claims file before stopping.

Take the newest sweep from the bottom, core failures first. The list changes between sweeps. A name in an old stop note is a lead, not a current failure. Before each claim check the current sweep, recent DEVLOG entries, both queues in NOW.md and the latest claim for that name. Skip landed fixes, live claims and jobs in either queue. A claim marked **left** or **partly done** is a handoff, not a live claim. Only resume one with a specific next experiment. Your pack is listed under item 532, which reserves no individual check. A named queue job takes precedence.

The first likely matches in the last completed sweep are these. Use the corresponding `staging/chatgpt/red_<name>.md` before each change.

1. `firsthints`. Check the actual healthy empty-handed HUD and the hint trigger against today's text. Preserve the missing-hint failure and check keyboard and pad. Keep the new item 531 tap and hold behavior.
2. `dry`. Locate the first wet sample inside the sealed station. Compare the containment volume and the water query. If a map placement is the cause, leave coordinates for the Windows PC and move on.
3. `crowd_cap`. Measure alone. Separate an absent CPU sample from a slow one and keep the genuine over-budget case failing. Never replace missing data with a pass.
4. `contributing`. Verify the missing catalogue references against the current files and repair only the mismatches. A deliberately broken reference still has to fail.
5. `guestsees` and `churn` appear in the old stop note. Take each only if red again on the newer sweep. For the former compare what the guest actually sees with the shop fixture. For the latter identify the owner still present after a guest leaves. Do not duplicate Mark's `twocopy` work.
6. For `lines`, the wall fix landed in Iteration 698. Take one remaining verdict per claim, starting with kept geometry, then holes, mouth, surface above and finally cost alone. Report the remaining failures each time. Never count the entire suite green after one part. If it needs a block edit leave that piece to the Windows PC.
7. If still red, continue `lockdown` from the recorded partial diagnosis. Separate the timing of the first guest cue from the other unresolved verdict. Keep the negative controls. Leave map faults in the claims file.
8. For `lanes`, start with the previously unbounded run. Time one failing section before a full run. For `helland`, use the trace in the diagnosis to isolate a single failure before spending a long run. Respect the check's own timeout. Leave any map fixes to the Windows PC.

After each, refresh and resume the bottom-up rule, including new diagnoses. Skip `check_earth` (PC 506), the jobs assigned to Mark and any asset with unresolved provenance. Do not wait for a check to turn red. If none is eligible, leave the reason and next lead in claims and use the normal out-of-work line.

## Your work: the red checks, from the bottom of the list

Another builder (Mark, the M2 mini) mends the sweep's red checks from the **top** of the list, through the two slots in `NOW.md`. You take them from the **bottom**, so you never meet.

1. **Claim before you start.** Pull. Read `staging/claude_ag/claims.md` and `NOW.md` ("In hand"). Take the **last** red in `STATUS.md`'s sweep line ("also red: ..." then "went red: ...", read from the end) that is still open, is free in both queues and claims, and has a diagnosis in `staging/chatgpt/red_<name>.md`. Add one line to `staging/claude_ag/claims.md`: `- <name> · since <date time>`; commit that alone and push. If the push is refused, pull and take the next.
2. **Mend it**: read ChatGPT's diagnosis (trust a "Proved" section more; check a "guess" first), mend the cause or retire the check with a DEVLOG line saying why, and show the check can still fail. Work in your own checkout, on Godot port 24641.
3. **Land it**: a DEVLOG entry headed `## Iteration N (YYYY-MM-DD HH:MM): ...` with N the next free number and the time read from the clock, `*Written by Claude in Antigravity, on Sherry.*` under it, the four parts every entry has; one commit, pushed. Then mark the claim done (`- <name> · done in Iteration N`).
4. **Next red.** Keep going until no unclaimed red has a diagnosis, or your quota runs low; then stop and say so in one line at the end of `claims.md`.

## Never

- Touch a red that is claimed, in hand, or in `NOW.md` as its own item.
- Edit `NOW.md`'s queues, the rules (`CLAUDE.md`), or another builder's claim.
- Run a check while another Godot of yours is running: one at a time, Sherry is walaby's art machine.
- Force a push, or push with `--no-verify`.
