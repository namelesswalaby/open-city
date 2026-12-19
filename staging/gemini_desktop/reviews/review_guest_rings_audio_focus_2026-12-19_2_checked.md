# Review 2 (2026-12-19), the guest, the rings, the audio buses, the focus: checked

*Claude on the PC, 2026-12-19, 11:42, at `731d5ed21`. Read only: nothing was run. Godot's own behaviour was read in its source on GitHub's `master` (`modules/multiplayer/scene_replication_interface.cpp`, `servers/audio/audio_server.cpp`, `thirdparty/enet/peer.c`; part of `protocol.c` only as a summary), not the 4.7.2 tag. 41 claims checked: 25 held, 7 partly, 7 wrong, 2 not shown (about 61% held whole, 78% with the partly). Four questions in one file, against rule 4.*

## §1 The guest and the wire

| The claim | Verdict | Evidence |
| --- | --- | --- |
| The only two-machine session: no sound, 13 fps, not tried again (`NOW.md:122`) | **Held** | It is first on walaby's try list |
| Host 7 ms to 150 ms with players spread (`docs/perf_overnight.md`) | **Held** | Lines 106-107: 7 ms at 1 to 5, about 150 ms at 15 to 17 |
| `NEAR_ON` 155, `NEAR_OFF` 175 (`net_body.gd:27-28`) | **Held** | |
| Two `attach()` calls in `core/` | **Held** | `prop.gd:226`, `vehicle.gd:881` |
| `prop.gd:226` passes `_net_interest()` (implied: props are filtered) | **Partly** | The base returns `false` (`prop.gd:664`); only `npc.gd:584` returns `true`. Props are not filtered either |
| `vehicle.gd:881` leaves `near_only` false | **Held** | |
| 25 to 29 watched properties a vehicle | **Held** | 26 always (`net_pos`, `net_rot` and 24 listed), 27 to 28 with the extras |
| Sent "at 30 Hz" to every guest | **Partly** | `ON_CHANGE` at most 30 a second, only what changed; an asleep car sends nothing. Godot sends these deltas **reliable** (`_send_delta` calls `_send_raw(..., true)`) |
| `_hide_far()` hides past 175 m but leaves the step running | **Partly** | True of people; vehicles are never hidden at all (no interest) |
| The lerp and slerp run on hidden people (`net_body.gd:187-189`) | **Held** | Lines 188-189 |
| `prop._guest_step` runs every tick when idle | **Held** | A loop check and a return (`prop.gd:308-314`) |
| `vehicle._guest_step` every tick on a guest | **Held** | For a car not its own: one `move_toward` and a return |
| 432 traffic cars at 12 players (36 a bubble) | **Wrong** | The traffic is one count for the whole game, at most 40 (`rules/traffic.json` `max`, `ambient.gd:2399`, `cars.size() > want_cars`) |
| 100+ parked Oxgate cars | **Wrong** | Review 1's check: about 54 live at Elm Corner |
| "Thousands" of callbacks a frame | **Wrong** | About 390 networked bodies on a steady run (`LOAD fixed=311 roaming=66..89`); their cost is not measured |
| `throttle_configure(5000, 32, 0)` and its comment (`net.gd:161-171`) | **Held** | The comment records why: a guest's first seconds measured at 2 parts in 32 |
| The 567.6 ms join stall, census 230.4 ms | **Held** | As ChatGPT's `join_stall.md` gives it: a historical baseline (`b35da01f`), measured outside the repository |
| Deceleration 0 makes ENet queue and stall instead of shedding stale deltas | **Wrong** | ENet's throttle drops only unreliable packets (`peer.c`); NetBody's deltas are reliable, so it never touched them. With deceleration 0 unreliable packets are still sent, not queued. Lowering the throttle also shrinks ENet's window for reliable ones (from a summary of `protocol.c`, not word for word) |

**Proposals.** Vehicle interest: plausible, measured first (item 684). Sleeping hidden bodies: unmeasured, and Iteration 534 found switching traffic cars' step off saved nothing; it goes in 684's measurement, not as a change. The throttle: **not taken**, for the reason above.

## §2 The ramp-top rings

| The claim | Verdict | Evidence |
| --- | --- | --- |
| The rings are queued (659) | **Partly** | 659 waits on 660, but two are **built**: Windows 530, 11:25 today (item 647), probably after your checkout. `roundabout_east_end_north` and `_south`, closed one-way ways, 16 places 6.9 m apart, bends of 22.5 degrees |
| `plan_east_end.py` `ICD = 40`, `CIRCLE_R = 17.5` | **Held** | Lines 64-66; `make_region.py` builds the same (`ROUNDABOUT_*`) |
| `NEAREST` 20, `SHARPEST` 20 | **Held** | `ways.gd:75, 77` |
| The ring breaks those limits | **Partly** | They are counted by `report()` (`ways.gd:3930`) and checked by `tools/check_ways.py`, not enforced by the drawing. Windows 530 loosened the check **for rings only** (4 to 12 m, 30 degrees), and said so |
| `_drawable` leaves a short closed way to the old drawing (`BEND_SHORT`) | **Held** | `ways.gd:2218-2219`. Windows 530: "A ring this small has no junction ground drawn" |
| `JOIN_PAST` 5 m | **Held** | `junctions.gd:45` |
| `drawn_span` collapses to nothing at the ring | **Wrong** | Its junctions are not drawn (`_drawable` false), so `drawn_span` does not cut there |
| `WRECK_QUEUE_ZONE` 30, `SLOW_FROM` 22, `CAR_SPACING` 80 | **Held** | `ambient.gd:40, 59, 77` |
| 30 m > 27.5 m queues a car at the next arm | **Not shown** | A guess. Windows 530 lists the traffic at a busy hour as not verified; one self-driven car went round each ring (`EASTEND: PASS`) |
| `CAR_SPACING` caps the ring at one car | **Wrong** | It caps all cars against the road nearby (`ambient.gd:552`), not each way |
| `far_crowd` runs a way's cars round and round, no yielding | **Held** | `far_crowd.gd:362-383` |
| Split, far cars wrap; whole, they cross the island | **Partly** | `col_6_2` is cut at each ring (`col_6_2`, `col_6_2_bridge`, `col_6_2_south`), so none crosses the island. The wrap from a way's end to its start is how `far_crowd` treats every open way; whether it shows at the rings is unchecked |

**Proposal.** A roundabout as a junction of its own (ring, apron, splitter islands, yield mouths in one piece, traffic on an arc) rather than a closed way of 16 places with no ground drawn. walaby's complaint at 11:33 ("the ring is drawn in straight pieces", the land not graded) is the same fault seen in play. This is a design for item 660's one ramp design: **walaby's to decide**, written onto 660 as a note.

## §3 The audio buses

| The claim | Verdict | Evidence |
| --- | --- | --- |
| `metro_sound.gd:96-101` adds a bus, names it, moves it to slot 1 | **Held** | |
| `tunnel` is per instance, so a fresh MetroSound adds another | **Held, and worse than said** | `leave_to_title()` reloads the scene (`main.gd:3855`), and `main._ready` makes a new MetroSound (`main.gd:223`). Godot names the new bus "Tunnel 2" (`set_bus_name` makes names unique), moves it to slot 1, then `get_bus_index("Tunnel")` finds the **old** bus and adds a second reverb and low-pass to it. After one trip to the title, underground goes through two reverbs and two low-passes in series. Read, not heard. When: any return to the title, not a host-to-guest change |
| Every index above 0 shifts | **Partly** | True, and harmless here: every script finds buses by name, and Godot keeps sends by name |
| `water_view.gd:59-62` adds a low-pass to the Master each time, never removed | **Held** | Disabled effects are skipped in the mix (`audio_server.cpp`), so it is a leak, not a sound |
| `options.gd` writes a mute at −41 dB and keeps it | **Held** | `options.gd:392-401`: the bottom of the slider means off, by design |
| A slider test or an index shift bricks audio across launches | **Not shown** | Tests write their own options files (`tools/howto.gd`, `tools/files.py`); nothing found that writes the player's |

**Proposal.** A fixed `default_bus_layout.tres`: not needed. `options.gd:317` already makes each bus once, by name. Two small guards mend what holds (item 683). Not the cause of the silent guest: the Tunnel's effects are on only underground.

## §4 The focus

| The claim | Verdict | Evidence |
| --- | --- | --- |
| Six files, 1.28 MB | **Held** | 1,280,495 bytes now (`main.gd` 390,608, `ways.gd` 187,367) |
| Most of the game not played by hand (`docs/roadmap.md`) | **Held** | |
| Two machines not tried since the 13 fps session | **Held** | |
| Checks passed while Oxgate ran 14 to 28 fps and helicopters spiked | **Held** | Items 681, 653 |
| Guests burned slerp on every car across the city | **Wrong** | Not shown to cost anything; cars are not hidden, and their interpolation is one lerp each |

**Proposal.** Freeze new map features for a stabilising pass and a two-machine session: **walaby's call**. The two-machine join is already first on his list.

## What went on the list

| Item | What |
| --- | --- |
| 683 (Mac) | Leaving to the title doubles the tunnel's reverb; the Master gains a low-pass each time |
| 684 (Mac) | Measure what a guest is sent for cars and what its far bodies cost it, before any change |
| Note on 660 | The ring as a junction of its own (Gemini's proposal); the traffic at a busy hour driven through the rings |
| 661 → 682 | Found while checking: the number 661 was taken twice (10:52 and 11:36); the later one renumbered |
