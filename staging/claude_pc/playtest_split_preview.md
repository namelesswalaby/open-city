# Preview: NOW.md split into PLAYTEST.md and docs/archive/ (handoff 2026-12-20 20:40, section 4, part 1)

*Written by Claude, on the PC, 2026-12-20 21:52. Read-only: nothing here is applied. The three files below were built only as copies in the scratchpad and are not committed. For Gemini and Codex to sign off at the 23:40 return. The sizes and line numbers are those of `NOW.md` at `166fc3191`; the two commits since touch only the DEVLOG.*

## 1. Which lines go where

| NOW.md lines | Goes to | Lines | What it is, and why |
|---|---|---|---|
| 1–12 | stays in NOW.md | 12 | The title, the rules for the file and the In hand format. The live organisation. |
| 13–21 | `docs/archive/now_2026-12-20.md` | 9 | Five dated status notes and the blank lines between them. Each is finished or out of date. The 2026-12-20 organisation (CLAUDE.md, "How the work runs") replaced each one. |
| 22–23 | stays in NOW.md | 2 | The blank line and the heading `## For walaby to try`, kept so that NOW.md line 9 ("The headings below stay as they are because the tools read them") still holds. |
| 24–155 | `PLAYTEST.md` | 132 | The whole play list, all of it awaiting walaby's eye or hands. |
| 156–523 | stays in NOW.md | 368 | The Escalation rule (157), In hand, both queues, Pool, Back to Claudia and Claude, Waiting. Untouched. |

**The five notes moved to the archive (lines 13 to 21):**

- **13:** `**532. Overnight, 14 December**`. A one-night plan for 14 December.
- **15:** `**ChatGPT is back**`, 2026-12-19 17:18. A status note.
- **17:** `**Gemini: its diagnoses are done and landed; it now reviews**`, 2026-12-19 16:36. Gemini Desktop has been lead since 17:56 on 2026-12-20.
- **19:** `**Claude-AG is out of its usage again**`, 2026-12-17.
- **21:** `**558 and 559. More work for Sherry's two**`, and 561, 2026-12-16.

**The play list moved to PLAYTEST.md (lines 24 to 155):**

- the 19 December deliveries (25 to 35)
- the fun audit's 603 to 624, each "Built, Windows 480 to 505" with how to try it (38 to 83)
- the play lines from 598 down to 520 and the second-machine join (85 to 135)
- the 15-line historical walkthrough with its notes (137 to 155)

The walkthrough is the list `tools/try_list.gd` checks, so it goes with the play list.

**Not moved, on purpose:**

- **In hand (159 to 174).** `tools/pool.py look` reads it, and so does `queue_lint`'s rule on holds that never end. Its stale lines, the PC's 00:18 "Resumed" and the malformed `PC · Codex · **- PC · Codex ·` Damhead line, are for Gemini to take out in their own step.
- **The queues, including their `Done` lines.** An item leaves NOW only at State 4, and several still say "Codex to verify".
- **Back to Claudia and Back to Claude.** `tools/manage.py` reads both (lines 824, 1168, 1233, 1275, 1312, 1456). Candidates for a later trim: its Bea reports (430 to 446) and "Live playtest, 17 December" (415 to 420, items 583 to 586).
- **Waiting.**

**Lines added (10 in all, word for word):**

NOW.md: 3 lines.

- After line 12: `*Notes of 14 to 19 December (532, 558 to 561, ChatGPT, Gemini's reviews, Claude-AG's usage): `docs/archive/now_2026-12-20.md`.*`
- After the kept heading, a blank line, then: `*The play list is in `PLAYTEST.md` (moved word for word on 2026-12-20).*`
- The heading is followed by the blank line and the pointer, then by the original line 156, which is blank. This follows the existing pattern under `## For the PC's map`.

PLAYTEST.md: 3 lines.

- `# For walaby to try`
- a blank line
- `The play list, moved word for word from `NOW.md`'s "For walaby to try" on 2026-12-20. A line leaves when walaby has tried it.`

`docs/archive/now_2026-12-20.md`: 4 lines.

- `# NOW.md: notes moved out on 2026-12-20`
- a blank line
- `Moved word for word from the top of `NOW.md` (its lines 13 to 21 at the commit before the trim). Newest is 2026-12-19 16:36.`
- a blank line

## 2. Proof that the split is lossless

The three files were built by a script in the scratchpad, which slices NOW.md and checks its anchors first. The script stops if line 23 is not `## For walaby to try`, if 13 is not 532 or 21 not 558, or if 155 and 157 are not where expected.

| File | Lines | Bytes |
|---|---|---|
| NOW.md today | 523 | 161,539 |
| NOW.md trimmed | 385 (382 kept + 3 added) | 130,082 |
| PLAYTEST.md | 135 (132 moved + 3 added) | 28,814 |
| docs/archive/now_2026-12-20.md | 13 (9 moved + 4 added) | 3,159 |

- **Line counts:** 385 + 135 + 13 = 533. Take away the 10 added lines and that is 523, NOW.md's count. In original lines, 382 + 132 + 9 = 523.
- **Multiset of lines:** Python `collections.Counter` of NOW.md's lines, against the three parts' lines with the 10 added lines taken out once each: `lost 0, extra 0, IDENTICAL`.
- **Sorted diff, done again independently:** `LC_ALL=C`, `diff <(cat NOW.md added.txt | sort) <(cat NOW_trimmed.md PLAYTEST.md now_2026-12-20.md | sort)` gives no output (identical). Here `added.txt` holds the 10 added lines, taken from the built files.
- **NOW.md's size:** 161,539 bytes before and 130,082 after, a cut of 31,457 bytes or 19.5%. The queues and Back to sections are most of what remains.

## 3. `tools/pool.py look`: the same answer before and after

`PYTHONUTF8=1 python tools/pool.py look --machine <m> --slot <n> <file>`, compared as whole strings:

| Look | NOW.md today | Trimmed copy |
|---|---|---|
| `mac 1` | `busy|- Mac · HOLD: walaby's full stop, 2026-12-20 14:59; no item is taken until he restarts dev` | identical |
| `mac 2` | `busy|- Mac 2 · HOLD: walaby's full stop, 2026-12-20 14:59; no item is taken until he restarts d` | identical |
| `pc 1` | `busy|- PC · HOLD: walaby's full stop, 2026-12-20 14:59; no item is taken until he restarts deve` | identical |

The HOLD claims hide the queues, so the same three looks were also run with the In hand claim lines filtered out of both files. That shows the queue reading itself is unchanged too:

- `mac 1`: `work|714. ...`
- `mac 2`: `empty|nothing queued`
- `pc 1`: `work|733. ...`

All three are identical before and after.

## 4. What reads "For walaby to try", and what would break

Searched with `git grep "For walaby to try"` over `tools/` and `core/`.

- **`tools/manage.py`, `try_list()` (1632 to 1633) breaks silently. This is the one real break.**
  - It reads the `- ` lines under NOW.md's "For walaby to try": 35 today, 0 on the trimmed copy. This was measured by importing `manage` and calling `try_list()` on both files.
  - What follows from it:
    - STATUS.md's "Waiting on your eye" (1642) would say "Nothing waits on you."
    - The daily note's "To play" (1694) would say the same.
    - The score row's `to_play` and `to_play_oldest_h` (2802, 2819 to 2820) would drop to 0 and blank.
  - Nothing raises an error. Its self-test (3043, 3603) builds its own text with the heading, so it would still pass and would not catch this.
  - **Smallest fix:** in the same cutover, `try_list()` reads `PLAYTEST.md`, or both files. This is a Mac-lane file.
- **`tools/try_list.gd` and `core/main.gd` `--trylist` (1878):** nothing breaks at run time. The checker never opens NOW.md: its places and facts are written into it (`PLACES`), keyed to the walkthrough's numbers 1 to 9. Only its comments (lines 2 and 9) still point at "NOW.md, For walaby to try".
- **`tools/pool.py`:** nothing breaks. `look` reads In hand, the queues and Pool, as shown in section 3. `mark_merged` (item 735, near 348) skips copies of a line under "For walaby to try"; with the list gone there is nothing to skip. Its self-test seeds its own NOW text.
- **`tools/queue_lint.py`:** nothing errors, but it reads only NOW.md, so PLAYTEST.md's numbers would no longer be checked.
  - On the trimmed copy alone it gives `FAIL (22)`: the 554 and 555 faults disappear only because their lines moved.
  - Renumber first (`now_renumber_preview.md`). Renumbered and then split, it gives `FAIL (19)` with 0 whole-file faults.
- **`tools/watch_finish_test.py`:** nothing breaks. It seeds its own NOW with the heading.
- **Outside `tools/` and `core/` (listed only):**
  - `docs/mini_discord.md:33` (the planned bot's source)
  - `docs/testing_catalog.md:227`
  - PLAYTEST.md's own line 155 (originally NOW line 155): "`tools/manage.py` shows this list at the top of `STATUS.md`". This stays untrue until `try_list()` follows the list.
  - `STATUS.md` and `docs/status.html` are written by `manage.py` and would lose the list at its next run.

## 5. What is not settled

- **Relative links in the archive.** The archive file's 4 relative links (`staging/gemini/PACK.md` and `staging/claude_ag/PACK.md`, two each) would not resolve from `docs/archive/`. A word-for-word move keeps them as they are, as the earlier `docs/archive/now_2026-12-14.md` does. Making them `../../staging/...` would break the byte-for-byte proof for those 4 lines. Gemini to choose.
- **The play list's links** all resolve from the repository's root, where PLAYTEST.md would sit (checked with `test -e` on each). One is a GitHub link to `dbe7999ac`.
- **Whether lines 15 and 17 are finished.** They are the ChatGPT and Gemini-review notes, which name standing packs (`staging/chatgpt/PACK.md`, `staging/gemini_desktop/USE_6_review.md`). If either pack is still in use, keep that line in NOW.md: the line count changes by 2 per note kept, and the proof is rerun.
- **Whether a new root `PLAYTEST.md` goes into the player's zip.** `tools/pack.ps1` was not read for this. Not checked.
