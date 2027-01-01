# NAM-171 · A chair you moved is still there tomorrow

Start at the cottage by the docks. Take the home, move its chair and leave it by the window. After a night away or a quit and return, find that same chair there. A guest who owns the cottage gets the same result in the host's world.

The account below comes from reading `3bfd6f2b3`. The outcomes are predictions from the code. The design, numbers and checks are proposals. No game or checks ran.

## What happens today

**First, which chair?** The map puts `cottage_docks` on `base:home_plot` at square (-12, -2). The plot is a garden. The cottage stands separately at (-1200, -200) meters. The other cottage uses the same scene. See `mods/base/maps/region.json:5,217–218`, `mods/base/blocks/home_plot.json:1–6` and `mods/base/homes/cottage.json:1–9`.

The three home scenes supply no loose chairs. The cottage and houseboat have bed, chest and wardrobe markers. The family house has a dining table, sofa and armchair under `Solids`. Its six dining chairs are drawn into the model. The home code puts the solids on a still body or the boat's hull. It stands the land homes under the main scene on every machine. See `mods/base/homes/cottage.tscn:49–135`, `mods/base/homes/houseboat.tscn:32–106`, `mods/base/homes/house.tscn:607–649`, `art/house.py:148–155` and `core/home.gd:71–130,145–189`.

For today's walk, bring in a loose `base:chair` or take one from the chest. A block can also supply one. A spawn marker gives the block an entity with a kind, position, turn and starting state. The police station has examples. See `core/blocks/spawn.gd:3–19,36–43`, `core/block_scene.gd:175–183` and `mods/base/blocks/police_station.tscn:396,406`.

1. **Move it.** The 6 kg chair is grabbable by default. The host checks the grab, frees the chair and moves it toward the target. A guest sees a local prediction. The host can finish the carry after the guest lets go. The release event comes before the drop and optional freeze. Read the final host position once the holder is zero. See `mods/base/props/chair.json:1` and `core/prop.gd:4–15,181–186,246–262,393–419,447–459,468–500,521–524`.
2. **Walk away and return.** Once every player is over 160 meters from the square, the host puts its things away. It uses the chair's current square. For a normal loose chair it copies the spawn data, current transform and static freeze state into the square's stash, then frees the body. At 110 meters or closer the square can wake. The first visit uses map entries. Later visits use the stash, even if the shell came down. Both wake paths spawn the chair again. It should be where it was left. See `core/city.gd:102–103,1615–1633,1762–1776,2214–2221,2879–2892,2905–2954,2983–3004,3067–3105,3175–3194` and `core/prop.gd:234–243`.
3. **Quit and return.** The host writes the world before going back to the title. The file keeps home claims, chest counts, the clock and broken street things. It has no room layout or block stash. A fresh world session starts from the map again. A chair brought in by hand disappears. A block's own chair starts at its map spot. A chair taken out of the chest has already reduced the count. See `core/main.gd:2892–2918,4361–4378`, `core/world_save.gd:33–38,52–54,267–319` and `core/home_chest.gd:143–189`.
4. **Guest owner.** The host checks the guest's claim against their player record. Leaving drops the connection key and keeps the record. A guest returning to a running host should find the live or stashed chair. If the host also quits and reloads, the guest gets the same loss as the host. The guest writes no world file. See `core/home.gd:378–421,568–593,635–642`, `core/world_save.gd:79,137–145,193–218,294–299` and `core/net_body.gd:44–61,79–90`.

## The first piece

Give only `cottage_docks` two loose chairs. The second makes a mix-up easy to see. Add this proposed entry to `mods/base/homes/cottage.json` and document the optional key in `mods/base/homes/README.md` (see lines 16–25, 44–54). An absent key means no supplied props.

```json
{
  "furniture": {
    "cottage_docks": {
      "window": {"id": "base:chair", "at": [2, 0.65, 0], "yaw": 90},
      "door": {"id": "base:chair", "at": [-2, 0.65, 0], "yaw": -90}
    }
  }
}
```

These are local centers in meters and turns in degrees. The floor top is 0.20 m. Half the listed chair height adds 0.45 m. Check the actual model box and clearance in play. The game uses model bounds when available. See `mods/base/homes/cottage.tscn:13–20,56–74,104–129` and `core/prop.gd:110–127`.

Use the place ID and a permanent slot name. Never reuse a slot for a different prop. Keep the name through edits and changes in list order. Only the host's original spawn gets that tag. A chair from the street, spawn menu, chest or another home never qualifies by standing inside. Save no people, cars, loose imports, velocities or network IDs.

Add one optional world field. The data file supplies the kind and original spot. For a moved chair keep its local center, full rotation as a unit quaternion in x, y, z, w order, and a flag only for a deliberate freeze. A tipped chair needs more than a turn around the upright. Omit unchanged slots. Use `"gone"` for an absent chair.

```json
{
  "home_furniture": {
    "cottage_docks": {
      "window": {"at": [1.5, 0.65, 1.5], "q": [0, 0, 0, 1], "frozen": true},
      "door": "gone"
    }
  }
}
```

### Three core files

1. **`core/home.gd`** — In `setup` register a reader for `world_opened` and a writer for `world_save.saving`. The homes stand before the world opens. The host reads the file before the first refresh. Use `owner_key` even for an away owner. Keep one entry per supplied slot. On `entity_spawned` track its live body by weak reference. On `entity_removed` or `prop_broken` mark it gone. On save read the live host transform or the last entry put away. A pending spawn keeps its previous entry. Convert through the home's transform. Call `changed` on removal and release so the next write comes due. See `core/main.gd:365–374,2410–2435,2609–2625,2645–2659`, `core/world_save.gd:100–120,172–174,294–303` and `core/hooks.gd:10–19,195–210`.
2. **`core/city.gd`** — In `_list_things` ask homes for the tagged chairs on the first visit only. Append them after ground fitting, with world transforms made from the home's local positions. Let the existing spawner send them to guests. In `_stash` pass the tagged copy to homes before freeing the body. Keep the ordinary stash and the unfinished wake list intact. On later visits use that list alone. This also covers a chair carried into a different square. See `core/city.gd:2918–2930,2944–2954,2983–3004,3067–3113,3175–3194`.
3. **`core/world_save.gd`** — Add `home_furniture` to `FIELDS.top` at lines 40–59. Keep form 1. An absent field gives the original layout. NAM-140 meets this change at the field list and the save and read paths at lines 294–347. Its branch was reported unpushed. Check its actual edits before joining the work. Keep both sets of fields and use the same write. Run both checks together.

## When things change

- **Rebuilt block.** Find the current home by ID and use its new transform. Skip missing places and retired slots. Give new slots their defaults. A replacement home or different kind needs a new ID or slot.
- **Bad spot.** Check the whole rotated box against the room, floor and solids, including the door. A center inside the room is too little. Reject a box in a wall, under the floor or overlapping another restored chair. Allow floor contact. Try its clear original spot, then leave it out with a warning. Check the actual bounds against `core/home.gd:435–449` and `mods/base/homes/cottage.tscn:56–117`.
- **Carried or sat on.** While held, keep the last settled entry. After release use the host's actual position. A sitter's temporary freeze must use the prior freeze state from `core/seats.gd:530–559`. Save a settled drop as well as a frozen placement.
- **Broken, burned, stolen or stored.** A destroyed or removed chair is gone. The stock chair has no break or burn setting. Test removal and a breakable test copy. A chair carried out through the door is gone on disk until returned. It can still travel in the running game. Another home never adopts it. Putting it in the chest counts it there once. Taking it out makes an ordinary loose prop. See `core/prop.gd:265–282`, `core/main.gd:3023–3031` and `core/home_chest.gd:105–139,143–189`.
- **Sold or given up.** On a change of owner, clear the old layout, including when taking another home displaces the first. Keep missing slots gone so a chair in a chest cannot come back twice. Leave live chairs alone. The next owner starts from what is there. See `core/home.gd:568–609`.

## Keep the home and chest safe

Read furniture only after the world passes its normal checks. A bad section, unknown slot, wrong type, nonfinite number, wrong array length or invalid rotation gets a warning and a local fallback. Check types before indexing. Never send a furniture error to the whole-file rejection path. Keep every player record, chest and unrelated field. See `core/world_save.gd:323–362,410–429`.

Build a separate candidate for the new field. If packing fails, keep the last good furniture data and warn. Still save the current home and chest. Parse the complete JSON back and compare the player records before replacing the good file. Keep the temporary write, byte check and rename in `core/world_save.gd:294–318`. On failure keep the old file, keep the live world dirty and retry. A failed title save already keeps the game open at lines 274–285. A failed periodic write also needs to set dirty again at lines 267–271.

## Check to build

Use a separate tool with a scratch world. Start with the ordinary load check. Run twice with fresh worlds, once for the host and once for a guest with a distinct player mark. Use the two copies as in `tools/home_life.gd:2–23`. Keep the guest's mark for the return trip.

1. Claim the cottage at the door. Put a barrel in the chest. Grab the window chair, move it at least 1 m and set it down. Record the settled host center, rotation and freeze state. Record the door chair too.
2. Move both players away. Require `cell_slept` for (-12, -2) and no live copy. Return and require `cell_woke`. Check the chair on both screens after they agree. Repeat with a normal drop.
3. Save while awake. Quit the host, start fresh from that file and rejoin. Repeat with a save while asleep. Each time require exactly one of each slot, the right owner and chest count, the same facing and freeze state, and **at most 10 cm** of three-dimensional error from the original drop. Print each error. Count a timeout or missing guest report as failure.
4. Make the reader ignore the moved pose and use the original spot. Both owner runs must fail the distance check. Also try a bad rotation, a spot below the floor, a chair put in the chest and a short write. Check the last good file after the short write and the new chest count after retry.
5. Load and rewrite `tools/save_compat/world_i280.json` with the compatibility tool. Require the same world, home, three barrels and one chair in the chest. See `tools/save_compat/world_i280.json:1–30` and `tools/save_compat.gd:99–126`.

Print `FURNITURE_STAYS: PASS` only after both owners and all checks pass. The made fault must print `FURNITURE_STAYS: FAIL`.

## Questions for walaby

1. Start with two chairs at the docks or one at the south cottage? I pick two at the docks so the check can catch a swap.
2. Should a chair carried away stay missing or come back on reload? I pick missing until returned, so taking one costs the room a chair.

## What I looked for and did not find

I found no existing room save, supplied loose chair in a player home, or check for this return trip. I searched the work index, plans, home scenes, save fields, spawn and grab code, home checks and local branch history. I found no NAM-171 or NAM-140 branch here. The old furniture hits concerned a knocked sign, a store and backyard models. I could not check unpushed work or measure the proposed chair spots in play.
