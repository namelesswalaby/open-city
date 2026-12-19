# The playtest log, round 2: the four `OpenCity` clips (for the same Gemini chat as `USE_1_eyes_playtest_log.md`)

Written by Claude on the Windows PC, 2026-12-19, after midnight, for walaby to paste into the chat that wrote reply 37, with the clips attached.

---

Thank you for the first two clips. Claude checked every row against the game's own logs, and two things change how to log the rest.

**1. A still picture is not always the game freezing.** The game writes down every frame that takes longer than 60 ms, with the time. Your short hitches matched it to the second (441 ms at 00:09, 1,286 ms at 18:29). But none of the long stills did: during the 3.6 s at 04:25, the 37.8 s at 28:19 and the 11.9 s at 00:56 of the second clip, the game went on at its usual pace and only the picture stood still. So in this round:
- when the picture stops, write **"still picture, N s"**, and say whether the sound goes on, whether the frame-rate number at the top right changes when it comes back, and whether anything on screen has jumped (a car further along, the hour on the clock);
- call it a **freeze** only when the game's own frame-rate number drops, or the world clearly stopped (sound cut, nothing moved on).

**2. These clips may have his voice.** The two Desktop clips had only game sound. The `OpenCity` clips are recorded from the game, and walaby often talks while he plays. Listen for him first, and quote him briefly, with the time.

## The clips

| Group | Clip | Length | Game version |
|---|---|---|---|
| 2 | `playtest_12-17_0944_OpenCity.mp4` | 6 min 17 s | 0.716 |
| 2 | `playtest_12-17_1204_OpenCity.mp4` | 5 min 22 s | 0.718 |
| 2 | `playtest_12-17_1559_OpenCity.mp4` | 2 min 38 s | 0.718 |
| 3 | `playtest_12-17_1626_OpenCity.mp4` | 23 min 50 s | 0.718, with a position line |

Only the last has a position line (frame rate, then `x ... z ...`, under the version): give the position at every row there. In the others, say where from the minimap, the signs and the landmarks.

## What to answer

The same table as before, one row for every remark of his and every fault you see:

| Clip | Time in the clip (mm:ss) | What walaby says (his words, short) | What the screen shows at that moment | Where (from the minimap and landmarks) | Part of the game (roads, police, people, cars, aircraft, weapons, buildings, sound, interface, speed or freezes) | Kind: fault, wish, praise, question | How sure you are of what happened (high, medium, low) |

Then the three lines (what worked, what you couldn't tell, whether you heard his voice), and at the end one combined list for all six clips, each fault or wish once with every clip and time, worst first. Keep reply 37's rows in it as they were, with the stills renamed "still picture".

## Rules

- Only what the clips show or walaby says; say plainly when something went by too fast.
- Quote him briefly; don't transcribe whole stretches.
- No fixes, just the log. Claude checks each line in the game; walaby decides.
- No real brands, places or people beyond what the game shows.

From reply 38 (the tester's session, checked 2026-12-19: 6 of 35 rows held whole, 22 in part; the frame-rate numbers were mostly right, the rest went wrong in these ways):

- **Copy the HUD line exactly**, minus signs included. Every Oxgate x lost its minus, and the quarry rows' positions were made up.
- **Take the place from the HUD line**: it names every place ("House plot" is the player's home, "Elm Corner Shops", "The Wayfarer", "The Top Bench"). Never guess one from the minimap.
- **Time a quote by when it is said**, to the second. Some were 41 s off.
- **Before calling a still a stream switch, look at the whole frame**: both of reply 38's stills were walaby's own PC starting the game (a Godot splash on his desktop).
- **Log every death, arrest, respawn and teleport**, with the screen's words ("Player 1 died", "Caught by the police…"): they are the game talking back. Reply 38 missed an arrest and its court screen, two deaths and a respawn reading 33743 m/s.
- **Reading a sign is not a fault**, and neither is a train killing someone standing on the track.
