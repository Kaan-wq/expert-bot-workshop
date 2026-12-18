# Setup for the "Build your own expert bot" workshop — Windows.
# Run it ONCE, at home, with internet. In PowerShell, from the kit folder:
#   powershell -ExecutionPolicy Bypass -File setup\setup_windows.ps1
$ErrorActionPreference = "Stop"

Set-Location (Join-Path $PSScriptRoot "..")
$KitDir = (Get-Location).Path
$LlmModel = if ($env:WORKSHOP_LLM_MODEL) { $env:WORKSHOP_LLM_MODEL } else { "llama3.2:3b" }
$EmbedModel = if ($env:WORKSHOP_EMBED_MODEL) { $env:WORKSHOP_EMBED_MODEL } else { "all-MiniLM-L6-v2" }

Write-Host "== 1/5  Checking Python =="
$py = Get-Command py -ErrorAction SilentlyContinue
if ($py) { $Python = "py"; $PyArgs = @("-3") } else { $Python = "python"; $PyArgs = @() }
try {
  & $Python @PyArgs -c "import sys; assert sys.version_info >= (3,10), 'Python 3.10+ needed'; print('Python', sys.version.split()[0])"
} catch {
  Write-Host "Python 3.10+ not found. Install it from https://www.python.org/downloads/ (tick 'Add python.exe to PATH') and run this again."
  exit 1
}

Write-Host "== 2/5  Creating the workshop environment (.venv) =="
& $Python @PyArgs -m venv .venv
$VenvPy = Join-Path $KitDir ".venv\Scripts\python.exe"
& $VenvPy -m pip install --upgrade pip
& $VenvPy -m pip install -r setup\requirements.txt

Write-Host "== 3/5  Downloading the meaning machine (embedding model, ~90 MB) =="
& $VenvPy -c "from sentence_transformers import SentenceTransformer as S; S('$EmbedModel'); print('model cached')"

Write-Host "== 4/5  Downloading the local AI model with Ollama (~2 GB) =="
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
  Write-Host "Ollama is not installed. Install it from https://ollama.com/download , open it once, then run this script again."
  exit 1
}
ollama pull $LlmModel

Write-Host "== 5/5  Creating the start button =="
@"
@echo off
cd /d "$KitDir"
call .venv\Scripts\activate.bat
jupyter lab level1_words_as_arrows.ipynb
"@ | Set-Content -Encoding ASCII start_workshop.bat

Write-Host ""
Write-Host "Done! Now switch the Wi-Fi OFF and run:"
Write-Host "   .venv\Scripts\python.exe setup\check_setup.py"
Write-Host "On the day, double-click start_workshop.bat"
