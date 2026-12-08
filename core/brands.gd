extends RefCounted
## Brands in the world (item 272): who owns the shops and towers, as data, from every mod's
## brands/*.json. One file is one brand (mods/base/brands/megacorp.json, written by the PC in
## Windows 163, whose "colors" art/megacorp.py paints the mark in):
##     {"id": optional, else the file's name; "name", "mark" (the logo, in words), "colors": role ->
##      "#rrggbb", "companies": [{"id", "name", "what", "blocks": [block kinds it trades from]}]}
##
##     const Brands := preload("res://core/brands.gd")
##     Brands.all()                      brand id -> the brand, as the mods leave it
##     Brands.brand("megacorp")          one brand, {} if there is none
##     Brands.company("mega_mart")       {brand, id, name, what, blocks, ...}, by id or by name; {} if none
##     Brands.of_kind("base:mega_mart")  the company that trades from a block kind, {} if none
##
## A later mod's file for the same brand id replaces its keys one by one; its companies are
## matched by id (or by name, for one with no id): a mod renames Mega Mart by giving
## {"id": "mega_mart", "name": "..."}, and adds a company with a new id. The jobs of
## people/jobs.json say which company they are with ("company": its id).

static var _all: Dictionary = {}


static func all() -> Dictionary:
	if _all.is_empty():
		var files: Array = []
		var data: Dictionary = Mods.data("brands")
		for key in data:
			files.append([str(key).get_slice(":", 1).get_basename(), data[key]])
		_all = merge(files)
	return _all


## The brands that `files` ([file name, contents] pairs, in mod order) make together: the
## loader's rule, alone, so a test can try a mod's file over base's.
static func merge(files: Array) -> Dictionary:
	var out: Dictionary = {}
	for pair in files:
		var b: Variant = pair[1]
		if not (b is Dictionary):
			continue
		var id := str(b.get("id", pair[0]))
		var have: Dictionary = out.get(id, {"id": id, "name": id, "mark": "", "colors": {}, "companies": []})
		var companies: Array = have["companies"]
		for key in b:
			if key == "companies" and b[key] is Array:
				for c in b[key]:
					if not (c is Dictionary) or not (c.has("id") or c.has("name")):
						continue
					var cid := str(c.get("id", c.get("name")))
					var at := -1
					for i in companies.size():
						if str(companies[i].get("id", companies[i].get("name"))) == cid:
							at = i
					if at >= 0:
						companies[at].merge(c, true)
					else:
						companies.append(c.duplicate(true))
			elif key == "colors" and b[key] is Dictionary:
				(have["colors"] as Dictionary).merge(b[key], true)
			else:
				have[key] = b[key]
		have["companies"] = companies
		out[id] = have
	return out


static func brand(id: String) -> Dictionary:
	return all().get(id, {})


## A company by its id or its name, with "brand": its brand's id.
static func company(id_or_name: String) -> Dictionary:
	for id in all():
		for c: Dictionary in all()[id]["companies"]:
			if str(c.get("id", "")) == id_or_name or str(c.get("name", "")) == id_or_name:
				var out := c.duplicate(true)
				out["brand"] = id
				return out
	return {}


static func of_kind(kind: String) -> Dictionary:
	for id in all():
		for c: Dictionary in all()[id]["companies"]:
			if Array(c.get("blocks", [])).has(kind):
				return company(str(c.get("id", c.get("name"))))
	return {}


## Forget what was read (a test that changes the mods).
static func forget() -> void:
	_all = {}
