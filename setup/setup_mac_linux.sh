#!/usr/bin/env bash
# Setup for the "Build your own AI crew" workshop: macOS or Linux.
# Run it ONCE, with internet, from the repo folder:   bash setup/setup_mac_linux.sh
set -euo pipefail

cd "$(dirname "$0")/.."
KIT_DIR="$(pwd)"
MODEL="${WORKSHOP_MODEL:-qwen2.5:7b}"

echo "== 1/5  Finding Python 3.10 to 3.13 (CrewAI doesn't support 3.14 yet) =="
PY=""
for candidate in "${PYTHON:-}" python3.12 python3.13 python3.11 python3.10 python3; do
  [ -z "$candidate" ] && continue
  if command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,13) else 1)'; then
    PY="$candidate"; break
  fi
done
if [ -z "$PY" ]; then
  echo "No Python between 3.10 and 3.13 found. Install Python 3.12 from https://www.python.org/downloads/ and run this again."
  exit 1
fi
"$PY" --version

echo "== 2/5  Creating the workshop environment (.venv) =="
"$PY" -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r setup/requirements.txt

echo "== 3/5  Checking Ollama =="
if ! command -v ollama >/dev/null 2>&1; then
  echo "Ollama is not installed. Install it from https://ollama.com/download , open it once, then run this script again."
  exit 1
fi

echo "== 4/5  Downloading the AI model $MODEL (about 4.7 GB for qwen2.5:7b) =="
ollama pull "$MODEL"

echo "== 5/5  Creating the start button =="
cat > start_workshop.command <<EOF
#!/usr/bin/env bash
cd "$KIT_DIR"
source .venv/bin/activate
jupyter lab level1_roleplay.ipynb
EOF
chmod +x start_workshop.command

echo
echo "Done! Now check the laptop with a real dry run (a few minutes):"
echo "   source .venv/bin/activate && python setup/check_setup.py"
echo "On the day, double-click start_workshop.command (or run: bash start_workshop.command)."
