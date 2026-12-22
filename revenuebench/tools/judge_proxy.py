#!/usr/bin/env python3
"""Pass-through proxy to the Sarvam API for the RevBench judge.

Why it exists (see ../README.md):
1. Token limit. Sarvam caps output at 2,048 tokens (reasoning included) when a request sets no limit.
   The RevBench graders set none on the /responses path and only 6,000 on chat completions (sized for
   GPT-5.5). GLM 5.3 spends most of that on reasoning, so the judge's JSON verdict comes back truncated
   and every judged item fails. We raise the output-token limit to at least FLOOR.
2. Sandbox timeout. Inside a task, the verifier's traffic goes through Harbor's egress sidecar (gost).
   Plain-HTTP requests that get no response bytes for 15 s are cut. Judge calls take longer, so we send
   the 200 status and headers immediately and then a space every few seconds until Sarvam answers.
   Leading whitespace is valid JSON, so the graders parse the body unchanged.

Nothing else is changed. Listens on 127.0.0.1:PORT (default 8790). From Colima containers it is
http://host.lima.internal:8790.
"""
import http.server
import json
import sys
import threading
import urllib.error
import urllib.request

UPSTREAM = "https://api.sarvam.ai"
FLOOR = 32000
KEEPALIVE_SECS = 4
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8790


class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("content-length", 0)))
        try:
            data = json.loads(body)
            if self.path.endswith("/responses"):
                data["max_output_tokens"] = max(FLOOR, data.get("max_output_tokens") or 0)
            elif self.path.endswith("/chat/completions"):
                k = "max_completion_tokens" if "max_completion_tokens" in data else "max_tokens"
                data[k] = max(FLOOR, data.get(k) or 0)
            body = json.dumps(data).encode()
        except ValueError:
            pass
        hdrs = {k: v for k, v in self.headers.items() if k.lower() in ("authorization", "content-type", "api-subscription-key")}
        req = urllib.request.Request(UPSTREAM + self.path, data=body, headers=hdrs, method="POST")
        result = {}

        def call():
            try:
                with urllib.request.urlopen(req, timeout=900) as r:
                    result.update(code=r.status, out=r.read())
            except urllib.error.HTTPError as e:
                result.update(code=e.code, out=e.read())
            except Exception as e:  # network error upstream
                result.update(code=502, out=json.dumps({"error": {"message": f"proxy: {e}"}}).encode())

        t = threading.Thread(target=call, daemon=True)
        t.start()
        t.join(KEEPALIVE_SECS)
        if not t.is_alive():  # fast answer: normal response with the real status code
            self.send_response(result["code"])
            self.send_header("content-type", "application/json")
            self.send_header("content-length", str(len(result["out"])))
            self.end_headers()
            self.wfile.write(result["out"])
        else:  # slow answer: commit to 200 now, keep the line warm, then send the body
            self.send_response(200)
            self.send_header("content-type", "application/json")
            self.end_headers()
            try:
                while t.is_alive():
                    self.wfile.write(b" ")
                    self.wfile.flush()
                    t.join(KEEPALIVE_SECS)
                self.wfile.write(result["out"])
            except (BrokenPipeError, ConnectionResetError):
                pass
        print(f"{self.path} -> {result.get('code')} ({len(result.get('out', b''))} B)", flush=True)

    def log_message(self, *a):
        pass


http.server.ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
