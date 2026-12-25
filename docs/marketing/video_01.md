# Video 1: "I'm building a city with a team of AI agents"

The first video for the studio's channel: a 90-second introduction that works as the channel's pinned trailer and as the link from the README. walaby, 2026-12-14: "can you just plan it for me so I can record the v/o and get you the clips and you edit and publish it".

**The one idea**: one person directs, AI agents build, everything is in the open, and the game is free to play today. **Length**: 90 to 100 seconds. **Tone**: plain and dry; the mistakes are the charm.

## Who does what

| Step | Who |
|---|---|
| The script and shot list (this page) | Claude |
| The voice-over, one recording | walaby |
| Three clips of play (below) | walaby |
| The stills, the plan drawings, the pans over them, a title card | Claude, from the repository |
| The edit (cuts, the voice laid over, captions, loudness) | Claude, with ffmpeg on the Windows dev PC |
| Title, description, tags, a thumbnail | Claude |
| Putting the finished file on YouTube and pressing publish | walaby (Claude's browser tool cannot send a file over 10 MB); Claude can fill in the title and description on the page once the file is up |

## The voice-over

Record it as one file, reading each numbered line with a second of silence between lines, so each can be cut and placed. Any take you like; say a line again if you fluff it and the last good one is used. About 230 words.

1. This is Open City. It's a free, open-source city you can drive, fly and walk around in. With your friends, if you like.
2. I didn't write it. I direct it. A team of AI agents builds it.
3. One writes the code and lays out the map. One builds every model from a script. One reads the others' work and finds what they broke.
4. Everything they do is written down in public. Every change, what was checked, and what wasn't.
5. Right now they're building a town called Oxgate. A river town, with a courthouse square, a cereal factory, and streets named after the glass trade.
6. They planned it district by district. Every drawing was checked by a script before anything got built.
7. Six districts were signed off before I asked a simple question. Are there sidewalks?
8. There were not.
9. There are now. And stop signs. And gates at the railroad crossings. And a police station, which a crime game probably should have had.
10. This week the first two blocks went into the game. You can walk down Kiln Street today.
11. It's early. Things break. That's sort of the point.
12. The game is free. The source is open. The link is below. Come and see what they build next.

## The pictures, line by line

| Line | On screen | From |
|---|---|---|
| 1 | Flying over the city at night, then a car on the ring road | **clip A**, walaby |
| 2 | The title card: "Open City", then a terminal scrolling | title card: Claude; a screen recording of an agent's terminal: **clip B**, walaby (no desktop, no names in shot) |
| 3 | Three stills in a row: code on screen, a model's preview picture, a failing check's line | Claude, from the repository |
| 4 | The build log scrolling | Claude |
| 5 | The town's plan, a slow push in on downtown | Claude, from `art/map/plan_oxgate.svg` |
| 6 | The six district drawings, one after another, then a check printing PASS | Claude |
| 7 | Downtown's drawing as it was, streets with no sidewalks | Claude, from the drawing's history |
| 8 | Hold on it. One beat of silence | Claude |
| 9 | The same drawing with sidewalks, stop signs and gates, then the police station's block | Claude |
| 10 | Walking down Kiln Street past the porches to the corner tavern | **clip C**, walaby |
| 11 | Something going wrong: a car flipping, a pile-up, anything funny | from clip A's leftovers, or any clip walaby has |
| 12 | The end card: the game's name, "free and open source", the address | Claude |

## The three clips walaby records

Any screen recorder, 1920 by 1080, 60 frames a second if it will, the game's own sound left on. Longer is better than shorter: the edit takes ten seconds from each.

- **Clip A, a minute**: fly over the city at night (the helicopter or the airliner), then drive a car on the ring road. Crash it if you can.
- **Clip B, twenty seconds**: one agent's terminal while it works. Crop to the terminal's text alone: nothing of the desktop, the window's title or a folder's path may show.
- **Clip C, a minute**: on foot in the flats. Map, middle-click near x -7900, z 8900 (teleport on in the rules panel). Walk along Kiln Street on the sidewalk, look at the porches, end at the tavern on the corner.

Put the recordings and the voice file in `.test/video_01/` on the Windows dev PC (that folder is not published). Any names.

## What goes out with it

- **Title**: I'm building a city with a team of AI agents
- **Description**: what the game is in two lines, the download and the source, how it is made, and that it is early.
- **Thumbnail**: the Kiln Street blocks from above with four words over them.
- **Not said or shown anywhere in it**: walaby's name, his other channel, a machine's name or folder.

## After this one

A weekly log of two to four minutes in the same shape: what was built, what went wrong, what is next. The next two write themselves: the flats filling in block by block as a time-lapse, and the first real two-machine session.
