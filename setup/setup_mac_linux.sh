#!/usr/bin/env bash
# Setup for the "Build your own AI crew" workshop: macOS or Linux.
# Run it ONCE, with internet, from the repo folder:   bash setup/setup_mac_linux.sh
set -euo pipefail

cd "$(dirname "$0")/.."
KIT_DIR="$(pwd)"
MODEL="${WORKSHOP_MODEL:-qwen2.5:7b}"

if command -v uv >/dev/null 2>&1; then
  # Clean mode: uv puts Python 3.12 AND every package inside this folder (.uv/ and .venv/).
  # Nothing is installed on the system; the cleanup script deletes both folders.
  echo "== 1/5  Using uv: Python 3.12 goes inside this folder =="
  export UV_PYTHON_INSTALL_DIR="$KIT_DIR/.uv/python"
  export UV_CACHE_DIR="$KIT_DIR/.uv/cache"
  export UV_PYTHON_PREFERENCE=only-managed
  export UV_PYTHON_BIN_DIR="$KIT_DIR/.uv/bin"   # never put python shortcuts in ~/.local/bin
  echo "== 2/5  Creating the workshop environment (.venv) =="
  uv venv --python 3.12 .venv                    # downloads Python 3.12 into .uv/python
  uv pip install --python .venv/bin/python -r setup/requirements.txt
  # shellcheck disable=SC1091
  source .venv/bin/activate
else
  echo "== 1/5  Finding Python 3.10 to 3.13 (CrewAI doesn't support 3.14 yet) =="
  echo "(Tip: install uv first, e.g. 'brew install uv', to keep Python inside this folder.)"
  PY=""
  for candidate in "${PYTHON:-}" python3.12 python3.13 python3.11 python3.10 python3; do
    [ -z "$candidate" ] && continue
    if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,13) else 1)'; then
      PY="$candidate"; break
    fi
  done
  if [ -z "$PY" ]; then
    echo "No Python between 3.10 and 3.13 found. Easiest: 'brew install uv' (or see https://docs.astral.sh/uv/), then run this again."
    exit 1
  fi
  "$PY" --version
  echo "== 2/5  Creating the workshop environment (.venv) =="
  "$PY" -m venv .venv
  # shellcheck disable=SC1091
  source .venv/bin/activate
  python -m pip install --upgrade pip
  pip install -r setup/requirements.txt
fi

echo "== 3/5  Checking Ollama =="
if ! command -v ollama >/dev/null 2>&1; then
  echo "Ollama is not installed. Install it from https://ollama.com/download , open it once, then run this script again."
  exit 1
fi

echo "== 4/5  Downloading the AI model $MODEL into this folder (about 4.7 GB for qwen2.5:7b) =="
export OLLAMA_MODELS="$KIT_DIR/.ollama"
TEMP_OLLAMA=""
if ! curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
  ollama serve >"$KIT_DIR/.ollama-server.log" 2>&1 &
  TEMP_OLLAMA=$!
  for _ in $(seq 1 30); do curl -s http://localhost:11434/api/tags >/dev/null 2>&1 && break; sleep 1; done
fi
ollama pull "$MODEL"
[ -n "$TEMP_OLLAMA" ] && kill "$TEMP_OLLAMA" 2>/dev/null

echo "== 5/5  Making the start button double-clickable =="
chmod +x start_workshop.command

echo
echo "Done! Now check the laptop with a real dry run (a few minutes, Ollama must be running:"
echo "start it with: OLLAMA_MODELS=\"$KIT_DIR/.ollama\" ollama serve   in another window):"
echo "   source .venv/bin/activate && python setup/check_setup.py"
echo "On the day, double-click start_workshop.command (or run: bash start_workshop.command)."
echo "It starts Ollama by itself and opens the workshop."
