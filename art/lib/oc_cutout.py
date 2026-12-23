"""A see-through painted face (bars, lattice, wire), for the painted pieces.

    c = Cutout(png, mw, mh, px, draw)     # draw(region) paints in metres and returns the mask of what is solid
    c.quad(t, [4 corners as seen: bottom left, bottom right, top right, top left], [the same in metres on the picture])

The faces are their own material, "painted_cutout": both sides drawn, holes cut at half alpha (glTF alphaMode MASK,
which the game's glTF reader turns into alpha scissor). One face therefore serves both ways: two triangles.
"""
import struct
import zlib

import numpy as np

import oc_painter as op

ROLE = "painted_cutout"


def _png(path, rgba):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    h, w = rgba.shape[:2]
    raw = b"".join(b"\0" + rgba[y].tobytes() for y in range(h))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


class Cutout:
    def __init__(self, png, mw, mh, px, draw, base="#2a3036", seed=5):
        w, h = max(8, int(round(mw * px / 4.0)) * 4), max(8, int(round(mh * px / 4.0)) * 4)
        ss = 2
        sheet = op.Sheet(w, h, ss=ss, seed=seed, base=base)
        r = sheet.place(w, h, mw, mh, name="cutout")
        mask = np.broadcast_to(np.clip(draw(r), 0, 1), (h * ss, w * ss))
        colour = r.px.reshape(h, ss, w, ss, 3).mean(axis=(1, 3))
        alpha = mask.reshape(h, ss, w, ss).mean(axis=(1, 3))
        rgba = np.dstack([colour, (alpha >= 0.4).astype(np.float32)])
        _png(png, np.clip(rgba * 255 + 0.5, 0, 255).astype(np.uint8))
        self.png, self.mw, self.mh = png, mw, mh

    def material(self):
        import bpy
        m = bpy.data.materials.get(ROLE)
        if m:
            return m
        m = bpy.data.materials.new(ROLE)
        m.use_nodes = True
        m.use_backface_culling = False
        t = m.node_tree
        b = t.nodes.get("Principled BSDF")
        b.inputs["Roughness"].default_value = 0.9
        b.inputs["Metallic"].default_value = 0.0
        i = t.nodes.new("ShaderNodeTexImage")
        i.image = bpy.data.images.load(self.png, check_existing=True)
        cut = t.nodes.new("ShaderNodeMath")
        cut.operation = "ROUND"                                  # the exporter reads this as alphaMode MASK, cutoff 0.5
        t.links.new(i.outputs["Color"], b.inputs["Base Color"])
        t.links.new(i.outputs["Alpha"], cut.inputs[0])
        t.links.new(cut.outputs[0], b.inputs["Alpha"])
        return m

    def quad(self, t, pts, at, light=0.95):
        """Call after the sheet is packed (inside model(t, ...) it is)."""
        self.material()
        W, H = t.k.sheet.w, t.k.sheet.h
        uv = [(a / self.mw * W, (1 - b / self.mh) * H) for a, b in at]
        t.k.quad_uv(list(pts), uv, role=ROLE)
        v = light * (0.86 if t.indoors else 1.0)
        t.k.colours.append([np.clip(np.array([v ** 0.9, v, v ** 1.07]), 0, 1)] * 4)
