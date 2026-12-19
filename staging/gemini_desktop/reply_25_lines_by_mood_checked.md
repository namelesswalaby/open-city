# Reply 25 (lines by mood), checked by Claude on the PC, 2026-12-18

## What was checked

- **Counts**: all 82 lines are counted right, by script, and every one is 60 characters or fewer.
- **The asks**: 10 lines each for sulk, cry, wander, run off, watching a fight, an overcast day and the afternoon (14:00 to 18:00); 4 each for loyal, opportunist and discreet. All are there.
- **The voice**: American English, no names, no brands, no crimes the game doesn't track.

## Before it goes into the data

- **"Who says it" uses plain words.** Some aren't the data's names: "keeps to self", "out of work", "parking lot attendant", "bus driver", "crane driver". The brief's job names were Americanized (Solicitor became lawyer, and so on), so each needs mapping back to `mods/base/people/traits.json`, `moods.json` and `jobs.json` when the lines are filed into `barks.json` and `talk.json`. "anyone" means no condition.
- **One line to look at**: "Heading to the yard to relieve the afternoon driver" (bus driver). The game's bus drivers work 6 a.m. to 3 p.m. at the freight depot, and the Town line has no driver, so it fits the depot only.

## Not checked

- Whether the lines read well over a head in the game. They haven't been put in.
