"""Test an AI guardrail on any text, without running a whole crew (level 4, mission 5)."""
import contextlib
import io

from crewai.tasks.llm_guardrail import LLMGuardrail
from crewai.tasks.task_output import TaskOutput

from .i18n import t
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
        print(t("✋ Write the rule first (replace the ...).", "✋ Écris d'abord la règle (remplace les ...)."))
        return None
    if not text or text.strip() == "...":
        print(t("✋ Write the text to test first (replace the ...).", "✋ Écris d'abord le texte à tester (remplace les ...)."))
        return None
    output = TaskOutput(description=t("A trip plan", "Un plan de voyage"), raw=text, agent=t("Trip planner", "Planificateur"))
    try:
        _quiet_console()
        with contextlib.redirect_stdout(io.StringIO()):  # hide CrewAI's internal log boxes
            ok, feedback = LLMGuardrail(description=rule, llm=llm)(output)
    except Exception as error:  # the small model sometimes fails to answer in the right format
        print(t(f"⚠️ The judge stumbled ({error.__class__.__name__}). Run the cell again.", f"⚠️ Le juge a trébuché ({error.__class__.__name__}). Relance la cellule."))
        return None
    if ok:
        print(t("✅ The AI judge ACCEPTED this text.", "✅ Le juge IA a ACCEPTÉ ce texte."))
    else:
        print(t("❌ The AI judge REJECTED this text.", "❌ Le juge IA a REFUSÉ ce texte."))
        print(t("   Its feedback: ", "   Son retour : ") + str(feedback))
    return bool(ok)
