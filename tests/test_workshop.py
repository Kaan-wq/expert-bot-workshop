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
