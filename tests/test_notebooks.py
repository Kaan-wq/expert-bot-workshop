"""
Runs every notebook from top to bottom with the stand-in models:
- solution notebooks must run with no error at all;
- student notebooks must only stop where a blank (...) is left on purpose.
"""
import glob
import os

import nbformat
import pytest
from nbclient import NotebookClient

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDENT = sorted(glob.glob(os.path.join(ROOT, "level*.ipynb")))
SOLUTIONS = sorted(glob.glob(os.path.join(ROOT, "solutions", "level*.ipynb")))


def _run(path, allow_errors):
    nb = nbformat.read(path, as_version=4)
    NotebookClient(nb, timeout=120, kernel_name="python3", allow_errors=allow_errors,
                   resources={"metadata": {"path": os.path.dirname(path)}}).execute()
    return nb


def _errors(nb):
    return [(c.source.splitlines()[0], o.ename) for c in nb.cells if c.cell_type == "code"
            for o in c.get("outputs", []) if o.output_type == "error"]


def test_there_are_four_levels_and_four_solutions():
    assert len(STUDENT) == 4 and len(SOLUTIONS) == 4


@pytest.mark.parametrize("path", SOLUTIONS, ids=os.path.basename)
def test_solution_runs_clean(path):
    nb = _run(path, allow_errors=False)
    assert not _errors(nb)


@pytest.mark.parametrize("path", STUDENT, ids=os.path.basename)
def test_student_version_runs_without_crashing(path):
    nb = _run(path, allow_errors=True)
    assert _errors(nb) == [], "A blank should give a friendly message, not a crash"


@pytest.mark.parametrize("path", STUDENT, ids=os.path.basename)
def test_student_version_has_blanks_to_fill(path):
    nb = nbformat.read(path, as_version=4)
    assert any("..." in c.source for c in nb.cells if c.cell_type == "code")


@pytest.mark.parametrize("path", STUDENT + SOLUTIONS, ids=os.path.basename)
def test_images_exist(path):
    nb = nbformat.read(path, as_version=4)
    import re

    for c in nb.cells:
        if c.cell_type == "markdown":
            for img in re.findall(r"\]\(([^)]+\.svg)\)", c.source):
                assert os.path.exists(os.path.join(os.path.dirname(path), img)), img
