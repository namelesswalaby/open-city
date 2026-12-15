# Exit 204 • Road Stop 005 and the working stop

**What is missing.** No working pumps, food purchases or vehicle service at this stop. The drawing's wash and its queue, tall motorway sign and drainage basin are absent. The live parking arrangement differs from the drawing. The 16 accessible spaces labelled on the drawing cannot be identified in the live parking paint. Two road ends have outstanding fault reports. Nobody has demonstrated a complete visit as driver and guest. No site or feature approval follows from these notes.

**Owner's order, 14 December.** Walaby’s first, then Oxgate. “Make it a working stop with usable pumps, food and services”. The six-hour list is [below](#six-hours-of-work-under-the-current-lock). [The Branches](branches_dam_review.md) is for review only.

## Which plan we already have

Read the [original idea](../../docs/org/ideas.md), the three [roadside promises](../../mods/base/ads/walabys_tacos_wide.json), the reservation in Windows 284 at `50eedc6a`, then Road Stop **005**. The package contains the dimensioned site drawing, the earlier acknowledgement, the exported building and the route report. Review **005b** raised access and crossing concerns. The placement at [247f6670](https://github.com/namelesswalaby/open-city/commit/247f6670) came later. The [map notes](../../art/map/README.md#walabys-road-stop-exit-204) describe that placement. Preserve the distinction when reading either.

I compared the original package and access review against their delivery checksums. The store source, model and marker file match the delivered versions byte for byte. The original pump source also matches. The current canopy source simplifies the column construction. Retain it. The packaged box truck, ranch and fence are separate ideas. Neither a delivery job nor a herd is needed for the player to buy lunch.

### What changed on the ground

Site coordinates are metres, x east and z south. Checked against `47caf0a5`. The overall hold stays x 450–1450, z 5050–6250. The eastern and southern fields stay open.

| Place | 005 dimensioned drawing | Game data |
| --- | --- | --- |
| First phase | 600 × 600 m from (450, 5050) | 25 cells covering 500 × 500 m from (550, 5150) |
| Store centre | (750, 5475) | (800, 5500), **50 m east and 25 m south**, same north-facing building |
| Entry and exit | x 768 and 732 at z 5439 | x 818 and 782 at z 5464 |
| Fuel | Five canopies per row, 60 m between rows and adjacent centres | Two rows at z 5200 and 5300. Centres x 670, 730, 800, 870, 930 in each. 80 separate pump positions |
| Parking | 240 front including 16 accessible, 168 west, 144 east | 8 front, 272 west, 272 east. Both totals are 552. The game count assumes double-depth bays |
| Customer approach | One north entrance, 115 m of queue space claimed | x 765 from z 4750 to 5170. 197.7 m along the crossroad from the ramp junction at x 567.3. This is centreline separation only |
| Walk to store | Review flags a 29 m unprotected apron and suggests two protected paths | Two sets of ten stripes, centred at x 782 and 818, z 5430–5448. Last stripe centre to door is 16 m. Follow that gap on foot before judging |
| Deliveries | From east, south of store, apron z 5518–5560 | Road from (1550, 5600) ends at (1030, 5600). Dock centres (784, 5536) and (768, 5536) are west of the store centre after rotation |
| West wash | (516, 5464), 65 m queue | Centre 34 m west of placed cells, still inside the hold |
| Sign and water | Pylon (488, 5088), basin x 470–580, z 5560–5630 | Neither installed. Part of the basin would overlap the southwestern apron cell |

The review's second exit, raised walkways and mirrored docks were **suggestions**. Recheck them against the placed store before making any change. The original interior inset uses local axes. For the placed model use `(800 − local x, 5500 − local z)` in game axes. The [marker file](../../art/data/walabys_store.json) uses Blender axes, so its second coordinate already has the opposite sign. Do not flip it twice.

**How to reproduce the counts.** Read the `base:walabys_*` entries in [region.json](../../mods/base/maps/region.json) and the [generator](../../tools/make_region.py). Four paired fuel cells plus two single cells each carry eight pumps per canopy. Add the cell centre, Bay offset and Pump offset in the [paired](../../mods/base/blocks/walabys_fuel_pair.tscn) and [single](../../mods/base/blocks/walabys_fuel.tscn) scenes. Sorting the 80 resulting x,z pairs gives 80 unique positions. Each [parking block](../../mods/base/blocks/walabys_parking.json) paints two banks of 18 dividers, each 11.2 m long. That is 17 gaps × 2 banks × 2 depths × 8 blocks. The [front](../../mods/base/blocks/walabys_crossing.json) adds nine dividers one bay deep. Paint alone proves no parking manoeuvre.

**Evidence so far.** The package reported 205, 123 and 135 m clear routes on the isolated collision mesh and five clear checkout lanes. The integration handoff reported both front doors traversed in Godot. Neither tested a purchase. The [released check notes](../claude_ag/claims.md) record `tighten` road paint over the fuel cell at (768, 5158) and the rear apron at (1042, 5603). Those are separate from lane paint elsewhere. Confirm against the latest build before prescribing geometry. A vehicle queue, loaded turn and guest visit remain unmeasured.

### First measurements on the two reported faults

Both approach lines go **20 m into the placed cells**, of which **13 m** falls inside the area the test calls a block. The [test](../../tools/tighten.gd) samples the road surface across the lane width. Disabling a pavement ring does not change that check.

| Approach | Last clear sample | First overlap | Current end | First candidate to test in the map lane |
| --- | --- | --- | --- | --- |
| North, x 765 | z 5156 | z 5158 | z 5170 | z 5150, north cell edge |
| East, z 5600 | x 1043.49 | x 1041.56 | x 1030 | x 1050, east cell edge |

To reproduce on paper, take the last pair of points in each way. Divide the segment into `ceil(length / 2)` equal steps and include both endpoints. At every step sample the centre and ±3.15 m across. Count a point when both coordinates are strictly within 43 m of the cell centre (50 less [ROAD_HALF](../../core/square.gd) of 7). The north endpoint is in (8,52), the east in (10,56).

**Result per road, using just the final segments.** 21 overlapping points now, three after shortening by 12 m, zero after 13 m or 20 m. The 12 m case catches a one-metre error. These are static point counts, **not** 42 separate in-game faults. A 13 m trim sits on the test boundary. The 20 m candidate ends at the edge of the placed cell. Verify colour, height, turn-in and driving continuity across the join before adopting either. Check the drawn mesh in Godot, keep `--tighten-make=block` failing as designed and do not exempt a whole lot. No road or test changed.

### Godot checks on 15 December • 0da3c357

**Still missing.** Actual driving over each road join, unassisted walking on the streamed terrain, a second machine, changing traffic, actual doors moving and purchases. Neither the map nor any game code was changed.

**Roads.** In an isolated checkout, `godot --headless --path . -- --port=26451 --host --tighten --map=base:region` finished in 263.72 s of a 300 s limit. It returned process code 0 but the result was red. The last known good and first failing sweep of the wider check are [recorded separately](red_tighten.md). The two location-specific roads arrived at `247f6670`.

```text
TIGHTEN fault pavement/block at (768, 5158) [base:walabys_fuel]: way walabys_entry; block base:walabys_fuel (8, 52); 21 samples (42 m); whose: PC (the map: a way over a block's ground)
TIGHTEN fault pavement/block at (1042, 5603) [base:walabys_apron]: way walabys_service; block base:walabys_apron (10, 56); 21 samples (42 m); whose: PC (the map: a way over a block's ground)
TIGHTEN by kind and part: {"pavement/block":2,"pavement/line":18}
TIGHTEN: FAIL (20) pavement 20, water 0, rail 0, junction counts 0
```

The 21 samples at each approach match the calculation above. They are **seven sections with three points across each**, not 42 metres along the drive. The first overlaps are z 5158 and x 1041.56 rounded to 1042. Neither road should give a `pavement/block` result. Keep the other 18 line faults visible. The whole test expects `TIGHTEN: PASS`. Neither candidate endpoint has been driven or checked in the live map.

**Doors and services.** A headless Godot physics query used the placed store and single-canopy scenes at their map x,z coordinates on a flat reference plane. A standing capsule of radius 0.35 m and height 1.80 m was sampled every 10 cm or less, centre y 1.02 m. These are collision probes above the floor. They do not establish a continuous walkable surface. First load had 311 fixed and 77 roaming. Query time including engine startup was 5.34 s.

| Route | Length | Blocked samples |
| --- | ---: | ---: |
| West outer parking exit via (782, 5442) to (782, 5484) | 47.6 m | 0 of 478 |
| East outer parking exit via (818, 5442) to (818, 5484) | 47.6 m | 0 of 478 |
| Jerky, tacos, one checkout and back out | 106 m | 0 of 1,071 |
| Restroom corridor and both rooms | 105 m | 0 of 1,058 |
| Five till lanes x 790 through 806 in 4 m steps | 11 m each | 0 of 555 |
| Deliberately through the façade at x 800 | 8 m | 11 of 81 |
| Deliberately through the taco counter at x 776 | 5 m | 8 of 51 |

To repeat the customer path, start at (818, 5484). Go west to x 803, south to z 5492, west to x 781, south to z 5493, then west to x 776. Back out to x 781 before turning north to z 5484. Cross to x 790, go north through the till to z 5472, west to x 782 and out to z 5460. For restrooms start at (818, 5484), go south to z 5509, east to x 832 and south to z 5517. Each room is reached from that corridor on x 828 or x 840 to z 5531.

**Forecourt.** Straight body-box samples through one canopy, x 794.4, 800 and 805.6, found zero contacts in 723 probes. A deliberate path into a dispenser hit. At x ±1.90 m from those lane centres all 18 side probes clipped at centre y 0.95 m, none at 1.00 m. Use the actual vehicle and terrain height before judging. The rear dock centre lines were clear through the store model for a pedestrian. This says nothing about a truck's turning circle.

### Where you get out of a Borg in a full row

**Reproduced.** With all eight front spaces occupied, both choices of side for all six middle trucks put the player **3.20 m ahead of the vehicle centre**. The two end trucks each use their open side whichever side was requested. The player is able to get out. The surprising part is being placed directly in front while there is room beside the vehicle.

The [paint](../../mods/base/blocks/walabys_crossing.json) gives 3.00 m between centres. The [Borg](../../mods/base/vehicles/borg_220.json) is 1.98 m across the collision body. The [exit search](../../core/player.gd) tries ±1.90 m, with a radius of 0.35 m. A neighbour begins 2.01 m from the centre of our truck. The requested circle reaches 2.25 m, 24 cm into the neighbour. At the middle of the gap the circle has 16 cm on either side in body-box terms. Mirrors and opening doors still need a visual check.

First I tested boxes. Just 2 of 16 requested side points were clear. Then I used the actual [vehicle setup](../../core/vehicle.gd) and player exit function. The function tries the other side too, so **4 of 16 requests produced a side exit**. A stationary truck alone and one beside a pump at (800, 5297.6) both gave the requested side twice. A separate 1.50 m offset probe left a clear 6 m walking path on all 16 sides with each vehicle included in collision. The second load check returned 311 fixed and 76 roaming. The isolated vehicle probe took 5.50 s including startup.

**Smallest next test.** Keep the existing preferred side tests. Before falling back to the front, try a nearer side position only where the player clears **both** their own and the adjacent body. Reject the nearer point if a wall or another vehicle blocks the path. A fixed 1.50 m for every vehicle would be unsafe for wider models. Try an offset pickup, a wider car, a kerb, a garage wall and a guest before adopting any change. This result alone gives no reason to widen a lot.

<details>
<summary>Exact isolated vehicle reproduction</summary>

In an imported, isolated checkout of `0da3c357`, save the following as `actual545.gd` at the project root. After the load check run `godot --headless --path . --script res://actual545.gd` with a 60 s limit. It uses frozen vehicles, no terrain service and a fixed origin height. Rows 0–7 are the front spaces, 8 is the pump and 9 is the empty-lot control. The boolean after each vector is the separate nearer-path result. The original player logic stays intact.

```gdscript
extends SceneTree
class Fixture extends Node:
    var players:=Node3D.new()
    var city=null

func _initialize():
    call_deferred("run")

func run():
    var world:=Fixture.new()
    root.add_child(world)
    current_scene=world
    world.add_child(world.players)
    var player=load("res://core/player.gd").new()
    world.players.add_child(player)
    player.set_physics_process(false)
    player.set_process(false)
    var def:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/vehicles/borg_220.json"))
    def["id"]="base:borg_220"
    var vehicles=[]
    var fuel=load("res://mods/base/blocks/walabys_fuel.tscn").instantiate()
    world.add_child(fuel)
    fuel.position=Vector3(800,0,5300)
    for idx in range(10):
        var v=load("res://core/vehicle.gd").new()
        var at:=Vector3(789.5+3*idx,0.05,5442)
        if idx==8:at=Vector3(800,0.05,5297.6)
        if idx==9:at=Vector3(800,0.05,5410)
        v.setup(def,{"xform":Transform3D(Basis.IDENTITY,at)})
        v.name="Park"+str(idx)
        v.freeze=true
        world.add_child(v)
        v.set_process(false)
        v.set_physics_process(false)
        vehicles.append(v)
    await physics_frame
    await physics_frame
    var query:=PhysicsShapeQueryParameters3D.new()
    var cap:=CapsuleShape3D.new()
    cap.height=1.8
    cap.radius=0.35
    query.shape=cap
    var space:=root.world_3d.direct_space_state
    var side:=0
    var in_gap:=0
    for idx in range(10):
        var v=vehicles[idx]
        var results=[]
        for first in [-1.0,1.0]:
            var result:Vector3=player.exit_spot(v,first)
            var off:Vector3=result-v.global_position
            var outside:=absf(off.x)>1.0
            if idx<8 and outside:side+=1
            var open:=true
            for k in range(61):
                query.transform=Transform3D(Basis.IDENTITY,v.global_position+Vector3(first*1.5,0.97,k*0.1))
                if not space.intersect_shape(query,1).is_empty():open=false
            if idx<8 and open:in_gap+=1
            results.append([off,open])
        print("ACTUAL slot=",idx," west/east first and gap=",results)
    print("ACTUAL total=",vehicles.size()," side exits=",side,"/16 alternate open=",in_gap,"/16")
    quit()
```

</details>

## Drive the approach and test an exit

**Limits first.** This standalone study checks flat-ground clearance. It omits suspension, the vertical exit lift, engine recovery, moving traffic, guest play and purchases. The camera can hide the nearest roof. The kerbs are hard barriers here. Mirrors are visible, while the driving rectangle is the truck's 1.98 × 5.90 m body. The nearby pickups are test fixtures. Nothing in the study changes the game.

From a checkout with the exported models, run `python -B staging/chatgpt/stop_drive/build.py`. Open `.test/road-stop-drive/Walabys.html` in a browser. The one file works offline. [Source](stop_drive/build.py) uses only the Python standard library. The page runs its [geometry checks](stop_drive/motion.js) on opening.

- **Pumps.** Select South pumps, North pumps or West end. Switch on **Block centre lane** and press **Drive route**. A parked pickup must stop the straight path. The planner tests an alternate pair of opposite 12 m radius turns with clearance samples at most 6 cm apart. In all three starts the clear path changes lanes by 5.60 m and travels 23.92 m instead of 22.60 m. This tests the last approach, not a route from the motorway.
- **Store parking.** With both neighbours present, drive the route. Compare the current side request at 1.90 m with the 1.50 m trial. Use E to try the exit on foot, W and S to walk and A and D to turn. E returns to the pickup. C changes the camera. R resets the selected case.
- **What the distance means.** The front fallback is 3.20 m from centre. Half the collision length is 2.95 m, leaving 25 cm to the driver centre. The 35 cm radius overlaps the truck by 10 cm in plan. The study allows an existing overlap to decrease on the way out. The side trial has 16 cm of body-box clearance on both sides. Compare the earlier Godot result above before drawing conclusions about actual play.

The model export used here gives 25 solid boxes per canopy and 119 for the store. The scene data gives ten canopies, 80 dispensers and 317 paint marks. Cold start checks include a deliberate island strike, store wall, blocked vehicle, parking fallback, walking towards and away from the pickup and the two possible side offsets.

## What one good visit should feel like

Leave the highway after dark. Pull up in the Borg while a friend goes inside for tacos. See which pump picked up the truck and the amount going into its tank. If the truck moves, the meter stops. On the way out, get a damaged tyre fixed, or take the long wash lane. Guests should be able to split up and still agree on which vehicle was serviced and who paid. A closed or busy spot must leave another route open.

**Existing design first.** The wash and restrooms belong to 005. My additional suggestion is tyre service. [A working travel stop in Idaho Falls](https://www.loves.com/locations/id/idaho-falls/loves-travel-stop-idaho-falls-478) combines food, fuel and tyre work at all hours. Open City already shares tyre grip. No new tyre wear or hunger clock is needed.

### After the stage lock permits new features

These are separate, ordered proposals. Queue one thing at a time. The Mac owns logic and tests. The PC owns changes to appearance, terrain and placement. Start with the built coordinates. A move of the store, a second exit and redoing the parking are separate decisions.

1. **One real fill.** Start with the Borg 220 and one island. Keep tank capacity in vehicle data. Give the test car a partially filled tank. From a stopped vehicle choose the indicated pump, show the quote, meter and fill amount, and keep the result on that car through a driver change. Use a partial-fill option. The host verifies distance, driver, bay, capacity and occupancy at start and finish. A moving vehicle, full tank, duplicate request or interrupted fill cannot take a second payment. Stop and release on disconnect or removal. One quote and one committed amount. An unaffordable fill leaves both balances and fuel intact.
2. **A reason to come back.** The [fuel idea](../../docs/org/ideas.md) leaves normal consumption open. My proposal is opt-in distance use on player-driven cars, with free driving unchanged by default. Prove a drive lowers the level when enabled, returning to the pump adds exactly the missing amount, and an old save or absent setting remains drivable. Decide empty-tank recovery before allowing a car to strand a player. A meter with no downstream effect is an unfinished test.
3. **Lunch indoors.** At the marked taco counter (776, 5493), offer one hot meal. Apply a finite health gain through [heal](../../core/combat.gd) only to the buyer. Cap at max health. Refuse a wasted purchase. No resurrection. Try the same action from the wrong side of the counter. Add the jerky counter (803, 5492) separately, with a smaller serving, then check the route past the tills (798, 5472) and restroom entrance (832, 5514). Keep access open overnight. Do not charge a second time at the till.
4. **One useful service.** Start with a stopped car and reduced [tyre grip](../../core/vehicle.gd). Restore grip once. Show the driver the result. A good tyre costs nothing, body damage stays, and nobody else's car changes. The wash needs its own visible result on a dirty vehicle, room to back out, a queue clear of customers, and a route around a blocked bay. Measure the actual dirt state first. Never sell a wash that makes no visible difference.
5. **Scale to 80.** Key each pump by cell, bay and dispenser. Pick candidates in nearby cells only. A pair at (797.2, 5297.6) and (797.2, 5302.4) is 4.8 m apart. A 6.27 m pickup can span both. Prefer the explicitly chosen side, hold that choice until cancelled and reserve the car too. At the centre between two islands a 4.10 m clear lane leaves 0.685 m each side of the mirrors. A side exit tests a 0.35 m radius at 1.90 m from centre. Its outer edge reaches 0.20 m into the island in plan. Test on foot with the actual raised kerb and dispenser. Keep an in-seat option until getting out is proven.
6. **Make it lived in.** One nearby customer with an errand, a short wait, a meal and somewhere to go next. If a player blocks the till, switch lane or move on. Allow a companion to catch up. Do this only when it can be seen. No permanent processing for every parking bay. Keep this behind the working services.

For paid actions use the existing [economy](../../core/economy.gd) and a named stop till. Confirm the correct persistent player key. Money off moves nothing. Money on must conserve `sum_kept()`. Send only changes. Test simultaneous host and guest, wrong vehicle, late join, stream out and back, disconnect mid-use, duplicate completion and a world reload. Keep one deliberately failing case per check. Record actual script and frame times at approach, island and counter versus the same empty run, including the worst stall and update traffic. Recheck off-site cost. No performance result is claimed here.

## Six hours of work under the current lock

These are planning estimates for one person. They are separate from permission to ship features. Start with open failures. Record a commit and the evidence with every result. If playing blocks a run or somebody owns a fix, take the next independent measurement. Carry the missing run forward explicitly.

| Time from start | Work in order | Evidence to leave |
| --- | --- | --- |
| 0–45 min | Walaby’s north road. Check current `tighten` at (768, 5158), then all three samples across the road. | First bad and last good cross-section. Compare a shorter road end against the start of hardstanding and the ramp junction. Keep the failure control. |
| 45–90 min | Rear apron. Repeat at (1042, 5603). Trace the approach from the east to each actual dock. | Distinguish a drawn overlap from a blocked drive. Give the PC one proposed endpoint and the route it must preserve. |
| 90–135 min | Compare the 005 wash, sign and runoff areas to the actual cells. Check customer and freight movements separately. | Mark each collision or unused strip in metres. Record whether a queued wash car blocks the exit. Leave fields untouched. |
| 135–180 min | Trace one truck from the north approach through a centre island and an end island. Try both orientations with another car beside it. | Clearance at posts and kerbs, fallback exit and a blocked lane, including what a second player would see. Label static results as such. |
| 180–225 min | Follow the last parking row to both doors, counter markers, restrooms and docks. | Quantify the unmarked section of each walk. Show the first obstruction, if any, with coordinates and the player width used. |
| 225–270 min | Trace current interaction, persistence and payment paths. | For one buyer and one driver identify host validation, save keys, prompt conflicts, cancellations and missing state. No gameplay patch. |
| 270–315 min | Oxgate, item 526. Try the existing full-size alternate on paper on one Kiln lot, keeping the apron fixed. | Compare threshold, eaves, walk, fence, workbench, both exit circles and neighbour at three offsets. No replacement of compact models. |
| 315–360 min | Oxgate, one apparent upstairs and the route to the pavement. | Distinguish an attic from a usable floor. Identify any missing stair opening and trace one walk and garage apron to the street. Check the Ash Street church report before filing anything twice. |

### If those finish early

Another **12 hours** of independent measurements are available in these groups. Work through them in order while the lock holds. The [standing pack](PACK.md) gives the individual filenames, checks and scope for Oxgate. Keep evidence work in staging.

- **2 h at Exit 204.** Test one turning path at each end of each canopy row, an occupied neighbour and a blocked aisle. Check actual night legibility, guest approach and parked-car exits where a runtime is available. Separate the two road faults from the other `tighten` failures. No reruns without a reason.
- **2 h at Oxgate junctions.** Stage five, question 3. Compare all five downtown signals and both six-way junctions with the game's control rules. Show one missing input per mismatch.
- **2 h on the north side and old village.** Question 4. For each, show what someone sees at 8 am, which kit already exists and what is missing. Check the actual drawings before suggesting additions.
- **2 h on the six signed drawings.** Question 6. Start with the revised 22 m downtown streets. Compare door access, service access, walks, corners, lamps, trees, drains and bus stops. Name a place and distance for each finding.
- **2 h on capacity and access.** Questions 5 and 7. Verify the cited documents where available, then count homes, jobs and school seats separately from estimates. Identify the most consequential shortage.
- **2 h on the flats as they land.** Question 8. Compare the previous and current block checks, one square at a time. Record any missing porch walk, apron, inaccessible second floor or obstruction. No independent sign-off from a drawing.

If all twelve hours are exhausted, the existing downtown stall investigation remains open. A blocked test, unreviewed plan or unused time never authorizes construction. For any later game change use the load check first, a test that fails when broken, a real guest and a measured cost. Leave the visual judgement to the PC playtest.
