# Reply 37, checked: the playtest log against the game's own logs and the DEVLOG

Checked by Claude on the Windows PC, 2026-12-19, after midnight. Each row of `reply_37_playtest_log.md` is marked **still there**, **fixed** or **can't tell**, with the evidence. The counts were checked by script: clip 1 has 17 rows and clip 2 has 11; the combined list has 9 entries.

## How the times were checked

The recordings are NVIDIA desktop captures, named by when they began: `Desktop 2026.12.16 - 21.26.49.01.mp4` began at 21:26:49 and `Desktop 2026.12.17 - 16.02.47.05.mp4` at 16:02:47. A clip time plus that start is the time on this PC's clock. The game's lag recorder writes every frame over 60 ms to `user://logs/lag_<date>.csv`, with the same clock. The two clocks agree to the second:
- the 441 ms hitch at clip 1's 00:09 is the lag file's 21:26:58, 441.3 ms;
- the 196 ms at 05:48 is 21:32:37, 196.0 ms;
- the 1,286 ms at clip 2's 18:29 is 16:21:16, 1,286.3 ms.

**None of the long stills Gemini calls freezes has a long frame in the lag file.** The game went on making frames at its usual pace while the picture stood still. So these are the recording or the screen, not the game:

| Clip | Still (Gemini) | On the PC's clock | Worst frame the game logged within the window |
|---|---|---|---|
| 12-16_2126 | 02:05, 1.1 s | 21:28:54 | 120.1 ms at 21:29:12 |
| 12-16_2126 | 04:25, 3.6 s | 21:31:14 | none over 60 ms |
| 12-16_2126 | 16:15, 8.3 s | 21:43:04 | 104.7 ms at 21:43:24 |
| 12-16_2126 | 28:19, 37.8 s | 21:55:08 | none over 60 ms |
| 12-17_1602 | 00:56, 11.9 s and 01:11, 3.0 s | 16:03:43 | 71.7 ms at 16:03:40 |
| 12-17_1602 | 05:05, 5.2 s | 16:07:52 | 173.0 ms at 16:07:46 |
| 12-17_1602 | 09:30, 4.1 s and 09:35, 3.1 s | 16:12:17 | 71.8 ms at 16:12:39 |
| 12-17_1602 | 10:02, 11.7 s and 11:19, 11.6 s | 16:12:49 and 16:14:06 | 128.7 ms at 16:14:32 |

This is unlike walaby's 0.722 solo host on December 18 (item 652), where the game itself logged frames of 12.2 and 20.5 s, so those were not recording stills. Whether the recorder had a part in them is not known.

## Clip 1, `12-16_2126_Desktop` (0.716, multiplayer host)

| Time | Row | Mark | Evidence |
|---|---|---|---|
| 00:09 | 441 ms hitch on foot | can't tell | logged (441.3 ms); hitches at a game's start not measured in 0.722 |
| 00:25 | 139 and 121 ms in the parked helicopter; stills 00:35 to 00:50 | still there (the hitches) | 0.722 parked in the helicopter downtown: steps of 12 to 15 ms, 10 to 12 fps (walaby's 0.722 lag report); the stills: not the game |
| 02:05 | 1.1 s "video freeze" | not the game | no frame over 120.1 ms logged |
| 04:25 | 3.6 s "video freeze" | not the game | no frame over 60 ms logged |
| 05:48 | four hitches up to 196 ms over downtown at night | still there | Windows 511: flying downtown in 0.722, walkers cause spikes of 100 to 240 ms (Mac item 653) |
| 13:24 | near-empty walkways at The Branches | can't tell | the Branches' crowd's first piece landed (item 578, DEVLOG about line 72803); not walked since |
| 14:42 | clear snaps to fog, 130 ms | can't tell | not checked |
| 14:55 | 158 ms boarding the helicopter in fog | can't tell | not checked |
| 16:15 | 8.3 s still | not the game | worst frame logged nearby 104.7 ms |
| 16:42 | 15 to 23 fps lifting off from The Branches | can't tell | not flown since |
| 18:17 | four hitches 118 to 175 ms climbing out | still there (likely) | the same kind as Windows 511's flight spikes |
| 20:18 | 65 to 152 ms hitches flying cross-country | still there (likely) | the same |
| 28:19 | 37.8 s still | not the game | no frame over 60 ms logged |
| 35:21 | 171 ms boarding at dawn | can't tell | not checked |
| 35:38 | 25 to 27 fps after teleporting to the road stop | can't tell | not checked |
| 40:29 | 214 and 135 ms boarding and lifting off | can't tell | not checked |
| 42:35 | crash, signal 11 after light unpair errors | fixed | Windows 430 (2026-12-17 12:20), "Release light pairs before switching human meshes": two runs of twelve cases, zero unpair errors |

## Clip 2, `12-17_1602_Desktop` (0.718, solo host)

| Time | Row | Mark | Evidence |
|---|---|---|---|
| 00:56 | 11.9 s and 3.0 s stills after start | not the game | worst frame logged 71.7 ms |
| 05:05 | 5.2 s still | not the game | worst frame logged 173.0 ms |
| 09:30 | 4.1 s and 3.1 s stills, sound going on | not the game | worst frame logged 71.8 ms |
| 11:19 | 11.6 s and 11.7 s stills | not the game | worst frame logged 128.7 ms |
| 13:25 | at seven, buses cleared and their riders left behind | fixed | Windows 438 (2026-12-17 19:18), "Level seven's clear-out takes a bus with its riders": with the fix 0 orphans, without it 199 |
| 13:35 | no squad lands on the roof at seven | fixed (the roof) | Windows 440 (2026-12-18 08:25), "Level seven finds you on a roof"; the helicopter half of item 599 waits on walaby's design |
| 13:53 | down to 21 fps on the roof at seven | fixed (its cause) | the orphaned riders, Windows 438 |
| 17:12 | 7 fps with 510 people near | fixed (its cause) | the same |
| 18:29 | 1,286 ms freeze, 495 bodies awake | fixed (its cause) | logged (1,286.3 ms); the same cause |
| 18:58 | 2 to 5 fps, frames of 0.4 to 1.3 s | fixed (its cause) | the same |
| 19:22 | people near swinging from 62 to 483 | fixed | the same |

## Still to log

Group 2's three other clips (`12-17_0944_OpenCity`, `12-17_1204_OpenCity`, `12-17_1559_OpenCity`) and group 3 (`12-17_1626_OpenCity`, with its position line). Gemini named them, from the capture folder, at 09:44, 12:04, 15:59 and 16:26.
