# Painted buildings: what old city games did

The numbers read from the games themselves are in [painted_buildings_measured.md](painted_buildings_measured.md); where the two differ, that file is right.

Marks: **[M]** a maker said it. **[O]** others measured or documented it. **[I]** our inference. **[S]** search extract only; the page refused us.

**Short answer:** the numbers back walaby's worry. In Sony Europe's scans of PS2 games a *whole frame* averaged 52,000 polygons (10,000 to 145,000) and 1.5 MB of image data (0.5 to 5.5) [M, 1]. Our bank tower alone draws 20,448 triangles and holds no image. Speed is not proven: at Gully's the processor was the limit, not the graphics card.

## What they did

| What they did | Why it worked | What we do |
|---|---|---|
| Spent memory on images, not shapes. Artists photographed Miami and western cities for them [M, 2]. | An image shows brick, dirt and age that flat colour cannot. | Paint our own. No photographs. |
| Shared images. San Andreas let one set borrow from a parent set, 38 links; GTA IV had 867 [O, 3]. | One brick serves a district. | One sheet a street. |
| Before streaming, GTA III's images were shrunk and reused everywhere; the city looked bland [M, 2]. | It failed: a mistake they name. | Share walls, never signs or stains. |
| Painted light into corner colours. San Andreas stored a day set and a night set and blended them [O, 4]. | Soft shading for no lights. | Paint shade and grime, never sunlight: our sun is real. |
| GTA V still did it: one corner channel for shade, one for lamplight at night [O, 5]. | Night looks lit with few real lamps. | Copy this. |
| Lit windows were extra glowing models shown by the hour [O, 6, 7]. | No lamps needed. | One mask in the same material, driven by `oc_night`. |
| Road-sign words came from one letter image [O, 8]. | Many signs, one image. | Same for street names. |
| Kept about 140 insides in separate worlds, many reused [O, 9]. | Closed buildings stayed shells. | Ours are seamless: hide insides by distance. |
| GTA V drew several blocks, far off, as one piece in one draw [O, 10]. | Hundreds of draws became one. | Merge a block's *far* models only. |
| San Andreas had one far copy per object; some did not match the near shape [O, 11]. | A mistake. | Build both from one script. |

**Road markings.** San Andreas's seem painted into the road image, since mods change them there [I, from S]. In GTA V a forum user saw a tiny gap under the lines and took them for a layer on top [O, unconfirmed, 12]. Our ground shader already paints crossings; keep that. Avoid Godot decals for stripes: they and lights share a default limit of 512 in view [13].

**Dense and smooth.** One GTA V frame used 4,155 draws and 1,113 images [O, 10]. Rockstar's engineers call streaming the backbone [M, 14].

## What still pays in Godot 4.7

- **Yes:** fewer materials. 20,000 objects draw much faster with 100 materials than 20,000 [15].
- **Yes:** same mesh, same solid material: Godot groups copies itself [16].
- **Yes:** far models. Avoid triangles smaller than a pixel [15]. Ranges can swap many pieces for one [17].
- **Yes:** MultiMesh for props, split by area; it is culled whole [18].
- **With care:** merging near buildings. Ours *raised* draws from 1,006 to 1,204 and saved no time (Iteration 475).
- **Last resort:** a sheet made only to cut draws [15].
- **No longer:** 16-colour or tiny images [I], shaving 50 triangles [15].

## Budgets to change

| Row | Now | Change to | Why |
|---|---|---|---|
| Closed building | 300 | 500; tower 1,000 | The outline and corner shading need it [I]. Keep 1 or 2 surfaces. |
| Far away | 400 | 12 to 60 each; a merged block 2,500, 1 surface | **Wrong today:** far may exceed near. GTA V drew square kilometres in 2,500 [O, 10]. |
| Who needs a far model | over 1,000 triangles | also anything over 2 surfaces | Draws matter more than triangles [I]. |
| Walk-in | 4 surfaces, all in | outside 2; inside 4, its own node, hidden past about 40 m | The street should not pay for insides [I]. |
| Image | 512, big 1,024, one each | one 2,048 sheet a shop street (eight fronts plus shared brick); 1,024 for a street of houses. Shop fronts 64 pixels a metre, the rest 32 | At 10 m, 1080p shows about 77 pixels a metre (70° view) [I]. |
| Image memory | none | 0.7 MB for 1,024, 2.7 MB for 2,048 | Our sums: compressed, 4 bits a pixel, mipmaps. Check that models loaded from disk get both. |

## Recipe

**All three.** Mipmaps on. Leave 8 pixels between pieces. Add a small mask image: red takes tint, green is a window that can light, blue shines. Put corners every 3 to 4 m; darken them at the ground, under eaves and in recesses.

**Main Street shop** (10 m wide, 9 m tall, 20 m deep; closed)
1. Model the box, parapet, cornice, awning, sign box and a doorway 0.4 m deep.
2. Paint the front whole: 640 × 576 pixels. Include upper windows, frames, sill shadows, a room behind the glass, and stains below the cornice.
3. Sides and back use one 256-pixel brick patch, 4 m across. Cut the wall at each repeat.
4. Give it its own sign and one flaw.
5. Aim: about 250 triangles, 1 surface.

**Tower** (61 × 38 × 82 m)
1. Model the podium, entrance, corner piers and crown.
2. Shaft: one repeating 512 image of 4 windows by 4 floors. Surface 1.
3. Podium and crown share a 1,024 image, surface 2.
4. Pick lit windows by world position, to hide the repeat at night.
5. Aim: under 1,000 triangles outside; banking hall separate.

**House** (8.5 × 7.8 × 9.4 m)
1. Model the walls, roof with eaves, porch, steps and chimney.
2. Paint siding, windows, door and shingles on the street's sheet.
3. Change tint and porch by copy. Keep one material.
4. Aim: 300 triangles, 1 surface. Today: about 2,000 and 19 colour roles.

**Then prove it:** same camera, noon and wet night, old and new. Record draws, processor and graphics time, from 5, 30 and 150 m.

## Not found

For San Andreas: triangles in one building, image sizes, images per district, draws per frame, far-swap distances. Also a GTA IV frame study, and numbers for The Getaway, True Crime, Driver, Bully or Mercenaries. One review called San Andreas's pop-up worse than before [S].

## Sources

1. [Sony Europe slides, 2003](https://retrocdn.net/images/8/81/HowFarHaveWeGot.pdf)
2. [Former technical director's blog, copy](https://gist.github.com/WillPresley/d57d48b3d5f7f7b4bde4a2a3547c7de6)
3. [Parent image sets](https://www.grandtheftwiki.com/TXDP)
4. [Night corner colours](https://gtamods.com/wiki/Night_Vertex_Colors_(RW_Section))
5. [Sollumz](https://docs.sollumz.org/tutorials/creating-interiors/texturing)
6. [Timed objects](https://www.grandtheftwiki.com/TOBJ)
7. [Object flags](https://gtamods.com/wiki/Item_Definition)
8. [Signs](https://80.lv/articles/here-are-some-fun-facts-about-gta-san-andreas-insides)
9. [Interiors](https://gta.wiki/w/Interiors_in_GTA_San_Andreas)
10. GTA V frame study, [1](https://www.adriancourreges.com/blog/2015/11/02/gta-v-graphics-study/), [2](https://www.adriancourreges.com/blog/2015/11/02/gta-v-graphics-study-part-2/)
11. [Map rebuilder](https://habr.com/ru/articles/1057352/)
12. [Forum](https://forums.unrealengine.com/t/easiest-way-to-add-yellow-and-white-lines-on-a-road/24352/7)
13. [Godot decals](https://docs.godotengine.org/en/4.7/tutorials/3d/using_decals.html)
14. [MCV interview](https://www.mcvuk.com/inside-rockstar-north-part-3-the-tech/)
15. [Godot GPU](https://docs.godotengine.org/en/4.7/tutorials/performance/gpu_optimization.html)
16. [Godot 3D](https://docs.godotengine.org/en/4.7/tutorials/performance/optimizing_3d_performance.html)
17. [Godot ranges](https://docs.godotengine.org/en/4.7/tutorials/3d/visibility_ranges.html)
18. [Godot MultiMesh](https://docs.godotengine.org/en/4.7/tutorials/performance/using_multimesh.html)
