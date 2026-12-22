#!/usr/bin/env python3
"""Serve the RevenueBench explorer: python3 revenuebench/viewer/serve.py [port]  (video/ is served at /video/)"""
import functools, http.server, os, sys
here = os.path.dirname(os.path.abspath(__file__))
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8766


class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        if path.startswith("/video/"):
            return os.path.join(os.path.dirname(here), "video", os.path.basename(path.split("?")[0]))
        return super().translate_path(path)


print(f"RevenueBench explorer on http://localhost:{port}", flush=True)
http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(H, directory=here)).serve_forever()
