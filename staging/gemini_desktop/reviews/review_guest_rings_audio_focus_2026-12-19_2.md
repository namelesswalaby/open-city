# Review 2 (2026-12-19): the guest's load, the ramp-top rings, the audio buses, the focus

*Gemini, use 6 (the antagonist), as pasted by walaby, 2026-12-19, about 11:40. Filed by Claude on the PC; the check is `review_guest_rings_audio_focus_2026-12-19_2_checked.md`. Four questions in one file, against the use's rule 4.*

Going straight after the four places where your current plan and the live codebase are on a collision course: **multiplayer guest scaling**, **the queued 105–150 ft ramp-top roundabouts**, **runtime audio bus mutation**, and **scope expansion ahead of unplayed systems**.

## 1. Multiplayer Guest CPU & Replication Leak (`NOW.md:122` 13 FPS Session)

`NOW.md:122` `[DESIGN NOTE]` records that *"the only real two-machine session lost all sound and ran at 13 fps, and it has not been tried again."* `docs/perf_overnight.md` `[MEASURED]` profiled **host** scaling (`7 ms` to `150 ms` across dispersed players), and Item 446 added `NetBody` interest filtering (`NEAR_ON := 155.0`, `NEAR_OFF := 175.0` `[LIVE core/net_body.gd:27-28]`) for NPCs. Three massive leaks remain untouched on the **guest** and wire:

1. **Vehicles never opt into interest filtering.** Only two `NetBody.attach()` call sites exist in `core/`: `core/prop.gd:226` passes `_net_interest()`, whereas `core/vehicle.gd:881` calls `nb.attach(self, shared)` with `near_only` omitted—defaulting to `false` `[LIVE core/net_body.gd:42]`. Every moving vehicle on the entire host map (ambient traffic around all players, police pursuits, helicopters, boats) broadcasts 25–29 watched properties at `30 Hz` (`sync.delta_interval = 1.0 / 30.0` `[LIVE core/net_body.gd:58, core/vehicle.gd:871-880]`) to **every guest on the server**, even if that guest is 4 miles away in Stanehollow.
2. **Guests run `60 Hz` transform math on every invisible entity across the entire map.** On a guest, `NetBody._hide_far()` sets `body.visible = false` beyond `175.0 m` `[LIVE core/net_body.gd:137-139]`, **but never disables `_physics_process`**. Every physics tick (`60 Hz`), the guest still runs `Vector3.lerp` and `Quaternion.slerp(seen_rot.normalized(), k)` `[LIVE core/net_body.gd:187-189]` on every hidden far NPC, every world prop (`core/prop.gd:230-243` also ticks `_guest_step` every frame even when `_outbox` is empty and `carried_here == false` `[LIVE core/prop.gd:308-314]`), and every vehicle (`core/vehicle.gd:2040-2042` runs `_guest_step` wheel/steering interpolation `[LIVE core/vehicle.gd:3276-3297]`). With 12 dispersed players holding ~`432` active traffic cars (`36 * 12` `[MODELED: 36 cars/bubble * 12]`), ~`100+` parked Oxgate cars, and hundreds of spawned NPCs/props, a guest burns thousands of pointless GDScript `_physics_process` callbacks and quaternion normalizations per frame on off-screen objects.
3. **ENet drop throttling is locked at zero.** `Net._keep_every_update` calls `peer.throttle_configure(5000, 32, 0)` `[LIVE core/net.gd:171]` with the comment *"what this game sends that way is small... never to come down"* `[LIVE core/net.gd:161-163]`. That assumption was true for 2 player bodies; with unfiltered `30 Hz` vehicle state across multiple players plus a `567.6 ms` synchronous join stall (`_census()` `230.4 ms` + `bake_ahead` `143.2 ms` + `trains` `90.8 ms` `[MEASURED staging/chatgpt/join_stall.md:7-15]`), locking deceleration to `0` forces ENet to queue and stall instead of shedding stale unreliable position deltas when a frame spikes.

### Concrete Fix

* Enable interest filtering on vehicles (`nb.attach(self, shared, true)` `[LIVE core/vehicle.gd:881]`) with a wider vehicle hysteresis band (e.g., `VEH_NEAR_ON := 240.0` `# [NEW]`, `VEH_NEAR_OFF := 270.0` `# [NEW]`, outside `CAR_GONE := 175.0` `[LIVE mods/base/scripts/ambient.gd:54]`), keeping `_always_sent()` true when a player is `driver_id` or in `riders`, or when `siren` / aircraft lights are active.
* Put guest `NetBody`, `Vehicle`, and `Prop` nodes to sleep (`set_physics_process(false)`) whenever `_hide_far()` hides them on a guest (and keep `Prop._physics_process` off on guests unless `carried_here`, `not _outbox.is_empty()`, or `not ride.is_empty()`), waking them inside `_look` / visibility restore and snapping via `SNAP` `[LIVE core/net_body.gd:183]`.
* Restore nonzero ENet throttle deceleration (e.g., `peer.throttle_configure(2000, 16, 2)`) once join-burst stalls are yield-sliced.

## 2. Ramp-Top Roundabouts Will Shatter `ways.gd` and `ambient.gd` (`NOW.md:227, 236` Items 647 & 659)

You queued `105–150 ft` (`32–46 m`) inscribed-circle-diameter (ICD) roundabouts for every ramp top (`NOW.md:227` Item 659 `[DESIGN NOTE]`), and `tools/plan_east_end.py:64-66` `[LIVE]` already sketches `ICD = 40.0` (`131 ft`) and `CIRCLE_R = 17.5` (`5 m` lane). If you feed a `17.5 m` radius closed ring with four cardinal arms into the current road and traffic scripts without a dedicated roundabout primitive, four hard geometric limits break at once:

| Subsystem | Live Rule / Constant | 40 m ICD Roundabout Math (`[MODELED]`) | Failure Mode |
| --- | --- | --- | --- |
| Way bend limit | `NEAREST := 20.0`, `SHARPEST := 20.0` deg `[LIVE core/ways.gd:75-76]` | Circumference `2 * pi * 17.5 = 110.0 m`; staying under `20 deg` per vertex needs 18 chords of **`6.1 m`** | `6.1 m` violates `NEAREST := 20.0` by more than 3x; 20 m chords produce a 5-sided pentagon with `72 deg` corners |
| Drawn junctions | `ways.gd:2219-2220` `[LIVE]` rejects closed ways under `BEND_SHORT` | Quarter-ring arc between 4 arms is **`27.5 m`** (`24.7 m` chord) | `ways.gd:2219` explicitly punts closed short-stretch circles to old junction drawing (*"bends inside its junctions' ground"*) |
| Junction mouths | Each arm claims `mouth + JOIN_PAST (5.0 m)` `[LIVE core/junctions.gd:47]` | Two mouths on a `24.7 m` chord claim `~22–28 m` combined | `drawn_span` `[LIVE core/ways.gd:2245]` collapses to zero or negative; stop lines overlap adjacent exits |
| Traffic & queues | `WRECK_QUEUE_ZONE := 30.0`, `SLOW_FROM := 22.0`, `CAR_SPACING := 80.0` `[LIVE mods/base/scripts/ambient.gd:40,59,77]` | Ring quarter-arc is `27.5 m`; total ring is `110.0 m` | `30.0 m > 27.5 m` treats a car at the next arm as a standing queue across the entry mouth; `80 m` spacing caps the entire circle at 1 car |

And check `core/far_crowd.gd:362-399` `[LIVE]`: distant cars on a `way` loop along its `keys` without yielding at junctions. If the north-south country road is split at the ring, `far_crowd` cars wrap from the south mouth straight back to the far end of the country road; if left continuous, they drive straight through the grassy center island.

### Concrete Fix

Do **not** author ramp-top roundabouts out of 16 tiny `ways.gd` polyline edges and 4 ordinary T-junctions. Build a first-class **`roundabout` junction node** `# [NEW]` (parameterized by `center`, `icd`, `lane_width`, `island_radius`, and `arms[]` `# [NEW]`):

1. Stamp the circulatory asphalt annulus, mountable truck apron, splitter islands, and radial yield mouths in **one combined junction mesh** inside `core/junctions.gd`.
2. Give `ambient.gd` an analytic circular arc state (`_on_ring` `# [NEW]`: angular position `theta`, circulating priority, gap check against approaching `theta` within `GAP := 3.5` s `[LIVE mods/base/scripts/ambient.gd:43]`, and exit turn-out) instead of chained `6.1 m` straight stretches.
3. Terminate the 4 approaching `ways` at the outer yield perimeter so `far_crowd.gd` fades or routes around the ring polygon rather than cutting the island.

## 3. Runtime Audio Bus Mutation Is Fragile Mixing Architecture (`core/metro_sound.gd` & `core/water_view.gd`)

From an audio-engineering standpoint, your bus graph is mutating global `AudioServer` indices at runtime from gameplay scripts instead of driving a fixed bus layout:

* `core/metro_sound.gd:96-101` `[LIVE]` calls `AudioServer.add_bus()`, names it `"Tunnel"`, moves it to index `1` (`AudioServer.move_bus(i, 1)`), and dynamically re-parents `WORLD_BUSES` sends between `"Tunnel"` and `"Master"` `[LIVE core/metro_sound.gd:123-126]`. Notice line `90`: `tunnel` is an **instance variable** (`tunnel != -1`), not a check for `AudioServer.get_bus_index("Tunnel") != -1`. As `staging/chatgpt/guest_silence.md:17` `[DESIGN NOTE]` flagged, if a session tears down and instantiates a fresh `MetroSound` (host-to-guest transition or reconnect), `tunnel` starts at `-1` again and inserts a **duplicate** bus at slot `1`, shifting every bus index above `0`!
* Meanwhile, `core/water_view.gd:61-63` `[LIVE]` appends an `AudioEffectLowPassFilter` directly onto bus `0` (`Master`) in `_ready()` and caches `_muffle = AudioServer.get_bus_effect_count(0) - 1`, toggling it in `_exit_tree()` `[LIVE core/water_view.gd:67-68]`, **never removing the effect**. Every reconnect/reload stacks another low-pass filter instance onto `Master`.
* Combined with `core/options.gd:394,402` `[LIVE]` persisting hard bus mutes (`set_bus_mute(..., value <= LEAST)` at `-41 dB`) in `user://options.cfg`, any slider test or index shift silently bricks audio across launches.

### Concrete Fix

Freeze the mixing console in a static `default_bus_layout.tres` `# [NEW]` (or idempotent boot-once `AudioLayout` `# [NEW]` guard checking `AudioServer.get_bus_index(name) == -1` before `add_bus` and checking effect types before `add_bus_effect`). Never `move_bus` during gameplay, and never stack permanent effects onto `Master` inside per-session view nodes.

## 4. Antagonistic Focus Check: Stop Expanding Map Architecture Ahead of Hand-Testing

Here is the bluntest critique of where the project sits at `0.722` `[LIVE project.godot:14]`:

* **Six files now carry 1.28 MB of tightly coupled logic**: `core/main.gd` (`389,969 B`), `core/vehicle.gd` (`189,882 B`), `core/ways.gd` (`186,040 B`), `core/npc.gd` (`180,360 B`), `core/city.gd` (`178,347 B`), and `mods/base/scripts/ambient.gd` (`153,931 B`) `[LIVE core/, mods/base/scripts/]`.
* **`docs/roadmap.md:16-39` and `NOW.md:122-142` `[DESIGN NOTE]` admit almost none of the game has been played by hand**: single-player saving, skateboarding, melee combos, the gore switch, buses, homes, Stanehollow, Tolvermill sluice, and gamepad controls are all unverified by a human, and two-machine multiplayer hasn't been booted once since the `13 fps` silent session.
* Automated `tools/*.gd` harnesses only verify **the invariants you remembered to write**. They passed while Oxgate Crossroads ran at `14–28 fps` in front of your eyes, passed while helicopters hit `226 ms` frame spikes, and passed while guests burned `60 Hz` `slerp` ticks on every car across the city.

Until you freeze new civil-engineering features (roundabouts at every ramp top, new districts, fishing proposals) for **one ruthless stabilization + human playtest pass**—fixing parked-car sleep, guest vehicle interest filtering, the join census stall, and static audio buses, then actually playing a 15-minute two-machine session—every new district multiplies untested state across six 180–390 KB monoliths.

Where do you want the next antagonistic tear-down aimed: **combat, ragdoll gore, and the Item 592 native launcher crash** (`core/combat.gd` + `core/figure.gd`), **trains, metro physics cost (`1.4 ms`), and the `train_apart` failure** (`core/trains.gd` + `core/lines.gd`), or **save/home persistence and `core/main.gd` fault lines** before you playtest single-player saving?
