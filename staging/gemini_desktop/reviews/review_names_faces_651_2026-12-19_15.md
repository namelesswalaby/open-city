# Antagonistic Code Review — Round 15: Pre-Build Design Audit of `NOW.md` Item `651` (*"A name that fits the face"*)

*Rule 6 Execution Notice: Godot was **not** run during this audit (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and data at `main` (`f87cb722f`), `[MODELED]` from deterministic selection paths, or marked `[UNCHECKED]` where visual inspection of `.glb` meshes is required.*

**Single Question Audited (`USE_6_review.md` §2 — Pre-Build `[opus medium]` Design in `NOW.md`):** Will the 3-step mend specified in `NOW.md:251` item `651` (*"A name that fits the face"*) actually prevent women's names from appearing on bearded/male bodies (and men's names on female bodies) across street walkers, rainy-day crowds, Oxgate residents, drivers, and police rosters?

## Findings (Ordered Worst First)

### R15-1 (P0, `shown`): Item `651`'s premise is inverted — `01..45.json` NEVER attach `person.json` beards; `00.json` (`id == 0`) does, and rain or Oxgate hats force women off `01..45.json` onto bearded `00.json`
- **Evidence:**
  - `NOW.md:251` states: *"People.describe (`core/people.gd`) draws a first name from one flat list... `core/figure.gd` draws the body from 45 models in `mods/base/models/people/`, hair and a beard one in five from `figures/person.json` 'variants'. Nothing ties them, so Opal can have a beard. The mend: (1) PC: look at the 45 bodies and mark each `'reads'`: `'man'`, `'woman'` or `'either'`. (2) Split `names.json`... draw the name from the list that fits the body. (3) Beards only on bodies marked man."* `[READ NOW.md:251]`
  - In `core/human_geometry.gd:78-81`, `person.json` `"hair"` and `"beard"` variants (`mods/base/figures/person.json:83-102`, `"beard": [["none", 4], ["beard", 1]]`) are attached **ONLY when `id == 0` (`00.json`)**:
    `if id == 0: for key in ["hair", "beard"]: ...` `[READ core/human_geometry.gd:65-85]`, `[READ mods/base/figures/person.json:83-102]`.
  - None of the 45 street bodies (`id = 1..45`, `mods/base/models/people/01.json..45.json`) ever run the `"beard"` variant roll (any facial hair on `01..45` is baked into that `.glb` mesh) `[READ core/human_geometry.gd:68-81]`, `[READ mods/base/models/people/01.json:1-39]`.
  - Crucially, look at `core/npc.gd:541`:
    `"street_looks": bool(def.get("street_looks", false)) and pieces.is_empty()` `[READ core/npc.gd:535-543]`.
  - Whenever `Clothes.dress` supplies **any** `pieces` — such as `{"hair": "hat"}` in rain or Oxgate's `farm_town.json:88-92` (`"pieces": {"hair": ["hat", 0.8]}` on `80%` of town residents!) — `pieces.is_empty()` becomes **`false`**, flipping `street_looks` to **`false`** `[READ core/npc.gd:523-541]`, `[READ mods/base/districts/farm_town.json:88-93]`!
  - Flipping `street_looks` to `false` forces that pedestrian onto **`id = 0` (`00.json`, the masculine navy-suit base rig with `form = 0.0` at `core/human_rig.gd:50, 59`)** AND enables the `1-in-5` procedural `"beard"` from `person.json` `[READ core/human_rig.gd:50-61]`, `[READ core/human_geometry.gd:78-81]`! The exact same `id = 0` path is also used by every non-`street_looks` NPC in the city: seated car drivers (`CabinRig.build` hardcodes `HumanGeometry.shared(0, ...)` at `core/human_rig.gd:123`), shopkeepers, paramedics, and dockhands `[READ core/human_rig.gd:118-131]`.
  - Therefore, if item `651` only marks `"reads"` on `01.json..45.json` and gates beards on those 45 files, **"Opal with a beard" will continue happening every time it rains, on `80%` of Oxgate women wearing hats, and on every female car driver or shopkeeper!** `[MODELED]`
- **Design Mend Required Before Coding:**
  1. `00.json` (`id == 0`, including `CabinRig` at `core/human_rig.gd:123` and dressed `pieces` outfits at `core/npc.gd:541`) must receive `"reads"` from the resident's `pick` (`who`): when `reads == "woman"`, set `form = 1.0` (`person.json` female proportions) and force `"beard": "none"` in `HumanGeometry.shared(0, ...)` / `CabinRig` `[READ core/human_rig.gd:50-61, 123]`.
  2. Better still, allow `street_looks` bodies (`1..45`) to keep their `style` when `pieces` only adds head/accessory items, or pass `reads` explicitly in `dress` so rain hats do not turn every woman on the street into `00.json`.

### R15-2 (P1, `shown`): Architectural ordering inversion — `People.describe(who)` assigns names for the entire ~3,000-resident census at map startup BEFORE any `Figure` or `NPC` exists
- **Evidence:**
  - Step `(2)` of `NOW.md:251` says: *"draw the name from the list that fits the body."* `[READ NOW.md:251]`
  - In `mods/base/scripts/people.gd:106-109` and `core/people.gd:335-370`, `People.describe(who)` is a pure static census function invoked at map startup (`_census()`) for every resident ID `who` across all homes and workplaces — long before any `NPC` or `Figure` node is spawned, and without knowing whether `who` will later spawn via `pedestrian.json`, `branches_resident.json`, `driver`, or a workplace role `[READ core/people.gd:335-370]`, `[READ mods/base/scripts/people.gd:95-120]`.
  - Meanwhile, `HumanRig.build` picks the street body style via `1 + (Figure.number_for(pick, "street body") % count)` (`count = 45`) `[READ core/human_rig.gd:51]`.
- **Design Mend Required Before Coding:**
  - `People` cannot read `"reads"` off a spawned `Figure`. Instead, `People.learn_map` (or a pure static helper `People.style_of(who: int) -> int` / `People.reads_of(who: int) -> String` `[NEW]`) must compute `1 + (Figure.number_for(who, "street body") % 45)` directly from `mods/base/models/people/%02d.json` metadata at startup, draw `first` from `first_men` / `first_women` accordingly, and pass that same deterministic `reads_of(pick)` into `Figure` / `HumanRig` / `CabinRig` when `id == 0`.

### R15-3 (P1, `shown`): Oxgate's `settlers.people.first` (`farm_town.json:71`) and `rosters.police` (`people.gd:315-330`) bypass `names.json`'s flat `first` list
- **Evidence:**
  - In `core/people.gd:361-363`, district `settlers` override `out["first"]` after the `names.json` pick (`var own_first: Array = ppl.get("first", [])`, setting `out["first"] = str(own_first[...])`) `[READ core/people.gd:358-365]`.
  - `mods/base/districts/farm_town.json:71` defines a single unsplit 20-name array:
    `"first": ["Amos", "Silas", "Joss", "Ruth", "Nell", "Martha", "Wilf", "Gideon", "Hattie", "Caleb", "Tess", "Ezra", "Agnes", "Reuben", "Mabel", "Seth", "Ada", "Eli", "Dora", "Tom"]` (`11` men's names, `9` women's names) `[READ mods/base/districts/farm_town.json:70-73]`.
  - If item `651` only splits `mods/base/people/names.json`, **every Oxgate resident** will bypass the fix (`Ruth`, `Nell`, `Martha`, `Hattie`, `Tess`, `Agnes`, `Mabel`, `Ada`, `Dora` on male street bodies, and `Amos`, `Silas`, `Reuben` on the `24` female `forms` listed in `person.json:59`) `[READ mods/base/figures/person.json:59]`, `[MODELED]`.
  - Conversely, `mods/base/people/names.json:14-19` defines `"rosters": {"police": [...]}` (`64` all-male officer names, matching `DEVLOG.md:74729`), and `People.roster_pick` (`core/people.gd:315-330`) indexes into `first_names` `[READ mods/base/people/names.json:14-19]`, `[READ core/people.gd:315-330]`. When `officer.json` spawns on `00.json`, `roster_pick` must force `reads = "man"` (never female `form = 1.0`) while keeping `first_men` searchable by `roster_pick`.
- **Design Mend Required Before Coding:**
  - Support `"first_men"` / `"first_women"` inside district `settlers.people` (`farm_town.json:71`) as well as `mods/base/people/names.json`, and lock `"police"` roster picks to `reads = "man"`.

### R15-4 (P2, `shown`): Headless `Figure` skips `HumanRig` completely (`core/figure.gd:149`), and `voice_pitch()` (`person.json:106`) ignores `"reads"`
- **Evidence:**
  - `core/figure.gd:149` guards `HumanRig` construction with `if DisplayServer.get_name() != "headless":` `[READ core/figure.gd:148-155]`. Any `--headless` sweep check written for item `651` that spawns NPCs and inspects `npc.figure.human` will read `null` and silently vacuous-pass or fail unless it tests the pure `People` + `HumanGeometry` selection data directly.
  - `core/figure.gd:529-532` computes `voice_pitch()` uniformly across `def.voice.pitch` (`[0.86, 1.2]` in `mods/base/figures/person.json:106`) using `number_for(pick, "voice")` `[READ core/figure.gd:529-532]`, `[READ mods/base/figures/person.json:104-109]`, assigning `0.86x` low baritone hurt/flee grunts to `"woman"` bodies and `1.20x` high pitch to bearded `"man"` bodies.
- **Minimal Design Sketch (`core/people.gd`, `core/human_geometry.gd`, `mods/base/districts/farm_town.json`):**

```diff
--- a/core/human_geometry.gd
+++ b/core/human_geometry.gd
@@ -75,7 +75,7 @@
 	if id == 0:
 		for key in ["hair", "beard"]:
 			var chosen := str(pieces.get(key, _pick(def.get("variants", {}).get(key, []), pick, key)))
+			if key == "beard" and str(pieces.get("reads", "")) == "woman": chosen = "none" # [NEW]
 			for mesh in PieceMesh.build(piece_defs.get(chosen, []), roles, look):
 				out.append(mesh)
```

## What Was Not Checked
- Visual inspection of each of the `45` `.glb` meshes in `art/people/` (`01.glb..45.glb`) to verify which of the `21` non-`forms` indices (`person.json:59` lists `24` indices with `form = 1.0`) have baked-in beards or ambiguous silhouettes `[UNCHECKED]`.
