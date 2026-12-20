# Review 58 — #721 Pre-Build Audit: Pinned-by-Default / Approved-Build Updates (`tools/pack.ps1`, `core/updater.gd`)

**Date:** 2026-12-20  
**Reviewer:** Gemini (read-only code audit; Rule 6 compliant — no Godot or git executed)  
**Question (Kind 2 — Design Before Build):** What contract and test-harness traps across `tools/pack.ps1`, `core/updater.gd`, `tools/updater_test.ps1`, and `tools/updater_held.py` will break item `#721` ("Pinned by default: handed-out copies update only to an approved build")?  
**Read:** `tools/pack.ps1` (`:13-27, 69-77, 100-104, 126-130`), `core/updater.gd` (`:52-121`), `tools/updater_test.ps1` (`:43-75`) at `20992f10` (`20992f1002cd9c73320512a562299336937d772e`).

---

## Findings

| # | Severity | Finding | Evidence | Player Impact | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | **P0** | Today's `-Pinned` switch in `tools/pack.ps1` means **"never updates at all"** (writes no `install.json`), which conflicts with B2's spec (**"handed-out copies update only to an approved build"** in `pack.ps1` + `updater.gd`) unless frozen single-commit zips (`#501`) and approved-channel zips (`#721`) are explicitly distinguished. | `[READ tools/pack.ps1:25, 71-76]` omits `install.json` when `$Pinned` is set, causing `[READ core/updater.gd:55]` `installed_at()` to return `""` permanently. Meanwhile, when `install.json` exists, `[READ core/updater.gd:97]` queries `/repos/%s/commits/%s` using `_mark.get("branch", "main")`. | If `#721` only flips `$Pinned` to `$true` in `pack.ps1`, `core/updater.gd` is dead code and players can never receive an approved update without re-downloading a full zip; if `#721` instead tracks an approved ref/tag in `updater.gd`, `#501`'s frozen two-machine test still needs an explicit never-update `-Pinned` mode. | **shown** |
| 2 | **P0** | Changing `tools/pack.ps1`'s default behavior or `core/updater.gd:97`'s GitHub API endpoint without updating `tools/updater_test.ps1` (`updater_server.py`) and `tools/updater_held.py` will break the Windows updater test suite. | `[READ tools/updater_test.ps1:43-49]` invokes `pack.ps1 -NoCheck -Out $game -Repo "t/game"` with default switches and checks `Test-Path $markFile` (`install.json`), then runs `OpenCity.exe` against local stand-in `tools/updater_server.py`. `tools/updater_held.py:93, 146` also writes `{"repo": "t/game", "branch": "main", "commit": old}` to `install.json`. | If `pack.ps1` omits `install.json` by default, `updater_test.ps1:44` misses `$Keep` caching and `README.txt` (`:100`) contradicts auto-update; if `updater.gd` switches from `/commits/<ref>` to `/releases/latest` without `updater_server.py` serving that route, `UPDATER` fails every case with `"offline"`. | **shown** |
| 3 | **P1** | `tools/pack.ps1:86` hardcodes a machine-specific drive path (`"a Steam-folder fallback"`) as a fallback license source. | `[READ tools/pack.ps1:86]` checks `@((Split-Path -Parent $Godot), "a Steam-folder fallback")`. | On any clean Windows build machine where official Godot is unpacked without `LICENSE.txt` beside the `.exe` and Steam isn't in that folder, `PACK` fails license check `:91`. Keep official `LICENSE.txt` + `COPYRIGHT.txt` documented/checked next to `$Godot`. | **shown** |

---

## Proposals

1. **Use an approved ref/branch (e.g., `"release"` or `"approved"`, or `"channel": "approved"` `# [NEW]`) for handed-out updatable copies while keeping `-Pinned` for frozen single-commit test copies (`#501`):**
   - Look at `[READ core/updater.gd:97]`: `updater.gd` **already** queries `/repos/%s/commits/%s` for `str(_mark.get("branch", "main"))`!
   - Wait — notice one subtle consequence if `branch` is a moving branch/tag like `"approved"` or `"release"` that does **not** exist on GitHub yet: `asked[0]` returns `404` (`not _sha(newest)` at `:99`), and `:101` prints `"GitHub could not be reached: this may not be the newest version"` (misleadingly claiming GitHub is offline when no approved build has been published yet!).
   - **Clean fix in `core/updater.gd:97-105` + `tools/pack.ps1:23, 25`:**
     - If `#721` means **"pinned to this commit by default (`-Pinned` default on, `-FollowMain` `# [NEW]` opt-in), and only updates when pointed at an approved ref/manifest"**, pass `-FollowMain` (or `-Track "main"` `# [NEW]`) from `tools/updater_test.ps1:46` so the 6 local `updater_server.py` cases still exercise live differential & zip updates!
     - If `#721` means **"auto-updates only to an approved tag/ref (not `main`)"**, handle HTTP `404` on the approved ref in `core/updater.gd:98-102` as `"newest"` (`"this is the newest approved version"`), NOT `"offline"`, and add the matching route + negative control (unapproved `main` commit ignored; approved commit fetched) to `tools/updater_server.py` and `tools/updater_test.ps1`!
     - Remember `CLAUDE.md:79`: agents never push tags or create GitHub releases themselves — only the owner advances the approved tag/branch!

---

## What Was Not Checked
- `tools/updater_server.py` route handlers and live Windows `updater_test.ps1` execution (handed to Claude on the Windows PC).
