# Remove what the workshop left on this computer. Run it in PowerShell, from the repo folder:
#   powershell -ExecutionPolicy Bypass -File setup\cleanup_windows.ps1              -> workshop files + CrewAI's key + the AI model
#   powershell -ExecutionPolicy Bypass -File setup\cleanup_windows.ps1 -KeepModel   -> same, but keep the AI model
# It never touches anything that isn't the workshop's. At the end it lists what's left,
# with how to remove it (the Ollama app and Python are apps you installed yourself).
param([switch]$KeepModel)

$KitDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$Model = if ($env:WORKSHOP_MODEL) { $env:WORKSHOP_MODEL } else { "qwen2.5:7b" }

function Remove-IfThere($path) {
  if (Test-Path $path) {
    Remove-Item -Recurse -Force $path -ErrorAction SilentlyContinue
    if (Test-Path $path) { Write-Host "could not remove (in use? close JupyterLab and retry): $path" -ForegroundColor Yellow }
    else { Write-Host "removed: $path" }
  }
}

Write-Host "== Stopping the workshop (JupyterLab started from this folder) =="
$venv = Join-Path $KitDir ".venv"
Get-Process python, pythonw, jupyter* -ErrorAction SilentlyContinue |
  Where-Object { $_.Path -and $_.Path.StartsWith($venv, [System.StringComparison]::OrdinalIgnoreCase) } |
  ForEach-Object { Stop-Process -Id $_.Id -Force; Write-Host "stopped $($_.ProcessName)" }

Write-Host "== Workshop files in $KitDir =="
foreach ($p in @(".venv", ".crewai", "solutions\.crewai", "crew_journal.json", "solutions\crew_journal.json",
                 "setup\_check_journal.json", "start_workshop.bat")) {
  Remove-IfThere (Join-Path $KitDir $p)
}
Get-ChildItem $KitDir -Recurse -Directory -Force -Include ".ipynb_checkpoints", "__pycache__" -ErrorAction SilentlyContinue |
  ForEach-Object { Remove-IfThere $_.FullName }

Write-Host "== CrewAI's key file (outside the folder) =="
foreach ($base in @($env:LOCALAPPDATA, $env:APPDATA)) {
  if (-not $base) { continue }
  foreach ($dir in @((Join-Path $base "crewai"), (Join-Path $base "CrewAI\crewai"))) {
    Remove-IfThere (Join-Path $dir "credentials")
    if ((Test-Path $dir) -and -not (Get-ChildItem $dir -Force)) { Remove-IfThere $dir }
  }
}

Write-Host "== The AI model =="
if ($KeepModel) {
  Write-Host "kept $Model (-KeepModel)"
} elseif (Get-Command ollama -ErrorAction SilentlyContinue) {
  & ollama rm $Model 2>$null | Out-Null
  if ($LASTEXITCODE -eq 0) { Write-Host "removed: Ollama model $Model" }
  else { Write-Host "model $Model not found (already removed, or Ollama is closed: open it and run this again)" }
}

Write-Host ""
Write-Host "== What's left =="
$left = $false
if ((Get-Command ollama -ErrorAction SilentlyContinue) -or (Test-Path "$env:LOCALAPPDATA\Programs\Ollama")) {
  $left = $true
  Write-Host "- Ollama is still installed (it starts at login). To remove it completely:"
  Write-Host "    Settings > Apps > Installed apps > Ollama > Uninstall, then delete the folder $HOME\.ollama (all models)"
}
if (Test-Path "$env:LOCALAPPDATA\pip\Cache") {
  $left = $true
  Write-Host "- pip's download cache (shared with any other Python project): python -m pip cache purge"
}
Write-Host "- Python itself was installed by you: keep it, or uninstall it in Settings > Apps."
Write-Host "- The workshop folder itself: delete $KitDir when you no longer need it."
if (-not $left) { Write-Host "Nothing else from the workshop is left." }
