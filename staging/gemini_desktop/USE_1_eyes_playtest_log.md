# A brief for Gemini, the desktop app: a log of walaby's recorded playtests of December 16 and 17

Written by Claude on the Windows PC, 2026-12-18, night, for walaby to paste into a **new** Gemini chat, with the first group of clips attached. It replaces nothing: `USE_1_eyes_video.md` stays for single new clips.

## What this is for

walaby recorded six playtests of Open City (an original, open-source, low-poly city sandbox in Godot, set in the Midwest about 2030) on December 16 and 17, often talking as he played. Nobody has written down what he said and what went wrong in them. You make that log. Claude then checks every line against today's build and marks it **still there**, **fixed** or **can't tell**, so walaby knows what is worth testing again before he records more.

## The clips (1080p copies; Claude's names)

| Group | Clip | Length | Game version |
|---|---|---|---|
| 1 | `playtest_12-16_2126_Desktop.mp4` | 42 min 53 s | 0.716 (a multiplayer host, December 16, evening) |
| 2 | `playtest_12-17_0944_OpenCity.mp4` | 6 min 17 s | 0.716 |
| 2 | `playtest_12-17_1204_OpenCity.mp4` | 5 min 22 s | 0.718 |
| 2 | `playtest_12-17_1559_OpenCity.mp4` | 2 min 38 s | 0.718 |
| 2 | `playtest_12-17_1602_Desktop.mp4` | 21 min 49 s | 0.718 |
| 3 | `playtest_12-17_1626_OpenCity.mp4` | 23 min 50 s | 0.718, with a position line |

walaby sends one group per message (each group is under an hour). Answer each group before the next comes.

What is on screen: the version at the top left ("Open City v0.716"), a minimap at the top right, the frame rate at the very top right, and the vehicle's readout along the bottom. **Only the last clip has a position line** (frame rate, then `x ... z ...`, under the version): use it there. In the others, say where things are from the minimap, the signs and the landmarks you can see ("the motorway interchange west of downtown", "outside the burger place with the gull on the roof"). The recording also shows his computer's taskbar: ignore it.

## What to answer, for each group

**1. The log**, one row for every remark walaby makes about the game and every fault you see, in the order they happen. No limit on rows.

| Clip | Time in the clip (mm:ss) | What walaby says (his words, short) | What the screen shows at that moment | Where (from the minimap and landmarks) | Part of the game (roads, police, people, cars, aircraft, weapons, buildings, sound, interface, speed or freezes) | Kind: fault, wish, praise, question | How sure you are of what happened (high, medium, low) |

- When he names a fault, quote him in a few words and say what you see.
- When you see a fault he says nothing about (a car through a wall, a road that ends in grass, a person stuck, the picture freezing), give it its own row with "(not said)" in his column.
- When the game freezes, crashes or the frame rate drops below about 30, give the time it starts and what was on screen just before.

**2. Then three lines:**
- **What worked** that he enjoyed or that plainly worked, so nobody breaks it.
- **What you couldn't tell**: speech you couldn't make out (give the time), anything too fast or too dark.
- **Whether you could hear his voice at all** in this group. If a clip has only game sound, say so.

**After the last group: one combined list**, each fault or wish once, with every clip and time it appears at, worst first: something that stops play (a freeze, a crash, a car or person stuck, a road that leads nowhere) above something that only looks or sounds off.

## Rules

- Only what the clips show or walaby says. Don't guess at what is off screen, and say plainly when something went by too fast.
- Quote him briefly; don't transcribe whole stretches.
- No suggestions for fixes in this job: just the log. Claude checks each line in the game; walaby decides.
- No real brands, places or people in anything you write beyond what the game shows.
