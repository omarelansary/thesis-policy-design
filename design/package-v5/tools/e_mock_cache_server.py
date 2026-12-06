"""Local mock of an OpenAI-compatible chat endpoint with a configurable prefix-cache model (lead, 2026-12-06; for offline tests of the E0/E1a harness; makes no external request).
Cache models: 'plain' (block-quantised prefix cache, optional TTL), 'persist' (DeepSeek-like: units persisted at the end of each request's input and at a prefix shared by two requests; a hit needs a whole stored unit),
'random' (plain, but with probability p the request meets a cold machine). order: 'tools_first' or 'system_first' (which block the template places first). Tokens = ceil(chars/4)."""
import json, math, random, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def serialise(body, order):
    msgs = body.get("messages", []); tools = body.get("tools", [])
    sysm = [m for m in msgs[:1] if m.get("role") == "system"]; rest = [m for m in msgs if m not in sysm]
    seq = [tools, sysm, rest] if order == "tools_first" else [sysm, tools, rest]
    return "".join(json.dumps(e, sort_keys=True) for part in seq for e in part)


class Cache:
    def __init__(self, model="plain", order="tools_first", block=16, ttl=None, p_cold=0.0, seed=0):
        self.model, self.order, self.block, self.ttl, self.p_cold = model, order, block, ttl, p_cold
        self.store = {}; self.last = None; self.rng = random.Random(seed); self.lock = threading.Lock()

    def lookup_and_store(self, body):
        text = serialise(body, self.order); n_tok = math.ceil(len(text) / 4); now = time.time()
        with self.lock:
            live = {k: t for k, t in self.store.items() if self.ttl is None or now - t <= self.ttl}; self.store = live
            cold = self.model == "random" and self.rng.random() < self.p_cold
            cached = 0
            if not cold:
                if self.model in ("plain", "random"):
                    k = (n_tok // self.block) * self.block
                    while k > 0:
                        if text[:k * 4] in live: cached = k; break
                        k -= self.block
                else:  # persist: whole stored units only
                    best = 0
                    for u in live:
                        if text.startswith(u) and len(u) // 4 > best: best = len(u) // 4
                    cached = best
            if self.model in ("plain", "random"):
                for k in range(self.block, n_tok + 1, self.block): self.store[text[:k * 4]] = now
            else:
                self.store[text] = now
                if self.last is not None:
                    c = 0
                    for x, y in zip(self.last, text):
                        if x != y: break
                        c += 1
                    c = (c // 4) * 4
                    if c >= 4 * self.block: self.store[text[:c]] = now
                self.last = text
        return n_tok, cached


def make_server(cache, port=0):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            cache.n_seen = getattr(cache, "n_seen", 0) + 1
            if getattr(cache, "rate_limit_after", None) is not None and cache.n_seen > cache.rate_limit_after:  # mock of a proxy's per-model rate limit; the message echoes a key hash like the real proxy did
                b = json.dumps({"error": {"message": "litellm.RateLimitError: model_per_key Limit type: requests. Current limit: 2. key: " + "ab" * 32}}).encode()
                self.send_response(429); self.send_header("Retry-After", "55"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b); return
            n_tok, cached = cache.lookup_and_store(body)
            out = {"choices": [{"message": {"role": "assistant", "content": "ok"}, "finish_reason": "stop"}],
                   "usage": {"prompt_tokens": n_tok, "completion_tokens": 3, "prompt_tokens_details": {"cached_tokens": cached, "created_cache_tokens": max(0, n_tok - cached)}}}
            b = json.dumps(out).encode(); self.send_response(200); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    srv = ThreadingHTTPServer(("127.0.0.1", port), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/v1"
