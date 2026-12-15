# Person card playtest, item 531

## Try it in a street

1. Look at someone and tap **I** or click the left stick. Look at a second person. The name, job, health, speed, activity and distance should change together. The heading says **FOLLOWING**.
2. Look at the sky. Only the short prompt should remain. Look back at someone and their card should return on its own.
3. Hold the same control for 0.35 seconds over the second person and release. **LOCKED** should stay on that person when you look back at the first. A tap anywhere or Escape closes it.
4. Check the card at your preferred text size. Watch whether the names change too soon in a crowd or obscure the action. The normal sight check picks the nearest angle within 30 m, with a wider allowance for someone very close. A lock lets go beyond 45 m.

## Reproduce the checks

Run headless in an imported copy of the game. Use separate processes for the host and guest. Start them together for the paired check. Each command below shows the arguments after Godot's `--`.

| Check | Arguments | Observed on the test city |
| --- | --- | --- |
| Load | `--host --dump=8` | 311 fixed, 77 roaming, exit 0 |
| Host alone | `--host --card --card-alone --card-pin --seed=17` | Pass. The camera moved to a second walker without a second tap and stayed locked when it turned back. |
| Broken binding | `--host --card --card-alone --card-break=key --seed=17` | Failed three verdicts as intended, exit 1. |
| Host with guest | `--host --port=26873 --card --card-pin --seed=17` and `--join=127.0.0.1 --port=26873 --card --card-pin` | All 15 card verdicts passed. Both processes exited 0. |
| Text sizes | `--host --textsize --seed=17` | Pass. This does not judge the final screen by eye. |

The keyboard and pad events both raised the card in 0.02 s on the host. The guest saw Nora Larkin's name, job and numbers in 0.05 s. These timings count physics ticks after the tap in a local test. The guest locked the card, turned away and closed it. The host also checked getting into a car, dying and moving the locked person 60 m away. A guest error after the card report came from an outside car radio reading a transform outside the tree (`core/radio.gd:535`). Its cause and frequency remain open.

## Extra checks in a temporary scene

A local scene used the same walker and camera helpers as [the card check](../../tools/card.gd). With the card open, it substituted an answer for another person at the same path and held off refresh for 0.1 s. The panel and its data cleared. It restored the correct answer, set the walker's health to 47 and requested a fresh reply. The number changed to 47. Looking up hid the details and left the prompt. Looking back restored the same person without input.

The crosshair lookup found the intended person 300 times out of 300 with 61 people in the group. It averaged 21.05 microseconds per call in that stationary view. This measures the lookup alone, excluding drawing, network traffic and the rest of the frame. Following spaces lookups at least 75 ms apart. The host sends details on a new target and refreshes a steady target once a second.

All runs were headless on one machine. The actual launcher display, a physical controller, a crowded downtown street and a second machine still need playtesting.
