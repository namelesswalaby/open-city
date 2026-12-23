# Q43: hitting back at somebody who hit you first is not a crime

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** a new `core/first_blow.gd`, `mods/base/scripts/police.gd` (`not_a_crime`), `mods/base/crimes/assault.json`, a new `tools/who_started.gd`.
**Must not touch:** the court (that it weighs who started is the next piece), murder, weapons, the star levels, how people decide to fight.

**What is true today** (each fact with where it was read)
- Nothing records who landed the first blow. Any player's blow on a person counts as assault, even when that person hit first (`mods/base/crimes/assault.json`; from the manager's notes).
- `assault.json` has a key, `unless`, that names one mark which makes a blow no assault. Today it is `fatal`, so a killing is murder instead (the same file; `mods/base/scripts/police.gd`).
- Both kinds of blow already announce themselves: `npc_struck` and `npc_hurt` (`core/npc.gd`).
- No officer goes after a person who hit a player. `mods/base/scripts/chases.gd` shows an officer taking somebody down.

**Do**
1. Write the check, `--whostarted`: a person strikes a player, the player strikes back once with bare hands, an officer watches from 10 m. Today the player gets the star, so it must fail.
2. Write the record, host only: for each pair, who landed the first blow and when. It is forgotten 30 seconds after their last blow, a number in `mods/base/police/response.json`. A miss starts nothing.
3. When a player hits somebody who struck first, mark the event `defending`. Let `unless` take a list, and give it both marks.
4. An officer who sees the first blow goes for the person who struck it. Nobody is sent from the station for it. The same between two people.
5. The starter's card shows the deed if you saw it.

**Done when**
- They strike first: no star for you, and the officer takes them. You strike first: the star comes as today. After 31 seconds the record is gone.
- **Check:** `WHOSTARTED: PASS`, having failed first. `tools/check.sh fight brawl policeguns court` still passes.
- **Shown to fail:** `--whostarted-break=forget` (no record kept) prints FAIL.
- **Guest:** a guest who is struck has no star and sees the officer take the other person.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.

**If a choice comes up:** bare hands only; a gun, a blade, a car or a killing is still a crime. If the officer's part grows too long, land steps 1 to 3 and say so. Two blows in the same instant: nobody started it, and today's rule holds (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q44, if nobody has it.
