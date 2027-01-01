# Who polices which town?

For one to three stars, I’d give Port Accord, Damhead and Oxgate their own police. The county sheriff would cover the other three towns and the roads between them. The sheriff’s main office would be in Damhead, the county seat. Tolvermill would have a deputy on patrol in town.

Megacorp’s guards would handle trespass at Wendwater Laboratories. In West Ox, the army would guard the bridge checkpoint, the base and the strip along the wall. The sheriff would answer calls on the town’s streets. [Wendwater](towns/nw_spec.md#L29) · [West Ox](towns/west_ox_spec.md#L73)

## First response

Times are proposed driving times in seconds at **one / two / three stars**, from the starting point to the example call. At one and two stars the first vehicle is a police car. At three it’s an armed response van. Deputies would use the same vehicles. The county cruiser comes at four stars. [Response ladder](../mods/base/police/response.json)

| Place | Who answers | Where they set out from | First vehicle | What they drive | Why it fits |
|---|---|---|---|---|---|
| Port Accord | City police | Headquarters in the Statehouse Quarter | 13 / 10 / 8 sec | Car / van | Two blocks down the west side of the Plat |
| Tolvermill | County sheriff | Deputy on the north end of the mill street | 13 / 10 / 8 sec | Car / van | One patrol can cover the two-block street |
| Damhead | Town police | Lake Road roundabout | 50 / 40 / 31 sec | Car / van | Half a mile south through the county seat |
| Stanehollow | County sheriff | Quarry Road junction with the east-west mile road | 56 / 45 / 35 sec | Car / van | A deputy can cover the quarry approach and the town |
| Oxgate | Oxgate police | Downtown station, one block from the green | 25 / 20 / 15 sec | Car / van | Four blocks west along Main |
| West Ox | County sheriff | West end of the bridge | 69 / 55 / 42 sec | Car / van | The only crossing leads straight to the west road |
| Open country and highways | County sheriff | Patrol on the northern mile road | 100 / 80 / 62 sec | Car / van | A call one mile away can leave a long stretch of empty road |

For West Ox, the map’s `west_ox_main` runs 3,609 feet from the bridge to the west road. At one star, 3,609 feet ÷ 52.5 feet per second = **69 seconds**. The other speeds are 65.6 and 85.3 feet per second. These estimates assume a clear run. Today dispatch can pick up a nearby patrol or put a unit on a road near the player. [Map](../mods/base/maps/region.json) · [Chase speeds](../mods/base/police/response.json) · [Dispatch](../mods/base/scripts/police.gd#L1413)

## What stands today

Squares are `[x, z]`. The map’s `K` marks the city station. Oxgate’s station is inside a county block. The map check covers the grid and individual blocks in `mods/base/maps/region.json`. [Grid and block list](../mods/base/maps/region.json#L15)

| Place | Station or sheriff’s office and waiting cars | Source |
|---|---|---|
| Port Accord | Police station `[-6, -7]`, four police cars | `region.json` lines 15–16, `mods/base/blocks/police_station.tscn` lines 106–124 |
| Tolvermill | nothing there yet | `region.json` grid and blocks around `[-64, -67]` |
| Damhead | nothing there yet | `region.json` blocks in `[75..99, -81..-31]`, `docs/towns/damhead.md` line 33 |
| Stanehollow | nothing there yet | `region.json` blocks in `[68..79, 49..57]`, `docs/towns/stanehollow_spec.md` lines 5–15 |
| Oxgate | Police station `[-75, 81]`, three police cars | `region.json` square `[-75, 81]`, `mods/base/blocks/oxgate_county_75_81.tscn` lines 79, 332, 337 and 347 |
| West Ox | nothing there yet | `region.json` grid and blocks west of the bridge at `[-86, 79]` |
| Open country and highways | nothing there yet | `region.json` lines 15–16 and the full `cells` list |

The older Oxgate plan says the town had no station, then puts one on the downtown drawing. The newer map and block scene show it standing. The sheriff’s parking space in the plan is the only county provision I could identify there. [Oxgate plan](towns/oxgate.md#L263) · [Downtown plan](towns/oxgate_slice.md#L60)

## Three calls for walaby

1. Should Damhead have its own police or share the sheriff’s office? **I’d pick town police** so deputies can stay out on the mile roads.
2. Should Stanehollow have its own police or share a deputy with the quarry roads? **I’d pick the deputy** for a town this small.
3. Should West Ox get a deputy at the bridge or wait for a deputy from Oxgate? **I’d pick the bridge** so a closed checkpoint can’t cut off help.

