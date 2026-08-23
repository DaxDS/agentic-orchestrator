import json
import os
from http.server import BaseHTTPRequestHandler

try:
    import anthropic
except Exception:
    anthropic = None

DEFAULT_MODEL = "claude-sonnet-4-20250514"
ALLOWED_MODELS = {
    "claude-sonnet-4-20250514",
    "claude-3-7-sonnet-20250219",
    "claude-3-5-haiku-20241022",
}

class handler(BaseHTTPRequestHandler):
    def _send(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send(204, {})

    def do_POST(self):
        if self.path not in ("/api/run", "/run", "/"):
            self._send(404, {"error": "Route not found", "path": self.path})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            data = json.loads(self.rfile.read(length) or b"{}")
            prompt = str(data.get("prompt", "")).strip()
            model = data.get("model") or DEFAULT_MODEL
            if not prompt:
                self._send(400, {"error": "Prompt is required"})
                return
            if model not in ALLOWED_MODELS:
                model = DEFAULT_MODEL
            if not os.environ.get("ANTHROPIC_API_KEY"):
                self._send(500, {"error": "ANTHROPIC_API_KEY is not configured in Vercel"})
                return
            if anthropic is None:
                self._send(500, {"error": "Anthropic SDK is not installed"})
                return
            client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
            message = client.messages.create(
                model=model,
                max_tokens=1200,
                messages=[{"role": "user", "content": prompt}],
            )
            result = "\n".join(block.text for block in message.content if hasattr(block, "text"))
            self._send(200, {"result": result, "model": model})
        except json.JSONDecodeError:
            self._send(400, {"error": "Request body must be valid JSON"})
        except Exception as exc:
            self._send(500, {"error": str(exc)})

    def do_GET(self):
        self._send(405, {"error": "Use POST /api/run"})
