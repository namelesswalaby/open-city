# North Arrivals · A06 · 573

[Release](../../../pictures/studio573/room.png) · [Kestrel bays](../../../pictures/studio573/gallery.png) · [Pickup window](../../../pictures/studio573/pickup.png) · [After dark](../../../pictures/studio573/wet.png) · [Whole site](../../../pictures/studio573/high.png)

**Play a fresh arrival without changing your save**

    godot --path . -- --solo --map=base:region --north-arrivals

In a normal region game the host checks each player's mark before choosing the start. First visit, walk out under the canopy and turn left to find your numbered Kestrel. A friend's pickup is straight ahead, then right into the hall. Use the phone to put a request on screen in this game. Stand near the release counter to check your key.

The key belongs to this identity in this saved world. Only taking the wheel of your assigned car spends it. Leave without collecting it and you can return to the desk for another bay. An occupied bay, a full row or a missing example car mod leaves the entitlement pending. After collection there is no free replacement. A visitor sharing an active mark cannot collect on that mark. Existing players keep their usual start, including homes.

## On the ground

Country north east, X 7 through 10, Z −104 through −96 inclusive. Add −10,450 to the local Z below. The private A06 study uses metres. The editable in-game layout is in [north_station.gd](../../../mods/base/ways/north_station.gd) and the map records come from [north_arrivals.py](../../../tools/north_arrivals.py).

| Place | X | Local Z | Use |
| --- | ---: | ---: | --- |
| North range | 750–848 | 45–98 | Separate closed transfer and intake doors. The west court sits at 28 m and the public floor at 29.5 m. |
| Release | 830–848 | 82–98 | First standing spot at 843, 92. Luggage, key desk and open door to the south. |
| Gallery | 841–845 | 98–179 | Walk to the cars or turn west at 147 for pickup. |
| Motor pool | 853 | 106–174 | Eighteen pull-through bays at 4 m pitch, east-facing. South exit at X 866. |
| Pickup | 821.5–839.5 | 145–169 | Five seats and a phone. Window by a 4 × 7 m stop with a 2 m striped aisle. |
| West loop | 755–811 | 102–260 | Enter up the east leg, circle the trees, leave down the west leg. |
| Crossing | 806 | 317 | The exit stops at the walk and yields to the visitor road before turning south. |
| Country road | 950 | 800 | Turn west over the Spine. South at X −50, east at Z −8050, southbound ramp, right for the Plat. |

The station is for people. Only the public side is playable indoors. Court transfer is separate from release. There is no public crossing to the outside. This pass adds no simulated screening, sentencing, wildlife intake or staffed interior.

Route references from the study include [MUTCD Part 2](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/Chapter2b.pdf) §2B.04 and [the full manual](https://mutcd.fhwa.dot.gov/pdfs/11th_Edition/mutcd11thedition.pdf) §2D.36, Figure 2D-9, §3B.19 and §§3C.03–05. Use the [Guide for Roundabouts](https://www.nationalacademies.org/publications/27069) for vehicle paths, [R302 and R304](https://www.access-board.gov/prowag/technical.html) for walking routes and [§503](https://www.access-board.gov/ada/guides/chapter-5-passenger-loading-zones/) for the aisle. The one-way loop is private paving. Signs use simplified game lettering. The flush path ends at the country road verge.

## Reproduce

After the regular load check, run these from the project root with no game open.

    python3 tools/check_ways.py
    python3 tools/check_north_arrivals.py --trip
    python3 tools/check_north_arrivals.py --pair
    godot --path . --resolution 1920x1080 --quit-after 14000 -- --host --port=27573 --map=base:region --seed=573 --shots --views=res://staging/chatgpt/north_arrivals/views.json --out=north
    godot --path . --resolution 1920x1080 --quit-after 5000 -- --solo --map=base:region --north-check --north-profile

The trip uses steering and pedal inputs from bay 01 to the Plat. It resets to the gallery for the indoor walk, then stages a van on the visitor approach and drives both halves of the loop. Traffic and wandering pedestrians are off. The pair test uses two local processes and the same isolated world across both runs. The profile compares three visibility settings at each of two fixed cameras. Live frame time includes the display cap. A GPU timer that returns zero is unavailable.

## Studio check · December 16

At 1920 × 1080 the release view averaged 393 draw calls with the station hidden, 518 with the buildings and 746 with the parked row. Overhead the same readings were 498, 516 and 596. Full views averaged 16.67 and 16.69 ms per frame at the display cap. The GPU timer was unavailable. Only assigned cars run as individual vehicles. The others share their mesh and retain solid parking spaces.
