# West fields · row_2_1

[Before, from the air](before_middle.png) · [After, from the air](after_middle.png) · [West approach before](before_west.png) · [West approach after](after_west.png)

The old road ran 3,200 m from the west boundary to the state highway. The new one runs 4,049 m. It crosses x −8050 at z 3450, 300 m south of the old crossing. The two ends stay at z 3150. The fast truck route at z 4750 keeps its original line.

Two 3.5 m lanes with 0.3 m shoulders, 13.4 m/s. The 240 m and 210 m curves use the county's tangent arc generator. The road follows five rises and hollows on the ground grid. On the final climb a 1 m lift at station 3250 m fills a small dip. Without that lift the game's scan found seven turns. With it, the five turns occur at about 479, 1151, 2233, 2780 and 3491 m. The shortest spacing along the road is 547 m. The game counts three turns within a kilometre measured straight across the bend.

The [camera positions](views.json) are fixed in world space. The shots show the same ground before and after. The west camera now stands outside the moved road. [Bend](bend.png), [crest](crest.png) and [return](return.png) follow the new lane. [Lane cameras](seat-views.json). Buildings, homes, streets, bridges, ramps, rail and water were compared with the parent map. Only row_2_1 and 96 height samples changed.

## Checks

- The generator wrote the map. The quick south-west section and home checks passed on the first candidate. The quick section passed again after the final lift. The quick section leaves K1, S2, D2 and A1 owed.
- FOREST_STREETS passed. WAY_SMOOTH passed across 177 ways. Peak grade between reported road places is about 3.54%.
- Eastbound self-drive with traffic reached the pin 2.1 m away. The sedan covered 4,022 m, visited all 153 stretches, stayed within 2.16 m of the centre and kept 300 health.
- Westbound self-drive covered 4,022 m, visited all 153 stretches, reached the pin 2.1 m away and stayed within 2.18 m of the centre. Health stayed at 300. Both directions followed live traffic.
- The whole-map failures matched the baseline. WAYS flagged corners [4,−6] and [4,−5]. EARTH flagged the Branches and North Arrivals. RAMPS failed 54 of 60. SCATTER reported three distribution failures on the first candidate.
- The separate traffic fixture on base:city failed its off-ramp test. The car completed all four ramp stretches and waited 25 seconds at the give-way line, but failed to reach the avenue within the test. The same failure is recorded on main in the DEVLOG. This fixture has no West Fields road.
- The full section check passed R1, R3 and building clearance. R2 flagged seven junctions around West Ox Bridge, Farm Town Link, the park and Mill Street. Their arms are unchanged from the parent map. The new crossing at (−8050,3450) is absent from the fault list. The quick section and full section have different coverage.

The game pictures carry the test build label 0.1.1139. The branch advances the label at commit. Run `python3 tools/make_region.py` to reproduce the map, then `python3 tools/check_section.py country_south_west`. Run `tools/oxgate_drive.tscn` with the flags in its script, with and without `--reverse`. The seat views are from the windowed game on Metal. No Windows or guest run was made.
