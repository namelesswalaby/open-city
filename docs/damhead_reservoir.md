# Damhead reservoir · the valley before the town

**Item 686 · first playable terrain pass**

![Measured outlines of the old and new lake, with the protected inlet and access roads](damhead_basin.svg)

The blue shore is sampled from the running region. The dashed line records the previous lake. The town can now follow the terrain. The dam, its intake and both walks remain in place. The architectural connection to The Branches is still open pending Gemini’s study.

[View across the basin](../pictures/damhead_lake/Rim.jpg) · [From the headwater](../pictures/damhead_lake/Head.jpg) · [East shore](../pictures/damhead_lake/Shore.jpg) · [Rain](../pictures/damhead_lake/ShoreRain.jpg)

| View | Original | New | In rain |
| --- | --- | --- | --- |
| Branches tower | [Clear](../pictures/damhead_lake/OriginalTower.jpg) | [Clear](../pictures/damhead_lake/Tower.jpg) | [Rain](../pictures/damhead_lake/TowerRain.jpg) |
| Above the old promenade | [Clear](../pictures/damhead_lake/OriginalEast.jpg) | [Clear](../pictures/damhead_lake/East.jpg) | [Rain](../pictures/damhead_lake/EastRain.jpg) |

## What changed

- The [region generator](../tools/make_region.py) now uses [the same six arms](../tools/make_town_plan.py) as draft 3. [The basin compiler](../tools/damhead_lake.py) adds a 90 m inlet to P1 and keeps the old southern cells, including the whole outlet square. It blends back to the old grade within 65 m of that protected area. In the rest of the valley, the cut reaches a bed at 18 m under the 30 m surface.
- The northern country road curves around the headwater. Its east junction moves 200 m east. The service road, roundabout and P1 link stay. Upper Street, the promenade, the terrace and three local roads are off the live map. Their assets remain available.
- The former beach proposal is 5.59 m underwater. The old promenade and terrace centres are 7.85 and 12 m underwater. The actual start on the Plat is unchanged. No replacement beach, house, bridge or town street has been chosen.

## How the shore is checked

Each affected 100 m square stores a 21 × 21 grid of signed decimetres, including its shared edges. The terrain worker receives the same grid as the main thread. The rendered sheet is clipped to triangles sampled from the bed at 5 m spacing. The distant shore uses those triangles too. Point queries check the final ground, including roads and earthworks. The original intake still supplies its own sheet. Other water bodies keep their existing representation.

The [survey](../tools/damhead_survey.gd) sampled the final region at 213,351 points on a 5 m grid. The [independent comparison](../tools/check_damhead.py) checks exposed lines and round ends every 10 m or less, then checks measured crossings in the other direction. The original basin missed 1,016 of 2,045 probes. The new one missed none. The largest difference over 2,368 crossings was 0.99 m. The survey found one connected pool. The figures describe the sampled shoreline. They exclude the retained southern shore, its blend and the P1 inlet. Across the protected rectangle, 6,908 samples of height and water level matched the old map at the recorded precision.

Run from the project root with Godot on the path. Keep the first survey under a different name when comparing builds.

```text
godot --headless --path . res://tools/damhead_survey.tscn -- --solo --map=base:region --no-capture --seed=544 --rule=base:traffic=0 --shore-file=res://.test/damhead.csv
python tools/check_damhead.py .test/damhead.csv
```

For a direct comparison add `--before .test/previous.csv` to the second command. Retain the matching `.pins` file.

---

## Item 685 · original design and survey

**Shape the lake first.** Keep the dam, the upper walk and the inlet reached from public parking. Begin the winding valley north of those shores. Let the finished slopes, coves and dry benches determine Damhead’s roads, buildings and beach. The old roads in the drawing show where the land will change. They have no claim on the new waterline.

## Bring the dam into the public walk

Make the historic dam the lake entrance to The Branches. Coming from West 1, let the planted upper walk open onto the existing concrete apron. Carry a line of low warm lights and a brass handrail to a small lookout on the downstream side. Give visitors a clear view across the reservoir in one direction and down the stepped face toward the river arch in the other. Continue on foot toward the rowing bank. Keep the working face visible from below and reserve access to the intake. A single interpretive panel here could tell the story of the drowned town without putting a storefront on the crest.

The [town history](towns/damhead.md) dates the dam to 1913. The [West 1 rim](../art/branches_shore.py) already ends at its west apron. The [outlet scene](../mods/base/sets/damhead_outlet.tscn) belongs to the permanent water mesh, with a 16 m radius cutout at (6400, −5520). Keep it independent of streamed towers. Let the shared walk, lighting and views connect the two eras. Confirm sightlines and a protected working route in the game before extending the walk.

![Draft 3 over the current shoreline and road centres](damhead_reservoir.svg)

## What stays and what moves

The blue outline is the six arms in [the agreed town drawing](../tools/make_town_plan.py). The survey compares `city.height` and `city.water_at` at 12,648 points on a 20 m grid from x 5450 through 8150 and z −7110 through −5270. Of those, 3,319 had land below the 30 m lake. The grid is for orientation only. Distances below use the nearest point on each line segment, clamped to its ends, minus half the drawn width. Negative distances are inside a drawn arm.

| Place in world metres (x, z) | Current ground, m | Draft distance, m | Design consequence |
| --- | ---: | ---: | --- |
| Upper walk west (6205, −5458) | 36.01 | +34.9 | Retain the existing waterfront and path levels. |
| Upper walk east (6296, −5464) | 34.00 | −50.4 | Cut off the round end of the draft arm before the dam. |
| Boathouse square centre (6500, −5500) | 26.00 | −60.0 | Protect the dock, dry bank and launch channel as a unit. |
| Path from P1 (6767.7, −5580) | 30.40 | +216.3 | Preserve the inlet. The path today ends on dry stone with water a few steps ahead. |
| Proposed beach start (7540, −6031) | 103.66 | −29.4 | A raw cut would put the start in the lake. Choose dry sand after grading. |
| Promenade centre (7500, −6000) | 97.70 | −41.3 | Find a continuous public path after grading. |
| Terrace centre (7500, −6100) | 98.65 | −103.8 | Retire the old road and house placements. |

**Order of work in the northeast section**

1. Save the old placements as the comparison baseline. In a reversible map build, lift the promenade, terrace and Upper Street placements, their pads, local streets and obsolete junctions out of the area being graded. Retain the reusable buildings in the asset library. Keep the boathouse and the outlet functioning. Strip any displaced road cuts before shaping land.
2. Start with the six arms and the southern exceptions below. Rebuild slopes, drainage and the dry shore without bending the lake to accommodate a property, bridge or existing road. The regional map currently starts on the Plat. The beach coordinate is a proposal and can move.
3. Walk the contours. Locate beach, promenade, historic centre, homes and access on the terrain that works. Then compare a road around the headwater with a crossing. No bridge is assumed. Reconnect through traffic and the service spur only when the terrain is known. The segment of the north country road in the new lake can move. Preserve the network at the section boundary.
4. Keep a temporary through route to P1 and the outlet while developing. The present five-arm turn, link and service road serve the tested 602 route. They may be replaced together. Remove obsolete directions and move the drive test to the replacement in the same playable change. Rerun both drives and walks before publishing it.

**Protect the south.** Freeze the current terrain, water footprint and levels in x 6100–6880, z −5640 to −5425, including both sides of the present shore. Extend that protection to the entire outlet cell, both existing works (`damhead_outlet`, `damhead_rowing_bank`), the boathouse and every upper-walk test point. The protection applies to dry ground too. Capture the actual old bed and outline before replacing the basin. Never derive them from the coarse grid pictured above.

**Join the two shapes.** Blend over the next 160 m north of the protected strip, widening at the two ends as necessary. Keep an open channel from the inlet to the main pool. At x 6768 the north side of that strip falls in the gap between draft arms. Draw a short connector there, from the preserved inlet toward (6760, −6060), narrowing to roughly 90 m before it meets the main channel. Do not create an isolated pond or keep the whole old basin under the new one. Outside the marked exceptions the six original arms control. The present terrace road along x 7550 cuts across an arm, as does the north country road at x 7950 near z −6900. Both appear on the comparison drawing for removal or relocation. The connector and dry land need a finer survey before siting anything.

## A lake in the map

Use one record in the existing `waters` array. Keep `name`, `level`, optional `color` and `outlet`. Give shaped water an `arms` array of `{w, run}` in world metres. The six widths are 320, 170, 150, 140, 130 and 110 m. Use a single source shared with the town drawing. A lake has its own level, here 30 m. Rivers continue to use their current rule. The existing outlet remains `{"cell":[64,-55],"set":"damhead_outlet"}`. Keep legacy `cells` for unchanged bodies such as the Sump. Reject ambiguous records with two footprints, nonpositive widths, short runs, invalid coordinates, outlets outside their lake or overlapping bodies at different levels.

1. Compile the union of the round-ended arms once per map load. For a query point, take the smallest point-to-segment distance minus the segment radius. Clip against the agreed bank corrections and the surveyed south edge. Store the corrections with the map as ordered inclusion and exclusion polygons with shared endpoints. For the retained zone the old outline replaces the draft exactly. Keep one final footprint for terrain, rendering, physics and map views.
2. Index the affected segments, bank polygons and clipped surfaces by 100 m square, with a neighbour margin for terrain normals. This is a lookup accelerator. A corner of a touched square can still be dry. Use identical boundary rules on both sides of a seam and precompute immutable data before starting terrain workers.
3. In the generator, remove the old bowl only where it is being replaced. Shape a continuous height field with a zero crossing at the shore, a gently sloped beach, a deeper channel and higher banks blending into the valley. Restore dry land in abandoned lobes. Constrain the surface to 30 m at the edge. Sample the same bed for visible ground and collisions. Refine triangles along the bank until shoreline error is under 3 m. Retain exact old heights inside the protection, blend only outside, then apply existing works and road grades. Fail the build if they dam a channel, flood a dry route or leave a sheer exposed sheet edge.
4. Generate a single clipped water surface per lake split at shared square boundaries. Clip joined arms once to avoid overlapping faces. The outlet cell is still cut by the existing intake geometry, with its persistent sheet in the city. Never cover the intake with a second quad. Water beside dry land must have the same edge in the mesh and depth tests.

## Readers that must agree

| File | Change for a shaped lake |
| --- | --- |
| [tools/make_region.py](../tools/make_region.py) | Replace the reservoir cell selection and bowl shaping together. Check road grades, bridge clearance, rail and earthwork queries against the compiled shore. Generate a narrow survey band and a baseline for the protected south. |
| [core/city_shape.gd](../core/city_shape.gd) | Compile the shaped records alongside legacy `_water_of`. Preserve ordinary water and share the immutable index with square builders. |
| [core/square.gd](../core/square.gd) | Provide a single base-level query at x,z for both square and city. Make `water_at` combine it with held sheets. Keep `water_of(k)` only for broad selection. Replace point decisions in land, scatter, roughness and threaded ground samples. No recursive call from height to depth. |
| [core/city.gd](../core/city.gd) | Use the same base query inside `water_over`, keeping dry boxes, underground rooms, held sheets and the bed check. `water_depth_at` stays derived. Replace full-square lake quads and audit distant ground, colour and edges. |
| [core/held_water.gd](../core/held_water.gd) | Retain local boxes and priority. Do not register the lake as a held box. Verify a mill pool and a dry room still work over both map types. |
| [core/buoyancy.gd](../core/buoyancy.gd) | Continue sampling surface, bed and sealed volumes at each hull point. Verify shallow edges, a launch from the rowing cut and spawn-depth probes. No independent lake approximation. |
| [core/earthworks.gd](../core/earthworks.gd) and [core/ways.gd](../core/ways.gd) | Feed the shaped bed into cuts and fills in both terrain paths. Keep the outlet, rowing bank and dry approaches fixed. Use actual intersection points for bridge ends. |
| [core/baked.gd](../core/baked.gd) | `MAP_PLACES` already includes `waters`. Bump the ground format for the algorithm change. Include clipped data and neighbour dependencies in per-square stamps even where the old scalar level is unchanged. Check cold, warm and stale bakes. |

## Test before replacing the basin

- First add a failing comparison against draft 3, independent of the new runtime distance code. Sample normal transects every 10 m on exposed banks and round caps, excluding documented masks and internal overlaps. Compare both directions so an old extra lobe also fails. Require one connected pool and no gap at seams, road crossings or the outlet.
- Walk both existing routes and run `--visit --visit-shore --visit-check` on the region, plus the P1 reservoir walk. Compare old and new heights and dry/wet results at the outlet, launch, upper rim and P1 path. Test boats, swimming, a submerged car, sealed rooms, held pools and the unchanged Sump. Compare server and client results and terrain build cost with the old lake.
- Check the northeast section, a dry start, any retained doors and all replacement approaches. Post matched views from the tower and the old promenade position in clear weather and rain. Repeat the route checks when the town returns. Make any exception to the 3 m target visible on the review map.

**Decision, December 19.** Walaby asked to start the reservoir and leave the dam connection open until Gemini’s study. The comparison above records the original proposal. The playable results are at the top of this page.
