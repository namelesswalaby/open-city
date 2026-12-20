# Review 49 — #712 Windows `python3` Resolution in `tools/sweep.py` and `tools/check.py`

**Date:** 2026-12-20  
**Reviewer:** Gemini (read-only code audit; Rule 6 compliant — no Godot or git executed)  
**Target Item:** `#712` — Resolving `python3` via `sys.executable` (`staging/chatgpt/python_runner_712.md`, `tools/sweep.py`, `tools/check.py`)  
**Repo HEAD inspected:** `20992f1002cd9c73320512a562299336937d772e`

---

## Verdict

**Core approach holds, with 1 P0 selftest regression and 1 P1 test-coverage note.** Resolving `"python3"` to `sys.executable` at the top of `tools/sweep.py:program()` is the right location because both `tools/check.py:91` and `tools/sweep.py:254` route host commands through it while preserving raw `command()` output for `sweep.py:622-626`. However, applying Codex's 2-line diff as written will **immediately break `tools/sweep.py:selftest()` on both Mac and Windows** at line 637.

---

## Findings

### 1. [P0] Codex's diff breaks `tools/sweep.py:selftest()` at line 637 (`tools/sweep.py:111, 636-638`)
- **Evidence:**
  - `[READ staging/chatgpt/python_runner_712.md:11-17]` Codex proposes adding at the top of `tools/sweep.py:program()`:
    ```python
    if argv and argv[0] == "python3" and sys.executable:
        return [sys.executable, *argv[1:]]
    ```
    and notes that resolving in `program()` preserves the `command()` self-tests at lines 622–626.
  - `[READ tools/sweep.py:636-638]` `selftest()` directly tests `program()` with `"python3"`:
    ```python
    check("a script's program is found in Homebrew's folders when not on PATH; one found nowhere prints why and exits 127 (item 415)",
          found == [fake, "-x"] and program(["python3", "a"]) == ["python3", "a"] and program(["/bin/sh"]) == ["/bin/sh"]
          and said.returncode == 127 and "'oc_no_such_prog_415' is not on this machine" in said.stdout)
    ```
  - With Codex's patch applied, `program(["python3", "a"])` returns `[sys.executable, "a"]` (an absolute path such as `/usr/bin/python3` or the Windows Python path), never `["python3", "a"]`, so `selftest()` will fail on both Mac and Windows `[MODELED]`.
- **Required Fix:**
  - Update `tools/sweep.py:637` to assert `program(["python3", "a"]) == [sys.executable, "a"]` so the `#712` behavior is covered by `selftest()`.
  - Keep the original "already on PATH passes through unchanged" coverage by testing a non-`python3` command on PATH (or an explicit path like `["/bin/sh"]` plus a non-`python3` command), so the `shutil.which()` pass-through branch stays verified.

### 2. [P1] Negative-control break switch and Windows scope note (`tools/sweep.py:113-114, 252`, `tools/check.py:91`)
- **Evidence:**
  - `[READ tools/sweep.py:113-114]` `OC_SWEEP_BREAK=program` only clears `dirs = ()` (Homebrew fallback) and does not disable the new `python3 -> sys.executable` shortcut. On a machine where `python3` is missing or a Windows Store alias, the builder should prove the check fails without the shortcut (or add an opt-in break mode such as `OC_SWEEP_BREAK=python3` `# [NEW]`) before accepting the clean pass.
  - `[READ tools/check.py:91]` and `[READ tools/sweep.py:252-254]` `tools/check.py:91` invokes `subprocess.Popen(sweep.program(host), ...)` cleanly on Windows, whereas `tools/sweep.py:252-254` unconditionally prepends `nice = ["nice", "-n", "19"]` and uses `os.killpg` at `:265`. This matches `#712`'s scope (`python tools/check.py mod broken_mods` on the Windows PC, `python3 tools/check.py mod broken_mods` on Mac), so `tools/sweep.py`'s full daemon loop remains POSIX-only `[READ tools/sweep.py:252, 265]`.

---

## Addendum — Verification of Codex's 10:30 AM ET `#707`/`#713` Catch (`core/ways.gd:359`)

- `[READ core/ways.gd:831-838]` `lane_offset(w, lane)` explicitly defines lane `0` as the **kerb (outer/right-hand) lane**: on a 6-lane two-way motorway (`each = 3`, `median = 4.0`, `LANE = 3.5`), `lane_offset(mw, 0) = 10.75 m`, while `lane_offset(mw, each - 1) = 3.75 m` (the innermost fast lane next to the median).
- `[READ core/ways.gd:358-359]` `join_lane()` currently calls `lane_offset(mw, lanes_each_way(mw) - 1)` on line 359 (one line below `:358` in HEAD `20992f10`). Codex's 10:30 AM ET measurement (`3.649 m` vs. `10.459 m` projected) is confirmed in source.
- Changing `lanes_each_way(mw) - 1` to `0` at `core/ways.gd:359` fixes both right (eastbound) and left (westbound) carriageways on two-way motorways because `md` is flipped by `-1.0` when `j["side"] == "left"` at `:358`, and also selects the right/outer kerb lane on `one_way` motorways `[MODELED]`. This one-line fix must land before `#713` relies on `join_lane()`.
