#!/usr/bin/env bash
# Remove what the workshop left on this computer. Run it from the repo folder:
#   bash setup/cleanup_mac_linux.sh               -> everything (Python, packages, Ollama, model)
#   bash setup/cleanup_mac_linux.sh --keep-model  -> same, but keep .ollama (Ollama + model)
# It never touches anything that isn't the workshop's. At the end it lists what's left,
# with how to remove it (the Ollama app and Python are apps you installed yourself).
set -uo pipefail

cd "$(dirname "$0")/.."
KIT_DIR="$(pwd)"
KEEP_MODEL=0
[ "${1:-}" = "--keep-model" ] && KEEP_MODEL=1

removed() { echo "🧹 removed: $1"; }
remove() { if [ -e "$1" ]; then rm -rf "$1" && removed "$1"; fi; }

echo "== Stopping the workshop (JupyterLab and Ollama started from this folder) =="
pkill -f "$KIT_DIR/.venv/bin/" 2>/dev/null && echo "stopped JupyterLab" || echo "JupyterLab not running"
pkill -f "ollama serve" 2>/dev/null && echo "stopped Ollama" || true
sleep 1

echo "== Workshop files in $KIT_DIR =="
remove "$KIT_DIR/.venv"
remove "$KIT_DIR/.uv"
if [ "$KEEP_MODEL" = 1 ]; then echo "kept .ollama (Ollama and the AI model, --keep-model)"; else remove "$KIT_DIR/.ollama"; fi
remove "$KIT_DIR/.crewai"
remove "$KIT_DIR/solutions/.crewai"
remove "$KIT_DIR/crew_journal.json"
remove "$KIT_DIR/solutions/crew_journal.json"
remove "$KIT_DIR/fr/.crewai"
remove "$KIT_DIR/fr/solutions/.crewai"
remove "$KIT_DIR/fr/crew_journal.json"
remove "$KIT_DIR/fr/solutions/crew_journal.json"
remove "$KIT_DIR/setup/_check_journal.json"
remove "$KIT_DIR/.ollama-server.log"
find "$KIT_DIR" -name ".ipynb_checkpoints" -type d -prune -exec rm -rf {} + 2>/dev/null
find "$KIT_DIR" -name "__pycache__" -type d -prune -exec rm -rf {} + 2>/dev/null

echo "== CrewAI's key file (outside the folder) =="
if [ "$(uname)" = "Darwin" ]; then DATA="$HOME/Library/Application Support"; else DATA="${XDG_DATA_HOME:-$HOME/.local/share}"; fi
remove "$DATA/crewai/credentials"
rmdir "$DATA/crewai" 2>/dev/null && removed "$DATA/crewai (empty)"

echo
echo "== What's left =="
left=0
if command -v ollama >/dev/null 2>&1 || [ -d "/Applications/Ollama.app" ]; then
  left=1
  echo "• An Ollama is installed on this computer. If it was installed for the workshop with Homebrew: brew uninstall ollama"
  echo "  If it's the Ollama app instead, to remove it completely:"
  echo "    quit Ollama (menu bar llama icon › Quit), drag /Applications/Ollama.app to the Bin,"
  echo "    then: rm -rf ~/.ollama   (all models)"
  [ -d "$HOME/.ollama/models" ] && echo "    ~/.ollama currently uses $(du -sh "$HOME/.ollama" 2>/dev/null | cut -f1)"
fi
if [ -d "$HOME/Library/Caches/pip" ] || [ -d "$HOME/.cache/pip" ]; then
  left=1
  echo "• pip's download cache (shared with any other Python project): python3 -m pip cache purge"
fi
if command -v uv >/dev/null 2>&1; then
  left=1
  echo "• uv is installed on this computer. If it was installed for the workshop with Homebrew: brew uninstall uv"
fi
echo "• The workshop folder itself: delete $KIT_DIR when you no longer need it."
if [ "$left" = 0 ]; then echo "✨ Nothing else from the workshop is left."; fi
