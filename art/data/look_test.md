# Look test: a painted shop and bank tower beside today's

Pictures: `look_test_1.png` (shop from across the street), `look_test_2.png` (shop from about 4 m), `look_test_3.png`
(tower from down the street), `look_test_4.png` (both from about 150 m). Same camera, sun, sky and haze in each half, drawn in Blender with
the game's own light settings, not in the game. The shop's name is made up for the test.

Read from the built `.glb` files. "Drawn" leaves out the solid shape, which is the same in both (shop 720 triangles, tower 1,608).

| Model | Triangles drawn | Surfaces | Image | File | Image in video memory |
|---|---|---|---|---|---|
| Shop, now | 1,596 | 13 | none | 135 KB | none |
| Shop, painted | 808 (outside 612, inside 196) | 3 (outside 2, inside 1) | 512 x 896, 149 KB | 261 KB | 299 KB compressed, 2,389 KB not |
| Tower, now | 12,382 | 18 | none | 766 KB | none |
| Tower, painted | 1,846 (outside 976, banking hall 870) | 2 (outside 1, hall 1) | 1024 x 1280, 336 KB | 584 KB | 853 KB compressed, 6,827 KB not |
| Tower, painted, far | 58 | 1 | 512 x 256, 68 KB | 75 KB | 85 KB compressed, 683 KB not |

Files are in thousands of bytes. Video memory is worked out from the image's size (BC1 or RGBA8, with mipmaps), not measured.

**What each way loses.** The painted ones go soft up close: at 4 m the shop's window display is plainly a flat picture, its edges
blur, nothing moves behind the glass as you walk past, and the light painted on it stays put when the sun moves. Things repeat: both shop windows
show the same tins and the same card, the tower has twelve painted storeys for 144 windows, and every copy of a shop has the same stains. A painted
window cannot light by itself at night without more work, each image takes memory that today's models do not, and a change means repainting instead of
picking a colour. Today's stay sharp at any distance, take any colour, have real depth in every sill and pane and can light window by window, but
their walls and glass are blank, so close up there is nothing to look at and far off they read as white models; and they pay for it with 13 and
18 surfaces and, for the tower, nearly seven times the triangles.

**Not proven.** Nothing here has been run in the game: not frame rate, night, rain, or how Godot shrinks the images far off. The painted shop's outside is
over the 500 triangles `docs/lessons/painted_buildings.md` allows a closed building. As the code reads today, `core/look.gd` keeps only a
material's plain colour, so a painted model placed in a block would lose its image and its corner shade until that is changed.
