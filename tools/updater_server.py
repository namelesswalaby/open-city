"""A stand-in for GitHub on this machine, for tools/updater_test.ps1: it answers what
core/updater.gd asks, out of this checkout's own git history, so nothing leaves the machine.

    /api/repos/<owner>/<name>/commits/<branch>      the newest commit: for "main" the one given with --newest; for
                                                    "approved" the commit in the file given with --approved
                                                    (404 when it is empty or missing, as GitHub before the branch
                                                    exists); for any other branch 404 (item 721)
    /api/repos/<owner>/<name>/compare/<a>...<b>     which files changed, as GitHub's comparison says it
    /raw/<owner>/<name>/<commit>/<path>             one file as that commit has it
    /site/<owner>/<name>/archive/<commit>.zip       the whole commit as a zip with one folder in it

A path listed in the file given with --broken is answered 404 (to try a fetch that fails).
    python tools/updater_server.py --port 8766 --newest <sha> [--broken file] [--approved file]
"""
import argparse, json, os, subprocess, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = None


def git(*a):
    return subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *a):
        sys.stderr.write("%s\n" % (fmt % a))

    def answer(self, code, body=b"", kind="application/octet-stream"):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        for at in range(0, len(body), 1 << 20):
            self.wfile.write(body[at:at + (1 << 20)])

    def do_GET(self):
        parts = unquote(self.path).strip("/").split("/")
        broken = set()
        if args.broken and os.path.exists(args.broken):
            broken = set(open(args.broken).read().split())
        if parts[:2] == ["api", "repos"] and len(parts) >= 6 and parts[4] == "commits":
            if parts[5] == "main":
                return self.answer(200, args.newest.encode(), "text/plain")
            approved = open(args.approved).read().strip() if parts[5] == "approved" and args.approved and os.path.exists(args.approved) else ""
            if approved:
                return self.answer(200, approved.encode(), "text/plain")
            return self.answer(404, b'{"message": "No commit found for SHA"}', "application/json")
        if parts[:2] == ["api", "repos"] and len(parts) >= 6 and parts[4] == "compare":
            a, _, b = parts[5].partition("...")
            if git("cat-file", "-e", a + "^{commit}").returncode != 0 or git("cat-file", "-e", b + "^{commit}").returncode != 0:
                return self.answer(404, b'{"message": "Not Found"}', "application/json")
            ahead = git("merge-base", "--is-ancestor", a, b).returncode == 0
            files = []
            for line in git("diff", "--name-status", "-M", a, b).stdout.decode().splitlines():
                bits = line.split("\t")
                kind = bits[0][0]
                if kind == "R":
                    files.append({"filename": bits[2], "status": "renamed", "previous_filename": bits[1]})
                else:
                    files.append({"filename": bits[1], "status": {"A": "added", "D": "removed"}.get(kind, "modified")})
            return self.answer(200, json.dumps({"status": "ahead" if ahead else "diverged", "files": files[:300]}).encode(), "application/json")
        if parts[0] == "raw" and len(parts) >= 5:
            path = "/".join(parts[4:])
            got = git("show", "%s:%s" % (parts[3], path))
            if path in broken or got.returncode != 0:
                return self.answer(404, b"404: Not Found", "text/plain")
            return self.answer(200, got.stdout)
        if parts[0] == "site" and len(parts) == 5 and parts[3] == "archive" and parts[4].endswith(".zip"):
            sha = parts[4][:-4]
            got = git("archive", "--format=zip", "--prefix=%s-%s/" % (parts[2], sha), sha)
            if "zip" in broken or got.returncode != 0:
                return self.answer(404, b"Not Found", "text/plain")
            return self.answer(200, got.stdout, "application/zip")
        self.answer(404, b"Not Found", "text/plain")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--newest", required=True)
    ap.add_argument("--broken", default="")
    ap.add_argument("--approved", default="")
    args = ap.parse_args()
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()
