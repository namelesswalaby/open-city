# Reply 30 (the cast keeper, round 1: Oxgate), checked by Claude on the PC, 2026-12-18

## What was checked

- **The asks**: Oxgate first, as the brief says. The cast table, what has to change, and the families are all there, with the closing line. Stanehollow's F1 to F15 wait for that town's round.
- **Against the game's files** (`core/`, `mods/`, `tools/`, `art/`, `docs/`): **none of the surnames it would change appear in them.** Every rename is in the staging replies only, so nothing in the game moves.
- **Its new surnames against each other**, by script: 179 new surnames.

## What it gets right

- The five **same full names** (Miriam Calveld, Keith Durnock, David Kolvik, Ruth Veldren, Hector Salgado) each get one fix.
- The **real-world surnames** from windows 2, 3 and 4 and replies 18 to 26 each get a made-up one.
- The **stories told twice** (the plat maps, five lofts and apartment conversions that copy older ones, the second bank tower, garage, hardware store, burger counter, car lot, firehouse, scrapyard and track steward) are folded into the older places.

## What needs looking at before any of it is used

1. **It renames far more than the clashes.** Whole families go because their surname is near another: Peldrin (12 people) becomes Lindenstrohm, Kolvik (8) Fjordalen, Harnveld (8) Birchgaard, Holvik (7) Skovdalen, Nolvik (7) Reedstrand, Trelvik (7) Lensgaard, and about twenty more. That is what the brief asked ("surnames too close to tell apart"), but with the real-world surnames it renames more than 200 of the 582 people in its table. **Peldrin** was one of the Oxgate families `BRIEF_window2_redo.md` told window 2 to keep spelled as it is.
2. **It makes new near-clashes of its own**: Gristmark and Gristlund; Cindershaw and Cindervale; Cairnwhir and Cairnstad; Lindenstrohm beside Lindrel, which it keeps. The endings repeat too: five -beck, six -knoll, five -by, four -bau, four -glen and four -whir. That is the same sameness it set out to remove.
3. **Many new surnames are puns on the person's job**: Slagthorne the scrapyard owner, Kegcombe the tavern owner, Barleyvale the baker, Trestleby the night yard conductor, Lanternby the night officer, Spineknoll the bookseller, Fendercott the car dealers, Weirbrook the water-district technician, Malzbeck the brewers. **walaby, 2026-12-18: "Keep the puns".** They stay.
4. **The German ones are plain German words**, not names: Tintenbau ("ink building"), Kiefernhaus ("pine house"), Eichenbau, Sattlerbau, Hammersbau, Zinnkranz, Hopfenfass ("hop barrel"), Ambossner ("anvil-er"). A German speaker would read them as jokes.
5. **Patricia Fenmere** takes the name reply 24 proposed for the county (Fenmere).
6. **Korean names**: Korean surnames are nearly all one syllable, so Seolgyeong and Seolhwan read as given names. Hwanbo is one letter from Hwangbo, a real Korean surname.
7. **Fixes add new facts**, which the brief allowed as "one fix" but which are still new: Tanya Muhlbachner as Gully's Wednesday and Sunday relief cook, Chief Walter Kettlesbach over all three engine houses, Caleb Rushglade as Oxgate Motors' finance clerk, Otis Trevelgan as the afternoon scale buyer. They are proposals. Its fix for the second bank tower (moving the extended-stay hotel's staff to Kettrel Valley Center) is overtaken: walaby keeps both hotels (2026-12-18, "Keep both"), Bidewell Suites in the Trust Building and The Arveld Rooms.

## Found beside it, in the game

- **The game's own name pool uses real surnames.** `mods/base/people/names.json` has 112 last names for the people it makes, among them Hollis, Okafor and Fenwick (which this reply renames in the lore), Abbot, Adeyemi, Arkwright and Ashby. walaby decided on 2026-12-18 that every surname in the setting is made up ("Made-up only", recorded in `BRIEF_window2_redo.md`). `mods/base/people/` is the Mac's lane. Not changed here.

## Not checked

- Whether the new surnames are real somewhere. Not searched. Gemini named ten it was unsure of. Halmquist, Furuquist, Lensgaard, Thornstad, Fjordalen and Skovdalen look Scandinavian enough to be real.
- Each age and address in the cast table against its source reply. Only spot checks were made (Meadowlark Elementary on the east side matches reply 19's check).
