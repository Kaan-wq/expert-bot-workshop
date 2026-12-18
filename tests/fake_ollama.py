"""
A tiny stand-in for the Ollama HTTP API, so the notebooks can be tested
without downloading a 2 GB model.

In JSON mode it bluffs on every other call (an invented quote) so the
agent's retry loop and the verifier get exercised.
"""
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def _handler(state):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, obj):
            data = json.dumps(obj).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            if self.path == "/api/tags":
                self._send({"models": [{"name": "llama3.2:3b"}]})
            else:
                self.send_response(404)
                self.end_headers()

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            prompt = body["prompt"]
            state["calls"] += 1
            if body.get("format") == "json":
                cards = re.findall(r"^\[(\d+)\] (.+)$", prompt, re.M)
                if not cards:
                    reply = {"answer": "ok"}
                elif "REJECTED" in prompt or state["calls"] % 2 == 0:
                    n, card = cards[0]
                    words = card.split()
                    reply = {"answer": " ".join(words[:6]), "card": int(n), "quote": " ".join(words[2:8])}
                else:
                    reply = {"answer": "131 points maybe", "card": 1, "quote": "something invented"}
                self._send({"response": json.dumps(reply)})
            else:
                self._send({"response": "hello (fake model answer)"})

    return Handler


def start(port=0):
    """Start the fake server in a background thread. Returns (server, url)."""
    state = {"calls": 0}
    server = ThreadingHTTPServer(("127.0.0.1", port), _handler(state))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


if __name__ == "__main__":
    srv, url = start(11434)
    print("fake Ollama on", url)
    threading.Event().wait()
