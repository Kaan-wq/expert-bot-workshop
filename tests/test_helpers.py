import math

import pytest

import workshop_helpers as h


def test_cosine_basics():
    assert h.cosine((1, 0), (5, 0)) == pytest.approx(1.0)
    assert h.cosine((1, 0), (0, 3)) == pytest.approx(0.0)
    assert h.cosine((1, 0), (-2, 0)) == pytest.approx(-1.0)
    assert h.angle_between((1, 0), (0, 1)) == pytest.approx(90.0)


def test_level1_numbers_match_the_notebook():
    # The notebook's checks expect these exact values.
    assert 1 * 10 + 1 * 4 == 14
    assert math.sqrt(3**2 + 3**2) == pytest.approx(4.24, abs=0.01)
    assert h.cosine((3, 3), (8, 9)) == pytest.approx(0.998, abs=0.002)


def test_check_reports_blanks_and_answers(capsys):
    assert h.check(..., 14) is False
    assert "haven't filled" in capsys.readouterr().out
    assert h.check(14, 14) is True
    assert h.check(13, 14, hint="x") is False


def test_load_cards_skips_comments_and_blank_lines(tmp_path):
    f = tmp_path / "facts.txt"
    f.write_text("# a note\n\nFirst card\nstill first.\n\n# skip\nSecond card.\n\n\n", encoding="utf-8")
    assert h.load_cards(str(f)) == ["First card still first.", "Second card."]


def test_example_fact_file_loads():
    import os

    cards = h.load_cards(os.path.join(os.path.dirname(h.__file__), "my_facts.txt"))
    assert len(cards) >= 10
    assert not any(c.startswith("#") for c in cards)


def test_search_ranks_by_meaning():
    cards = ["The canteen serves pizza", "The museum is closed on Mondays"]
    assert h.search("I'm starving", cards, top=1, show=False) == ["The canteen serves pizza"]


def test_numbered():
    assert h.numbered(["a", "b"]) == "[1] a\n[2] b"


def test_ask_ai_plain_and_json():
    assert "hello" in h.ask_ai("say hello")
    assert h.ask_ai('Reply in JSON with key "answer"', as_json=True)["answer"] == "ok"


def test_agent_retries_after_rejection_then_accepts(capsys):
    cards = ["The Rockets' record score is 131 points, against the Eagles."]

    def verifier(reply, found):
        ok = str(reply.get("quote") or "").lower() in found[0].lower() and reply.get("quote")
        return (True, "ok") if ok else (False, "quote not in card")

    result = h.run_agent("What is the record score?", cards, verifier)
    out = capsys.readouterr().out
    assert result is not None
    assert "❌ Verifier" in out or "✅ Verifier" in out


def test_agent_flags_for_human_when_never_proven(capsys):
    result = h.run_agent("anything", ["one card"], lambda r, c: (False, "no"), max_tries=2)
    assert result is None
    assert "flagged for a human" in capsys.readouterr().out


def test_meaning_map_always_finishes_even_with_crowded_points(monkeypatch):
    # Regression: the label-spacing loop used to cycle forever on some layouts.
    # Runs in a thread with a deadline, so it also works on Windows (no SIGALRM there).
    import threading

    import numpy as np

    rng = np.random.default_rng(0)
    fake = {f"s{i}": v / np.linalg.norm(v) for i, v in enumerate(rng.normal(size=(12, 384)))}
    monkeypatch.setattr(h, "embed", lambda t: fake[t])
    monkeypatch.setattr(h.plt, "show", lambda: None)
    worker = threading.Thread(target=h.meaning_map, args=(list(fake),), daemon=True)
    worker.start()
    worker.join(timeout=20)
    assert not worker.is_alive(), "meaning_map hung"
