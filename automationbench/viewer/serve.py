#!/usr/bin/env python3
"""Serve the AutomationBench explorer: python3 automationbench/viewer/serve.py [port]  (video/ is served at /video/)"""
import functools, http.server, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8767


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if path.startswith("/video/"):
            return os.path.join(os.path.dirname(here), "video", os.path.basename(path.split("?")[0]))
        return super().translate_path(path)

    def do_GET(self):  # byte ranges, so the video can be scrubbed
        m, f = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", "")), self.translate_path(self.path)
        if not m or not os.path.isfile(f):
            return super().do_GET()
        size = os.path.getsize(f)
        a, b = int(m[1]), min(int(m[2] or size - 1), size - 1)
        if a > b:
            return self.send_error(416)
        self.send_response(206)
        for k, v in (("Content-Type", self.guess_type(f)), ("Accept-Ranges", "bytes"), ("Content-Range", f"bytes {a}-{b}/{size}"), ("Content-Length", str(b - a + 1))):
            self.send_header(k, v)
        self.end_headers()
        with open(f, "rb") as fh:
            fh.seek(a)
            left = b - a + 1
            try:
                while left and (chunk := fh.read(min(left, 1 << 18))):
                    self.wfile.write(chunk)
                    left -= len(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass  # the browser stops reading when the user seeks again


print(f"AutomationBench explorer on http://localhost:{port}", flush=True)
http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(H, directory=here)).serve_forever()
