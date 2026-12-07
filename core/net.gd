extends Node
## Autoload "Net". Starts or joins a game.

const PORT := 24565
const MAX_PLAYERS := 16

## True while a menu has the mouse, so the player ignores game input.
var ui_open := true
var no_capture := false      # set by automated windowed runs so they do not grab the real mouse
var look_from := 0            # mouse-look is ignored until this time (ms), see main._set_ui_open
var title_note := ""          # a line for the title screen after leaving a game ("The host left the game")
var been_to_title := false    # a game was left for the title screen: --host and --join on the command line are spent

## A guest simulates the car it is driving on its own machine, so the car answers the
## controls at once; the host still runs the real one and the guest keeps correcting
## itself to it (core/vehicle.gd). False = the old way: the car only moves when the
## host says so. (--no-predict on the command line.)
var predict := true
## For testing only: pretend the network is this slow (seconds there and back). What a
## guest sends about its driving leaves half of this late, and what the host says about
## vehicles and other bodies is believed half of this late. (--lag=MILLISECONDS)
var lag := 0.0
var board_glides := false       # testing only (tools/skate_net.gd --skate-netbody): a ridden board left to NetBody on a guest, the fault G1 must catch
## The network library is told never to throw the frequent updates away (see
## _keep_every_update). False = left as the library comes. (--throttle on the command line.)
var every_update := true


## True while this copy plays alone (host_offline): there is nobody to wait for.
var solo := false


func host(port: int = PORT) -> Error:
	var peer := ENetMultiplayerPeer.new()
	var err := peer.create_server(port, MAX_PLAYERS)
	if err == OK:
		multiplayer.multiplayer_peer = peer
		solo = false
	return err


## Single player: this copy is the host, with Godot's offline peer instead of a network
## link. No port is opened, so another copy hosting on the same port, a port the system
## will not hand out or a firewall cannot stop it, and nothing asks to be let through.
## The offline peer is the host (id 1, is_server() true), so every "the host decides" path
## runs as it does for a host; an RPC with call_local runs here and goes nowhere else.
func host_offline() -> Error:
	if multiplayer.multiplayer_peer != null and not multiplayer.multiplayer_peer is OfflineMultiplayerPeer:
		multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()
	solo = true
	return OK


func join(address: String, port: int = PORT) -> Error:
	var peer := ENetMultiplayerPeer.new()
	var err := peer.create_client(address, port)
	if err == OK:
		multiplayer.multiplayer_peer = peer
	return err


## Who sent the RPC being handled right now (works for local calls too).
func sender() -> int:
	var id := multiplayer.get_remote_sender_id()
	return id if id != 0 else multiplayer.get_unique_id()


## True while this machine has a working link (or plays alone): a guest that has lost the host has a
## peer that is no longer connected, and asking it multiplayer.is_server() then prints an ERROR.
func link_up() -> bool:
	var p := multiplayer.multiplayer_peer
	return p != null and p.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTED


# --- a hostile guest (tools/troll.gd, -- --host --troll) ---
# A guest's game may not be ours: every number, name and path in a request is the sender's
# word, and the host checks it before it acts on it. These are the checks the requests share.

## Testing only (--troll-break=NAME): the host's guard of that name is left open, so the
## verdict that guards it can be shown to fail.
var troll_hole := ""

func hole(guard: String) -> bool:
	return troll_hole == guard


## How many requests of each kind the host has refused for what was in them (tests read it).
var refused: Dictionary = {}

func refuse(what: String) -> void:
	refused[what] = int(refused.get(what, 0)) + 1


## A number, vector or transform with no NaN or infinity in it, and nothing past `big` (a
## place a million metres off is as bad as an infinite one: physics loses all precision there).
static func finite(v, big: float = 1.0e6) -> bool:
	match typeof(v):
		TYPE_FLOAT, TYPE_INT:
			return is_finite(float(v)) and absf(float(v)) <= big
		TYPE_VECTOR2:
			return v.is_finite() and absf(v.x) <= big and absf(v.y) <= big
		TYPE_VECTOR3:
			return v.is_finite() and absf(v.x) <= big and absf(v.y) <= big and absf(v.z) <= big
		TYPE_TRANSFORM3D:
			return finite(v.origin, big) and v.basis.x.is_finite() and v.basis.y.is_finite() and v.basis.z.is_finite() and absf(v.basis.determinant()) > 0.001 and absf(v.basis.determinant()) < 1000.0
	return false


## A guest's number for a control: NaN or infinity reads as `rest`, the rest is clamped.
## (clampf lets NaN through, and a NaN in a car's throttle is a NaN in its body.)
static func control(x: float, lo: float, hi: float, rest: float = 0.0) -> float:
	return clampf(x, lo, hi) if is_finite(x) else rest


## A thing the guest names by its node name: only a direct child of `parent` (a name is never a
## path: "../Players/1" would be another player's body), or null.
static func child_named(parent: Node, node_name) -> Node:
	var s := str(node_name)
	if parent == null or s == "" or s.length() > 128 or s.contains("/") or s.contains(":") or s.begins_with(".") or s.begins_with("@"):
		return null
	var n := parent.get_node_or_null(NodePath(s))
	return n if n != null and n.get_parent() == parent else null


# --- values the host shares with every player ---
# For script mods: Net.share("score", 12) on the host; everyone can read
# Net.shared["score"] and listen to Net.shared_changed. Late joiners get them all.

signal shared_changed(key: String, value)

var shared: Dictionary = {}


func _ready() -> void:
	multiplayer.peer_connected.connect(_send_shared_to)
	multiplayer.peer_connected.connect(_keep_every_update)


## The network library (ENet) may throw away the frequent kind of message (where a player
## is, what pose they are in) when it judges the link to be crowded: for each machine it
## talks to it keeps a "throttle" from 0 to 32 and sends only that share of them. Its
## judgement is poor at the start of a link, before it has a round trip time to go by: a
## guest's first five or six seconds were measured sending as little as 2 parts in 32, and
## a long frame on either machine makes it dip again. What this game sends that way is
## small, and a player's place is worth more late than never, so the throttle is told to
## climb to full at once and never to come down.
## (Run on both ends, when the host meets a guest and when a guest meets the host.)
func _keep_every_update(id: int) -> void:
	var link := multiplayer.multiplayer_peer as ENetMultiplayerPeer
	if link == null or not every_update or (not multiplayer.is_server() and id != 1):      # (a guest's only link is to the host; other guests reach it through the host)
		return
	var peer := link.get_peer(id)
	if peer != null:
		peer.throttle_configure(5000, 32, 0)      # (how often it thinks again in ms, how fast up, how fast down)


func share(key: String, value) -> void:
	if multiplayer.is_server():
		_share.rpc(key, value)


func _send_shared_to(peer: int) -> void:
	if multiplayer.is_server() and not hole("share"):     # (tools/churn.gd --churn-break=share: a joiner sent nothing, the check must FAIL)
		for key in shared:
			_share.rpc_id(peer, key, shared[key])


@rpc("authority", "call_local", "reliable")
func _share(key: String, value) -> void:
	shared[key] = value
	shared_changed.emit(key, value)


## Back to how it was before any game (main.leave_to_title): no link, nothing shared.
func reset() -> void:
	if multiplayer.multiplayer_peer != null and not multiplayer.multiplayer_peer is OfflineMultiplayerPeer:
		multiplayer.multiplayer_peer.close()
	multiplayer.multiplayer_peer = OfflineMultiplayerPeer.new()      # (not null: scripts still ask who they are until the scene is rebuilt)
	solo = false
	shared.clear()
	ui_open = true
	look_from = 0
