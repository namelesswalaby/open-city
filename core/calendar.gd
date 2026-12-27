extends RefCounted
## The game's calendar (item 426): day 0 of a world is the start date in the rule base:start_year
## (its year the rule's value, its month and day the file's "month" and "day": 1 June 2030 in the
## base game), and the date of any day count is that date plus the days, with real month lengths
## and leap years. Pure: the host and a guest give the same date for the same Net.shared["day"].
## --calendar-break=noleap (tests) forgets leap years: tools/calendar.gd must FAIL.

const MONTHS := ["January", "February", "March", "April", "May", "June", "July", "August",
	"September", "October", "November", "December"]
const WEEKDAYS := ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

static var fault_noleap := OS.get_cmdline_user_args().has("--calendar-break=noleap")


static func is_leap(y: int) -> bool:
	if fault_noleap:
		return false
	return (y % 4 == 0 and y % 100 != 0) or y % 400 == 0


static func month_days(y: int, m: int) -> int:
	return [31, 29 if is_leap(y) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]


## [year, month, day] of day 0, from the rule.
static func start() -> Array:
	var def: Dictionary = Mods.rules.get("base:start_year", {})
	var y := int(Rules.get_value("base:start_year", 2030))
	var m := clampi(int(def.get("month", 6)), 1, 12)
	return [y, m, clampi(int(def.get("day", 1)), 1, month_days(y, m))]


## The date `days` after day 0 (`from` [y, m, d], or the rule's start): {year, month, day, text}.
static func date_of(days: int, from: Array = []) -> Dictionary:
	var s: Array = from if from.size() == 3 else start()
	var y := int(s[0])
	var m := int(s[1])
	var d := int(s[2])
	var n := maxi(days, 0)
	while n > 0:
		var left := month_days(y, m) - d          # days to the month's last
		if n <= left:
			d += n
			break
		n -= left + 1
		d = 1
		m += 1
		if m > 12:
			m = 1
			y += 1
	return {"year": y, "month": m, "day": d, "text": "%d %s %d" % [d, MONTHS[m - 1], y]}


## The day of the week `days` after day 0, as a word: day 0, 1 June 2030, is a Saturday (Sakamoto's sum).
static func weekday(days: int, from: Array = []) -> String:
	var d := date_of(days, from)
	var m := int(d["month"])
	var y := int(d["year"]) - (1 if m < 3 else 0)
	@warning_ignore("integer_division")
	return WEEKDAYS[(y + y / 4 - y / 100 + y / 400 + [0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4][m - 1] + int(d["day"])) % 7]


## Today's date, as words ("1 June 2030"): the shared day count, on host and guest alike.
static func today() -> String:
	return str(date_of(int(Net.shared.get("day", 0)))["text"])
