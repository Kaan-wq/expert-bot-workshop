# End-to-end test of the real Windows scripts: setup -> start button -> setup check -> cleanup.
# Ollama: a stand-in by default (no download), or the real portable one with $env:E2E_REAL_OLLAMA=1
# (use a tiny model: $env:WORKSHOP_MODEL="qwen2.5:0.5b"). Run from a COPY of the repo.
$ErrorActionPreference = "Continue"
Set-Location (Join-Path $PSScriptRoot "..")
$Kit = (Get-Location).Path
$env:WORKSHOP_FAKE_SEARCH = "1"
$env:PYTHONIOENCODING = "utf-8"
if (-not $env:E2E_REAL_OLLAMA) { $env:PATH = (Join-Path $Kit "tests\fake_bin") + ";" + $env:PATH }

function Assert($ok, $what) { if (-not $ok) { Write-Host "E2E FAILED: $what" -ForegroundColor Red; exit 1 } }
function Ollama-Answers() { try { Invoke-RestMethod "http://localhost:11434/api/tags" -TimeoutSec 2 | Out-Null; $true } catch { $false } }

Write-Host "### setup"
powershell -NoProfile -ExecutionPolicy Bypass -File setup\setup_windows.ps1
Assert ($LASTEXITCODE -eq 0) "setup exit code $LASTEXITCODE"
Assert (Test-Path ".venv\Scripts\python.exe") "no .venv"
$v = & .venv\Scripts\python.exe -c "import sys; print('%d.%d' % sys.version_info[:2])"
Assert ($v -eq "3.12") "python version $v"
Assert (-not (Ollama-Answers)) "setup left Ollama running"
if ($env:E2E_REAL_OLLAMA) {
  Assert (Test-Path ".ollama\app\ollama.exe") "no portable Ollama"
  Assert (Test-Path ".ollama\manifests") "model not in .ollama"
}

Write-Host "### start button"
$out = (cmd /c "set WORKSHOP_START_SMOKE=1&& start_workshop.bat < nul" 2>&1 | Out-String)
Write-Host $out
Assert ($out -match "Ollama answers with") "start button didn't start Ollama with the model"
Assert ($out -match "Ollama stopped") "start button didn't stop Ollama"
Start-Sleep -Seconds 2
Assert (-not (Ollama-Answers)) "start button left Ollama running"

Write-Host "### setup check"
$out = (& .venv\Scripts\python.exe setup\check_setup.py 2>&1 | Out-String)
Write-Host $out
Assert ($out -match "starting Ollama for this check") "the check didn't start Ollama"
Assert ($out -match "Ollama running, with the model downloaded  \(") "the check didn't find the model"
if (-not $env:E2E_REAL_OLLAMA) { Assert ($out -match "The laptop is ready") "the check failed" }
Start-Sleep -Seconds 2
Assert (-not (Ollama-Answers)) "the check left Ollama running"

Write-Host "### cleanup"
powershell -NoProfile -ExecutionPolicy Bypass -File setup\cleanup_windows.ps1
foreach ($d in @(".venv", ".uv", ".ollama", ".crewai")) { Assert (-not (Test-Path $d)) "cleanup left $d" }
Assert (Test-Path "start_workshop.bat") "cleanup removed the start button"
Write-Host "### end-to-end OK"
