# Road audit limits

Read values from the linked editions. All links marked opened were read through web search. Converted distances are measured. Class, speed, traffic volume, terrain, applicability and player impact are inferred. The map gives target speeds, with no separate design speed or posted speed inventory. Use 0.44704 m/s per mph, 0.3048 m per foot. Round up by 5 mph and clamp to available rows.

## Ohio DOT, Location and Design Manual, Volume 1, January 2020

[Opened PDF](https://ftp.dot.state.oh.us/pub/Districts/D08/3-21-25RecordsRequestCLE-275/2020-Jan-LD1.pdf#page=94).

- **OH 202-3**, §202.4.3, fig 202-3. Flat pavement. Maximum degree per 100 ft arc in minutes. Rural 25–70 mph by fives, 155, 113, 86, 68, 55, 45, 38, 32, 28, 25. Urban 20–70, 3263, 1760, 1050, 688, 462, 340, 47, 39, 33, 29, 26. Radius in m = 18000 × 0.3048 × 60 / (π × minutes). Three-point circle, with actual chord angle reported separately.
- **OH 202-1 / 301.1.4**, §202.2 fig 202-1. Tangent of allowable uncurved deflection = 60/V² through 45 mph, 1/V at 50 mph and above. Invert for taper metres per metre of lateral shift, using the larger of half the width change or half the lane change. Survey kink screen uses a 20 m chord or 5° turn. Recommended spacing between deflections 100 ft low speed, 200 ft high.
- **OH 203-1**, §203.2.3 fig 203-1. Maximum grade percent by class and terrain. Rows below start at 25 mph, freeway at 50, increments of 5. Terrain proxy is raw corner relief over a 500 m square, below 10 m, 10 to under 30 m, or 30 m and over. Base comparison before allowances such as 2 points for short grades under 500 ft on rural collectors, and conditional one-way downgrade allowances.

| Class | Level | Rolling | Hilly |
|---|---|---|---|
| freeway | 4 4 3 3 3 3 | 5 5 4 4 4 4 | 6 6 6 5 5 5 |
| arterial | 5 5 5 5 5 4 4 3 3 3 | 8 7 7 6 6 5 5 4 4 4 | 9 8 8 8 7 7 6 6 5 5 |
| collector | 7 7 7 7 7 6 6 5 | 10 9 9 8 8 7 7 6 | 11 10 10 10 10 9 9 8 |
| local | 7 7 7 7 7 6 6 5 | 11 10 10 10 9 8 7 6 | 15 14 14 13 12 10 10 |
| town arterial | 7 7 7 7 6 6 5 5 | 10 9 8 8 7 7 6 6 | 12 11 10 10 9 9 8 8 |
| town collector | 9 9 9 9 8 7 7 6 | 12 11 10 10 9 8 8 7 | 13 12 12 12 11 10 10 9 |
| town local | 10 9 9 9 9 8 8 7 | 13 12 12 11 11 10 10 8 | 15 15 15 14 14 12 12 10 |

- **OH 203-3/6**, §§203.3.3–4, figs 203-3 and 203-6. 20–70 mph by fives. Stopping distance ft 115, 155, 200, 250, 305, 360, 425, 495, 570, 645, 730. Crest K ft/% 7, 12, 19, 29, 44, 61, 84, 114, 151, 193, 247. Sag K 17, 26, 37, 49, 64, 79, 96, 115, 136, 157, 181. Eye 3.5 ft, object 2 ft. Sag headlamp 2 ft, 1° rise. K = length / absolute grade change in percentage points. A sharp joint has zero transition length. Sampling gives an estimate of smoothing. K comparison uses long-curve design values. Short curves need separate sight checks. The full break table in §203.3.2 fig 203-2 was unreadable. Use 1.75 points as a screen either way, 2.5 on eased streets. The 1.75 figure is the sag sight exception in fig 203-6, not a general break limit.
- **OH 201-5**, §201.3 figs 201-4/5. Stopped car, left 7.5 s, right or crossing 6.5 s. Longer gap plus 0.5 s per extra lane from left and 0.2 s per percent of upgrade above 3%. Distance = speed × gap. Compare open crossings with the stopped-car triangle for screening.
- **OH 301-2/3/4**, §§301.1.2 and 301.2.2–3. Rural freeway 12 ft lanes, 10 ft right shoulder, median 4 ft or 10 ft at six lanes under note D. Treated widths. Collector and local scenario 400–1,500 vehicles/day, 10 ft lanes through 45 mph, 11 ft above, 4 ft shoulder at low speed and 5 ft above 50. Rural arterial scenario 400–2,000/day, 11 ft lane at low speed, 12 ft from 40 mph, 6 ft shoulder. Urban curbed fig 301-4, 10 ft residential local, 11 ft commercial collector or arterial below 50 mph, 1 ft minimum without parking. At 50 mph and up use 12 ft and 8 ft on an arterial. Ordinary streets have 14 m total strip with 3.5 m lanes. The remaining width is a margin.
- **OH 4511.21 B**, [Ohio Revised Code, effective June 30, 2025, opened](https://codes.ohio.gov/ohio-revised-code/section-4511.21). Compare 25 mph municipal streets (B2), 35 mph through routes outside business districts (B3), 55 mph open roads (B5), 70 mph rural freeway (B14). Survey rounding allowance 0.5 mph.

## Wisconsin DOT, Facilities Development Manual

- [Opened 11-10 Design Controls](https://wisconsindot.gov/rdwy/fdm/fd-11-10.pdf), §5 August 15, 2025. §5.1.1.3 eye 3.5 ft, object 24 in. §5.1.4.1.1 prohibits uncontrolled intersections on state trunk highways. §5.1.4.1.2 rural decision point 14.5 ft from edge of mainline lanes. State status unknown.
- [Opened 11-25 Intersections at Grade](https://wisconsindot.gov/rdwy/fdm/fd-11-25.pdf#page=48), chapter dated November 17, 2025. §2.8.1.1 typical 75–105°, minimum 70°, maximum 110°. Inside curves table 2.8 typical minimum 75, 80, 85° by decreasing radius. Low-speed boundaries 3,000 and 2,000 ft, high-speed 6,000 and 4,000 ft. Use 50 mph break. Under 60° is the requested priority mark.
- Same chapter §2.2.2 table 2.4. Lower minimum reaction plus through-lane manoeuvre, zero queue. At 25–65 mph by fives, rural totals ft 130, 170, 220, 275, 335, 400, 475, 550, 640. Urban 110, 150, 195, 245, 300, 365, 435, 510, 590. Approach space proxy. Local screen uses stopping distance. [Opened 11-5 §5.3](https://wisconsindot.gov/rdwy/fdm/fd-11-05.pdf#page=12) gives no universal local or urban spacing. Track access uses the higher-class access principle in §5.

## Indiana DOT and AASHTO

- [Opened Indiana Design Manual 2013 chapter 305](https://www.in.gov/dot/div/contracts/design/Part%203/Chapter%20305%20-%20Horizontal%20Alignment.pdf#page=5), §§305-1 and 305-2 items 7–8. Avoid abrupt reversals and short tangents between same-direction bends. The 183 m survey screen borrows the warning-sign distance below.
- [Opened Indiana Design Manual 2013 chapter 48](https://www.in.gov/dot/div/contracts/design/Part%203/Chapter%2048%20-%20Interchanges.pdf#page=44), §48-5.02 February 2019. Single lane 16 ft plus 4 ft left and 8 ft right, total 28 ft. §48-5.04 January 2020, 5% desirable grade cap, 6% exceptional downhill. Ramps are in flight.
- [Opened Indiana Design Manual 2012 chapter 55](https://www.in.gov/indot/design-manual/files/Ch55_2012.pdf#page=29), §55-4.05(09), aim for 3 horizontal to 1 vertical to reduce barrier need. [Opened AASHTO Roadside Design Guide fourth edition, 2011](https://ftp.dot.state.oh.us/pub/Districts/D08/twebste1/AASHTO%20Roadside%20Design%20Guide%204th%20Edition.pdf#page=140), §§5.2–5.2.1 fig 5-1. Consider slope and height together and the hazard of the barrier itself. The plotted curve was unavailable. Survey screen uses a drop of at least 3 m and steeper than 3:1 over the 8 m blend. Water, pits and banks need separate site checks. No barrier warrant inferred.

## Federal Highway Administration MUTCD, 11th edition, December 2023

- [Opened chapter 2B](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part2b.pdf), §§2B.04–06 and 2B.09–12. R1-1 STOP, all-way plaque where applicable, R1-2 YIELD.
- [Opened chapter 2C](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part2c.pdf), §§2C.06–07 table 2C-4. Use 10 mph difference for advance curve review. Advisory speed estimated from flat radius. Applicability depends on traffic and class. Reverse warning below 600 ft tangent, turn at advisory speed ≤30 mph. §2C.35 table 2C-3 W3-1/W3-2/W3-3 when control is hidden. §2C.41 W2-4 T and §2C.24 W14-1 dead end are optional.
- [Opened part 4](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part4.pdf), §4C.02 above 40 mph affects volume warrants. §4D.05 two through faces. §4D.06 table 4D-2 visibility ft at 20–60 mph by fives, 175, 215, 270, 325, 390, 460, 540, 625, 715. Approach speed proxy. A single post may carry multiple faces.
- [Opened part 8](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/part8.pdf), §§8B.03–04. Passive public crossings use crossbuck and normally YIELD. Active gates are a separate treatment. Rail checks compare open and deck spans.

## Game and survey limits

Local files read from revision 7105611ec. core/city_shape.gd, core/square.gd, core/city.gd, core/junctions.gd, core/ways.gd, core/districts.gd, core/earthworks.gd, mods/base/scripts/ambient.gd, mods/base/scripts/crossings.gd, mods/base/ways/ways_look.json, mods/base/districts, mods/base/blocks, tools/check_ways.py, tools/make_region.py. No web URLs for local files.

- Game joins within 1 m, corner height tolerance 0.05 m. Unjoined ways need 5 m separation by check_ways. Only ramps join motorways. 150° through-arm test. Grid streets ease over 14% at each end of the 86 m change. Way level strip extends 3 m, then 8 m blend or 2 m for cuts. Deck rules B6–8 include 8 m minimum carry at an approach. A model may supply rails. Signal phases use key equality. Grid stop rule needs two paved blocks and equal rank. Crossing looks govern paint.
- Survey screens, inferred. More than four arms, opposite T legs within 180 m, crossing within 1 m vertically, rail clearance below 5 m, different ways within half the narrower width over at least 5 m with ≤5° divergence and ≤1 m height difference. End gap 1–60 m at similar height, excluding the same route and joined arms. 75 m marker search, 100 m block plus 3 m edge allowance. 40 mph selects fast crossings. Inside-curve tests start at 1° deflection. Class proxy uses a street-making block within one cell, avenues and main streets as town roads, high rank or ≥22 m/s as arterial, other country roads as collectors, streets and tracks as local.
- Sight uses 4 m or finer grade intervals and 5 m plan steps. First hidden target within the stop distance gives an upper bound on clear view. Advance device estimate 10 m back, 1.8 m high or 4.5 m for a signal. Signs inferred from scripts. Severity and work size are design judgements.
