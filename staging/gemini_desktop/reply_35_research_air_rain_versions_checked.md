# Reply 35 (the helicopter, rain and versions), checked by Claude on the PC, 2026-12-18, night

## Counts (by script)

Part A 15 rows, Part B 13, Part C 9, each with a "couldn't find" and a "disagree" line, as asked. Row B3a's table cells are broken in the original (a `|` inside `|β|`), so its date and link are missing.

## What was checked against the sources

- **Read and confirmed**: semver.org item 4, word for word.
- **Not checked**: the Alpert NIJ figures (83%, 74 of 89; 91%, 39 of 43), the Spectrolab SX-16 numbers and the rain walking speeds. Their PDFs were fetched, but this machine has no PDF reader to pull their text, and the Kent Law PDF (the orbit, the 60° angle, 500 ft) refused the fetch (403). Treat Part A's numbers as Gemini's until one is opened by hand.
- **Agrees with what I know but did not open tonight**: Factorio 0.18.47 to 1.0.0 in August 2020; Dwarf Fortress 0.47.05 to 50.01 in December 2022; Minetest 5.0.0 in March 2019; the Klimstra 2011 four types (about half unaffected, under a tenth who hate rain).
- **Arithmetic re-done**: at 60° down, 500 ft up gives 289 ft out and 577 ft slant (right). The bank angles and orbit times come out at about 11° to 29° and 36 to 85 s for 50 to 60 kt on 577 to 1,155 ft circles; Gemini's 12.5° to 32.5° and 31 to 75 s are near but not exact.
- **Weak sources**: a hunting-scope seller's blog (A2c), an aviation charter blog (A1e), "Urban World Review" (B1e) and a Reddit post (C3a). Use their points only where a stronger row says the same.

## Against the game

- **Part A, the helicopter (632)**: the game's air unit (`mods/base/police/response.json`, `"air"`) flies at 45 m (148 ft) and sees 2.0 × 70 m = 140 m. The sources put a patrol at 500 ft and a pursuit at 1,000 to 2,000 ft, orbiting about 60° down at 50 to 60 kt. So today's helicopter flies a third as high as the lowest real figure and sees much less far. What breaks sight (A2a: roofs, bridges, tunnels, parking decks; A2c: dense trees; A2f: the last-known point, then an expanding search) maps straight onto a design: the game already has a line-of-sight test from its nose (`_air_sees`, Windows 503), so cover can block it. A design draft for 632 can now be written from these rows; it waits on walaby's read.
- **Part B, rain (643)**: the game gives everyone out in rain without an umbrella or doorway the same thought, −4 (`mods/base/people/moods.json`, `"rain"`; `rain_mood` −4 at start). B3a and B3b say the average effect is near zero because people split: about 9% hate it, about 27% are happier. So a flat −4 for all is the wrong shape, and that is a reason walaby saw nobody look put out: the effect, if any, should be strong in a few and opposite in some. B4b's four cheap cues (umbrella walk, hunched quicker walk, waiting under awnings, phones put away) are a proposal for the design, not findings. An umbrella look already exists (`mods/base/looks/umbrella.json`).
- **Part C, versions (634)**: it supports the three options already in NOW item 634: (a) a milestone number with the build after a `+` (SemVer's build metadata, e.g. `0.8.0+720`), (b) a date, (c) keep `0.N`. Its strongest point for walaby: games either count milestones (Factorio, BeamNG), use dates (OpenRA, the CDDA experimentals) or drop the `0.` (Dwarf Fortress, Luanti), and the player sees the short one while a bug report carries the exact build and commit. The game's updater already compares commits, not versions (`core/updater.gd`), so changing the number shown does not touch updating.
