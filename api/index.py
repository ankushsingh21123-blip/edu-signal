import json, os, sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ml.model import build  # noqa: E402

NB, REG, METRICS = build()


def analyse(text):
    text = (text or "").strip()[:500]
    if not text:
        return None
    proba = NB.predict_proba(text)
    top = max(proba, key=proba.get)
    return {"subject": top, "confidence": round(proba[top], 3),
            "probabilities": {k: round(v, 3) for k, v in sorted(proba.items())},
            "estimated_grade": round(REG.predict(text), 1)}


class handler(BaseHTTPRequestHandler):
    def _send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urlparse(self.path)
        qs = parse_qs(u.query)
        if u.path.endswith("/metrics") or "metrics" in qs:
            return self._send(200, METRICS)
        q = qs.get("text", [""])[0]
        res = analyse(q)
        if res is None:
            return self._send(200, {"status": "ok", "usage": "GET /api/predict?text=..."})
        self._send(200, res)

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(n) or b"{}")
        except ValueError:
            return self._send(400, {"error": "invalid json"})
        if not isinstance(body, dict) or not isinstance(body.get("text"), str):
            return self._send(400, {"error": "text must be a string"})
        res = analyse(body["text"])
        if res is None:
            return self._send(400, {"error": "text required"})
        self._send(200, res)
