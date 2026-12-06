# Lessons from the PS2-era crime games: streaming, hiding loads, detail

*Gathered 2026-12-06 from public sources for Ada's loading design (iteration 135), on walaby's word: "you can learn things from their mistakes and limitations". Techniques only. Nothing of any game's content goes into Open City. Lines marked [inferred] are our reading, not a source's.*

| # | What they did | Where it fell short | What we do instead |
|---|---|---|---|
| 1 | Loaded each model from the disc as the player came near and dropped it behind him: 32 MB of RAM against about 130 MB of assets, the city cut into thousands of sectors ([1], [2]). | Fast cars outran it. Players saw rough buildings and gaps in the road. | We have gigabytes and an SSD. Keep every low-detail level loaded and stream only the detail. |
| 2 | Laid out the disc by place, wrote common files more than once, and defragmented memory constantly ([1]). | Helped, but not enough. | Not needed. |
| 3 | Low-detail stand-ins for every building, with the cities' skylines kept in memory ([3], [4]). | When the stand-ins themselves fell behind, the result was empty space. | **Something is always drawn.** A low-detail parent stays visible until all its children have loaded (Ada's far view, part 1, 1). |
| 4 | Slowed the player where streaming was weakest: 5% more air drag in hard places (players hear lost power, not extra drag), a long fast road reshaped, no flight in the first game, the one plane kept slow ([5], [6], [7]). | It was a cap on fun. | Last resort only. walaby has said the jet keeps its 130 m/s. |
| 5 | The second game loaded the detailed versions of buildings only when the player was not flying. From the air the low-detail ones were enough ([1]). | Close to the ground in a fast aircraft it still showed. | **Take it.** In the air, build low detail, skip the detail and don't wake blocks (Ada A7, A8). Load further ahead along the velocity, and give near, in-view squares first priority. |
| 6 | Shaped the map for streaming: long low-detail countryside between the cities ([5]). | n/a | Our country is rules with no blocks already (iteration 132). Keep the countryside cheap. |
| 7 | Streamed by sector from a tree of bounds. Each resource went from queued to reading to loaded, and big texture sets loaded over several frames ([8]). | n/a | Ada's per-frame budget (A5): spread work over frames and never stall. |
| 8 | Drew nothing hidden behind solid blocks, worked out per block. It took one game from 20 to 30 fps ([9]). | Added in the last weeks. | Not needed yet. Note it for dense downtown. |
| 9 | Set fog and far clip by hour and weather in a data file, to hide the edge of what was loaded ([10]). Their successor uses fog over low-poly distant buildings too ([11]). | A grey wall when flying. | Haze by height (Ada, part 1, 4; walaby's default): clear air from 200 m up, once the far view has roads. |
| 10 | The successor uses a hierarchy of detail, HD to LOD to SLOD1 to SLOD4. Each parent sits at its children's place and names the distance at which they take over, and the coarsest levels merge many objects into one mesh ([12], [13]). | n/a | Merge distant objects: a few draws for the far city. Godot's visibility ranges give per-object levels. |
| 11 | Chose the level on the graphics card, and crossfaded swaps with a checkerboard dither smoothed afterwards ([11]). | n/a | **Hide every swap.** Godot's `visibility_range_fade_mode` crossfades. No hard pop. |
| 12 | Distant lights are cheap points (position, colour, intensity), sorted by size so each fades at its own distance, with streetlights switched by day and night ([14]). | A cap of about 512 a frame ([15]). | The city at night from the air, as points, when we have night lighting. |
| 13 | Vehicle detail levels switch at about 15, 30, 65 and 130 m, sooner under load ([13]). | n/a | Numbers to start from for car levels. |
| 14 | A fast-vehicle game (another studio's, over 600 km/h) built far terrain from the heightmap with few vertices, loaded coarse texture mips first, and gave mandatory content priority ([16]). | n/a | Coarse first, detail after. Our far sheet is already from the heights. |

What still applies with more compute: something always drawn, speed and flight deciding what is loaded, swaps hidden, distant objects merged, and loading in steps without stalls. What we can drop: seek-time tricks, memory defragmentation, and slowing the player.

No public source covers how they built bridges or junctions. That is a question for watching the games run.

**The study of the games themselves is not made yet** (Windows 41, 2026-12-06). The session given it could open neither game's folder nor the web, so no row above is confirmed or added from a game's own files, and row 9's numbers are still the public record's. What is to be read (the older game's far clip and fog by hour, its spread of draw distances, its streaming memory) and what is to be looked at (nine junction questions, seven bridge questions, seven on distance), each with our number beside it, is in `docs/lessons/study.md`. Its answers come back here as rows.

[1]: https://api.fxtwitter.com/ObbeVermeij/status/1783484201171321148
[2]: https://www.notebookcheck.com/GTA-III-auf-der-PS2-So-quetschte-Rockstar-Liberty-City-in-winzige-32-MB-RAM.1298877.0.html
[3]: https://gtamods.com/wiki/IPL
[4]: https://insider-gaming.com/inside-the-development-of-gta-san-andreas/
[5]: https://80.lv/articles/gta-3-developer-explained-why-he-had-to-slow-players-down/
[6]: https://api.fxtwitter.com/ObbeVermeij/status/1783488805313429566
[7]: https://hackaday.com/2024/04/27/how-additional-aerodynamic-drag-helped-make-gta-iii-work-on-ps2
[8]: https://wiki.preview.multitheftauto.com/reference/GTA_Resource_Streaming
[9]: https://powerupgaming.co.uk/2026/10/25/how-gta-3-hit-30fps-with-crash-bandicoot-trick/
[10]: https://gtamods.com/wiki/Timecyc.dat
[11]: https://www.adriancourreges.com/blog/2015/11/02/gta-v-graphics-study/
[12]: https://docs.fivem.net/docs/assets-manual/beginner-series/part-6/
[13]: https://www.modding-forum.com/guide/1-lod-models/
[14]: https://docs.sollumz.org/documentation/maps/lod-lights
[15]: https://www.gta5-mods.com/misc/lodlightlimitpatch
[16]: https://gamedeveloper.com/design/q-a-inside-the-tools-and-techniques-used-to-build-i-the-crew-2-i-s-open-world
