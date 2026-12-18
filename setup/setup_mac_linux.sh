#!/usr/bin/env bash
# Setup for the "Build your own expert bot" workshop — macOS or Linux.
# Run it ONCE, at home, with internet:   bash setup/setup_mac_linux.sh
set -euo pipefail

cd "$(dirname "$0")/.."
KIT_DIR="$(pwd)"
LLM_MODEL="${WORKSHOP_LLM_MODEL:-llama3.2:3b}"

echo "== 1/5  Checking Python =="
PY="${PYTHON:-python3}"
if ! command -v "$PY" >/dev/null 2>&1; then
  echo "Python 3 not found. Install Python 3.10+ (https://www.python.org/downloads/) and run this again."
  exit 1
fi
"$PY" -c 'import sys; assert sys.version_info >= (3,10), "Python 3.10+ needed"; print("Python", sys.version.split()[0])'

echo "== 2/5  Creating the workshop environment (.venv) =="
"$PY" -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip
if [[ "$(uname)" == "Linux" ]]; then
  # CPU-only PyTorch: much smaller download, no graphics card needed
  pip install torch --index-url https://download.pytorch.org/whl/cpu
fi
pip install -r setup/requirements.txt

echo "== 3/5  Downloading the meaning machine (embedding model, ~90 MB) =="
python -c "from sentence_transformers import SentenceTransformer as S; S('${WORKSHOP_EMBED_MODEL:-all-MiniLM-L6-v2}'); print('model cached')"

echo "== 4/5  Downloading the local AI model with Ollama (~2 GB) =="
if ! command -v ollama >/dev/null 2>&1; then
  echo "Ollama is not installed. Install it from https://ollama.com/download , open it once, then run this script again."
  exit 1
fi
ollama pull "$LLM_MODEL"

echo "== 5/5  Creating the start button =="
cat > start_workshop.command <<EOF
#!/usr/bin/env bash
cd "$KIT_DIR"
source .venv/bin/activate
jupyter lab level1_words_as_arrows.ipynb
EOF
chmod +x start_workshop.command

echo
echo "Done! Now switch the Wi-Fi OFF and run:"
echo "   source .venv/bin/activate && python setup/check_setup.py"
echo "On the day, double-click start_workshop.command (or run: bash start_workshop.command)."
