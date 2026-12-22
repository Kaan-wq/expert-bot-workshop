"""
Runs every notebook from top to bottom against the fake model:
- solution notebooks must run with no error at all;
- student notebooks must never crash on a blank left unfilled.
"""
import glob
import os
import re

import nbformat
import pytest
from nbclient import NotebookClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDENT = sorted(glob.glob(os.path.join(ROOT, "level*.ipynb")))
SOLUTIONS = sorted(glob.glob(os.path.join(ROOT, "solutions", "level*.ipynb")))
FR_STUDENT = sorted(glob.glob(os.path.join(ROOT, "fr", "niveau*.ipynb")))
FR_SOLUTIONS = sorted(glob.glob(os.path.join(ROOT, "fr", "solutions", "niveau*.ipynb")))


def _run(path, allow_errors):
    nb = nbformat.read(path, as_version=4)
    NotebookClient(nb, timeout=120, kernel_name="python3", allow_errors=allow_errors,
                   resources={"metadata": {"path": os.path.dirname(path)}}).execute()
    return nb


def _errors(nb):
    return [(c.source.splitlines()[0], o.ename) for c in nb.cells if c.cell_type == "code"
            for o in c.get("outputs", []) if o.output_type == "error"]


def _text(nb):
    out = []
    for c in nb.cells:
        for o in c.get("outputs", []):
            out.append("".join(o.get("text", "")))
            out.append(str(o.get("data", {}).get("text/markdown", "")))
    return "\n".join(out)


def test_there_are_six_levels_and_six_solutions():
    assert len(STUDENT) == 6 and len(SOLUTIONS) == 6
    assert len(FR_STUDENT) == 6 and len(FR_SOLUTIONS) == 6


@pytest.mark.parametrize("path", SOLUTIONS + FR_SOLUTIONS, ids=os.path.basename)
def test_solution_runs_clean(path):
    nb = _run(path, allow_errors=False)
    assert not _errors(nb)
    text = _text(nb)
    assert "❌" not in text, "a ✅ check failed in the solution"
    assert "Final answer" in text or "Réponse finale" in text, "no crew produced an answer"


@pytest.mark.parametrize("path", STUDENT + FR_STUDENT, ids=os.path.basename)
def test_student_version_never_crashes(path):
    nb = _run(path, allow_errors=True)
    assert _errors(nb) == [], "An unfilled blank should give a friendly message, not a crash"


@pytest.mark.parametrize("path", STUDENT + FR_STUDENT, ids=os.path.basename)
def test_student_version_has_something_to_do(path):
    nb = nbformat.read(path, as_version=4)
    assert any("..." in c.source or "👉" in c.source for c in nb.cells if c.cell_type == "code")


@pytest.mark.parametrize("path", STUDENT + SOLUTIONS + FR_STUDENT + FR_SOLUTIONS, ids=os.path.basename)
def test_images_exist(path):
    """Diagrams are embedded in the notebooks (cell attachments), so they show instantly."""
    nb = nbformat.read(path, as_version=4)
    seen = 0
    for c in nb.cells:
        if c.cell_type == "markdown":
            assert not re.findall(r"\]\((?!attachment:)([^)]+\.(?:svg|png))\)", c.source), "a diagram still points to a file"
            for name in re.findall(r"\]\(attachment:([^)]+)\)", c.source):
                assert "image/png" in c.get("attachments", {}).get(name, {}), name
                seen += 1
    if os.path.basename(path).startswith(("level1", "niveau1")):
        assert seen == 1
