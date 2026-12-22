import time

import pytest

import workshop as w
from workshop.office import PixelOffice, _OfficeListener
from workshop.ready_made import FakeOutput, calculator, find_total, make_budget_guardrail


def test_model_points_at_the_fake_server(fake_url):
    assert w.llm.base_url.startswith(fake_url)


def test_check(capsys):
    assert w.check(..., "ok") is False
    assert "haven't filled" in capsys.readouterr().out
    assert w.check(True, "ok") is True
    assert w.check(False, "ok", hint="x") is False


@pytest.mark.parametrize("text,expected", [
    ("Hostel 40 €\nTOTAL: 185 €", 185.0),
    ("total: €92.50", 92.5),
    ("TOTAL 150", 150.0),
    ("no total here", None),
])
def test_find_total(text, expected):
    assert find_total(text) == expected


def test_budget_guardrail():
    g = make_budget_guardrail(200)
    assert g(FakeOutput("TOTAL: 150 €")) == (True, "TOTAL: 150 €")
    ok, feedback = g(FakeOutput("TOTAL: 240 €"))
    assert not ok and "over the 200 € budget" in feedback
    assert g(FakeOutput("cheap!"))[0] is False


def test_calculator_computes_and_refuses_non_maths():
    assert calculator.run("4 * 25 + 30") == "130"
    assert calculator.run("(10 + 5) / 2") == "7.5"
    assert calculator.run("import os").startswith("Error")


def test_web_search_fake_mode():
    assert "example.org" in w.web_search.run("cheap things to do")


def test_journal_roundtrip(capsys):
    assert w.read_journal() == []
    assert "first mission" in w.recall_lessons()
    w.remember_lesson.run("The group loves street food.")
    w.remember_lesson.run("The group loves street food.")  # duplicate ignored
    w.remember_lesson.run("No museums.")
    assert [e["lesson"] for e in w.read_journal()] == ["The group loves street food.", "No museums."]
    assert w.recall_lessons() == "- The group loves street food.\n- No museums."
    w.show_journal()
    assert "2 lessons" in capsys.readouterr().out
    w.clear_journal()
    assert w.read_journal() == []


def _run_with_office(crew, inputs):
    office = PixelOffice()
    office.start([a.role for a in crew.agents], "test")
    _OfficeListener.target = office
    try:
        crew.kickoff(inputs=inputs)
    finally:
        time.sleep(0.8)
        _OfficeListener.target = None
    return [e["kind"] for e in office.events], office.events


def test_office_sees_a_full_crew_run():
    researcher = w.Agent(role="Trip researcher", goal="g", backstory="b", tools=[w.web_search], llm=w.llm)
    planner = w.Agent(role="Trip planner", goal="g", backstory="b", allow_delegation=True, llm=w.llm)
    t1 = w.Task(description="Research {destination}", expected_output="list", agent=researcher)
    t2 = w.Task(description="Plan {destination}", expected_output="plan", agent=planner, context=[t1],
                guardrail=make_budget_guardrail(200))
    kinds, events = _run_with_office(w.Crew(agents=[researcher, planner], tasks=[t1, t2]), {"destination": "Lyon"})
    for expected in ("crew_start", "agent_start", "tool_start", "delegate", "guard_start", "guard_done",
                     "agent_done", "crew_done"):
        assert expected in kinds, (expected, kinds)
    delegate = next(e for e in events if e["kind"] == "delegate")
    assert delegate["agent"] == "Trip planner" and delegate["target"] == "Trip researcher"
    assert all("t" in e for e in events)


def test_guardrail_rejection_is_shown_then_crew_stops():
    officer = w.Agent(role="Budget officer", goal="g", backstory="b", llm=w.llm)
    task = w.Task(description="Budget", expected_output="TOTAL", agent=officer,
                  guardrail=make_budget_guardrail(60), guardrail_max_retries=1)
    with pytest.raises(Exception):
        _run_with_office(w.Crew(agents=[officer], tasks=[task]), {})


def test_run_crew_never_raises_and_reports(capsys):
    officer = w.Agent(role="Budget officer", goal="g", backstory="b", llm=w.llm)
    task = w.Task(description="Budget", expected_output="TOTAL", agent=officer,
                  guardrail=make_budget_guardrail(60), guardrail_max_retries=1)
    assert w.run_crew(w.Crew(agents=[officer], tasks=[task])) is None
    assert "stopped with an error" in capsys.readouterr().out


def test_replay_needs_no_model():
    office = PixelOffice()
    office.replay([{"kind": "crew_start"}, {"kind": "agent_start", "agent": "A"}, {"kind": "crew_done"}])
    assert [e["kind"] for e in office.history] == ["crew_start", "agent_start", "crew_done"]


def test_editing_a_backstory_between_runs_is_not_ignored():
    # Regression: CrewAI rebuilds role/goal/backstory from the copy saved at the first
    # run, so `agent.backstory = ...` was silently ignored on the next run.
    guide = w.Agent(role="Guide", goal="g", backstory="A normal guide in {destination}.", llm=w.llm)
    crew = w.Crew(agents=[guide], tasks=[w.Task(description="Ideas for {destination}", expected_output="3", agent=guide)])
    w.run_crew(crew, inputs={"destination": "Lyon"}, show_office=False)
    guide.backstory = "A grumpy pirate in {destination}."
    w.run_crew(crew, inputs={"destination": "Lyon"}, show_office=False)
    assert guide.backstory == "A grumpy pirate in Lyon."


# ---------------------------------------------------------------------------
# Visuals, the AI judge and the boss-level checker
# ---------------------------------------------------------------------------
PLAN = """**Day 1**
- Morning: Walk in the old town (free)
- Lunch: Street food, 12 €
**Day 2**
- Afternoon: Bike tour, 10 €"""


def _capture(monkeypatch):
    import workshop.visuals as v
    shown = []
    monkeypatch.setattr(v, "_show", shown.append)
    return shown


def test_trip_card_reads_days_prices_and_total(monkeypatch):
    from workshop import show_trip_card
    shown = _capture(monkeypatch)
    show_trip_card(PLAN, "Hostel 25 €\nTOTAL: 140 €", destination="Lyon", max_budget=200)
    page = shown[0]
    assert "Day 1" in page and "Day 2" in page and "12 €" in page
    assert "140 € / 200 €" in page and "within budget" in page


def test_trip_card_falls_back_on_free_text(monkeypatch):
    from workshop import show_trip_card
    shown = _capture(monkeypatch)
    show_trip_card("Just go to the beach.", None, max_budget=100)
    show_trip_card(None)
    assert "Just go to the beach." in shown[0] and len(shown) == 2


def test_compare_trips_marks_changes(monkeypatch):
    from workshop import compare_trips
    shown = _capture(monkeypatch)
    compare_trips(PLAN, PLAN.replace("Bike tour", "Football match"), "- Loves football")
    assert "line-through" in shown[0] and "Football match" in shown[0] and "Loves football" in shown[0]
    compare_trips(None, None)  # failed runs must not crash


def test_badge_needs_a_name(monkeypatch, capsys):
    from workshop import show_badge
    shown = _capture(monkeypatch)
    show_badge("...")
    assert not shown and "✋" in capsys.readouterr().out
    show_badge("Sam", boss_mission="My crew")
    assert "Sam" in shown[0] and "Boss level" in shown[0] and "Memory" in shown[0]


def test_ai_judge_and_blanks(capsys):
    from workshop import ai_judge
    assert ai_judge("No bars.", "...") is None
    assert ai_judge("...", "A plan") is None
    assert ai_judge("No bars.", "Day 1: a picnic.") is True  # the fake judge accepts
    assert "LiteAgent" not in capsys.readouterr().out          # CrewAI's log boxes stay hidden


def test_ready_to_run_spots_blanks(capsys):
    from workshop import Agent, Crew, Task, llm, ready_to_run
    a = Agent(role="...", goal="g", backstory="b", llm=llm)
    t = Task(description="d", expected_output="...", agent=a)
    assert ready_to_run(Crew(agents=[a], tasks=[t])) is False
    assert "agent 1: role" in capsys.readouterr().out
    a.role, t.expected_output = "Writer", "A poem"
    assert ready_to_run(Crew(agents=[a], tasks=[t])) is True


def test_french_mode(monkeypatch, capsys):
    from workshop import Agent, Crew, Task, check, llm, show_badge
    from workshop.office import _answer_in_french
    shown = _capture(monkeypatch)
    monkeypatch.setenv("WORKSHOP_LANG", "fr")
    show_badge("Léa")
    check(False, hint="essaie")
    assert "Architecte d'agents" in shown[0] and "Pas encore" in capsys.readouterr().out
    a = Agent(role="Guide", goal="g", backstory="b", llm=llm)
    task = Task(description="Propose 3 idées.", expected_output="3 lignes", agent=a)
    _answer_in_french(Crew(agents=[a], tasks=[task]))
    _answer_in_french(Crew(agents=[a], tasks=[task]))
    assert task.description.count("Réponds toujours en français.") == 1
