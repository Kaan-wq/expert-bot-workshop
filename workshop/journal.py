"""
The crew journal: the crew's memory between runs.

It's just a small text file (crew_journal.json) where lessons are written down
after a run and read back before the next one. CrewAI's built-in `memory=True`
does the same idea automatically, with a database. Here you can SEE it happen.
"""
import json
import os
from datetime import datetime

from crewai.tools import tool

from .i18n import t

JOURNAL = os.environ.get("WORKSHOP_JOURNAL", "crew_journal.json")


def read_journal():
    """All lessons saved so far, oldest first."""
    if not os.path.exists(JOURNAL):
        return []
    with open(JOURNAL, encoding="utf-8") as f:
        return json.load(f)


def _write(entries):
    with open(JOURNAL, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)


@tool("remember_lesson")
def remember_lesson(lesson: str) -> str:
    """Write ONE short lesson in the crew journal so the crew does better next time.
    Example: 'The group prefers street food to restaurants.'"""
    lesson = (lesson or "").strip()
    if not lesson:
        return "Nothing saved: the lesson was empty."
    entries = read_journal()
    if any(e["lesson"].lower() == lesson.lower() for e in entries):
        return "Already in the journal."
    entries.append({"lesson": lesson, "saved": datetime.now().strftime("%Y-%m-%d %H:%M")})
    _write(entries)
    return f"Saved in the journal: {lesson}"


def recall_lessons():
    """The lessons as a bullet list, ready to paste into a task description."""
    entries = read_journal()
    if not entries:
        return "(no lessons yet: this is the crew's first mission)"
    return "\n".join(f"- {e['lesson']}" for e in entries)


def show_journal():
    entries = read_journal()
    n = len(entries)
    print(t(f"📓 Crew journal ({n} lesson{'s' if n != 1 else ''})", f"📓 Journal de l'équipe ({n} leçon{'s' if n > 1 else ''})"))
    for e in entries:
        print(f"   • {e['lesson']}   ({e['saved']})")
    if not entries:
        print(t("   (empty)", "   (vide)"))


def clear_journal():
    if os.path.exists(JOURNAL):
        os.remove(JOURNAL)
    print(t("📓 Journal cleared: the crew has forgotten everything.", "📓 Journal effacé : l'équipe a tout oublié."))
