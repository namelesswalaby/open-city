# Job card template

Copy the block and fill it. Keep it to one page. Delete no line: write "none" or "NOT KNOWN". No quotes from walaby: the card says what to build.

```
# <number>: <the job in one sentence, as something a player can see or do>

**Who:** <machine and chat>. **Model:** <cheapest that can do it, and effort>. **Checked after by:** Codex; reviewed by Gemini.
**Starts when:** <now, or the thing that must be on main first>
**Lands on:** <main, or the branch it stays on and why>

**Touches:** <the one place or thing, and its files>
**Must not touch:** <the neighbours most likely to be hit by mistake>

**What is true today** (each fact with where it was read)
- <fact> (<file, branch or check line>)

**Do**
1. <step>

**Done when**
- <what a player sees or does, with the number that proves it>
- **Check:** `<command>` prints `<NAME>: PASS`.
- **Shown to fail:** <the fault made on purpose> prints `<NAME>: FAIL`.
- The load check passes. The DEVLOG entry says what was not verified.

**If a choice comes up:** <the default to take> (E). Anything else: tell Emmett in one line, take the cheap way, mark it (E), go on.
**Then:** <the next card>, without asking.
```
