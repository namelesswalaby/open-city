# robots | Does the ladder still put standard androids only at its final level?

## Sweep evidence · 48416465

Expected `^ROBOTS: PASS` (sweep pattern). First failure or timeout below. Recorded duration 29 s.

```text
ROBOTS FAIL: 5 rung 6 puts out androids (2)
```

Reproduce from an isolated clone with the sweep time limit.

```sh
godot --headless --path "$PWD" -- --port=24739 --host --robots
```

Last earlier green sweep f79cf0db, first red 7e6dd5e1.

Changes to tools/robots.gd in that interval — none.

Response data changed at 2bc0f567.

## Diagnosis

Shown. mods/base/police/response.json:12–14 gives rung six a half share of android officers and seven a planetary squad. tools/robots.gd:148–164 forces every response through vehicle dismount. Verify the exact mixed crew on six and test seven via the squad path in lockdown.

## Builder proposal

```diff
--- a/tools/robots.gd
+++ b/tools/robots.gd
@@
-            if lv == ladder.size():
-                _say(androids >= 1 and robots == androids, "5 the top rung (%d) puts out %d androids of %d, all robots" % [lv, androids, u["crew"].size()])
+            if lv == 6:
+                _say(androids == 2 and robots == 2 and u["crew"].size() == 4, "5 mixed four-person crew")
+            elif lv == 7:
+                _say(row.get("npc") == "base:planetary_android" and row.has("squad"), "5 planetary squad configured")
             elif androids > 0:
```

Configuration alone cannot establish squad behavior. Require the live squad and robot flags in the companion test before replacing the old assertion.

## Proved

Tested at `5c9adce7` in the diagnostic clone. Each trial had a 300 s ceiling. Temporary edits were restored.

**Positive and negative results observed.** The data expects a mixed military crew at six and a planetary squad at seven. This checks the configuration only at seven. It still requires an independent live squad test before adoption.

**candidate · PASS · 27.66 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --robots
ROBOTS ok: 5 mixed four-person crew
ROBOTS ok: 5 planetary squad configured
ROBOTS: PASS
```

**original · FAIL · 27.35 s**

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --robots
ROBOTS FAIL: 5 rung 6 puts out androids (2)
ROBOTS FAIL: 5 the top rung (7) puts out 0 androids of 4, all robots
ROBOTS: FAIL
```

Trial diff

```diff
--- a/tools/robots.gd
+++ b/tools/robots.gd
@@ -160,4 +160,6 @@
             seen.append("%d:%d/%d" % [lv, androids, u["crew"].size()])
-            if lv == ladder.size():
-                _say(androids >= 1 and robots == androids, "5 the top rung (%d) puts out %d androids of %d, all robots" % [lv, androids, u["crew"].size()])
+            if lv == 6:
+                _say(androids == 2 and robots == 2 and u["crew"].size() == 4, "5 mixed four-person crew")
+            elif lv == 7:
+                _say(row.get("npc") == "base:planetary_android" and row.has("squad"), "5 planetary squad configured")
             elif androids > 0:
```

Next — red_shootout.md.
