# A brief for Gemini, the desktop app: research with sources, three questions the game must decide (a new window; use Deep Research if it is offered)

Written by Claude on the Windows PC, 2026-12-18, night, for walaby to paste whole into a new Gemini desktop window. Each part feeds a decision walaby is about to make for Open City, an original, open-source, low-poly city sandbox set in the American Midwest about 2030.

## Part A. How a police helicopter keeps sight of someone, and how people get away (NOW item 632)

walaby: the helicopter "should have its own mechanic on how it sees you so the player can potentially evade if done properly." Find, with sources:
1. What a police air unit sees with: the camera and its thermal (FLIR) mode, the searchlight's beam width and reach, its usual height and orbit over a pursuit, its speed and how long it stays up before it must refuel.
2. What breaks its sight in practice: tree cover, bridges, tunnels, parking structures, buildings, weather, crowds, a change of car; and what it does when it loses someone (the search pattern, handing over to ground units).
3. How often pursuits it joins end in an arrest, if anyone publishes a figure.
Keep to what a game can use. No tactics for evading real police beyond what published reports and agencies' own descriptions say.

## Part B. How people behave in the rain (NOW item 643)

walaby: "its raining but I dont see any disapproval on the card or their demeanor." Find, with sources (studies of pedestrians, transport research):
1. How rain changes walking: speed, routes, how many people are out, waiting under cover.
2. Umbrellas: what share of people carry one in light and in heavy rain, and how it changes spacing on a sidewalk.
3. Mood: what studies say rain does to people's mood, and how strongly (with the caveats).
4. What people visibly do that a game could show in a few animations and a line or two.

## Part C. Version numbers for a game long before 1.0 (NOW item 634)

walaby: "I dont think we're 300 updates from version 1.0." Today the game's version is 0.N, where N counts builds (it is at 0.720). Find:
1. How semantic versioning (semver.org) defines 0.y.z and when 1.0.0 is meant.
2. How four or five well-known open-source or early-access games number their versions before 1.0, with links (their own changelogs or release pages): a milestone number, a date, a build number.
3. What a player sees and what a bug report needs: the version on screen, and the exact build behind it.

## How to answer

For each part, a table:

| # | Finding | The number or fact | Source | Date | Link |

Then one line each: what you couldn't find, and where sources disagree.

## Rules

- Facts with sources; if two disagree, give both. Don't quote long passages.
- If you can read the project's folder, write nothing outside `staging/gemini_desktop/` unless walaby tells you to.
