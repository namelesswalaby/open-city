# Fights, police, crowds and things that break, measured

What older city games put in their rule files, read from copies walaby owns, on 2026-12-22, and held against our own data files as they stood at 4811b50bd.

Files were read where they sit. Nothing was copied, converted or added to the project, and no lock was broken. Nothing here has been tried in our game, and no game was started.

**How to read it.** Plain numbers are read from the files. **[P]** is published by others. **[I]** is our inference. "a / b / c" means the low tenth, the middle and the high tenth.

## The short answer

- **The biggest gap is things that give way.** In San Andreas about **15,200 of the 40,000 things placed on the map (38%)** move or break when hit: lamp posts, traffic lights, fences, bins, benches, small trees. In ours, 3 of 26 kinds of street furniture do, and lamp posts and traffic lights never do. A car that hits one stops.
- **Drivers ignore guns.** Our people on foot answer a shot by their nerve. A driver in traffic answers being rammed and nothing else. San Andreas's drivers speed off, jump out and run, or get out and fight.
- **Our people and police are ahead.** They have more kinds of answer, a memory, wounds and a deeper chase than any of these files. More of either is not where the next hour should go.
- **We don't need bigger crowds.** San Andreas never has more than **20 people and 18 cars** about at once. We allow 60 people before the district's share.

## Which edition each game is

| Game | Read? |
|---|---|
| San Andreas, original PC game | Yes: weapons, blows, tempers, reactions, crowds, breakable things, every placement |
| GTA III, original PC game | Yes: weapons, blows, tempers, breakable things |
| Bully: Scholarship Edition | Yes: tempers, how groups feel about each other, crowds, breakable things. Its scripts are compiled, and only their names were seen. |
| Left 4 Dead 2 | Yes: weapons, materials, loose things in 26 maps |
| Fallout: New Vegas | Yes: fight settings |
| Door Kickers | Yes: how armed people aim and what they hear |
| 7 Days to Die | Yes: material strengths |
| Teardown | Plain scripts only. Its locked files were left alone. |
| Sleeping Dogs, Watch Dogs 2 | Opened, but the fight and police numbers sit in unlabeled tables. Not read, and not guessed at. |
| GTA IV | No longer installed. GTA V and Red Dead Redemption are locked. |

## Things that break

| | Number |
|---|---|
| San Andreas: things placed, without the far copies | 40,016 |
| of those, come loose when hit, most of them breaking too | 14,873 |
| of those, only break where they stand | 345 |
| San Andreas: kinds in its list of objects | 995, of which 315 change, smash or break |
| GTA III: the same | 168 kinds, of which 31 do |
| Bully: kinds with a strength of their own | 324. The commonest strength is 20, about one good blow. |
| Bully: kinds that count as vandalism | 46 |
| Left 4 Dead 2: loose things in a map | 33 / 230 / 314 |

- **They are told how, not just whether.** San Andreas says for each kind how hard a push uproots it, whether it swaps to a damaged model, smashes or splits, whether a bullet can do it, and which puff of dust to play.
- **Glass goes at a touch.** Left 4 Dead 2 and 7 Days to Die both give a window a strength of **1**. Ours already breaks from one bullet.
- **Strength by material.** In 7 Days to Die: cloth 5, wood 200, metal 300, brick 1,200, concrete 2,500, steel 7,000. The spread is the lesson, not the numbers.
- **Small rubble is cleared by looking away.** One Teardown script removes a broken piece once it is small, still, and more than 20 m from the camera.

**Ours.** `fence`, `fencerow` and `marker_post` have a `breaks` record. `sign`, `hydrant`, `bin`, `post_box`, `bench`, `bus_shelter`, `ticket_machine` and `telegraph_pole` are solid and permanent. Of 29 loose props, only the crate and the window glass can break. The rest get pushed around whatever hits them. Lamp posts and traffic lights are built as one shared solid body for a whole square or the whole map, so one post cannot fall by itself today.

## How people react

San Andreas sorts everyone into three tempers and rolls dice for each event. Shares when **the player** does it:

| Event | Timid | Ordinary | Tough |
|---|---|---|---|
| Hit or hurt | run, always | fight 60, run 40 | fight, always |
| Pulled out of their car | run, always | run 75, **take the car back 15**, fight 10 | fight 75, take it back 25 |
| Their car is shot | speed off 35, get out and run 35, nothing 30 | speed off 75, nothing 25 | get out and fight half the time |
| Their car is rammed | drive off half the time | ignore, flee, rage or run you down | rage, or run you down |
| A shot nearby, while driving | speed off | speed off | not set |
| A body in the street | look 60, run 30 | look 70, run 20 | look 50, ignore 30 |

- **Temper is a number per kind of person.** Across 42 kinds, fear runs 20 / 35 / 65 and temper 20 / 50 / 65 out of 100. An old lady hits at 0.3 strength and takes triple harm.
- **Bully sees less than you would think.** Nearly everyone sees 100 degrees wide and only **12 m** ahead, against 25 m for our crime witness.
- **Running far.** New Vegas's people run about 71 m outdoors and 43 m indoors [I, at 70 of its units a meter].

**Ours** has the shot, the blow, the gun pointed at you, the hurt friend, the body found, moods and grudges. The missing column is **the driver**. A shot is told only to people on foot (`core/combat.gd`, `hear_shot`), and a traffic car has nobody aboard to hear it. The driver becomes a person when pulled out. `docs/people.md` already lists a driver at gunpoint as its job 10.

## How many people

San Andreas sets a limit by district and hour, never more than 20 people and 18 cars:

| | People | Cars |
|---|---|---|
| Noon | 4 / 15 / 20 | 5 / 14 / 15 |
| Midnight | 2 / 6 / 18 | 3 / 12 / 12 |
| Business district, noon and midnight | 20, then 3 | 18, then 9 |

**The change is the lesson**: the office district loses 85% of its people at night, and half its cars. Bully asks for 7 people outdoors by day and 2 at curfew.

## Police

| Level | San Andreas, points needed [P] | San Andreas sends [P] | Ours, heat | Ours sends |
|---|---|---|---|---|
| 1 | 50 | - | 1 | 2 officers in 1 car |
| 2 | 180 | 3 on foot, 1 to 2 cars | 2 | 4 in 2 |
| 3 | 550 | 4, 2 cars, roadblocks | 6 | 12 in 3, roadblocks |
| 4 | 1,200 | 6, 1 to 2 cars, helicopter | 12 | 12 in 4, helicopter |
| 5 | 2,400 | 8, federal agents | 20 | 20 in 5 |
| 6 | 4,600 | the army | 30 | 24 in 6 |

- **Ours jumps early.** Shooting somebody is 30 points there, so level 2 takes about six. Ours reaches level 2 with **one seen murder**. That is a choice, not a fault, but it leaves little room between a scuffle and a manhunt.
- **Ours sends about three times as many officers at level 3 and above.** If a chase is slow to run, the older game got by with four to eight.
- Published pages describe the later games' search areas but give no figures we could trust.

## Fights and weapons

| | San Andreas | Left 4 Dead 2 | Ours |
|---|---|---|---|
| Fist | 6, 9, 15; reach 1.6 m | - | 15; reach 2.4 m |
| Bat | 18, 18, 25 | - | 28; reach 2.9 m |
| Knife | 10, 10, 25 | - | 22 |
| Pistol | 25; 35 m | 36 | 25; 80 m |
| Shotgun | 10 a pellet; 40 m | 25 to 31, 8 to 10 pellets | 11, 8 pellets; 35 m |
| Machine pistol | 20; 35 m | 20 | 17; 110 m |
| Rifle | 30; 70 m | 33 to 58 | none |

- **The third blow is the reward**: about 2.5 times the first with fists in San Andreas. Every blow lands 0.2 to 0.5 seconds after it starts, and the next can follow after 0.5 to 0.9 [I, at 30 frames a second].
- **Hurt legs.** One bad leg leaves 85% of a person's speed in New Vegas and two leave 75%. Ours can take 65% away, which is far harsher.
- **Hesitation is what makes gunmen fair.** In Door Kickers a suspect takes 0.4 to 1 second to aim, and longer the farther away you are. Trained police take 0.2 to 1.1.
- **Bullets fade.** Left 4 Dead 2's pistols and shotguns lose a quarter to a third of their harm every 13 m or so, and rifles only 3%. Our shotgun already fades, from full at 6 m to 40% at 30 m. Our pistol and machine pistol do not: a pistol does its full 25 at 80 m.

## What to do, in order

Each is small and mostly data, and none is a new vehicle, weapon or building. The stage lock still covers new features, so whether to start is for walaby and Dave.

1. **Let one road sign go down.** `sign.json` needs only a `breaks` record, as `marker_post.json` has. Try it on one street, then drive into it at 10, 20 and 40 mph. Look for a car that keeps most of its speed and a sign that visibly goes.
2. **Then bins, post boxes, hydrants and benches**, one kind at a time. Check first what a separate body for each costs in a full square, since only breakable things get one.
3. **Drivers answer a shot.** Three answers by temper: speed off, get out and run, or sit and duck. The passing cars become part of the scene.
4. **Lamp posts and traffic lights.** Worth the most to a chase, and the most work: each post must become its own body, its light must go out, and guests must see it fall.
5. **Give loose furniture a strength by material**, so a bat does something to a chair.
6. **Some drivers take their car back.** San Andreas does it 15 to 25 times in 100.

A thing that has been knocked down must come back, or a busy street empties. Restore it when nobody can see it.

## Not checked

- Nothing was tried in our game. The gaps in ours come from reading code and data, not from play.
- The speed at which San Andreas's posts uproot. Its file gives a force in its own units, and we did not turn that into miles an hour.
- Fight and police numbers in Sleeping Dogs and Watch Dogs 2, and everything in GTA IV, GTA V and Red Dead Redemption.
- The columns in San Andreas's reaction files are read by the modders' published key [P]. Some rows do not add up to 100, so treat the shares as weights.
- What our own drivers do after being pulled out, beyond running for the pavement.
- What a separate body for every street thing would cost.

**Published sources [P]**: [wanted levels](https://gtamods.com/wiki/Wanted_level), [reaction file layout](https://gtamods.com/wiki/.ped), [task names](https://gtamods.com/wiki/Task_IDs_(GTA_SA)), [what San Andreas sends at each level](https://gta.wiki/wiki/Wanted_Level_in_GTA_San_Andreas).
