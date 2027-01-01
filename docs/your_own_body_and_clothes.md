# Your own body and clothes

A plan, 2027-01-01. walaby asked for body shapes and clothes for the people on the street and for the player (NAM-195). Written by an AI from the game's files; nothing here is built or run.

## 1. What you can already do today

Change clothes free inside any open home within 2 meters of its wardrobe (`core/wardrobe.gd:37,344-359`; `core/homes/wardrobe.gd:2`). Cottage and houseboat both have one (`mods/base/homes/cottage.tscn:127-129`; `mods/base/homes/houseboat.tscn:98-100`). Shop markers work the same (`core/wardrobe.gd:334-343`). Code names a fitting room and hairdresser (`core/homes/wardrobe.gd:3-4`), but only `fitting_room.json` is here; map spots are not in the files.

Pick hair (short, long, bun, top, hat, none), beard or none (`mods/base/figures/person.json:138-141`), and flat colors. Home colors are not in the files (`core/wardrobe.gd:97-103`). The fitting room sells a hat ($30) and colors for shirts ($20–$35), pants ($35–$45), hats ($15–$20), and shoes ($45–$60) (`mods/base/fittings/fitting_room.json:4-12`). Pay only for changes (`core/wardrobe.gd:535-544`), or nothing with Money off (`docs/economy.md:94-96`). Walk 5 meters off unpaid and your look returns (`core/wardrobe.gd:38,672-692`). Walkers get 45 builds and separate outfits (`mods/base/figures/person.json:5-103`; `core/clothes.gd:1-13`); players share one fixed body (`core/human_rig.gd:71-80,109`).

The host checks and shares looks (`core/wardrobe.gd:263-270`). Others see changes and shop try-ons within 0.25 seconds (`core/wardrobe.gd:291-324,612-615`). Only your current look saves locally in `user://player.cfg` (`core/wardrobe.gd:11-12,194-224,695-701`); the host keeps nothing, with no closet.

## 2. How a body changes

Players get the fat and muscle bars walkers use (new). Food heals at bakers, pubs, and shops (`docs/economy.md:191`); eating at full health adds fat (new). Running, swimming, skating, and melee fighting exist; they burn fat and build muscle (new). Bicycles and gyms are not in the files; riding (new) and lifting (new) would train faster.

Ten to 15 real minutes of running, fighting, or lifting moves muscle one step; 3–4 extra meals at full health add one fat step (new). You see wider shoulders, thicker arms, or a fuller waist (new). Muscle adds mild melee push and easier climbing (new). Fat adds shove weight and trims sprint speed slightly (new); stamina is not in the files.

Never nag: no hunger bar, health drain, pop-ups, or offline decay (new). Walaby wrote (`devlog_walaby.md:1`): "I really enjoyed how eco:global survival does food but I understand not all players want that.  it also makes eco very tedious.  so maybe we can just go simple like san andreas does it." Sandbox and No bull rules are not in the files. Sandbox lets you set any shape at home or turn changes off (new); No bull earns changes through play (new).

## 3. Clothes

Grow the fitting-room marker into street shops (new): workwear (new), outfitter (new), and hairdresser (new). Each keeps hours, needs a live keeper, and pays its till (new). Buy piece by piece—hat, top, pants, shoes, glasses (new)—into an owned closet (new) so home wardrobes re-wear bought gear free (new).

On the economy page, pie is $5, bat $30, respray $200, pistol $300, and work pays $15–$20 a real minute (`docs/economy.md:187-195,286`). Beside those: caps/tees $20–$35, jeans/boots $45–$75, jackets $80–$120, haircuts $25–$45, suit $220–$320 (new).

Pieces carry a style tag: workwear, sharp, scruffy, or loud (new). Street people have jobs and moods (`core/people.gd:69-77`); reaction lines are not in the files. Nothing is just a number: dockers nod to workwear, keepers greet suits warmly while toughs eye your purse, posh blocks sneer at scruffy gear, and fresh clothes out of sight cool police heat (new).

## 4. Painted people

Nine street designs are already one-piece painted models (`mods/base/figures/person.json:7-16`; `core/painted_rig.gd:1-13`). The older rig caches 120 shapes at ~1.1 MB each (135 MB total); painted memory is not in the files. Three options:

- **Option A — Morphable rig.** Memory: lowest (~1.1 MB per shape). Work: smallest, adding clothes meshes (new). Second player: fast swaps, looks plain beside painted walkers.
- **Option B — Painted model per combo.** Memory: highest, one mesh per mix. Work: huge. Second player: slow load, breaks piece-by-piece buying.
- **Option C — Modular painted player (new).** One painted morphable body plus painted pieces (new). Memory: medium. Work: medium, paint each piece once. Second player: matches painted walkers and keeps mix-and-match buying.

Pick **Option C**.

## 5. What a second player sees and when

Only short IDs and rounded body steps cross the wire, never models or art (new). The host adds fat, muscle, and piece IDs to shared looks (new), sending body updates only when a step changes (new). Others see your outfit on join, shop try-ons within 0.25 seconds (snapping back if unpaid), and body steps on the next standing rebuild. Host body-save fields are (new); `world_save.gd` is not in the files.

## 6. First piece and check

Smallest first piece (new): wire the existing fat and muscle build onto players, changed by extra eating and running, tracked by the host and shared with guests (new). No new shops or art yet.

Check (new), host and guest: eating hurt adds no fat; eating full raises fat on both screens; running trims fat and builds muscle on both; a guest claiming its own build is ignored. Made fault (new): a switch letting the host trust a guest's build must fail it.

## 7. A choice for walaby

**Does your closet stay with the world you bought it in, or go with you to a friend's game?** Pick: it stays, as your money and guns do, so nobody brings free gear into a friend's economy.

Which of the three painted ways to use (part 4) is settled by the lineup of body shapes, not by a question.
