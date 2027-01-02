# The truck road keeps its direct line and widens between bridges

[Before](before.png) · [After](after.png) · [Camera](views.json)

The original truck road retains its full centreline, including the existing 200 m west bend. From west to east the new 4.25 m lanes and 1.5 m shoulders run to x −7350, from −6750 to −4350 and from −3850 to −1650. Both kit bridges keep their existing decks and banks. The route to the motorway keeps its old cut. The generated road and arm metadata now name the matching sections.

The first split failed the bridge, earthwork and cut checks. The corrected generator passed the bridge and arm checks, and the road, earth and ramp reports matched the baseline. WAY_SMOOTH and the quick section passed. Three live drives reached their pins with 300 health, on 34/34, 24/24 and 22/22 stretches respectively. The maximum offset was 2.13 m. The drives covered each widened section separately, eastbound. No continuous truck run or westbound run.

The in-game photos show the parent build label. The branch advances the label at commit. The whole-map WAYS, EARTH and RAMPS failures match the baseline. The quick section leaves K1, S2, D2 and A1 owed. Windows and guest checks were not run.
