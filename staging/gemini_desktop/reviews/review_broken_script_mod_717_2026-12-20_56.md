# Review 56 — #717 Pre-Build Audit: Broken `.gd` Script Mod Refused on the Mod Screen

**Date:** 2026-12-20  
**Reviewer:** Gemini (read-only code audit; Rule 6 compliant — no Godot or git executed)  
**Question (Kind 2 — Design Before Build):** What autoload-order, title-reload, and test-harness traps in `core/hooks.gd`, `core/mod_loader.gd`, and `tools/broken_mods.py` will break item `#717` (showing a failed `.gd` mod script as refused on the mod screen)?  
**Read:** `project.godot` (`:20-28`), `core/hooks.gd` (`:73-105`), `core/mod_loader.gd` (`:16-36, 110-124`), `tools/broken_mods.py` (`:22-35, 51-68`) at `20992f10` (`20992f1002cd9c73320512a562299336937d772e`).

---

## Findings

| # | Severity | Finding | Evidence | Player Impact | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | **P0** | `Hooks.restart()` re-runs `_start_scripts()` on every `leave_to_title()` without `Mods.reload()` clearing `Mods.refused`, so naive `Mods.refuse()` calls in `_start_scripts()` will duplicate the refusal count on every trip to the title. | `[READ core/hooks.gd:75-81]` calls `_start_scripts()` inside `Hooks.restart()` (invoked by `main.leave_to_title()`). `[READ core/mod_loader.gd:62, 118-122]` clears `refused` only inside `Mods.reload()`, while `Mods.refuse()` unconditionally appends to `refused` and emits `refusal`. | Leaving to the title twice with 1 broken `.gd` script turns `"1 refused"` into `"3 refused"` on the mod screen, listing the same script three times. | **shown** |
| 2 | **P0** | Calling `load()` on a syntax-broken `.gd` file causes Godot's C++ GDScript parser to print `SCRIPT ERROR: Parse Error:` to stdout/stderr, which **fails `tools/broken_mods.py` verdict B1** (`no SCRIPT ERROR, Parse Error or crash in its log`). | `[READ core/hooks.gd:94-101]` calls `var script = load(dir.path_join(f))` and also checks `not node is Node` (`:99`). `[READ tools/broken_mods.py:24-25]` explicitly fails B1 if `SCRIPT ERROR` or `Parse Error` appears anywhere in `.test/broken_mods_host.log` (and `tools/sweep.json` checks match `"fail": "ERROR|Parse Error"`). | Adding a syntax-broken `.gd` file straight to `tools/broken_mods.py` without scoping B1's `Parse Error` filter (or testing a non-`Node` `extends RefCounted` script alongside a dedicated script-refusal check) will turn `broken_mods` red on B1 even when `Mods.refuse()` works properly. | **shown** |
| 3 | **P1** | `_start_scripts()` currently ignores `Mods.unguarded` (`--mods-unguarded`), and `Mods.reload()` prints `"Mods: ... %d refused"` (`:114`) **before** `Hooks._ready()` runs (`project.godot:22, 25`). | `[READ project.godot:22, 25]` initializes `Mods` before `Hooks`, so `Mods.reload()` finishes `:114` with `0` script refusals before `Hooks._ready()` calls `_start_scripts()`. `[READ core/mod_loader.gd:19, 32]` gates refusals on `not unguarded` for `--break=unguarded`. | `--mods-unguarded` (`tools/broken_mods.py --break=unguarded`) would still refuse broken scripts unless gated on `not Mods.unguarded`, and any log check reading only the `:114` summary count (instead of `"Mods: refused ..."` lines and `Mods.refused`) will see the pre-`Hooks` count. | **shown** |

---

## Proposals

1. **Deduplicate script refusals across `Hooks.restart()` and honor `Mods.unguarded` (`core/hooks.gd:94-101`):**
   - When `script == null or not script.can_instantiate()` (`:95`) or `not node is Node` (`:99`), free `node` if it is an `Object` that isn't `RefCounted` (`if node is Object and not (node is RefCounted): node.free()` — **otherwise `script.new()` on `extends Object` leaks an orphan `Object` at exit!** `[MODELED]`), and if `not Mods.unguarded`, call a helper `_refuse_script(mod["id"], "scripts/" + f, why)` `# [NEW]` that checks `not Mods.refused.any(func(e): return e["mod"] == mod_id and e["what"] == rel)` before calling `Mods.refuse(mod_id, rel, why)`.

2. **Test both refusal paths cleanly without breaking `broken_mods` B1:**
   - A script with `extends RefCounted` (`not node is Node` at `core/hooks.gd:99`) triggers `Mods.refuse()` with **zero** engine `SCRIPT ERROR` / `Parse Error` lines (safe inside `tools/broken_mods.py` B1–B4, provided the mod also stays in `HOSTS_OWN` since only the bad script—not the whole mod—is refused, matching `ca_model`!).
   - Also test a genuine syntax-broken `.gd` script in a dedicated `#717` check (or allow the expected `Parse Error` line specifically on `scripts/bad_syntax.gd` `# [NEW]` in `broken_mods.py` while keeping B1 strict on all other paths) and verify the mod screen UI badge/list displays the refusal entry `[UNCHECKED]`.

---

## What Was Not Checked
- Exact Godot 4.7 stderr text emitted by `load()` on a syntax-broken `.gd` file at runtime (Rule 6: no Godot run; Codex/Claude to verify live).
