# West Ox’s first Main Street block

I checked [the Oxgate list](oxgate_gaps.md) against
`origin/nam-92/west-ox-block-1-waits` at `15c42d046`.
The two files in `mods/base/blocks/` are `west_ox_main_s.tscn` at
(-90, 79) and `west_ox_main_n.tscn` at (-90, 80). The letters say
which way the shops face. Main runs between them at z = 7950.

These are findings from the files. I used the doors, parking points and
routes in `tools/west_ox_main_street.tscn` and the sums in its script.
A pass below covers only what the files show. I haven’t walked the block.

1. **Unknown.** Look through both markets’ windows, then check the shelves at Slough Tackle, the pawn shop and the hardware store. Match the goods to the signs.
2. **Unknown.** The diner has no entry in the diner files. Decide what can be bought, then try each sale. If the diner serves meals, give it a counter and a meal like Gully’s.
3. **Unknown.** I found no local hours or keepers for the nine businesses. Name the users and check a shift change with people switched on. The street check turns them off.
4. **Unknown.** Nine doors are marked for entry. Try each from both sides. The boarded shop is counted but its door is skipped. Try that door too and check the garage bay separately.
5. **Unknown.** Walk both sidewalks and turn into every doorway. The street check samples 64 m on each side. Check the ends and the market’s raised floor as well.
6. **Unknown.** Both halves specify a 22 m strip of paving in front of the shops. The diner pull-in and dirt lot have their own ground. Check the joins at the curb by eye.
7. **Unknown.** The check sends a pickup to the market, diner, shared lot and garage. Drive each route both ways, including the turn out of the dirt lot.
8. **Pass.** The nine routes in the check run 31.83 to 36.22 m against a 40 m limit. Walk them to check for obstructions.
9. **Unknown.** I found no rail on the two shop blocks. Walk the lot edges for drops. The bridge check covers the sidewalk and yellow lines. Try the rails separately.
10. **Unknown.** Look from the side streets, behind the shops and above the boarded store. Finish any exposed blank walls or roofs.
11. **Unknown.** There are three lamps per side. The check counts lights near Main at 23:00. Look for dark steps and gaps in the lots.
12. **Unknown.** The check looks for one lit room in Low Bank Market. Set hours for each business and look again when it closes.
13. **Unknown.** Compare the same panes at noon and midnight, especially the two markets. Check for bright bars after the lights go out.

## Measuring the parking walk

The diner stands at (-8, -31.41) in its square, turned halfway round.
Its door is 4 m along the model’s front. Measured from Main, the door
is at (-8, 14.59) because the square’s middle is 50 m from Main.
The check starts at (-14.5, 31) and goes by the sidewalk at z = 9.
That gives 22 + 6.5 + 5.59 = 34.09 m.
