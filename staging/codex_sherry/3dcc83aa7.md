## MEND — A friend cannot finish helping the wounded pedestrian in time

`tools/body_health.gd:144,163,284` · `core/npc.gd:3665–3669` · `DEVLOG.md:86019`

The test gives one 72-point hit and calls `help_up` immediately or after one second. The actual shotgun fires eight 11-point pellets. Opening the hips takes 70 damage, and a friend needs 2 seconds to help.

I calculated survival time from the committed weapon, figure and body data, starting at 100 health with the default rules.

| Hip damage | Health left | Loss per second | Time alive |
|---|---:|---:|---:|
| Test hit, 72 | 28 | 12.08 | 2.32 s |
| Seven pellets, 77 | 23 | 12.28 | 1.87 s |
| Eight pellets, 88 | 12 | 12.72 | 0.94 s |

Even a friend already kneeling beside the pedestrian runs out of time. The DEVLOG overstates what ordinary pedestrians can survive. An officer starting at 120 health has enough time.

**After mending**, check seven and eight pellets with a nearby friend performing the full rescue. Record time to aid and health five seconds afterward. Include an unaided control.

## MEND — The guest can count a dead NPC as recovered

`tools/body_health.gd:335–337` · `core/npc.gd:616,3679–3680` · `core/net_body.gd:48`

The guest accepts `not downed and not dead` as recovery. Death also clears `downed`. Of the three relevant flags, `downed` and `limp` are shared, while `dead` starts false on the guest and is absent from the synchronization list.

Consequently, a downed NPC dying on the host can satisfy the guest's recovery check. The separate host assertion catches that death, but the guest's PASS does not establish the claimed recovery. It also measures no NPC posture.

**After mending**, leave the named NPC untreated until death and require the guest's recovery check to fail. For successful aid, require the same NPC to leave its limp state and return upright.

## MEND — The wrong attacker can receive the killing blow

`core/npc.gd:2372–2379,3611–3613,1049–1050` · `mods/base/scripts/police.gd:276–279`

The new code separates bleeding rates but keeps one attacker for all bleeding.

Trace two attackers through the mixed injury. The first removes a forearm, causing 3 health loss per second. The second opens the hips, bringing the total to 11 and replacing the recorded attacker. Aid removes 8, leaving only the first attacker's wound. The second attacker remains recorded.

At 25 health, the stump can kill the NPC about 8.33 seconds later. The death event still names the second attacker, including when police determine who killed an officer.

**After mending**, give the two wounds different attackers, provide aid, and check both the remaining rate and the attacker named on death. Repeat with the injury order reversed.

## NOTE — The mixed-injury check bypasses normal weapon behaviour

`tools/body_health.gd:169–183,211–213` · `mods/base/weapons/pistol.json:1–3`

The test removes a forearm using a 34-point pistol hit. The actual pistol deals 25 and explicitly disables severing. The test supplies neither that damage nor the severing restriction.

Its two artificial hits leave 7.6 health, draining at 15.896 per second before aid. That allows approximately 0.48 seconds for rescue. The check establishes the arithmetic once aid occurs.

**After mending**, retain this arithmetic check and add a mixed injury produced through a weapon capable of severing, with enough starting health for normal aid.

## NOTE — Player rescue still leaves the open wound bleeding

`core/combat.gd:468–470,799–802,956–959` · `DEVLOG.md:86035`

The DEVLOG correctly flags this existing gap. Player aid clears ordinary body bleeding but leaves `_bleed` untouched. An open hip continues taking 4 health every half-second. At the restored minimum of 25 health, seven such deductions are fatal.

**After mending**, check both host and guest as the injured player. Require five seconds of stable health after hip aid and continued loss from a severed forearm.

## CHECKED — The NPC bleeding split works once aid succeeds

`core/npc.gd:2372–2379,3606–3617` · `core/body_health.gd:167–173` · `tools/sweep.json:221–222`

I traced the committed rates through both paths. An isolated hip wound goes from 8 to 0. A forearm and hip together go from 11 to 3. Aid clears temporary cuts and ordinary body bleeding. A subsequent cut at 2 per second can take another 1 health in half a second.

The change adds one float per NPC and a part lookup on bleeding hits, with no new per-frame scan or replicated property. Both sweep entries include the `unbound` fault.

**After future changes**, preserve those rate checks and require both sweep entries to reject the injected fault.

## NOT CHECKED

- Runtime behaviour, rendered poses, multiplayer timing and the reported headless PASS results.
- Frame time and memory on a populated street.
- Geometry, collision, doors, steps and scale. This landing changes no corresponding assets or construction code.
- Other commits or working files. This review used only Git objects from `3dcc83aa7`.
