"""Which AI model the agents use. Everything runs on this laptop through Ollama."""
import os

from crewai import LLM

# The adult can change the model without touching the notebooks:
#   set WORKSHOP_MODEL=qwen2.5:3b   (Windows)   or   export WORKSHOP_MODEL=qwen2.5:3b   (Mac)
MODEL = os.environ.get("WORKSHOP_MODEL", "qwen2.5:7b")
OLLAMA_URL = os.environ.get("WORKSHOP_OLLAMA_URL", "http://localhost:11434")


def make_llm(temperature=0.3):
    """The 'brain' we give to every agent."""
    return LLM(model=f"ollama/{MODEL}", base_url=OLLAMA_URL, temperature=temperature)


llm = make_llm()
creative_llm = make_llm(temperature=0.9)  # same brain, more imagination
