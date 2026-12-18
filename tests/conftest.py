import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAKES = os.path.join(ROOT, "tests", "fakes")
TESTS = os.path.join(ROOT, "tests")

# Stand-in embedding model + the helpers, importable from tests and from notebook kernels.
for path in (FAKES, ROOT, TESTS):
    if path not in sys.path:
        sys.path.insert(0, path)
os.environ["PYTHONPATH"] = os.pathsep.join([FAKES, ROOT] + [p for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p])
os.environ.setdefault("MPLBACKEND", "Agg")


@pytest.fixture(scope="session", autouse=True)
def fake_ollama():
    import fake_ollama as fo

    server, url = fo.start()
    os.environ["WORKSHOP_OLLAMA_URL"] = url
    import workshop_helpers as h

    h.OLLAMA_URL = url
    yield url
    server.shutdown()
