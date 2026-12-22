# Repainting a building by hand

1. Pick a building. In `art/data/` it has `<name>_sheet.png`, the picture it wears, and `<name>_guide.png`, the same picture with every part outlined and named.
2. Open the sheet in any paint program (turn it to RGB if it opens as "indexed"), and paint over the parts you want changed. The guide is twice the size, with a key down its right side: lay it on top as a layer to see what you are painting.
3. You may work at 2 or 4 times the size for more detail. Keep the whole sheet's shape: do not crop it or move a part. Take your paint a little past each part's edge, and paint no corner shadows or sunlight: the building adds them.
4. Parts that run the full width repeat sideways, so their left and right ends must meet. Walls, boards or brick painted pale grey are coloured by the game: leave them pale.
5. Save it here, in `art/hand/`, flattened, as an ordinary 8-bit PNG with the sheet's own name, `<name>_sheet.png`. Nothing ever writes over it.
6. Ask for a build (`python3 art/build.py <name>`). The building wears your picture, near and far. If something does not fit, the build stops and says what. To go back, take your file out and build again.
