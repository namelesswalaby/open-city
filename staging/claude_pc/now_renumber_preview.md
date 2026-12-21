# Preview: NOW.md's duplicate item numbers (handoff 2026-12-20 20:40, section 4, part 1)

*Written by Claude, on the PC, 2026-12-20 21:52; revised 22:05 for Codex's 21:59 check (rechecked at `c2b21bed3`). Read-only: nothing here is applied. NOW.md, the DEVLOG and every tool are unchanged. The proposal was applied only to a copy of NOW.md in the scratchpad, never committed. For Gemini and Codex to sign off at the 23:40 return.*

Rechecked at `c2b21bed3`. NOW.md now has 524 lines: `c2b21bed3` added one line at 493, the first under Waiting (Oxgate's downtown on an island; it names none of 554, 555, 574 to 576, 580, 761, 764 or 772). Lines up to 492 are numbered as at `166fc3191`; every line after it moved down by one, and the tables below give the new numbers. The lint's output is byte for byte the same at `c2b21bed3` as at `166fc3191`, and so is its output on the renumbered copy (rebuilt from `c2b21bed3`). `tools/queue_lint.py` reads `NOW.md` (or the file named as its first argument) and ends `QUEUE_LINT: PASS` or `FAIL (n)`.

## 1. What `queue_lint` reports today: FAIL (24)

`PYTHONUTF8=1 python tools/queue_lint.py`, exit 1, output word for word:

```
WARN: Queue for the Mac (Claudia), in order: nothing a builder may take for slot(s) 2, 3, 4, 5, 6
WARN: high effort with no reason given: 0 line(s)
FAULT: whole file: item 554 appears twice or more, naming 3 different jobs: 'the navy suit windows 407' (For walaby to try); 'human figures and seating' (For walaby to try); 'check the 22 new outfits by gully s in daylight an' (Waiting) (mend: renumber all but one)
FAULT: whole file: item 555 appears twice or more, naming 2 different jobs: 'gully s windows 402' (For walaby to try); 'gully s burgers fries elm street center' (Queue for the PC (Claude), in ) (mend: renumber all but one)
FAULT: whole file: item 574 appears twice or more, naming 3 different jobs: '576 kestrel and sedan two races and the camera sta' (For walaby to try); '0 716 multiplayer crash and upstream inlet' (Queue for the PC (Claude), in ); 'playtest verification' (Waiting) (mend: renumber all but one)
FAULT: whole file: item 575 appears twice or more, naming 2 different jobs: 'oxford detail pass oxgate in game' (Queue for the PC (Claude), in ); 'oxgate motors' (Waiting) (mend: renumber all but one)
FAULT: whole file: item 580 appears twice or more, naming 2 different jobs: '17 dec evidence' (Back to Claude); 'collar self drive windows 413' (Back to Claude) (mend: renumber all but one)
FAULT: In hand: a pause or hold with no end: Mac · HOLD: walaby's full stop, 2026-12-20 14:59; no item is taken until he restarts dev (mend: add `until:` and what ends it, a time or an event)
FAULT: In hand: a pause or hold with no end: Mac 2 · HOLD: walaby's full stop, 2026-12-20 14:59; no item is taken until he restarts d (mend: add `until:` and what ends it, a time or an event)
FAULT: In hand: a pause or hold with no end: PC · HOLD: walaby's full stop, 2026-12-20 14:59; no item is taken until he restarts deve (mend: add `until:` and what ends it, a time or an event)
FAULT: In hand: a pause or hold with no end: PC · **Resumed 2026-12-20 00:18** (walaby, answering the week's plan: "Resume today"; pa (mend: add `until:` and what ends it, a time or an event)
FAULT: Queue for the Mac (Claudia), in order: red item 708 sits below new work (item 707) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the Mac (Claudia), in order: red item 667 sits below new work (item 707) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the Mac (Claudia), in order: red item 672 sits below new work (item 707) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the Mac (Claudia), in order: red item 673 sits below new work (item 707) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the Mac (Claudia), in order: red item 674 sits below new work (item 707) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the Mac (Claudia), in order: red item 675 sits below new work (item 707) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the Mac (Claudia), in order: red item 676 sits below new work (item 707) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the Mac (Claudia), in order: red item 677 sits below new work (item 707) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the Mac (Claudia), in order: red item 653 sits below new work (item 707) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the Mac (Claudia), in order: red item 654 sits below new work (item 707) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the Mac (Claudia), in order: red item 537 sits below new work (item 707) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the PC (Claude), in order: red item 723 sits below new work (item 738) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the PC (Claude), in order: red item 638 sits below new work (item 738) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the PC (Claude), in order: red item 692 sits below new work (item 738) (mend: move it above, plan step 6: reds first)
FAULT: Queue for the PC (Claude), in order: red item 542 sits below new work (item 738) (mend: move it above, plan step 6: reds first)
QUEUE_LINT: FAIL (24)
```

24 faults:

- 5 whole-file number faults: items 554, 555, 574, 575 and 580.
- 4 In hand holds with no `until:`.
- 11 Mac reds below new work: 708, 667, 672 to 677, 653, 654 and 537, all below item 707.
- 4 PC reds below new work: 723, 638, 692 and 542, all below item 738.

The handoff's "19 existing faults" are the 19 that are not number faults: 4 holds and 15 reds-first.

## 2. The five numbers: every line, and what each one is

Line numbers are NOW.md's at `166fc3191`. "Defines" means `whole_file_ids()` reads the line as naming the item. Other lines only mention the number.

### 554: one job, three titles. Keep 554 everywhere. Renumber nothing.

| Line | Section | Defines? | First 100 characters |
|---|---|---|---|
| 113 | For walaby to try | yes | `- **554. The navy suit, Windows 407** — [Four builds](pictures/windows407/suit.jpg), [profile](pictu` |
| 121 | For walaby to try | yes | `- **554. Human figures and seating** (walaby, 2026-12-15) — [Bench, crowd, ragdoll and vehicle check` |
| 516 | Waiting | yes | `- 554. Check the 22 new outfits by Gully’s in daylight and wet darkness. Measure resident memory and` |
| 344 | Queue for the PC | no (says "Windows 554") | `642. [sonnet medium] (the same: "the cop car still sounds like a lawn mower, I thought we overhauled` |

All three defining lines are item 554, "Human figures and seating" (NOW `4b80d21ff`, 2026-12-15).

- Windows 407 was headed "(554)".
- The Waiting line's "22 new outfits" is the remainder of the In hand claim that Windows 414 (`f6bef2f32`) took out: "PC · 554, finish the street set after Windows 407. Fit the remaining 22 outfits ...".

Giving them three numbers would break "one number, one job" the other way round. **Proposal:** give all three lines the same bold title. For example, line 113 becomes `- **554. Human figures and seating** — The navy suit, Windows 407: [Four builds]...`.

### 555: one job, two titles. Keep 555. Renumber nothing.

| Line | Section | Defines? | First 100 characters |
|---|---|---|---|
| 115 | For walaby to try | yes | `- **555. Gully’s, Windows 402** — [Day](pictures/windows402/gullys_day_hero.png), [rain at night](pi` |
| 368 | Queue for the PC | yes | `555. [sonnet medium] (walaby, 2026-12-15) **Gully’s Burgers & Fries, Elm Street Center** — PC map la` |

Windows 383 and Windows 402 were both headed "(item 555)" and "(555)". **Proposal:** line 115 takes the queue's title, `- **555. Gully’s Burgers & Fries, Elm Street Center** — Windows 402: [Day]...`.

### 580: one job, two titles. Keep 580. Renumber nothing.

| Line | Section | Defines? | First 100 characters |
|---|---|---|---|
| 468 | Back to Claude | yes | `- **580 · 17 Dec evidence.** [Release to Plat](staging/chatgpt/driving/first_trip.md) reached 33/33.` |
| 470 | Back to Claude | no ("580 follow-up" is not a definition) | `- **580 follow-up. [Controlled pass and first trip](staging/chatgpt/driving/README.md)** — Studio. K` |
| 472 | Back to Claude | yes | `- **580. Collar self-drive, Windows 413** — PC. In a road car with no waypoint, N cruises the ring. ` |
| 109 | For walaby to try | no (a mention: "Self-drive (580)") | `- **574–576. [Kestrel and sedan, two races and the camera](staging/chatgpt/driving/README.md)** — At` |
| 350 | Queue for the PC | no (a mention: "Resume after 580") | `574. [opus medium] **0.716 multiplayer crash and upstream inlet** — PC. Resume after 580. Isolated c` |
| 504 | Waiting | no (says "Windows 580") | `687. [opus high] **Researched first (walaby, 2026-12-20 14:44: "why dont you put it to the crucible"` |

Item 580 is self-drive. Line 109 says "Self-drive (580)", and the 17 December evidence is the self-drive trip to Plat, commit `a80346e1b` "(580)". **Proposal:**

- line 468 becomes `- **580 · Collar self-drive** — 17 Dec evidence. [Release...`
- line 472 becomes `- **580. Collar self-drive** — Windows 413, PC. ...`

### 574 and 575, and 576 (which the tool cannot see): two jobs. The PC's take new numbers.

| Line | Section | Defines? | Which job | First 100 characters |
|---|---|---|---|---|
| 109 | For walaby to try | yes (574 only: a range defines its first number) | the Studio's races | `- **574–576. [Kestrel and sedan, two races and the camera](staging/chatgpt/driving/README.md)** — At` |
| 350 | Queue for the PC | yes | the PC's 574 | `574. [opus medium] **0.716 multiplayer crash and upstream inlet** — PC. Resume after 580. Isolated c` |
| 514 | Waiting | yes | the PC's 574 | `- **574 · playtest verification** — See the individual checks in DEVLOG. The two-copy suite remains ` |
| 511 | Waiting | no ("under 574") | the PC's 574 | `- **582. Host crash at the North Side school.** Windows 430 reproduced the light errors on the rig a` |
| 356 | Queue for the PC | yes (575); mentions 574 ("After 574") | the PC's 575 | `575. [opus medium] (walaby, 2026-12-16) **Oxford detail pass, Oxgate in game** — PC art. After 574, ` |
| 358 | Queue for the PC | no ("Lettering for 575 and 576") | the PC's 575 and 576 | `**Lettering for 575 and 576** (walaby, 2026-12-16). The two businesses should have distinct letterin` |
| 513 | Waiting | yes | the PC's 575 | `- **575 · Oxgate Motors** — Overlay built, placement and matching Gully’s checked by the generator. ` |
| 512 | Waiting | not seen by the tool (it reads 576 only at the start of a range) | the PC's 576 | `- **576 · Walaby’s Road Stop** — 545 resumed for the requested detail pass. Front doors, dining, cou` |
| 476 | Back to Claude | no ("resumed under 576") | the PC's 576 | `- **545. Walaby’s Road Stop · shop detail resumed under 576** (2026-12-16). [Road Stop 005 and the E` |
| 329 | Queue for the PC | no ("detail check from 576") | the PC's 576 | `636. [sonnet medium] **Walaby’s Road Stop, drive and walk the finished approach** — PC, includes the` |
| 30 | For walaby to try | no (says "Windows 574 and 575") | neither | `- **650 · Gully’s.** Windows 574 and 575, ending at 86e0f2479. Try the drive-through, then look at t` |
| 313 | Queue for the PC | no (says "1,575 ft", a distance) | neither | `660. [opus high] **Done, Windows 596 (2026-12-20 13:08), 0.1.737: the east end rebuilt, checked by C` |

**Who had the numbers first.** The repository's record:

- The Studio claimed 574 (a handbrake pass), 575 (the Plat race) and 576 (the Old Pit race) in `54519655c`, pushed 2026-12-16 22:47 ("Claim two races and handling for Studio (574–576)"). Its results came in `3ee5dc4a8` at 23:32.
- The PC's 574, 575 and 576 first reached the repository in `f6bef2f32` (Windows 414), pushed 2026-12-17 09:19. Its DEVLOG entries "PC work in progress" are dated 2026-12-16 21:58 and 22:22, but they say "Work held locally" and were pushed in that same commit.
- Where the PC got those numbers is not recorded in the repository: most likely the main chat or the plan doc. **Not checked.**

**Proposal:** the Studio's races keep 574 to 576. They were pushed first, and `pictures/studio574/` and `staging/chatgpt/driving/README.md` carry the number. The PC's three take new numbers:

| Old | New | The PC's job | Lines changed in NOW.md |
|---|---|---|---|
| 574 | **761** | 0.716 multiplayer crash and upstream inlet | 350 (`761. [opus medium] ...`), 356 (`After 761,`), 511 (`under 761.`), 514 (`- **761 · 0.716 multiplayer crash and upstream inlet** — playtest verification. See ...`) |
| 575 | **764** | Oxford detail pass, Oxgate in game (Oxgate Motors) | 356 (`764. [opus medium] ...`), 358 (`**Lettering for 764 and 772**`), 513 (`- **764 · Oxford detail pass, Oxgate in game** — Oxgate Motors. Overlay built ...`) |
| 576 | **772** | Walaby’s Road Stop, detail pass (545 resumed) | 329 (`detail check from 772.`), 358, 476 (`resumed under 772**`), 512 (`- **772 · Walaby’s Road Stop** — ...`) |

Lines 514 and 513 take their queue line's bold title. Otherwise the tool would read "761 · playtest verification" and "764 · Oxgate Motors" as different jobs. Their old words stay, after the dash.

576 is not one of the tool's faults. It is the same collision as 574 and 575: line 512 is the PC's 576 and line 109 is the Studio's. The lint cannot see it because "574–576" defines only 574. The proposal renumbers it with the others, and "Lettering for 575 and 576" names both.

**Why 761, 764 and 772.**

- The highest item number in NOW.md and the DEVLOG is 738.
- The other series run higher: DEVLOG headings to Iteration 754 and Windows 609, builds to 0.1.744.
- `grep -cw` finds 755 to 760, 762, 763, 765 to 771 in NOW.md or the DEVLOG (mostly coordinates and timings). 761, 764 and 772 appear 0 times in either file.
- `git grep -lwE "(item|items|Iteration|Windows) N|0\.1\.N"` finds them in no file.
- So a later grep for each new number finds only its item.

**The cost:** the item counter, now at 738, must skip 761, 764 and 772 when it gets there. If Gemini prefers the next free item numbers, 739, 740 and 741 are free as items, but they are already DEVLOG headings (Iterations 739 to 741, builds 0.1.739 to 0.1.741).

## 3. What else names the renumbered items (listed, none changed)

Search used: `git grep -nwE "57[456]"` over `*.md *.py *.gd *.ps1 *.sh *.html`, with coordinates, decimals and the `Windows`, `Iteration` and `0.57x` forms filtered out, plus `git grep -nE "item 57[456]|items 57[456]|\(57[456]\)|57[456]'s"`.

- **The PC's 574 (to become 761):**
  - `DEVLOG.md:71769` (`**574.** On the host recording of 0.716 ...`)
  - `DEVLOG.md:72026` (`Item 592 under 574 and 582.`)
- **The PC's 575 (to become 764):**
  - `DEVLOG.md:71762` (`575 and 576. The Oxford detail pass starts with Oxgate Motors ...`)
  - `staging/gemini_desktop/reply_26_strip_lettering.md:1` (`(item 575)`)
  - `staging/gemini_desktop/reply_26_strip_lettering_checked.md:1, 13, 24` (`item 575`)
  - `staging/gemini/audit_routes/checks.md:91, 171, 191` (`575`)
  - `staging/gemini/checks/check_parking_ada.py:1` (docstring, `Item 551 / 575 / 576 / 636`)
- **The PC's 576 (to become 772):**
  - `DEVLOG.md:71762` (as above)
  - `DEVLOG.md:74258` (`The rest of item 576 ...`)
  - `staging/gemini/audit_routes/checks.md:91, 171, 192` (`576`)
  - `staging/gemini/checks/check_parking_ada.py:1`
- **The Studio's 574 to 576 (keep):**
  - `DEVLOG.md:71788, 71800` (headings)
  - `pictures/studio574/` (used by `staging/chatgpt/driving/README.md:18-23`)
  - `STATUS.md:77` and `docs/status.html:90`, which `tools/manage.py` writes from NOW
- **Not references:**
  - `tools/queue_lint.py:101, 243, 247` use 574 and 575 inside its own self-test text, which does not read NOW.
  - `DEVLOG.md:76056` "weapons (574)" is a pixel width.
  - `DEVLOG.md:76226, 76234` describe the lint's self-test.

**Recommendation:** the DEVLOG is history and is not rewritten. The cutover's DEVLOG entry carries one line, "PC items 574, 575 and 576 of 2026-12-16 to 2026-12-20 are now 761, 764 and 772; the Studio's races keep 574 to 576". The four staging files are also left as written: they are dated records. If Gemini wants them pointed, the smallest change is a "(now 764)" or "(now 772)" after each number.

## 4. The other 19 faults: what each is, and the smallest fix (not applied)

- **4 In hand holds with no `until:`** (the rule of item 394).
  - **The fault:** the three HOLD lines (`Mac`, `Mac 2`, `PC`, 2026-12-20 14:59) and the stale `PC · **Resumed 2026-12-20 00:18**` line. The last is matched by "paused since", and the 14:59 HOLD replaced it.
  - **Smallest fix:** append ` · until: walaby restarts development` to each of the three HOLD lines. For the Resumed line, append ` · until: replaced by the 14:59 HOLD above`, or move it to the archive (the split preview leaves In hand alone, because `pool.py look` reads it).
  - This changes no `pool.py look` answer: the claim prefix still matches.
- **11 Mac reds below new work 707.**
  - **The fault:** the reds at NOW lines 227 to 253 (708, then 709 and 710, then 667, 672 to 677, 653, 654, 537) sit below 707 (line 211, a `Done` line) and below 714 to 720.
  - **Smallest fix:** move lines 227 to 253 as one block to the top of the Mac queue, above 707. Also write 709's and 710's `(red, core)` as `(red) (core)`. The rule matches only `(red)`, so 709 and 710 count as new work, and 667 onwards would still fail below them.
  - **Also seen:** `reds_first()` counts a settled line (`Done` or `Merged`) as new work. That is why `707 ... Done` is the item named. Skipping settled lines there, as `pool.py`'s `is_settled()` does, is a one-line tool change. It is not needed if the block moves, and it is listed only.
- **4 PC reds below new work 738.**
  - **The fault:** 723 (line 311, a `Done ... Codex to verify` line whose tag after the status is `(red)`), 638 (lines 318 to 323), 692 (324 to 326) and 542 (327 to 328), below 738 (line 299).
  - **Gemini's State-4 removal does not clear these.** Once 736 to 738 leave, the first new work is 733 (line 305), and all four fail again, naming 733.
  - **Smallest fix:** move the 638, 692 and 542 blocks to the top of the PC queue. 723 leaves NOW at its own acceptance. Until then, move it with them, or accept one fault until it leaves.
  - The PC is on HOLD, so the order changes no `look` answer now: `pc 1` returns `busy`.

## 5. The proposal, applied to a copy

`NOW_renumbered.md`, in the scratchpad, made by a script that applies 15 exact replacements. Each replacement had to match exactly once, or the script stops.

- It changes 14 lines and the line count is unchanged at 524 (rebuilt from `c2b21bed3`).
- Five of the replacements give the same title: 554 (lines 113 and 516), 555 (115) and 580 (468 and 472).
- Ten renumber: 574 to 761, 575 to 764 and 576 to 772, at lines 329, 350, 356 (twice), 358, 476, 511, 512, 513 and 514.

`PYTHONUTF8=1 python tools/queue_lint.py <the copy>`: **`QUEUE_LINT: FAIL (19)`**.

- **All five whole-file number faults are gone.** `grep -c "whole file"` gives 0.
- **The 19 that remain** are byte for byte the 19 non-number faults of section 1: 4 holds and 15 reds-first.
- **If the copy is also split** as in `playtest_split_preview.md` (renumbering first), its trimmed NOW still gives `FAIL (19)` with 0 whole-file faults.

**Order matters: renumber before the split.** The split alone also drops the 554 and 555 faults from NOW (on the trimmed NOW without renumbering: 22 faults, still 574, 575 and 580). It does that only by moving lines into the play-list file, which the lint does not read, so the Studio-against-PC collision on 574 would go on and nothing would see it.
