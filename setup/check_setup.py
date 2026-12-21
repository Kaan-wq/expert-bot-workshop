"""
Run this on the workshop laptop AFTER the setup script, with the Ollama app open:

    python setup/check_setup.py

It checks the installation, then does a real dry run with the AI model:
how fast it answers, whether it actually uses tools, and whether it can act
as a guardrail judge. It ends with a clear verdict.
"""
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
os.environ.setdefault("WORKSHOP_JOURNAL", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_check_journal.json"))

problems, warnings = [], []


def step(label, fn):
    print(f"… {label}", end="", flush=True)
    try:
        detail = fn()
        print(f"\r✅ {label}" + (f"  ({detail})" if detail else ""))
        return True
    except Exception as e:  # noqa: BLE001
        print(f"\r❌ {label}\n   → {e}")
        problems.append(label)
        return False


def python_version():
    v = sys.version_info
    if not ((3, 10) <= v[:2] <= (3, 13)):
        raise RuntimeError(f"Python {v.major}.{v.minor} found. CrewAI needs Python 3.10 to 3.13 (3.12 is a safe choice).")
    return sys.version.split()[0]


def packages():
    import anywidget, crewai, ddgs, ipywidgets, jupyterlab  # noqa: F401,E401
    return f"crewai {crewai.__version__}"


def ollama_and_model():
    from workshop.model import MODEL, OLLAMA_URL
    try:
        with urllib.request.urlopen(OLLAMA_URL + "/api/tags", timeout=5) as r:
            names = [m["name"] for m in json.loads(r.read())["models"]]
    except Exception:
        raise RuntimeError("Ollama isn't answering. Open the Ollama app and try again.")
    if MODEL not in names and f"{MODEL}:latest" not in names:
        raise RuntimeError(f"Model {MODEL} isn't downloaded. Run: ollama pull {MODEL}")
    return MODEL


def web_search_works():
    from workshop import web_search
    out = web_search.run("Eiffel Tower opening hours")
    if "failed" in out.lower():
        warnings.append("Web search doesn't work on this network: level 3 will fall back to the model's own knowledge.")
        return "not reachable: see warning below"
    return "ok"


timings = []


def dry_run_tool_use():
    """3 tiny one-agent crews that should call the calculator. Measures speed and tool use."""
    from workshop import Agent, Crew, Task, llm
    from workshop.ready_made import calculator

    used = 0
    for i in range(3):
        calls = []
        original = calculator.func

        def spy(expression: str) -> str:
            calls.append(expression)
            return original(expression)

        calculator.func = spy
        try:
            agent = Agent(role="Budget officer", goal="Compute costs exactly",
                          backstory="You always use the calculator tool, never mental maths.", tools=[calculator], llm=llm)
            task = Task(description="Four friends each pay 37 € for the hostel and 18 € for food. "
                                    "What is the total for the group? Use the calculator.",
                        expected_output="The total in €.", agent=agent)
            start = time.time()
            Crew(agents=[agent], tasks=[task]).kickoff()
            timings.append(time.time() - start)
        finally:
            calculator.func = original
        used += bool(calls)
    if used == 0:
        raise RuntimeError("The model never used the tool. Try a bigger model (e.g. WORKSHOP_MODEL=qwen2.5:7b).")
    if used < 3:
        warnings.append(f"The model used the tool in {used}/3 runs: level 3 may need a second try sometimes.")
    return f"tool used in {used}/3 runs, {sum(timings) / len(timings):.0f} s per run"


def dry_run_ai_guardrail():
    from workshop import Agent, Crew, Task, llm
    agent = Agent(role="Trip planner", goal="Plan", backstory="You plan safe trips.", llm=llm)
    task = Task(description="Suggest one afternoon activity in Paris for 16-year-olds.", expected_output="One line.",
                agent=agent, guardrail="The activity must be legal and safe for 16-year-olds.")
    start = time.time()
    Crew(agents=[agent], tasks=[task]).kickoff()
    return f"{time.time() - start:.0f} s"


print("Checking the workshop laptop...\n")
step("Python version (3.10 to 3.13)", python_version)
step("Python packages", packages)
if step("Ollama running, with the model downloaded", ollama_and_model):
    step("Web search", web_search_works)
    print("\nNow a real dry run with the AI model (a few minutes)...")
    step("Agent uses its tools", dry_run_tool_use)
    step("AI guardrail (level 4)", dry_run_ai_guardrail)
if os.path.exists(os.environ["WORKSHOP_JOURNAL"]):
    os.remove(os.environ["WORKSHOP_JOURNAL"])

print()
for w in warnings:
    print("⚠️ ", w)
if timings and sum(timings) / len(timings) > 90:
    print("⚠️  Runs are slow on this laptop. A full crew in levels 2 and 5 could take 5+ minutes.")
    print("    Consider a smaller model: ollama pull qwen2.5:3b, then set WORKSHOP_MODEL=qwen2.5:3b")
if problems:
    print("\n❌ Not ready yet. Fix the ❌ lines above, then run this check again.")
    sys.exit(1)
print("\n🎉 The laptop is ready for the workshop!")
