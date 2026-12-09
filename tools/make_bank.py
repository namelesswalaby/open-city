"""Writes mods/base/blocks/bank.tscn, Open City Bank's block (the PC's item 324; walaby, 2026-12-08: "how
about a bank, Open City bank?"), from art/bank.py's models (python art/build.py bank).

    python tools/make_bank.py            write the scene
    python tools/make_bank.py --check    check the scene and the map (BANKSCENE: PASS or FAIL); --break=<what>
                                         shows a check failing: vault, till, cash, bay, map, door

Block metres: x east, z south, the kerb 43 m from the middle; the bank fronts the street to the south
(tools/make_region.py turns the square so that it faces the avenue off the Circle). Do not hand-edit the
scene: change the numbers here and run this.

The nodes the Mac's bank (core/bank.gd, item 325) drives, each named for it:
  VaultDoor          the round door's hinge (a Node3D, its model a child). It is placed OPEN by default
                     (the toybox: walk in today); metadata "shut" is the hinge's transform when shut,
                     "open_deg" the degrees about its y from shut to open (negative: out, into the dock).
  VaultGate          the bar gate inside the doorway, the same way.
  Tills/Till1..6     one Marker3D a teller's window, on the till behind the counter.
  Cash/CashTrolley1..4  the trolleys of banknotes in the vault (each a model a node: hide or free one
                     when it is taken).
  VanBay             a Marker3D where the armoured van stops, its -Z the way it backs in (to the shutter);
                     VanBay/Van is a parked van that stands there until the Mac's van takes its place.
  CashMachines/CashMachine1..4  where a body stands to use one, facing it (-Z of the marker).
  GuardPost, Manager, Counter    where the guard stands, the manager's desk, the middle of the counter
                     (for items 318 and 319's people).
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "mods", "base", "blocks", "bank.tscn")
MODELS = os.path.join(ROOT, "mods", "base", "models")

# The plan, as art/bank.py's (keep the two in step).
HALL = 4.0
WINDOWS = [-17.0, -11.0, -5.0, 1.0, 7.0, 13.0]
COUNTER_Z = 4.0
VAULT_HINGE = (19.05, 0.0, -7.55)        # the door's hinge, on the dock's side of the vault's east wall (x 18..18.7)
VAULT_OPEN = -100.0                      # degrees from shut: out into the dock
GATE_HINGE = (17.9, 0.0, -7.9)           # the gate's, just inside the doorway
GATE_OPEN = 90.0                         # in, against the vault
TROLLEYS = [(4.0, -12.4, 0.0), (7.0, -12.4, 0.0), (12.0, -6.0, 90.0), (14.0, -6.0, 90.0)]   # x, z, yaw
BAY = (34.2, 0.0, -3.6)                  # the van's middle when backed up to the shutter (x 30, z -5.2..-2)
ATMS = [-22.0, -19.0, 19.0, 22.0]
FRONT = 16.0
MODEL_NAMES = ("bank_tower", "bank_vault_door", "bank_vault_gate", "bank_cash_trolley", "bank_van")

LIGHTS = [  # always on: the hall, the office, the back, the vault, the dock
    ("HallWest", (-16, HALL + 6.2, 10), "1, 0.94, 0.82", 2.0, 16.0),
    ("HallEast", (16, HALL + 6.2, 10), "1, 0.94, 0.82", 2.0, 16.0),
    ("HallMiddle", (0, HALL + 6.2, 10), "1, 0.94, 0.82", 1.6, 14.0),
    ("Office", (-24, HALL + 2.8, -3), "1, 0.88, 0.7", 1.0, 9.0),
    ("Back", (0, HALL + 2.8, -6), "0.95, 0.97, 1", 1.0, 16.0),
    ("Vault", (9, 3.0, -9), "0.9, 0.95, 1", 1.6, 13.0),
    ("Dock", (23, 3.0, -8), "0.95, 0.97, 1", 1.2, 11.0),
    ("Canopy", (0, HALL + 3.2, FRONT + 2.0), "1, 0.92, 0.75", 1.2, 10.0),
    ("Bay", (32, 3.6, -3.6), "1, 0.95, 0.8", 1.0, 9.0),
]
LAMPS = [(-38, 30), (38, 30), (38, 6), (38, -14), (-38, 6)]
THINGS = [("Bench1", "base:bench", 0.0, -20.0, 0.4, 28.0), ("Bench2", "base:bench", 0.0, 20.0, 0.4, 28.0),
          ("Bin1", "base:trash_can", 0.0, -16.5, 0.4, 25.0), ("Bin2", "base:trash_can", 0.0, 16.5, 0.4, 25.0)]
GLOW = ('{"neon_word": Color(1, 0.76, 0.4, 1), "neon_mark": Color(1, 0.76, 0.4, 1), "neon_window": Color(0.42, 0.36, 0.26, 1), '
        '"neon_screen": Color(0.5, 0.82, 1, 1), "neon_clock": Color(0.9, 0.88, 0.8, 1)}')


def f(v):
    s = ("%.4f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def rows_y(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return ((c, 0, s), (0, 1, 0), (-s, 0, c))


def xf(at, deg=0.0):
    r = rows_y(deg)
    return "Transform3D(%s, %s)" % (", ".join(f(v) for row in r for v in row), ", ".join(f(v) for v in at))


def build():
    s = []
    w = s.append
    w('[gd_scene format=3]\n')
    for rid, path in (("block", "res://core/blocks/block.gd"), ("spawn", "res://core/blocks/spawn.gd"),
                      ("lamp", "res://core/blocks/lamp.gd"), ("glow", "res://core/blocks/glow.gd")):
        w('[ext_resource type="Script" path="%s" id="%s"]' % (path, rid))
    for rid in MODEL_NAMES:
        w('[ext_resource type="PackedScene" path="res://mods/base/models/%s.glb" id="%s"]' % (rid, rid))
    w('')
    w('[node name="bank" type="Node3D"]')
    w('script = ExtResource("block")')
    w('title = "Open City Bank"')
    w('ground_color = Color(0.62, 0.6, 0.56, 1)')
    w('street_fill = 0.3')
    w('street_kinds = {"base:bench": 1, "base:bin": 1}')
    w('metadata/_about = "Item 324: Open City Bank, written by tools/make_bank.py from art/bank.py. The named nodes (VaultDoor, VaultGate, Tills, Cash, VanBay, CashMachines) are for the Mac\'s core/bank.gd (item 325); tools/make_bank.py says what each is."\n')
    w('[node name="Buildings" type="Node3D" parent="."]\n')
    w('[node name="Tower" type="Node3D" parent="Buildings"]')
    w('script = ExtResource("glow")')
    w('roles = %s' % GLOW)
    w('metadata/pad = "bank"')
    w('metadata/walk_in = true')
    w('metadata/height = 82.0\n')
    w('[node name="Model" parent="Buildings/Tower" instance=ExtResource("bank_tower")]\n')
    # The vault's door and gate: placed open, "shut" kept for the Mac's code.
    for name, rid, hinge, opened in (("VaultDoor", "bank_vault_door", VAULT_HINGE, VAULT_OPEN), ("VaultGate", "bank_vault_gate", GATE_HINGE, GATE_OPEN)):
        w('[node name="%s" type="Node3D" parent="."]' % name)
        w('transform = ' + xf(hinge, 90.0 + opened))
        w('metadata/shut = ' + xf(hinge, 90.0))
        w('metadata/open_deg = %s' % f(opened))
        w('metadata/_about = "The hinge; placed open. metadata/shut is its transform shut; open_deg the turn about y from shut to open."\n')
        w('[node name="Model" parent="%s" instance=ExtResource("%s")]\n' % (name, rid))
    w('[node name="Tills" type="Node3D" parent="."]\n')
    for i, x in enumerate(WINDOWS):
        w('[node name="Till%d" type="Marker3D" parent="Tills"]' % (i + 1))
        w('transform = ' + xf((x, HALL + 1.3, COUNTER_Z - 0.75)))
        w('metadata/window = %d\n' % (i + 1))
    w('[node name="Cash" type="Node3D" parent="."]\n')
    for i, (x, z, yaw) in enumerate(TROLLEYS):
        w('[node name="CashTrolley%d" parent="Cash" instance=ExtResource("bank_cash_trolley")]' % (i + 1))
        w('transform = ' + xf((x, 0.0, z), yaw) + '\n')
    w('[node name="VanBay" type="Marker3D" parent="."]')
    w('transform = ' + xf(BAY, 90.0))
    w('metadata/_about = "Where the armoured van stands, backed up to the dock\'s shutter: its -Z (the van\'s rear) to the shutter."\n')
    w('[node name="Van" parent="VanBay" instance=ExtResource("bank_van")]\n')
    w('[node name="CashMachines" type="Node3D" parent="."]\n')
    for i, x in enumerate(ATMS):
        w('[node name="CashMachine%d" type="Marker3D" parent="CashMachines"]' % (i + 1))
        w('transform = ' + xf((x, 0.0, FRONT + 0.7)) + '\n')
    w('[node name="GuardPost" type="Marker3D" parent="."]')
    w('transform = ' + xf((3.0, HALL, 14.0), 180.0) + '\n')
    w('[node name="Manager" type="Marker3D" parent="."]')
    w('transform = ' + xf((-24.0, HALL, -6.4), 180.0) + '\n')
    w('[node name="Counter" type="Marker3D" parent="."]')
    w('transform = ' + xf((-2.0, HALL, COUNTER_Z + 0.6)) + '\n')
    w('[node name="Lights" type="Node3D" parent="."]\n')
    for name, at, colour, energy, reach in LIGHTS:
        w('[node name="%s" type="OmniLight3D" parent="Lights"]' % name)
        w('transform = ' + xf(at))
        w('light_color = Color(%s, 1)' % colour)
        w('light_energy = %s' % f(energy))
        w('omni_range = %s\n' % f(reach))
    w('[node name="Lamps" type="Node3D" parent="."]\n')
    for i, (x, z) in enumerate(LAMPS):
        w('[node name="Lamp%d" type="Node3D" parent="Lamps"]' % (i + 1))
        w('transform = ' + xf((x, 0, z)))
        w('script = ExtResource("lamp")\n')
    w('[node name="Things" type="Node3D" parent="."]\n')
    for name, thing, yaw, x, y, z in THINGS:
        w('[node name="%s" type="Node3D" parent="Things"]' % name)
        w('transform = ' + xf((x, y, z), yaw))
        w('script = ExtResource("spawn")')
        w('thing = "%s"\n' % thing)
    return "\n".join(s).rstrip() + "\n"


def check(brk):
    fails = []
    text = open(OUT, encoding="utf-8").read()
    if brk == "vault":
        text = text.replace('name="VaultDoor"', 'name="VaultDoorX"')
    if brk == "till":
        text = text.replace('name="Till3"', 'name="TillX"')
    if brk == "cash":
        text = text.replace('name="CashTrolley1"', 'name="Trolley1"')
    if brk == "bay":
        text = text.replace('name="VanBay"', 'name="Bay"')
    names = set(re.findall(r'\[node name="([^"]+)"', text))
    for need in ["VaultDoor", "VaultGate", "VanBay", "GuardPost", "Manager", "Counter"] + ["Till%d" % i for i in range(1, 7)] + \
            ["CashTrolley%d" % i for i in range(1, 5)] + ["CashMachine%d" % i for i in range(1, 5)]:
        if need not in names:
            fails.append("the scene has no node %s (item 325 drives it)" % need)
    for block in re.findall(r'\[node name="Vault(?:Door|Gate)"[^\n]*\n(.*?)\n\n', text, re.S):
        if "metadata/shut" not in block or "metadata/open_deg" not in block:
            fails.append("a vault hinge lacks metadata/shut or open_deg")
    for name in MODEL_NAMES:
        glb = os.path.join(MODELS, name + ".glb")
        if brk == "door" and name == "bank_vault_door":
            glb += ".missing"
        if not os.path.exists(glb):
            fails.append("model %s is not built (python art/build.py bank)" % name)
        elif not os.path.exists(glb + ".import"):
            fails.append("model %s is not imported (no .import beside it)" % name)
    # The vault door, shut, must cover its doorway (z -10.1..-7.9, y 0..2.9 in the wall at x 18..18.7),
    # and open it must leave the doorway clear and keep off the stairs (x 25.8 and on).
    hx, _, hz = VAULT_HINGE
    shut_end = (hx + 2.9 * math.cos(math.radians(90.0)), hz - 2.9 * math.sin(math.radians(90.0)))
    if not (shut_end[1] <= -10.1 and hz >= -7.9):
        fails.append("the vault door shut does not cover the doorway (z %.2f..%.2f)" % (shut_end[1], hz))
    a = math.radians(90.0 + VAULT_OPEN)
    open_end = (hx + 2.9 * math.cos(a), hz - 2.9 * math.sin(a))
    if open_end[0] > 25.6 or open_end[0] < 20.0:
        fails.append("the vault door open reaches (%.1f, %.1f): into the stairs or the doorway" % open_end)
    # The map: one square holds the bank, in the Plat's south-east Towers quarter by the Circle.
    import json
    region = json.load(open(os.path.join(ROOT, "mods", "base", "maps", "region.json"), encoding="utf-8"))
    found = []
    text_map = json.dumps(region)
    if brk == "map":
        text_map = text_map.replace('"base:bank"', '"base:towers"')
    found = text_map.count('"base:bank"')
    if found != 1:
        fails.append("the map holds base:bank %d times, not once" % found)
    for x in fails:
        print("BANKSCENE FAIL: " + x)
    print("BANKSCENE: %s" % ("PASS (the scene's %d nodes, 5 models, the map's square)" % len(names) if not fails else "FAIL (%d)" % len(fails)))
    return 0 if not fails else 1


if __name__ == "__main__":
    brk = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--break=")), "")
    if "--check" in sys.argv:
        sys.exit(check(brk))
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(build())
    print("BANKSCENE: wrote %s" % os.path.relpath(OUT, ROOT))
