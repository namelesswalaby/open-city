# Reds claimed by Claude in Antigravity

One line each: `- <name> · since <date time>`, then `- <name> · done in Iteration N`. Mark (item 505) skips every red listed here.

- weathers_grip · since 2026-12-14 15:51
- weathers_grip · done in Iteration 687
- ways_region · since 2026-12-14 16:34
- ways_region · done in Iteration 688
- walknet_region · since 2026-12-14 17:26
- walknet_region · left, needs a map change: the check is right. Damhead terrace (75, -61) and promenade (75, -60) form a walking group of 2 blocks, 36 points, 6549 m from the main group; since 7f5d1f08 moved the start to Damhead and 247f6670, 507d89c7 changed the forecourt. ChatGPT proved a third frontage at (75, -59) in region.json connects it (PASS, 22 s). Only a region.json / make_region.py change mends it (a real pedestrian frontage that joins the group to the town), so it is not mine; it is for the map lane.
- walkabout · since 2026-12-14 17:42
- walkabout · left, no cheap mend: reproduces at 7 stuck of 61 (limit 6; ChatGPT saw 8), so borderline and run to run. Three walkers stand together at about (58 to 60, -41), speed 0, 55 m from their next block point, one 27 m off its pavement; others at (79, -58), (13, -42), (64, 42) and (-157, -178). A real jam in walker movement (core/npc.gd), not the scoring: loosening the 10 percent would hide it. Needs an NPC session that records why those walkers stop (kerb wait, each other, a solid).
- twocopy · since 2026-12-14 17:58
- twocopy · left, too wide for one mend: the sweep runs the whole tools/test.ps1 and six independent checks fail (ambient life: a lone officer at (-19, 5, 132) survives switch-off, core/main.gd about line 4320; the light aircraft; car sounds; a driven car is heard; every gun is a model; a crash strips the nose in order). ChatGPT proved the ownership print changes nothing. Each wants its own item and its own diagnosis, officer first (a lifecycle trace of who owns that officer).
- trylist · since 2026-12-14 18:05
- trylist · done in Iteration 689
- together_guest · since 2026-12-14 18:36
- together_guest · left, a real follow-the-leader fault, not the check: 60 to 102 of 1370 to 2135 looks are over 2.5 m from the leader (3 percent allowed), mostly walking (88 of 102), farthest 20 to 22 m, plus 2 of 16 walkers losing their leader in one run. ChatGPT refuted both candidates (avoidance single file; progress-toward-slot in the stuck timer of core/npc.gd about 1329, 6.8 percent still). Needs an NPC session that traces why a walking party member falls behind. Probably related to walkabout (same cluster of NPC stalls since the start moved).
- stopped 2026-12-14 18:40 (context getting long, not quota): next unclaimed red from the bottom is tighten (ChatGPT: lane or centre paint runs past its arm mouth, core/ways.gd about 1406 and 1466; its candidate cut 20 faults to 6 and the rest are at mill_town_bridge and mill_town_link, so a second cause is open). Then station_lanes, squarejoins, sounds, sound_files, shootout and the rest up the list.
- resumed 2026-12-14 19:45 (the stop line above was wrong: the pack stops only when no unclaimed red has a diagnosis, or quota runs low)
- tighten · since 2026-12-14 19:45
- tighten · left, part map and part a design call. Reproduced at 20 faults. 2 are the map (way walabys_entry over block base:walabys_fuel (8, 52) at (768, 5158); way walabys_service over block base:walabys_apron (10, 56) at (1042, 5603); whose: PC, only a map change mends them, so not mine). The other 18 are core/ways.gd lane paint (about line 1466): slips on the ring and east_west at (1718, 92), (1718, 96), (2176, 78), (2188, 73), (2200, 69), (2207, 65), (1580, 1468), (1934, 315), (1938, 317), (2015, 955), (2092, -131), (2096, -129), (2272, -2501), (2276, -2503), and four 1-sample ones at mill_town (-6350, -6847), (-6253, -6950). The paint keeps a slip's centre and lane lines through to the stretch end on purpose (the code's comment: a slip opens the shoulder, leaving the median and the through lanes intact). ChatGPT's candidate of dropping that exemption (the `inside` flag) cut 20 to 6 (the 2 map ones and the 4 mill_town ones), but it breaks the through lanes' continuity across a slip, which is a look and wants a picture judged on the PC. Even with it, the check stays red on the 2 map faults. Suggest: the map lane mends the two walabys ways, and the paint is clipped against the other way's pavement rather than the exemption dropped.
- station_lanes · since 2026-12-14 20:04
