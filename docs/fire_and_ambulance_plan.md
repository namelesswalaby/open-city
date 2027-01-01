# Fire engines and ambulances on call (NAM-145)

walaby, December 3, 2026 — “I think we aught to start making things make sense in the way that a town works i.e. police dept, fire, ems, other municipal services.”

Start with one engine and one burning car. A driver who hears the siren can make room, block the street or get there first with another engine. The same call goes out if everyone is across town. There is no mission. The painted vehicles belong to NAM-38 and NAM-39.

## Read at de97bae3f

These are readings of the files. No game or check ran. Line numbers here are for this commit unless a branch is named.

### What happens on the street

- Both rigs have two siren tones, a driver with pedestrian looks, roof lights and `no_ambient`. Ordinary traffic skips them. See `mods/base/vehicles/ambulance.json:3–4,41–52`, `mods/base/vehicles/fire_engine.json:3–5,43–54` and `mods/base/scripts/ambient.gd:3648–3653`.
- With Cars burn on, a dry, burnable car can catch fire at zero health, from a sustained flame or after five seconds upside down by default. People nearby get a warning to move away. A traffic driver can be thrown out and the wreck leaves the traffic list. See `mods/base/rules/vehicle_fire.json:1–5`, `core/vehicle.gd:1500–1511,1520–1544,1555–1569` and `mods/base/scripts/ambient.gd:1250–1257`.
- Left alight (`fire == 1`), it bursts in six seconds by default. A hard hit can cut that short if the file sets `at_once`. Water deeper than 0.3 m at the car puts it out. A burst hits occupants and nearby people and things. Both a burst and a dousing leave `fire == 2`. Only the burst emits `vehicle_exploded`. See `core/vehicle.gd:198–205,1505–1508,1615–1635,1649–1655,1913–1915,2534–2542`.
- Item 616 already gives the host a hose. Every 15 physics steps a sound, unburned engine with its siren on checks every burning vehicle. From the middle of its front, the target's middle must be within 8 m (about 26 feet) and 30 degrees either side of straight ahead. Under half a meter the angle check drops out. A ray must reach the target. `_hose_step()` calls `douse()` and emits `vehicle_hosed` with `vehicle` and `by`. See `mods/base/vehicles/fire_engine.json:5` and `core/vehicle.gd:1588–1619,2408–2413,2532–2533`.
- Pain can put a living townsperson down. They can crawl for five seconds. Wounds stop clotting while down and bleeding increases. Alone, they can bleed to death or come around after at least six seconds when pain falls below 30. A party friend or fellow officer can come to help. `help_up(by)` binds open wounds, eases pain and brings health up to at least 25. A stump can keep bleeding. See `core/npc.gd:1058–1065,2447–2453,3690–3718,3729–3779`, `core/body_health.gd:136–156,211–218` and `mods/base/people/body.json:43–55`.
- The host owns the person's health and downed state in `core/npc.gd:236–243,623,1058–1065`. The street script keeps the walker in `walkers` or a put-out driver in `on_foot`. It drops dead entries and can free either living person beyond 150 m from all players. See `mods/base/scripts/ambient.gd:59,154–155,364–397,432–452`. A call needs a way to lose its patient safely.
- Limp limbs hang from the shared trunk and move separately on each machine. The optional powered body tries to stand through joint forces. Neither pose is a medical diagnosis. See `core/limp.gd:2–12,175–180`, `core/active_body.gd:2–10` and `core/npc.gd:1064–1065`.
- The host keeps player injuries by peer. Another player on foot can help by staying within 1.7 m for two seconds. A player can also request to stand after the minimum time without free health. On death the wake rule can put them outside the nearest hospital, with home taking priority. See `core/combat.gd:178–183,498–499,522–523,968–1026`, `mods/base/people/body.json:46–51`, `mods/base/scripts/wake_places.gd:2–11,27–45,52–68` and `mods/base/wake/places.json:4`.

### Where the crews would start

The fire station has three south bays and two engines at local positions `(-17, 0.3, 14)` and `(-6, 0.3, 14)`. The hospital has a walk-in emergency room and two ambulances at `(22.5, 0.3, 7)` and `(22.5, 0.3, 14)`. See `mods/base/blocks/fire_station.json:31,46–49` and `mods/base/blocks/hospital.json:57,64–66`.

On the region map the station is at square `(1, -2)` and the hospital at `(1, -3)`. The smaller city map puts them at `(1, 2)` and `(0, 2)`. Read the block IDs from the map. See `mods/base/maps/region.json:5,15–16,217`, `core/city_shape.gd:72–103`, `mods/base/maps/city.json:28–29,65,103` and `core/main.gd:5149–5162`.

Oxgate's plan puts the emergency entrance behind the hospital on Station Street, 325 m from the highway signal, clear of Main's queue. The door is at `(-6125, 7661)`. The clinic and nursing home are east of Sixteenth. The plan calls for three fire houses across the tracks. The region file lists six hospital squares, two clinic squares and the East Side Clinic. See `docs/towns/oxgate.md:46–49,91,201,351`, `mods/base/maps/region.json:217` and `mods/base/blocks/oxgate_east_clinic.tscn:1–8`. The lore calls the crossroads hospital the county hospital and mentions ambulances at Sedge General beside the Collar. See `mods/base/lore/city.json:72,91`.

The job list has firefighters, nurses, doctors and hospital porters. The talk files give `base:medic` a paramedic role, crash and fire lines, and firefighters a warning to stand upwind. A night shift line mentions ambulances in the rain. See `mods/base/people/jobs.json:22–24,37`, `mods/base/talk/talk.json:15,78–79`, `mods/base/talk/city_life.json:179–182,340–352` and `mods/base/talk/oxgate_and_commuters.json:251–260`.

### How police send a car

The host manages units every half second and drives them every physics step. The following line numbers are in `mods/base/scripts/police.gd` unless marked otherwise.

1. `_manage_units()` skips a dead target. It reads the wanted level's vehicle and crew, scales the count by police strength and shift, counts units and nearby fighting strays, and waits out the reinforcement interval. It tries `_adopt()` first. The nearest intact, dry patrol with no player driving within 120 m leaves traffic through `base_ambient.let_go()` and leaves the patrol group. The host sets autopilot, siren and beacons. See lines 744–748,840–846,1238–1240,1363–1414,1435–1460, `mods/base/scripts/ambient.gd:252–259` and `mods/base/police/response.json:6–13,30`.
2. Otherwise `_arrival_point()` sorts ready road corners and stretch midpoints by distance. It looks 45–170 m out, skips the predicted path, keeps 15 m from vehicles and 27 m from every player. It scores up to 14 eligible points by route length, with a threefold straight-distance fallback, random allowance and penalties for coming from ahead or the same side. No point means wait. The host faces the target with the car's +Z front, grounds it at a 0.5 m offset and calls `main.spawn_entity()` with `transient: true`. It sets the same three switches and records the unit. See lines 1415–1432,1571–1640, `core/city.gd:861–877`, `core/vehicle.gd:1–3` and `mods/base/police/response.json:30`.
3. The car refreshes `main.find_path()` around buildings. `_drive()` aims at the first corner more than 5 m away, steers in local space and sets throttle and brake. `make_way()` gives a steering correction, speed limit and blocked flag. It can pass or ease an empty car aside. A stuck car can back out. Near a stopped target the crew can get out. Theft hands the car over. A wreck or flood puts the crew out shaken. See lines 1340–1361,1644–1692,1709–1724,1729–1794,1853–1879,1897–1926 and `core/main.gd:6805–6810`.
4. After two seconds with no wanted level, nearby crew disappear and distant ones become strays. A sound, empty car still on autopilot gets `queue_free()` even in view. A player-used car stays. The separate `watched()` check protects strays. See lines 1225–1235,1281–1323.

### Old branches, compared by contents

- `pc/port-fire-hose` at `14c6730bc` has the hose setting in `mods/base/vehicles/fire_engine.json:4`, the host check in `core/vehicle.gd:2343–2344` and the hose and dousing code at 1546–1578. The setting, those functions and the main test setup and assertions in `tools/carfire.gd:322–341` match main byte for byte at `fire_engine.json:5`, `vehicle.gd:1588–1620` and `carfire.gd:343–362`. Main also has the switch at `core/vehicle.gd:202,2532–2533`. I found no missing hose feature.
- `save/1227/sherry-fire-turns` at `aa21139e7` limits police gunfire per wanted player. See `mods/base/scripts/police.gd:551–573`, `core/npc.gd:3581,3604`, `mods/base/police/response.json:7–13,29` and `tools/fire_turns.gd:2–15`. Main keeps the turns, adds vehicle shooters and gives priority to whoever waited longest since their last turn. It sets two shooters at levels one and two where the old rows gave no limit. The scene matches exactly. The check now asks for eight of nine shooters in 18 seconds where the old one asked for five in 12. See `mods/base/scripts/police.gd:555–595,601–614,2011–2012`, `core/npc.gd:3620,3650`, `mods/base/police/response.json:7–13,30`, `tools/fire_turns.tscn:1–9` and `tools/fire_turns.gd:2–21`. I found no missing turn feature.

## Proposal and guesses

All times, distances and choices below are starting guesses. The host keeps a town dispatcher. A report needs no player, wanted level, witness or mission. A loaded incident can happen out of sight. An empty stretch of country gets no invented victims.

### One call, one trip

1. **Notice.** Listen for `vehicle_wrecked`, `vehicle_flamed` and `vehicle_roof_fire`. Check the vehicle's actual `fire == 1` each time. A roof fire can start on an old wreck. Later listen for `npc_downed` and `player_downed`. Check for a living person still down. Use the vehicle or person's instance ID, or the player's peer and current body, to merge reports. Keep the oldest live call first. See `core/hooks.gd:41–42,85,117,144–149,195–210` and `core/vehicle.gd:1520–1537,1559–1569`.
2. **Send.** Allow half a second for a fire report and two seconds for a medical report. Drop a call if the target has gone, recovered, died, burst or been doused. Use the nearest fire station or hospital by road. Cache the station squares from `city.cells` by `block_id` as in `mods/base/scripts/wake_places.gd:52–78`. Group Oxgate's hospital squares at the Station Street door. Keep the clinic for walk-in care. Use the plan's fire houses only when placed. Try the next reachable station if a crossing is shut.
3. **Travel.** Follow directed `city.roads` from the road nearest the station door to the road nearest the call. Use `city.on_road()` for the ends and position along each stretch. Sum road lengths, skip closed or broken stretches and take the shortest open trip. Use `main.find_path()` for local corners only. It can return an empty path and has no traffic closure rule. See `core/city.gd:734–761,880–882,917–957` and `core/main.gd:6807–6810`.
4. **Out of sight.** Keep the station, route, distance traveled and time in the call. Advance along unloaded roads on paper at the chosen speed. On loaded streets use a real rig, even if every player is far away. If the rig's square goes away, resume from its last position at the next clear, unseen road point. Keep the same slot. Require a real approach and clear reach before treatment. When the game frees a target, close the call as lost. See `core/city.gd:611–636,3176–3194`.
5. **On the road.** Run the siren and flash the roof lights. Traffic already looks ahead, queues, brakes for people lying down and waits at a closed crossing. See `mods/base/scripts/ambient.gd:1394–1403,1596–1597,1611–1624,1664–1676,2891–2900,2913–2941`. Keep that behavior first. Later, let a driver hearing the siren ease right and stop if the shoulder is clear. Hold at a red light or gate. If blocked, sound the horn once, brake and try a clear side. After three seconds try another open route. With no way through, wait while the call lasts.
6. **At the scene.** Stop with the engine facing the fire. Keep the siren on until the hose has had its turn. For an ambulance, stop short of the patient. Later, send one medic on foot. Use the existing helping distance and time. For a townsperson call `patient.help_up(medic)`. For a player, add a host-only helper in `core/combat.gd` that shares the treatment at lines 993–1004. Check the peer, living body, reach and time again. Let a friend get there first. Leave the player in control of getting up. A death ends the call and leaves the wake rule alone.
7. **Leave.** Switch off the siren and beacons and drive back toward the station. Keep a watched rig on the road. Release a temporary rig when nobody sees it and all seats are empty. A wreck or flood ends its trip. A stolen rig belongs to the player. Release the call and try again only if the incident still needs help and a slot opens. Never remove a driver or rider to clear a slot.

### First build — one engine for a car alight

The existing hose gives a clear result in a few seconds. A medic would also need a safe walk to the patient and a player treatment path. Start with a short, straight run from the station side of the fire. A distant engine will often arrive too late. Keep the ordinary fuse.

**Files to add.** Use `mods/base/scripts/dispatch.gd` extending `Node`, `mods/base/dispatch/response.json`, and `tools/fire_call.gd` with `tools/fire_call.tscn`. The scene can instance `core/main.tscn` like `tools/fire_turns.tscn:1–9`. Scripts load by filename and get the name `base_dispatch`. Read `Mods.data("dispatch")["base:response"]`. See `core/hooks.gd:4–8,173–199` and `core/mod_loader.gd:298–327`.

**Data to try.** Use meters and seconds in the file. Set `station` to `base:fire_station`, `vehicle` to `base:fire_engine`, `max_units` to 1, `max_reports` to 8, `report_secs` to 0.5, `retry_secs` to 0.25, `approach_m` to [18, 30], `clear_m` to 15, `speed_mps` to 8, `corner_mps` to 4, `stop_from_nose_m` to 5, `blocked_secs` to 3 and `unseen_secs` to 2. Read the hose and fuse from the vehicles. Keep the station and rig IDs replaceable.

**Host steps.**

1. In `_ready()` register the three fire reports. In `_physics_process(delta)` use the host and `in_game` guard from `mods/base/scripts/police.gd:744–748`. Keep up to eight live reports and one unit. Drop new reports when full. Store a weak target reference, report time, station, route, current stretch, rig, phase and timers. Remove invalid or queued nodes before every use. Clear all references on world change. Log the reason a call ended. Use the same rules for a fire started by a player, including one still inside.
2. For the first run use a passing engine, as police do for a new unit. Keep the parked engines available to players. Use the station square's center as the road search origin. The first piece skips the long drive from the station. Use its shortest open route to pick the approach side. Look up `city.road_segments_near([target], city.cell_size + 30.0)` and project onto each stretch. Try the right lane 18 m back, then farther up to 30 m. Check the direction against `city.roads`. Use `corner_pos()`, `base_ambient._right(dir)`, `_lane_off(city, a, b, 0, t)` and `city.road_height()` with a 0.08 m lift. See `core/city_shape.gd:190–204`, `core/square.gd:687–689,746–752` and `mods/base/scripts/ambient.gd:676–713,2658–2659,2715–2719`.
3. Require `city.ground_ready(at)`, a live square, an open stretch, clear space for the whole rig and `base_ambient._space_is_clear(at, 15.0)`. Check players and people on foot separately. Reject a police clear-out with `base_police.cleared(at)`. Require `base_ambient._in_view(main, at) == INF` for every camera. Use the wider spawn margin from `ambient.gd:699–700`. If no point fits, retry while the fire lasts. See `core/city.gd:611–636`, `mods/base/scripts/ambient.gd:424–429,3452–3484,3521–3525` and `mods/base/scripts/police.gd:2376–2380`.
4. Reserve a traffic place. Use `main.spawn_entity({"id": "base:fire_engine", "xform": xform, "transient": true})` with the configured ID and `Basis.looking_at(-dir, Vector3.UP)`. Release the place on null. Set `autopilot`, `siren` and `beacons` true. Use the lane direction for the initial heading. Let the motor bring it up to speed. See `core/main.gd:2608–2624,2644–2658` and `core/vehicle.gd:2553–2567,2583–2590,2608–2617`.
5. Aim at the next road corner or the target's current middle. Use the steering and throttle calculation in `mods/base/scripts/police.gd:1729–1736,1761–1776`. Call `base_police.make_way(u, v, aim, angle, speed, delta)` with `u.target = 0` and `u.quarry` set to the burning car. Use its turn and speed limit. Its scan skips police, sirens and wanted players. Add a forward body clearance check for all obstacles, including the target. Brake before contact. See `police.gd:1786–1807,1853–1879,1957–1969` in the same folder.
6. Slow for the last few yards. Aim to stop the engine's center one half body length plus 5 m short of the car's middle. The engine is 4.9 m long. Use the actual front and angle from `core/vehicle.gd:1591–1609`. Hold the brake with the siren on. Let the existing hose do the work. Count a save only for `vehicle_hosed` with this rig and this target. If another rig or water wins, close without credit. See `mods/base/vehicles/fire_engine.json:20–24` and `core/vehicle.gd:1611–1619,2532–2542`.
7. On theft, stop writing controls immediately. Check `driver_id`, `autopilot` and the `drove` history so a quick exit still counts. Set `data` metadata to the ID and current transform as traffic does. Emit `vehicle_stolen` once for a driven rig. Keep the player's siren choice. For a wreck, leave the fire and wreck to the usual rules. Keep the slot until the rig is gone or handed over. See `core/vehicle.gd:146–148,3357–3394`, `mods/base/scripts/ambient.gd:1261–1268` and `core/city.gd:3176–3194`.

8. After a save or a missed call, head back on the open road. If the route is blocked, wait with the brake on. Use `base_ambient._in_view()` at the rig's center and both ends. Reset the two-second timer whenever anyone sees it. Only free a temporary rig when the timer expires, `driver_id == 0` and all `riders` are zero. Clear the route and release the traffic place on removal. If a passenger stays aboard, keep the rig and its slot.

**Guest.** Use the existing entity spawner and shared `autopilot`, `siren`, `beacons`, `fire` and motion. The guest sees the trip and the flames go out. It sends ordinary entry and siren requests. It never sends a rig or applies water. See `core/main.gd:2644–2650` and `core/vehicle.gd:913,1118–1127,2408–2427,3357–3379,3495–3499`.

### Cost and limits

Allow one responding rig across the whole session, including its return. Later let the ambulance share that place. Use a seated driver only. Theft can put that driver out on foot. The street script keeps such drivers outside the pedestrian count. See `core/vehicle.gd:1305–1311,1345–1355,3364–3369` and `mods/base/scripts/ambient.gd:154–155,198–199,360–397`.

Traffic defaults to 16 and tops out at 40. The street also limits cars by hours, weather, district and road length, about one per 260 feet before the district adjustment. Buses count separately. Far cars can add four above the target. See `mods/base/rules/traffic.json:1`, `mods/base/scripts/ambient.gd:60,562–591,613–625,649–659,749,3137–3139,3367–3377` and `mods/base/traffic/reach.json:32–33`.

Make one small change in `mods/base/scripts/ambient.gd`. In `_keep_population()` ask `base_dispatch` for its reservation before filling vacancies. Subtract it from both `cars_cap` and the final `want_cars`, with a floor of zero. Limit handovers to the remaining cap while reserved. Use the same count for patrol replacements. Give dispatch the place only when the live nonbus count plus one fits both original limits. At capacity, wait for an ordinary vacancy. If traffic is off, keep the report and let the clock run. Keep dispatch out of `cars` so only one script drives it. No changes to `police.gd` or `core/vehicle.gd`.

Pedestrians default to 60 with a setting of 0–300. The actual target varies with the district, time and weather. Bus passengers and people waiting count against it. See `mods/base/rules/pedestrians.json:1` and `mods/base/scripts/ambient.gd:453–472,844–846,937,952`. The first trip adds no walker in ordinary use. Reserve one place for a possible ejection before sending the rig. Debit it from the walker target and crowd cap before the street fills its vacancies. Hold it through `driver_put_out` until that person leaves. For a later medic reserve a second place before sending the ambulance.

Use the report hooks instead of scanning the whole town each frame. Cache station locations once per map. Spread route searches and spawning over separate steps. Record the worst step, number of route searches, peak cars, people and rigs, and loose references after cleanup. See `docs/lessons/what_we_missed.md:24,30,35–36` and `docs/lessons/streaming.md:13`.

### One headless check to build

`godot --headless --path . tools/fire_call.tscn -- --host --map=base:region`

Wait for live ground. Set traffic and pedestrians to one each for the check. Hold the first vacant places for dispatch before the street fills them. Pick a straight, level, open lane with a clear 18 m approach from the station side. Keep the player on the sidewalk facing the fire with the start behind the camera. Put a stationary `base:sedan` in the lane. Let it settle. Listen for `vehicle_hosed` and `vehicle_exploded` before calling `car.hurt(car.health + 1.0, 0, {})` as in `tools/carfire.gd:343–362`. Leave the fuse alone. Repeat the report to test merging.

Read the dispatch log, rig position, siren, `car.fire`, `car.fire_stats["doused"]` and the event arguments. Require one call, one engine, a real drive of at least 7 m, a siren on at the hose event, one dousing by that engine before six seconds and zero bursts for that car. Check the car stays at fire 2 past the fuse. Keep the departing engine in view, then turn away. Require its removal, a free slot and no remaining references. Fail on timeout, a skipped setup or a count over budget. With a guest, check the same rig and fire state there and keep it until both cameras turn away.

Print `FIRE_CALL: PASS` and exit 0 only if every check holds. Repeat with `--hose-break` from `core/vehicle.gd:202,2532–2533`. The engine must still arrive. The car must burst without a hose event. Print `FIRE_CALL: FAIL` and exit nonzero.

## The six questions in CLAUDE.md:31–37

1. **Motive.** A driver wants to get out before the tank bursts. A neighbor wants the next car spared.
2. **The expensive way.** Start with a driver and the hose. A crew on foot would let a player see a medic reach someone behind a blocked car.
3. **What if.** Steal the engine and put out the fire yourself. The dispatcher loses its rig and closes the call when the water reaches the car.
4. **One note different.** A driver on the ring road leaves an extra gap in the rain. The night shift knows what comes next.
5. **Before you, after you.** The crew is on duty at the station. After the call they head back for the next one.
6. **The game always talks back.** Block the lane and hear a horn. Clear it and the engine moves. Leave it blocked and the fire can win.

## Questions for walaby

- Should the siren stay on through the last spray or go quiet at the curb? I'd keep it on through the spray.
- Should traffic pull right or just stop when it hears the siren? I'd pull right where there's room.
- Should a medic help a player up on the street or offer a ride to the hospital? I'd start with help on the street.

## Looked for and did not find

- An existing fire or ambulance dispatch plan or a script sending either rig in the pinned game or the two named branches.
- A base medic or firefighter NPC definition under `mods/base/npcs/` to go with the talk and job entries.
- A placed Oxgate fire house in the region grid or its extra cells, or a dispatch point at the clinic.
- A siren rule for traffic to pull over, a medical pickup or a hospital handoff.
