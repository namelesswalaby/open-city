"""Development tool: builds comparison pictures from two screenshot folders.

    python tools/make_compare.py clip  .test/clip_plain  .test/clip_retro  .test/compare/wobble.gif
    python tools/make_compare.py stills .test/shots_plain .test/shots_retro .test/compare 02_street 11_night_street

"clip" joins two runs of frames (f00.png ...) side by side into one looping GIF.
"stills" joins same-named pictures side by side, one PNG per name.
Needs Pillow (pip install pillow).
"""
import os
import sys
from PIL import Image, ImageDraw


def side_by_side(a, b, labels=("clean", "old-console")):
    out = Image.new("RGB", (a.width + b.width + 6, a.height), (0, 0, 0))
    out.paste(a, (0, 0))
    out.paste(b, (a.width + 6, 0))
    draw = ImageDraw.Draw(out)
    for x, text in ((8, labels[0]), (a.width + 14, labels[1])):
        draw.rectangle((x - 4, 4, x + 8 * len(text) + 4, 22), fill=(0, 0, 0))
        draw.text((x, 7), text, fill=(255, 255, 255))
    return out


def main():
    kind, left, right, out = sys.argv[1:5]
    if kind == "clip":
        names = sorted(n for n in os.listdir(left) if n.startswith("f") and n.endswith(".png"))
        frames = []
        for n in names:
            a = Image.open(os.path.join(left, n)).convert("RGB")
            b = Image.open(os.path.join(right, n)).convert("RGB")
            # Crop the middle so the clip stays small but the dots stay full size.
            box = (a.width // 4, a.height // 4, a.width * 3 // 4, a.height * 3 // 4)
            frames.append(side_by_side(a.crop(box), b.crop(box)))
        frames += frames[-2:0:-1]            # there and back, so the loop has no jump
        os.makedirs(os.path.dirname(out), exist_ok=True)
        frames[0].save(out, save_all=True, append_images=frames[1:], duration=70, loop=0)
        print("wrote", out, len(frames), "frames")
    else:
        os.makedirs(out, exist_ok=True)
        for name in sys.argv[5:]:
            a = Image.open(os.path.join(left, name + ".png")).convert("RGB")
            b = Image.open(os.path.join(right, name + ".png")).convert("RGB")
            side_by_side(a, b).save(os.path.join(out, name + ".png"))
            print("wrote", name)


main()
