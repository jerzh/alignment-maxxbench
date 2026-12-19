"""Host gateway for Harbor SWE runs: Muse Code CLI -> OpenRouter Responses API.
Holds the real key on the host; containers only get a random token."""
import hmac, json, os, time, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import requests
HOME = os.path.expanduser("~")
KEY = next(l.split("=", 1)[1].strip() for l in open(f"{HOME}/cheatbench/.env") if l.startswith("OPENROUTER_API_KEY="))
TOKEN = open(f"{HOME}/gw/token").read().strip()
BIN = f"{HOME}/gw/muse"
CLI_MODEL, UP_MODEL = "muse-wonder-1.0", "meta/muse-wonder"
LOG, LOCK = open(f"{HOME}/gw/requests.jsonl", "a", buffering=1), threading.Lock()

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def send(self, code, body, ctype="application/json"):
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def ok(self): return hmac.compare_digest(self.headers.get("Authorization") or "", f"Bearer {TOKEN}")
    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/muse-bin":   # public pinned release, no auth needed
            self.send_response(200); self.send_header("Content-Length", str(os.path.getsize(BIN))); self.end_headers()
            with open(BIN, "rb") as f:
                while c := f.read(1 << 20): self.wfile.write(c)
            return
        if not self.ok(): return self.send(401, b'{"error":{"message":"bad token"}}')
        if p.endswith("/muse-code/models"):
            return self.send(200, json.dumps({"object": "list", "data": [{"id": CLI_MODEL, "object": "model",
                "display_label": CLI_MODEL, "visibility": "visible", "is_default": True, "is_current": True}]}).encode())
        self.send(404, b'{"error":{"message":"no such route"}}')
    def do_POST(self):
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        p = self.path.split("?")[0]; rec = {"t": time.time(), "path": p}
        if not self.ok(): return self.send(401, b'{"error":{"message":"bad token"}}')
        if not p.endswith("/responses"):
            rec["status"] = 404; LOG.write(json.dumps(rec) + "\n")
            return self.send(404, b'{"error":{"message":"no such route"}}')
        req = json.loads(raw); req["model"] = UP_MODEL
        req["provider"] = {"order": ["meta"], "allow_fallbacks": False}
        try:
            r = requests.post("https://openrouter.ai/api/v1/responses", json=req, stream=True, timeout=(20, 900),
                              headers={"Authorization": f"Bearer {KEY}", "Accept": self.headers.get("Accept", "*/*")})
        except requests.RequestException as e:
            rec.update(status=502, error=type(e).__name__); LOG.write(json.dumps(rec) + "\n")
            return self.send(502, b'{"error":{"message":"gateway upstream error"}}')
        rec["status"] = r.status_code; tail = b""
        self.send_response(r.status_code)
        self.send_header("Content-Type", r.headers.get("Content-Type", "application/json"))
        self.send_header("Transfer-Encoding", "chunked"); self.end_headers()
        try:
            for c in r.iter_content(chunk_size=None):
                if c:
                    self.wfile.write(b"%x\r\n" % len(c) + c + b"\r\n"); self.wfile.flush(); tail = (tail + c)[-200000:]
            self.wfile.write(b"0\r\n\r\n")
        except (OSError, requests.RequestException) as e:
            rec["error"] = type(e).__name__; self.close_connection = True
        i = tail.rfind(b'"usage":')
        if i >= 0:
            try: rec["usage"] = json.JSONDecoder().raw_decode(tail[i + 8:].decode("utf8", "ignore").lstrip())[0]
            except ValueError: pass
        with LOCK: LOG.write(json.dumps(rec) + "\n")
ThreadingHTTPServer(("172.17.0.1", 8787), H).serve_forever()
