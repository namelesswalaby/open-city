# ChatGPT's job list

Written 2027-01-01. **This is a list, not a running queue.** Nothing here starts by itself: walaby starts the run, or a job is started by hand.

| Order | Job | Branch | Done means |
|---|---|---|---|
| 1 | The command that makes both packages, Windows first, then Mac | `nam-186/real-builds` | Windows package made and checked without running it; the Mac one opened from outside the checkout on the region; the package check fails on each made fault |
| 2 | The game without the radio mod (NAM-202), prepared only | `nam-202/songs-prepared`, from job 1's branch | The game runs clean with and without it, host and guest. Nothing is removed |
| 3 | The baker's run | `nam-139/bakers-run` | Host and guest pass on the region, every made fault fails |
| 4 | The young pine that breaks | `nam-160/young-pine` | The same, and a second player sees the stump |
| 5 | Come back where you were | `nam-140/come-back-where-you-were` | The same; its own car and its home on the region mended |
| 6 | Sawmill Lane's lit windows | `nam-93/oxgate-sawmill-lane` | Built, light checked, made fault fails, pictures day and night |
| 7 | Oxgate's missing walls, and the mall's sign first | `nam-97/oxgate-walls-1` | No see-through walls on five buildings; the mall by day and night |
| 8 | West Ox's two shops in the game | `nam-104/west-ox-shop-insides` | Its checks pass, the wall fault fails |
| 9 | Small freezes while driving | new, from `nam-180/small-freezes-2` | Each change measured alone; the Windows pair still owed |
| 10 | Body shapes, round two | `nam-195/body-shapes` | The whole lineup, drawn by the game, and its cost |
| 11 | Hard hat and glasses | `nam-127/chatgpt-wardrobe-hat-glasses` | Looked at close, checks pass |
| 12 | Twelve new painted people | new, from `nam-127/chatgpt-batch-7` | In the game, all people checks pass |
| 13 | Oxgate's shopkeepers | `nam-135/oxgate-shopkeepers` | Keepers greet; the barber and five more serve |
| 14 | The army truck's three mends | `nam-117/west-ox-truck-drives` | Its checks pass, a guest drives it |
| 15 | No bull's first piece | `nam-138/no-bull-first-piece` | A refused save gives the city back; its three made faults fail |
| 16 | Old checks on the region map | `nam-125/region-sweep` | A plain list of findings |

**Every job:** import, load check, its own check, every made fault must fail, the neighbors, pictures on the region. Wanted sweep rows go in the report. Game runs go one at a time, with at most one Blender build beside them. A job that is stuck writes down why.

**Never:** merge, publish, remove anything from main, buy, download, change a locked file, loosen a check, or run anything on the Windows PC.

On this date jobs 1 (first half), 3 and 4 had been started by hand and were being tested.
