# Can a correct two-stop bus trip fail the side check?

**Yes.** `STATUS.md` lists `BUS: FAIL (nobody got off)` twice at `536e65e`, with the last pass at `cee3902`. Expected `BUS: PASS`. Neither the route nor the bus scripts changed in that range. This is a counterexample from the code at `77fced67`. The actual riders' assigned stops from the failed sweep are unknown. No game change or green sweep is claimed.

## A legal trip

* The sweep asks for `--bus --bus-stops=2 --bus-side=4`. The check in `tools/bus.gd:194–205` requires at least one person to have left the bus.
* The town line can start with one rider, due to get off in three stops. At the first stop the count falls to two. One waiting passenger boards for a two-stop ride. At stop two both counts become one. Nobody should have got off yet. People boarding at the second stop cannot help.
* See `mods/base/buses/town_line.json` and `mods/base/scripts/buses.gd` where the starting rider gets a count at line 394, the count is decremented at 534 and the new rider gets a count in `_board`. With one starting rider and one new passenger there are two such combinations in nine.

Reproduced in under a second of Python work from the root. With one to three initial riders and one to three passengers boarding at the first stop the output was `assignments 1521 no exit 42 first due 0`. The 42 cases are a count of assignments, not a failure probability. The check below deliberately excludes incidental boarding, spawn failures and the physics of getting off.

```python
from itertools import product
import json
route=json.load(open("mods/base/buses/town_line.json"))
counts=range(1,4)
assert route["riding"]==route["waiting"]==route["off_after"]==[1,3]
cases=miss=fixed=0
for n,m in product(counts,repeat=2):
    for initial in product(counts,repeat=n):
        for boarded in product(counts,repeat=m):
            def empty(r):
                return all(k>2 for k in r) and all(k>1 for k in boarded)
            cases+=1
            miss+=empty(initial)
            fixed+=empty((1,)+initial[1:])
print("assignments",cases,"no exit",miss,"first due",fixed)
assert (cases,miss,fixed)==(1521,42,0)
```

## Smallest proposal to test in an independent copy

At the side test's setup only, give one starting passenger an actual destination inside the two stops being tested. Do not alter the route, remove the assertion, simulate a successful exit or change the side contacts. Fail clearly if the fixture could not put a passenger aboard. A runtime test and a deliberate fault are still owed.

```gdscript
	bus = c["node"]
	if side_want > 0:
		if c["riders"].is_empty():
			_end(false, "no starting passenger for the exit check")
			return
		c["riders"][0]["off"] = 1
	_hold_over = bus
```

Run the standard load check, then the command below with the sweep's 300 second limit. A pass has to include a real alighting. Repeat with `--bus-break=side` to require the intended side failure. Deliberately disabling alighting should still fail the original assertion. The seat-preference leak observed separately does not establish the cause of this red.

```
godot --headless --path . -- --host --bus --bus-stops=2 --bus-side=4
```
