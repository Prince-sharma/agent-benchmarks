#!/usr/bin/env python3
"""Local relay to the Sarvam API for models that can't take images.

The harness sends pictures from tool results to every model. GLM 5.3 answers those with
"Image input is not supported" and the run dies. This swaps each image for a short text
note and passes everything else through unchanged. run_task.py starts it when needed.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import httpx

UPSTREAM = "https://api.sarvam.ai/v2"
NOTE = "[An image was returned here. This model cannot view images; use text-based tools instead.]"
client = httpx.Client(timeout=httpx.Timeout(900, connect=30))


def strip_images(body):
    n = 0
    for m in body.get("messages", []):
        if isinstance(m.get("content"), list):
            for i, b in enumerate(m["content"]):
                if isinstance(b, dict) and b.get("type") in ("image_url", "image", "input_image"):
                    m["content"][i] = {"type": "text", "text": NOTE}
                    n += 1
    return n


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        strip_images(body)
        path = self.path.removeprefix("/v2")
        headers = {"Authorization": self.headers.get("Authorization", ""), "Content-Type": "application/json"}
        with client.stream("POST", UPSTREAM + path, headers=headers, json=body) as r:
            self.send_response(r.status_code)
            for k in ("content-type", "retry-after"):
                if k in r.headers:
                    self.send_header(k, r.headers[k])
            self.send_header("Connection", "close")
            self.end_headers()
            for chunk in r.iter_bytes():
                self.wfile.write(chunk)
                self.wfile.flush()


def serve(port=0):
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    serve(int(sys.argv[1]) if len(sys.argv) > 1 else 8790).serve_forever()
