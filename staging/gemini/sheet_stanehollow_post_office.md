# Building Sheet: `stanehollow_post_office` (Stanehollow Post Office)

## Chosen
- **Block**: `base:stanehollow_shops` (`mods/base/blocks/stanehollow_shops.tscn`, immediately east of the Co-op on the south side of Stanehollow Cross).
- **Model**: `stone_post_office.glb` (`art/stanehollow_works_shops.py`, `7 × 7 m` two-storey grey quarry stone with a west-gable chimney, shut dark-green front door on the east side, one `2.6 m` front display window, red fascia `#a8241e` with cream stripe `#efece2`, and a `1.4 m` tall red square pillar post box at `POST_BOX = (3.4, 0.6)` right by the front step).
- **Interior note**: the door is currently shut in the mesh, so the three usable things work right at the doorstep, window, and pillar box (and double as counter prompts once a walk-in room is added).
- **Currency**: omitted / relative only; no real-world brands or people.

---

## Why it is here (Star Trek V)

Built in 1882 as a quarry clerk's cottage and converted into a sub-post office in 1909 when the Stanehollow Branch began carrying mail sacks up from Port Accord, the little seven-metre stone house still stays open in 2030 because rural pensions, quarry payroll envelopes, and hill-farm parcels cannot survive on a once-a-week courier van alone. The state postal service pays a modest retainer to the sub-postmistress, who makes up the rest by running a parcel drop for the Old Hole motor club's spare car parts and keeping the village's only working public notice window. Because Stanehollow's mobile signal cuts out down in the quarry pit, people still come here to collect registered slips, stamp forms, and drop letters into the red iron box before the 16:30 van pulls out for Port Accord.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (fitting `mods/base/hours/shops.json`):

```json
[
  { "name": "Sub-postmistress", "at": ["base:stanehollow_shops"], "share": 1, "hours": [8.5, 17] },
  { "name": "Rural postman", "at": ["base:stanehollow_shops"], "share": 1, "hours": [6.5, 14] }
]
```

*(The rural postman sorts incoming mail bags off the 06:30 quarry-road van, walks Station Street and the Cross, then takes a battered red-grey van out to `base:stone_farm`, Old Hole Halt, and the moor cottages before finishing at 14:00; the sub-postmistress keeps the counter from 08:30 to 17:00 with a closed blind from 13:00 to 13:30 for lunch.)*

---

## Who lives here

Rows in the exact form of `mods/base/people/homes.json`:

```json
[
  { "name": "Over Stanehollow Post Office", "at": ["base:stanehollow_shops"], "share": 1 }
]
```

- **Upstairs flat** (two small sash windows above the red fascia, heated by the west-gable chimney): the sub-postmistress, **Beryl Maddock**, lives above the counter and knows every pickup on Quarry Road by the sound of its exhaust before it even reaches the Cross.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The red pillar post box**
   - **Where**: standing on the stone flags just east of the front door (`POST_BOX = (3.4, 0.6)` in `stone_post_office.glb`, `0.5 × 1.4 × 0.5 m` in `#a8241e` red with a `#5e1410` dark cap and iron slot at `y = 1.12 m`).
   - **When used**: post a letter, postcard, or unstamped note (drops with a hollow metallic clatter; checking the cast-iron collection plate tells you the next clearance is `16:30 MON–SAT` and shows whether the afternoon van has already been).
   - **Before You, After You**: before you arrive at 16:25, the rural postman or sub-postmistress stands unlocking the box with a brass key and tipping envelopes into a canvas sack; after you drop something in, the slot flap clanks shut loudly enough to make Beryl glance down from the upstairs sash if it is after five.

2. **The display window & brass counter bell**
   - **Where**: the `2.6 m` ground-floor front window (`PO_WINDOW = (-1.2, 2.6)`) and the small tarnished brass bell-push on the dressed stone jamb beside the shut green door (`PO_DOOR_X = 2.0`).
   - **When used**: read the pinned village cards behind the glass — lost sheepdogs off the moor, Saturday Old Hole heat times, Quarrymen's Institute jumble dates, and a faded notice warning that Megacorp surveyors are NOT buying Station Street — or ring the bell during open hours to have Beryl crack the door and hand out a waiting parcel or stamp book.
   - **Before You, After You**: before you arrive, a hill farmer stands squinting at the hand-written tractor-parts cards in the glass; after you ring the bell during the 13:00–13:30 lunch half-hour, a paper card (`BACK AT 1:30`) slides decisively across the inside of the pane.

3. **The dressed-stone doorstep & parcel rack**
   - **Where**: on the low stone step in front of the green door (`(2.0, 0.04, 0.2)`), sheltered between the Co-op's bench and the red post box.
   - **When used**: inspect or pick up oversized motor-club parcel cartons left out for pickup (marked with grease-pencil names like `OLD HOLE PIT #4 — DO NOT LEAVE IN RAIN`) or set down a package you are delivering from Port Accord.
   - **Before You, After You**: before you arrive on Thursday mornings, a dusty dirt-track driver hurries over from a flatbed pickup to heave a heavy boxed exhaust off the step; after you leave a package there, the sub-postmistress drags it inside as soon as you turn the corner.

---

## What people say

Four lines for each job, in the form of `mods/base/talk/` (One Note Different):

```json
{
  "jobs": {
    "Sub-postmistress": [
      "Last clearance is four-thirty sharp. If the van's already past the chapel, your letter's sleeping here till morning.",
      "I don't care if it's a carburettor for the Old Hole — if it's over two feet long, wait on the step till I unbolt the latch.",
      "Every parcel from Port Accord arrives twice as dusty as when it left. Quarry Road shakes the tape loose.",
      "Half of Station Street still draws its pension in notes on Tuesday morning, and I'm not changing that for any app."
    ],
    "Rural postman": [
      "Stone Farm's stile is quicker on foot, except the farmer's hound knows the sound of my rubber soles.",
      "Half the letters up Old Hole Halt are parts catalogues and the other half are noise complaints from Damhead.",
      "You try finding a letterbox in a dry-stone wall when the mist comes off the moor at seven.",
      "Merrock House gets three sacks of brown envelopes every Monday, all from the city, and none of them ever say thank you."
    ]
  }
}
```

---

## Its sign

- **Name over the door**: **STANEHOLLOW POST OFFICE** (painted across the `6.6 m` red fascia board at `y = 2.62 m` spanning the display window and the front door).
- **Colours (hex)** (matching `art/stanehollow_works_shops.py`):
  - Fascia & pillar box body: `#a8241e` (signal pillar red)
  - Lettering & fascia stripe: `#efece2` (warm painted cream)
  - Pillar box cap: `#5e1410` (deep oxblood red)
  - Door: `#2f4a3a` (Stanehollow dark bottle green)
  - Slot, hinges & base plate: `#262422` (black cast iron)
- **Lettering**: neat, narrow painted block capitals in `#efece2` cream centred on the `#a8241e` red fascia board above a thin cream rule; a small enamelled white-on-red plate screwed beside the door jamb reads `POST & PARCELS — CLOSED 1–1:30`.

---

## What a player will try (the What If rule)

1. **Ramming or trying to uproot the red pillar post box (`POST_BOX = (3.4, 0.6)`) with a pickup**: The box is cast iron bolted into a deep quarry-stone footing — clipping it at slow speed crumples your bumper with a loud metallic bong and makes Beryl throw open the upstairs sash window to shout your plate number; slamming it hard enough to knock it loose scatters twenty white envelopes across Stanehollow Cross and immediately puts a postal-tampering mark on you because tampering with the mail brings a city patrol out along Quarry Road.
2. **Stuffing rubbish, a fish, or an lit firecracker into the post-box slot (`y = 1.12 m`)**: Dropping trash inside gets a dry click and an angry note taped to the slot the next morning; shoving a firework into the iron slot produces a muffled booming thump, shoots grey smoke out of the letter flap, scorches the paint around `#262422`, and brings both the sub-postmistress and the Co-op butcher out onto the flags immediately.
3. **Spamming the brass door-bell during the 13:00–13:30 lunch break or after 17:00**: The first two rings get no answer; the third gets the `BACK AT 1:30` card slapped against the window glass; keep hammering it and Beryl opens the upstairs sash and tips half a jug of cold teapot water neatly onto the stone step right where you are standing.

Next: staging/gemini/sheet_stanehollow_chapel.md.
