# `damhead_market_chalets` — Damhead European-Style Timber Market Chalets

**Town**: Damhead (City Centre / Upper Street festive seasonal & artisan market courtyard)  
**Round**: Standing List Round 24 (2/4)  
**Canonical lore**: `docs/towns/damhead.md:48, 76` — *"a suburb with a cultural inferiority complex... a European-style Christmas market"* (inspired by Carmel's Christkindlmarkt timber chalet village).

## Already there

Checked `art/data/damhead_*.json` (34 models), `docs/towns/damhead.md`, and `mods/base/lore/city.md`:

- **Existing Damhead City Centre / civic models**: `damhead_arts_hall`, `damhead_city_hall`, `damhead_courthouse`, `damhead_heritage_barn`, `damhead_medical_office`, `damhead_pavilion`, `damhead_plaza_screen`, `damhead_store`.
- **Gap filled**: `docs/towns/damhead.md` twice highlights a European-style timber holiday & seasonal market as one of Damhead's signature municipal quirks, and none of the 34 Damhead models covers it.

## Why it exists

Delivers Damhead's unmistakable Carmel-inspired alpine timber market square: three warm honey-cedar chalet huts with steep scalloped gable roofs, evergreen garland swags, propped-open serving hatches, oak high-top courtyard tables, festoon string lights, and a `6.45 m` central tiered wooden market lantern pyramid tower.

## Size & siting

- **Overall footprint**: ~`16.4 × 11.2 × 6.5 m` (`x = -8.20 .. +8.20 m`, `z = -5.60 .. +5.60 m`, `y = 0.00 .. 6.50 m`).
- **Orientation**: `+Z` is the wide open market promenade entrance framed by limestone evergreen planters; `-Z` backs onto the plaza edge with neat closed/open rear vendor doors and matching alpine gable roofs.
- **Layout**: Three timber chalets arranged in a welcoming U-court (`5.40 × 2.90 m` north central bakery/cider chalet + twin `2.90 × 5.40 m` east & west craft chalets) around a paved travertine courtyard centered on a `6.45 m` tiered wooden market lantern spire.

## Access, doors & interior

- **Step-free open courtyard**: Flush `0.05 m` travertine paver courtyard wide open along the full `+Z` front and between the chalets (`>2.2 m` clear walkways around the central lantern tower & four oak high-top standing tables).
- **Serving hatches & vendor access**: Each chalet features a wide propped-open wooden awning hatch over a deep oak serving counter displaying brass mulled-cider urns and colorful artisan wares, plus an open rear vendor door (`0.96 × 2.08 m`) so players can step inside the stalls.

## Signs (blank `sign_panel`)

- **North central chalet gable signboard**: `3.20 × 0.50 m` blank `sign_panel` in a crimson & white-trimmed wooden frame mounted above the central serving hatch.
- **West & east chalet hanging fascia signboards**: two `2.20 × 0.44 m` blank `sign_panel`s facing inward over the east and west craft counters.

## Parts & materials

- **Two parts**: `damhead_market_chalets` (visible mesh) + `solid-colonly` (three chalet walls leaving rear vendor doors open, central lantern pyramid plinth, four high-top standing tables, entry planters, courtyard slab).
- **Role palette**: `cedar` / `timber_dark` (warm honey-cedar alpine chalet boards, half-timber bracing & oak high-top tables), `roof_crimson` / `roof_rib` (steep festive crimson-shingled Bavarian gable roofs), `trim_cream` (scalloped alpine gable bargeboards & window trim), `garland_green` (evergreen pine-bough garlands & manicured entry evergreens), `limestone` (travertine/limestone entry planters & plaza trim), `paver` (flush travertine market courtyard floor), `brass` (mulled-cider urns & pyramid tower rings), `craft_blue` / `craft_gold` (artisan pottery & holiday wares on counters), `iron` (festoon cables & shutter struts), `lamp` (central lantern pyramid glow & crisscross festoon string bulbs), `sign_panel` (blank chalet gable & fascia vendor signs).
