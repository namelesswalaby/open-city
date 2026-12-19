# The police helicopter's sight: a draft for walaby (NOW item 632)

*Written by Claude, on the PC, 2026-12-18, night. A proposal, not a decision: walaby changes it or approves it, and only then does Mark build it (`mods/base/scripts/police.gd` is the Mac's lane). Every number in it lives in `mods/base/police/response.json`'s `"air"` record, so it is tuned without code.*

walaby, 2026-12-18: "the police helicopter should have its own mechanic on how it sees you so the player can potentially evade if done properly."

## Today (Windows 503, item 623)

- It comes at wanted level 4 to 6, from 300 m away, and holds **45 m up and 25 m behind** the player, at up to 40 m/s (90 mph).
- It sees the player along **any clear line within 140 m** (the ground units' 70 m, times `"sight": 2.0`), from below its nose, in every direction, day or night.
- So the only ways to lose it are to break every line to it or to shoot it down. A roof does that today, but nothing about it reads as "the helicopter has lost you", and a parked car or a tree in the way hides you just as well.

## What real ones do (Gemini's research, `staging/gemini_desktop/reply_35_research_air_rain_versions.md`; its figures are not all checked)

- A patrol flies at about **500 ft (150 m)**; following a car, **1,000 to 2,000 ft**, circling at 50 to 60 knots about a block or a block and a half out, so it looks down at about **60°**.
- It sees through a camera that zooms (40° wide down to 2°), and at night a searchlight that goes from a **4° spot to a 20° flood**, turning at 9° to 18° a second.
- **What hides someone**: roofs, bridges, tunnels, parking decks, walls and glass; dense trees in leaf; fog and heavy rain; tall buildings on part of each circle.
- **When it loses someone** it goes back to where it last saw them, sends ground units round the way out, and searches outward from there. Changing cars under cover breaks it, because it is following a car, not a face.
- In one 1998 study, chases a helicopter joined ended in arrest 83% to 91% of the time. So getting away should be hard, and earned.

## The proposal

1. **It looks where it points.** It sees only inside a cone from its nose camera, aimed at where it last saw you. By day the cone is wide (`"cone_day"`, about 30°); at night it is the searchlight's beam (`"cone_night"`, about 12°), narrower but just as sure. Outside the cone it doesn't see you, even with a clear line.
2. **The camera turns at a set speed** (`"turn"`, about 25° a second). If you cross its view faster than that, by a sharp turn, a jump or a fast run under it, you slip out of the cone and it has to find you again.
3. **Cover hides you from above**, and only cover does: a roof, a bridge, a tunnel, an overpass, a parking deck, the inside of a building, and tree crowns (a tree counts, a parked car doesn't). In fog and heavy rain its reach shrinks (`"weather"`: fog 0.5, heavy rain 0.7).
4. **When it loses you** it flies to the last place it saw you and **circles outward**, the beam sweeping, for `"search"` seconds (about 40). The stars drain as they do now (`lose_seconds`). It finds you again only if you come into its cone **in the same car you were in when it lost you**, or within `"near"` (about 40 m) of that last place. So: hide in a parking deck, leave in another car, and you are gone.
5. **It flies higher and further out**: `"height"` 90 m and circling 50 m out, looking down at about 60°, rather than 45 m up and right behind. That is still far lower than a real one (the game's city is small and the camera has to see it), but the cone and the beam read on screen.
6. **Ways out**, in the order a player finds them: get under a bridge or into a tunnel; drive into a parking deck and swap cars; lose it in fog; on foot, go indoors. Shooting it down stays, at its current cost (it comes back after `again_after`, 60 s).

## The check, for Mark

`--pursuit` cases, each failing before the change:
- **Under a bridge**: a player stopped under a bridge for `search` seconds loses the helicopter, and the level starts to drain.
- **In the open**: a player standing still in the open keeps it.
- **The swap**: a player who goes into a parking deck in car A and comes out in car B more than `near` from the last place is not found again.
- **The beam**: at night, a player 10 m outside the beam is not seen.

## For walaby

Yes, no, or change: the cone, the turning camera, the swap, the height. Default if you say nothing: nothing is built.
