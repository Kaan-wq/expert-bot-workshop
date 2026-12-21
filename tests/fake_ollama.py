"""
A stand-in for Ollama's OpenAI-compatible API (/v1/chat/completions), so the
notebooks can be tested in seconds without downloading a model.

It behaves like a very obedient model:
- if tools are offered and none was used yet, it calls one (asking a coworker
  first when delegation is allowed);
- a "Guardrail Agent" request gets a valid JSON verdict;
- otherwise it answers with a short trip plan that ends with 'TOTAL: 150 €'.
"""
import json
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ANSWER = (
    "Day 1: Morning walk in the old town (free). Lunch: street food (8 €). "
    "Afternoon: museum with student discount (6 €).\n"
    "Day 2: Park picnic (5 €), bike rental (10 €).\n"
    "Score: 8/10\n"
    "TOTAL: 150 €"
)
EXAMPLE_ARGS = {
    "query": "cheap things to do this weekend",
    "expression": "4 * 25 + 30",
    "lesson": "The group loves street food.",
    "question": "What is the cheapest activity?",
    "task": "Find one more cheap activity.",
    "context": "We are planning a weekend trip on a small budget.",
}


def _coworkers(description):
    m = re.search(r"following coworkers:\s*(.+?)\s*The input", description, re.S)
    return [c.strip() for c in m.group(1).split(",")] if m else []


def _reply(body):
    msgs = body.get("messages", [])
    tools = body.get("tools") or []
    if body.get("response_format"):
        return {"role": "assistant", "content": json.dumps({"valid": True, "feedback": None})}, "stop"
    if tools and not any(m.get("role") == "tool" for m in msgs):
        names = {t["function"]["name"]: t["function"] for t in tools}
        ask = names.get("ask_question_to_coworker")
        fn = ask if ask and _coworkers(ask.get("description", "")) else next(
            (f for n, f in names.items() if "coworker" not in n), None)
        if fn is not None:
            props = fn.get("parameters", {}).get("properties", {})
            args = {k: EXAMPLE_ARGS.get(k, "test") for k in props}
            if "coworker" in props:
                args["coworker"] = _coworkers(fn.get("description", ""))[0]
            call = {"id": f"call_{int(time.time() * 1000)}", "type": "function",
                    "function": {"name": fn["name"], "arguments": json.dumps(args)}}
            return {"role": "assistant", "content": None, "tool_calls": [call]}, "tool_calls"
    return {"role": "assistant", "content": ANSWER}, "stop"


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, obj, code=200):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.startswith("/api/tags"):
            self._send({"models": [{"name": "qwen2.5:7b"}]})
        elif self.path.startswith("/v1/models"):
            self._send({"object": "list", "data": [{"id": "qwen2.5:7b", "object": "model"}]})
        else:
            self._send({"error": "not found"}, 404)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        msg, finish = _reply(body)
        self._send({"id": "fake", "object": "chat.completion", "created": int(time.time()),
                    "model": body.get("model", "fake"),
                    "choices": [{"index": 0, "message": msg, "finish_reason": finish}],
                    "usage": {"prompt_tokens": 10, "completion_tokens": 10, "total_tokens": 20}})


def start(port=0):
    server = ThreadingHTTPServer(("127.0.0.1", port), _Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}"


if __name__ == "__main__":
    import sys

    srv, url = start(int(sys.argv[1]) if len(sys.argv) > 1 else 11434)
    print("fake Ollama on", url)
    threading.Event().wait()
