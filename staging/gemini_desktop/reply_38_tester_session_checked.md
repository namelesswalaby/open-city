# Reply 38, checked: the tester's 0.722 session against the clips themselves

*Claude on the PC, 2026-12-19, 12:12. Every row was checked against frames pulled from the four captures at its time, reading the tester's own HUD line (fps, worst, cpu, gpu, x z h, place, speed, clock). The words were checked against a transcript made on this PC (faster-whisper `small.en`, offline). The minutes 19:35 to 31:58 of `00.15.36`, the personal talk, were not transcribed. The tester's own lag file is on his machine, not here, so no frame time is checked against a log. 35 rows: 6 held, 22 partly, 6 wrong, 1 not shown.*

## What is wrong throughout

- **Positions.** Every Oxgate row lost its minus sign: the HUD reads `x -6395 z 7787`, Gemini wrote `x 6365 z 7707`. At 08:50 both signs are flipped (`-6452 3833`, written `6452 -3833`). The quarry rows are invented: the HUD reads `x 7446` to `7592`, `z 5211` to `5309` (Stanehollow's quarry, The Top Bench), and Gemini wrote `x -446`, `-1509`, `-142`.
- **Place names.** The HUD names every place. Gemini wrote "Downtown · Hospital" for the tester's own home (`Downtown · House plot`, "Locked: only you can come in"); "Monument" for `Downtown · Hospital`; "Oxgate · East" and "CartMart" for `Oxgate Edge · Elm Street Center / Elm Corner Shops / The car dealer / The Wayfarer`; "Industrial · North" for `The Top Bench`.
- **Times.** The quotes are up to 41 s off: "they can hit me from there" is at 03:59, not 03:18; "I lost audio again" at 06:06; "thought I had a gun out" at 33:20, not 32:33.
- **The two "still pictures" are not the stream.** At `00.07.00` 00:47 and `00.15.36` 08:55 a Godot splash fills **walaby's own desktop** (his taskbar, the title `Open City (DEBUG)`) for about 18 s, and then **his own** game appears: a helicopter at "the Circle, The Plat", Claude Radio. walaby started a copy of the game on this PC, twice. That is not a screen-share switch, and the tester's game was not frozen either.

## What Gemini missed

| Clip, time | What the frames show |
| --- | --- |
| `23.52.59` 06:20 to 06:34 | Arrested after hitting a pedestrian: "Caught by the police: back to the start, patched up, your slate clean", then the court screen ("HIT A PEDESTRIAN x1 … GUILTY IN ABSENTIA … 4 MONTHS, SERVED BY REMAND"). The game answered him. |
| `23.52.59` 06:50 | The "block" car is the **example mod's Runabout** (`mods/example/vehicles/runabout.json`: a body box and a cabin box, no model). He gets in; HUD `example:runabout`, "SMOKING". |
| `00.15.36` 03:37, 08:50 | He is on self-drive (`AUTO Steady · ROUTE`, `· FOLLOW`), not driving. The tester plays on a gamepad (L1/R1, Cross, Triangle). |
| `00.15.36` 33:10 to 33:23 | He crashes the sedan onto the Oxgate Outpatient Clinic's porch, walks in with the **Launcher** selected, a blast goes off beside him and he dies ("Player 1 died"). Then: "thought I had a gun out". Likely his own rocket, not shown. |
| `00.15.36` 33:23 | The respawn reads **33743 m/s on foot** at `x 304 z -598` with the place still "Oxgate Edge · … Clinic" (item 661 again), then a frame of **244 ms, cpu 213.9**. |
| `00.15.36` 33:27 to 33:44 | "Gonna turn on teleporting": he opens Rules, then the map, and teleports to the quarry. The first frames there read **worst 218 ms** and **201 ms**. The year changed from 2030 to **2029** here, and Rules shows "Start year 2029"; whether his pad nudged that slider is not shown. |
| `00.15.36` 34:21 to 34:23 | Walking along the track at The Top Bench, he is **killed by a train** coming out of the tunnel ("Player 1 died"). The metro works as designed: a train kills on the track. Then: "tried the train". |
| `00.15.36` 36:27 to 36:40 | He boards. People aboard speak when he passes (Ada Greaves: "Not now. Not now!"; Ulric Nash: "If you're lost, I'm lost too…"), and the car says "The next station is Stanehollow." |

## Row by row

| Clip | Time | Verdict | Evidence (the HUD at that time, the transcript) |
| --- | --- | --- | --- |
| 23.51.51 | 00:29 | partly | 68 fps, worst 26, `x -632 z -731`, WANTED 7/7: held. "I have no audio" said, but **whose** is not clear: at 00:08 "you hear my audio okay there" is about the call |
| 23.51.51 | 00:57 | held | "Player 1 died", 44 fps, worst 76 |
| 23.51.51 | 01:03 | held | 30 fps, worst 42, `x 304 z -598`, "Police Station", 3560 m/s on foot. The place is his home, not the hospital |
| 23.52.59 | 00:17 | partly | His home (`House plot`, "Locked: only you can come in"), not the hospital; numbers near (40, 35) |
| 23.52.59 | 00:59 | partly | 24 fps, worst 68 at 00:59: held. "There is my sound" is at 01:13, so "at the same moment" is not shown |
| 23.52.59 | 01:49 | held | 36, 43, `x 141 z -421`, 9 m/s; the words at 02:02 |
| 23.52.59 | 02:28 | partly | Numbers held; the place is `Downtown · Hospital`, not Monument |
| 23.52.59 | 03:18 | partly | Worst 40, not 10; the place is Hospital; the words are at 03:59; health 67, so he was hit |
| 23.52.59 | 04:55 | partly | `z -553`, not -653; the words held; the radio is playing ("Sideways") |
| 23.52.59 | 05:40 | partly | `z -526`, not -56; the words at 05:50 and 06:06 |
| 23.52.59 | 06:07 | partly | 4 m/s, not 14; "hit a pedestrian, that's it" at 06:15; the arrest that follows is missed |
| 23.52.59 | 06:33 | partly | At 06:33 the court screen. "Is the car meant to be a block?" at 06:38: the example mod's Runabout |
| 00.07.00 | 00:00 | wrong | On foot, **WANTED 7/7**, health 55, 41 fps: not a sedan at WANTED 1/7. The words held |
| 00.07.00 | 00:49 | wrong | walaby's own game launching on this PC (see above) |
| 00.15.36 | 00:24 | partly | A **dirt bike at 41 m/s**, `x -658 z 179`, "open country"; numbers held (27, 80, 56.0, 8.8) |
| 00.15.36 | 00:48 | wrong | No map: the Vehicles menu ("Starred: in Favourites"). "This is a huge…" is said at 00:46 |
| 00.15.36 | 03:37 | partly | 75, 32, `x -5588 z 428`, the radio (namelesswalaby Radio, "Verisimilitude"), self-drive. No speech found here in the transcript |
| 00.15.36 | 08:50 | partly | Numbers held (39, 79, 35.7, 5.9); `x -6452 z 3833`; self-drive |
| 00.15.36 | 08:55 | wrong | walaby's own game launching on this PC |
| 00.15.36 | 14:22 | partly | Numbers held (19, 65, 22.2, 7.7); `x -6395 z 7787`, Elm Street Center (Gully's is on that strip, `oxgate_strip_3e`) |
| 00.15.36 | 15:00 | partly | Worst 58, not 50; Elm Corner Shops; "the supermarket" at 14:43 |
| 00.15.36 | 15:12 | held | 19, 81, 25.5, 8.1; "that stuff should explode when you shoot it" at 15:05 |
| 00.15.36 | 15:44 | partly | gpu 10.8, not 12.8; at a gas station's counter with the bat; no words found at 15:44 |
| 00.15.36 | 16:00 | wrong | 22 fps, worst 62, cpu 28.4, gpu 10.9 (not 18, 77, 36.2, 16.5). The words held, at 15:56, under the gas station's canopy |
| 00.15.36 | 16:34 | partly | gpu 27.7, not 37.7; health 46 and falling, not recharging; the words at about 16:08 |
| 00.15.36 | 16:52 | partly | cpu 27.4, not 21.1. "Vehicle sales" is him reading the Oxgate Motors sign: not a fault |
| 00.15.36 | 17:09 | held | 17, 83, 26.5, 14.0; the words held |
| 00.15.36 | 17:42 | partly | gpu 10.7, not 19.7; the motel is The Wayfarer |
| 00.15.36 | 18:29 | held | 26, 67, 22.8, 10.5, Rail Street Plaza. It is not a fault |
| 00.15.36 | 32:33 | partly | **Driving a sedan at 30 m/s** past Oxgate Mall: 28 fps, worst **142**, cpu **67.9**, gpu 9.0. "I meant the mall" at 32:44; the gun remark at 33:20 |
| 00.15.36 | 34:03 | partly | Numbers held (22, 68, 26.5, 11.7); `x 7446 z 5211`, after a map teleport |
| 00.15.36 | 34:28 | wrong | **Dead** beside the train at The Top Bench; cpu 19.5, not 79.5 |
| 00.15.36 | 34:50 | not shown | He is on the crusher and conveyor, not watching the track. Words: "most trains are just one… trains running on the tracks… that's what I wanted to see", unclear |
| 00.15.36 | 35:48 | partly | 35, 43 at The Top Bench, health 44; the words held at 35:32 to 35:53 |
| 00.15.36 | 36:39 | partly | Aboard, E 098, 41 fps held; `x 7592 z 5290`; people aboard talking, missed |

## The combined list, checked

| # | Gemini's fault or wish | Verdict | What is done with it |
| --- | --- | --- | --- |
| 1 | Oxgate at 14 to 28 fps, worst to 143 ms | **Held** (worst 142 ms, driving past the mall at 30 m/s, cpu 67.9) | Already item 681; a note on its numbers |
| 2 | Game audio drops out and returns | **Can't tell** whose audio: the tester's game, or the stream to walaby | A question for walaby (below) |
| 3 | Hitches outside Oxgate | **Partly**; the worst ones were missed: 244 ms on the respawn at 33:24, 218 ms after the teleport | Not queued: one sample each; a teleport or a respawn can be measured on any machine |
| 4 | A ledge you "can't really get" to, tingling underfoot | **Can't tell what**: under the gas station's canopy at Elm Corner | Not queued until someone stands there |
| 5 | People dodge fast cars | **Held** in his words | Already item 655 |
| 6 | Can't climb back up; bad angles | **Too vague** to act on | — |
| 7 | A car drawn as a block | **Explained**: the example mod's Runabout, two boxes, loaded in the player's game and in the spawn menu | A question for walaby (below) |
| 8 | Weapon state unclear | **Partly**: the Launcher was selected when he died at the clinic | Not queued: one moment, cause not shown |
| 9 | 3560 m/s and the old place after a respawn | **Held, twice** (33743 m/s at 33:23) | Already item 661; a note |
| 10 | Shop electronics should explode | A wish | walaby's |
| 11 | The wait for a train | A wish; the trains run every 40 s by design | walaby's |
| 12 | Two stills from the screen share | **Wrong**: walaby's own game starting on this PC | — |

## Questions for walaby

1. **Audio**: did the tester lose his game's sound (from 00:29, back at 01:13, lost at 06:06, back by 00:07:00), or did you lose his stream's sound? If it was his game, it's a fault for the Mac, with no cause yet.
   **Answered** (walaby, 2026-12-19, 12:38): "his game, but to be honest he has sound issues a lot". The tester sent walaby his logs, and Gemini found his machine maxing out its resources; told so, the tester shrugged it off. **Not checked**: those logs and Gemini's reading were not found on this PC (searched the Claude session transcripts, Downloads, Documents and Gemini's local folders). Not queued as a game fault. If he sends a "Copy lag report" from a session where the sound goes, its audio line (`core/lag_recorder.gd`: the Master's mute and whether the driver is the dummy one) separates the game muting itself from his machine.
2. **The Runabout**: the example mod is loaded in the player's copy, so its two-box car turns up and is in the spawn menu. Keep it as it is (the default), give it a model, or ship the example mod switched off?
