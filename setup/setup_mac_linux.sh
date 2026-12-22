#!/usr/bin/env bash
# Setup for the "Build your own AI crew" workshop: macOS or Linux.
# Run it ONCE, with internet, from the repo folder:   bash setup/setup_mac_linux.sh
#
# Everything goes INSIDE this folder: Python (.uv/), the packages (.venv/), and Ollama
# with the AI model (.ollama/). If uv or Ollama aren't installed, portable copies are
# downloaded into the folder too. Cleaning up = setup/cleanup_mac_linux.sh, then delete the folder.
set -euo pipefail

cd "$(dirname "$0")/.."
KIT_DIR="$(pwd)"
MODEL="${WORKSHOP_MODEL:-qwen2.5:7b}"
OS="$(uname -s)"
ARCH="$(uname -m)"
fail() { echo; echo "FAILED: $1"; exit 1; }

# ---------------------------------------------------------------------------
echo "== 1/5  Getting uv (it installs Python inside this folder) =="
UV=""
if command -v uv >/dev/null 2>&1; then
  UV="$(command -v uv)"
  echo "using the uv already on this computer: $UV"
elif [ -x "$KIT_DIR/.uv/bin/uv" ]; then
  UV="$KIT_DIR/.uv/bin/uv"
else
  case "$OS-$ARCH" in
    Darwin-arm64) TARGET=aarch64-apple-darwin ;;
    Darwin-x86_64) TARGET=x86_64-apple-darwin ;;
    Linux-x86_64) TARGET=x86_64-unknown-linux-gnu ;;
    Linux-aarch64) TARGET=aarch64-unknown-linux-gnu ;;
    *) TARGET="" ;;
  esac
  if [ -n "$TARGET" ]; then
    echo "downloading a portable uv into .uv/bin (15 MB)"
    mkdir -p "$KIT_DIR/.uv/bin"
    if curl -fL --progress-bar "https://github.com/astral-sh/uv/releases/latest/download/uv-$TARGET.tar.gz" \
        | tar -xz -C "$KIT_DIR/.uv/bin" --strip-components=1; then
      UV="$KIT_DIR/.uv/bin/uv"
    fi
  fi
fi

if [ -n "$UV" ]; then
  export UV_PYTHON_INSTALL_DIR="$KIT_DIR/.uv/python"
  export UV_CACHE_DIR="$KIT_DIR/.uv/cache"
  export UV_PYTHON_PREFERENCE=only-managed
  export UV_PYTHON_BIN_DIR="$KIT_DIR/.uv/bin"   # never put python shortcuts in ~/.local/bin
  echo "== 2/5  Creating the workshop environment (.venv, with Python 3.12 in .uv/) =="
  [ -x .venv/bin/python ] || "$UV" venv --python 3.12 .venv
  "$UV" pip install --python .venv/bin/python -r setup/requirements.txt || fail "installing the Python packages. Check the internet connection and run this again."
else
  echo "Couldn't get uv: looking for a Python 3.10 to 3.13 on this computer instead."
  PY=""
  for candidate in "${PYTHON:-}" python3.12 python3.13 python3.11 python3.10 python3; do
    [ -z "$candidate" ] && continue
    if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,13) else 1)'; then
      PY="$candidate"; break
    fi
  done
  [ -n "$PY" ] || fail "no uv and no Python 3.10-3.13. Install uv (https://docs.astral.sh/uv/) and run this again."
  echo "== 2/5  Creating the workshop environment (.venv) =="
  "$PY" -m venv .venv
  .venv/bin/python -m pip install -r setup/requirements.txt || fail "installing the Python packages."
fi

# ---------------------------------------------------------------------------
echo "== 3/5  Getting Ollama (it runs the AI model) =="
OLLAMA=""
if command -v ollama >/dev/null 2>&1; then
  OLLAMA="$(command -v ollama)"
  echo "using the Ollama already on this computer: $OLLAMA"
elif [ -x "$KIT_DIR/.ollama/app/ollama" ]; then
  OLLAMA="$KIT_DIR/.ollama/app/ollama"
elif [ "$OS" = "Darwin" ]; then
  echo "downloading a portable Ollama into .ollama/app (about 200 MB)"
  mkdir -p "$KIT_DIR/.ollama/app"
  curl -fL --progress-bar "https://github.com/ollama/ollama/releases/latest/download/ollama-darwin.tgz" \
    | tar -xz -C "$KIT_DIR/.ollama/app" || fail "downloading Ollama. Check the internet connection and run this again."
  OLLAMA="$KIT_DIR/.ollama/app/ollama"
  [ -x "$OLLAMA" ] || fail "the Ollama download looks incomplete. Delete .ollama/app and run this again."
else
  fail "Ollama is not installed. On Linux: curl -fsSL https://ollama.com/install.sh | sh  then run this again."
fi

# ---------------------------------------------------------------------------
echo "== 4/5  Downloading the AI model $MODEL into .ollama (about 4.7 GB for qwen2.5:7b) =="
export OLLAMA_MODELS="$KIT_DIR/.ollama"
TEMP_OLLAMA=""
if curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
  if curl -s http://localhost:11434/api/tags | grep -q "\"$MODEL\""; then
    echo "An Ollama is already running and already has $MODEL: nothing to download."
  else
    fail "another Ollama is already running (probably the Ollama app, menu bar llama icon). Quit it (llama icon › Quit Ollama) so the model goes inside this folder, then run this again."
  fi
else
  "$OLLAMA" serve >"$KIT_DIR/.ollama-server.log" 2>&1 &
  TEMP_OLLAMA=$!
  trap '[ -n "$TEMP_OLLAMA" ] && kill "$TEMP_OLLAMA" 2>/dev/null' EXIT
  for _ in $(seq 1 30); do curl -s http://localhost:11434/api/tags >/dev/null 2>&1 && break; sleep 1; done
  "$OLLAMA" pull "$MODEL" || fail "downloading the AI model. Check the internet connection and run this again (it resumes)."
fi

# ---------------------------------------------------------------------------
echo "== 5/5  Making the start button double-clickable =="
chmod +x start_workshop.command

echo
echo "Done! Now check the laptop with a real dry run (a few minutes):"
echo "   .venv/bin/python setup/check_setup.py"
echo "On the day, double-click start_workshop.command (or run: bash start_workshop.command)."
