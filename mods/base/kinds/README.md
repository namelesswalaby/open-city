# Kinds: what a thing is, and what a player can do with it

Every loose thing (`props/`) and every pavement or roadside thing (`street/`) gets a **record**,
worked out by a rule, never written by hand for each thing. `core/kinds.gd` works it out; the
design is `docs/objects.md` (sections 2, 3 and 5). In this version nothing in the game reads the
record yet: the jobs after it (sitting, walking into things, carrying by weight, things knocked
loose) will. You can already see what your thing will be: `godot --headless --path . -- --kinds`
prints one line a thing.

## The three layers

Field by field, the first that says wins:

1. **The thing's own file** (`props/x.json`, `street/x.json`). Any field of the record below can be
   written there. Keys the game already used keep their meaning and feed the record: `mass`, `size`
   (and `shape`, `radius`, `height` for a loose thing), `solid` (a street thing's boxes), `health`,
   `fixed: true` (heft `static`), `breakable` (shot `shatter`), `breaks` (car `goes_through`, and its
   `health`), `grabbable: false` (no `carry`, no `pick_up`).
2. **Its kind**, a file in this folder: the one the thing names with `"like": "bench"`, or else the
   one with the thing's own name (`street/bench.json` and `props/bench.json` are both kind `bench`).
   A kind can be `"like"` another, and its fields are laid under its own.
3. **Its material**, `materials/<made_of>.json`: `density`, `shot`, `burned`, `health_per_kg`, `sounds`.
4. **The rule**: the heft kinds (below) by mass, the height against the person
   (`movement/on_foot.json`), seats found from flat tops (`"sit"` in the same file).
5. **The fallback**: made of `plain`, shot `nothing`, burned `nothing`: inert, never wrong loudly.

A mod adds a kind or a material by adding a file of a new name, and replaces one by adding a file of
the same name (the later mod's file wins whole).

## The record

| Field | Values | Meaning |
|---|---|---|
| `kind` | a kind's name, or `""` | Which kind file it took. |
| `made_of` | a material's name | `plain` if nothing says. |
| `mass` | kg | The file's `mass`; a loose thing with none, 10 (as `core/prop.gd`); a fixed thing with none, the volume of its `solid` boxes times its material's `density`. |
| `box` | `[wide, high, deep]` m | Its size, or the bounds of its `solid`. |
| `heft` | `pocket` `light` `armful` `heavy` `car_only` (loose); `anchored` `static` (fixed); `none` (a street thing with no `solid`: walked through); or said by a kind only: `part` `vehicle` `person` | What can move it. |
| `height` | `low` `knee` `waist` `head` `tall` | Its top against the person's step and climb heights. |
| `verbs` | from `step_over` `step_on` `vault` `climb` `push` `pick_up` `carry` `throw` `sit` `open` `enter` `break`, then a mod's own | What a player can do with it. |
| `shot` | `nothing` `shove` `break` `shatter` `burst` | What a bullet or a blow does. |
| `car` | `stops` `shoves` `comes_loose` `goes_through` | What it does to a car that hits it. |
| `pushed` | `no` `kicked` `slides` | What walking into it does. |
| `burned` | `nothing` `scorches` `burns` `explodes` | What fire does. |
| `health` | a number; 0 cannot be broken | The file's `health` (or `breaks.health`), else `health_per_kg` times the mass. |
| `loose_at` | m/s; 0 unless `anchored` | A car this fast knocks it loose. |
| `seats` | a list of `{pos, yaw, any}` | Where a body sits, in the thing's own space (a loose thing's middle is its origin; a street thing's origin is on the ground). The sitter looks along -Z turned by `yaw` (radians, Godot's way); `any: true` when nothing says which way. |

## Keys of a kind (and of a thing's own file)

- `"like": "<kind>"`: take that kind's fields under your own.
- `"made_of": "<material>"`, `"heft"`, `"shot"`, `"car"`, `"pushed"`, `"burned"`, `"health"`,
  `"loose_at"`, `"mass"`: as the record.
- `"verbs"`: a list **adds** verbs (`["open", "enter"]`); an object sets each one on or off
  (`{"climb": false}`).
- `"seats"`: `false` (none); a list of exact places, `[{"pos": [x, y, z], "yaw": 0}]`; or a layout,
  `{"height": 0.45, "each": 0.55, "back": "-z"}`: along its longer side at that height above its
  foot, one every `each` m (or `"count": 1`), the sitter looking away from `back` (`-z`, `+z`, `-x`,
  `+x`), on the middle of its depth, or `"edge": 0.25` m in from the front edge (a bed).
- `"about"`: words for people; not read.

### A heft kind (the rule's rows)

`pocket.json`, `light.json`, `armful.json`, `heavy.json`, `car_only.json`, `anchored.json`,
`static.json` are kinds with a `"when"`: the rule takes, for a thing whose heft nobody said, the
first by `"rank"` whose `when` holds:

- `"loose": true` for things in `props/`, `false` for things in `street/`;
- `"mass_most"`: the mass (or the estimate) at most this many kg;
- `"side_most"`: its longest side at most this many metres.

A row with no bound takes everything left. What the heft does is its `verbs`, `pushed`, `car`,
and for `anchored` `"loose_at": {"base": 3.0, "per_kg": 0.04}` (3 m/s and 0.04 more a kg). To make
everything lighter or heavier, a mod replaces one of these files: `--kinds` shows the result.

## Materials

`materials/<name>.json`: `density` (kg a cubic metre of `solid`: 300 for hollow street furniture,
2600 for stone), `shot`, `burned`, `health_per_kg`, and `sounds`: `hit` (a bullet), `knock` (a body
or a car), `scrape` (dragged), `break`, each a path in the mod. **None of these sound files exists
yet**; a missing file will be silence, not an error, and every one is meant to be swapped for a
recording.

## Seats found from the shape

A thing with no `seats` said gets one wherever a box of its solid has a flat top between
`sit.top` (0.30 and 0.60 m) above its foot, at least `sit.wide` (0.40) by `sit.deep` (0.28), one
every `sit.each` (0.55) along it, each where no higher box of the same thing is over the seat's
point. The sitter looks away from a higher box just behind the top (a back, a shelter's wall);
with none, `any`. Those numbers are the person's, in `movement/on_foot.json`.

## Worked example: a vending machine with only a model and a solid

`mods/mymod/street/vending_machine.json`:

    { "name": "Vending machine", "model": "models/vending.glb",
      "solid": [ {"size": [0.8, 1.8, 0.7]} ] }

What `--kinds` says of it, and why:

| Field | Value | From |
|---|---|---|
| `kind` | `""` | no `like`, and no kind called `vending_machine` |
| `made_of` | `plain` | the fallback |
| `box` | `[0.8, 1.8, 0.7]` | its solid |
| `mass` | 302.4 kg | 0.8 × 1.8 × 0.7 = 1.008 m³ × 300 (plain's density) |
| `heft` | `static` | a street thing over `anchored`'s 250 kg |
| `height` | `head` | 1.8 m: over the vault (1.25), under the most a person climbs (2.4) |
| `verbs` | `climb` | its height |
| `car` | `stops` | `static` |
| `pushed` | `no` | `static` |
| `shot`, `burned` | `nothing` | plain |
| `health` | 0 | plain has no health per kg: it cannot be broken |
| `seats` | none | no top between 0.30 and 0.60 m |

Add `"made_of": "metal"` and it scorches in a fire; add a kind `mods/mymod/kinds/vending_machine.json`
with `{"made_of": "metal", "shot": "break", "health": 200}` and every vending machine in every mod
breaks when shot enough.

A loose thing needs even less: `{"name": "Box", "size": [0.5, 0.4, 0.5], "mass": 20}` in `props/`
is `armful` (20 kg): carried at a walk, not thrown, slides when walked into, shoved by a car; its
0.4 m top is a seat.

## The table today

`--kinds` prints it; on 2026-12-07 (Iteration 375) the base game's things were:

- loose: `light` ball, cone, skateboard, chair, plank, trash can, tyre, shopping trolley; `armful`
  crate, barrel, seats, table, toilet, trolley, bunk, bed, bench, cabinet, desk; `heavy` sofa,
  stove, locker, shelf, fridge, counter; `car_only` dumpster, barrier; `static` grind rail, glass pane;
- fixed: `anchored` marker post, sign, hydrant, bin, post box, ticket machine, bench, telegraph
  pole, field gate, fence; `static` crash barrier, trolley bay, rock C, gateposts, bus shelter,
  median barrier, parapet, boat, stile, dry wall, jetty, rock B, hedge, rock A; `none` reeds.
