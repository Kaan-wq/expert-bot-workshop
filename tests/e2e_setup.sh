#!/usr/bin/env bash
# End-to-end test of the real Mac/Linux scripts: setup -> start -> setup check -> cleanup.
# Uses the real uv (or its portable download) and PyPI. Ollama: a stand-in by default (no download),
# or the real one with E2E_REAL_OLLAMA=1 (use a tiny model: WORKSHOP_MODEL=qwen2.5:0.5b).
# Run from a COPY of the repo:  bash tests/e2e_setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."
KIT="$(pwd)"
export WORKSHOP_FAKE_SEARCH=1
[ -n "${E2E_REAL_OLLAMA:-}" ] || export PATH="$KIT/tests/fake_bin:$PATH"
export FAKE_OLLAMA_PYTHON="${FAKE_OLLAMA_PYTHON:-$(command -v python3)}"

echo "### setup"; bash setup/setup_mac_linux.sh
test -x .venv/bin/python
.venv/bin/python -c 'import sys; assert sys.version_info[:2] == (3, 12), sys.version'
if [ -z "${E2E_SYSTEM_UV:-}" ]; then test -d .uv/python; fi
curl -s localhost:11434/api/tags >/dev/null && { echo "setup left Ollama running"; exit 1; }
if [ -n "${E2E_REAL_OLLAMA:-}" ] && ! command -v ollama >/dev/null; then test -x .ollama/app/ollama; ls .ollama/manifests >/dev/null; fi

echo "### start button"; WORKSHOP_START_SMOKE=1 bash start_workshop.command | tee /tmp/e2e_start.log
grep -q "workshop imports fine" /tmp/e2e_start.log
grep -q "Ollama stopped" /tmp/e2e_start.log
sleep 1; curl -s localhost:11434/api/tags >/dev/null && { echo "start button left Ollama running"; exit 1; }

echo "### setup check"; .venv/bin/python setup/check_setup.py | tee /tmp/e2e_check.log || true   # a tiny real model may fail the dry run
grep -q "starting Ollama for this check" /tmp/e2e_check.log
grep -q "✅ Ollama running, with the model downloaded" /tmp/e2e_check.log
if [ -z "${E2E_REAL_OLLAMA:-}" ]; then grep -q "The laptop is ready" /tmp/e2e_check.log; fi
sleep 1; curl -s localhost:11434/api/tags >/dev/null && { echo "setup check left Ollama running"; exit 1; }

echo "### cleanup"; bash setup/cleanup_mac_linux.sh
for d in .venv .uv .ollama .crewai; do test ! -e "$d" || { echo "cleanup left $d"; exit 1; }; done
test -f start_workshop.command
echo "### end-to-end OK"
