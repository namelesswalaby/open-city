# Preview: the play list out of NOW.md, and its stale notes to an archive (handoff 2026-12-20 20:40, section 4, part 1)

*Written by Claude, on the PC, 2026-12-20 21:52. Revised 22:05 for Codex's 21:59 check, at `c2b21bed3`.*

*Still a preview: nothing here is applied. The files were built only as copies in the scratchpad, and none is committed. For Gemini and Codex to sign off at the 23:40 return.*

**What changed since the first version (`86fccb3d0`):**

- **Where the files go.** The first version put the play list at the root (`PLAYTEST.md`) and the archive at `docs/archive/now_2026-12-20.md`. As Codex found, both would have reached players. The new places are `staging/PLAYTEST.md` and `staging/now_archive/now_2026-12-20.md`: section 3 shows that the player's zip and the game's updater already leave out everything under `staging/`.
- **How the split is found.** It is now worked out from NOW.md's own headings and anchor lines, through the last line, rather than from fixed line numbers.
- **What the trim breaks.** Section 5 now says plainly that `try_list` reads 0 entries and the lint hides two faults until their readers change.

## 1. The split, worked out from the headings at `c2b21bed3`

NOW.md has **524 lines** at `c2b21bed3`. The script in the scratchpad (`split2.py`) works out the split from these markers, never from fixed line numbers:

- **The notes to archive.** The top notes run from the first to the last paragraph, above the first `## ` heading, that opens with one of `**532. Overnight`, `**ChatGPT is back**`, `**Gemini: its diagnoses`, `**Claude-AG is out` or `**558 and 559.`.
  - It must find all five.
  - Nothing but blank lines may stand between them. Otherwise the script stops.
- **The play list.** It runs from the line after `## For walaby to try` to the line before the next `## ` heading.
  - The `**Escalation**` rule and the blank line before it are not part of it: they stay in NOW.md.
  - The script stops if the heading is missing or appears twice.
- **Everything else stays in NOW.md**, from the Escalation rule **through the end of the file**.

This is what it gives at `c2b21bed3`:

| NOW.md lines | Goes to | Lines | What it is, and why |
|---|---|---|---|
| 1–12 | stays in NOW.md | 12 | The title, the rules for the file and the In hand format. The live organisation. |
| 13–21 | `staging/now_archive/now_2026-12-20.md` | 9 | Five dated status notes, with the blank lines between them. Each is finished or out of date, and the 2026-12-20 organisation (CLAUDE.md, "How the work runs") has replaced it. |
| 22–23 | stays in NOW.md | 2 | A blank line and the heading `## For walaby to try`. Keeping the heading means NOW.md line 9 ("The headings below stay as they are because the tools read them") stays true. |
| 24–155 | `staging/PLAYTEST.md` | 132 | The whole play list. All of it is waiting on walaby's eye or hands. |
| 156–524 | stays in NOW.md | 369 | The Escalation rule, In hand, both queues, Pool, Back to Claudia, Back to Claude and Waiting, down to the last line, `- Item 492 ... is dropped`. |

**The five notes that go to the archive (lines 13 to 21):**

- `**532. Overnight, 14 December**`: a plan for one night.
- `**ChatGPT is back**`, 2026-12-19 17:18.
- `**Gemini: its diagnoses are done and landed; it now reviews**`, 2026-12-19 16:36. Gemini Desktop has been the lead since 2026-12-20 17:56.
- `**Claude-AG is out of its usage again**`, 2026-12-17.
- `**558 and 559. More work for Sherry's two**` and 561, 2026-12-16.

**What the play list holds (lines 24 to 155):**

- the 19 December deliveries
- the fun audit's items 603 to 624, each "Built, Windows 480 to 505", with how to try it
- the play lines from 598 down to 520
- the join from a second machine
- the 15-line historical walkthrough and its notes. `tools/try_list.gd` checks this list, so it moves with the rest.

**What stays, on purpose:**

- **In hand.** `pool.py look` reads it, and so does `queue_lint`'s rule on holds that never end.
- **The queues, including their `Done` lines.** An item leaves NOW only at State 4.
- **Back to Claudia and Back to Claude.** `tools/manage.py` reads both.
- **Waiting.**

**A new line anywhere is kept.** The split was tested on a copy of NOW.md with two lines added: one inside the play list, and one after the last line.

- The ranges moved to 24–156 for the play list and 157–526 kept through the end.
- The new play line landed in PLAYTEST, and the new last line stayed in NOW.
- The check of every line count (section 2) still came out identical.

**Lines added (10 in all, word for word):**

NOW.md (3 lines):

- After line 12: `*Notes of 14 to 19 December (532, 558 to 561, ChatGPT, Gemini's reviews, Claude-AG's usage): `staging/now_archive/now_2026-12-20.md`.*`
- After the heading that stays, a blank line, then: `*The play list is in `staging/PLAYTEST.md` (moved word for word on 2026-12-20).*`

`staging/PLAYTEST.md` (3 lines):

- `# For walaby to try`
- a blank line
- `The play list, moved word for word from `NOW.md`'s "For walaby to try" on 2026-12-20. A line leaves when walaby has tried it.`

`staging/now_archive/now_2026-12-20.md` (4 lines):

- `# NOW.md: notes moved out on 2026-12-20`
- a blank line
- `Moved word for word from the top of `NOW.md` (the five notes above its first section, as of the commit before the trim). Newest is 2026-12-19 16:36.`
- a blank line

## 2. Nothing lost or duplicated, and the same `pool.py look` answers (rerun at `c2b21bed3`)

| File | Lines | Bytes |
|---|---|---|
| NOW.md today | 524 | 162,578 |
| NOW.md trimmed | 386 (383 kept + 3 added) | 131,136 |
| `staging/PLAYTEST.md` | 135 (132 moved + 3 added) | 28,814 |
| `staging/now_archive/now_2026-12-20.md` | 13 (9 moved + 4 added) | 3,183 |

**Line counts.** 386 + 135 + 13 = 534. Take away the 10 added lines and that is 524, which is NOW.md's count. The last line, `- Item 492 ...`, is the last line of the trimmed copy.

**Every line accounted for.**

- **Python's `collections.Counter`.** It counts every line of NOW.md, then every line of the three new files with the 10 added lines taken out once each. Result: `lost 0, extra 0, IDENTICAL`.
- **A second, independent check.** `LC_ALL=C diff <(cat NOW.md added.txt | sort) <(cat NOW_trimmed.md PLAYTEST.md now_2026-12-20.md | sort)` prints nothing, so the two sides are identical.

**NOW.md's size.** It goes from 162,578 bytes to 131,136, a cut of 31,442 bytes (19.3%).

**The links in the moved files.** Moved word for word, the moved lines keep their relative links, which point from the root: `pictures/...`, `staging/...`. Seen from `staging/`, those links would not resolve. There are two choices:

- **(a) Keep the moved lines word for word.** This is the version proved above. The links stay broken in a viewer.
- **(b) Rewrite the links so they resolve.** `](` becomes `](../` in PLAYTEST, on 18 lines, and `](../../` in the archive, on 2 lines. Web links and `#` anchors are left alone.
  - All 35 different link targets in PLAYTEST resolve from `staging/`, and so do the archive's links from `staging/now_archive/`. Each was checked with `test -e`.
  - Undo the rewrite and the line-count check again gives `lost 0, extra 0, IDENTICAL`, so the rewrite loses nothing.
  - **Recommendation: (b).**

**`tools/pool.py look`.** `PYTHONUTF8=1 python tools/pool.py look --machine <m> --slot <n> <file>`, with today's NOW.md and the trimmed copy compared as whole strings:

| Look | NOW.md at `c2b21bed3` | Trimmed copy |
|---|---|---|
| `mac 1` | `busy|- Mac · HOLD: walaby's full stop, 2026-12-20 14:59; ...` | identical |
| `mac 2` | `busy|- Mac 2 · HOLD: walaby's full stop, 2026-12-20 14:59; ...` | identical |
| `pc 1` | `busy|- PC · HOLD: walaby's full stop, 2026-12-20 14:59; ...` | identical |

The hold claims hide the queues behind them. So the looks were also run with the claim lines taken out of both files. These answers are identical too:

- `mac 1`: `work|714. ...`
- `mac 2`: `empty|nothing queued`
- `pc 1`: `work|733. ...`

## 3. Where the files go, so that no player gets them

**The evidence.**

- **`launcher.json`, `leave_out`, at `c2b21bed3`:** `art/`, `preview/`, `launcher/`, `staging/`, `.github/`, `DEVLOG.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `MAC_SETUP.md`, `.gitignore`, `.gitattributes`, `.editorconfig`, `export_presets.cfg`, `NOW.md`.
  - `docs/` is not in the list.
  - There is no `export-ignore` in `.gitattributes`, so `git archive` leaves nothing out by itself.
- **`tools/pack.ps1`, which makes the player's zip.**
  - Line 37 reads the repository's `launcher.json`.
  - Line 61 runs `git archive --format=zip` of the commit, and line 62 unpacks it.
  - Lines 64 to 67 then go through `$conf.leave_out` and remove each entry: `$skip.TrimEnd('/') -replace '/', '\'` joined to the output folder, then `Remove-Item -Recurse -Force`.
  - So `staging/` and everything under it is gone from the zip.
  - A pack made on the PC this evening, `.test/pack/OpenCity` (`launcher.json` written 2026-12-20 20:49, commit `ea0530b87`), agrees. It has no `staging/` and no `NOW.md`, but it does have `docs/archive/` (`inbox_2026-12-05.md` and others).
- **`core/updater.gd`, how a copy updates itself.**
  - Lines 84 to 86 read `leave_out` from the installed copy's own `launcher.json`, once, at start.
  - `_ours()` (lines 443 to 450) refuses a path equal to an entry, or under an entry that ends in `/`.
  - The comparison path filters what to fetch with it and what to remove with it (`changed.filter(_ours)` and `gone.filter(_ours)`, lines 140 and 141).
  - When it falls back to the whole zip, the unpacking skips `not _ours(path)` (line 332).
  - Files held over from an update are filtered the same way (line 265).
  - So a path under `staging/` is never fetched, written or removed on a player's copy.

**The proposal.** Put the play list at **`staging/PLAYTEST.md`** and the archive at **`staging/now_archive/now_2026-12-20.md`**.

- `staging/` has been in `leave_out` since `fd3b89eb9` (2026-12-10 19:34).
- Any copy packed or updated since then carries that list, so neither file reaches a new or an updating copy. NOW.md, the place the lines leave, is in `leave_out` as well.
- So the trim changes no file of a player's copy. On the comparison path, the updater finds nothing to fetch ("changes no file of this copy").
- **One caveat, not checked:** a copy whose installed `launcher.json` is older than 2026-12-10 19:34 still uses the old list. That copy would write `staging/` the first time it updates past that commit. It would do so for any file under `staging/`, not only for these two, so this change adds nothing to that. Whether any such copy is still out there cannot be seen from here.

**If Gemini still wants the root `PLAYTEST.md` and `docs/archive/`** (none of the three files is changed here):

- **`launcher.json`** would need `"PLAYTEST.md"` and `"docs/archive/"` added to `leave_out`. Leaving out `docs/archive/` would also stop new copies getting the archives already there.
  - Note: `docs/archive/` ships today. The archives there already reach every copy (`now_2026-12-10.md`, `now_2026-12-14.md`, `now_2026-12-16.md`, `organisation_2026-12-20*.md`, `inbox_*.md`).
  - Installed copies would keep the ones they have, because left-out paths are never removed.
- **`tools/pack.ps1`** needs no change. It reads the repository's `launcher.json` when it packs, so a new entry is left out of the next zip at once.
- **`core/updater.gd`** would have to change, or the order of the builds would. It filters with the installed copy's old list, read before it compares. So the one update that brings both the new `launcher.json` and the new files would write `PLAYTEST.md` and the archive into every updating copy, and they would stay there for good. Two ways round it:
  - **(i)** Approve a build that only changes `launcher.json`, have every copy update to it, then land the files. This depends on walaby moving the `approved` branch twice.
  - **(ii)** Change the updater so it filters with the union of the installed list and the incoming `launcher.json`'s list, which it would fetch first.

  Either is a change to how players get the game, which is the PC's lane and walaby's to say. `staging/` needs neither.

## 4. What the trim breaks until the readers change

**Said plainly: on the trimmed copy, `tools/manage.py`'s `try_list()` reads 0 entries (35 today), and `tools/queue_lint.py` gives `FAIL (22)` instead of `FAIL (24)`.** The two missing faults are 554 and 555. They are not fixed, only hidden, because their lines moved to a file the lint does not read. Both stay so until their readers change. Neither prints an error.

- **`tools/manage.py`, `try_list()` (lines 1632 to 1633).** It reads the `- ` lines under NOW.md's "For walaby to try".
  - **What goes wrong:**
    - STATUS.md's "Waiting on your eye" (line 1642) would say "Nothing waits on you."
    - The daily note's "To play" (line 1694) would say the same.
    - `to_play` and `to_play_oldest_h` (lines 2802 and 2819 to 2820) would fall to 0 and blank.
    - `STATUS.md` and `docs/status.html` would lose the list at the next run.
    - Its own self-test (lines 3043 and 3603) builds its own text, so it would still pass and would not catch this.
  - **What has to change:** `try_list()` reads `staging/PLAYTEST.md`, or NOW.md and that file together. This file is in the Mac's lane.
- **`tools/queue_lint.py`, `whole_file_ids()` and `__main__`.** They read only NOW.md (or the file given).
  - **What goes wrong:** the play list's numbers stop being checked against the queues.
  - **What has to change:** lint `staging/PLAYTEST.md` alongside NOW.md. And renumber first (`now_renumber_preview.md`): renumbered, then split, the lint gives `FAIL (19)` with 0 number faults on the copy.
- **Comments and documents that would point to the wrong place** (they break nothing that runs):
  - `tools/try_list.gd` lines 2 and 9. The check never opens NOW.md: its places are written into it.
  - `docs/testing_catalog.md:227`
  - `docs/mini_discord.md:33`
  - the moved line 155's own words: "`tools/manage.py` shows this list at the top of `STATUS.md`"
- **Not broken:**
  - `core/main.gd --trylist` (line 1878)
  - `tools/pool.py` (`look`, and `mark_merged`'s skipping of copies under "For walaby to try")
  - `tools/watch_finish_test.py`, which seeds its own NOW
- **Files that would have to change:**
  - `tools/manage.py` and `tools/queue_lint.py`: these two fix the readers.
  - `tools/try_list.gd`, `docs/testing_catalog.md` and `docs/mini_discord.md`: their pointers.
  - and, if the root and `docs/archive/` are wanted instead, `launcher.json` and `core/updater.gd` (section 3).

**Recommendation:** land the split only in the same change as the `try_list()` and lint readers, and after the renumber. Until then it stays a preview.

## 5. Not settled

- **Whether the ChatGPT and Gemini-review notes are finished.** These are lines 15 and 17. They name the standing packs `staging/chatgpt/PACK.md` and `staging/gemini_desktop/USE_6_review.md`. If either pack is still in use, its note stays in NOW.md, and the check of every line count is run again.
- **Whether a copy older than 2026-12-10 19:34 is still out there** (section 3). Not checked.
- **Links (a) or (b)** (section 2). Gemini's choice.
