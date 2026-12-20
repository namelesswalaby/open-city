# Does a paid arrest survive a money save and reload? Item 690

**Reproduced at 34609b902 on Windows, Godot 4.7.2.** A received 50, banked 30 and lost 20 at arrest. B banked 13 and received 7 from the vault. B should still have 20 banked and 37 in hand. The till should hold 83. The first read instead printed this line.

```text
current/base ok=false A=0 B=0 purseB=0 till=0 vault=20000 police=0 typed=0 sumSame=true allSame=false repeat=false writeOK=true guard=true
```

The detector expects this rejection on the old build, hence guard=true. A fresh bank also balances to zero net. **Checking sum_kept alone would pass even after losing both accounts.** Compare the entire money dictionary after normalizing the legacy key, including the zero purse, day, collected and to_town. Repeat the JSON round trip to catch a second credit.

## Why and where

- `core/purse_loss.gd:68` calls `Bank.busted`. Both the base destination and the missing-field fallback in `core/bank.gd:231` write bare `police`. A zero transfer creates no invalid key.
- `core/economy.gd:216` rejects any bare store, so one entry rejects the entire money section. In `core/main.gd:2564–2567` the bank has already seeded a new vault by then. On rejection only the day is set. The next save takes that economy at line 2549.
- Blame points to 4fa4ddf26 for the arrest writer and 21bc258d6 for the older validation. No archived last pass or first failing sweep established. The death/deposit check in `tools/bank.gd` exercises a different path.

## Small change tested in memory

`vault:police` is a proposed counted destination. Keep `vault:bank` separate. Use the same key in data, the optional-field fallback and the migration. Normalize exactly the historic bare name at read time. Add both entries regardless of order. Assigning instead of adding can erase one balance.

```diff
--- a/mods/base/economy/bank.json
+++ b/mods/base/economy/bank.json
@@ -9 +9 @@
-  "arrest": { "takes": 1.0, "to": "police" },
+  "arrest": { "takes": 1.0, "to": "vault:police" },
--- a/core/bank.gd
+++ b/core/bank.gd
@@ -231 +231 @@
-	return e.move("purse:" + key, str(a.get("to", "police")), share, "busted")
+	return e.move("purse:" + key, str(a.get("to", "vault:police")), share, "busted")
--- a/core/economy.gd
+++ b/core/economy.gd
@@ -216 +216 @@
-		if not (k is String) or k.get_slice(":", 0) == k or not (v is float or v is int) or int(v) < 0:
+		if not (k is String) or (k != "police" and k.get_slice(":", 0) == k) or not (v is float or v is int) or int(v) < 0:
@@ -218 +218,2 @@
-		s[k] = int(v)
+		var dest: String = "vault:police" if k == "police" else k
+		s[dest] = int(s.get(dest, 0)) + int(v)
```

| Input | Current reader | Proposed change |
| --- | --- | --- |
| Paid arrest with legacy key | Rejected | 20 recovered |
| Empty purse | Kept | Kept |
| New typed destination | Kept | Kept |
| Destination omitted | Rejected | Typed 20 written and kept |
| Legacy 20 + typed 7, either order | Rejected | Typed 27, exactly once |
| Extra unrelated bare key | Rejected | Rejected without partial changes |

```text
proposed/base ok=true A=30 B=20 purseB=37 till=83 vault=19993 police=0 typed=20 sumSame=true allSame=true repeat=true writeOK=true guard=true
proposed/mixed_reverse ok=true A=30 B=20 purseB=37 till=83 vault=19993 police=0 typed=27 sumSame=true allSame=true repeat=true writeOK=true guard=true
GUARD_ERRORS=0
```

## Reproduction

Copy the block below to `.test/money690.gd` in a disposable imported checkout. Run `godot --headless --path . -s .test/money690.gd` with an isolated user folder and 70 s timeout. Elapsed 6.82 s including startup for all 14 cases, exit 0, empty stderr. This comparison expects the original source at the named revision. Turn the proposed expectations into permanent bank assertions when landing the fix.

This tested the production money and bank classes with JSON serialization and fresh instances. Full world-file writes, player input, any unpublished PC candidate, custom mod destinations and balances above the configured cap were not tested. This cannot restore money already overwritten. No live saves were opened.

```gdscript
extends SceneTree
const Economy = preload("res://core/economy.gd")
const Bank = preload("res://core/bank.gd")
const KEY = "vault:police"
var errors := 0

func run_case(label: String, reader, writer, bank_script, mode: String, accepted: bool, canonical: bool) -> void:
	var files := {}
	for f in ["money","bank"]:
		files[f] = JSON.parse_string(FileAccess.get_file_as_string("res://mods/base/economy/"+f+".json"))
	if mode == "typed":
		files.bank.arrest.to = KEY
	if mode == "fallback":
		files.bank.arrest.erase("to")
	var e = writer.new(files)
	e.force = 1
	var b = bank_script.new(e)
	e.purse("a")
	b.deposit("a", 50 if mode == "empty" else 30)
	e.purse("b")
	b.deposit("b", 13)
	e.move("town","till:shop",83,"fixture")
	e.move("vault:bank","account:b",7,"fixture")
	e.day = 4
	e.collected["till:shop"] = [12,4]
	var n = b.busted("a")
	if mode.begins_with("mixed"):
		e.move("town",KEY,7,"fixture")
	if mode == "bad":
		e.move("town","nokind",5,"fixture")
	var before = e.kept()
	var payload = JSON.parse_string(JSON.stringify(before,"",mode != "mixed_reverse"))
	if mode == "mixed_reverse":
		payload.stores.erase("police")
		payload.stores["police"] = n
	var back = reader.new(files)
	var second_bank = bank_script.new(back)
	var initial = back.kept()
	var ok = back.keep_from(payload)
	var expected = before.duplicate(true)
	if canonical and expected.stores.has("police"):
		expected.stores[KEY] = int(expected.stores.get(KEY,0))+int(expected.stores.police)
		expected.stores.erase("police")
	var equal = back.kept() == expected
	var same = back.sum_kept() == e.sum_kept()
	var again = reader.new(files)
	var repeat = again.keep_from(JSON.parse_string(JSON.stringify(back.kept()))) and again.kept() == expected
	var write_ok = mode not in ["typed","fallback"] or before.stores.has(KEY) or not canonical
	var good = ok == accepted and (equal and same and repeat if accepted else initial == back.kept()) and write_ok
	if not good: errors += 1
	print("%s ok=%s A=%s B=%s purseB=%s till=%s vault=%s police=%s typed=%s sumSame=%s allSame=%s repeat=%s writeOK=%s guard=%s" % [label,ok,back.balance("account:a"),back.balance("account:b"),back.balance("purse:b"),back.balance("till:shop"),back.balance("vault:bank"),back.balance("police"),back.balance(KEY),same,equal,repeat,write_ok,good])

func _init() -> void:
	var reader := GDScript.new()
	reader.source_code = FileAccess.get_file_as_string("res://core/economy.gd").replace('or k.get_slice(":", 0) == k or','or (k != "police" and k.get_slice(":", 0) == k) or').replace('s[k] = int(v)','var dest: String = "vault:police" if k == "police" else k\n\t\ts[dest] = int(s.get(dest, 0)) + int(v)')
	var bs := GDScript.new()
	bs.source_code = FileAccess.get_file_as_string("res://core/bank.gd").replace('a.get("to", "police")','a.get("to", "vault:police")')
	if reader.reload() != OK or bs.reload() != OK:
		quit(2)
		return
	for mode in ["base","empty","typed","fallback","mixed","mixed_reverse","bad"]:
		run_case("current/"+mode,Economy,Economy,Bank,mode,mode in ["empty","typed"],false)
	for mode in ["base","empty","typed","fallback","mixed","mixed_reverse","bad"]:
		run_case("proposed/"+mode,reader,Economy,bs,mode,mode != "bad",true)
	print("GUARD_ERRORS=",errors)
	quit(errors)
```

Next independent check is the menu exit save path in item 688.
