"""Names the radio's files so they can be played outside the game, in order.

For every station folder in any mod's radio/ folder that has a station.json this:
  - writes tags into each .ogg it lists (title, artist, album = the station's name, track
    number in the station's order), so a player such as VLC shows what is playing;
  - writes <station>.m3u8 beside them: a playlist in the station's order. Open it in a
    player, or drag it in.

Run:  python tools/radio_tags.py                 every station
      python tools/radio_tags.py claude_radio    one of them
      python tools/radio_tags.py check           change nothing; say what each file holds

The game does not read the tags or the playlist (it reads station.json), so this changes
nothing about how the radio plays. It needs only Python: an Ogg Vorbis file keeps its tags
in its second header packet, and this rewrites that packet and nothing of the sound.
tools/make_claude_radio.py runs it after it writes that station; after tools/make_radio.py
run it yourself. A tag is plain text you can change by editing station.json and running
this again.
"""
import json, os, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RADIO = os.path.join(ROOT, "mods", "base", "radio")
VENDOR_NOTE = "Open City (made by its own tools; see tools/make_radio.py)"

_table = []
for _i in range(256):
    _r = _i << 24
    for _ in range(8):
        _r = ((_r << 1) ^ 0x04C11DB7) & 0xFFFFFFFF if _r & 0x80000000 else (_r << 1) & 0xFFFFFFFF
    _table.append(_r)


def crc(data):
    """The checksum an Ogg page carries (not the zip one: no reflection, starts at 0)."""
    c = 0
    for b in data:
        c = ((c << 8) & 0xFFFFFFFF) ^ _table[(c >> 24) ^ b]
    return c


def pages(data):
    """Every page of the file as (start, length, header type, granule, sequence number, lacing, body)."""
    out, at = [], 0
    while at < len(data):
        if data[at:at + 4] != b"OggS":
            raise ValueError("not an Ogg page at byte %d" % at)
        kind, granule, serial, seq, _, nseg = struct.unpack_from("<BqIIIB", data, at + 5)
        lacing = data[at + 27:at + 27 + nseg]
        size = sum(lacing)
        out.append({"at": at, "len": 27 + nseg + size, "kind": kind, "granule": granule, "serial": serial, "seq": seq,
                    "lacing": lacing, "body": data[at + 27 + nseg:at + 27 + nseg + size]})
        at += 27 + nseg + size
    return out


def page(serial, seq, kind, granule, lacing, body):
    head = b"OggS" + struct.pack("<BBqIIIB", 0, kind, granule, serial, seq, 0, len(lacing)) + bytes(lacing)
    whole = head + body
    return whole[:22] + struct.pack("<I", crc(whole)) + whole[26:]


def read(path):
    """(the file's bytes, its pages, the three header packets, how many pages they take)."""
    with open(path, "rb") as f:
        data = f.read()
    pp = pages(data)
    packets, part, used = [], b"", 0
    for i, p in enumerate(pp):
        at = 0
        for n in p["lacing"]:
            part += p["body"][at:at + n]
            at += n
            if n < 255:
                packets.append(part)
                part = b""
        if len(packets) >= 3:
            if len(packets) != 3 or part:
                raise ValueError("%s: sound starts on a header page; not a file this tool can tag" % path)
            used = i + 1
            break
    if len(packets) < 3 or packets[0][:7] != b"\x01vorbis" or packets[1][:7] != b"\x03vorbis" or packets[2][:7] != b"\x05vorbis":
        raise ValueError("%s: not an Ogg Vorbis file" % path)
    return data, pp, packets, used


def tags_of(packet):
    """The comment packet as (vendor, [(KEY, value)])."""
    n = struct.unpack_from("<I", packet, 7)[0]
    vendor = packet[11:11 + n].decode("utf-8", "replace")
    at = 11 + n
    count = struct.unpack_from("<I", packet, at)[0]
    at += 4
    found = []
    for _ in range(count):
        n = struct.unpack_from("<I", packet, at)[0]
        key, _, value = packet[at + 4:at + 4 + n].decode("utf-8", "replace").partition("=")
        found.append((key.upper(), value))
        at += 4 + n
    return vendor, found


def seconds(pp, packets):
    rate = struct.unpack_from("<I", packets[0], 12)[0]
    return max(p["granule"] for p in pp) / float(rate)


def write(path, tags):
    """Puts these tags in the file in place of whatever it had. True if the file changed."""
    data, pp, packets, used = read(path)
    vendor, had = tags_of(packets[1])
    if had == tags:
        return False
    v = vendor.encode("utf-8")
    comment = b"\x03vorbis" + struct.pack("<I", len(v)) + v + struct.pack("<I", len(tags))
    for key, value in tags:
        line = ("%s=%s" % (key, value)).encode("utf-8")
        comment += struct.pack("<I", len(line)) + line
    comment += b"\x01"
    lacing, body = [], b""
    for packet in (comment, packets[2]):
        lacing += [255] * (len(packet) // 255) + [len(packet) % 255]
        body += packet
    serial = pp[0]["serial"]
    out = [data[:pp[0]["len"]]]                          # the first page (what kind of sound it is) stays as it is
    seq, at, first = 1, 0, True
    while lacing:
        take, lacing = lacing[:255], lacing[255:]
        size = sum(take)
        # a page that starts in the middle of a packet says so
        out.append(page(serial, seq, 0 if first or carried_end else 1, 0, take, body[at:at + size]))
        carried_end = take[-1] < 255
        first = False
        at += size
        seq += 1
    shift = seq - used
    for p in pp[used:]:
        raw = data[p["at"]:p["at"] + p["len"]]
        if shift:                                        # the header took more or fewer pages: number the rest again
            raw = page(serial, p["seq"] + shift, p["kind"], p["granule"], p["lacing"], p["body"])
        out.append(raw)
    with open(path, "wb") as f:
        f.write(b"".join(out))
    return True


def station(folder, check, radio=RADIO):
    here = os.path.join(radio, folder)
    with open(os.path.join(here, "station.json"), encoding="utf-8") as f:
        info = json.load(f)
    name = info.get("name", folder)
    listed = [t for t in info.get("tracks", []) if os.path.exists(os.path.join(here, t["file"]))]
    lines = ["#EXTM3U", "#PLAYLIST:%s" % name]
    changed = total = 0
    for i, t in enumerate(listed):
        path = os.path.join(here, t["file"])
        title = t.get("title", os.path.splitext(t["file"])[0].replace("_", " ").title())
        if i + 1 < len(listed) and t["file"].startswith("host_"):          # a host's line is named for the song it leads into
            title = "%s (before %s)" % (title, listed[i + 1].get("title", "the next song"))
        by = t.get("by", name)
        if not t["file"].lower().endswith(".ogg"):
            lines += ["#EXTINF:-1,%s - %s" % (by, title), t["file"]]
            continue
        tags = [("TITLE", title), ("ARTIST", by), ("ALBUM", name), ("TRACKNUMBER", str(i + 1)), ("TRACKTOTAL", str(len(listed))),
                ("COMMENT", VENDOR_NOTE)]
        if check:
            _, pp, packets, _ = read(path)
            print("TAGS %s/%s: %s" % (folder, t["file"], "; ".join("%s=%s" % kv for kv in tags_of(packets[1])[1]) or "none"))
        elif write(path, tags):
            changed += 1
        _, pp, packets, _ = read(path)
        length = seconds(pp, packets)
        total += length
        lines += ["#EXTINF:%d,%s - %s" % (round(length), by, title), t["file"]]
    if not check:
        with open(os.path.join(here, folder + ".m3u8"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")
    print("TAGS %s: %d files in order, %.1f minutes, %d files %s, playlist %s.m3u8" % (
        folder, len(listed), total / 60.0, changed, "would be looked at" if check else "retagged", folder))
    return len(listed)


def main(args):
    check = "check" in args
    wanted = [a for a in args if a != "check"]
    mods = os.path.join(ROOT, "mods")
    folders = sorted((os.path.join(mods, m, "radio"), d) for m in os.listdir(mods) if os.path.isdir(os.path.join(mods, m, "radio"))
                     for d in os.listdir(os.path.join(mods, m, "radio"))
                     if os.path.exists(os.path.join(mods, m, "radio", d, "station.json")) and (not wanted or d in wanted))
    done = sum(station(d, check, radio) for radio, d in folders)
    print("TAGS: %s, %d stations, %d files" % ("PASS" if folders and done else "FAIL (nothing found)", len(folders), done))
    return 0 if folders and done else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
