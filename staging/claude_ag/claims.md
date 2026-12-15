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
- station_lanes · left, needs a map change: the check is right. The station megacorp_tower_north (run index 7 of megacorp_wendwater in region.json, at -369.0, -470.0) has its stair 7 m into the street between squares at (-361.1, -450.0). Since region.json changed in 72afff2b. ChatGPT proved moving the station to z -478 clears it (PASS, 33 s), but the opposite stair, train alignment, hall fit and the neighbouring junction were not measured, and it is a region.json edit (the map lane), so not mine.
- squarejoins · since 2026-12-14 20:08
- squarejoins · left, in the map's lane (blocks, CLAUDE.md: the PC's): a 0.18 m step at (-6650.0, 144.6) between base:mrmc_h2's ground (17.50) and the car park model in base:mrmc_i2 (CarPark1, 17.69), which reaches the west seam. ChatGPT proved a 1 m shift of CarPark1 in mods/base/blocks/mrmc_i2.tscn (x -30 to -29) clears the seam (PASS, 69 s) but warns the new interior edge must be checked (see landsolid). It is a block scene edit, not a script, so not mine.
- sounds · since 2026-12-14 20:13
- sounds · done in Iteration 690
- sound_files · since 2026-12-14 20:26
- sound_files · left, needs provenance only walaby or Gemini can give. 8 faults: 5 sound files with no recorded maker (armored_diesel, inboard_v8, place_river_wharf, tiller_skiff, vtol_ducted; no tools/make_*.py writes them and MAKERS in tools/sound_files.py does not list them), siren_containment (an orphan: only the staging/enforcement_2030 vehicle files name it, and no maker either) and beam_hum (no line in docs/credits.md; its maker tools/make_beam_sound.py exists, so `python3 tools/sound_files.py --write` would add the line). They came in with the Gemini drop 332c7896 (and f835c298), whose notes do not say how they were made. ChatGPT proved a report-only change does nothing and warned against inventing a maker or deleting the orphan; I agree. Needs: who made the five (and whether they are the game's own sounds, per CLAUDE.md), then MAKERS or credits lines, and for siren_containment a use or a KEPT line with why. I did not run --write on its own because it would still leave 7 faults.
- shootout · since 2026-12-14 20:33
- shootout · done in Iteration 691 (marked alone, not proved green: only a quiet slot says)
- robots · since 2026-12-14 20:40
- robots · done in Iteration 693
- places · since 2026-12-14 20:57
- places · done in Iteration 694
- padmap · since 2026-12-14 21:01
- padmap · done in Iteration 695
- mod_docs · since 2026-12-14 21:14
