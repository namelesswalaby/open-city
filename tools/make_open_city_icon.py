"""Draw the Start menu skyline at 32 pixels, with a two-pixel grid for the buildings."""
from pathlib import Path
import struct
import zlib


PALETTE = {
    " ": "00000000", "#": "000000ff", ".": "ffffffff", "+": "c0c0c0ff",
    "-": "808080ff", "b": "000080ff", "s": "00ffffff", "y": "fad75aff",
    "r": "ff5050ff",
}

SKYLINE = [
    "ssssssssssss",
    "sssssssssyys",
    "sssssbsssyys",
    "ssssbbbsssss",
    "ssssbybsssss",
    "sbbbsbbssbss",
    "sbybbybsbbbs",
    "sbbbbbbbbybs",
    "sbybbybybbbs",
    "sbbbbbbbbybs",
    "bbbbbbbbbbbb",
]


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def main():
    rows = [" " * 32] * 2
    rows += ["  " + "#" * 28 + "  ", "  #" + "." * 25 + "-#  "]
    rows += ["  #.+" + "b" * 22 + "+-#  "]
    rows += ["  #.+" + "b" * 17 + ".rrr." + "+-#  "] * 2
    rows += ["  #." + "+" * 24 + "-#  "]
    for line in SKYLINE:
        pixels = "".join(color * 2 for color in line)
        rows += ["  #." + pixels + "-#  "] * 2
    rows += ["  #" + "-" * 26 + "#  ", "  " + "#" * 28 + "  "]
    assert len(rows) == 32 and all(len(row) == 32 for row in rows)
    colors = {key: bytes.fromhex(value) for key, value in PALETTE.items()}
    data = b"".join(b"\0" + b"".join(colors[pixel] for pixel in row) for row in rows)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 32, 32, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(data, 0)) + chunk(b"IEND", b"")
    path = Path(__file__).resolve().parents[1] / "mods/base/ui/icons/open_city.png"
    path.write_bytes(png)
    print("Wrote mods/base/ui/icons/open_city.png")


if __name__ == "__main__":
    main()
