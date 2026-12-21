#!/usr/bin/env bash
# Start the workshop: double-click this file on a Mac, or run:  bash start_workshop.command
# It starts the AI model (Ollama) if needed, opens JupyterLab, and stops Ollama when you close it.
cd "$(dirname "$0")" || exit 1
KIT_DIR="$(pwd)"
MODEL="${WORKSHOP_MODEL:-qwen2.5:7b}"
OLLAMA="http://localhost:11434"
export OLLAMA_MODELS="$KIT_DIR/.ollama"   # the model lives inside this folder

pause_and_exit() { echo; read -r -p "Press Enter to close this window." _; exit 1; }

if [ ! -x .venv/bin/jupyter ]; then
  echo "The workshop isn't set up yet. Run first:  bash setup/setup_mac_linux.sh"
  pause_and_exit
fi

STARTED_OLLAMA=""
if curl -s "$OLLAMA/api/tags" >/dev/null 2>&1; then
  echo "🦙 Ollama is already running."
else
  if ! command -v ollama >/dev/null 2>&1; then
    echo "Ollama isn't installed. Install it (e.g. brew install ollama), then try again."
    pause_and_exit
  fi
  echo "🦙 Starting Ollama (the AI model stays inside this folder)..."
  ollama serve >"$KIT_DIR/.ollama-server.log" 2>&1 &
  STARTED_OLLAMA=$!
  for _ in $(seq 1 30); do curl -s "$OLLAMA/api/tags" >/dev/null 2>&1 && break; sleep 1; done
  if ! curl -s "$OLLAMA/api/tags" >/dev/null 2>&1; then
    echo "Ollama didn't start. Details in .ollama-server.log"
    pause_and_exit
  fi
fi

stop_ollama() {
  if [ -n "$STARTED_OLLAMA" ]; then
    kill "$STARTED_OLLAMA" 2>/dev/null && echo "🦙 Ollama stopped."
    STARTED_OLLAMA=""
  fi
}
trap stop_ollama EXIT HUP TERM   # not INT: Jupyter asks before quitting on Ctrl+C

if ! curl -s "$OLLAMA/api/tags" | grep -q "\"$MODEL\""; then
  echo "⚠️  The model $MODEL isn't downloaded here. Run: bash setup/setup_mac_linux.sh"
fi

# shellcheck disable=SC1091
source .venv/bin/activate
echo "🚀 Opening JupyterLab in your browser."
echo "   When you're done: close the browser tab, then press Ctrl+C twice here (or close this window)."
jupyter lab level1_roleplay.ipynb
