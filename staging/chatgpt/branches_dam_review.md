# The Branches at Damhead • siting review 544

**Missing from this proposal.** There is no agreed relocation, surveyed hillside, railway alignment, five-road layout, structural assessment, floor plan, resident access policy or frame-time result. No ground, model, station, spawn or reservation has changed. **Wait for walaby to review the plan before any build.** Even with time left, leave the current 16-cell hold alone.

## The choice from the street

Try the shape of an inhabited hillside. From below, one wide mass grows out of both banks. A dark opening at the bottom still gives the river somewhere to go. Higher up, a strip of warm light follows a train into the hillside. Homes step back in planted terraces until the roof joins the tree line. No legs under a suspended slab. Keep the old concrete visible beside the turbine hall and in section. If the silhouette needs a label to explain where land ends and the building begins, that is fine. If it needs a label to explain that it is a dam, the old work has disappeared too far.

At the crest, a visitor can arrive by train, buy groceries, look out across the water and ask about a home. The station stays public. The lift lobby marks the change to residents' space. Someone coming down for the harvest festival is heading to Tolvermill. Those waiting for a train should have something to do even before a player turns up.

## What survives from the existing brief

- [Site and rings](../../art/map/README.md#forest-arcology--future-site-hold). Keep the old reservation centered at (4450, −2750), south of Lake Road. The proposed dam centre is 3.33 km away. Both are options until the site decision.
- [Damhead](../../docs/towns/damhead.md). The working history includes the 1913 flooding of Lower Street. Keep the old town's view of the reservoir, the outlet, the service approach and the sense of a wealthy Midwestern lakeside town in the study. The fate of individual pieces of the earlier lore is open.
- Lowest levels contain plant tended by machines. Retain Downtime's earlier role in construction. The public station includes shops, a visitors' area and a housing office. The Lake Line passes through. Homes and the roof forest and pond above the station are for residents.
- Each residential ring has an atrium, a small clinic, a grocer, a school room and places to sit. Put the hospital and great hall beside central fast lifts. Give the rings distinct daily lives without putting essential services at opposite ends of the building. The two-ring test could put a winter garden on one and a repair workshop on the other. Names, number of rings and the means of becoming a resident are open.
- The original five roundabouts need five useful destinations. The [current road](../../tools/make_region.py) reaches the east apron and stops. A commuter loop on dry land would need a separate drawing. Do not invent five roads or route traffic across the crest to rescue the idea.

## Three precedents and their limits

1. [ACROS Fukuoka’s Step Garden](https://www.acros.or.jp/english/floor/stepgarden.html) carries the park up a succession of planted roofs with separate outside access. Bring the banks up the sides of the first two terraces. Test the silhouette with trees hidden so that the mass still meets the earth.
2. [Habitat 67](https://www.safdiearchitects.com/projects/habitat-67) gives stepped homes terraces and continuous pedestrian streets. Short, offset runs of front doors around each atrium would break up a uniform façade. Try getting from the farthest front door to a clinic with no change of lift.
3. [Oslo Opera House](https://www.snohetta.com/projects/norwegian-national-opera-and-ballet) makes the waterfront approach and roof a public destination. Here that walk ends at the station overlook. A visitor can see the lake without trespassing into the residents' forest.

These precedents inform appearance and circulation. None establishes whether housing could be supported by this dam.

## What the section measures

The [existing model](../../art/damhead_outlet.py) is centred on (6400, −5450), downstream in positive z. The span is 160 m. A 9 m road has its top at 34.35 m. The reservoir is at 30 m. The face falls to the toe 92 m downstream. Keep the outlet and east turbine hall legible. Space occupied by a solid shoulder in a sketch still needs checking against both.

| Trial level | Elevation | Design assumption |
| --- | ---: | --- |
| Station floor | 34.35 m | Approach from crest level. Rail centre 55 m downstream at (6400, −5395) |
| First residential floor | 49.59 m | One 15.24 m station hall |
| Second residential floor | 64.83 m | First 50 ft ring, central services beside lifts |
| Forest, two rings | 80.07 m | 50.07 m above the lake, excluding trees |
| Forest, five rings | 125.79 m | Height comparison only |

At this test height the hospital can be central to the residential rings at their shared floor. Check actual walk times and lift waits from both ends. A midpoint on paper alone says little about a child's trip to school.

The [Lake Line sketch](../../art/map/layout.json) joins (−240, −480) to (7920, −5200). Sum the two plan distances via each candidate. Straight through is 9,426.77 m. Via the reserved centre is 9,458.22 m. Via this station is 9,793.62 m, **335.40 m longer than via the reserve**. The station sits roughly 930 m off the direct line. The line is proposed. Neither calculation includes train curves, vertical approaches, tunnels or switches.

## Review order

1. **Walaby reviews the valley silhouette and section first.** Compare station alone, two rings and five. My recommendation is two with a continuous shoulder on each bank. Reject the dam option if it erases the town's landmark.
2. **If the idea survives**, study the west and east railway approaches, machine access, five branches, views from the town, lake and downtown, and what would become of the previous site. Keep the old hold until walaby separately releases it.
3. **Only after direction and the appropriate build permission**, try one PC-side study of the join with one bank. Check the train, outlet and crest against it. Then one seamless route from public platform to overlook and one residential street. Include guest access and a failed entry that leaves a route back.
4. **Before repeating anything**, compare approaches by road, rail and air with the original area. [Godot visibility ranges](https://docs.godotengine.org/en/stable/tutorials/3d/visibility_ranges.html) support substituting a single distant mesh for a group. Test a single silhouette from town, visible terraces at approach and active interiors close by. Record worst frame, typical frame, draw calls, streaming stalls and guest corrections. Do not allocate every resident a running body. No cost saving has been measured.
