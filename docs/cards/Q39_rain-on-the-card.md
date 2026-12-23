# Q39: a person soaked in the rain says so on their card

**Who:** not yet given. **Model:** Sonnet, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** now.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** `mods/base/people/deeds.json` (the `rain` row), `_mood_words` in `mods/base/scripts/people.gd`, `tools/card.gd`.
**Must not touch:** the value of rain or any mood number; umbrellas, hurrying, doorways; the other thoughts' words; the tastes proposed in `docs/people_rain.md`, which are not approved.

**What is true today** (each fact with where it was read)
- A player reported on 2026-12-19 that people in the rain show no dislike of it, on the card or in how they act.
- Half was built after that. Iteration 901 gave the card a mood line, and the rain thought says "soaked in the rain" with the feeling "Fed up" (`mods/base/people/deeds.json`).
- `_mood_words` leaves the feeling out when a person is in the best mood. So a cheerful one reads "In good spirits, soaked in the rain" (`mods/base/scripts/people.gd`; from the manager's notes).
- The thought comes to anybody with no umbrella and no doorway while a player is within 60 m (`core/mood.gd`). No check covers it.

**Do**
1. In `tools/card.gd`, stand a cheerful person with no umbrella in the rain. Let the thought come by itself. Open the card as a player does. It must name the rain and must not say "In good spirits". The same on the guest, reading the label the guest sees. It must fail on today's code.
2. Let a thought's row carry `"always": true`, and use its feeling even in the best mood. Set it on `rain` only.
3. Change rain's feeling to "Not enjoying this", so it differs from the mood called "Fed up".
4. Follow it once: rain starts, a person gets wet, the card says so; they reach a doorway or the rain stops, and the line goes within 20 seconds.

**Done when**
- A wet person's card shows it. A person under an umbrella or in a doorway says nothing of rain.
- **Check:** `CARD: PASS` on host and guest with the rain verdict. `tools/check.sh weathers_people` gives what it gave before.
- **Shown to fail:** `--card-break=rain` (the row's `always` ignored) prints `CARD: FAIL`. Add it to `tools/sweep.json`.
- **Guest:** part of the check.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the card in the rain.

**If a choice comes up:** everybody dislikes being soaked. If the line stays longer than 20 seconds, report how long and leave the 20 (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** Q41 if this machine can open a window, else Q42.
