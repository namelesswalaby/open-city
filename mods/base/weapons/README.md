# Weapons

One file per weapon. The file name is its id (`pistol.json` in the `base` mod is
`base:pistol`). `core/combat.gd` reads them. The M4 keeps the `base:smg` ID.
A weapon of kind `flame` uses `pellets` to sample its cone, with one burn
per target per pulse. It stops at cover and leaves no persistent ground fire.

    { "name": "Pistol", "slot": 2, "kind": "hitscan", "damage": 25, "range": 80, "rate": 3.5,
      "spread": 0.5, "push": 120, "sound": "sounds/pistol.wav",
      "size": [0.07, 0.14, 0.3], "color": "#2a2a2e",
      "model": "models/pistol.glb", "muzzle": [0, 0.078, 0.17], "pose": "aim", "view": [0.21, -0.18, -0.5] }

## A new weapon in your own mod

You do not change this folder. `mods/example_weapon/` is a finished example, the flamethrower, made
by these steps.

1. Make a folder `mods/<your mod>/` with a `mod.json` in it:

       { "id": "example_weapon", "name": "Example Weapon", "version": "0.1", "author": "your name" }

2. Make `mods/<your mod>/weapons/` and copy the base weapon nearest to yours into it with a new
   name (`rivet_gun.json` from `smg.json`). Your weapon is `<your mod>:rivet_gun`.
3. Change its `"name"` (the weapon list shows it) and its numbers: `damage` (health a hit takes
   from a body, before the part's share: a head takes twice, an arm or leg 0.6 or 0.7), `rate`
   (shots a second), `range` (metres), `spread` (degrees), `push`, `auto` (hold to keep firing),
   and `loudness` and `noise` ("How it sounds" below). `core/combat.gd` lists every field.
4. **Paths in a weapon's file are inside your own mod.** A copied `"sound": "sounds/m4.wav"`
   looks for `mods/<your mod>/sounds/m4.wav`. Either put a file of your own there, or name the
   base game's with its mod's id first: `"sound": "base:sounds/m4.wav"`. The same goes for
   `"model"` (`"model": "base:models/m4.glb"` draws yours with the M4) and a launcher's
   `"shell"`. A file that is not there is said in the log, `Mods: weapons/rivet_gun.json (mod
   example_weapon) names the sound sounds/m4.wav, which is not there: it is silent`, and the
   weapon still loads (silent, or drawn as a box of its `size` and `color`).
5. Start the game and host. Your weapon is in the list: weapons are put in order of `slot`, then
   of id, on the number keys 2 to 9 (1 is hands), and a pad's LB and RB step through them all.
   With the base game's eight and the flamethrower the keys are full: a further weapon is reached
   only with a pad for now. Look in the log for `Mods: N loaded` and any `Mods: refused` line.

To make sure a guest sees it too: a guest needs the same mods as the host (the game compares
them when it joins), and then fires it like any other. `godot --headless --path . -- --host
--modweapon` with a guest beside it (`--join=127.0.0.1 --modweapon`) checks the flamethrower that
way: it is the check `modweapon` in `tools/sweep.json`.

## How it sounds and how far it carries

- `sound`: the file played where it is used. Swap it for your own recording.
- `loudness`: how loud it stays far off (the 3D player's unit size: 14 is the pistol, 22
  the shotgun; 14 if left out).
- `noise`: metres within which people on foot hear it and react (a gun's is 45 if left
  out, a hand weapon's 0). Every gun here says both, and no two guns say the same pair:
  `python3 tools/weapon_table.py` fails if they do, and prints every weapon's numbers.

## How it looks in the hand

- `model`: a `.glb` in the same mod. Its zero is where the hand grips it, its front (the
  muzzle) points along +Z and up is +Y. `art/weapons.py` builds the three here; copy it.
  Keep it small: these are 96 to 120 triangles.
- `muzzle`: where shots leave it, measured from that zero. The flame and the tracer
  start there.
- `pose`: how the body holds it: the name of a pose in the figure's file
  (`figures/person.json`, under `"poses"`). `aim` is one arm out, `aim_short` and
  `aim_long` are two hands with the stock at the shoulder. To make a new pose, give
  `python tools/arm_pose.py right x y z` the point the hand should be at and paste what
  it prints.
- `hands`: where the hands go on it, for the people whose fingers close (`core/painted_rig.gd`), in
  metres from the model's zero. `grip`: the middle of its grip; `lean`: degrees the foot of the grip
  is set back. For a long gun, `front`: the middle of the part the other hand holds, as far forward
  as it is held; `front_half`: half its thickness; `along`: how far back from there the hand may slide for a short arm; `front_hold`:
  `fore` round a slim one (if not said) or `wide` for one over 7 cm thick. Without `hands` the fist
  closes where the arm is, and the other hand does as the pose says. What has a `held_turn` is held in
  a fist and needs none of this.
- `kick`: how hard it kicks in the hand when fired. 1 is the pistol (three degrees up,
  settling in a sixth of a second); 0 is none.
- `strike_pose`: a pose the body takes for a moment each time the weapon is used (fists
  use `punch`). Give a melee weapon one and it has a swing. `strike_time`: how long the
  pose is held (0.16 s if not said); the body eases into and out of it either side.
  `strike_hands`: `"both"` makes every second use take the pose mirrored, so the hands
  take turns.
- `view_hands`: two bare fists in the first-person view, in the player's skin colour:
  `rest` (where the right one sits; the left is its mirror), `strike` (how far it jabs),
  `away` (where it waits out of sight), `fist` and `arm` (sizes), `time` (seconds a jab
  takes). With the weapon in hand they stay up; when it is used with nothing in hand
  (see `bare_hands`) one comes up, jabs and goes.
- `bare_hands`: `true` on one weapon makes it what empty hands do. With nothing selected
  (key 1), left mouse picks up the loose thing under the crosshair; if there is nothing
  to pick up there, it uses this weapon instead. Fists have it, so empty hands punch. It is
  not in the list of weapons one picks: "Hands" (key 1) is fists and hands as one choice.
- `stays_up`: with `bare_hands`, the seconds the fists stay up after a blow or a guard
  (the guard pose, and both fists in the first-person view); while they are up a click
  punches even at a loose thing in reach instead of picking it up.
- `view`: where the model sits in front of the camera in the first-person view (right,
  up, ahead as negative).
- `held_turn`: `[x, y, z]` in degrees. With it the model follows the arm that holds it,
  so a swing of the arm swings it (the bat, the knife); without it the model stays level
  and points ahead whatever the arm does (a gun). The turn is from square to the forearm:
  `[90, 0, 0]` is in line with the forearm, pointing past the hand. `art/melee.py` builds
  the bat and the knife; their far end points along +Z like a muzzle, and `muzzle` names
  that end.
- `view_turn`: how the model is turned in the first-person view, in degrees (a bat stands
  up at the side). `view_swing`: `{ "turn": [..], "move": [..], "time": 0.3 }`, what a blow
  does to it there: turned and moved by that much and back.
- A weapon with no `model` (or a missing file) is drawn as a box of `size` and `color`.
  A weapon with neither (fists) shows nothing.

The gun and the arms tip up and down with where the player looks. Which parts tip is
the figure's business: `"aims"` in the figure file lists them (the two upper arms).

The gun in the hand is looks only. The host works out every shot from the shooter's
chest towards the point their crosshair is on, whatever the model looks like.

## Aiming down the sights

Hold right mouse (a pad's left trigger) with a gun in hand and the camera comes in over the
shoulder, the view narrows, the crosshair tightens, you walk slower (no running) and shots
spread less; let go and it eases back. A trigger pressed part way comes part way in (the
look only: a shot is aimed or not). `sights` says by how much:

    "sights": { "zoom": 1.45, "speed": 0.6, "spread": 0.4, "time": 0.16, "shoulder": [0.55, 1.5], "cross": 0.55 }

- `zoom`: the field of view is divided by this. `speed`: the share of walking speed left.
  `spread`: the share of `spread` left (0.4 is two and a half times as tight). `time`:
  seconds to ease in. `shoulder`: the camera, metres to the right and behind (0.5 and 3.5
  at the hip). `cross`: the crosshair's size, a share of its size at the hip.
- What a weapon leaves out comes from `"sights"` in `movement/on_foot.json`: a gun with no
  `sights` of its own still aims, with a plain zoom. A `melee` weapon aims only if it has
  `sights`; otherwise the same key is its guard.
- Not in a vehicle, on a board, carrying something, climbing or swimming. Crouched and
  aimed, the two shares multiply.
- The player's own machine decides it is aiming and tells everyone (`player.aiming`); the
  host spreads its shots by that, the same way the guest's own picture of the shot does.
  `godot --headless --path . -- --host --sights` checks it (with a guest beside it).

## Hand weapons: moves, guard, cuts

A weapon of `"kind": "melee"` can have moves; `core/combat.gd` lists every field at its top.
`fists.json`, `bat.json` and `knife.json` are the examples.

- `combo`: a list of blows; ones thrown within `combo_window` seconds of each other step
  through it. Each entry says only what differs from the plain blow: `pose`, `flip` (the
  other hand), `time`, `damage` and `push` (multipliers), `floors` (puts anyone down),
  `wait` (seconds before the next blow).
- `running`: the blow thrown at `speed` metres a second or faster.
- `ground`: the blow that lands on someone lying down.
- `behind`: the blow that lands in the back of someone neither angry nor frightened, from
  within `arc` degrees behind them. The knife's does 20 times its harm: a quiet kill.
- `block`: with the guard up (right mouse), a hand weapon's blow from within `arc` degrees
  ahead does `takes` of its harm; `pose` is how the guard looks; the guard is open for
  `open` seconds after a blow of your own.
- `bleeds`: `{ "rate": 2.0, "time": 8.0 }`: whoever it hits loses that much health a second
  for that long. A new cut starts the time again. A blow taken on the guard does not cut.

## Guns and bodies: through, lodged, off, open

`wounds` says what a gun's rounds do to a person (players and pedestrians; cars keep their
own rules). `pistol.json`, `smg.json` and `shotgun.json` are the examples.

- `severs`: `false` and it never takes a part off, however many rounds land on one leg.
- `severs_within`: metres. Parts come off only this close; further off it only hurts.
- `pierce`: metres of body a round gets through. With less of the person than this on its
  line (a limb) it comes out the far side and goes on into whatever is behind, with `keeps`
  of its harm; with more (the trunk, the head) it lodges. The pistol's 0.2 goes through a
  thigh (0.18 front to back) and stops in the chest (0.23).
- `opens`: `true` and one blast that lands enough on a part that can be opened (the torso:
  `"opens": { "at": 55, "bleed": 12, "fatal": true }` in `figures/person.json`) lays it open.
  `opens_within`: only this close.
- `falloff`: `[full to, least from, least]` in metres: the shotgun's pellets have all their
  harm to 6 m, and 0.4 of it from 30 m.

In a `blast`: `pulps_within` (metres from the person's body, feet to head) blows them apart,
every limb a loose chunk and the trunk laid open, flung at about `fling` m/s; past
`tears_within` nothing comes off.

Every hole (in, out, lodged), opened part and body blown apart is the `wound` event and is
kept on the figure on every machine (`wounds`, `opened`, `pulped` in `core/figure.gd`), for
the art to draw. `godot --headless --path . -- --host --wounds` checks all of this.

## Heavy weapons: throwing, shells, bursts

`power_fist.json` and `grenade_launcher.json` are the examples; `art/heavy.py` builds their
models and the grenade.

- `throw`: the most speed, in metres a second, one use may give a loose thing or a person.
  `push` is cut down to the thing's weight times this, so a very large `push` throws a
  ball, a dumpster and a car at much the same speed. `lift`: how much of the shove goes
  upwards. `floors`: `true` makes every blow put people down. `puff`: the size of the dust
  where a blow lands.
- `charge`: a hand weapon that is wound up: the button held, the blow made when it is let go. Held
  no longer than `tap` seconds it is the plain blow; over the next `time` seconds it grows to
  `damage`, `push` and `throw` times that, and waits there. `wait`: seconds before the next blow
  after a full one. `sound` rises in `pitch` [from, to] as it builds, and everyone near hears it;
  `pose` is the body's meanwhile, and `view` (`move`, `turn`, `shake`) the first-person model's.
  The host times it. `tools/fist_charge.gd` checks it, with a guest.
- `"kind": "launcher"` throws a shell instead of casting a ray. `speed` (metres a second),
  `drop` (1 falls as everything falls, 0 flies straight), `fuse` (seconds until it bursts
  in the air if it has hit nothing), `shell` (the model that flies, nose along +Z). The
  shell is thrown so that its arc comes down on the point under the crosshair, lifted
  above the straight line to it by no more than `loft` (degrees; 90 if left out). A point
  further off than that reaches gets the whole loft and a faster shell, just fast enough
  to land on it, up to half as fast again as `speed`; past that it falls short. Nothing
  is aimed at further off than `range`: a shell fired at a point beyond it comes down there.
- `blast`: what a burst does. `radius` (metres), `damage` (at the middle; nothing at the
  edge), `push` and `throw` (as above), `lift`, `sound`, `loudness`, and `noise` (how far
  away people hear it and run). A wall between the burst and a body shelters it. It hurts
  whoever fired it too.

A script mod can make a burst anywhere, on the host:
`get_tree().current_scene.combat.explode(at, {"radius": 4, "damage": 80}, by_peer, "base:grenade_launcher")`.
What the dictionary leaves out is taken from the weapon named.
`godot --headless --path . -- --host --heavy` checks all of this.

A new pose for a move goes in `figures/person.json` under `"poses"`. To see every pose a
weapon uses, from the side, the front and through the player's eyes:
`godot --path . -- --host --weapons` writes pictures to `.test/weapons/`.
