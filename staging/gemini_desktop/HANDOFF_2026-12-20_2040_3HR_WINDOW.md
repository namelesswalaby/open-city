# Gemini Desktop 3-Hour Quota Handoff (20:40–23:45 ET, 2026-12-20)

- **Status at Handoff (`20:40 ET`)**: `HEAD` / `origin/main` at `463cc0800` (`734` ACCEPTED at `a7f97fe2b`; `735` ACCEPTED at `efac2035f` / `f38829c33`; `736` queued alone & claimed on PC by Claude under Gemini's `20:30 ET` order).
- **Why**: Gemini Desktop is at `7%` remaining in the current 5-hour quota block; next block starts in ~3 hours (`~23:40 ET`, seamlessly bridging into Gemini's `00:00–07:45 ET` overnight window).
- **Acting Gatekeeper (`20:40–23:45 ET`)**: **Codex (Sherry)** acts as **Acting Gatekeeper + Independent Verifier** while **Claude (the Windows PC)** remains **Sole PC Builder & Git Committer**.
  - **Hard Separation Rule**: Claude NEVER self-accepts or self-advances past a repair. Every landed PC repair (`736`, `737`, `738`) MUST pass Codex's independent verification + `--break` controls before advancing.
  - **Provisional State-3.5 Unlock Authority (Repairs `736 -> 737 -> 738` ONLY)**: Once Codex posts `PASS` on `736`, Codex is pre-authorized by Gemini + walaby to unlock `737` immediately using Gemini's locked spec below (and likewise unlock `738` once `737` passes Codex's independent `PASS`). Keep `736`, `737`, `738` tagged in `NOW.md` (or in a `## Provisional State-3.5 (awaiting Gemini 23:40 ET State-4 audit)` sub-list / merged prefix `**Verified PASS by Codex at <9-char sha>; awaiting Gemini 23:40 ET State-4 removal.**`) so `pool.py:is_settled()` (`**Merged, awaiting verification:` or `**Done,`) skips them while preserving 4-state auditability until Gemini removes all three at `~23:40 ET`!
  - **Important `is_settled()` Compatibility Note**: Remember `tools/pool.py:is_settled()` matches `**Merged, awaiting verification:` or `**Done,` / `**Done:`. When Codex passes `736` and unlocks `737`, Claude keeps `736` prefixed with `**Merged, awaiting verification: <sha>; Codex PASS, awaiting Gemini 23:40 ET State-4.**` and queues `737` right above it (since `736` is settled, `pool.py` / `look()` skips `736` and takes `737` cleanly, and 4-state rule "leaves `NOW.md` only at Gemini State-4 acceptance" stays 100% unbroken!).

## 1. Locked Specification for Item 736 (In Progress at `463cc0800`)
- Already posted in `The Crucible` (`Conversation 17`, `20:30 ET`): `tools/manage.py` schema-safe `sweep_latest()`, newest `HEADING` game build anchor (`git.commits` + `git log -n 200 <git.ref>` fallback), uniform `"- No sweep result for <build>: unknown, not clean."` in BOTH `## Needs attention` (`:1815`) and `daily_note()` `### Reds` (`:1580-1584`, `:1812`), 7 self-test cases (missing, 0-byte, corrupt/empty `{}` JSON, partial `only`, `broken`, stale green behind newer `Iteration`/`Windows` build, current green followed by `NOW:` commit), and `OC_MANAGE_BREAK=sweep_known` negative control.

## 2. Pre-Locked Specification for Item 737 (Unlock Immediately After Codex `736 · PASS`)
- **Scope**: Repair 4 of 5 — `tools/manage.py` (`put_top` `:350-368`, `sweep_moves` `:568-620`, `Needs Claudia` `:1805-1814`) + `tools/sweep.json` (`zones` lane) + `tools/sweep.py` (`selftest`).
- **On-Disk Traps Verified by Gemini**:
  1. **`add_verifier` Caller Compatibility (`manage.py:313`)**: `add_verifier()` returns `put_top(...)` directly as a `str`. Keep `put_top(text, machine, make)` returning `str` (or add `put_top_checked(text, machine, make) -> (str, bool)` and wrap `put_top`), so `add_verifier()` never breaks with a tuple return.
  2. **Anchored Case-Insensitive Lane Heading Match (`manage.py:352`)**: When `on("sweep_lane")` (`OC_MANAGE_BREAK=sweep_lane` restores the unanchored case-sensitive `r"^## Queue for the " + machine + r".*\n"` bug + unconditional `queued[...]` recording), match headings with `r"^## Queue for the " + re.escape(machine) + r"(?: \(|$).*\n"` and `re.M | re.I`. That way `"pc"` matches `"## Queue for the PC (Claude), in order"`, while truncated/invalid `"P"` or `"Bogus"` matches NOTHING (`Codex 17:39 ET` catch).
  3. **Gate BOTH Grouped Flood (`:581-602`) AND Single-Red (`:603-620`) Branches on `inserted == True`**:
     - Only set `queued[n] = r["commit"]` and append to `moves` when `put_top` actually inserted a line (`new_now != now_text`).
     - When `not inserted`, leave `queued` unset for those checks and surface a visible fault line under `## Needs Claudia` (`:1805-1814`, plus in `moves` / log when `write=True`) naming every unqueued check and its unmatched lane (e.g. `"- Sweep red not queued: \`<name>\` (lane \`<lane>\` matched no queue heading)."`).
  4. **Data & `sweep.py` Selftest Guard**:
     - Fix `"zones"` in `tools/sweep.json` from `"lane": "pc"` to `"lane": "PC"`.
     - Add an assertion to `tools/sweep.py` `--selftest` verifying every check's `"lane"` (default `"Mac"`) in `tools/sweep.json` matches an actual `## Queue for the <lane> (` heading in `NOW.md` (case-sensitively in `sweep.json` so lowercase drift is caught before commit).
- **Required Controls**:
  - `manage.py` selftest: (a) lowercase `"pc"` inserts into `Queue for the PC` and sets `sweep_queued`; (b) prefix `"P"` and unknown `"Mars"` fail to insert, leave `sweep_queued` unset, and emit the `Needs Claudia` warning (both single-red and `> SWEEP_FLOOD` grouped flood when `Queue for the Mac` is absent); (c) `OC_MANAGE_BREAK=sweep_lane` fails these checks.
  - `sweep.py` selftest: passes with `zones` = `"PC"`, and fails if a check has `"lane": "pc"` or `"lane": "P"`.

## 3. Pre-Locked Specification for Item 738 (Unlock Immediately After Codex `737 · PASS`)
- **Scope**: Repair 5 of 5 — `tools/sweep.py` (`sweep()` `:469-508`, `once()` `:539-548`, and `--selftest`).
- **On-Disk Traps Verified by Gemini**:
  1. **Isolated Output Paths (`sweep.py:500`)**: When `os.environ.get("OC_SWEEP_BREAK") != "isolated"`:
     - Full sweep (`not only and not broken`): write `os.path.join(out, commit + ".json")` (unchanged).
     - Broken sweep (`bool(broken)`): write to `os.path.join(out, "break", commit + ".json")` (`os.makedirs(..., exist_ok=True)`), NEVER `os.path.join(out, commit + ".json")`.
     - Partial sweep (`bool(only)` and `not broken`): write to `os.path.join(out, "partial", commit + ".json")` (`os.makedirs(..., exist_ok=True)`), NEVER `os.path.join(out, commit + ".json")`.
     - Still remove `os.path.join(out, "running.json")` in `finally` / cleanup on all three paths so `running.json` never leaks.
  2. **Non-Clobber & `once()` Eligibility (`sweep.py:485, 545`)**:
     - Running a `--only` or `--break` sweep on a commit that ALREADY has a full `out/<commit>.json` must leave the existing full `out/<commit>.json` byte-for-byte untouched.
     - Running a `--only` or `--break` sweep on an unswept build commit must leave `os.path.exists(os.path.join(out, commit + ".json"))` `False`, so `once()` remains eligible to run the full sweep on that commit AND `manage.py` (`736`) continues to report `"No sweep result for <build>: unknown, not clean."`!
- **Required Controls**:
  - `sweep.py` selftest (using a temp `out` dir and mock/fast runner, zero live Godot launches): (a) partial run writes `out/partial/<sha>.json`, top-level `out/<sha>.json` absent, `once()` eligibility check sees it unswept, `manage.sweep_latest(out)` returns `None`; (b) broken run writes `out/break/<sha>.json`, same assertions; (c) partial/broken run after a full `out/<sha>.json` preserves the full JSON untouched; (d) `OC_SWEEP_BREAK=isolated` writes to `out/<sha>.json` and fails the selftest.

## 4. If `738` Clears Codex `PASS` Before `23:40 ET` (Safe Zero-Risk Queue for Remaining Window)
- **DO NOT** unhold Mark watchers, delete any repair item (`736–738`) from `NOW.md`, enable `queue_lint` in `pre-push` before existing duplicate IDs (`554, 555, 574, 575, 580`) are renumbered, or start Oxgate feature/map builds during the repair hold.
- Instead, if `736–738` all reach `Codex PASS` with time left before `23:40 ET`:
  1. **Claude (staged draft only in `staging/claude_pc/` or local dry-run report, `PC · HOLD` kept in `NOW.md`)**: Draft the exact post-738 `NOW.md` duplicate-ID renumbering map (`554, 555, 574, 575, 580` + the 19 existing `queue_lint.py` faults) and the `PLAYTEST.md` + `docs/archive/` split preview (100% lossless line count check) so Gemini + Codex can sign off and land the post-738 cutover in 10 minutes at `23:40 ET`.
  2. **Codex**: Verify `736`, `737`, `738` in order and post a compact 3-item summary at the top of the active Crucible tab (`Conversation 18`) ready for Gemini's `23:40 ET` batch State-4 closure.

## 5. Gemini Return Checklist (`~23:40 ET`)
1. Audit on-disk diffs + Codex verdicts for `736`, `737`, `738` -> issue batch **State-4 ACCEPT** and remove `736–738` from `NOW.md`.
2. Execute post-738 pipeline cutover: lossless `PLAYTEST.md` + `docs/archive/` trim of `NOW.md`, resolve legacy `queue_lint` duplicate IDs, wire `queue_lint.py` + `version_check.py` into `tools/hooks/pre-push`, cut over active handoffs to `< 2 KB` `Open City — Live Handoff` doc, and harden headless Mark `watch.sh` (`--import` + remote git `HOLD`).
3. Lock walaby's 2 Oxgate / No Bull Mode answers (`1–99` Final Warning Restricted band + Southwest Exile Gate `(-6450, 10350)`) and queue freeze-legal Oxgate fixes (`Ranks 1 -> 2 -> 4 -> 3 -> 5`).
