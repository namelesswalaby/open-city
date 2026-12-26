# Open City • Research proposal for December 26, 2026

**For owner review only.** No queue changes or implementation. [Measured] Static review of the working tree at `d2ebe1b51`. [Research and source notes](RESEARCH_CONSOLIDATED.md) and the [ten video discussions](RESEARCH_CONSOLIDATED.md#4-ten-video-discussions-for-open-city) separate the public evidence from the supplied accounts (V1–V10), local code findings and proposed experiments. The videos inform the design. They do not certify another game's implementation.

**Recommendation** [Inferred] Start small with what a witness says and what a loyal friend does. For the first larger comparison, let someone remember a rescue. It tests whether a player can recognise a lasting relationship without reading a menu. The first investment in pursuit should make an unseen turn matter. Keep vehicle continuity during an errand separate from the much bigger decision to save a specific car.

**Extracurriculars follow-up** [Measured] Static inspection at `e2d31c374`. [How to start both races today](RESEARCH_CONSOLIDATED.md#a-race-today) · [Public comparisons](RESEARCH_CONSOLIDATED.md#b-comparisons-from-public-sources) · [Activity decisions](#extracurriculars-for-a-free-evening). The original priorities have been renumbered in the combined list.

[Inferred] First help people find the races they already have. Compare a personal replay and split-only feedback on one course. Try a short skate line before a new movement system. For an indoor game I would start with darts. The earlier lane recommendation remains attractive for the visible collisions, but a board tests short turns, spectator interest and a rematch in less space with far fewer moving parts. For a quiet activity compare bank fishing with the existing photo mode.

**Earlier review** [Inferred] [Ultimate at rank 24](#24-watch-six-residents-play-ultimate-then-join--impact-4--cost-5) would let you watch two teams of three before committing to player controls. [Video 9](RESEARCH_CONSOLIDATED.md#8-video-9-and-the-cost-of-a-busy-world) adds a reason to test what happens when one guest stays at the field while another crosses town, and to check the contents of the copy players actually receive. The rank reflects the cost of six coordinated residents and one contested object.

**Video 10** [Inferred] [A road around a working yard](#16a-winding-roads-through-rolling-countryside--impact-5--cost-4) and [a commercial block on two streets at different heights](#16b-commercial-verticality-with-two-street-entrances--impact-5--cost-5) both let players see where they want to go before choosing a route. Try the road first in isolation. [Frame observations and local checks](RESEARCH_CONSOLIDATED.md#9-video-10--commercial-levels-and-rolling-countryside) · [Five smaller applications](#video-10-refinements-to-existing-priorities).

## What this could feel like

[Inferred] Imagine two visits to the same workshop. On the first, you help a worker who has been knocked down. On the second, the worker recognises you before you get to the door. A friend who rode with you receives an ordinary greeting. You can see what changed without knowing the worker's internal opinion of you.

Later, a witness reports your blue car. You pull into a covered yard. If nobody sees you leave on foot, the patrol checks the last visible exits. Your friend drives the car out and attracts attention. The witness can still describe the vehicle. The driver has changed. Returning to the bay should reveal the absence of the car, with no replacement spawned to satisfy a save record.

Those scenes test three separate questions. Who remembers you? Who actually saw what happened? Where is the object now? Give each question a distinct answer. A police unit cannot query the garage record for a target's position. A friendly worker cannot revoke a filed report. These are independent experiments on existing systems, with no scripted sequence, new workshop or mission required.

## How to read the priorities

[Inferred] The 43 priorities run across both lists. Read 16 → 16A → 16B → 17 to preserve the earlier references. Impact is 5 for a repeated change to a core activity, 4 for a clear interaction, 3 for a situational cue and 2 for a narrow visual gain. Cost is 1 for data only, 2 for a local script hook, 3 for a bounded change spanning systems, 4 for several coupled systems and 5 for shared state, migration or broad performance risk. Rank weighs impact against cost, then breadth and dependency risk. The seven low-cost changes come first. Among larger proposals, a sound you hear on every drive outranks an elaborate one-site machine. The machine still ranks above a whole-city rollout because one crossing can test its value. These are comparative judgements, not measured durations or promised release dates. Release eligibility is separate from rank.

Files below are proposed change surfaces for the first example. **New** means a suggested path that does not exist yet. Other paths identify current integration points. Card references describe constraints, not instructions to start work. No H or B card is superseded.

| Owner review | Ranks in the combined list |
|---|---|
| Read the people around you | 1–3 reactions, 8 recognition, 9 police knowledge, 18 seating, 26 injury and relationships |
| Get around and keep a car | 4 camera, 10 directions, 11 road sound, 15 continuity, 16 handling, 33 optional repair |
| Read the terrain and find a way through | 16A rolling countryside, 16B commercial levels |
| Race and practise | 5 pace feedback, 6 race discovery, 13 personal replay, 14 skate line, 21 new courses, 27 navigator, 28 paired runs |
| Explore and play together | 7 venue price, 17 rumours, 19 album, 22 darts, 23 bowling, 24 Ultimate, 25 machinery, 29 fishing, 36 ensemble, 37 parachuting, 38 basket |
| Give places distinct rhythms | 12 weekly activity, 20 glass and fire, 30 obstruction, 31 street life, 35 radio, 40 upper windows |
| Help players diagnose combinations | 32 overrides, 34 incident history, 41 offline preview |
| Hold for a separate mode decision | 39 optional personal development |

## Cheap Wins

[Inferred] Each estimate is under one engineering day for the isolated example, assuming the existing checks and test machines are available. No asset purchase, new recording or new art. If guest behaviour needs a new message or a visual needs a new rig, the estimate no longer applies.

| Rank | Player-visible change | Impact / cost and estimate | Exact scope and dependencies | What would settle it |
|---|---|---|---|---|
| 1 | **Make the witness announce intent.** On finding a body, say “I’ll call it in” before walking to the call spot. The current line sounds as though dispatch has already answered. | 4 / 1 · 1–2 h | `mods/base/talk/barks.json` only, `body_found` / `call`. No H/B dependency. Preserve the separate Q42 gunfire path. | [Measured] `core/npc.gd:3873–3904` emits the reaction before approach and dial. Compare completed and interrupted calls. No early heat, no assertion of success and no extra bark for a distant guest. |
| 2 | **Let a loyal companion help first.** For a hurt friend, try one `loyal` + `party` help row after armed defence and before the two generic fight choices. | 4 / 1 · 3–5 h | `mods/base/people/reactions.json` only. No H/B dependency. Use the existing `friend_hurt` facts. Require unarmed and nerve ≥ 0.3 so the later fear row still applies to timid people. | Compare two otherwise matched, unarmed party members with nerve ≥ 0.3 and temper ≥ 0.6, only one loyal. One kneels, the other keeps the existing choice. Check a stranger, armed defender and routed officer as controls. Host and guest see one shared pose. |
| 3 | **Explain cooling while driving.** Replace the vague falling message with “Stay hidden · heat falling” only while cooling is active. | 3 / 1 · 1–2 h | `mods/base/police/response.json` only, `lost_words`. No H/B dependency. The existing display is in `mods/base/scripts/police.gd:1789–1795`. | At levels 1 and 6 check appearance after grace and disappearance on reacquisition. It must never promise escape at 7. Check width at 1080p. No fabricated position or countdown. |
| 4 | **Settle the view after a spin.** Compare current follow with a capped yaw response during rapid rotation, on the drift car in third person only. | 4 / 2 · 4–7 h | `core/player.gd`, `mods/base/vehicles/switchback.json`. New optional per-car value, absent means unchanged. No H/B dependency. Keep manual look, arm collision, seat view, weapons and cinematic mode untouched. | Match the same spin on keyboard and pad. Compare largest view jump, time to see the exit and correction inputs against stock. Reject if a normal corner feels delayed, walls clip or the camera fights free look. No steering or traction change. |
| 5 | **Explain the first race and the next attempt.** Call the existing target “Course pace”, distinguish it from a personal best, and name the missed gate on failure. | 3 / 2 · 2–4 h | `mods/base/scripts/races.gd` only. Existing labels and result panel. No H/B dependency. Keep controls, scoring and traffic unchanged. | Compare the first start, a false start, missed gate and clean finish with a faster friend’s record. Can the driver explain what they raced and where to retry? No replay claim until rank 13. §5, V8. |
| 6 | **Make the existing start visible.** Give the already tagged race point a chequered symbol on the big map. Keep the actual place name. | 4 / 2 · 2–4 h | `core/map_view.gd` only. Use drawn primitives in the current marker footprint. No map edits, H/B dependency or new input. Preserve pit and mill symbols. | Ask a first-time driver to find the start before and after. Check overlap at two zoom levels and the route under the dot. A generic pit is never advertised as a race. Research §6A. |
| 7 | **Say when a game is free.** The cabinet and ticket booth should agree with what the host will charge. | 3 / 2 · 2–4 h | `mods/base/scripts/arcade.gd`, `mods/base/scripts/cinema.gd`. Read `core/economy.gd`’s existing on/off state. No price, ledger, default or H/B change. | Verify the suspected mismatch first. Compare Money off, on with funds and on without funds. Check the guest sees the right price and no double debit when the rule changes. Research §6C. |

## Major Systems

[Inferred] Each would require multiple separately reviewed pieces. The first example limits risk, not the eventual design. Estimates are cost bands above. Multiplayer, instrumented comparison and recovery checks are part of the cost.

### 8. A resident remembers who helped • impact 5 / cost 3

**On the street.** You help an injured worker. Next time you pass the workshop they recognise you, pause and say “Hey, thanks for getting me back on my feet.” To a stranger beside you they are just another worker. Later a friendly worker might point out the public way around a locked gate. That is a useful favour even when Money is off.

**First comparison.** [Measured] The host already emits `npc_helped_up` with a helper node. Player access through ordinary controls remains unverified (§4A). [Inferred] Follow the real input first, using `core/offers.gd` and `core/npc.gd` for a nearby help offer only if needed. On success identify the helper, distinguish a resident or medic from a player, and store one witnessed deed in `mods/base/scripts/people.gd` and `mods/base/people/deeds.json`. Offer a single later line through `core/barks.gd` and `mods/base/talk/barks.json`. Let danger, work and existing speech limits take priority. Use the actual deed for this first encounter. No new relationship score.

**Limit and proof.** Compare a genuine rescue with an interrupted attempt, an NPC rescue and a player injuring then helping the same person. Walk out of sight and return in the same session. Only the genuine helper should get credit, once. Ambiguous identity means no personal line. Expire the link on disconnect until rank 26 can restore identity. No doors opened through locks, discounted fines or shop restrictions. No H/B prerequisite for the existing hook. B04 covers a new public event. Respect People P3, P6 and P9. V2, V5, V7.

### 9. Pursuit driven by reports • impact 5 / cost 4

**What changes.** Escape behind a warehouse and change cars unseen. Units search the last observed exits. A call describes the old car and area. If an officer sees the swap the chase continues. A second guest taking the abandoned car inherits scrutiny, never the other player's charges.

**Scope.** `mods/base/scripts/police.gd`, `mods/base/police/response.json`, `core/npc.gd`, `mods/base/people/reactions.json`, `core/vehicle.gd`, `core/map_view.gd`. First separate hearing, pending calls and confirmed observations. Then use one host record for routing, arrivals, air updates and roadblocks. Only then show a search area and text dispatch. A threat can alter an unfinished report. It cannot delete other evidence.

**Dependencies and limits.** No H/B prerequisite. Keep B01's wanted exemption and Q42's 40 m police hearing rule. B04 would cover any newly exposed mod event. Preserve the seven rungs, force rules, adjudication, top-level exceptions and current cooldown values. Compare hidden versus observed swaps, a false lead below a bridge, a delayed call after death, independent witnesses and stale radio messages. A unit targeting an unseen live coordinate fails the comparison. See §3B.

**How the videos improve it.** V2, V4 and V5 suggest testing a whole sequence. At one already restricted threshold, compare retreat after a warning, a witnessed intrusion, carrying a weapon, aiming and firing. Keep the existing staff and premises rules in `core/staff_line.gd` and `core/hours_keeper.gd` as controls. Do not declare every yard private. If testing a new sight reaction, use a low-priority look in `mods/base/people/reactions.json` and existing words in `mods/base/talk/barks.json`. Carrying alone adds no offence. For a secondary blast follow the initiating event through `core/combat.gd`. Count each actual harm once and keep separate witnesses. An unseen consequence cannot supply a new identification. See §4C.

### 10. Let a local call the turn • impact 5 / cost 3

**On the road.** A passenger says “Second left after the bridge.” The first left passes without an alert. At the second you recognise the turn without opening the map. Miss it and the advice stops until a new route is known. Asking a resident before setting off can give you the first useful landmark even when travelling alone.

**First comparison.** Reuse the route in `core/map_view.gd`, directed junctions from `core/city.gd` and one landmark defined in **new** `mods/base/directions/landmarks.json`. Model the cue on `mods/base/scripts/north_arrivals.gd`, replacing coordinate thresholds with progress along this route. Collapse bends into one approach, ignore private or prohibited exits and distinguish bridges from roads below. Use `mods/base/scripts/talk.gd` only when a present local can plausibly answer. A guest's destination stays local unless they choose to share it.

**Limits and proof.** Compare normal map guidance, opt-in landmark hints and the map alone on one unfamiliar fork. Check a reversed approach, closure, missed exit, changed waypoint and no suitable landmark. Fall back to the existing route. No hidden reveal when guidance is disabled. No H/B prerequisite or placement changes. H03 only if road generation later changes. §4H, V8.

### 11. Hear a wheel cross the shoulder • impact 4 / cost 3

**On the road.** Drift onto a textured shoulder and hear a continuous rasp that rises with speed. Drive across a flush repair and hear two short axle sounds. A normal repair should never launch the car or register damage.

**First comparison.** Use `core/vehicle.gd` contact positions, `core/footsteps.gd` surface lookup, `core/car_sound.gd`, `mods/base/car_sounds/car.json` and **new** `mods/base/blocks/research_strip.tscn` for one marked flat surface. Start with an existing tyre sound. Accumulate distance while in contact, coalesce overlapping wheels and fade on exit. Sweep the last-to-current contact across a narrow strip if high speed skips it. Spend this work on the local driven car first. Compare against the same unmarked surface at §3D speeds, wet and dry, sideways and airborne.

**Limit and proof.** [Measured] The damage-only branch in `core/player.gd` bypasses roughness feedback (§4E). [Inferred] Keep it. A separate opt-in road vibration would require revisiting `core/rumble.gd` and `mods/base/controls/rumble.json`. Reject any false health loss, steering change or speed-dependent frame hitch. H03 only if later changing road generation. H01 for performance claims. No B prerequisite or live road changes. V2, V5.

### 12. The same street on a different day • impact 4 / cost 3

**On the street.** At the same hour a weekday pavement fills near the work entrance. On a fine weekend more pairs head towards the park. Rain empties the exposed walk. The reward for returning is a different encounter, including a different set of potential witnesses.

**First comparison.** Derive the weekday on a shared day or start-date change in `core/calendar.gd`. Read an optional weekday adjustment to block draw in `core/hours.gd` and `mods/base/hours/people.json`. Use `core/people.gd` for block draw and apply it at the pavement choice in `mods/base/scripts/ambient.gd`. Reuse the group, visibility and weather paths. Missing data or hours disabled gives today's selection. Start on already available park and work frontages. Count where people appear at equal population and whether the mix is recognisable without opening a calendar.

**Cheaper comparison within this idea.** Before changing the calendar, try a single weather-conditioned line in `mods/base/talk/regional_talk.json` for one verified local job through `mods/base/scripts/talk.gd`. A quarry worker can remark on wet boots without promising the machinery is running. Compare the same meeting in dry weather and with a different job. This tests local character alone. It cannot establish that the weekend crowd works.

**Limit and proof.** Check midnight, a custom start year, old saves, late join, rain and two players watching opposite ends. No teleporting walkers, permanent schedules or extra simulated residents. H04 retains count changes, H01 governs performance claims. No B prerequisite. No changes to Damhead, the outer southwest or Oxgate. §4B, V1, V3, V7.

**Regional character from V8.** Hold the same number of drivers and compare the mix already produced by `mods/base/scripts/ambient.gd` and `mods/base/districts/industry.json` with a leisure district before altering weights. Give existing landmarks, approach silhouettes, work sounds and ordinary traffic the first chance to distinguish the places. No visibility penalty, arbitrary driving stereotypes or hidden vehicle slowdown.

### 13. Race your own earlier run • impact 4 / cost 3

**At the flags.** Finish a slow but clean lap. On the next attempt you see your previous car brake too early, gain on it through the bend and lose the advantage at the exit. The end screen identifies the section where the time went. The existing pace target stays available for a first visit.

**First comparison.** In `mods/base/scripts/races.gd` keep a bounded local series of elapsed time, position and orientation plus gate splits for one valid run. Interpolate a non-colliding ghost only for its driver and hide it near the camera. Keep the fastest complete trace per course version and vehicle class for the session. Compare a small sample budget against split times alone. Discard an interrupted recording without losing the previous best. Expose sampling and display options via **new** `mods/base/racing/practice.json`.

**Practice and recovery.** After a missed gate, keep the route visible and offer an unranked section attempt by legally recrossing the preceding gate in the right direction. If turning back would be unsafe, guide onward to the next safe start. No forced teleport, world rewind, repair or erasure of heat. Keep the full run for a record. Test a spin, a swapped vehicle, a passenger, a guest and a second attempt on a slower machine. H01 for timing claims. No B dependency. §5, V8.

**Bound the experiment.** [Inferred] Compare splits alone against ten pose samples per second for at most three minutes on one course. At eight packed 32-bit values per pose (time, three coordinates and four rotation components), 1,800 samples use 57,600 bytes of payload before metadata and container overhead. This is an illustrative cap, not a measurement. Keep only the previous best and the run in progress. If the trace fills, retain valid splits and finish normally. Compare sharp turns at 30 and 60 rendered frames per second before increasing the sample rate. No replay upload.

### 14. Link two skate moves on an ordinary street • impact 4 / cost 3

**What changes.** Roll up to a marked kerb, grind, jump off and ride through a finish. A friend can try the same line. A fall after the grind reads “Edge cleared · land the exit”. A player who only wants to skate can ignore it.

**First comparison.** Use `core/skate.gd`, `core/player.gd`, `core/prop.gd` and `mods/base/props/skateboard.json` as the movement baseline. In **new** `mods/base/scripts/skate_lines.gd` and **new** `mods/base/skate_lines/practice.json` recognise approach, the marked edge, clean landing and rolling exit in order. Start from the existing grind event. Confirm landing or bail in the movement path. Count that edge once per attempt. Keep a short local best chain. If there is no suitable edge on the chosen street, use an existing grindable prop in isolation.

**Limits.** Compare an ollie that misses the edge, repeated contact, backwards landing, a bail and a board taken away. Do not change assist, injury or kerb geometry. B04 for a new public landing event. H03 before any later generated edge change. No competitive score from an unverified client event. Research §6B–C.

### 15. Come back to the car you left • impact 5 / cost 4

**At the shop.** Park a dented blue car beside an identical clean one with a different radio station. Go inside and come back. The dent and station tell you which is yours. If a friend moved it, you find it where they left it. No replacement appears in the old bay.

**First comparison.** Trace the live vehicle through `core/vehicle.gd`, `core/radio.gd`, `mods/base/scripts/ambient.gd` and `core/city.gd`. Check which objects actually retire before adding retention. Keep one host identity for the recently used car during the short errand, preserving its real pose, paint, panel state, door state and contents where supported. If this already works, leave it alone. Test a viewed bay, an unloaded area, a guest taking the car, destruction and two identical cars. Never pin every traffic car.

**Separate decision.** [Measured] `core/home_berth.gd` intentionally stores type and colour. [Inferred] Preserve that free Sandbox replacement. An optional favourite would use one versioned record per selected berth in `core/home_berth.gd`, `core/home.gd` and `core/world_save.gd`. Validate a stable identifier, supported appearance and damage fields. Reconcile a live copy before restoring. Never serialise a passenger, loose cargo graph or runtime node. Test old records, a missing mod, theft, a wreck and a world reset. A repair quote in rank 33 is more meaningful once a player has something worth keeping.

**Limits.** H05 cache reuse must not duplicate a vehicle. B01 governs wreckage, B03 coordinates save changes only. Neither supplies vehicle identity. Police at rank 9 can retain an observed description, never track an unseen car via its internal identifier. §4D, V1, V4, V5, V7.

### 16. Predictable cornering and damage • impact 5 / cost 4

**What changes.** The driver sees the exit on fast bends, can mount a normal kerb without a false wreck and can tell which side took the last blow. Use §3D's four speeds, including glancing and direct hits at equal speed. Keep stock controls as a baseline. Measure response and contact before changing values. Check damage stages, parts and handling agree for the predicting driver and host.

**Scope.** `core/player.gd`, `core/vehicle.gd`, `core/figure.gd`, `mods/base/vehicles/switchback.json`, `mods/base/figures/switchback.json`. Compare `mods/base/vehicles/sedan.json` unchanged. Trial travel-direction look-ahead independently of rank 4. Preserve ordinary-car handling, constrain drift experiments to the designated car and use existing panel stages before considering extra geometry.

**Dependencies and limits.** No H/B prerequisite for driving. B01 owns off-chase debris retention. Use B02's sign as the yielding control and a fixed post as the solid control. H03 matters if a demonstrated collision defect later requires `core/ways.gd` changes. No kerb geometry or terrain change in this example. H01 is needed for release performance claims.

### 16A. Winding roads through rolling countryside • impact 5 / cost 4

**The drive.** A roof appears below the passenger window. A moment later you can choose to hold speed around the hill or turn down to that yard. The local lane saves distance but asks you to slow for deliveries and a tight bend. On the return trip you can see the ridge road you took on the way in. A friend who knows the country can call the turn by the silo. No race, payment or objective is needed.

**First comparison.** [Inferred] Use [§9B's measured runs](RESEARCH_CONSOLIDATED.md#b-bends-that-belong-to-the-land) as scale references only. After approval, compare a direct road and a contour road on isolated ground with the same endpoints, car and traffic. Sketch the drainage, high shoulder, field edge and yard first. Sweep along the slope, ease over the crest, then open the view before the fork. Vary the spacing of curves with the terrain. Give the descending lane a visible merge away from the crest. Try the service lane only after the through drive works. Keep an optional off-road jump outside the traffic path.

**Where it fits.** Use `core/roads/road.gd` and `core/road_scene.gd` for a future isolated path trial. Follow the ground with (x, z) points, check actual road and shoulder heights in `core/ways.gd` and inspect lane continuity at joins. Avoid accidental decks from adjoining explicit heights. For a later approved generated road, use the owning source in `tools/make_region.py` once and check the output in `mods/base/maps/region.json`. Never also append that run from an editor scene. Compare expected shortest and fastest paths in `core/city.gd` and their display in `core/map_view.gd`. Only expect different choices when the distances and travel costs warrant it.

**What would earn a second stretch.** Run `tools/road_scene.gd`, `tools/check_ways.py`, `tools/ways.gd`, `tools/road_walk.gd` and `tools/foot_ways.gd` where applicable. Check each direction in `core/vehicle.gd` and `core/self_drive.gd` with ordinary traffic, a large vehicle, a night approach and a wet descent. Record first sight of the fork, wrong turns, lane departures, wheel lift and missed merges. Ask first-time drivers to find the yard on the return without GPS. Keep the bend if it improves recognition without introducing blind decisions, camera clipping, self-drive failures or a jump on the public road. Change the approach before retuning the car.

**Cost and conflicts.** Repeated value across commuting, pursuits and later rank 21 routes puts this ahead of the single block. Keep rank 16 handling fixed during comparison. No H/B prerequisite for a sketch. H03's bake measurements matter if shared shaping code would change. Use H01 before performance claims and H05 for any separate cache proposal. No Wave 1 orchard road, Wave 2 shoreline, summit alignment or race amendment is approved.

### 16B. Commercial verticality with two street entrances • impact 5 / cost 5

**Meet me by the café.** Enter the arcade from the high street and see a friend below through a break in the shopfronts. Take the short stairs or follow the covered ramp past the windows. Your friend arrived on the low street, beside the café, and can lead you back through the block to the water. At closing time shutters change which doors work. The public passage still works in both directions. [§9A](RESEARCH_CONSOLIDATED.md#a-a-commercial-block-with-two-ground-floors) separates the reference views from this proposed layout.

**Prove the space first.** [Inferred] Compare one flat row and one split-level version with the same two destinations, shop count and pedestrian allowance. After approval use **new** `mods/base/blocks/grade_court_trial.tscn` off the live map, with `core/blocks/block.gd` and `core/block_scene.gd`. Borrow the walk-in and terrace conventions of `mods/base/blocks/damhead_upper.tscn` and `mods/base/blocks/damhead_promenade.tscn`. Give the garage a separate vehicle entrance and a recognisable pedestrian exit. Keep the step-free path visible from both approaches. Have two people walk it before extending navigation. If they need a floor selector to find each other, change the opening, signs or entrance positions first.

**Then give directions that survive the garage.** [Measured] `core/map_view.gd:855` tests horizontal proximity for an ordinary waypoint outside self-drive. [Inferred] In `core/city.gd` route cars to the correct street entrance. Keep an optional shop destination in `core/map_view.gd` until the player reaches its connected landing at the right height. Preserve ordinary pins and the existing self-drive handoff. In `core/walk_net.gd` identify the upper door, café, parking exit and trail by their own landings. Join them only by a walkable ramp, stairs or passage. Do not join overlapping paths through a ceiling. Give one present resident a trip using `mods/base/scripts/ambient.gd`, `core/street_errand.gd` and `core/npc.gd`. Block the stair, observe the ramp detour, then let them resume ordinary movement.

**What would earn a second block.** Test a player directly below the target, a guest above, a shuttered shop and a return after unload. Check simultaneous arrivals, a delivery clear of walkers, no false completion below, no witness seeing through concrete and no disappearing pedestrians across the opening. Inspect room boundaries in `core/blocks/rooms.gd`. Compare wrong entrances, time to meet, worst frame and visible draws from the lower street, upper arcade and ramp against the flat control. Keep the extra level only if people use both approaches and can get back to the car unaided.

**Cost and conflicts.** Reach depends on repeating the pattern. Navigation, visibility and multiplayer make this dearer than 16A. H02 covers exterior occlusion and cannot author the block or seal its openings. H01 for release comparisons, H04 for crowd limits and H05 only if memory policy comes up. No B prerequisite. No rank 15 vehicle save, rank 40 fake window on a usable door, new charges or mode change. Preserve Damhead's flat centre and through trail. Site selection waits for placement reconciliation and map approval.

### 17. A rumour the player can investigate • impact 4 / cost 3

**At the mill.** A neighbour says the wheel sometimes keeps turning after the sluice shuts. It sounds implausible until you hear the machinery from the other side of the wall. Have a friend close the gate while you watch. Can you explain it? No entry appears in a quest log.

**First comparison.** In `core/sluice.gd` and `core/blocks/mill_drive.gd` check the real coast-down and sound range before adding anything. Use one observation in `mods/base/scripts/talk.gd` and `mods/base/talk/regional_talk.json` with a local witness and an expiry. If the event is too brief to trace, change the vantage or the clue first. Give two observers different fragments of a true event. Never manufacture a sighting or poll absent residents.

**A useful consequence.** Next compare a stopped quarry shift using `core/blocks/quarry_drive.gd`, `mods/base/hours/works.json`, `core/npc.gd` and `mods/base/people/reactions.json`. One present operator checks the stopped equipment when safe. Restoring power outside hours cannot open the shift. Let ordinary work resume when conditions permit. Defer repair crews, lasting faults and income effects. Check restart, danger, no witness and guest arrival halfway through. No H/B prerequisite. B04 for any new public hook. No generated scene edits. §4H, V8.

### 18. A bench that stops being a seat • impact 4 / cost 3

**On the street.** Two neighbours talk. One sits, the other approaches. A car dislodges the support. The sitter falls, the walker steps clear and nobody sits in mid-air. Once safe they might exchange a fresh line, check on an injured friend or leave.

**First comparison.** [Measured] `core/seats.gd` already frees sitters on a vehicle strike and checks loose-seat tilt. [Inferred] Start with a movable seat in `mods/base/props/bench.json`. In `core/seats.gd`, `core/npc.gd`, `core/prop.gd` and `core/knock.gd`, trace reservation, arrival, occupied use, loss and recovery. If a path goes stale, resolve the support again at arrival and clear all its reservations once on invalidation. Reuse the single reaction table in `mods/base/people/reactions.json`. Cancel the interrupted errand under P3. Start a new interaction only when both parties remain safe and interested.

**Limit and proof.** Compare moving, toppling, removing and re-placing the seat with a guest approaching it. A supported moving seat should still work. Reject duplicate throws, ghosts after cell reload or a person trapped waiting. B02 only for a later anchored street bench, B03 only for a saved broken key, B01 for loose retention. No expansion of the sign list here. §4D, V4, V5.

### 19. A photo album made by exploring • impact 4 / cost 3

**At a viewpoint.** Photograph the turning mill wheel. The local album shows your picture, a place caption and the working wheel. Come back at dusk with it still and get a second view for comparison. You can keep any picture, with no checklist covering the screen.

**First comparison.** Extend the existing local note in `core/photo_mode.gd`. Use **new** `mods/base/photo/subjects.json` to identify one subject and a few visible points, with `core/blocks/mill_drive.gd` as the state source. At capture, require useful framing and an unobstructed view to the subject. Save the shot-time caption beside the image only on success. Start with a local contact sheet grouped by place using **new** `core/photo_album.gd`. Read thumbnails on demand. Older photos remain viewable without a tag.

**Limits and proof.** Test a wall, a sliver at the edge, moving the camera after entry, a failed save and a deleted picture. A photo of the same subject never needs to overwrite another. No uploads, private player identification, cash or comparative timing. No H/B dependency. Use existing subjects away from map work. §4H, V8.

### 20. A pane that breaks and a prop that chars • impact 4 / cost 3

**What changes.** Shooting a sealed storefront breaks one pane, kills its glow and leaves a visible backing. An actual door alongside still opens into continuous space. A wooden crate destroyed by flame leaves a temporary scorched shape. An ordinary impact does not.

**Scope.** For the pane use `core/windows.gd`, `core/block_scene.gd`, `core/blocks/night_glass.gd` and **new** `mods/base/blocks/research_storefront.tscn` as an isolated future fixture using existing original materials. For the crate use `core/prop.gd`, `core/city.gd` and `mods/base/props/crate.json`. Reuse the existing burn flag and glass audio. No second sound system or citywide pane scan.

**Dependencies and limits.** Independent of building occluders. B02 excludes buildings. B03 concerns street keys, not cosmetic scorch marks. Check H03 bake scope and H05 cached-root reuse, coordinate Q33's night-glass file, and leave S01 impact routing intact. Compare cold and warm return, another guest still present, late join, repeat shots, a blast and a real doorway. Reject duplicate crime events, light leaks, invisible barriers in a usable opening or a mark returning after expiry. See §3G.

**A second control from V5.** Compare a heat-destroyed wooden crate and equally damaged metal using `core/kinds.gd`, `mods/base/materials/wood.json` and `mods/base/materials/metal.json`. Apply the existing material response before selecting the aftermath. The same last point of health should not create a different fire solely because the instigator was a player or a resident.

### 21. Different kinds of racing on the same roads • impact 5 / cost 4

**First new vehicle class.** A rider takes a dirtbike from a high start to an open finish. One route is short and awkward, another longer with room to carry speed. Try them as separate courses first. Compare split times at the shared final approach. A signed choice of line can come later if both routes remain competitive.

**Implementation.** In `mods/base/scripts/races.gd` make the current loops expressible as ordered gates with explicit start, finish, lap count, direction, corridor and eligible vehicle families. Put one trial in **new** `mods/base/racing/courses.json`. Use `mods/base/vehicles/dirtbike.json` and `core/vehicle.gd` to check the actual rider and vehicle. Leave `core/self_drive.gd` eligibility alone. Replace wrap-around at an open finish, use swept gate crossings and reject skipping, reversing or crossing the road underneath. Keep traffic and public access intact. Test an existing loop unchanged before the descent.

**What earns another format.** A car sprint can reuse the open finish. A boat slalom needs buoy pairs and water height. An aircraft course needs oriented gates in three dimensions and a safe missed approach. Compare one landing judged on alignment and stopping distance before proposing an entire school. No automatic unlocks. The existing car path needs different gate checks for both. See the comparison below for candidate files.

**Limits.** No H/B prerequisite on existing routes. H03 before any shaping, H01 before performance claims, B04 if exposing new public hooks. Do not assume a suitable descent exists until surveyed. No new track or town commitment. §5, V8.

**Alternative paths.** [Inferred] One fork offers either branch as the next legal gate. The first correct crossing commits the rider to that path through a common rejoin. Test both directions of misuse, vertical overlap and a late change of mind. Compare path lengths and times by vehicle before combining results. An eventual relay needs a real changeover area and equipment in place. Keep open sprints, water gates, landing practice and relays as alternatives to evaluate in that order, without promising all four.

### 22. A dartboard for one visit or a rematch • impact 4 / cost 3

**At the bar.** Play three throws alone. A friend can challenge the total with the same number of throws. Try a second rule on the same board where the first player chooses a sector and the second tries to match it. No matchmaking or empty seats required.

**First comparison.** Use **new** `mods/base/scripts/darts.gd`, **new** `mods/base/darts/practice.json` and **new** `mods/base/blocks/research_board.tscn`, with `core/offers.gd` for entry and `mods/base/scripts/arcade.gd` as a reference for releasing a station. Anchor the board and throw line in the same local space. Let aim set direction and release set the throw. The host checks the turn and position, resolves one hit against the board, scores by radius and angle and leaves a visible mark. A miss counts. Use a dedicated game action separate from ordinary weapons. Clear the throwing lane if a passer-by interrupts before release.

**Limits.** Give pad and mouse the same visible aiming information. Check centre, wire boundary, miss, repeated request, leaving between throws and a late observer. If a watcher cannot tell whose turn it is, fix that before adding rules. Use one short optional reaction after a completed game. No repeatable regard gain, forced drink purchase or wager. No H/B prerequisite in isolation. H03/H05 for any later venue change. Research §6B and §6E.

### 23. One lane, two players, one quick game • impact 4 / cost 4

**At the bar.** A solo player rolls at a small pin arrangement. A friend can take the next turn. One pin left standing becomes a challenge to each other. Anyone at the bar can see the result. Both players can leave after a single exchange.

**First comparison.** Try one lane, a short rack and equal turns in **new** `mods/base/blocks/research_lane.tscn`, **new** `mods/base/scripts/lane.gd` and **new** `mods/base/lanes/practice.json`. Use `core/offers.gd` for joining and `core/prop.gd` as the rigid-body reference. Set aim and force, then commit the roll. The host validates turn and release, settles the pins, counts fallen pins once and shares the result. Compare one easy straight shot and an angled spare. Give the player a short result and a rematch offer. Test the feel before committing to regulation scoring, art or a full alley.

**Limits.** Reuse the release-on-exit pattern in `mods/base/scripts/arcade.gd`. A bystander moving a pin invalidates that throw and offers a reroll. A disconnect releases the turn. Reset only equipment owned by the lane, never a player's loose property. No forced spectating, wagers or shared pause. No H/B dependency for a fixture. H03 and H05 before map integration. Neither Oxgate address is authorised for modification. §5, owner activity discussion.

**Decision against darts.** A short round should make people watch the pins after release. If observers only look at the score, the simpler board at rank 22 may already deliver the same sociable turn-taking. Keep a full scorecard optional until a one-frame rematch earns a second visit.

### 24. Watch six residents play Ultimate, then join • impact 4 / cost 5

**What you see from the pavement.** A player in a light bib plants a foot and pivots. Their teammate sprints towards the end zone and takes a defender with them. The second receiver breaks back into space, catches the short pass and immediately looks long. A defender reads the next throw. Now everyone turns and runs the other way. You can tell who won possession without opening a scoreboard. You can watch a whole point, join at the next break or suggest a separate game of catch.

**Why start with NPCs?** Three a side is the smallest equal game with two receivers per thrower. It makes spacing, marking, anticipation and recovery visible without waiting for six people online. It also exposes the hardest part early. If everyone chases the disc or the score depends on animation timing, a human control scheme will disguise the problem. A one-on-one catch drill is the cheaper diagnostic before trying the full point.

**How the experiment would work**

1. **Prove a throw.** In an isolated copy of the existing ground, have two residents pass from rest, then lead a moving receiver. Add a third who can step into the lane. Give each release a sequence number. The host sweeps the spinning disc from the last position to the next against reachable catch volumes, bodies, ground and bounds. Resolve events in time order. A blocked flight cannot be caught on the other side. If two valid catches are genuinely simultaneous, trial offensive retention and log the tie. Confirm control and landing before awarding a point. Use the same flight whether or not the intended receiver is there.
2. **Play a point without humans.** Use six willing, unoccupied residents within the existing population allowance. Use contrasting bibs and a second cue such as a stripe. A holder pivots, one runner cuts towards space and the other offers a reset. One defender marks, two cover. The host revisits choices on possession changes and staggered decision ticks. Disc motion still runs at physics cadence. Begin with readable short throws and a seven-second marked count. Keep the first comparison to one point, then switch ends. No full-season schedule.
3. **Make it interruptible.** A drop, interception, boundary call or stall visibly changes possession. A loose obstacle can force a reset. A car, fight or injury can end play through ordinary reactions. Do not convert a harmless pass into an assault, suppress a real collision or send a frightened person back to their old spot. If the field is short of players, allow casual catch or let it go quiet. One guest leaving never cancels a match another is watching.
4. **Invite the player only after the point reads well.** At a stoppage offer “Join light team” or “Keep watching”. One NPC steps off voluntarily. On offence aim ahead of a runner, hold to set power and release to throw. Allow pivoting, an optional catch assist and a visible mark count. On defence intercept by position. A second guest can take a place on either team. Walking away gives up the slot at a safe stoppage. Leaving during possession first releases the disc under host control. No forced camera, fee or permanent team allegiance.

**Proposed files.** **New** `mods/base/scripts/ultimate.gd` for field, possession and scoring, **new** `mods/base/sports/ultimate.json` for field bounds, team sizes, colours, decision intervals and count, **new** `mods/base/props/flying_disc.json` for flight values and **new** `core/disc_flight.gd` for the shared trajectory calculation. Use `mods/base/blocks/sports_ground.json` as a read-only geometry reference. Check `core/prop.gd` for free-body handoff. Use `core/npc.gd`, `core/street_errand.gd`, `mods/base/scripts/ambient.gd`, `mods/base/people/poses.json` and `core/figure.gd` for participation and visible movement. Only the later playable step needs `core/offers.gd`, `core/player.gd` and `mods/base/controls/default.json`. Use `core/net.gd`'s existing sharing path for the field, score, phase and disc sequence. Reuse ordinary resident motion. No fake peer IDs for NPCs or second movement controller.

**Go or stop.** Use [the mirrored possession tests](RESEARCH_CONSOLIDATED.md#c-what-to-observe-before-a-player-takes-a-place). A sideline viewer should be able to name the open receiver, identify a turnover and see a legal score. Require a legal reset after a stall, no duplicate possession and no leftover activity when everyone leaves. If the throwing drill is enjoyable but six residents cannot play a readable point, keep casual catch as a smaller option for review.

**Conflicts and cost.** [Docs] People P1–P10 govern reaction priority, one errand, separate IDs and no off-screen simulation. [Inferred] Start one nearby game at most. H04 retains the crowd defaults. H01 governs release performance claims. H03/H05 before any generated or cached placement. B04 for newly published events. B01–B03 do not own the match disc or score. No existing card is superseded. Keep both map waves untouched. Sandbox can offer immediate practice. No Bull can respect hours and attendance without adding a mandatory schedule or changing defaults. This is the first proposed NPC team-sport experiment, not a claim that the current game can run it.

### 25. Ride the quarry load • impact 5 / cost 5

**At the works.** A friend spots the cut block moving past a ledge and tries to ride it. The operator stops the works halfway, the rider changes their mind and jumps clear. On the next pass they make the crossing. It works as a solo timing challenge too. There is no objective marker or scripted reward.

**First comparison.** Inspect the real clearance and support on the existing cycle. In an isolated copy, couple one solid platform to the same run clock, rotation and hook drop as the visible load. Use `core/blocks/quarry_drive.gd`, `core/blocks/mill_drive.gd`, `core/sluice.gd`, `core/player.gd` and **new** `mods/base/blocks/research_hoist.tscn`. Use `core/blocks/lift.gd` as a moving-body reference and `mods/base/blocks/quarry_crane.tscn` as a read-only geometry reference. Preserve working hours and coast-down. Carry riders through both rotation and lift while supported, releasing them on a jump. The host decides the machine state. Check feet and platform agree from the guest view.

**What would earn more work.** Test two riders, a blocked landing, a stop at height, operator disconnect, a late join and a cell boundary. Never trap the rider when power stops. If direct controls are later justified, consume the operator's input once and visibly release it on exit. Only after a reliable crossing consider attaching freight, a tow connection or a forklift. Require usable contact, capacity and clearance for every eligible operator. Never infer eligibility from livery. Do not start with rope simulation, a fleet or a guaranteed police takedown.

**Limits.** No H/B prerequisite for an isolated comparison. H03 and H05 before baked or cached placement, B04 for public controls, rank 30 for any later dropped obstruction. The Wave 2 pit draft and locked Wave 1 park remain untouched. §4D, V1, V3–V5.

**Reuse from V8.** Make sure the second visitor can still operate the works after the first has left. Keep the machine useful outside any challenge. A spent timer, score or completed ride must never remove shared equipment.

### 26. Injuries and relationships that survive a return • impact 4 / cost 4

**What changes.** An injured resident shortens the affected step. On the next meeting a neighbour backs away from someone who hurt them. The player can recognise the cause from the encounter, a short line and the existing card.

**Scope.** `core/human_rig.gd`, `core/figure.gd`, `core/npc.gd`, `core/mood.gd`, `mods/base/scripts/people.gd`, `mods/base/people/moods.json`, `mods/base/talk/barks.json`, `core/main.gd`, `core/world_save.gd`. First confirm that gait is missing on the affected path. Derive it from existing injury state, leaving `core/body_health.gd`'s pace penalty alone. Separately reconcile peer and lasting IDs, then support bounded resident ties. Do not promise cross-session memory until the host can restore it.

**Dependencies and limits.** [Docs] [People §13](../people.md) places resident regard after Job 11 and the resident-doer work. No H/B prerequisite. Coordinate world-save work with B03 and rank 33. B04 applies if adding a public event. Check a different joining peer, resident eviction, blocked sightline, one changed relationship and a quiet return after recovery. One mood system, at most four kept thoughts and eight resident ties per cast member. No background simulation, raw psychology in guest messages or extra permanent HUD.

**How this differs from rank 8.** Rank 8 tests one deed in the current session. Here reconcile the body’s short-term regard, cast grudge and lasting identity before saving a relationship. Migrate the scale deliberately and verify that anger thresholds still work. Only a safe, recognised encounter can lead to a greeting or a practical favour. Use a warning first. Opening a locked workshop, changing prices and ignoring crimes all require separate authority. For movement, compare the existing optional `core/stagger.gd` path with a recoverable step on a light nudge before changing `core/active_body.gd`. Keep `mods/base/rules/active_ragdoll.json` off by default. Reject guest disagreement about whether the person is standing. §4A and §4D, V2, V3, V7.

**A companion who helps in a specific way.** V8 suggests testing one useful decision before adding recruitment. A willing local gives directions through rank 10. A loyal companion with an injured friend uses rank 2. In danger, use the existing reaction priorities. Check refusal, distance and the player leaving. Do not create a permanent follower, expose private motives or promise driving or combat skills the person lacks.

### 27. Two friends in one rally car • impact 4 / cost 4

**The difference from a faster lap.** A navigator gets the next two landmarks and their distances. The driver watches the road. They can call the next direction with a button or speak to each other outside the game. Miss a junction and the pair can work back together. Swap seats for a rematch. Solo play retains ordinary cues.

**First comparison.** Build on ranks 10 and 21. In `mods/base/scripts/races.gd`, `core/map_view.gd`, `core/vehicle.gd` and `core/net.gd` pair two consenting occupants for one route. The host associates the run with course revision, car, participants, start time and next gate. Validate the ordered path and elapsed time against host observations before recording a shared result. Use the existing pace target as a fallback. Keep local practice separate from verified competition.

**Limits.** No H/B dependency. B04 for public race events. Test delayed messages, skipped gates, a navigator leaving, changing driver and a late spectator. Loss of the navigator offers unranked solo continuation. Never penalise the other players in the world. Defer full race grids and AI opponents until two humans can finish and retry reliably. §5, V8 and owner activity discussion.

### 28. Challenge a friend on a shared road • impact 4 / cost 4

**On the street.** Meet at the same flags, accept a challenge and start a few seconds apart. The second driver sees the first driver's time at each split. Either can finish first on elapsed time. Passing traffic stays real. This provides direct competition before adding a grid or a field of artificial drivers.

**First comparison.** Build on ranks 13 and 21. Extend `mods/base/scripts/races.gd`, `core/vehicle.gd`, `core/net.gd` and the **new** `mods/base/racing/courses.json` from rank 21. The host stores the course revision, entrant, nominated vehicle, permitted assistance, start crossing, next allowed gate and finish crossing. Interpolate crossing times between observed movement samples. A disputed gap or changed vehicle yields an unranked result with an explanation. Keep practice available without the second driver. Reserve no public lane or vehicle.

**Limits.** Compare paired starts, a slower first car, an outsider blocking the line, a missed gate, a duplicated finish, mixed assists, different latency and disconnect. Offer a rematch without moving either car. Separate cars and classes before publishing comparative results. No H/B prerequisite. H01 for frame claims and B04 for new public events. No static cash prizes, forced ghosting or traffic removal. Research §6B.

### 29. Fish from the bank with a friend • impact 4 / cost 4

**At the water.** Cast from two neighbouring spots. The float in shelter starts to move. A stronger tug asks you to ease off, then reel while the line slackens. The other player can see the bobber and the catch. Both can keep talking, leave or try a different bank. A small private note records the place and conditions of a first catch.

**First comparison.** Start with one fixed bank, an original rod and float in **new** `mods/base/blocks/research_bank.tscn`, **new** `mods/base/scripts/fishing.gd` and **new** `mods/base/fishing/bank.json`. Use `core/offers.gd`, `core/city.gd` and `core/weather.gd` for access, valid water and reported conditions. The host validates reach and obstruction and picks a bounded bite window. Resolve waiting, strike, tension, landing or release by state changes. Send those transitions to nearby players. Render the line locally. No per-fish simulation or rope solver. Start with one catch and two possible spots. Verify that choosing the spot matters before adding weather variants.

**Limits.** Show a failed cast immediately. Pair visual cues with sound and offer hold input. Test a dry patch, bridge, interrupted cast, two guests, exit, moving off the bank and a disappearing float. A released catch cannot be sold or collected again. No sales, daily quota, boat attachment or Damhead shore work. No H/B prerequisite for a fixture. H03 and H05 before placement. Research §6B–C.

### 30. One obstruction that can change a pursuit • impact 4 / cost 4

**What changes.** A visibly supported stack falls into one lane after contact. Every driver can be caught by it, including the player. Traffic can pass around it and recover. A near miss produces no collapse. No scripted takedown or guaranteed escape.

**Scope.** `core/knock.gd`, `core/city.gd`, `core/vehicle.gd`, `mods/base/scripts/ambient.gd`, `mods/base/knocked/loose.json`, **new** `mods/base/street/load_stand.json` and **new** `mods/base/props/fallen_load.json`. Reuse a single host-controlled body before considering multiple pieces. Placement would require its own later section review.

**Dependencies and limits.** Build on the B02 sign path after confirming support shape and mass. B01 governs only off-chase retention. B03 is required for a lasting broken support across restarts, never for saving loose fragments. H03 before changing any shaping script. Test two simultaneous rams, a blocked bus and guest rejoin. Protect signal posts, emergency access, the remaining lane, the 400-object default and wanted cleanup. No new permanent map obstacle. See §3G.

**Improvement from V4–V5.** Use a physical support that can fail from either direction. The same load must block a friend, a bus or the player on the way back. A driver who spots the hazard early can avoid it. Leave the crane out of this comparison so a bad route can be distinguished from a failed hoist.

### 31. More visible street life within a measured frame budget • impact 5 / cost 5

**What changes.** Approaching a busy crossing should bring real cars and pedestrians into view without a spawn hitch or duplicate stand-ins. Begin with unchanged near counts. Compare staggered creation against current behaviour. Explore smaller far batches only if camera sweeps show excess drawing. Test one opaque building core separately.

**Scope.** `mods/base/scripts/ambient.gd`, `core/far_crowd.gd`, `mods/base/traffic/reach.json`. H02's proposed **new** `core/occluders.gd` and `core/city.gd` remain separate from the traffic experiment. H04 alone owns raising `mods/base/rules/traffic.json` and `mods/base/rules/pedestrians.json`. Do not turn on separate-server physics as part of any of these comparisons.

**Dependencies and limits.** H01 parity and a windowed table before H04. H02 must beat repeated frame-time spread without hiding openings. H03 before bake-affecting work. H05 is a cache experiment, not drawing or traffic headroom. The script changes are outside H04's data-only scope. Compare the same route at dawn and rush hour, in both views, with draw counts, p99 and worst gaps, guest bytes, visible handovers and spawn counts per step. A quieter empty street is not a win. See §3E.

**Improvement from V1, V3 and V6.** Film a repeatable roof-to-street sweep at dusk, including foliage, an approaching pair of headlamps and a train passing behind an opaque wall. Step through the handover for a single missing frame, a duplicate light, a visible wheel behind a wall or collision before the object appears. Use the existing `core/far_crowd.gd` lighting as a control. Inspect `core/city.gd` and `core/block_scene.gd` only for a reproduced transition. Never hide a streaming miss by slowing the player's vehicle.

**V9 and the sports ground.** Compare an empty field, six ordinary walkers and one live point. Drive out and back with a guest remaining, repeat with everyone gone and compare the next arrival. Use `tools/soak.gd` as the long-run reference, not a claim of a visual result. Check `core/daylight.gd` and `core/haze.gd` at the same skyline through dawn, dusk and clear noon. Count stale roster entries, frame gaps and civilian silhouettes while a separate pursuit passes. Keep normal speed and all legal routes. See research §8.

### 32. Explain which mod won • impact 3 / cost 3

**In the menu.** A player expects a new handling value. Selecting the car shows the original value, the later accepted replacement and a rejected third entry with the reason the second still wins. The player can tell a deliberate override from a broken pack.

**First comparison.** Capture the loader's actual decisions as they happen in `core/mod_loader.gd` and `core/mod_guard.gd`. Show a read-only view in `core/trainer.gd` and `mods/base/menu/base.json`. Start with one vehicle ID. Compare it with an intentionally repeated ID, a missing model and a replaced sound. Separate an accepted whole-file override from an individual merged key. Show an unknown source honestly. Limit recorded fields and display mod IDs and relative names only. Leave load order, the saved game and join checks unchanged.

**Limits.** H01 before claiming loose-mod parity in release. B04 only for a public scripting interface. No implicit merge or live enable/disable. A user should identify which definition to inspect without opening the log. §4F, V6.

**V9 and release contents.** For a future release review compare the selected commit, `launcher.json` exclusions and actual output of `tools/pack.ps1` against which activity scripts, test fixtures and supporting data are intended to ship. Launch the same package and verify one advertised venue and one override. A present file may be unreachable and a hidden example may still be included. Keep the archive inspection read-only. Do not strip retained tools or examples without checking dependencies. Separate this review from H01 timing.

### 33. Safe guest balances and an optional garage service • impact 4 / cost 5

**What changes.** A returning guest finds their own balance and can decide whether preserving a damaged car is worth a trip to an open garage. A broke player can still play. No new income while away.

**Scope.** `core/purse_loss.gd`, `core/economy.gd`, `core/bank.gd`, `core/main.gd`, `core/world_save.gd`, `core/offers.gd`, `core/vehicle.gd`, `mods/base/economy/trades.json` and **new** `mods/base/economy/goods/repair.json`. Check privacy and lasting identity first, independently of new spending. For a service, send a vehicle reference, never a price. The host checks keeper, presence, damage, quote, funds and repeat requests. Debit once for one successful repair or leave both states untouched.

**Dependencies and limits.** No H/B prerequisite. Coordinate save fields with B03 and rank 26. Follow [the economy test plan](../economy_test_plan.md) before implementation. Compare free replacement, a fixed repair and a paper-only front with a disclosed conversion fee. Measure hours 2–3 and a whole game week as in §3F. Reject a mandatory loop, double charge, guest balance leak or loss on reconnect. No new bail, upkeep, payout, heat discount, reputation gate or default switch.

**Improvement from V1, V5 and V7.** Ask a player to choose between free replacement and preserving a car whose damage and identity they recognise. If both outcomes feel identical, a paid repair has no demonstrated value. If players avoid driving because they fear the bill, keep free recovery and drop the charge. Familiarity can give a social welcome without changing the fixed price.

### 34. Explain the steps before a fault • impact 3 / cost 3

**In a report.** A rider reports falling through a stopped platform. An attached sequence shows whether the support disappeared before or after the stop. A second example follows a seat reserved just before destruction. A screenshot alone cannot settle that order.

**First comparison.** In `core/bug_report.gd`, `core/hooks.gd` and `mods/base/ui/bug_report.json` trial a tester-only rolling list of the last 16 relevant events for the reporter, an initial design bound. Use existing events where available. Record relative order, role, action and outcome. Mark missing events as unknown. On explicit inclusion, preview the small sanitised summary and use the existing report route. Keep the host's observations distinct from the guest's account. Clear on world change. No continuous upload or automatic recording of conversations.

**Limits.** Keep the existing size and rate limits and §4F privacy exclusions. Test with unrelated players nearby, a repeated report and an event burst. Stop if the sequence cannot distinguish the two fault orders. No H/B prerequisite for local recording. B04 if publishing new hooks. V4–V6.

### 35. Local radio preferences and weather • impact 3 / cost 3

**In the car.** Rain starts. At the next eligible programme change, a short local weather line accompanies the station title. Drive under a roof and hear the outside rain soften while the programme keeps time. Change cars and the same station is still at the same moment.

**First comparison.** Use the existing announcement in `core/radio.gd:677–702`, the clock and state in `core/weather.gd` and `core/weather_keeper.gd`, and **new** `mods/base/radio_bulletins/weather.json`. Choose one line from the shared weather transition and programme boundary. Give it an expiry, suppress repeats when retuning and give urgent gameplay cues priority. Compare listeners inside and outside a car, late arrival, rapid weather changes and radio off. No new recording, track retiming or private dispatch information.

**Limits.** No H/B dependency. Stop at one weather example if players miss it or it crowds the display. Public traffic news would need a confirmed public incident and an expiry first. §4B, V1, V2.

**Regional tuning from V8.** [Measured] One base station folder was present. [Inferred] Only compare tuning when two playable, authorised stations are available. Pass the origin district from `mods/base/scripts/ambient.gd` to `core/vehicle.gd`. At first eligible entry in `core/radio.gd` weight the stable selection using optional data in `mods/base/districts/farm_town.json` and `mods/base/districts/industry.json`. Keep all stations available, fall back when a station is missing and preserve off or manual selection across boundaries. Compare several cars of the same type in both places, then drive one across town. No new programming or licensing budget assumed. §4H.

### 36. A short performance other people can join • impact 3 / cost 4

**Inside a venue.** One player picks up an instrument and a friend joins on a second one after a visible count-in. A passer-by can listen and leave without accepting an invitation. Try the same space with one performer first. A film or a cabinet needs no music activity to work.

**First comparison.** Reuse `mods/base/scripts/guitar.gd`, `mods/base/guitars/test_guitar.json` and the shared time reference in `core/radio.gd`. Compare immediate local feedback against an optional shared count-in with a small listener buffer. Use separate holder checks for each place and sequence inputs once. Never delay a player's movement or change the station clock. Test a missed start, jitter, duplicate input and one person leaving halfway through.

**Limits.** Verify access to the existing instrument first. Keep ordinary solo input available. If nearby listeners hear double attacks or timing feels worse, retain the single instrument. Use existing original sounds only. No song library, saved performance or external service. No H/B prerequisite. B04 if public timing events are added. Research §6B–C.

### 37. Steer a parachute to a chosen landing • impact 4 / cost 5

**Above the city.** Jump from an aircraft, pick a field and steer towards it. Try the same descent again for a more precise landing or simply walk away and explore. A single movement ability supports travel and sport.

**First comparison.** Use the existing held exit and flight state in `core/player.gd` and `core/vehicle.gd`. Add a bounded deployed state with **new** `mods/base/rules/parachute.json` and a visible canopy using `core/figure.gd`. Require a free airborne player, preserve initial motion, ease into a limited descent and allow steering. The host validates deployment and landing through `core/combat.gd`. A predicted guest must see a correction if deployment came too late. End on ground, water or death. Show a clear refusal at an invalid time.

**Limits.** Test a roof edge, an obstruction, a late pull, water entry and a passenger jumping while the pilot continues. Never cancel existing fall harm simply because the button was pressed. Compare accuracy only after safe flight is repeatable. No compulsory licence, new airport, persistent equipment economy or unreviewed mode default. H01 for high-speed performance claims. No B dependency. §4H, V8.

### 38. Take turns shooting at one basket • impact 3 / cost 4

**At the court.** Sink a shot from a chosen spot. A friend can try to match it. A solo player can practise a bank shot with no roster, opponent or clock.

**First comparison.** Use **new** `mods/base/props/practice_ball.json`, **new** `mods/base/blocks/research_basket.tscn` and **new** `mods/base/scripts/hoops.gd` with `core/prop.gd` and `core/offers.gd`. Compare the existing `mods/base/props/ball.json` before choosing size or rebound. The host validates the holder's release, then scores once on a downward crossing through the rim after entering from above. The player can see the release point and watch a miss. Return only the activity's unheld ball once clear.

**Limits.** Compare a bank, rim bounce, upward pass, two people grabbing the ball and a ball leaving the court. A generic ball in a block proves no court rules. Keep the first experiment off the locked southwest map. No H/B prerequisite. H03/H05 before placement. Defer defensive AI, passing teams and a league. Research §6B–C.

### 39. Optional development through activity • impact 3 / cost 5

**On a return trip.** A regular swimmer catches their breath a little sooner after the same crossing. A newcomer can still reach the same bank. A player who never swims loses nothing.

**First comparison.** Compare the unchanged route with one small, capped recovery benefit after sustained active swimming. Require host-observable movement in water. Ignore idle time, being carried and repeated inputs against a wall. Show a difference through recovery, without another permanent meter. The likely scope is `core/player.gd`, `core/main.gd`, `core/stamina_view.gd`, `mods/base/rules/stamina.json`, `mods/base/rules/swimming.json` and **new** `mods/base/rules/activity_growth.json`. [Measured] Stamina is local today (§4G). [Inferred] Keep this a session-only comparison until validation, correction and reconnect can be proved.

**Limits.** Sandbox keeps immediate options and the stamina-off setting. No Bull would need explicit opt-in. No H/B prerequisite. Check both swimmers can finish, a guest cannot grant themselves progress and turning the option off restores the baseline. Try existing wardrobe expression first. For a cheaper visual comparison, let one talk line notice a visible colour chosen in `core/wardrobe.gd` via `mods/base/scripts/talk.gd` and `mods/base/talk/city_life.json`. Check a changed outfit, a covered item and no repeat on the next greeting. Never turn clothing into proof of identity. Defer changed body meshes, training venues, additional fighting styles and persistent stats. No hunger, fitness decay, paid unlock, forced tutorial, driving advantage or traversal gate. V1, V7.

**V8 alternative.** Let players demonstrate improvement in a race split, stopping distance or a controlled landing first. Only revisit trained recovery if it adds a different decision. A weak performance cannot lock a vehicle, road or town.

### 40. Depth behind sealed upper windows • impact 2 / cost 3

**What changes.** In a side-on drive, a few upper rooms appear to have depth. First compare the existing lit interiors against a single original box-projected room. Stop if a moving player cannot distinguish them or the effect costs more than the street can afford.

**Scope.** `core/blocks/night_glass.gd`, `mods/base/painted.json` and the isolated storefront fixture in rank 20. Reuse one material, keep real sightlines at street level and remove the illusion before distant handover.

**Dependencies and limits.** H01 for comparable timing, H03 for cache compatibility, H02 for opening checks only. Coordinate Q33. Never include this shader experiment in the H02 occluder measurement. Check a close oblique view, dusk, dark panes, roof view and a warm reload. No copying art or procedural expansion across whole towns.

### 41. Try one vehicle setting safely • impact 2 / cost 4

**For a mod author.** Preview one allowed sound-pitch change on the next local test car and compare it with the untouched original. Cancel and spawn again. The old value returns without repairing a save.

**First comparison.** Only after rank 32 explains the chosen definition, validate a temporary copy through `core/mod_guard.gd` and `core/mod_loader.gd`. Use `core/trainer.gd`, `core/vehicle.gd`, `core/car_sound.gd` and `mods/base/menu/base.json` for an isolated offline preview. Read the candidate value from a local test definition. Reject invalid values before a spawn. No global reload, disk write, live script execution, existing-vehicle mutation or server-side gameplay change.

**Limits.** In `core/main.gd` and `core/net.gd`, discard the preview before joining, hosting or leaving the test and compare the next normal load with a clean launch. H01 for release claims. No B dependency unless a public API is added, then B04. Drop this if normal restart and diagnostics solve the iteration problem. §4F, V6.

## Video 10 refinements to existing priorities

[Inferred] These [secondary ideas from §9C](RESEARCH_CONSOLIDATED.md#c-smaller-discoveries-worth-carrying-over) inherit the parent comparison's priority, impact and cost. Try them within that scope. No extra systems or locations are assumed.

| Rank • impact / cost | What to try and how to tell it works | Candidate files and limits |
|---|---|---|
| 12 • 4 / 3 | Put the same original service mark on a shop bin and a yard sign. Ask where the waste goes. Only then compare one nearby vehicle making a delivery during opening hours. A blocked entrance should cause a detour or a skipped visit. | Inspect `mods/base/street/bin.json` and `mods/base/props/dumpster.json` for a readable face before adding art. Use `mods/base/scripts/ambient.gd` and `core/city.gd` for a local trip under H04. No distant fleet, income or B02/B03 damage work. |
| 14 • 4 / 3 | Choose a low edge beside an existing gathering place. A rider should spot the approach, grind, land and roll out clear of walkers. Leave the line optional. | Check `core/skate.gd`, `core/prop.gd` and `mods/base/props/skateboard.json` before promising a park. No H/B prerequisite or new park. |
| 17 • 4 / 3 | Let a visible run of poles lead to a real service gate. Compare discovery alone with a resident mentioning the entrance. A player who heard nothing should still be able to take the shortcut. | Check `core/street_piece.gd`, `core/block_scene.gd` and `mods/base/scripts/talk.gd`. No H/B prerequisite. B04 only for a new public event. |
| 19 • 4 / 3 | Frame a reachable ridge beyond water or a tunnel mouth. From the lookout, use existing photo zoom to identify the starting street. Try walking and driving there. Reject the vista if it needs missing scenery or a false exit. | `core/photo_mode.gd`, `core/haze.gd`, `core/city.gd`. H01 before claiming long views are cheap. No H05 budget increase, teleport or compulsory photo. |
| 21 • 5 / 4 | Compare a technical dirt line and a wider sweep. Show the rejoin from one spectator bank. Start separately, validate each ordered gate chain and time to a shared finish. Only then try a fork that commits on the first valid branch gate. Reject skips, crossing underneath or cutting across to the other chain. | `mods/base/scripts/races.gd`, **new** `mods/base/racing/courses.json`, `core/vehicle.gd`. Keep both current races intact. [Oxgate's fairground brief](../towns/oxgate_town.md) and `mods/base/blocks/oxgate_south_58_97.tscn` are references only. No H/B prerequisite. Defer shared competition to 28. |

## Extracurriculars for a free evening

[Inferred] Two friends drive to the flags. One sets a time while the other watches, then they trade seats. On the way back they hear the mill winding down and stop for a picture. They finish at the bar with a one-pin challenge. They can also do any one of those things for a minute and leave. The street stays open. The city keeps moving and strangers choose whether to join.

### Which comparisons answer different questions?

[Inferred] The activity ranks below refer to the combined list. The first few comparisons are deliberately different. A driver can learn from a mistake, two people can laugh over a miss, and a third person can enjoy being there without keeping score.

| Candidate | The decision the player makes | What to prove before spending more |
|---|---|---|
| Finding the flags, ranks 5–6 | Can I recognise a race without asking for directions? | An eligible driver reaches the approach, understands the horn and can explain a false start. |
| A lap against yourself, ranks 5 and 13 | Where did I lose time? | Players use a visible braking point or split to change their next run. Compare a replay with just the split. |
| Sprint or dirt descent, rank 21 | Short and steep or long and fast? | Two legal approaches feel different without invisible walls or rubber-banding. Test an open car sprint before adding bike eligibility. |
| Driver and navigator, rank 27 | How early should I call this turn? | Players willingly swap roles. Either can quit without stranding the other. Keep directions available to a solo player. |
| Boat slalom or precision landing, later alternatives under rank 21 | Where should I start the turn or abandon the approach? | Use `mods/base/vehicles/motorboat.json` or `mods/base/vehicles/plane.json` with `core/vehicle.gd` and `mods/base/scripts/races.gd`. Test a buoy pair at water level or a single approach gate and touchdown zone. Do not port a road-height test to either. |
| A shared sprint, rank 28 | Can I beat a friend through live traffic? | Both know why a run counted. Neither needs a lobby, and a stranger can pass. |
| A skate line, rank 14 | Which second move can I still land? | A repeated edge cannot win by itself. A bail explains what to try differently. |
| Three throws at a board, rank 22 | A safe centre hit or a narrow scoring sector? | A passer-by can read the score from the marks. Compare one exchange with a longer round. |
| A few frames at a lane, rank 23 | Can I pick up the spare my friend left? | A bystander can call the outcome from the pin positions. Compare with simply taking turns at an existing cabinet. |
| Fishing and performing, ranks 29 and 36 | Should I cast here or wait? Can I join in without a menu? | A friend can see the fish take or hear the other instrument. A third player can simply listen. |
| Ultimate, rank 24 | Can I tell who is open before the disc leaves the hand? | Six residents can complete a point, change direction and leave the ground cleanly. Then offer a human a place. |
| A single basket, rank 38 | Try a direct shot or use the backboard? | A miss is readable from the bounce. A third party cannot turn a reset into a score. |
| A photograph or an improvised ride, ranks 19 and 25 | What changes if I come back at another hour or bring a friend? | Voluntary returns count even when the player never enters a score. |

**Start with what is playable.** [Measured] See research §5 for the cabinet, guitar and cinema implementations. [Inferred] Check their reachability in the intended build first. Can a passer-by recognise the action, join or watch, and take over when somebody walks off? If one cabinet already creates that social moment, a second score panel adds little. The lane earns its cost if the shared physical result makes spectators want a turn.

**What stays out.** [Inferred] Defer a full golf course, competitive tennis, full team leagues, a drone league, a demolition arena and billiards. Each needs a distinct skill to feel good, from reading a slope to predicting spin or moving an opponent. [The activity filter](RESEARCH_CONSOLIDATED.md#d-activity-families-and-reasons-to-stop) sets out what would justify revisiting them. A planned court or a loose ball does not prove those interactions.

**An evening should be easy to leave.** [Inferred] Use one nearby offer and an explicit choice to compete. Show the next meaningful action, the current result and how to leave. Keep physical objects visible to spectators and personal hints local. The host releases a stalled turn. Traffic, injury, closures and police continue under the active rules. Sandbox keeps free experimentation. No Bull applies whatever rules are actually enabled, with no assumed fee or automatic immunity. Compare a first attempt and a voluntary rematch on pad and keyboard with a bystander, an interruption and a late guest. Stop expanding if players spend more time getting back into the activity than making a choice in it.

### What to share between activities

[Inferred] Use the existing `core/offers.gd` interaction and the host's ordinary player, vehicle and object state. Retain the horn at the race start. A turn-based venue can copy the cabinet's approach to claiming a place and releasing it. Keep state specific to the activity until two working examples actually need the same code.

| Moment | Driver or participant | Host and observers |
|---|---|---|
| Approach | Show what can be tried, entry condition and actual cost. A refused attempt says why. | Check proximity, availability, permissions and whether the last holder has left. An unrelated player keeps their controls. |
| Start | Choose practice or a shared attempt where appropriate. A friend must accept. | Assign a short-lived attempt ID and the rules in force. Validate the participating body, seat and course or station. No global freeze or reserve on public roads. |
| Play | Keep the input responsive. Use words and shape as well as colour. Offer a quiet cue for a player who cannot hear the call. | For races validate crossings. For darts resolve the throw. For pins and balls let the host judge contacts. Send the visible outcome, not a second copy of the entire world. |
| Finish or leave | Say what decided the result, then offer retry or walking away. A failed practice attempt still teaches something. | Finalise an attempt once, release equipment even on timeout and preserve the last valid best. A returning guest sees the current turn, never a replay of a previous charge. |

**Test before adding venues.** [Inferred] Use [the matched comparisons in §6E](RESEARCH_CONSOLIDATED.md#e-what-an-experiment-would-have-to-show). The strongest reason to expand is a second voluntary attempt by someone who can explain what they will do differently. If it takes a developer to start the event, fix discovery before adding more locations. No playtest result is claimed here.

## Conflicts and work already owned

- **Release and map work.** [Docs] [Project rules](../../CLAUDE.md) and [current scope](../../NOW.md) reserve priority for faults, Oxgate, multiplayer polish and packaging. None of these ranks authorises a start. Even cheap items require owner selection. No base missions, replicated copyrighted content, new voice assets or edits to generated maps. Keep Oxgate ground and water before pieces, then roads, with cuts before bridges.
- **Wave 1.** [Docs] [Northwest](../towns/nw_spec.md) and [outer southwest](../towns/sw_spec.md) are locked, with placement following green Oxgate and packaging work. [Inferred] Treat these as the Wave 1 conflict area. The two specs state the sequence but do not explicitly label it Wave 1. Actual builder activity and completion were not verified. Keep changes out of their roads, service pads, waterways and block lists. Preserve the contrast between low rural surveillance and strict laboratory access. A shared script still needs regression checks there.
- **Wave 2.** [Docs] [Damhead](../towns/damhead.md) is locked with distinct mode expectations. [Stanehollow and the Old Pit](../towns/stanehollow_spec.md) is explicitly a draft awaiting sign-off. Avoid new placements, route changes or global district weighting that pre-empts those choices. Preserve Damhead’s easy Sandbox start and stronger No Bull scrutiny as distinct design goals. Use existing streets or an isolated test fixture. No work in `tools/make_region.py`, `tools/map_sections.json` or `mods/base/maps/region.json` follows from this proposal.
- **Video 10.** [Measured] The four Damhead placements described in the brief do not all appear in the checked region file. [Inferred] Resolve the difference with the map owner before choosing a parcel. Both 16A and 16B require separate approval even for an isolated trial. Keep the road, block and five refinements outside active map work. They introduce no new base missions, fees, surveillance rules or off-screen routines.
- **Modes and money.** [Docs] Sandbox is a toybox. No Bull aims for the fullest supported simulation. [Measured] The checked base mode folders are Sandbox and Tag. The Money rule is off. No complete No Bull preset was verified. [Docs] The December 23 mode and justice design notes distinguish a last-survivor city reset and capital exile from ordinary arrest. They flag the spawn restriction as unverified at source and leave money defaults open. [Inferred] Use those as test scenarios, without claiming the preset ships. Do not carry money or grudges across a whole-city reset by accident, or clear a friend's live world on an individual death. Sandbox must retain free experimentation. [Docs] [Economy E1–E12 and §§7–10](../economy.md) require a host mover, fixed prices, accessible recovery and private balances. Its older cell/bail sketch and exclusion of banks conflict with later justice direction and current bank code. Hold the disputed costs. A cash fee must never annul a capital judgement.
- **People and persistence.** [Docs] [People §§2,7,13](../people.md) allow host-composed labels and witnessed history. No second social database, off-screen needs or mass NPC polling. [Inferred] B03 saving a broken key cannot satisfy persistence of everything a player placed. Preserve that distinction when choosing how long damage lasts.
- **Card status.** [Measured] H01 has no comparable release table located. H02's station precedent exists. H03 has historical measurements and a scoped river change, not a general cache exemption. H04 defaults are still 16/60. H05's 2,048 MB default remains. B01's proposed helper was not found. B02 lists the sign alone. B03 has no corresponding world field. B04's `mods/SCRIPTING.md`, `tools/script_docs.py` and `tools/mod_scripts.py` exist. [Docs] The old assignment and waiver text in cards does not override current owner control.
- **Extracurriculars.** [Docs] [Oxgate frontages](../towns/oxgate_slice_fronts.md), [Damhead](../towns/damhead.md) and [the southwest specification](../towns/sw_spec.md) describe different venues. [Inferred] No venue conversion, new sporting ground, road closure, live race grid, airport change or Wave 1/2 placement follows. Do not change self-drive eligibility, Money defaults or shared world saves for an activity. Base activities stay optional. Mod events use B04 if they need new public hooks.
- **Video ideas held back.** [Inferred] The berth contract changes only by explicit choice. A weekly bias cannot raise H04 defaults or grant map permission. The quarry example does not place a new crane. Activity growth cannot become an assumed mode default. Diagnose a mod before offering a preview. Exclude passive income, mandatory routines, recurring territory defence, reload mechanics, new licensed content and a competing trainer. See §4G for the full filter.

[Inferred] For any later example, show the present behaviour first, the change, an interruption and recovery. Include the appropriate load and fault checks, matched Windows D3D12 views at up to 1080p and a guest where state is shared. Nothing on this page has been playtested or benchmarked in this pass.

## Owner decisions before any job cards

1. How far should the first Ultimate experiment go? A — two passers and an interceptor, then six NPCs playing one point while you watch. B — casual catch only. C — include a player substitution at the first break. Recommend A. Keep race discovery and darts as separate comparisons.
2. What should an unseen swap below level 7 tell the player? A — patrol behaviour and short dispatch text reflect the old car and any confirmed personal ID. B — add a last-seen ring once routing agrees. C — defer car recognition and keep personal heat only. Recommend A.
3. What should make a car worth keeping? A — verify continuity during a visit and keep free type-and-colour replacement. B — also compare an opt-in saved favourite and a fixed repair quote on paper after checking private balances. C — investigate balances only. Recommend B for research. All choices keep Money off by default, with no front or fee approved.
4. Which physical interaction should go furthest? A — prove the existing bench and try one rideable quarry load in isolation. B — test a roadside obstruction first. C — limit the experiment to panes and temporary scorch marks. Recommend A. Keep saved destruction limited to eligible B03 keys pending a separate decision.
5. How far should personal development go? A — expression and remembered deeds only. B — also compare one optional swimming recovery benefit in No Bull. C — defer character changes and prioritise town routines. Recommend A. Keep Sandbox immediately playable in every case.
