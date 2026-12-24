## MEND — The roof check can lose several fixes and still pass

`tools/check_roof_solids.py:64,123–126,157`

I removed the new solids in memory and repeated the committed check.

| Solids removed | Places off | Result |
|---|---:|---|
| None | 139 / 3,923 | PASS |
| Both skylight boxes and sign backing | 187 / 3,923 | PASS |
| Front and rear copy-shop kerbs | 193 / 3,923 | PASS |
| Pizza roof | 909 / 3,923 | FAIL |

The 5% allowance hides complete losses of several pieces this landing fixes.

**After a mend**, remove each of the seven boxes separately. Each removal should fail a check of that piece.

## MEND — The pizza flue still lets a player through

`art/oxgate_college_shops.py:197`  
`art/oxgate_college_main_hall.py:105–110`

At local `(11.0, -4.8)`, the drawn flue reaches 8.30 m. The highest solid is the roof at 5.88 m. That leaves **2.42 m of visible flue without collision**. Its cap is 1.24 m across.

This existed before the landing and remains on the newly repaired roof.

**After a mend**, check that a player cannot walk through the shaft and that a downward probe meets the cap.

## NOTE — The helicopter check accepts an eight-centimetre error

`tools/heli_land.gd:575–590`  
`DEVLOG.md:85676`

I reproduced 65 sampled tops and 14 flat landing places from the committed mesh. The three flat pizza-roof places pass all 25 support probes even with the old solid, because the scan accepts differences under 10 cm. It also needs only one matching probe to clear a flat place.

The separate skid check uses 5 cm and can catch the original sinking. The scan alone cannot establish that every flat place is properly supported.

**After a mend**, put the old pizza solid back in the test. All three affected flat places should fail the support scan.

## NOTE — The bookshop fin has another unsupported cap

`art/oxgate_college_shops.py:114–115`  
`DEVLOG.md:85683`

At `(-16.9, 9.9)`, the drawn cap reaches 9.73 m and the solid ends at 9.60 m. Four grid samples miss by 13 cm. The backlog mentions the canopy and coping but leaves this separate cap unlisted.

**After a mend**, check the centre and projecting edges of the 0.62 × 1.84 m cap.

## NOTE — Different releases can disagree about where the roof is

`core/mod_loader.gd:263–290`  
`core/main.gd:6542–6552`  
`tools/heli_land.gd:103,160–165`

The changed model is covered by the mod comparison. A mismatch produces a warning and permits play to continue. A guest with the previous model consequently has an 8 cm lower pizza roof and a 1.00 m lower solid at the skylight centre. The guest landing test visits three places, none of them these shops.

**After a mend**, compare host and guest landings on college_a4, including a guest one release behind.

## CHECKED — All seven intended solids reached the shipped model

`art/oxgate_college_shops.py:122–123,156–158,192,196`  
`art/data/oxgate_college_shops.json:2–6`

I compared the committed GLB with its parent triangle by triangle. All seven boxes are present. Their measured tops agree with the picture.

| Piece | Previous solid | New solid |
|---|---:|---:|
| Pizza roof | 5.80 m | 5.88 m |
| Skylight centre | 4.40 m | 5.40 m |
| Front and rear kerbs | 4.80 m | 4.94 m |
| Side kerb | 4.80 m | 4.935 m |
| Sign backing centre | 4.078 m | 5.35 m |

The reported improvement from 27% to 4% is borne out by 1,044 falling to 139 misses among 3,923 samples.

**After any rebuild**, repeat these height measurements and compare the drawn surfaces again.

## CHECKED — Door clearance and added cost

`art/oxgate_college_shops.py:82–89,138,150–153,173,183–185,200`  
`mods/base/blocks/oxgate_college_a4.tscn:53–57`  
`mods/base/maps/region.json:192`

All seven exterior doors and five interior openings have clear central passages for the 0.70 m wide, 1.80 m tall player. The lowest added solid begins at 3.55 m. The building has unit scale and occurs once in the region map.

The landing adds 84 collision triangles, up 5.2%, and 4,536 file bytes. All 3,008 drawn triangles, four drawn surfaces, materials, embedded pictures and the far model remain unchanged.

**After any rebuild**, repeat the twelve clearance checks and confirm that the drawing cost stays unchanged.

## NOT CHECKED

- Live walking, climbing, stepping and helicopter contact.
- Actual host and guest prediction or correction.
- Godot import, rendering, Windows and frame cost.
- The whole-map `landsolid` and load-check results reported in the DEVLOG.

All measurements came from commit `3f4adca61` and its parent. No working files were used or changed.
