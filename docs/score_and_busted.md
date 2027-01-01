# Score and busted

**Decided.** walaby wants a fine and a score hit. The score counts in No bull only; in Sandbox an arrest is just a fine (2027-01-01). The brain chip comes on release from quarantine. Let players discover its effects. County jail for small crimes, exile for capital crimes. In No bull the city resets when the last player dies. See NAM-137, 138, 142 and 155, DEVLOG.md:94178 and docs/decisions.md:8–9.

**Documented.** The northwest spec names No bull. The county draft proposes visible gates and unrestricted Sandbox. The fines are guesses from docs/economy.md:278–280. With Money on, mods/base/economy/bank.json:9 takes the whole purse. The court screen gives months, then the player comes back. Cells, bail and exile need separate work.

## Rules and places to change on origin/main

| Rule | Documented | New proposal | File and line |
|---|---|---|---|
| Stars reached | 1 / 2 / 3 / 4 / 5 / 6 | Use peak for both losses | mods/base/scripts/police.gd:305,733,819 |
| Fine in dollars | 50 / 150 / 400 / 900 / 2000 / 4000 | Put caps on ladder rows | mods/base/police/response.json:6–12 |
| Score taken | Decided hit on arrest | 20 / 30 / 40 / 50 / 60 / 70 | Same ladder, separate field |
| Seven stars | No arrest, despite draft $8000 | No debit | response.json:3, police.gd:832–836 |
| Score | No bull | No bull only, even with Money off. Start 100, clamp 0–100. Below 90 apply checks. Restore 10 per 60 star-free seconds in play | core/world_save.gd:156,172,294 |
| Shop | Free basket | Paper bag, same meal and booth | mods/base/scripts/gullys_meal.gd:149,205,263 |
| Ride | Host assigns seat | Local bus only, seat behind driver. If occupied, offer any free seat | core/vehicle.gd:3583–3593 |
| Town | Port Accord gate proposed | Turn back at staffed entrance, leave return route open | New gate script, model on mods/base/scripts/perimeter.gd:87 |
| Police | Chip affects identification | After clear sight of wanted player, identify in 1 second below 90, otherwise 2. Reset on lost sight | police.gd:638–663,822 |

## First piece, fine alone (new)

Track each peak before cooling. Clear it with the streak. At police.gd:1253–1268 pass peak and bust number through the host hook before losing the sheet. Keep current rung for court. Deduplicate by player and bust within the session. With Money on, replace the share at core/bank.gd:230 with the cap. Use core/economy.gd:98 to move available cash to chest:police. Forgive shortfalls. Preserve the death drop.

Save each purse and account with the world’s police chest. Replace peer keys at core/purse_loss.gd:67,116 and other callers including mods/base/scripts/arcade.gd:296 with the world record key after joined. Use core/world_save.gd:142–172,193–217. Visitors get temporary balances starting at zero. Tell the arrested guest actual loss and remaining cash privately at purse_loss.gd:70,123. Refresh shared purses.

**Made fault.** Force current stars instead of peak. Cool from two to one with $200. Expect $150 moved once, $50 left, unchanged account and total. Check guest receipt, duplicate delivery, $8, zero, Money off and rejoining under another number.

## Second piece, score (new)

Handle the same arrest independently of the Money guard at purse_loss.gd:37,64. Save score and partial minute per resident. Pause recovery while wanted. Default old records to 100. Visitors keep session values only. Send guests the host’s actual bag, seat, gate response and police reaction. Other players see the action. Keep the score private.

**Made fault.** Put score behind Money. With Money off, a guest at 100 gets busted at one star. Expect 80 after reconnect, 90 after one clear minute. Check both players’ views, zero cash, seven stars and unrestricted Sandbox. Show each fault failing before repair.

**Cost (new).** The costly part is matching guest reactions and building the gate. Try one bag first. Repeated refusals get old fast. Time the walk back to service. At zero, check that a free meal and local ride still work and the gate opens after nine clear minutes.
