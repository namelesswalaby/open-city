# Review 1 (2026-12-19), five structural issues: checked

*Claude on the PC, 2026-12-19, about noon. Read only: walaby's game was running, so nothing was measured. 44 claims checked: 37 held, 5 partly, 2 wrong (about 84%). As before, the code facts are mostly right and the mechanisms slip.*

| § | The claim | Verdict | What went on the list |
| --- | --- | --- | --- |
| 1 | Parked cars run their whole `_physics_process` asleep (`core/vehicle.gd:2037-2203`) | **Held**; the wheel-loop list partly (`_roof_step` and `_wet_ask` return at once for an upright, empty car) | Item 681 (was 660): measure at Elm Corner first |
| 1 | 80 to 110 parked cars at Elm Corner | **Wrong**: about 54 live within the 110 m wake (strip 1w to 3e, the hospital and medical squares) | — |
| 1 | That is the cost of 14 to 28 fps | **Not shown**: Iteration 534 found switching traffic cars' step off saved nothing; Iteration 623 put `vehicle.gd` at 1.3 ms for 33 to 42 cars | — |
| 2 | `ambient.gd` has no altitude gate, unlike `city.gd`'s 80 m | **Held** | Item 653: split `_put_walker`'s cost first |
| 2 | `far_crowd` already draws walkers under an aircraft | **Partly**: it keeps far cars; far people start at 110 m, so a gate would leave an empty disc under a low helicopter | No gate without walaby's word |
| 2 | The gate explains the 145 ms and 79 ms spikes | **Not shown**: about 24 ms a walker, cause unsplit; at 46 m `city.gd`'s gate doesn't apply either | — |
| 3 | The three `core/npc.gd` lines that stop cops panicking; rule P2 | **Held** (already in item 656) | Item 656: no new tie formula |
| 3 | The `(a % 17)` "station-shift hash" for personal ties | **Invented**: nothing in the code; 656 already says ties are drawn as `People.knows` draws them | — |
| 3 | `warn_walkers` has no facing test and re-aims every 0.1 s | **Held** | Item 655 |
| 3 | A skid cue from `car_sound.voice_of` | **Would break "the host decides"**: per machine, only the 8 nearest cars | Item 655: the cue from the host's wheels |
| 4 | One loop stretched 2.72 octaves; 9 dB of gain for load | **Held** (the Borg's set spans 2.74 octaves too) | Item 679, and a note on 642 |
| 4 | Resonances 120-300 Hz moved to 350-700 Hz | **Partly**: ×1.87 gives 224-560 Hz | — |
| 4 | `attenuation_filter_cutoff_hz` as a load low-pass | **Wrong**: a distance high-shelf (Godot's source), nothing within `unit_size` (9 m), so the player's own car would be unfiltered | Item 679 says so |
| 5 | Home props: save in `world_save.gd`'s `record`; the houseboat moves | **Held**; the question's line moved (now DEVLOG ~75515) | Note on the DEVLOG question (a) |
| 5 | (found while checking) a frozen prop aboard the houseboat should stay behind when it sails, today | **Read from the code, not seen** | Item 680: check, then mend or close |

**Not measured (walaby's game was running)**: `vehicle.gd`'s share at Elm Corner (`tools/step_cost.gd` has no place there yet), and a ClassDB probe of `AudioStreamPlayer3D` (Godot's master source was read instead of the 4.7.2 tag).
