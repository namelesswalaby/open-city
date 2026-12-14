# Guest audio | Which script can silence the entire mix?

Expected audible output after joining. One two-machine guest reported total silence. No captured failure line, known good/bad commit pair or affected mixer readings. Windows 244 (2a47ba38) added observations. A headless pair cannot establish audibility.

At 4f398c0a this inventory took 0.024 s and returned 46 matching lines, all under core. No base script directly touches AudioServer.

```sh
git grep -n 'AudioServer\.' -- 'core/*.gd' 'mods/base/scripts/*.gd' | wc -l
#       46
```

| core script and lines | Operation and scope |
|---|---|
| options.gd 317–324 | Find or create a named bus, set its send with Master fallback and attach its effect. |
| options.gd 392–401 | Write Master gain and mute unconditionally from the master setting. At or below −41 dB it mutes bus 0. Separately apply bus offsets and group mutes. Saved settings load at 208–212. |
| water_view.gd 61–68, 86 | Append a disabled low-pass to Master, enable underwater and disable on exit. A stale underwater state could dull everything. Disabled effects persist. No mute write. |
| metro_sound.gd 93–114, 120–128 | Create Tunnel at slot 1 with reverb and low-pass, send to Master. Switch Cars and Effects between Tunnel and Master and toggle Tunnel effects. A fresh instance can add another bus. Other groups bypass this switch. |
| weather_sound.gd 216–220, 327–329 | Change the outdoor bed and voice filter cutoffs on their own buses. |
| weather_sound.gd 93, 346–349, place_sound.gd 67, metro_sound.gd 184, metro_voice.gd 143 | Read bus existence or follow sends, select player routing. No global write. |
| lag_recorder.gd 174–176, 971 | Read mute, stereo peaks and dummy driver status. No writes. |

**Shown** — only options writes Master mute or gain. A saved mute can explain silence. Its presence on the affected guest is unknown. Adding buses is a separate lifecycle issue. Preserve settings and add a gain sample beside the existing summary to distinguish low output from mute. This is diagnostic only.

```diff
--- a/core/lag_recorder.gd
+++ b/core/lag_recorder.gd
@@ -971,1 +971,2 @@
             _join_muted, AudioServer.is_bus_mute(0), AudioServer.get_driver_name() == "Dummy"])
+        out.append("Master gain now %.1f dB, effects %d" % [AudioServer.get_bus_volume_db(0), AudioServer.get_bus_effect_count(0)])
```

## First three observations on the affected guest

1. Save the existing Guest join line before restarting. Compare mute seen and muted now with the Master slider and the volume section of user://options.cfg.
2. While a known sound plays, compare Master peak with the selected output, dummy flag and OS application mixer. An active peak with no audible output points downstream.
3. Compare title, dry land and return to title. Inspect enabled Master filters and count Tunnel buses. Compare music with Cars and Effects to isolate routing.

Next — join_stall.md.
