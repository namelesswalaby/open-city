# Words that don't read American

*Written by Study, on the PC, 2026-12-22 13:24, for Dave. Read from `origin/main` at 28017b834 and `origin/oxgate/town` at 2266916ad. Nothing in the game was changed.*

This carries on item 601 (walaby, 2026-12-18: "make sure it feels midwestern"). A first pass was made on 2026-12-18; these are what it missed: 153 entries. Paths are from `mods/base/` unless they start with `core/`. A script checked that each phrase is on the line given.

**What the painters need to know:** `art/oxgate_main_signs.py` line 86 on `oxgate/town` letters an empty shop TO LET. It should say FOR RENT. It was the only one my search of the lettering in the art scripts found.


## Menus, prompts and screen text (35)

| File | Line | Now | Better |
|---|---|---|---|
| core/trainer.gd | 343 | Favourites | Favorites |
| core/trainer.gd | 472 | Taken out of Favourites | Taken out of Favorites |
| core/trainer.gd | 475 | Starred: in Favourites | Starred: in Favorites |
| core/options.gd | 98 | Tyres and crashes | Tires and crashes |
| core/wardrobe.gd | 420 | colour | color |
| core/blocks/lift.gd | 368 | Call the lift | Call the elevator |
| scripts/branches_service.gd | 17 | Call lift | Call elevator |
| scripts/branches_service.gd | 45 | Lift on its way | Elevator on its way |
| scripts/branches_service.gd | 45 | Lift busy | Elevator busy |
| scripts/branches_service.gd | 50 | Lift occupied | Elevator occupied |
| scripts/branches_service.gd | 54 | Lift called | Elevator called |
| core/bank_branches.gd | 113 | Pay in your purse | Deposit your cash |
| core/bank_branches.gd | 113 | Draw out %s | Withdraw %s |
| economy/branches.json | 5 | paid in {amount} | deposited {amount} |
| economy/branches.json | 6 | paid out {amount} | withdrew {amount} |
| economy/branches.json | 7 | nothing to pay in, and nothing in your account to pay out | nothing to deposit, and nothing in your account to withdraw |
| economy/branches.json | 8 | is shut. It opens | is closed. It opens |
| economy/bank.json | 12 | of your purse lies | of your cash lies |
| economy/bank.json | 13 | from your purse | from your wallet |
| controls/default.json | 130 | Nose up (an aeroplane) | Nose up (an airplane) |
| controls/default.json | 130 | Nose down (an aeroplane) | Nose down (an airplane) |
| controls/default.json | 246 | In an aeroplane | In an airplane |
| rules/gore.json | 1 | blood is spilt | blood is spilled |
| rules/stamina.json | 5 | run for ever | run forever |
| rules/weather.json | 1 | clear for ever | clear forever |
| rules/money.json | 1 | purses, tills | wallets, cash registers |
| rules/teleport.json | 1 | looking round | looking around |
| rules/traffic_horns.json | 5 | sound their horn | honk |
| rules/town_hours.json | 1 | the pub open and shut | the bar open and close |
| rules/view_distance.json | 1 | Further costs | Farther costs |
| police/court.json | 11 | OFFENCE | OFFENSE |
| fittings/fitting_room.json | 15 | you haven't got it | you don't have it |
| fittings/hairdresser.json | 13 | you haven't got it | you don't have it |
| lines/megacorp.json | 81 | You haven't got it. | You don't have it. |
| scripts/north_arrivals.gd | 281 | at the next crossroads | at the next intersection |

## Signs and boards (16)

| File | Line | Now | Better |
|---|---|---|---|
| brands/megacorp.json | 92 | TO LET | FOR RENT |
| core/shopfront.gd | 366 | TO LET | FOR RENT |
| ads/posters/omni_mart_wide.png | picture | FUEL - HOT TEA - OPEN ALL NIGHT | GAS - HOT COFFEE - OPEN ALL NIGHT |
| ways/north_station.gd | 475 | Collection at the west window | Pickup at the west window |
| lobbies/sample_offices.json | 3 | Corn Exchange Chambers | Grain Exchange Building |
| lobbies/sample_offices.json | 5 | To let | For rent |
| lobbies/sample_offices.json | 6 | Hesketh & Rudd, solicitors | Hesketh & Rudd, attorneys at law |
| lobbies/sample_offices.json | 9 | Lift | Elevator |
| shopfronts/families.json | 10 | TEAS AND COFFEES | COFFEE AND TEA |
| shopfronts/families.json | 10 | FAMILY GROCER | FAMILY GROCERY |
| shopfronts/families.json | 10 | IRONMONGER | HARDWARE |
| shopfronts/families.json | 10 | DRAPERY | DRY GOODS |
| shopfronts/families.json | 10 | CORN AND SEED | FEED AND SEED |
| shopfronts/families.json | 10 | ALES AND STOUT | LAGER BEER |
| shopfronts/families.json | 10 | BOOTS MADE | BOOTS AND SHOES |
| shopfronts/families.json | 18 | {f} Bros | {f} Bros. |

## Things in the spawn menu (4)

| File | Line | Now | Better |
|---|---|---|---|
| props/tire.json | 1 | Tyre | Tire |
| props/shopping_trolley.json | 1 | Shopping Trolley | Shopping Cart |
| props/trolley.json | 1 | Hospital Trolley | Gurney |
| vehicles/plane.json | 2 | Light Aircraft | Light Plane |

## Names and jobs on the person card (23)

A job name is also the key that ties a person to their lines and clothes, so each one changes in every file named, in the same commit.

| File | Line | Now | Better |
|---|---|---|---|
| lore/city.json | 26 | The Railway Years | The Railroad Years |
| people/jobs.json | 9 | Bar staff | Bartender |
| people/jobs.json | 12 | Solicitor | Lawyer |
| people/jobs.json | 13 | Council officer | City clerk |
| people/jobs.json | 14 | Docker | Dockworker |
| people/jobs.json | 24 | Hospital porter | Hospital orderly |
| people/jobs.json | 27 | Caretaker | Janitor |
| people/jobs.json | 33 | Pump attendant | Gas station attendant |
| people/jobs.json | 36 | Aircraft fitter | Aircraft mechanic |
| people/jobs.json | 43 | Mega Mart till operator | Mega Mart cashier |
| people/jobs.json | 44 | Mega Mart late tills | Mega Mart night cashier |
| people/jobs.json | 45 | Mega Mart shelf stacker | Mega Mart stocker |
| districts/farm_town.json | 76 | Grazier | Cattle farmer |
| districts/farm_town.json | 82 | Co-op storeman | Co-op clerk |
| districts/farm_town.json | 85 | Haulier | Livestock hauler |
| gates/gates.json | 6 | Gatekeeper {last} | Gate guard {last} |
| talk/talk.json | 13 | Armed response | SWAT officer |
| npcs/armed_officer.json | 3 | Armed Response Officer | SWAT Officer |
| police/response.json | 9 | local armed response | local SWAT |
| people/evenings.json | 4 | the pub | the bar |
| people/evenings.json | 7 | Chapel | Church |
| people/street_errands.json | 6 | Stands outside the pub | Stands outside the bar |
| people/street_errands.json | 8 | Carries shopping home | Carries groceries home |

## What people say (67)

| File | Line | Now | Better |
|---|---|---|---|
| talk/barks.json | 92 | Alright, {other}? | How's it going, {other}? |
| talk/barks.json | 94 | Hiya, {other}. Lovely weather. | Hey, {other}. Beautiful weather. |
| talk/barks.json | 99 | I'm on the pavement! | I'm on the sidewalk! |
| talk/barks.json | 104 | This is a footpath, mate! | This is a sidewalk, buddy! |
| talk/barks.json | 110 | Bit close, aren't you? | Little close, aren't you? |
| talk/barks.json | 118 | Back again, are we? | Back again, huh? |
| talk/city_life.json | 42 | Keep the footway clear | Keep the sidewalk clear |
| talk/city_life.json | 68 | on wet kerbstone | on wet curbs |
| talk/city_life.json | 197 | Pubs empty out at midnight and A and E fills up by half past. | Bars empty out at midnight and the ER fills up by twelve-thirty. |
| talk/city_life.json | 203 | a week's takings | a week's sales |
| talk/city_life.json | 221 | Float's barely in the till. Small notes if you've got them. | There's hardly any change in the drawer. Small bills if you've got them. |
| talk/city_life.json | 240 | Ovens went on at half three. | Ovens went on at three-thirty. |
| talk/city_life.json | 261 | every rumour | every rumor |
| talk/city_life.json | 269 | at the council offices and somehow the roadworks form | at city hall and somehow the road work form |
| talk/city_life.json | 286 | Book the office. | Call the office. |
| talk/city_life.json | 309 | squint at the docket | squint at the work order |
| talk/city_life.json | 323 | taking an eighteen-tonner round the Circle when four hatchbacks cut | taking an eighteen-wheeler around the Circle when four hatchbacks cut |
| talk/city_life.json | 330 | Timetable says twelve minutes across the bridge. Timetable was | Schedule says twelve minutes across the bridge. Schedule was |
| talk/city_life.json | 337 | turn a tap | turn on a faucet |
| talk/city_life.json | 344 | roll the appliance out | roll the engine out |
| talk/city_life.json | 385 | a saloon car | a sedan |
| talk/city_life.json | 439 | the school run clogs | school drop-off clogs |
| talk/city_life.json | 456 | all round the Circle | all around the Circle |
| talk/city_life.json | 476 | go round! | go around! |
| talk/city_life.json | 490 | my last pint | my last beer |
| talk/city_life.json | 535 | burnt-out shell | burned-out shell |
| talk/oxgate_and_commuters.json | 20 | off the paddocks. Beasts don't care | off the pastures. Cattle don't care |
| talk/oxgate_and_commuters.json | 32 | Oilskin's soaked | Slicker's soaked |
| talk/oxgate_and_commuters.json | 49 | round Yard End | around Yard End |
| talk/oxgate_and_commuters.json | 145 | Fencing wire | Fence wire |
| talk/oxgate_and_commuters.json | 175 | reversing trailers | trailers backing up |
| talk/oxgate_and_commuters.json | 199 | Stock float down to the west docks at dawn, fertiliser pallets | Stock trailer down to the west docks at dawn, fertilizer pallets |
| talk/oxgate_and_commuters.json | 207 | a dry-stone wall | a stone wall |
| talk/oxgate_and_commuters.json | 226 | out here, mate. | out here, buddy. |
| talk/oxgate_and_commuters.json | 260 | Ward corridor's quiet | Ward's quiet |
| talk/oxgate_and_commuters.json | 269 | under theatre lights | under operating room lights |
| talk/oxgate_and_commuters.json | 321 | cold chips | cold fries |
| talk/oxgate_and_commuters.json | 332 | Last bell rang twenty minutes ago | Last call was twenty minutes ago |
| talk/regional_talk.json | 20 | Pint at The Plug and Feather | A beer at The Plug and Feather |
| talk/regional_talk.json | 96 | loitering round the Tower forecourt | loitering around the Tower plaza |
| talk/regional_talk.json | 105 | Smile for the till cameras, stack the aisles | Smile for the register cameras, stock the aisles |
| talk/talk.json | 30 | Can't stop long. | Can't stay long. |
| talk/talk.json | 32 | New round here? | New around here? |
| talk/talk.json | 41 | does a decent bun | makes a decent cinnamon roll |
| talk/talk.json | 45 | You made me jump. | You scared me. |
| talk/talk.json | 53 | Brilliant idea. | Great idea. |
| talk/talk.json | 59 | People round here | People around here |
| talk/talk.json | 70 | I'm up the wrong end of the day. | I'm on the wrong end of the day. |
| talk/talk.json | 75 | get on fine | get along fine |
| talk/talk.json | 80 | Have a look round. | Take a look around. |
| talk/talk.json | 83 | Nothing for sale yet, mind. Stock's late. | Nothing for sale yet, though. The delivery's late. |
| talk/talk.json | 84 | Civilians keep back, please. | Civilians, stay back, please. |
| people/street_words.json | 11 | Whole pavement | Whole sidewalk |
| people/street_words.json | 12 | Mind your shoulders! | Watch your shoulders! |
| people/street_words.json | 13 | Steady on! | Take it easy! |
| people/street_words.json | 20 | Slow down on the flags! | Slow down on the sidewalk! |
| people/street_words.json | 22 | Walk round, not through! | Walk around, not through! |
| people/bumps.json | 15 | Oi! | Hey, pal! |
| gates/gates.json | 8 | Or get taken on: the works bus brings the shifts in from the green at twenty to six | Or get hired: the plant bus brings the shifts in from the green at twenty till six |
| gates/gates.json | 34 | past the gate, mind: | past the gate, though: |
| gates/gates.json | 40 | is round the front | is around front |
| cinemas/test_cinema.json | 36 | we're going. | we're leaving. |
| cinemas/test_cinema.json | 38 | Mind the step. | Watch your step. |
| diners/test_bar.json | 13 | Pint of Lager | Draft Beer |
| diners/test_bar.json | 18 | Whisky | Whiskey |
| guitars/test_guitar.json | 26 | Go on, give it a go. | Go ahead, give it a try. |
| guitars/test_guitar.json | 28 | That stays in the shop. | That stays in the store. |

## Place names on the F3 line (8)

Testers see these, and so does anyone who presses F3.

| File | Line | Now | Better |
|---|---|---|---|
| blocks/air_carpark.json | 2 | Airport Car Park | Airport Parking |
| blocks/estate.json | 2 | Estate | Housing Project |
| blocks/filling_station.json | 2 | Filling Station | Gas Station |
| blocks/retail.json | 2 | Retail Park | Shopping Center |
| blocks/sports_ground.json | 2 | Sports Ground | Ball Fields |
| blocks/terrace.json | 2 | Terrace | Row Houses |
| blocks/works.json | 2 | Works | Factory |
| blocks/moor.json | 8 | Moor | Uplands |

## Needs code, not a word

- **Meters on screen**: the map's distances and scale bar (`core/map_view.gd` 742, 874, 875, 884) and the race's distance left (`scripts/races.gd` 338). The person card's are already in item 657. Feet, and miles from about 1,000 feet.
- **The 24-hour clock**: `core/home_bed.gd` 162, `core/photo_mode.gd` 462, `core/play_info.gd` 275, `core/title_desktop.gd` 412, `scripts/cinema.gd` 85, and the bank's "opens at 9:00". The help lines of `rules/town_hours.json` and `rules/traffic.json` say "08 and 17" and "13:00". Americans read 7:30 PM.
- **The date**: `core/calendar.gd` 50 writes "1 June 2030". It should be "June 1, 2030". `rules/start_year.json` line 3 says it the old way too.

## Seen by nobody today

The game never puts these on screen, so they can wait: the stories in `lore/city.json` and `lore/streets.json` (railway, gaol, estates, favoured, armoury), the founders' stories in `brands/` ("a penny a litre", "home for tea"), the titles inside block scenes ("lorry yard", "car park"), the trades in `shopfronts/families.json`, and `figures/sedan.json` ("Saloon car"). They would show the day someone builds a use for them.

## Left alone on purpose

- **"The ring" and "ring road"**: walaby says it himself.
- **"The flats"** in Oxgate: river flats, the low ground. That is American.
- **Fire engine, metro, ferry, "till" for until**: all American.
- **Place names**: Old Hole Halt, Drove Road, Yards, the Plug and Feather, the four Bars. Changing a name is walaby's to say.
- **People's names**, settled by district.

## One mistake found on the way

`ui/desktop_icons.json` line 39 calls it Claude Radio 91.7. The station and both its billboards say 103.5.

## Not checked

- What the radio's hosts say aloud, and the lettering inside painted pictures other than the 40 billboards and posters.
- The five new Oxgate places: none is pushed yet.
- Tests that look for the old words. `tools/megacorp_jobs.gd` 211 names "Mega Mart late tills", and `tools/oxgate_folk.gd` names the Grazier (115) and the Co-op storeman (170).
- The better words are my choice, not walaby's.
