# Antagonistic Code Review — Round 21: `"core": true` Checks `broken_mods` & `mod` (`tools/sweep.json:263-264`, `core/mod_loader.gd`, `core/mod_guard.gd`, `core/hooks.gd`)

*Rule 6 Execution Notice: Godot was **not** run during this audit (`GEMINI.md` forbids launching Godot from Gemini sessions). Every claim below is `[READ]` directly from live code and data at `main` (`c9157b601`), `[MODELED]` from loader execution paths, or marked `[UNCHECKED]` where headless Python/Godot sweep execution is required.*

**Single Question Audited (`USE_6_review.md` §4 — `"core": true` Check Passing While What It Guards Is Broken):** How does `"core": true` gate `broken_mods` (`tools/broken_mods.py`, *"A broken mod does not break the game (P48): every way a modder can get a mod wrong, at once"*) pass completely green while broken mod scripts (`scripts/*.gd`), wrong-shape `rules/` and `maps/` overrides, cross-filename `data_by_id` overrides, `0`-mass boats, and `0`-byte `.glb` files break the game or poison multiplayer `MODCHECK`?

## Findings (Ordered Worst First)

### R21-1 (P0, `shown`): Broken `scripts/*.gd` files emit unguarded `SCRIPT ERROR: Parse Error` (`core/hooks.gd:94`), never call `Mods.refuse`, and `Mods._load_mod` registers `100%`-refused mods as active host mods (`MODCHECK` false mismatch)
- **Evidence:**
  - `tools/broken_mods.py:2` claims to test *"every way a modder can get a mod wrong, at once"*, yet none of its `11` scratch mods (`lines 120-143`) includes a broken `scripts/*.gd` file `[READ tools/broken_mods.py:2, 119-144]`.
  - In `core/hooks.gd:94-103`, `_start_scripts()` iterates over `Mods.mods` and executes `var script = load(dir.path_join(f))`, `var node = script.new()`, and `add_child(node)` `[READ core/hooks.gd:84-104]`:
    1. A single syntax error in `mods/<mod>/scripts/foo.gd` makes `load()` emit an engine **`SCRIPT ERROR: Parse Error`** (which fails `broken_mods.py:191` B1 and `load`'s `"ERROR|Parse Error"` core gate) and calls `push_warning(...)` instead of `Mods.refuse(mod["id"], "scripts/" + f, ...)` — so the host's refusal counter and `"Mods: refused ..."` log report **zero** refusals `[READ core/hooks.gd:94-97]`, `[READ tools/broken_mods.py:191, 201]`.
    2. Worse, `Mods._load_mod` (`core/mod_loader.gd:127`) appends `mod_id` to `Mods.mods` **before** validating any file in the mod `[READ core/mod_loader.gd:125-160]`. Even when **100% of a mod's content files are refused** (such as `ca_model`, `cd_wheels`, and `cf_notjson` in `tools/broken_mods.py:66`), that mod stays in `Mods.mods`: `Hooks._start_scripts()` still runs its `scripts/*.gd`, and `_on_peer_connected` (`core/mod_loader.gd:260-265`) demands that every joining guest install `cf_notjson` (`MODCHECK missing=[..., "cf_notjson"]`, enshrined in `broken_mods.py:66` `HOSTS_OWN`) despite `cf_notjson` contributing zero valid files to the host `[READ core/mod_loader.gd:127, 260-287]`, `[READ tools/broken_mods.py:66]`.
- **Minimal Fix (`core/hooks.gd`, `tools/broken_mods.py`):** Report uncompilable or non-`Node` scripts through `Mods.refuse(str(mod["id"]), "scripts/" + f, ...)` so modders see why their script was skipped on the host banner, and add a non-`Node` / broken-script refusal case to `tools/broken_mods.py`.

```diff
--- a/core/hooks.gd
+++ b/core/hooks.gd
@@ -93,11 +93,11 @@
 				continue
 			var script = load(dir.path_join(f))
 			if script == null or not script.can_instantiate():
-				push_warning("Hooks: could not load %s" % dir.path_join(f))
+				Mods.refuse(str(mod["id"]), "scripts/" + f, "could not be compiled or loaded")
 				continue
 			var node = script.new()
 			if not node is Node:
-				push_warning("Hooks: %s must extend Node" % f)
+				Mods.refuse(str(mod["id"]), "scripts/" + f, "does not extend Node")
 				continue
```

### R21-2 (P1, `shown`): `rules/*.json`, `maps/*.json`, and cross-filename `id` overrides in `Mods.data_by_id()` completely bypass `ModGuard.shape_wrong` and `Mods.refuse`
- **Evidence:**
  - In `core/mod_loader.gd:162-170`, `_load_mod` loads `rules/*.json` and `maps/*.json` via `read_json(path)` and writes them straight into `rules[...]` and `maps[...]` **with zero `Mods.refuse` call on malformed JSON and zero `Guard.shape_wrong` check against existing `"base:*"` rules or maps** `[READ core/mod_loader.gd:162-170]`:
    - If a mod places invalid JSON in `rules/bad.json` or `maps/bad.json`, `read_json` (`lines 183-190`) emits `push_warning` instead of `"Mods: refused ..."` `[READ core/mod_loader.gd:183-190]`.
    - If a mod overrides `base:gravity` (via `id` or rule collision) with `"default": "heavy"`, or overrides `maps/city.json` with `"ways": 123` / `"squares": "none"`, `Guard.shape_wrong` never runs and the broken schema crashes `Rules` or `City` on load `[MODELED]`.
  - Similarly, compare `Mods.data(folder)` (`core/mod_loader.gd:313-320`) with `Mods.data_by_id(folder)` (`lines 348-356`, used for `districts`, `homes`, etc.) `[READ core/mod_loader.gd:313-320, 348-356]`:
    - `data(folder)` checks `Guard.shape_wrong` **only** when `mods/base/<folder>/<same_filename>.json` exists on disk (`var theirs := base_dir.path_join(rel)`).
    - `data_by_id(folder)` then lets a differently named file (e.g. `mods/my_mod/homes/override.json` containing `{"id": "base:cottage", "chest": "broken", "door": 42}`) overwrite `out["base:cottage"]` **without ever running `Guard.shape_wrong` against `out["base:cottage"]`**!
- **Minimal Fix (`core/mod_loader.gd`):** Validate `rules/` and `maps/` through `_read()` + `Guard.shape_wrong` + `refuse()`, and check `Guard.shape_wrong(_bare(d), _bare(out[id]))` inside `data_by_id()` whenever `out.has(id)` comes from an earlier mod.

```diff
--- a/core/mod_loader.gd
+++ b/core/mod_loader.gd
@@ -351,6 +351,12 @@
 	for key: String in files:          # (in mod order: data() reads base first)
 		var d: Dictionary = files[key].duplicate()
 		var id := str(d.get("id", key))
+		if not unguarded and out.has(id) and key.get_slice(":", 0) != id.get_slice(":", 0):
+			var why := Guard.shape_wrong(_bare(d), _bare(out[id]))
+			if why != "":
+				refuse(key.get_slice(":", 0), "%s/%s.json" % [folder, key.get_slice(":", 1)], "replaces %s with the wrong shape: %s (%s is kept)" % [id, why, id])
+				continue
 		d["id"] = id
 		out[id] = d
```

### R21-3 (P1, `shown`): `ModGuard.wheels_wrong` lets through `mass <= 0` boats, `INF` values, `NaN` track/body dimensions, wheel-less cars omitting `WHEEL_KEYS`, and `0`-byte/corrupt `.glb` files
- **Evidence:**
  - Look at `core/mod_guard.gd:92-125`:
    1. **Boats skip all mass/body checks (`line 109`):** `if str(def.get("kind", "")) != "vehicle" or def.get("boat") is Dictionary: return ""` `[READ core/mod_guard.gd:108-110]`. A mod boat with `"mass": 0` or `"mass": -200` passes `ModGuard` and triggers Jolt `RigidBody3D` `ERROR: Mass must be greater than 0` on spawn `[MODELED]`.
    2. **`INF` and `NaN` gaps (`lines 115-125`):** Line `116` checks `is_nan(float(def[k]))` instead of `not is_finite(float(def[k]))` (passing `1e400` as `INF`), while `TRACK_KEYS` (`line 119`) and `"body"` (`line 123`) omit `is_nan` / `is_finite` (`NaN <= 0.0` and `NaN < 0.0` evaluate to `false` in IEEE-754!). Furthermore, because lines `116-121` guard each check with `if def.has(k):`, a mod vehicle JSON `{ "name": "EmptyCar" }` that **omits** `"wheel_radius"`, `"wheel_base"`, `"mass"`, and `"body"` passes `wheels_wrong` with `""` `[READ core/mod_guard.gd:111-125]`.
    3. **Corrupt/empty `.glb` files (`line 96`):** `model_missing` checks only `FileAccess.file_exists(at)` `[READ core/mod_guard.gd:92-98]`. A `0`-byte file or non-glTF binary (e.g. an HTML 404 saved as `car.glb`) passes `ModGuard` cleanly at startup and spams C++ `GLTFDocument.append_from_file` `ERROR:` lines when streamed `[READ core/mod_loader.gd:529-536]`.
- **Minimal Fix (`core/mod_guard.gd`):** Require `is_finite(float(def["mass"])) and float(def["mass"]) > 0.0` for **all** vehicles (boats included), replace `not is_nan` with `is_finite` across `WHEEL_KEYS`, `TRACK_KEYS`, and `body`, and reject `.glb` files under `12` bytes or lacking the `"glTF"` (`0x46546C67`) header magic (or `{` for `.gltf`).

### R21-4 (P2, `shown`): `Mods.replaced(path)` skips Windows backslash paths on external `--mod-root` directories, and `tools/mod.py:46` teaches a `22,050 Hz` WAV rate that violates `tools/sound_rates.py`
- **Evidence:**
  - `core/mod_loader.gd:570` checks `if base != "" and path.begins_with(base + "/"):` without normalizing `\` to `/` on `base` or `path` `[READ core/mod_loader.gd:565-581]`. In a standalone Windows build (`!OS.has_feature("editor")`, line `46`), if any caller passes an unnormalized OS path with `\`, `begins_with(base + "/")` fails silently and skips mod sound overrides.
  - `tools/mod.py:44-53` generates its reference scratch `horn.wav` at `sr = 22050` (`22.05 kHz`) `[READ tools/mod.py:44-53]`, whereas `tools/sound_rates.py` (see `NOW.md:169` item `668`) requires `44,100 Hz` across shipped `.wav` assets.

## What Was Not Checked
- Running `python3 tools/broken_mods.py` and `python3 tools/mod.py` after adding broken-script, wrong-shape `rules/` & `data_by_id`, `0`-mass boat, and `0`-byte `.glb` test mods `[UNCHECKED]`.
