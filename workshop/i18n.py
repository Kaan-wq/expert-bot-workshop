"""French mode: the French notebooks set WORKSHOP_LANG=fr before importing the workshop."""
import os


def lang():
    return "fr" if os.environ.get("WORKSHOP_LANG", "").lower().startswith("fr") else "en"


def t(en, fr):
    """Pick the English or the French text, depending on the mode."""
    return fr if lang() == "fr" else en
