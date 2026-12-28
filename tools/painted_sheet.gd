extends RefCounted
## Development tool (item 809): what a painted model draws, held to the sheet inside its own .glb.
## Used by tools/painted.gd and tools/painted_block.gd. The whole sheet is compared, and each window
## mods/base/painted.json lists for the model on its own (Codex row 743: one window blacked out was
## 0.013 of the whole, under the allowance), the window's pixels scaled from the json's image size to
## the pinned sheet's own.

const PINNED_SHEET := "407b50befca45cdbe765b78983e802a3284f9155"   # (art/data/kit_shopfront_wide_b_painted_sheet.png at 23cea5c97, 61,688 bytes: the input Codex pinned, row 714)
const SLACK := 0.04       # (S3TC's error on this sheet is well under it, whole or a window; a mirrored sheet or a blacked-out window is far over)


## The painted sheet inside a .glb (its first image), read from the file's own bytes, not through
## the engine's loader; prints its size and SHA-1 so a run says which art it held the game to.
static func sheet_of(path: String, tag: String) -> Image:
	var data := FileAccess.get_file_as_bytes(path)
	if data.size() < 28 or data.decode_u32(0) != 0x46546C67:
		return null
	var jlen := data.decode_u32(12)
	var j = JSON.parse_string(data.slice(20, 20 + jlen).get_string_from_utf8())
	if not (j is Dictionary) or j.get("images", []).is_empty():
		return null
	var bv: Dictionary = j["bufferViews"][int(j["images"][0]["bufferView"])]
	var at := 20 + jlen + 8 + int(bv.get("byteOffset", 0))
	var png := data.slice(at, at + int(bv["byteLength"]))
	var h := HashingContext.new()
	h.start(HashingContext.HASH_SHA1)
	h.update(png)
	var sha := h.finish().hex_encode()
	print("%s: the model's sheet: %d bytes, sha1 %s%s" % [tag, png.size(), sha, " (the 61,688-byte sheet of 23cea5c97)" if sha == PINNED_SHEET else " (not 23cea5c97's sheet)"])
	var img := Image.new()
	if img.load_png_from_buffer(png) != OK:
		return null
	return img


## The windows painted.json lists for `model`, in the pixels of `sheet` (its size, not the json's).
static func windows(model: String, sheet: Image) -> Array:
	var out: Array = []
	var conf = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/painted.json"))
	var lit: Dictionary = conf.get("models", {}).get(model, {}).get("lit", {}) if conf is Dictionary else {}
	var size: Array = lit.get("image", [512, 512])
	var k := Vector2(sheet.get_width() / float(size[0]), sheet.get_height() / float(size[1]))
	for w: Array in lit.get("windows", []):
		var a := Vector2i(Vector2(float(w[0]), float(w[1])) * k)
		var b := Vector2i(Vector2(float(w[2]), float(w[3])) * k)
		out.append(Rect2i(a, b - a))
	return out


## Mean difference (0 to 1, over red, green and blue) between two images within `rect` (the whole
## image when empty), at full size; every fourth pixel each way for the whole, every one in a
## window; 1.0 when their sizes differ.
static func differ(a: Image, b: Image, rect := Rect2i()) -> float:
	var x := a.duplicate() as Image
	var y := b.duplicate() as Image
	for im in [x, y]:
		if im.is_compressed():
			im.decompress()
		if im.has_mipmaps():
			im.clear_mipmaps()
	if x.get_size() != y.get_size():
		return 1.0
	var step := 4
	if rect.size == Vector2i.ZERO:
		rect = Rect2i(Vector2i.ZERO, x.get_size())
	else:
		step = 1
	rect = rect.intersection(Rect2i(Vector2i.ZERO, x.get_size()))
	var sum := 0.0
	var n := 0
	for py in range(rect.position.y, rect.end.y, step):
		for px in range(rect.position.x, rect.end.x, step):
			var p := x.get_pixel(px, py)
			var q := y.get_pixel(px, py)
			sum += (absf(p.r - q.r) + absf(p.g - q.g) + absf(p.b - q.b)) / 3.0
			n += 1
	return sum / maxi(n, 1)


## What `drawn` gets wrong against `sheet`: the whole, then each of the model's windows. Prints a
## line for each; returns the faults (empty when it is the model's own sheet).
static func faults(drawn: Image, sheet: Image, model: String, tag: String, what: String) -> Array:
	var out: Array = []
	var whole := differ(drawn, sheet)
	var line := "%s: %s against the model's own sheet: whole %.4f" % [tag, what, whole]
	if whole > SLACK:
		out.append("%s: the image drawn is not the model's own sheet (mean difference %.3f)" % [what, whole])
	var wins := windows(model, sheet)
	if wins.is_empty():
		out.append("%s: painted.json lists no windows for %s" % [what, model])
	for i in wins.size():
		var off := differ(drawn, sheet, wins[i])
		line += ", window %d %.4f" % [i + 1, off]
		if off > SLACK:
			out.append("%s: window %d %s is not the model's own (mean difference %.3f)" % [what, i + 1, wins[i], off])
	print(line + " (%.2f allowed each)" % SLACK)
	return out
