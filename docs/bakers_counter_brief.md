# The baker's counter

## Where to go

On base:region, start at the map spawn. Head northwest about 1,020 feet straight
to the door. Look for the north-south lane between two rows of stores one
block west of the main north-south road, just south of the north ring road.
The bakery is on the east side. Look for the blue-gray front and the gold
BAKERY sign. The door is at about x -382, z -810 in square (-4, -8).
The map puts a turned Shops block there (mods/base/maps/region.json:6, :18,
:19, :21, :220, core/city_shape.gd:72, :335, core/square.gd:749, core/map_builder.gd:284, :356).
The door, counter and parking lane are real (mods/base/blocks/shops.json:9,
:45, :52, :56). The distance is a map estimate.

## One trip

1. The baker is up at four. Come in from five to one. Face the baker and
   press Use. The baker offers bread for the brown shop across the lane,
   west side, pale yellow SHOP sign. It opens at eight and closes at six.
2. The baker counts the money when you pick up the marked crate. It's $28
   per 1,000 feet door to door, rounded, at least $5. Here it's about 136
   feet and $5. If there's only $3 you get $3. Empty drawers get skipped.
   Try again at eight tomorrow. With Money off, take it for a thank you.
3. Carry it, throw it or load a pickup. Set it down at the door or inside.
   Stay close. The bell rings and your purse gets the promised money once.
4. One run at a time. Ask again for directions. Friends see the same offer.
   The first customer gets paid. A shut shop gets its money back. Bread
   won't keep overnight. Lose the crate, burn it, die, leave, get busted or
   switch Money off and the run ends too. An unclaimed crate goes back in
   45 seconds. Loading a save returns the money
   because loose cargo and player numbers can't be counted on across games.
5. A gun stops service. The baker puts up their hands, then runs. Give them
   two minutes after the gun goes away. A dead baker leaves the counter
   empty until the next shift. A crate already picked up can still go out.

## What the game has

- The bread round is a design in docs/economy.md:468. The test plan counts
  every dollar in docs/economy_test_plan.md:28.
- core/economy.gd:106 moves money. Lines 130, 180 and 211 count it, read a
  till and save it. core/bank.gd:99 turns the day. core/purse_loss.gd:112
  shares purses.
- mods/base/hours/shops.json:4, :14 and :20 set hours, trades and staff.
  core/hours_keeper.gd:222 stands an unarmed keeper. Line 257 puts them
  too far back. core/npc.gd:540, :1340 and :3045 handle guns, posts and aim.
  mods/base/scripts/talk.gd:198, :341 and :493 answer Use and refuse danger.
- core/player.gd:2051, :1138 and :2095 grab, carry and release.
  core/prop.gd:393, :447 and :492 handle the host's end. A loose crate
  rides in a pickup in core/main.gd:5686.

## Changes

Add mods/base/scripts/bakers.gd and mods/base/economy/bread.json for the
run, signs, replies and rules. Change mods/base/scripts/talk.gd for baker
replies, core/hours_keeper.gd for the post and core/economy.gd for drawing
from a shop's hourly till. Add tools/bakers_run.gd and its switch in
core/main.gd. List it in CONTRIBUTING.md and docs/testing_catalog.md.

Leave out loaf sales, new art and sound, named staff, home routines,
missions, the Road Stop and changes to banking or player identity.
