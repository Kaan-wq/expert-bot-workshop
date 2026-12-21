"""
Ready-made versions of what you build during the levels, so every level can
start fresh even if an earlier one didn't go perfectly.
"""
import re

from crewai.tools import tool


@tool("calculator")
def calculator(expression: str) -> str:
    """Compute a maths expression, for example '4 * 25 + 30'.
    Use it for EVERY addition or multiplication of prices: never do maths in your head."""
    allowed = set("0123456789+-*/(). ")
    if not expression or any(ch not in allowed for ch in expression):
        return "Error: only numbers and + - * / ( ) are allowed."
    try:
        return str(round(eval(expression), 2))  # safe: only digits and operators can reach this line
    except Exception:
        return "Error: that expression doesn't compute. Check the brackets."


def find_total(text):
    """Find the number in a line like 'TOTAL: 185 €' (returns None if there's no such line)."""
    match = re.search(r"TOTAL\s*:?\s*€?\s*([0-9]+(?:[.,][0-9]+)?)", str(text), re.IGNORECASE)
    if not match:
        return None
    return float(match.group(1).replace(",", "."))


class FakeOutput:
    """A pretend agent answer, to test a guardrail without waiting for the AI."""

    def __init__(self, text):
        self.raw = text

    def __repr__(self):
        return f"FakeOutput({self.raw!r})"


def make_budget_guardrail(budget):
    """The budget guardrail from level 4, for a given budget in €."""

    def budget_guardrail(output):
        total = find_total(output.raw)
        if total is None:
            return (False, "Your answer must end with a line exactly like 'TOTAL: 180 €'.")
        if total > budget:
            return (False, f"The total is {total:g} €, which is over the {budget} € budget. Choose cheaper options.")
        return (True, output.raw)

    return budget_guardrail
