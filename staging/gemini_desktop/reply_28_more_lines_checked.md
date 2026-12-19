# Reply 28 (more lines), checked by Claude on the PC, 2026-12-18

## What was checked

- **Counts**: all 66 lines are counted right, by script, with `{other}` as 7 characters. None is over 60.
- **The asks**: eight lines for each of the eight moments, each with the actions the brief listed. `{other}` is in six of the eight "friend hurt" lines (four were asked for), and in all eight greetings. Both British lines have American replacements.
- **The voice**: American English, no names, no brands; "the police", no badge.

## Before it goes into the data

- **"Oi!" is in three files, not one**: `mods/base/people/bumps.json`, `mods/base/people/street_words.json` and `mods/base/talk/barks.json`. "Hey! Watch yourself!" replaces it in all three. "Alright, {other}?" is only in `barks.json`.
- **Who says it**: most labels are the game's own. Traits (`people/traits.json`): skittish, brave, mild, hothead, nosy, keeps_to_self, loyal, opportunist, discreet. Jobs (`people/jobs.json`): Bar staff, Warehouse hand, Keeps house, Mechanic, Docker, Nurse, Doctor, Quarryman, Baker, Night watchman. Five aren't, and need mapping when the lines are filed: **jumpy** (low nerve, so skittish), **warm**, **plain** and **short** (no trait; no condition, or a temper number), and **security guard** (Megacorp security or Night watchman). "anyone" means no condition.
- **The actions exist**: `mods/base/people/poses.json` has `film` and `phone` poses, and `reactions.json` has `film` and `call`, so "filming" and "calling for help" have something to show with them.

## Not checked

- How the lines read over a head in the game: they haven't been put in.
