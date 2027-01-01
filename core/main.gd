extends Node3D
## The game itself: builds the map, starts or joins a session, spawns players and things,
## and draws the menus.

const Clock := preload("res://core/made_clock.gd")
const Bodies := preload("res://core/bodies.gd")
const Player := preload("res://core/player.gd")
const FadeIn := preload("res://core/fade_in.gd")
const Prop := preload("res://core/prop.gd")
const Knock := preload("res://core/knock.gd")
const Kinds := preload("res://core/kinds.gd")
const Vehicle := preload("res://core/vehicle.gd")
const Npc := preload("res://core/npc.gd")
const MapBuilder := preload("res://core/map_builder.gd")

const City := preload("res://core/city.gd")
const Combat := preload("res://core/combat.gd")
const Radio := preload("res://core/radio.gd")
const Windows := preload("res://core/windows.gd")
const BulletMarks := preload("res://core/bullet_marks.gd")
const Blood := preload("res://core/blood.gd")
const FarCrowd := preload("res://core/far_crowd.gd")
const CarSound := preload("res://core/car_sound.gd")
const MapView := preload("res://core/map_view.gd")
const Lore := preload("res://core/lore.gd")
const HurtView := preload("res://core/hurt_view.gd")
const WaterView := preload("res://core/water_view.gd")
const PersonCard := preload("res://core/person_card.gd")
const StaminaView := preload("res://core/stamina_view.gd")
const HandsView := preload("res://core/hands_view.gd")
const FlightView := preload("res://core/flight_view.gd")
const DriveHud := preload("res://core/drive_hud.gd")
const HudFocus := preload("res://core/hud_focus.gd")
const PhotoMode := preload("res://core/photo_mode.gd")
const Weather := preload("res://core/weather.gd")
const Movement := preload("res://core/movement.gd")
const Look := preload("res://core/look.gd")
const Daylight := preload("res://core/daylight.gd")
const Options := preload("res://core/options.gd")
const BugReport := preload("res://core/bug_report.gd")
const Watchdog := preload("res://core/watchdog.gd")
const LagRecorder := preload("res://core/lag_recorder.gd")
const HarmRecorder := preload("res://core/harm_recorder.gd")
const WorldSave := preload("res://core/world_save.gd")
const Wardrobe := preload("res://core/wardrobe.gd")
const HomeBed := preload("res://core/home_bed.gd")
const Seats := preload("res://core/seats.gd")
const Offers := preload("res://core/offers.gd")
const HomeChest := preload("res://core/home_chest.gd")
const SluiceNode := preload("res://core/sluice.gd")
const HomeBerth := preload("res://core/home_berth.gd")
const HomeHull := preload("res://core/home_hull.gd")
const Home := preload("res://core/home.gd")
const HoursKeeper := preload("res://core/hours_keeper.gd")
const Economy := preload("res://core/economy.gd")
const Bank := preload("res://core/bank.gd")
const Hints := preload("res://core/hints.gd")
const Controls := preload("res://core/controls.gd")
const Ui := preload("res://core/ui.gd")
const MenuTheme := preload("res://core/menu_theme.gd")
const HelpView := preload("res://core/help_view.gd")
const HowTo := preload("res://core/howto.gd")
const Haze := preload("res://core/haze.gd")
const Buoyancy := preload("res://core/buoyancy.gd")

# The map a player starts on (walaby, 2026-12-06: "make the new map the one that loads up").
# A run with any switch but who to play with (--host, --join=, --name=) is a test or a tool,
# and keeps the old town its checks were written for. --map= wins over both.
const MAP_ID := "base:region"
const TEST_MAP_ID := "base:city"
const MAX_ENTITIES := 400
var _spawn_quiet := OS.get_cmdline_user_args().has("--spawn-break=quiet")      # made fault (item 619, tools/spawn_limit.gd): the limit refuses in silence, as before

var map: Dictionary = {}
var map_id := ""                 # which installed map this run is on (MAP_ID, TEST_MAP_ID or --map=)
var city: City                   # the grid of blocks; see core/city.gd
var weather_keeper: Node         # core/weather_keeper.gd: puts the weather's record on the world (Iteration 287, WS3)
var haze: Haze                   # the haze thins and opens out with the eye's height (core/haze.gd)
var combat: Combat               # health, damage, weapons; see core/combat.gd
var radio: Radio                 # car radios; see core/radio.gd
var trains: Node                 # trains on the map's lines; see core/trains.gd
var freight: Node                # freight trains a map file places on open ground; see core/freight.gd
var barks: Node                  # lines people say unasked, over the head, on every machine in earshot (core/barks.gd; docs/people.md Job 7)
var flybys: Node                 # planes overhead, flown by a pilot that sees ahead; see core/flybys.gd (item 300)
var bank_branches: Node          # core/bank_branches.gd: any building a bank branch (item 794)
var purse_loss: Node             # core/purse_loss.gd: a death drops the purse's share, an arrest gives it to the police (item 497)
var staff_line: Node             # core/staff_line.gd: a staff-only line's riders, passes and security line (item 355)
var ads: Node                    # billboards and posters, from mods/*/ads/ (core/ads.gd; item 330)
var metro_sound: Node            # the Tunnel bus and the trains' sounds; see core/metro_sound.gd
var metro_voice: Node            # the platforms' announcements: words on the boards and stand-in chimes; see core/metro_voice.gd
var place_sound: Node            # the sound of each place, a bed by the listener's distance; see core/place_sound.gd
var bullet_marks: BulletMarks    # a shot wall keeps the mark; see core/bullet_marks.gd
var windows: Windows             # building windows that break; see core/windows.gd
var blood: Blood                 # blood on the ground; see core/blood.gd
var edition_label: Label         # the version under the title (core/updater.gd, an autoload, adds how its looking for a newer one went)
var far_crowd: FarCrowd          # people and cars in the distance; see core/far_crowd.gd
var car_sound: CarSound          # engines, tyres, horns and crashes; see core/car_sound.gd
var map_view: MapView            # the corner map and the whole map on M; see core/map_view.gd
var lore: Lore                   # the map's story: the district's name card, names on the map (core/lore.gd)
var stamina_view: StaminaView    # the stamina bar; see core/stamina_view.gd
var hands_view: HandsView        # the combat or free hands mark; see core/hands_view.gd
var flight_view: FlightView      # the flying instruments, while at the controls of an aircraft; see core/flight_view.gd
var play_info: Node              # the F3 line (frames a second, where you are) and the play log; see core/play_info.gd
var debug_menu: Node             # the testers' debug menu (F7, a cheat) and its overlays; see core/debug_menu.gd
var trainer: Node                # the one menu (Q): spawning, the rules and the testers' tools; see core/trainer.gd (item 357)
var drive_hud: DriveHud          # speed, gear, the vehicle's health, handbrake, radio, while driving; see core/drive_hud.gd
var hud_focus: HudFocus          # each part of the bottom row shown only while it is relevant; see core/hud_focus.gd
var photo: PhotoMode             # photo mode: the HUD hidden, a camera on a leash, a picture saved; see core/photo_mode.gd
var water_view: WaterView        # the view and the sound under water, and the breath bar; see core/water_view.gd
var person_card: PersonCard      # who somebody is, while a button is held; see core/person_card.gd
var _last_shot_felt: Dictionary = {}   # the test's own: the last hurt the host's player was told a source for (a bleed after a shot is told none, and comes after it)
var _host_hurts: Array = []      # the test's own: hurts to the host's player, kept to print when no check is counting frames
var _car_bursts: Array = []        # ...and every burst that no weapon made (a car's)
var _cars_burst: Array = []        # ...and every "vehicle_exploded" event: which car, where, by whom and when
var _shell_bursts: Array = []      # two-copy test: every burst a weapon made (the "explosion" event's own words)
var hurt_view: HurtView          # what being hurt looks and sounds like to the one hurt; see core/hurt_view.gd
var world: Node3D
var players: Node3D
var entities: Node3D
var player_spawner: MultiplayerSpawner
var entity_spawner: MultiplayerSpawner

var start_menu: Control
var title_hour := -1.0  # Local lighting only, never part of the world clock or network rules.
var spawn_menu: Control
var hud: Control
var crosshair: Control         # the + in the middle; core/player.gd tightens it while aiming down the sights
var status: Label
var address: LineEdit
var port_box: SpinBox
var in_game := false
var run_bot := false
var autotest_met := false      # the host's scripted test has its guest, or none was to be waited for (--await-guest)
var autotest_done := false     # ...and has done its last step (see _dump_later)
var _dumped := false
var start_mode := "base:sandbox"
const NO_BULL := "base:no_bull"
const NEXT_SOLO := "no_bull_solo"
const NEXT_HOST := "no_bull_host"
var _ending_note := ""
var _next_city := ""
static var _title_modes: Dictionary = {}


# The one menu gathers its rows again on every opening. Keep its choice
# and the classic picker on the same list, even after a mod adds a mode.
class GameMenu extends "res://core/trainer.gd":
	func _expand(r: Dictionary) -> Array:
		var entries := super._expand(r)
		if not r.get("mode", false):
			return entries
		var ids: Array = main.game_modes()
		if ids.is_empty() or main.title_only_mode():
			return []
		var row: Dictionary = entries[0]
		row.choices = ids.map(func(id): return Modes.display_name(id))
		row.get = func(): return maxi(0, ids.find(Modes.current_id))
		row.set = func(i): Modes.start(ids[int(i)])
		return entries


func _ready() -> void:
	Modes.available.merge(_title_modes, true)
	_title_modes.clear()
	if Net.title_note == NEXT_SOLO or Net.title_note.begins_with(NEXT_HOST + ":"):
		_next_city = Net.title_note.get_slice(":", 0)
		if _next_city == NEXT_HOST:
			_port_arg = int(Net.title_note.get_slice(":", 1))
		Net.title_note = ""
	_setup_input()
	map_id = MAP_ID if plays_only() else TEST_MAP_ID
	map = Mods.maps.get(map_id, {})
	if map.is_empty():
		push_error("Map %s not found. Is mods/base present?" % map_id)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--map="):          # start on another installed map than the game's own, by its id: --map=base:city (every machine in a game needs the same one)
			if Mods.maps.has(arg.get_slice("=", 1)):
				map_id = arg.get_slice("=", 1)
				map = Mods.maps[map_id]
			else:
				push_error("Map %s not found: the game's own is used." % arg.get_slice("=", 1))
		elif arg == "--roadscene":             # the road scene check runs on a map of its own with a scene of roads (tools/road_scene.gd)
			map = load("res://tools/road_scene.gd").made_map(map)
		elif arg == "--country":               # the country tool runs on a map of its own, made in tools/country.gd
			map = load("res://tools/country.gd").made_map(map)
		elif (arg == "--waytraffic" or arg == "--ways" or arg == "--notraffic") and not Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--map=") or a.begins_with("--town=")):
			map = load("res://tools/ways.gd").made_map(map)
			if arg == "--notraffic":
				for way: Dictionary in map["ways"]:
					if way["name"] == "lane":
						way["traffic"] = false   # (item 837: tools/no_traffic.gd)
			# ...and so do the ways tool (tools/ways.gd; with --map= it runs on that map) and the tool for traffic on ways (with --town=, a town's streets: tools/town_traffic.gd)
		elif (arg == "--sluice" or arg == "--milldrive" or arg == "--quarrydrive") and not Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--map=")):
			map_id = MAP_ID                    # the sluice check runs at the mill, on the game's own map (tools/sluice.gd)
			map = Mods.maps.get(map_id, {})
		elif arg == "--bus-street" or arg == "--bus-street=guest":     # the bus street check: the ways tool's land, a test street with a block at each end, a crossing and a placed bus line (tools/bus_street.gd; item 798)
			map = load("res://tools/bus_street.gd").made_map(map)
		elif arg == "--crossing" or arg == "--crossing=guest":     # the railroad crossing check: the ways tool's land, a ring of road and a crossing on it (tools/crossing.gd; item 789)
			map = load("res://tools/crossing.gd").made_map(map)
		elif arg == "--rampjoin":              # the ramp join check: the ways tool's land and a motorway with ramps joined at its lane's edge (tools/ramp_join.gd; item 707)
			map = load("res://tools/ramp_join.gd").made_map(map)
		elif arg == "--trench":                # the trench check: the ways tool's map and a road in a cut (tools/trench.gd)
			map = load("res://tools/trench.gd").made_map(map)
		elif arg == "--earth":                 # the earthworks check: the ways tool's map and a made pit (tools/earth.gd)
			map = load("res://tools/earth.gd").made_map(map)
		elif arg == "--trains" or arg == "--metro-sound" or arg == "--meets" or arg == "--metropeople" or arg == "--trainseats" or arg == "--ridestride" or arg == "--lagrecaboard":     # the trains' check, the sound check, the train meets things (tools/meets.gd, L7): the lines tool's map (tools/trains.gd, tools/metro_sound.gd; Iteration 228, L5, L9)
			map = load("res://tools/lines.gd").made_map(map)
		elif arg == "--lines":                 # the metro's check: the ways tool's map and a line (tools/lines.gd; Iteration 228, Part 7)
			map = load("res://tools/lines.gd").made_map(map)
		elif arg == "--tunnel-look":           # the tunnel's look (the PC's P3): the lines tool's map (tools/tunnel_look.gd)
			map = load("res://tools/lines.gd").made_map(map)
	if Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--town=")):
		if not Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--map=")):
			map_id = MAP_ID
			map = Mods.maps.get(map_id, {})
		map = load("res://tools/town_traffic.gd").made_map(map)    # a town's streets with its blocks lent (tools/town_traffic.gd; item 102)
	if Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--tighten-make=")):
		map = load("res://tools/tighten.gd").made_map(map)    # the tightening tool's made faults (tools/tighten.gd)
	if "--gorge-bar" in OS.get_cmdline_user_args() or "--gorge-short-foot" in OS.get_cmdline_user_args():
		map = load("res://tools/oxgate_gorge.gd").made_map(map)      # tools/oxgate_gorge.gd's made faults: a narrow bar across the gorge's mouth, the boat ramp's foot as it was
	if Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--bigriver-break=")):
		map = load("res://tools/oxgate_bigriver.gd").made_map(map)   # tools/oxgate_bigriver.gd's made faults: a bar across the big river, a ridge beside it
	if Array(OS.get_cmdline_user_args()).has("--oxwater-break=reef"):
		map = load("res://tools/oxgate_water.gd").made_map(map)   # tools/oxgate_water.gd's made fault: a bar of land across the channel
	if Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--oxarm-break=")):
		map = load("res://tools/oxgate_arm.gd").made_map(map)     # tools/oxgate_arm.gd's made faults: a bar of land across the mouth, a bank too steep
	if Array(OS.get_cmdline_user_args()).has("--land"):
		map = load("res://tools/land.gd").made_map(map)       # the land tool lends region.json's "country" its rules until they are there (tools/land.gd)

	print("MAP %s" % map_id)
	world = _child("World")
	players = _child("Players")
	entities = _child("Entities")
	welds = _child("Welds")
	player_spawner = _spawner("PlayerSpawner", "../Players", _spawn_player)
	entity_spawner = _spawner("EntitySpawner", "../Entities", _spawn_entity)

	_build_environment()
	load("res://core/figure.gd").warm()      # the painted people are read before anybody meets one
	city = City.new()
	city.name = "City"
	add_child(city)
	city.setup(self, map)
	haze.city = city
	haze.use_map(map)
	_build_ui()
	combat = Combat.new()
	combat.name = "Combat"
	add_child(combat)
	combat.setup(self)
	windows = Windows.new()
	windows.name = "Windows"
	add_child(windows)
	windows.setup(self)
	bullet_marks = BulletMarks.new()
	add_child(bullet_marks)
	bullet_marks.setup(self)
	blood = Blood.new()
	add_child(blood)
	blood.setup(self)
	radio = Radio.new()
	radio.name = "Radio"
	add_child(radio)
	trains = load("res://core/trains.gd").new()      # trains on the map's lines, by the clock (core/trains.gd; the metro's L5)
	add_child(trains)
	trains.setup(self)
	freight = load("res://core/freight.gd").new()     # freight trains on open ground, by the trains' clock (core/freight.gd; item 790)
	add_child(freight)
	freight.setup(self)
	barks = load("res://core/barks.gd").new()        # barks over the head (core/barks.gd; docs/people.md Job 7): the same node on every machine
	barks.name = "Barks"
	add_child(barks)
	barks.setup(self)
	flybys = load("res://core/flybys.gd").new()      # planes overhead (core/flybys.gd, core/pilot.gd; item 300)
	flybys.name = "Flybys"
	add_child(flybys)
	flybys.setup(self)
	staff_line = load("res://core/staff_line.gd").new()      # a line for its company's staff only: who rides, the pass, the security line (core/staff_line.gd; item 355)
	add_child(staff_line)
	staff_line.setup(self)
	purse_loss = load("res://core/purse_loss.gd").new()      # the purse lost on a death or an arrest, the bank's account kept (core/purse_loss.gd; item 497)
	purse_loss.name = "PurseLoss"
	add_child(purse_loss)
	purse_loss.setup(self)
	bank_branches = load("res://core/bank_branches.gd").new()      # any building a bank branch: its counter, the account shared (core/bank_branches.gd; item 794)
	bank_branches.name = "BankBranches"
	add_child(bank_branches)
	bank_branches.setup(self)
	ads = load("res://core/ads.gd").new()      # billboards and posters, picked by the clock and the place (core/ads.gd; item 330)
	ads.name = "Ads"
	add_child(ads)
	ads.setup(self)
	metro_sound = load("res://core/metro_sound.gd").new()      # sound under the land: the Tunnel bus, the trains' sounds (core/metro_sound.gd; the metro's L9)
	add_child(metro_sound)
	metro_sound.setup(self)
	metro_voice = load("res://core/metro_voice.gd").new()      # the platforms' voice: announcements as words, arrival and door chimes (core/metro_voice.gd; pool P56)
	add_child(metro_voice)
	metro_voice.setup(self)
	place_sound = load("res://core/place_sound.gd").new()      # the sound of each place: the mill, the quarry, a platform... (core/place_sound.gd; pool P50)
	add_child(place_sound)
	place_sound.setup(self)
	# This machine's own settings (core/options.gd). A run with any switch but who to play
	# with is a test or a tool: it starts from the shipped levels and leaves the file alone.
	# (OC_USER_FILES=1: a headless run uses the file as a window does; tools/files.py, under a HOME of its own)
	Options.start((DisplayServer.get_name() != "headless" or OS.get_environment("OC_USER_FILES") == "1") and plays_only())
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--radio-volume="):
			Options.set_value("radio", float(arg.get_slice("=", 1)), false)
	radio.setup(self)
	far_crowd = FarCrowd.new()
	far_crowd.name = "FarCrowd"
	add_child(far_crowd)
	far_crowd.setup(self)
	car_sound = CarSound.new()
	car_sound.name = "CarSound"
	add_child(car_sound)
	car_sound.volume_db = _car_volume_db
	car_sound.setup(self)
	map_view = MapView.new()
	add_child(map_view)
	map_view.setup(self)
	lore = Lore.new()
	lore.setup(self)
	add_child(lore)
	hurt_view = HurtView.new()
	hurt_view.setup(self)
	stamina_view = StaminaView.new()       # (before the water: its bar stands next to the health)
	stamina_view.setup(self)
	hands_view = HandsView.new()
	hands_view.setup(self)
	water_view = WaterView.new()
	water_view.setup(self)
	person_card = PersonCard.new()
	person_card.setup(self)
	flight_view = FlightView.new()
	flight_view.setup(self)
	drive_hud = DriveHud.new()
	drive_hud.setup(self)
	play_info = load("res://core/play_info.gd").new()     # F3: frames and where you are; the play log, F8 marks it (core/play_info.gd; item 168)
	play_info.name = "PlayInfo"
	add_child(play_info)
	play_info.setup(self)
	debug_menu = load("res://core/debug_menu.gd").new()   # F7, behind the cheat base:debug_menu: the testers' overlays (core/debug_menu.gd, core/debug/; item 293)
	debug_menu.setup(self)
	trainer = GameMenu.new()          # Q, R, F7: the one menu (core/trainer.gd; item 357), unless Classic menus is on
	trainer.name = "OneMenu"
	add_child(trainer)
	trainer.setup(self)
	hud_focus = HudFocus.new()
	hud_focus.setup(self)
	photo = PhotoMode.new()
	photo.setup(self)
	_build_rules_panel()
	options_panel = Options.new()
	MenuTheme.apply(options_panel)          # (dressed like a late-nineties desktop: core/menu_theme.gd, mods/base/ui/)
	options_panel.closed = func():
		options_panel.hide()
		if not in_game:                      # (opened from the title screen: the mouse stays free there)
			var back := start_menu.find_child("OptionsButton", true, false) as Control
			if back != null:
				back.grab_focus()
			return
		_set_ui_open(false)
	options_panel.leave = func(): leave_to_title()
	options_panel.show_help = func():        # the list of every control, for someone with no F1 under their thumb
		options_panel.hide()
		_set_ui_open(false)
		help.show()
	options_panel.show_rules = func():       # the rules of the game, for a pad (which has no R)
		options_panel.hide()
		rules_panel.show()
		_set_ui_open(true)
		_focus_first(rules_panel)
	options_panel.show_howto = func():       # the how-to-play card again (core/howto.gd)
		options_panel.hide()
		_set_ui_open(false)
		howto.show_card("menu")
	watchdog = Watchdog.new()                # the last 200 lines in memory, written with the mouse let go when a frame takes over 10 s (item 190)
	watchdog.name = "Watchdog"
	add_child(watchdog)
	watchdog.setup(self)
	harm_recorder = HarmRecorder.new()       # god mode's hits still counted, off a shadow health (core/harm_recorder.gd, item 621)
	harm_recorder.name = "HarmRecorder"
	add_child(harm_recorder)
	harm_recorder.setup(self)
	lag_recorder = LagRecorder.new()         # every hitch over 60 ms and every second under 30 fps written to user://logs/lag_<date>.csv, with what was happening (item 245)
	lag_recorder.name = "LagRecorder"
	add_child(lag_recorder)
	lag_recorder.setup(self)
	bug_report = BugReport.new()             # Report a bug (Esc): a guest's goes to the host, never anywhere else
	bug_report.name = "BugReport"            # (the same path on every machine: its RPCs find each other by it)
	add_child(bug_report)
	bug_report.setup(self)
	bug_report.closed = func(): _set_ui_open(false)
	world_save = WorldSave.new()             # the world file (the host's) and this machine's mark (player homes H1)
	world_save.name = "WorldSave"            # (the same path on every machine, for its RPCs)
	add_child(world_save)
	world_save.setup(self)
	world_save.saving.connect(_keep_world)   # (the hour, the trains and the broken shop locks kept with it: pool P32)
	homes = Home.new()                       # player homes (H3): the map's homes stood, taken and kept (core/home.gd)
	homes.name = "Homes"                     # (the same path on every machine, for its RPCs)
	add_child(homes)
	homes.setup(self)
	world_save.joined.connect(_spawn_identified)
	hours_keeper = HoursKeeper.new()         # the people's day T5: shops and the pub, open and shut (core/hours_keeper.gd)
	hours_keeper.name = "HoursKeeper"
	add_child(hours_keeper)
	hours_keeper.setup(self)
	wardrobe = Wardrobe.new()                # player homes (H5): the look chosen, kept, sent on joining, checked by the host (core/wardrobe.gd)
	wardrobe.name = "Wardrobe"               # (the same path on every machine, for its RPCs)
	add_child(wardrobe)
	wardrobe.setup(self)
	home_bed = HomeBed.new()                 # player homes (H6): the bed, the hour moved only when everyone is in one (core/home_bed.gd)
	home_bed.name = "HomeBed"                # (the same path on every machine, for its RPCs)
	add_child(home_bed)
	home_bed.setup(self)
	Knock.add_props()                        # a hidden loose prop for each street thing a car can knock down (core/knock.gd)
	city.knock = Knock.new()
	city.knock.name = "Knock"
	add_child(city.knock)
	city.knock.setup(self, city)
	seats = Seats.new()                      # sitting (objects job 2): the shared table of who sits where (core/seats.gd)
	seats.name = "Seats"                     # (the same path on every machine, for its RPCs)
	add_child(seats)
	seats.setup(self)
	offers = Offers.new()                    # one offer at a time (objects job 5): the use key's one choice and its one prompt (core/offers.gd)
	offers.name = "Offers"
	add_child(offers)
	offers.setup(self)
	home_chest = HomeChest.new()             # player homes (H8): the chest, a list in the owner's record (core/home_chest.gd)
	home_chest.name = "HomeChest"            # (the same path on every machine, for its RPCs)
	add_child(home_chest)
	home_chest.setup(self)
	sluice = SluiceNode.new()                # the mill's sluice lever (item 107): the use key stops and starts the wheel (core/sluice.gd)
	sluice.name = "Sluice"                   # (the same path on every machine, for its RPCs)
	add_child(sluice)
	sluice.setup(self)
	home_berth = HomeBerth.new()             # player homes (H7): the berth, a kind of vehicle kept in the owner's record (core/home_berth.gd)
	home_berth.name = "HomeBerth"            # (the same path on every machine, for its RPCs)
	add_child(home_berth)
	home_berth.setup(self)
	home_hull = HomeHull.new()               # player homes (H10): a home on a hull, kept at its berth (core/home_hull.gd)
	home_hull.name = "HomeHull"              # (the same path on every machine, for its RPCs)
	add_child(home_hull)
	home_hull.setup(self)
	options_panel.copy_log = func() -> String:
		var t: String = watchdog.copy_text()
		toast("The game's last %d lines are copied: paste them into your message to us (no folders or names in them)" % Watchdog.KEEP)
		return t
	options_panel.copy_lag = func() -> String:
		var t: String = lag_recorder.copy_text()
		toast("The worst lag moments are copied: paste them into your message to us (no folders or names in them)")
		return t
	options_panel.copy_harm = func() -> String:
		var t: String = harm_recorder.copy_text()
		toast("The harm report is copied: how fast you would have died at each wanted level, in god mode")
		return t
	options_panel.report_bug = func():
		options_panel.hide()
		bug_report.open()
	var options_layer := CanvasLayer.new()
	options_layer.layer = 5
	add_child(options_layer)
	var options_middle := Control.new()       # (the panel is kept whole in the middle of it: core/ui.gd keep_fitted)
	options_middle.set_anchors_preset(Control.PRESET_FULL_RECT)
	options_middle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	options_layer.add_child(options_middle)
	options_middle.add_child(options_panel)
	Ui.keep_fitted(options_panel)
	Rules.changed.connect(_apply_rule)
	Modes.announced.connect(toast)
	Mods.checked.connect(_on_mod_check)
	Mods.refusal.connect(func(_e): _show_refused())
	_show_refused()
	Modes.mode_changed.connect(func(_id): _refresh_mode())
	Modes.state_changed.connect(func(_k, _v): _refresh_mode())
	for rule_id in Rules.values:
		_apply_rule(rule_id, Rules.values[rule_id])
	# A test or a tool has nobody to click: its dead come back by themselves, as before the
	# click (Iteration 151). The host's own check turns the click on for its part; --rule= wins.
	if not plays_only():
		Rules.set_value("base:respawn_on_click", false)
		# The day moves on by default (60 real minutes from 16:30, Iterations 217 and 222, Windows 721); a test or a
		# tool stands the clock at 13:00, the hour every check was written at, so that nothing
		# it measures depends on how long it took. --time=HOUR, or --rule=, sets another.
		Rules.set_value("base:day_length", 0.0)
		Rules.set_value("base:time_of_day", 13.0)
		# ...and under a clear sky (Iteration 287, W6): the weather off is today's game exactly, so every
		# check sees what it saw. --weather=NAME stands a state, --rule= turns it on.
		Rules.set_value(Weather.RULE, false)
		Rules.set_value(Weather.HOLD, 0)

	multiplayer.peer_connected.connect(_on_peer_connected)
	# Deferred, to after the whole network poll (Iteration 258): two guests that leave in one poll are
	# both cut off inside ENet before the first one's signal comes, so what is said of the first (the
	# rpcs to everyone it sets off) went to the second's dead link: "Unable to send packet on channel 0".
	multiplayer.peer_disconnected.connect(_on_peer_disconnected, CONNECT_DEFERRED)
	multiplayer.connected_to_server.connect(_on_joined)
	multiplayer.connection_failed.connect(func(): _fail("Could not connect."))
	multiplayer.server_disconnected.connect(_host_gone)

	# Command-line switches, used for testing: --host, --join=ADDRESS, --autotest, --dump=SECONDS
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--mode="):
			start_mode = arg.get_slice("=", 1)
		elif arg == "--skatenet" or arg == "--comeback" or arg == "--districtlook" or arg == "--dress" or arg == "--bugreport" or arg == "--world" or arg == "--home" or arg == "--homelife" or arg == "--deathhang" or arg == "--watchdog" or arg == "--lagrec" or arg == "--lagrecaboard" or arg == "--homesmap" or arg.begins_with("--trylist") or arg == "--homedoor" or arg == "--shophours" or arg == "--wardrobe" or arg == "--fitting" or arg == "--bedchest" or arg == "--stairbed" or arg == "--berth" or arg == "--sluice" or arg == "--milldrive" or arg == "--quarrydrive" or arg == "--troll" or arg == "--houseboat" or arg == "--houseboatprop" or arg == "--bikeboat" or arg == "--freight" or arg == "--mod" or arg == "--words" or arg.begins_with("--drivehud") or arg.begins_with("--hudbars") or arg.begins_with("--weathers") or arg.begins_with("--hudfocus") or arg.begins_with("--weaponsfit") or arg.begins_with("--photo"):
			Net.no_capture = true      # (as for the tools in the line below)
		elif arg.begins_with("--popin") or arg == "--talk" or arg == "--longdrive" or arg == "--tour" or arg == "--stepover" or arg.begins_with("--clothes") or arg == "--mapshots" or arg == "--closeten" or arg == "--squarejoins" or arg == "--roam":
			Net.no_capture = true      # (as for the tools in the line below)
		elif arg == "--modweapon" or arg == "--modpeople" or arg == "--wounds" or arg == "--gorebar" or arg == "--goreplaces" or arg == "--goreswitch" or arg == "--oldparts" or arg == "--limbmatch" or arg == "--card" or arg == "--medical" or arg == "--kept" or arg == "--nightjoin" or arg == "--dusk" or arg == "--nightlook" or arg == "--carnight" or arg == "--nightshots" or arg == "--blood" or arg == "--regen" or arg == "--walkto" or arg == "--walkto-break" or arg == "--sights" or arg == "--howto" or arg == "--fit" or arg == "--lore" or arg == "--boarding" or arg == "--boat" or arg == "--boatdam" or arg == "--boathead" or arg == "--waterbar" or arg == "--dry" or arg == "--woundlook" or arg == "--fxlook" or arg == "--mill" or arg == "--millplace" or arg == "--villageground" or arg == "--motel" or arg == "--cardealer" or arg == "--mall" or arg == "--megacorp" or arg == "--bankwalk" or arg == "--arterial" or arg == "--stanehollowpub" or arg == "--stanehollowworks" or arg == "--stanehollowshops" or arg == "--quarrygate" or arg == "--quarrycrusher" or arg == "--quarryyard" or arg == "--quarrybench" or arg == "--quarrycrane" or arg == "--quarryslip" or arg == "--quarryleap" or arg == "--oldpit" or arg == "--stonerow" or arg == "--oxgate" or arg == "--omnimart" or arg == "--stonefarm" or arg == "--stanehollowdusk":
			Net.no_capture = true      # (as for the tools in the line below)
		elif arg in ["--west-cut", "--west-cut-check", "--north-check"]:
			Net.no_capture = true
		elif arg == "--oxwater" or arg == "--oxwaterguest" or arg == "--townguest" or arg == "--oxtownguest" or arg == "--oxarm" or arg == "--oxarmguest" or arg == "--gorgeguest":
			Net.no_capture = true
		elif arg == "--bigriver" or arg == "--opening":
			Net.no_capture = true
		elif arg == "--farwater" or arg.begins_with("--firstrain") or arg.begins_with("--fistcharge") or arg.begins_with("--shopglass"):
			Net.no_capture = true
		elif arg == "--shots" or arg == "--gorge" or arg == "--blockscene" or arg == "--playtest" or arg == "--clip" or arg == "--people" or arg.begins_with("--folk") or arg == "--weapons" or arg == "--drivers" or arg == "--stage" or arg == "--watch" or arg == "--lagtest" or arg == "--takecar" or arg == "--lyingroad" or arg == "--parkedtheft" or arg == "--onfoot" or arg == "--skate" or arg == "--arrive" or arg == "--uplands" or arg.begins_with("--navcheck") or arg == "--swim" or arg == "--harm" or arg == "--footing" or arg == "--fight" or arg == "--hands" or arg == "--carsound" or arg == "--brakes" or arg == "--handbrake" or arg.begins_with("--stopping") or arg == "--roll" or arg == "--padfeel" or arg == "--camwall" or arg == "--steerfeel" or arg == "--flight" or arg.begins_with("--airbar") or arg.begins_with("--preview") or (arg.begins_with("--radio") and not arg.begins_with("--radio-volume")) or arg == "--gore" or arg == "--cars" or arg == "--street" or arg == "--crowd" or arg == "--census" or arg == "--megacorpjobs" or arg == "--shopfronts" or arg == "--traffic" or arg == "--wreck" or arg.begins_with("--districts") or arg == "--slopes" or arg == "--limp" or arg == "--notes" or arg == "--hints" or arg == "--firsthints" or arg == "--options" or arg == "--ruleshelp" or arg == "--remap" or arg == "--cardamage" or arg == "--paintedcar" or arg == "--spike" or arg == "--windows" or arg == "--bulletmarks" or arg == "--fences" or arg.begins_with("--knock") or arg == "--monument" or arg.begins_with("--carfire") or arg == "--crash" or arg == "--heavy" or arg == "--dodge" or arg == "--shells" or arg == "--passengers" or arg == "--temper" or arg == "--crowdfight" or arg == "--bumps" or arg.begins_with("--bumps=") or arg == "--brawl" or arg == "--brawl=guest" or arg == "--friendhurt" or arg == "--friendhurt=guest" or arg == "--copspanic" or arg == "--barks" or arg == "--barks=guest" or arg == "--traits" or arg == "--traits=guest" or arg == "--together" or arg == "--together=guest" or arg == "--aimed" or arg.begins_with("--aimed=") or arg == "--mood" or arg.begins_with("--mood=") or arg.begins_with("--robots") or arg.begins_with("--bodyhealth") or arg == "--hurtcost" or arg.begins_with("--mapaudit") or arg == "--police" or arg.begins_with("--pursuit") or arg == "--wanted" or arg.begins_with("--policeahead") or arg == "--arrest" or arg == "--wakeplaces" or arg == "--seatport" or arg == "--edgetalk" or arg == "--harmladder" or arg == "--court" or arg == "--rungseven" or arg == "--purseloss" or arg == "--lockdown" or arg == "--busclear" or arg == "--perimeter" or arg.begins_with("--shove") or arg.begins_with("--travel") or arg == "--pad" or arg == "--padplay" or arg == "--spawnmenu" or arg == "--ui" or arg.begins_with("--title") or arg.begins_with("--standing") or arg == "--still" or arg.begins_with("--minimap"):
			Net.no_capture = true      # automated runs leave the real mouse alone
		elif arg.begins_with("--pistolaim") or arg.begins_with("--launcheraim"):
			Net.no_capture = true
		elif arg.begins_with("--car-volume="):        # how loud engines, tyres, horns and crashes are on this machine, in dB (default -3; -80 = silent)
			_car_volume_db = float(arg.get_slice("=", 1))
		elif arg.begins_with("--radio-volume="):      # how loud the car radio is on this machine, in dB (default -5; -80 = silent)
			_radio_volume_db = float(arg.get_slice("=", 1))
		elif arg == "--aboard" or arg == "--aboardleave" or arg == "--stillguest" or arg == "--trainthrough" or arg == "--metropolice" or arg == "--trainwalk" or arg == "--bus" or arg == "--trains" or arg == "--metro-sound" or arg == "--metro-voice" or arg == "--meets" or arg == "--metropeople" or arg == "--trainseats" or arg == "--trackclear" or arg.begins_with("--trainarrive") or arg == "--metroriders" or arg == "--staffline":              # (the aboard check, tools/aboard.gd: leave the real mouse alone)
			Net.no_capture = true
		elif arg == "--no-predict":          # a guest's own car the old way: moved only by the host (for comparing)
			Net.predict = false
		elif arg == "--throttle":            # the network library left free to throw frequent updates away, as it was before iteration 72 (for comparing)
			Net.every_update = false
		elif arg.begins_with("--lag="):      # testing: pretend the network takes this many milliseconds there and back
			Net.lag = float(arg.get_slice("=", 1)) / 1000.0
		elif arg.begins_with("--port="):     # host or join on this port, not the one in the menu (two test runs side by side on one machine)
			_port_arg = int(arg.get_slice("=", 1))
		elif arg.begins_with("--rule="):     # --rule=base:traffic=0 starts with a rule already changed
			Rules.set_value(arg.get_slice("=", 1), float(arg.get_slice("=", 2)))
		elif arg.begins_with("--world-drop="):     # (tools/world_keeps.py's made fault: a part of the world not written)
			keep_drop = arg.get_slice("=", 1)
		elif arg.begins_with("--slow-start="):     # testing: this copy takes this many ms longer to load (a slow machine's; tools/test.ps1 must not mind)
			OS.delay_msec(int(arg.get_slice("=", 1)))
		elif arg.begins_with("--seed="):     # --seed=N: a new world's weather seed (a test's; a kept world keeps its own)
			seed_arg = maxi(int(arg.get_slice("=", 1)), 0)
		elif arg.begins_with("--weather="):  # --weather=storm stands that state (rule "Weather: hold"), as --time= stands an hour
			var held_n := Weather.hold_number(arg.get_slice("=", 1))
			if held_n == 0:
				push_warning("--weather=: no state called '%s' in mods/base/weather/states.json" % arg.get_slice("=", 1))
			Rules.set_value(Weather.RULE, true)
			Rules.set_value(Weather.HOLD, held_n)
		elif arg.begins_with("--time="):     # --time=22.5 starts at that hour with the clock standing (a test's or a picture's hour); --rule=base:day_length=N after it sets it going
			Rules.set_value("base:day_length", 0.0)
			Rules.set_value("base:time_of_day", float(arg.get_slice("=", 1)))
	var solo_arg := "--solo" in OS.get_cmdline_user_args()      # single player: host with no network (--solo alone, or with --host)
	var hosted := false
	for arg in OS.get_cmdline_user_args():
		if arg == "--host" or arg == "--solo":
			if not Net.been_to_title and not hosted:        # (after "Leave to the title screen" the switch is spent)
				hosted = true
				if solo_arg:
					_host_solo()
				else:
					_host()
		elif arg.begins_with("--join="):
			if not Net.been_to_title:
				_join(arg.get_slice("=", 1))
		elif arg.begins_with("--mode="):
			start_mode = arg.get_slice("=", 1)
		elif arg == "--bot":
			run_bot = true
			_watch_stalls()
		elif arg == "--autotest":
			_autotest.call_deferred()
			_watch_stalls()
		elif arg == "--stalls":          # development tool: print a line whenever a frame takes over 60 ms (tools/stalls.gd)
			_watch_stalls()
		elif arg.begins_with("--dump="):
			_dump_later(float(arg.get_slice("=", 1)))
		elif arg.begins_with("--map-picture="):      # save the map (what M shows) as a picture, then quit: --map-picture=C:/somewhere/map.png
			var saved := map_view.image.save_png(arg.get_slice("=", 1))
			print("MAP picture: %s (%s), %d ms to paint" % [arg.get_slice("=", 1), "saved" if saved == OK else "could not be saved", map_view.stats["ms"]])
			get_tree().quit()
		elif arg == "--shots":           # development tool: save pictures of the city, then quit
			var tour: Node = load("res://tools/shots.gd").new()
			add_child(tour)
			tour.run(self)
		elif arg == "--nightshots":      # development tool: pictures of the town from dusk to dawn (.test/night/), then quit
			var night_tour: Node = load("res://tools/shots.gd").new()
			add_child(night_tour)
			night_tour.run(self, night_tour.NIGHT_VIEWS, "night")
		elif arg == "--weatherlook":     # check: the weather's looks, rain, wet road, umbrella, cover (tools/weather_look.gd; Windows 100), then quit
			Net.no_capture = true
			var weather_look_tool: Node = load("res://tools/weather_look.gd").new()
			weather_look_tool.name = "WeatherLookCheck"
			add_child(weather_look_tool)
			weather_look_tool.run(self)
		elif arg == "--wornstreets":     # check: the squares' streets and sidewalks are worn (tools/worn_streets.gd; a window draws them too), then quit
			Net.no_capture = true
			var worn_tool: Node = load("res://tools/worn_streets.gd").new()
			worn_tool.name = "WornStreetsCheck"
			add_child(worn_tool)
			worn_tool.run(self)
		elif arg.begins_with("--travel"):    # development tool: drive a long route across the island, then quit
			var trip: Node = load("res://tools/travel.gd").new()
			add_child(trip)
			trip.run(self, arg.get_slice("=", 1) if arg.contains("=") else "tour")
		elif arg == "--namefit":          # check: a first name that fits the body, over 2,000 people (tools/name_fit.gd; item 694), then quit
			var name_fit: Node = load("res://tools/name_fit.gd").new()
			add_child(name_fit)
			name_fit.run(self)
		elif arg == "--oxgatefolk":      # development tool: Oxgate's census, its people dressed, named and minded by its district's settlers (tools/oxgate_folk.gd; item 279), then quit
			var oxgate_folk: Node = load("res://tools/oxgate_folk.gd").new()
			add_child(oxgate_folk)
			oxgate_folk.run(self)
		elif arg == "--oxgatereactions":  # check: Oxgate's crossroads people notice a horn, a car close by and the player walking up, and remember (tools/oxgate_reactions.gd; item 780), then quit
			var oxgate_reactions: Node = load("res://tools/oxgate_reactions.gd").new()
			add_child(oxgate_reactions)
			oxgate_reactions.run(self)
		elif arg == "--townday":         # development tool: Stanehollow's day lived by its people, homes, work, the quarry, the evening, the streets (tools/town_day.gd; pool P35), then quit
			var town_day: Node = load("res://tools/town_day.gd").new()
			add_child(town_day)
			town_day.run(self)
		elif arg == "--trainer":         # check: the one menu, worked by keys alone (tools/trainer.gd; item 357), then quit
			var trainer_tool: Node = load("res://tools/trainer.gd").new()
			add_child(trainer_tool)
			trainer_tool.run(self)
		elif arg == "--debugmenu" or arg.begins_with("--debugmenu="):   # check: the testers' debug menu and each of its overlays turned on (tools/debug_menu.gd; item 293), then quit
			var debug_tool: Node = load("res://tools/debug_menu.gd").new()
			add_child(debug_tool)
			debug_tool.run(self)
		elif arg == "--shopfronts":    # check: item 284, a shop's sign follows who runs it, Megacorp's house style or a family's own (tools/shopfronts.gd), then quit
			var shopfronts_tool: Node = load("res://tools/shopfronts.gd").new()
			add_child(shopfronts_tool)
			shopfronts_tool.run(self)
		elif arg == "--megacorpjobs":    # development tool: Megacorp's brand as data and the people who work for it, on the map as it is and with more towers and stores (tools/megacorp_jobs.gd; item 272), then quit
			var megacorp_jobs: Node = load("res://tools/megacorp_jobs.gd").new()
			add_child(megacorp_jobs)
			megacorp_jobs.run(self)
		elif arg == "--census":          # development tool: count what the picture is made of, then quit
			var counter: Node = load("res://tools/census.gd").new()
			add_child(counter)
			counter.run(self)
		elif arg == "--hours" or arg.begins_with("--hours" + "="):   # development tool: the town's hours read right (tools/hours.gd; Iteration 266, T1, with --hours-steps its break; =people, T2, and =traffic, T3, host and a guest; =where, T4, with --hours-nodraw its break), then quit
			var hours_tool: Node = load("res://tools/hours.gd").new()
			hours_tool.name = "HoursTool"          # (the same path on both, for the guest's half)
			add_child(hours_tool)
			hours_tool.run(self)
		elif arg == "--weathers" or arg.begins_with("--weathers="):  # check, both halves (host and guest): the weather (tools/weathers.gd; Iteration 287's design); =day, WS1: the day's number and the seed
			var weathers_tool: Node = load("res://tools/weathers.gd").new()
			weathers_tool.name = "WeathersTool"    # (the same path on both, for the guest's report)
			add_child(weathers_tool)
			weathers_tool.run(self)
		elif arg == "--police":          # development tool: the police from a crime to the army (tools/police.gd), then quit
			var beat: Node = load("res://tools/police.gd").new()
			add_child(beat)
			beat.run(self)
		elif arg == "--wanted":      # check, both halves (host and a guest): the police one star to five in a place, the search, the fall, what a guest sees (tools/wanted.gd; P66; --wanted-at=stanehollow with --map=base:region; --wanted-break=lost its break), then quit
			var wanted_tool: Node = load("res://tools/wanted.gd").new()
			wanted_tool.name = "WantedTool"
			add_child(wanted_tool)
			wanted_tool.run(self)
		elif arg == "--pursuit":     # development tool: a pursuit at each level, losing them, sight and roadblocks (tools/pursuit.gd; P26; with --pursuit-old its break), then quit
			var pursuit_tool: Node = load("res://tools/pursuit.gd").new()
			pursuit_tool.name = "PursuitTool"       # (the same on a guest: the two halves talk)
			add_child(pursuit_tool)
			pursuit_tool.run(self)
		elif arg == "--policeahead" or arg == "--policeahead-old":     # development tool: no unit turns up in front of a fast player (tools/police_ahead.gd), then quit
			var ahead_tool: Node = load("res://tools/police_ahead.gd").new()
			add_child(ahead_tool)
			ahead_tool.run(self)
		elif arg == "--north-check":
			var north: Node = load("res://tools/north_arrivals.gd").new()
			north.name = "NorthTool"
			add_child(north)
			north.run(self)
		elif arg == "--west-cut-check" or (arg == "--west-cut" and solo_arg):
			var cut_tool: Node = load("res://tools/west_cut.gd").new()
			add_child(cut_tool)
			cut_tool.run(self, arg == "--west-cut")
		elif arg == "--perimeter":      # check, both halves (host and a guest): the perimeter's shut roads (tools/perimeter.gd; item 481), then quit
			var per_tool: Node = load("res://tools/perimeter.gd").new()
			per_tool.name = "PerimeterTool"
			add_child(per_tool)
			per_tool.run(self)
		elif arg == "--court":          # check, both halves (host and a guest): the charge sheet and the trial by machine on a bust (tools/court.gd; item 480), then quit
			var court_tool: Node = load("res://tools/court.gd").new()
			court_tool.name = "CourtTool"
			add_child(court_tool)
			court_tool.run(self)
		elif arg == "--branches":       # check, both halves (host and a guest): a second bank branch takes a deposit the first pays out, and is held up (tools/bank_branches.gd; item 794), then quit
			var branch_tool: Node = load("res://tools/bank_branches.gd").new()
			branch_tool.name = "BranchTool"
			add_child(branch_tool)
			branch_tool.run(self)
		elif arg == "--purseloss":      # check, both halves (host and a guest): the purse lost on a death and an arrest, the account kept (tools/purse_loss.gd; item 497), then quit
			var purse_tool: Node = load("res://tools/purse_loss.gd").new()
			purse_tool.name = "PurseLossTool"
			add_child(purse_tool)
			purse_tool.run(self)
		elif arg == "--rungseven":      # check, both halves (host and a guest): rung seven has no arrest and never cools (tools/rungseven.gd; item 484), then quit
			var seven_tool: Node = load("res://tools/rungseven.gd").new()
			seven_tool.name = "RungSevenTool"
			add_child(seven_tool)
			seven_tool.run(self)
		elif arg == "--busclear":       # check: rung seven's clear-out takes a bus with its riders, and sends no new bus into it (tools/busclear.gd; Windows 438), then quit
			var bc_tool: Node = load("res://tools/busclear.gd").new()
			bc_tool.name = "BusClearTool"
			add_child(bc_tool)
			bc_tool.run(self)
		elif arg == "--lockdown":       # check, both halves (host and a guest): rung seven's clear-out, then its android squad (tools/lockdown.gd; item 485), then quit
			var lock_tool: Node = load("res://tools/lockdown.gd").new()
			lock_tool.name = "LockdownTool"
			add_child(lock_tool)
			lock_tool.run(self)
		elif arg == "--harmladder":      # development tool: a god-mode player at each wanted level, the harm recorder's curve (tools/harm_ladder.gd, item 621), then quit
			var ladder_tool: Node = load("res://tools/harm_ladder.gd").new()
			add_child(ladder_tool)
			ladder_tool.run(self)
		elif arg == "--edgetalk":        # development tool: perimeter talk, likelier near the edge (tools/edge_talk.gd, item 624), then quit
			var edge_tool: Node = load("res://tools/edge_talk.gd").new()
			add_child(edge_tool)
			edge_tool.run(self)
		elif arg == "--wakeplaces":      # development tool: an arrest wakes the player outside the police station, a death outside the hospital (tools/wake_places.gd, item 607), then quit
			var waker: Node = load("res://tools/wake_places.gd").new()
			add_child(waker)
			waker.run(self)
		elif arg == "--seatport":        # development tool: a seat granted after a teleport leaves the player where they were put (tools/seat_port.gd, item 724), then quit
			var seater: Node = load("res://tools/seat_port.gd").new()
			add_child(seater)
			seater.run(self)
		elif arg == "--arrest":          # development tool: nobody is arrested through a tank's armour, or from a moving car (tools/arrest.gd), then quit
			var taker: Node = load("res://tools/arrest.gd").new()
			taker.name = "ArrestTool"       # (the same on a guest: the two halves talk)
			add_child(taker)
			taker.run(self)
		elif (arg == "--shove" or arg.begins_with("--shove=")) and get_node_or_null("ShoveTool") == null:     # (once only: "--shove --shove=trace" ran two copies at once, item 675) development tool: people on foot go round a parked car, they do not push it (tools/shove.gd), then quit
			var shover: Node = load("res://tools/shove.gd").new()
			shover.name = "ShoveTool"
			add_child(shover)
			shover.run(self)
		elif arg == "--title" or arg.begins_with("--title="):     # development tool: back to the title screen (tools/title.gd); it hangs on the root, so it outlives the scene being rebuilt
			if get_tree().root.get_node_or_null("TitleTool") == null:
				var title_tool: Node = load("res://tools/title.gd").new()
				title_tool.name = "TitleTool"
				get_tree().root.add_child.call_deferred(title_tool)
				title_tool.run.call_deferred(arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--ui":              # development tool: what is drawn over the game, and that it stays orderly (tools/ui.gd), then quit
			var ui_tool: Node = load("res://tools/ui.gd").new()
			add_child(ui_tool)
			ui_tool.run(self)
		elif arg == "--menulook" or arg.begins_with("--menulook="):     # development tool: the menus dressed as a late-nineties desktop, checked and pictured (tools/menu_look.gd), then quit
			var look_tool: Node = load("res://tools/menu_look.gd").new()
			add_child(look_tool)
			look_tool.run(self)
		elif arg == "--spawnmenu":       # development tool: the spawn menu worked from the number pad (tools/spawnmenu.gd), then quit
			var menu_tool: Node = load("res://tools/spawnmenu.gd").new()
			add_child(menu_tool)
			menu_tool.run(self)
		elif arg == "--padplay":         # check: a session on a made-up pad alone: the options, rebinding, the spawn menu, on foot, fighting, driving, flying, a boat, the map (tools/pad_play.gd), then quit
			var padplay_tool: Node = load("res://tools/pad_play.gd").new()
			add_child(padplay_tool)
			padplay_tool.run(self)
		elif arg == "--pad":             # development tool: playing with a pad, fed in as a real pad's input (tools/pad.gd), then quit
			var pad_tool: Node = load("res://tools/pad.gd").new()
			add_child(pad_tool)
			pad_tool.run(self)
		elif arg == "--card":            # development tool, both halves (host and a guest): who is that? the card in the town, by the real key and pad button (tools/card.gd), then quit
			var card_tool: Node = load("res://tools/card.gd").new()
			add_child(card_tool)
			card_tool.run(self)
		elif arg == "--talk":            # check, both halves (host and a guest): talking to people (tools/talk.gd; mods/base/scripts/talk.gd), then quit
			var talk_tool: Node = load("res://tools/talk.gd").new()
			add_child(talk_tool)
			talk_tool.run(self)
		elif arg == "--fit":             # check: every card fits whole on the screen at every window size (tools/fit.gd), then quit
			var fit_tool: Node = load("res://tools/fit.gd").new()
			add_child(fit_tool)
			fit_tool.run(self)
		elif arg == "--howto":           # development tool, both halves (host and a guest): the how-to-play card (tools/howto.gd), then quit
			var howto_tool: Node = load("res://tools/howto.gd").new()
			add_child(howto_tool)
			howto_tool.run(self)
		elif arg == "--lore":            # check, both halves (host and a guest): the lore read and the district's name card (tools/lore.gd; core/lore.gd), then quit
			var lore_tool: Node = load("res://tools/lore.gd").new()
			add_child(lore_tool)
			lore_tool.run(self)
		elif arg == "--manyguests":      # check, a host and four guests (tools/manyguests.py starts them): a minute of walking, driving and shooting (tools/manyguests.gd), then quit
			var many_tool: Node = load("res://tools/manyguests.gd").new()
			add_child(many_tool)
			many_tool.run(self)
		elif arg == "--handplay":        # check, a host and a guest (tools/handplay.py starts them): the guest plays with made-up keys and mouse: walks, fights, drives, a home, the pub, the metro (tools/handplay.gd), then quit
			var hand_tool: Node = load("res://tools/handplay.gd").new()
			add_child(hand_tool)
			hand_tool.run(self)
		elif arg == "--hands":           # check, both halves (host and a guest): combat and free hands, the click, forced combat, the guest's view (tools/hands.gd), then quit
			var hands_tool: Node = load("res://tools/hands.gd").new()
			hands_tool.name = "HandsTool"        # (the same path on both, for its calls between them)
			add_child(hands_tool)
			hands_tool.run(self)
		elif arg == "--firstminutes":    # check, both halves (host and a guest): a new player's first minutes, the click into the window, prompts with keys, health when it matters (tools/first_minutes.gd, item 193), then quit
			var first_tool: Node = load("res://tools/first_minutes.gd").new()
			first_tool.name = "FirstMinutesTool"        # (the same path on both, for its calls between them)
			add_child(first_tool)
			first_tool.run(self)
		elif arg == "--everything":      # check, a host and two guests (tools/everything.py starts them): five minutes through tonight's systems together (tools/everything.gd), then quit
			var all_tool: Node = load("res://tools/everything.gd").new()
			add_child(all_tool)
			all_tool.run(self)
		elif arg == "--soak":            # check, a host and two guests (tools/soak.py starts them): thirty minutes, sampled every minute: does anything grow? (tools/soak.gd), then quit
			var soak_tool: Node = load("res://tools/soak.gd").new()
			add_child(soak_tool)
			soak_tool.run(self)
		elif arg == "--metro-load":      # check, a host and two guests (tools/metro_load.py starts them): the metro under load, thirty minutes (tools/metro_load.gd), then quit
			var mload_tool: Node = load("res://tools/metro_load.gd").new()
			add_child(mload_tool)
			mload_tool.run(self)
		elif arg == "--boarding":        # development tool, both halves (host and a guest): getting into a vehicle at its door, the airliner's above all (tools/boarding.gd), then quit
			var boarding_tool: Node = load("res://tools/boarding.gd").new()
			add_child(boarding_tool)
			boarding_tool.run(self)
		elif arg == "--hints":           # development tool: the control hints (tools/hints.gd), then quit
			var hints_tool: Node = load("res://tools/hints.gd").new()
			add_child(hints_tool)
			hints_tool.run(self)
		elif arg == "--firsthints":      # check: a first play's hints, health always seen, a carried bed put down in a doorway (tools/first_hints.gd; item 231), then quit
			add_child(load("res://tools/first_hints.gd").new())
		elif arg == "--kinds":           # check: the kind table and the rule, what each thing is (tools/kinds.gd; core/kinds.gd; item 185), then quit
			add_child(load("res://tools/kinds.gd").new())
		elif arg == "--words":           # development tool: the game's words and options as a new player meets them, on the title screen (tools/words.gd), then quit
			var words_tool: Node = load("res://tools/words.gd").new()
			add_child(words_tool)
			words_tool.run.call_deferred(self)
		elif arg.begins_with("--textsize"):    # check: every text's height on screen at each window size and text size, and the window kept (tools/text_size.gd; item 216), then quit
			var text_tool: Node = load("res://tools/text_size.gd").new()
			add_child(text_tool)
			text_tool.run.call_deferred(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--ruleshelp":       # development tool: the rules menu's help box keeps its size (tools/rules_help.gd), then quit
			var rules_help_tool: Node = load("res://tools/rules_help.gd").new()
			add_child(rules_help_tool)
			rules_help_tool.run(self)
		elif arg == "--options":         # development tool: the options menu and its levels (tools/options.gd), then quit
			var options_tool: Node = load("res://tools/options.gd").new()
			add_child(options_tool)
			options_tool.run(self)
		elif arg == "--remap":           # development tool: rebinding a control, keeping it, and a broken file of them (tools/remap.gd), then quit
			var remap_tool: Node = load("res://tools/remap.gd").new()
			add_child(remap_tool)
			remap_tool.run(self)
		elif arg.begins_with("--mapaudit"):      # development tool: looks over every cell of the map for mistakes in its details (tools/map_audit.gd), then quits
			var audit: Node = load("res://tools/map_audit.gd").new()
			add_child(audit)
			audit.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--sights":          # test, both halves (host and a guest): aiming down the sights (tools/sights.gd), then quit
			var sights_tool: Node = load("res://tools/sights.gd").new()
			sights_tool.name = "Sights"      # (the same path on both machines: the tool's calls between them go by it)
			add_child(sights_tool)
			sights_tool.run(self)
		elif arg == "--modweapon":       # check, both halves (host and a guest): the example weapon mod loads and both fire it (tools/mod_weapon.gd), then quit
			var modweapon_tool: Node = load("res://tools/mod_weapon.gd").new()
			modweapon_tool.name = "ModWeapon"      # (the same path on both, for the calls between them)
			add_child(modweapon_tool)
			modweapon_tool.run(self)
		elif arg == "--modpeople":       # check, both halves (host and a guest): the example people mod's walkers in the street and in a fight (tools/mod_people.gd), then quit
			var modpeople_tool: Node = load("res://tools/mod_people.gd").new()
			modpeople_tool.name = "ModPeople"      # (the same path on both, for the calls between them)
			add_child(modpeople_tool)
			modpeople_tool.run(self)
		elif arg == "--walkto" or arg == "--walkto-break":   # check, both halves (host and a guest): a pick on the map is a waypoint to walk to, never a teleport (item 232; tools/walkto.gd), then quit
			var walkto_tool: Node = load("res://tools/walkto.gd").new()
			walkto_tool.name = "WalkToTool"        # (the same path on both, for the guest's report)
			add_child(walkto_tool)
			walkto_tool.run(self)
		elif arg == "--regen":           # development tool, both halves (host and a guest): health comes back, and there is no health bar (tools/regen.gd), then quit
			var regen_tool: Node = load("res://tools/regen.gd").new()
			regen_tool.name = "RegenTool"          # (the same path on both, for its report from the guest)
			add_child(regen_tool)
			regen_tool.run(self)
		elif arg == "--nightjoin":       # development tool, both halves (host and a guest): a guest joining at night sees the host's night (tools/night_join.gd), then quit
			var night_tool: Node = load("res://tools/night_join.gd").new()
			night_tool.name = "NightJoin"
			add_child(night_tool)
			night_tool.run(self)
		elif arg == "--dusk":            # development tool: the day's light follows its data, dusk and dawn and the lamps (tools/dusk.gd), then quit
			var dusk_tool: Node = load("res://tools/dusk.gd").new()
			add_child(dusk_tool)
			dusk_tool.run(self)
		elif arg == "--carnight":        # check: cars at night and in rain, brake lights, headlight cones, wet paint (tools/car_night.gd; Windows 124), then quit
			var car_night_tool: Node = load("res://tools/car_night.gd").new()
			car_night_tool.name = "CarNightCheck"
			add_child(car_night_tool)
			car_night_tool.run(self)
		elif arg == "--nightlook":       # check: the look of the night, the sky's colours by the hour (tools/night_look.gd), then quit
			var night_look_tool: Node = load("res://tools/night_look.gd").new()
			night_look_tool.name = "NightLookCheck"
			add_child(night_look_tool)
			night_look_tool.run(self)
		elif arg == "--fogstorm":        # check: P81, the three things the fog and storm pass mended: headlight cones fading away from the lamp, rain at night lit by the lamps, thick fog from the eye (tools/fog_storm.gd), then quit
			var fog_storm_tool: Node = load("res://tools/fog_storm.gd").new()
			fog_storm_tool.name = "FogStormCheck"
			add_child(fog_storm_tool)
			fog_storm_tool.run(self)
		elif arg == "--looklessons":     # check: item 296, the look against the remasters' mistakes: the sun smooth, each weather its own grade, skin matte and steady (tools/look_lessons.gd), then quit
			var look_lessons_tool: Node = load("res://tools/look_lessons.gd").new()
			look_lessons_tool.name = "LookLessonsCheck"
			add_child(look_lessons_tool)
			look_lessons_tool.run(self)
		elif arg == "--ridelook":        # pictures: P84, inside the metro, the train and the bus, day and night (tools/ride_look.gd; with --map=base:region and a window), then quit
			var ride_look_tool: Node = load("res://tools/ride_look.gd").new()
			ride_look_tool.name = "RideLook"
			add_child(ride_look_tool)
			ride_look_tool.run(self)
		elif arg == "--ridecheck":       # check: P84, inside a train's car: its lamps lit, on the under-land layer in the tunnel, dark glass (tools/ride_check.gd; with --map=base:region), then quit
			var ride_check_tool: Node = load("res://tools/ride_check.gd").new()
			ride_check_tool.name = "RideCheck"
			add_child(ride_check_tool)
			ride_check_tool.run(self)
		elif arg == "--greencost":       # check: item 270, lights switched on and the physics step at the Green, on the bus route and from the air (tools/green_cost.gd), then quit
			var green_cost_tool: Node = load("res://tools/green_cost.gd").new()
			green_cost_tool.name = "GreenCostCheck"
			add_child(green_cost_tool)
			green_cost_tool.run(self)
		elif arg == "--oxgatecost":       # measurement: item 280, frame time and draw calls at Oxgate's centre, in a window (tools/oxgate_cost.gd), then quit
			var oxgate_cost_tool: Node = load("res://tools/oxgate_cost.gd").new()
			oxgate_cost_tool.name = "OxgateCost"
			add_child(oxgate_cost_tool)
			oxgate_cost_tool.run(self)
		elif arg == "--oxgatesight":      # check: item 779, Oxgate's filmed trip: sightlines to the strip's signs and the light on two frontages (tools/oxgate_sightlines.gd), then quit
			var oxgate_sight_tool: Node = load("res://tools/oxgate_sightlines.gd").new()
			oxgate_sight_tool.name = "OxgateSight"
			add_child(oxgate_sight_tool)
			oxgate_sight_tool.run(self)
		elif arg == "--farlights":      # check: item 241, the far city's windows and street lamps lit at night (tools/far_lights.gd; --far-pictures in a window adds pictures and frame times), then quit
			var far_lights_tool: Node = load("res://tools/far_lights.gd").new()
			far_lights_tool.name = "FarLightsCheck"
			add_child(far_lights_tool)
			far_lights_tool.run(self)
		elif arg == "--nightten":        # check: P72, the three places the night pass mended: the metro hall lit, a home's lamps by the clock, the quarry yard's lamps (tools/night_ten.gd; with --map=base:region), then quit
			var night_ten_tool: Node = load("res://tools/night_ten.gd").new()
			night_ten_tool.name = "NightTenCheck"
			add_child(night_ten_tool)
			night_ten_tool.run(self)
		elif arg == "--squarejoins":     # check: P94, where the squares meet: steps, gaps, colour jumps and ended kerbs at every edge two named squares share (tools/square_joins.gd; with a window, pictures in .test/square_joins/), then quit
			var square_joins_tool: Node = load("res://tools/square_joins.gd").new()
			add_child(square_joins_tool)
			square_joins_tool.run(self)
		elif arg == "--closeten":        # check: P90, ten walkers at two metres: the person model's faces, hands and seams (tools/close_ten.gd; with a window and --map=base:region, pictures in .test/close_ten/), then quit
			var close_ten_tool: Node = load("res://tools/close_ten.gd").new()
			add_child(close_ten_tool)
			close_ten_tool.run(self)
		elif arg == "--rainlook":        # check: P79, the three things the rain pass mended: the city's walls and roofs wet, the sheds' metal wet, water in the gutters (tools/rain_look.gd; with --map=base:region --weather=rain), then quit
			var rain_look_tool: Node = load("res://tools/rain_look.gd").new()
			rain_look_tool.name = "RainLookCheck"
			add_child(rain_look_tool)
			rain_look_tool.run(self)
		elif arg == "--palettelook":     # check: sunrise, noon and sunset, the dusk's ambient and the fog's glow by day (tools/palette_look.gd, Windows 125), then quit
			var palette_tool: Node = load("res://tools/palette_look.gd").new()
			palette_tool.name = "PaletteLookCheck"
			add_child(palette_tool)
			palette_tool.run(self)
		elif arg == "--skylook":         # check: the PC's weather looks, the sky under cloud, the fog's look, the bolt (tools/sky_look.gd), then quit
			var sky_look_tool: Node = load("res://tools/sky_look.gd").new()
			sky_look_tool.name = "SkyLookCheck"
			add_child(sky_look_tool)
			sky_look_tool.run(self)
		elif arg == "--blood":           # development tool, both halves (host and a guest): blood on the ground and a round through a car door (tools/blood.gd), then quit
			var blood_tool: Node = load("res://tools/blood.gd").new()
			add_child(blood_tool)
			blood_tool.run(self)
		elif arg == "--woundlook":       # development tool: how holes, opened parts and chunks look (tools/wound_look.gd), then quit
			var look_tool: Node = load("res://tools/wound_look.gd").new()
			add_child(look_tool)
			look_tool.run(self)
		elif arg == "--fxlook":          # development tool: fire, smoke, sparks, blood, spray and dust close and far (tools/fx_look.gd; pool P85), then quit
			var fx_tool: Node = load("res://tools/fx_look.gd").new()
			add_child(fx_tool)
			fx_tool.run(self)
		elif arg.begins_with("--blaze") and not arg.begins_with("--blaze-"):     # check: fire and explosions with a crowd, ten minutes, a host and a guest (tools/blaze.gd; =guest on the guest; pool P53), then quit
			Net.no_capture = true
			var blaze_tool: Node = load("res://tools/blaze.gd").new()
			add_child(blaze_tool)
			blaze_tool.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--gorebar":         # check: gore, limbs and ragdolls against the bar, and ten minutes of it (tools/gorebar.gd), then quit
			var gore_tool: Node = load("res://tools/gorebar.gd").new()
			add_child(gore_tool)
			gore_tool.run(self)
		elif arg == "--medical":         # check, both halves (host and a guest): a person's medical history, kept in the cast and shown on their card (tools/medical.gd; item 434), then quit
			var medical_tool: Node = load("res://tools/medical.gd").new()
			medical_tool.name = "MedicalTool"      # (the same path on both, for the guest's report)
			add_child(medical_tool)
			medical_tool.run(self)
		elif arg == "--goreswitch":      # check, both halves (host and a guest): the rule base:gore off keeps every way of harm clean, for both (tools/goreswitch.gd; item 184), then quit
			var switch_tool: Node = load("res://tools/goreswitch.gd").new()
			switch_tool.name = "GoreSwitch"        # (the same path on both, for the guest's report)
			add_child(switch_tool)
			switch_tool.run(self)
		elif arg == "--goreplaces":      # check, both halves (host and a guest): gore and ragdolls running, on stairs, in water, in a car, and the guest's view (tools/goreplaces.gd), then quit
			var places_tool: Node = load("res://tools/goreplaces.gd").new()
			places_tool.name = "GorePlaces"        # (the same path on both, for the guest's report)
			add_child(places_tool)
			places_tool.run(self)
		elif arg == "--oldparts":        # check, both halves (host and a guest): nothing of the old body is left when a player who was blown up comes back (tools/old_parts.gd), then quit
			var old_tool: Node = load("res://tools/old_parts.gd").new()
			old_tool.name = "OldParts"             # (the same path on both, for the guest's report)
			add_child(old_tool)
			old_tool.run(self)
		elif arg == "--limbmatch":           # check, both halves (host and a guest): a severed limb has the skin, size and colours it had, and the body keeps its own (tools/limb_match.gd; with --draw-bodies), then quit
			var match_tool: Node = load("res://tools/limb_match.gd").new()
			match_tool.name = "LimbMatch"              # (the same path on both, for the guest's report)
			add_child(match_tool)
			match_tool.run(self)
		elif arg == "--wounds":          # development tool: what each weapon does to a body (tools/wounds.gd), then quit
			var wound_tool: Node = load("res://tools/wounds.gd").new()
			add_child(wound_tool)
			wound_tool.run(self)
		elif arg == "--hurtcost":        # development tool: what it costs when the host's player is hurt (tools/hurtcost.gd), then quit
			var cost_tool: Node = load("res://tools/hurtcost.gd").new()
			add_child(cost_tool)
			cost_tool.run(self)
		elif arg == "--folk":            # development tool: people who are somebody (tools/folk.gd): who they are, who is remembered, who comes back; then quit
			var folk: Node = load("res://tools/folk.gd").new()
			add_child(folk)
			folk.run(self)
		elif arg == "--standing" or arg.begins_with("--standing="):      # development tool: the player left alone at the spawn keeps their health (tools/standing.gd); --standing=SECONDS (120), then quit
			var standing_tool: Node = load("res://tools/standing.gd").new()
			add_child(standing_tool)
			standing_tool.run(self)
		elif arg == "--still":            # check: standing still at a busy place, the bodies awake and the physics time (tools/still.gd, item 398); then quit
			var still_tool: Node = load("res://tools/still.gd").new()
			add_child(still_tool)
			still_tool.run(self)
		elif arg == "--ground":            # development tool: does the ground hold (tools/ground.gd, a probe so far); then quit
			var folk: Node = load("res://tools/ground.gd").new()
			add_child(folk)
			folk.run(self)
		elif arg == "--bodies":            # check: room for every solid thing with players far apart (tools/bodies.gd); then quit
			var bodies_tool: Node = load("res://tools/bodies.gd").new()
			add_child(bodies_tool)
			bodies_tool.run(self)
		elif arg == "--country":         # development tool: open country, the squares of a big map that are no block (tools/country.gd), then quit
			var country_tool: Node = load("res://tools/country.gd").new()
			add_child(country_tool)
			country_tool.run(self)
		elif arg == "--roadscene":       # check: roads drawn in Godot's editor, a scene of roads (tools/road_scene.gd), then quit
			var road_scene_tool: Node = load("res://tools/road_scene.gd").new()
			add_child(road_scene_tool)
			road_scene_tool.run(self)
		elif arg == "--ways":            # development tool: roads that lie anywhere, a map's "ways" (tools/ways.gd), then quit
			var ways_tool: Node = load("res://tools/ways.gd").new()
			add_child(ways_tool)
			ways_tool.run(self)
		elif arg == "--rampjoin":        # check: a ramp's end joined to a motorway's place by name, at its lane's edge, driven and searched both ways (tools/ramp_join.gd; item 707), then quit
			var ramp_join_tool: Node = load("res://tools/ramp_join.gd").new()
			add_child(ramp_join_tool)
			ramp_join_tool.run(self)
		elif arg == "--cutlip":          # check: traffic, the bus and a rider by the metro cut (tools/cutlip.gd; item 268), then quit
			var cutlip_tool: Node = load("res://tools/cutlip.gd").new()
			add_child(cutlip_tool)
			cutlip_tool.run(self)
		elif arg == "--trench":          # check: a way sunk in a cut between walls (tools/trench.gd), then quit
			var trench_tool: Node = load("res://tools/trench.gd").new()
			add_child(trench_tool)
			trench_tool.run(self)
		elif arg == "--earth":           # check: the land cut over an area, earthworks (tools/earth.gd), then quit
			var earth_tool: Node = load("res://tools/earth.gd").new()
			add_child(earth_tool)
			earth_tool.run(self)
		elif arg == "--trains":          # check, both halves (host and guest): trains by the clock, near and far, doors, boards, what a guest sees (tools/trains.gd; core/trains.gd), then quit
			var trains_tool: Node = load("res://tools/trains.gd").new()
			add_child(trains_tool)
			trains_tool.run(self)
		elif arg == "--trainharm":       # check, both halves: a train hits a person on the region, at speed and at a crawl, and what a guest sees (tools/train_harm.gd; item 209), then quit
			var th_tool: Node = load("res://tools/train_harm.gd").new()
			add_child(th_tool)
			th_tool.run(self)
		elif arg == "--meets":           # check, both halves: the train meets a person, a car, a tank, a car in its side, a held door, a roof at a portal (tools/meets.gd; core/trains.gd, L7), then quit
			var meets_tool: Node = load("res://tools/meets.gd").new()
			add_child(meets_tool)
			meets_tool.run(self)
		elif arg == "--trackclear":      # check: nobody of any kind on a track's rails, within a train's gauge, over two runs beside every ride of the region (tools/track_clear.gd; item 208), then quit
			var tc_tool: Node = load("res://tools/track_clear.gd").new()
			add_child(tc_tool)
			tc_tool.run(self)
		elif arg == "--trainarrive" or arg == "--trainarrive=guest":     # check: a train that comes within reach is made a piece a step, and whole at once beside a player (tools/train_arrive.gd; with --draw-bodies), then quit
			var ta_tool: Node = load("res://tools/train_arrive.gd").new()
			add_child(ta_tool)
			ta_tool.run(self)
		elif arg == "--staffline":       # check: Megacorp's line, employees only: who rides at shift times, the pass, the security line and the police (tools/staff_line.gd; item 355), then quit
			var sl_tool: Node = load("res://tools/staff_line.gd").new()
			add_child(sl_tool)
			sl_tool.run(self)
		elif arg == "--metroriders":     # check: every person standing in a train's car on its floor, clear of its grab rails and benches, on every line (tools/metro_riders.gd; item 210), then quit
			var mr_tool: Node = load("res://tools/metro_riders.gd").new()
			add_child(mr_tool)
			mr_tool.run(self)
		elif arg == "--metropeople":     # check, both halves: the people aboard, the police on the platform ahead, a station's name (tools/metro_people.gd; core/trains.gd, L8), then quit
			var mp_tool: Node = load("res://tools/metro_people.gd").new()
			add_child(mp_tool)
			mp_tool.run(self)
		elif arg == "--trainseats":      # check, both halves: the metro cars' benches are seats, a player sits on a moving train, riders sit (tools/train_seats.gd; item 205), then quit
			var ts_tool: Node = load("res://tools/train_seats.gd").new()
			add_child(ts_tool)
			ts_tool.run(self)
		elif arg == "--metro-sound":     # check: the Tunnel bus in and out of a line's box, the trains' sounds near and far, the files (tools/metro_sound.gd; core/metro_sound.gd), then quit
			var ms_tool: Node = load("res://tools/metro_sound.gd").new()
			add_child(ms_tool)
			ms_tool.run(self)
		elif arg == "--metro-voice":     # check: every platform has its board and its chimes, which sound only for a train; the words on the board; under and open sounds (tools/metro_voice.gd; core/metro_voice.gd; pool P56), then quit
			var mv_tool: Node = load("res://tools/metro_voice.gd").new()
			add_child(mv_tool)
			mv_tool.run(self)
		elif arg.begins_with("--portlessons=") and not arg.begins_with("--portlessons-break"):      # check: what ports of older games got wrong, one part a run: framerate, wreckpaint, camera (tools/port_lessons.gd; item 295), then quit
			Net.no_capture = true
			var lessons_tool: Node = load("res://tools/port_lessons.gd").new()
			add_child(lessons_tool)
			lessons_tool.run(self)
		elif arg.begins_with("--gates="):      # check: a gate tells you why: the guards' words, and a guard at the works' gate on the map (tools/gates.gd; item 303), then quit
			Net.no_capture = true
			var gates_tool: Node = load("res://tools/gates.gd").new()
			add_child(gates_tool)
			gates_tool.run(self)
		elif arg.begins_with("--chases="):      # check: the police chase other people too, a car or a runner (tools/chases.gd; item 303), then quit
			Net.no_capture = true
			var chases_tool: Node = load("res://tools/chases.gd").new()
			add_child(chases_tool)
			chases_tool.run(self)
		elif arg == "--regard":      # check: people look at the player, nerve sets for how long (tools/regard.gd; item 633), then quit
			Net.no_capture = true
			add_child(load("res://tools/regard.gd").new())
		elif arg.begins_with("--alive=") and not arg.begins_with("--alive-break"):      # check: small things that make the city feel alive, one part a run: wanted, siren, searchlight, idlecam, mask, traffic (tools/alive.gd; item 298), then quit
			Net.no_capture = true
			var alive_tool: Node = load("res://tools/alive.gd").new()
			add_child(alive_tool)
			alive_tool.run(self)
		elif arg.begins_with("--controlfeel=") and not arg.begins_with("--controlfeel-break"):      # check: controls that keep their feel, one part a run: hands, camera, exit, water (tools/control_feel.gd; item 297), then quit
			Net.no_capture = true
			var feel_tool: Node = load("res://tools/control_feel.gd").new()
			add_child(feel_tool)
			feel_tool.run(self)
		elif arg == "--cinecam":         # check: the cinematic camera while riding never stands in the land or a wall over a whole round of each line, waits for loading, cuts and leaves (tools/cine_cam.gd; core/cine_cam.gd; item 323), then quit
			var cine_tool: Node = load("res://tools/cine_cam.gd").new()
			add_child(cine_tool)
			cine_tool.run(self)
		elif arg == "--cineidle":        # check: the cinematic camera stays on for 300 s alone as a passenger and as a helicopter's pilot, and flying keys keep it (tools/cine_idle.gd; item 362), then quit
			var cine_idle: Node = load("res://tools/cine_idle.gd").new()
			add_child(cine_idle)
			cine_idle.run(self)
		elif arg == "--lines":           # check: the metro's lines read, under_at, and the map's check (tools/lines.gd; core/lines.gd), then quit
			var lines_tool: Node = load("res://tools/lines.gd").new()
			add_child(lines_tool)
			lines_tool.run(self)
		elif arg == "--station":         # check: the metro's under station as a scene, South Ditch on the region: stood, its mouth, under_at, walked (tools/station.gd; Windows 94), then quit
			var station_tool: Node = load("res://tools/station.gd").new()
			add_child(station_tool)
			station_tool.run(self)
		elif arg == "--faregates":       # check: every metro station with fare gates or turnstiles: each stair meets a floor that leads somewhere at both ends, each gate stands between the street and a platform (tools/fare_gates.gd; item 403), then quit
			var fare_gates_tool: Node = load("res://tools/fare_gates.gd").new()
			add_child(fare_gates_tool)
			fare_gates_tool.run(self)
		elif arg == "--station-lanes":    # check: no station of any line stands in a road's carriageway (tools/station_lanes.gd; the PC's item 71), then quit
			var station_lanes_tool: Node = load("res://tools/station_lanes.gd").new()
			add_child(station_lanes_tool)
			station_lanes_tool.run(self)
		elif arg == "--portal-clear":    # check: every portal's bore is clear of ground and ways, and its ground hole tears no street (tools/portal_clear.gd; item 460), then quit
			var portal_clear_tool: Node = load("res://tools/portal_clear.gd").new()
			add_child(portal_clear_tool)
			portal_clear_tool.run(self)
		elif arg == "--station-open":    # check: the metro's open stations as a scene, Yards and College Hill on the region: stood, platforms, tracks clear, open, walked (tools/station_open.gd; Windows 99), then quit
			var station_open_tool: Node = load("res://tools/station_open.gd").new()
			add_child(station_open_tool)
			station_open_tool.run(self)
		elif arg == "--quarrystation":   # check: the quarry branch's station on the Old Hole's bench: stood, its platforms, the Drift's headwall (tools/quarry_station.gd; the PC's item 66), then quit
			var qs_tool: Node = load("res://tools/quarry_station.gd").new()
			add_child(qs_tool)
			qs_tool.run(self)
		elif arg == "--quarryride":      # check, both halves: the quarry branch as one ride from Yards, speeds by stretch, doors, what a train meets, the cut at the face, a guest's trains (tools/quarry_ride.gd; L10), then quit
			var qr_tool: Node = load("res://tools/quarry_ride.gd").new()
			add_child(qr_tool)
			qr_tool.run(self)
		elif arg == "--trainapart":      # check: trains never run into or through each other, every ride, one train held 60 s at a station, the clock run fast (tools/train_apart.gd; item 206), then quit
			var ta_tool: Node = load("res://tools/train_apart.gd").new()
			add_child(ta_tool)
			ta_tool.run(self)
		elif arg == "--trainbeat":       # check: a train near a player looks for obstacles every step, a far one on a beat (tools/train_beat.gd; item 500), then quit
			var tb_tool: Node = load("res://tools/train_beat.gd").new()
			add_child(tb_tool)
			tb_tool.run(self)
		elif arg == "--traintrack":      # check: every metro car's bogies on its drawn track over a whole circuit, a train at a platform square to it, no swing or snap (tools/train_track.gd; item 223), then quit
			var tt_tool: Node = load("res://tools/train_track.gd").new()
			add_child(tt_tool)
			tt_tool.run(self)
		elif arg == "--boards":          # check: the metro's boards written on the stations' own panels, readable, inside them, not over a track; pictures with a window (tools/boards.gd; the PC's P39), then quit
			var bd_tool: Node = load("res://tools/boards.gd").new()
			add_child(bd_tool)
			bd_tool.run(self)
		elif arg == "--rail-look":       # check: the motorway's rails drawn as one run along its curve; pictures with a window (tools/rail_look.gd; item 236), then quit
			var rl_tool: Node = load("res://tools/rail_look.gd").new()
			add_child(rl_tool)
			rl_tool.run(self)
		elif arg == "--tunnel-look":     # check: the metro tunnel's look, its bays, its portal; pictures with a window (tools/tunnel_look.gd; the PC's P3), then quit
			var tl_tool: Node = load("res://tools/tunnel_look.gd").new()
			add_child(tl_tool)
			tl_tool.run(self)
		elif arg == "--popin":           # development tool: traffic popping in and out of sight on the motorway, host and guest (tools/popin.gd; item 64), then quit
			var popin_tool: Node = load("res://tools/popin.gd").new()
			add_child(popin_tool)
			popin_tool.run(self)
		elif arg == "--waytraffic":      # development tool: traffic on ways, on the ways tool's map (tools/way_traffic.gd; with --town=, a town's streets: tools/town_traffic.gd), then quit
			var way_traffic: Node = load("res://tools/town_traffic.gd" if Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--town=")) else "res://tools/way_traffic.gd").new()
			add_child(way_traffic)
			way_traffic.run(self)
		elif arg == "--notraffic":       # check: a way marked "traffic": false stays free of everyday cars (tools/no_traffic.gd; item 837), then quit
			var no_traffic: Node = load("res://tools/no_traffic.gd").new()
			add_child(no_traffic)
			no_traffic.run(self)
		elif arg == "--junctions":       # development tool: traffic through the city's junctions in region.json (tools/junction_traffic.gd; with --map=base:region), then quit
			var junction_tool: Node = load("res://tools/junction_traffic.gd").new()
			add_child(junction_tool)
			junction_tool.run(self)
		elif arg == "--mapshots":        # check and pictures: the big map at three zoom levels and the corner map; labels that do not overlap, roads by kind (tools/mapshots.gd; P62; with --map=base:region), then quit
			var shots_tool: Node = load("res://tools/mapshots.gd").new()
			add_child(shots_tool)
			shots_tool.run(self)
		elif arg == "--mapmarks":        # check: the big map's lines, stations, earthworks' rims and homes taken (tools/mapmarks.gd; core/map_view.gd; with --map=base:region), then quit
			var marks_tool: Node = load("res://tools/mapmarks.gd").new()
			marks_tool.name = "MapMarks"           # (the same path on both, for a guest's report)
			add_child(marks_tool)
			marks_tool.run(self)
		elif arg == "--piers":           # check: a deck's piers out of the roads below, on the land, solid (tools/piers.gd; with --map=base:region), then quit
			var piers_tool: Node = load("res://tools/piers.gd").new()
			add_child(piers_tool)
			piers_tool.run(self)
		elif arg == "--railbridge":      # check: a railway over water stands on piers with parapets; lists every crossing of water (tools/rail_bridge.gd; item 364; with --map=base:region), then quit
			var rb_tool: Node = load("res://tools/rail_bridge.gd").new()
			add_child(rb_tool)
			rb_tool.run(self)
		elif arg == "--waterlook":       # check: the water's own shader on every sheet, rings from splashes and boats, the waver under water (tools/water_look.gd), then quit
			var wl_tool: Node = load("res://tools/water_look.gd").new()
			add_child(wl_tool)
			wl_tool.run(self)
		elif arg == "--waternight":      # check: water is dark at night, its colour going with the day (tools/water_night.gd; item 365), then quit
			var wn_tool: Node = load("res://tools/water_night.gd").new()
			add_child(wn_tool)
			wn_tool.run(self)
		elif arg == "--tighten":         # development tool: the map's ways tightened: pavement in lanes, roads near water, deck rails (tools/tighten.gd), then quit
			var tighten_tool: Node = load("res://tools/tighten.gd").new()
			add_child(tighten_tool)
			tighten_tool.run(self)
		elif arg == "--lampsout":        # check: a block lamps_out leaves out named ring posts, turned with the cell (tools/lampsout.gd; item 839), then quit
			var lampsout_tool: Node = load("res://tools/lampsout.gd").new()
			add_child(lampsout_tool)
			lampsout_tool.run(self)
		elif arg == "--tour":            # check: P75, a soak, the long drive by road to Stanehollow, the quarry, the mill village and home: every square loaded and freed, memory flat, the worst frame (tools/tour.gd), then quit
			var tour_tool: Node = load("res://tools/tour.gd").new()
			add_child(tour_tool)
			tour_tool.run(self)
		elif arg == "--longdrive":       # development tool: a ten-minute drive, where the frame time goes (tools/longdrive.gd; with --map=base:region), then quit
			var longdrive_tool: Node = load("res://tools/longdrive.gd").new()
			add_child(longdrive_tool)
			longdrive_tool.run(self)
		elif arg == "--ahead" or arg == "--ahead=old":   # development tool: how far ahead of a fast mover the city is built (tools/ahead.gd; with --map=base:region), then quit
			var ahead_tool: Node = load("res://tools/ahead.gd").new()
			add_child(ahead_tool)
			ahead_tool.run(self)
		elif arg == "--bake" and not "--ahead" in OS.get_cmdline_user_args():   # check: the kept city's measure (K0) and a square's street kept in a file (K1, K2) (tools/bake.gd; core/baked.gd; with --map=base:region), then quit
			var bake_tool: Node = load("res://tools/bake.gd").new()
			add_child(bake_tool)
			bake_tool.run(self)
		elif arg == "--middle":          # check: K8, the kept city's middle level, tiles made from the kept files (tools/middle.gd; core/middle.gd; with --map=base:region --bake-dir=<a baked cache>), then quit
			var middle_tool: Node = load("res://tools/middle.gd").new()
			add_child(middle_tool)
			middle_tool.run(self)
		elif arg == "--bakefiles":       # check: a spoiled or torn kept-city file is refused and its square built live, never a crash (tools/bake_files.gd; item 84), then quit
			var bakefiles_tool: Node = load("res://tools/bake_files.gd").new()
			add_child(bakefiles_tool)
			bakefiles_tool.run(self)
		elif arg == "--bakestamp":       # check: a comment-only update keeps the kept city, a code change rebuilds it (tools/bake_stamp.gd; item 372), then quit
			var bakestamp_tool: Node = load("res://tools/bake_stamp.gd").new()
			add_child(bakestamp_tool)
			bakestamp_tool.run(self)
		elif arg == "--heights":         # check: a square's heights worked out on another thread are the main thread's (tools/heights.gd; item 23; with --map=base:region), then quit
			var heights_tool: Node = load("res://tools/heights.gd").new()
			add_child(heights_tool)
			heights_tool.run(self)
		elif arg == "--models":          # check: a square's models read on another thread the first time, the same as on the main thread, falling back when the thread fails (tools/models.gd; item 38; with --map=base:region), then quit
			var models_tool: Node = load("res://tools/models.gd").new()
			add_child(models_tool)
			models_tool.run(self)
		elif arg == "--bridges":         # development tool: a car over each bridge of region.json, and the way underneath (tools/bridges.gd; with --map=base:region), then quit
			var bridge_tool: Node = load("res://tools/bridges.gd").new()
			add_child(bridge_tool)
			bridge_tool.run(self)
		elif arg == "--jshape":          # check, both halves (host and a guest): the junction's record (tools/junction_shape.gd; core/junctions.gd; Ada's design, Iteration 159, Part 1; with --map=base:region), then quit
			var jshape_tool: Node = load("res://tools/junction_shape.gd").new()
			jshape_tool.name = "JShapeTool"          # (the guest's hash comes to the host's node of the same name)
			add_child(jshape_tool)
			jshape_tool.run(self)
		elif arg == "--junctionsolid":   # check: every drawn junction stands on a solid, built live and read from its file (tools/junction_solid.gd; item 79; with --map=base:region), then quit
			var jsolid_tool: Node = load("res://tools/junction_solid.gd").new()
			add_child(jsolid_tool)
			jsolid_tool.run(self)
		elif arg == "--landsolid":       # check: every place you can walk is solid, a ray down every 2 m over every named place (tools/land_solid.gd; item 163; with --map=base:region), then quit
			var landsolid_tool: Node = load("res://tools/land_solid.gd").new()
			add_child(landsolid_tool)
			landsolid_tool.run(self)
		elif arg == "--lanes":           # check: nothing fixed stands in a road's lanes, a ray up from every lane point (tools/lanes.gd; item 159; with --map=base:region), then quit
			var lanes_tool: Node = load("res://tools/lanes.gd").new()
			add_child(lanes_tool)
			lanes_tool.run(self)
		elif arg == "--kerbwalk":        # check: a person walks along a pavement and across a side road (tools/kerb_walk.gd; item 80; with --map=base:region), then quit
			var kerbwalk_tool: Node = load("res://tools/kerb_walk.gd").new()
			add_child(kerbwalk_tool)
			kerbwalk_tool.run(self)
		elif arg == "--kerbs":           # development tool: a car at a kerb, fast and slow, and what kerbs cost a square (tools/kerbs.gd; with --map=base:region), then quit
			var kerb_tool: Node = load("res://tools/kerbs.gd").new()
			add_child(kerb_tool)
			kerb_tool.run(self)
		elif arg == "--haze":            # check: the haze opens out and thins from the air (tools/haze.gd; Ada's Part 1, 4), then quit
			var haze_tool: Node = load("res://tools/haze.gd").new()
			add_child(haze_tool)
			haze_tool.run(self)
		elif arg == "--frames":          # development tool: what makes a frame long 300 m up, vsync on and off (tools/frames.gd; in a window), then quit
			var frames_tool: Node = load("res://tools/frames.gd").new()
			add_child(frames_tool)
			frames_tool.run(self)
		elif arg == "--draws":           # development tool and check: where the draw calls over the city come from, by part and block (tools/draws.gd), then quit
			var draws_tool: Node = load("res://tools/draws.gd").new()
			add_child(draws_tool)
			draws_tool.run(self)
		elif arg == "--prop-seen":       # check: a block's small things drawn only as far as their seen_to, and what that saves (tools/prop_seen.gd; item 371), then quit
			var prop_seen_tool: Node = load("res://tools/prop_seen.gd").new()
			add_child(prop_seen_tool)
			prop_seen_tool.run(self)
		elif arg == "--zones":           # check: an underground station draws only itself and what its portals look onto (tools/zones.gd; item 369), then quit
			var zones_tool: Node = load("res://tools/zones.gd").new()
			add_child(zones_tool)
			zones_tool.run(self)
		elif arg == "--roadlife":        # development tool and check: drivers seen a km on the motorway, a country road, in town and from a helicopter at 13, 18 and 02 (tools/road_life.gd; item 246), then quit
			Net.no_capture = true
			var road_life_tool: Node = load("res://tools/road_life.gd").new()
			add_child(road_life_tool)
			road_life_tool.run(self)
		elif arg == "--drivepopin":      # development tool and check: what pops in while driving, at 40 m/s (and 10, 20) on four routes, against the haze (tools/drive_popin.gd; item 162), then quit
			Net.no_capture = true
			var drive_popin_tool: Node = load("res://tools/drive_popin.gd").new()
			add_child(drive_popin_tool)
			drive_popin_tool.run(self)
		elif arg == "--helipopin":       # development tool and check: what pops in seen from the helicopter, by kind, at three heights on three routes (tools/heli_popin.gd; item 315), then quit
			Net.no_capture = true
			var heli_popin_tool: Node = load("res://tools/heli_popin.gd").new()
			add_child(heli_popin_tool)
			heli_popin_tool.run(self)
		elif arg.begins_with("--firstrain") and not arg.begins_with("--firstrain-"):      # check: the first rain of a session builds nothing in the middle of play (tools/first_rain.gd), then quit
			var first_rain: Node = load("res://tools/first_rain.gd").new()
			add_child(first_rain)
			first_rain.run(self)
		elif arg == "--heliframes":      # development tool and check: the helicopter flown over the city, every frame's time logged and the spikes named (tools/heli_frames.gd; item 160; in a window), then quit
			var heli_tool: Node = load("res://tools/heli_frames.gd").new()
			add_child(heli_tool)
			heli_tool.run(self)
		elif arg == "--farsky" or arg == "--farsky=host":      # check: far cars seen from the air do not blink out (tools/far_sky.gd; item 266), then quit
			var far_sky_tool: Node = load("res://tools/far_sky.gd").new()
			add_child(far_sky_tool)
			far_sky_tool.run(self)
		elif arg == "--farclosed":       # check: a far car on a way fades out before a closed stretch and in after it, the other lane untouched (tools/far_closed.gd; item 676), then quit
			var far_closed_tool: Node = load("res://tools/far_closed.gd").new()
			add_child(far_closed_tool)
			far_closed_tool.run(self)
		elif arg == "--farcar" or arg == "--farcar=host":          # check: a standing car past 60 m is one mesh, whole again when driven, hurt or lit (tools/far_car.gd; item 799), then quit
			var far_car_tool: Node = load("res://tools/far_car.gd").new()
			add_child(far_car_tool)
			far_car_tool.run(self)
		elif arg == "--faroff":          # check: the rule Distant crowd off saves what it says (tools/far_off.gd; P101), then quit
			var far_off_tool: Node = load("res://tools/far_off.gd").new()
			add_child(far_off_tool)
			far_off_tool.run(self)
		elif arg == "--farways":         # check: the far view has the ways (tools/far_ways.gd; with --map=base:region; Ada's A6), then quit
			var far_ways_tool: Node = load("res://tools/far_ways.gd").new()
			add_child(far_ways_tool)
			far_ways_tool.run(self)
		elif arg == "--land":            # development tool: open country's fields, hedges and woods by rule, against Ada's numbers (tools/land.gd; with --map=base:region), then quit
			var land_tool: Node = load("res://tools/land.gd").new()
			add_child(land_tool)
			land_tool.run(self)
		elif arg == "--roadwalk":        # check: people keep out of the driving lanes, traffic slows or honks for them, on region.json (tools/road_walk.gd; item 213), then quit
			var road_walk_tool: Node = load("res://tools/road_walk.gd").new()
			add_child(road_walk_tool)
			road_walk_tool.run(self)
		elif arg == "--bridgewalk" or arg == "--bridgewalk=guest":   # check, both halves (host and a guest): people walk over the west bridge, joined to the pavements at both ends (tools/bridge_walk.gd; item 807), then quit
			var bridge_walk_tool: Node = load("res://tools/bridge_walk.gd").new()
			bridge_walk_tool.name = "BridgeWalkTool"
			add_child(bridge_walk_tool)
			bridge_walk_tool.run(self)
		elif arg == "--bridgeedges":     # check: no grass on any bridge, its lamps in the parapet and a barrier on its kerb, on region.json (tools/bridge_edges.gd), then quit
			var bridge_edges_tool: Node = load("res://tools/bridge_edges.gd").new()
			add_child(bridge_edges_tool)
			bridge_edges_tool.run(self)
		elif arg == "--pavewalk":        # check: Stanehollow's people walk on its pavements, not the road's shoulder, on region.json (tools/pave_walk.gd; item 249), then quit
			var pave_walk_tool: Node = load("res://tools/pave_walk.gd").new()
			add_child(pave_walk_tool)
			pave_walk_tool.run(self)
		elif arg == "--footways":        # development tool: people keep off motorways and ramps, on region.json (tools/foot_ways.gd; with --map=base:region), then quit
			var foot_tool: Node = load("res://tools/foot_ways.gd").new()
			add_child(foot_tool)
			foot_tool.run(self)
		elif arg == "--passengers":      # development tool: riding in a vehicle somebody else drives (tools/passengers.gd), then quit
			var rider_tool: Node = load("res://tools/passengers.gd").new()
			add_child(rider_tool)
			rider_tool.run(self)
		elif arg == "--aimed" or arg.begins_with("--aimed="):         # development tool: a gun aimed at somebody is answered (tools/aimed.gd, docs/people.md Job 1; =guest), then quit
			var aimed_tool: Node = load("res://tools/aimed.gd").new()
			add_child(aimed_tool)
			aimed_tool.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--pistolaim" or arg.begins_with("--pistolaim="):      # check: the pistol hits what the crosshair is on (tools/pistol_aim.gd, card Q11; =guest both halves), then quit
			var pistol_tool: Node = load("res://tools/pistol_aim.gd").new()
			pistol_tool.name = "PistolAim"      # (the same path on both machines: the tool's calls between them go by it)
			add_child(pistol_tool)
			pistol_tool.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--launcheraim" or arg == "--launcheraim=guest":      # check: the launcher's shell comes down where the crosshair is (tools/launcher_aim.gd; =guest both halves), then quit
			var launcher_tool: Node = load("res://tools/launcher_aim.gd").new()
			launcher_tool.name = "LauncherAim"
			add_child(launcher_tool)
			launcher_tool.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--together" or arg == "--together=guest":         # check: people walk out together (tools/together.gd, docs/people.md Job 3; =guest both halves), then quit
			var together_tool: Node = load("res://tools/together.gd").new()
			together_tool.name = "TogetherCheck"
			add_child(together_tool)
			together_tool.run(self, "guest" if arg.contains("=") else "")
		elif arg == "--brawl" or arg == "--brawl=guest":         # check: a person goes after a person (tools/brawl.gd, docs/people.md Job 2; =guest both halves), then quit
			var brawl_tool: Node = load("res://tools/brawl.gd").new()
			add_child(brawl_tool)
			brawl_tool.run(self, "guest" if arg.contains("=") else "")
		elif arg == "--friendhurt" or arg == "--friendhurt=guest":         # check: one they know is hurt, and people answer (tools/friend_hurt.gd, docs/people.md Job 4; =guest both halves), then quit
			var friend_tool: Node = load("res://tools/friend_hurt.gd").new()
			add_child(friend_tool)
			friend_tool.run(self, "guest" if arg.contains("=") else "")
		elif arg == "--copspanic":         # check: cops can panic, a partner maimed in front of them (tools/cops_panic.gd, item 656), then quit
			var panic_tool: Node = load("res://tools/cops_panic.gd").new()
			add_child(panic_tool)
			panic_tool.run(self)
		elif arg == "--kept":       # check: kept thoughts in the cast, through a despawn, gone after their hours, bounded (tools/kept.gd, docs/people.md section 13 part C, item 456), then quit
			var kept_tool: Node = load("res://tools/kept.gd").new()
			add_child(kept_tool)
			kept_tool.run(self)
		elif arg == "--traits" or arg == "--traits=guest":       # check: a person's traits, the same on every machine (tools/traits.gd, docs/people.md section 13 part A; =guest both halves), then quit
			var traits_tool: Node = load("res://tools/traits.gd").new()
			traits_tool.name = "TraitsTool"     # (the same path on both machines: the host tells the guest by rpc)
			add_child(traits_tool)
			traits_tool.run(self, "guest" if arg.contains("=") else "")
		elif arg == "--barks" or arg == "--barks=guest":         # check: barks over the head, rate held, to the guests in earshot (tools/barks.gd, docs/people.md Job 7; =guest both halves), then quit
			var barks_tool: Node = load("res://tools/barks.gd").new()
			add_child(barks_tool)
			barks_tool.run(self, "guest" if arg.contains("=") else "")
		elif arg == "--bodyfound" or arg == "--bodyfound=guest":         # check: a body in the street is found (tools/body_found.gd, docs/people.md Job 5; =guest both halves), then quit
			var body_tool: Node = load("res://tools/body_found.gd").new()
			add_child(body_tool)
			body_tool.run(self, "guest" if arg.contains("=") else "")
		elif arg == "--spawnlimit":         # check: at the Object limit the asker is told so, in one line (tools/spawn_limit.gd, item 619), then quit
			var limit_tool: Node = load("res://tools/spawn_limit.gd").new()
			add_child(limit_tool)
			limit_tool.run(self)
		elif arg == "--crashjolt":         # check: crashes are felt: the camera's jolt, thrown off a bike, knocked down by a car (tools/crash_jolt.gd, items 611 and 612), then quit
			var jolt_tool: Node = load("res://tools/crash_jolt.gd").new()
			add_child(jolt_tool)
			jolt_tool.run(self)
		elif arg == "--climbcancel" or arg == "--climbcancel=guest":         # check: a climb is off when the climber is knocked down, downed, killed, moved or seated (tools/climb_cancel.gd; =guest both halves), then quit
			var cancel_tool: Node = load("res://tools/climb_cancel.gd").new()
			add_child(cancel_tool)
			cancel_tool.run(self, "guest" if arg.contains("=") else "")
		elif arg == "--afterburn":         # check: the flamethrower's burn lasts and the burned run (tools/afterburn.gd, item 618), then quit
			var burn_tool: Node = load("res://tools/afterburn.gd").new()
			add_child(burn_tool)
			burn_tool.run(self)
		elif arg == "--baddaypose":         # check: a bad day's cry and sulk poses (tools/bad_day_poses.gd, item 614; with a window, a picture), then quit
			var pose_tool: Node = load("res://tools/bad_day_poses.gd").new()
			add_child(pose_tool)
			pose_tool.run(self)
		elif arg == "--namescheck":         # check: tag and the races name players by a short number (tools/names_check.gd, item 620; host and a guest), then quit
			var names_tool: Node = load("res://tools/names_check.gd").new()
			names_tool.name = "NamesTool"
			add_child(names_tool)
			names_tool.run(self)
		elif arg == "--goeshome":         # check: a walker who arrives at their own place goes in, though watched (tools/goes_home.gd, item 610), then quit
			var home_tool: Node = load("res://tools/goes_home.gd").new()
			add_child(home_tool)
			home_tool.run(self, "")
		elif arg == "--peopleerrands" or arg == "--peopleerrands=guest":         # check: the errand slot and the first street errands (tools/people_errands.gd, docs/people.md Job 6; =guest both halves), then quit
			var errands_tool: Node = load("res://tools/people_errands.gd").new()
			add_child(errands_tool)
			errands_tool.run(self, "guest" if arg.contains("=") else "")
		elif arg == "--bumps" or arg.begins_with("--bumps="):         # development tool: walking into people, a nudge; running, down; and how they answer (tools/bumps.gd, item 214; =guest), then quit
			var bumps_tool: Node = load("res://tools/bumps.gd").new()
			add_child(bumps_tool)
			bumps_tool.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--mood" or arg.begins_with("--mood="):      # development tool: mood and bad days (tools/mood.gd, item 318; =guest), then quit
			var mood_tool: Node = load("res://tools/mood.gd").new()
			add_child(mood_tool)
			mood_tool.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--robots" or arg.begins_with("--robots="):      # development tool: robots, driverless buses and android police (tools/robots.gd, item 321; =guest), then quit
			var robots_tool: Node = load("res://tools/robots.gd").new()
			add_child(robots_tool)
			robots_tool.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--bodyhealth" or arg.begins_with("--bodyhealth="):      # development tool: health by body part, pain and being downed (tools/body_health.gd, item 319; =guest), then quit
			var body_tool: Node = load("res://tools/body_health.gd").new()
			add_child(body_tool)
			body_tool.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--crowdfight":      # development tool: a crowd meets a fight and a gunfight (tools/crowd_fight.gd, P68), then quit
			var crowd_tool: Node = load("res://tools/crowd_fight.gd").new()
			add_child(crowd_tool)
			crowd_tool.run(self)
		elif arg == "--wreckage" or arg == "--wreckage=guest":      # check: what comes off lies where it fell while a player is near, goes when far and unseen, and the cap holds (tools/wreckage.gd, card B01; =guest on the guest's machine), then quit
			var wreckage_tool: Node = load("res://tools/wreckage.gd").new()
			add_child(wreckage_tool)
			wreckage_tool.run(self)
		elif arg == "--shootout":        # check: a staged police shootout downtown, alive then dead, its counts and its step's scripts, and the lag recorder's look at them (tools/shootout.gd, item 483), then quit
			var shootout_tool: Node = load("res://tools/shootout.gd").new()
			add_child(shootout_tool)
			shootout_tool.run(self)
		elif arg == "--policeguns":      # development tool: a shot the police hear gives a star, they shoot the armed at two stars, a close shotgun through a car door (tools/police_guns.gd, item 250), then quit
			var guns_tool: Node = load("res://tools/police_guns.gd").new()
			add_child(guns_tool)
			guns_tool.run(self)
		elif arg == "--sceneryshots":    # development tool: shooting a hydrant, a bin, a sign, a parked car brings no police (tools/scenery_shots.gd, item 169), then quit
			var scenery_tool: Node = load("res://tools/scenery_shots.gd").new()
			add_child(scenery_tool)
			scenery_tool.run(self)
		elif arg == "--temper":          # development tool: people's nerve and temper (tools/temper.gd), then quit
			var temper_tool: Node = load("res://tools/temper.gd").new()
			add_child(temper_tool)
			temper_tool.run(self)
		elif arg == "--heavy":           # development tool: the power fist, the launcher and its bursts (tools/heavy.gd), then quit
			var heavy: Node = load("res://tools/heavy.gd").new()
			add_child(heavy)
			heavy.run(self)
		elif arg == "--dodge":           # development tool: people on foot get out of the way of a car, a plane, a boat and a helicopter's rotor (tools/dodge.gd), then quit
			var dodge_tool: Node = load("res://tools/dodge.gd").new()
			add_child(dodge_tool)
			dodge_tool.run(self)
		elif arg == "--shells":          # development tool: a hundred tank shells at people, cars and things; how many did harm (tools/shells.gd), then quit
			var shells_tool: Node = load("res://tools/shells.gd").new()
			add_child(shells_tool)
			shells_tool.run(self)
		elif arg == "--spike":       # check: no corner of a damaged car reaches further than it is long (tools/spike.gd, item 489), then quit
			var spike: Node = load("res://tools/spike.gd").new()
			add_child(spike)
			spike.run(self)
		elif arg == "--paintedcar":       # check: the painted sample car's three colours and what a car does to it (tools/painted_car.gd, item 833), then quit
			var painted_car: Node = load("res://tools/painted_car.gd").new()
			add_child(painted_car)
			painted_car.run(self)
		elif arg == "--cardamage":       # development tool: dents, breaking glass and smoke on cars (tools/cardamage.gd), then quit
			var cardamage: Node = load("res://tools/cardamage.gd").new()
			add_child(cardamage)
			cardamage.run(self)
		elif arg == "--monument":        # development tool: the circle's monument is solid to a person and a car, and climbable (tools/monument.gd), then quit
			var monument_tool: Node = load("res://tools/monument.gd").new()
			add_child(monument_tool)
			monument_tool.run(self)
		elif arg == "--knock" or arg == "--knock=guest":      # development tool: a car knocks a street thing loose (tools/knock.gd), then quit
			var knock_tool: Node = load("res://tools/knock.gd").new()
			add_child(knock_tool)
			knock_tool.run(self)
		elif arg == "--fences":          # development tool: wooden fences break under shots, blows, a blast and a fast car (tools/fences.gd), then quit
			var fences: Node = load("res://tools/fences.gd").new()
			add_child(fences)
			fences.run(self)
		elif arg == "--mill":            # development tool: the mill village's models and the mill's block scene (tools/mill.gd), then quit
			var mill_tool: Node = load("res://tools/mill.gd").new()
			add_child(mill_tool)
			mill_tool.run(self)
		elif arg == "--motel":           # development tool: the motel block scene's solids, door, walkway and lit sign (tools/motel.gd), then quit
			var motel_tool: Node = load("res://tools/motel.gd").new()
			add_child(motel_tool)
			motel_tool.run(self)
		elif arg == "--stanehollowpub":  # development tool: Stanehollow's pub block (the Plug and Feather): solids, the bar room walked into, the yard's walls and gateway (tools/stanehollow_pub.gd), then quit
			var pub_tool: Node = load("res://tools/stanehollow_pub.gd").new()
			add_child(pub_tool)
			pub_tool.run(self)
		elif arg == "--stanehollowworks" or arg == "--stanehollowshops":  # development tool: Stanehollow's works and shops blocks: solids, the co-op walked into, the mason's yard (tools/stanehollow_works.gd), then quit
			var works_tool: Node = load("res://tools/stanehollow_works.gd").new()
			add_child(works_tool)
			works_tool.run(self)
		elif arg == "--stanehollowchapel":  # development tool: Stanehollow's chapel block: solids, the chapel walked into, the graveyard's walls and gateway, the manse (tools/stanehollow_chapel.gd), then quit
			var chapel_tool: Node = load("res://tools/stanehollow_chapel.gd").new()
			add_child(chapel_tool)
			chapel_tool.run(self)
		elif arg == "--quarrygate" or arg == "--quarrycrusher" or arg == "--quarryyard":  # development tool: the top of Stanehollow's pit, its gate, crusher and lorry yard blocks (tools/quarry_works.gd), then quit
			var quarry_tool: Node = load("res://tools/quarry_works.gd").new()
			add_child(quarry_tool)
			quarry_tool.run(self)
		elif arg == "--quarrybench" or arg == "--quarrycrane" or arg == "--quarryslip" or arg == "--quarryleap":  # development tool: Stanehollow's pit inside the rim, its bench, crane, slip and Leap blocks (tools/quarry_pit.gd), then quit
			var pit_tool: Node = load("res://tools/quarry_pit.gd").new()
			add_child(pit_tool)
			pit_tool.run(self)
		elif arg == "--cardealer":       # development tool: the car dealer block scene's solids, doors, forecourt and lit sign (tools/car_dealer.gd), then quit
			var dealer_tool: Node = load("res://tools/car_dealer.gd").new()
			add_child(dealer_tool)
			dealer_tool.run(self)
		elif arg == "--arterial":        # check: the arterial road's look, mast-arm signals by the map's rule, the avenues' utility poles (tools/arterial.gd; item 282), then quit
			var arterial_tool: Node = load("res://tools/arterial.gd").new()
			add_child(arterial_tool)
			arterial_tool.run(self)
		elif arg == "--bankwalk":        # check: Open City Bank walked into: its named nodes, solids, doors, steps and stairs, a person to the counter and into the vault (tools/bank_walk.gd; the PC's item 324), then quit
			var bank_walk: Node = load("res://tools/bank_walk.gd").new()
			add_child(bank_walk)
			bank_walk.run(self)
		elif arg == "--megacorp":        # check: the Megacorp blocks, Mega Mart and the tower: scenes, marks lit, solids, doors walked through, on the map (tools/megacorp.gd; item 271), then quit
			var megacorp_tool: Node = load("res://tools/megacorp.gd").new()
			add_child(megacorp_tool)
			megacorp_tool.run(self)
		elif arg == "--mall":            # development tool: the shopping mall block scene's solids, doors, passage, car park and lit signs (tools/mall.gd), then quit
			var mall_tool: Node = load("res://tools/mall.gd").new()
			add_child(mall_tool)
			mall_tool.run(self)
		elif arg == "--placesound":      # check: each place's bed is heard there and silent outside its reach (tools/place_sound.gd; pool P50), then quit
			var place_tool: Node = load("res://tools/place_sound.gd").new()
			add_child(place_tool)
			place_tool.run(self)
		elif arg == "--oldpit":          # check: the worked-out pit by the dirt track on region.json (tools/old_pit.gd; with --map=base:region), then quit
			var pit_tool: Node = load("res://tools/old_pit.gd").new()
			add_child(pit_tool)
			pit_tool.run(self)
		elif arg == "--stonefarm":       # development tool: Stanehollow's farm and walled fields: solids, the barn driven into, the gateways, the map's squares (tools/stone_farm.gd), then quit
			var farm_tool: Node = load("res://tools/stone_farm.gd").new()
			add_child(farm_tool)
			farm_tool.run(self)
		elif arg == "--stonerow":        # development tool: Stanehollow's terraced rows on seven squares: solids, the open cottage walked into, the yards (tools/stone_row.gd), then quit
			var row_tool: Node = load("res://tools/stone_row.gd").new()
			add_child(row_tool)
			row_tool.run(self)
		elif arg == "--oxgate":          # development tool: Oxgate's blocks, each building's wear from the town's data, the derelict walked into (tools/oxgate.gd; the PC's item 274), then quit
			var ox_tool: Node = load("res://tools/oxgate.gd").new()
			add_child(ox_tool)
			ox_tool.run(self)
		elif arg == "--omnimart":        # development tool: the first Omni Mart filling station, its pieces, its facing on the Quarry Road, its shop walked into (tools/omni_mart.gd; the PC's item 376), then quit
			var omni_tool: Node = load("res://tools/omni_mart.gd").new()
			add_child(omni_tool)
			omni_tool.run(self)
		elif arg == "--villageground":   # development tool: the ground round the mill solid where drawn, drawn where solid (tools/village_ground.gd, item 72; with --map=base:region), then quit
			var vg_tool: Node = load("res://tools/village_ground.gd").new()
			add_child(vg_tool)
			vg_tool.run(self)
		elif arg == "--ferry":           # check: the Wend ferry's route and landings (tools/ferry.gd, item 242; with --map=base:region), then quit
			var ferry_tool: Node = load("res://tools/ferry.gd").new()
			add_child(ferry_tool)
			ferry_tool.run(self)
		elif arg.begins_with("--ferryprobe"):      # development tool: the ground across the Wend at the ferry's landings (tools/ferry_probe.gd, item 242), then quit
			var fp_tool: Node = load("res://tools/ferry_probe.gd").new()
			add_child(fp_tool)
			fp_tool.run(self)
		elif arg == "--millplace":       # development tool: the mill falls placed on the Wend (tools/mill_place.gd; with --map=base:region), then quit
			var place_tool: Node = load("res://tools/mill_place.gd").new()
			add_child(place_tool)
			place_tool.run(self)
		elif arg == "--stanehollowdusk": # development tool: Stanehollow's windows lit and its cross's lamps at dusk (tools/stanehollow_dusk.gd; with --map=base:region), then quit
			var dusk_tool: Node = load("res://tools/stanehollow_dusk.gd").new()
			add_child(dusk_tool)
			dusk_tool.run(self)
		elif arg == "--bulletmarks":     # check: item 632, a bullet on a wall leaves a mark that stays, capped and shared (tools/bullet_marks.gd), then quit
			var marks_tool: Node = load("res://tools/bullet_marks.gd").new()
			add_child(marks_tool)
			marks_tool.run(self)
		elif arg == "--windows":         # development tool: building windows break when shot or caught in a blast (tools/windows.gd), then quit
			var panes: Node = load("res://tools/windows.gd").new()
			add_child(panes)
			panes.run(self)
		elif arg.begins_with("--shopglass"):      # check: a shop front's glass breaks, for the host and a guest (tools/shop_glass.gd), then quit
			var shop_glass: Node = load("res://tools/shop_glass.gd").new()
			shop_glass.name = "ShopGlass"
			add_child(shop_glass)
			shop_glass.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--helimix":     # check: in the helicopter the rotor and turbine sit over the radio, measured at the listener (tools/heli_mix.gd; item 267), then quit
			Net.no_capture = true
			var helimix: Node = load("res://tools/heli_mix.gd").new()
			add_child(helimix)
			helimix.run(self)
		elif arg == "--helipops":     # check: no pops in what the listener hears through a helicopter flight (tools/heli_pops.gd; item 290), then quit
			Net.no_capture = true
			var helipops: Node = load("res://tools/heli_pops.gd").new()
			add_child(helipops)
			helipops.run(self)
		elif arg == "--helikeys" or arg == "--helikeys-guest":     # check: the helicopter's own keys, its engine switch, its radio and HUD; Ctrl crouches on foot and does nothing in a car (tools/heli_keys.gd; item 240), then quit
			Net.no_capture = true
			var helikeys: Node = load("res://tools/heli_keys.gd").new()
			add_child(helikeys)
			helikeys.run(self)
		elif arg == "--flybys":     # check: 500 flybys over the city, the hills and the quarry with the wind on, judged against the map; the timer held indoors and kept; two cost little (tools/flybys.gd; item 300), then quit
			Net.no_capture = true
			var flybys_tool: Node = load("res://tools/flybys.gd").new()
			add_child(flybys_tool)
			flybys_tool.run(self)
		elif arg == "--costtour":       # check: four fixed moments timed a frame, for tools/cost_tour.py's record of every build (tools/cost_tour.gd; item 367), then quit
			Net.no_capture = true
			var costtour: Node = load("res://tools/cost_tour.gd").new()
			add_child(costtour)
			costtour.run(self)
		elif arg == "--underindex":     # check: the metro's under_at() through its grid answers as the whole list did (tools/under_index.gd; perf/overnight), then quit
			Net.no_capture = true
			var underindex: Node = load("res://tools/under_index.gd").new()
			add_child(underindex)
			underindex.run(self)
		elif arg == "--surfacedirect":  # check: city.surface() without a built grid gives the grid's answer (tools/surface_direct.gd; the driving stutter, 2026-12-18), then quit
			Net.no_capture = true
			var surfacedirect: Node = load("res://tools/surface_direct.gd").new()
			add_child(surfacedirect)
			surfacedirect.run(self)
		elif arg == "--branchescrowd":  # check: the Grand Hall at The Branches gathers its crowd round a player in normal play and lets it go (tools/branches_crowd.gd; item 578), then quit
			add_child(load("res://tools/branches_crowd.gd").new())
		elif arg == "--playercrowd":    # tool, host or guest: how many players a session holds; a guest walks about by itself, both print their frame (tools/players_crowd.gd; perf/overnight)
			var playercrowd: Node = load("res://tools/players_crowd.gd").new()
			add_child(playercrowd)
			playercrowd.run(self)
		elif arg == "--stepsplit":      # tool: a physics step split into scripts and the rest (Jolt, navigation), once a second, beside any tour (tools/step_split.gd)
			add_child(load("res://tools/step_split.gd").new())
		elif arg == "--stepcost":       # check: what each script costs a physics step at downtown, the Yards, the portal and in country, and a ceiling on downtown's median (tools/step_cost.gd; item 464), then quit
			Net.no_capture = true
			var stepcost: Node = load("res://tools/step_cost.gd").new()
			add_child(stepcost)
			stepcost.run(self)
		elif arg == "--buildtail":      # check: the worst single step of a square's buildings stage on Oxgate's heaviest squares (tools/build_tail.gd; Piece 7 B), then quit
			Net.no_capture = true
			var buildtail: Node = load("res://tools/build_tail.gd").new()
			add_child(buildtail)
			buildtail.run(self)
		elif arg == "--keptback":       # check: a square built, left and come back to is read from the kept city, not built again (tools/kept_back.gd; item 380), then quit
			Net.no_capture = true
			var keptback: Node = load("res://tools/kept_back.gd").new()
			add_child(keptback)
			keptback.run(self)
		elif arg == "--keepsquares":    # check: squares taken down behind a driver are kept in memory and shown from it on coming back, nothing built or read (tools/keep_squares.gd; item 381), then quit
			Net.no_capture = true
			var keepsquares: Node = load("res://tools/keep_squares.gd").new()
			add_child(keepsquares)
			keepsquares.run(self)
		elif arg == "--releasebench":   # tool: two of walaby's lag places timed in a window, fps, worst frame, cpu and gpu ms, to set a release build beside the debug copy (tools/release_bench.gd; item 368), then quit
			Net.no_capture = true
			var releasebench: Node = load("res://tools/release_bench.gd").new()
			add_child(releasebench)
			releasebench.run(self)
		elif arg == "--squarecost":     # check: one square of the new country built cold, timed piece by piece, its solids and drawn things counted against a rough square's (tools/square_cost.gd; item 361), then quit
			Net.no_capture = true
			var squarecost: Node = load("res://tools/square_cost.gd").new()
			add_child(squarecost)
			squarecost.run(self)
		elif arg == "--helistill":     # check: the helicopter parked, engine on: its instruments' panel keeps still and reads 0 (tools/heli_still.gd; item 356), then quit
			Net.no_capture = true
			var helistill: Node = load("res://tools/heli_still.gd").new()
			add_child(helistill)
			helistill.run(self)
		elif arg == "--helland" or arg.begins_with("--helland="):     # check: the helicopter set down on ground, roofs of each kind, bridges, a boat and a bus stands on them (tools/heli_land.gd; item 192), then quit
			Net.no_capture = true
			var helland: Node = load("res://tools/heli_land.gd").new()
			add_child(helland)
			helland.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--airbar" or arg.begins_with("--airbar="):     # development tool: the aircraft against the bar: a roof landing, hard landings, a crash into a building, a ditching, a guest riding (tools/airbar.gd), then quit
			Net.no_capture = true
			var airbar: Node = load("res://tools/airbar.gd").new()
			add_child(airbar)
			airbar.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg.begins_with("--airseat="):     # development tool (item 212): in a flying helicopter no key tapped puts anyone out, a held use key does, a passenger stays when the pilot leaves; host =pilot, guest =ride (tools/airseat.gd), then quit
			Net.no_capture = true
			var airseat: Node = load("res://tools/airseat.gd").new()
			add_child(airseat)
			airseat.run(self, arg.get_slice("=", 1))
		elif arg.begins_with("--cartable") and not arg.begins_with("--cartable-"):     # development tool (pool P45): every car, one table: top speed, 0 to 20, braking, grip, a lap of the runway (tools/cartable.gd), then quit; --cartable=sedan,van does only those
			Net.no_capture = true
			var cartable: Node = load("res://tools/cartable.gd").new()
			add_child(cartable)
			cartable.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg.begins_with("--vehicles"):     # development tool: the vehicles that are not cars, each put through what it is for (tools/vehicles.gd), then quit; --vehicles=jet,tank does only those
			Net.no_capture = true
			var garage: Node = load("res://tools/vehicles.gd").new()
			add_child(garage)
			garage.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--crash":      # development tool: a car run into a wall, a car and a person at 10, 20 and 40 m/s (tools/crash.gd), then quit
			var crash: Node = load("res://tools/crash.gd").new()
			add_child(crash)
			crash.run(self)
		elif arg.begins_with("--crashclasses") and not arg.begins_with("--crashclasses-"):      # development tool: every class of car into a wall, a car and a post at 10, 20 and 40 m/s, and a guest's picture of the wrecks (tools/crash_classes.gd), then quit; --crashclasses=guest on the guest
			Net.no_capture = true
			var crashes: Node = load("res://tools/crash_classes.gd").new()
			add_child(crashes)
			crashes.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--cardrops":      # development tool: every land vehicle off a kerb, a step and drops of 1.5 and 4 m, over a bump and into a wall at 5, 15 and 30 m/s (tools/car_drops.gd), then quit
			Net.no_capture = true
			var drops: Node = load("res://tools/car_drops.gd").new()
			add_child(drops)
			drops.run(self)
		elif arg == "--kerbknocks":      # development tool: every car over 104 kerb edges at 30 km/h and into a post at 50 km/h (tools/kerb_knocks.gd, item 228), then quit
			Net.no_capture = true
			var knocks: Node = load("res://tools/kerb_knocks.gd").new()
			add_child(knocks)
			knocks.run(self)
		elif arg == "--carfire" or arg.begins_with("--carfire="):      # development tool: a wrecked vehicle burns and bursts (tools/carfire.gd), then quit; --carfire=street does only the traffic driver
			var carfire: Node = load("res://tools/carfire.gd").new()
			carfire.only = arg.get_slice("=", 1) if arg.contains("=") else ""
			add_child(carfire)
			carfire.run(self)
		elif arg == "--notes":           # development tool: the fixes from the first two-player evening (tools/notes.gd), then quit
			var notes: Node = load("res://tools/notes.gd").new()
			add_child(notes)
			notes.run(self)
		elif arg == "--minimap" or arg.begins_with("--minimap-break="):   # development tool: the corner map widens with speed (tools/minimap.gd), then quit
			var widen: Node = load("res://tools/minimap.gd").new()
			add_child(widen)
			widen.run(self)
		elif arg == "--limp":            # development tool: knock down, throw and kill pedestrians; check their limp bodies, then quit
			var floppy: Node = load("res://tools/limp.gd").new()
			add_child(floppy)
			floppy.run(self)
		elif arg == "--slopes":          # development tool: check that hilly land works for buildings, cars and loose things, then quit
			var hills: Node = load("res://tools/slopes.gd").new()
			add_child(hills)
			hills.run(self)
		elif arg.begins_with("--districts"):   # development tool: one picture of each kind of district, then quit (--districts=park,woods for some)
			var guide: Node = load("res://tools/shots.gd").new()
			add_child(guide)
			var wanted: Array = guide.DISTRICTS
			if arg.contains("="):
				wanted = wanted.filter(func(v): return Array(arg.get_slice("=", 1).split(",")).any(func(w): return str(v["name"]).contains(w)))
			guide.run(self, wanted, "districts")
		elif arg == "--cars":            # development tool: pictures of cars losing parts, then quit
			var garage: Node = load("res://tools/shots.gd").new()
			add_child(garage)
			garage.cars(self)
		elif arg == "--comeback":        # check, both halves (host and guest): where a player comes back, main.come_back_at (tools/come_back.gd), then quit
			var come_back: Node = load("res://tools/come_back.gd").new()
			come_back.name = "ComeBack"          # (the same path on both machines: the guest reports to it)
			add_child(come_back)
			come_back.run(self)
		elif arg == "--spawn-spot":      # check: a spawned aircraft or long vehicle lands clear or is refused (tools/spawn_spot.gd; item 716), then quit
			var spot_tool: Node = load("res://tools/spawn_spot.gd").new()
			add_child(spot_tool)
			spot_tool.run(self)
		elif arg == "--guestspot":       # check, both halves (host and a guest): a guest asks for cars (tools/guest_spot.gd; Iteration 922), then quit
			var gspot_tool: Node = load("res://tools/guest_spot.gd").new()
			gspot_tool.name = "GuestSpot"          # (the same path on both, for the rpc)
			add_child(gspot_tool)
			gspot_tool.run(self)
		elif arg.begins_with("--fistcharge"):       # check, alone or both halves (=guest: a host waits for one): the power fist wound up (tools/fist_charge.gd), then quit
			var charge_tool: Node = load("res://tools/fist_charge.gd").new()
			charge_tool.name = "FistCharge"        # (the same path on both, for the rpc)
			add_child(charge_tool)
			charge_tool.run(self, arg.trim_prefix("--fistcharge").trim_prefix("="))
		elif arg == "--runabout-frames": # check: what the runabout costs a frame against the sedan, and that it stays upright (tools/runabout_frames.gd; item 229), then quit
			var rf_tool: Node = load("res://tools/runabout_frames.gd").new()
			add_child(rf_tool)
			rf_tool.run(self)
		elif arg == "--bus":             # check, both halves (host and guest): the bus service through three stops (tools/bus.gd; queue item 175), then quit
			var bus_tool: Node = load("res://tools/bus.gd").new()
			bus_tool.name = "BusCheck"           # (the same path on both machines: the guest reports to it)
			add_child(bus_tool)
			bus_tool.run(self)
		elif arg == "--wreck":           # check: traffic goes round a wreck in its lane, or waits short of it (tools/wreck.gd), then quit
			var wreck_tool: Node = load("res://tools/wreck.gd").new()
			add_child(wreck_tool)
			wreck_tool.run(self)
		elif arg == "--traffic":         # development tool: watch traffic at a junction (stops, speeds, crashes), then quit
			var watcher: Node = load("res://tools/traffic.gd").new()
			add_child(watcher)
			watcher.run(self)
		elif arg.begins_with("--clothes"):     # check: the people's clothes by place, hour, job and weather (tools/clothes.gd; mods/base/people/clothes.json); with a window, pictures of a crowd in four places; then quit
			var clothes_tool: Node = load("res://tools/clothes.gd").new()
			add_child(clothes_tool)
			clothes_tool.run(self)
		elif arg == "--walknet":         # check: item 292, do the walkers' pavements join up? the whole map's network counted into groups (tools/walk_net.gd), then quit
			var walk_net_tool: Node = load("res://tools/walk_net.gd").new()
			add_child(walk_net_tool)
			walk_net_tool.run(self)
		elif arg.begins_with("--errands") and arg != "--errands-break":   # check: item 292, people on foot watched five minutes: do they go somewhere (tools/errands.gd; =guest, the guest's half), then quit
			var errands_tool: Node = load("res://tools/errands.gd").new()
			add_child(errands_tool)
			errands_tool.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--crowd":           # development tool: step pedestrians and traffic up to their maximums and measure, then quit
			var counter: Node = load("res://tools/crowd.gd").new()
			add_child(counter)
			counter.run(self)
		elif arg == "--roam":            # check: item 400, the robot player roams at random from a seed and logs where it got stuck (tools/roam.gd), then quit
			var roamer: Node = load("res://tools/roam.gd").new()
			add_child(roamer)
			roamer.run(self)
		elif arg.begins_with("--walkabout"):     # development tool: the people as a player meets them (tools/walkabout.gd; =crowd, =guest), then quit
			Net.no_capture = true
			var walker_tool: Node = load("res://tools/walkabout.gd").new()
			add_child(walker_tool)
			walker_tool.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--street":          # development tool: pictures of street things (benches, bins, shelters...), then quit
			var surveyor: Node = load("res://tools/shots.gd").new()
			add_child(surveyor)
			surveyor.street(self)
		elif arg == "--gore":            # development tool: pictures of limbs coming off, then quit
			var butcher: Node = load("res://tools/shots.gd").new()
			add_child(butcher)
			butcher.gore(self)
		elif arg.begins_with("--radio") and not arg.begins_with("--radio-volume"):      # development tool: sit in a car and listen to each station in turn (--radio=SECONDS each)
			var listener: Node = load("res://tools/radio.gd").new()
			if arg.contains("="):
				listener.each = float(arg.get_slice("=", 1))
			add_child(listener)
			listener.run(self)
		elif arg.begins_with("--preview"):   # development tool: save what the game builds as scenes to look at in the editor (see tools/preview.gd)
			var saver: Node = load("res://tools/preview.gd").new()
			add_child(saver)
			saver.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--flight":          # development tool: an aircraft taken off, climbed, turned, stalled, glided and landed (see tools/flight.gd)
			var pilot: Node = load("res://tools/flight.gd").new()
			add_child(pilot)
			pilot.run(self)
		elif arg == "--brakes":          # development tool: how long and how far each vehicle takes to stop (see tools/brakes.gd)
			var tester: Node = load("res://tools/brakes.gd").new()
			add_child(tester)
			tester.run(self)
		elif arg == "--photo":           # test: photo mode, the HUD hidden and a picture saved (see tools/photo.gd)
			var photo_test: Node = load("res://tools/photo.gd").new()
			add_child(photo_test)
			photo_test.run(self)
		elif arg == "--hudfocus" or arg == "--hudfocus-host":        # test: the bottom row of the HUD only while relevant, alone or a guest's (see tools/hudfocus.gd)
			var focus_test: Node = load("res://tools/hudfocus.gd").new()
			add_child(focus_test)
			focus_test.run(self)
		elif arg == "--weaponsfit":     # test: the on-foot weapons row fits the screen, item 701 (see tools/weaponsfit.gd)
			var fit_test: Node = load("res://tools/weaponsfit.gd").new()
			add_child(fit_test)
			fit_test.run(self)
		elif arg == "--hudbars":     # test: the player's and the vehicle's bars hide themselves, item 457 (see tools/hudbars.gd)
			var bars_test: Node = load("res://tools/hudbars.gd").new()
			add_child(bars_test)
			bars_test.run(self)
		elif arg == "--drivehud" or arg == "--drivehud-host":     # test: the driving HUD, alone or both halves with a guest (see tools/drivehud.gd)
			var dash: Node = load("res://tools/drivehud.gd").new()
			add_child(dash)
			dash.run(self)
		elif arg == "--playinfo" or arg.begins_with("--playinfo-break="):     # test: the F3 line and the play log (see tools/playinfo.gd)
			if get_node_or_null("PlayInfoTest") != null:
				continue          # (item 408: --playinfo with a --playinfo-break= started two, whose F3 presses cancelled out)
			Net.no_capture = true
			var teller: Node = load("res://tools/playinfo.gd").new()
			teller.name = "PlayInfoTest"
			add_child(teller)
			teller.run(self)
		elif arg == "--handbrake":       # test: the handbrake swings a car's tail out, and lets go (see tools/handbrake.gd)
			var puller: Node = load("res://tools/handbrake.gd").new()
			add_child(puller)
			puller.run(self)
		elif arg == "--ads" or arg == "--ads=guest":        # check, both halves: ad spaces, the same picture on host and guest, a mod's poster, none in a road (tools/ads.gd; item 330)
			var adder: Node = load("res://tools/ads.gd").new()
			add_child(adder)
			adder.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--bus-street" or arg == "--bus-street=guest":    # check, both halves: a placed bus line runs a street from end to end, waits at a shut crossing, the same on a guest (tools/bus_street.gd; item 798)
			var street: Node = load("res://tools/bus_street.gd").new()
			add_child(street)
			street.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--crossing" or arg == "--crossing=guest":    # check, both halves: cars and people wait at a railroad crossing, the same on a guest (tools/crossing.gd; item 789)
			var crosser: Node = load("res://tools/crossing.gd").new()
			add_child(crosser)
			crosser.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--calendar" or arg == "--calendar=guest":    # check, both halves: the game's date from the day count, the same on a guest (tools/calendar.gd; item 426)
			var dater: Node = load("res://tools/calendar.gd").new()
			add_child(dater)
			dater.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--livery" or arg == "--livery=guest":        # test: a company's livery on a van, the same on a guest (see tools/livery.gd; item 278)
			var dresser: Node = load("res://tools/livery.gd").new()
			add_child(dresser)
			dresser.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--stopping" or arg == "--stopping=guest":    # test: S and the left trigger stop a car briskly, host and guest (see tools/stopping.gd)
			Net.no_capture = true
			var stopper: Node = load("res://tools/stopping.gd").new()
			add_child(stopper)
			stopper.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--wheelie" or arg == "--wheelie=guest":      # test: a bike's wheelie key and its eased lean, and a guest's wheelie (see tools/wheelie.gd)
			Net.no_capture = true
			var lifter: Node = load("res://tools/wheelie.gd").new()
			add_child(lifter)
			lifter.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--roll":            # test: cars ride flat, and roll only on a hard hit (see tools/roll.gd)
			var roller: Node = load("res://tools/roll.gd").new()
			add_child(roller)
			roller.run(self)
		elif arg == "--steerfeel":       # test: the steering is not jerky, on a key or a stick, at walking pace and at 30 m/s (see tools/steer_feel.gd)
			var steerer: Node = load("res://tools/steer_feel.gd").new()
			add_child(steerer)
			steerer.run(self, "--steerfeel-break" in OS.get_cmdline_user_args())
		elif arg == "--camwall":         # test: the third-person camera never starts inside a wall (see tools/cam_wall.gd)
			var camwall: Node = load("res://tools/cam_wall.gd").new()
			add_child(camwall)
			camwall.run(self)
		elif arg == "--padfeel":         # test: sticks and triggers in proportion, the wheels follow the stick, the rumble and the light bar (see tools/pad_feel.gd)
			var feeler: Node = load("res://tools/pad_feel.gd").new()
			add_child(feeler)
			feeler.run(self)
		elif arg == "--carsound":        # development tool: drive each vehicle through idle, full throttle, braking, a slide, the horn and crashes, to listen (see tools/carsound.gd)
			var ear: Node = load("res://tools/carsound.gd").new()
			add_child(ear)
			ear.run(self)
		elif arg == "--fight":           # development tool: fighting by hand (moves, the guard, lock-on), on a stage of its own, then quit
			var fight_tool: Node = load("res://tools/fight.gd").new()
			add_child(fight_tool)
			fight_tool.run(self)
		elif arg == "--footing":         # development tool: crouching, falls and stamina, tried on a stage of its own, then quit
			var footing_tool: Node = load("res://tools/footing.gd").new()
			add_child(footing_tool)
			footing_tool.run(self)
		elif arg == "--harm":            # development tool: what falls (onto ground and into water), drowning and a car's burst do to a player, against the bar (tools/harm.gd), then quit
			var harm_tool: Node = load("res://tools/harm.gd").new()
			add_child(harm_tool)
			harm_tool.run(self)
		elif arg == "--swim":            # development tool: swimming, diving, breath and drowning, tried in the map's own sea, then quit
			var swimmer_tool: Node = load("res://tools/swim.gd").new()
			add_child(swimmer_tool)
			swimmer_tool.run(self)
		elif arg == "--boatdam":         # development tool: boats and swimmers at the mill's dam on the Wend, the pool held behind it (tools/boat_dam.gd; with --map=base:region), then quit
			var boatdam_tool: Node = load("res://tools/boat_dam.gd").new()
			add_child(boatdam_tool)
			boatdam_tool.run(self)
		elif arg == "--boathead":        # check, both halves: a guest who drives a boat keeps their head, drawn on both machines in every view (tools/boat_head.gd; with --map=base:region), then quit
			var boathead_tool: Node = load("res://tools/boat_head.gd").new()
			add_child(boathead_tool)
			boathead_tool.run(self)
		elif arg == "--dry":             # check: water by place, a station's box and a bore under the river dry, the river over it water, a car in the canal as before (tools/dry.gd; item 354; the host with --map=base:region), then quit
			var dry_tool: Node = load("res://tools/dry.gd").new()
			add_child(dry_tool)
			dry_tool.run(self)
		elif arg == "--gorge":           # development tool, both halves: Oxgate's gorge at Main: the cut land, a walk into the river, a fall off the bridge, out at the park and up the bank, a guest (tools/oxgate_gorge.gd; the host with --map=base:region), then quit
			var gorge_tool: Node = load("res://tools/oxgate_gorge.gd").new()
			add_child(gorge_tool)
			gorge_tool.run(self)
		elif arg == "--waterbar":        # development tool, both halves: swimming, diving and drowning in the region's own waters (the Wend, the Sump, the mill's race), a car sunk with its driver, a guest in the pool (tools/water_bar.gd; the host with --map=base:region), then quit
			var waterbar_tool: Node = load("res://tools/water_bar.gd").new()
			add_child(waterbar_tool)
			waterbar_tool.run(self)
		elif arg == "--gorgeguest":      # check, both halves (host and a guest): Oxgate's gorge at Main and Main Street's bridge on a guest's screen (tools/gorge_guest.gd; with --map=base:region), then quit
			var gorge_g_tool: Node = load("res://tools/gorge_guest.gd").new()
			add_child(gorge_g_tool)
			gorge_g_tool.run(self)
		elif arg == "--townguest":       # check, both halves (host and a guest): Oxgate's painted town squares on a guest's screen (tools/town_guest.gd; Windows 727 and 731's owed half; with --map=base:region), then quit
			var town_g_tool: Node = load("res://tools/town_guest.gd").new()
			add_child(town_g_tool)
			town_g_tool.run(self)
		elif arg == "--oxtownguest":     # check, both halves (host and a guest): Oxgate's strip, mall, hospital, medical offices and clinic on a guest's screen: the painted models, lit windows, a door walked in at, a car through the lots (tools/oxgate_town_guest.gd; with --map=base:region), then quit
			var oxtg_tool: Node = load("res://tools/oxgate_town_guest.gd").new()
			add_child(oxtg_tool)
			oxtg_tool.run(self)
		elif arg == "--oxwaterguest":    # check, both halves (host and a guest): Oxgate's open water on a guest's screen (tools/oxwater_guest.gd; Iteration 935's owed half; with --map=base:region), then quit
			var oxwg_tool: Node = load("res://tools/oxwater_guest.gd").new()
			add_child(oxwg_tool)
			oxwg_tool.run(self)
		elif arg == "--opening":         # check: how wide the water is open between a bridge's real columns (tools/bridge_opening.gd; with --map=base:region), then quit
			var opening_tool: Node = load("res://tools/bridge_opening.gd").new()
			add_child(opening_tool)
			opening_tool.run(self)
		elif arg == "--farwater":        # check: an earthwork's water seen from far off, read from what the far view built (tools/far_water.gd; with --map=base:region), then quit
			var farwater_tool: Node = load("res://tools/far_water.gd").new()
			add_child(farwater_tool)
			farwater_tool.run(self)
		elif arg == "--bigriver":        # check: Oxgate's big river, played: the land, the banks, a boat up from the gorge and back, swimmers out, a walk up the steepest bank (tools/oxgate_bigriver.gd; with --map=base:region), then quit
			var bigriver_tool: Node = load("res://tools/oxgate_bigriver.gd").new()
			add_child(bigriver_tool)
			bigriver_tool.run(self)
		elif arg == "--oxwater":         # check: Oxgate's open water, piece 1, played: the land, the far view, a boat from the launch to the main river and back, swimmers out, a car down the ramp (tools/oxgate_water.gd; with --map=base:region), then quit
			var oxwater_tool: Node = load("res://tools/oxgate_water.gd").new()
			add_child(oxwater_tool)
			oxwater_tool.run(self)
		elif arg == "--oxarm":           # check: Oxgate's smaller arm of water as far as it is dug, played: no reef, the banks, a boat up it and back, swimmers out (tools/oxgate_arm.gd; with --map=base:region), then quit
			var oxarm_tool: Node = load("res://tools/oxgate_arm.gd").new()
			add_child(oxarm_tool)
			oxarm_tool.run(self)
		elif arg == "--oxarmguest":      # check, both halves (host and a guest): the smaller arm on a guest's screen: the same ground, a boat of the guest's up it and back, a stair out, the closed roads (tools/oxgate_arm_guest.gd; with --map=base:region), then quit
			var oxag_tool: Node = load("res://tools/oxgate_arm_guest.gd").new()
			add_child(oxag_tool)
			oxag_tool.run(self)
		elif arg == "--boat":            # development tool, both halves: the motorboat floats, goes, stays off the bank, stops on a shoal, and a guest's is where the host says (tools/boat.gd)
			var boat_tool: Node = load("res://tools/boat.gd").new()
			add_child(boat_tool)
			boat_tool.run(self)
		elif arg.begins_with("--navcheck"):   # development tool: wakes blocks one at a time so that Godot's route-finding warnings land under the block that caused them (--navcheck, or --navcheck=x,y for the cells round one), then quit
			var nav_tool: Node = load("res://tools/navcheck.gd").new()
			add_child(nav_tool)
			nav_tool.run(self, arg.get_slice("=", 1) if "=" in arg else "")
		elif arg == "--uplands":         # development tool: the uplands checked (summit, roads, the reservoir and its dam, the mast, a car up the moor road) and photographed, then quit (see tools/uplands.gd)
			var uplands_tool: Node = load("res://tools/uplands.gd").new()
			add_child(uplands_tool)
			uplands_tool.run(self)
		elif arg == "--blockscene":      # development tool: blocks that are Godot scenes, checked on the police station and photographed, then quit (see tools/blockscene.gd)
			var scene_tool: Node = load("res://tools/blockscene.gd").new()
			add_child(scene_tool)
			scene_tool.run(self)
		elif arg == "--arrive":          # development tool: a player put somewhere far away (a respawn, a guest joining): how long the frames are while the blocks there are built, then quit
			var arrive_tool: Node = load("res://tools/arrive.gd").new()
			add_child(arrive_tool)
			arrive_tool.run(self)
		elif arg == "--kerbstep":        # check: a walker sent across a road at a crossing gets up the far kerb, no twitch at its foot (tools/kerb_step.gd; item 388), then quit
			var kerbstep_tool: Node = load("res://tools/kerb_step.gd").new()
			add_child(kerbstep_tool)
			kerbstep_tool.run(self)
		elif arg == "--stepover":        # check: low things are stepped over without a jump, a wall still stops (tools/step_over.gd; item 171), then quit
			var stepover_tool: Node = load("res://tools/step_over.gd").new()
			add_child(stepover_tool)
			stepover_tool.run(self)
		elif arg == "--footsteps":       # check: a step for each surface, walking, running, landing, and on a guest (tools/footsteps.gd; pool P91), then quit
			var footsteps_tool: Node = load("res://tools/footsteps.gd").new()
			add_child(footsteps_tool)
			footsteps_tool.run(self)
		elif arg == "--foley":           # check: the foley's hooks (card S01: a round meeting a surface...), counted with no screen, and on a guest (tools/foley.gd), then quit
			var foley_tool: Node = load("res://tools/foley.gd").new()
			add_child(foley_tool)
			foley_tool.run(self)
		elif arg == "--pavementbell":    # check: item 289, downtown's pavements walked past ten shopfronts: no shop bell, no ringing step (tools/pavement_bell.gd), then quit
			var pavement_bell_tool: Node = load("res://tools/pavement_bell.gd").new()
			add_child(pavement_bell_tool)
			pavement_bell_tool.run(self)
		elif arg == "--onfoot":          # development tool: what a player can do on foot (climbing), on a course built for it, then quit
			var walker_tool: Node = load("res://tools/onfoot.gd").new()
			add_child(walker_tool)
			walker_tool.run(self)
		elif arg == "--skate":           # development tool: riding a board (core/skate.gd), on a course built for it, then quit
			var skate_tool: Node = load("res://tools/skate.gd").new()
			add_child(skate_tool)
			skate_tool.run(self)
		elif arg == "--worldkeeps" or arg.begins_with("--worldkeeps="):   # check, three copies (tools/world_keeps.py): a world saved and read back keeps the day's play (tools/world_keeps.gd; pool P32)
			var keeps_tool: Node = load("res://tools/world_keeps.gd").new()
			add_child(keeps_tool)
			keeps_tool.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--storm" or arg.begins_with("--storm="):   # check, copies by tools/storm.py: a storm kept in a saved world and joined mid-storm (tools/storm.gd; weather WS9)
			Net.no_capture = true
			var storm_tool: Node = load("res://tools/storm.gd").new()
			add_child(storm_tool)
			storm_tool.run(self, arg.get_slice("=", 1) if arg.contains("=") else "")
		elif arg == "--savecompat":      # check: worlds saved by older builds read in this one (tools/save_compat.gd; core/world_save.gd's version rules; pool P47)
			var compat_tool: Node = load("res://tools/save_compat.gd").new()
			add_child(compat_tool)
			compat_tool.run(self)
		elif arg == "--churn":           # check: guests joining and leaving, twenty in ten minutes, the host with guests it starts itself (tools/churn.gd; pool P46), then quit
			var churn_tool: Node = load("res://tools/churn.gd").new()
			add_child(churn_tool)
			churn_tool.run(self)
		elif arg == "--rejoin":          # check: a guest drops out in the middle of something and comes back, the host with guests it starts itself (tools/rejoin.gd), then quit
			var rejoin_tool: Node = load("res://tools/rejoin.gd").new()
			add_child(rejoin_tool)
			rejoin_tool.run(self)
		elif arg == "--world":           # check, both halves (host and guest): the world file and the player's mark (tools/world.gd; core/world_save.gd)
			var world_tool: Node = load("res://tools/world.gd").new()
			add_child(world_tool)
			world_tool.run(self)
		elif arg == "--home":            # check, both halves (host and guest): player homes H3, taken and kept (tools/home.gd; core/home.gd)
			var home_tool: Node = load("res://tools/home.gd").new()
			home_tool.name = "HomeCheck"         # (the same path on both machines: the guest reports to it)
			add_child(home_tool)
			home_tool.run(self)
		elif arg == "--watchdog":        # check: the stall watchdog writes the last 200 lines when a frame takes over 10 s, and Copy log (tools/watchdog.gd; item 190), then quit
			var watchdog_tool: Node = load("res://tools/watchdog.gd").new()
			add_child(watchdog_tool)
			watchdog_tool.run(self)
		elif arg == "--lagrec" or arg == "--lagrecaboard":          # (--lagrecaboard: L14 alone, on the lines tool's map, item 397) check: the lag recorder writes a forced hitch and a forced slow second, nothing in calm play, at a small cost (tools/lag_recorder.gd; item 245), then quit
			var lagrec_tool: Node = load("res://tools/lag_recorder.gd").new()
			add_child(lagrec_tool)
			lagrec_tool.run(self)
		elif arg == "--deathhang":       # check: a guest dies every way and comes back at its cottage, and neither game stalls (tools/death_hang.gd; item 190), then quit
			var death_hang_tool: Node = load("res://tools/death_hang.gd").new()
			death_hang_tool.name = "DeathHangCheck"    # (the same path on both machines: the guest reports to it)
			add_child(death_hang_tool)
			death_hang_tool.run(self)
		elif arg == "--homelife":        # check: homes on the map played end to end, the host with a guest it starts itself (tools/home_life.gd; pool P31), then quit
			var home_life_tool: Node = load("res://tools/home_life.gd").new()
			home_life_tool.name = "HomeLifeCheck"    # (the same path on both machines: the guest reports to it)
			add_child(home_life_tool)
			home_life_tool.run(self)
		elif arg == "--trylist" or arg == "--trylist-break":   # check: NOW.md's list "For walaby to try" says true things (tools/try_list.gd), then quit
			var try_tool: Node = load("res://tools/try_list.gd").new()
			add_child(try_tool)
			try_tool.run(self)
		elif arg == "--homesmap":        # check: the player homes on the real map (tools/homes_map.gd; tools/make_region.py HOME_PLOTS), then quit
			var homes_map_tool: Node = load("res://tools/homes_map.gd").new()
			add_child(homes_map_tool)
			homes_map_tool.run(self)
		elif arg == "--troll":           # check: a hostile guest (pool P10), the host with a guest it starts itself that sends every request with garbage (tools/troll.gd), then quit
			var troll_tool: Node = load("res://tools/troll.gd").new()
			troll_tool.name = "TrollCheck"         # (the same path on both machines: the guest reports to it)
			add_child(troll_tool)
			troll_tool.run(self)
		elif arg == "--sluice":          # check: the mill's sluice lever (item 107), the host with two guests it starts itself (tools/sluice.gd; core/sluice.gd), then quit
			var sluice_tool: Node = load("res://tools/sluice.gd").new()
			sluice_tool.name = "SluiceCheck"         # (the same path on every machine: the guests report to it)
			add_child(sluice_tool)
			sluice_tool.run(self)
		elif arg == "--milldrive":       # check: the mill's drive (item 154), the host with a guest it starts itself (tools/mill_drive.gd; core/blocks/mill_drive.gd), then quit
			var drive_tool: Node = load("res://tools/mill_drive.gd").new()
			drive_tool.name = "MillDriveCheck"       # (the same path on both machines: the guest reports to it)
			add_child(drive_tool)
			drive_tool.run(self)
		elif arg == "--quarrydrive":     # check: the quarry's machines (P55), the host with a guest it starts itself (tools/quarry_drive.gd; core/blocks/quarry_drive.gd), then quit
			var qdrive_tool: Node = load("res://tools/quarry_drive.gd").new()
			qdrive_tool.name = "QuarryDriveCheck"    # (the same path on both machines: the guest reports to it)
			add_child(qdrive_tool)
			qdrive_tool.run(self)
		elif arg == "--sit":             # check, both halves (host and guest): sitting, objects job 2 (tools/sit.gd; core/seats.gd)
			var sit_tool: Node = load("res://tools/sit.gd").new()
			sit_tool.name = "SitCheck"               # (the same path on both machines: the guest reports to it)
			add_child(sit_tool)
			sit_tool.run(self)
		elif arg == "--pickupcab":       # check: the pickup's cab inside, drawn up close, and its own steering wheel (tools/pickup_cab.gd; item 281)
			var cab_tool: Node = load("res://tools/pickup_cab.gd").new()
			add_child(cab_tool)
			cab_tool.run(self)
		elif arg == "--busdoor":         # check: the bus's passenger doors ride, its driver's door drives, its routes on the map (tools/busdoor.gd; item 230)
			var busdoor_tool: Node = load("res://tools/busdoor.gd").new()
			busdoor_tool.name = "BusDoorCheck"      # (the same path on both machines: the guest reports to it)
			add_child(busdoor_tool)
			busdoor_tool.run(self)
		elif arg == "--guestsees":       # check, both halves: ten things the host does, each seen the same by a guest within a second (tools/guest_sees.gd; pool P99)
			Net.no_capture = true
			var guestsees_tool: Node = load("res://tools/guest_sees.gd").new()
			guestsees_tool.name = "GuestSeesCheck"  # (the same path on both machines: the guest reports to it)
			add_child(guestsees_tool)
			guestsees_tool.run(self)
		elif arg == "--netinterest":     # check, both halves: a guest is sent only the people near it (tools/net_interest.gd; item 446, docs/people.md Job 13)
			Net.no_capture = true
			var netinterest_tool: Node = load("res://tools/net_interest.gd").new()
			netinterest_tool.name = "NetInterestCheck"  # (the same path on both machines: the guest reports to it)
			add_child(netinterest_tool)
			netinterest_tool.run(self)
		elif arg == "--offers":          # check: one offer at a time, objects job 5 (tools/offers.gd; core/offers.gd)
			var offers_tool: Node = load("res://tools/offers.gd").new()
			add_child(offers_tool)
			offers_tool.run(self)
		elif arg == "--standspot":       # check: getting up from a seat never stands you past a wall (tools/stand_spot.gd; core/seats.gd, item 677)
			var standspot_tool: Node = load("res://tools/stand_spot.gd").new()
			add_child(standspot_tool)
			standspot_tool.run(self)
		elif arg == "--sitpeople":       # check, both halves (host and guest): people sit, objects job 4 (tools/sit_people.gd; core/npc.gd, core/seats.gd)
			var sitp_tool: Node = load("res://tools/sit_people.gd").new()
			sitp_tool.name = "SitPeopleCheck"        # (the same path on both machines: the guest reports to it)
			add_child(sitp_tool)
			sitp_tool.run(self)
		elif arg == "--bedchest":        # check, both halves (host and guest): player homes H6 and H8, the bed and the chest (tools/bed_chest.gd; core/home_bed.gd, core/home_chest.gd)
			var bedchest_tool: Node = load("res://tools/bed_chest.gd").new()
			bedchest_tool.name = "BedChestCheck"     # (the same path on both machines: the guest reports to it)
			add_child(bedchest_tool)
			bedchest_tool.run(self)
		elif arg == "--stairbed":        # check, both halves (host and guest): item 337, feet on stairs and lying in bed (tools/stair_bed.gd; core/figure.gd plant, core/home_bed.gd bed_pose)
			var stairbed_tool: Node = load("res://tools/stair_bed.gd").new()
			stairbed_tool.name = "StairBedCheck"     # (the same path on both machines: the guest reports to it)
			add_child(stairbed_tool)
			stairbed_tool.run(self)
		elif arg == "--freight":         # check, both halves (host and guest): item 790, a freight train on open ground that stops across a road (tools/freight.gd; core/freight.gd)
			var freight_tool: Node = load("res://tools/freight.gd").new()
			freight_tool.name = "FreightCheck"       # (the same path on both machines: the guest reports to it)
			add_child(freight_tool)
			freight_tool.run(self)
		elif arg == "--bikeboat":        # check, both halves (host and guest): a bike asked for on a boat's deck is made and stands there (tools/bike_boat.gd)
			var bb_tool: Node = load("res://tools/bike_boat.gd").new()
			bb_tool.name = "BikeBoatCheck"           # (the same path on both machines: the guest reports to it)
			add_child(bb_tool)
			bb_tool.run(self)
		elif arg == "--houseboatprop":   # check, host only: a prop frozen on the houseboat deck sails with it (item 680; tools/houseboat_prop.gd)
			var hbp_tool: Node = load("res://tools/houseboat_prop.gd").new()
			add_child(hbp_tool)
			hbp_tool.run(self)
		elif arg == "--houseboat":       # check, both halves (host and guest): player homes H10, the houseboat that moves (tools/houseboat.gd; core/home_hull.gd)
			var houseboat_tool: Node = load("res://tools/houseboat.gd").new()
			houseboat_tool.name = "HouseboatCheck"   # (the same path on both machines: the guest reports to it)
			add_child(houseboat_tool)
			houseboat_tool.run(self)
		elif arg == "--berth":           # check, both halves (host and guest): player homes H7, the berth (tools/home_berth.gd; core/home_berth.gd)
			var berth_tool: Node = load("res://tools/home_berth.gd").new()
			berth_tool.name = "BerthCheck"           # (the same path on both machines: the guest reports to it)
			add_child(berth_tool)
			berth_tool.run(self)
		elif arg == "--fitting":         # check, both halves (host and guest): a shop's fitting room and a hairdresser's chair (tools/fitting.gd; core/wardrobe.gd; item 792)
			var fitting_tool: Node = load("res://tools/fitting.gd").new()
			fitting_tool.name = "FittingCheck"       # (the same path on both machines: the guest reports to it)
			add_child(fitting_tool)
			fitting_tool.run(self)
		elif arg == "--wardrobe":        # check, both halves (host and guest): player homes H5, the wardrobe (tools/wardrobe.gd; core/wardrobe.gd)
			var wardrobe_tool: Node = load("res://tools/wardrobe.gd").new()
			wardrobe_tool.name = "WardrobeCheck"     # (the same path on both machines: the guest reports to it)
			add_child(wardrobe_tool)
			wardrobe_tool.run(self)
		elif arg == "--mod":             # check: a modder's first hour, the example mod and a scratch one, data only (tools/mod.py starts it; tools/mod_check.gd)
			var mod_tool: Node = load("res://tools/mod_check.gd").new()
			mod_tool.name = "ModCheck"
			add_child(mod_tool)
			mod_tool.run(self)
		elif arg == "--shophours":       # check, both halves (host and guest): the people's day T5, shops and the pub open and shut (tools/shop_hours.gd; core/hours_keeper.gd)
			var shop_tool: Node = load("res://tools/shop_hours.gd").new()
			shop_tool.name = "ShopHoursCheck"    # (the same path on both machines: the guest reports to it)
			add_child(shop_tool)
			shop_tool.run(self)
		elif arg == "--tall-lift":       # check, both halves (host and guest): item 797, the tall outdoor lift that comes when called (tools/tall_lift.gd)
			var tall_lift_tool: Node = load("res://tools/tall_lift.gd").new()
			tall_lift_tool.name = "TallLiftCheck"     # (the same path on both machines: the lift's shared run and the guest's reports)
			add_child(tall_lift_tool)
			tall_lift_tool.run(self)
		elif arg == "--lobby":           # check, both halves (host and guest): item 793, a Main Street's trades' hours and an office lobby's board and lift (tools/lobby.gd)
			var lobby_tool: Node = load("res://tools/lobby.gd").new()
			lobby_tool.name = "LobbyCheck"       # (the same path on both machines: the guest reports to it, and the lift's press goes to the host's)
			add_child(lobby_tool)
			lobby_tool.run(self)
		elif arg == "--homedoor":        # check, both halves (host and guest): player homes H4, the door, the inside and the truce (tools/home_door.gd; core/home.gd)
			var door_tool: Node = load("res://tools/home_door.gd").new()
			door_tool.name = "HomeDoorCheck"     # (the same path on both machines: the guest reports to it)
			add_child(door_tool)
			door_tool.run(self)
		elif arg == "--bugreport":       # development tool, both halves (host and guest): bug reports, cleaned, limited and kept on the host only (tools/bug_report.gd), then quit
			var bug_tool: Node = load("res://tools/bug_report.gd").new()
			add_child(bug_tool)
			bug_tool.run(self)
		elif arg == "--ridestride":      # check: people on a moving train walk at the car's pace, not the world's (item 173; tools/ride_stride.gd; core/figure.gd stride())
			var ride_stride: Node = load("res://tools/ride_stride.gd").new()
			add_child(ride_stride)
			ride_stride.run(self)
		elif arg == "--trainwalk":       # check: a train you can see out of and walk through, car to car at 30 m/s (item 174; tools/train_walk.gd; core/trains.gd)
			var train_walk: Node = load("res://tools/train_walk.gd").new()
			add_child(train_walk)
			train_walk.run(self)
		elif arg == "--aboardleave":     # check, both halves (host and guest): a teleport or a respawn leaves nobody aboard a running car (item 463; tools/aboard_leave.gd)
			var aboard_leave_tool: Node = load("res://tools/aboard_leave.gd").new()
			add_child(aboard_leave_tool)
			aboard_leave_tool.run(self)
		elif arg == "--aboard":          # check, both halves (host and guest): a player kept in a moving thing's own space, the metro's L6 (tools/aboard.gd; core/aboard.gd)
			var aboard_tool: Node = load("res://tools/aboard.gd").new()
			add_child(aboard_tool)
			aboard_tool.run(self)
		elif arg == "--metropolice":     # check, the host: police on the metro, bodies carried by the car, the stair, the platform met (item 225; tools/metro_police.gd)
			var metro_police: Node = load("res://tools/metro_police.gd").new()
			add_child(metro_police)
			metro_police.run(self)
		elif arg == "--trainthrough":    # check, both halves (host and guest): walking from car to car of a real train on its sharpest bend (item 224; tools/train_through.gd)
			var train_through: Node = load("res://tools/train_through.gd").new()
			add_child(train_through)
			train_through.run(self)
		elif arg == "--debughelp":       # check, both halves (host and guest): the debug menu's helpers for playing a test (item 294; tools/debug_helpers.gd), then quit
			var debug_help: Node = load("res://tools/debug_helpers.gd").new()
			add_child(debug_help)
			debug_help.run(self)
		elif arg == "--stillguest":      # check, both halves (host and guest): a guest standing still is drawn standing still, on foot and in a metro car (item 211; tools/still_guest.gd)
			var still_guest: Node = load("res://tools/still_guest.gd").new()
			add_child(still_guest)
			still_guest.run(self)
		elif arg == "--skatenet":        # development tool, both halves (host and guest) of tools/test.ps1's board scenario: what a guest sees of a board
			var skate_net: Node = load("res://tools/skate_net.gd").new()
			add_child(skate_net)
			skate_net.run(self)
		elif arg == "--dress":    # check, both halves (host and guest) of tools/dress.py: a block's dress from its district, the same on both (tools/dress.gd; core/districts.gd, dress())
			var dress_check: Node = load("res://tools/dress.gd").new()
			add_child(dress_check)
			dress_check.run(self)
		elif arg == "--districtlook":    # check, both halves (host and guest) of tools/districts.py: districts read, and both name the same look for every piece of way (tools/district_look.gd; core/districts.gd)
			var district_look: Node = load("res://tools/district_look.gd").new()
			add_child(district_look)
			district_look.run(self)
		elif arg == "--streetlooks":     # development tool, windowed: each district's street look laid on one avenue, a picture of each (tools/street_looks.gd)
			var street_looks: Node = load("res://tools/street_looks.gd").new()
			add_child(street_looks)
			street_looks.run(self)
		elif arg == "--takecar":         # development tool: take moving traffic cars and cars with blocked doors from their drivers, then quit
			var thief: Node = load("res://tools/takecar.gd").new()
			add_child(thief)
			thief.run(self)
		elif arg == "--lyingroad":       # check, host and guest: traffic stops for somebody lying in the road, and driving over them hurts them (tools/lying_road.gd; NAM-91), then quit
			var lying_road: Node = load("res://tools/lying_road.gd").new()
			add_child(lying_road)
			lying_road.run(self)
		elif arg == "--bodyshapes":      # check, both halves (host and guest): nobody's drawn body is worked out while the game stands still for it (tools/body_shapes.gd; with --draw-bodies)
			var body_shapes: Node = load("res://tools/body_shapes.gd").new()
			add_child(body_shapes)
			body_shapes.run(self)
		elif arg == "--beams":           # check, both halves (host and guest): one car's broken headlamp darkens no other car, and no mesh is read back from the card for each car (tools/beams.gd)
			var beams: Node = load("res://tools/beams.gd").new()
			add_child(beams)
			beams.run(self)
		elif arg == "--shaderplaces":    # check, both halves (host and guest): the engine's places for per-instance shader values do not run out in Oxgate (tools/shader_places.gd; with --map=base:region)
			var shader_places: Node = load("res://tools/shader_places.gd").new()
			add_child(shader_places)
			shader_places.run(self)
		elif arg == "--precision":       # measure, both halves (host and guest): does anything shake or drift far from the map's middle (tools/precision.gd)
			var precision: Node = load("res://tools/precision.gd").new()
			add_child(precision)
			precision.run(self)
		elif arg == "--parkedtheft":    # development tool (item 640): taking a parked car is a crime if seen, then quit
			var pt: Node = load("res://tools/parkedtheft.gd").new()
			pt.name = "ParkedTheft"                # (the same path on both, for the guest's report)
			add_child(pt)
			pt.run(self)
		elif arg == "--lagtest":         # development tool, the guest's half of tools/lag.ps1: time how soon its own car answers the controls
			var timer: Node = load("res://tools/lag.gd").new()
			add_child(timer)
			timer.run(self)
		elif arg == "--stage":           # development tool, the host's half of tools/pair.ps1: act out a list of steps for a guest to watch
			var actor: Node = load("res://tools/pair.gd").new()
			add_child(actor)
			actor.stage(self)
		elif arg == "--watch":           # ...and the guest's half: photograph and measure what this machine is shown, then quit
			var watcher: Node = load("res://tools/pair.gd").new()
			add_child(watcher)
			watcher.watch(self)
		elif arg == "--drivers":         # development tool: pictures of each vehicle with someone at the wheel, then quit
			var garage: Node = load("res://tools/shots.gd").new()
			add_child(garage)
			garage.drivers(self)
		elif arg == "--weapons":         # development tool: pictures of the player holding each weapon, then quit
			var armoury: Node = load("res://tools/shots.gd").new()
			add_child(armoury)
			armoury.weapons(self)
		elif arg == "--people":          # development tool: close-up pictures of characters, then quit
			var studio: Node = load("res://tools/shots.gd").new()
			add_child(studio)
			studio.people(self)
		elif arg == "--clip":            # development tool: save a short run of frames, then quit
			var film: Node = load("res://tools/shots.gd").new()
			add_child(film)
			film.clip(self)
		elif arg == "--playtest":        # development tool: scripted keyboard and mouse, then quit
			var hands: Node = load("res://tools/playtest.gd").new()
			add_child(hands)
			hands.run(self)

		elif arg.begins_with("--nobull-check="):
			var bull_check: Node = load("res://tools/no_bull.gd").new()
			bull_check.name = "NoBullCheck"
			add_child(bull_check)
			bull_check.run.call_deferred(self, arg.get_slice("=", 1))

	if _next_city != "":
		var solo := _next_city == NEXT_SOLO
		_next_city = ""
		start_mode = NO_BULL
		if solo:
			_host_solo()
		else:
			_host()


# --- starting a session ---

## The few lines under the title screen's buttons on playing with someone else.
func _how_to_play_together() -> String:
	var mine: Array = []
	for a in IP.get_local_addresses():
		if a.count(".") == 3 and not a.begins_with("127.") and not a.begins_with("169.254."):
			mine.append(a)
	mine.sort()
	return "\n".join([
		"PLAYING TOGETHER",
		"Host: press Host a game. Others join you on port %d (UDP), or the port set above." % Net.PORT,
		"Same house or network: they type this computer's address%s." % ((": " + ", ".join(mine)) if not mine.is_empty() else " (none found; is it on a network?)"),
		"Over the internet: forward that UDP port on your router to this computer, and give them your public address (a search for \"what is my ip\" shows it). A firewall may ask to let the game through: allow it.",
		"Join: type the host's address, set the same port, press Join a game. 127.0.0.1 is this computer, for a second copy.",
		"In the game, Esc (or Start) has Leave to the title screen.",
	])


var _port_arg := 0              # --port=N


func _port() -> int:
	if _port_arg > 0:
		return _port_arg
	return int(port_box.value) if port_box != null else Net.PORT


func start_no_bull(solo: bool) -> void:
	if not Modes.available.has(NO_BULL):
		_fail("No bull is missing.")
		return
	start_mode = NO_BULL
	if solo:
		_host_solo()
	else:
		_host()


func _open_world() -> bool:
	world_save.begin(map_id, start_mode)
	if world_save.data.is_empty():
		_fail(world_save.said)
		start_mode = "base:sandbox"
		return false
	if start_mode == NO_BULL and not world_save.data.has("clock"):
		Rules.set_value("base:time_of_day", 17.0)
	begin_clock()
	keep_back()
	_add_player(1)
	Modes.start(start_mode)
	if start_mode == NO_BULL and Modes.current != null:
		Modes.current.main = self
	_enter_game()
	city.refresh()
	return true


func _host() -> void:
	var err := Net.host(_port())
	if err != OK:
		if start_mode == NO_BULL:
			start_mode = "base:sandbox"
		_fail("Could not host on port %d (is another copy already hosting on it?)" % _port())
		return
	if not _open_world():
		return
	print("HOSTING on port %d, %.1f s after the start" % [_port(), Time.get_ticks_msec() / 1000.0])      # (tools/test.ps1 starts its guest on this line)


## Single player (the title's first button, --solo): the host's start with no network, so
## nothing on the machine can stop it (Net.host_offline).
func _host_solo() -> void:
	Net.host_offline()
	_open_world()


func _join(ip: String) -> void:
	status.text = "Connecting to %s, port %d..." % [ip, _port()]
	if Net.join(ip, _port()) != OK:
		_fail("Could not connect.")


func _on_joined() -> void:
	_enter_game()
	if run_bot:
		var bot: Node = preload("res://core/test_bot.gd").new()
		add_child(bot)
		bot.run(self)


# A map with a first-visit start needs a mark before choosing the spawn.
var _waiting_for_mark := {}
var mark_patience := 15.0         # seconds a guest with no mark is waited for (tools/rejoin.gd shortens it)

func _spawn_identified(id: int, _key: String) -> void:
	# (Their mark is here, and whoever held it is being asked if they are still there: that answer, or the
	# old link's end, says who they are and calls this again. Not a visitor's body meanwhile.)
	if world_save.in_doubt(id) and not Net.hole("hurry"):
		return
	if _waiting_for_mark.erase(id) and is_inside_tree() and multiplayer.is_server():
		_add_player(id)


func _on_peer_connected(id: int) -> void:
	if multiplayer.is_server():
		if world_save.wait_for_identity:
			_waiting_for_mark[id] = true
			# A client without a mark can still play as a visitor.
			get_tree().create_timer(mark_patience).timeout.connect(_spawn_identified.bind(id, ""))
		world_save.greet(id)
		lore.greet(id)            # the host's district names (core/lore.gd)
		if not world_save.wait_for_identity:
			_add_player(id)


func _on_peer_disconnected(id: int) -> void:
	# Returning to the title can detach this scene during the disconnect signal.
	if not is_inside_tree() or not Net.link_up() or not multiplayer.is_server():
		return
	var p := players.get_node_or_null(str(id))
	if p and not Net.hole("keep"):          # (tools/churn.gd --churn-break=keep: the leaver's body kept, L and M must FAIL)
		p.queue_free()
	_waiting_for_mark.erase(id)
	if not Net.hole("ids"):          # (one entry for each thing they ever asked for; tools/rejoin.gd K)
		for asked in _guest_asks.keys():
			if str(asked).begins_with("%d:" % id):
				_guest_asks.erase(asked)
	world_save.left(id)
	_spawned_left(id)
	city.note_guest_left()          # (item 495: the squares only its disc built go, not kept in the margin)
	Hooks.emit("player_left", {"id": id})
	if Net.hole("left"):          # (tools/churn.gd --churn-break=left: the leaver's things not let go, the check must FAIL)
		return
	for e in entities.get_children():
		if e is Prop and e.holder == id:
			e.drop()
		elif e is Vehicle:
			if e.driver_id == id:
				e.clear_driver()
			e.drop_rider(id)              # (a passenger seat)
		if e is Prop and e.last_holder == id and not Net.hole("ids"):      # (what they threw is nobody's now: Prop.culprit; tools/rejoin.gd K)
			e.last_holder = 0
		elif e is Vehicle and e._bumped_by == id and not Net.hole("ids"):      # (nor is the harm of a car they ran into)
			e._bumped_by = 0
	# A host that only serves a guest's test (sweep.json playinfo_guest, item 408) ends when its last guest has gone.
	if "--host-until-alone" in OS.get_cmdline_user_args() and Array(multiplayer.get_peers()).filter(func(p: int) -> bool: return p != id).is_empty():
		print("HOST: the last guest left; quitting (--host-until-alone)")
		quit_quietly()


## A leaver's spawned things stay in the world (the toybox), but not under its id: they go on the
## list of things nobody is in now (key 0), so that the object limit still counts them (a guest who
## joins, spawns and leaves over and over cannot pass it) and the leaver's id is not kept for ever.
## What is gone is pruned from that list as it grows (pool P46).
func _spawned_left(id: int) -> void:
	var mine: Array = spawned_by.get(id, [])
	spawned_by.erase(id)
	if mine.is_empty():
		return
	var nobody: Array = spawned_by.get(0, []).filter(func(n): return is_instance_valid(n) and not n.is_queued_for_deletion())
	nobody.append_array(mine.filter(func(n): return is_instance_valid(n) and not n.is_queued_for_deletion()))
	spawned_by[0] = nobody


func _fail(message: String) -> void:
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()      # (not null, as Net.reset: the title still asks who it is, and Single player starts from here)
	status.text = message


func _enter_game() -> void:
	mode_picker.disabled = not multiplayer.is_server() or title_only_mode()
	mode_picker.visible = not title_only_mode()
	for control in _rule_controls.values():
		if control is Slider:
			control.editable = multiplayer.is_server()
		else:
			control.disabled = not multiplayer.is_server()
	if Modes.current_id == NO_BULL:
		for id in ["base:teleport", "base:debug_menu"]:
			if _rule_controls.has(id):
				_rule_controls[id].disabled = true
	in_game = true
	if hints != null:
		hints.begin()
	if howto != null:
		howto.begin()            # the how-to-play card, the first time on this machine
	start_menu.hide()
	hud.show()
	_set_ui_open(false)


# --- spawning ---

## The spawn data is [peer id, x, y, z]: the place the host chose with come_back_at, so that
## every machine (the guest's own above all: it moves its own body) starts the player there.
## A bare id still starts them at the map's spawn.
func _spawn_player(data: Variant) -> Node:
	var p := Player.new()
	if data is Array and data.size() >= 4:
		p.setup(int(data[0]))
		p.position = Vector3(float(data[1]), float(data[2]), float(data[3]))
	else:
		p.setup(int(data))
		var at: Array = map.get("spawn", [0, 1, 12])
		p.position = city.ground(Vector3(at[0], at[1], at[2]) + Vector3(randf_range(-2, 2), 0, randf_range(-2, 2)))
	p.rotation.y = deg_to_rad(float(map.get("spawn_yaw", 0.0)))      # the way a new player faces (the PC's item 314: out to the street from the cottage's garden)
	return p


var _come_back_blind := false       # tools/come_back.gd --comeback-blind: the hook not asked (the check must fail)

## Who answered the last come_back_at, for the checks: {id, why, by ("hook", "home" or "map"), at}.
var last_come_back: Dictionary = {}


## Where a player comes back (host): on joining (why "join"), after dying ("died") and after
## an arrest ("busted"). The one place this is decided (player homes, Iteration 216, S6). Asked
## in order:
##   1. a mode or a mod: the hook "player_comes_back" {id, why, at}. A listener that wants
##      the player somewhere sets info.at to a Vector3 (or [x, y, z]); that place is used as
##      it is, not stood on the ground (a deck may be above it). The last listener to set it wins.
##   2. the player's home: its wake point (core/home.gd), under base:home_respawn.
##   3. the map's spawn, on the ground; on joining, a step or two from it at random, so that
##      players joining together do not stand in one another.
func come_back_at(peer: int, why: String = "died") -> Vector3:
	var info := {"id": peer, "why": why, "at": null}
	if not _come_back_blind:
		Hooks.emit("player_comes_back", info)
	var answer = info.get("at")
	if (answer is Array or answer is PackedFloat32Array or answer is PackedFloat64Array) and answer.size() >= 3:
		answer = Vector3(float(answer[0]), float(answer[1]), float(answer[2]))
	if answer is Vector3 and answer.is_finite():
		last_come_back = {"id": peer, "why": why, "by": "hook", "at": answer}
		return answer
	var home = _home_wake(peer)
	if home is Vector3:
		last_come_back = {"id": peer, "why": why, "by": "home", "at": home}
		return home
	var s: Array = map.get("spawn", [0, 1, 6])
	var at := Vector3(float(s[0]), float(s[1]), float(s[2]))
	if why == "join":
		at += Vector3(randf_range(-2, 2), 0, randf_range(-2, 2))
	at = ground(at)
	last_come_back = {"id": peer, "why": why, "by": "map", "at": at}
	return at


## The wake point of the player's home, or null (core/home.gd, under the rule base:home_respawn).
func _home_wake(peer: int) -> Variant:
	return homes.wake_of(peer) if homes != null else null


func _spawn_entity(data: Variant) -> Node:
	var def: Dictionary = Mods.defs.get(str(data.get("id", "")), {})
	if def.is_empty():
		push_warning("Missing '%s' - host has a mod this copy does not." % data.get("id", ""))
		return Node3D.new()
	var node: Node
	var began := Time.get_ticks_usec()
	match def["kind"]:
		"vehicle":
			node = Vehicle.new()
		"npc":
			node = Npc.new()
		_:
			node = Prop.new()
	node.setup(def, data)
	Clock.lap("network body")
	node.set_meta("data", data)
	if float(data.get("fade_in", 0.0)) > 0.0 and not (node is Vehicle):    # (a car fades itself) it comes in see-through, the same on every machine (item 162)
		var fader: Node = FadeIn.new()
		fader.name = "FadeIn"
		fader.secs = float(data["fade_in"])
		node.add_child(fader)
	if def.has("map_mark"):               # its own file puts it on the map (see core/map_view.gd)
		node.set_meta("map_mark", def["map_mark"])
		node.add_to_group("map_marked")
	if city and Time.get_ticks_usec() - began > 3000:        # a slow one: the travel tool lines these up with long frames
		city._note_job("made %s in %.0f ms" % [data.get("id", ""), (Time.get_ticks_usec() - began) / 1000.0])
	return node


func _add_player(id: int) -> void:
	var at := come_back_at(id, "join")
	var p := player_spawner.spawn([id, at.x, at.y, at.z])
	Hooks.emit("player_joined", {"id": id, "player": p})


func _server_spawn(data: Dictionary, by: int = 0) -> Node:
	if not Mods.defs.has(data.get("id", "")):
		return null
	Clock.open(str(data["id"]))
	var node := entity_spawner.spawn(data)
	Clock.lap("told to the guests")
	Hooks.emit("entity_spawned", {"entity": node, "def": Mods.defs[data["id"]], "by": by})
	Clock.lap("scripts told of it")
	Clock.close()
	return node


## For script mods: create something on the host. Returns the new object, or null.
func spawn_entity(data: Dictionary) -> Node:
	return _server_spawn(data)


## What a guest may ask for, at most (tools/troll.gd checks each). A player's spawn lands where
## they aim, within the aim's reach (core/player.gd spawn_transform, about 12 m); a hand on a thing
## (remove, weld) reaches as far. The host allows far more: its picture of the guest is a little
## behind, and the two-copy test's bot (core/test_bot.gd) spawns and welds about 45 m off. What
## the limit stops is the request from across the map.
const SPAWN_REACH := 100.0
const HAND_REACH := 100.0
const TELEPORT_EDGE := 20000.0       # (metres from the middle: past every map's edge)
var _guest_asks: Dictionary = {}     # "peer:what" -> times (ms) of the last second's asks

## The host's checks on a guest's request, shared: `at` (a float, Vector2, Vector3 or Transform3D)
## is finite and within `big`, within `reach` of the asker's body (0: anywhere), and the asker has
## not asked for `what` `per_second` times already in the last second. The host's own asks pass
## the reach and the count (it is the host's game).
func guest_may(who: int, at, reach: float, what: String, per_second: int, big: float = 1.0e6) -> bool:
	if not Net.finite(at, big):
		return false
	if who == multiplayer.get_unique_id():
		return true
	if reach > 0.0:
		var p := players.get_node_or_null(str(who)) as Node3D
		var place: Vector3 = at.origin if at is Transform3D else (at if at is Vector3 else Vector3.ZERO)
		if p == null or p.global_position.distance_to(place) > reach:
			return false
	var key := "%d:%s" % [who, what]
	var now := Time.get_ticks_msec()
	var recent: Array = (_guest_asks.get(key, []) as Array).filter(func(t): return now - int(t) < 1000)
	if recent.size() >= per_second:
		_guest_asks[key] = recent
		return false
	recent.append(now)
	_guest_asks[key] = recent
	return true


## The thing a guest names for `what` (remove, weld): a direct child of the entities, never a path;
## within a hand's reach of the asker; and not in another player's use: driven, ridden, held, or
## spawned by another player who is still here. The host may name anything.
func entity_for(who: int, entity_name, what: String) -> Node:
	var e: Node = entities.get_node_or_null(str(entity_name)) if Net.hole("names") else Net.child_named(entities, entity_name)
	if e == null or e.is_queued_for_deletion() or who == multiplayer.get_unique_id() or Net.hole("others"):
		return e
	if in_use_by_other(e, who):
		return null
	var p := players.get_node_or_null(str(who)) as Node3D
	if p == null or not e is Node3D or p.global_position.distance_to((e as Node3D).global_position) > HAND_REACH:
		return null
	return e


## True if `e` is in the use of a player other than `who`.
func in_use_by_other(e: Node, who: int) -> bool:
	for key in ["driver_id", "holder", "rider"]:
		var v = e.get(key)
		if (v is int) and v != 0 and v != who:
			return true
	var r = e.get("riders")
	if r is Array or r is PackedInt32Array:
		for rider in r:
			if int(rider) != 0 and int(rider) != who:
				return true
	if seats != null and e is Prop:
		var prefix := "p:%s:" % e.name
		for seat: String in seats.taken:
			if seat.begins_with(prefix):
				var sitter := Seats.peer_in(seats.taken[seat])
				if sitter > 0 and sitter != who:
					return true
	var by := int(e.get_meta("spawned_by", 0))
	return by != 0 and by != who and players.get_node_or_null(str(by)) != null


## A player asks the host to create something.
@rpc("any_peer", "call_local", "reliable")
func request_spawn(id: String, xform: Transform3D) -> void:
	if not multiplayer.is_server():
		return
	if Modes.current_id == NO_BULL:
		tell.rpc_id(Net.sender(), "You can’t spawn things in No bull.")
		return
	var def: Dictionary = Mods.defs.get(id, {})
	if def.is_empty() or def.get("hidden", false):
		return
	if not Net.hole("spawn") and not guest_may(Net.sender(), xform, SPAWN_REACH, "spawn", 8):
		return
	# The object limit counts what players have spawned, not what the city came with.
	var made := 0
	for list in spawned_by.values():
		for n in list:
			if is_instance_valid(n) and not n.is_queued_for_deletion():
				made += 1
	var limit := int(Rules.get_value("base:prop_limit", MAX_ENTITIES))
	if made >= limit:
		if not _spawn_quiet:            # the asker is told, in one line (item 619; before, it was refused in silence)
			tell.rpc_id(Net.sender(), "Object limit reached: %d of %d objects are out. <undo> takes back your last one, or raise the Object limit in the rules (<rules>)." % [made, limit])
		return
	if def.get("boat") is Dictionary:      # a boat goes in the water: here, or the nearest water deep enough (core/buoyancy.gd)
		var wet: Vector3 = Buoyancy.find_water(city, xform.origin, float(def["boat"].get("spawn_depth", 1.2)))
		if wet == Vector3.INF:        # (the asker was told already: _spawn_from_menu looks first)
			return
		xform.origin = wet
	elif def.get("kind") == "vehicle":     # never half inside the wall it was aimed at (core/vehicle.gd clear_spot; item 229)
		var asker := players.get_node_or_null(str(Net.sender())) as Node3D
		if asker:
			var spot = Vehicle.find_spot(asker.get_world_3d().direct_space_state, def, xform, asker.global_position, 12.0, OS.get_cmdline_user_args().has("--spawn-unclear"))
			if spot == null:        # not where they aimed: the nearest clear ground round them, and they are told if it is not in front
				spot = Vehicle.find_near(asker.get_world_3d().direct_space_state, def, xform, asker.global_position,
						float((Movement.conf().get("step", {}) as Dictionary).get("height", 0.5)))
				if spot != null and not _spawn_quiet:
					var way: Vector3 = xform.basis.inverse() * (spot.origin - asker.global_position)
					if -way.z < 0.8 * Vector2(way.x, way.z).length():
						tell.rpc_id(Net.sender(), "No room ahead: the %s is %s you." % [str(def.get("name", id)), "behind" if way.z > absf(way.x) else "beside"])
			if spot == null:        # nowhere clear of the walls and of the asker: nothing is moved, they are told (item 716)
				if not _spawn_quiet:
					tell.rpc_id(Net.sender(), "No room for the %s there: it would land on something, or on you. Aim at open ground, further off." % str(def.get("name", id)))
				if not OS.get_cmdline_user_args().has("--spawn-break=anyway"):     # made fault (tools/spawn_spot.gd): told, then made all the same
					return
			else:
				xform = spot
	var node := _server_spawn({"id": id, "xform": xform}, Net.sender())
	if node:
		node.set_meta("spawned_by", Net.sender())     # a player's, not the town's: breaking it is nobody's loss (police.gd)
		if not spawned_by.has(Net.sender()):
			spawned_by[Net.sender()] = []
		spawned_by[Net.sender()].append(node)


## A player asks the host to put them somewhere (the big map's middle mouse button).
@rpc("any_peer", "call_local", "reliable")
func request_teleport(x: float, z: float) -> void:
	if not multiplayer.is_server():
		return
	if Modes.current_id == NO_BULL:
		tell.rpc_id(Net.sender(), "You can’t teleport in No bull.")
		return
	if not bool(Rules.get_value("base:teleport", false)):
		return
	var who := Net.sender()
	var p: Node = players.get_node_or_null(str(who))
	if p == null or combat.is_dead(who):
		return
	if not Net.hole("teleport") and not guest_may(who, Vector2(x, z), 0.0, "teleport", 4, TELEPORT_EDGE):
		Net.refuse("teleport")
		return                   # (a NaN or a place past the world's edge: the finder below has no answer for it)
	var spot: Vector2 = city.free_spot(x, z)                # never inside a building with no way in (its walls would not hold them)
	var to: Vector3 = ground(Vector3(spot.x, 0.0, spot.y))
	to.y = maxf(to.y, float(city.water_at(spot.x, spot.y))) + 1.0     # onto the land, or onto the water where there is none
	p.teleport.rpc_id(who, to)
	Hooks.emit("player_teleported", {"id": who, "to": to})


## The game's clock, on the host: the hour follows the real one, or moves on at the pace
## the "day length" rule sets, or (both off) stands still. It moves the "time of day" rule,
## so everything that reads the hour, and every guest, follows.
var _clock_owed := 0.0
func _process(delta: float) -> void:
	_sun_frame(delta)
	if not in_game or not multiplayer.is_server():
		return
	_clock_owed += delta
	if _clock_owed < 1.0:
		return
	if bool(Rules.get_value("base:real_clock", false)):
		var t: Dictionary = Time.get_time_dict_from_system()
		var date := Time.get_date_string_from_system()
		if real_date != "" and date != real_date:
			add_days(1)                   # (the real clock's midnight: the date has changed)
		real_date = date
		Rules.set_value("base:time_of_day", snappedf(float(t["hour"]) + float(t["minute"]) / 60.0, 0.01))
	else:
		real_date = ""                    # (the real clock off: when it comes on again, its first date is only noted)
		if float(Rules.get_value("base:day_length", 0.0)) > 0.0:
			clock_on(_clock_owed * 24.0 / (float(Rules.get_value("base:day_length", 0.0)) * 60.0))
	_clock_owed = 0.0
	if bank != null and economy.on():      # the bank's day: doors, the vans' rounds, the time lock (item 325)
		for id: String in bank.tick(float(Rules.get_value("base:time_of_day", 13.0)), int(Net.shared.get("day", 0))):
			print("BANK: the %s van's round banked; the vault holds %s" % [id, economy.shown(economy.balance("vault:bank"))])


## The day's number (weather, rule W2: Ada's design, Iteration 287): Net.shared["day"], 0 when a
## world begins, one more each time the game's own clock carries the hour past midnight: the moving
## clock and a bed's jump (both through clock_on), and the real clock's change of date. A host
## dragging the hour in the rules panel (Rules.set_value straight) adds none. Kept in the world file
## ("clock"), with the weather's seed and when the world was born, which the host shares once when a
## game begins (Net.shared["seed"]: {"seed", "born": [day, hour]}). Host only.
var real_date := ""                       # the real clock's date last read ("" = none yet)
var seed_arg := -1                        # --seed=N: a new world's weather seed (tests); -1 = a random one

## The game's own clock moves on by `hours` (more than 0): every midnight passed adds a day.
func clock_on(hours: float) -> void:
	if not multiplayer.is_server() or hours <= 0.0:
		return
	var was := float(Rules.get_value("base:time_of_day", 13.0))
	var days := int(floor((was + hours) / 24.0))
	Rules.set_value("base:time_of_day", fposmod(was + hours, 24.0))
	if days > 0:
		add_days(days)


func add_days(n: int) -> void:
	if not multiplayer.is_server() or n <= 0:
		return
	var day := int(Net.shared.get("day", 0)) + n
	Net.share("day", day)
	var c = world_save.data.get("clock")
	if c is Dictionary:
		c["day"] = day
		world_save.changed()


## A game begins on the host (after the world file is read): the day and the seed from the world
## file's "clock", or a new clock at day 0; then both shared, once.
func begin_clock() -> void:
	if not multiplayer.is_server():
		return
	real_date = ""
	var c = world_save.data.get("clock")
	var good: bool = c is Dictionary and (c.get("day") is float or c.get("day") is int) and int(c["day"]) >= 0 \
		and (c.get("seed") is float or c.get("seed") is int) and c.get("born") is Array and (c["born"] as Array).size() == 2
	if not good:
		var hour := snappedf(float(Rules.get_value("base:time_of_day", 13.0)), 0.01)
		c = {"day": 0, "seed": seed_arg if seed_arg >= 0 else randi(), "born": [0, hour]}
		world_save.data["clock"] = c
		world_save.changed()
	c["day"] = int(c["day"])
	c["seed"] = int(c["seed"])
	Net.share("seed", {"seed": int(c["seed"]), "born": [int(c["born"][0]), float(c["born"][1])]})
	Net.share("day", int(c["day"]))


## What a world keeps beyond its players and its day (pool P32): the hour (in "clock"), the trains'
## clock and each line's lateness ("trains"), and the shop locks broken and not yet mended
## ("hours_broken"), with why each held train is held ("trains" {"meets"}). Written into the file's data each time it is written (world_save's `saving`);
## read back by keep_back() once, when a game begins on the host, after begin_clock(). Each part is
## checked before use; a part that is not right is left out and the game begins as a new world would.
## A bell that is ringing is not kept (it rings for a minute); the broken lock it rang for is.
var keep_drop := ""                       # --world-drop=<hour|trains|locks|broken|meets>: that part is not written (tools/world_keeps.py must FAIL)

func _keep_world(d: Dictionary) -> void:
	var c = d.get("clock")
	if c is Dictionary:
		if keep_drop == "hour":
			c.erase("hour")
		else:
			c["hour"] = snappedf(float(Rules.get_value("base:time_of_day", 13.0)), 0.001)
	if keep_drop == "trains" or trains == null:
		d.erase("trains")
	else:
		var meets := {}                    # why each held train is held (core/trains.gd, L7): without it a train held by a plough or a door would be held for ever
		for k in trains.meets:
			var m: Dictionary = trains.meets[k]
			meets[k] = {"why": str(m.get("why", "")), "since": float(m.get("since", 0.0)), "dir": float(m.get("dir", 0.0)), "shoved": bool(m.get("shoved", false))}
		d["trains"] = {"t": snappedf(trains.local_s() + trains.resume_off, 0.001), "late": (Net.shared.get("trains", {}) as Dictionary).duplicate(true), "meets": {} if keep_drop == "meets" else meets}
	if keep_drop == "locks" or hours_keeper == null:
		d.erase("hours_broken")
	else:
		d["hours_broken"] = (Net.shared.get(HoursKeeper.BROKEN, {}) as Dictionary).duplicate()
	if keep_drop == "broken" or city == null:
		d.erase("broken_things")
	else:
		var broke := {}                    # the street things broken: key -> what it was and the day (card B03; what machines share while playing stays key to true)
		for key: String in city.broken_things:
			if city.broken_kinds.has(key):
				broke[key] = (city.broken_kinds[key] as Dictionary).duplicate()
		d["broken_things"] = broke
	if economy != null:
		d["money"] = economy.kept()        # purses, accounts, the vault: item 325
	if flybys != null:
		d["flybys"] = flybys.kept()        # the timer to the next plane overhead, held indoors (item 300)


var kept_read: Dictionary = {}            # what keep_back() found in the file, as it found it (tools/world_keeps.gd reads it)

static func _num(v) -> bool:
	return (v is float or v is int) and is_finite(float(v))


func keep_back() -> void:
	if not multiplayer.is_server():
		return
	var d: Dictionary = world_save.data
	economy = Economy.new()                # the money and the bank, begun or read back (item 325)
	bank = Bank.new(economy)
	if not economy.keep_from(d.get("money")):
		economy.day = int(Net.shared.get("day", 0))
	kept_read = {"trains": d.get("trains"), "hours_broken": d.get("hours_broken"), "clock": d.get("clock")}.duplicate(true)
	if flybys != null:
		flybys.keep_from(d.get("flybys"))
	var c = d.get("clock")
	if c is Dictionary and _num(c.get("hour")) and float(c["hour"]) >= 0.0 and float(c["hour"]) < 24.0:
		Rules.set_value("base:time_of_day", float(c["hour"]))
	var t = d.get("trains")
	if t is Dictionary and trains != null:
		if _num(t.get("t")) and float(t["t"]) >= 0.0:
			trains.resume_off = float(t["t"]) - trains.local_s()
		var late := {}
		if t.get("late") is Dictionary:
			for line in t["late"]:
				var l = t["late"][line]
				if not line is String or not l is Array:
					continue
				var good := true
				for e in l:
					good = good and e is Array and e.size() == 2 and _num(e[0]) and _num(e[1])
				if good:
					late[line] = l
		if not late.is_empty():
			Net.share("trains", late)
		if t.get("meets") is Dictionary:
			for k in t["meets"]:
				var m = t["meets"][k]
				if k is String and m is Dictionary and m.get("why") is String and _num(m.get("since")) and _num(m.get("dir")):
					trains.meets[k] = {"why": m["why"], "since": float(m["since"]), "dir": float(m["dir"])}
					if m.get("shoved") == true:
						trains.meets[k]["shoved"] = true
	var down := kept_broken(d.get("broken_things"))
	kept_read["broken_things"] = down
	if not down.is_empty() and city != null:
		var all: Dictionary = city.broken_things.duplicate()
		for key: String in down:
			all[key] = true
			city.broken_kinds[key] = down[key]
		Net.share("broken_things", all)    # (everyone is told, and each machine takes them out of the squares it builds: core/city.gd _on_shared)
	var b = d.get("hours_broken")
	if b is Dictionary:
		var broken := {}
		for key in b:
			if key is String and b[key] is String:
				broken[key] = b[key]
		if not broken.is_empty():
			Net.share(HoursKeeper.BROKEN, broken)


## The street things the world file says were broken (card B03), each entry checked: of the wrong shape, or at a square that now
## holds another kind at that number, it is left out (the second said in the log in one line). A kind this build does not know (a mod
## taken out) is kept as it was, to be written back.
func kept_broken(raw) -> Dictionary:
	var out := {}
	if not raw is Dictionary:
		return out
	var lists := {}
	var changed := 0
	for key in raw:
		var m = raw[key]
		if not key is String or not m is Dictionary or not m.get("id") is String or str(m["id"]) == "" or not _num(m.get("day")):
			continue
		var p: PackedStringArray = (key as String).split(",")
		if p.size() != 3 or not (p[0].is_valid_int() and p[1].is_valid_int() and p[2].is_valid_int()):
			continue
		var id := str(m["id"])
		if city != null and Mods.data("street").has(id):
			var k := Vector2i(int(p[0]), int(p[1]))
			var n := int(p[2])
			if n < 0:                      # (a road's own thing, numbered below zero: its list is made as the road is built, so only its kind is held to: a fence still breaks)
				if not (Mods.data("street")[id] as Dictionary).has("breaks"):
					changed += 1
					continue
			else:
				if not lists.has(k):
					lists[k] = city.street_things(k) if city.cells.has(k) else []
				if n >= (lists[k] as Array).size() or str(lists[k][n]["id"]) != id:
					changed += 1
					continue
		out[key] = {"id": id, "day": int(m["day"])}
	if changed > 0:
		print("FILES world.json: broken_things: %d left out, their squares hold another kind there now" % changed)
	return out


## A player asks the host to delete something.
@rpc("any_peer", "call_local", "reliable")
func request_remove(entity_name: String) -> void:
	if not multiplayer.is_server():
		return
	var e := entity_for(Net.sender(), entity_name, "remove")
	if e:
		Hooks.emit("entity_removed", {"entity": e, "by": Net.sender()})
		e.queue_free()


func local_player() -> Player:
	var peer := multiplayer.multiplayer_peer
	if peer == null or peer.get_connection_status() != MultiplayerPeer.CONNECTION_CONNECTED:
		return null      # not in a game, or the host has just gone away
	return players.get_node_or_null(str(multiplayer.get_unique_id())) as Player


# --- scene setup ---

func _child(node_name: String) -> Node3D:
	var n := Node3D.new()
	n.name = node_name
	add_child(n)
	return n


func _spawner(node_name: String, path: String, fn: Callable) -> MultiplayerSpawner:
	var s := MultiplayerSpawner.new()
	s.name = node_name
	add_child(s)
	s.spawn_path = NodePath(path)
	s.spawn_function = fn
	return s


func _build_environment() -> void:
	# One number every material can read: 0 by day, 1 at night (lit windows use it).
	Look.global_number("oc_night")
	moon = DirectionalLight3D.new()
	moon.rotation_degrees = Vector3(-60, 140, 0)
	moon.light_color = Color(0.55, 0.65, 1.0)
	moon.light_energy = 0.0
	world.add_child(moon)
	sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -35, 0)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 80.0
	# (Item 269: the Circle's Green showed harsh bands across the lawn where one shadow split met the
	# next, and striped crowns: the splits blend into each other, and the bias off a faceted crown is more.)
	sun.directional_shadow_blend_splits = true
	sun.shadow_normal_bias = 2.6
	world.add_child(sun)
	# What is under the land (the metro's box and its bays: core/lines.gd's UNDER_LAYER) is never lit by
	# the sun or the moon, whose shadows do not reach that far: only the sky's fill and its own lamps (P3).
	for l: DirectionalLight3D in [sun, moon]:
		l.light_cull_mask &= ~load("res://core/lines.gd").UNDER_LAYER

	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.36, 0.52, 0.74)
	sky_mat.sky_horizon_color = Color(0.78, 0.76, 0.70)
	sky_mat.ground_horizon_color = Color(0.78, 0.76, 0.70)
	sky_mat.ground_bottom_color = Color(0.78, 0.76, 0.70)
	var sky := Sky.new()
	sky.sky_material = sky_mat
	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	# Flat fill light, so shadows and night are never pure black.
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = DAY_AMBIENT
	env.ambient_light_energy = 1.0
	# Distance haze: clear nearby, at its thickest by the distance where blocks stop being
	# built. It never quite hides everything: the far view (core/far_view.gd) shows through
	# as pale shapes, so hills and the skyline are there from anywhere.
	env.fog_enabled = true
	env.fog_mode = Environment.FOG_MODE_DEPTH
	env.fog_depth_begin = 60.0
	env.fog_depth_end = 235.0
	env.fog_depth_curve = 1.5
	env.fog_density = FAR_HAZE
	env.fog_sky_affect = 0.0
	env.fog_light_color = HAZE
	var we := WorldEnvironment.new()
	we.environment = env
	world.add_child(we)
	night_look = load("res://core/night_look.gd").new()       # the sky's colours, moon, stars, lit windows by the hour
	add_child(night_look)
	night_look.setup(self)
	haze = Haze.new()
	haze.name = "Haze"
	haze.env = env
	add_child(haze)
	weather_keeper = load("res://core/weather_keeper.gd").new()     # the weather on the world: the light, the haze, what the fog hides (WS3)
	weather_keeper.name = "WeatherKeeper"
	weather_keeper.main = self
	add_child(weather_keeper)
	fog_glow = load("res://core/fog_glow.gd").new()       # the PC's weather looks (Windows 109): a glow round each lamp in the murk...
	fog_glow.setup(self, night_look.data)
	world.add_child(fog_glow)
	bolt_look = load("res://core/bolt_look.gd").new()     # ...and lightning's bolt, flash and scorch (the keeper calls strike(), WS7)
	bolt_look.setup(self)
	world.add_child(bolt_look)


## Every key and pad button, from the mods' controls/ folder (core/controls.gd).
func _setup_input() -> void:
	# The player's own changes (the Keys tab, core/remap.gd), kept as the options are: a window's run only.
	Controls.load_user((DisplayServer.get_name() != "headless" or OS.get_environment("OC_USER_FILES") == "1") and plays_only())
	Controls.setup(Mods.data("controls"))
	for problem in Controls.problems:
		push_warning("controls: " + problem)


## Which device this machine's player is using (the hints and menus follow it).
func _input(event: InputEvent) -> void:
	Controls.note(event)
	if in_game and Modes.current_id == NO_BULL and Modes.state.has("ended") and multiplayer.is_server() \
			and not combat.is_dead(1) and not Net.ui_open and event is InputEventMouseButton \
			and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		Modes.current.take_next_train()
		get_viewport().set_input_as_handled()
		return
	if Controls.listening:          # the Keys tab is waiting for a key or button (core/remap.gd)
		return
	if not in_game and options_panel != null and options_panel.visible and (event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel")):
		options_panel.closed.call()      # (the options opened from the title screen: Esc or B is Back)
		get_viewport().set_input_as_handled()
		return
	# A pad's B on a kind's screen of the spawn menu goes back a screen, as 0 does (pool P92: it
	# shut the whole menu); on the kinds it closes it, below.
	if in_game and spawn_menu.visible and spawn_kind != "" and event is InputEventJoypadButton and event.is_action_pressed("ui_cancel") \
			and not (rules_panel.visible or map_view.is_open() or options_panel.visible or bug_report.is_open()):
		spawn_back()
		get_viewport().set_input_as_handled()
		return
	# Esc, Start or a pad's B close an open menu before the menu itself sees them: a slider
	# or button holding the focus would otherwise keep them.
	if in_game and (spawn_menu.visible or rules_panel.visible or map_view.is_open() or options_panel.visible or bug_report.is_open()) \
			and (event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel")):
		if bug_report.is_open():
			bug_report.close()
		spawn_menu.hide()
		rules_panel.hide()
		map_view.close()
		options_panel.hide()
		_set_ui_open(false)
		get_viewport().set_input_as_handled()


## With a pad, a menu that opens puts the pad on its first button.
func _focus_first(panel: Control) -> void:
	if not Controls.pad or panel == null or not panel.visible:
		return
	var stack: Array = [panel]          # (depth first: the first button as the menu is read)
	while not stack.is_empty():
		var c: Node = stack.pop_back()
		if c is Control and c != panel and (c as Control).focus_mode == Control.FOCUS_ALL and (c as Control).is_visible_in_tree():
			(c as Control).grab_focus()
			return
		var kids := c.get_children()
		kids.reverse()
		stack.append_array(kids)


# --- menus ---

## How the crosshair is drawn when it is not the plain plus: hud/crosshair.json in a mod (a later mod's
## replaces an earlier one's). "blocked" is the mark core/player.gd puts up when something within "within"
## metres of the player stops the shot more than "short" metres before what the crosshair is on: a cross
## turned to an X, its arms "arm" pixels long from "gap" pixels out, in "color".
func crosshair_look() -> Dictionary:
	if _crosshair_conf.is_empty():
		_crosshair_conf = {"blocked": {}}
		var found: Dictionary = Mods.data("hud")
		for id in found:
			if str(id).get_slice(":", 1) == "crosshair":
				_crosshair_conf.merge(found[id], true)
	return _crosshair_conf


var _crosshair_conf := {}


func _draw_crosshair() -> void:
	var centre := crosshair.size * 0.5
	var me: Node = local_player() if in_game else null
	if me != null and me.shot_stopped:
		var look: Dictionary = crosshair_look()["blocked"]
		var from := float(look.get("gap", 3.0))
		var to := float(look.get("arm", 9.0))
		for width in [4.5, 2.5]:
			var paint := Color(0, 0, 0, 0.8) if width == 4.5 else Color(str(look.get("color", "#ff5a3c")))
			var more := 1.0 if width == 4.5 else 0.0
			for way in [Vector2(1, 1), Vector2(-1, 1), Vector2(1, -1), Vector2(-1, -1)]:
				var out: Vector2 = way.normalized()
				crosshair.draw_line(centre + out * (from - more), centre + out * (to + more), paint, width)
		return
	for width in [4.0, 2.0]:
		var ink := Color(0, 0, 0, 0.8) if width == 4.0 else Color.WHITE
		for axis in [Vector2.RIGHT, Vector2.DOWN]:
			var arm: Vector2 = axis * (6.0 if width == 4.0 else 5.0)
			crosshair.draw_line(centre - arm, centre + arm, ink, width)


func _build_ui() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)

	var desktop := preload("res://core/title_desktop.gd").new()
	start_menu = desktop
	layer.add_child(desktop)
	desktop.setup(self)

	# In-game overlay. Everything on it sits in one frame (a margin in from the screen's
	# edges) and is placed by Ui.place, so no two things can lie over each other:
	#     top left      the status panel: version, mode, and lines scripts add (status_line)
	#     top middle    short messages (toast)
	#     middle        the list of every control (F1)
	#     bottom        a stack: the hint, a band with the flying instruments (middle) and the
	#                   driving HUD (right), then a row with the
	#                   vitals (health, stamina, breath) on the left and the weapons on the right;
	#                   each part only while relevant, and the row gone when both are, so the
	#                   flying instruments and the driving HUD sit at the edge (core/hud_focus.gd)
	# (The corner map keeps the top right: core/map_view.gd.)
	hud = Control.new()
	hud.set_anchors_preset(Control.PRESET_FULL_RECT)
	hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.theme = Ui.theme()
	hud.hide()
	layer.add_child(hud)
	# Centre the actual mark. A Label anchored at the centre grew right and down,
	# and its font baseline moved the glyph away from the camera's centre.
	crosshair = Control.new()
	crosshair.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.add_child(crosshair)
	crosshair.size = Vector2(12, 12)
	crosshair.set_anchors_and_offsets_preset(Control.PRESET_CENTER, Control.PRESET_MODE_KEEP_SIZE)
	crosshair.draw.connect(_draw_crosshair)
	frame = MarginContainer.new()
	frame.name = "Frame"
	frame.set_anchors_preset(Control.PRESET_FULL_RECT)
	frame.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for side in ["left", "right", "top", "bottom"]:
		frame.add_theme_constant_override("margin_" + side, Ui.MARGIN)
	hud.add_child(frame)

	status_panel = Ui.place(Ui.panel(), Ui.BEGIN, Ui.BEGIN)
	status_panel.name = "Status"
	frame.add_child(status_panel)
	status_box = VBoxContainer.new()
	status_box.add_theme_constant_override("separation", 0)
	status_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	status_panel.add_child(status_box)
	status_line("version", "Open City  %s" % version_text(), Ui.DIM, Ui.SMALL)
	mode_label = status_line("mode", " ")

	toast_panel = Ui.place(Ui.panel(14, 6), Ui.MID, Ui.BEGIN)
	toast_panel.name = "Toast"
	toast_panel.hide()
	frame.add_child(toast_panel)
	toast_label = Ui.label()
	toast_panel.add_child(toast_label)

	help = HelpView.new()            # F1 shows it; what is on the screen instead is one hint at a time (core/hints.gd)
	var help_room := Control.new()    # (a plain Control, so the list can be shrunk to the screen: a container sets its children's scale back to 1; item 170)
	help_room.name = "HelpRoom"
	help_room.mouse_filter = Control.MOUSE_FILTER_IGNORE
	frame.add_child(help_room)
	help_room.add_child(help.setup())
	Ui.keep_fitted(help)

	bottom = VBoxContainer.new()
	bottom.name = "Bottom"
	bottom.add_theme_constant_override("separation", 8)
	bottom.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bottom.size_flags_vertical = Control.SIZE_SHRINK_END
	frame.add_child(bottom)
	help.covers = [status_panel, toast_panel, bottom]      # hidden while the list is up: the screen is its (core/help_view.gd)
	vehicle_band = HBoxContainer.new()      # the flying instruments and the driving HUD side by side: each takes a share of the width (so they never lie over each other), and sits in it where its Ui.place puts it
	vehicle_band.name = "Vehicle"
	vehicle_band.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vehicle_band.hide()
	bottom.add_child(vehicle_band)
	var row := HBoxContainer.new()
	row.name = "Row"
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bottom.add_child(row)
	vitals_panel = Ui.place(Ui.panel(), Ui.BEGIN, Ui.END)
	vitals_panel.name = "Vitals"
	vitals_panel.hide()              # (until something is put in it)
	row.add_child(vitals_panel)
	vitals = HBoxContainer.new()
	vitals.add_theme_constant_override("separation", 16)
	vitals.mouse_filter = Control.MOUSE_FILTER_IGNORE
	vitals_panel.add_child(vitals)
	var between := Control.new()
	between.mouse_filter = Control.MOUSE_FILTER_IGNORE
	between.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(between)
	weapons_panel = Ui.place(Ui.panel(6, 5), Ui.END, Ui.END)
	weapons_panel.name = "Weapons"
	weapons_panel.hide()
	row.add_child(weapons_panel)
	hints = Hints.new()
	hints.setup(self)
	if howto == null:
		howto = HowTo.new()          # the how-to-play card, on a layer of its own (over the title too)
		add_child(howto)
		howto.setup(self)
	Ui.hush(frame)

	# Spawn menu
	spawn_menu = PanelContainer.new()
	MenuTheme.apply(spawn_menu)
	spawn_menu.set_anchors_preset(Control.PRESET_CENTER_LEFT)
	spawn_menu.position.x = 20
	spawn_menu.hide()
	layer.add_child(spawn_menu)
	var list := VBoxContainer.new()
	spawn_menu.add_child(list)
	_spawn_heading = Label.new()
	list.add_child(_spawn_heading)
	# The list scrolls, in case a screen is ever taller than the screen it is on (the
	# whole list was, before it came in screens of nine: Windows 10).
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	list.add_child(scroll)
	_spawn_list = VBoxContainer.new()
	scroll.add_child(_spawn_list)
	spawn_screen("")
	spawn_menu.reset_size()
	spawn_menu.position.y -= spawn_menu.size.y * 0.5     # (centred on the line its anchor puts it at; spawn_screen keeps it so)


# --- the spawn menu: screens of nine, worked from the number pad (1 to 9 choose, 0 goes
# back a screen) as well as by the mouse and a pad's focus. The first screen lists the
# kinds of thing (vehicles, props, people); a kind's screen lists nine of them, or eight
# and "More" when there are more than nine. The keys are actions in the controls file
# (menu_1 to menu_9, menu_back), so a mod can move them.

const SPAWN_PAGE := 9
const SPAWN_KINDS := {"vehicle": "Vehicles", "ride": "Rides", "prop": "Props", "npc": "People"}      # (the groups' names; their order is core/mod_loader.gd's MENU_ORDER)
var _spawn_heading: Label
var _spawn_list: VBoxContainer
var spawn_kind := ""          # "" is the first screen, the kinds
var spawn_page := 0
var spawn_slots: Array = []   # what 1 to 9 do on this screen: each {text, and kind, id or more}


## The kinds in the order the menu lists them, each with what is in it.
func _spawn_kinds() -> Array:
	var out: Array = []
	var at := {}
	for def in Mods.menu_entries():
		var k: String = Mods.menu_group(def)
		if not at.has(k):
			at[k] = out.size()
			out.append({"kind": k, "entries": []})
		out[at[k]]["entries"].append(def)
	return out


## Shows one screen of the spawn menu: kind "" is the first one, the kinds.
func spawn_screen(kind: String, page: int = 0) -> void:
	spawn_kind = kind
	spawn_page = page
	spawn_slots = []
	var title := "SPAWN"
	if kind == "":
		for k in _spawn_kinds():
			spawn_slots.append({"text": "%s (%d)" % [_kind_name(k["kind"]), k["entries"].size()], "kind": k["kind"]})
	else:
		var entries: Array = []
		for k in _spawn_kinds():
			if k["kind"] == kind:
				entries = k["entries"]
		var per := SPAWN_PAGE if entries.size() <= SPAWN_PAGE else SPAWN_PAGE - 1
		var pages := maxi(1, ceili(entries.size() / float(per)))
		spawn_page = clampi(page, 0, pages - 1)
		for i in range(spawn_page * per, mini(entries.size(), (spawn_page + 1) * per)):
			var def: Dictionary = entries[i]
			spawn_slots.append({"text": str(def.get("name", def["id"])), "id": def["id"]})
		if spawn_page < pages - 1:
			spawn_slots.append({"text": "More", "more": true})
		title = "SPAWN · " + _kind_name(kind) + ("   %d/%d" % [spawn_page + 1, pages] if pages > 1 else "")
	_spawn_heading.text = title
	for c in _spawn_list.get_children():
		_spawn_list.remove_child(c)
		c.queue_free()
	for i in spawn_slots.size():
		var slot: Dictionary = spawn_slots[i]
		var b := _spawn_button("%d   %s" % [i + 1, slot["text"]], spawn_choose.bind(i + 1))
		b.tooltip_text = str(slot.get("id", ""))
		_spawn_list.add_child(b)
	_spawn_list.add_child(_spawn_button("0   " + ("Close" if kind == "" else "Back"), spawn_back))
	var scroll: ScrollContainer = _spawn_list.get_parent()
	var wants: Vector2 = _spawn_list.get_combined_minimum_size()
	scroll.custom_minimum_size = Vector2(wants.x + 14.0, minf(wants.y, get_viewport().get_visible_rect().size.y * 0.7))
	if spawn_menu.is_inside_tree() and spawn_menu.size.y > 0.0:    # (keep it centred on the same line as it changes height)
		var mid := spawn_menu.position.y + spawn_menu.size.y * 0.5
		spawn_menu.reset_size()
		spawn_menu.position.y = mid - spawn_menu.size.y * 0.5
		_focus_first(spawn_menu)


func _spawn_button(text: String, act: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.alignment = HORIZONTAL_ALIGNMENT_LEFT
	b.custom_minimum_size.x = 190
	b.focus_mode = Control.FOCUS_ALL         # (a pad moves between them; see _focus_first)
	b.pressed.connect(act)
	return b


func _kind_name(kind: String) -> String:
	return SPAWN_KINDS.get(kind, kind.capitalize() + "s")


## What 1 to 9 do: open a kind, spawn a thing (and stay, to spawn another), or turn the page.
func spawn_choose(n: int) -> void:
	if n < 1 or n > spawn_slots.size():
		return
	var slot: Dictionary = spawn_slots[n - 1]
	if slot.has("kind"):
		spawn_screen(slot["kind"])
	elif slot.has("more"):
		spawn_screen(spawn_kind, spawn_page + 1)
	else:
		_spawn_from_menu(slot["id"])


## What 0 does: back a page, back to the kinds, or, on the kinds, close the menu.
func spawn_back() -> void:
	if spawn_kind != "" and spawn_page > 0:
		spawn_screen(spawn_kind, spawn_page - 1)
	elif spawn_kind != "":
		spawn_screen("")
	else:
		spawn_menu.hide()
		_set_ui_open(rules_panel.visible)


func _spawn_from_menu(id: String) -> void:
	var p := local_player()
	if p:
		var boat = Mods.defs.get(id, {}).get("boat")
		if boat is Dictionary and Buoyancy.find_water(city, p.global_position, float(boat.get("spawn_depth", 1.2))) == Vector3.INF:
			toast("No water near enough for a boat")
			return
		rpc_id(1, "request_spawn", id, p.spawn_transform())


func _set_ui_open(open: bool) -> void:
	Net.ui_open = open
	if not open:
		Net.look_from = Time.get_ticks_msec() + 200    # grabbing the mouse can fake one huge movement
	if DisplayServer.get_name() != "headless" and not Net.no_capture:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE if open else Input.MOUSE_MODE_CAPTURED


# --- automated check: run two copies and compare what they print ---

## The crash test's lane: the first x, from `x0` going outward, where a car's width from `z0` to `z1` has nothing
## standing in it but the ground (the street things the map scatters, lamps and trees, fall where they fall).
func _crash_lane_x(x0: float, z0: float, z1: float) -> float:
	var space := get_world_3d().direct_space_state
	var base_y: float = ground(Vector3(x0, 0.0, (z0 + z1) * 0.5)).y
	for dx in [0.0, 4.0, 8.0, 12.0, -4.0]:
		var box := BoxShape3D.new()
		box.size = Vector3(3.0, 3.0, z1 - z0 + 4.0)
		var q := PhysicsShapeQueryParameters3D.new()
		q.shape = box
		q.transform = Transform3D(Basis(), Vector3(x0 + dx, base_y + 2.0, (z0 + z1) * 0.5))
		var clear := true
		for r in space.intersect_shape(q, 16):
			var who: Object = r["collider"]
			clear = clear and (who is Node and (who as Node).name == "Ground")
		if clear:
			return x0 + dx
	return x0


func _autotest() -> void:
	if not multiplayer.is_server():
		return
	local_player().pitch = 0.37       # looking up a little: the guest must see this (the SYNC aim line)
	Net.share("test_radio_zero", radio.now() - Time.get_unix_time_from_system())      # (both copies are on one machine, so the guest's bot can hold its radio clock against the host's by the machine's own)
	Hooks.on("hurt_felt", func(info): if info.get("known", false): _last_shot_felt = info)
	Hooks.on("player_stance", func(info):
		var who: Node = players.get_node_or_null(str(info.id))
		_stances_seen.append([info.id, info.stance, who.figure.pose if who != null and who.figure else "?", Time.get_ticks_msec()])      # (the time is for reading a failure)
		if info.stance == "swim" and who != null:      # a moment later: how far its body has lain forward
			get_tree().create_timer(0.5).timeout.connect(func():
				if is_instance_valid(who):
					_swims_seen.append([info.id, who.body_mesh.rotation.x, who.swims]))
		if info.stance == "crouch" and who != null:    # a moment later: how tall its body is to hit, and what its legs are doing
			get_tree().create_timer(0.3).timeout.connect(func():
				if is_instance_valid(who):
					_crouches_seen.append([info.id, who.col.shape.height, who.figure.under if who.figure else "?", who.body_mesh.position.y])))
	Hooks.on("player_fell", func(info):
		_falls_seen.append([info.id, info.speed, info.harm])
		combat.heal(info.id))              # (so the rest of the test finds the health it expects)
	# The bot's crime, a crate through the garage window, needs somebody to see it: breaking
	# the town's things unseen is no crime (iteration 122). A passer-by stops beside the bot
	# as it picks the crate up, on the side away from the window.
	Hooks.on("prop_grabbed", func(info):
		var crate: Node3D = info.get("entity")
		var bot: Node3D = players.get_node_or_null(str(info.get("by", 0)))
		if int(info.get("by", 0)) != 1 and bot != null and crate != null and crate.get("def_id") == "base:crate" and not combat_test.has("witness") \
				and Vector2(crate.global_position.x - 18.0, crate.global_position.z + 8.0).length() < 4.0:
			var spot: Vector3 = ground(bot.global_position + Vector3(4.0, 0.0, 1.5))
			Rules.set_value("base:police", 1)      # (off since the guest came: its drive is over now, so nobody is taken out of a car in the middle of it)
			combat_test["witness"] = spawn_entity({"id": "base:pedestrian", "xform": Transform3D(Basis(), spot), "path": [spot], "transient": true, "armed": false}))
	Hooks.on("vehicle_entered", func(info):
		if info.driver != 1:
			_sound_for_bot(info.vehicle))
	# Note where the bot leaves its car. A patrol car may shove the car aside afterwards.
	Hooks.on("vehicle_exited", func(info):
		if info.driver != 1:
			combat_test["bot_seen_driving"] = info.vehicle.driver_seen()      # who was seen at the wheel while the bot drove
			var bot: Node = players.get_node_or_null(str(info.driver))
			combat_test["bot_shirt"] = Look.color_of(bot.figure.roles["shirt"]).to_html(false) if bot and bot.figure and bot.figure.roles.has("shirt") else "?"
			combat_test["bot_id"] = info.driver
			combat_test["bot_left_car_at"] = info.vehicle.position
			combat_test["bot_radio"] = {"left_on": info.vehicle.radio, "own": radio.own_station(info.vehicle)}
			combat_test["bot_car"] = info.vehicle)
	# Park the host's own player far away so Tag cannot pass IT around during the test.
	local_player().position = ground(Vector3(30, 1, 36))
	# Ambient life stays off until the scripted scenario has finished.
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	# One rule changed before the guest joins, one after: both must reach them.
	Rules.set_value("base:player_speed", 1.5)
	# A stack of crates dropped from the air.
	for i in 5:
		_server_spawn({"id": "base:crate", "xform": Transform3D(Basis(), ground(Vector3(-12, 1.0 + i * 1.3, 26)))})
	# A car aimed at the shop window, foot down.
	var car: Vehicle = _server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI), ground(Vector3(-14.5, 0.3, 14)))})
	car.autopilot = true
	car.in_throttle = 1.0
	# A second car on open road, turning, to check which way steering goes.
	var turner: Vehicle = _server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), ground(Vector3(10, 0.3, 24)))})
	turner.autopilot = true
	turner.in_throttle = 1.0
	turner.in_steer = 1.0
	await get_tree().create_timer(2.0).timeout
	print("AUTOTEST turner moved to ", turner.position, " (started at 10, 0.3, 24 facing +X)")
	combat_test["turner_wheel"] = turner.wheel_seen()
	combat_test["turner_steer"] = turner.steer_seen
	combat_test["turner_sweep"] = turner.wheel_sweep()
	combat_test["turner_eye"] = turner.eye_point()
	_car_sound_test(turner)           # (runs alongside)
	_take_car_test()                  # (runs alongside: it does not hold the rest up)
	_aircraft_test()                  # (runs alongside)
	turner.in_throttle = 0.0
	turner.in_brake = 1.0
	await get_tree().create_timer(2.0).timeout
	print("AUTOTEST car at ", car.position, " speed ", car.linear_velocity.length())
	car.in_throttle = 0.0
	car.in_brake = 1.0
	# Streaming: send the host's player to a far block and back, twice. (A player moved in one
	# go has the blocks round them built at once, not a piece at a time, so each of these is a
	# long frame: about 0.3 s for three blocks. The note is for tools/stalls.gd.)
	var me := local_player()
	var far := Vector2i(2, 2)
	var home := me.position
	while not combat_test.has("put_out"):      # (_take_car_test watches the driver it threw out get up and run: with nobody near, the base mod takes them away)
		await get_tree().physics_frame
	city.extra_anchors = [home]      # (the middle of town stays awake: the cars and people of the rest of this test are there, and whether a guest had come in time to keep it so was chance)
	me.position = city.origin(far) + Vector3(0, 1, 0)
	stall_note("the test's own doing: it moved the host's player to a far block or back")
	city.refresh()
	await get_tree().create_timer(0.6).timeout
	stream_test["far_loaded"] = city.is_loaded(far)
	stream_test["far_things"] = _things_in(far)
	me.position = home
	stall_note("the test's own doing: it moved the host's player to a far block or back")
	city.refresh()
	await get_tree().create_timer(0.6).timeout
	stream_test["far_unloaded"] = not city.is_live(far) and city.is_loaded(far)
	stream_test["things_after_unload"] = _things_in(far)
	me.position = city.origin(far) + Vector3(0, 1, 0)
	stall_note("the test's own doing: it moved the host's player to a far block or back")
	city.refresh()
	await get_tree().create_timer(0.6).timeout
	stream_test["things_restored"] = _things_in(far)
	me.position = home
	stall_note("the test's own doing: it moved the host's player to a far block or back")
	city.refresh()
	# Somebody arriving from nowhere (a respawn, a guest joining while the host is elsewhere):
	# the blocks round them are queued and built a piece each step, not all in one frame.
	# Here the somebody is a place the city is told to keep alive. (tools/arrive.gd measures
	# this properly, in several kinds of block and for the player's own arrival.)
	var arrival := {"cell": null, "at_once": true, "ready_s": -1.0, "longest_ms": 0.0}
	for k: Vector2i in city.cells:
		if city.cells[k]["block_id"] == "base:houses" and city.origin(k).distance_to(home) > 500.0 and not city.is_loaded(k):
			arrival["cell"] = k
			break
	if arrival["cell"] != null:
		var arr_to: Vector2i = arrival["cell"]
		city.extra_anchors = [city.origin(arr_to), home]
		city.refresh(false, false)
		arrival["at_once"] = city.is_loaded(arr_to)
		var arr_began := Time.get_ticks_usec()
		var arr_last := arr_began
		while Time.get_ticks_usec() - arr_began < 4000000 and not (city.is_loaded(arr_to) and city.is_live(arr_to)):
			await get_tree().process_frame
			var arr_now := Time.get_ticks_usec()
			arrival["longest_ms"] = maxf(float(arrival["longest_ms"]), (arr_now - arr_last) / 1000.0)
			arr_last = arr_now
		if city.is_loaded(arr_to) and city.is_live(arr_to):
			arrival["ready_s"] = (Time.get_ticks_usec() - arr_began) / 1000000.0
	city.extra_anchors = []
	stream_test["arrival"] = arrival
	print("AUTOTEST streaming ", stream_test, " ", city.stats)
	# With a guest coming (tools/test.ps1), the rest is for two: what the guest's bot does and what is
	# done here answer each other, so it waits for the guest, not for how long a machine takes to load
	# one. (Here, after the moves above: each stops this copy for a third of a second or more, and with
	# a guest that loaded quickly they fell in the middle of its carrying and driving.)
	if "--await-guest" in OS.get_cmdline_user_args():
		while players.get_child_count() < 2:
			await get_tree().physics_frame
		print("AUTOTEST the guest came at %.1f s" % (Time.get_ticks_msec() / 1000.0))
		Rules.set_value("base:police", 0)  # (until its bot picks up the crate for its crime: the "witness", above)
		Net.share("test_met", true)        # (its bot begins on this)
		await get_tree().create_timer(3.0).timeout
	Net.share("test_met", true)
	autotest_met = true
	Rules.set_value("base:time_of_day", 20.5)
	Modes.start("base:tag")
	# Ambient life: switch it on for a few seconds, then off again so nothing is moving at the end.
	await get_tree().create_timer(6.0).timeout
	Rules.set_value("base:pedestrians", 4)
	Rules.set_value("base:traffic", 2)
	await get_tree().create_timer(4.5).timeout
	print("AUTOTEST ambient ", Hooks.get_node("base_ambient").stats)
	Rules.set_value("base:pedestrians", 0)
	Rules.set_value("base:traffic", 0)
	# Combat. Damage with nobody to blame, so the police stay out of it.
	var victim: Node = _server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), ground(Vector3(40, 1, 36))), "transient": true})
	combat_test["npc_has_figure"] = victim.figure != null and victim.figure.parts.size() >= 11 and (victim.figure.roles.has("trousers") if victim.figure.painted.is_empty() else load("res://core/painted_rig.gd").image_of(victim.figure._model) != null)      # (a painted person wears their picture: no role to colour)
	combat.damage(victim, 40.0)
	combat_test["npc_hurt"] = is_equal_approx(victim.health, 60.0) and not victim.dead
	combat.damage(victim, 100.0)
	combat_test["npc_dead"] = victim.dead
	victim.queue_free()
	var wreck: Node = _server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(), ground(Vector3(46, 0.5, 36))), "transient": true})
	combat.damage(wreck, 10.0)
	combat_test["car_survives_a_scratch"] = not wreck.wrecked
	combat.damage(wreck, 1000.0)
	combat_test["car_wrecked"] = wreck.wrecked
	wreck.queue_free()
	# A pedestrian near a gunshot runs away from it.
	var runner_at: Vector3 = ground(Vector3(40, 1, 36))
	var runner: Node = _server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), runner_at), "path": [runner_at], "transient": true, "armed": false})      # (someone with a gun of their own does not run)
	await get_tree().create_timer(0.8).timeout
	get_tree().call_group("npcs", "hear_shot", runner_at + Vector3(-5, 0, 0), 45.0)
	await get_tree().create_timer(1.5).timeout
	combat_test["npc_fled"] = runner.scared > 0.0 and not runner.dead and runner.position.x - runner_at.x > 3.0
	runner.queue_free()
	# Limbs. A hit lands on a body part; enough damage to a limb takes it off.
	var limb_at: Vector3 = ground(Vector3(40, 1, 44))
	# Empty hands: the host's own player, nothing selected, throws the punch the bare_hands weapon describes (into the air).
	var host_me: Node3D = players.get_node_or_null("1")
	combat_test["bare_punch"] = host_me != null and host_me.weapon == "" and combat.bare != "" and combat.fire(1, combat.bare, host_me.global_position + Vector3(0, 3.5, 0))
	# ...and that punch puts the fists up, for the seconds its file says ("Hands" is fists and hands as one choice).
	await get_tree().create_timer(0.3).timeout
	combat_test["fists_up"] = [snappedf(float(host_me.fists_up), 0.1), str(host_me.figure.pose) if host_me.figure else "-"] if host_me else [0.0, "-"]
	# Fight or run: someone a player punches goes after them if they are one who hits back, and runs if not; a bullet makes nobody fight.
	var reactions: Array = []
	var angry_events := int(Hooks.counts.get("npc_angry", 0))
	for case in [[true, combat.bare], [false, combat.bare], [true, "base:pistol"]]:
		var at: Vector3 = limb_at + Vector3(4.0 + reactions.size() * 2.0, 0.0, 3.0)
		var someone: Node = _server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), at), "path": [at], "fighter": case[0]})
		someone._provoked(1, {"weapon": case[1]})       # (not hurt(): that would be a crime in the host's name, and bring the police into the tests that follow)
		reactions.append([someone.angry > 0.0 and someone.foe == 1, someone.scared > 0.0])
		someone.queue_free()         # (before they are back on their feet)
	var nerve := 0
	for n in 400:
		if load("res://core/figure.gd").number_for(n, "nerve") % 1000 < int(float(Mods.defs["base:pedestrian"].get("fights_back", 0.0)) * 1000.0):
			nerve += 1
	combat_test["fight_or_run"] = {"reactions": reactions, "events": int(Hooks.counts.get("npc_angry", 0)) - angry_events, "of_400": nerve}
	var amputee: Node = _server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), limb_at), "path": [limb_at]})
	await get_tree().create_timer(0.3).timeout
	amputee.freeze = true          # stays put, so the guest's copy can be compared at the end
	amputee.guard = true           # ...fists up and two blows thrown, as far as anyone can see (see "SYNC fists")
	amputee.strikes = 2
	var fig: Node3D = amputee.figure
	var head_at: Vector3 = fig.parts["head"].global_position + Vector3.UP * 0.15
	var arm_at: Vector3 = fig.parts["forearm_l"].global_position + Vector3.DOWN * 0.15
	combat_test["hit_finds_part"] = [fig.part_at(head_at), fig.part_at(arm_at), fig.part_at(amputee.global_position + amputee.global_basis.z * 0.3 + Vector3.UP * 0.3)]
	combat.damage(amputee, 20.0, 0, {"at": arm_at})
	combat_test["limb_holds_at_first"] = amputee.lost == "" and is_equal_approx(amputee.health, 88.0)
	combat.damage(amputee, 20.0, 0, {"at": arm_at})
	combat_test["limb_severed"] = amputee.lost == "forearm_l" and not fig.parts.has("forearm_l") and amputee.bleed > 0.0 and is_equal_approx(amputee.health, 76.0)
	combat_test["stump_capped"] = fig.parts.has("upper_arm_l") and fig.parts["upper_arm_l"].get_node_or_null("Stump") != null
	combat_test["debris"] = get_tree().get_nodes_in_group("debris").size()
	amputee.bleed = 0.0            # keep this one alive
	var other_arm: Vector3 = fig.parts["forearm_r"].global_position + Vector3.DOWN * 0.15
	combat.damage(amputee, 35.0, 0, {"at": other_arm, "sever": false})      # fists: over the limit, but they do not sever
	Rules.set_value("base:gore", false)
	combat.damage(amputee, 10.0, 0, {"at": other_arm})
	Rules.set_value("base:gore", true)
	combat_test["no_sever_when_off"] = amputee.lost == "forearm_l" and not amputee.dead
	var headless_one: Node = _server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), limb_at + Vector3(3, 0, 0)), "path": [limb_at], "transient": true})
	await get_tree().create_timer(0.3).timeout
	var top: Vector3 = headless_one.figure.parts["head"].global_position + Vector3.UP * 0.15
	combat.damage(headless_one, 25.0, 0, {"at": top})
	combat_test["head_shot_counts_double"] = is_equal_approx(headless_one.health, 50.0) and not headless_one.dead
	combat.damage(headless_one, 25.0, 0, {"at": top})
	combat_test["losing_head_kills"] = headless_one.dead and headless_one.lost == "head"
	var legs: Node = _server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), limb_at + Vector3(-3, 0, 0)), "path": [limb_at + Vector3(-9, 0, 0)], "transient": true})
	await get_tree().create_timer(0.3).timeout
	combat.damage(legs, 45.0, 0, {"at": legs.figure.parts["shin_l"].global_position + Vector3.DOWN * 0.2})
	var bled_from: float = legs.health
	await get_tree().create_timer(1.0).timeout
	combat_test["leg_loss_fells_and_bleeds"] = legs.lost == "shin_l" and legs.legless and legs.health < bled_from - 2.0
	# Limp bodies. Down means loose: the fallen one has every limb it still owns hanging free.
	combat_test["fallen_is_limp"] = legs.limp and legs._limp.bodies.size() == 8 and headless_one.limp and headless_one._limp.bodies.size() == 8
	# One more is killed and left lying, so both machines can report it limp at the end.
	var faller: Node = _server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), limb_at + Vector3(-6, 0, 3)), "path": [limb_at + Vector3(-6, 0, 3.2)], "transient": true})
	faller.corpse_time = 600.0        # (bodies are cleared after 20 s; this one is looked at when the test ends, however long the bot's arrest took)
	combat.damage(faller, 500.0)
	combat_test["limp_body"] = faller
	headless_one.queue_free()
	legs.queue_free()
	# One more is blown apart by a grenade at their feet and left lying: the torso and hips
	# break into chunks on every machine ("SYNC broken"; walaby, v0.154: "The torso seems to
	# stay intact during a direct explosion"). Through damage() with the details a burst gives
	# (combat.explode), not a burst itself: the guest's launcher check counts every burst it sees.
	var blown: Node = _server_spawn({"id": "base:pedestrian", "xform": Transform3D(Basis(), limb_at + Vector3(-12, 0, 6)), "path": [limb_at + Vector3(-12, 0, 6.2)], "transient": true})
	blown.corpse_time = 600.0
	await get_tree().create_timer(0.3).timeout
	var burst_at: Vector3 = blown.figure.global_position + Vector3(0.3, 0.1, 0)
	combat.damage(blown, 200.0, 0, {"weapon": "base:grenade_launcher", "at": burst_at, "dir": Vector3.UP, "from": burst_at, "floors": true, "blast": true, "pulp": burst_at, "fling": 10.0})
	combat_test["blown"] = blown
	combat_test["blown_apart"] = blown.dead and blown.figure.broken.has("torso") and blown.figure.broken.has("hips") and not blown.figure.parts.has("torso") \
		and int(blown.figure.chunks_made.get("torso", 0)) == int(blown.figure.def["parts"]["torso"]["breaks"]["chunks"])
	# Cars in parts. Shots take panels off; a hard crash takes off whatever met the wall.
	var car_at: Vector3 = ground(Vector3(52, 0.5, 44))
	var banger: Node3D = _server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(), car_at)})
	await get_tree().create_timer(0.6).timeout
	var cfig: Node3D = banger.figure
	combat_test["car_model"] = cfig != null and cfig.parts.size() == 19 and banger._wheels.size() == 4 and cfig.parts["wheel_fl"].get_parent() is VehicleWheel3D
	if cfig:
		var door_at: Vector3 = cfig.parts["door_fl"].global_transform * cfig.parts["door_fl"].mesh.get_aabb().get_center()
		var lamp_at: Vector3 = cfig.parts["headlight_r"].global_transform * cfig.parts["headlight_r"].mesh.get_aabb().get_center()
		combat_test["car_hit_finds_part"] = [cfig.part_at(door_at), cfig.part_at(lamp_at), cfig.part_at(banger.global_position + Vector3.UP * 1.56)]
		Rules.set_value("base:vehicle_damage", false)
		combat.damage(banger, 100.0, 0, {"at": door_at})
		combat_test["car_whole_when_rule_off"] = banger.lost == ""
		Rules.set_value("base:vehicle_damage", true)
		combat.damage(banger, 5.0, 0, {"at": door_at})
		combat_test["car_door_off"] = banger.lost == "door_fl" and not cfig.parts.has("door_fl") and is_equal_approx(banger.health, 300.0 - 105.0 * 0.6)
		# A crash: a car thrown nose first at a dumpster that will not move.
		var lane_x := _crash_lane_x(58.0, 40.0, 50.0)       # (the lane is looked for: a lamp post or a tree stands wherever the map's street things fall, and stopped the car dead short of the dumpster)
		var block: Node = _server_spawn({"id": "base:dumpster", "xform": Transform3D(Basis(), ground(Vector3(lane_x, 0.7, 50))), "frozen": true, "transient": true})
		var crasher: Node3D = _server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(), ground(Vector3(lane_x, 0.5, 40))), "transient": true})
		await get_tree().create_timer(0.8).timeout
		var crashes_before := int(Hooks.counts.get("vehicle_crashed", 0))
		crasher.linear_velocity = Vector3(0, 0, 14)
		await get_tree().create_timer(1.2).timeout
		combat_test["crash"] = [crasher.lost, snappedf(crasher.health, 1.0), int(Hooks.counts.get("vehicle_crashed", 0)) - crashes_before]
		combat_test["crash_ok"] = crasher.lost.begins_with("bumper_f,headlight_l") and crasher.health < 290.0 and not crasher.lost.contains("bumper_r") and not crasher.lost.contains("boot") and not crasher.lost.contains("door")
		combat_test["parked_car_untouched"] = banger.lost == "door_fl"
		# Harm that shows on parts still on the car (for the guest to see too: core/test_bot.gd looks for exactly this car).
		banger.hurt(50.0, 0, {"part": "bonnet"})
		banger.hurt(25.0, 0, {"part": "door_fr"})
		banger.hurt(16.0, 0, {"part": "windscreen"})
		await get_tree().create_timer(0.2).timeout
		combat_test["car_marks"] = banger.marks
		combat_test["car_marks_ok"] = banger.marks == "bonnet:2,door_fr:g,windscreen:c" and banger.lost == "door_fl" and int(cfig.dented.get("bonnet", 0)) == 2 and cfig.paneless.has("door_fr") and cfig.cracked.has("windscreen")
		block.queue_free()
		crasher.queue_free()
		# A building's window, shot out (for the guest to see too: core/test_bot.gd waits for it).
		var pane_at: Vector3 = windows.nearest(Vector3(58, 5, 50), 80.0)
		var pane_broke: bool = pane_at != Vector3.INF and windows.shot(pane_at)
		await get_tree().create_timer(0.2).timeout
		combat_test["window"] = [pane_at.snappedf(0.1), windows.broken.size(), windows.shown()]
		combat_test["window_ok"] = pane_broke and windows.broken.size() == 1 and windows.shown() == 1 and Net.shared.get("windows", PackedVector3Array()).size() == 1
	_pickup_test()        # runs alongside what follows (not awaited), so the rest of the test keeps its timing
	# The bot ends its run by shooting the host's player twice. Then kill the bot and watch it come back.
	# (Judged by the host's own health: a count of every "player_hurt" fills up early, since
	# the guest is charged for its fall and shot at by the police before it gets here.)
	# (Every hurt to the host's own player from here on is printed with its time: when a check
	# about the bot's two shots fails, this says what landed and when.)
	# (Kept and printed later, not printed as they land: this copy's output goes to a file, and
	# writing one line to it took 2.5 to 36 ms, measured 2026-12-05. Three in one frame made a
	# frame of 65 to 98 ms out of 0.3 ms of the game's own work, and the checks on what a hurt
	# sounds like, which count on frames being on time, failed two runs in four.)
	Hooks.on("player_hurt", func(info):
		if int(info.get("id", 0)) == 1:
			_host_hurts.append("%.1f by %d at %.2f s, health now %.1f" % [float(info.get("amount", 0.0)), int(info.get("by", 0)), Time.get_ticks_msec() / 1000.0, float(info.get("health", 0.0))]))
	var waited := 0.0
	while combat.health_of(1) > 70.0 and waited < 45.0:      # (the bot shoots when the police have finished with it, and they are called after its drive)
		await get_tree().create_timer(0.2).timeout
		waited += 0.2
	combat_test["host_health_after_two_shots"] = combat.health_of(1)
	combat.heal(1)                 # whole again, whatever the bot hit
	Hooks.on("hit_seen", func(info): _hits_seen.append(info))
	_hurt_test_alongside()         # not awaited either: the two copies are compared at a set time, so this test must not grow longer
	print("AUTOTEST shots landed at ", Time.get_ticks_msec() / 1000.0, " s")
	_fire_test_alongside()         # not awaited, for the same reason; it starts here because the guest's launcher check is over by now
	# Dying wipes a player's heat, so let the police finish catching the bot first.
	while int(Hooks.counts.get("player_busted", 0)) < 1 and waited < 47.0:
		await get_tree().create_timer(0.2).timeout
		waited += 0.2
	print("AUTOTEST bust seen at ", Time.get_ticks_msec() / 1000.0, " s")
	var guest: Node = null
	for p in players.get_children():
		if p.peer_id != 1:
			guest = p
	if guest:
		# A player loses a limb the same way, cannot fire without the hand, and a full heal puts it back.
		# (First a scratch from four metres to one side, for the guest to feel: see core/test_bot.gd.)
		var scratch_from: Vector3 = guest.global_position + Vector3(4, 0, 0)
		var flinches_before: int = guest.figure.flinches
		combat.damage(guest, 1.0, 0, {"from": scratch_from})
		await get_tree().physics_frame
		await get_tree().physics_frame
		# Everyone is shown it: the body flinches away from where it came from, and is heard.
		var on_guest := func() -> Array: return _hits_seen.filter(func(h): return h["id"] == guest.peer_id)
		var first: Array = on_guest.call()
		var hit_seen := {"scratch": first.size(), "from_off": snappedf(first[0]["from"].distance_to(scratch_from), 0.01) if first.size() == 1 else -1.0,
			"flinched": first.size() == 1 and first[0]["flinched"], "voiced": first.size() == 1 and first[0]["voiced"],
			"way": guest.figure.global_basis.orthonormalized() * guest.figure._flinch_way, "pitch": snappedf(guest.figure.voice_pitch(), 0.01)}
		var hand_at: Vector3 = guest.figure.parts["forearm_r"].global_position + Vector3.DOWN * 0.15
		combat.damage(guest, 20.0, 0, {"at": hand_at})
		combat.damage(guest, 20.0, 0, {"at": hand_at})
		await get_tree().create_timer(0.3).timeout
		var both: Array = on_guest.call()
		hit_seen["two_in_a_tick"] = both.size() - first.size()      # two hits in one tick are one to look at...
		hit_seen["again"] = both.size() == 2 and both[1]["flinched"] and not both[1]["voiced"]      # ...and the body is not heard twice in a third of a second
		hit_seen["flinches"] = guest.figure.flinches - flinches_before
		combat_test["hit_seen"] = hit_seen
		combat_test["player_limb"] = combat.lost_of(guest.peer_id) == ["forearm_r"] and Net.shared.get("lost", {}).get(guest.peer_id, []) == ["forearm_r"] and not guest.figure.parts.has("forearm_r") and not combat.fire(guest.peer_id, "base:pistol", guest.global_position + Vector3(0, 1, -5))
		combat.heal(guest.peer_id)
		await get_tree().create_timer(0.3).timeout
		combat_test["full_heal_restores"] = combat.lost_of(guest.peer_id).is_empty() and guest.figure.parts.has("forearm_r") and is_equal_approx(combat.health_of(guest.peer_id), combat.max_health())
		# A shot at a car reaches its driver, weakened by the bodywork.
		var cab: Node = _server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(), ground(Vector3(46, 0.5, 40))), "transient": true})
		cab.driver_id = guest.peer_id
		combat.damage(cab, 100.0, 0, {"weapon": "base:pistol"})
		combat_test["driver_health"] = combat.health_of(guest.peer_id)
		cab.driver_id = 0
		cab.queue_free()
		# They die with the hand gone (in the same tick as the killing blow, for the guest's own count of hurts)...
		hand_at = guest.figure.parts["forearm_r"].global_position + Vector3.DOWN * 0.15
		combat.damage(guest, 20.0, 0, {"at": hand_at})
		combat.damage(guest, 20.0, 0, {"at": hand_at})
		combat_test["died_one_handed"] = combat.lost_of(guest.peer_id) == ["forearm_r"]
		# This death waits for a click (base:respawn_on_click, walaby 2026-12-06: "wait for player
		# click to respawn"). The guest's bot clicks at once, which is too soon and not heard, then
		# again 1.5 s after the respawn time (core/test_bot.gd, _watch_own_death).
		Rules.set_value("base:respawn_on_click", true)
		Rules.set_value("base:wake_places", 0)       # (a death wakes at the nearest hospital since item 607; this check is of the map's own spawn, as tools/come_back.gd's no-answer cases are, and tools/wake_places.gd checks the hospital)
		await get_tree().create_timer(0.2).timeout
		combat.damage(guest, 1000.0)
		combat_test["guest_died"] = combat.is_dead(guest.peer_id)
		await get_tree().create_timer(float(Rules.get_value("base:respawn_time", 3.0)) + 0.8).timeout
		combat_test["guest_waits"] = combat.is_dead(guest.peer_id)
		var waited_from := Time.get_ticks_msec()
		while combat.is_dead(guest.peer_id) and Time.get_ticks_msec() - waited_from < 4000:
			await get_tree().physics_frame
		combat_test["guest_clicked_back_in"] = (Time.get_ticks_msec() - waited_from) / 1000.0
		Rules.set_value("base:respawn_on_click", false)
		await get_tree().create_timer(0.8).timeout
		var at: Array = map.get("spawn", [0, 1, 6])
		combat_test["guest_back"] = is_instance_valid(guest) and combat.health_of(guest.peer_id) == combat.max_health() and guest.position.distance_to(ground(Vector3(at[0], at[1], at[2]))) < 4.0
		Rules.set_value("base:wake_places", 1)
		# ...and come back whole. So does somebody the police catch (walaby's friend came back one-armed).
		combat_test["back_whole"] = combat_test.get("died_one_handed", false) and combat.lost_of(guest.peer_id).is_empty() and guest.figure.parts.has("forearm_r")
		hand_at = guest.figure.parts["forearm_r"].global_position + Vector3.DOWN * 0.15
		combat.damage(guest, 20.0, 0, {"at": hand_at})
		combat.damage(guest, 20.0, 0, {"at": hand_at})
		var caught_one_handed: bool = combat.lost_of(guest.peer_id) == ["forearm_r"]
		await get_tree().create_timer(0.3).timeout      # (long enough for the guest's machine to show the hand gone before it is back)
		Hooks.emit("player_busted", {"id": guest.peer_id})
		await get_tree().physics_frame
		await get_tree().physics_frame
		combat_test["caught_whole"] = caught_one_handed and combat.lost_of(guest.peer_id).is_empty() and guest.figure.parts.has("forearm_r") and is_equal_approx(combat.health_of(guest.peer_id), combat.max_health())
	# A car at speed hits the host's own player: hurt and thrown.
	combat.heal(1)
	var walker := local_player()
	var stood: Vector3 = walker.position
	var rammer: Node = _server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(), stood + Vector3(0, 0.3, -6)), "transient": true})
	rammer.linear_velocity = Vector3(0, 0, 9)
	await get_tree().create_timer(1.0).timeout
	combat_test["run_over_health"] = combat.health_of(1)
	combat_test["run_over_thrown"] = walker.position.distance_to(stood)
	rammer.queue_free()
	# A patrol car with a clear view of a wanted player fires.
	var cop: Node3D = _server_spawn({"id": "base:police_car", "xform": Transform3D(Basis(), walker.position + Vector3(10, 0.3, 0)), "transient": true})
	await get_tree().create_timer(0.3).timeout
	var shots_before: int = combat.stats["shots"]
	# (If something stands between them the car rightly holds its fire, and the check below fails. Say what it was.)
	var sight := PhysicsRayQueryParameters3D.create(cop.global_position + Vector3.UP * 1.5, walker.global_position + Vector3.UP * 1.0)
	sight.exclude = [cop.get_rid()]
	var between := cop.get_world_3d().direct_space_state.intersect_ray(sight)
	combat_test["police_view"] = "clear" if between.is_empty() or between.collider == walker else "%s (%s) at %s; the player at %s, dead %s" % [between.collider.name, between.collider.get_parent().name, between.position, walker.global_position, combat.is_dead(1)]
	combat_test["police_fired"] = Hooks.get_node("base_police").shoot_from(self, cop, walker) and combat.stats["shots"] == shots_before + 1
	# A wanted passenger (item 704): the sedan between them holds the target in a seat, so the car still fires.
	var sedan: Node3D = _server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(), walker.position + Vector3(5, 0.3, 0)), "transient": true})
	await get_tree().create_timer(0.3).timeout
	if is_instance_valid(sedan) and sedan.has_method("seat_of") and sedan.riders.size() > 0:
		# Seat the player for real (the path the game uses), then check the sedan stands in the line of sight.
		walker.pending_ride = sedan
		sedan.request_ride(0)
		for _i in 6:
			await get_tree().physics_frame
		var seated: bool = sedan.seat_of(1) >= 0
		var sight2 := PhysicsRayQueryParameters3D.create(cop.global_position + Vector3.UP * 1.5, walker.global_position + Vector3.UP * (0.6 if walker.in_car else 1.0))
		sight2.exclude = [cop.get_rid()]
		var hit2 := cop.get_world_3d().direct_space_state.intersect_ray(sight2)
		var blocked: bool = not hit2.is_empty() and hit2.collider == sedan
		var shots_pass: int = combat.stats["shots"]
		var pass_ok: bool = Hooks.get_node("base_police").shoot_from(self, cop, walker)
		combat_test["police_fired_passenger"] = seated and blocked and pass_ok and combat.stats["shots"] == shots_pass + 1
		combat_test["police_passenger_view"] = "seated %s, sedan in the way %s" % [seated, blocked]
		combat_test["police_passenger_view"] += ", hit %s, player at %s, sedan at %s, fired %s, shots %d to %d" % [hit2.get("collider"), walker.global_position, sedan.global_position, pass_ok, shots_pass, combat.stats["shots"]]
		walker.pending_ride = null    # (the headless body never boards on its own; the host's seat is what the police read)
		sedan.drop_rider(1)      # so the seat does not leak into the next test
	sedan.queue_free()
	cop.queue_free()
	await get_tree().create_timer(0.3).timeout
	combat.heal(1)
	# Leave the guest missing an arm (not bleeding), so both copies can report the same body at the end.
	if guest and is_instance_valid(guest):
		Rules.set_value("base:bleeding", 0)
		var left_at: Vector3 = guest.figure.parts["forearm_l"].global_position + Vector3.DOWN * 0.15
		combat.damage(guest, 20.0, 0, {"at": left_at})
		combat.damage(guest, 20.0, 0, {"at": left_at})
	# A throw while in a vehicle is not kept for later (walaby, 2026-12-06: a shell into his tank
	# threw him "super high up in the air" when he came back), and none survives a respawn.
	var tank_seat: Node = _server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(), ground(Vector3(walker.position.x + 6, 0.5, walker.position.z))), "transient": true})
	await get_tree().physics_frame
	walker.vehicle = tank_seat
	walker.in_car = true
	combat.damage(walker, 5.0, 0, {"dir": Vector3(1, 0, 0), "floors": true, "throw": 30.0, "lift": 1.0})
	walker.shove(Vector3(0, 40, 0))
	combat_test["no_throw_kept_in_car"] = walker._knock
	walker.vehicle = null
	walker.in_car = false
	tank_seat.queue_free()
	walker._knock = Vector3(3, 40, 0)
	walker.teleport(walker.position)
	combat_test["no_throw_after_teleport"] = walker._knock
	combat.heal(1)
	print("AUTOTEST combat ", combat_test, " ", combat.stats, " at ", Time.get_ticks_msec() / 1000.0, " s")
	autotest_done = true


## Test helper: what is painted across every lane that runs into a junction, and whether
## the rules hold everywhere. "print" is a fingerprint of all of it: the same on every machine.
func _road_lines() -> Dictionary:
	var out := {"main": 0, "stop": 0, "give_way": 0, "light": 0, "clear": 0, "bends": 0, "bend_lines": 0, "main_blocked": 0, "side_free": 0, "mixed": 0, "print": 0,
		"signals": city.signals.size(), "signal_clash": 0, "signal_never": 0, "signal_posts": get_tree().get_nodes_in_group("traffic_lights").size()}
	for j in city.signals:               # traffic lights: through the whole round, no two roads whose paths cross are let go together, and each gets its turn
		var arms_here: Array = city.roads[j].filter(func(n): return city.roads.get(n, []).has(j)) + city.ways.into.get(j, [])      # (every road traffic comes in along)
		var went: Dictionary = {}
		for step in city.SIGNAL_ROUND:
			var going: Array = []
			for n in arms_here:
				if city.light_for(n, j, step) != "red":
					going.append(((city.corner_pos(j) - city.corner_pos(n)) * Vector3(1, 0, 1)).normalized())
					went[n] = true
			for p in going.size():               # (let go together, two roads must lie in one line: straight on from each other, or the same way)
				for q in range(p + 1, going.size()):
					if absf(going[p].dot(going[q])) < 0.9:
						out["signal_clash"] += 1
		if went.size() != arms_here.size():
			out["signal_never"] += 1
	for seg in city.road_segments():
		if city.road_rank(seg[0], seg[1]) > 0:
			out["main"] += 1
		for pair in [[seg[0], seg[1]], [seg[1], seg[0]]]:
			var a: Vector2i = pair[0]
			var b: Vector2i = pair[1]
			var kind: String = city.line_at(a, b)
			out["clear" if kind == "" else kind] += 1
			out["print"] = (out["print"] * 31 + hash([a, b, kind, city.road_rank(a, b)])) % 1000000007
			var arms: Array = city.roads[b]
			if arms.size() == 2:
				out["bends"] += 1
				if kind != "":
					out["bend_lines"] += 1
			if arms.size() <= 2:
				continue
			var mine: int = city.road_rank(a, b)
			var best := mine
			var kinds_here: Dictionary = {}
			for n in arms:
				best = maxi(best, city.road_rank(n, b))
				kinds_here[city.line_at(n, b)] = true
			if mine == best and kind == "give_way":
				out["main_blocked"] += 1          # the most important road here told to give way
			if mine < best and kind != "give_way" and kind != "light":
				out["side_free"] += 1             # a lesser road with nothing to make it wait
			if kinds_here.size() > 1 and (kinds_here.has("light") or (kinds_here.has("stop") and kinds_here.has("give_way"))):
				out["mixed"] += 1                 # one junction, two sets of rules
	return out


## Test helper: put each gun's model in the hand of a figure made for the purpose, and measure.
## "names" is one entry per gun (id=triangles/pose): the same on every machine.
## Who is seen at the wheel of every vehicle, and whether the vehicle files are in order.
func _drivers_seen() -> Dictionary:
	var out := {"files": 0, "broken": [], "triangles": 0, "game": 0, "players": 0, "empty": 0, "wrong": [], "off_list": [], "list": []}
	for id in Mods.defs:
		if str(Mods.defs[id].get("kind", "")) != "vehicle":
			continue
		var d: Dictionary = Mods.defs[id].get("driver", {})
		if d.is_empty():
			continue
		out["files"] += 1
		var model: Node3D = Mods.model(Mods.model_path(str(Mods.defs[id].get("mod_dir", "")), str(d.get("model", ""))))      # (as the vehicle finds it: "base:models/driver.glb" is another mod's)
		if model == null or not (d.get("seat") is Array and d["seat"].size() == 3):
			out["broken"].append(id)
			continue
		var triangles := 0
		for mi in model.find_children("*", "MeshInstance3D", true, false):
			triangles += mi.mesh.get_faces().size() / 3
		out["triangles"] = maxi(out["triangles"], triangles)
		model.free()
	for e in entities.get_children():
		if not e.is_in_group("vehicles"):
			continue
		var seen: Dictionary = e.driver_seen()
		var should: int = e.driver_id if e.driver_id != 0 else (0 if e.autopilot and not e.seat_left else -1)
		if not e._driver_def.has("model"):
			should = -1
		if e.driverless and e.driver_id == 0:      # a driverless vehicle (a robot bus, item 321) drives an empty cab
			should = -1
		if int(seen["who"]) != should:
			out["wrong"].append("%s shows %d, should show %d" % [e.name, seen["who"], should])
		if should == 0:
			out["game"] += 1
			# A traffic driver's colours come from the character the vehicle file names.
			var npc: Dictionary = Mods.defs.get(str(e._driver_def.get("looks", "")), {})
			var shirts: Array = npc.get("colors", [])
			var fixed: Dictionary = e._driver_def.get("colors", {})
			var shirt := str(seen["colors"].get("shirt", ""))
			var allowed: Array = [str(fixed["shirt"]).trim_prefix("#")] if fixed.has("shirt") else shirts.map(func(c): return str(c).trim_prefix("#"))
			if not allowed.has(shirt):
				out["off_list"].append("%s shirt %s" % [e.name, shirt])
		elif should > 0:
			out["players"] += 1
		else:
			out["empty"] += 1
		if should >= 0:
			out["list"].append("%s=%d/%s/%s/%s" % [e.name, seen["who"], seen["colors"].get("shirt", "-"), seen["colors"].get("skin", "-"), seen["colors"].get("hair", "-")])
	out["list"].sort()
	return out


## Guns are held to 200 triangles each, but for these named exceptions, with their own limit. The M4 (base:smg) is
## five times any other gun, carried by every armed officer; it is to be looked at on the PC (a leaner one beside
## it, the Expensive Way rule). Decided by the manager, 2026-12-23: no class limit, a short list.
## The example mod's rivet gun uses the flamethrower model (852 triangles); the check never measured it (its
## "base:" model path was not resolved, so it was "missing"). Kept at 900 by the manager, 2026-12-23: to be looked at with the M4.
const GUN_TRIANGLES := 200
const GUN_TRIANGLE_EXCEPTIONS := {"base:smg": 1100, "example_weapon:rivet_gun": 900}


func _guns_in_hand() -> Dictionary:
	var out := {"guns": 0, "excepted": [], "over": [], "held": 0, "posed": 0, "muzzles": 0, "triangles": 0, "names": [], "emptied": false, "no_pose": [], "aims": 0, "kicks": 0}
	var Figure := load("res://core/figure.gd")
	var Batch := load("res://core/batch.gd")
	var fig: Node3D = Figure.new()
	if not fig.build(Player.FIGURE):
		fig.free()
		return out
	add_child(fig)
	var part: Node3D = fig.parts.get(str(fig.def.get("holds", "")))
	for part_name in fig.def.get("aims", []):          # the parts that tip with the aim are real parts
		if fig.parts.has(str(part_name)):
			out["aims"] += 1
	for id in combat.weapons:          # (every weapon, the bare_hands one too)
		var w: Dictionary = combat.weapons[id]
		for key in ["pose", "strike_pose"]:             # every pose a weapon asks for is in the figure file
			if w.has(key) and not fig.def.get("poses", {}).has(str(w[key])):
				out["no_pose"].append("%s %s" % [id, w[key]])
		if float(w.get("kick", 0.0)) > 0.0:
			out["kicks"] += 1
		if not w.has("model"):
			continue
		out["guns"] += 1
		var pose := str(w.get("pose", "aim"))
		var model: Node3D = Mods.model(Mods.model_path(str(w.get("mod_dir", "")), str(w["model"])))
		if model == null:
			out["names"].append("%s=missing" % id)
			continue
		var tris := 0
		var box := AABB()
		for mi in model.find_children("*", "MeshInstance3D", true, false):
			tris += Batch.triangles(mi.mesh)
			box = box.merge(mi.transform * mi.mesh.get_aabb()) if box.has_volume() else mi.transform * mi.mesh.get_aabb()
		if GUN_TRIANGLE_EXCEPTIONS.has(id):
			out["excepted"].append("%s=%d of %d" % [id, tris, GUN_TRIANGLE_EXCEPTIONS[id]])
			if tris > int(GUN_TRIANGLE_EXCEPTIONS[id]):
				out["over"].append(id)
		else:
			out["triangles"] = maxi(out["triangles"], tris)
		out["names"].append("%s=%d/%s" % [id, tris, pose])
		# The muzzle the file names is at the front end of the model, and the grip (zero) is inside it.
		var muzzle: Vector3 = Prop._v3(w.get("muzzle", []), Vector3.ZERO)
		if absf(muzzle.z - box.end.z) < 0.03 and box.grow(0.02).has_point(muzzle) and box.has_point(Vector3(0, 0.01, 0)):
			out["muzzles"] += 1
		if fig.def.get("poses", {}).has(pose):
			out["posed"] += 1
		if fig.hold(model):
			if part != null and model.get_parent() == part and model.position.is_equal_approx(fig.hand()) and fig.hand().y < -0.2:
				out["held"] += 1
		else:
			model.free()
	fig.hold(null)
	out["emptied"] = fig.held == null
	fig.queue_free()
	return out


## Testing: both copies of the two-copy test say when they stop for a moment (tools/stalls.gd).
func _watch_stalls() -> void:
	if get_node_or_null("Stalls") == null:
		add_child(load("res://tools/stalls.gd").new())


## Testing: something that might take long has just happened; a long frame right after names it.
func stall_note(what: String) -> void:
	var s := get_node_or_null("Stalls")
	if s:
		s.note(what)


## Testing: after `seconds`, write down where everything is and what this machine shows
## (the DUMP and SYNC lines that tools/test.ps1 compares between the two copies).
## A host running the scripted test does not go by the clock alone: the script takes a
## second or so more or less from run to run, and lists written before its last step
## differ between the copies for no fault of the game's. So the host waits for the script
## to finish, gives its last messages a second to arrive, and tells every guest to write
## its lists at the same moment. A guest's own `seconds` is then only for a host that never says.
func _dump_later(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout
	if multiplayer.is_server() and "--autotest" in OS.get_cmdline_user_args():
		var waited := 0.0
		while not autotest_met:
			await get_tree().create_timer(0.25).timeout
		while not autotest_done and waited < 60.0:
			await get_tree().create_timer(0.25).timeout
			waited += 0.25
		await get_tree().create_timer(1.0).timeout
		print("AUTOTEST the script %s; lists written at %.1f s, %.1f s after the %d s asked for" % ["finished" if autotest_done else "DID NOT FINISH", Time.get_ticks_msec() / 1000.0, waited + 1.0, int(seconds)])
		_dump_now.rpc()
	_dump()


## Testing: the host's scripted test is over; a guest writes its lists now.
@rpc("authority", "call_remote", "reliable")
func _dump_now() -> void:
	_dump()


## Item 482: the load check's count, split. The DUMP lines are everything in `entities`, and some
## of it roams: the traffic and the walkers the ambient keeper puts down "transient" and takes off
## again (out of reach, in at a door, a car retired), topping the street up every half second. A
## dump taken between a taking-off and the next top-up is one short, so the whole count sat on a
## 387/388/389 edge on a slower machine. The gate counts what does not roam (the map's own things,
## stood people, parked cars: no "transient" in their data), which is the same every run; the
## roaming ones are counted beside it, and tools/sweep.json holds them to a range.
func _load_count_line() -> String:
	var fixed := 0
	var walkers := 0
	var cars := 0
	var other := 0
	for e in entities.get_children():
		if not e is Node3D:
			continue
		var data = e.get_meta("data", null)
		if not (data is Dictionary and data.get("transient", false)):
			fixed += 1
		elif e.is_in_group("npcs"):
			walkers += 1
		elif e is VehicleBody3D or e.get("driver_id") != null:
			cars += 1
		else:
			other += 1
	return "LOAD fixed=%d roaming=%d (walkers %d, cars %d, other %d) players=%d" % [fixed, walkers + cars + other, walkers, cars, other, players.get_child_count()]


func _dump() -> void:
	if _dumped:
		return
	_dumped = true
	var dump_began := Time.get_ticks_msec()
	var stalls := get_node_or_null("Stalls")
	if stalls:
		stalls.report()
	var lines: Array = []
	for e in entities.get_children():
		if e is Node3D:
			# Something still rolling (a ball on a hill) is in a different place every moment,
			# so the two copies are only compared on where it is once it has stopped. (Even a
			# creep counts: the two copies do not write their lists at quite the same instant.)
			var rolling: bool = e is RigidBody3D and not e.freeze and e.linear_velocity.length() > 0.08
			lines.append("DUMP %s %.1f %.1f %.1f%s" % [e.name, e.position.x, e.position.y, e.position.z, " moving" if rolling else ""])
	lines.sort()
	print("\n".join(lines))        # (in one go: a print for each of several hundred lines took most of ten seconds when both copies wrote at once)
	print(_load_count_line())
	var rule_ids: Array = Rules.values.keys()
	rule_ids.sort()
	if Hooks.has_node("base_ambient") and multiplayer.is_server():
		print("AMBIENT ", Hooks.get_node("base_ambient").stats)
	var shared_now: Dictionary = Net.shared.duplicate()
	shared_now.erase("signals")          # the traffic lights' clock runs on between one machine's line and the other's
	print("SYNC shared ", shared_now)
	print("SYNC weather ", Weather.sync_text())
	print("SIGNALS clock at %s, lamps show %s" % [Net.shared.get("signals", "nothing"), city.signals_shown()])
	# What each machine actually shows: the parts missing from every body.
	var bodies: Array = []
	for p in players.get_children():
		if p.figure:
			bodies.append("%s=%s" % [p.name, ",".join(p.figure.cuts)])
	for e in entities.get_children():
		if e.get("figure") != null:
			bodies.append("%s=%s" % [e.name, ",".join(e.figure.cuts)])
	bodies.sort()
	print("SYNC bodies ", " ".join(bodies))
	# Who looks like what: hair, beard, build. Worked out from where each was spawned, so both machines must agree.
	var looks: Array = []
	for e in entities.get_children():
		if e.is_in_group("npcs") and e.get("figure") != null:
			looks.append("%s=%s/%s/%.2fx%.2f" % [e.name, e.figure.look.get("hair", "-"), e.figure.look.get("beard", "-"), e.figure.size.x, e.figure.size.y])
	looks.sort()
	print("SYNC looks ", " ".join(looks))
	# Street things are worked out from the map on each machine: the 25 middle blocks must agree.
	var street_count := 0
	var street_sum := 0
	for cx in range(-2, 3):
		for cz in range(-2, 3):
			for t in city.street_things(Vector2i(cx, cz)):
				var at: Vector3 = t["xform"].origin
				street_count += 1
				street_sum = (street_sum * 31 + hash("%s %.1f %.1f %.1f %.2f %d" % [t["id"], at.x, at.y, at.z, t["xform"].basis.get_euler().y, int(t["tint"]) % 12])) % 1000000007
	print("SYNC street %d things, fingerprint %d" % [street_count, street_sum])
	# Which facade each building wears is worked out on each machine too.
	var Facades := load("res://core/building_detail.gd")
	var facade_count := 0
	var facade_sum := 0
	for cx in range(-2, 3):
		for cz in range(-2, 3):
			var land: Dictionary = city._on_land(Vector2i(cx, cz))
			for b in land.get("buildings", []):
				var worn: String = Facades.facade_id(Facades.facade_place(b, Vector3(b["size"][0], b["size"][1], b["size"][2]), land.get("facades", [])))
				if worn != "":
					facade_count += 1
				facade_sum = (facade_sum * 31 + hash(worn)) % 1000000007
	print("SYNC facades %d buildings wear one, fingerprint %d" % [facade_count, facade_sum])
	print("SYNC guns in the hand: %s" % " ".join(_guns_in_hand()["names"]))
	var looking: Array = []
	for p in players.get_children():
		looking.append("%s=%.2f" % [p.name, p.pitch])
	looking.sort()
	print("SYNC aim: " + " ".join(looking))
	print("SYNC drivers: %s" % " ".join(_drivers_seen()["list"]))
	var put_out_name := str(Net.shared.get("test_put_out", ""))
	if put_out_name != "":
		print("SYNC put out: %s wears %s" % [put_out_name, _person_colours(entities.get_node_or_null(put_out_name))])
	var lines_now := _road_lines()
	print("SYNC road lines: %d main stretches, %d stop, %d give way, %d at lights, %d clear, fingerprint %d; %d junctions with lights, %d posts" % [lines_now["main"], lines_now["stop"], lines_now["give_way"], lines_now["light"], lines_now["clear"], lines_now["print"], lines_now["signals"], lines_now["signal_posts"]])
	# Who is lying limp, and how many loose parts each machine has made for them.
	var limp_ones: Array = []
	for e in entities.get_children():
		if e.get("limp") == true and e.get("_limp") != null:
			limp_ones.append("%s=%d" % [e.name, e._limp.bodies.size()])
	limp_ones.sort()
	print("SYNC limp ", " ".join(limp_ones))
	# Whose trunk is broken, and the chunks this machine made of it itself (each machine makes its own).
	var broken_ones: Array = []
	for e in entities.get_children():
		var bf = e.get("figure")
		if bf != null and is_instance_valid(bf) and bf.get("broken") is Array and not bf.broken.is_empty():
			broken_ones.append("%s=%s" % [e.name, ",".join(bf.broken.map(func(p): return "%s:%d" % [p, int(bf.chunks_made.get(p, 0))]))])
	broken_ones.sort()
	print("SYNC broken ", " ".join(broken_ones))
	# Who has their fists up, how many blows each has thrown, and the pose their body is in.
	var fists_up: Array = []
	for e in entities.get_children():
		if e.get("guard") == true:
			fists_up.append("%s blows=%d pose=%s" % [e.name, e.strikes, e.figure.pose if e.figure else "-"])
	fists_up.sort()
	print("SYNC fists: ", " ".join(fists_up))
	print("SYNC mode %s it=%s" % [Modes.current_id, str(Modes.state.get("it", "-"))])
	print("SYNC rules " + " ".join(rule_ids.map(func(r): return "%s=%.2f" % [r, float(Rules.values[r])])))
	print("SYNC radio: " + radio.sync_line())
	print("SYNC car sounds: " + car_sound.sync_line())
	print("SYNC aircraft: " + _aircraft_seen())
	print("SYNC map: " + map_view.sync_line())
	if Hooks.has_node("base_people"):
		print("SYNC people: " + Hooks.get_node("base_people").sync_line())
	var far_seen: Dictionary = far_crowd.census(Vector3(38, 0, 38), 100000.0, [Vector3(38, 0, 38)], [30, 10, true])
	print("SYNC far crowd: at 100000 s on the clock, %d people and %d cars in the distance, fingerprint %d" % [far_seen["people"], far_seen["cars"], far_seen["fingerprint"]])
	print("SYNC block scenes: " + city.scene_sync_line([Vector2i(0, 1)]))      # the police station beside the middle of town, which both copies stand near
	var lists_took := Time.get_ticks_msec() - dump_began
	if multiplayer.is_server() and "--autotest" in OS.get_cmdline_user_args():
		_checks()
	print("DUMP players=%d entities=%d (the lists took %d ms to write, the checks %d ms)" % [players.get_child_count(), entities.get_child_count(), lists_took, Time.get_ticks_msec() - dump_began - lists_took])
	# A guest stays connected after reporting, so its leaving cannot change the host's result.
	if multiplayer.is_server():
		quit_quietly()


## True when every switch on the command line only says who to play with (--host, --solo, --join=,
## --name=): somebody playing. Any other switch makes the run a test or a tool. (Only the switches after
## `--` count: the launcher's and the updater's `--path` are Godot's own, so a player's copy holds; item 334.)
## `given`: a check's switches in place of the command line's.
static func plays_only(given = null) -> bool:
	for arg in (OS.get_cmdline_user_args() if given == null else given):
		if not (arg == "--host" or arg == "--solo" or arg.begins_with("--join=") or arg.begins_with("--name=")):
			return false
	return true


## Stop the game and leave. Sounds that are still playing are stopped first and given a
## moment: the audio system lets go of a sound a little after it is told to, and one cut
## off by the program ending is reported as a leak.
## The host has gone. A test or tool ends there (the two-copy test counts on it); someone
## playing goes back to the title screen and is told why.
func _host_gone() -> void:
	if _ending_note != "":
		leave_to_title(_ending_note)
		return
	for arg in OS.get_cmdline_user_args():
		if not (arg.begins_with("--join=") or arg.begins_with("--name=") or arg.begins_with("--title")):
			quit_quietly()
			return
	if DisplayServer.get_name() == "headless":
		quit_quietly()
		return
	leave_to_title("The host left the game.")


## The host sends the note when the city ends, while the link is still up.
@rpc("authority", "call_remote", "reliable")
func city_ended_note(day: int) -> void:
	_ending_note = "The city ended on day %d. Join again for the next one." % day


func next_city() -> void:
	if multiplayer.is_server() and Modes.current_id == NO_BULL and Modes.state.has("ended"):
		leave_to_title(NEXT_SOLO if Net.solo else NEXT_HOST)


## Leave the game for the title screen: the link is closed (a host's guests are told,
## and go to their own title screens), the rules, the mode and what is shared go back to
## how they were, the mod scripts start again, and the world is built anew.
func leave_to_title(note: String = "") -> void:
	# (item 727: a scene that cannot be loaded again is found out before anything is saved off or reset, so a refusal leaves the live game as it was)
	var scene_path: String = "" if get_tree().current_scene == null else get_tree().current_scene.scene_file_path
	var packed: PackedScene = null
	if scene_path != "" and ResourceLoader.exists(scene_path):     # (item 729: a path to a missing file is refused as an empty one is)
		packed = load(scene_path) as PackedScene
	if packed == null:
		toast("Could not go back to the title. Still in game.")
		return
	if world_save != null and not world_save.finish_for_title():     # (item 688: saved first; the exit write is then off, so the reset world never replaces it)
		toast("Could not save this world. Still in game. Try again.")
		return
	if car_sound:
		car_sound.hush()
	if note == NEXT_HOST:
		note += ":%d" % _port()
	Net.reset()
	Rules.reset()
	Modes.reset()
	Hooks.restart()
	Hints.flags.clear()
	Net.title_note = note
	Net.been_to_title = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().change_scene_to_packed(packed)


## The world is left or the game closes (before anything in it is freed): no body is still being worked out on another thread.
func _exit_tree() -> void:
	Bodies.finish()


func quit_quietly(code: int = 0) -> void:
	# Item 781: every voice hushed before the program ends, not only the cars'. Under the movie
	# writer (--write-movie) the wall clock runs slow against game time, so the metro's spoken queue
	# (wall time) and its platform players across the map were still sounding at the quit, and their
	# playbacks were reported leaked (Windows 630: 15 to 19 objects, 1 to 4 sounds). What was
	# playing is said first, then the tree paused (nothing starts a sound again), every player
	# stopped and the audio server given 0.5 s to let go (as before; the item asks at least 0.3).
	# --quit-hush-break is the check's made fault (tools/sweep.json, town_day_movie and _bare): what
	# was playing is counted and said as before, but no player is stopped, the metro is not hushed,
	# the tree is not paused and there is no drain, so the sounds playing at the quit (the take's probe at least) are left
	# to the program's end and their WAV playbacks leak (run 2, Codex row 319: the first fault
	# skipped everything before anything was counted, so it could not show a sound was there).
	var broken := "--quit-hush-break" in OS.get_cmdline_user_args()
	var hushed_cars := car_sound != null
	if car_sound:
		car_sound.hush()
	var metro := {"queued": 0, "playing": 0}
	if metro_voice != null and metro_voice.has_method("hush") and not broken:
		metro = metro_voice.hush()
	# (Stopped before the pause, and by the playback each holds: a player the pause has stilled
	# says it is not playing, yet its playback stays with the audio server; a tool that paused the
	# tree first, tools/town_day.gd's _hush, left the quarry's three so.)
	var playing: Dictionary = {}
	var n := 0
	var wavs := 0
	for p in _sounding_players():
		n += 1
		if p.stream is AudioStreamWAV:
			wavs += 1
		var what: String = p.stream.resource_path.get_file() if p.stream != null and p.stream.resource_path != "" else str(p.name)
		playing[what] = int(playing.get(what, 0)) + 1
		if not broken:
			p.stop()
	if not broken:
		get_tree().paused = true
	var names: Array = []
	for k in playing:
		names.append("%s x%d" % [k, playing[k]] if playing[k] > 1 else k)
	names.sort()
	print("QUIT hush: %d players held a playback, %d of them WAV (%s); %s; the metro's %d queued and %d sounding; cars %s; %s" % [
		n, wavs, ", ".join(names) if not names.is_empty() else "none", "NOT stopped (--quit-hush-break)" if broken else "all stopped",
		metro["queued"], metro["playing"], "hushed" if hushed_cars else "none", "no drain" if broken else "draining 0.5 s"])
	if not broken:
		await get_tree().create_timer(0.5, true).timeout
	# What still holds a playback as the program ends: 0 unless something started a sound again, or
	# the made fault left them. The check fails on a count above 0 as well as on the engine's own
	# leak report, which is a race with the audio thread (10 of 16 runs with the fault showed it).
	var left := _sounding_players()
	var still: Array = []
	for p in left:
		still.append(p.stream.resource_path.get_file() if p.stream != null and p.stream.resource_path != "" else str(p.name))
	print("QUIT at the end: %d players still hold a playback%s" % [left.size(), (" (" + ", ".join(still) + ")") if not still.is_empty() else ""])
	get_tree().quit(code)


## Every audio player in the tree that holds a playback, playing or stilled by a pause (quit_quietly).
func _sounding_players() -> Array:
	var out: Array = []
	for cls in ["AudioStreamPlayer", "AudioStreamPlayer2D", "AudioStreamPlayer3D"]:
		for p in get_tree().root.find_children("*", cls, true, false):
			if p.playing or p.has_stream_playback():
				out.append(p)
	return out


## Autotest: what a car the game is driving sounds like here: the engine after two seconds
## with its foot down, the horn for a moment, a crash, and a parked car's silence.
## The map (core/map_view.gd), as far as it can be checked without a screen.
func _hurt_test_alongside() -> void:
	combat_test["hurt_felt"] = await _hurt_test()


## The host's own player is hurt a few ways, and what its machine was told is written down.
func _hurt_test() -> Dictionary:
	var out: Dictionary = {}
	var hv := hurt_view
	var me: Node3D = local_player()
	if me == null:
		return out
	# The guest's two pistol shots, just now.
	var shooter: Node3D = null
	for p in players.get_children():
		if p.peer_id != 1:
			shooter = p
	# The host's wait ends in the very frame the second shot takes the health under its line,
	# and this machine's hurt view hears of that shot a frame later: begun at once, this test
	# counted one shot of two and its first case landed inside the second shot's sound (one
	# build run in five, 2026-12-05). So: a few frames first, for the view to catch up.
	for i in 4:
		await get_tree().process_frame
	out["shots"] = {"felt": int(hv.stats["felt"]), "heard": int(hv.stats["sounds"]), "known": _last_shot_felt.get("known", false),
		"off": snappedf(_last_shot_felt["from"].distance_to(shooter.global_position), 0.1) if shooter != null and _last_shot_felt.has("from") else -1.0}
	# A hurt that lands inside the sound's gap is silent, as it should be. The guest's second
	# shot may have sounded a moment ago (it failed "right" one run in five, 2026-12-04), so
	# the cases start once that gap is over. How long was waited is printed: a count of how
	# often the two really are that close.
	var gap_left: int = int(float(hv.conf["sound_gap"]) * 1000.0) - (Time.get_ticks_msec() - hv._last_sound)
	print("AUTOTEST hurt: the guest's last shot sounded %d ms before the cases began; waited %d ms for the sound's gap" % [Time.get_ticks_msec() - hv._last_sound, maxi(0, gap_left)])
	if gap_left > 0:
		await get_tree().create_timer(gap_left / 1000.0 + 0.03).timeout
	var cam := get_viewport().get_camera_3d()
	var facing: Basis = cam.global_basis if cam != null else me.global_basis
	var scale := float(Rules.get_value("base:damage", 1.0))
	var cases := [
		["right", 1, 6.0, {"from": me.global_position + facing * Vector3(4, 0, 0)}],
		["front", 3, 4.0, {"from": me.global_position + facing * Vector3(0, 0, -5)}],     # three at once, as a blast lands
		["behind", 1, 6.0, {"from": me.global_position + facing * Vector3(0, 0, 5)}],
		["nowhere", 1, 5.0, {}],
		["bleeding", 1, 2.0, {"bleeding": true}]]
	var call_usec: Array = []
	var gaps_left: Array = []
	for case in cases:
		if case[0] != "behind":        # each is measured on a clear screen, but "behind": that one lands while "front" is still fading
			hv.strength = 0.0
			hv.edges = [0.0, 0.0, 0.0, 0.0]
		# The cases are 0.18 s apart by the game's clock and the sound's gap is 0.12 s by the
		# wall's: a slow frame brings the two together and a case goes silent. How much of the
		# gap was left when each began is kept and printed below ("hurt, timed").
		gaps_left.append(maxi(0, int(float(hv.conf["sound_gap"]) * 1000.0) - (Time.get_ticks_msec() - hv._last_sound)))
		var felt_before: int = hv.stats["felt"]
		var heard_before: int = hv.stats["sounds"]
		var own_hits := func() -> Array: return _hits_seen.filter(func(h): return h["id"] == 1)
		var shown_before: int = own_hits.call().size()
		var voiced_before: int = me.figure.voiced
		for i in int(case[1]):
			var call_began := Time.get_ticks_usec()
			combat.damage(me, case[2], 0, case[3])
			call_usec.append(Time.get_ticks_usec() - call_began)
		await get_tree().create_timer(0.18).timeout
		out[case[0]] = {"messages": int(hv.stats["felt"]) - felt_before, "sounds": int(hv.stats["sounds"]) - heard_before,
			"shown": own_hits.call().size() - shown_before, "voiced": me.figure.voiced - voiced_before,
			"flinch_way": me.figure.global_basis.orthonormalized() * me.figure._flinch_way, "flinch_local": me.figure._flinch_way, "away": me.global_position - case[3].get("from", me.global_position),
			"amount": float(hv.last.get("amount", 0.0)) / scale, "known": hv.last.get("known", false), "quiet": hv.last.get("quiet", false),
			"side": hv.last.get("side", Vector2.ZERO), "edges": hv.last.get("edges", [])}
	out["fading"] = snappedf(hv.strength, 0.01)        # 0.18 s after the last one
	# Where a slow frame in these cases comes from (65 to 98 ms frames, 2026-12-05): each hurt's call, timed, and the slowest write of a log line inside one.
	print("AUTOTEST hurt, timed: the %d calls took %s ms; of the sound's gap, %s ms were still to run when each case began (anything but 0 silences that case: look for a STALL line)" % [call_usec.size(), call_usec.map(func(u): return snappedf(u / 1000.0, 0.01)), gaps_left])
	print("AUTOTEST host hurts so far: ", "; ".join(_host_hurts))
	_host_hurts.clear()
	out["events"] = int(Hooks.counts.get("hurt_felt", 0))
	combat.heal(1)
	return out

## What the autotest needs to know about water standing above the sea (the map's "waters")
## and the highest ground on the map, from the map and the city alone.
func _high_water_test() -> Dictionary:
	var high_water: Dictionary = city.waters[0] if not city.waters.is_empty() else {}
	var hw_level := float(high_water.get("level", 0.0))
	var hw_mid := Vector3.ZERO
	var hw_deep := 0.0
	var hw_low_rim := INF
	var hw_cells: Dictionary = {}
	for c in high_water.get("cells", []):
		hw_cells[Vector2i(int(c[0]), int(c[1]))] = true
	for k: Vector2i in hw_cells:
		var p := Vector3(k.x * city.cell_size, 0, k.y * city.cell_size)
		if hw_level - city.height(p.x, p.z) > hw_deep:
			hw_deep = hw_level - city.height(p.x, p.z)
			hw_mid = p
		for side in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			if not hw_cells.has(k + side):
				for step in 26:
					var q: Vector3 = p + Vector3(side.x, 0, side.y) * city.cell_size * 0.5 + Vector3(absf(side.y), 0, absf(side.x)) * city.cell_size * (step / 25.0 - 0.5)
					hw_low_rim = minf(hw_low_rim, city.height(q.x, q.z) - hw_level)
	var highest := -INF
	var highest_at := Vector2i.ZERO
	for n: Vector2i in city.corner_h:
		if float(city.corner_h[n]) > highest:
			highest = float(city.corner_h[n])
			highest_at = n
	var summit_block := ""
	for k in [highest_at, highest_at - Vector2i(1, 0), highest_at - Vector2i(0, 1), highest_at - Vector2i(1, 1)]:
		if city.cells.has(k) and str(city.cells[k]["block_id"]) == "base:summit":
			summit_block = str(city.cells[k]["block_id"])
	return {"water": high_water, "level": hw_level, "mid": hw_mid, "deep": hw_deep, "low_rim": hw_low_rim, "cells": hw_cells, "highest": highest, "summit_block": summit_block}


func _map_test() -> Dictionary:
	var mv := map_view
	var out := {"size": mv.image.get_size(), "land": mv.stats["land"], "roads": mv.stats["roads"] + mv.stats["main_roads"], "buildings": mv.stats["buildings"], "ms": mv.stats["ms"]}
	var near := func(a: Color, b: Color) -> bool: return absf(a.r - b.r) + absf(a.g - b.g) + absf(a.b - b.b) < 0.03
	# One of each kind of road, found from the road list; the first building of the block at the middle; a corner of the picture.
	var street := false
	var high_street := false
	for seg in city.road_segments():
		var mid: Vector3 = (city.corner_pos(seg[0]) + city.corner_pos(seg[1])) * 0.5
		var want := Color(str(mv.style["main_road" if city.road_rank(seg[0], seg[1]) > 0 else "road"]))
		if not near.call(mv.colour_at(mid.x, mid.z), want):
			continue
		if city.road_rank(seg[0], seg[1]) > 0:
			high_street = true
		else:
			street = true
	var b: Dictionary = city.cells[Vector2i.ZERO]["block"]["buildings"][0]
	var building: bool = near.call(mv.colour_at(float(b["pos"][0]), float(b["pos"][2])), Color(str(b["color"])).darkened(0.18))
	var sea: bool = near.call(mv.colour_at(mv.from.x + 3.0, mv.from.y + 3.0), Color(str(mv.style["sea"])))
	out["colours"] = [street, high_street, building, sea]
	var spot := Vector2(137.0, -263.0)
	var back: Vector2 = mv.to_picture(spot.x, spot.y) / mv.per_metre + mv.from
	out["there_and_back"] = back.distance_to(spot) < 0.01
	var sets := int(Hooks.counts.get("waypoint_set", 0))
	var clears := int(Hooks.counts.get("waypoint_cleared", 0))
	mv.set_waypoint(Vector3(spot.x, 0.0, spot.y))
	var was_set: bool = mv.waypoint != null and int(Hooks.counts.get("waypoint_set", 0)) == sets + 1
	mv.clear_waypoint()
	out["waypoint"] = [was_set, mv.waypoint == null and int(Hooks.counts.get("waypoint_cleared", 0)) == clears + 1]
	var own := multiplayer.get_unique_id()
	var heat_was = Net.shared.get("heat", {})        # (nobody is wanted while the marks are counted: patrol cars are marked for the wanted)
	Net.shared["heat"] = {}
	var on_rule := bool(Rules.get_value("base:map_players", true))
	Rules.set_value("base:map_players", 1)
	var plain: int = mv._marks_now(own).size()
	var thing := Node3D.new()
	add_child(thing)
	mv.set_mark("test", {"node": thing, "color": "#ff0000", "shape": "square"})
	var with_mark: int = mv._marks_now(own).size() - plain
	thing.free()
	out["marks"] = [with_mark, mv._marks_now(own).size() - plain]
	Rules.set_value("base:map_players", 0)
	out["players"] = [plain, mv._marks_now(own).size()]
	Rules.set_value("base:map_players", 1 if on_rule else 0)
	# A thing whose own file puts it on the map (a patrol car, marked for a wanted player),
	# and the car this player last drove.
	var before_patrol: int = mv._marks_now(own).size()
	var patrol: Node3D = _server_spawn({"id": "base:police_car", "xform": Transform3D(Basis(), ground(Vector3(40, 0.5, -40))), "transient": true})
	var unwanted: int = mv._marks_now(own).size() - before_patrol
	Net.shared["heat"] = {own: 2}
	var seen_wanted: Array = mv._marks_now(own).filter(func(m): return m["shape"] == "square" and m["pos"].distance_to(patrol.global_position) < 0.01)
	Net.shared["heat"] = {}
	mv.last_car = patrol
	var parked: Array = mv._marks_now(own).filter(func(m): return m["pos"].distance_to(patrol.global_position) < 0.01)
	patrol.driver_id = 77              # someone else at its wheel: it is theirs now
	var taken: int = mv._marks_now(own).size() - before_patrol
	patrol.driver_id = 0
	mv.last_car = null
	patrol.queue_free()
	Net.shared["heat"] = heat_was
	out["own_marks"] = {"in_group": patrol.is_in_group("map_marked"), "unwanted": unwanted, "wanted": seen_wanted.size(),
		"wanted_colour": seen_wanted[0]["color"].to_html(false) if seen_wanted.size() == 1 else "", "parked": parked.size(),
		"parked_edge": parked[0]["edge"] if parked.size() == 1 else false, "taken": taken}
	# The column of light at the waypoint: there with the waypoint, gone with it or with the rule.
	mv.set_waypoint(Vector3(spot.x, 0.0, spot.y))
	var beam_up: bool = is_instance_valid(mv.beam) and Vector2(mv.beam.global_position.x - spot.x, mv.beam.global_position.z - spot.y).length() < 0.01
	var beam_foot: float = mv.beam.global_position.y - mv.beam.mesh.height * 0.5 - ground(Vector3(spot.x, 0.0, spot.y)).y if beam_up else 99.0
	Rules.set_value("base:map_beam", 0)
	mv._show_beam()
	var beam_off: bool = mv.beam == null and mv.waypoint != null
	Rules.set_value("base:map_beam", 1)
	mv._show_beam()
	var beam_back: bool = is_instance_valid(mv.beam)
	mv.clear_waypoint()
	out["beam"] = [beam_up, absf(beam_foot + 1.0) < 0.01, beam_off, beam_back, mv.beam == null]
	# The way by road (city.route): from the middle of town to a far corner of it.
	var start := Vector3(3.0, 0.0, 6.0)
	var goal := Vector3(230.0, 0.0, -330.0)
	var began := Time.get_ticks_usec()
	var quick: PackedVector3Array = city.route(start, goal)
	out["route_usec"] = Time.get_ticks_usec() - began
	var short: PackedVector3Array = city.route(start, goal, true)
	var joined := quick.size() >= 3
	for i in range(1, quick.size() - 2):         # every step between is one stretch of road
		var ja := Vector2i(roundi(quick[i].x / city.cell_size + 0.5), roundi(quick[i].z / city.cell_size + 0.5))
		var jb := Vector2i(roundi(quick[i + 1].x / city.cell_size + 0.5), roundi(quick[i + 1].z / city.cell_size + 0.5))
		if not city.roads.get(ja, []).has(jb):
			joined = false
	var crow := Vector2(goal.x - start.x, goal.z - start.z).length()
	var one: PackedVector3Array = city.route(Vector3(-30.0, 0.0, 52.0), Vector3(20.0, 0.0, 47.0))
	out["route"] = {"points": quick.size(), "quick": MapView.length_of(quick), "short": MapView.length_of(short), "crow": crow, "joined": joined,
		"ends": quick.size() >= 2 and Vector2(quick[0].x - start.x, quick[0].z - start.z).length() < 60.0 and Vector2(quick[-1].x - goal.x, quick[-1].z - goal.z).length() < 60.0,
		"one_stretch": one.size() == 2 and absf(MapView.length_of(one) - 50.0) < 0.5}
	return out


func _car_sound_test(turner: Node3D) -> void:
	var out := {"voice": car_sound.voice_of(turner), "heard": car_sound.heard(), "idle": car_sound.set_of(turner).get("idle_rpm", 0.0)}
	turner.honk_for(0.5)
	await get_tree().create_timer(0.25).timeout
	out["horn_on"] = turner.horn and car_sound.voice_of(turner).get("horn", false)
	await get_tree().create_timer(0.6).timeout
	out["horn_off"] = not turner.horn and not car_sound.voice_of(turner).get("horn", true)
	var before: int = car_sound.stats["crashes"]
	car_sound._on_crashed({"vehicle": turner, "speed": 4.0})
	var light: Dictionary = car_sound.stats["last_crash"]
	car_sound._on_crashed({"vehicle": turner, "speed": 20.0})        # at once: one car is not heard twice in a moment
	out["crash"] = light
	out["crashes"] = int(car_sound.stats["crashes"]) - before
	out["parked"] = -1
	for v in get_tree().get_nodes_in_group("vehicles"):
		if v.driver_id == 0 and not v.autopilot and v.global_position.distance_to(local_player().global_position) < 60.0:
			out["parked"] = car_sound.voice_of(v).size()
	combat_test["car_sound"] = out


## Autotest: a guest has got into a car. A moment later that car is heard to crash (the
## guest's bot looks for it), and the host listens for the guest's horn.
func _sound_for_bot(car: Node3D) -> void:
	combat_test["bot_sound_car"] = car
	await get_tree().create_timer(1.5).timeout
	if not is_instance_valid(car) or car.driver_id <= 1:
		return
	car_sound._on_crashed({"vehicle": car, "speed": 9.0})
	for i in 420:
		await get_tree().physics_frame
		if is_instance_valid(car) and car.horn and car.driver_id > 1:
			combat_test["bot_horn"] = true


## The car sounds' sums, for _checks: are the files there and looped, and does the
## make-believe gearbox behave over a run up to speed and back?
func _car_sound_sums() -> Dictionary:
	var out := {"sets": car_sound.sets.size(), "ms": car_sound.stats["load_ms"], "files": true, "loops": true, "crashes": 0, "shifts": 0, "drops": [], "in_range": true,
		"top_gear": 0, "back_to": -1, "idle_again": false, "picks": []}
	var s: Dictionary = car_sound.sets.get(car_sound.first_set, {})
	if s.is_empty():
		return out
	for part in ["engine", "skid", "horn"]:
		var st: AudioStream = s[part]
		if st == null:
			out["files"] = false
		elif st is AudioStreamWAV and (st.loop_mode == AudioStreamWAV.LOOP_DISABLED or st.loop_end <= st.loop_begin):
			out["loops"] = false
	out["crashes"] = s["crash"].size()
	var state := {}
	var speed := 0.0
	var top: float = s["gears"][-1]
	for i in 60 * 30:                  # thirty seconds: up to the last gear's top speed, then back to a stop
		var was_gear := int(state.get("gear", 0))
		var was_rpm := float(state.get("rpm", 0.0))
		speed = minf(top, speed + top / (60.0 * 14.0)) if i < 60 * 15 else maxf(0.0, speed - top / (60.0 * 10.0))
		CarSound.rev(state, speed, 1.0 if i < 60 * 15 else 0.0, 1.0 / 60.0, s)
		if state["gear"] > was_gear:
			out["shifts"] += 1
			out["drops"].append([was_rpm, i])
		for d in out["drops"]:
			if d.size() == 2 and i == int(d[1]) + 30:      # half a second after the change
				d.append(float(state["rpm"]))
		if state["rpm"] < float(s["idle_rpm"]) - 1.0 or state["rpm"] > float(s["redline_rpm"]) + 1.0:
			out["in_range"] = false
		out["top_gear"] = maxi(out["top_gear"], int(state["gear"]))
	out["back_to"] = state["gear"]
	out["idle_again"] = absf(float(state["rpm"]) - float(s["idle_rpm"])) < 5.0
	for strength in [3.6, 9.0, 20.0]:
		out["picks"].append(CarSound.crash_index(strength, 3.5, float(s["crash_heavy"]), s["crash"].size()))
	return out


## Autotest: aircraft (a vehicle whose file has "flight"). One is hung still in the sky over
## the start with the game holding its controls (half throttle, stick half back and a quarter
## to the right): both machines must say the same of it (the SYNC aircraft line). A second is
## let go in the air at flying speed with nobody in it: its wing must hold it up.
func _aircraft_test() -> void:
	var t := aircraft_test
	var def: Dictionary = Mods.defs.get("base:plane", {})
	t["def"] = str(def.get("kind", "")) == "vehicle" and def.has("flight")
	if not t["def"]:
		return
	var hung: Node = _server_spawn({"id": "base:plane", "xform": Transform3D(Basis(), ground(Vector3(20, 80, 60)))})
	hung.freeze = true
	hung.autopilot = true
	hung.in_throttle = 0.5
	hung.in_pitch = 0.5
	hung.in_steer = -0.25
	t["built"] = {"wheels": hung._wheels.size(), "moving_parts": hung._air_parts.size(), "blades": hung._blades.size(), "blur": is_instance_valid(hung._blur),
		"damping": hung.linear_damp + hung.angular_damp, "chase": hung.chase, "sound": hung.sound_set, "radio": def.get("radio", true)}
	var set_of: Dictionary = car_sound.sets.get("base:plane", {})
	var revs := []
	if not set_of.is_empty():
		for run in [[1.0, 0.0], [1.0, 60.0], [0.0, 0.0]]:        # full throttle standing, full throttle at speed, throttle shut
			var state := {}
			for i in 60 * 4:
				CarSound.rev(state, run[1], run[0], 1.0 / 60.0, set_of)
			revs.append(roundi(state["rpm"]))
			t["gear"] = maxi(int(t.get("gear", 0)), int(state["gear"]))
	t["revs"] = revs
	t["sound_files"] = not set_of.is_empty() and set_of["engine"] != null and set_of["skid"] == null and set_of["horn"] == null and str(set_of["revs"]) == "throttle"
	t["first_set"] = car_sound.first_set
	t["keys"] = InputMap.has_action("pitch_up") and InputMap.has_action("pitch_down")
	var parked := 0
	for e in Mods.data("blocks").get("base:hangars", {}).get("entities", []):
		if str(e.get("id", "")) == "base:plane":
			parked += 1
	t["parked"] = parked
	t["readout_hidden"] = flight_view != null and not flight_view.showing
	# Let go in the air: 45 m/s, level, nobody at the controls, for three seconds. (A thing
	# with no wing falls 44 m in that time and is going down at 29 m/s.)
	var from: Vector3 = ground(Vector3(-60, 90, 120))
	var glider: Node3D = _server_spawn({"id": "base:plane", "xform": Transform3D(Basis(Vector3.UP, PI * 0.5), from), "transient": true})
	await get_tree().physics_frame
	glider.linear_velocity = glider.global_basis.z * 45.0
	await get_tree().create_timer(3.0).timeout
	if is_instance_valid(glider):
		t["glide"] = {"fell": from.y - glider.global_position.y, "sinking": -glider.linear_velocity.y, "went": glider.global_position.x - from.x, "lift": float(glider.flight["lift"]) / (glider.mass * 9.8),
			"bank": rad_to_deg(asin(clampf(glider.global_basis.x.y, -1.0, 1.0))), "airspeed": float(glider.flight["airspeed"]), "stalled": bool(glider.flight["stalled"]), "controls": glider.air_seen}
		request_remove(str(glider.name))


## Aircraft as this machine has been shown them: the controls in use, what the moving parts
## are doing, and whether the propeller is a blur. (Both machines must agree: the SYNC aircraft line.)
func _aircraft_seen() -> String:
	var out: Array = []
	for v in get_tree().get_nodes_in_group("vehicles"):
		if not ("fly" in v) or v.fly.is_empty():
			continue
		var turned: Array = []
		for part_name in ["elevator", "aileron_l", "aileron_r", "rudder"]:
			if v._air_parts.has(part_name) and is_instance_valid(v._air_parts[part_name][0]):
				var e: Vector3 = (v._air_parts[part_name][1].basis.inverse() * v._air_parts[part_name][0].transform.basis).get_euler()
				turned.append("%s=%.2f" % [part_name, e.y if part_name == "rudder" else e.x])
		out.append("%s flown=%s controls=%s propeller=%s %s lost=%s" % [v.name, v.driver_id != 0 or v.autopilot, v.air_seen, "blur" if v._blurred else "blades", " ".join(turned), v.lost if v.lost != "" else "-"])
	out.sort()
	return "%d: %s" % [out.size(), "; ".join(out)]


## Autotest: the host's own player takes a car the game is driving. Its driver must land
## beside the driver's door, the same person as was seen at the wheel, go down limp, get
## up and run. The guest must see the same person (the SYNC put out line).
func _take_car_test() -> void:
	Hooks.on("vehicle_exploded", func(info):
		var burst: Node3D = info.vehicle
		_cars_burst.append({"id": burst.get_instance_id(), "what": "%s %s" % [burst.name, burst.get("def_id")], "at": burst.global_position.snappedf(0.1), "by": int(info.get("by", 0)), "driver": burst.driver_id, "autopilot": burst.autopilot, "s": snappedf(Time.get_ticks_msec() / 1000.0, 0.1)}))
	Hooks.on("explosion", func(info):
		if str(info.get("weapon", "")) != "":          # (a car that bursts names no weapon)
			_shell_bursts.append(info)
		else:
			_car_bursts.append(info))
	Hooks.on("driver_put_out", func(info):
		combat_test["put_out_info"] = info
		combat_test["put_out_all"] = combat_test.get("put_out_all", []) + [info.driver]
		if info.by != 1:
			_watch_put_out(info))
	var car: Vehicle = _server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, -PI * 0.5), ground(Vector3(36, 0.3, 48)))})
	car.autopilot = true
	# A second one for the guest's bot to take (core/test_bot.gd finds it by where it is).
	var for_bot: Vehicle = _server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(Vector3.UP, -PI * 0.5), ground(Vector3(46, 0.3, 48)))})
	for_bot.autopilot = true
	await get_tree().create_timer(1.0).timeout
	var before: Dictionary = car.driver_seen()["colors"]
	car.request_enter()
	await get_tree().physics_frame
	await get_tree().physics_frame
	var info: Dictionary = combat_test.get("put_out_info", {})
	var person: Node3D = info.get("driver")
	var out := {"found": person != null, "by": info.get("by", -1), "at_wheel": car.driver_seen()["who"], "before": before, "now": _person_colours(person)}
	out["same"] = _same_driver(person, car, out["now"], before)
	if person:
		Net.share("test_put_out", str(person.name))
		var from_car: Vector3 = person.global_position - car.global_position
		out["beside"] = (from_car * Vector3(1, 0, 1)).length()
		out["side"] = from_car.dot(car.global_basis.x)            # more than 0: the driver's side
		out["down"] = person.knocked > 0.0
		await get_tree().create_timer(0.8).timeout
		out["limp"] = person.limp
		await get_tree().create_timer(5.0).timeout
		out["up"] = is_instance_valid(person) and person.knocked <= 0.0 and not person.limp
		out["ran"] = (person.global_position - car.global_position).length() if is_instance_valid(person) else -1.0
		out["path"] = person.path.size() if is_instance_valid(person) else 0       # the base mod gives them a pavement to walk afterwards
	car.request_exit()
	car.autopilot = false
	combat_test["put_out"] = out


## Autotest: a guest has taken a driven car. Watch the person put out for a second and a
## half: a guest's body stands at the door until the host hears it is in the car, and
## the driver lands just there, so this is where being flung would show.
## A car set alight a long way down the road from everything else in the test: it burns
## for its "time", bursts once and is burnt out. The guest watches the same car
## (core/test_bot.gd _watch_car_fire). Its bursts are counted by where they were: the
## guest's launcher shell goes off in the same few seconds.
func _fire_test_alongside() -> void:
	var burner: Node3D = _server_spawn({"id": "base:sedan", "xform": Transform3D(Basis(), ground(Vector3(92, 0.5, 44))), "transient": true})
	await get_tree().create_timer(0.8).timeout
	var parts_before: int = burner.figure.parts.size() if burner.figure else 0
	var began := Time.get_ticks_msec()
	burner.hurt(burner.health + 1.0, 0, {})
	var lit: bool = burner.fire == 1 and burner.wrecked
	while burner.fire == 1 and Time.get_ticks_msec() - began < 12000:
		await get_tree().physics_frame
	var took := (Time.get_ticks_msec() - began) / 1000.0
	await get_tree().create_timer(0.5).timeout
	combat_test["car_fire"] = {"lit": lit, "took": snappedf(took, 0.01), "time": float(burner.burn.get("time", 6.0)), "fire": burner.fire,
		"bursts": _car_bursts.filter(func(b): return b["at"].distance_to(burner.global_position) < 6.0).size(), "others": _car_bursts.size(), "lost": parts_before - (burner.figure.parts.size() if burner.figure else 0), "event": _cars_burst.filter(func(b): return b["id"] == burner.get_instance_id()).size(),
		"other_cars": _cars_burst.filter(func(b): return b["id"] != burner.get_instance_id())}      # (another car's burst is its own affair, and said, not counted as this one's)


func _watch_put_out(info: Dictionary) -> void:
	var person: Node3D = info.driver
	var car: Node3D = info.vehicle
	car.autopilot = false                 # (what the traffic script does with a car a player has taken)
	var seen := {"by": info.by, "from_car": ((person.global_position - car.global_position) * Vector3(1, 0, 1)).length(), "side": (person.global_position - car.global_position).dot(car.global_basis.x),
		"top_speed": 0.0, "top_height": 0.0, "health": -1.0, "dead": true}
	for i in 90:
		await get_tree().physics_frame
		if not is_instance_valid(person):
			break
		seen["top_speed"] = maxf(seen["top_speed"], person.linear_velocity.length())
		seen["top_height"] = maxf(seen["top_height"], person.global_position.y - city.height(person.global_position.x, person.global_position.z))
	if is_instance_valid(person):
		seen["health"] = person.health
		seen["dead"] = person.dead
	combat_test["bot_put_out"] = seen


## Is this person on the road the driver who sat in that car? By what they wear, role by role. A painted person wears their own
## picture (docs/people_painted.md), so they are asked for who they are: the car's own number, which picked the driver.
func _same_driver(person: Node, car: Node, wears: Dictionary, wore: Dictionary) -> bool:
	if person != null and is_instance_valid(person) and person.get("figure") != null and not person.figure.painted.is_empty():
		return person.figure.pick == car._pick and wears.is_empty()
	return wears.size() == 3 and ["shirt", "skin", "hair"].all(func(r): return wears[r] == wore.get(r))


## The colours someone on foot is wearing, by role, as a driver's are reported.
func _person_colours(person: Node) -> Dictionary:
	var out := {}
	if person != null and is_instance_valid(person) and person.get("figure") != null:
		for role in ["shirt", "skin", "hair"]:
			if person.figure.roles.has(role):
				out[role] = Look.color_of(person.figure.roles[role]).to_html(false)
	return out


## The radio's sums, for _checks: do the stations load, and does the timetable hold?
func _radio_checks() -> Dictionary:
	var out := {"stations": radio.dial.size(), "tracks": 0, "seconds": 0.0, "unread": 0, "shortest": INF, "in_order": true, "wraps": true, "shuffles": true, "no_repeat": true, "ms": 0}
	for id: String in radio.dial:
		radio.ready_to_play(id, true)
		var lengths: Array = radio._lengths[id]
		# in list order and wrapping to the first: only a station that plays its list ("order": "list"); a shuffled
		# one (Smoove Off Radio, Windows 148, the first real one) is judged by "shuffles" and "no_repeat" below
		var listed := str(radio.stations[id].get("order", "list")) != "shuffle"
		var total := 0.0
		var t := 0.0
		for i in lengths.size():
			out["tracks"] += 1
			if float(lengths[i]) <= 0.0:
				out["unread"] += 1
			out["shortest"] = minf(out["shortest"], float(lengths[i]))
			# Half a second into where track i should start, and half a second before it should end.
			var early: Dictionary = radio.what_is_on(id, t + 0.5)
			var late: Dictionary = radio.what_is_on(id, t + float(lengths[i]) - 0.5)
			if listed and (early.get("index", -1) != i or late.get("index", -1) != i or absf(float(early.get("at", -1.0)) - 0.5) > 0.001):
				out["in_order"] = false
			t += float(lengths[i])
			total += float(lengths[i])
		out["seconds"] += total
		var again: Dictionary = radio.what_is_on(id, total * 7.0 + 0.5)
		if listed and (again.get("index", -1) != 0 or absf(float(again.get("at", -1.0)) - 0.5) > 0.01):
			out["wraps"] = false
	out["ms"] = radio.stats["load_ms"]
	# (walaby, 2026-12-23: Claude Radio is off the dial, "supposed to be removed in favor for the remix tracks".
	# Until then the check here held the base game to that one station, its host's lines and songs taking turns.)
	var on_air := {"claude": radio.stations.keys().filter(func(id): return "claud" in str(id).to_lower() or "claud" in str(radio.stations[id]["name"]).to_lower()), "songs": 0, "talk": 0}
	for id: String in radio.stations:
		for t: Dictionary in radio.stations[id]["tracks"]:
			on_air["talk" if t["kind"] == "hosts" else "songs"] += 1
	out["on_air"] = on_air
	# Shuffle, tried on a made-up station of five tracks.
	radio.stations["test:shuffle"] = {"order": "shuffle", "tracks": [{}, {}, {}, {}, {}]}
	var orders: Dictionary = {}
	var before: Array = []
	for cycle in 40:
		var order: Array = radio.order_for("test:shuffle", cycle)
		var sorted_copy: Array = order.duplicate()
		sorted_copy.sort()
		if sorted_copy != [0, 1, 2, 3, 4] or order != radio.order_for("test:shuffle", cycle):
			out["shuffles"] = false
		if not before.is_empty() and before[4] == order[0]:
			out["no_repeat"] = false
		orders[str(order)] = true
		before = order
	if orders.size() < 10:
		out["shuffles"] = false
	radio.stations.erase("test:shuffle")
	return out


## Host-side pass/fail lines that tools/test.ps1 reads.
func _checks() -> void:
	var c: Dictionary = Hooks.counts
	if not _host_hurts.is_empty():
		print("AUTOTEST host hurts after that: ", "; ".join(_host_hurts))
	_check("mods loaded (base + example)", Mods.mods.size() >= 2)
	_check("example mod's prop is spawnable", Mods.defs.has("example:beach_ball"))
	_check("script mod loaded", Hooks.get_node_or_null("example_greeter") != null)
	_check("entity_spawned fired for every entity", int(c.get("entity_spawned", 0)) >= entities.get_child_count())
	_check("player_joined fired for host and guest", int(c.get("player_joined", 0)) >= 2)
	_check("car broke the shop window", int(c.get("prop_broken", 0)) >= 1)
	_check("base rules loaded from data", Mods.rules.size() >= 5)
	_check("the scripted test ran to its end before the lists were written", autotest_done)
	_check("rule changes raised events", int(c.get("rule_changed", 0)) >= 2)
	_check("time of day rule moved the sun", sun.light_energy < 0.2)
	_check("modes found in data", Modes.available.size() >= 2)
	_check("mode switched from sandbox to tag", Modes.current_id == "base:tag" and int(c.get("mode_started", 0)) >= 2 and int(c.get("mode_ended", 0)) >= 0)
	_check("tag picked a real player as IT", players.get_node_or_null(str(Modes.state.get("it", 0))) != null or players.get_child_count() < 2)
	_check("tag mode applied its rule override", is_equal_approx(float(Rules.get_value("base:player_speed")), 1.2))
	var amb: Dictionary = Hooks.get_node("base_ambient").stats
	_check("pedestrians appeared and walked", amb["walkers_seen"] >= 3 and amb["walker_moved"] > 2.0)
	_check("once the streets have filled, new pedestrians appear out of sight (nearest: %s)" % (("%.0f m" % amb["nearest_walker_spawn"]) if amb.has("nearest_walker_spawn") else "nobody new"), float(amb.get("nearest_walker_spawn", INF)) >= 25.0)
	_check("traffic appeared and drove", amb["cars_seen"] >= 2 and amb["car_moved"] > 8.0)
	var road_speeds: Dictionary = {}       # metres a second -> how many stretches of road
	for seg in city.road_segments():
		var usual: float = city.road_speed(seg[0], seg[1])
		road_speeds[usual] = int(road_speeds.get(usual, 0)) + 1
	var drivers: Dictionary = Mods.data("drivers")
	var ways := _road_lines()
	_check("every traffic car has a driver from data (%s), and roads say how fast (%s)" % [amb["drivers"], road_speeds],
		drivers.size() >= 3 and amb["drivers"].size() >= 1 and amb["drivers"].keys().all(func(d): return drivers.has(d)) and road_speeds.size() >= 4)
	_check("the map's main roads have the right of way: %d stretches of main road; of the lanes into junctions %d stop, %d give way, %d are clear; no line at a bend (%d bends), none on a main road where a side street meets it" % [
			ways["main"], ways["stop"], ways["give_way"], ways["clear"], ways["bends"]],
		ways["main"] >= 40 and ways["stop"] >= 30 and ways["give_way"] >= 20 and ways["clear"] >= 40 and ways["bends"] >= 1 and ways["bend_lines"] == 0
		and ways["main_blocked"] == 0 and ways["side_free"] == 0 and ways["mixed"] == 0)
	_check("traffic lights stand where main roads meet: %d junctions, %d lanes stop at them, %d posts; through a whole round the two ways are never let go together and every road gets its turn (green %s s, amber %s s, all red %s s)" % [
			ways["signals"], ways["light"], ways["signal_posts"], city.signal_times()[0], city.signal_times()[1], city.signal_times()[2]],
		ways["signals"] >= 4 and ways["light"] >= ways["signals"] * 3 and ways["signal_posts"] == ways["light"] and ways["signal_clash"] == 0 and ways["signal_never"] == 0)
	# (Officers on foot are the police's, not ambient life: one left behind by a van stays about for half a minute.)
	var officers: Array = []
	var force: Node = Hooks.get_node("base_police")
	if force != null:
		for stray in force.strays:
			officers.append(stray[0])
		for unit in force.units:
			officers.append_array(unit.get("crew", []))
	# (A gate's guard is the map's own, stood by the gates script from the gate's block, not ambient life: the police station's yard has one.)
	var gate_guards: Array = []
	var gates_node: Node = Hooks.get_node_or_null("base_gates")
	if gates_node != null:
		gate_guards = gates_node.guards.values()
	officers.append_array(gate_guards)
	var still_about: Array = get_tree().get_nodes_in_group("npcs").filter(func(n): return not n.freeze and n != combat_test.get("limp_body") and n != combat_test.get("blown") and n != combat_test.get("witness") and not combat_test.get("put_out_all", []).has(n) and not officers.has(n))
	_check("ambient life removed when switched off (still about: %s; %d of the police's own on foot and %d gate guards not counted)" % [still_about.map(func(n): return "%s at %s" % [n.name, n.global_position.round()]), officers.size() - gate_guards.size(), gate_guards.size()], still_about.is_empty())     # (the test's own limp body aside, and the driver put out of a car: someone on foot whom the rule does not count)
	var cops: Dictionary = Hooks.get_node("base_police").stats
	print("AUTOTEST police ", cops)
	_check("crime data loaded", Mods.data("crimes").size() >= 3)
	_check("bot's vandalism was pinned on the bot", cops["crimes"] >= 1 and cops["max_level"] >= 1)
	_check("a patrol car was sent", cops["units_spawned"] >= 1)
	_check("patrol car caught the bot", cops["busts"] >= 1 and int(c.get("player_busted", 0)) >= 1)
	_check("patrol cars went home afterwards", Hooks.get_node("base_police").units.is_empty() and Hooks.get_node("base_police").heat.is_empty())
	# Nothing a block places may reach past its pavement into the street (43 m from its centre).
	# (Where a side has no street, a wall or a fence may run on to the edge: the next block
	# carries it on. The blocks of a compound do, and so do the blocks of the dam, whose
	# crest wall runs the length of it.)
	var in_road: Array = []
	for k in city.cells:
		var block: Dictionary = city.cells[k]["block"]
		var may_run_on: bool = block.has("compound") or (block.get("roads", true) is bool and not block.get("roads", true))      # a compound, or a block with no streets of its own
		for b in block.get("buildings", []):
			var past := [-float(b["pos"][0]) + b["size"][0] * 0.5 > 43.0, b["pos"][0] + b["size"][0] * 0.5 > 43.0,
				-float(b["pos"][2]) + b["size"][2] * 0.5 > 43.0, b["pos"][2] + b["size"][2] * 0.5 > 43.0]      # west, east, north, south
			for past_side in 4:
				if past[past_side] and (not may_run_on or city._side_has_road(k, past_side)):
					in_road.append("%s %s" % [city.cells[k]["block_id"], b.get("id", "?")])
					break
		for e in block.get("entities", []):
			if absf(e["pos"][0]) > 42.0 or absf(e["pos"][2]) > 42.0:
				in_road.append("%s %s" % [city.cells[k]["block_id"], e.get("id", "?")])
	if not in_road.is_empty():
		print("IN THE ROAD: ", in_road.slice(0, 8))
	_check("no block puts a building or a thing in the street", in_road.is_empty())
	var kinds: Dictionary = {}
	var turned := 0
	for k in city.cells:
		kinds[city.cells[k]["block_id"]] = true
		turned += 1 if city.cells[k]["turn"] != 0 else 0
	_check("the island has a dozen kinds of block, many of them turned", kinds.size() >= 12 and turned > 60)
	_check("country roads from the map file are part of the road grid", city.roads.get(Vector2i(7, 0), []).has(Vector2i(7, 1)) and city.roads.get(Vector2i(6, -6), []).has(Vector2i(7, -6)) and not city.roads.get(Vector2i(5, 1), []).has(Vector2i(5, 2)))
	_check("a block on a slope stands its buildings on the ground", _on_slope_ok())
	var hills := _hills()
	print("AUTOTEST hills ", hills)
	_check("the land has real hills: a road 40 m up, a street climbing 10 m in a block", hills["highest_road"] >= 40.0 and hills["steepest_block"] >= 10.0)
	_check("no street is steeper than 1 in 5, and every street is level from kerb to kerb", hills["steepest_metre"] <= 0.2 and hills["kerb_to_kerb"] < 0.01)
	_check("every room on a slope has level ground under it and a step outside its walls", hills["rooms"] >= 20 and hills["worst_floor"] < 0.02)
	_check("country blocks roll, and meet their neighbours exactly", hills["rolling"] > 1.5 and hills["worst_seam"] < 0.002)
	var far_ok: bool = city.far.size() == city.cells.size()
	for k in city.far:
		if city.far[k].visible == city.is_loaded(k):
			far_ok = false
	# Far-off cells are drawn in groups: whole (two draws) where nothing in the group is built, cell by cell where something is.
	var far_whole := 0
	var far_split := 0
	for g in city.far_groups:
		var built_here := 0
		for k in city.far_groups[g][2]:
			if city.is_loaded(k):
				built_here += 1
		if city.far_groups[g][1].visible != (built_here == 0) or city.far_groups[g][0].visible != (built_here > 0):
			far_ok = false
		if built_here == 0:
			far_whole += 1
		else:
			far_split += 1
	_check("the far view stands in for every block that is not built, and only those; far-off blocks are drawn in groups (%d groups whole, %d cell by cell)" % [far_whole, far_split], far_ok and far_whole > far_split and far_split >= 1)
	var trim := _building_detail()
	print("AUTOTEST building detail ", trim)
	_check("buildings wear their detail (roof, door, trim) and plain things stay plain", trim["detailed"] >= 20 and trim["missing"] == 0 and trim["plain_with_detail"] == 0)
	_check("a block's buildings are one mesh in one shared material (%d blocks, the biggest %d triangles), each still solid" % [trim["blocks"], trim["triangles"]],
		trim["blocks"] >= 9 and trim["meshes"] == trim["blocks"] and trim["materials"].size() == 1 and trim["own_meshes"] == 0 and trim["bodies"] >= 60 and trim["hollow"] == 0 and trim["triangles"] > 200 and trim["triangles"] < 6000)
	_check("buildings wear facades from data: %d kinds in sight, every real building has one, each that asks gets its own" % trim["facades"].size(),
		Mods.data("facades").size() >= 8 and trim["table"] == 48 and trim["facades"].size() >= 5 and trim["bare"] == 0 and trim["asked"] >= 1 and trim["asked_wrong"] == 0)
	_check("a pitched roof is solid: its ridge is where it looks", trim["ridges"] >= 5 and trim["ridges_wrong"] == 0)
	_check("every building's door is on the side facing the street, or on the wall its block names", trim["doors"] >= 100 and trim["doors_inward"] == 0)
	var street := _street_things()
	print("AUTOTEST street things ", street)
	_check("every tree is a model with a solid trunk, where its block says, a few draws a block", street["trees"] >= 10 and street["plain_trees"] == 0 and street["trees"] == street["tree_spots"] and street["trunks"] == street["trees"] and street["tree_draws"] <= street["scatters"] * 3)
	_check("lamp posts are models: one post to walk into and one light under each lens", street["lamps"] >= city.live_count() * 8 and street["lamps"] == street["lights"] and street["lamps"] == street["posts"] and street["lenses"] == street["lamp_draws"] and street["plain_lamps"] == 0)
	_check("street models stay low poly (the biggest is %d triangles)" % street["triangles"], street["triangles"] > 20 and street["triangles"] <= 120)
	var pave := _pavement_things()
	print("AUTOTEST pavement things ", pave)
	_check("street things stand where the map says: %d of them in %d draws, each with its boxes to bump into" % [pave["drawn"], pave["draws"]], pave["drawn"] >= 60 and pave["drawn"] == pave["expected"] and pave["boxes"] == pave["boxes_expected"] and pave["draws"] <= pave["cells"] * 6 and pave["kinds"].size() >= 6 and pave["plain"] == 0)
	_check("they stand on the ground (furthest off %.2f m), apart (closest pair %.1f m), and leave the pavement's walking line clear" % [pave["off_ground"], pave["closest"]], pave["off_ground"] < 0.2 and pave["closest"] > 2.0 and pave["in_the_way"] == 0)
	_check("street things stay low poly (the biggest is %d triangles) and turn with their block" % pave["triangles"], pave["triangles"] > 20 and pave["triangles"] <= 140 and pave["turned_ok"])
	# The distant crowd (core/far_crowd.gd), worked out for the middle of town at a fixed time
	# with the numbers the game ships with, whatever the rules are just now.
	var town := Vector3(38, 0, 38)
	var usual := [30, 10, true]
	var crowd: Dictionary = far_crowd.census(town, 100000.0, [town], usual)
	var crowd_step: Dictionary = far_crowd.moved(town, 100000.0, 100001.0, usual)
	var crowd_off: Dictionary = far_crowd.census(town, 100000.0, [town], [30, 10, false])
	var crowd_none: Dictionary = far_crowd.census(town, 100000.0, [town], [0, 0, true])
	var crowd_more: Dictionary = far_crowd.census(town, 100000.0, [town], [60, 20, true])
	print("AUTOTEST far crowd ", {"people": crowd["people"], "cars": crowd["cars"], "rings": crowd["rings"], "roads": crowd["roads"], "nearest_person": crowd["nearest_person"], "nearest_car": crowd["nearest_car"], "step": crowd_step, "more": [crowd_more["people"], crowd_more["cars"]]})
	_check("there are people and cars in the distance: %d people on %d rings of pavement and %d cars on %d stretches of road, none nearer a player than the real ones reach (%.0f m and %.0f m)" % [crowd["people"], crowd["rings"], crowd["cars"], crowd["roads"], crowd["nearest_person"], crowd["nearest_car"]],
		crowd["people"] >= 100 and crowd["cars"] >= 30 and crowd["nearest_person"] >= far_crowd.WALK_FROM and crowd["nearest_car"] >= far_crowd.CAR_FROM and crowd["people"] < 1024 and crowd["cars"] < 1024)
	_check("they move as the clock does and nobody jumps: in a second the same %d moved between %.1f and %.1f m" % [crowd_step["same"], crowd_step["least"], crowd_step["most"]],
		crowd_step["same"] >= (crowd["people"] + crowd["cars"]) * 0.9 and crowd_step["least"] >= 1.0 and crowd_step["most"] <= 12.5)
	_check("the rules set how many: none with the rule off (%d, %d), none with nobody about (%d, %d), more with more (%d, %d)" % [crowd_off["people"], crowd_off["cars"], crowd_none["people"], crowd_none["cars"], crowd_more["people"], crowd_more["cars"]],
		crowd_off["people"] + crowd_off["cars"] + crowd_none["people"] + crowd_none["cars"] == 0 and crowd_more["people"] > crowd["people"] * 1.5 and crowd_more["cars"] > crowd["cars"] * 1.5)
	# How many may stand goes with how far they are built (the rule "View distance"): 70 at
	# the 240 m it used to be fixed at, as the square of the distance, and never half the city.
	var most_loaded := mini(int(ceil(70.0 * pow(city.shell_beyond / 290.0, 2.0))), city.cells.size() / 2)
	_check("city is 1302 cells (3.1 km across and 4.2 km north to south with its ring of sea) with only the nearby ones loaded (%d live, %d built, under %d allowed at a view distance of %.0f m)" % [city.live_count(), city.loaded_count(), most_loaded, city.shell_within], city.cells.size() == 1302 and city.live_count() >= 4 and city.live_count() < 20 and city.loaded_count() > city.live_count() and city.loaded_count() < most_loaded)
	_check("far block loaded when the host went there", stream_test.get("far_loaded", false) and int(stream_test.get("far_things", 0)) > 5)
	_check("far block put away when the host left", stream_test.get("far_unloaded", false) and int(stream_test.get("things_after_unload", -1)) == 0)
	_check("its things came back on return", int(stream_test.get("things_restored", -1)) == int(stream_test.get("far_things", 0)))
	var arrival: Dictionary = stream_test.get("arrival", {})
	_check("somebody arriving far away has the blocks there built a piece at a time, not in one frame (at %s: built at once %s, built and alive after %.2f s, longest frame meanwhile %.0f ms)" % [arrival.get("cell"), arrival.get("at_once"), float(arrival.get("ready_s", -1.0)), float(arrival.get("longest_ms", 0.0))],
		arrival.get("cell") != null and not bool(arrival.get("at_once", true)) and float(arrival.get("ready_s", -1.0)) > 0.0 and float(arrival.get("ready_s", -1.0)) < 4.0 and float(arrival.get("longest_ms", 999.0)) < 100.0)
	var bits := _blocks_in_pieces()
	print("AUTOTEST blocks in pieces ", bits)
	_check("a block built a piece at a time (%d pieces) stays out of sight until it is whole, then is the same as one built at once (%d parts)" % [bits.get("pieces", 0), bits.get("parts_at_once", 0)],
		bits.get("found", false) and bits["pieces"] == city.BUILD_PIECES.size() and bits["hidden"] and bits["whole"] and bits["solid"] and bits["parts_in_pieces"] == bits["parts_at_once"] and bits["parts_at_once"] > 3)
	_check("a half-built block can be thrown away, and a half-woken one put back as it was", bits.get("dropped", false) and bits.get("waiting_for_routes", false) and bits.get("cancelled", false))
	_check("brought to life at once after that it has its routes and its %d things, which are put away when it is taken down" % bits.get("things", 0), bits.get("woke", false) and bits.get("put_away", false))
	_check("street lamps stand round every loaded block and are lit at night", city.lamps_lit and get_tree().get_nodes_in_group("street_lights").size() >= city.live_count() * 8)
	var route := find_path(ground(Vector3(0, 0, 40)), ground(Vector3(100, 0, 40)))
	print("AUTOTEST route across blocks: ", route.size(), " points")
	_check("route-finding crosses from one block to the next", route.size() >= 2 and route[route.size() - 1].distance_to(ground(Vector3(100, 0, 40))) < 3.0)
	# Things the scripted second player (--bot) did over the network.
	_check("bot carried a cone into the air and froze it", find_entity("base:cone", ground(Vector3(3, 3, 4)), 0.6) != null)
	_check("bot spawned the example mod's prop", find_entity("example:beach_ball", ground(Vector3(-9, 0.5, 16)), 40.0) != null)
	var left_at: Vector3 = combat_test.get("bot_left_car_at", Vector3.ZERO)
	var parked = combat_test.get("bot_car")
	print("AUTOTEST bot left its car at ", left_at)
	_check("bot drove the parked car", left_at.x > 11.0 and absf(left_at.z - 4.0) < 4.0)
	_check("bot left the car", is_instance_valid(parked) and parked.driver_id == 0)
	_check("bot deleted the trash can", find_entity("base:trash_can", ground(Vector3(-9.2, 0.4, -1.5)), 1.5) == null)
	var joints := welds.get_children()
	var pair: Array = joints[0].get_meta("ends") if joints.size() == 1 else []
	_check("bot welded two crates", pair.size() == 2)
	_check("welded crate was lifted along with its partner", pair.size() == 2 and pair[1].position.y > city.height(pair[1].position.x, pair[1].position.z) + 2.0 and absf(pair[0].position.distance_to(pair[1].position) - 1.2) < 0.15)
	_check("undo removed the barrel the bot spawned", find_entity("base:barrel", ground(Vector3(26, 0.5, 30)), 3.0) == null and int(c.get("entity_removed", 0)) >= 2)
	_check("weapons loaded from data", combat.order.size() >= 4 and combat.weapons.has("base:pistol"))
	_check("the heavy weapons are on keys 7 and 8: a power fist that throws, a launcher whose shell bursts",
		combat.order.filter(func(id): return str(id).begins_with("base:")).find("base:power_fist") == 5 and combat.order.filter(func(id): return str(id).begins_with("base:")).find("base:grenade_launcher") == 6 and combat.weapons["base:power_fist"].has("throw") and combat.weapons["base:grenade_launcher"].get("blast") is Dictionary)
	# (The guest fires the launcher into the sky during its run: core/test_bot.gd. The burst is the host's.)
	_check("a guest's launcher shell bursts on the host when its fuse runs out, hurting nobody (%d bursts of a shell, %d things hurt, %.0f m up)" % [_shell_bursts.size(), int(_shell_bursts[0]["hurt"]) if not _shell_bursts.is_empty() else -1, _shell_bursts[0]["at"].y if not _shell_bursts.is_empty() else -1.0],
		_shell_bursts.size() == 1 and int(_shell_bursts[0]["hurt"]) == 0 and _shell_bursts[0]["at"].y > 20.0 and combat.shells.is_empty())
	var cf: Dictionary = combat_test.get("car_fire", {})
	_check("a car out of health is alight at once, bursts once when its %.0f s are up (after %.2f s) and is burnt out, with %d parts fewer (event vehicle_exploded %d)" % [float(cf.get("time", 0.0)), float(cf.get("took", -1.0)), int(cf.get("lost", 0)), int(cf.get("event", 0))],
		cf.get("lit", false) and absf(float(cf.get("took", -1.0)) - float(cf.get("time", 0.0))) < 0.5 and int(cf.get("fire", 0)) == 2 and int(cf.get("bursts", 0)) == 1 and int(cf.get("lost", 0)) >= 3 and int(cf.get("event", 0)) == 1)
	# The town's civic blocks: each where the map puts it, turned to face its street, with a
	# room to walk into; and the police station next to the middle of town is alive, with its
	# patrol cars parked (the others are too far from the players of this test to be woken).
	var civic := {"base:town_hall": [Vector2i(-1, 1), 3], "base:police_station": [Vector2i(0, 1), 1], "base:hospital": [Vector2i(0, 2), 1], "base:fire_station": [Vector2i(1, 2), 0], "base:school": [Vector2i(2, 3), 2]}
	var civic_ok := true
	var civic_notes: Array = []
	for civic_id in civic:
		var civic_cell = city.cells.get(civic[civic_id][0])
		var civic_rooms := 0
		if civic_cell != null:
			for b in civic_cell["block"].get("buildings", []):
				if b.get("enterable", false) or b.get("walk_in", false):      # (walk_in: a model in a block scene, as the police station is now)
					civic_rooms += 1
		civic_ok = civic_ok and civic_cell != null and civic_cell["block_id"] == civic_id and int(civic_cell["turn"]) == int(civic[civic_id][1]) and civic_rooms >= 1
		civic_notes.append("%s at %s, turned %s, %d to walk into" % [civic_id, civic[civic_id][0], civic_cell["turn"] if civic_cell != null else "?", civic_rooms])
	# The police station is a scene made in the editor (core/block_scene.gd), not a data file:
	# every piece of the scene stands in the built block, and nothing of it is drawn from numbers.
	var ps_cell = city.cells.get(Vector2i(0, 1))
	var ps_pieces := 0
	var ps_want := -1
	var ps_drawn := -1
	var ps_station := false
	if ps_cell != null and ps_cell["root"] != null:
		ps_want = ps_cell["block"].get("pieces", []).size()
		ps_drawn = 0
		for b in ps_cell["block"].get("buildings", []):
			if not b.get("piece", false):
				ps_drawn += 1
		for n in ps_cell["root"].get_children():
			if n.is_in_group("scene_pieces"):
				ps_pieces += 1
		var ps_node = ps_cell["root"].get_node_or_null("Station")
		ps_station = ps_node != null and ps_node.find_children("*", "CollisionShape3D", true, false).size() >= 1 and ps_node.find_children("*", "MeshInstance3D", true, false).size() >= 1
	_check("a block made as a scene in the editor is built from the scene: the police station at (0, 1) is read from %s, %d of its %d pieces stand in the block, %d buildings drawn from numbers, the station model there and solid (%s)" % [
			ps_cell["block"].get("scene", "a data file") if ps_cell != null else "?", ps_pieces, ps_want, ps_drawn, ps_station],
		ps_cell != null and ps_cell["block"].has("scene") and ps_want >= 20 and ps_pieces == ps_want and ps_drawn == 0 and ps_station)
	var patrol_cars := 0
	for e in entities.get_children():
		if str(e.get("def_id")) == "base:police_car" and e.position.z > 50.0 and e.position.z < 150.0 and absf(e.position.x) < 50.0:
			patrol_cars += 1
	_check("the town has its civic buildings: a town hall, a police station, a hospital, a fire station and a school, each turned to face its street and each with a room to walk into (%s); ambulances and fire engines are things the game knows; %d patrol cars stand at the station" % ["; ".join(civic_notes), patrol_cars],
		civic_ok and Mods.defs.has("base:ambulance") and Mods.defs.has("base:fire_engine") and patrol_cars >= 2)
	# The wider town's districts: every kind is on the map, those with a room have one, nothing
	# of theirs stands out in the street, the container terminals all face the water to the
	# south, and each filling station has a main road on the side it faces.
	var district_rooms := {"base:bungalows": 0, "base:estate": 1, "base:retail": 1, "base:works": 1, "base:warehouses": 0, "base:terminal": 0,
		"base:farm": 0, "base:village_green": 1, "base:filling_station": 1, "base:sports_ground": 1}
	var district_count := {}
	var district_ok := true
	var district_wrong: Array = []
	for dk: Vector2i in city.cells:
		var d_id := str(city.cells[dk]["block_id"])
		if not district_rooms.has(d_id):
			continue
		district_count[d_id] = int(district_count.get(d_id, 0)) + 1
		var d_rooms := 0
		for b in city.cells[dk]["block"].get("buildings", []):
			if b.get("enterable", false):
				d_rooms += 1
			if absf(float(b["pos"][0])) + float(b["size"][0]) * 0.5 > 41.0 or absf(float(b["pos"][2])) + float(b["size"][2]) * 0.5 > 41.0:
				district_wrong.append("%s at %s: %s is out in the street" % [d_id, dk, b.get("id", "?")])
		if d_rooms < int(district_rooms[d_id]):
			district_wrong.append("%s at %s has no room to walk into" % [d_id, dk])
		if d_id == "base:terminal" and int(city.cells[dk]["turn"]) != 0:
			district_wrong.append("the terminal at %s does not face south" % dk)
		if d_id == "base:filling_station":
			# Drawn facing south (side 3); each quarter turn takes that round: west, north, east.
			var faces: int = [3, 0, 2, 1][int(city.cells[dk]["turn"])]
			var ends: Array = city._side_ends(dk, faces)
			if city.road_rank(ends[0], ends[1]) < 1:
				district_wrong.append("the filling station at %s does not face a main road" % dk)
	for d_id in district_rooms:
		if int(district_count.get(d_id, 0)) < 1:
			district_wrong.append("%s is nowhere on the map" % d_id)
	district_ok = district_wrong.is_empty()
	_check("the wider town has its districts: bungalows, estates, retail parks, works, warehouses, container terminals, farms, a village green, filling stations, sports grounds (%s)%s" % [district_count, "" if district_ok else "; wrong: " + "; ".join(district_wrong.slice(0, 6))], district_ok)
	# The airport: a compound of blocks that are never turned. The game fences its outline (and
	# only its outline); the runway is one unbroken level strip from end to end, painted to the
	# very edge of each block and part of the far view; the terminal and the hangars can be walked into.
	var air_kinds := ["base:air_belt", "base:hangars", "base:air_carpark", "base:air_terminal", "base:apron", "base:taxiway", "base:taxiway_link",
		"base:runway", "base:runway_link", "base:runway_west", "base:runway_east", "base:airfield"]
	var air_wrong: Array = []
	var air_cells := 0
	var air_fences := 0
	var air_rooms := 0
	var air_seen := {}
	var runway_start = null
	for ak: Vector2i in city.cells:
		var a_block: Dictionary = city.cells[ak]["block"]
		if str(a_block.get("compound", "")) != "airport":
			continue
		air_cells += 1
		var a_id := str(city.cells[ak]["block_id"])
		air_seen[a_id] = true
		if a_id == "base:runway_west":
			runway_start = ak
		if int(city.cells[ak]["turn"]) != 0:
			air_wrong.append("%s at %s is turned" % [a_id, ak])
		var want := 0
		var a_open: Array = a_block.get("compound_open", [])
		for a_side in 4:
			if not city.in_compound(ak + [Vector2i(0, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0)][a_side], "airport") and not a_open.has(["north", "east", "south", "west"][a_side]):
				want += 1
		var got := 0
		for b in a_block.get("buildings", []):
			if b.get("compound_fence", false):
				got += 1
			if b.get("enterable", false):
				air_rooms += 1
		air_fences += got
		if got != want:
			air_wrong.append("%s at %s has %d fences, its outline wants %d" % [a_id, ak, got, want])
	for a_id in air_kinds:
		if not air_seen.has(a_id):
			air_wrong.append("%s is nowhere on the map" % a_id)
	if Mods.data("blocks").get("base:runway", {}).get("buildings", []).size() != 0:
		air_wrong.append("fencing the airport changed the mod's own block")
	var runway_cells := 0
	var runway_rise := 0.0
	var runway_far := 0
	var runway_reach := 0.0
	if runway_start == null:
		air_wrong.append("the runway has no west end")
	else:
		var rk: Vector2i = runway_start
		var low := INF
		var high := -INF
		while city.cells.has(rk) and str(city.cells[rk]["block_id"]).begins_with("base:runway"):
			runway_cells += 1
			for step_n in 10:
				var ry: float = city.height(rk.x * city.cell_size - 45.0 + step_n * 10.0, rk.y * city.cell_size)
				low = minf(low, ry)
				high = maxf(high, ry)
			if str(city.cells[rk]["block_id"]) == "base:runway":
				runway_reach = float(city._ground_material(rk, city.cells[rk]["block"]).get_shader_parameter("lot_half"))
				var far_boxes = city.far[rk].get_node_or_null("Boxes") if city.far.has(rk) else null
				runway_far = far_boxes.multimesh.instance_count if far_boxes != null else 0
			if str(city.cells[rk]["block_id"]) == "base:runway_east":
				break
			rk += Vector2i(1, 0)
		runway_rise = high - low
		if not city.cells.has(rk) or str(city.cells[rk]["block_id"]) != "base:runway_east":
			air_wrong.append("the runway does not reach an east end")
	_check("the airport is one fenced compound of %d blocks (%d lengths of fence, all on its outline) with %d rooms to walk into (the terminal hall and the hangars); its runway is %d blocks from end to end, level to %.2f m, painted to the edge of each block (%.0f m) and seen from far off (%d sheets of paint in a far block)%s" % [
			air_cells, air_fences, air_rooms, runway_cells, runway_rise, runway_reach, runway_far, "" if air_wrong.is_empty() else "; wrong: " + "; ".join(air_wrong.slice(0, 6))],
		air_wrong.is_empty() and air_cells >= 30 and air_fences >= 16 and air_rooms >= 5 and runway_cells >= 8 and runway_rise < 0.05 and is_equal_approx(runway_reach, 50.0) and runway_far >= 1)
	# Rooms are lit: every room in a loaded block has a ceiling's worth of lamps (one in a small
	# room, never more than the limit), each reaching little further than its own part of the
	# room; they are on in the blocks near a player and off in the rest; a room can ask for none.
	var lit_rooms := 0
	var lit_lamps := 0
	var lit_most := 0
	var lit_wrong: Array = []
	var lit_on := 0
	for lk: Vector2i in city.cells:
		var l_root = city.cells[lk]["root"]
		if l_root == null:
			continue
		for b in city._on_land(lk).get("buildings", []):
			if not b.get("enterable", false):
				continue
			var l_body = l_root.get_node_or_null(str(b.get("id", "building")))
			if l_body == null:
				continue
			var l_lamps: Array = l_body.find_children("RoomLight*", "OmniLight3D", false, false)
			lit_rooms += 1
			lit_lamps += l_lamps.size()
			lit_most = maxi(lit_most, l_lamps.size())
			if l_lamps.is_empty() or l_body.get_node_or_null("RoomLamps") == null:
				lit_wrong.append("%s in %s %s has no lamps" % [b.get("id", "?"), city.cells[lk]["block_id"], lk])
			var l_names := {}
			for l in l_lamps:
				l_names[l.name] = true
				if l.visible != bool(city.cells[lk].get("lit", false)):
					lit_wrong.append("%s in %s: a lamp is %s but the block is %s" % [b.get("id", "?"), lk, "on" if l.visible else "off", "near" if city.cells[lk].get("lit", false) else "far"])
					break
				if l.visible:
					lit_on += 1
				if l.omni_range > Vector3(b["size"][0] * 0.5, b["size"][1], b["size"][2] * 0.5).length() + 1.6:
					lit_wrong.append("%s in %s: a lamp reaches %.0f m" % [b.get("id", "?"), lk, l.omni_range])
					break
			if l_names.size() != l_lamps.size():
				lit_wrong.append("%s in %s: lamps share a name" % [b.get("id", "?"), lk])
	var lit_try := {}
	for l_case in [["small", {"size": [5, 3, 5]}], ["hall", {"size": [76, 9, 30]}], ["none", {"size": [20, 4, 20], "lights": false}], ["close", {"size": [12, 3, 12], "lights": {"spacing": 3}}]]:
		var l_holder := Node3D.new()
		var l_size: Array = l_case[1]["size"]
		city.MapBuilder._room_lights(l_case[1], l_holder, Vector3(l_size[0], l_size[1], l_size[2]))
		lit_try[l_case[0]] = l_holder.find_children("RoomLight*", "OmniLight3D", false, false).size()
		l_holder.free()
	_check("rooms are lit: %d rooms in the loaded blocks have %d lamps on their ceilings (the most in one room %d), %d of them on, those of far blocks off; a 5 m room gets %d, a 76 m hall %d, a room that asks for none %d, one that asks for a lamp every 3 m %d%s" % [
			lit_rooms, lit_lamps, lit_most, lit_on, lit_try["small"], lit_try["hall"], lit_try["none"], lit_try["close"], "" if lit_wrong.is_empty() else "; wrong: " + "; ".join(lit_wrong.slice(0, 5))],
		lit_wrong.is_empty() and lit_rooms >= 4 and lit_on >= 1 and lit_most <= 18 and lit_try["small"] == 1 and lit_try["hall"] >= 8 and lit_try["hall"] <= 12 and lit_try["none"] == 0 and lit_try["close"] == 12)
	var inner := _inner_wall_checks()
	_check("rooms have inner walls: %d buildings in the loaded blocks have %d inner walls with %d doorways; a line across each wall is stopped by it and a line through each doorway is not; a block given a quarter turn takes its walls and room lamps round with it (%s); a room that asks for a lamp in each of 2 side rooms gets %d lamps, the hung one at %.1f m%s" % [
			inner["buildings"], inner["walls"], inner["doors"], "yes" if inner["turned"] else "NO", inner["lamps"], inner["hung"], "" if inner["wrong"].is_empty() else "; wrong: " + "; ".join(inner["wrong"].slice(0, 5))],
		inner["wrong"].is_empty() and inner["buildings"] >= 1 and inner["walls"] >= 3 and inner["doors"] >= 2 and inner["turned"] and inner["lamps"] == 3 and absf(inner["hung"] - 1.5) < 0.01)
	var furn := _furniture_checks()
	_check("rooms are furnished: %d things have models of their own (%s); each model stands on its own zero and is the size its file says, and a live one is solid as one box round its middle (%d looked at); %d more are knocked street things, each with its street thing's model and weight; in the map's blocks %d rooms hold %d modelled things of %d kinds, every one stood on its floor%s" % [
			furn["models"], ", ".join(furn["names"]), furn["live"], furn["twins"], furn["rooms"], furn["things"], furn["kinds"].size(), "" if furn["wrong"].is_empty() else "; wrong: " + "; ".join(furn["wrong"].slice(0, 6))],
		furn["wrong"].is_empty() and furn["models"] >= 12 and furn["rooms"] >= 15 and furn["things"] >= 150 and furn["kinds"].size() >= 12 and furn["live"] >= 1)
	var at: Dictionary = aircraft_test
	var built: Dictionary = at.get("built", {})
	var glide: Dictionary = at.get("glide", {})
	_check("aircraft are vehicles whose file has \"flight\": the light aircraft is built with %d wheels on the ground, %d moving parts (propeller, elevator, rudder, two ailerons), %d blades that become a blur, no damping but its own (%.2f), a camera %.0f m behind and no radio; its engine is a sound set of its own with no gears (revs %s at full throttle standing, at speed, and shut; the car set is still first: %s); there are keys for the stick; %d stand at each hangar block; the instruments are hidden on foot; let go at 45 m/s with nobody in it, in 3 s it went %.0f m and fell %.1f m (a thing with no wing falls 44), wings within %.1f degrees of level, lift %.2f of its weight; seen here: %s" % [
			int(built.get("wheels", 0)), int(built.get("moving_parts", 0)), int(built.get("blades", 0)), float(built.get("damping", -1.0)), float(built.get("chase", 0.0)), at.get("revs", []), at.get("first_set", "?"),
			int(at.get("parked", 0)), float(glide.get("went", 0.0)), float(glide.get("fell", 99.0)), absf(float(glide.get("bank", 99.0))), float(glide.get("lift", 0.0)), _aircraft_seen()],
		at.get("def", false) and int(built.get("wheels", 0)) == 3 and int(built.get("moving_parts", 0)) == 5 and int(built.get("blades", 0)) >= 1 and built.get("blur", false) and is_zero_approx(float(built.get("damping", -1.0)))
		and is_equal_approx(float(built.get("chase", 0.0)), 13.0) and built.get("sound", "") == "base:plane" and built.get("radio", true) == false
		and at.get("sound_files", false) and at.get("revs", []).size() == 3 and at["revs"][0] > 2300 and at["revs"][0] < 2500 and at["revs"][1] > at["revs"][0] + 200 and at["revs"][2] < 800 and int(at.get("gear", 9)) == 0
		and at.get("first_set", "") == "base:car" and at.get("keys", false) and int(at.get("parked", 0)) == 3 and at.get("readout_hidden", false)
		and not glide.is_empty() and float(glide["fell"]) < 20.0 and float(glide["fell"]) > -10.0 and float(glide["went"]) > 100.0 and absf(float(glide["bank"])) < 3.0 and float(glide["lift"]) > 0.7 and not glide["stalled"] and glide["controls"] == Vector3.ZERO
		and _aircraft_seen().contains("controls=(2.0, 2.0, -1.0) propeller=blur elevator=0.20 aileron_l=-0.09 aileron_r=0.09"))
	var air := _radio_checks()
	_check("radio stations are folders of audio in a mod: %d stations, %d tracks, %.0f s of music read in %d ms; each plays its tracks round the clock in order, and a shuffled station takes a different order each time round (%s)" % [air["stations"], air["tracks"], air["seconds"], air["ms"],
			" ".join(["in_order", "wraps", "shuffles", "no_repeat"].map(func(k): return "%s %s" % [k, "yes" if air[k] else "NO"]))],
		air["stations"] >= 2 and air["tracks"] >= 4 and air["unread"] == 0 and air["shortest"] > 10.0 and air["in_order"] and air["wraps"] and air["shuffles"] and air["no_repeat"])
	var on_air: Dictionary = air["on_air"]
	_check("neither Claude Radio nor Claudia's station is on the dial (%s), and there is music on it: %d songs, %d spoken pieces" % [on_air["claude"], on_air["songs"], on_air["talk"]],
		on_air["claude"].is_empty() and on_air["songs"] >= 8)
	var bot_radio: Dictionary = combat_test.get("bot_radio", {})
	_check("a car's radio comes on when a player first gets in, the driver can retune it, and nobody else can (the bot's car: %s; refused %d)" % [bot_radio, radio.stats["refused"]],
		radio.stations.has(str(bot_radio.get("left_on", ""))) and bot_radio.get("left_on", "") != bot_radio.get("own", "") and radio.stats["tunes"] >= 2 and radio.stats["refused"] >= 1)
	var cs := _car_sound_sums()
	_check("car sounds are files in a mod: %d set, engine, tyre and horn loops and %d crashes read in %d ms; over a run up to speed and back the gearbox changes up %d times, the revs falling each time (%s), stay between idle and the red line, and come back to first at idle; knocks of 3.6, 9 and 20 m/s pick crash sounds %s" % [
			cs["sets"], cs["crashes"], cs["ms"], cs["shifts"], ", ".join(cs["drops"].map(func(d): return "%d to %d" % [d[0], d[2] if d.size() > 2 else -1])), cs["picks"]],
		int(cs["sets"]) >= 1 and cs["files"] and cs["loops"] and int(cs["crashes"]) == 3 and int(cs["shifts"]) == 3 and cs["drops"].all(func(d): return d.size() > 2 and d[2] < d[0] * 0.8)
		and cs["in_range"] and int(cs["top_gear"]) == 3 and int(cs["back_to"]) == 0 and cs["idle_again"] and cs["picks"] == [0, 1, 2])
	var snd: Dictionary = combat_test.get("car_sound", {})
	var voice: Dictionary = snd.get("voice", {})
	var bot_sound_car = combat_test.get("bot_sound_car")
	_check("a driven car is heard: its engine is playing at %d rpm (idle %d) in gear %d, pitch %.2f, after two seconds with its foot down; its horn sounds for the moment the game asks and stops; a knock plays the light crash once (%s, %d heard of 2 sent together); a parked car is silent; and the host hears a guest's horn, which stops when the guest gets out (%d cars heard at once)" % [
			voice.get("rpm", 0.0), snd.get("idle", 0.0), int(voice.get("gear", -1)) + 1, voice.get("pitch", 0.0), snd.get("crash", {}), snd.get("crashes", 0), snd.get("heard", 0)],
		voice.get("engine", false) and float(voice["rpm"]) > float(snd["idle"]) + 300.0 and voice["set"] == car_sound.first_set and snd["horn_on"] and snd["horn_off"]
		and int(snd["crash"].get("sound", -1)) == 0 and int(snd["crashes"]) == 1 and int(snd["parked"]) == 0
		and combat_test.get("bot_horn", false) and is_instance_valid(bot_sound_car) and not bot_sound_car.horn)
	var mp: Dictionary = _map_test()
	_check("the map is painted from the town's own files: %dx%d, %d blocks of land, %d streets, %d buildings, in %d ms; a street, a main road, a building and the sea are each their colour on it (%s); a place in the world and its place on the picture agree; a waypoint is set and cleared with its events (%s); a mark follows a thing and goes when it does (%s); the other players are marked unless the rule says not (%s)" % [
			mp["size"].x, mp["size"].y, mp["land"], mp["roads"], mp["buildings"], mp["ms"], mp["colours"], mp["waypoint"], mp["marks"], mp["players"]],
		mp["size"].x >= 512 and int(mp["land"]) >= 50 and int(mp["roads"]) >= 50 and int(mp["buildings"]) >= 100 and not mp["colours"].has(false)
		and mp["there_and_back"] and not mp["waypoint"].has(false) and mp["marks"] == [1, 0] and mp["players"][0] == players.get_child_count() - 1 and mp["players"][1] == 0)
	var hw: Dictionary = _high_water_test()
	var high_water: Dictionary = hw["water"]
	var hw_level: float = hw["level"]
	var hw_mid: Vector3 = hw["mid"]
	var hw_deep: float = hw["deep"]
	var hw_low_rim: float = hw["low_rim"]
	var hw_cells: Dictionary = hw["cells"]
	var highest: float = hw["highest"]
	var summit_block: String = hw["summit_block"]
	var hw_sheet: Node = city.get_node_or_null("Water2")
	_check("water stands above the sea where the map says: %s at %.0f m in %d blocks, %.0f m deep at its deepest, drawn (%s), the land round it nowhere less than %.1f m above it; water_at() gives %.0f there and %.0f at the first block; the highest ground on the map is %.0f m, and the summit block stands on it ('%s')" % [
			high_water.get("name", "none"), hw_level, hw_cells.size(), hw_deep, hw_sheet != null, hw_low_rim, city.water_at(hw_mid.x, hw_mid.z), city.water_at(0.0, 0.0), highest, summit_block],
		hw_cells.size() >= 4 and hw_level > city.water_level + 10.0 and hw_deep > 5.0 and hw_sheet != null and hw_low_rim >= 1.0
		and absf(city.water_at(hw_mid.x, hw_mid.z) - hw_level) < 0.01 and absf(city.water_at(0.0, 0.0) - city.water_level) < 0.01 and highest >= 100.0 and summit_block == "base:summit")
	var om: Dictionary = mp.get("own_marks", {})
	_check("things put themselves on the map from their own files, and the map marks more: a patrol car is in the group (%s), not marked for someone the police do not want (%d), marked for someone they do (%d, %s); the car a player last drove is marked while it stands empty (%d, kept on the corner map's rim %s) and not once someone else has it (%d); a column of light stands at the waypoint, its foot in the ground, goes with the rule or the waypoint and comes back (%s)" % [
			om.get("in_group", "?"), om.get("unwanted", -1), om.get("wanted", -1), om.get("wanted_colour", "?"), om.get("parked", -1), om.get("parked_edge", "?"), om.get("taken", -1), mp.get("beam", "?")],
		om.get("in_group", false) and int(om["unwanted"]) == 0 and int(om["wanted"]) == 1 and om["wanted_colour"] == "5b8cff" and int(om["parked"]) == 1 and om["parked_edge"] and int(om["taken"]) == 0
		and mp.get("beam", []) == [true, true, true, true, true])
	var rt: Dictionary = mp["route"]
	_check("the way by road is worked out from the road list: from the middle of town to a far corner it has %d points, each step one stretch of road (%s), starting and ending on the roads nearest the two places (%s); the quickest way is %.0f m, the shortest %.0f m, a straight line %.0f m; two places on one stretch are joined straight along it (%s); found in %.1f ms" % [
			rt["points"], rt["joined"], rt["ends"], rt["quick"], rt["short"], rt["crow"], rt["one_stretch"], float(mp["route_usec"]) / 1000.0],
		rt["joined"] and rt["ends"] and rt["short"] >= rt["crow"] and rt["quick"] >= rt["short"] - 0.01 and rt["quick"] < rt["crow"] * 2.2 and rt["one_stretch"] and int(mp["route_usec"]) < 50000)      # (about 15 ms on the wide map; the limit is for a mistake that makes it several times slower, not for a busy machine)
	var hf: Dictionary = combat_test.get("hurt_felt", {})
	var hf_ok := false
	if hf.has("bleeding"):
		var e_right: Array = hf["right"]["edges"]
		var e_front: Array = hf["front"]["edges"]
		var e_behind: Array = hf["behind"]["edges"]
		var e_none: Array = hf["nowhere"]["edges"]
		hf_ok = (int(hf["shots"]["felt"]) >= 2 and int(hf["shots"]["heard"]) >= 2 and hf["shots"]["known"] and float(hf["shots"]["off"]) >= 0.0 and float(hf["shots"]["off"]) < 3.0
			and ["right", "front", "behind", "nowhere", "bleeding"].all(func(k): return int(hf[k]["messages"]) == 1)
			and ["right", "front", "behind", "nowhere"].all(func(k): return int(hf[k]["sounds"]) == 1) and int(hf["bleeding"]["sounds"]) == 0
			and is_equal_approx(hf["right"]["amount"], 6.0) and is_equal_approx(hf["front"]["amount"], 12.0) and is_equal_approx(hf["bleeding"]["amount"], 2.0)
			and hf["right"]["side"].distance_to(Vector2(1, 0)) < 0.05 and hf["front"]["side"].distance_to(Vector2(0, 1)) < 0.05 and hf["behind"]["side"].distance_to(Vector2(0, -1)) < 0.05
			and e_right[1] > e_right[0] + 0.15 and e_right[1] > e_right[2] + 0.15 and e_front[2] > e_front[3] + 0.15 and e_behind[3] > e_behind[2] + 0.05 and e_behind[2] > e_behind[0] + 0.05 and e_behind[2] < e_front[2]
			and not hf["nowhere"]["known"] and e_none[0] == e_none[1] and e_none[1] == e_none[2] and e_none[2] == e_none[3] and e_none[0] > 0.1
			and hf["bleeding"]["quiet"] and not hf["nowhere"]["quiet"] and float(hf["fading"]) > 0.4 and float(hf["fading"]) < 0.85)
	_check("a player who is hurt is told so on their own machine, and from which side: the guest's two pistol shots were felt (%s), from where the guest stood (%s m off); harm from the right lights the right edge %s, from in front the top %s, and from behind a moment later the bottom, with what is left of the top %s (left, right, top, bottom); three hurts in one tick come as %s message of %s; harm from nowhere lights all four alike %s; each has a sound but bleeding (%s), which is a soft pulse; the flash is at %s of its strength 0.18 s on" % [
			hf.get("shots", {}).get("felt", "?"), hf.get("shots", {}).get("off", "?"), hf.get("right", {}).get("edges", "?"), hf.get("front", {}).get("edges", "?"), hf.get("behind", {}).get("edges", "?"),
			hf.get("front", {}).get("messages", "?"), hf.get("front", {}).get("amount", "?"), hf.get("nowhere", {}).get("edges", "?"), hf.get("bleeding", {}).get("sounds", "?"), hf.get("fading", "?")],
		hf_ok)
	if not hf_ok:
		print("AUTOTEST hurt, as measured: ", hf)
	var guest_stances: Array = _stances_seen.filter(func(s): return s[0] != 1)
	print("AUTOTEST a guest's stances as they arrived here (ms since this copy started): ", guest_stances.map(func(s): return "%d '%s'" % [s[3], s[1]]))
	_check("a guest's climb is seen here: its stance arrived and its body took the pose, then let it go (%s)" % [guest_stances.map(func(s): return "'%s' pose '%s'" % [s[1], s[2]])],
		guest_stances.size() >= 2 and guest_stances[0][1] == "climb" and guest_stances[0][2] == "climb" and guest_stances[1][1] == "" and guest_stances[1][2] != "climb")
	_check("a guest's guard is seen here: put up on its own machine as the right mouse button does it, its stance arrived and its body took the block, then let it go (%s)" % [
			guest_stances.slice(2, 4).map(func(s): return "'%s' pose '%s'" % [s[1], s[2]])],
		guest_stances.size() >= 4 and guest_stances[2][1] == "block" and guest_stances[2][2] == "block" and guest_stances[3][1] == "" and guest_stances[3][2] != "block")
	var guest_swims: Array = _swims_seen.filter(func(s): return s[0] != 1)
	var swim_tilt := float(Movement.conf()["swim"]["tilt"])
	_check("a guest's swim is seen here: its stance arrived, its body took the pose and lay forward (%s; lying %s rad of %.2f), then stood again; and its claim to be drowning on dry land was refused (taken %d, refused %d)" % [
			guest_stances.slice(4, 6).map(func(s): return "'%s' pose '%s'" % [s[1], s[2]]), guest_swims.map(func(s): return snappedf(-float(s[1]), 0.01)), swim_tilt, combat.drowned["taken"], combat.drowned["refused"]],
		guest_stances.size() >= 6 and guest_stances[4][1] == "swim" and guest_stances[4][2] == "swim" and guest_stances[5][1] == "" and guest_stances[5][2] != "swim"
			and guest_swims.size() == 1 and absf(float(guest_swims[0][1]) + swim_tilt) < 0.05 and int(guest_swims[0][2]) == 1 and combat.drowned["taken"] == 0 and combat.drowned["refused"] >= 1)
	var guest_low: Array = _crouches_seen.filter(func(s): return s[0] != 1)
	var guest_fell: Array = _falls_seen.filter(func(s): return s[0] != 1)
	var low_conf: Dictionary = Movement.conf()["crouch"]
	var fall_conf: Dictionary = Movement.conf()["fall"]
	var drop_speed := sqrt(2.0 * 9.8 * 6.5)
	var later_stances: Array = guest_stances.slice(6).map(func(s): return str(s[1]))
	_check("a guest's crouch is seen here as a shorter body with its legs folded (%s m tall, legs '%s', chest %s m up), and its fall of 6.5 m, which only its own machine knew of, was charged by the host from what the host saw of it: %s m/s (it was %.2f), %s health; its stances after the swim: %s" % [
			guest_low.map(func(s): return snappedf(float(s[1]), 0.01)), guest_low.map(func(s): return s[2]), guest_low.map(func(s): return snappedf(float(s[3]), 0.01)),
			guest_fell.map(func(s): return snappedf(float(s[1]), 0.01)), drop_speed, guest_fell.map(func(s): return snappedf(float(s[2]), 0.1)), later_stances],
		guest_low.size() == 1 and is_equal_approx(float(guest_low[0][1]), float(low_conf["height"])) and str(guest_low[0][2]) == str(low_conf["pose"]) and absf(float(guest_low[0][3]) - float(low_conf["body_at"])) < 0.02
			and guest_fell.size() == 1 and absf(float(guest_fell[0][1]) - drop_speed) < 1.5 and float(guest_fell[0][2]) > 3.0
			and later_stances == ["crouch", "", "fall", "land", ""])
	var hs: Dictionary = combat_test.get("hit_seen", {})
	var own_ways := ["right", "front", "behind"].all(func(k): return hf.has(k) and int(hf[k]["shown"]) == 1 and int(hf[k]["voiced"]) == 0 and hf[k]["flinch_way"].distance_to(Vector3(hf[k]["away"].x, 0.0, hf[k]["away"].z).normalized()) < 0.05)
	_check("someone who is hit is seen and heard to be, on every machine: the guest's body flinched away from a scratch from one side (shown %s, leaning %s, %s m from where it was said to come from) and was heard (%s, at its own pitch %s); two hits in one tick were %s to look at, and it was not heard twice in a third of a second (%s); the host's own body leans away from each blow and leaves the sound to the hurt view (%s); harm from nowhere leans it straight back; bleeding shows nothing (%s)" % [
			hs.get("scratch", "?"), hs.get("way", "?"), hs.get("from_off", "?"), hs.get("voiced", "?"), hs.get("pitch", "?"), hs.get("two_in_a_tick", "?"), hs.get("again", "?"), own_ways, hf.get("bleeding", {}).get("shown", "?")],
		hs.get("scratch", 0) == 1 and hs["flinched"] and hs["voiced"] and hs["way"].distance_to(Vector3(-1, 0, 0)) < 0.05 and float(hs["from_off"]) < 0.05
			and float(hs["pitch"]) >= 0.86 and float(hs["pitch"]) <= 1.2 and hs["two_in_a_tick"] == 1 and hs["again"] and hs["flinches"] == 2 and own_ways
			and int(hf["nowhere"]["shown"]) == 1 and hf["nowhere"]["flinch_local"].distance_to(Vector3(0, 0, -1)) < 0.05 and int(hf["bleeding"]["shown"]) == 0)
	_check("empty hands punch: the weapon marked bare_hands is what they use (%s), and the host lets a player with nothing selected use it" % combat.bare,
		combat.bare == "base:fists" and combat_test.get("bare_punch", false))
	var bare_in_list: Array = combat.order.filter(func(id): return bool(combat.weapons[id].get("bare_hands", false)))
	var fu: Array = combat_test.get("fists_up", [0.0, "-"])
	_check("fists and hands are one choice: no bare_hands weapon is in the list one picks from (%s), %d weapons on keys 2 and up; a punch with empty hands puts the fists up (%.1f s left, pose '%s')" % [bare_in_list, combat.order.size(), fu[0], fu[1]],
		bare_in_list.is_empty() and combat.weapons.has(combat.bare) and float(fu[0]) > 0.0 and float(fu[0]) <= float(combat.weapons[combat.bare].get("stays_up", 0.0)) and str(fu[1]) in ["guard", "punch"])
	var fr: Dictionary = combat_test.get("fight_or_run", {})
	_check("someone a player punches fights or runs: one who hits back goes after them (%s), one who does not runs (%s), and a bullet makes nobody fight (%s); %d of 400 people are ones who hit back; a person seen with fists up is seen so by everyone (see SYNC fists)" % [
			fr.get("reactions", [[]])[0], fr.get("reactions", [[], []])[1], fr.get("reactions", [[], [], []])[2], fr.get("of_400", 0)],
		fr.get("reactions", []) == [[true, false], [false, true], [false, false]] and int(fr.get("events", 0)) == 1 and int(fr["of_400"]) > 80 and int(fr["of_400"]) < 160)
	var po: Dictionary = combat_test.get("put_out", {})
	_check("taking a car the game is driving puts its driver out on the road: the same person (at the wheel %s, on the road %s), %.1f m from the car on the driver's side, down and limp, then up and %.1f m away, with a pavement of %d corners to walk once calm; the taker is at the wheel (%s)" % [
			po.get("before", "?"), po.get("now", "?"), po.get("beside", -1.0), po.get("ran", -1.0), po.get("path", 0), po.get("at_wheel", "?")],
		po.get("found", false) and int(po["by"]) == 1 and int(po["at_wheel"]) == 1 and po["same"]
		and po["beside"] < 2.6 and po["side"] > 0.8 and po["down"] and po["limp"] and po["up"] and po["ran"] > 6.0 and int(po["path"]) >= 3)
	var bpo: Dictionary = combat_test.get("bot_put_out", {})
	_check("a guest standing at the driver's door takes a driven car, and the driver lands there unhurt and is not flung: put out by player %s, %.1f m from the car on the driver's side, never faster than %.1f m/s or higher than %.1f m, health %s" % [
			bpo.get("by", "?"), bpo.get("from_car", -1.0), bpo.get("top_speed", -1.0), bpo.get("top_height", -1.0), bpo.get("health", "?")],
		int(bpo.get("by", 1)) == int(combat_test.get("bot_id", -2)) and bpo["from_car"] < 2.6 and bpo["side"] > 0.8 and bpo["top_speed"] < 6.0 and bpo["top_height"] < 2.2 and not bpo["dead"] and bpo["health"] >= 99.0)
	# People who are somebody (mods/base/scripts/people.gd): what was done to that driver is
	# written down with who did it, and reads differently to the one who did it and to the host.
	var folk: Node = Hooks.get_node_or_null("base_people")
	var thrown_by_guest: Array = []
	var remembered := 0
	if folk != null:
		remembered = folk.cast.size()
		for who in folk.cast:
			for deed in folk.cast[who]["deeds"]:
				if deed["what"] == "put_out" and int(deed["by"]) > 1:
					thrown_by_guest.append([str(folk.cast[who]["name"]), folk.line_for(deed, int(deed["by"])), folk.line_for(deed, 1), deed["seen"]])
	_check("what is done to somebody is remembered with who did it: %d people remembered by the end of the test; the driver a guest threw out (%s) has it down as \"%s\" to that guest and \"%s\" to the host; seen by players %s" % [
			remembered, thrown_by_guest[0][0] if not thrown_by_guest.is_empty() else "nobody", thrown_by_guest[0][1] if not thrown_by_guest.is_empty() else "", thrown_by_guest[0][2] if not thrown_by_guest.is_empty() else "", thrown_by_guest[0][3] if not thrown_by_guest.is_empty() else []],
		not thrown_by_guest.is_empty() and thrown_by_guest[0][1] == "Thrown out of a car by you." and thrown_by_guest[0][2] == "Thrown out of a car by another player." and remembered >= 3)
	var tw: Dictionary = combat_test.get("turner_wheel", {})
	var sweep: Dictionary = combat_test.get("turner_sweep", {})
	_check("the steering wheel turns with the steering and the driver's hands stay on it: a car at full left lock has its wheel turned %.0f degrees, the top of the rim %.2f m to the left, shared as %s of 8 steps; from lock to lock (%d positions) the wrists are never more than %.4f m off the hands, the upper arms %.4f m off their length, with %.3f m of reach to spare; the driver's eyes are at %s" % [
			rad_to_deg(float(tw.get("angle", 0.0))), tw.get("top", Vector3.ZERO).x, combat_test.get("turner_steer", "?"), sweep.get("steps", 0), sweep.get("off_hand", 9.0), sweep.get("off_length", 9.0), sweep.get("spare", -9.0), combat_test.get("turner_eye", "?")],
		tw.get("has_wheel", false) and int(tw.get("arms", 0)) == 2 and absf(float(tw["angle"]) - deg_to_rad(75.0)) < 0.02 and tw["top"].x > 0.1 and int(combat_test.get("turner_steer", 0)) == 8
		and int(sweep["steps"]) == 41 and sweep["off_hand"] < 0.002 and sweep["off_length"] < 0.002 and sweep["spare"] > 0.005
		and combat_test["turner_eye"].distance_to(Vector3(0.38, 1.37, 0.22)) < 0.01)
	var wheel := _drivers_seen()
	var bot_drove: Dictionary = combat_test.get("bot_seen_driving", {})
	_check("someone is seen at the wheel: %d vehicle files name a driver (a model of %d triangles); %d cars the game drives show one in colours from the lists, %d parked ones show nobody; the bot was seen driving in its own shirt (%s)" % [wheel["files"], wheel["triangles"], wheel["game"], wheel["empty"], bot_drove.get("colors", {}).get("shirt", "?")],
		wheel["files"] >= 4 and wheel["broken"].is_empty() and wheel["triangles"] > 60 and wheel["triangles"] <= 500 and wheel["game"] >= 2 and wheel["empty"] >= 1
		and wheel["wrong"].is_empty() and wheel["off_list"].is_empty()
		and int(bot_drove.get("who", -1)) == int(combat_test.get("bot_id", -2)) and bot_drove.get("colors", {}).get("shirt", "?") == combat_test.get("bot_shirt", "!"))
	if not (wheel["wrong"].is_empty() and wheel["off_list"].is_empty() and wheel["broken"].is_empty()):
		print("DRIVERS wrong: %s; off the lists: %s; broken files: %s" % [wheel["wrong"], wheel["off_list"], wheel["broken"]])
	var grip := _guns_in_hand()
	_check("every gun is a model from its mod, low poly (the biggest %d triangles of 200; excepted: %s), held in the figure's hand with a pose from data; a player says where its muzzle is" % [grip["triangles"], grip["excepted"]],
		grip["guns"] >= 3 and grip["held"] == grip["guns"] and grip["posed"] == grip["guns"] and grip["muzzles"] == grip["guns"] and grip["emptied"]
		and grip["no_pose"].is_empty() and grip["aims"] >= 2 and grip["kicks"] >= 3 and combat.weapons["base:fists"].has("strike_pose")
		and grip["triangles"] > 40 and grip["triangles"] <= GUN_TRIANGLES and grip["over"].is_empty() and local_player() != null and local_player().has_method("muzzle"))
	# The look: one shared material everywhere, and rules that switch the old-console style.
	var old_style := 0
	var meshes := find_children("*", "MeshInstance3D", true, false)
	for mi in meshes:
		if mi.material_override is BaseMaterial3D:
			old_style += 1
		elif mi.material_override == null and mi.mesh != null:      # an imported model: every surface must be converted
			for i in mi.mesh.get_surface_count():
				if not (mi.get_surface_override_material(i) is ShaderMaterial):
					old_style += 1
	# Models made in Blender load straight from the mod folder, in parts, coloured by role.
	var person: Node3D = Mods.model(Mods.dir_of("base").path_join("models/person.glb"))
	var part_names: Array = []
	if person:
		for part in person.find_children("*", "MeshInstance3D", true, false):
			part_names.append(str(part.name))
		person.free()
	_check("the person model loads from the mod folder in separate parts (11 of the body, 6 pieces of hair, hat and beard)", part_names.size() == 17 and part_names.has("head") and part_names.has("thigh_l") and part_names.has("forearm_r") and part_names.has("hair_long") and part_names.has("beard"))
	var me_figure: Node3D = local_player().figure
	_check("players wear it, coloured by role", me_figure != null and me_figure.roles.has("shirt") and me_figure.roles.has("skin") and me_figure.parts.has("upper_arm_r"))
	_check("pedestrians wore it too", combat_test.get("npc_has_figure", false))
	_check("every object uses the shared look material", meshes.size() > 50 and old_style == 0)
	# The game ships with the clean picture (the owner's direction, 2026-12-04: old-console
	# models, modern presentation); the old-console picture is a rule somebody can switch on.
	var snap_shipped: float = Look.state()["snap"]
	var shipped_on := bool(Rules.get_value("base:retro_look", true))
	Rules.set_value("base:retro_look", true)
	var snap_on: float = Look.state()["snap"]
	Rules.set_value("base:retro_wobble", 2.0)
	var snap_coarse: float = Look.state()["snap"]
	Rules.set_value("base:retro_look", false)
	var snap_off: float = Look.state()["snap"]
	Rules.set_value("base:retro_wobble", 1.0)
	_check("the game ships with the clean picture (retro look %s, corners snapping to %.0f lines), and the retro rules set, coarsen and switch off the corner wobble (%.0f, %.0f, %.0f)" % [
			"on" if shipped_on else "off", snap_shipped, snap_on, snap_coarse, snap_off],
		not shipped_on and snap_shipped == 0.0 and is_equal_approx(snap_on, 240.0) and is_equal_approx(snap_coarse, 120.0) and snap_off == 0.0 and Look.state()["snap"] == 0.0)
	var with_sound := 0
	for id in combat.weapons:          # (every weapon, the bare_hands one too: it is not in the list one picks from)
		if Mods.sound(combat.file_of(combat.weapons[id], "sound")) != null:
			with_sound += 1
	_check("weapon sounds load straight from the mod folder", with_sound == combat.weapons.size())
	_check("damage hurt a pedestrian without killing it", combat_test.get("npc_hurt", false))
	_check("more damage killed it", combat_test.get("npc_dead", false))
	_check("a car takes a scratch, then enough damage wrecks it", combat_test.get("car_survives_a_scratch", false) and combat_test.get("car_wrecked", false))
	# Two pistol shots at 25 each: 50 off through the body, less through a limb (0.6 or 0.7 of it).
	var after_two := float(combat_test.get("host_health_after_two_shots", 0.0))
	_check("bot's two pistol shots hit the host's player", after_two > 45.0 and after_two < 71.0 and combat.stats["hits"] >= 3)
	_check("a hit lands on the body part nearest to it", combat_test.get("hit_finds_part", []) == ["head", "forearm_l", "torso"])
	_check("a limb takes some damage before it comes off", combat_test.get("limb_holds_at_first", false))
	_check("enough damage severs it, leaves a loose piece, and it bleeds", combat_test.get("limb_severed", false) and int(combat_test.get("debris", 0)) >= 1)
	_check("fists and the gore rule switched off do not sever", combat_test.get("no_sever_when_off", false))
	_check("a head shot counts double; losing the head kills", combat_test.get("head_shot_counts_double", false) and combat_test.get("losing_head_kills", false))
	_check("losing a leg fells a pedestrian for good and they bleed", combat_test.get("leg_loss_fells_and_bleeds", false))
	_check("a pedestrian that is down is limp: every limb it still has hangs loose", combat_test.get("fallen_is_limp", false))
	_check("a cut limb leaves a capped stump", combat_test.get("stump_capped", false))
	_check("a grenade at the feet breaks the torso and hips into chunks (the guest's, in SYNC broken)", combat_test.get("blown_apart", false))
	var people := _people_differ()
	print("AUTOTEST people ", people)
	_check("people differ: %d hair styles, heights %.2f to %.2f, widths %.2f to %.2f over 200 of them" % [people["styles"], people["shortest"], people["tallest"], people["slightest"], people["broadest"]], people["styles"] >= 6 and people["rarest"] >= 4 and people["shortest"] < 0.95 and people["tallest"] > 1.05 and people["slightest"] < 0.94 and people["broadest"] > 1.12 and people["bearded"] > 15 and people["bearded"] < 80)
	_check("a person wears one hair piece, which is decoration and not a part to hit", people["one_piece"] and people["not_a_part"] and people["sized"])
	var limp_body = combat_test.get("limp_body")
	var limp_ok: bool = is_instance_valid(limp_body) and limp_body.dead and limp_body.limp and limp_body._limp.bodies.size() == 9
	var limp_low := INF
	if limp_ok:
		for part_name in limp_body._limp.bodies:
			var b: RigidBody3D = limp_body._limp.bodies[part_name]
			limp_low = minf(limp_low, b.global_position.y - city.surface(b.global_position.x, b.global_position.z))
	_check("a dead pedestrian stays limp where it fell, limbs on the ground not through it (lowest %.2f m)" % limp_low, limp_ok and limp_low > -0.2 and limp_low < 1.0)
	_check("a player loses a hand and cannot fire", combat_test.get("player_limb", false))
	_check("a full heal puts it back", combat_test.get("full_heal_restores", false))
	_check("cars wear the modelled body, wheels on the suspension", combat_test.get("car_model", false))
	_check("a hit on a car finds the door, the lamp, the roof", combat_test.get("car_hit_finds_part", []) == ["door_fl", "headlight_r", "chassis"])
	_check("vehicle damage rule off keeps a car whole", combat_test.get("car_whole_when_rule_off", false))
	_check("enough damage takes a door off, and the door soaks up part of it", combat_test.get("car_door_off", false))
	_check("a crash strips the nose in order (bumper, then lamps) and leaves the rest alone", combat_test.get("crash_ok", false))
	print("AUTOTEST pickup ", combat_test.get("pickup", {}))
	_check("the pickup stands on its four wheels in its modelled body", combat_test.get("pickup_ok", false))
	_check("a crate dropped in the pickup's bed stays in it", combat_test.get("pickup_carries", false))
	print("AUTOTEST van ", combat_test.get("van", {}))
	_check("the van stands level on its four wheels in its modelled body, a little over two metres tall", combat_test.get("van_ok", false))
	_check("every part a vehicle's data names is in its model", combat_test.get("vehicle_parts_ok", false))
	_check("a parked car nearby is not damaged by it", combat_test.get("parked_car_untouched", false))
	_check("a bullet breaks a building's window, and everyone is sent which (the pane at, broken, shown here: %s)" % [combat_test.get("window", "?")], combat_test.get("window_ok", false))
	_check("harm short of taking a part off shows on the car: a crumpled bonnet, a door's pane broken, a cracked windscreen (marks '%s')" % combat_test.get("car_marks", "?"), combat_test.get("car_marks_ok", false))
	_check("gore rules loaded", Mods.rules.has("base:gore") and Mods.rules.has("base:bleeding"))
	var shot_crate := find_entity("base:crate", ground(Vector3(34, 0.5, 30)), 8.0)
	var shoved: float = Vector2(shot_crate.position.x - 34.0, shot_crate.position.z - 30.0).length() if shot_crate else 0.0
	print("AUTOTEST shot crate moved ", shoved)
	_check("bot's shot shoved a crate without breaking it", shoved > 0.3)
	_check("a pedestrian near a gunshot runs away from it", combat_test.get("npc_fled", false))
	_check("a shot at a car reaches its driver, weakened", is_equal_approx(float(combat_test.get("driver_health", 0.0)), 65.0))
	_check("a car at speed hurts and throws a player on foot", float(combat_test.get("run_over_health", 100.0)) < 95.0 and float(combat_test.get("run_over_thrown", 0.0)) > 0.5)
	_check("a patrol car with a clear view fires (its view: %s)" % combat_test.get("police_view", "not looked at"), combat_test.get("police_fired", false))
	_check("a patrol car fires at a wanted passenger in a seat (item 704; %s)" % combat_test.get("police_passenger_view", "not looked at"), combat_test.get("police_fired_passenger", false))
	_check("a player with no health left dies", combat_test.get("guest_died", false))
	_check("a dead player lies where they fell until they click, not coming back when the respawn time is up", combat_test.get("guest_waits", false))
	_check("a guest's click after the respawn time brings them back, one that came too soon did not (back %.1f s after the time; the click is 0.7 s after)" % float(combat_test.get("guest_clicked_back_in", -1.0)), float(combat_test.get("guest_clicked_back_in", 9.0)) > 0.2 and float(combat_test.get("guest_clicked_back_in", 9.0)) < 2.5)
	_check("and comes back at the start with full health", combat_test.get("guest_back", false))
	_check("a blow that throws, taken in a vehicle, is not kept for getting out (kept %s)" % str(combat_test.get("no_throw_kept_in_car", "?")), combat_test.get("no_throw_kept_in_car", Vector3.ONE) == Vector3.ZERO)
	_check("a teleport or respawn leaves behind what was throwing them (left %s)" % str(combat_test.get("no_throw_after_teleport", "?")), combat_test.get("no_throw_after_teleport", Vector3.ONE) == Vector3.ZERO)
	_check("having died with a hand gone, they come back with both", combat_test.get("back_whole", false))
	_check("and the police hand back a whole, healed player too", combat_test.get("caught_whole", false))
	for ev in ["prop_grabbed", "prop_released", "vehicle_entered", "vehicle_exited", "entity_removed", "props_welded", "weapon_fired", "player_hurt", "player_killed", "player_respawned", "npc_hurt", "npc_killed", "vehicle_wrecked", "npc_scared", "player_run_over", "limb_severed", "vehicle_crashed", "vehicle_part_lost", "explosion"]:
		_check("event fired: " + ev, int(c.get(ev, 0)) >= 1)


## A house in a block that follows the land sits within a metre of the ground under it.
## Every building of a block stands as high above the ground where it is as its block file
## says (0 for nearly all of them; a boulder is sunk in a little, a gallery is up a mast).
## Tried on one block in twenty across the whole map.
func _on_slope_ok() -> bool:
	var tried := 0
	var seen := 0
	for k in city.cells:
		var cell: Dictionary = city.cells[k]
		if cell["level"] or cell["block"].get("buildings", []).is_empty():
			continue
		seen += 1
		if seen % 20 != 1:
			continue
		var given: Dictionary = {}           # a building's id -> the height its block file gives it
		for b in cell["block"]["buildings"]:
			given[str(b.get("id", "building"))] = float(b.get("pos", [0, 0, 0])[1])
		var o: Vector3 = city.origin(k)
		for b in city._on_land(k)["buildings"]:
			var id := str(b.get("id", "building"))
			if not given.has(id):
				id = id.substr(0, id.rfind("_"))      # (a piece of a long wall: "wall_3" is part of "wall")
			var want: float = city.height(o.x + b["pos"][0], o.z + b["pos"][2]) + float(given.get(id, 0.0))
			if absf(o.y + b["pos"][1] - want) > 0.01:
				print("NOT ON THE GROUND: ", cell["block_id"], " ", k, " ", b.get("id"), " ", o.y + b["pos"][1] - want)
				return false
		tried += 1
	return tried >= 10


## What the built blocks' buildings are wearing (see core/building_detail.gd).


## True when a vehicle's figure holds every part and wheel its data (mods/base/figures/) names. The model may
## carry more (a cab's inside, a steering wheel): those are decoration, so a part the PC adds does not break it.
func _figure_has_its_parts(v: Node3D) -> bool:
	if v == null or v.figure == null:
		return false
	var fdef: Dictionary = v.figure.def
	var names: Array = fdef.get("parts", {}).keys() + fdef.get("wheels", {}).keys()
	if names.size() < 5:
		return false
	for part_name in names:
		if not v.figure.parts.has(part_name):
			return false
	return true


## A second kind of car: a pickup. It stands on its wheels, and what is dropped in its bed
## stays there. Also checks that every vehicle's data names only parts its model has.
func _pickup_test() -> void:
	var truck: Node3D = _server_spawn({"id": "base:pickup", "xform": Transform3D(Basis(), ground(Vector3(64, 0.5, 44))), "transient": true})
	if truck == null:
		return
	await get_tree().create_timer(1.2).timeout
	var load_at: Vector3 = truck.global_transform * Vector3(0, 1.5, -1.35)
	var cargo: Node3D = _server_spawn({"id": "base:crate", "xform": Transform3D(Basis(), load_at), "transient": true})
	await get_tree().create_timer(1.8).timeout
	var in_bed: Vector3 = truck.global_transform.affine_inverse() * cargo.global_position
	var listed := 0
	var missing: Array = []
	for id in Mods.defs:                   # every vehicle's data must name parts its model really has
		var vdef: Dictionary = Mods.defs[id]
		if vdef["kind"] != "vehicle" or not vdef.has("figure"):
			continue
		var probe: Node3D = load("res://core/figure.gd").new()
		if probe.build(str(vdef["figure"])):
			var fdef: Dictionary = probe.def
			var names: Array = fdef.get("parts", {}).keys() + fdef.get("wheels", {}).keys()
			for side in fdef.get("crash", {}):
				names.append_array(fdef["crash"][side])
			for part_name in names:
				listed += 1
				if not probe.parts.has(part_name):
					missing.append("%s: %s" % [id, part_name])
		else:
			missing.append("%s: no model" % id)
		probe.free()
	combat_test["pickup"] = {"parts": truck.figure.parts.size() if truck.figure else 0, "height": snappedf(truck.global_position.y - city.surface(truck.global_position.x, truck.global_position.z), 0.01),
		"tilt": snappedf(rad_to_deg(truck.global_basis.y.angle_to(Vector3.UP)), 0.1), "crate_in_bed": [snappedf(in_bed.x, 0.01), snappedf(in_bed.y, 0.01), snappedf(in_bed.z, 0.01)],
		"parts_listed": listed, "parts_missing": missing}
	combat_test["pickup_ok"] = _figure_has_its_parts(truck) and truck._wheels.size() == 4 and absf(truck.global_position.y - city.surface(truck.global_position.x, truck.global_position.z)) < 0.25 and truck.global_basis.y.angle_to(Vector3.UP) < 0.1
	# A third kind: a van. It stands level on its wheels in its modelled body, and is as tall as it should be.
	var van: Node3D = _server_spawn({"id": "base:van", "xform": Transform3D(Basis(), ground(Vector3(71, 0.5, 44))), "transient": true})
	if van != null:
		await get_tree().create_timer(1.5).timeout
		var top := 0.0
		if van.figure:
			for mesh in van.figure.find_children("*", "MeshInstance3D", true, false):
				var box: AABB = (mesh as MeshInstance3D).global_transform * (mesh as MeshInstance3D).get_aabb()
				top = maxf(top, box.end.y - city.surface(van.global_position.x, van.global_position.z))
		combat_test["van"] = {"parts": van.figure.parts.size() if van.figure else 0, "wheels": van._wheels.size(), "tall": snappedf(top, 0.01),
			"tilt": snappedf(rad_to_deg(van.global_basis.y.angle_to(Vector3.UP)), 0.1)}
		combat_test["van_ok"] = _figure_has_its_parts(van) and van._wheels.size() == 4 and top > 1.95 and top < 2.3 and van.global_basis.y.angle_to(Vector3.UP) < 0.12
	# The bed floor is 0.78 up; a 1 m crate resting on it has its middle near 1.3, inside the walls.
	combat_test["pickup_carries"] = absf(in_bed.x) < 0.5 and in_bed.z < -0.5 and in_bed.z > -2.2 and in_bed.y > 0.9 and in_bed.y < 1.6
	combat_test["vehicle_parts_ok"] = listed >= 80 and missing.is_empty()
	cargo.queue_free()
	truck.queue_free()


## Do people come out different from one another, and is each one put together properly?
func _people_differ() -> Dictionary:
	var Figure := load("res://core/figure.gd")
	var person: Dictionary = Mods.data("figures").get("base:person", {})
	var build: Dictionary = Mods.defs.get("base:pedestrian", {}).get("build", {})
	var hair: Array = person.get("variants", {}).get("hair", [])
	var beard: Array = person.get("variants", {}).get("beard", [])
	var out := {"styles": 0, "rarest": 0, "bearded": 0, "shortest": INF, "tallest": 0.0, "slightest": INF, "broadest": 0.0, "one_piece": false, "not_a_part": false, "sized": false}
	if hair.is_empty() or beard.is_empty() or not build.has("height") or not build.has("width"):
		return out
	var seen: Dictionary = {}
	for pick in 200:
		var style := str(hair[Figure.number_for(pick, "hair") % hair.size()])
		seen[style] = int(seen.get(style, 0)) + 1
		if str(beard[Figure.number_for(pick, "beard") % beard.size()]) != "":
			out["bearded"] += 1
		var tall: float = lerpf(build["height"][0], build["height"][1], (Figure.number_for(pick, "tall") % 1000) / 999.0)
		var wide: float = lerpf(build["width"][0], build["width"][1], (Figure.number_for(pick, "wide") % 1000) / 999.0)
		out["shortest"] = minf(out["shortest"], tall)
		out["tallest"] = maxf(out["tallest"], tall)
		out["slightest"] = minf(out["slightest"], wide)
		out["broadest"] = maxf(out["broadest"], wide)
	out["styles"] = seen.size()
	out["rarest"] = seen.values().min()
	# One real pedestrian: the body left lying for the limp check.
	var body = combat_test.get("limp_body")
	if is_instance_valid(body) and body.figure:
		var fig: Node3D = body.figure
		var pieces := 0
		for n in fig.find_children("*", "Node3D", true, false):
			if hair.has(str(n.name)):
				pieces += 1
		var kept := str(fig.look.get("hair", ""))
		out["one_piece"] = pieces == (0 if kept == "" or not fig.painted.is_empty() else 1)      # (a painted person's hair is their own, no piece)
		out["not_a_part"] = fig.parts.size() == 11 and not fig.parts.has(kept)
		var own: float = float(fig.painted.get("tall", 1.0))             # (painted: their own height, and four tenths of what a pick adds or takes: core/figure.gd)
		var part := 1.0 if fig.painted.is_empty() else 0.4
		out["sized"] = fig.size.y >= own * lerpf(1.0, float(build["height"][0]), part) - 0.001 and fig.size.y <= own * lerpf(1.0, float(build["height"][1]), part) + 0.001 and is_equal_approx(fig.size.y, fig.size.z)
	return out


## Blocks are built and brought to life a piece at a time (city._work). Does a block made
## that way stay out of sight until it is whole, come out the same as one made all at once,
## and can one that is half built or half awake be left behind cleanly? Uses a block
## nobody is near, and leaves it taken down again.
func _blocks_in_pieces() -> Dictionary:
	var out := {"found": false}
	var spare: Array = []
	for c: Vector2i in city.cells:
		var at: Dictionary = city.cells[c]
		if at["root"] == null and not at.has("building") and not at["visited"] and at["block"].get("nav", true) and city._wants_roads(c) and city.far.has(c):
			spare.append(c)
	if spare.size() < 2:
		return out
	out["found"] = true
	var k: Vector2i = spare[0]
	var cell: Dictionary = city.cells[k]
	var loads: int = city.stats["loads"]
	var extra := int(city.stats.get("extra_steps", 0))
	# Built in pieces.
	var done: bool = city._build_step(k)
	out["hidden"] = not done and cell["root"] == null and cell.has("building") and not cell["building"]["root"].visible and city.far[k].visible
	var pieces := 1
	while not done and pieces < 50:
		done = city._build_step(k)
		pieces += 1
	out["pieces"] = pieces - (int(city.stats.get("extra_steps", 0)) - extra)    # (the steps that were a piece's further slices are not pieces: Iteration 199)
	var root: Node3D = cell["root"]
	out["whole"] = root != null and root.visible and not cell.has("building") and city.stats["loads"] == loads + 1 and not city.far[k].visible
	var solid: Node = root.get_node_or_null("Ground/CollisionShape3D") if root else null
	if solid == null and root != null and root.has_node("Ground"):
		for child in root.get_node("Ground").get_children():
			if child is CollisionShape3D:
				solid = child
	out["solid"] = solid != null and solid.shape is ConcavePolygonShape3D and solid.shape.get_faces().size() > 1000
	out["parts_in_pieces"] = root.find_children("*", "", true, false).size() if root else -1
	# Taken down, then built all at once: the same thing.
	city._unload(k)
	city._load(k)
	root = cell["root"]
	out["parts_at_once"] = root.find_children("*", "", true, false).size()
	# Another, thrown away half built.
	var other: Vector2i = spare[1]
	city._build_step(other)
	city._build_step(other)
	var half_built: bool = city.cells[other].has("building")
	city._drop_build(other)
	out["dropped"] = half_built and not city.cells[other].has("building") and city.cells[other]["root"] == null
	# Half woken (its routes are being worked out on another thread), then left behind.
	city._wake_step(k)
	out["waiting_for_routes"] = cell.has("waking") and int(cell["waking"]["stage"]) == city.ROUTES_PENDING and not cell["live"]
	city._cancel_wake(k)
	out["cancelled"] = not cell.has("waking") and not cell["live"] and not root.has_node("Navigation") and cell["stash"].is_empty()
	# Brought to life at once; then taken down, which puts its things away.
	var before := entities.get_child_count()
	city._activate(k)
	out["things"] = entities.get_child_count() - before
	out["woke"] = cell["live"] and root.has_node("Navigation") and not cell.has("waking") and int(out["things"]) > 0
	city._unload(k)
	out["put_away"] = cell["root"] == null and not cell["live"] and cell["stash"].size() == int(out["things"]) and city.far[k].visible
	return out


## Benches, bins and the rest in every built block: is each one the map asks for drawn (in
## batches), solid, on the ground, clear of its neighbours and of where people walk?
func _pavement_things() -> Dictionary:
	var Batch := load("res://core/batch.gd")
	var MapBuilder := load("res://core/map_builder.gd")
	var kinds: Dictionary = Mods.data("street")
	var out := {"cells": 0, "expected": 0, "drawn": 0, "draws": 0, "plain": 0, "boxes": 0, "boxes_expected": 0, "kinds": {},
		"off_ground": 0.0, "closest": INF, "in_the_way": 0, "triangles": 0, "turned_ok": false}
	for k: Vector2i in city.cells:
		if not city.is_loaded(k):
			continue
		var things: Array = city.street_things(k)
		var o: Vector3 = city.origin(k)
		var hand_placed: int = (city.cells[k]["block"].get("street_things", []) as Array).size()
		for i in things.size():
			var xf: Transform3D = things[i]["xform"]
			var def: Dictionary = kinds[things[i]["id"]]
			out["kinds"][things[i]["id"]] = int(out["kinds"].get(things[i]["id"], 0)) + 1
			if not city.broken_things.has("%d,%d,%d" % [k.x, k.y, i]):      # (a wooden fence broken in this run is gone)
				out["expected"] += 1
				out["boxes_expected"] += (def.get("solid", []) as Array).size()
			if not def.get("afloat", false):     # (a jetty stands at the water's height, not the ground's)
				out["off_ground"] = maxf(out["off_ground"], absf(o.y + xf.origin.y - city.height(o.x + xf.origin.x, o.z + xf.origin.z)))
			for j in range(i + 1, things.size()):
				if not (things[i].has("placed") and things[j].has("placed")):      # (a run's pieces adjoin, and a pole stands by a fence: the map audit looks at those)
					out["closest"] = minf(out["closest"], xf.origin.distance_to(things[j]["xform"].origin))
			if i < hand_placed or things[i].has("placed"):
				continue                     # only the pavement mix has to keep off the walking line
			for s in def.get("solid", []):
				var size: Array = s.get("size", [0.4, 1.0, 0.4])
				var pos: Array = s.get("pos", [0, 0, 0])
				for corner in [Vector3(-0.5, 0, -0.5), Vector3(0.5, 0, -0.5), Vector3(0.5, 0, 0.5), Vector3(-0.5, 0, 0.5)]:
					var c: Vector3 = xf * Vector3(float(pos[0]) + corner.x * float(size[0]), 0, float(pos[2]) + corner.z * float(size[2]))
					var ring: float = maxf(absf(c.x), absf(c.z))
					if ring > 40.45 and ring < 41.55:      # people walk the line at 41 m
						out["in_the_way"] += 1
		var body: Node = city.cells[k]["root"].get_node_or_null("Street")
		if body == null:
			continue
		out["cells"] += 1
		for piece in (city.cells[k]["root"].get_meta("street_pieces", {}) as Dictionary).values():      # a breakable thing has a body of its own
			for c in piece[2].get_children():
				if c is CollisionShape3D:
					out["boxes"] += 1
		for c in body.get_children():
			if c is CollisionShape3D:
				out["boxes"] += 1
			elif c is MultiMeshInstance3D:
				if not c.multimesh.mesh is ArrayMesh:
					out["plain"] += 1
					continue
				out["drawn"] += c.multimesh.instance_count
				out["draws"] += 1
				out["triangles"] = maxi(out["triangles"], Batch.triangles(c.multimesh.mesh))
	# A block given a quarter turn takes its hand-placed things round with it.
	var turned: Dictionary = MapBuilder.turned({"street_things": [["base:bin", 1, 2, 0], ["base:sign", -3, 0, 90]]}, 1)
	out["turned_ok"] = turned["street_things"] == [["base:bin", -2, 1, -90.0], ["base:sign", 0, -3, 0.0]]
	var runs: Dictionary = MapBuilder.turned({"roadside": [{"id": "base:fence", "sides": ["west", "south"]}]}, 1)
	out["turned_ok"] = out["turned_ok"] and runs["roadside"][0]["sides"] == ["north", "west"]
	return out


## Trees and lamp posts in every built block: are they models drawn in batches, with one
## solid trunk or post each (and one light per lamp), and as many trees as the block's file asks for?
func _street_things() -> Dictionary:
	var Batch := load("res://core/batch.gd")
	var out := {"trees": 0, "tree_draws": 0, "plain_trees": 0, "trunks": 0, "tree_spots": 0, "scatters": 0, "kinds": 0,
		"lamps": 0, "lamp_draws": 0, "plain_lamps": 0, "lights": 0, "posts": 0, "lenses": 0, "triangles": 0}
	var kinds: Dictionary = {}
	for k: Vector2i in city.cells:
		if not city.is_loaded(k):
			continue
		for s in city.cells[k]["block"].get("scatter", []):
			out["tree_spots"] += city.scatter_spots(k, s).size()
			out["scatters"] += 1
		for body in city.cells[k]["root"].get_children():
			var trees: bool = str(body.name).contains("Trees")
			if not trees and str(body.name) != "Lamps":
				continue
			for c in body.get_children():
				if c is CollisionShape3D:
					out["trunks" if trees else "posts"] += 1
				elif c is OmniLight3D:
					out["lights"] += 1
				elif c is MultiMeshInstance3D:
					var mesh: Mesh = c.multimesh.mesh
					if not mesh is ArrayMesh:
						out["plain_trees" if trees else "plain_lamps"] += c.multimesh.instance_count
						continue
					out["trees" if trees else "lamps"] += c.multimesh.instance_count
					out["tree_draws" if trees else "lamp_draws"] += 1
					out["triangles"] = maxi(out["triangles"], Batch.triangles(mesh))
					if trees:
						kinds[mesh] = true
					elif mesh.get_surface_count() > 1 and mesh.surface_get_material(1) == city._lamp_mat:
						out["lenses"] += 1
				elif c is MeshInstance3D and not trees:
					out["plain_lamps"] += 1
	out["kinds"] = kinds.size()
	return out


func _building_detail() -> Dictionary:
	var Detail := load("res://core/building_detail.gd")
	var out := {"detailed": 0, "missing": 0, "plain_with_detail": 0, "ridges": 0, "ridges_wrong": 0, "doors": 0, "doors_inward": 0,
		"blocks": 0, "meshes": 0, "materials": {}, "own_meshes": 0, "bodies": 0, "hollow": 0, "triangles": 0,
		"facades": {}, "bare": 0, "asked": 0, "asked_wrong": 0, "table": 0}
	var mat: ShaderMaterial = Detail._the_material()
	out["table"] = (mat.get_shader_parameter("fa") as PackedVector4Array).size()
	var space := world.get_world_3d().direct_space_state
	for k: Vector2i in city.cells:
		var o: Vector3 = city.origin(k)
		for b in city._on_land(k).get("buildings", []):
			var size := Vector3(b["size"][0], b["size"][1], b["size"][2])
			# A building that names its facade gets that one (anywhere on the map, built or not).
			if b.has("facade"):
				out["asked"] += 1
				if Detail.facade_id(Detail.facade_place(b, size, city._on_land(k).get("facades", []))) != str(b["facade"]):
					out["asked_wrong"] += 1
			if not Detail.wanted(b, size):
				continue
			# The door goes on the wall nearest the edge of the block; no other wall may be nearer.
			if not b.get("enterable", false):
				var wall: String = Detail.street_wall(b, size)
				var gap := {"south": 50.0 - (b["pos"][2] + size.z * 0.5), "north": 50.0 + (b["pos"][2] - size.z * 0.5), "east": 50.0 - (b["pos"][0] + size.x * 0.5), "west": 50.0 + (b["pos"][0] - size.x * 0.5)}
				out["doors"] += 1
				if b.has("door"):                  # the block says which wall (a wing whose door faces its own forecourt): that is the one it gets
					if wall != str(b["door"]):
						out["doors_inward"] += 1
					continue
				for other in gap:
					if gap[other] < gap[wall] - 0.02:
						out["doors_inward"] += 1
		if not city.is_loaded(k):
			continue
		var root: Node3D = city.cells[k]["root"]
		# All of a block's buildings are drawn as one mesh with the one shared material.
		# (A piece of a block scene is a model of its own, not part of that mesh: the check on the police station covers those.)
		if city._on_land(k).get("buildings", []).any(func(b): return not b.get("piece", false)):
			out["blocks"] += 1
		for child in root.get_children():
			if child is MeshInstance3D and str(child.name).begins_with("Buildings"):
				out["meshes"] += 1
				out["materials"][child.material_override.get_rid() if child.material_override else RID()] = true
				out["triangles"] = maxi(out["triangles"], child.mesh.surface_get_array_index_len(0) / 3)
		for b in city._on_land(k).get("buildings", []):
			var size := Vector3(b["size"][0], b["size"][1], b["size"][2])
			var body: Node = root.get_node_or_null(str(b.get("id", "building")))
			if body == null or b.get("piece", false):
				continue
			# What it wears: the facade it asked for, or one that suits it; only plain things go bare.
			var worn: String = Detail.facade_id(int(body.get_meta("facade", 0)))
			if worn != "":
				out["facades"][worn] = int(out["facades"].get(worn, 0)) + 1
			elif Detail.wanted(b, size) and not b.has("facade"):
				out["bare"] += 1
			# Each building keeps a body of its own to walk into, with nothing of its own to draw.
			out["bodies"] += 1
			out["own_meshes"] += body.find_children("*", "MeshInstance3D", true, false).size()
			# (one nobody walks into gave its boxes to the block's one body, and counts them in "shapes": map_builder.gd _fold)
			if body.find_children("*", "CollisionShape3D", true, false).is_empty() and int(body.get_meta("shapes", 0)) == 0:
				out["hollow"] += 1
			var has: bool = body.get_meta("detail", false)
			if Detail.wanted(b, size):
				out["detailed" if has else "missing"] += 1
			elif has:
				out["plain_with_detail"] += 1
			if has and Detail.roof_height(b, size) >= 1.0:
				# Drop a line onto the middle of the roof: it should land on the ridge.
				var top := o + Vector3(b["pos"][0], b["pos"][1] + size.y, b["pos"][2])
				var q := PhysicsRayQueryParameters3D.create(top + Vector3.UP * 20.0, top)
				var hit: Dictionary = space.intersect_ray(q)
				out["ridges"] += 1
				if hit.is_empty() or absf(hit["position"].y - top.y - Detail.roof_height(b, size)) > 0.25:
					out["ridges_wrong"] += 1
	return out


## Furniture: every thing with a model of its own (a chair, a bed) has a model that stands on
## its own zero and is as big as its file says; a live one is solid as one box round its
## middle, with the model hung on that middle; and in every block of the map each modelled
## thing in a room is stood on the floor (its middle half its own height up), not in it or over it.
## A knocked street thing's loose twin (core/knock.gd) is made at run time and has no file to agree
## with: its model is the street one, planted as that is (a sign's post goes into the ground). It is
## held to the thing it was made from instead (the same model and weight), is not counted among the
## modelled things, and no room may name it.
func _furniture_checks() -> Dictionary:
	var out := {"models": 0, "names": [], "wrong": [], "rooms": 0, "things": 0, "kinds": {}, "live": 0, "twins": 0}
	var tall := {}      # prop id -> the height of its model, as the game measures it
	for id in Mods.defs:
		var def: Dictionary = Mods.defs[id]
		if str(def.get("kind", "")) != "prop" or not def.has("model"):
			continue
		var model: Node3D = Mods.model(str(def["mod_dir"]).path_join(str(def["model"])))
		if model == null:
			out["wrong"].append("%s has no model at %s" % [id, def["model"]])
			continue
		var box: AABB = Prop._bounds(model)
		model.free()
		tall[id] = box.size.y
		var of := str(def.get("knocked_from", ""))
		if of != "":
			out["twins"] += 1
			var from: Dictionary = Mods.data("street").get(of, {})
			var named := str(from.get("model", ""))
			var at_mod := of
			if named.contains(":"):
				at_mod = named
				named = named.get_slice(":", 1)
			var file: String = Mods.dir_of(at_mod.get_slice(":", 0)).path_join(named)
			if id != of + Knock.LOOSE or not Knock.kinds().has(of) or not def.get("hidden", false) or from.is_empty() \
					or str(def["mod_dir"]).path_join(str(def["model"])) != file \
					or not is_equal_approx(float(def.get("mass", -1.0)), float(Kinds.of("street/" + of).get("mass", -2.0))):
				out["wrong"].append("%s is not the street thing it was made from (%s)" % [id, of])
			continue
		out["models"] += 1
		out["names"].append(str(id).get_slice(":", 1))
		var says := Prop._v3(def.get("size"), Vector3.ZERO)
		if absf(box.position.y) > 0.01:
			out["wrong"].append("%s's model stands %.2f m off its zero" % [id, box.position.y])
		var out_by := (box.size - says).abs()
		if maxf(maxf(out_by.x, out_by.y), out_by.z) > 0.02:
			out["wrong"].append("%s is %s but its file says %s" % [id, box.size.snapped(Vector3.ONE * 0.01), says])
	out["names"].sort()
	for n in get_tree().get_nodes_in_group("grabbable"):
		if n.get_script() != Prop or not tall.has(n.def_id):
			continue
		out["live"] += 1
		for c in n.get_children():
			if c is CollisionShape3D and c.position.length() > 0.001:
				out["wrong"].append("a live %s is solid %.2f m off its middle" % [n.def_id, c.position.length()])
			elif c is Node3D and not (c is CollisionShape3D) and c.find_children("*", "MeshInstance3D", true, false).size() > 0:
				var off: Vector3 = c.position + Prop._bounds(c).get_center()
				if off.length() > 0.01:
					out["wrong"].append("a live %s is drawn %.2f m off its middle" % [n.def_id, off.length()])
	var blocks: Dictionary = Mods.data("blocks")
	for block_id in blocks:
		for b in blocks[block_id].get("buildings", []):
			if not b.get("enterable", false):
				continue
			var here := 0
			for e in b.get("interior", []):
				var id := str(e.get("id", ""))
				if not tall.has(id):
					continue
				here += 1
				out["kinds"][id] = true
				if Mods.defs[id].has("knocked_from"):
					out["wrong"].append("%s/%s names %s, which is only made when a car knocks one down" % [block_id, b.get("id", "?"), id])
				var y := float(e["pos"][1])
				var low: float = y - tall[id] * 0.5
				if low < -0.001 or (low > 0.03 and y < tall[id] * 0.5 + 0.1):
					out["wrong"].append("%s in %s/%s is %.2f m %s the floor" % [id, block_id, b.get("id", "?"), absf(low), "under" if low < 0.0 else "over"])
			if here > 0:
				out["rooms"] += 1
				out["things"] += here
	return out


## Inner walls: in every loaded block, a line across each inner wall is stopped by it and a
## line through each of its doorways is not; a turned block's walls and room lamps go round
## with it; and a room can ask for a lamp in each closed-off room.
func _inner_wall_checks() -> Dictionary:
	var out := {"buildings": 0, "walls": 0, "doors": 0, "wrong": [], "turned": false, "lamps": 0, "hung": 0.0}
	var space := get_world_3d().direct_space_state
	for k: Vector2i in city.cells:
		var root = city.cells[k]["root"]
		if root == null:
			continue
		for b in city._on_land(k).get("buildings", []):
			if not b.has("walls"):
				continue
			var body = root.get_node_or_null(str(b.get("id", "building")))
			if body == null:
				continue
			out["buildings"] += 1
			for w in b["walls"]:
				var from := Vector2(float(w["from"][0]), float(w["from"][1]))
				var run := Vector2(float(w["to"][0]), float(w["to"][1])) - from
				var along := run.normalized()
				var across := Vector2(-along.y, along.x)
				var doors: Array = w.get("doors", []).duplicate()
				doors.sort_custom(func(x, y): return float(x.get("at", 0)) < float(y.get("at", 0)))
				var cursor := 0.0
				var solid := -1.0      # the middle of a stretch of wall with no doorway in it
				for d in doors:
					var half := float(d.get("width", 1.1)) * 0.5
					var mid := float(d.get("at", 0.0))
					if solid < 0.0 and mid - half - cursor > 0.4:
						solid = (cursor + mid - half) * 0.5
					cursor = mid + half
					out["doors"] += 1
					if _wall_stops(space, body, from + along * mid, across):
						out["wrong"].append("a doorway of %s in %s %s is shut" % [b.get("id", "?"), city.cells[k]["block_id"], k])
				if solid < 0.0 and run.length() - cursor > 0.4:
					solid = (cursor + run.length()) * 0.5
				out["walls"] += 1
				if solid >= 0.0 and not _wall_stops(space, body, from + along * solid, across):
					out["wrong"].append("a wall of %s in %s %s stops nothing" % [b.get("id", "?"), city.cells[k]["block_id"], k])
	var round: Dictionary = city.MapBuilder.turned({"buildings": [{"pos": [0, 0, 0], "size": [10, 4, 6],
			"walls": [{"from": [1, -2], "to": [1, 2]}], "lights": {"rooms": [[3, 0, 2]]}}]}, 1)
	var rb: Dictionary = round["buildings"][0]
	var r_wall: Dictionary = rb["walls"][0]
	var r_lamp: Array = rb["lights"]["rooms"][0]
	out["turned"] = (Vector2(r_wall["from"][0], r_wall["from"][1]).is_equal_approx(Vector2(2, 1))
			and Vector2(r_wall["to"][0], r_wall["to"][1]).is_equal_approx(Vector2(-2, 1))
			and Vector3(r_lamp[0], r_lamp[1], r_lamp[2]).is_equal_approx(Vector3(0, 3, 2)))
	var holder := Node3D.new()
	city.MapBuilder._room_lights({"size": [12, 3, 12], "lights": {"rooms": [[1, 1], [2, 2, 2]]}}, holder, Vector3(12, 3, 12))
	var lamps: Array = holder.find_children("RoomLight*", "OmniLight3D", false, false)
	out["lamps"] = lamps.size()
	for l in lamps:
		if l.name == "RoomLight2":
			out["hung"] = l.position.y
	holder.free()
	return out


## Whether something built (not a loose thing) stands across a short line through "at" (in
## a building's own metres), a metre off its floor.
func _wall_stops(space: PhysicsDirectSpaceState3D, body: Node3D, at: Vector2, across: Vector2) -> bool:
	var a: Vector3 = body.to_global(Vector3(at.x - across.x * 0.6, 1.0, at.y - across.y * 0.6))
	var b: Vector3 = body.to_global(Vector3(at.x + across.x * 0.6, 1.0, at.y + across.y * 0.6))
	var q := PhysicsRayQueryParameters3D.create(a, b)
	var skip: Array[RID] = []
	for n in 6:
		q.exclude = skip
		var hit: Dictionary = space.intersect_ray(q)
		if hit.is_empty():
			return false
		if hit["collider"] is StaticBody3D:
			return true
		skip.append(hit["rid"])
	return false


## Measurements of the shape of the land, from the map alone (nothing needs building).
func _hills() -> Dictionary:
	var out := {"highest_road": 0.0, "steepest_block": 0.0, "steepest_metre": 0.0, "kerb_to_kerb": 0.0, "rooms": 0, "worst_floor": 0.0, "rolling": 0.0, "worst_seam": 0.0}
	for seg in city.road_segments():
		var a: Vector3 = city.corner_pos(seg[0])
		var b: Vector3 = city.corner_pos(seg[1])
		var across := (b - a).normalized().cross(Vector3.UP)
		out["steepest_block"] = maxf(out["steepest_block"], absf(a.y - b.y))
		var last: float = a.y
		for n in range(2, int(city.cell_size) + 1, 2):
			var p := a.lerp(b, n / city.cell_size)
			var h: float = city.height(p.x, p.z)
			out["steepest_metre"] = maxf(out["steepest_metre"], absf(h - last) * 0.5)
			out["highest_road"] = maxf(out["highest_road"], h)
			out["kerb_to_kerb"] = maxf(out["kerb_to_kerb"], absf(city.height(p.x + across.x * 6.0, p.z + across.z * 6.0) - h))
			last = h
	var half: float = city.cell_size * 0.5
	for k: Vector2i in city.cells:
		var cell: Dictionary = city.cells[k]
		var o: Vector3 = city.origin(k)
		if not cell["level"]:
			for b in city._on_land(k).get("buildings", []):
				if not b.get("enterable", false):
					continue
				out["rooms"] += 1
				for u in [-1.0, 0.0, 1.0]:
					for v in [-1.0, 0.0, 1.0]:
						var x: float = o.x + b["pos"][0] + u * (b["size"][0] * 0.5 + city.STEP)
						var z: float = o.z + b["pos"][2] + v * (b["size"][2] * 0.5 + city.STEP)
						out["worst_floor"] = maxf(out["worst_floor"], absf(city.height(x, z) - o.y - b["pos"][1]))
		for n in 11:
			var t: float = -half + n * city.cell_size / 10.0
			out["worst_seam"] = maxf(out["worst_seam"], absf(city._cell_height(k, half, t) - city._cell_height(k + Vector2i(1, 0), -half, t)))
			out["worst_seam"] = maxf(out["worst_seam"], absf(city._cell_height(k, t, half) - city._cell_height(k + Vector2i(0, 1), t, -half)))
		if cell["rough"] > 0.0:
			var amount: float = cell["rough"]
			for n in 16:
				var u := (n % 4 - 1.5) * 16.0
				var v := (n / 4 - 1.5) * 16.0
				cell["rough"] = 0.0
				var plain: float = city._cell_height(k, u, v)
				cell["rough"] = amount
				out["rolling"] = maxf(out["rolling"], absf(city._cell_height(k, u, v) - plain))
	return out


func _check(label: String, ok: bool) -> void:
	print("CHECK %s: %s" % ["ok" if ok else "FAIL", label])


# --- welding, undo, and on-screen messages ---

var welds: Node3D
var spawned_by: Dictionary = {}    # peer id -> things they spawned, oldest first
var toast_label: Label
var toast_panel: PanelContainer
var _toast_id := 0
var _radio_volume_db := -5.0      # --radio-volume=DB
var _car_volume_db := -3.0        # --car-volume=DB


## Join two objects so they move as one. Works on props and vehicles.
@rpc("any_peer", "call_local", "reliable")
func request_weld(a_name: String, b_name: String) -> void:
	if not multiplayer.is_server():
		return
	var a := entity_for(Net.sender(), a_name, "weld") as RigidBody3D
	var b := entity_for(Net.sender(), b_name, "weld") as RigidBody3D
	if a == null or b == null or a == b:
		return
	if not Net.hole("weld"):
		if not guest_may(Net.sender(), Vector3.ZERO, 0.0, "weld", 8):
			return
		for j in welds.get_children():            # (the same two again: a hundred clicks made a hundred joints)
			var ends: Array = j.get_meta("ends", [])
			if a in ends and b in ends and not j.is_queued_for_deletion():
				return
	var joint := Generic6DOFJoint3D.new()
	welds.add_child(joint)
	joint.global_position = a.global_position
	joint.node_a = a.get_path()
	joint.node_b = b.get_path()
	joint.set_meta("ends", [a, b])
	# Remember the weld by number, not by reference: it may already be gone (unwelded) by then.
	var joint_id := joint.get_instance_id()
	var cleanup := func():
		var j := instance_from_id(joint_id)
		if j:
			j.queue_free()
	a.tree_exiting.connect(cleanup)
	b.tree_exiting.connect(cleanup)
	a.sleeping = false
	b.sleeping = false
	Hooks.emit("props_welded", {"a": a, "b": b, "by": Net.sender()})


## Remove every weld touching this object.
@rpc("any_peer", "call_local", "reliable")
func request_unweld(entity_name: String) -> void:
	if not multiplayer.is_server():
		return
	var e := entity_for(Net.sender(), entity_name, "weld")
	if e == null:
		return
	for joint in welds.get_children():
		if e in joint.get_meta("ends", []):
			joint.queue_free()
			if e is RigidBody3D:
				e.sleeping = false
			Hooks.emit("props_unwelded", {"entity": e, "by": Net.sender()})


## Remove the last thing this player spawned.
@rpc("any_peer", "call_local", "reliable")
func request_undo() -> void:
	if not multiplayer.is_server():
		return
	var who := Net.sender()
	var mine: Array = spawned_by.get(who, [])
	while not mine.is_empty():
		var node = mine.back()
		if not is_instance_valid(node) or node.is_queued_for_deletion():
			mine.pop_back()
			continue
		if in_use_by_other(node, who) and not Net.hole("undo"):      # (it stays the next to go, once they let it go)
			tell.rpc_id(who, "Someone else is using the last thing you spawned.")
			return
		mine.pop_back()
		Hooks.emit("entity_removed", {"entity": node, "by": who, "undo": true})
		node.queue_free()
		return


## The host tells one player something, in one short line at the top of their screen. `line` may name keys
## as <action>, shown as that machine's own keys. Event player_told {text} on that machine (for checks).
@rpc("authority", "call_local", "reliable")
func tell(line: String) -> void:
	var text := Controls.say_keys(line)
	Hooks.emit("player_told", {"text": text})
	toast(text)


## Short message at the top of this player's screen.
func toast(text: String) -> void:
	if toast_label == null:
		return
	toast_label.text = text
	toast_panel.visible = text != ""
	_toast_id += 1
	var id := _toast_id
	await get_tree().create_timer(2.5).timeout
	if id == _toast_id:
		toast_label.text = ""
		toast_panel.hide()


# --- rules: the world's settings, changed by the host, seen by everyone ---

var sun: DirectionalLight3D
var moon: DirectionalLight3D
var night_look: Node                    # core/night_look.gd: the sky and the colour of the light
var fog_glow: Node                      # core/fog_glow.gd: lamps' glow in the weather's murk
var bolt_look: Node                     # core/bolt_look.gd: a lightning strike's look (bolt, flash, scorch)
const HAZE := Color(0.78, 0.76, 0.70)
const FAR_HAZE := 0.8            # how much the haze hides at its thickest on the ground (core/haze.gd thins it in the air); the rest is the far view showing through
const NIGHT_HAZE := Color(0.035, 0.04, 0.06)
const DAY_AMBIENT := Color(0.52, 0.56, 0.64)
const NIGHT_AMBIENT := Color(0.10, 0.13, 0.22)
var env: Environment
var rules_panel: PanelContainer
var options_panel: PanelContainer      # core/options.gd: Esc
var hours_keeper: Node                  # core/hours_keeper.gd: shops and the pub, open and shut (the people's day T5)
var economy                             # core/economy.gd, the host's: money in places, one mover (item 325; null on a guest)
var bank                                # core/bank.gd, the host's: Open City Bank, its vans and vault (item 325)
var homes: Node                         # core/home.gd: player homes, the map's homes stood, taken and kept (H3)
var world_save: Node                    # core/world_save.gd: the world file and the player's mark (player homes H1)
var home_bed: Node                      # core/home_bed.gd: the bed (player homes H6)
var seats: Node                         # core/seats.gd: who sits where (objects job 2)
var offers: Node                        # core/offers.gd: what the use key offers, one at a time (objects job 5)
var home_chest: Node                    # core/home_chest.gd: the chest (player homes H8)
var sluice: Node                        # core/sluice.gd: sluices, the mill's wheel stopped and started (item 107)
var home_berth: Node                    # core/home_berth.gd: the berth (player homes H7)
var home_hull: Node                     # core/home_hull.gd: a home on a hull (player homes H10)
var wardrobe: Node                      # core/wardrobe.gd: the look chosen at a wardrobe (player homes H5)
var bug_report: Node                    # core/bug_report.gd: the Report a bug box and the host's keeping of reports
var lag_recorder: Node              # core/lag_recorder.gd: hitches and slow seconds, written down (item 245)
var harm_recorder: Node             # core/harm_recorder.gd: in god mode, the hits turned away, counted off a shadow health (item 621)
var watchdog: Node                  # core/watchdog.gd: stalls and the last lines of log (item 190)
var help: HelpView                     # every control at once: F1 (core/help_view.gd)
var hints: Hints                       # core/hints.gd: one control at a time, when it first matters
var howto: HowTo                       # core/howto.gd: the essentials on one card, at a first spawn and from the menus
var _rule_controls: Dictionary = {}
var rules_help: Label                  # under the rules: what the one pointed at does
const RULES_HELP_IDLE := "Point at a rule, or move to it with the pad, to read what it does."


## What each built-in rule actually does. Mods can add their own rules and
## react to them the same way, through Rules.changed.
func _apply_rule(id: String, value) -> void:
	match id:
		"base:gravity":
			PhysicsServer3D.area_set_param(get_world_3d().space, PhysicsServer3D.AREA_PARAM_GRAVITY, float(value))
			# Anything that came to rest under the old gravity (a car hanging in the air at
			# none) is asleep, and a sleeping body does not notice: wake them all.
			if entities:
				for e in entities.get_children():
					if e is RigidBody3D:
						e.sleeping = false
		"base:time_of_day":
			apply_light(float(value))
		"base:view_distance":
			# Real blocks are built this far out; the haze is at its thickest just short of
			# there, so a block is never seen being built. Beyond is the far view.
			var far := maxf(float(value), 160.0)
			if city:
				city.set_view_distance(far)
			if haze:
				haze.set_view(far)      # its end and thickness then follow the eye's height (core/haze.gd)
		"base:retro_look", "base:retro_lines", "base:retro_wobble", "base:retro_colors", "base:retro_dither":
			Look.apply(self, bool(Rules.get_value("base:retro_look", false)), float(Rules.get_value("base:retro_lines", 240)),
					float(Rules.get_value("base:retro_wobble", 1.0)), float(Rules.get_value("base:retro_colors", 32)),
					float(Rules.get_value("base:retro_dither", 0.4)))
	var control = _rule_controls.get(id)
	if control is Slider:
		control.set_value_no_signal(float(value))
		control.get_meta("readout").text = _rule_text(value, Mods.rules.get(id, {}))
	elif control is CheckBox:
		control.set_pressed_no_signal(bool(value))


## The light's one place: the hour's curve and the weather's record. The curve is data
## (mods/base/rules/time_of_day.json, core/daylight.gd): dusk and dawn fade across a twilight, and
## the lamps follow the light, not a fixed hour. The weather (Iteration 287, Part 4; WS3) is the
## keeper's (core/weather_keeper.gd): the day's light times the record's `light` for everything that
## reads the light (ambient, the background, the haze's colour, oc_night, the lamps), the sun's
## strength times `sun`, the moon's by the cloud past clear's own. The lamps read the pure record
## (W5): on under `lamps_below` of the weathered light, or when the state says so. The sky's own
## look (night_look) is still given the hour's light: what it does with cloud and rain is the PC's.
## Clear multiplies everything by 1 and adds nothing (W6).
func apply_light(hour: float, lamps_too := true) -> void:
	# Weather updates also come through here with the world hour.
	if not in_game and title_hour >= 0.0:
		hour = title_hour
	var lamps_were := Daylight.lamps
	var curve := Daylight.curve(Mods.rules.get("base:time_of_day", {}))
	var w: Dictionary = weather_keeper.seen if weather_keeper else {}
	var rec: Dictionary = weather_keeper.record if weather_keeper else {}
	var hours_light := Daylight.light(hour, curve)
	var day := hours_light * float(w.get("light", 1.0))
	var high := Daylight.sun_height(hour, curve)
	var sun_share := float(w.get("sun", 1.0))
	var cloud := float(w.get("cloud", 0.0))
	var clear_cloud := float(Weather.files().get("clouds", 0.28)) if not w.is_empty() else 0.0
	var moon_share := 1.0 if cloud <= clear_cloud else clampf((1.0 - cloud) / maxf(1.0 - clear_cloud, 0.001), 0.0, 1.0)
	_sun_to(-(clampf(Daylight.sun_phase(hour, curve), 0.0, 1.0) * 180.0))
	sun.light_energy = high * sun_share
	sun.light_color = Daylight.sun_color(hour, curve)
	sun.visible = high * sun_share > 0.01
	env.ambient_light_color = NIGHT_AMBIENT.lerp(DAY_AMBIENT, day)
	env.background_energy_multiplier = 0.05 + 0.95 * day
	env.fog_light_color = NIGHT_HAZE.lerp(HAZE, day)
	moon.light_energy = float(curve["moonlight"]) * (1.0 - day) * moon_share
	moon.visible = day < 0.99 and moon_share > 0.0
	RenderingServer.global_shader_parameter_set("oc_night", 1.0 - day)
	var pure_light := hours_light * float(rec.get("light", 1.0))
	Daylight.lamps = Daylight.lamps_on(hour, curve) or pure_light < float(curve["lamps_below"]) or bool(rec.get("lamps", false))
	if night_look:
		night_look.apply(hours_light, hour)     # the look of it: core/night_look.gd
	if city and (lamps_too or Daylight.lamps != lamps_were):     # (the keeper's easing asks often: the lamps only when they change)
		city.set_lamps(Daylight.lamps)      # street lamps come on at dusk, by the light


## The sun's turn, smooth (item 296: shadows moved in steps, once a second, as the clock ticked: at an
## hour a minute the sun jumped a quarter of a degree, and a low sun's long shadows jumped a metre and
## more). apply_light gives the angle the clock says; each drawn frame the sun goes on at the pace the
## last two ticks set (for at most SUN_CARRY seconds after the last), eased with SUN_EASE, so a tick finds
## it already there. A jump of over SUN_JUMP degrees (the hour set by hand, a bed) is taken at once.
## Every machine does it for its own sun: a look, not a world setting. Checked by --looklessons (L1).
const SUN_CARRY := 1.5
const SUN_EASE := 8.0
const SUN_JUMP := 3.0
static var sun_break := false           # tools/look_lessons.gd's break: the sun as the clock gives it, in steps
var _sun_aim := INF                      # degrees: the clock's angle, as last given
var _sun_rate := 0.0                     # degrees a second between the last two ticks that moved it
var _sun_since := 0.0                    # seconds since the last tick that moved it

func _sun_to(x: float) -> void:
	if sun == null:
		return
	if sun_break or not is_finite(_sun_aim) or absf(x - _sun_aim) > SUN_JUMP or absf(x - sun.rotation_degrees.x) > SUN_JUMP:
		_sun_rate = 0.0
		_sun_aim = x
		_sun_since = 0.0
		sun.rotation_degrees = Vector3(x, -35, 0)
		return
	if x == _sun_aim:
		return
	_sun_rate = (x - _sun_aim) / maxf(_sun_since, 0.05) if _sun_since <= SUN_CARRY else 0.0
	_sun_aim = x
	_sun_since = 0.0


func _sun_frame(delta: float) -> void:
	if sun == null or sun_break or not is_finite(_sun_aim):
		return
	_sun_since += delta
	var carry := _sun_rate * _sun_since if _sun_since <= SUN_CARRY else 0.0
	var x := lerpf(sun.rotation_degrees.x, _sun_aim + carry, 1.0 - exp(-SUN_EASE * delta))
	if x != sun.rotation_degrees.x:
		sun.rotation_degrees = Vector3(x, -35, 0)


## A rule's value as its slider shows it. A rule's file may name a unit to show it in, the game keeping
## its own inside (item 601: metres shown in feet): "shown_in" ("ft"), "shown_per" (3.28084 of them a unit),
## "shown_round" (to the nearest that many).
func _rule_text(value, def: Dictionary = {}) -> String:
	if def.has("shown_in"):
		var per := float(def.get("shown_per", 1.0))
		var near := maxf(float(def.get("shown_round", 1.0)), 0.0001)
		return "%d %s" % [roundi(float(value) * per / near) * near, str(def["shown_in"])]
	return ("%.2f" % float(value)).trim_suffix("0").trim_suffix("0").trim_suffix(".")


func title_only_mode() -> bool:
	return bool(Modes.available.get(Modes.current_id, {}).get("title_only", false))


func game_modes() -> Array:
	var ids := Modes.available.keys().filter(func(id): return not Modes.available[id].get("title_only", false))
	ids.sort()
	return ids


func _build_rules_panel() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)
	rules_panel = PanelContainer.new()
	rules_panel.add_theme_stylebox_override("panel", Ui.menu_box())
	rules_panel.set_anchors_preset(Control.PRESET_CENTER_RIGHT)
	rules_panel.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	rules_panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	rules_panel.position.x -= 20
	rules_panel.hide()
	layer.add_child(rules_panel)
	var list := VBoxContainer.new()
	rules_panel.add_child(list)
	var heading := Label.new()
	heading.text = "RULES"
	list.add_child(heading)
	var note := Label.new()
	note.text = "Only the host can change these."
	note.add_theme_font_size_override("font_size", 12)
	list.add_child(note)
	mode_picker = OptionButton.new()
	mode_picker.focus_mode = Control.FOCUS_ALL         # (a pad reaches the rules from the options menu: every control takes the focus, pool P49)
	var mode_ids := game_modes()
	for mode_id in mode_ids:
		mode_picker.add_item("Mode: " + Modes.display_name(mode_id))
		mode_picker.set_item_metadata(mode_picker.item_count - 1, mode_id)
		mode_picker.set_item_tooltip(mode_picker.item_count - 1, str(Modes.available[mode_id].get("description", "")))
	mode_picker.item_selected.connect(func(i): Modes.start(mode_picker.get_item_metadata(i)))
	list.add_child(mode_picker)

	# The rules scroll (there are over fifty: they ran off the top and bottom of the screen),
	# and the one pointed at, or holding the pad's focus, says what it does underneath.
	var scroll := ScrollContainer.new()
	scroll.name = "RulesScroll"
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	list.add_child(scroll)
	var outer := list
	list = VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)
	rules_help = Label.new()
	rules_help.name = "RulesHelp"
	rules_help.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	rules_help.custom_minimum_size = Vector2(380, 48)   # its height is set on opening, for the longest help text (_fix_rules_help)
	rules_help.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	rules_help.add_theme_font_size_override("font_size", 12)
	rules_help.text = RULES_HELP_IDLE
	var ids: Array = Mods.rules.keys()
	ids.sort()
	for id in ids:
		var def: Dictionary = Mods.rules[id]
		var row := HBoxContainer.new()
		list.add_child(row)
		var say_help := func(): rules_help.text = _rule_help_text(id)
		row.mouse_entered.connect(say_help)
		var label := Label.new()
		label.text = str(def.get("name", id))
		label.tooltip_text = str(def.get("help", ""))
		label.mouse_filter = Control.MOUSE_FILTER_STOP
		label.custom_minimum_size.x = 130
		row.add_child(label)
		if str(def.get("type", "float")) == "bool":
			var box := CheckBox.new()
			box.focus_mode = Control.FOCUS_ALL
			box.focus_entered.connect(say_help)
			box.mouse_entered.connect(say_help)
			box.button_pressed = bool(Rules.get_value(id))
			box.toggled.connect(func(on): Rules.set_value(id, on))
			row.add_child(box)
			_rule_controls[id] = box
		else:
			var slider := HSlider.new()
			slider.min_value = float(def.get("min", 0.0))
			slider.max_value = float(def.get("max", 100.0))
			slider.step = float(def.get("step", 0.1))
			slider.value = float(Rules.get_value(id, 0.0))
			slider.custom_minimum_size.x = 180
			slider.focus_mode = Control.FOCUS_ALL
			slider.focus_entered.connect(say_help)
			slider.mouse_entered.connect(say_help)
			var readout := Label.new()
			readout.custom_minimum_size.x = 50
			readout.text = _rule_text(Rules.get_value(id, 0.0), def)
			slider.set_meta("readout", readout)
			slider.value_changed.connect(func(v):
				Rules.set_value(id, v)
				readout.text = _rule_text(v, def))
			row.add_child(slider)
			row.add_child(readout)
			_rule_controls[id] = slider
		label.mouse_entered.connect(say_help)
	outer.add_child(HSeparator.new())
	outer.add_child(rules_help)
	var back := Button.new()
	back.name = "RulesBack"
	back.text = "Back to the game (R, or Esc)"
	back.focus_mode = Control.FOCUS_ALL
	back.size_flags_horizontal = Control.SIZE_SHRINK_END
	back.pressed.connect(func():
		rules_panel.hide()
		_set_ui_open(false))
	outer.add_child(back)
	# As tall as the rules, up to what the screen leaves (worked out each time it opens: the window may have changed).
	rules_panel.visibility_changed.connect(func():
		if rules_panel.visible:
			_fix_rules_help(list.get_combined_minimum_size().x + 16.0)   # first: its height is part of what the list leaves room for
			var others: float = outer.get_combined_minimum_size().y - scroll.get_combined_minimum_size().y
			var room: float = get_viewport().get_visible_rect().size.y - 80.0 - others
			scroll.custom_minimum_size = Vector2(list.get_combined_minimum_size().x + 16.0, clampf(list.get_combined_minimum_size().y, 80.0, maxf(80.0, room)))
			rules_panel.reset_size()
			rules_panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT, Control.PRESET_MODE_KEEP_SIZE, 20)
			rules_help.text = RULES_HELP_IDLE)


func _rule_help_text(id: String) -> String:
	var def: Dictionary = Mods.rules.get(id, {})
	var title := str(def.get("name", id))
	return "%s: %s" % [title, str(def.get("help", ""))] if str(def.get("help", "")) != "" else title


## The help box under the rules never changes size as the pointer moves over them (item 312,
## walaby, 2026-12-08: "changes the whole shape of the box as you scroll over options and its
## jarring on the eyes"): as tall as the longest help text at the box's width, up to
## RULES_HELP_MOST_LINES lines, and a longer one ends in "..." instead of growing it.
const RULES_HELP_MOST_LINES := 8

func _fix_rules_help(width: float) -> void:
	rules_help.max_lines_visible = -1
	rules_help.custom_minimum_size = Vector2(380, 0)
	rules_help.size = Vector2(maxf(380.0, width), 0)
	var lines := 1
	var texts: Array = [RULES_HELP_IDLE]
	for id in Mods.rules:
		texts.append(_rule_help_text(id))
	for t in texts:
		rules_help.text = t
		lines = maxi(lines, rules_help.get_line_count())
	lines = mini(lines, RULES_HELP_MOST_LINES)
	rules_help.max_lines_visible = lines
	var tallest := 0.0
	for t in texts:
		rules_help.text = t
		tallest = maxf(tallest, rules_help.get_minimum_size().y)
	rules_help.custom_minimum_size = Vector2(380, ceilf(tallest))


func _unhandled_input(event: InputEvent) -> void:
	if not in_game:
		return
	if InputMap.has_action("help") and event.is_action_pressed("help"):
		help.visible = not help.visible
		return
	var any_open := spawn_menu.visible or rules_panel.visible or map_view.is_open() or options_panel.visible
	if help.visible and not any_open and event.is_action_pressed("pause"):
		help.hide()                # Esc or Start puts the list away before it does anything else (B stays crouch: the game goes on under the list)
		get_viewport().set_input_as_handled()
		return
	if spawn_menu.visible and not event.is_echo():
		for n in range(1, SPAWN_PAGE + 1):
			if InputMap.has_action("menu_%d" % n) and event.is_action_pressed("menu_%d" % n):
				spawn_choose(n)
				get_viewport().set_input_as_handled()
				return
		if InputMap.has_action("menu_back") and event.is_action_pressed("menu_back"):
			spawn_back()
			get_viewport().set_input_as_handled()
			return
		# A pad works the open menu by its focus (pool P92): d-pad up on the first button is moving
		# up, not the menu button (it shut the menu under the pad). (B going back a screen: _input.)
		if event is InputEventJoypadButton and event.is_action_pressed("menu"):
			get_viewport().set_input_as_handled()
			return
	if not trainer.classic and (event.is_action_pressed("menu") or event.is_action_pressed("rules")):
		map_view.close()                  # the one menu (core/trainer.gd): R opens it on the rules
		options_panel.hide()
		help.hide()
		trainer.toggle("" if event.is_action_pressed("menu") else "rules")
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("menu"):
		if not spawn_menu.visible:
			spawn_screen("")              # it opens on the kinds
		map_view.close()
		options_panel.hide()
		spawn_menu.visible = not spawn_menu.visible
		_set_ui_open(spawn_menu.visible or rules_panel.visible)
		_focus_first(spawn_menu)
	elif event.is_action_pressed("rules"):
		map_view.close()
		options_panel.hide()
		rules_panel.visible = not rules_panel.visible
		_set_ui_open(spawn_menu.visible or rules_panel.visible)
	elif event.is_action_pressed("map"):
		if not map_view.allowed():
			toast("The map is switched off in this game")
			return
		spawn_menu.hide()
		rules_panel.hide()
		options_panel.hide()
		trainer.close()
		map_view.toggle()
		_set_ui_open(map_view.is_open())
	# Esc or Start closes whatever is open; with nothing open it brings up the options (and
	# frees the mouse). A pad's B only closes: it is crouch in the game (ui_cancel has it).
	elif event.is_action_pressed("pause") or (event.is_action_pressed("ui_cancel") and (any_open or not event is InputEventJoypadButton)):
		spawn_menu.hide()
		rules_panel.hide()
		map_view.close()
		options_panel.set_title(false)
		options_panel.visible = not any_open and not Net.ui_open
		_set_ui_open(options_panel.visible)
		_focus_first(options_panel)
	elif (event is InputEventMouseButton or event is InputEventJoypadButton) and event.pressed and Net.ui_open and not any_open:
		_set_ui_open(false)


# --- game mode display ---

var mode_label: Label
var mode_picker: OptionButton


# --- the overlay's parts (built in _build_ui; how they look is core/ui.gd) ---

var frame: MarginContainer             # everything on the overlay sits in this; place a thing with Ui.place
var status_panel: PanelContainer       # top left
var status_box: VBoxContainer          # ...and its lines
var bottom: VBoxContainer              # the stack along the bottom; its last child is the row of vitals and weapons
var vehicle_band: HBoxContainer      # in the stack, just above that row: the flying instruments and the driving HUD
var vitals_panel: PanelContainer       # bottom left
var vitals: HBoxContainer              # ...health, then whatever vital() adds
var weapons_panel: PanelContainer      # bottom right: core/combat.gd fills it
var _status_lines: Dictionary = {}     # id -> Label


## The game's version as it is shown ("v0.104"): project.godot's application/config/version.
static func version_text() -> String:
	var v := str(ProjectSettings.get_setting("application/config/version", ""))
	return "v%s" % v if v != "" else "unversioned"


## For script mods: a line of the status panel (top left), under the version and the mode.
## Lines stay in the order they were first set; "" takes the line away.
##     main.status_line("wanted", "WANTED 2 / 7", Color(1, 0.45, 0.38))
func status_line(id: String, text: String, colour: Color = Ui.TEXT, size: int = Ui.SIZE) -> Label:
	if status_box == null:
		return null
	var line: Label = _status_lines.get(id)
	if line == null:
		line = Ui.label("", size, colour)
		_status_lines[id] = line
		status_box.add_child(line)
	line.text = text
	line.visible = text != ""
	line.add_theme_color_override("font_color", colour)
	line.add_theme_font_size_override("font_size", size)
	return line


## For script mods: a level shown as a bar beside the health (stamina and breath are made
## this way). Returns the bar: set its value (0 to 1) and colour, and show or hide its
## parent, which holds the bar and its name.
##     var bar = main.vital("FUEL", 80, 8, Color.ORANGE);  bar.value = 0.4;  bar.get_parent().show()
func vital(title: String, wide: float, tall: float, colour: Color) -> Ui.Bar:
	var group := HBoxContainer.new()
	group.add_theme_constant_override("separation", 6)
	group.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var words := Ui.label(title, Ui.SMALL, Ui.DIM)
	words.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	group.add_child(words)
	var bar: Ui.Bar = Ui.Bar.new().setup(wide, tall, colour)
	group.add_child(bar)
	vitals.add_child(group)
	vitals_panel.show()
	return bar


func _refresh_mode() -> void:
	# The menu and its checks use the registry of modes available in play.
	# Keep title choices for the next scene, and the active mode for late joins.
	if not title_only_mode() and Modes.current_id != "":
		for id in Modes.available.keys():
			if Modes.available[id].get("title_only", false):
				_title_modes[id] = Modes.available[id]
				Modes.available.erase(id)
	if mode_picker and title_only_mode():
		mode_picker.hide()
		mode_picker.disabled = true
	if mode_label:
		mode_label.text = Modes.display_name()
		status_line("mode_hud", str(Modes.state.get("hud", "")), Ui.TEXT, Ui.SMALL)
	if mode_picker:
		for i in mode_picker.item_count:
			if mode_picker.get_item_metadata(i) == Modes.current_id:
				mode_picker.select(i)


# --- warning when this copy's mods differ from the host's ---

## What the mods' loader refused (P48), in one line on the screen; each refusal's own line is in
## the log ("Mods: refused ...").
func _show_refused() -> void:
	if Mods.refused.is_empty():
		return
	var first: Dictionary = Mods.refused[0]
	var more := "" if Mods.refused.size() == 1 else " (and %d more: see the log)" % (Mods.refused.size() - 1)
	status_line("mods_refused", "A mod was refused: %s (mod %s): %s%s" % [first["what"], first["mod"], first["why"], more], Ui.WARN, Ui.SMALL)


func _on_mod_check(report: Dictionary) -> void:
	if report["ok"]:
		return
	var lines: Array = ["Your mods do not match the host's. Some things may be missing or wrong."]
	if not report["missing"].is_empty():
		lines.append("You are missing: " + ", ".join(report["missing"]))
	if not report["different"].is_empty():
		lines.append("Different version: " + ", ".join(report["different"]))
	if not report["extra"].is_empty():
		lines.append("Only you have: " + ", ".join(report["extra"]))
	status_line("mods", "\n".join(lines), Ui.WARN, Ui.SMALL)


## For script mods: a point lifted onto the ground. Its y means "this far above the ground here".
func ground(v: Vector3) -> Vector3:
	return city.ground(v)


# --- finding a way around buildings ---

## For script mods: corner points of a route from one place to another that
## avoids buildings. Empty if there is no way through.
func find_path(from: Vector3, to: Vector3) -> PackedVector3Array:
	return NavigationServer3D.map_get_path(get_world_3d().navigation_map, from, to, true)


## For script mods and tests: the nearest thing of a given kind (for example
## "base:crate") within a distance of a point. Null if there is none.
func find_entity(id: String, near: Vector3, within: float = 5.0) -> Node3D:
	var best: Node3D = null
	var best_d := within
	for e in entities.get_children():
		if not e is Node3D or e.is_queued_for_deletion() or e.get("def_id") != id:
			continue
		var d: float = e.position.distance_to(near)
		if d <= best_d:
			best_d = d
			best = e
	return best


# --- streaming test helpers ---

var stream_test: Dictionary = {}
var combat_test: Dictionary = {}
var aircraft_test: Dictionary = {}
var _crouches_seen: Array = []  # each crouch this machine saw begin: [player, how tall its body was to hit 0.3 s on, the pose its legs were in, how high its chest rode]
var _falls_seen: Array = []     # host: each fall it charged for: [player, the speed it saw, the health it took]
var _swims_seen: Array = []    # each swim this machine saw begin: [player, how far its body lay forward half a second on (radians, negative), its count of swims]
var _stances_seen: Array = []  # every change of stance this machine saw: [player, stance, the pose their body took]
var _hits_seen: Array = []     # every hit this machine was shown since the test began to listen (see _struck in core/combat.gd)


func _things_in(cell: Vector2i) -> int:
	var n := 0
	for e in entities.get_children():
		if e is Node3D and not e.is_queued_for_deletion() and city.cell_of(e.position) == cell:
			n += 1
	return n
