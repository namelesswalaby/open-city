extends RefCounted
## The day's light as data (DEVLOG Iteration 222). The curve's numbers live beside the
## time-of-day rule, in mods/base/rules/time_of_day.json, so a mod moves the dawn, the dusk
## and the night without touching a script:
##   "sunrise": hour the sun is on the horizon in the morning (6.5 = 06:30)
##   "sunset": hour it is on the horizon in the evening (19.5 = 19:30)
##   "twilight": hours the light takes to fade to night after sunset (and to rise before sunrise)
##   "horizon_light": the light, 0 to 1, with the sun on the horizon (between night's 0 and noon's 1)
##   "moonlight": the moon's strength at full night (0.4 = as before)
##   "lamps_below": street lamps and headlights are on while the light is under this (lit
##      windows are not switched: they brighten as the light falls, through oc_night = 1 - light)
##   "sun_color", "sun_low_color": the sun's colour high in the sky and near the horizon
## light(): 0 at night, horizon_light at sunrise and sunset, 1 midway between them.

const DEFAULTS := {
	"sunrise": 6.5, "sunset": 19.5, "twilight": 1.5, "horizon_light": 0.35,
	"moonlight": 0.4, "lamps_below": 0.5,
	"sun_color": "#fff6ea", "sun_low_color": "#ff9a4a",
}

## Whether street lamps and headlights are on now: set by core/main.gd each time the hour
## changes, read by every car (core/vehicle.gd) so that none works the curve out itself.
static var lamps := false

## Testing only (tools/dusk.gd, --dusk-break): the curve as if it were still written in the
## script, the data ignored. The check that a different data file moves the day must then fail.
static var ignore_data := false


## The curve from a rule definition (Mods.rules["base:time_of_day"]), its gaps filled in.
static func curve(def: Dictionary) -> Dictionary:
	var c := DEFAULTS.duplicate()
	for key in DEFAULTS:
		if def.has(key) and not ignore_data:
			c[key] = def[key]
	c["sunset"] = maxf(float(c["sunset"]), float(c["sunrise"]) + 1.0)
	c["twilight"] = maxf(float(c["twilight"]), 0.01)
	return c


## How high the sun is, 0 on the horizon to 1 at its highest; 0 all night.
static func sun_height(hour: float, c: Dictionary) -> float:
	var rise := float(c["sunrise"])
	var set_ := float(c["sunset"])
	var h := fposmod(hour, 24.0)
	if h < rise or h > set_:
		return 0.0
	return sin(PI * (h - rise) / (set_ - rise))


## Where the sun is along its arc, 0 at sunrise to 1 at sunset (outside the day: below the horizon).
static func sun_phase(hour: float, c: Dictionary) -> float:
	return (fposmod(hour, 24.0) - float(c["sunrise"])) / (float(c["sunset"]) - float(c["sunrise"]))


## The light, 0 (night) to 1 (noon): horizon_light at sunrise and sunset, fading to 0 across
## the twilight after sunset and rising from 0 across the twilight before sunrise.
static func light(hour: float, c: Dictionary) -> float:
	var h := fposmod(hour, 24.0)
	var rise := float(c["sunrise"])
	var set_ := float(c["sunset"])
	var low := float(c["horizon_light"])
	if h >= rise and h <= set_:
		return low + (1.0 - low) * sun_height(h, c)
	var since_set := fposmod(h - set_, 24.0)       # hours after sunset
	var to_rise := fposmod(rise - h, 24.0)         # hours before sunrise
	var d := minf(since_set, to_rise)
	return low * (1.0 - smoothstep(0.0, float(c["twilight"]), d))


static func lamps_on(hour: float, c: Dictionary) -> bool:
	return light(hour, c) < float(c["lamps_below"])


## The sun's colour: warm near the horizon, its day colour once it is well up.
static func sun_color(hour: float, c: Dictionary) -> Color:
	var warm := 1.0 - smoothstep(0.0, 0.4, sun_height(hour, c))
	return Color(String(c["sun_color"])).lerp(Color(String(c["sun_low_color"])), warm)


## The hour the lamps go off in the morning and on in the evening, to a hundredth of an hour
## (found by stepping the curve, so it holds for any data). [-1, -1] if they never change.
static func lamp_hours(c: Dictionary) -> Array:
	var off := -1.0
	var on := -1.0
	var was := lamps_on(0.0, c)
	for i in range(1, 2401):
		var h := i / 100.0
		var now := lamps_on(h, c)
		if was and not now and off < 0.0:
			off = h
		elif now and not was and on < 0.0:
			on = h
		was = now
	return [off, on]
