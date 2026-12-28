import os, json, hmac, hashlib, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

_k = os.environ.get("ATTEST_KEY", "").strip()
try:
    ATTEST_KEY = bytes.fromhex(_k)
except ValueError:
    ATTEST_KEY = _k.encode()
LOGS = {}
LOCK = threading.Lock()

def sha(b): return hashlib.sha256(b).digest()
def leaf_hash(d): return sha(b"\x00" + d)
def mth(leaves):
    n = len(leaves)
    if n == 0: return sha(b"")
    if n == 1: return sha(b"\x00" + leaves[0])
    k = 1
    while k << 1 < n: k <<= 1
    return sha(b"\x01" + mth(leaves[:k]) + mth(leaves[k:]))
def audit(m, leaves):
    n = len(leaves)
    if n <= 1: return []
    k = 1
    while k << 1 < n: k <<= 1
    if m < k:
        return audit(m, leaves[:k]) + [mth(leaves[k:])]
    return audit(m - k, leaves[k:]) + [mth(leaves[:k])]

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")
    def do_GET(self):
        u = urlparse(self.path); q = parse_qs(u.query)
        if u.path == "/attest":
            n = (q.get("nonce", [""])[0]).encode()
            return self.send(200, {"proof": hmac.new(ATTEST_KEY, n, "sha256").hexdigest()})
        if u.path == "/proof":
            run = q.get("run_id", [""])[0]
            try: idx = int(q.get("index", [""])[0])
            except: return self.send(400, {"error": "bad index"})
            with LOCK:
                leaves = LOGS.get(run, [])
                if idx < 0 or idx >= len(leaves):
                    return self.send(400, {"error": "index out of range"})
                return self.send(200, {"leaf_hash": leaf_hash(leaves[idx]).hex(),
                                       "root": mth(leaves).hex(),
                                       "audit_path": [h.hex() for h in audit(idx, leaves)]})
        return self.send(200, {"ok": True, "service": "merkle"})
    def do_POST(self):
        u = urlparse(self.path)
        try: data = self.body()
        except: return self.send(400, {"error": "bad json"})
        run = data.get("run_id")
        if u.path == "/reset":
            with LOCK: LOGS[run] = []
            return self.send(200, {"ok": True})
        if u.path == "/append":
            d = (data.get("data") or "").encode("utf-8")
            with LOCK:
                LOGS.setdefault(run, []).append(d)
                leaves = LOGS[run]; idx = len(leaves) - 1
                return self.send(200, {"index": idx, "leaf_hash": leaf_hash(d).hex(), "root": mth(leaves).hex()})
        return self.send(404, {"error": "not found"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print("merkle vault on", port)
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
