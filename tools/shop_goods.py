#!/usr/bin/env python3
"""Read placed shop displays without starting the game. The in-game --shopgoods
also resolves signs drawn at runtime. --break=wrong and --break=default must fail.
"""
import argparse
import json
from functools import lru_cache
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / "mods/base"
RULES = json.loads((ROOT / "tools/shop_goods.json").read_text(encoding="utf-8"))


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def cells(name):
    town = read(BASE / "maps" / (name + ".json"))
    grid = town["grid"]
    x, z = grid["origin"]
    placed = {}
    for j, row in enumerate(grid["rows"]):
        for i, letter in enumerate(row):
            if letter in town["legend"]:
                placed[x + i, z + j] = town["legend"][letter]
    for cell in town.get("cells", []):
        placed[tuple(cell["at"])] = cell["block"]
    return placed


def sign_kind(sign):
    if sign in RULES["signs"]:
        return RULES["signs"][sign]
    for kind, words in RULES["words"].items():
        if any(word in sign.lower() for word in words):
            return kind
    return "service" if sign else "unmarked"


def display(model):
    kit = model.removeprefix("kit_shopfront_")
    if kit not in RULES["models"]:
        kit = kit.split("_painted")[0].removesuffix("_k")
        if kit not in RULES["models"]:
            kit = kit.removesuffix("_20").removesuffix("_25")
    return RULES["models"].get(kit, ["default", "generic display (" + model + ")"])


def scene_shops(path):
    text = path.read_text(encoding="utf-8")
    models = {key: model for model, key in re.findall(
        r'path="res://mods/base/models/([^"]+)\.glb" id="([^"]+)"', text)}
    nodes = []
    offers = {}
    for section in text.split("[node ")[1:]:
        head = section.splitlines()[0]
        node = re.search(r'name="([^"]+)"', head)[1]
        instance = re.search(r'instance=ExtResource\("([^"]+)"', head)
        if instance and instance[1] in models:
            nodes.append((node, models[instance[1]], section))
        if 'groups=["guitar_places"]' in head:
            parent = re.search(r'parent="Buildings/([^"]+)"', head)
            offer = re.search(r'metadata/offer = "([^"]+)"', section)
            if parent and offer:
                guitar = re.search(r'metadata/guitar = "([^"]+)"', section)[1]
                offers[parent[1]] = read(BASE / "guitars" / (guitar + ".json"))["offers"][offer[1]]
    for node, model, section in nodes:
        for sign, goods, label in RULES["fixed"].get(model.split("_painted")[0], []):
            yield node, sign, [goods, label]
        if not model.startswith(("kit_shopfront_", "kit_strip_mall_unit")):
            continue
        sign = re.search(r'metadata/about = "([^"]+)"', section)
        stock = display(model)
        if node in offers:
            offer = offers[node]
            label = offer["label"].replace("%s", "$%d" % offer.get("price", 0))
            stock = [offer["goods"], label]
        if "metadata/walk_in = true" not in section:
            stock = ["none", "closed frontage"]
        yield node, sign[1] if sign else "", stock


@lru_cache(None)
def shops(block):
    path = BASE / "blocks" / block.removeprefix("base:")
    if path.with_suffix(".tscn").exists():
        return list(scene_shops(path.with_suffix(".tscn")))
    rows = []
    if path.with_suffix(".json").exists():
        for building in read(path.with_suffix(".json")).get("buildings", []):
            if building.get("front") != "shop":
                continue
            # Only the game can choose the operator and sign for these boxes.
            label = "counter and furnishings only" if building.get("enterable") else "closed frontage"
            rows.append((building["id"], "", ["none", label]))
    return rows


def check(name, fault):
    count = failures = 0
    injected = False
    for (x, z), block in cells(name).items():
        for node, sign, stock in shops(block):
            count += 1
            kind = sign_kind(sign)
            if fault and not injected and kind == "guitar shop":
                stock = ["food", "bread"] if fault == "wrong" else ["default", "default list"]
                injected = True
            allowed = RULES["kinds"].get(kind, [])
            ok = stock[0] != "default" and (stock[0] == "none" or stock[0] in allowed)
            failures += not ok
            print("SHOPGOODS", "pass" if ok else "FAIL", "|", block, f"({x},{z})", node,
                  "|", sign, "|", kind, "|", stock[1], "|", ", ".join(allowed))
    if not count or (fault and not injected):
        failures += 1
    print(f"SHOPGOODS: {'FAIL' if failures else 'PASS'} base:{name} ({count} shops, {failures} faults)")
    return failures


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--map", choices=["region", "city"], required=True)
    parser.add_argument("--break", dest="fault", choices=["wrong", "default"])
    args = parser.parse_args()
    raise SystemExit(int(bool(check(args.map, args.fault))))
