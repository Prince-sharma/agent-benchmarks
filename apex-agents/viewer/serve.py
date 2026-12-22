#!/usr/bin/env python3
"""Serve the APEX-Agents viewer: python3 apex-agents/viewer/serve.py [port]"""
import functools, http.server, os, sys
here = os.path.dirname(os.path.abspath(__file__))
port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=here)
print(f"APEX-Agents viewer on http://localhost:{port}", flush=True)
http.server.ThreadingHTTPServer(("127.0.0.1", port), handler).serve_forever()
