import os
import sys
import tempfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TESTS = os.path.join(ROOT, "tests")
for path in (ROOT, TESTS):
    if path not in sys.path:
        sys.path.insert(0, path)

# Everything below is inherited by the notebook kernels started during the tests.
os.environ["PYTHONPATH"] = os.pathsep.join([ROOT] + [p for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p])
os.environ.setdefault("MPLBACKEND", "Agg")
os.environ["WORKSHOP_FAKE_SEARCH"] = "1"
os.environ["WORKSHOP_JOURNAL"] = os.path.join(tempfile.mkdtemp(), "crew_journal.json")

import fake_ollama  # noqa: E402

_server, _url = fake_ollama.start()
os.environ["WORKSHOP_OLLAMA_URL"] = _url  # must be set before `workshop` is imported anywhere


@pytest.fixture(scope="session")
def fake_url():
    return _url


@pytest.fixture(autouse=True)
def fresh_journal():
    path = os.environ["WORKSHOP_JOURNAL"]
    if os.path.exists(path):
        os.remove(path)
    yield
