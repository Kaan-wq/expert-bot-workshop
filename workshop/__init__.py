"""
The workshop's "engine room". The notebooks start with:

    from workshop import *

which gives you CrewAI's building blocks (Agent, Task, Crew, tool) plus a few helpers:
the AI model to use, a web search tool, the crew journal (memory), and the pixel office.

Everything here is plain, commented Python. You don't need to read it, but you can!
"""
import os

# Keep CrewAI quiet and offline-friendly: no telemetry, no cloud tracing prompts.
os.environ.setdefault("CREWAI_DISABLE_TELEMETRY", "true")
os.environ.setdefault("CREWAI_TRACING_ENABLED", "false")
os.environ.setdefault("OTEL_SDK_DISABLED", "true")
os.environ.setdefault("CREWAI_STORAGE_DIR", os.path.join(os.getcwd(), ".crewai"))

import logging

logging.getLogger("crewai").setLevel(logging.ERROR)

from crewai import Agent, Crew, Process, Task  # noqa: E402
from crewai.tools import tool  # noqa: E402

from .checks import check  # noqa: E402
from .journal import clear_journal, read_journal, recall_lessons, remember_lesson, show_journal  # noqa: E402
from .model import MODEL, creative_llm, llm  # noqa: E402
from .office import PixelOffice, run_crew, show_each_step  # noqa: E402
from .ready_made import FakeOutput, calculator, find_total, make_budget_guardrail  # noqa: E402
from .tools import web_search  # noqa: E402

__all__ = [
    "Agent", "Task", "Crew", "Process", "tool",
    "llm", "creative_llm", "MODEL", "run_crew", "show_each_step", "PixelOffice", "web_search",
    "remember_lesson", "recall_lessons", "read_journal", "show_journal", "clear_journal",
    "check", "find_total", "FakeOutput",
]
