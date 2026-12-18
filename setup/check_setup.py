"""
Run this AFTER the setup script, with the Wi-Fi switched OFF,
to be sure the workshop will work offline on the day.

    python setup/check_setup.py
"""

import json
import os
import sys
import urllib.request

os.environ.setdefault("HF_HUB_OFFLINE", "1")  # prove the model is cached locally
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

ok_all = True


def step(label, fn):
    global ok_all
    try:
        detail = fn()
        print(f"✅ {label}" + (f"  ({detail})" if detail else ""))
    except Exception as e:  # noqa: BLE001
        ok_all = False
        print(f"❌ {label}\n   → {e}")


def python_version():
    if sys.version_info < (3, 10):
        raise RuntimeError(f"Python {sys.version.split()[0]} is too old: install 3.10 or newer.")
    return sys.version.split()[0]


def packages():
    import numpy, matplotlib, sentence_transformers, jupyterlab  # noqa: F401,E401
    return f"sentence-transformers {sentence_transformers.__version__}"


def embedding_model():
    import workshop_helpers as h
    s_close = h.similarity("I'm starving", "I would love a pizza")
    s_far = h.similarity("I'm starving", "The train leaves at noon")
    if not s_close > s_far:
        raise RuntimeError("The model loaded but gives odd results.")
    return f"pizza {s_close:.2f} vs train {s_far:.2f}"


def local_ai():
    import workshop_helpers as h
    with urllib.request.urlopen(h.OLLAMA_URL + "/api/tags", timeout=5) as r:
        names = [m["name"] for m in json.loads(r.read())["models"]]
    if not any(n.startswith(h.LLM_MODEL.split(":")[0]) for n in names):
        raise RuntimeError(f"Ollama runs, but the model {h.LLM_MODEL} isn't downloaded. Run: ollama pull {h.LLM_MODEL}")
    answer = h.ask_ai("Reply with just the word: hello")
    return f"{h.LLM_MODEL} says {answer[:30]!r}"


def json_mode():
    import workshop_helpers as h
    reply = h.ask_ai('Reply in JSON with one key "answer" whose value is "ok".', as_json=True)
    if "answer" not in reply:
        raise RuntimeError(f"JSON mode returned {reply!r}")
    return "ok"


print("Checking the workshop laptop...\n")
step("Python version", python_version)
step("Python packages", packages)
step("Meaning machine (embedding model, offline)", embedding_model)
step("Local AI model (Ollama)", local_ai)
step("Local AI JSON mode (needed for level 4)", json_mode)
print()
print("🎉 All good — the laptop is ready for the workshop!" if ok_all
      else "⚠️  Fix the ❌ lines above, then run this check again.")
