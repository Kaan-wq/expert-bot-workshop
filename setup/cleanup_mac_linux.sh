#!/usr/bin/env bash
# Remove what the workshop left on this computer. Run it from the repo folder:
#   bash setup/cleanup_mac_linux.sh            -> workshop files + CrewAI's key + the AI model
#   bash setup/cleanup_mac_linux.sh --keep-model   -> same, but keep the AI model
# It never touches anything that isn't the workshop's. At the end it lists what's left,
# with how to remove it (the Ollama app and Python are apps you installed yourself).
set -uo pipefail

cd "$(dirname "$0")/.."
KIT_DIR="$(pwd)"
MODEL="${WORKSHOP_MODEL:-qwen2.5:7b}"
KEEP_MODEL=0
[ "${1:-}" = "--keep-model" ] && KEEP_MODEL=1

removed() { echo "🧹 removed: $1"; }
remove() { if [ -e "$1" ]; then rm -rf "$1" && removed "$1"; fi; }

echo "== Stopping the workshop (JupyterLab and Ollama started from this folder) =="
pkill -f "$KIT_DIR/.venv/bin/" 2>/dev/null && echo "stopped JupyterLab" || echo "JupyterLab not running"
pkill -f "ollama serve" 2>/dev/null && echo "stopped Ollama" || true

echo "== Workshop files in $KIT_DIR =="
remove "$KIT_DIR/.venv"
remove "$KIT_DIR/.uv"
remove "$KIT_DIR/.ollama"   # the model, when Ollama was started with OLLAMA_MODELS inside the folder
remove "$KIT_DIR/.crewai"
remove "$KIT_DIR/solutions/.crewai"
remove "$KIT_DIR/crew_journal.json"
remove "$KIT_DIR/solutions/crew_journal.json"
remove "$KIT_DIR/setup/_check_journal.json"
remove "$KIT_DIR/.ollama-server.log"
find "$KIT_DIR" -name ".ipynb_checkpoints" -type d -prune -exec rm -rf {} + 2>/dev/null
find "$KIT_DIR" -name "__pycache__" -type d -prune -exec rm -rf {} + 2>/dev/null

echo "== CrewAI's key file (outside the folder) =="
if [ "$(uname)" = "Darwin" ]; then DATA="$HOME/Library/Application Support"; else DATA="${XDG_DATA_HOME:-$HOME/.local/share}"; fi
remove "$DATA/crewai/credentials"
rmdir "$DATA/crewai" 2>/dev/null && removed "$DATA/crewai (empty)"

echo "== The AI model =="
if [ "$KEEP_MODEL" = 1 ]; then
  echo "kept $MODEL (--keep-model)"
elif command -v ollama >/dev/null 2>&1; then
  ollama rm "$MODEL" >/dev/null 2>&1 && removed "Ollama model $MODEL" || echo "model $MODEL not found (already removed, or Ollama is closed: open it and run this again)"
fi

echo
echo "== What's left =="
left=0
if command -v ollama >/dev/null 2>&1 || [ -d "/Applications/Ollama.app" ]; then
  left=1
  echo "• Ollama is still installed. If you installed it with Homebrew: brew uninstall ollama"
  echo "  If you installed the app instead, to remove it completely:"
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
  echo "• uv (the installer you used): brew uninstall uv   (if you installed it with Homebrew)"
fi
echo "• Python: if you used uv, it was inside the folder and is already gone. Otherwise you installed it yourself."
echo "• The workshop folder itself: delete $KIT_DIR when you no longer need it."
[ "$left" = 0 ] && echo "✨ Nothing else from the workshop is left."
