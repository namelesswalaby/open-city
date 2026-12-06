"""Checks the skateboard's files: the model, its looks, its sounds and its data file.

Run:  python tools/check_skateboard.py              (ends SKATEBOARD: PASS or FAIL)
      python tools/check_skateboard.py pictures     (also renders each look to .test/skateboard/)

It runs itself inside Blender (as tools/make_skateboard_sounds.py does), which reads the
.glb with its glTF importer and decodes the .ogg files. What it checks:
  * mods/base/props/skateboard.json parses, and every file it names exists;
  * the model loads, has its parts (deck, two trucks, four wheels) and the two foot
    markers, and the markers stand where the data file says (to 5 mm);
  * it is skateboard-sized: 0.70-0.90 m long, 0.18-0.25 m wide, 0.08-0.16 m high, and
    measured as the game measures a prop (each part by its place in its parent only) it
    comes out the same size;
  * there are at least two looks, and every role a look colours is a material in the model;
  * each sound decodes, is not silent (peak over -20 dBFS, RMS over -45) and does not clip
    (peak at most -0.5 dBFS); the roll loop is 2.000 s (to 1 ms) and its end meets its
    start: the step from the last sample to the first is no bigger than the file's own
    99th-percentile step, and the top-end energy of the 1 ms across the seam is no more
    than the loop's own 99th percentile (a click is a burst of top end).
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "mods", "base", "props", "skateboard.json")
MOD = os.path.join(ROOT, "mods", "base")

try:
    import aud
    import bpy
    import numpy as np
    INSIDE = True
except ImportError:
    INSIDE = False

failures = []


def check(what, ok, detail=""):
    print("SKATECHECK %s %s%s" % ("ok  " if ok else "FAIL", what, (": " + detail) if detail else ""))
    if not ok:
        failures.append(what)
    return ok


def game_to_blender(p):
    """The game's (x, y up, z: the nose is +z) back to Blender's (x, y, z up; the nose is -Y)."""
    return (p[0], -p[2], p[1])


def check_model(d):
    path = os.path.join(MOD, d.get("model", ""))
    if not check("model file exists", os.path.isfile(path), d.get("model", "")):
        return None
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bpy.ops.import_scene.gltf(filepath=path)
    except Exception as e:          # noqa: BLE001 (any failure to read is the finding)
        check("model loads", False, str(e))
        return None
    objs = {o.name: o for o in bpy.data.objects}
    check("model loads", len(objs) > 0, "%d objects" % len(objs))
    for name in ["deck"] + list(d.get("trucks", [])) + list(d.get("wheels", [])):
        check("part %s" % name, name in objs and objs[name].type == "MESH")
    bpy.context.view_layer.update()
    for key in ("front", "back"):
        foot = d.get("feet", {}).get(key, {})
        name = foot.get("marker", "")
        o = objs.get(name)
        if check("marker %s (feet.%s)" % (name, key), o is not None and o.type == "EMPTY"):
            at = o.matrix_world.translation
            want = game_to_blender(foot.get("pos", [9, 9, 9]))
            off = math.dist(tuple(at), want)
            check("marker %s where the data file says" % name, off <= 0.005, "%.4f m off" % off)
    corners = [o.matrix_world @ v.co for o in objs.values() if o.type == "MESH" for v in o.data.vertices]
    lo = [min(c[i] for c in corners) for i in range(3)]
    hi = [max(c[i] for c in corners) for i in range(3)]
    w, l, h = (hi[i] - lo[i] for i in range(3))
    check("length 0.70-0.90 m", 0.70 <= l <= 0.90, "%.3f" % l)
    check("width 0.18-0.25 m", 0.18 <= w <= 0.25, "%.3f" % w)
    check("height 0.08-0.16 m", 0.08 <= h <= 0.16, "%.3f" % h)
    check("rests on the ground", abs(lo[2]) <= 0.002, "lowest point %.4f m" % lo[2])
    # The game measures a prop's model as core/prop.gd's _bounds does: each mesh by its own
    # place in its parent only. Measure it that way too: it must come out the same.
    local = [o.matrix_basis @ v.co for o in objs.values() if o.type == "MESH" for v in o.data.vertices]
    llo = [min(c[i] for c in local) for i in range(3)]
    lhi = [max(c[i] for c in local) for i in range(3)]
    worst = max(max(abs(llo[i] - lo[i]), abs(lhi[i] - hi[i])) for i in range(3))
    check("the game's one-level measure gives the same box", worst <= 0.002, "out by %.3f m" % worst)
    size = d.get("size", [0, 0, 0])
    check("data size matches the model", abs(size[0] - w) <= 0.01 and abs(size[1] - h) <= 0.01 and abs(size[2] - l) <= 0.01,
          "data %s, model %.3f %.3f %.3f" % (size, w, h, l))
    roles = {m.name for m in bpy.data.materials}
    looks = d.get("looks", {})
    check("at least two looks", len(looks) >= 2, ", ".join(looks))
    for look, colours in looks.items():
        missing = [r for r in colours if r not in roles]
        bad = [c for c in colours.values() if not (isinstance(c, str) and len(c) == 7 and c.startswith("#"))]
        check("look %s colours roles the model has" % look, not missing and not bad, "missing %s, bad %s" % (missing, bad) if missing or bad else ", ".join(colours))
    return roles


def decode(path):
    snd = aud.Sound(path)
    rate = snd.specs[0]
    x = np.asarray(snd.data(), dtype=np.float64)
    return (x.mean(axis=1) if x.ndim == 2 else x), rate


def check_sounds(d):
    s = d.get("sounds", {})
    for key, loop in (("roll", True), ("land", False)):
        rel = s.get(key, "")
        path = os.path.join(MOD, rel)
        if not check("sound %s exists" % key, bool(rel) and os.path.isfile(path), rel):
            continue
        try:
            x, rate = decode(path)
        except Exception as e:          # noqa: BLE001
            check("sound %s decodes" % key, False, str(e))
            continue
        check("sound %s decodes" % key, len(x) > 0, "%d samples at %d Hz" % (len(x), rate))
        if len(x) == 0:
            continue
        peak = 20 * math.log10(float(np.abs(x).max()) + 1e-12)
        rms = 10 * math.log10(float((x ** 2).mean()) + 1e-12)
        check("sound %s not silent" % key, peak > -20 and rms > -45, "peak %.1f dBFS, RMS %.1f dBFS" % (peak, rms))
        check("sound %s does not clip" % key, peak <= -0.5, "peak %.2f dBFS" % peak)
        if loop:
            seconds = len(x) / rate
            check("sound %s loop is 2.000 s" % key, abs(seconds - 2.0) <= 0.001, "%.4f s" % seconds)
            steps = np.abs(np.diff(x))
            p99 = float(np.percentile(steps, 99))
            seam = abs(float(x[0] - x[-1]))
            check("sound %s seam step no bigger than the 99th-percentile step" % key, seam <= p99, "seam %.4f, p99 %.4f" % (seam, p99))
            # A click is a burst of top end. Turn the loop round so the seam is in its middle,
            # then compare the bright energy (first differences) of the 1 ms at the seam with
            # the same measure across the rest of the loop: a click stands far above it.
            y = np.diff(np.roll(x, len(x) // 2))
            k = max(1, int(0.001 * rate))
            energy = np.convolve(y ** 2, np.ones(k) / k, mode="valid")
            seam_e = float(energy[len(x) // 2 - k // 2 - 1])
            p99e = float(np.percentile(energy, 99))
            check("sound %s no burst of top end at the seam" % key, seam_e <= p99e,
                  "seam %.1f dB, the loop's 99th percentile %.1f dB" % (10 * math.log10(seam_e + 1e-15), 10 * math.log10(p99e + 1e-15)))


def pictures(d):
    """The model in each look, from below and to one side (the graphic shows) and from above."""
    out = os.path.join(ROOT, ".test", "skateboard")
    os.makedirs(out, exist_ok=True)
    import mathutils
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.display.shading.light = "STUDIO"
    scene.display.shading.color_type = "MATERIAL"
    scene.display.shading.show_object_outline = True
    scene.render.resolution_x, scene.render.resolution_y = 800, 450
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.35, 0.37, 0.4)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 50
    scene.collection.objects.link(cam)
    scene.camera = cam
    centre = mathutils.Vector((0, 0, 0.06))
    for look, colours in d.get("looks", {}).items():
        for name, hexc in colours.items():
            m = bpy.data.materials.get(name)
            if m:
                rgb = [int(hexc[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
                lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
                m.diffuse_color = (lin[0], lin[1], lin[2], 1.0)
        for view, turn, lift in (("under", 120, -35), ("over", 30, 35)):
            a, e = math.radians(turn), math.radians(lift)
            cam.location = centre + mathutils.Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 1.5
            cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
            scene.render.filepath = os.path.join(out, "look_%s_%s.png" % (look, view))
            bpy.ops.render.render(write_still=True)
    print("SKATECHECK pictures in %s" % out)


def main():
    try:
        with open(DATA, encoding="utf-8") as f:
            d = json.load(f)
        check("data file parses", isinstance(d, dict), os.path.relpath(DATA, ROOT))
    except Exception as e:          # noqa: BLE001
        check("data file parses", False, str(e))
        d = {}
    if d:
        check_model(d)
        check_sounds(d)
        if "pictures" in sys.argv:
            pictures(d)
    print("SKATEBOARD: %s%s" % ("FAIL" if failures else "PASS", (" (" + "; ".join(failures) + ")") if failures else ""))
    sys.stdout.flush()
    if failures:
        sys.exit(1)


if __name__ == "__main__":
    if INSIDE:
        main()
    else:
        sys.path.insert(0, HERE)
        from make_skateboard_sounds import launch
        sys.exit(launch(__file__, "SKATE"))
