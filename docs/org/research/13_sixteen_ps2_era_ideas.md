# 13. Sixteen games from the PS2 era: one idea each, its trick, its flaw

*Written 2026-12-09 16:33 by Claudia, on the Mac, from a video walaby sent (sixteen open-world and crime games of
2000 to 2006 on one console with 32 MB of main memory, each set beside the newest game of the series our bar is set
against; its claims are the video's, not checked). Our own words; no names. The transcript stays private. Unlike notes
09 to 12 it is less about how games are made than about which ideas worked, which is what our bar is about.*

## The sixteen, as ideas

| # | The idea | How it fit the machine | Where it fell short |
|---|---|---|---|
| 1 | **Chase across open land**: smuggle cargo over three huge regions (forest, desert, snow), no tracks, reckless police | Long draw distance over sparse land; the studio's engine became the series' engine for twenty years | Missions mostly "grab and run"; physics got the effort, design little |
| 2 | **The crowd as the main character**: hundreds of rioters on screen at once, panicking, looting, scattering | Crude people up close, but hundreds of them | Four levels carried 175 missions; repetitive |
| 3 | **No screen furniture**: no health bar (lean on a wall to heal), no map; the car's indicators blink the next turn, hazard lights say "arrived" | About 10 square miles of a real city streamed from the disc as you drive; far over budget | Getting lost wears thin; neither the best driving nor the best shooting |
| 4 | **Two leads, one long day**: a crook and the detective chasing his mess | | |
| 5 | **A dense city with no loading**, hover cars hijacked on two stacked traffic lanes, at 60 frames | 24 times the old levels; 52 people, 2 years | Sparse checkpoints, near-perfect runs demanded |
| 6 | **The city talks to you**: a police radio throws random crimes your way; a good/bad meter remembers how you play, and at the bottom the police turn on you; it decides the ending | About 240 square miles rebuilt from satellite pictures and photographs | Fights the camera, muddy textures, walking through walls: ambition over polish |
| 7 | **Slow time and mark targets**, then fire at every mark in one burst; duels guided by the stick | Began as another company's cancelled game | Corridors, a boss per level |
| 8 | **The law matters**: police book you for a red light or speeding; crashes hurt; traffic ages with the years (older cars early, newer later); trams and an elevated railway you can ride | | The console port: slow frames, skyscrapers popping in as you cross a bridge |
| 9 | **Heat**: every offence raises it, and it sticks to the car you drive; low heat a few cruisers, high heat spikes, roadblocks, heavy cars, a helicopter; drop a structure on the chasers (a water tower, a fuel station); hide for a cool-down; escape often and the next chase starts angrier; the police radio narrates where they think you are | | Rivals too easy early, walls later; the police were never that clever |
| 10 | **A frontier with chores**: bounties, a mail run, herding cattle, cards, mining, hunting; the team studied real horses on a ranch | | The story a few hours; side jobs minutes; "open, big, but vacant" |
| 11 | **The sky as the road**: parachute anywhere, hook onto a helicopter and reel yourself in, hop between moving vehicles | An island sold as about 400 square miles, 300 side missions | The hook grips only vehicles (why not roofs?); bugs that stop a mission; repeats |
| 12 | **Dense over big**: a handful of blocks, every door opening onto a club, an arcade, a side story; real shop brands paid for part of it | | Thugs jump you constantly, each fight its own load |
| 13 | **Extortion as a meter**: lean on a shopkeeper (collar, smash, gun); past the green line he pays, past the red he fights and pays nothing; each has one thing he fears most; shops lead to rackets, rackets to warehouses, the city taken block by block | | Extort, fight, repeat |
| 14 | **An empire of fronts**: buy business fronts, push goods through them, launder the money at a bank whose cut grows with your heat; cash in your pocket is lost on death or arrest; a rage meter filled by careful aim and taunts | | Side missions repeat; late game is a grind |
| 15 | **A timetable and cliques**: one school and its town; classes by the clock, asleep where you stand at 2 a.m.; prefects hunt truants; five cliques whose standing rises and falls with missions; lessons give real rewards (chemistry: make weapons; English: talk your way out) | A small map, fully used | The clock runs too fast; a passed class has no reason to go back |
| 16 | **A body and a state**: three cities and the land between, about 14 square miles, streamed from the disc and thrown away behind you (pop-in when flying fast); eat and you get fat, train and you bulk up, every skill improves with use; gangs take streets back wave by wave | The best-selling game on the console | Long drives to missions, replaying big chunks after a failure |

The series' own 1986 neon game (built in about 9 months): you buy a film studio, a taxi firm, clubs, and each pays
out once its missions are done. A crime story that becomes a property portfolio.

## What it says for Open City

Our bar is "no lower than the best PS2-era crime sandbox" (CLAUDE.md). The video is a list of what that era did well
in one game each; ours has to do several at once. Things to weigh when each comes up, not a queue:

- **The economy walaby wants before Steam** (DEVLOG, 2026-12-09) has a ready grammar here: fronts that launder at a
  cut that grows with heat (14), cash lost on arrest or death (14), extortion with a meter and a weak point per owner
  (13), businesses that pay once their jobs are done (the 1986 game), and the city owned block by block (13). All of it
  is data: a shop's fear, a front's cut, a block's owner, in `mods/base/`.
- **The NPC system** has two good patterns: standing with groups that changes how they treat you (15), and owners
  with a temper and one fear (13), which matches walaby's "NPCs should have personality (nerve, temper), set in data".
- **Police**: heat that sticks to the car, a cool-down by hiding, a radio that says where they think you are, and
  structures dropped on chasers (9) are what our police module should be judged against. "The police were never that
  clever" was the flaw: our police should know only what they have seen (6, 9).
- **Density over size** (12, 10): a few blocks where every door opens beats a vacant county. It is the same lesson as
  the second milestone, the Circle (`docs/org/milestone.md`).
- **The memory trick** every big map used was streaming from disc and throwing away what is behind, and every one
  paid for it in pop-in (3, 8, 16). That is our speed milestone's problem today (items 380, 381); the old games
  accepted some pop-in and hid it with haze and low far detail.
- **The repeated flaw** is the loop: missions that are the same job again (1, 2, 11, 13, 14). A toybox avoids it by
  giving systems that combine, not a long mission list.
- **Small touches worth stealing as ideas, not assets**: indicators that blink the way (3), traffic that ages (8),
  trams you can ride (8; we have trains), a hook that grips roofs too (11).
