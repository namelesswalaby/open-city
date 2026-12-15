# Street motion, item 529

**What still needs eyes on it.** The joint checks below do not judge visible clipping, arm proportions, the screen in sunlight or how natural a movement looks at gameplay speed. No draw cost was measured. No cigarette animation. The small handset is a visual part of an existing wait, with no inventory or phone gameplay. Each machine samples the same rig and uses the shared clock when available. The exact frame of a gesture was not compared over the network.

## In the game

1. In third person, stand empty-handed for about 15 seconds. Watch the head turn to the side and return. Walk, change speed, then stop. Does the upper body move without the feet skating or the camera pulling?
2. Talk to a passer-by. A willing speaker should look back and give a short hand gesture, and your character should nod. Walk away. A pair should still be free to separate and catch up.
3. Watch a seated or leaning pedestrian in clear weather, close up. A long enough wait can include a glance down at a small phone. It lasts a few seconds and has a different interval per person, about 20 to 29 seconds. Short waits can miss it. Interrupt with a conversation or watch them get up. Look for a phone left hanging in the air, a hand stuck high, or an elbow through a knee.
4. Check the same corner at a distance. Extra motion fades from 25.6 to 32 m. The original walk continues. The ordinary walk and gestures do not move players, add NPCs or send new network messages. A direct reply animates for the player who receives the existing answer.

## What was measured

Private clone at `251bac67` with the four motion files. The paired test used two local processes. Both saw two players and 61 NPCs. The fixture checks real figures were built, then drives a controlled copy of the same rig on each machine. The game normally skips drawing on headless machines. No scripted change to speed or movement went into the game.

| Measurement | Host | Guest |
|---|---:|---:|
| Maximum idle head yaw, radians | 0.510 | 0.510 |
| Distinct roll samples from 20 picks, nearest 0.001 radian | 17 | 17 |
| Walk sample maximum torso yaw, radians | 0.147 | 0.147 |
| Nod, maximum pitch in radians | 0.152 | 0.152 |
| Eye to handset at the sampled pose | 0.37 m | 0.37 m |
| Motion pass alone at 4 m, microseconds per person | 19.11 | 21.29 |
| Motion pass alone at 48 m, microseconds per person | 3.47 | 4.00 |

The timing loop reuses a single figure 3,000 times per distance. It measures clearing and applying the extra turns, including the distance check. It excludes rendering, the regular walk, the rest of the game and the one-off phone creation. A previous solo trial before the direct reply gesture took 6.72 and 1.10 microseconds. Different loads and builds prevent attributing the difference to any one change.

The first diagnostic script needed an explicit Array type for the player list. It was stopped on a parse error and corrected. The game load itself passed. Final load gave `LOAD fixed=311 roaming=77` with no errors and exit 0. Skipping just the idle pass by switch produced `MOTION FAIL look around while idle`, `MOTION: FAIL (1)`, exit 1. The paired motion run took 29.22 s and printed `MOTION: PASS` on each side. The existing paired talk test took 44.91 s and printed `TALK: PASS` including the guest receiving the same line. The check does not certify two physical machines or exact synchronized limb angles.

## Repeat in a diagnostic clone

Save the blocks below under `staging/chatgpt/street_trials/` as `Motion.tscn` and `Motion.gd`. Run a separate host load first. Start the guest after the host for each pair. Use 90 seconds for the deliberate failure, 145 for the pair and 220 for the existing talk check.

```
godot --headless --path . -- --host --dump=8
godot --headless --path . res://staging/chatgpt/street_trials/Motion.tscn -- --port=26873 --host --motion-break --seed=17
godot --headless --path . res://staging/chatgpt/street_trials/Motion.tscn -- --port=26873 --host --paired --seed=17
godot --headless --path . res://staging/chatgpt/street_trials/Motion.tscn -- --port=26873 --join=127.0.0.1 --paired
godot --headless --path . -- --port=26873 --host --talk --seed=17
godot --headless --path . -- --port=26873 --join=127.0.0.1 --talk
```

```ini
[gd_scene load_steps=3 format=3]
[ext_resource type="PackedScene" path="res://core/main.tscn" id="1"]
[ext_resource type="Script" path="res://staging/chatgpt/street_trials/Motion.gd" id="2"]
[node name="Main" instance=ExtResource("1")]
[node name="Street" type="Node" parent="."]
script = ExtResource("2")
```

```gdscript
extends Node
const Figure := preload("res://core/figure.gd")
var failed := 0

func _ready() -> void:
	call_deferred("_trial")

func _ok(yes: bool, label: String) -> void:
	if not yes:
		print("MOTION FAIL ",label)
		failed+=1

func _trial() -> void:
	var main := get_parent()
	while not main.in_game or main.local_player()==null:
		await get_tree().physics_frame
	var guest := not multiplayer.is_server()
	var need_guest := "--paired" in OS.get_cmdline_user_args()
	var limit:=Time.get_ticks_msec()+42000
	while (get_tree().get_nodes_in_group("npcs").is_empty() or (need_guest and main.players.get_child_count()<2)) and Time.get_ticks_msec()<limit:
		await get_tree().create_timer(0.25).timeout
	var players:Array=main.players.get_children()
	var npcs:=get_tree().get_nodes_in_group("npcs")
	print("STREET role=", "guest" if guest else "host"," players=",players.size()," npcs=",npcs.size())
	_ok(not npcs.is_empty() and players.size()>=(2 if need_guest else 1),"missing bodies")
	for n in players+npcs.slice(0,3):
		_ok(n.figure!=null and n.figure.motion!=null,"person builds the animation")
	var holder:=Node3D.new()
	add_child(holder)
	var f:=Figure.new()
	_ok(f.build("base:person",{},{"pick":425}),"rig")
	holder.add_child(f)
	f.feet_off=true
	var camera:=Camera3D.new()
	add_child(camera)
	camera.position=Vector3(0,1.6,4)
	camera.make_current()
	var mot=f.motion
	if mot==null:
		print("MOTION: FAIL (no motion)")
		get_tree().quit(1)
		return
	var start:=holder.transform
	var from_:Transform3D=f.parts.shin_l.global_transform
	var largest:=0.0
	var roll:=0.0
	var nod:=0.0
	var wave:=0.0
	var swing:=0.0
	var variants:={}
	var broken:bool="--motion-break" in OS.get_cmdline_user_args()
	for i in 720:
		mot.clear(false)
		if not broken:
			mot.sample(f,1.0/30.0,i/30.0,1.0)
		largest=maxf(largest,absf(f.parts.head.rotation.y))
		roll=maxf(roll,absf(f.parts.torso.rotation.z))
	_ok(largest>0.45 and largest<0.61 and roll>0.01,"look around while idle")
	_ok(f.parts.shin_l.global_transform.is_equal_approx(from_) and holder.transform==start,"idle moved feet or root")
	mot.clear(false)
	for i in 20:
		var person=mot.get_script().new(f.parts,f.def.motion,Figure.number_for(i,"motion"))
		person.sample(f,0.016,4.8,1.0)
		variants[snappedf(f.parts.torso.rotation.z,0.001)]=true
		person.clear(false)
	_ok(variants.size()>=5,"one rhythm for everybody")
	f.speed=1.6
	for i in 120:
		f._phase=TAU*i/120.0
		mot.sample(f,0.016,4.8,1.0)
		swing=maxf(swing,absf(f.parts.torso.rotation.y))
		mot.clear(false)
	_ok(swing>0.07,"shoulders stayed fixed")
	f.speed=0.0
	f.pose="talk"
	for i in 240:
		f.animate(1.0/30.0)
		mot.clear(false)
		mot.sample(f,1.0/30.0,i/30.0,1.0)
		nod=maxf(nod,f.parts.head.rotation.x)
		wave=maxf(wave,absf(f.parts.upper_arm_r.rotation.x+0.35))
	_ok(nod>0.10 and wave>0.18,"conversation remained still")
	f.pose="sit"
	for i in 25:
		f.animate(1.0/30.0)
	mot.clear(false)
	var show:float=2.0-mot.offset
	mot.sample(f,1.0,show,1.0)
	_ok(not is_instance_valid(mot.phone),"automatic handset on player")
	mot.clear(false)
	holder.add_to_group("npcs")
	mot.sample(f,1.0,show,1.0)
	var phone_ok:bool=is_instance_valid(mot.phone) and mot.phone.visible
	_ok(phone_ok,"NPC handset missing")
	if phone_ok:
		var screen:Node3D=mot.phone.get_child(0)
		var eyes:Vector3=f.parts.head.to_global(Vector3(0,0.145,0.1))
		var to_face:=screen.global_position.direction_to(eyes)
		var view:Vector3=f.parts.head.global_basis.z.normalized()
		var facing:=(-screen.global_basis.z).dot(to_face)
		var gaze:=view.dot(-to_face)
		print("STREET phone facing=",snappedf(facing,0.01)," gaze=",snappedf(gaze,0.01)," gap=",snappedf(eyes.distance_to(screen.global_position),0.01))
		_ok(facing>0.8 and gaze>0.90,"handset not aligned")
		mot.clear(false)
		var other:=Node3D.new()
		add_child(other)
		other.position=Vector3(1,0,2)
		mot.attend(other,true)
		mot.reply_at-=650
		mot.sample(f,0.02,show,1.0)
		_ok(not mot.phone.visible and f.parts.head.rotation.y>0.4,"answer a player to the side")
		mot.reply_at-=4000
		other.free()
		mot.clear(false)
		f.pose="talk"
		f.animate(0.02)
		_ok(not mot.phone.visible,"handset lingered after interruption")
		f.pose="lean"
		mot.clear(false)
		mot.sample(f,1.0,show,1.0)
		_ok(mot.phone.visible,"no phone on wait")
		f.limp=true
		f.animate(0.02)
		_ok(not mot.phone.visible,"still checking when loose")
		f.limp=false
	holder.remove_from_group("npcs")
	f.pose="swim"
	for i in 25:f.animate(0.033)
	_ok(not mot.applied and absf(f.parts.head.rotation.x+0.55)<0.01,"other actions must win")
	f.pose=""
	for i in 25:f.animate(0.033)
	f.flinch(Vector3.RIGHT)
	f.animate(0.033)
	_ok(not mot.applied,"flinch")
	for i in 24:f.animate(0.033)
	_ok(mot.applied,"did not resume")
	print("STREET yaw=%.3f roll=%.3f turns=%d swing=%.3f nod=%.3f wave=%.3f"%( [largest,roll,variants.size(),swing,nod,wave]))
	for dist in [4,48]:
		camera.position.z=dist
		f.animate(0.02)
		_ok(mot.applied==(dist<32),"distance gate")
		var before:=Time.get_ticks_usec()
		for j in 3000:
			mot.clear(false)
			mot.draw(f,0.016,false)
		print("STREET motion alone distance=%d us/person=%.2f"%( [dist,(Time.get_ticks_usec()-before)/3000.0]))
	holder.free()
	camera.free()
	print("MOTION: ","PASS" if failed==0 else "FAIL (%d)"%failed)
	if not guest and need_guest:
		await get_tree().create_timer(6.0).timeout
	get_tree().quit(0 if failed==0 else 1)
```
