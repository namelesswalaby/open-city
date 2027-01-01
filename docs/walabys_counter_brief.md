# One shift at Walaby’s Road Stop

**Wait for walaby to see the page.** This is the taco option. Start from **M** (61b96789d on nam-139/money-full, the mend for money at the limit) and bring over **T** (d34f4daa4, tacos). Other references use 3bfd6f2b3. All new behavior and placement are proposals.

## Who’s serving

Nell Tavrel works 2 to 10 PM so she can look after her kids in the morning. Between orders she checks her watch. At ten she walks through the staff door toward home. End her walk outside. With nobody nearby, use the clock to put her where she belongs on arrival (docs/people.md:109–111). The store advertises 24-hour service (docs/org/ideas.md:195–196).

Use the host’s hour and town hours switch. With hours off, staff the counter all day (core/hours_keeper.gd:91–106, core/hours.gd:83–103). With Money off, keep free service even when Nell is away. With Money on, require a living keeper at the post, free of danger (docs/economy.md:117–119). Finish accepted orders either way.

## What the customer hears

Press Use at any board. The host checks reach, dish, seat and the buyer’s own order (T mods/base/scripts/meals.gd:137–162,175–227). Allow one pending order per staffed counter until the tray arrives or the buyer leaves. Keep the existing repeat and full replies (T mods/base/diners/walabys.json:117–119).

- **Order** — “Extra Hot. Seat two. Mind the little cup.” Use the actual dish and seat. Keep the ticket, three-second wait and four bites (T mods/base/diners/walabys.json:13–18,40–45,67–72,89–90, T mods/base/scripts/meals.gd:273–317,342–361).
- **Short** — “Classic’s $6. You’re short.”
- **Ahead** — “Give me a second. I’ve got one ahead of you.”
- **Off shift** — “Back at two. You can still sit down.” With Money off, “Order here. It’s free.”
- **Gun** — “Put that down.” Stop paid orders on clear aim. Check every player again at Use between half-second polls. On steady aim, hands up, then flight after release. Give Nell that single reaction (core/npc.gd:1200–1205,3010–3075,3102–3116,3130–3158, mods/base/people/reactions.json:4–11).

Refuse without changing money, seats or orders. Both players see Nell’s pose, words, ticket and tray. Only the buyer pays. Queue distinct replies above her or on the empty counter. Play one short original beep per refusal, even repeated ones. Send each event once. Today only the last line survives (core/npc.gd:622–623, T mods/base/scripts/meals.gd:230–241,324–351, mods/base/scripts/arcade.gd:237–242,511–519).

## Smallest changes

**One core file.** In core/people.gd, read fixed nonresident names and jobs from mods/base/people/names.json. Reserve distinct numbers for Nell and successors outside ordinary picks. Today names are drawn. Use the common description for card and cast (core/people.gd:52–53,99–107,125–131,278–280,333–396, mods/base/scripts/people.gd:434–443,655–660). Choose a matching body with the watch glance (mods/base/figures/person.json:88, core/moves.gd:355–375). Tavrel is invented and absent from the supplied research and cast. The rejected list is missing. Check it before building (input/oxgate_shopkeepers.md:6,46,1751, staging/gemini_desktop/reply_30_cast_keeper.md:89, DEVLOG.md:33607).

**Data and service.** Add mods/base/npcs/walabys_keeper.json, hidden, unarmed, no sitting (core/main.gd:2736–2741). Put hours, post, exit, lines and cue in mods/base/diners/walabys.json. Add the beep under mods/base/sounds/. Extend mods/base/scripts/meals.gd for diners with staff. Use the existing Dining marker. The shop system needs a listed building and guesses the post from its door (T mods/base/blocks/walabys_store.tscn:13–25, mods/base/hours/shops.json:13–20, core/hours_keeper.gd:109–116,221–270,416–436,456–465).

**Till.** Today taco sales go to town. Use `till:` plus the Road Stop’s place key. Leave other diners alone. Charge $6, $7 or $8 once. With Money off nothing moves. Refuse a full till with “Drawer’s full.” Check the actual balance change. Notes clear at day change (T mods/base/diners/walabys.json:3–7, T mods/base/scripts/meals.gd:18–22,72–73,197–203, M core/economy.gd:98–126,146–152,179–184,247–255).

## Where it can break

**Post.** The wood top is about 3½ feet above the floor. The middle order point is about 10 feet in front. Try six feet behind center, facing the boards. Use the rotated Store frame and lift. Place the body center half a height above the floor. Check feet, sight from all three boards and the walk around the end to the staff door (T art/walabys_store.py:135–138,195–201,433–445, T mods/base/diners/walabys.json:15,42,69, T mods/base/blocks/walabys_store.tscn:13–25, core/npc.gd:405,517).

**Sleep and death.** Spawn one worker on the host. Use a single post then a one-way exit (core/main.gd:2645–2659, core/npc.gd:439–447,466–470,517–529,536–546,1322–1354, mods/base/npcs/pedestrian.json:2–8,15–17). Release the live body on unload. Recheck shift and danger on wake. Keep tickets and skip old sounds (T mods/base/scripts/meals.gd:82–100,123–132,246–292).

Return Nell two real minutes after aim clears, if safe. Show “Try again in two minutes.” Death closes paid service until the next shift. Show “Back at two.” Send a new person then. Save worker number, death and remaining wait by place. Restore before spawning. Leave corpse cleanup alone (core/world_save.gd:66–69, core/main.gd:2415–2421, mods/base/scripts/people.gd:471–483,538–555, core/npc.gd:3828–3852).

## Check

Extend tools/walabys_tacos.gd and write the wanted tools/sweep.json row for the pair in the report (agents may not change that file). Keep all three boards, seats, bites and guest comparisons (T tools/walabys_tacos.gd:3–7,26–32,125–167,185–217,230–244,282–296). Test free service off shift, a $0 guest, simultaneous orders, a full till, both shift edges and two wakes. Compare replies, sounds, purses and ledger. Aim, clear, wait, then kill Nell. Reload before reopening. Check one successor. Verify a $7 sale moves $7 from buyer to this till with no change to town.

Bypass the living keeper check on purpose. A funded guest orders during the closure. Any charge, seat or ticket must give **WALABYS_TACOS: FAIL**. Show the failure, restore the guard and require both copies to pass.
