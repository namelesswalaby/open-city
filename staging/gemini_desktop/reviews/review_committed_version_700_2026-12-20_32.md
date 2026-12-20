# Review 32: Does the proposed `#700` version check falsely pass or falsely reject rule-only, doc-only, or merge commits?

**Rule 6 Notice:** Gemini did not run Godot, Python, or `git` on the repository for this review. Every claim is `[READ]` from the repository at `97e6e644e` or `[MODELED]` from `tools/version_check.py`, `core/mod_loader.gd`, and `staging/chatgpt/committed_version_700.md`.

- **The question** (Kind 4 — check audit for false passes and false rejections, item `#700`): Check `committed()` and its commit-inspection harness in `staging/chatgpt/committed_version_700.md` against a rule-only change, a documentation-only commit, and a merge commit—where does it falsely pass or falsely reject?
- **Read:** `staging/chatgpt/committed_version_700.md:1-128`, `tools/version_check.py:18-115`, `core/mod_loader.gd:125-128, 239-275`, `core/rules.gd:1-40`.

## Findings (Worst First)

| ID | Severity | Certainty | What Is Wrong & Evidence | False Pass or False Rejection |
| --- | --- | --- | --- | --- |
| `R32-1` | **P0** | **shown** | **Documentation-only commits with zero new DEVLOG headings crash or falsely fail the commit extractor (`staging/chatgpt/committed_version_700.md:95-96`).** In `diag700.py:95-96` `[READ]`, entry extraction asserts `len(starts) == 1` (`starts = [m for m in re.finditer(r"^## (Iteration|Windows) \d+ \(.*$", new, re.M) if m[0] not in old]`). Pure documentation, queue, or staging commits (e.g., `NOW.md`, `docs/ramps.md`, `staging/chatgpt/*.md`, `staging/gemini_desktop/reviews/*.md`, such as `600037fb1` or `97e6e644e`) add **0** `DEVLOG.md` headings (`len(starts) == 0`), crashing or failing extraction `[MODELED]`. Conversely, if a doc-only commit passes `entry = ""` to `committed(prev, display, "", game=False)`, `committed()` returns `""` when `old == cur` (`:73-74` `[READ]`), which is right—so the commit wrapper **must** allow `len(starts) == 0` when `not game` (and reject `len(starts) == 0` when `game == True`). | **False rejection** on every `NOW.md` / `docs/` / `staging/` commit unless `len(starts) == 0` is legal for `game == False`. |
| `R32-2` | **P1** | **shown** | **`README.md` (or any `.md`) under `mods/<mod>/` changes the runtime multiplayer mod fingerprint (`core/mod_loader.gd:240-258`).** `staging/chatgpt/committed_version_700.md:14, 47` `[READ]` proposes treating `"A README under mods"` as documentation (`game = False`, forbidding a version bump at `:36`). However, `core/mod_loader.gd:247-257` `[READ]` (`_all_files(dir)`) hashes **every file** under `mods/<mod>/` except `.uid` and `.import` (`if f.get_extension() in ["uid", "import"]: continue`) into `m["hash"]` (`:127, 244`), and `_compare` (`:269-275` `[READ]`) flags a red mod-mismatch warning whenever host and guest hashes differ! Editing `mods/base/.../README.md` without bumping the build produces two builds with the **same** `0.1.726` label and **incompatible** `base` mod hashes `[MODELED]`. (Note: `docs/music/README.md` lives under top-level `docs/`, which is safe; `mods/*/*.md` is not unless `mod_loader.gd:251` also excludes `"md"` or the classifier treats `mods/**` uniformly as `game = True`.) | **False rejection** of a version bump (or silent multiplayer hash mismatch at the same version label) when `mods/**.md` changes. |
| `R32-3` | **P1** | **shown** | **Merge commits break both `rev^` parent diffing and `len(starts) == 1` (`staging/chatgpt/committed_version_700.md:93-96`).** On a 2-parent merge commit `M` (`P1`, `P2`): (a) `rev^` (`M^1`) compares `M` against `P1` only—if `P2` brought 3 game commits (`0.1.727`..`0.1.729`), `M` vs. `P1` has `cur = (1, 729)` vs. `old = (1, 726)` (`cur != (old[0], old[1] + 1)` at `:37` `[READ]`) and `len(starts) == 3`, causing a **false rejection** on a clean merge; (b) conversely, an evil/conflict-resolution merge that edits `core/` inside `M` itself while keeping `P2`'s `0.1.729` label would **falsely pass** against `P2` unless `M` is checked for net game diffs introduced beyond its parents (or `max(P1, P2)` + merge-tree diff) `[MODELED]`. | **False rejection** on normal multi-commit branch merges (`cur - old > 1`, `len(starts) > 1`); **false pass** if a merge resolution edits `core/`/`mods/` without advancing past `max(parents)`. |
| `R32-4` | **P1** | **shown** | **`v.newest(entry)` silently returns `""` if `entry` omits a matching `HEAD` line or reuses a duplicate heading number (`tools/version_check.py:20, 38-46`).** `committed()` (`staging/chatgpt/committed_version_700.md:30-34` `[READ]`) counts `lines = [line for line in entry.splitlines() if line.startswith("**Version.**")]`, then compares `newest(entry) != displayed`. Inside `tools/version_check.py:32-46` `[READ]`, `entries(text)` ignores every `**Version.**` line until it sees `HEAD = re.compile(r"^## (Iteration|Windows) (\d+) \(")` (`:20, 38`), and keys `out` by `"%s %s" % (group1, group2)` (`:40`). Consequently: (a) passing an entry body without its `## Iteration N (` header makes `newest(entry)` return `""` (**false rejection**); (b) a commit with a duplicate heading number (like the two `Windows 548` entries reconciled overnight) overwrites `out[key]` in `entries(full_devlog)` (**false pass/rejection**); and (c) an indented or code-fenced `**Version.**` example is ignored by `startswith("**Version.**")` unless at column 0, while two top-level entries legitimately committed together (e.g., amending a missing DEVLOG entry like `Windows 581` at `DEVLOG.md:75530` `[READ]`) trigger `len(starts) == 2` `[MODELED]`. | **False rejection** when `entry` lacks a `HEAD`-matching first line or backfills a missed non-game DEVLOG entry; **silent overwrite** in `entries()` on duplicate heading numbers. |

## Direct Answers on the Three Commit Classes

1. **Rule-only change (e.g., `d59682701` adding `mods/base/rules/wake_places.json`, or `Windows 584` editing `mods/base/rules/*.json`):**
   - `committed()` **handles this accurately** (`strict = "missing or mismatched entry"` on `d59682701` `[READ staging/chatgpt/committed_version_700.md:8]`), **provided** the automated git-diff classifier marks `mods/*/rules/**` (and all runtime `mods/**`, `core/**`, `project.godot`, and exported shaders/assets) as `game = True`. Rules alter gameplay defaults, UI sliders, and `Mods.rules` network sync.
2. **Documentation-only commit (`docs/**`, `NOW.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `staging/**`, or a `DEVLOG.md`-only note):**
   - `committed()` itself passes `game = False` with `old == cur` (both with `entry = ""` and with `**Version.** 0.1.726 (carried over, not advanced)` per `tools/version_check.py:21, 98` `[READ]`) and rejects accidental version bumps (`"changed without game change"` at `:36`).
   - **Must fix before landing:** (a) allow `0` new DEVLOG headings when `game == False` (`R32-1`), and (b) do **not** classify `mods/**/*.md` as doc-only unless `core/mod_loader.gd:251` also excludes `"md"` from `_fingerprint()` (`R32-2`).
3. **Merge commit (`len(parents) > 1`):**
   - **Must fix before landing (`R32-3`):** Check non-merge commits along the range `base..HEAD` (`git rev-list --no-merges base..HEAD`) one parent->child step at a time, and for any merge commit `M` (`parents P1, P2`), compute `base_ver = max(parse(ver(P1)), parse(ver(P2)))` and check whether `M` introduces any `game` file change relative to *both* sides' merged tree (`git diff-tree -cc` on game paths): if `M` introduces new game code in conflict resolution, require `cur == (base_ver[0], base_ver[1] + 1)` with a new entry; if `M` is a clean merge with no new game code of its own, require `cur == base_ver`.

## Smallest Proposal for `tools/version_check.py`

Parse `LINE` directly in `committed()` (so `committed()` does not depend on `HEAD` inside `newest(entry)`, fixing `R32-4`), and classify `game` paths cleanly:

```diff
--- a/tools/version_check.py
+++ b/tools/version_check.py
@@ -70,0 +71,22 @@
+def committed(previous, displayed, entry, game, stage_approved=False): # [NEW]
+    old, cur = parse(previous), parse(displayed)
+    if old is None or cur is None:
+        return "malformed label"
+    vers = [LINE.match(line).group(1) for line in entry.splitlines() if LINE.match(line)]
+    if len(vers) > 1:
+        return "duplicate version lines"
+    if (game or vers) and (not vers or vers[0] != displayed):
+        return "missing or mismatched entry"
+    if not game:
+        return "" if old == cur else "changed without game change"
+    if cur == (old[0], old[1] + 1):
+        return ""
+    if stage_approved and cur == (old[0] + 1, 0):
+        return ""
+    return "wrong build or unapproved stage change"
```

## What Was Not Checked

- Running `diag700.py` across the full `d02b4c940..HEAD` commit graph (`[UNCHECKED]`, no Python/`git` execution on repo).
- `tools/ui.gd:355` runtime title-screen version assertion (`[UNCHECKED]`).
