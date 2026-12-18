# Reply 10 (the north door, Yard End, the arena, the west bank, the cemetery, the coke works), checked by Claude on the PC, 2026-12-18

## What was checked

- **Counts**: all 58 counted strings by script (signs, the fence sign, 48 lines). Every count and every letter count is right. Every line is 60 characters or fewer; two are exactly 60.
- **Rosters**: the truck stop covers all 168 hours (06:00 Meredith Mon–Fri and Daryl Sat–Sun; 14:00 Daryl Mon–Tue and Nadia Wed–Sun; 22:00 Caleb Mon–Thu and Hector Fri–Sun). Village Pantry, the bait shop, the self-storage office, the scrapyard and the lumber yard have no gaps in their hours either.
- **The standing rules**: American spelling throughout (checked by script). "The police" with no badge, and no prison or cells. No new towns: Stanehollow and Tolvermill are both in the game (`art/data/mill_*.json`, `tools/make_pharma_works.py`).
- **Reused people**: Mayor Malcolm Harnvik (reply 8), Warren Harnvik and the Brelks (reply 11) are the same people as before.

## Where it does not fit what is built

1. **The truck stop fits `oxgate_truck_stop` well**: four pull-through diesel lanes, a grill with six stools, drivers' showers and a 21 m truck scale (Gemini's "70-foot"). There are no charging pads for driverless tractors in the model. If they are wanted, they go in a later art pass.
2. **The scrapyard fits `oxgate_scrapyard`**: it has a tracked material handler with a hanging electromagnet, which is Tammy's crane, and a drive-on scale.
3. **The lumber yard**: the built `oxgate_lumber_yard` is the **Victorian quarter's lumber and coal yard by the tracks**, not the north door's. The town plan has a lumber yard in both places (`docs/towns/oxgate.md` items 5 and 165). Gemini's "timber by rail spur" fits the yard by the tracks. Two lumber yards in a town of 8,000 is hard to justify: **for walaby**.
4. **The self-storage** (`oxgate_self_storage`): the model has **120** doors of one size in three rows, and its office is a single story, 8 × 6 m. Gemini gives 94 units in three sizes, with Gail living in an apartment above the office. The words should change to fit the model.
5. **The sale yard already has a name in the game: Yard End** (`tools/make_oxgate.py`). The sale ring there is from 1921: a twelve-sided board building 14 m across. **The silo is the co-op's poured-concrete grain silo from 1924**, 24 m tall, with an elevator leg. It is not a stave silo that held silage. Gemini's use of it for sawdust can stay if it has been empty of grain since 1998.
6. **The arena** (`oxgate_arena`): a red-brick and limestone fieldhouse with a clear floor of 60 × 45 m and balconies. A regulation hockey rink is 200 × 85 ft (61 × 26 m), so it is 1 m too long for that floor. This matters only when the ice is built.
7. **The cemetery lodge** (an 1888 limestone gatehouse with a ledger office and wrought-iron gates) fits the sexton and his register. **The coke works' site** also matches the model: a 2.4 m chain-link fence with barbed wire, a padlocked gate and broken concrete footings.

## Names

1. **"Prairie Junior Hockey League" is a real league**: a Junior B league in Saskatchewan (pjhl.ca). It appears four times and must be replaced.
2. **Old farmers on new land**: reply 11 puts the Brelk Home Section on the east county road and the Durnock Creek-Bottom Place on a north-east county road. Here both families farm the west bank's bottomland. Either they also rent ground there, which should be said, or the west bank needs farmers of its own. There is an older slip too: Lester Durnock is 72 in reply 6 and 62 in reply 11.
3. **Surnames too alike to tell apart over a head**: Krelven, Krelk, Krelm, Krendik, Krevik and Krolvik, plus reply 9's Krelvik. Also Skervik, Skervold, Skolvik and Skolvard; Hrelk and Hrelvik; Trandock and Trandvik; Kolvard and Kolvik; Tolvard, Tolvik and Tolveld; Darnvik and reply 9's Darnock. Gemini itself flagged Drolden and Skervold.
4. **First names reused across the two replies**: Toby three times (Frelk, Marnock, Kolvik). Tessa, Owen, Devon, Vernon, Curtis, Hector, Nora, Wally, Caleb, Sonia, Renee, Tammy, Dennis, Greg, Chloe, Irene and Marissa twice each. This breaks no rule, but it blurs the cast.
5. "Beepis Cereal & Glass Works" (the arena's donor) is not a name in use. The company is Beepis; its works are Beepis Cereal Works and Beepis Glass & Bottling Works.

## Small holes

- **The arena** opens daily 06:00–22:30. On Saturday and Sunday nobody is in from 06:00 to 07:00 (Tessa starts at 07:00), and on Monday and Tuesday nobody is in from 22:00 to 22:30 (Tessa leaves at 22:00).

## Not checked

- Whether the new surnames are real ones. Only Gemini's word covers that. I searched for "Riverbend Lumber" and found no lumber firm with that exact name: the nearest is Riverbend Timber Framing, a different trade.
- Whether 3,200 seats fit the arena model's balconies.
- Where the yards stand against the north bridge: the north door's district has not been drawn yet.
