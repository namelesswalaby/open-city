# helimix | Does the mix test have track durations before it samples?

## Flaky · c7717c3c

At 48416465 the recorded verdict was PASS. The next sweep covered idle bake work (b4ece29e) and bus behaviour (c7717c3c). Expected `^HELIMIX: PASS`. First run 56 s, repeat 144 s.

```text
SCRIPT ERROR: Invalid access to property or key 'base:claude_radio' on a base object of type 'Dictionary'.
HELIMIX: PASS
```

Replay from a diagnostic clone with a 299 s process-group deadline. The times above are archived sweep times.

```sh
godot --headless --path "$PWD" -- --port=26861 --host --helimix
```

## Diagnosis

tools/heli_mix.gd:184 indexes the length cache after a fixed delay. core/radio.gd:205–227 returns immediately on cached durations but may defer completion otherwise. The failing run had a station with no duration entry. Load durations synchronously in the fixture before capture. This leaves gameplay streaming and the recorded mixes alone. Cache temperature at the original failure is unknown.

## Builder proposal

```diff
--- a/tools/heli_mix.gd
+++ b/tools/heli_mix.gd
@@ -46,2 +46,6 @@
         main.radio.mix_old = true
+    if not main.radio.ready_to_play(STATION, true):
+        print("HELIMIX: FAIL (station unavailable)")
+        get_tree().quit(1)
+        return
     _cap = AudioEffectCapture.new()
```

## Proved

Tested at `708b98d6` in isolation with 299 s per run. Restored trial files.

```text
$ godot --headless --path "$PWD" -- --port=26861 --host --helimix
candidate 136.81 s
HELIMIX: PASS
$ godot --headless --path "$PWD" -- --port=26861 --host --helimix --helimix-break
mix control 136.5 s
HELIMIX: FAIL (2)
```

The control failed H2 and H3 at −0.4 and 1.2 dB below the engine against the 6 dB minimum. The fixture passed once and retained sensitivity to the mix change. Cold-cache reproducibility was not measured.

Next item is `hours_drunk`.
