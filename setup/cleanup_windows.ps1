# Remove what the workshop left on this computer. Run it in PowerShell, from the repo folder:
#   powershell -ExecutionPolicy Bypass -File setup\cleanup_windows.ps1              -> everything (Python, packages, Ollama, model)
#   powershell -ExecutionPolicy Bypass -File setup\cleanup_windows.ps1 -KeepModel   -> same, but keep .ollama (Ollama + model)
# It never touches anything that isn't the workshop's. At the end it lists what's left.
param([switch]$KeepModel)

$KitDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path

function Remove-IfThere($path) {
  if (Test-Path $path) {
    Remove-Item -Recurse -Force $path -ErrorAction SilentlyContinue
    if (Test-Path $path) { Write-Host "could not remove (in use? close the workshop window and retry): $path" -ForegroundColor Yellow }
    else { Write-Host "removed: $path" }
  }
}

Write-Host "== Stopping the workshop (JupyterLab and Ollama started from this folder) =="
$stopped = $false
Get-Process -ErrorAction SilentlyContinue |
  Where-Object { $_.Path -and $_.Path.StartsWith($KitDir, [System.StringComparison]::OrdinalIgnoreCase) } |
  ForEach-Object { Stop-Process -Id $_.Id -Force -ErrorAction SilentlyContinue; Write-Host "stopped $($_.ProcessName)"; $stopped = $true }
if (-not $stopped) { Write-Host "nothing running" }
Start-Sleep -Seconds 1

Write-Host "== Workshop files in $KitDir =="
$paths = @(".venv", ".uv", ".crewai", "solutions\.crewai", "crew_journal.json", "solutions\crew_journal.json",
           "setup\_check_journal.json", "fr\.crewai", "fr\solutions\.crewai", "fr\crew_journal.json",
           "fr\solutions\crew_journal.json", ".ollama-server.log", ".ollama-server.err.log")
if (-not $KeepModel) { $paths += ".ollama" }   # the portable Ollama and the AI model
foreach ($p in $paths) { Remove-IfThere (Join-Path $KitDir $p) }
if ($KeepModel) { Write-Host "kept .ollama (Ollama and the AI model, -KeepModel)" }
Get-ChildItem $KitDir -Recurse -Directory -Force -Include ".ipynb_checkpoints", "__pycache__" -ErrorAction SilentlyContinue |
  ForEach-Object { Remove-IfThere $_.FullName }

Write-Host "== CrewAI's key file (outside the folder) =="
foreach ($base in @($env:LOCALAPPDATA, $env:APPDATA)) {
  if (-not $base) { continue }
  foreach ($dir in @((Join-Path $base "crewai"), (Join-Path $base "CrewAI\crewai"), (Join-Path $base "CrewAI"))) {
    Remove-IfThere (Join-Path $dir "credentials")
    if ((Test-Path $dir) -and -not (Get-ChildItem $dir -Force)) { Remove-IfThere $dir }
  }
}

Write-Host ""
Write-Host "== What's left =="
$left = $false
if ((Get-Command ollama -ErrorAction SilentlyContinue) -or (Test-Path "$env:LOCALAPPDATA\Programs\Ollama")) {
  $left = $true
  Write-Host "- An Ollama app is installed on this computer. If it was installed for the workshop:"
  Write-Host "    Settings > Apps > Installed apps > Ollama > Uninstall, then delete $HOME\.ollama"
}
if (Get-Command uv -ErrorAction SilentlyContinue) {
  $left = $true
  Write-Host "- uv is installed on this computer ($((Get-Command uv).Source)). If it was installed for the workshop, delete that file."
}
Write-Host "- The workshop folder itself: delete $KitDir when you no longer need it."
if (-not $left) { Write-Host "Nothing else from the workshop is left on this computer." }
