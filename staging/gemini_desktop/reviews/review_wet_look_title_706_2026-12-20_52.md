# Review 52 — #706 Landed Wet Ground & Materials After Title Reload (Iteration 739)

**Date:** 2026-12-20  
**Reviewer:** Gemini (read-only code audit; Rule 6 compliant — no Godot or git executed)  
**Question (Kind 1 — Today's Pushes):** Does Iteration 739 (`#706`, keeping roads wet after `leave_to_title()`) in `core/wet_look.gd` and `tools/rain_look.gd` actually cover a scene reload in rain, and can `R7` pass while `WetLook.apply()` is broken?  
**Read:** `core/wet_look.gd`, `core/weather_keeper.gd`, `core/building_detail.gd`, `tools/rain_look.gd`, `DEVLOG.md` at `20992f10` (`20992f1002cd9c73320512a562299336937d772e`).

---

## Findings

| # | Severity | Finding | Evidence | Player Impact | Confidence |
| --- | --- | --- | --- | --- | --- |
| 1 | **P0** | `tools/rain_look.gd` R7 bypasses `WetLook.apply()` completely and implements `--rainlook-break=title` inside the test script by skipping the call (`if brk != "title"`), so R7 would still pass even if `core/wet_look.gd:88` were reverted to `not ground_done`. | `[READ tools/rain_look.gd:99-104]` constructs `_Holder.new(fresh)` and calls `WetLook.ground_wet(_Holder.new(fresh))` directly, gated on `if brk != "title":`. It never exercises `WetLook.apply()` (`[READ core/wet_look.gd:88]`), where the actual scene-reload gate (`not ground_done or city.get("_ground_shader") != ground_shader`) lives, and `core/wet_look.gd` has no `--rainlook-break=title` fault switch at all. | A future edit to `WetLook.apply()` that drops the `ground_shader` comparison at `core/wet_look.gd:88` will leave roads dry after returning from the title while `R7` and `--rainlook-break=title` both report the expected verdicts. | **shown** |
| 2 | **P1** | `WetLook.models()` tracks `_watching` as a static bool across scene reloads (`reload_current_scene()`), so leaving to the title while `wet > 0.0` and re-entering in rain never re-runs `_walk(city.get_tree().root)` on the new scene. | `[READ core/wet_look.gd:118-128]` sets `static var _watching := false` to `true` once and only enters `if on and not _watching:` when `_watching` is `false`. If a player leaves to the title during rain (`wet > 0.0` throughout), `_watching` remains `true`, so any meshes already present in the reloaded scene tree before `apply()` runs are skipped by `_walk()`, and stale freed `Material` refs remain in `_wetted` until weather turns dry (`:132-135`). | Outdoor block/shed props already instanced at scene start after a rainy title reload can miss the wet pass until dry weather cycles `_watching` off and back on. | **likely** |
| 3 | **P2** | `buildings_done` (`core/wet_look.gd:90, 230`) still uses a bare boolean without tracking `building_shader: Shader` identity. | `[READ core/wet_look.gd:90, 230-236]` checks `not buildings_done`, whereas `[READ core/building_detail.gd:361-368]` caches `static var _material`. Safe today while `_material` is never cleared, asymmetric if `BuildingDetail._material` is ever reset on mod reload. | Generated buildings would stay dry if `BuildingDetail._material` is ever rebuilt at runtime. | **a guess** |

---

## Proposals

1. **Move `--rainlook-break=title` into `core/wet_look.gd:88` and call `WetLook.apply()` in `tools/rain_look.gd` R7:**
```diff
--- a/core/wet_look.gd
+++ b/core/wet_look.gd
@@ -34,6 +34,8 @@ static var _pass: ShaderMaterial
 static var _pattern_done: Material      # the laid ways' material the look's numbers were last put on
 static var ground_shader: Shader = null   # the one made wet (by identity: a new scene brings a new shader)
 static var ground_done := false          # the squares' ground shader carries the wet
+static var _city_watched: Node = null     # [NEW] the city whose initial tree _walk() covered
+static var _title_old := OS.get_cmdline_user_args().has("--rainlook-break=title")   # [NEW]
 
@@ -85,11 +87,12 @@ static func apply(city: Node, wet_now: float, rain_now: float) -> void:
 	wet = wet_now
 	rain = rain_now
-	if wet > 0.0 and city != null and (not ground_done or city.get("_ground_shader") != ground_shader):
+	if wet > 0.0 and city != null and (not ground_done or (not _title_old and city.get("_ground_shader") != ground_shader)):
 		ground_wet(city)
```
   And in `tools/rain_look.gd:99-104`, pass `_Holder.new(fresh)` through `WetLook.apply(_Holder.new(fresh), 1.0, 1.0)` (without `if brk != "title"` in the test!) so `R7` exercises the real `apply()` entry point and fails when `--rainlook-break=title` disables the shader-identity check.

2. **Re-walk a new `city` instance in `WetLook.models()` (`core/wet_look.gd:123-128`):**
   - Track `_city_watched` `# [NEW]` (or prune `!is_instance_valid(m)` in `_wetted` and call `_walk(city)` whenever `on and city != _city_watched`) so a rainy `reload_current_scene()` wets meshes already in the new city tree.

---

## What Was Not Checked
- Headless `--rainlook` execution on a fully imported checkout (Rule 6: no Godot run; `DEVLOG.md:75905` also notes `R2` still needs verification on a checkout with imported quarry shed models).
