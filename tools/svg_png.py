#!/usr/bin/env python3
"""A drawing (.svg) as a picture (.png) beside it, at its own size, so it can be looked at and sent.

    python tools/svg_png.py art/map/oxgate_corner_b.svg ...

Uses a browser with no window (Edge or Chrome); nothing is sent anywhere."""
import os
import re
import shutil
import subprocess
import sys
import tempfile

PLACES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Google\Chrome\Application\chrome.exe",
          "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", shutil.which("chromium") or ""]


def main():
    browser = next((p for p in PLACES if p and os.path.exists(p)), None)
    if not browser:
        sys.exit("SVG_PNG: no browser found")
    for path in sys.argv[1:]:
        src = os.path.abspath(path)
        w, h = re.search(r'viewBox="0 0 (\d+) (\d+)"', open(src, encoding="utf-8").read()).groups()
        out = src[:-4] + ".png"
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
            page = os.path.join(tmp, "page.html")
            open(page, "w", encoding="utf-8").write('<body style="margin:0"><img src="file:///%s" width="%s" height="%s"></body>' % (src.replace("\\", "/"), w, h))
            subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", "--user-data-dir=" + os.path.join(tmp, "p"),
                            "--window-size=%s,%s" % (w, h), "--screenshot=" + out, "file:///" + page.replace("\\", "/")], capture_output=True, timeout=60)
        print("SVG_PNG", os.path.relpath(out), "ok" if os.path.exists(out) else "FAILED")


main()
