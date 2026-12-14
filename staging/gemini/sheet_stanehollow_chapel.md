# Building Sheet: `stanehollow_chapel` (Stanehollow Chapel)

## Chosen
- **Block**: `base:stanehollow_chapel` (`mods/base/blocks/stanehollow_chapel.tscn`, north-east corner of Stanehollow Cross).
- **Models**: `stone_chapel.glb` (`art/stanehollow_chapel.py`, `11 × 17 m` plain grey quarry-stone chapel, open walk-in front doorway `1.8 × 2.8 m`, date stone `1826` over the door, round gable window, flagged aisle, two blocks of eight pews, raised platform and pulpit, plain cloth-draped table before it), `stone_manse.glb` (`9 × 8 m` two-storey minister's house to the east with walled garden), and `headstones.glb` (walled graveyard north of the chapel with five rows of headstones, two chest tombs, west gateposts `GravesGate`, and south stile `GravesStile`).
- **Canonical landmark**: holds the famous backs-turned Merrock brothers' graves (Wyn and Halden Merrock at opposite ends of their father's plot, `mods/base/lore/city.md`).
- **Currency**: omitted / relative only; no real-world brands or people.

---

## Why it is here (Star Trek V)

Quarrymen put up Stanehollow Chapel in 1826 on the north-east corner of the Cross — donating Sunday labour and cut stone that was too veined for city facades — so they would not have to walk six miles down Quarry Road to Port Accord for weddings, burials, and hymns. It stays open and warm in 2030 on an odd blend of parish loyalty and stone-family habit: the chapel's small endowment still receives an annual upkeep cheque from Merrock House (and, quietly, a matching cheque from Megacorp's city office because Halden Merrock is buried in the yard), while retirees, quarry widows, and Station Street choirs fill the pews for Sunday morning service and the `18:30–20:00` weeknight meetings already scheduled in `mods/base/people/evenings.json`.

---

## Who works here

Rows in the exact form of `mods/base/people/jobs.json` (fitting `mods/base/hours/` and `mods/base/people/evenings.json`):

```json
[
  { "name": "Minister", "at": ["base:stanehollow_chapel"], "share": 1, "hours": [8, 20.5] },
  { "name": "Sexton", "at": ["base:stanehollow_chapel"], "share": 1, "hours": [7, 15] }
]
```

*(The minister conducts funerals, visits cottages along Station Street, and holds the 18:30–20:00 evening service or choir practice; the sexton scythes the grass between the headstones, oils the iron latch on `GravesGate`, sweeps quarry grit off the chapel flags, and keeps the Merrock chest tombs free of lichen.)*

---

## Who lives here

Rows in the exact form of `mods/base/people/homes.json`:

```json
[
  { "name": "The Manse (Stanehollow Chapel)", "at": ["base:stanehollow_chapel"], "share": 1 }
]
```

- **The Manse (`stone_manse.glb`)**: **Reverend Owen Cragg** and his sister, who grows runner beans behind the dry-stone wall by `GardenBarrel` and `GardenTable` and lets the choir rehearse around her kitchen stove in January when the chapel flags are freezing.

---

## Three things a player can use

In the form of `docs/objects.md`:

1. **The two Merrock headstones & chest tombs (`headstones.glb`)**
   - **Where**: inside the walled graveyard north of the chapel (`(-27.5, 0, 2.5)` in `stanehollow_chapel.tscn`, reached through `GravesGate` off the west lane or over `GravesStile` behind the chapel), along the flagged middle path beside the two chest tombs (`TOMBS = [(-3.5, 8.6), (4.0, 8.6)]`).
   - **When used**: read the weathered inscriptions — Ancel Merrock's stone in the centre, with Wyn Merrock's headstone facing east toward the quarry pit and Halden Merrock's facing west toward Port Accord, backs turned to each other forever — plus a fresh wreath on one end and an identical city-florist wreath laid deliberately on the opposite end.
   - **Before You, After You**: before you arrive on a weekday afternoon, a city visitor in a neat office coat stands by Halden's stone taking a phone photograph; after you step away, the sexton walks past with shears and mutters that both wreaths came from the same greenhouse in Lowside anyway.

2. **The timber pulpit & communion table**
   - **Where**: at the north end of the walk-in chapel nave (`PLATFORM = (0.0, -15.1, 6.0, 2.0, 0.5)` and `TABLE_Z = -13.0` in `stone_chapel.glb`), facing back down the central aisle between the sixteen pews.
   - **When used**: inspect the open service ledger and cloth-draped table (lists Sunday hymn numbers, next Saturday's quarry memorial, and a brass collection plate with a handful of loose coins) or step behind the pulpit rail to ring the small handbell kept on the shelf — making the boarded `6.4 m` ceiling echo cleanly across the empty room.
   - **Before You, After You**: before you arrive at dusk, the minister stands at the table stacking hymnals before the 18:30 evening crowd arrives; after you leave, a regular from the Cross slips into the back pew, sets a wool cap on the boards, and sits quietly for twenty minutes.

3. **The Cross-side chapel bench (`FrontBench`)**
   - **Where**: out on the flags between the chapel gable and the Manse (`(-21.0, 0.45, 37.0)` in `stanehollow_chapel.tscn`), under the glow of `LampCross`.
   - **When used**: sit to rest and watch Stanehollow Cross settle down at twilight — hearing the chapel choir drift through the open `1.8 m` double doorway while the Plug and Feather's door glows amber straight across the lane.
   - **Before You, After You**: before you arrive, two older women in headscarves sit comparing notes from the Co-op before walking in for 18:30 hymn practice; after you stand up, the sexton sets a watering can down by the bench leg while he locks the Manse garden gate.

---

## What people say

Four lines for each job, in the form of `mods/base/talk/` (One Note Different):

```json
{
  "jobs": {
    "Minister": [
      "The doors stay unlatched from seven to eight. If a quarryman wants five minutes out of the wind, he shouldn't need a key.",
      "People drive all the way from Port Accord to see two brothers turning their backs in stone. I tell them half the families in the parish do it alive.",
      "Choir's at half six on Thursdays — louder than usual if the Old Hole motor club is tuning up in the pit.",
      "Mind the middle pew on the east side; the bench end's been loose since the flood of forty-seven."
    ],
    "Sexton": [
      "Every time Megacorp sends a gardener out to clean Halden's stone, Wyn's grandson sends a mason over to scrub Wyn's twice as bright.",
      "Dry-stone wall keeps the sheep out of the graves, mostly. If you come over the south stile, don't kick the capstones.",
      "Limestone dust settles in the lettering faster than moss does. Give it ten years and half the dates look blank.",
      "Don't park across the west gateposts — if the hearse has to reverse down from Station Street, everybody hears about it."
    ]
  }
}
```

---

## Its sign

- **Name over the door**: **STANEHOLLOW CHAPEL — 1826** (carved directly into the `1.2 × 0.6 m` dressed quarry-stone date tablet above the open front doorway lintel at `y = 3.9 m`, accompanied by a small painted notice board set beside the east jamb).
- **Colours (hex)** (matching `art/stanehollow_chapel.py`):
  - Carved date stone & doorway dressings: `#a7a49c` (dressed pale quarry stone)
  - Cut lettering & joints: `#4a4844` (shadowed dark stone)
  - Notice board backing & pews: `#4e3524` (dark oiled oak)
  - Notice lettering & window frames: `#e6e1d4` (warm cream)
  - Wall stone & slate roof: `#8e8c86` grey stone under `#3d4247` dark slate
- **Lettering**: deep V-cut Roman capitals chiseled straight into the pale dressed lintel stone (unpainted, darkened only by moor weather and quarry soot), with a plain glass-fronted dark oak board beside the step holding removable cream plastic letters for service times.

---

## What a player will try (the What If rule)

1. **Mounting the pulpit (`PLATFORM`) to shout, fire a shot, or jump across the sixteen pew rows**: Stepping behind the pulpit and hitting the handbell or shouting during an evening service stops the choir mid-bar — the minister calmly closes the hymnal and asks if you have an announcement for the parish, while two large quarrymen in the back row stand up and politely steer you back down the aisle; firing a gun inside the stone nave triggers a booming slap-back echo off the `6.4 m` timber ceiling, sends everyone bolting through the open `1.8 m` front doorway, and draws an immediate police call from the Manse.
2. **Trying to drive a motorbike or car straight through the open `1.8 × 2.8 m` front doorway down the central aisle**: A dirt bike or moped fits easily over the `0.08 m` front step and between the two pew blocks (`PEW_X = ±2.75 m`, leaving a clear `2.0 m` central aisle!) right up to the communion table — raising clouds of dust off the stone flags and making the sexton sprint in waving a grass hook — while a standard car clips both dressed stone jambs (`stone_light`) cleanly and jams nose-first in the porch.
3. **Climbing onto the Merrock chest tombs (`TOMBS`) or trying to push over a headstone in `headstones.glb`**: Every stone is solid quarry slab sunk half a metre deep (`solid=True`), so kicking or bumping them hurts your shin and won't topple them; climbing onto Wyn or Halden Merrock's chest tomb while the sexton or a parishioner is watching triggers a sharp *"Get off the dead, you daft beggar"* and costs you local goodwill at both the Chapel and the Plug and Feather across the Cross.

Next: staging/gemini/sheet_stanehollow_farm.md.
