"""Development tool (perf/overnight): Godot's own script profiler, without the editor.

Godot sends what each script function cost a frame to a debugger it is connected to. This stands in for
the editor's debugger: it listens, turns the "servers" profiler on, and adds up every function's own time
(self) and its time with what it calls (total) over the run. Start it, then start the game with
`--remote-debug tcp://127.0.0.1:PORT` and any tour, e.g.

    python tools/prof_listen.py --port 6077 --out prof.txt --skip 30 &
    godot --headless --path . --remote-debug tcp://127.0.0.1:6077 -- --host --stepcost --stepcost-at=downtown

--skip S leaves out the first S seconds of frames (the loading). The table is written when the game
goes: ms a frame, self and total, the calls a frame, and the function as path:line:name. Measures only.
If the game stops at a script error the debugger is told to carry on, so the run is not held.
"""
import argparse
import socket
import struct
import sys
import time

FLAG_64 = 1 << 16


class Reader:
    def __init__(self, b):
        self.b = b
        self.i = 0

    def u32(self):
        v = struct.unpack_from("<I", self.b, self.i)[0]
        self.i += 4
        return v

    def i32(self):
        v = struct.unpack_from("<i", self.b, self.i)[0]
        self.i += 4
        return v

    def take(self, n):
        v = self.b[self.i:self.i + n]
        self.i += n
        return v

    def string(self):
        n = self.u32()
        s = self.take(n).decode("utf-8", "replace")
        self.i += (4 - n % 4) % 4
        return s

    def variant(self):
        h = self.u32()
        t = h & 0xFF
        f64 = bool(h & FLAG_64)
        if t == 0:
            return None
        if t == 1:
            return self.u32() != 0
        if t == 2:
            if f64:
                v = struct.unpack_from("<q", self.b, self.i)[0]
                self.i += 8
                return v
            return self.i32()
        if t == 3:
            if f64:
                v = struct.unpack_from("<d", self.b, self.i)[0]
                self.i += 8
                return v
            v = struct.unpack_from("<f", self.b, self.i)[0]
            self.i += 4
            return v
        if t in (4, 21, 22):     # String, StringName, NodePath (as a string, new format)
            if t == 22:
                raise ValueError("nodepath")
            return self.string()
        if t in (5, 6):
            self.i += 16 if f64 and t == 5 else 8
            return None
        if t in (9, 10):
            self.i += 24 if f64 and t == 9 else 12
            return None
        if t == 20:
            self.i += 16
            return None
        if t == 28:              # Array (possibly typed: the element type is in the header's bits)
            kind = (h >> 16) & 0x3
            if kind == 1:
                self.u32()       # builtin element type
            elif kind == 2:
                self.string()    # class name
            elif kind == 3:
                self.string()    # script path
            n = self.u32() & 0x7FFFFFFF
            return [self.variant() for _ in range(n)]
        if t == 27:
            n = self.u32() & 0x7FFFFFFF
            kind_k = (h >> 16) & 0x3
            kind_v = (h >> 18) & 0x3
            for kind in (kind_k, kind_v):
                if kind == 1:
                    self.u32()
                elif kind in (2, 3):
                    self.string()
            d = {}
            for _ in range(n):
                k = self.variant()
                d[k if not isinstance(k, list) else str(k)] = self.variant()
            return d
        if t == 29:
            n = self.u32()
            v = self.take(n)
            self.i += (4 - n % 4) % 4
            return v
        if t == 30:
            n = self.u32()
            return list(struct.unpack_from("<%di" % n, self.take(4 * n)))
        if t == 31:
            n = self.u32()
            return list(struct.unpack_from("<%dq" % n, self.take(8 * n)))
        if t == 32:
            n = self.u32()
            return list(struct.unpack_from("<%df" % n, self.take(4 * n)))
        if t == 33:
            n = self.u32()
            return list(struct.unpack_from("<%dd" % n, self.take(8 * n)))
        if t == 34:
            n = self.u32()
            return [self.string() for _ in range(n)]
        raise ValueError("type %d" % t)


def encode_string(s):
    b = s.encode("utf-8")
    return struct.pack("<I", len(b)) + b + b"\0" * ((4 - len(b) % 4) % 4)


def encode(v):
    if v is None:
        return struct.pack("<I", 0)
    if isinstance(v, bool):
        return struct.pack("<II", 1, int(v))
    if isinstance(v, int):
        return struct.pack("<I", 2 | FLAG_64) + struct.pack("<q", v)
    if isinstance(v, str):
        return struct.pack("<I", 4) + encode_string(v)
    if isinstance(v, list):
        return struct.pack("<II", 28, len(v)) + b"".join(encode(x) for x in v)
    raise ValueError(v)


def send(conn, msg, args):
    body = encode([msg, 1, args])
    conn.sendall(struct.pack("<I", len(body)) + body)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=6077)
    ap.add_argument("--out", default="")
    ap.add_argument("--skip", type=float, default=0.0)
    ap.add_argument("--top", type=int, default=60)
    ap.add_argument("--dump", action="store_true")
    a = ap.parse_args()
    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", a.port))
    srv.listen(1)
    print("PROFLISTEN: waiting on", a.port, flush=True)
    conn, _ = srv.accept()
    conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    t0 = time.time()
    send(conn, "profiler:servers", [True, [512, False]])
    sigs = {}
    self_us = {}
    total_us = {}
    calls = {}
    frames = 0
    bad = 0
    kinds = {}
    buf = b""

    def need(n):
        nonlocal buf
        while len(buf) < n:
            chunk = conn.recv(1 << 20)
            if not chunk:
                raise EOFError
            buf += chunk

    try:
        while True:
            need(4)
            n = struct.unpack_from("<I", buf, 0)[0]
            need(4 + n)
            body = buf[4:4 + n]
            buf = buf[4 + n:]
            try:
                msg = Reader(body).variant()
            except Exception as e:
                bad += 1
                if a.dump and bad < 4:
                    print("DUMP bad:", e, body[:64].hex(), flush=True)
                continue
            if not isinstance(msg, list) or len(msg) < 3:
                continue
            name, data = msg[0], msg[2]
            kinds[name] = kinds.get(name, 0) + 1
            if name == "debug_enter":
                send(conn, "continue", [])
            elif name == "servers:function_signature":
                if a.dump and kinds[name] < 3:
                    print("DUMP sig:", repr(data)[:600], flush=True)
                # [sig, id, sig, id, ...] or [[...]]
                d = data[0] if len(data) == 1 and isinstance(data[0], list) else data
                for i in range(0, len(d) - 1, 2):
                    sigs[d[i + 1]] = d[i]
            elif name == "servers:profile_frame":
                if a.dump and kinds[name] in (5, 200):
                    print("DUMP frame:", repr(data[:60])[:3000], flush=True)
                if time.time() - t0 < a.skip:
                    continue
                d = data
                try:
                    i = 6                      # frame number, frame time, process, physics, physics frame, script time
                    ns = d[i]
                    i += 1
                    for _ in range(ns):
                        i += 1                 # server name
                        nf = d[i]
                        i += 1 + nf               # (nf: the name, time pairs, counted one element each)
                    nfn = d[i]
                    if a.dump and frames < 2:
                        print("DUMP funcs:", nfn, len(d) - i - 1, repr(d[i:i + 16]), flush=True)
                    i += 1
                    for _ in range(nfn // 5):         # (nfn: elements, five a function)
                        sig, cc, st, tt = d[i], d[i + 1], d[i + 2], d[i + 3]
                        i += 5
                        self_us[sig] = self_us.get(sig, 0.0) + st
                        total_us[sig] = total_us.get(sig, 0.0) + tt
                        calls[sig] = calls.get(sig, 0) + cc
                    frames += 1
                except Exception:
                    bad += 1
    except (EOFError, ConnectionResetError, ConnectionAbortedError):
        pass
    lines = ["PROFLISTEN: %d frames, %d undecoded; messages: %s" % (frames, bad, ", ".join("%s %d" % kv for kv in sorted(kinds.items(), key=lambda kv: -kv[1])[:12]))]
    lines.append("%9s %9s %9s  %s" % ("self_ms", "total_ms", "calls", "function (a frame)"))
    order = sorted(self_us, key=lambda s: -self_us[s])
    f = max(1, frames)
    for s in order[:a.top]:
        lines.append("%9.3f %9.3f %9.1f  %s" % (self_us[s] / f * 1000.0, total_us[s] / f * 1000.0, calls[s] / f, sigs.get(s, "?%s" % s)))
    lines.append("-- by total --")
    for s in sorted(total_us, key=lambda s: -total_us[s])[:a.top]:
        lines.append("%9.3f %9.3f %9.1f  %s" % (self_us[s] / f * 1000.0, total_us[s] / f * 1000.0, calls[s] / f, sigs.get(s, "?%s" % s)))
    # The heavy calls: a function run rarely but long each time (a hitch, not a steady cost).
    lines.append("-- by time a call (ms a call, calls in all, ms in all) --")
    heavy = [s for s in total_us if calls.get(s, 0) > 0]
    for s in sorted(heavy, key=lambda s: -total_us[s] / calls[s])[:a.top]:
        lines.append("%9.2f %9d %9.0f  %s" % (total_us[s] / calls[s] * 1000.0, calls[s], total_us[s] * 1000.0, sigs.get(s, "?%s" % s)))
    text = "\n".join(lines)
    print(text)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(text + "\n")


if __name__ == "__main__":
    main()
