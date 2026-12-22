# Checks red 20 sweeps or more (item 814)

Counted by script from the 86 whole sweeps saved on Sherry, 2026-12-07 to 2026-12-22 09:56:20 (newest build 840cf3bc0). A carried or skipped verdict is not counted. The history itself stays on Sherry.

16 checks.

| Check | Red in a row | Core | Red since | Last passed at | Why, newest run | Named in NOW.md |
|---|---|---|---|---|---|---|
| `lines` | 86 | no | 2026-12-07 | never in the saved sweeps | 0 lines match ^LINES: PASS, 1 wanted; LINES: FAIL: kept; holes; mouth; unchanged above; cost | 553, 601, 648, 657, 673, 676, 708, 710, 733, 797, 798, 800, 801, 802, 807, 816, 819 |
| `lanes` | 86 | no | 2026-12-07 | never in the saved sweeps | 0 lines match ^LANES: PASS, 1 wanted; LANES: FAIL (236 things in lanes over 9040 squares; biggest: Street of base:estate at square (17, -26) at (1686, -2599); and 143 at a lane's edge, 2 low over) | 647, 659, 677, 708, 733, 776, 806 |
| `landsolid` | 86 | no | 2026-12-07 | never in the saved sweeps | 0 lines match ^LAND_SOLID: PASS, 1 wanted; LAND_SOLID: FAIL (66 places, 912 m2 not solid, over 1057 squares; biggest: base:oxgate_flats_bottom_1 at (-7933, 9587)) | no |
| `helland` | 86 | no | 2026-12-07 | never in the saved sweeps | 0 lines match ^HELLAND: PASS, 1 wanted; HELLAND: FAIL (32): branches_w1_flank roof solid; branches_w1_flank roof; branches_w1 roof solid; branches_w1 roof; branches_w2 roof solid; branches_w2 roof; br | no |
| `crowd_cap` | 86 | no | 2026-12-07 | never in the saved sweeps | 0 lines match ^CROWD_CAP: PASS, 1 wanted; WALKABOUT: FAIL (1) | no |
| `arrive` | 86 | no | 2026-12-07 | never in the saved sweeps | 0 lines match ^ARRIVE: PASS, 1 wanted; ARRIVE: FAIL (5) | 648, 656 |
| `junctionsolid` | 75 | no | 2026-12-09 | c60e32b84 2026-12-09 | 0 lines match ^JSOLID: PASS, 1 wanted; JSOLID: FAIL (1 of 4): file: the same solids as built live | no |
| `sound_files` | 59 | no | 2026-12-11 | d0ed08671 2026-12-11 | 0 lines match ^SOUND_FILES: PASS, 1 wanted; SOUND_FILES: FAIL | no |
| `ahead` | 59 | no | 2026-12-11 | d0ed08671 2026-12-11 | 0 lines match ^AHEAD: PASS, 1 wanted; AHEAD: FAIL (5 of 112): city 60 @60 A7 cost; city 95 @60 A7 street; city 95 @60 A7 cost; city 130 @60 A7 cost; country 60 @60 A7 cost | 537, 553, 775, 812 |
| `flybys` | 38 | no | 2026-12-15 | 944c4e67f 2026-12-14 | a line it must not print: FLYBYS FAIL: no plane touched land, a building or water but those chosen to (10 did) | 804 |
| `twocopy` | 35 | no | 2026-12-15 | cb1f1b28c 2026-12-15 | 0 lines match ^RESULT: PASS, 1 wanted; RESULT: FAIL | 802 |
| `squarejoins` | 28 | no | 2026-12-16 | 10a904657 2026-12-16 | 0 lines match ^SQJOINS: PASS, 1 wanted; SQJOINS: FAIL (56) | no |
| `places` | 27 | no | 2026-12-17 | 9d6e034ad 2026-12-16 | 0 lines match ^PLACES: PASS, 1 wanted; PLACES: FAIL (3) | 659, 689, 789, 790, 791, 794, 795, 796, 797, 798, 806 |
| `check_earth` | 26 | no | 2026-12-17 | 01357bd38 2026-12-17 | 0 lines match ^CHECK_EARTH: PASS, 1 wanted; CHECK_EARTH: FAIL (61 verdicts, 12 earthworks) | no |
| `cartable` | 24 | no | 2026-12-17 | 502f003a0 2026-12-17 | 0 lines match ^CARTABLE: PASS, 1 wanted; CARTABLE: FAIL (1): C2 | no |
| `contributing` | 21 | no | 2026-12-18 | 046830b85 2026-12-17 | 0 lines match ^CONTRIBUTING: PASS, 1 wanted; CONTRIBUTING: FAIL (90) | no |
