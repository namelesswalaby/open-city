extends SceneTree
## Decodes sound files to raw samples for tools/sounds.py (the sound level check), which
## cannot read Ogg Vorbis or MP3 by itself. Run by that script, not by hand:
##     godot --headless --path . -s tools/sound_decode.gd -- <in> <out> [<in> <out> ...]
## Each <in> (a .ogg, .mp3 or .wav, a path from the project's root or absolute) is played
## through Godot's own decoder, once, not looped, and written to <out> as 32-bit float
## stereo, interleaved, at the mix rate. One line per file:
##     DECODED <in> frames=<n> rate=<hz> length=<s>
## or  UNREADABLE <in>  when Godot cannot load it. Ends DECODE: DONE.
## The mix rate is the audio server's (44.1 kHz headless); a file at another rate is
## resampled on the way, which can move a sample peak by a few tenths of a dB, no more.

const CHUNK := 65536


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var rate := float(AudioServer.get_mix_rate())
	var i := 0
	while i + 1 < args.size():
		_decode(args[i], args[i + 1], rate)
		i += 2
	print("DECODE: DONE")
	quit(0)


func _decode(src: String, dst: String, rate: float) -> void:
	var path := src
	if not path.is_absolute_path() and not path.begins_with("res://"):
		path = "res://" + path
	var abs_path := ProjectSettings.globalize_path(path)
	var stream: AudioStream = null
	match src.get_extension().to_lower():
		"ogg":
			stream = AudioStreamOggVorbis.load_from_file(abs_path)
		"mp3":
			stream = AudioStreamMP3.load_from_file(abs_path)
		"wav":
			stream = AudioStreamWAV.load_from_file(abs_path)
	if stream == null:
		print("UNREADABLE ", src)
		return
	if "loop" in stream:
		stream.set("loop", false)
	if stream is AudioStreamWAV:
		(stream as AudioStreamWAV).loop_mode = AudioStreamWAV.LOOP_DISABLED
	var length := stream.get_length()
	var total := int(round(length * rate))
	var f := FileAccess.open(dst, FileAccess.WRITE)
	if f == null:
		print("UNREADABLE ", src, " (cannot write ", dst, ")")
		return
	var pb := stream.instantiate_playback()
	pb.start(0.0)
	var done := 0
	while done < total:
		var n := mini(CHUNK, total - done)
		var frames: PackedVector2Array = pb.mix_audio(1.0, n)
		if frames.is_empty():
			break
		f.store_buffer(frames.to_byte_array())
		done += frames.size()
	f.close()
	print("DECODED ", src, " frames=", done, " rate=", int(rate), " length=", snappedf(length, 0.001))
