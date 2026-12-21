# Setup for the "Build your own AI crew" workshop: Windows.
# Run it ONCE, with internet. In PowerShell, from the repo folder:
#   powershell -ExecutionPolicy Bypass -File setup\setup_windows.ps1
$ErrorActionPreference = "Stop"

# Windows PowerShell doesn't stop when a program like pip fails, so we check each step ourselves.
function Stop-IfFailed($what, $advice) {
  if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "FAILED: $what" -ForegroundColor Red
    Write-Host $advice
    exit 1
  }
}

Set-Location (Join-Path $PSScriptRoot "..")
$KitDir = (Get-Location).Path
$Model = if ($env:WORKSHOP_MODEL) { $env:WORKSHOP_MODEL } else { "qwen2.5:7b" }

Write-Host "== 1/5  Finding Python 3.10 to 3.13 (CrewAI doesn't support 3.14 yet) =="
$Python = $null
$PyArgs = @()
$check = "import sys; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,13) else 1)"
if (Get-Command py -ErrorAction SilentlyContinue) {
  foreach ($v in @("3.12", "3.13", "3.11", "3.10")) {
    & py "-$v" -c $check 2>$null
    if ($LASTEXITCODE -eq 0) { $Python = "py"; $PyArgs = @("-$v"); break }
  }
}
if (-not $Python -and (Get-Command python -ErrorAction SilentlyContinue)) {
  & python -c $check 2>$null
  if ($LASTEXITCODE -eq 0) { $Python = "python" }
}
if (-not $Python) {
  Write-Host "No Python between 3.10 and 3.13 found. Install Python 3.12 from https://www.python.org/downloads/ (tick 'Add python.exe to PATH') and run this again."
  exit 1
}
& $Python @PyArgs --version

Write-Host "== 2/5  Creating the workshop environment (.venv) =="
& $Python @PyArgs -m venv .venv
Stop-IfFailed "creating the .venv folder" "Delete the .venv folder and run this script again."
$VenvPy = Join-Path $KitDir ".venv\Scripts\python.exe"
& $VenvPy -m pip install -r setup\requirements.txt
Stop-IfFailed "installing the Python packages (CrewAI, JupyterLab...)" ("If you see 'connection forcibly closed' or 'Max retries exceeded', this network blocks the public Python package index (PyPI). " +
  "On a company network, ask IT for the approved package mirror and run: .venv\Scripts\python.exe -m pip install -r setup\requirements.txt --index-url <mirror URL>. Otherwise, use another network or computer.")

Write-Host "== 3/5  Checking Ollama =="
if (-not (Get-Command ollama -ErrorAction SilentlyContinue)) {
  Write-Host "Ollama is not installed. Install it from https://ollama.com/download , open it once, then run this script again."
  exit 1
}

Write-Host "== 4/5  Downloading the AI model $Model (about 4.7 GB for qwen2.5:7b) =="
ollama pull $Model
Stop-IfFailed "downloading the AI model" "Check that the Ollama app is running and that you're online, then run this script again."

Write-Host "== 5/5  Creating the start button =="
@"
@echo off
cd /d "$KitDir"
call .venv\Scripts\activate.bat
jupyter lab level1_roleplay.ipynb
"@ | Set-Content -Encoding ASCII start_workshop.bat

Write-Host ""
Write-Host "Done! Now check the laptop with a real dry run (a few minutes):"
Write-Host "   .venv\Scripts\python.exe setup\check_setup.py"
Write-Host "On the day, double-click start_workshop.bat"
