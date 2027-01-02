# Road audit: what is wrong, worst first

Nothing in the game was changed. Codex measured 8,549 stretches of road at 7105611ec; the map file is the same on main today. Claude rechecked the items marked "checked" in the map data and the code. Nobody has driven any of it. Places are metres east, south.

![The worst spots](road_audit_map.png)

| # | What is wrong | Where | How bad | How sure | Mend |
|---|---|---|---|---|---|
| 1 | A traffic light gives green to all four sides at once | Oxgate, Main and the mile road (-4850, 7950). A second light, at (-8050, 7950), lets Market Road go together with Main, which it crosses | Crashes waiting to happen | Checked in the code and the map | Small. `signal_phase()` in `core/city.gd` compares corner numbers; it should compare directions, and Market Road needs a turn of its own |
| 2 | Fast junctions with no stop, no yield and no light | 129 country junctions at 45 mph: 54 where four or more roads meet, 75 where three meet | High: cars only slow if another car is already crossing | Checked. A separate count agrees on 126; the other three have a side street that count left out | Medium. Give one road priority at each: ranks in `tools/make_region.py`. Signs follow from that |
| 3 | Five roads meet at one point | (6350, 4750), where the Stanehollow road leaves, and (-750, -950) by the city centre, where four lanes also become two with no taper | Medium | Checked | Medium. `tools/make_region.py` |
| 4 | A curve made of long straight pieces, about 15 degrees at each joint | The reservoir road, (7965, -7650) to (8350, -6950) | Medium: you feel each joint | Checked | Small. More points on the curve in `tools/make_region.py` |
| 5 | 45 mph past built streets | Oxgate's Main from -7950 to -6350, and three roads round it | Medium | Speeds checked. That it feels wrong is a judgement | Small. Speeds in `tools/make_region.py` |
| 6 | Roads that stop at nothing | (-3250, 3150); two in Mill Town, (-6150, -6850) and (-6250, -6750); Old Highway by the map edge (-9740, -9920) | Low | Checked | Small |
| 7 | Steep banks with no rail | 49 places: 19 on Old Highway, the rest mostly on the lake roads and Quarry Road | Unknown | Not checked. Worked out from heights | Small, once seen in the game |
| 8 | Sharp crests, dips and steep climbs | First looks: (-6330, -7391), (2062, -1982), (2119, 1437), the ring at (677 to 733, -3336) | Unknown | Not checked. Codex's sums include the game's small random ground bumps, which may cause many of them | Medium to large, once seen |

Low value, leave for now: narrow shoulders (0.3 m, one setting), motorway lanes 3.5 m against 3.66 m, no sign found at 1,054 junctions that do have a waiting rule, 189 missing warning signs, three blocked views.

## Order

1. The light, now. It touches one file.
2. Oxgate's speeds and the reservoir curve.
3. The country junctions, **after** the three country corners are redrawn. Many of those crossroads go or move in the redraw, so setting priority first would be done twice. The 32 in the south-west, 10 of them with four or more roads, stay whatever happens and can be done any time.
4. The five-road points and the dead ends, with the redraw where they fall inside it.
5. One drive past items 7 and 8 before anyone mends them.

## Against the yardstick

- Curve radius at 45 mph: this survey first used 217 m (4% banking). Iowa's guide gives 179 m at 8%. The smaller one is used from now on.
- Blocks about a mile long: 62% here, 65 to 73% in the countryside research. It counted the ends of a road differently. Real places measured there run from 2 to 38%, so both say the same thing.
- Road length on the compass: 98% of the mile roads here, 96% there.
- Three-way share of junctions: 58% here, 52 to 58% there.

## Limits come from

State and national road guides, opened and listed with page and table in `road_audit_sources.md`: Ohio, Wisconsin and Indiana design manuals, and the national sign and signal manual. They are a yardstick for believable, not a rule for the game.

## Not checked, or someone else's

- No game run, no driving, no look at bridge models. Codex's crest, slope, bank and view results are sums.
- Not listed as new: the ramps, highway junctions, West Ox, the Circle, the Mega Mart entrance and the Road Stop exit, which are being mended. The highway thread's own count of 86 places where a road lies on a block's ground and 56 junction faults was not recounted.
- "No rail" on Oxgate's road bridges was a false alarm and is left out.

Full table: `road_audit_full.csv.gz`, 13,570 rows, 3,541 of them in areas being mended. One road setting can make hundreds of rows. Codex's own report: `road_audit_codex.md`.
