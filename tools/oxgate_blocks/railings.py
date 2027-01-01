"""Guard boxes in model coordinates, attached to the piece that the city stands."""
import math
import re


def signal_tower():
    # Follow the ramp from the foot to the landing, with the bottom just below the tread.
    length = math.hypot(4.05, 3.50)
    c, s = 4.05 / length, 3.50 / length
    for z in (-3.45, -2.25):
        yield (length, 1.04, .10), (c, s, 0, -s, c, 0, 0, 0, 1, -.325, 2.27, z)
    yield (1.55, 1.04, .10), (1, 0, 0, 0, 1, 0, 0, 0, 1, 2.475, 4.02, -3.45)
    yield (.10, 1.04, 1.36), (1, 0, 0, 0, 1, 0, 0, 0, 1, 3.20, 4.02, -2.79)


def bandstand():
    # The curb below each stair rail is already solid.
    for x in (-1.56, 1.56):
        yield (.10, .92, 1.54), (1, 0, 0, 0, 1, 0, 0, 0, 1, x, 1.32, 4.55)


def water_tower():
    # Keep the full walking width. Place the inside faces at the deck's outside edge.
    radius = 5.03
    half = math.pi / 16
    for i in range(16):
        angle = (2 * i + 1) * half
        c, s = math.cos(angle), math.sin(angle)
        offset = radius * math.cos(half) + .03
        yield (.06, 1.16, 2 * radius * math.sin(half) + .04), (
            c, 0, s, 0, 1, 0, -s, 0, c, c * offset, 18.84, s * offset)


def gallery():
    for z in (-4.45, .45):
        yield (26.2, 1.08, .10), (1, 0, 0, 0, 1, 0, 0, 0, 1, -22.1, 29.45, z)


def garden_flats():
    for x in (-30.2, -17.8, -6.2, 6.2, 17.8, 30.2):
        for y in (3.54, 6.54):
            yield (4.2, 1.08, .08), (1, 0, 0, 0, 1, 0, 0, 0, 1, x, y + .52, 6.93)
            for side in (-1, 1):
                yield (.08, 1.08, 1.33), (1, 0, 0, 0, 1, 0, 0, 0, 1, x + side * 2.06, y + .52, 6.265)


def motel():
    length = math.hypot(4.8, 3.1)
    c, s = 4.8 / length, 3.1 / length
    for x, slope in ((-18.4, s), (26.8, -s)):
        yield (length, 1.08, .10), (c, slope, 0, -slope, c, 0, 0, 0, 1, x, 2.13, 5.86)


def add_guards(text):
    for name, shapes in (("kit_bandstand_painted", bandstand), ("kit_water_tower_painted", water_tower),
                         ("kit_garden_flats_b_painted", garden_flats), ("kit_motor_court_painted", motel),
                         ("oxgate_grain_elevator_painted", gallery), ("oxgate_signal_tower_painted", signal_tower)):
        text = add_rails(text, name, shapes())
    return text


def add_rails(text, model, shapes):
    """Keep the extra shapes under the model, so they share its turn and ground lift."""
    match = re.search(r'\[node name="([^"]+)" parent="([^"]+)" instance=ExtResource\("' + model + r'"\)\]', text)
    if not match:
        return text
    parent = match[2] + "/" + match[1]
    resources = []
    nodes = [f'[node name="Rails" type="StaticBody3D" parent="{parent}"]']
    for i, (size, transform) in enumerate(shapes):
        key = f"Rail{i}"
        dims = ", ".join(f"{v:.6g}" for v in size)
        basis = ", ".join(f"{v:.6g}" for v in transform)
        resources.append(f'[sub_resource type="BoxShape3D" id="{key}"]\nsize = Vector3({dims})')
        nodes.append(f'[node name="{key}" type="CollisionShape3D" parent="{parent}/Rails"]\n'
                     f'transform = Transform3D({basis})\nshape = SubResource("{key}")')
    at = text.index("[node ")
    return text[:at] + "\n\n".join(resources) + "\n\n" + text[at:].rstrip() + "\n\n" + "\n\n".join(nodes) + "\n"
