#!/usr/bin/env bash
# Start the workshop: double-click this file on a Mac, or run:  bash start_workshop.command
# It starts the AI model (Ollama) if needed, opens JupyterLab, and stops Ollama when you close it.
cd "$(dirname "$0")" || exit 1
KIT_DIR="$(pwd)"
MODEL="${WORKSHOP_MODEL:-qwen2.5:7b}"
FIRST="level1_roleplay.ipynb"
case "${WORKSHOP_LANG:-}" in fr*) FIRST="fr/niveau1_jeu_de_role.ipynb" ;; esac
OLLAMA_URL="http://localhost:11434"
export OLLAMA_MODELS="$KIT_DIR/.ollama"   # the model lives inside this folder

pause_and_exit() { echo; read -r -p "Press Enter to close this window." _; exit 1; }
answering() { curl -s "$OLLAMA_URL/api/tags" >/dev/null 2>&1; }
has_model() { curl -s "$OLLAMA_URL/api/tags" | grep -q "\"$MODEL\""; }

if [ ! -x .venv/bin/python ]; then
  echo "The workshop isn't set up yet. Run first:  bash setup/setup_mac_linux.sh"
  pause_and_exit
fi

STARTED_OLLAMA=""
if answering; then
  if has_model; then
    echo "🦙 Ollama is already running."
  else
    echo "Another Ollama is running without the workshop's model (probably the Ollama app)."
    echo "Quit it (menu bar llama icon › Quit Ollama), then start the workshop again."
    pause_and_exit
  fi
else
  if command -v ollama >/dev/null 2>&1; then OLLAMA="$(command -v ollama)"; else OLLAMA="$KIT_DIR/.ollama/app/ollama"; fi
  if [ ! -x "$OLLAMA" ]; then
    echo "Ollama isn't installed. Run first:  bash setup/setup_mac_linux.sh"
    pause_and_exit
  fi
  echo "🦙 Starting Ollama (the AI model stays inside this folder)..."
  "$OLLAMA" serve >"$KIT_DIR/.ollama-server.log" 2>&1 &
  STARTED_OLLAMA=$!
  for _ in $(seq 1 30); do answering && break; sleep 1; done
  if ! answering; then
    echo "Ollama didn't start. Details in .ollama-server.log"
    kill "$STARTED_OLLAMA" 2>/dev/null
    pause_and_exit
  fi
  has_model || echo "⚠️  The model $MODEL isn't downloaded here. Run: bash setup/setup_mac_linux.sh"
fi

stop_ollama() {
  if [ -n "$STARTED_OLLAMA" ]; then
    kill "$STARTED_OLLAMA" 2>/dev/null && echo "🦙 Ollama stopped."
    STARTED_OLLAMA=""
  fi
}
trap stop_ollama EXIT HUP TERM   # not INT: Jupyter asks before quitting on Ctrl+C

if [ -n "${WORKSHOP_START_SMOKE:-}" ]; then   # used by the automatic tests instead of opening JupyterLab
  .venv/bin/python -c "import json, os, urllib.request; import workshop; tags = json.load(urllib.request.urlopen('http://localhost:11434/api/tags')); names = [m['name'] for m in tags['models']]; model = os.environ.get('WORKSHOP_MODEL', 'qwen2.5:7b'); assert model in names, names; print('workshop imports fine; Ollama answers with', model)"
  exit $?
fi

echo "🚀 Opening JupyterLab in your browser."
echo "   When you're done: close this window (or press Ctrl+C twice)."
.venv/bin/python -m jupyter lab "$FIRST"
