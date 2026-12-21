"""Test an AI guardrail on any text, without running a whole crew (level 4, mission 5)."""
import contextlib
import io

from crewai.tasks.llm_guardrail import LLMGuardrail
from crewai.tasks.task_output import TaskOutput

from .model import llm


def _quiet_console():
    try:
        from crewai.events.event_listener import event_listener

        event_listener.formatter.verbose = False  # a crew run may have turned it back on
    except Exception:
        pass


def ai_judge(rule, text):
    """Ask the same AI judge CrewAI uses for `guardrail="a rule in words"`: does `text` follow `rule`?
    Prints the verdict and returns True (accepted) or False (rejected)."""
    if not rule or rule.strip() == "...":
        print("✋ Write the rule first (replace the ...).")
        return None
    if not text or text.strip() == "...":
        print("✋ Write the text to test first (replace the ...).")
        return None
    output = TaskOutput(description="A trip plan", raw=text, agent="Trip planner")
    try:
        _quiet_console()
        with contextlib.redirect_stdout(io.StringIO()):  # hide CrewAI's internal log boxes
            ok, feedback = LLMGuardrail(description=rule, llm=llm)(output)
    except Exception as error:  # the small model sometimes fails to answer in the right format
        print(f"⚠️ The judge stumbled ({error.__class__.__name__}). Run the cell again.")
        return None
    if ok:
        print("✅ The AI judge ACCEPTED this text.")
    else:
        print("❌ The AI judge REJECTED this text.")
        print(f"   Its feedback: {feedback}")
    return bool(ok)
