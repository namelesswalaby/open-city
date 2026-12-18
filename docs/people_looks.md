# How Oxgate's people look: what the game has, and what it lacks

Written by Claude on the PC, 2026-12-18 (walaby: "then we need to research different clothes and hairstyles and other accoutremonts"). Part 1 is what the game has now, read from the lineup pictures (`tools/figure_lineup.tscn`, Windows 456). Part 2 measures it against the town's own people, from the Gemini desktop chat's reply 11, Job 9. Part 3 is the outside research, with a source for every number.

## Part 1. What the game has now

**Street people** are drawn from 23 fixed designs (`mods/base/models/people/01.json` to `23.json`). Each design is a whole person: the outfit, the hair, any hat, glasses and bag are built into its mesh. On top of that, each design has four builds (fat and muscle), the woman's form with its bust and seat steps, and the jock and vixen tiers (Windows 441 to 458). **The player and uniforms** use design 00, the wardrobe body, with six pieces (`pieces.json`): short hair, long hair, a bun, a top knot, a hat and a beard.

| Design | Who | Top | Bottom | Hair, head | Carried, worn |
|---|---|---|---|---|---|
| 01 | woman | denim jacket over a striped top | dark jeans | curls, knit beanie | glasses, high-tops |
| 02 | man | purple tee | jeans | long hair, beard | |
| 03 | man | green zip hoodie | jeans | cap | boots |
| 04 | woman | black tank | jeans | long blonde | tattoo, bracelets |
| 05 | man | striped long-sleeve tee | dark jeans | big curls | |
| 06 | man | yellow hoodie | jeans | short, faded | |
| 07 | woman | floral short-sleeve shirt over a teal top | dark jeans | long dark | sunglasses on the head, crossbody bag |
| 08 | woman | tee under a rust bib apron | brown work trousers | bun | hoop earrings |
| 09 | woman | white tank | dark jeans | two-tone, glasses | tattoos, chains |
| 10 | woman | grey tee | jeans | blonde, pink tips | tattoo |
| 11 | woman | magenta tee | khakis | long dark | lanyard and ID badge |
| 12 | woman | white and navy tee with a badge | black trousers | blonde bun | earrings |
| 13 | man | blue hooded jacket | dark jeans | curls, visor glasses | backpack, fingerless gloves |
| 14 | older man | black track jacket | black track trousers | white hair | belt bag |
| 15 | woman | dark laced top and jacket | black trousers | long red | |
| 16 | woman | quilted belted jacket | dark trousers | long brown | |
| 17 | man | grey tee | khakis | big curls | satchel |
| 18 | woman | sage tank | dark jeans | long auburn | bracelets |
| 19 | woman | black top | floral trousers | blonde, a hat with a band | bracelets |
| 20 | woman | striped tank | jeans | long dark | necklace, bracelets |
| 21 | woman | grey tee with braces | shorts | long dark, glasses | |
| 22 | older man | navy suit, red tie | suit trousers | bald, glasses, goatee | dress shoes |
| 23 | man | plaid short-sleeve shirt | olive trousers | long curls, beard | |

In all: 14 women and 9 men. Two are older (14 and 22), and both are men. There are no children: the rig is for adults only. Seven wear something for cold (a jacket or hoodie), and none a winter coat. One is dressed for an office (22). One is in workwear (08). None is in a uniform. Eighteen wear jeans or plain trousers.

## Part 2. Against the town's own people

The Gemini desktop chat's reply 11, Job 9 (`staging/gemini_desktop/reply_11.md`), gives 40 passers-by: downtown at noon on a weekday, and the east side on a Saturday morning. Measured against Part 1:

- **Older people**: 9 of the 40 are in their sixties or older, five of them women. The game has two older men and no older women, and nothing with grey or white hair on a woman.
- **Children and teens**: 5 children and 5 teens of the 40. The game has no children: that needs a smaller rig, not an outfit. Teens can use the adult rig.
- **Work clothes and uniforms**: clinic or hospital scrubs (2), a postal polo, hi-vis (city water), a mechanic's coverall, a kitchen apron, a grocery polo and apron, a technical college shop shirt, a bank shirt and tie. The game has one apron (08) and one suit (22).
- **Weather**: a quilted windbreaker, a rain shell, fleeces, puffer vests, a duck vest. The game has hoodies and three light jackets: nothing for a Midwest winter.
- **Team and school wear**: the maroon high school hoodie and sweatshirt appear three times. The game has none.
- **Older people's things**: a cane, a folding market cart, a cardigan, a flat cap, reading glasses.
- **Hats**: a mesh cap, a visor, a flat cap, a sun hat, a batting helmet. The game has a beanie, a cap and one band hat.
- **Dresses and skirts**: none in the 40, and none in the game.

## Part 3. The outside research

Gathered 2026-12-18 from official statistics and named surveys. Every figure has its source; "derived" means the arithmetic was done on the cited numbers. Oxgate is modelled on Terre Haute, Indiana and Battle Creek, Michigan (`staging/chatgpt/oxgate_street_evidence.md`), so their figures stand in for the town's. Neither is a town of 8,000, so all of this is an approximation.

### Jobs: what people wear to work

BLS Occupational Employment and Wage Statistics, May 2023, the largest occupations ([Terre Haute MSA](https://www.bls.gov/oes/2023/may/oes_45460.htm), 64,250 jobs; [Battle Creek MSA](https://www.bls.gov/oes/2023/may/oes_12980.htm), 53,200 jobs):

| Work | Terre Haute | Battle Creek |
|---|---|---|
| Fast food and counter workers | 2,660 | 1,480 |
| Cashiers, retail salespeople, stockers, retail supervisors | 5,760 | 4,100 |
| Registered nurses, nursing assistants, home health and personal care aides | 3,100 | 3,550 |
| Assemblers, fabricators, production supervisors, machinery mechanics | 1,470 (assemblers) | 3,770 |
| Office clerks, customer service, secretaries, business specialists | 2,130 | 2,660 |
| Truck drivers, hand labourers and freight movers | 2,250 | 1,360 |
| Waiters, cooks, food prep supervisors | 2,260 | 1,150 |
| Teachers and teaching assistants | 1,360 | not in the top 20 |
| Maintenance and repair workers, janitors | 1,540 | 500 |

(Rows add the occupations named; derived.) Terre Haute's 860 correctional officers are left out: Oxgate has no prison. The [May 2025 Terre Haute release](https://www.bls.gov/regions/midwest/news-release/2026/occupationalemploymentandwages_terrehaute_20260710.htm) gives food preparation and serving as 10.7% of jobs (8.8% nationally), and production 9.8%.

- **Uniforms**: [Gallup, August 2023](https://news.gallup.com/poll/510587/casual-work-attire-norm-workers.aspx), US workers on most days: business casual 41%, casual street clothes 31%, a uniform 23%, suits 3%. Women: 14% a uniform, 51% business casual.
- **Safety gear**: [O*NET](https://www.onetonline.org/find/descriptor/result/4.C.2.e.1.d) rates how often a job needs safety shoes, glasses, gloves or hearing protection. Nearly every day for team assemblers (97), production supervisors (96), cooks (95), machinery mechanics (91) and janitors (91). Weekly for labourers (86), truck drivers (84), nursing assistants (84) and registered nurses (75). Rarely for cashiers (17) and office clerks (7).
- **Not confirmed**: no source says which garment goes with which job (scrubs, aprons, polos, hi-vis). Matching garments to jobs below is judgement, not data.

### Ages

ACS 2020 to 2024 ([Census Reporter](https://api.censusreporter.org/1.0/data/show/latest?table_ids=B01001,B01002&geo_ids=16000US1875428,16000US2605920,05000US18167,05000US26025,01000US)): under 18 is 19.5% (Terre Haute) to 24.8% (Battle Creek); 65 and over is 15.8% to 18.6% across the two cities and their counties. **About one person in six is 65 or over, and one in five is a child.**

### Weather

NOAA 1991 to 2020 normals ([monthly](https://www.ncei.noaa.gov/access/services/data/v1?dataset=normals-monthly-1991-2020&stations=USW00014815,USW00003868&format=json&units=standard)):
- **Battle Creek**: the normal high is below 50°F from November to March (five months), and the normal low is at or below freezing from December to March. Snow lies on the ground about 62 days a year (derived), with 64.6 inches of snow a year at Battle Creek 5NW.
- **Terre Haute**: the high is below 50°F from December to February. About 23 days a year with snow on the ground (derived).
- **Coats**: people in coats three to five months of the year, and in jackets in spring and autumn.

### Looks

- **Glasses**: about 60% of US adults wear prescription glasses at least some of the time (derived from [YouGov, May 2025](https://yougov.com/en-us/articles/52157-why-most-americans-prefer-glasses-over-contact-lenses): glasses only 48%, both glasses and contacts 12%). It is more with age: 67% of Boomers wear glasses only.
- **Tattoos**: 32% of adults: women 38%, men 27%; under 50 about 41 to 46%, 65 and over 13% ([Pew, 2023](https://www.pewresearch.org/short-reads/2023/08/15/32-of-americans-have-a-tattoo-including-22-who-have-more-than-one/)).
- **Beards, hair lengths and hairstyles**: **not confirmed**. No current named US survey was found.
- **Hats**: weak evidence only: 11% wear a hat every day, and half of hat wearers wear baseball caps ([aytm, 2016](https://aytm.com/blog/hats-survey), no sample size given).

### What people carry

- **Phones**: 91% own a smartphone; 79% of people 65 and over ([Pew, 2026](https://www.pewresearch.org/internet/fact-sheet/mobile/)).
- **Earbuds in public**: always or usually 18%, sometimes 22%, never 40% ([YouGov, May 2025](https://yougov.com/en-us/daily-results/20250504-e9c20-1)).
- **Handbags**: 85% of women use one daily ([CivicScience, 2020](https://civicscience.com/will-lower-handbag-usage-among-women-affect-holiday-purse-sales/), no sample size given).
- **Canes, walkers, wheelchairs**: among people 65 and over, a cane 16.4%, a walker 11.6%, a wheelchair 6.1% ([NHATS 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC4439269/)). People with difficulty walking ([ACS](https://api.censusreporter.org/1.0/data/show/latest?table_ids=B18105&geo_ids=16000US1875428,16000US2605920,01000US)): 75 and over, 39.1% in Terre Haute and 34.7% in Battle Creek (29.8% nationally).

### Farm and outdoor work

- **Hired crop workers** ([NAWS 2013 to 2014](https://www.dol.gov/sites/dolgov/files/ETA/naws/pdfs/MidwestStream_pres_Nov2015.pdf), national): 99% long trousers, 77% long sleeves. Some wear coats or vests, coveralls or overalls, gloves, a bandana, or a cap.
- **Sun cover** ([NHIS 2015](https://www.cdc.gov/pcd/issues/2019/18_0446.htm)): farm, fishing and forestry workers wear a wide-brimmed hat 28.8% of the time (all adults 14%), and long sleeves 42.8% (all adults 12%).
- **Not confirmed**: Midwest-specific evidence for canvas jackets, seed caps or work boots.

## Part 4. What this suggests (a proposal for walaby, not decided)

Against Part 1, the biggest gaps, in order of how many people they cover:

1. **Older people**: one in six of the town, and none of the women's designs. Older women and men: cardigans, fleece, slacks, grey and white hair, with glasses on most. A cane or walker for some of those over 75.
2. **Coats**: three to five months of the year. One coat (a parka, a puffer, a canvas work jacket, a wool coat) worn over any outfit in the cold months would cover everyone, rather than a winter version of each design.
3. **Food service and retail**: the largest block of jobs. Crew polos, aprons, visors and caps, and name badges.
4. **Health care**: nurses and aides are the top single occupation in Battle Creek. Scrubs, in several colours, on women and men.
5. **Factory and trades**: assembly and production (the Beepis works), trucking and maintenance. Work shirts, coveralls, safety glasses, hearing protection on the neck, boots, hi-vis for road and utility crews.
6. **Office**: business casual is the most common thing people wear to work. Blouses and cardigans, button-downs and polos with slacks or chinos.
7. **Children**: one in five. This needs a smaller rig, not an outfit: a bigger job of its own.
8. **The jock and vixen**: a fitted tee, a tank or a gym outfit would show the new shapes, which hoodies and suits hide.
9. **Accessories across all designs**: glasses on more people (the game has 5 of 23, about 22%; the country about 60%); handbags on most women; earbuds on some; tattoos on about a third of the people under 50.

**Still unknown**: hairstyles and beards. No survey was found. Those would have to come from the art direction, or from Gemini's description of the town's people.
