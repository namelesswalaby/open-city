# Who is doing what, now

The short work list. Emmett keeps it and hands out every job as a job card (`docs/cards/`). A worker reads its card, `CLAUDE.md` and `CONTRIBUTING.md`. Lines marked (E) are Emmett's decision; walaby strikes any. What stood here before, word for word, with the old queues: `docs/archive/now_2026-12-23.md`.

## STOP (2026-12-24 07:54)

**walaby has stopped all work: "stop everything right now."** Nothing is started, built, run, landed or pushed by anyone, on any machine, until walaby lifts this stop himself, or Emmett on his word. Discussion, agreement on a rule and a handoff do not lift it. Leave every tree and branch as it is. This stands above the standing orders below.

## Standing orders

1. **One manager.** Emmett, the manager chat on the Windows PC, hands out the work. When Emmett gives a job, do it.
2. **Nobody waits and no machine stands idle.** Start when Emmett gives the job. When a job ends, say so and take the next line that carries your name, or ask Emmett.
3. **What may be worked on:** bug fixes, Oxgate, people and vehicles. Anything else is written down and waits for walaby's yes.
4. **Everything goes onto main.** walaby tests through the launcher, which follows main, so a branch is invisible to him. A piece lands on main as soon as it loads and its own checks pass; a branch is only where a piece sits while it is failing. Oxgate's order of work is still the ground and the water, then the city pieces, then the roads, and no bridge before its cut; but a finished city piece that no cut still to be dug will touch lands now and does not wait for the water.
5. **Nothing passing waits for pictures or for its look.** Each piece goes onto main when its own checks and the load check pass. Pictures are sent with every piece; what is not verified is listed in the entry and done after. Any other town, or a change to the whole map, needs a plan walaby has seen first.
6. **What walaby asked for is done, not asked back.**
7. **The Windows PC is used, one copy of the game or Blender at a time**, through `.test/checks/room.py`, jobs back to back. One at a time is not idle.
8. **Done means shown.** One line and a picture. A missing or skipped result is unknown, never a pass.
9. **Only walaby stops the work.** A stop that is lifted is deleted from every file the same day.

## For walaby to try

*The play list is in `staging/PLAYTEST.md` (moved word for word on 2026-12-21, Windows 613). `tools/manage.py` and `tools/queue_lint.py` follow this line to it.*

## In hand

As of 2026-12-23 15:24. Each chat runs its helpers side by side; every piece lands on main as it passes.

- PC · Emmett, the manager · hands out and checks; reads the New Crucible's Latest tab every hour · since 2026-12-23 09:59
- PC · Codex · one verdict for each landing in the New Crucible, then the old items marked done and never checked; builds nothing · since 2026-12-23 12:42
- PC · Gemini · reviews each landing on its own and posts in the New Crucible · since 2026-12-23
- PC · "Oxgate gorge: line B" · lands the gorge with high banks on both sides (cards Q21, Q27, Q23); the low west bank stays a separate commit that does not land · `oxgate/gorge-line-b` · since 2026-12-23
- PC · "Windows checks for today's landings" · the big map's help line (Q61), the player's zip (Q62), then the Windows halves of the water and of today's Mac landings; yields the game slot to landings · since 2026-12-23 12:23
- PC · Wren's chat · lands Oxgate's town from the front of card T01: the quad, then the porch houses · `oxgate/town-assembly` · since 2026-12-23 12:30
- Mark · "Mark: watch the machine and the Crucible" · the lake's piece 4 and west end (Q58, Q59), then the big river (R01 to R03); a helper on the guest halves of the water, the town and the gorge · since 2026-12-23 12:40
- Sherry · "Push Main Street (new agent)" · the checks Codex returned, the guitar's memory first; helpers: police and a moving car then the level-seven escape (Q4, Q13), helicopter yaw (Q5), the menu by controller (Q3), and a town lander from the back of card T01: the highway, the east side, the college · since 2026-12-23 12:40
- Sherry · "Spare on Sherry" · helpers: the pool's rim and the hospital roof lip, weapon aiming (Q11), severed limbs (Q6), the boat (Q9, Q10), the fall, the ways_look check, and the digger of the ring's smaller arm (R04 to R11); next in line: the bridge kit, the new woman (Q38), the Borg 220 (Q48), three ported fixes, the wanted levels measured, the other cores, a plane that backs up · since 2026-12-23 12:40
- All machines · HOLD until: the automatic queue is opened again · this line holds only the watchers and their queues, never a chat · since 2026-12-22 16:36

## Next

In order. A line starts when what it names is done and a machine is free.

1. **The gorge onto main**, with Main's bridge and its lamps lit at night, Bottom Road's bridge, and the guest's half (cards Q21, Q27, Q23).
2. **The lake's piece 4 and west end** (cards Q58, Q59).
3. **The ring**: the big river in three pieces (R01 to R03) and the smaller arm in eight (R04 to R11), two diggers at once. A cut across an ordinary road lands with the road closed at both banks and its bridge follows; a cut across a railway or the highway lands only with its bridge in the same commit (E).
4. **The bridge kit**: one model for each span class of the ring's 12 crossings, the railway and highway classes first, landed unplaced.
5. **Oxgate's districts by the water onto main**, each after its own stretch of water.
6. **Windows halves and pictures** of what the Macs landed today.
7. **The carried-over reds and the old items**, as cards, to whichever chat has room.

## Carried over from the old queues

Their words are in `docs/archive/now_2026-12-23.md`. Each gets a card, or a line in the DEVLOG saying it is dropped. Whether each is still true is not checked.

- Red, to card first: items 710 and 667 (were the Mac's); 638, 692, 826, 827, 828, 829 and 542 (were the PC's). 826 and 827 are faults in Oxgate's own ground.
- Other, were the Mac's: 719, 678, 679, 684, 648, 643, 681, 831, 720, 627, 841, 840, 657.
- Other, were the PC's: 733, 636, 637, 699, 659, 647, 639, 642, 644, 626, 761, 581, 579, 764, 577, 578, 600, 555, 552, 553, 551, 501, 502, 601, 629, 815.
- 91 more are marked merged or done and were waiting for a second check. Codex takes them after today's landings.

## Queue for the Mac (Claudia), in order

Empty. This heading is kept because tools look for it. Jobs are under "Next". The last number given out in the old queues was item 841; a new number starts after it.

## Queue for the PC (Claude), in order

Empty. Kept for the same reason.
