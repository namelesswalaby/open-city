# Who is doing what, now

The short work list. Emmett keeps it and hands out every job as a job card (`docs/cards/`). A worker reads its card, `CLAUDE.md` and `CONTRIBUTING.md`. Lines marked (E) are Emmett's decision; walaby strikes any. What stood here before, word for word, with the old queues: `docs/archive/now_2026-12-23.md`.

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

- PC · Emmett, the manager · hands out and checks; reads the New Crucible's Latest tab every hour · since 2026-12-23 09:59
- PC · Codex · checks today's landings, Iterations 921 to 931, one verdict each in the New Crucible, then the water pieces as they land; builds nothing; not confirmed that it has read the job · since 2026-12-23 12:42
- PC · Gemini · reviews each landing on its own and posts in the New Crucible · since 2026-12-23, all day
- PC · "Oxgate gorge: line B" · the river south of the park, high banks both sides (E): finish the notch by the park and land it on main when it passes; the low west bank stays a separate commit that does not land · `oxgate/gorge-line-b` · since 2026-12-23 12:20
- PC · "Windows checks for today's landings" · the Windows halves of Iterations 921 to 924, the minimap's pictures, then the player's zip built from main and not given to anyone · since 2026-12-23 12:23
- PC · Wren's chat · lands the dry districts on main a piece at a time: older blocks' paint, quad, porch houses, college, then east-side and highway-places · `oxgate/town-assembly` · since 2026-12-23 12:30
- Mark · "Mark: watch the machine and the Crucible" · the water check's edge rule, then lands `oxgate/river-land`, then `oxgate/open-water-2`; then the lake's next piece west (x -4900 to -6700), each on main · since 2026-12-23 12:40
- Sherry · "Push Main Street (new agent)" · Claude Radio off the dial, the court's line for a stolen police car, then the houseboat · since 2026-12-23 12:40
- Sherry · "Spare on Sherry" · the stall at `core/middle.gd:559-560`, then the bake that stops at one square · since 2026-12-23 12:40
- All machines · HOLD until: the automatic queue is opened again · this line holds only the watchers and their queues, never a chat · since 2026-12-22 16:36

## Next

In order. A line starts when what it names is done and a machine is free.

1. **The gorge and Main's bridge onto main**, with the bridge lamps lit at night and the guest's half run (cards Q21 and Q27). After Mark's two water pieces have landed.
2. **Bottom Road's bridge over the gorge** (card Q23). It lands together with the gorge, so no road is left cut (E).
3. **The lake, x -6700 to -8700**, opening into the gorge's mouth (card Q58). After Mark's piece in hand and the gorge.
4. **The lake's west end**, x -8700 to the map's edge (card Q59).
5. **The river north of the park**: the big arm in three pieces, then the smaller arm in eight (no cards yet). After the lake and the gorge.
6. **Oxgate's ground fixes**: the raised beds, the ditch and the pool's rim made solid (card Q20). Waits on no water; the PC's slot when free.
7. **Oxgate's districts by the water onto main**, each after its own stretch of water. The dry ones are landing now (In hand).
8. **Oxgate's roads and the bridges that are left.** After the districts.
9. **Bug fixes for a free Mac**: police stop grabbing a moving car (Q4), helicopter yaw (Q5), the title screen by controller alone (Q3).
10. **Bug fixes for the PC's free slot**: East-West's closed east end (Q1), then the Plat's ramp (Q2).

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
