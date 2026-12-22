# Starts the workshop on Windows. Don't run it directly: double-click start_workshop.bat.
# It starts the AI model (Ollama) with the model from this folder, opens JupyterLab,
# and stops Ollama when you close the window.
$KitDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $KitDir
$Model = if ($env:WORKSHOP_MODEL) { $env:WORKSHOP_MODEL } else { "qwen2.5:7b" }
$env:OLLAMA_MODELS = Join-Path $KitDir ".ollama"   # the model lives inside this folder
$VenvPy = Join-Path $KitDir ".venv\Scripts\python.exe"
$First = if ($env:WORKSHOP_LANG -like "fr*") { "fr\niveau1_jeu_de_role.ipynb" } else { "level1_roleplay.ipynb" }

function Get-OllamaModels() {
  try { return ,@((Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 3).models | ForEach-Object { $_.name }) }
  catch { return $null }
}

if (-not (Test-Path $VenvPy)) {
  Write-Host "The workshop isn't set up yet. Run first:"
  Write-Host "   powershell -ExecutionPolicy Bypass -File setup\setup_windows.ps1"
  exit 1
}

$server = $null
$running = Get-OllamaModels
if ($null -ne $running) {
  if ($running -contains $Model) {
    Write-Host "Ollama is already running."
  } else {
    Write-Host "Another Ollama is running without the workshop's model (probably the Ollama app)."
    Write-Host "Quit it (right-click the llama icon near the clock > Quit Ollama), then start the workshop again."
    exit 1
  }
} else {
  $Ollama = $null
  foreach ($candidate in @((Join-Path $KitDir ".ollama\app\ollama.exe"), (Join-Path $env:LOCALAPPDATA "Programs\Ollama\ollama.exe"))) {
    if (Test-Path $candidate) { $Ollama = $candidate; break }
  }
  if (-not $Ollama -and (Get-Command ollama -ErrorAction SilentlyContinue)) { $Ollama = (Get-Command ollama).Source }
  if (-not $Ollama) {
    Write-Host "Ollama isn't installed. Run first:  powershell -ExecutionPolicy Bypass -File setup\setup_windows.ps1"
    exit 1
  }
  Write-Host "Starting Ollama (the AI model stays inside this folder)..."
  # -NoNewWindow ties Ollama to this window: closing the window stops it too.
  $server = Start-Process -FilePath $Ollama -ArgumentList "serve" -NoNewWindow -PassThru `
    -RedirectStandardOutput (Join-Path $KitDir ".ollama-server.log") -RedirectStandardError (Join-Path $KitDir ".ollama-server.err.log")
  for ($i = 0; $i -lt 30 -and $null -eq (Get-OllamaModels); $i++) { Start-Sleep -Seconds 1 }
  $running = Get-OllamaModels
  if ($null -eq $running) {
    Write-Host "Ollama didn't start. Details in .ollama-server.err.log"
    & taskkill.exe /PID $server.Id /T /F 2>$null | Out-Null
    exit 1
  }
  if (-not ($running -contains $Model)) {
    Write-Host "WARNING: the model $Model isn't downloaded here. Run setup\setup_windows.ps1 again." -ForegroundColor Yellow
  }
}

$code = 0
try {
  if ($env:WORKSHOP_START_SMOKE) {   # used by the automatic tests instead of opening JupyterLab
    & $VenvPy -c "import json, os, urllib.request; import workshop; tags = json.load(urllib.request.urlopen('http://localhost:11434/api/tags')); names = [m['name'] for m in tags['models']]; model = os.environ.get('WORKSHOP_MODEL', 'qwen2.5:7b'); assert model in names, names; print('workshop imports fine; Ollama answers with', model)"
    $code = $LASTEXITCODE
  } else {
    Write-Host "Opening JupyterLab in your browser."
    Write-Host "When you're done: close this window."
    & $VenvPy -m jupyter lab $First
  }
} finally {
  if ($server) {
    & taskkill.exe /PID $server.Id /T /F 2>$null | Out-Null
    Write-Host "Ollama stopped."
  }
}
exit $code
