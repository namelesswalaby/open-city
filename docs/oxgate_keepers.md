# The first ten doors on Oxgate's Main Street

Carl Veldren is 73. Go to Two Chairs at 326 Main between 8 a.m. and
6 p.m. Talk to Carl, then press Use at the chair. Try a cut and choose
Pay to keep it. A short cut costs $15. A shave costs $8. Leave before
paying and you get your old look back.

| Order | Door and keeper | What you get | What it waits for |
|---|---|---|---|
| 1 | 326 Main, Two Chairs. Carl Veldren | A haircut or a shave | The chair uses the prices in `fittings/hairdresser.json` and the host charges through `core/wardrobe.gd`. |
| 2 | 446 Main, Uniforms. Henry Dorvik | Try on work clothes and buy what fits | A fitting room and a list of uniforms |
| 3 | 810 Main, Pennantby Guitars. Curtis Fennock | Take a guitar down and play it | A guitar on the wall |
| 4 | 310 Main, The Vault. Ziggy Tokenby | Play an arcade game and keep a high score | A Cone Run cabinet and a scoreboard |
| 5 | 539 Main, Courthouse Cafe. Dennis Stolver | Sit down for pie and coffee | A menu and seats |
| 6 | 711 Main, Mill Street Doughnuts. Laurel Sornock | Get a doughnut and coffee on the way to work | A menu and service at the counter |
| 7 | 763 Main, The Red Signal. Peter Koldrik | Half-price beer while a train blocks Main | A bar menu and a price tied to the crossing gates |
| 8 | 511 Main, Bail Bonds. Sharon Pellick | Post bail for a friend | A rule for bail and a way to release the friend |
| 9 | 422 Main, Udekanma Pharmacy. Rosalind Okanweze | Treat a hurt leg at any hour | Medicine that treats the injury |
| 10 | 210 Main, Torraghan Taxi. Peg Strelvik | Call a cab | A dispatcher and a driver who can pick you up |

All 187 keepers have hours and lines. Only Carl's service is wired up.
The other 186 entries say `later`. The data is in
`mods/base/people/oxgate_main.json`. The shop script reads it through
`Mods.data("people")`, like the other people files. A square and a
building name identify a shop. The front supplies the doorway and
counter in the model's own coordinates. The hours keeper turns them
with the building. The host picks the person and answers each player.

The shop names here use the new surnames. Look for the painted signs
at the addresses above. The check is `tools/oxgate_keepers.gd`.
