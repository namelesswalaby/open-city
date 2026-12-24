# Review of `e7a6f50be`

## MEND — A second blast can still lose its throw

`core/npc.gd:3457–3463`, `core/body_health.gd:130,157–159`, `core/combat.gd:1800–1808`

The new delay starts when someone first goes down. A second blast does not restart it. Someone already down for 2 seconds, moving below 1.5 m/s, still qualifies for the 0.35 m/s crawl in the same step that receives the second impulse. The original fault remains possible during 4.9 seconds of the crawl window.

**Check after mending:** Burst a car 3.6 m from someone already down for 2 seconds. Measure their outward speed immediately after the burst and their subsequent travel.

## MEND — The check counts movement before the blast as throw

`tools/carfire.gd:157–169,179–195`

The check records the person's position before lighting the car. It measures distance again after the entire burn, 70 physics frames and another 0.6 seconds. Any movement over 1 m passes the distance test, including movement before the burst or toward the car. The reported 0.9 m failure is only 0.1 m below that threshold.

**Check after mending:** Record position immediately before the burst and measure outward travel afterward. Suppress the person's blast impulse while keeping damage intact and confirm the check fails.

## NOTE — The delay applies to every cause of going down

`core/npc.gd:2373–2379,3457–3458`, `mods/base/people/body.json:47–49`, `DEVLOG.md:82431`

The delay has no blast condition. Someone downed by an ordinary blow also waits 0.1 seconds before crawling. The crawl still ends at 5 seconds, reducing maximum uninterrupted crawl travel from 1.75 m to 1.715 m. The DEVLOG understates the change.

**Check after mending:** Compare an ordinary knockdown with a blast knockdown and document whether both should wait.

## CHECKED — The first knockdown receives the intended delay

`core/body_health.gd:146,157–159`, `core/npc.gd:1046–1047,1086–1092,3453–3463`

Going down resets the timer to zero. The host advances it and holds off the crawl for 0.1 seconds. The existing horizontal and vertical speed limits of 1.5 m/s remain in place. The added work is one configuration lookup and comparison per downed NPC per physics step.

**Check after mending:** Keep the first-blast case passing alongside the second-blast case.

## NOT CHECKED

- Live physics or the reported 5.0 m throw.
- Host and guest playback together.
- `carfire_flame`, `carfire_street` or the wider sweep.
- Pictures, solids, doors, steps and scale. This landing changes no geometry.
