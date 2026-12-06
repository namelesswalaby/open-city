extends SceneTree
## Compares two folders of pictures, shot by shot, for the PC's sweep (tools/sweep_pc.ps1).
## It judges nothing good or bad: it says which shots changed, and by how much.
##
##   godot --headless -s tools/picdiff.gd -- <old folder> <new folder> <pixel delta> <report share> [<diff folder>]
##
## A pixel has changed when any of its red, green or blue differs by more than <pixel delta>
## (0 to 255). A shot is listed as changed when the share of its pixels that changed is more
## than <report share> (0 to 1), or when its size differs. Each changed shot gets a picture in
## <diff folder>: the changed pixels red over the new shot, darkened. A new shot of another size
## than the old (the window was resized) is scaled to the old one's size first, and its line says
## "resized": the comparison is then rougher, at the edges of things.
## One line a shot:  PICDIFF same|changed|new|gone <name> share=<0..1> mean=<0..255>
## Then:             PICDIFF: <changed> of <compared> changed, <new> new, <gone> gone
## (The pictures are compared on the CPU, a byte at a time; about a second a shot.)


func _init() -> void:
	var a := OS.get_cmdline_user_args()
	if a.size() < 4:
		print("PICDIFF: FAIL usage: -- <old> <new> <pixel delta> <report share> [<diff folder>]")
		quit(2)
		return
	var old_dir: String = a[0]
	var new_dir: String = a[1]
	var delta := int(a[2])
	var share_limit := float(a[3])
	var diff_dir: String = a[4] if a.size() > 4 else ""
	if diff_dir != "":
		DirAccess.make_dir_recursive_absolute(diff_dir)
	var olds := _pngs(old_dir)
	var news := _pngs(new_dir)
	var changed := 0
	var compared := 0
	var fresh := 0
	var gone := 0
	for n in news:
		if not olds.has(n):
			print("PICDIFF new %s" % n)
			fresh += 1
			continue
		compared += 1
		var r := _compare(old_dir.path_join(n), new_dir.path_join(n), delta, diff_dir.path_join(n) if diff_dir != "" else "", share_limit)
		var is_changed: bool = r.share > share_limit
		if is_changed:
			changed += 1
		print("PICDIFF %s %s share=%.4f mean=%.2f%s" % ["changed" if is_changed else "same", n, r.share, r.mean, " resized" if r.resized else ""])
	for n in olds:
		if not news.has(n):
			print("PICDIFF gone %s" % n)
			gone += 1
	print("PICDIFF: %d of %d changed, %d new, %d gone" % [changed, compared, fresh, gone])
	quit(0)


func _pngs(dir: String) -> PackedStringArray:
	var out := PackedStringArray()
	var d := DirAccess.open(dir)
	if d == null:
		return out
	for f in d.get_files():
		if f.to_lower().ends_with(".png"):
			out.append(f)
	out.sort()
	return out


## {share, mean}: the share of pixels changed by more than delta, and the mean difference.
## Writes the diff picture to diff_path when the share is over the limit.
func _compare(old_path: String, new_path: String, delta: int, diff_path: String, share_limit: float) -> Dictionary:
	var a := Image.load_from_file(old_path)
	var b := Image.load_from_file(new_path)
	if a == null or b == null or a.is_empty() or b.is_empty():
		return {"share": 1.0, "mean": 255.0, "resized": false}
	a.convert(Image.FORMAT_RGBA8)
	b.convert(Image.FORMAT_RGBA8)
	var resized := a.get_size() != b.get_size()
	if resized:
		b.resize(a.get_width(), a.get_height(), Image.INTERPOLATE_BILINEAR)
	var da := a.get_data()
	var db := b.get_data()
	var n := da.size()
	var out := PackedByteArray()
	var want_diff := diff_path != ""
	if want_diff:
		out.resize(n)
	var hits := 0
	var total := 0
	var i := 0
	while i < n:
		var dr := absi(da[i] - db[i])
		var dg := absi(da[i + 1] - db[i + 1])
		var dbl := absi(da[i + 2] - db[i + 2])
		var m := maxi(dr, maxi(dg, dbl))
		total += m
		var hit := m > delta
		if hit:
			hits += 1
		if want_diff:
			if hit:
				out[i] = 255; out[i + 1] = 0; out[i + 2] = 0
			else:
				out[i] = db[i] >> 2; out[i + 1] = db[i + 1] >> 2; out[i + 2] = db[i + 2] >> 2
			out[i + 3] = 255
		i += 4
	var px := n / 4
	var share := float(hits) / float(maxi(px, 1))
	if want_diff and share > share_limit:
		var img := Image.create_from_data(a.get_width(), a.get_height(), false, Image.FORMAT_RGBA8, out)
		img.save_png(diff_path)
	return {"share": share, "mean": float(total) / float(maxi(px, 1)), "resized": resized}
