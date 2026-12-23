# 542: people on Damhead's terrace and promenade have somewhere to walk (red)

**Who:** not yet given. **Model:** Opus, medium effort. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** Damhead's next drawing (draft 5) has a building or a pavement at the square (75, -59). It has none today, so this card is blocked; Emmett says when it opens.
**Lands on:** main, as soon as it loads and its own checks pass.

**Touches:** one square of Damhead, (75, -59), in `tools/make_region.py`, and its block.
**Must not touch:** the terrace, the promenade and the rest of Damhead's approved layout; the check's rule that small islands of pavement fail.

**What is true today** (each fact with where it was read)
- `walknet_region` fails because two blocks, `damhead_terrace` (75, -61) and `damhead_promenade` (75, -60), form an island: 36 walking points, the next pavement 6,549 m away. People put there have nowhere else to go (DEVLOG, Windows 332).
- The check wants a third block with a pavement joined to them. A trial with a stand-in block at (75, -59) passed (`staging/chatgpt/red_walknet_region.md`).
- Damhead is drawn to draft 4. The streets inside the centre and its buildings are left to draft 5 (`docs/towns/damhead.md`).
- What stands at (75, -59): NOT KNOWN. Who draws draft 5, and when: NOT KNOWN.

**Do**
1. Run the check on today's main and keep its island's size.
2. Build what draft 5 puts at (75, -59), with a pavement that meets both ends of the promenade's.
3. Walk from the terrace, along the promenade, through the new frontage and back.

**Done when**
- A person set down on the terrace can walk through all three blocks. Nothing already built has moved.
- **Check:** `-- --host --walknet --map=base:region` prints `WALKNET: PASS`. The map section that covers the square has no new fault (`python tools/check_section.py list` names them; none is called damhead).
- **Shown to fail:** `--walknet-break` prints `WALKNET: FAIL`.
- **Guest:** a guest walks the same way.
- The load check passes: `LOAD fixed=311 roaming=N`, N from 66 to 89, no `ERROR`, exit 0. The DEVLOG entry says what was not verified.
- **After the landing, not before it:** 1920x1080 pictures from the Windows PC, the game alone: the new frontage from the promenade, on foot.

**If a choice comes up:** build no stand-in. The check stays red and named until the drawing is there (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** ask Emmett.
