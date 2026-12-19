# Reply 22 (Tolvermill's people), checked by Claude on the PC, 2026-12-18

## What was checked

- **Counts**: all signs and lines are counted right, by script. Every line is 60 characters or fewer.
- **Over its limit**: one new sign, `RENBOL'S GENERAL STORE` (22, against 18). The other long signs (`MILL STREET HARDWARE & PAINT`, `TOLVERMILL VALLEY CLINIC`, `MILL FALLS WASH & DRY`) were given by the brief from earlier sheets.
- **walaby's decision holds**: the mill is the miller's family's, "no Megacorp stake". The stones restarted in 2014. The lore (`mods/base/lore/city.md`) says only that they "set the stones grinding again", so 2014 fills that gap without contradicting it.
- **Against the lore**:
  - Wendwater's works are three miles east, with three shift buses;
  - Megacorp Properties' two boarded houses;
  - the mill stopped in 1962;
  - the store shut in 1979 and opened again in 2007;
  - the water rights are the miller's family's. Lore line 611 says Wendwater's license leases water from them, which fits Gemini's hearing story.
- **Rosters**: every daily place covers its open hours.

## Where it does not fit, or needs walaby

1. **The post office.** The lore says the general store "is also the post office". Gemini makes both true: the 1938 building was the post office until 1968, the store held a counter, and the post office moved back into the 1938 building in 2011. That would let agy's `mill_post_office` model be used. **For walaby**; agy's pack now says to hold that model, not drop it.
2. **The festival as one merged event** (corn day plus boat show, from 2019, Wendwater paying for the tents) is a proposal.
3. **The boat-show structures** (a floating dock, a ferry landing, a launch ramp) are proposals.
4. **`RENBOL'S GENERAL STORE` is 22 characters.** It needs a short form.
5. **Cradwell** (Rayner and Bea) is also used in Stanehollow's reply (Clive and Wes Cradwell), and is close to Cradveld. The Stanehollow window is asked to change theirs.

## Not checked

- Whether the new surnames are real ones, beyond Gemini's word. It flagged Cradwell and Sollmar.
- The 255-foot covered bridge and the 9-foot dam against the models (`art/data/covered_bridge.json`, `mill_dam.json`).
