#!/usr/bin/env python3
"""Host-side relay between the task containers and the Sarvam API.

    python3 tools/relay.py            # listens on 127.0.0.1:8791, containers use host.docker.internal:8791

Why it exists:
1. The API key stays on the Mac. Containers send a dummy key and the relay adds the real one.
2. The official judge is "openrouter/deepseek/deepseek-v4.1-flash" at low effort. RewardKit keeps that
   name; the relay maps it to the same model family on Sarvam (JUDGE below).
3. Sarvam caps replies at 2,048 tokens, reasoning included, when a request sets no limit. RewardKit
   sets none, so judge verdicts would be cut off. The relay raises the limit. Nothing else changes.
4. Every reply's token counts and stop reason go to logs/usage.jsonl, tagged with the run.

Paths: /agent/<run id>/v2/chat/completions and /judge/<run id>/v2/chat/completions
"""
import json
import re
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import http.client
import ssl

ROOT = Path(__file__).resolve().parent.parent
HOST = "api.sarvam.ai"
JUDGE = "deepseekv4.1-flash-1214"
JUDGE_FLOOR = 32768
LOG = ROOT / "logs/usage.jsonl"
KEY = next(l.split("=", 1)[1].strip().strip("\"'") for l in (ROOT.parent / ".env").read_text().splitlines()
           if l.startswith("sarvam_token_factory="))
lock = threading.Lock()


def record(row):
    with lock, LOG.open("a") as f:
        f.write(json.dumps(row) + "\n")


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.0"

    def log_message(self, *a):
        pass

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ok")

    def do_POST(self):
        m = re.fullmatch(r"/(agent|judge)/([^/]+)/v2/(chat/completions)", self.path)
        raw = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if not m:
            self.send_error(404)
            return
        role, run, path = m.groups()
        body = json.loads(raw)
        if role == "judge":
            body["model"] = JUDGE
            body["max_tokens"] = max(JUDGE_FLOOR, body.pop("max_completion_tokens", None) or body.get("max_tokens") or 0)
            effort = (body.pop("reasoning", None) or {}).get("effort")  # OpenRouter's spelling
            if effort and "reasoning_effort" not in body:
                body["reasoning_effort"] = effort
            for k in ("usage", "provider", "transforms"):  # OpenRouter-only fields
                body.pop(k, None)
        if body.get("stream"):
            body.setdefault("stream_options", {})["include_usage"] = True
        t0 = time.time()
        row = {"t": t0, "role": role, "run": run, "model": body["model"], "effort": body.get("reasoning_effort"),
               "max_tokens": body.get("max_tokens") or body.get("max_completion_tokens"), "messages": len(body.get("messages", []))}
        tail = b""
        try:
            c = http.client.HTTPSConnection(HOST, timeout=900, context=ssl.create_default_context())
            c.request("POST", "/v2/" + path, json.dumps(body).encode(),
                      {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
            r = c.getresponse()
            row["status"] = r.status
            self.send_response(r.status)
            for k in ("content-type", "retry-after"):
                if r.getheader(k):
                    self.send_header(k, r.getheader(k))
            self.end_headers()
            parts = []
            while chunk := r.read1(65536):
                parts.append(chunk)
                self.wfile.write(chunk)
                self.wfile.flush()
            tail = b"".join(parts)
        except (BrokenPipeError, ConnectionResetError) as e:
            row["error"] = f"client went away: {e!r}"
        except Exception as e:
            row["error"] = repr(e)
            if "status" not in row:
                self.send_error(502, "relay: upstream failed")
        row["secs"] = round(time.time() - t0, 2)
        text = tail.decode("utf-8", "replace")
        try:
            if body.get("stream"):
                for line in text.splitlines():
                    if line.startswith("data: {"):
                        d = json.loads(line[6:])
                        row["usage"] = d.get("usage") or row.get("usage")
                        for ch in d.get("choices", []):
                            row["finish"] = ch.get("finish_reason") or row.get("finish")
            else:
                d = json.loads(text)
                row["usage"] = d.get("usage")
                row["finish"] = (d.get("choices") or [{}])[0].get("finish_reason")
        except ValueError:
            pass
        if row.get("status") != 200:
            row["body"] = text[:600]
        record(row)


if __name__ == "__main__":
    LOG.parent.mkdir(exist_ok=True)
    ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1]) if len(sys.argv) > 1 else 8791), Handler).serve_forever()
