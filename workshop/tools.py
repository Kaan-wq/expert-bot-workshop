"""Ready-made tools for the agents."""
import os

from crewai.tools import tool

# Tests (and anyone offline) can set WORKSHOP_FAKE_SEARCH=1 to get canned results.
FAKE_RESULTS = (
    "- Top 10 free things to do: old town walking tour, riverside park, street art district (example.org)\n"
    "- Student discounts: most museums cost 5 to 8 € with a student card (example.org)\n"
    "- Budget food guide: street food and markets from 6 € per meal (example.org)"
)


@tool("web_search")
def web_search(query: str) -> str:
    """Search the internet and return the top results (title, short summary, link).
    Use it to find real, up-to-date facts: prices, opening hours, events, weather."""
    if os.environ.get("WORKSHOP_FAKE_SEARCH"):
        return FAKE_RESULTS
    try:
        from ddgs import DDGS
    except ImportError:
        return "The web search tool isn't installed. Ask the adult to run the setup script again."
    try:
        results = DDGS().text(query, max_results=4)
    except Exception as error:  # no internet, rate limit...
        return f"Web search failed ({error.__class__.__name__}). Answer without it and say that you could not check online."
    if not results:
        return "No results found. Try a shorter or different search."
    lines = []
    for r in results:
        body = (r.get("body") or "").replace("\n", " ")
        lines.append(f"- {r.get('title', '')}: {body[:220]} ({r.get('href', '')})")
    return "\n".join(lines)
