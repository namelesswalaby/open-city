# Review 39: Item 700 Follow-Up — Prose `**Version.** not advanced` Handling Across Preview, `--committed`, `discord_changelog.py`, and `tools/ui.gd`

**Rule 6 Notice:** Gemini did not run Godot or `git`; every runtime claim below is `[READ]` from live code/data or `[MODELED]` from regex evaluation, with runtime confirmation marked `[UNCHECKED]`.

## The question
**Kind 1 (today's push `75b87bee2`, Iteration 730 — Codex 9:00 AM ET `#700` follow-up):** What does `**Version.** not advanced (tools only)` break across `tools/version_check.py` (preview and `--committed`), `tools/discord_changelog.py`, and `tools/ui.gd`, and what is the smallest remedy that fixes non-game prose notes without allowing game changes or malformed version numbers through?

## Read
- Local checkout HEAD read from `.git/refs/heads/main`: `619e056dc` (`[READ .git/refs/heads/main:1]`); Codex 9:00 AM ET report on `75b87bee2` (Iteration 730 line `**Version.** not advanced (tools only)`).
- `tools/version_check.py:4-69, 98, 103-112` (`[READ]`).
- `tools/discord_changelog.py:42-53, 70-90, 162-171` (`[READ]`).
- `tools/ui.gd:358-383` (`[READ]`).

## Findings (worst first)

| ID | Severity | Finding | Evidence & impact across callers | Certainty |
| --- | --- | --- | --- | --- |
| **R39-1** | **P0** | **`**Version.** not advanced (tools only)` breaks default preview `python3 tools/version_check.py` on `main` whenever it is the latest `**Version.**` line, not just `--committed 75b87bee2`** | In `tools/version_check.py:21`, `LINE = re.compile(r"^\*\*Version\.\*\* (\S+?)\.?(?:\s.*)?$")` (`[READ tools/version_check.py:21]`). On `**Version.** not advanced (tools only)`, `LINE.match()` captures `v.group(1) == "not"` (`[MODELED]`), storing `out["Iteration 730"] = "not"` (`[READ tools/version_check.py:43-45]`). Because `"not"` is non-empty, `newest(text)` (`got = [v for v in entries(text).values() if v]; return got[-1]`, `[READ tools/version_check.py:51-52]`) overwrites `0.1.726` with `"not"`, and `problem("0.1.726", text)` returns `"the DEVLOG records a malformed label 'not'"` (`[READ tools/version_check.py:60-65]`). (Note: `tools/sweep.json:477` runs `version_check.py --selftest`, which only tests fixtures and why the sweep selftest stayed green while live `DEVLOG.md` went red, `[READ tools/sweep.json:477]`, `[READ tools/version_check.py:98, 104-110]`.) | **shown** |
| **R39-2** | **P1** | **`tools/discord_changelog.py` is safe on `"not"`, whereas `tools/ui.gd:_version_problem()` diverges from `tools/version_check.py` by silently skipping malformed `**Version.**` lines and accepting leading zeros in `DEVLOG.md`** | (1) **Discord preview (`tools/discord_changelog.py:74-80`):** `label_of()` checks `if version and load_version_check().parse(version): return "v" + version` (`[READ tools/discord_changelog.py:74-75]`). Since `parse("not")` is `None`, `label_of("Iteration", 730, "not")` cleanly returns `"Iteration 730"` (`[READ tools/discord_changelog.py:80]`). (2) **On-screen UI check (`tools/ui.gd:367-376`):** `line_rx` is `^\*\*Version\.\*\* 0\.(\d+)\.(\d+)` (`[READ tools/ui.gd:368]`), which ignores `**Version.** not advanced (tools only)`, **but** also silently skips malformed numeric labels like `**Version.** 0.727` or `**Version.** v0.1.727` and parses leading-zero `**Version.** 0.1.07` via `int("07") -> 7` instead of failing as `tools/version_check.py:26, 65` does (`[MODELED]`). | **shown** |
| **R39-3** | **P1** | **Matching only `0.\d+.\d+` in `LINE` would let malformed labels (`**Version.** 0.727`, `**Version.** v0.1.727`) pass as "no label" on non-game commits** | `selftest()` in `tools/discord_changelog.py:163, 170` and `tools/version_check.py:64-65` specifically relies on `entries()` capturing malformed labels like `0.727` so `problem()` rejects `"the DEVLOG records a malformed label '0.727'"` (`[READ tools/version_check.py:64-65]`). Therefore `entries()` must ignore **only** explicit non-advancing prose markers (`not advanced`, `unchanged`, `none`) while still capturing any malformed version token (`0.727`, `v0.1.727`, `0.1.05`, `TBD`) so `parse()` rejects it (`[MODELED]`). | **shown** |

## Proposal (smallest safe remedy in `tools/version_check.py`)

Treat explicit non-advancing prose (`not advanced`, `unchanged`, `none`, optionally followed by parenthetical reason) as an unrecorded (`""`) entry in `entries(text)`:
- **Preview (`problem()`):** `newest(text)` ignores `""` and returns the last real `0.S.B` (`0.1.726`), so Iteration 730 passes preview on `main` without rewriting history.
- **Committed non-game commit (`--committed 75b87bee2`, `game_changed == False`):** `entries` gives `""` for Iteration 730 and `project.godot` stays at `prev_newest` (`0.1.726`), so `--committed 75b87bee2` **passes**.
- **Committed game change (`game_changed == True`):** `**Version.** not advanced` still resolves to `""` (no recorded bump), so `--committed` **rejects** a game change trying to claim `not advanced`.
- **Malformed version token (`**Version.** 0.727` or `**Version.** v0.1.727`):** `NO_BUMP` does not match, so `out[key] = "0.727"` and both preview and `--committed` **reject** it.

```python
# tools/version_check.py (around lines 21-47)
LINE = re.compile(r"^\*\*Version\.\*\*\s+(\S+?)\.?(?:\s.*)?$")
NO_BUMP = re.compile(r"^\*\*Version\.\*\*\s+(?:not\s+advanced|unchanged|none)\b", re.I)  # [NEW]


def entries(text):
    """{ 'Iteration 7': '0.1.727' or '' } in file order, up to the walaby's direction section."""
    out, key = {}, None
    for line in text.splitlines():
        if line.startswith("## walaby's direction"):
            break
        m = HEAD.match(line)
        if m:
            key = "%s %s" % (m.group(1), m.group(2))
            out[key] = ""
        elif key and not out[key]:
            if NO_BUMP.match(line):  # [NEW] explicit tools/test/doc prose note: leaves version unbumped
                continue
            v = LINE.match(line)
            if v:
                out[key] = v.group(1)
    return out
```

Add two selftest lines in `tools/version_check.py:98`:
```python
    ok("prose 'not advanced' without number leaves previous version",
       newest(mac_pc + "## Iteration 730 (x): tools\n\n**Version.** not advanced (tools only)\n") == "0.1.728"
       and problem("0.1.728", mac_pc + "## Iteration 730 (x): tools\n\n**Version.** not advanced (tools only)\n") == "")  # [NEW]
    ok("malformed label in DEVLOG still fails",
       problem("0.1.728", mac_pc + "## Iteration 730 (x): bad\n\n**Version.** 0.729\n") != "")  # [NEW]
```

## What I did not check
- Did not inspect `75b87bee2` directly (the Windows PC checkout is currently at `619e056dc`, `[READ .git/refs/heads/main:1]`, `[UNCHECKED]`), so verify that `--committed`'s per-commit validator treats `entry_ver == ""` on a non-game commit identically to an entry with no `**Version.**` line (and does not separately regex-match raw `^\*\*Version\.\*\*` before calling `entries()`).
