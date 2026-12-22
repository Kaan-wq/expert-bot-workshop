"""
The pixel office: a little animated office where you watch your agents work.

How it works: while a crew runs, CrewAI announces everything that happens as
"events" (an agent starts, uses a tool, a guardrail checks its work...).
We listen to those events and send them to the drawing in the notebook.
"""
import os
import threading
import time

from .i18n import lang, t

from crewai.events import BaseEventListener

COLORS = ["#E9A23B", "#2A6F97", "#11786A", "#C2552E", "#7B5EA7", "#3E8E5A"]
DELEGATION_TOOLS = {"delegate work to coworker", "ask question to coworker"}

try:
    import anywidget
    import traitlets

    _JS = open(os.path.join(os.path.dirname(__file__), "pixel_office.js"), encoding="utf-8").read()

    class PixelOffice(anywidget.AnyWidget):
        """The animated office. `run_crew` creates and shows one for you."""

        _esm = _JS
        agents = traitlets.List([]).tag(sync=True)
        title = traitlets.Unicode("Mission control").tag(sync=True)
        lang = traitlets.Unicode("en").tag(sync=True)
        history = traitlets.List([]).tag(sync=True)

        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            self.lang = lang()
            self.events = []
            self._lock = threading.Lock()

        def start(self, roles, title=None):
            self.agents = [{"role": r, "color": COLORS[i % len(COLORS)]} for i, r in enumerate(roles)]
            if title:
                self.title = title
            with self._lock:
                self.events = []
            self.send({"type": "reset", "agents": self.agents, "title": self.title})

        def push(self, event):
            with self._lock:
                self.events.append(event)
            self.send({"type": "event", "event": event})

        def finish(self):
            # saved with the notebook, so the office can be redrawn when reopened
            with self._lock:
                self.history = list(self.events)

        def replay(self, events, roles=None, title=None):
            """Play recorded events again (no AI model needed)."""
            roles = roles or sorted({e["agent"] for e in events if e.get("agent")})
            self.start(roles, title)
            t0 = time.time()
            for i, e in enumerate(events):
                self.push(dict(e, t=t0 + i * 0.001))
            self.finish()

    HAS_WIDGET = True
except ImportError:  # pragma: no cover - only without anywidget
    HAS_WIDGET = False

    class PixelOffice:  # text-only fallback
        def __init__(self, **kwargs):
            self.events = []
            self.title = kwargs.get("title", "Mission control")

        def start(self, roles, title=None):
            self.events = []
            print("🏢 Office:", ", ".join(roles))

        def push(self, event):
            self.events.append(event)
            print(_describe(event))

        def finish(self):
            pass

        def replay(self, events, roles=None, title=None):
            for e in events:
                self.push(e)


def _describe(e):
    icons = {"crew_start": "🚀", "agent_start": "🧑‍💼", "tool_start": "🔧", "delegate": "🤝",
             "guard_start": "🛡️", "guard_done": "✅" if e.get("ok") else "❌", "agent_done": "📄",
             "crew_done": "🎉", "error": "⚠️"}
    return f"{icons.get(e['kind'], '·')} {e.get('agent') or ''} {e['kind']} {e.get('detail') or ''}".strip()


# ---------------------------------------------------------------------------
# Listening to CrewAI
# ---------------------------------------------------------------------------
def _role(event):
    for attr in ("agent_role",):
        v = getattr(event, attr, None)
        if v:
            return str(v)
    for attr in ("agent", "from_agent"):
        a = getattr(event, attr, None)
        if a is not None and getattr(a, "role", None):
            return str(a.role)
    return None


def _task_label(task):
    if task is None:
        return ""
    name = getattr(task, "name", None) or getattr(task, "description", "") or ""
    name = " ".join(str(name).split())
    return name if len(name) <= 48 else name[:46] + "…"


def _ts(event):
    ts = getattr(event, "timestamp", None)
    return ts.timestamp() if ts is not None else time.time()


class _OfficeListener(BaseEventListener):
    target = None  # the PixelOffice currently showing a run

    def setup_listeners(self, bus):
        import crewai.events as ev

        def on(name, handler):
            cls = getattr(ev, name, None)
            if cls is None:
                return

            def wrapped(source, event, *rest):
                office = _OfficeListener.target
                if office is None:
                    return
                try:
                    out = handler(event)
                except Exception:  # never let the drawing break a run
                    return
                if out:
                    out.setdefault("t", _ts(event))
                    office.push(out)

            bus.on(cls)(wrapped)

        on("CrewKickoffStartedEvent", lambda e: {"kind": "crew_start"})
        on("AgentExecutionStartedEvent", lambda e: {"kind": "agent_start", "agent": _role(e), "detail": _task_label(e.task)})
        on("LLMCallStartedEvent", lambda e: {"kind": "thinking", "agent": _role(e)} if _role(e) else None)
        on("ToolUsageStartedEvent", self._tool_start)
        on("ToolUsageFinishedEvent", lambda e: {"kind": "tool_done", "agent": _role(e), "detail": e.tool_name})
        on("ToolUsageErrorEvent", lambda e: {"kind": "error", "agent": _role(e), "detail": f"tool {e.tool_name} failed"})
        on("LLMGuardrailStartedEvent", lambda e: {"kind": "guard_start", "agent": _role(e)})
        on("LLMGuardrailCompletedEvent", lambda e: {"kind": "guard_done", "agent": _role(e), "ok": bool(e.success),
                                                     "detail": str(e.error or "")[:120]})
        on("AgentExecutionCompletedEvent", lambda e: {"kind": "agent_done", "agent": _role(e)})
        on("AgentExecutionErrorEvent", lambda e: {"kind": "error", "agent": _role(e), "detail": str(e.error)[:120]})
        on("CrewKickoffCompletedEvent", lambda e: {"kind": "crew_done"})
        on("CrewKickoffFailedEvent", lambda e: {"kind": "error", "detail": str(e.error)[:120]})

    @staticmethod
    def _tool_start(e):
        name = str(e.tool_name)
        if name.strip().lower().replace("_", " ") in DELEGATION_TOOLS:
            args = e.tool_args if isinstance(e.tool_args, dict) else {}
            return {"kind": "delegate", "agent": _role(e), "target": str(args.get("coworker", "")),
                    "detail": name}
        return {"kind": "tool_start", "agent": _role(e), "detail": name}


_listener = _OfficeListener()


# ---------------------------------------------------------------------------
# Running a crew
# ---------------------------------------------------------------------------
def _kickoff_in_thread(crew, inputs):
    """Jupyter runs its own async loop, and CrewAI refuses to start a crew from inside it.
    So the crew runs in a separate thread, and we wait for it here."""
    box = {}

    def work():
        try:
            box["result"] = crew.kickoff(inputs=inputs)
        except BaseException as error:  # re-raised in the notebook's thread
            box["error"] = error

    worker = threading.Thread(target=work, name="crew-run", daemon=True)
    worker.start()
    worker.join()
    if "error" in box:
        raise box["error"]
    return box["result"]


def _respect_edited_identities(crew):
    """CrewAI saves an agent's role, goal and backstory the first time it runs, and
    rebuilds them from that saved copy on every later run. So `agent.backstory = "..."`
    between two runs would be silently ignored. If something was edited since the last
    run, forget the saved copy so CrewAI uses the new text."""
    for agent in crew.agents:
        last = getattr(agent, "_workshop_last_identity", None)
        now = (agent.role, agent.goal, agent.backstory)
        if last is not None and now != last:
            for field in ("_original_role", "_original_goal", "_original_backstory"):
                if hasattr(agent, field):
                    setattr(agent, field, None)


def _remember_identities(crew):
    for agent in crew.agents:
        try:
            object.__setattr__(agent, "_workshop_last_identity", (agent.role, agent.goal, agent.backstory))
        except Exception:
            pass


_FR_RULE = "Réponds toujours en français."


def _answer_in_french(crew):
    """French mode: ask every task to answer in French (CrewAI's own instructions are in English)."""
    if lang() != "fr":
        return
    for task in crew.tasks:
        for attr in ("description", "_original_description"):
            text = getattr(task, attr, None)
            if text and _FR_RULE not in text:
                setattr(task, attr, text + "\n\n" + _FR_RULE)


def run_crew(crew, inputs=None, title=None, show_office=True):
    """Run a crew while showing it in the pixel office. Returns CrewAI's result."""
    from IPython.display import Markdown, display

    _respect_edited_identities(crew)

    office = PixelOffice()
    roles = [a.role for a in crew.agents]
    if show_office:
        display(office)
    office.start(roles, title or t("Plan the trip", "Organiser le voyage"))
    _answer_in_french(crew)
    _OfficeListener.target = office
    started = time.time()
    try:
        result = _kickoff_in_thread(crew, inputs or {})
    except Exception as error:
        office.push({"kind": "error", "detail": str(error)[:150], "t": time.time()})
        if "guardrail" in str(error).lower():
            print(t("🛡️ The crew stopped with an error: the guardrail rejected the work every time,",
                    "🛡️ L'équipe s'est arrêtée : le garde-fou a refusé le travail à chaque essai,"))
            print(t("   so the crew stopped instead of giving you a wrong answer. That's the guardrail doing its job!",
                    "   donc l'équipe s'arrête au lieu de te donner une mauvaise réponse. Le garde-fou fait son travail !"))
            print(t("   Last feedback:", "   Dernier retour :"), str(error).split("Last error:")[-1].strip()[:300])
            print(t("💡 Make the task possible (e.g. a less extreme budget) or improve the agent's backstory, then run again.",
                    "💡 Rends la tâche possible (par ex. un budget moins extrême) ou améliore l'histoire de l'agent, puis relance."))
        else:
            print(t("⚠️ The crew stopped with an error:", "⚠️ L'équipe s'est arrêtée avec une erreur :"))
            print("  ", str(error)[:400])
            print(t("💡 Is the Ollama app running? Then run the cell again: small AI models sometimes stumble.",
                    "💡 Ollama tourne-t-il ? Relance la cellule : les petits modèles d'IA trébuchent parfois."))
        return None
    finally:
        time.sleep(0.6)  # let the last events arrive
        _OfficeListener.target = None
        office.finish()
        _remember_identities(crew)
    seconds = time.time() - started
    display(Markdown(f"**🏁 {t('Final answer', 'Réponse finale')}** _({t('took', 'en')} {seconds:.0f} s)_\n\n---\n\n{result.raw}"))
    return result


def show_each_step(result):
    """Print what every agent produced, in order."""
    from IPython.display import Markdown, display

    if result is None:
        print(t("No result to show.", "Aucun résultat à afficher."))
        return
    for out in result.tasks_output:
        display(Markdown(f"#### 🧑‍💼 {out.agent}\n\n{out.raw}\n\n---"))
